# Reporting checklist: honest fit

Prepared 9 December 2026 by an AI agent (Claude). Not independently reviewed.

**No published checklist fits this design.** The study is a software-validation and re-analysis of existing aggregate data that corrects the author's own published work. REMARK (tumour-marker prognostic studies) and TRIPOD (prediction models) do not apply and were not used. The two closest are:

1. Murad and Wang, reporting meta-epidemiological methodology research (Evid Based Med 2017, doi:10.1136/ebmed-2017-110713) - topics, not a formal checklist.
2. STROBE (doi:10.1016/S0140-6736(07)61602-X) - observational studies; items on participants, exposures and bias in recruitment do not apply, items on data sources, variables, statistical methods, results and limitations do.

The table states each applicable item, where it is in `manuscript.md`, and whether it is met. "Partly" and "No" are real.

| Item | Where | Met? |
|---|---|---|
| Title/abstract state design (re-analysis, correction) | Title; Abstract | Yes |
| Rationale | Introduction | Yes |
| Objectives | Introduction, last paragraph | Yes |
| Protocol / plan registered, timing | Methods: Design and reporting | No: none registered; timeline from commit dates and file times, with fixed and post hoc parts listed (Round 3); comparisons chosen after the fault was found (stated) |
| Data source, access, licence | Methods: Corpus; Limitations | Partly: provenance and licence are [OWNER TO CONFIRM] |
| Variables and definitions (type, grouping, tiers) | Methods | Yes |
| Data sources / measurement: how types and estimates were assessed | Methods: validation | Yes |
| Bias (analyst bias; old results known beforehand) | Methods; Limitations: Timing | Partly: stated, not removable |
| Study size / denominators and what was excluded | Results: denominators; Limitations | Yes |
| Statistical methods, clustering | Methods | Yes |
| Sensitivity analyses | Results: each fault alone; single overall estimate | Yes |
| Software and versions | Methods: Software | Partly: R 4.6.0 and metafor 5.0.1 stated; Python 3.13 stated; pandas, numpy and scipy versions not stated |
| Checks of calculations | Results: validation; re-implementation; Table 6 | Partly: re-implementation and re-fit by AI systems; number check by script (code/12_verify_numbers.py); no human check |
| Sensitivity to estimator, floor, number of studies, versions | Results: Table 6; Limitations | Yes (added in Round 3, post hoc) |
| Results with uncertainty | Results; Tables | Yes (review-cluster resampling for the headline; subgroup intervals ignore clustering and say so) |
| Published-versus-corrected comparison for every figure that moves | Tables 3 and 5 | Partly: first-article by-k, by-type figures come from the owner's notes; not compared with the published article text |
| Limitations | Limitations | Yes |
| Interpretation within limits | Discussion | Yes |
| Funding, interests, ethics, data and code availability | Declarations | Placeholders: all [OWNER TO CONFIRM] |
| AI use | Declarations | Yes |
| Not recomputed items listed | Tables 3, 5; Limitations | Yes |
