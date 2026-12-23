# Supplement

Risk ratio or risk difference? A meta-epidemiological study of how often statistical significance depends on the measure in 2,877 re-pooled Cochrane analyses.

## Table S1. Deviations from the written plan and additions to it

| Item | Plan | What was done |
|---|---|---|
| REML convergence | metafor REML; check against own REML to 1e-6 | The check failed at the software's default threshold. All analyses were fitted with a 1e-10 threshold started from a grid search; relative to the default, 12 RD and 0 RR verdicts changed; primary disagreement 11.1% to 10.9%. |
| Own-code check | Random 300 analyses | Replaced by a second program over every eligible analysis (Table S6). |
| Simulation clipping | Treated risk at most 0.99 (common RR); 0.001 to 0.999 (common RD) | An initial run clipped to 0 and 1 and was incomplete. The reported results use the planned limits. |
| Threshold sensitivity | RD 0.01 or 0.05; RR 0.90 to 1.11 | Run as two combinations (RD 0.01 with RR 0.90 to 1.11; RD 0.05 with RR 0.80 to 1.25), not all crossings. |
| Simulation benchmark | 1,500 analyses, 100 replicates, pooled estimate as truth | Run as planned (Table S4a). Post hoc: all 2,877 analyses, 40 replicates, smoothed control risks, effects also multiplied by 0.8, 0.7 and 0.6 (Table S4b). The planned run could not give an event to a study with no control events under a common RR. |
| Negative control: RR of non-events against RD | Planned | Reported as planned (Table S5). |
| Heterogeneity by measure; RD against RR z statistics | Planned | Reported as planned, in this supplement. |
| Human check of 40 analyses | Planned, not awaited | Not done. The rule for judging agreement was written on 17 December 2026, before any completed sheet existed, and is released with the code. |
| Added after results (post hoc) | - | Inverse-variance fixed-effect pooling; comparisons between analytic choices other than the two planned negative controls (Table S5); paired observed minus simulated difference; signal-matched simulation; direction disagreement by significance; margin from the significance limit; after review of a draft, Mantel-Haenszel random effects, rarer against commoner outcome, difference in I-squared, and the lowest-spread difference (Table S8); later, one copy of each set of exact copies (Table S9) and planted between-study variation as a positive control for the simulations (Table S10). |
| Expectation not met | Disagreement would rise with spread of control risk and with heterogeneity | It did not (Table S3). |
| Expectation not met | Direction agreement near 100% outside sparse data; otherwise investigate a data fault | Direction differed in 4.2% of analyses with no zero cell. Investigated: the second program reproduces it, and it is absent under Mantel-Haenszel fixed-effect pooling, so it comes from inverse-variance weighting. |
| Expectation not met | Large disagreement when all control risks are below 0.02 | 8.7% in that group. |

## Table S2. Planned sensitivity analyses (percentage, 95% interval from 500 review resamples)

| Analysis | n | Opposite direction | One significant, one not | Importance verdicts differ |
|---|---|---|---|---|
| Primary | 2877 | 6.6 (5.5 to 7.7) | 10.9 (9.2 to 12.5) | 31.3 (28.0 to 34.7) |
| Hartung-Knapp, no floor | 2877 | 6.6 (5.4 to 7.7) | 13.3 (11.1 to 15.5) | 31.3 (28.4 to 34.6) |
| DerSimonian-Laird | 2877 | 6.8 (5.7 to 8.1) | 10.7 (9.0 to 12.2) | 30.8 (27.7 to 33.7) |
| Mantel-Haenszel fixed effect | 2851 | 0.0 (0.0 to 0.0) | 0.5 (0.3 to 0.8) | 29.3 (26.2 to 32.8) |
| All analyses, no subgroup or duplicate rule | 4933 | 7.0 (5.9 to 7.9) | 9.8 (8.4 to 11.4) | 31.3 (29.0 to 33.7) |
| RD keeps double-zero studies | 2877 | 6.9 (5.6 to 7.9) | 11.1 (9.4 to 12.7) | 32.9 (29.6 to 36.3) |
| Only studies without zero cells | 2453 | 5.8 (4.5 to 7.2) | 10.5 (8.0 to 12.9) | 30.6 (27.2 to 33.9) |
| At least 10 studies | 670 | 6.6 (3.7 to 9.3) | 9.4 (4.7 to 13.4) | 26.9 (19.2 to 33.3) |
| Importance: RD 0.01, RR 0.90 to 1.11 | 2877 | 6.6 (5.3 to 7.7) | 10.9 (9.0 to 12.5) | 27.4 (23.7 to 31.1) |
| Importance: RD 0.05, RR 0.80 to 1.25 | 2877 | 6.6 (5.4 to 7.7) | 10.9 (9.2 to 12.5) | 31.5 (27.0 to 35.4) |
| 1% significance level | 2877 | 6.6 (5.6 to 7.7) | 9.7 (7.4 to 11.8) | 31.3 (28.0 to 34.7) |
| Latest version of each review | 2867 | 6.6 (5.4 to 7.6) | 11.0 (9.0 to 12.7) | 31.4 (28.2 to 34.5) |

