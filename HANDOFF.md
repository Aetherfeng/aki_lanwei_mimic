# Research restart / 可交接研究状态

Updated 2026-12-26. This public notebook contains only public research designs, synthetic code and simulation summaries. The private evidence ledger and original clinical material are intentionally not tracked. Do not perform a blanket repository add or distribute restricted material.

## Read in order
1. README and research/01-evidence-protocol.md: two-track research workflow and stop rules.
2. research/03-phenotype-stability-utility.md and experiments/h02/results.md: completed synthetic phenotype benchmark. Frozen implementation protocol commit 761e10e; reported output commit d67a53a. This is an explanatory benchmark, not an accepted publication claim.
3. experiments/h01/protocol.md and experiments/h01/results.md: completed synthetic crossed treatment/monitoring-policy audit. Frozen implementation protocol commit 7214457.
4. research/04-round2-collision-audit.md: reuse rather than duplicate existing temporal leakage tools.

## Reproduce without protected data
Use Python 3.11, NumPy 2.4.6, SciPy 1.17.1, scikit-learn 1.9.1, threadpoolctl (versions from manifests). From an authorized checkout:
```
python -B experiments/h02/benchmark.py --out experiments/h02/reproduced_run
python -B experiments/h01/benchmark.py --out experiments/h01/reproduced_run
```
The output path must not already exist. The outputs included in Git are aggregate synthetic metrics, and reproduce from the scripts without accessing any ICU database. Review manifests, compare outputs and confirm paired control invariants. Check the current HEAD and latest committed results before beginning new work; do not run the same experiment again just to expend usage.

## Next decision
Choose one concrete conference-worthy contribution by checking near-neighbor literature and actual differentiating value. H02 and H01 demonstrations alone are not enough to claim novelty. A promising follow-up is paired, genuinely independent evaluation of prediction representations (including both continuous covariates and cluster labels) and explicit adjudication of outcome/availability definitions. Any actual clinical reanalysis must take place only in a data-use-compliant authorized environment; share no restricted records, and verify the legal and institutional permission to disclose any real clinical aggregate result. If a small technical innovation does not survive a strong comparator or literature screen, archive the counterexample and pivot; do not mine endpoints or publish redundant studies.

The local-only project evidence ledger should remain available in the authorized original workspace for researcher review, not in this public repository.

## Stage 4 (2026-12-27)
See research/05-order-uncertainty-audit.md: direct prior work already addresses organ dysfunction order and recognizes measurement-frequency bias. Do not repeat that claim. A narrower candidate is the same-person monitoring perturbation and order-uncertainty audit, pending actual extraction feasibility. `python -B research/order_bounds.py` verifies the elementary binary-allocation risk-difference diagnostic by exhaustive enumeration, without clinical data. No clinical audit has yet run.

## Local recorded-detection audit (2026-12-27)
See research/06-detection-audit-runbook.md. The first prespecified feasibility contrast is renal–hepatic order, subject to source-definition verification. The paired deletion audit preserves the denominator and distinguishes strict-order flips from loss of detection. The unit tests use invented fixtures only; no clinical cohort has been analyzed. `cd research && python -B -m unittest -v test_detection_audit.py`.

## Direct phenotype-increment quality gate
See research/07-direct-phenotype-increment.md. Use frozen source fits and a common external denominator to compare continuous features with and without hard/soft phenotype representations. Private clinical evaluations are deliberately excluded from the public notebook.
