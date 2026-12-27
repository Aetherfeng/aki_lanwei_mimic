# Auditing measurement provenance and eligibility-definition sensitivity

This is a generic, non-clinical methods protocol. It contains no restricted clinical results, source cohort membership, patient-level data, or model weights.

## A. Measurement provenance of paired channels

Freeze the study population, anchor, observation window, validity ranges, and denominator before searching alternate labels. Record separate gates: raw channel present, numeric/valid value, paired on the original clock, repeated pairing, both halves covered, and landmark-eligible unique subject. Do not replace one physiologic construct with another merely to regain sample size.

For eICU respiratory charting, the public [demo schema/example](https://physionet.org/content/eicu-crd-demo/2.0.1/respiratoryCharting.csv.gz) illustrates that plateau and PEEP can be charted in different source categories at the same offset. A same-category join is therefore not a valid universal requirement. Audit exact-offset pairing across categories first; compare a bounded backward join separately. Check duplicate/discordant values and source-priority rules; keep documented mode, treatment documentation, and true passive ventilation distinct. A charted treatment code is not proof of a contemporaneous setting, and a mode label does not establish absence of spontaneous effort. See [published source-specific pressure extraction example](https://pmc.ncbi.nlm.nih.gov/articles/PMC12313249/) and its [public code](https://github.com/AartikSarma/PBWvsFVC).

Report coverage by site as well as patient and event; do not conflate a broad pressure proxy with the primary physiological definition. A coverage failure is evidence against transporting the original measurement definition, not against a treatment or mechanism.

## B. Separate two changes that occur together

For fixed source records with explicit eligibility status, define an outcome contrast R (e.g. risk in class C minus risk in class B) and two independent operations:
- S: a prespecified selection rule based on recorded event evidence.
- L: a prespecified change of label definition, e.g. minimum relative change threshold.

Evaluate all four cells R00 (original records and labels), R10 (selected, original labels), R01 (original records, revised labels), R11 (selected, revised labels). Keep event timing and uncertainty explicit; absent documentation is not verified event absence.

Report the two operation paths, R10−R00 and R11−R10 versus R01−R00 and R11−R01. For descriptive allocation only, average each operation's two marginal contrasts:
- selection = ((R10−R00)+(R11−R01))/2
- labeling = ((R01−R00)+(R11−R10))/2
- interaction = R11−R10−R01+R00

Selection plus labeling equals the total contrast change R11−R00. Neither component is a causal effect. Use a paired resampling scheme with the same unit weights across all four cells (subjects within a source or site clusters in a multisite source); do not treat four estimates as independent. Undefined cells or too few supported resamples invalidate the decomposition.

If a treatment-aware label requires measurements before a documented treatment, enforce the original follow-up window and strictly pre-recorded-treatment observations. First quantify how many records have both measurements and a valid baseline. Preserve unknown and unclassifiable records; report full-to-common-support selection separately. On common support only, repeat the four-cell audit. Do not substitute a shorter biological interval or infer untreated trajectories from post-treatment results.

Related work: [KRT coding and staging](https://doi.org/10.1186/s12882-026-05356-4), [ADQI renal recovery framework](https://doi.org/10.1038/nrneph.2017.2). This protocol is an audit/checklist, not a standalone claim of novelty or a clinical decision rule.

## C. Decision gates

A definition is not rescued merely by increasing sample size. If a proxy widens eligibility at the cost of construct or timestamp certainty, report it as sensitivity only. If outcome contrast changes across definitions or databases without robust support, do not promote a favorable cell into the primary result. Preserve the fixed-denominator audit, code and negative decision locally; publish only approved, non-restricted artifacts.