Intervals can differ in the last digit between tables because each script draws its own resamples. This applies to the primary row here (500 resamples), in Table S5 (2,000) and in Tables 1 and 2 of the article (2,000), and to the Mantel-Haenszel fixed-effect row here compared with Table 2 and Table S5.

## Table S3. Primary outcomes by subgroup (percentage, 95% interval)

| Characteristic | Level | n | Opposite direction | One significant, one not | Importance verdicts differ |
|---|---|---|---|---|---|
| Spread (SD) of control risk | <=0.05 | 900 | 7.7 (5.5 to 10.7) | 11.1 (8.0 to 13.8) | 34.2 (28.7 to 39.2) |
| Spread (SD) of control risk | 0.05-0.10 | 677 | 7.5 (4.7 to 10.1) | 8.0 (5.6 to 10.0) | 25.6 (21.0 to 29.9) |
| Spread (SD) of control risk | >0.10 | 1300 | 5.4 (3.3 to 7.7) | 12.3 (9.6 to 15.0) | 32.3 (28.3 to 36.1) |
| Mean control risk | <=0.05 | 821 | 10.2 (7.7 to 13.4) | 11.4 (8.1 to 14.2) | 39.6 (33.5 to 46.1) |
| Mean control risk | 0.05-0.20 | 1082 | 7.9 (5.7 to 10.1) | 11.3 (8.2 to 13.6) | 19.1 (15.7 to 22.2) |
| Mean control risk | >0.20 | 974 | 2.2 (1.3 to 3.1) | 10.1 (7.5 to 12.7) | 37.9 (32.9 to 42.6) |
| Number of studies | 3-4 | 1243 | 7.2 (5.3 to 9.3) | 10.9 (8.8 to 12.9) | 31.2 (27.7 to 35.1) |
| Number of studies | 5-9 | 964 | 5.8 (4.2 to 7.7) | 12.0 (8.9 to 15.1) | 34.5 (30.8 to 38.4) |
| Number of studies | 10-19 | 505 | 5.1 (2.6 to 8.8) | 11.7 (6.2 to 17.5) | 25.5 (19.7 to 31.0) |
| Number of studies | >=20 | 165 | 10.9 (3.0 to 17.6) | 2.4 (0.6 to 5.6) | 30.9 (13.8 to 46.8) |
| I-squared of the RR, % | <=25 | 1757 | 8.7 (6.9 to 10.5) | 11.2 (8.5 to 14.2) | 31.8 (28.6 to 34.8) |
| I-squared of the RR, % | 25-75 | 837 | 2.7 (1.5 to 3.8) | 11.5 (8.8 to 14.5) | 32.6 (28.1 to 38.1) |
| I-squared of the RR, % | >75 | 283 | 5.3 (1.9 to 9.5) | 7.4 (4.1 to 10.5) | 24.4 (16.6 to 33.5) |
| All control risks below 0.02 | no | 2751 | 6.7 (5.3 to 7.9) | 11.0 (9.2 to 12.6) | 30.6 (27.7 to 34.1) |
| All control risks below 0.02 | yes | 126 | 4.8 (1.7 to 8.9) | 8.7 (3.4 to 14.3) | 46.0 (34.7 to 57.7) |
| Any zero cell | no | 1408 | 4.2 (2.8 to 5.9) | 10.3 (8.6 to 12.3) | 32.7 (29.3 to 36.9) |
| Any zero cell | yes | 1469 | 8.9 (6.7 to 10.6) | 11.5 (8.9 to 14.0) | 30.0 (25.6 to 34.4) |
| Total events | <=20 | 248 | 14.1 (8.7 to 20.0) | 4.0 (1.0 to 7.4) | 46.4 (38.3 to 53.7) |
| Total events | 21-100 | 755 | 7.4 (5.6 to 9.9) | 12.1 (8.5 to 16.2) | 27.7 (23.6 to 31.3) |
| Total events | 101-500 | 1131 | 5.7 (3.6 to 7.8) | 12.5 (9.7 to 15.1) | 30.5 (26.0 to 35.1) |
| Total events | >500 | 743 | 4.6 (2.1 to 7.2) | 9.7 (6.2 to 13.3) | 31.2 (24.7 to 39.1) |

