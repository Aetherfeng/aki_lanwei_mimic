# Round 2 literature collision update (2026-12-26)

## Phenotype utility
- [The Conundrum of Identifying Meaningful Clinical Clusters in Unsupervised Machine Learning Studies](https://doi.org/10.1016/j.jaccao.2026.11.006): explicitly distinguishes reproduction of cluster assignments from prognostic validation and recommends comparison with continuous representations.
- [Cluster separation outperforms other metrics in validating multimorbidity patterns: statistical simulation study](https://pubmed.ncbi.nlm.nih.gov/41796760/): compares separation, stability and outcome association against predefined simulated clusters. This directly narrows the space for a new generic validation benchmark.
- [Temporal Phenotyping using Deep Predictive Clustering of Disease Progression](https://proceedings.mlr.press/v119/lee20h.html): predicts outcomes using learned discrete representations, illustrating another necessary comparator if claiming improved outcome-driven phenotyping.

Decision: prior evidence already covers the broad gap between clustering and prediction. Retain the synthetic pilot as a diagnostic artifact rather than declare novelty. A new empirical research question would need a precise difference, a fair direct comparison, and independent evidence.

## Clinical timing/availability and leakage audit
- [icu-leakage-check v2.1.0](https://pypi.org/project/icu-leakage-check/2.1.0/) (package documentation, released December 2026; associated manuscript stated to be under review) already describes a multi-dataset timing registry and provenance/cohort/label checks, plus an injected leakage suite for MIMIC-IV and eICU. This is a direct competitor to a generic automated timestamp/leakage checker.
- [MIT-LCP MIMIC-IV times documentation](https://github.com/MIT-LCP/mimic-iv-website/blob/master/content/basics/times.md) defines the time semantics.
- [EHR extraction/preparation tutorial](https://www.jmir.org/2025/1/e73987/) and [framework for label leakage](https://pubmed.ncbi.nlm.nih.gov/37669138/) cover careful temporal data construction and prediction context.

Decision: STOP building a duplicate generic temporal leakage tool. HOLD a distinct hypothesis about **treatment intervention changing the meaning of observed biomarker recovery and target ascertainment** across disease settings, not merely detection of future timestamps. First compare with existing label-ascertainment checks and target-trial design literature; do not assume originality. No installation or clinical data processing has been done.

These records are provisional literature leads, not a complete systematic search.

