# H02 synthetic pilot: locked analysis specification

2026-12-26. Exploratory simulation protocol; fixed before scoring the full pilot. Purpose: evaluate the distinct concepts of cluster agreement, predictive retention, and incremental value, not demonstrate novelty or clinical effectiveness.

- 3 regimes (continuous risk, true discrete latent risk, stable outcome-unrelated grouping); 4 target conditions (IID, group prevalence, sensor/measurement domain shift without changing latent outcomes, and conditional outcome-law shift). All are fictional; parameters are not fitted to clinical records.
- 12 seeds 4100–4111; 2,200 source observations and 1,600 independent test observations per target condition. Source standardization, clustering (fixed k=2), classifier fitting and transformation learned on source only. Independent target clustering is evaluation-only for ARI, never used to fit predictive models.
- Models: common baseline; continuous and hard-cluster-only (both with baseline); soft-distance representation; continuous + hard or soft; equal-capacity fixed-complexity nonlinear continuous vs nonlinear + hard; oracle probability as a simulation reference. Equal test denominators across all models; no use of outcome to choose clustering.
- Endpoints: AUROC, average precision, Brier, mean probability minus observed prevalence, calibration slope (diagnostic only). Direct paired contrasts and empirical paired bootstrap of seed-level means (2000 replicates, fixed seed) quantify simulation variability, not clinical confidence.
- Reproducibility: retain raw aggregate seed-level metrics, source/bootstrap and frozen/target and true-group ARI and exact versions/seeds. Smoke run solely for verifying implementation, not interpreted.
- Acceptance: demonstrate whether high unsupervised agreement can coexist with low predictive retention when clusters track nuisance; assess if labels improve restricted models versus information-equivalent continuous model; if no measurable insight beyond standard comparisons, do not propose a novel clinical method. Do not cherry-pick transition conditions.
- Limits: illustrative DGPs and one choice of k, fixed models, no basis to infer clinical efficacy or universal behavior, and no evidence of paper novelty. A broader study would require more generating mechanisms, tuning/fair budget and independent real data under approved controls.

