"""Synthetic-only H02 benchmark. No inputs from clinical databases.
The design is frozen in this file; outputs are aggregate simulated metrics.
"""
import os
for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"
import argparse, csv, json, platform
from pathlib import Path
from itertools import product
import numpy as np
import scipy
from scipy.special import expit
from scipy.optimize import minimize
import sklearn
from sklearn.cluster import KMeans
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss, adjusted_rand_score
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

REGIMES = ("continuous", "discrete", "nuisance")
SHIFTS = ("iid", "prevalence", "measurement", "risk_mechanism")
SEEDS = tuple(range(4100, 4112))
MODELS = ("A_base", "B_continuous", "C_hard", "C_soft", "D_continuous_hard",
          "E_continuous_soft", "F_flexible", "G_flexible_hard", "oracle")
CONTRASTS = (("B_continuous", "C_hard"), ("D_continuous_hard", "B_continuous"),
             ("E_continuous_soft", "B_continuous"), ("G_flexible_hard", "F_flexible"),
             ("C_soft", "C_hard"), ("F_flexible", "B_continuous"))
METRICS = ("auc", "ap", "brier", "calibration_mean_error", "calibration_slope")

def simulate(regime, shift, n, seed):
    """Independent latent group, baseline, continuous risk and measurement process.
    Shift scenarios alter one factor: group prevalence, one source measurement,
    or conditional outcome law. Synthetic ground truth is known for scoring only."""
    rng = np.random.default_rng(seed)
    prob_group = .80 if shift == "prevalence" else .50
    group = rng.binomial(1, prob_group, size=n)
    g = 2.0 * group - 1.0
    z = rng.normal(size=n)
    u, v, noise1, noise2 = rng.normal(size=(4, n))
    if regime == "continuous":
        r1 = 1.5*g + u
        r2 = .6*g + v
        n1, n2 = noise1, noise2
        signal = .95*r1 - .65*r2 + .35*(r1*r1 - 3.25)
    elif regime == "discrete":
        r1, r2 = 2.5*g + .7*u, 2.0*g + .7*v
        n1, n2 = noise1, noise2
        signal = 1.65*g  # outcome depends on actual latent category, not within-class coordinates
    elif regime == "nuisance":
        r1, r2 = u, v
        n1, n2 = 2.5*g + .5*noise1, 2.5*g + .5*noise2
        signal = 1.25*r1 - .8*r2 + .35*(r1*r1 - 1)
    else:
        raise ValueError(regime)
    # Independent outcome-law shift: attenuation of the physiological/group signal.
    # It is not an improvement or clinical treatment.
    if shift == "risk_mechanism":
        signal = .45*signal
    p = expit(-.60 + .80*z + signal)
    y = rng.binomial(1, p)
    X = np.column_stack((r1, r2, n1, n2))
    # A sensor/recording-domain change, not a change to true physiology or outcome.
    if shift == "measurement":
        X[:, 0] = .65*X[:, 0] + 1.4
        X[:, 2] = 1.25*X[:, 2] - .8
    return z[:, None], X, y, group, p

def logistic():
    return LogisticRegression(C=1.0, max_iter=1000, solver="lbfgs")
def flexible(seed):
    return HistGradientBoostingClassifier(max_iter=120, learning_rate=.08, max_leaf_nodes=15,
        min_samples_leaf=30, l2_regularization=1.0, early_stopping=False, random_state=seed)

def make_features(z, x, km, temperature):
    hard = km.predict(x)[:, None].astype(float)
    dist2 = km.transform(x)**2
    # Distance-based soft assignment, not a calibrated probability or GMM posterior.
    soft = expit((dist2[:, 0]-dist2[:, 1])/temperature)[:, None]
    return {"A_base": z, "B_continuous": np.c_[z,x], "C_hard":np.c_[z,hard],
        "C_soft":np.c_[z,soft], "D_continuous_hard":np.c_[z,x,hard],
        "E_continuous_soft":np.c_[z,x,soft], "F_flexible":np.c_[z,x],
        "G_flexible_hard":np.c_[z,x,hard]}

