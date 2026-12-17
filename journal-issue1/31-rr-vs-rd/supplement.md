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
| Heterogeneity by measure; RD against RR z statistics | Planned | Reported as planned, in the article. |
| Human check of 40 analyses | Planned, not awaited | Not done. The rule for judging agreement was written on 17 December 2026, before any completed sheet was returned (code/HUMAN_CHECK.md). |
| Added after results (post hoc) | - | Inverse-variance fixed-effect pooling; comparisons between analytic choices other than the two planned negative controls (Table S5); paired observed minus simulated difference; signal-matched simulation; direction disagreement by significance; margin from the significance limit; after review of a draft, Mantel-Haenszel random effects, rarer against commoner outcome, difference in I-squared, and the lowest-spread difference (Table S8); after a further review, one copy of each set of exact copies (Table S9). |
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

With a 0.5 correction also applied inside the Mantel-Haenszel fixed-effect pooled estimate (which then exists for all 2,877 analyses), disagreement was 0.6%.

## Table S7. Reporting items for meta-epidemiological research (Murad and Wang, 2017, Table 1; item wording shortened)

| Section | Item | Where reported, or why not |
|---|---|---|
| Title | Title | Title |
| Abstract | Structured summary | Abstract; no separate data-sources heading (in Methods) |
| Introduction | Rationale | Introduction |
| Introduction | Objectives and hypothesis | Introduction, last paragraph (questions; the plan states one expectation, Results) |
| Methods | Protocol | Methods, Design; code/PLAN_public.txt; not registered |
| Methods | Eligibility criteria with rationale | Methods, Data |
| Methods | Information sources and search date | Methods, Data (fixed collection; dates of retrieval [OWNER TO CONFIRM]); Literature search |
| Methods | Full electronic search strategy | No search was used to select data. Literature queries: code/00_novelty_queries.py |
| Methods | Study selection process | Methods, Data; by program, no human reviewers |
| Methods | Data collection process | Methods, Data and Verification |
| Methods | Data items, assumptions, imputations | Methods, Data and Pooling (zero-cell correction) |
| Methods | Risk of bias in individual studies | Not assessed; not used in the analysis |
| Methods | Summary measures | Methods, Pooling and Outcomes |
| Methods | Synthesis, simulation, additional analyses | Methods, Pooling, Simulation benchmark, Post hoc analyses |
| Results | Study selection with flow diagram and agreement | Figure 1; no human agreement statistic (program comparison in Table S6) |
| Results | Study characteristics with citations | Partly: summary in Results; reviews not listed or cited one by one (per-analysis files are not released) |
| Results | Risk of bias within studies | Not assessed |
| Results | Results of individual studies | Not reported one by one; per-analysis files and study counts are not released |
| Results | Synthesis with precision | Results; Tables 1 and 2; fit of the simulation in Table S4b |
| Results | Additional analyses | Tables S2, S3, S5, S8 and S9 |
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

## The two data-reading faults

An analysis is one combination of review file, comparison and analysis number. An earlier version of our data reader had two faults. First, it judged the type of data from which columns held any value, not from what they contained; unused columns often hold zero, so a continuous analysis could be read as binary data with no events. Second, it grouped rows by analysis number alone; numbering restarts in each comparison, so analyses from different comparisons were pooled. The corrected reader, whose classification table is not released, finds 21,288 analyses, of which 11,903 are binary. Of these binary analyses, 9,997 had been merged with another by the earlier reader and 1 had been read as another data type.

## Literature search

This was a targeted search, not a systematic review. On 9 December 2026: 30 PubMed queries and 5 queries each of Crossref and OpenAlex (one Crossref query was refused), plus web searches. On 12 December 2026: further PubMed queries and one Consensus query. Embase and Google Scholar were not searched. Journal articles cited were retrieved from PubMed (reference 16, a software paper without a PubMed record, was resolved by its DOI); references 19 and 20 are online Cochrane documents. Some of the earlier studies were read only as abstracts, so a relevant result inside a full text may have been missed.
