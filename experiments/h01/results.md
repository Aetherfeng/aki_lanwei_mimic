# H01 v0.1: coupled treatment/measurement-policy pilot results

2026-12-26. All synthetic. Frozen protocol and implementation commit 7214457. Full run completed: 16 independent seeds, 3 regimes/controls, four paired policy worlds, 3,600 source and 3,000 paired target examples per seed/control. 192 world summaries, 3,072 model-policy metric rows and 252 factorial contrasts. No clinical data or patient-derived parameters were used. Exact read-only monitoring invariance, zero-effect and equal-capture checks passed under common random numbers; all calibration slopes finite. See v01_results.

## Main result: event recording and true simulated event incidence can reverse direction under joint shifts

| Treatment policy | Monitoring policy | Treated % | Captured % | True simulated incidence % | Recorded positive % | Missed positive % |
|---|---|---:|---:|---:|---:|---:|
| T0 | M0 (reference) | 31.83 | 33.67 | 28.70 | 15.99 | 12.70 |
| T1 | M0 | 63.37 | 34.77 | 22.80 | 13.55 | 9.25 |
| T0 | M1 | 31.83 | 68.24 | 28.70 | 24.62 | 4.07 |
| T1 | M1 | 63.37 | 69.53 | 22.80 | 19.85 | 2.95 |

Treatment-only reduced true incidence by 5.90 percentage points (paired seed bootstrap interval -6.13 to -5.68); recorded incidence fell by 2.45 pp (-2.65 to -2.24). Read-only monitoring-only changed true incidence by exactly zero while increasing recorded incidence by 8.63 pp (8.34 to 8.88). In the joint shift, true incidence fell 5.90 pp but recorded incidence increased 3.86 pp (3.56 to 4.15). The recorded-rate interaction (both minus the two single-factor changes) was -2.32 pp (-2.47 to -2.15), whereas the latent-rate interaction was zero by construction. These are synthetic factorial contrasts on the rate scale, not biological or clinical causal interaction evidence.

## Controls clarify the mechanism

- Zero treatment effect: true event incidence remained 35.55% in every world, but treatment-only changed recorded incidence from 20.46% to 21.52%, because capture could depend on treatment.
- Equal capture: capture was 64.92% in every world and no monitoring shift affected event recording. Recorded incidence moved in the same direction as latent incidence under the change in treatment. This removes the constructed reversal mechanism.
- These controls distinguish observation from physiological effects in the DGP. The result is expected given the chosen illustrative mechanism; it is not an estimate of how often reversal happens in real ICUs.

## Frozen reference model metrics

For the combined-feature model fitted to recorded events, mean prediction was 15.54% in every world (paired baseline features, frozen model). Its recorded-outcome AUC and Brier changed from .7289/.1214 at T0M0 to .7063/.1463 at T1M1, and recorded mean calibration error changed from -.0046 to -.0431. In contrast, evaluating the same scores against latent events gave Brier .2039 at T0M0 and .1661 at T1M1. This contrast is not a model improvement: the outcome definition and event rates differ. At reference, the score underestimates latent risk by about 13.16 pp; in the joint world by 7.26 pp. That is a change of mismatch under a known simulated truth, not evidence of identifiable latent risk from EHR.

The full tables include all four pre-index feature ablations, capture prediction, recorded-event prediction, a simulation-only reference trained on latent events, all calibration and discrimination metrics, and paired decomposition for the combined feature models. Measurement-only changes the recorded-outcome Brier by +.0550 even though latent outcomes are identical. The label choice and policy under evaluation must travel together.

## Decision and next research test

**PASS as a synthetic stress test, HOLD as a standalone conference/publication claim.** Observability bias (Yan et al. https://doi.org/10.1093/jamia/ocac019), measured kidney function in routine care (Carrero et al. https://doi.org/10.1016/j.kint.2022.09.020), and prediction under treatment policies (van Geloven et al. https://doi.org/10.1007/s10654-020-00636-1) are prior work. The paired crossed-control recipe is useful to falsify simplistic interpretations but does not yet establish novelty. A new contribution requires comparison with directly relevant published methods and a distinct measurable diagnostic or algorithm. If none emerges, retain as a reproducible counterexample and stop standalone paper work. A feedback mechanism where earlier measurements influence treatment is a separate optional research question; do not silently modify this read-only control to create more dramatic outputs.

Intervals here are paired bootstrap of seed means under fixed synthetic assumptions, not clinical uncertainty, treatment effectiveness or real-world calibration guarantees.