def fit_source(regime, seed, n):
    z, x0, y, g, p = simulate(regime, "iid", n, seed)
    scaler=StandardScaler().fit(x0)
    x = scaler.transform(x0)
    km=KMeans(n_clusters=2, n_init=10, random_state=seed).fit(x)
    ds=km.transform(x)**2
    temperature=max(float(np.median(np.abs(ds[:,0]-ds[:,1]))), .1)
    features=make_features(z,x,km,temperature)
    fitted={key:(flexible(seed) if key.startswith(("F_", "G_")) else logistic()).fit(f,y)
            for key,f in features.items()}
    # Resampling stability: assignment on a fixed independent probe of source data.
    _, probe, _, _, _ = simulate(regime, "iid", 1000, seed+50000)
    probe = scaler.transform(probe); frozen=km.predict(probe)
    ari=[]
    for j in range(4):
        rng=np.random.default_rng(seed+60000+j)
        b=x[rng.integers(0,len(x),len(x))]
        bk=KMeans(n_clusters=2,n_init=10,random_state=seed+j+1).fit(b)
        ari.append(adjusted_rand_score(frozen,bk.predict(probe)))
    return scaler, km, temperature, fitted, float(np.mean(ari))

def score(y, p):
    p = np.clip(p, 1e-6, 1-1e-6)
    # This recalibration slope is measured only as a diagnostic; probabilities are never refit.
    logits=np.log(p/(1-p))
    def obj(ab):
        t=ab[0]+ab[1]*logits
        return float(np.mean(np.logaddexp(0,t)-y*t))
    def grad(ab):
        err=expit(ab[0]+ab[1]*logits)-y
        return np.array([np.mean(err), np.mean(err*logits)])
    opt=minimize(obj, np.array([0.,1.]), jac=grad, method="BFGS")
    return {"auc":roc_auc_score(y,p), "ap":average_precision_score(y,p),
        "brier":brier_score_loss(y,p), "calibration_mean_error":float(np.mean(p)-np.mean(y)),
        "calibration_slope":float(opt.x[1]) if opt.success else np.nan}

def run(seeds, n_train, n_test):
    records=[]; stable=[]
    for regime, seed in product(REGIMES,seeds):
        scaler,km,temp,fitted,source_ari=fit_source(regime,seed,n_train)
        for j, shift in enumerate(SHIFTS):
            z,x0,y,g,oracle=simulate(regime,shift,n_test,seed+10000+1000*j)
            x=scaler.transform(x0); fs=make_features(z,x,km,temp)
            assert len(np.unique(y))==2
            preds={k:m.predict_proba(fs[k])[:,1] for k,m in fitted.items()}
            preds["oracle"]=oracle
            frozen=km.predict(x)
            # Independent test-domain clustering is ONLY for evaluation of agreement.
            target=KMeans(n_clusters=2,n_init=10,random_state=seed+20000+j).fit_predict(x)
            stable.append({"regime":regime,"seed":seed,"shift":shift,
                "source_bootstrap_ari":source_ari,"frozen_target_ari":adjusted_rand_score(frozen,target),
                "frozen_true_group_ari":adjusted_rand_score(frozen,g), "outcome_prevalence":float(np.mean(y))})
            for k in MODELS:
                assert np.all(np.isfinite(preds[k])) and len(preds[k])==len(y)
                records.append({"regime":regime,"seed":seed,"shift":shift,"model":k,
                    "n":len(y),"events":int(y.sum()),**score(y,preds[k])})
    return records,stable

