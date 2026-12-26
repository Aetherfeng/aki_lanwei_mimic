# Candidate H02: phenotype reproducibility is not predictive utility

2026-12-26 · exploratory design; no clinical results in this public file

A stable patient grouping may aid description but lose information when used as a replacement for the measured continuous features. Conversely, a cluster feature may help a restricted predictor approximate nonlinear structure. These are different questions. The comparison between cluster labels and original values is insufficient to determine whether the labels add value to a model that already has those values.

## Literature collision boundary
- [Can Cluster-Boosted Regression Improve Prediction of Death and Length of Stay in the ICU?](https://pubmed.ncbi.nlm.nih.gov/26863684/) compared cluster summaries and prediction.
- [Hybrid phenotype-guided modeling across algorithm–feature regimes](https://doi.org/10.1038/s41598-025-34385-6) directly evaluates models with and without cluster membership under different feature sets.
- [Phenotyping ICU patients from EHR data](https://pubmed.ncbi.nlm.nih.gov/37984547/) studies continuous and discrete physiological phenotypes.

Consequently a single comparison of outcome prediction with versus without clusters is not novel. The narrower research candidate is an auditable, equal-information benchmark that jointly measures stability and direct predictive retention or gain across controlled data-generating mechanisms, with explicit stopping criteria. Novelty still needs a more complete search.

## Synthetic benchmark proposal
1. Three prespecified regimes: risk follows a continuous gradient; risk follows true latent groups; clusters are driven by a stable nuisance variable unrelated to risk.
2. Separate source and target samples. Shift nuisance prevalence and predictor relationships independently. Use multiple seeds; no real patient-derived parameters.
3. Learn standardization, clustering and models only in source training sets; no target outcomes influence fitting or choices. Compare a common baseline; continuous linear and flexible models; cluster labels alone with baseline; continuous + hard cluster label; continuous + soft assignment; fair rule baseline.
4. Assess ARI under resampling/source-to-target alignment, AUROC/AUPRC, Brier, calibration, paired differences; report outcomes separately for each data-generating regime. Bootstrap or seed-level intervals; don't treat simulated subjects and independent data-generating replicates as equivalent.
5. Stop if the proposed diagnostic offers no measurable value beyond standard direct model comparisons, or if literature identifies the same complete benchmark.

Health-data use and disclosure require separate review. The benchmark initially requires only synthetic records, so no credentialed data or private study results should be placed here.

