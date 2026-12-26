# Candidate H01: observation-process shift and clinical prediction

2026-12-26 · exploratory hypothesis · no experiment run and no claim of novelty

## Preliminary collision audit

The fact that missingness and measurement times carry health information is established, not a new discovery. Prior work quantifies predictive information in test orders and test times ([Agniel et al., BMJ 2018](https://pubmed.ncbi.nlm.nih.gov/29712648/)), evaluates missingness indicators in ICU mortality models ([2019 ICU study](https://pubmed.ncbi.nlm.nih.gov/30622091/)), compares informative-missingness methods ([Sun et al., 2024](https://doi.org/10.1186/s12911-024-02612-1)), and examines critical-care outcomes across tasks and settings ([2021 missingness features study](https://pubmed.ncbi.nlm.nih.gov/34889756/)). Transportability of a missingness mechanism has already been highlighted with synthetic examples ([2020 discussion](https://pubmed.ncbi.nlm.nih.gov/32699824/)); and ICU imputation benchmarks under realistic masking scenarios also exist ([2026 study](https://pubmed.ncbi.nlm.nih.gov/41667568/)). This shortlist is not a systematic review.

**Decision: STOP the generic claim that missingness is informative or that adding a mask improves AUROC.** These are established. HOLD a narrower candidate about a reproducible evaluation procedure that distinguishes changes in ordering policy from changes in measured physiology and explicitly separates recorded recovery from latent recovery. No claim that the narrower idea is novel yet.

## Candidate technical test

Start with a synthetic process where an unobserved severity state evolves, measurements are selectively requested under a configurable policy, and treatment/exit can change or censor both a measured marker and its subsequent observation. Simulated people are fictitious and not derived from real clinical records. Freeze all simulated generating assumptions and train/test seeds. Compare matched models with (A) baseline variables, (B) observable biomarker values only, (C) observation counts/times/masks only, (D) both. Separate prediction of a measurement being recorded, a recorded event, and a known latent simulated event; the latter is available only in simulation. Do not claim it is identifiable from clinical EHRs.

Evaluate three intentionally distinct shifts: change only the observation process conditional on severity, change the severity mix without changing observation policy, and change both. Include a nonselective observation scenario as a control. Test AUROC, AUPRC, Brier score and calibration, reporting paired uncertainty across seeds. On clinical evaluation only after data-governance review, use an explicitly eligible landmark risk set, matched pre-landmark feature availability, comparable outcome definitions, and a truly held-out environment. An observed association with testing frequency is not causal evidence about clinicians' decision making.

## Acceptance and stop conditions

1. The synthetic benchmark must reproduce its own known ground truth and reject leakage or future observation times.
2. If a simple mask/count model is sufficient, stop developing a more complicated method unless it answers a different predeclared scientific question.
3. If a nearest-neighbor paper already evaluates the same separation of observation policy, event ascertainment and latent outcome, stop or revise the research question before clinical experiments.
4. No external claim without a feasible independent validation design. Negative benchmark findings remain informative and must be documented.

Next: verify more direct literature on observation-policy shift and ascertainment; only then implement a bounded synthetic benchmark with locked comparator definitions. No restricted patient data is needed for this initial stage.