def write_csv(path, rows):
    assert rows
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def summarise(records, stable):
    index={(r["regime"],r["shift"],r["seed"],r["model"]):r for r in records}
    seeds=sorted({r["seed"] for r in records})
    summaries=[]; contrasts=[]; stability=[]
    rng=np.random.default_rng(20261226)
    draws=rng.integers(0,len(seeds),(2000,len(seeds)))
    for regime,shift in product(REGIMES,SHIFTS):
        for model in MODELS:
            rows=[index[regime,shift,s,model] for s in seeds]
            agg={"regime":regime,"shift":shift,"model":model,"seeds":len(rows)}
            for k in METRICS:
                a=np.array([row[k] for row in rows]); agg[k+"_mean"]=float(np.nanmean(a));agg[k+"_sd"]=float(np.nanstd(a,ddof=1)) if len(a)>1 else 0.
            summaries.append(agg)
        for m1,m0 in CONTRASTS:
            for metric in ("auc","ap","brier"):
                v=np.array([index[regime,shift,s,m1][metric]-index[regime,shift,s,m0][metric] for s in seeds])
                # Bootstrap paired SEED means, not individual examples or clinical confidence intervals.
                ci=np.quantile(v[draws].mean(axis=1),[.025,.975])
                contrasts.append({"regime":regime,"shift":shift,"model1":m1,"model0":m0,
                    "metric":metric,"mean_delta":float(v.mean()),"seed_ci_low":float(ci[0]),
                    "seed_ci_high":float(ci[1]),"positive_seeds":int((v>0).sum()),"seeds":len(seeds)})
        rr=[r for r in stable if r["regime"]==regime and r["shift"]==shift]
        stability.append({"regime":regime,"shift":shift,"seeds":len(rr),
            **{k+"_mean":float(np.mean([r[k] for r in rr])) for k in
              ("source_bootstrap_ari","frozen_target_ari","frozen_true_group_ari","outcome_prevalence")}})
    return summaries,contrasts,stability

def self_test():
    # Fixed seed reproducibility and no dependence of latent outcomes on sensor-only shift.
    a=simulate("continuous","iid",500,99);b=simulate("continuous","iid",500,99)
    c=simulate("continuous","measurement",500,99)
    assert all(np.array_equal(x,y) for x,y in zip(a,b))
    assert np.array_equal(a[2],c[2]) and np.array_equal(a[4],c[4]) and not np.array_equal(a[1],c[1])
    # Exact invariance of group prevalence under sensor shift for identical seed.
    assert np.array_equal(a[3],c[3])
    # Every model gets a common test denominator (verified again after full run).

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--smoke",action="store_true",help="one seed, small n; do not interpret")
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=False)
    self_test()
    seeds=(4100,) if args.smoke else SEEDS
    ntr,nte=(400,300) if args.smoke else (2200,1600)
    with threadpool_limits(limits=1):
        records,stable=run(seeds,ntr,nte); sm,ct,st=summarise(records,stable)
    assert len(records)==len(REGIMES)*len(SHIFTS)*len(seeds)*len(MODELS)
    for r in records:
        assert r["n"]==nte
    for scenario in product(REGIMES,SHIFTS,seeds):
        group=[r for r in records if (r["regime"],r["shift"],r["seed"])==scenario]
        assert len(group)==len(MODELS) and len({(r["n"],r["events"]) for r in group})==1
    for name, data in (("seed_metrics.csv",records),("seed_stability.csv",stable),
                      ("metrics_summary.csv",sm),("paired_contrasts.csv",ct),("stability_summary.csv",st)):
        write_csv(args.out/name,data)
    manifest={"synthetic_only":True,"smoke":args.smoke,"seeds":list(seeds),
       "n_train":ntr,"n_test_each_shift":nte,"regimes":REGIMES,"shifts":SHIFTS,"models":MODELS,
       "versions":{"python":platform.python_version(),"numpy":np.__version__,
                   "scipy":scipy.__version__,"sklearn":sklearn.__version__},
       "record_count":len(records),"checks":"deterministic generation, measurement shift preserves simulated latent outcome; shared test denominator; output shape passed"}
    (args.out/"run_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    print(json.dumps(manifest,indent=2))
if __name__=="__main__":
    main()