Ranges such as 0.05-0.10 include the upper limit and exclude the lower.

## Table S4a. Planned simulation benchmark, 1,500 sampled analyses (means over analyses)

| Data | Analyses | Opposite direction, % | One significant, one not, % | Importance differs, % | RR significant, % | RD significant, % |
|---|---|---|---|---|---|---|
| Observed | 1500 | 7.1 | 10.9 | 31.3 | 36.1 | 32.1 |
| No effect | 1385 | 15.5 | 3.5 | 25.4 | 3.1 | 3.5 |
| One common RD | 1496 | 6.6 | 12.6 | 31.0 | 38.7 | 46.0 |
| One common RR | 1387 | 6.0 | 12.5 | 31.4 | 47.4 | 40.2 |

Each analysis had up to 100 replicates (median 100); replicates with fewer than three informative studies were discarded, and analyses with none left were dropped from that scenario.

## Table S4b. Post hoc simulation on all 2,877 analyses (means over analyses)

| Data | Effect multiplied by | Analyses | RR significant, % | RD significant, % | Opposite direction, % | Importance differs, % | One significant, one not, % | Share of those significant on either that are significant on one only, % | Observed minus simulated, points (95% interval) |
|---|---|---|---|---|---|---|---|---|---|
| Observed | - | 2877 | 37.0 | 33.0 | 6.6 | 31.3 | 10.9 | 27.0 | - |
| No effect | - | 2877 | 3.1 | 3.4 | 15.5 | 26.4 | 3.5 | 69.9 | 7.4 (5.7 to 9.0) |
| One common RR | 1.0 | 2877 | 47.0 | 39.2 | 6.2 | 30.8 | 13.1 | 26.4 | -2.2 (-3.5 to -0.6) |
| One common RD | 1.0 | 2877 | 39.3 | 46.7 | 6.5 | 30.6 | 12.4 | 25.2 | -1.5 (-2.9 to 0.0) |
| One common RR | 0.8 | 2877 | 40.9 | 33.9 | 7.0 | 32.2 | 12.6 | 28.9 | -1.7 (-3.1 to -0.2) |
| One common RD | 0.8 | 2877 | 34.1 | 41.0 | 7.3 | 32.2 | 11.8 | 27.2 | -0.9 (-2.3 to 0.6) |
| One common RR | 0.7 | 2877 | 37.4 | 30.8 | 7.5 | 33.5 | 12.1 | 30.1 | -1.2 (-2.6 to 0.4) |
| One common RD | 0.7 | 2877 | 31.1 | 37.9 | 7.8 | 32.8 | 11.7 | 28.9 | -0.7 (-2.2 to 0.8) |
| One common RR | 0.6 | 2877 | 33.3 | 27.3 | 8.3 | 33.7 | 11.7 | 32.3 | -0.7 (-2.2 to 0.8) |
| One common RD | 0.6 | 2877 | 27.9 | 34.1 | 8.5 | 33.3 | 11.1 | 30.3 | -0.2 (-1.7 to 1.4) |

40 replicates per analysis. Control-group risk set to (events + 0.5)/(participants + 1). The factor 0.7 matches the observed frequency of significance best.

## Table S5. Planned and post hoc comparisons on the same analyses

