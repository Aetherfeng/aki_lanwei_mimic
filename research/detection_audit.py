"""Local-only recorded-event order sensitivity audit.
Input booleans must already be adjudicated using verified source semantics.
Runs on generic A/B observations, not biological onset or clinical inference.
Never transfer restricted inputs or actual aggregate outputs without authorization.
"""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable


@dataclass(frozen=True)
class Obs:
    organ: str
    minute: int
    positive: bool


def validate(items: Iterable[Obs], horizon: int) -> tuple[Obs, ...]:
    if type(horizon) is not int or horizon < 0:
        raise ValueError("nonnegative integer horizon required")
    seen = {}
    for ob in items:
        if (ob.organ not in ("A", "B") or type(ob.minute) is not int
                or not 0 <= ob.minute <= horizon or type(ob.positive) is not bool):
            raise ValueError("invalid or out-of-window observation")
        k = (ob.organ, ob.minute)
        if k in seen and seen[k] != ob.positive:
            raise ValueError("conflicting same-time results: adjudicate locally")
        seen[k] = ob.positive
    return tuple(Obs(a,t,p) for (a,t),p in sorted(seen.items()))


def thin(items: tuple[Obs, ...], width: int, offset: int) -> tuple[Obs, ...]:
    """Retain earliest actual measurement per organ and fixed time bin.
    Never fill missing bins. Offset defines grid boundaries, not time shift.
    Same-organ duplicate timestamps must have been adjudicated before calling.
    """
    if type(width) is not int or width <= 0 or type(offset) is not int or not 0 <= offset < width:
        raise ValueError("width > 0 and 0 <= offset < width required")
    first = {}
    for ob in sorted(items, key=lambda o:o.minute):
        first.setdefault((ob.organ,(ob.minute-offset)//width),ob)
    return tuple(first.values())


def classify(items: tuple[Obs, ...]) -> str:
    times = {}
    states = {}
    for organ in ("A","B"):
        measured = [o for o in items if o.organ == organ]
        pos = [o.minute for o in measured if o.positive]
        times[organ] = min(pos) if pos else None
        states[organ] = "detected" if pos else ("measured_no_detection" if measured else "not_measured")
    a,b = times["A"],times["B"]
    if a is not None and b is not None:
        return "A_before_B" if a < b else "B_before_A" if b < a else "dual_tie"
    return "A_"+states["A"]+"__B_"+states["B"]


DUAL = {"A_before_B","B_before_A","dual_tie"}
STRICT = {"A_before_B","B_before_A"}


def summarize(cohort: dict, observations: dict, horizon: int,
              grids: Iterable[tuple[int,int]]) -> dict:
    """All input keys belong to a fixed eligible cohort; outcomes are 0/1.
    No patient-level data are returned. Every transition retains the denominator.
    Caution: output is private, not automatically shareable; small cells may exist.
    """
    if not cohort or any(type(y) is not int or y not in (0,1) for y in cohort.values()):
        raise ValueError("nonempty cohort with binary post-landmark outcome required")
    if set(observations) - set(cohort):
        raise ValueError("observation keys outside the fixed cohort")
    validated = {k:validate(observations.get(k,()),horizon) for k in cohort}
    native = {k:classify(obs) for k,obs in validated.items()}
    native_y = Counter((s,cohort[k]) for k,s in native.items())
    results = []
    seen = set()
    for width,offset in grids:
        if (width,offset) in seen:
            raise ValueError("duplicate grid")
        seen.add((width,offset))
        transitions = Counter()
        thinned_y = Counter()
        flip = loss = strict_to_tie = 0
        for k,obs in validated.items():
            t = thin(obs,width,offset)
            changed = classify(t)
            before = native[k]
            # Deleting records never creates a new observed threshold detection.
            if changed in DUAL and before not in DUAL:
                raise AssertionError("new dual detection from deleting observations")
            transitions[(before,changed,cohort[k])] += 1
            thinned_y[(changed,cohort[k])] += 1
            flip += before in STRICT and changed in STRICT and before != changed
            loss += before in DUAL and changed not in DUAL
            strict_to_tie += before in STRICT and changed == "dual_tie"
        base_dual = sum(s in DUAL for s in native.values())
        base_strict = sum(s in STRICT for s in native.values())
        assert sum(transitions.values()) == len(cohort)
        def rd(c):
            da,db=c["A_before_B",1],c["B_before_A",1]
            na=da+c["A_before_B",0]
            nb=db+c["B_before_A",0]
            return None if not na or not nb else str(Fraction(da,na)-Fraction(db,nb))
        # These two RDs use different observed strict-order strata by design.
        # They are diagnostic descriptive contrasts, not a paired causal estimate.
        results.append({
            "width_minutes":width,"offset_minutes":offset,"cohort_n":len(cohort),
            "native_dual_n":base_dual,"native_strict_n":base_strict,
            "strict_order_flips":flip,"dual_detection_losses":loss,
            "strict_to_tie":strict_to_tie,
            "native_strict_observed_rd":rd(native_y),
            "thinned_strict_observed_rd":rd(thinned_y),
            "transitions":[{"from":a,"to":b,"outcome":y,"n":n}
                           for (a,b,y),n in sorted(transitions.items())],
        })
    return {"native_state_counts":[{"state":s,"outcome":y,"n":n}
                                    for (s,y),n in sorted(native_y.items())],
            "cohort_n":len(cohort),"horizon_minutes":horizon,"grids":results}
