# Direct incremental value of phenotype representations
A reusable evaluation protocol, not a clinical outcome or novelty claim.

## Question
Does a fitted phenotype representation improve held-out prediction over the continuous inputs used to construct it? Hard labels, centroid distances and posterior memberships are deterministic transforms of those inputs, not newly measured information. Their potential benefit is representation/regularization at finite sample size.

1. Freeze source and external cohorts, feature definitions, transforms, outcome and subject linkage before comparing models. Fit scalers, cluster model and outcome models only in source. Do not use target outcomes/labels to choose a structure. Verify exported source-fitted assignments against archived labels; if reproducing old results, independently verify the original frozen A/B/C predictions before adding new contrasts.
2. Compare on identical rows: A = base; B = A + continuous cluster inputs; C = A + hard labels; BC = B + hard labels; BS = B + soft representation (distance-to-frozen-centroids or frozen posterior probabilities). The primary comparison is BC vs B, not C vs A. BS vs B is a predeclared secondary contrast. Report outcome metrics rather than treating structural stability as utility.
3. Use matched source-trained linear predictors and a predeclared nonlinear comparator, identical training budget and tuning rules. Compare paired AUROC and Brier differences on one external denominator; resample at the appropriate patient or site unit. A change in Brier must not be confused with discrimination. Document prior external-cohort reuse, which is not prospective/untouched validation.
4. Define a practically meaningful improvement and an uncertainty criterion before seeing results. Do not select a phenotype or outcome simply because one contrast is favorable. Passing an exploratory screen triggers a truly independent evaluation; failing it archives the representation as descriptive, not a new prediction model.

Related: research/03-phenotype-stability-utility.md, experiments/h02/protocol.md, research/04-round2-collision-audit.md. This protocol is safe to reproduce with entirely synthetic examples; real cohort files, labels, predictions, aggregate results and local derivations remain subject to the applicable data-use and disclosure rules.