| Comparison | Status | Analyses | Verdicts differ, % (95% interval) | Number |
|---|---|---|---|---|
| RR vs RD, Mantel-Haenszel fixed effect | planned | 2851 | 0.5 (0.2 to 0.8) | 14 |
| RR vs RD, inverse-variance fixed effect | post hoc | 2877 | 10.4 (8.7 to 12.1) | 300 |
| RR vs RD, DerSimonian-Laird random effects | planned | 2877 | 10.7 (9.1 to 12.2) | 308 |
| RR vs RD, REML random effects (primary) | planned | 2877 | 10.9 (9.1 to 12.7) | 314 |
| RR vs RD, REML with Hartung-Knapp | planned | 2877 | 13.3 (11.3 to 15.4) | 384 |
| RR vs OR, REML random effects | planned | 2877 | 2.6 (1.9 to 3.4) | 75 |
| RR of events vs RR of non-events, REML | post hoc | 2877 | 12.9 (11.1 to 14.6) | 370 |
| RR: REML random effects vs Mantel-Haenszel fixed effect | post hoc | 2851 | 11.9 (10.1 to 13.8) | 339 |
| RD: REML random effects vs Mantel-Haenszel fixed effect | post hoc | 2877 | 17.1 (14.7 to 19.6) | 492 |
| RR: REML vs DerSimonian-Laird | post hoc | 2877 | 2.4 (1.5 to 3.4) | 69 |
| RR: REML without vs with Hartung-Knapp | post hoc | 2877 | 12.2 (10.8 to 13.8) | 352 |
| RR of non-events vs RD, REML random effects | planned | 2877 | 3.3 (2.4 to 4.3) | 94 |

| RR against RD, pooling method | Analyses | Opposite direction, % (95% interval) |
|---|---|---|
| Mantel-Haenszel fixed effect | 2851 | 0.0 (0.0 to 0.0) |
| inverse-variance fixed effect | 2877 | 9.8 (8.4 to 11.2) |
| DerSimonian-Laird | 2877 | 6.8 (5.7 to 8.0) |
| REML random effects | 2877 | 6.6 (5.4 to 7.7) |

## Table S6. Second implementation (Python) against the main analysis (R, metafor)

| Check | Result |
|---|---|
| Eligible analyses, both programs | 2,877 and 2,877 |
| Analyses with a different number of studies | 0 |
| Largest difference, random-effects log RR | 1.5e-08 |
| Largest difference, random-effects RD | 2.3e-09 |
| Significance verdicts that differ, random effects (RR, RD) | 0, 0 |
| Significance verdicts that differ, Mantel-Haenszel fixed effect (RR, RD) | 0, 0 |
| Stored study RRs reproduced from counts | 19,650 of 19,650 |
| Mantel-Haenszel random effects (post hoc, code/17): analyses compared | 2,851 |
| Mantel-Haenszel random effects: largest difference in estimate, RR (log), RD | 4.9e-15, 6.1e-16 |
| Mantel-Haenszel random effects: significance verdicts that differ (RR, RD) | 0, 0 |
| Mantel-Haenszel random effects: analyses with one significant, one not (Python, R) | 342, 342 |
| Mantel-Haenszel random effects: analyses with opposite direction (Python, R) | 183, 183 |

The Mantel-Haenszel random-effects rows compare a second implementation, written in Python by the same AI system from the same published algorithm (Review Manager statistical algorithms, reference 19) and run on the raw files, with the R implementation in code/14_posthoc_panel.R. Agreement shows that the two programs compute the same specification; it does not show that Review Manager gives the same numbers.

With a 0.5 correction also applied inside the Mantel-Haenszel fixed-effect pooled estimate (which then exists for all 2,877 analyses), disagreement was 0.6%.

## Table S7. Reporting items for meta-epidemiological research (Murad and Wang, 2017, Table 1; item wording shortened)

