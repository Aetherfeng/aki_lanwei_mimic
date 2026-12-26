# ICU research asset reuse / ICU 科研资产再开发

Status: exploratory research notebook, initialized 2026-12-26. This repository contains public-safe research designs and reproducible, synthetic-only examples. It does not contain clinical records, restricted datasets, extracted patient-level features, or unpublished patient-derived results.

## Goals

1. Recover useful, independently testable methods and negative-result lessons from prior exploratory studies, without fragmenting one study into redundant publications.
2. Synthesize recurring methodological weaknesses into new hypotheses, test them against strong simple baselines, and record a decision even when the hypothesis fails.

## Work log

- [2026-12-26: evidence and decision protocol](research/01-evidence-protocol.md)
- [2026-12-26: observation-process shift hypothesis, literature and initial design](research/02-observation-process-shift.md)
- [Blank evidence ledger](templates/evidence-ledger.csv)

The research hypotheses are provisional; no clinical performance or novelty claim is made here. Reassess before posting any analysis and retain all negative results. Follow the applicable data-access agreements; in particular see [PhysioNet guidance on MIMIC data and online services](https://physionet.org/news/post/llm-responsible-use/). Do not upload patient-level data, text, derived restricted data, secrets, or unreviewed clinical results. This project is not a clinical decision support system.


- [2026-12-26: phenotype stability vs predictive utility benchmark design](research/03-phenotype-stability-utility.md)

- [H02 synthetic-only benchmark and completed pilot](experiments/h02/results.md)
- [Round 2 literature collision update](research/04-round2-collision-audit.md)

- [H01 synthetic-only paired policy experiment](experiments/h01/results.md)
- [Research restart / handoff](HANDOFF.md)
