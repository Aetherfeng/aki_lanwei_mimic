# Evidence salvage and cross-study synthesis protocol

Version 0.1 · 2026-12-26 · planning, not empirical results

## Track A — independent small contributions

Treat each claim, rather than each previous project, as a unit of review. Extract cohort definition, estimand, temporal anchor, comparator, effect and uncertainty, independent validation status, and material limitations. Classify: reproducible method, association only, internally validated prediction, external validation, negative result, or unverified lead. Candidate technical contributions must pass four gates:

| Gate | Minimum evidence | Stop or revise if |
|---|---|---|
| Scientific independence | Distinct question and necessary outcome, not a fragment of one manuscript | Would duplicate or obscure the parent experiment |
| Correct implementation | Test time anchoring, leakage, units, risk-set eligibility and code/description alignment | A critical data field cannot be observed reliably |
| Added value | Compare against the strongest feasible simple rule or continuous predictor on identical patients | Gain is negligible, uncertain or purely a restatement of the input |
| Reproducibility | Frozen configuration; code and safe synthetic example; report uncertainty and limitations | Cannot independently reproduce or safely share methods |

Examples of reusable technical assets include time-aware laboratory pairing, explicit risk-set and denominator audits, matching device-mode and pressure measurements, and fair same-cohort comparisons of continuous versus categorical representation. These are candidate components, not claims that any one component is novel enough for a conference paper.

## Track B — integrate weaknesses into hypotheses

Code every failed or stalled claim by mechanism; multiple codes may apply. A failed result does not prove the presumed source of bias.

| Failure mechanism | Counter-explanation | Testable direction |
|---|---|---|
| Treatment changes a measured biomarker | Treatment-mediated change may mimic recovery | Timing before/after intervention; explicit competing events; negative controls |
| Unequal monitoring and missing follow-up | Propensity to be measured may predict outcome | Separate measurement process, observed value and outcome targets |
| Stable cluster without incremental value | Labels compress existing continuous information | Equal cohort, same predictors; compare flexible continuous baselines |
| Lack of treatment overlap | Sparse effective sample and indication differences | Positivity audit before effect estimation |
| Cross-site data semantics differ | Matching field labels is not matching clinical events | Harmonized eligibility and source-specific sensitivity report |
| Literature collision | A new cohort or clustering method alone may add little | Prior-work matrix; specify the actual unaddressed question |

Generate hypotheses from multiple lines, record competing hypotheses and predictions, and freeze the next test before retrieving its results. Historical datasets repeatedly examined during discovery are exploratory; independent lock-box or external evidence is needed before confirmation. Report all tests, positive and negative. Do not relabel post-hoc endpoints as prespecified.

## Decision and handoff

For each claim, assign GO (identified contribution plus a feasible independent test), HOLD (one named unresolved gate), or STOP (specific reason). GO is permission for a bounded test, not evidence of publication merit. Track the next action, source reference, configuration, expected output and stop condition in an evidence ledger. Keep private source references and restricted content in the authorized local environment. Never publish small-cell output or patient-derived files without privacy and data-use review.