| Section | Item | Where reported, or why not |
|---|---|---|
| Title | Title | Title |
| Abstract | Structured summary | Abstract; no separate data-sources heading (in Methods) |
| Introduction | Rationale | Introduction |
| Introduction | Objectives and hypothesis | Introduction, last paragraph (questions; the plan states one expectation, Results) |
| Methods | Protocol | Methods, Design and plan; the written plan is released with the code; not registered |
| Methods | Eligibility criteria with rationale | Methods, Data |
| Methods | Information sources and search date | Methods, Data (fixed collection; dates of retrieval [OWNER TO CONFIRM]); Literature search |
| Methods | Full electronic search strategy | No search was used to select data. The literature queries are released with the code |
| Methods | Study selection process | Methods, Data; by program, no human reviewers |
| Methods | Data collection process | Methods, Data; Checks and use of artificial intelligence |
| Methods | Data items, assumptions, imputations | Methods, Data; Pooling and outcomes (zero-cell correction) |
| Methods | Risk of bias in individual studies | Not assessed; not used in the analysis |
| Methods | Summary measures | Methods, Pooling and outcomes |
| Methods | Synthesis, simulation, additional analyses | Methods, Pooling and outcomes; Simulations |
| Results | Study selection with flow diagram and agreement | Figure 1; no human agreement statistic (program comparison in Table S6) |
| Results | Study characteristics with citations | Partly: summary in Results; reviews not listed or cited one by one (per-analysis files are not released) |
| Results | Risk of bias within studies | Not assessed |
| Results | Results of individual studies | Not reported one by one; per-analysis files and study counts are not released |
| Results | Synthesis with precision | Results; Tables 1 and 2; fit of the simulation in Table S4b |
| Results | Additional analyses | Tables S2, S3, S5, S8, S9 and S10 |
| Discussion | Summary of evidence and certainty | Main findings; Relation to earlier work; Limitations |
| Discussion | Limitations | Limitations |
| Discussion | Conclusions and implications | Implications; Conclusions |
| Funding | Funding and role of funders | Declarations [OWNER TO CONFIRM] |

Simulation reporting (aims, data-generating mechanisms, performance measure, methods, Monte Carlo error, software, seeds) is in Methods, Results and Tables S4a and S4b.

Reference: Murad MH, Wang Z. Guidelines for reporting meta-epidemiological methodology research. Evid Based Med. 2017;22(4):139-142. PMID: 28701372. doi: 10.1136/ebmed-2017-110713

## Table S8. Post hoc analyses added after review of a draft

| Group or method | Analyses | One significant, one not, % (95% interval) |
|---|---|---|
| Counted event rarer (control risk 0.5 or less): RR of events vs RD | 2573 | 11.5 (9.6 to 13.2) |
| Counted event rarer: RR of non-events vs RD | 2573 | 2.4 (1.7 to 3.3) |
| Counted event commoner: RR of events vs RD | 304 | 5.9 (2.5 to 10.1) |
| Counted event commoner: RR of non-events vs RD | 304 | 10.2 (5.9 to 15.1) |
| All analyses, RR of the rarer outcome vs RD | 2877 | 11.4 (9.8 to 12.9) |
| All analyses, RR of the commoner outcome vs RD | 2877 | 2.8 (2.1 to 3.6) |
| I-squared of RD lower by 5 points or more | 362 | 17.1 (12.3 to 22.7) |
| within 5 points | 1322 | 3.9 (2.7 to 5.4) |
| RD higher by more than 5, up to 25 | 590 | 9.5 (5.7 to 13.3) |
| RD higher by more than 25 | 603 | 23.9 (19.4 to 28.5) |
| Mantel-Haenszel random effects | 2851 | 12.0 (10.0 to 13.8) |
| Mantel-Haenszel random effects, zero cells also corrected in the Mantel-Haenszel estimate | 2877 | 12.0 (10.0 to 13.7) |

## Table S9. All analyses against one copy of each set of exact copies (post hoc; 95% intervals)

| Quantity | All analyses | One copy of each |
|---|---|---|
| Analyses | 2,877 | 2,378 |
| Reviews | 342 | 342 |
| Opposite direction, % | 6.6 (5.4 to 7.7) | 6.6 (5.4 to 7.6) |
| One significant, one not, % | 10.9 (9.1 to 12.5) | 9.9 (8.7 to 11.2) |
| Importance verdicts differ, % | 31.3 (28.2 to 34.4) | 32.2 (29.6 to 34.9) |
| Share of those significant on either that are significant on one only, % | 27.0 | 25.5 |
| One significant, one not, Mantel-Haenszel fixed effect, % | 0.5 (0.3 to 0.8) | 0.6 (0.3 to 0.9) |
| One significant, one not, Mantel-Haenszel random effects, % | 12.0 (10.1 to 13.8) | 10.9 (9.4 to 12.5) |
| One significant, one not, Inverse-variance fixed effect, % | 10.4 (8.7 to 12.0) | 9.5 (8.3 to 10.9) |
| One significant, one not, DerSimonian-Laird, % | 10.7 (9.1 to 12.3) | 9.8 (8.5 to 11.0) |
| One significant, one not, REML with Hartung-Knapp, % | 13.3 (11.2 to 15.4) | 12.7 (11.2 to 14.3) |
| Simulated, No effect: one significant, one not, % | 3.5 (3.3 to 3.7) | 3.4 (3.2 to 3.6) |
| Observed minus simulated, No effect, points | 7.4 (5.7 to 9.0) | 6.5 (5.3 to 7.7) |
| Simulated, One common RR: one significant, one not, % | 13.1 (11.6 to 14.5) | 12.4 (11.4 to 13.4) |
| Observed minus simulated, One common RR, points | -2.2 (-3.5 to -0.6) | -2.5 (-3.6 to -1.4) |
| Simulated, One common RD: one significant, one not, % | 12.4 (11.2 to 13.5) | 11.9 (11.0 to 12.8) |
| Observed minus simulated, One common RD, points | -1.5 (-2.9 to 0.0) | -2.0 (-3.1 to -0.8) |
| Simulated, One common RR, factor 0.7: one significant, one not, % | 12.1 (10.8 to 13.3) | 11.5 (10.6 to 12.4) |
| Observed minus simulated, One common RR, factor 0.7, points | -1.2 (-2.6 to 0.4) | -1.5 (-2.7 to -0.4) |
| Simulated, One common RD, factor 0.7: one significant, one not, % | 11.7 (10.5 to 12.7) | 11.2 (10.4 to 12.0) |
| Observed minus simulated, One common RD, factor 0.7, points | -0.7 (-2.2 to 0.8) | -1.3 (-2.4 to -0.1) |

An exact copy has identical two-by-two counts in every informative study as an earlier analysis of the same review (any version). 778 analyses belonged to a set with at least one copy; 499 were removed. Mantel-Haenszel rows use the analyses with a defined estimate. Simulations were not re-run.

## How analyses were identified

An analysis is one combination of review file, comparison and analysis number; numbering restarts in each comparison, so both are needed. The data type was judged from the values in an analysis, not from which columns were filled, because unused columns often hold zero. The reader and the script that builds the analysis table (code/loader_fixed.py and code/00c_build_inputs.py) are released; the table itself is not. The script first checks every data file against a released manifest (results/data_manifest.csv: file name, review DOI and SHA-256 value). The data are those of Pairwise70 version 2.0.0, public commit c9115b3acde1a0c4df2834de3b57ce1f74322f85.

## Table S10. Planted between-study variation: positive control for the simulations (post hoc)

| Truth and planted variation | SD of study effects | Analyses | RR significant, % | RD significant, % | One significant, one not, % | Share of those significant on either that are significant on one only, % | Rise over no variation, points (95% interval) |
|---|---|---|---|---|---|---|---|
| Common RR, variation in log RR | 0 | 2,877 | 37.0 | 30.6 | 11.9 | 30.0 | - |
| Common RR, variation in log RR | 0.1 | 2,877 | 35.8 | 29.4 | 12.4 | 31.9 | 0.4 (0.1 to 0.7) |
| Common RR, variation in log RR | 0.3 | 2,877 | 30.9 | 24.9 | 12.2 | 35.8 | 0.2 (-0.3 to 0.7) |
| Common RR, variation in log RR | 0.5 | 2,877 | 27.0 | 21.1 | 12.3 | 40.8 | 0.4 (-0.2 to 1.0) |
| Common RD, variation in RD | 0 | 2,877 | 31.2 | 37.8 | 11.7 | 28.9 | - |
| Common RD, variation in RD | 0.01 | 2,877 | 31.0 | 37.1 | 12.1 | 30.1 | 0.4 (0.1 to 0.8) |
| Common RD, variation in RD | 0.03 | 2,877 | 29.8 | 34.9 | 12.4 | 32.3 | 0.8 (0.1 to 1.5) |
| Common RD, variation in RD | 0.05 | 2,877 | 28.5 | 32.8 | 12.7 | 34.4 | 1.1 (0.1 to 2.0) |

Effects were the pooled estimates multiplied by 0.7, as in the matched run, plus a normally distributed study effect drawn afresh in each of 40 replicates per analysis. Intervals resample reviews. Reading rule, written before the run: the benchmark responds to a planted variation if disagreement exceeds the value without variation by more than 1.5 points. No planted variation met it. The share of significant results that were significant on one measure only did rise, but planted variation also lowered the frequency of significance, so that share is not a like-for-like comparison. The observed rate was 10.9%.

## Planned simulation and its weaknesses

In the planned run (Table S4a), verdicts differed in 12.5% of replicates under one common RR, 12.6% under one common RD and 3.5% with no effect. On the same analyses, observed minus simulated was -1.5 points (95% interval -3.2 to 0.3) for the common RR and -1.6 points (95% interval -3.2 to 0.1) for the common RD. Two weaknesses were seen only after the results. Under a common RR, a study with no observed control events was given a treatment risk of zero, so it could never contribute. And simulated results were more often significant (RR 47.4% under a common RR) than observed ones (36.1%).

## Spread of control-group risk

The plan expected disagreement to rise with the spread of control-group risk. It did not: observed rates were 11.1%, 8.0% and 12.3% in the three groups. By the plan's reading rule, an observed rate above both constant-effect simulations counts as evidence of divergence driven by heterogeneity or baseline risk. This happened in the group with the least spread, in the planned run (12.0% against 11.0% and 10.8%) and in the matched run (11.1% against 10.5% and 9.1%). In the matched run the differences were 0.6 points (95% interval -1.4 to 2.7) and 2.0 points (95% interval -0.2 to 3.9); both intervals include zero, so we do not regard this as clear evidence. Because the simulated rate barely responds to planted variation (Table S10), the reading rule carries little weight.

## Heterogeneity

The RD was more heterogeneous than the RR (median I² 26.0% against 6.8%; RD I² more than 5 points higher in 41.5% of analyses and lower in 12.6%). Estimated between-study variance was zero in 46.3% of analyses for the RR and 39.0% for the RD. Disagreement did not rise with the I² of the RR (25% or less, 11.2%; above 25% to 75%, 11.5%; above 75%, 7.4%). It did differ by the gap between the two I² values (post hoc, Table S8): 3.9% where they were within 5 points and 23.9% where that of the RD was higher by more than 25. This is an association; the simulations did not save I², so we do not know how much of it chance alone would produce.

## Why the RR of the commoner outcome agrees with the RD

When events are rare, the log RR of the non-event, log((1 - p1)/(1 - p0)), is approximately -RD/(1 - p0), where p1 and p0 are the risks with treatment and control: it is close to a rescaled RD. In the 1,348 analyses with pooled control-group risk of 0.10 or less, the RR of non-events disagreed with the RD about significance in 0.8% (median difference in absolute z 0.02), against 12.0% (0.34) for the RR of events (post hoc).

## Other planned results

The two measures agreed on significance in 89.1% of analyses (kappa 0.76). The median ratio of the absolute z statistics (RD to RR) was 1.00. Among analyses with a significant RR, the RD interval included no difference in 20.2%; among those with a significant RD, the RR interval included no difference in 10.4%. The importance rule labelled similar shares of analyses important on each scale (RR 52.1%, RD 53.3%) but not the same ones, largely by definition, since the RD equals the relative change multiplied by the baseline risk. As planned negative controls, the RR of non-events differed from the RD in significance in 3.3%, and the RR from the OR in 2.6%.

## Other analytic choices

The stored effect measure of the review was the RR in 2,607 analyses, the OR in 237 and the RD in 33; the RR and RD disagreed about significance in 10.9%, 11.8% and 9.1% of these (post hoc). On the same analyses (Figure S1; the comparisons here other than RR against OR are post hoc), switching from the RR to the OR changed the significance verdict in 2.6%, and switching from REML to DerSimonian-Laird changed the RR verdict in 2.4%. Larger changes came from applying the Hartung-Knapp adjustment to the RR (12.2%), from moving the RR from REML to Mantel-Haenszel fixed-effect pooling (11.9%; 17.1% for the RD), and from counting non-events instead of events in the RR (12.9%).

![Dot plot with 95% intervals of the share of analyses with differing significance verdicts for thirteen comparisons of analytic choices. RR against RD (orange) ranges from 0.5% under Mantel-Haenszel fixed effect to 13.3% under REML with Hartung-Knapp, with 10.9% for the primary analysis; other choices (blue) range from 2.4% to 17.1%.](figures/fig4_comparisons.png)

**Figure S1.** Share of analyses in which the significance verdict differs between two analytic choices. Orange: RR against RD. Blue: other choices.

![Two scatter plots of the z statistic of the risk difference against that of the risk ratio, with dashed lines at the 5% significance limits. Panel A, inverse-variance random effects: a broad cloud around the diagonal, with the analyses of differing verdicts (orange) clustered near the dashed lines. Panel B, Mantel-Haenszel fixed effect: points lie almost exactly on the diagonal, with few differing verdicts.](figures/fig3_zscores.png)

**Figure S2.** Verdict on the RR plotted against verdict on the RD for every analysis. z is the estimate divided by its standard error; dashed lines mark the 5% significance limits; values beyond 8 are drawn at the edge.

![Grouped bar chart of the percentage of analyses with differing significance verdicts, observed and simulated (one true risk ratio, one true risk difference, no effect), in three groups by standard deviation of control-group risk: 0.05 or less, above 0.05 to 0.10, above 0.10. Simulated bars for a common effect are within about 4 points of the observed bars; simulated bars with no effect are about 3 to 4%.](figures/fig2_simulation.png)

**Figure S3.** Observed disagreement in significance and disagreement in the signal-matched simulations (post hoc), by spread of control-group risk, all 2,877 analyses.

## Table S11. Simulation studies reported by aims, data-generating mechanisms, estimands, methods and performance measures (Morris, White and Crowther, 2019)

| Element | Planned run (Table S4a) | Post hoc runs (Tables S4b and S10) |
|---|---|---|
| Aims | How often the RR and RD verdicts differ when the true effect is the same in every study, compared with the observed rate | The same, with effects scaled so that the frequency of significance matched the data; whether the simulations respond to planted between-study variation (positive control) |
| Data-generating mechanisms | 1,500 sampled analyses; observed study sizes; binomial counts; control-group risks from the data; one common RR or RD equal to the pooled estimate; no effect | All 2,877 analyses; control-group risks smoothed as (events + 0.5)/(participants + 1); common log RR or RD equal to the pooled estimate multiplied by 1, 0.8, 0.7 or 0.6; no effect; planted normal study effects (SD 0.1, 0.3, 0.5 on the log RR; 0.01, 0.03, 0.05 on the RD) |
| Estimands | Proportion of simulated analyses with differing significance verdicts, and with opposite directions | The same; and observed minus simulated proportion |
| Methods evaluated | Inverse-variance REML random effects for both measures (own implementation) | The same |
| Performance measures | Proportion with differing verdicts; Monte Carlo standard error | The same; rise in disagreement with planted variation against a rule of 1.5 points written before the run |
| Replicates and seeds | 100 replicates per analysis; seeds set in code/03_sim.R | 40 replicates per analysis; seeds set in code/03c_sim_matched.R and code/16_sim_planted.R |
| Software | R 4.6.0 | R 4.6.0 |
| Limits | Found flawed (more often significant than the observed data; no event could be given to a study with no control events under a common RR) | Estimated effects are taken as truth; the factor 0.7 was chosen after seeing results; the positive control failed, so the simulations cannot show whether effects varied |

Reference: Morris TP, White IR, Crowther MJ. Using simulation studies to evaluate statistical methods. Stat Med. 2019;38(11):2074-2102. PMID: 30652356. doi: 10.1002/sim.8086

## Literature search

This was a targeted search, not a systematic review. On 9 December 2026: 30 PubMed queries and 5 queries each of Crossref and OpenAlex (one Crossref query was refused), plus web searches. On 12 December 2026: further PubMed queries and one Consensus query. Embase and Google Scholar were not searched. Journal articles cited were retrieved from PubMed (reference 16, a software paper without a PubMed record, was resolved by its DOI); references 19 and 20 are online Cochrane documents. Some of the earlier studies were read only as abstracts, so a relevant result inside a full text may have been missed.
