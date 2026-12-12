# Silent data-type misclassification in the Cochrane meta-analysis corpus, and what it did to published results: a corrected re-analysis

**Article type:** Research (methods; meta-research; correction of earlier published analyses).

**Author:** [OWNER TO CONFIRM: full author list and order; as a journal editor the author should consider not being sole or senior author]

**Affiliations:** [OWNER TO CONFIRM]

**ORCID:** [OWNER TO CONFIRM]

**Correspondence:** [OWNER TO CONFIRM: name and e-mail address to publish]

**Running head:** Loader fault in the Cochrane corpus

**Keywords:** Meta-Analysis as Topic; Data Accuracy; Reproducibility of Results; Software Validation; Systematic Reviews as Topic

## Abstract

**Background:** A data loader used by the author's own meta-research projects read a collection of Cochrane meta-analyses with two faults. It decided the data type (binary, continuous, generic inverse variance) from which columns held a value rather than from the values, and it grouped rows by analysis number alone, so that different comparisons were merged. Neither fault raised an error. This article measures how many analyses were affected and recomputes the results of two published articles that used the loader.

**Methods:** We read all 595 review files of the Pairwise70 collection with the old loader and with a corrected one. The corrected data type rule was checked against the study-level estimate that Cochrane itself stores for each study. We re-ran the pipeline of the first article (DerSimonian-Laird with a Wald interval against restricted maximum likelihood with a floored Hartung-Knapp-Sidik-Jonkman interval; three tiers of change: significance, direction, clinically important) with each fault fixed alone and both fixed, and re-ran the second article's analysis of the decay of cumulative effects with its own code, first unchanged and then with both faults fixed.

**Results:** The collection holds 21,288 analyses; the old grouping reduced them to 7,545. Of the 21,288, 7,551 (35.5%) were given a data type other than the one their values show (6,267 continuous and 1,219 generic inverse variance read as binary), and 17,587 (82.6%) sat in a merged group; only 2,300 (10.8%) were untouched by either fault. The corrected rule reproduced Cochrane's stored study estimate in 99.0% of 102,199 study rows (continuous and generic inverse variance 100%, binary 98.1%), against 61.7% for the old rule. In the first article, the proportion of analyses whose significance verdict changed was 15.9% (2,108 of 13,249; 95% interval from resampling reviews 14.8 to 17.0), not the published 8.2% (514 of 6,305). Direction changes were 0.5% (62 of 13,249; published 0.6%) and clinically important changes 2.9% (38 of 1,332; published 3.9%). With only the type rule fixed the figure was 13.4%; with only the grouping fixed it was @@G_PCT@@%. For analyses untouched by either fault, old and new results were identical (1,685 of 1,685). In the second article, the median decay ratio of cumulative effects changed from 0.66 to 0.76, the share of effects that shrank from 67.3% to 65.0%, and sign reversals from 25.1% to 19.5%; the conclusion that most early effects shrink survived, in a milder form.

**Conclusions:** Silent type inference in a data loader changed headline results substantially, in this case by raising the proportion of changed verdicts to about one in six. Published figures from the author's two articles should be corrected [OWNER TO CONFIRM: how]. Anyone using the loader or the collection can check a type rule against the study estimates stored in the data, as done here.

## Introduction

Meta-research on the Cochrane Database of Systematic Reviews rests on software that turns each review's tables into analysable data. Errors at this step are easy to miss: the output is still numbers, the code still runs, and every later step treats the numbers as correct. The same family of failure is well known in other fields, where spreadsheet software silently converted gene names into dates and the damage appeared in the supplementary files of many published papers [10,11]. In evidence synthesis, errors in extracting data from trials are common enough to be a subject of systematic review [9]; errors made after extraction, in the code that reads the extracted data, are less often studied.

This article concerns one such case. The author wrote a loader for the Pairwise70 collection, which holds study-level data from Cochrane reviews. The loader was then imported by several projects, two of them published as short articles in the author's own journal [OWNER TO CONFIRM: citations and DOIs of the two published articles, whose correction is separately decided]. The first asked whether replacing the DerSimonian-Laird method [1] by restricted maximum likelihood with a Hartung-Knapp-Sidik-Jonkman (HKSJ) interval [2-5] and a prediction interval changes the conclusions of Cochrane meta-analyses; it reported that the significance verdict changed in 8.2% of analyses. The second asked whether early pooled effects shrink as evidence accumulates; it reported a median ratio of final to early effect of 0.66 and shrinkage in 67.3%.

In December 2026, while preparing other work, the loader was found to have two faults. This article describes them precisely, measures how many analyses they touched, validates a corrected rule against data stored in the collection itself, and recomputes the headline numbers of both articles. It corrects the author's own published work, and it is written to be checked: every number is tied to a script and output file (CHECKS.md), and the corrected loader, the old loader and the scripts are supplied.

## Methods

### Design and reporting

This is a re-analysis and software-validation study of secondary aggregate data. No guideline fits it exactly. We followed the topics proposed for meta-epidemiological research by Murad and Wang [12] and the items of STROBE [13] that apply to analyses of existing data; Appendix 1 states which items apply and where each is reported, and which do not. No protocol was registered. The comparisons were chosen after the fault was found, and the old results were known before the corrected ones were computed. The ablation (fixing each fault alone) was added after the first corrected run.

### Corpus

We used the 595 review files (`.rda`) of the Pairwise70 collection on the author's computer [OWNER TO CONFIRM: how and when the files were obtained, the licence and terms of use of the underlying Cochrane content, and whether the collection may be shared]. The collection's own README describes 501 reviews; 595 files were present and all were read. The files hold 108,732 study rows. Each row carries a review identifier, an analysis group number (Analysis.group, the comparison within the review), an analysis number (Analysis.number, which restarts in every comparison), the study label and year, raw data columns for binary data (cases and N in each arm), continuous data (mean, SD and N in each arm) and generic inverse variance data (effect and standard error), and the study-level estimate and confidence limits that Cochrane stores (Mean, CI.start, CI.end), on the natural scale. Columns that an analysis does not use usually hold 0, not a missing value. Four reviews are present in two versions (eight files); both versions were kept in this study (a limitation; see below).

A **true analysis** is one combination of review, Analysis.group and Analysis.number. There are 21,288.

### The old loader and its two faults

The old loader is the `master` branch of the MetaAudit repository (commit 7ebdc18); the corrected loader is the local branch `fix-loader-grouping` (commit 18a3559). Both are in `code/` (`loader_old.py`, `loader_fixed.py`).

*Fault 1, data type.* The old rule called an analysis binary whenever the columns for cases existed and held any non-missing value; failing that, continuous if the mean column held any value; failing that, generic inverse variance. Because unused columns usually hold 0 rather than a missing value, every analysis in a file with these columns was called binary. A continuous analysis was therefore read as binary data with zero events in both arms. For such rows the downstream study effect is a log odds ratio computed after adding 0.5 to each cell, which is the log of (control N + 0.5) divided by (experimental N + 0.5); it depends on the arm sizes and not on the outcome.

*Fault 2, grouping.* The old loader grouped rows by Analysis.number alone. Analysis numbers restart in every comparison, so analysis 1 of comparison 1 and analysis 1 of comparison 2 were pooled into one group. Both the data type and the number of studies were then judged for the merged group.

### The corrected rule

Grouping is by Analysis.group and Analysis.number. The data type is judged from values, in this order: generic inverse variance if some row has a non-zero effect and a positive standard error; binary if any cases count is above zero; continuous if any SD is above zero; generic inverse variance if any standard error is above zero; otherwise binary if the arm sizes are positive (an analysis with no events), otherwise by which columns exist.

### Validation of the rule against Cochrane's stored study estimates

For every study row with a stored Mean (102,199 rows in 20,555 analyses), we recomputed the study estimate from the raw columns under the data type assigned by a rule, with the candidate effect measures of that type: for binary data odds ratio, risk ratio, risk difference (0.5 added to every cell of a study if any cell is zero, studies with no events or all events in both arms excluded) and Peto odds ratio from the stored observed-minus-expected and variance columns; for continuous data mean difference and Hedges-adjusted standardised mean difference; for generic inverse variance data the stored effect or its exponential. A row matched if the recomputed value equalled the stored Mean to a relative tolerance of 1e-4 plus 1e-6 absolute. For each analysis the single measure matching the most rows was taken, so each rule had the same freedom. We report the proportion of rows matched by type, under the corrected rule and under the old rule (the type the old loader gave to the analysis's merged group). If a type rule is wrong, the stored estimate cannot be reproduced from the raw columns that rule reads. This is a check of the data type, not of the pooling.

### Re-analysis of the first article

The pipeline of the first article was re-used unchanged (repository `cochrane-modern-re`, commit 1d0a84f, working in a copy; R 4.6.0, metafor). For each analysis it computes a study effect (log odds ratio for binary data with 0.5 added to every cell if any cell is zero; mean difference for continuous data; the stored effect for generic inverse variance data), discards studies with a missing or non-positive variance, and requires at least two studies. It fits DerSimonian-Laird with a Wald interval (baseline) and restricted maximum likelihood with an HKSJ interval, the scale factor floored so that the interval is never narrower than the Wald interval at the same variance, and t with k-1 degrees of freedom (comparator), plus a prediction interval for three or more studies. Bayesian comparators were not run.

We define, as in the first article, three tiers of change between baseline and comparator. A **significance change** (tier 1): the 95% interval excludes zero in one method and includes it in the other. A **direction change** (tier 2): the pooled estimates have opposite signs. A **clinically important change** (tier 3): the absolute difference between the two pooled estimates (on the natural scale for ratio measures) exceeds a minimal important difference taken from a table of 15 outcomes, matched to analyses by a text rule on the analysis name; analyses whose outcome is not matched are not assessed on this tier. Where the comparator did not converge, the analysis counts in no tier.

The old results (`outputs/old`) and the corrected results (`outputs/new`) had been produced by an earlier session on this project with the old and the corrected loader; we did not re-run them, and checked them as follows: all identifiers in each output set reconcile with our own list of old and true analyses; the old output reproduces the first article's figures exactly (514 of 6,305; 36 of 6,305; 27 of 688), and its rates by number of studies and by data type match those stored in the author's notes; analyses untouched by both faults give identical results in the old and the new output; and a Python re-implementation (numpy and scipy, none of the pipeline's code) of both methods on a seeded random sample of 1,200 analyses from the corrected output was compared with the stored results. Two further runs of the pipeline were made for this article, each with one fault fixed: the old grouping with the corrected type rule (variant T), and the corrected grouping with the old type rule (variant G). They used the same pipeline and one R process at a time.

Uncertainty for a proportion is a 95% interval from resampling whole reviews (2,000 resamples, seed 20261209), because analyses within a review are not independent; intervals by subgroup are Wilson intervals that ignore this clustering and are therefore too narrow.

Sensitivity analysis: the corrected run pools every row of an analysis, including rows from several subgroups. We repeated the headline in the subset where the stored study weights of an analysis sum to between 99 and 101, which marks a single overall estimate.

### Re-analysis of the second article

The second article's pipeline (repository `mem-ecosystem-model`, commit 91fb8ac) reads each review, groups rows by Analysis.number and Subgroup.number, keeps groups with at least five studies with a valid year (the velocity analysis), and for groups with at least six studies computes a log odds ratio per study, a cumulative fixed-effect meta-analysis in order of year, and the decay ratio: the absolute final cumulative effect divided by the absolute effect after three studies. It treats a review as binary data if the cases columns exist. Its own input folder (`data/cleaned_rds`, 501 reviews) was not on disk. We ran its script, unchanged, on the Pairwise70 `.rda` files, restricted to the 415 reviews that contributed to its published velocity table, and tested whether this reproduced the published output files row by row. We then changed two lines: the grouping gained Analysis.group, and a group was analysed as binary only if the corrected rule says so. Everything else is unchanged. Definitions follow the article's test script: the decay ratio is analysed where it is at most 10; shrinkage is a ratio below 1; a sign reversal is a change of sign between the early and final cumulative effect; a meaningful reversal is a sign reversal with both absolute log odds ratios above 0.2. Its publication-bias scores and the composite index built from them come from a separate file (`MAFI_validated_results.csv`), which we could not recompute; figures that depend on it were not recomputed.

### Software

Python 3.13 (pandas, numpy, scipy, pyreadr, matplotlib, python-docx) and R 4.6.0 with metafor. All scripts are in `code/` and numbered in run order; `CHECKS.md` maps each number in this article to its file and command. The corpus and both source repositories were only read.

## Results

### How many analyses the faults touched

The 595 files hold 21,288 true analyses. The old grouping produced 7,545 groups; 3,844 of them (50.9%) combined two or more comparisons, and 1,433 combined analyses of different data types. By the corrected rule the 21,288 analyses are 11,903 binary, 7,861 continuous and 1,524 generic inverse variance; the old rule called 6,687 of the 7,545 groups binary (Figure 1, Table 1).

**Table 1.** Analyses touched by each fault (n = 21,288 true analyses).

| Group | n | % |
|---|---|---|
| Neither fault | 2,300 | 10.8 |
| Data type misread only | 1,401 | 6.6 |
| Merged with another comparison only | 11,437 | 53.7 |
| Both faults | 6,150 | 28.9 |
| **Data type misread (any)** | **7,551** | **35.5** |
| of which continuous read as binary | 6,267 | 29.4 |
| of which generic inverse variance read as binary | 1,219 | 5.7 |
| of which generic inverse variance read as continuous | 64 | 0.3 |
| of which binary read as continuous | 1 | 0.0 |
| **In a merged group (any)** | **17,587** | **82.6** |

Of the 6,687 groups the old rule called binary, 2,159 held no events at all; by values 77 of these are binary analyses with no events, and 2,082 are not (1,689 continuous and 393 generic inverse variance). An earlier internal count gave 2,077 (1,724 and 353); the small difference is due to how a merged group of mixed type is classified, and we use the counts above.

### Validation of the corrected rule

Under the corrected rule 99.0% of the 102,199 study rows with a stored estimate reproduced Cochrane's value (Figure 2, Table 2). All 39,466 continuous and all 9,830 generic inverse variance rows matched, in every analysis. In binary analyses 51,898 of 52,903 rows matched (98.1%; 10,888 of 11,206 analyses with every row matched). Of the 1,005 unmatched binary rows, in 318 analyses from 64 reviews, 391 had a zero cell; we did not establish why the others differ, and a different treatment of zero cells by RevMan would explain some. For the 7,520 analyses whose type the old rule got wrong and that have a stored estimate, the corrected rule matched all 39,043 rows; the old rule matched 919 (2.4%). The best-matching measure was the risk ratio in 9,829 binary analyses, the odds ratio in 1,258, the risk difference in 115 and the Peto odds ratio in 4; the mean difference in 6,467 and standardised mean difference in 1,383 continuous analyses; and the stored effect on the log scale in 575 and exponentiated in 924 generic inverse variance analyses.

**Table 2.** Study rows reproducing Cochrane's stored estimate, by true data type (corrected rule) and for the old rule.

| Group | Analyses | Rows with a stored estimate | Matched, corrected rule (%) | Matched, old rule (%) |
|---|---|---|---|---|
| Binary | 11,206 | 52,903 | 98.1 | 98.1 |
| Continuous | 7,850 | 39,466 | 100.0 | 24.3 |
| Generic inverse variance | 1,499 | 9,830 | 100.0 | 16.0 |
| All | 20,555 | 102,199 | 99.0 | 61.7 |
| Analyses the old rule misread | 7,520 | 39,043 | 100.0 | 2.4 |

### Re-analysis of the first article

*Denominators.* The old loader produced 6,386 analyses with at least two usable studies from 582 reviews (1,159 of 7,545 skipped). The corrected loader produced 13,308 from 571 reviews; 7,980 of the 21,288 analyses were skipped, 7,960 of them because they have a single row and 20 because fewer than two rows gave a usable effect. The comparator converged in 13,249 of the 13,308 (6,305 of 6,386 before). Of the loaded analyses, 7,585 were binary, 4,615 continuous and 1,108 generic inverse variance (old: 5,669, 616 and 101).

*Headline.* The proportion of analyses whose significance verdict changed was 15.9% (2,108 of 13,249; 95% interval 14.8 to 17.0), against the published 8.2% (514 of 6,305; 7.2 to 9.1 by the same resampling). Direction changes: 0.5% (62 of 13,249) against 0.6% (36 of 6,305). Clinically important changes: 2.9% (38 of 1,332 assessed) against 3.9% (27 of 688). Nearly all verdict changes were losses of significance (2,079 of 2,108, 98.6%; before 511 of 514). Table 3 puts each published figure beside its corrected value; Figure 3 shows the rates by data type and by number of studies.

**Table 3.** Published figures and corrected figures, first article.

| Quantity | Published | Corrected | Source of the corrected value |
|---|---|---|---|
| Review files in the corpus | 595 | 595 | `fault_counts.json` |
| Reviews contributing | 582 | 571 | `reanalysis_tables.json` |
| Analyses in the corpus | 7,545 | 21,288 | `fault_counts.json` |
| Analyses loaded (two or more studies) | 6,386 | 13,308 | `reanalysis_tables.json` |
| Skipped at loading | 1,159 | 7,980 | `reanalysis_tables.json` |
| Binary, continuous, generic inverse variance loaded | 5,669; 616; 101 | 7,585; 4,615; 1,108 | `reanalysis_tables.json` |
| Comparator not converged | 81 | 59 | `reanalysis_tables.json` |
| Significance changed (tier 1) | 8.2% (514/6,305) | 15.9% (2,108/13,249) | `reanalysis_tables.json` |
| 95% interval, resampling reviews | 7.2 to 9.1 | 14.8 to 17.0 | `reanalysis_tables.json` |
| Direction changed (tier 2) | 0.6% (36/6,305) | 0.5% (62/13,249) | `reanalysis_tables.json` |
| Clinically important (tier 3) | 3.9% (27/688) | 2.9% (38/1,332) | `reanalysis_tables.json` |
| Tier 1, k below 5 | 12.1% | 19.9% | `reanalysis_tables.json` |
| Tier 1, k 5 to 9 | 7.9% | 14.8% | `reanalysis_tables.json` |
| Tier 1, k 10 to 19 | 5.7% | 8.3% | `reanalysis_tables.json` |
| Tier 1, k 20 or more | 3.8% | 4.8% | `reanalysis_tables.json` |
| Tier 1, binary | 7.0% | 13.0% | `reanalysis_tables.json` |
| Tier 1, continuous | 17.2% | 20.2% | `reanalysis_tables.json` |
| Tier 1, generic inverse variance | 15.8% | 18.1% | `reanalysis_tables.json` |
| "One in twelve" analyses change verdict | one in twelve | about one in six | arithmetic on tier 1 |
| Non-reproducible versus reproducible reviews (15.7% against about 7%, "twice as sensitive") | as stated | **not recomputed** | the reproducibility table is not on disk |
| Rates by data type, k and reproducibility in the repository README | as stated | **not recomputed** except the k and type rates above | |

The figures marked "published" are those in the first article's E156 text and repository [OWNER TO CONFIRM: check each against the published article itself, which we did not have as a file]; by-k and by-type rates are from the author's verification notes, and we reproduced them exactly from the old output.

*What did not change.* The gradient with the number of studies (highest for fewer than five studies) is present before and after. The sparsest cell, continuous data with fewer than five studies, is still among the highest (24.8%, 635 of 2,559; generic inverse variance with fewer than five studies 23.3%). Direction changes stay rare. The ordering of data types changes in size but not in direction: continuous and generic inverse variance analyses change verdict more often than binary analyses.

*Why the old figure was low.* In the old output the analyses touched by the type fault rarely changed verdict (type fault only: 2 of 939, 0.2%; both faults: 18 of 866, 2.1%), against 9.1% (257 of 2,820) for merged groups with the type read correctly and 14.1% (237 of 1,679) for analyses untouched by either fault. All 939 type-only analyses had a between-study variance estimated as zero by the DerSimonian-Laird method (and 92.8% of those with both faults), consistent with effects that depend on arm sizes only; where the variance is zero the two methods give the same pooled estimate and the floor makes the intervals alike. So the old run counted several thousand analyses with almost no chance of a change, and the denominator diluted the rate (Table 4).

**Table 4.** Tier-1 change by what the old loader did to the analysis (corrected output for the left block, old output for the right block).

| What the old loader did | Corrected output: analyses compared, changed (%) | Old output: analyses compared, changed (%) |
|---|---|---|
| Neither fault | 1,679; 237 (14.1) | 1,679; 237 (14.1) |
| Type misread only | 935; 210 (22.5) | 939; 2 (0.2) |
| Merged only | 6,941; 960 (13.8) | 2,820; 257 (9.1) |
| Both | 3,694; 701 (19.0) | 866; 18 (2.1) |

The left block classifies each corrected analysis by what the old loader did to it; the right block classifies each old analysis by the type its merged group should have had; the two blocks therefore describe different units apart from the first row. For the 1,685 analyses untouched by both faults, old and new outputs agreed in the pooled estimate, the HKSJ interval and the verdict in every case (1,685 of 1,685), which shows that the pipeline itself behaved the same and the difference comes from the loader.

*Each fault alone.* With only the type rule fixed (old grouping) the proportion was 13.4% (838 of 6,276). With only the grouping fixed (old type rule) it was @@G_PCT@@% (@@G_FLIPS@@ of @@G_N@@). Both fixed: 15.9% (Figure 4). The faults interact, since merging changes the number of studies and the type decides which data are used, so the two single-fault differences do not add up to the total.

*Sensitivity to subgroup pooling.* In the 9,773 loaded analyses with a single overall estimate by the weight criterion, the verdict changed in 16.9% (1,645 of 9,732); direction in 0.5% (44); clinically important in 3.4% (36 of 1,062). In the remaining analyses 13.2% (463 of 3,517). The headline is not an artefact of pooling subgroup rows.

*Check of the stored results.* In the random sample of 1,200 analyses, 1,197 could be recomputed (three were not converged or had too few valid studies). The Python re-implementation agreed with the stored verdict in all 1,197 (204 changes in both). The DerSimonian-Laird estimates agreed to 2.4e-13; the REML-HKSJ estimates to 1.4e-5 at worst, and interval limits to 0.27% of interval width at worst (eight analyses above 1e-4), a difference we attribute to the optimiser tolerance of our re-implementation without having shown it.

### Re-analysis of the second article

Run unchanged on the Pairwise70 files restricted to the 415 reviews of the published velocity table, the author's script reproduced the published output files exactly: the same 3,651 velocity trajectories and 3,062 decay trajectories, with identical final cumulative effects (largest absolute difference 0). The published output is therefore a product of this code and these data. Run on all 595 files the unchanged script gives 4,642 and 3,465.

Among the 3,062 published decay trajectories, 2,152 (70.3%) merge two or more comparisons, 1,679 (54.8%) contain at least one analysis that is not binary by the corrected rule, and 516 (16.9%) are free of both faults. The article describes its analyses as cumulative meta-analyses of binary outcomes.

With both faults fixed (Table 5, Figure 5), the number of velocity trajectories rose to 4,563 (the groups are smaller but more numerous), and decay trajectories fell to 2,245, 2,156 with a ratio of at most 10. The median decay ratio was 0.76 (interquartile range 0.40 to 1.23; resampling reviews 0.69 to 0.82) against 0.66 (0.32 to 1.23; 0.61 to 0.71); the proportion with shrinkage 65.0% (61.7 to 68.4) against 67.3% (64.8 to 69.5); sign reversals 19.5% (437 of 2,245) against 25.1% (769 of 3,062); meaningful reversals 3.2% against 3.4%. The conclusion that most early effects shrink survives; the average size of shrinkage is smaller, and the claim of a quarter of effects reversing sign does not. The article also reported that velocity, decay and bias are independent, with all absolute Pearson correlations below 0.02. The correlation of velocity with the decay ratio, which we can recompute, is -0.005 on the published data (95% interval -0.04 to 0.03; the article's -0.002 was on the 2,650 complete cases that also have a publication-bias score) and -0.051 on the corrected data (-0.09 to -0.01, p = 0.018, not allowing for clustering by review); the "below 0.02" statement therefore no longer holds for this pair, though the correlation is still small. Correlations involving the publication-bias score and the composite index were not recomputed.

**Table 5.** Published and corrected figures, second article.

| Quantity | Published | Corrected |
|---|---|---|
| Velocity trajectories (reviews contributing) | 3,651 (415) | 4,563 (336) |
| Median studies per year | 0.82 | 0.69 |
| Median span, years | 16 | 15 |
| Decay trajectories (reviews contributing) | 3,062 (381) | 2,245 (222) |
| Decay ratio at most 10 | 2,817 | 2,156 |
| Median decay ratio (interquartile range) | 0.66 (0.32 to 1.23) | 0.76 (0.40 to 1.23) |
| Shrinkage (ratio below 1) | 67.3% | 65.0% |
| Marked shrinkage (ratio below 0.5) | 39.0% | 31.6% |
| Sign reversals | 25.1% (769/3,062) | 19.5% (437/2,245) |
| Meaningful reversals | 3.4% (105/3,062) | 3.2% (71/2,245) |
| Pearson correlation, velocity with decay ratio | -0.002 (complete cases, n = 2,650); -0.005 (n = 2,817, ours) | -0.051 (n = 2,156) |
| Correlations with publication-bias score; composite index; cross-tabulations | as published | **not recomputed** |

### Other projects

The loader is also imported by other projects of the same author (`repro-floor-atlas`, `arac`, `actionable-evidence`, `contradiction-map`; a further project was reported as affected and not checked). We did not recompute them. A separate draft by the author on the HKSJ floor already uses the corrected loader.

## Discussion

### Principal findings

The loader's data type rule failed because it asked which columns exist, not what the columns hold, in a data set where unused columns are filled with zeros. The grouping fault compounded it. Together they touched nine in ten analyses, and the corrected rule reproduces the effect size that Cochrane stores for 99% of study rows. The consequence for the first article was large and in one direction: the verdict of a pooled analysis was more sensitive to the choice of method than published, with a corrected change rate of 15.9% against 8.2%. The old figure was low because thousands of analyses carried effects computed from arm sizes alone, with no between-study variance, which cannot change verdict. The second article's central finding of shrinkage survives, with a smaller median effect and a smaller share of sign reversals.

### A general lesson: silent type inference

Three features made this fault silent. The wrong type produced numbers, not errors: a mean difference was replaced by an odds ratio of zero counts, which is a valid number. The grouping fault hid in the identifiers: an analysis name existed for each group, and a count of analyses looked plausible. And downstream tests could not see it, because they checked the arithmetic of pooling, which was correct for the wrong inputs. The remedy used here is cheap and general: when a data set stores a derived quantity (here, Cochrane's own study estimate), test every inference of type, scale or grouping by asking whether it reproduces the stored quantity; and compare the count of units with a count obtained a second way (here 7,545 against 21,288). A unit test with one analysis of each data type, and two comparisons sharing an analysis number, would also have caught it; such tests are now in the corrected loader's test file. The failures resemble the spreadsheet conversions of gene names [10,11] in that the tool did what it was designed to do on data it was not designed for.

### Relation to earlier work

We did not search the literature systematically for earlier studies of loader or pipeline faults in meta-research; only the references below were examined. They concern errors in data extraction [9], in spreadsheet conversion [10,11], and the statistical methods [1-8] that the first article compared.

### What this study does not show

It does not show that REML with a floored HKSJ interval is better than DerSimonian-Laird; the first article's question and its estimates of how often the verdict changes are not evidence on which is correct. It does not show that the corrected loader is free of faults: the type rule is validated against Cochrane's stored estimate, which exists for 20,555 of the 21,288 analyses, and a type error that leaves the stored estimate reproducible would pass. It does not show the size of the effect on projects we did not recompute.

### Implications for the published articles

The two articles each state figures that this study shows to be wrong or to rest on mis-typed or merged data (Tables 3 and 5). [OWNER TO CONFIRM: how the two articles are corrected, with the journal's editorial handling kept independent of the author; this article does not decide it.] The first article's headline, its by-k and by-type rates and its "one in twelve" statement change; its statement that continuous small-k analyses are most sensitive still holds. The second article's median, its sign-reversal share and its independence statement change.

## Limitations

- **Provenance and licence.** Pairwise70 is a derived collection of Cochrane review data. Its provenance, the terms under which the underlying Cochrane content may be reused and shared, and the identity of the collection's maintainer [OWNER TO CONFIRM] are not settled here. Its README says 501 reviews; 595 files were present.
- **Versions.** Four reviews appear in two versions; the old and corrected runs did not remove older versions, so those reviews are counted twice. A separate draft by the author on the same corpus removed 188 older-version analyses. We did not repeat the headline after removing them.
- **Analyses without a stored estimate.** 733 of the 21,288 analyses have no stored study estimate and are outside the validation; 7,960 have a single study and are outside the re-analysis.
- **Binary mismatches.** 318 binary analyses (1.5%) have rows whose stored estimate our formulas do not reproduce; 391 of the 1,005 unmatched rows have a zero cell. This is a limit on the validation, not on the data type rule.
- **Fixed effect scale.** The pipeline pools binary data as log odds ratios and continuous data as mean differences whatever measure the review used (1,383 analyses use a standardised mean difference), and does not read the scale of generic inverse variance data. This was so before and after the correction; it affects both sides of every comparison.
- **Subgroups.** Rows from several subgroups are pooled together in analyses with subgroups; the sensitivity analysis suggests this does not drive the headline.
- **Clinically important changes.** The table of minimal important differences covers 15 outcomes and matches about one in ten analyses by a text rule; the tier-3 figures rest on 1,332 analyses and should be read as such.
- **Reproducibility strata not recomputed.** The first article's comparison of reproducible and non-reproducible reviews, and the figures in its repository that depend on it, were not recomputed. The reproducibility table they rest on is not on disk and was itself built with the old loader.
- **Second article, partial.** The publication-bias score and the composite index were not recomputed. The article's own input folder is absent; we reproduced its output files from the Pairwise70 files, which supports but does not prove equivalence of the inputs.
- **Not re-run by us.** The old and corrected pipeline runs were produced by an earlier session; we checked them (above) but did not re-execute them. The single-fault runs were executed for this study.
- **Timing and independence.** The author wrote the loader, the two articles and this correction; the comparisons were chosen after the fault was found. No outside person has checked the work.
- **One machine.** Results come from one computer with one version of each package.

## Conclusions

A loader that decided data type from which columns held values, and grouped by analysis number alone, misread the data type of more than a third of the analyses in a collection of Cochrane meta-analyses and merged comparisons in four fifths. The corrected rule reproduces Cochrane's own study estimates. With it, the proportion of analyses whose significance verdict depends on the random-effects method is 15.9%, about twice the published 8.2%, and the second article's median decay ratio is 0.76 rather than 0.66. The published figures in the two articles that used the loader should be corrected [OWNER TO CONFIRM]. A reproduction check of an inferred type against a stored quantity should be routine in meta-research code.

## Abbreviations

GIV, generic inverse variance; HKSJ, Hartung-Knapp-Sidik-Jonkman; REML, restricted maximum likelihood; DL, DerSimonian-Laird; MD, mean difference; SMD, standardised mean difference; MID, minimal important difference; k, number of studies in an analysis.

## Declarations

**Author contributions (CRediT):** [OWNER TO CONFIRM: roles actually performed by each named author; the AI system is not an author]. Suggested for the owner to accept or change: Mahmood Ahmad: conceptualization, supervision, writing (review and editing).

**Funding:** [OWNER TO CONFIRM: funding, or "No specific funding was received."]

**Competing interests:** The author wrote the loader and the two articles corrected here, and is the maintainer of the Pairwise70 package [OWNER TO CONFIRM]. The author is an editor of the journal that published the two articles and to which this paper is submitted [OWNER TO CONFIRM]; the paper must be handled by an independent editor, with outside peer review, and the author must take no part in editorial decisions about it or about the correction of the earlier articles. [OWNER TO CONFIRM: any other interests.]

**Ethics approval and consent:** The study used aggregate data from published reviews. No individual participant data were used and ethics committee approval was not sought [OWNER TO CONFIRM].

**Consent for publication:** Not applicable.

**Data availability:** Per-analysis results (identifiers, assigned types, fault flags, validation results, flips) are in `results/`. The study-level data come from Cochrane reviews and are not redistributed here; each review can be found through its identifier in the Cochrane Library. [OWNER TO CONFIRM: repository, DOI and licence for the supplementary files, and whether Pairwise70 may be cited or shared.]

**Code availability:** All analysis, checking, figure and build code is in `code/`; the old and corrected loaders are `code/loader_old.py` and `code/loader_fixed.py`; the pipeline of the first article was used unchanged from its repository. [OWNER TO CONFIRM: public repository and archived DOI.]

**Use of AI:** An AI agent (Claude, through Claude Code) did the drafting and computation for this article under the author's direction: it wrote the scripts in `code/`, ran the single-fault pipeline runs, the validation, the re-implementation check and the recomputation of the second article, read the earlier outputs, and drafted the text. The earlier old and corrected pipeline runs were produced by an earlier AI session on the same project. The re-implementation check was written by the same AI system and is a software check, not independent human verification. No human peer review has taken place. AI is not an author. [OWNER TO CONFIRM wording, and that the author has checked the content and takes responsibility for it.]

**Acknowledgements:** [OWNER TO CONFIRM, or "None."]

## Supplementary material

- CHECKS.md: every number in this article, with the file and command that produced it.
- CHECKLIST.md: reporting checklist and its honest fit.
- results/: all output files named in CHECKS.md.
- code/: scripts 01 to 09, both loaders, the unchanged original script of the second article, `make_variants.py`, `run_ablation.sh`.

## Figure legends and figures

![Two bar charts. A: of 21,288 analyses, 2,300 (10.8 per cent) were touched by neither fault, 1,401 (6.6) by the data type fault only, 11,437 (53.7) by merging only and 6,150 (28.9) by both. B: the old rule read 6,267 continuous and 1,219 generic inverse variance analyses as binary, 64 generic inverse variance as continuous and 1 binary as continuous.](figures/figure1_faults.png)

**Figure 1.** Analyses touched by each fault. A: by fault class. B: data type misreads by type pair (true type read as old type).

![Grouped bars of the percentage of study rows reproducing Cochrane's stored estimate, old rule against corrected rule. Binary analyses: 98.1 and 98.1. Continuous: 24.3 and 100. Generic inverse variance: 16.0 and 100.](figures/figure2_validation.png)

**Figure 2.** Study rows reproducing Cochrane's stored study estimate, by true data type, under the old and the corrected rule.

![Two panels of grouped bars with 95 per cent Wilson intervals, published against corrected percentage of analyses whose significance verdict changes. A, by data type: binary 7.0 and 13.0, continuous 17.2 and 20.2, generic inverse variance 15.8 and 18.1. B, by number of studies: fewer than 5, 12.1 and 19.9; 5 to 9, 7.9 and 14.8; 10 to 19, 5.7 and 8.3; 20 or more, 3.8 and 4.8.](figures/figure3_flip_rates.png)

**Figure 3.** Significance verdict changes (tier 1), published against corrected, by data type and number of studies. Intervals are Wilson intervals and ignore clustering by review.

![Four bars of the percentage of analyses whose significance verdict changes: published, both faults, 8.2; type rule fixed only, 13.4; grouping fixed only, @@G_PCT@@; both fixed, 15.9.](figures/figure4_ablation.png)

**Figure 4.** Effect of fixing each fault alone on the tier-1 change rate. Intervals are Wilson intervals and ignore clustering by review.

![Two cumulative distribution curves of the decay ratio between 0 and 4, published and corrected. The published curve lies above the corrected curve over most of the range, with medians 0.66 and 0.76; both cross the value 1 at about two thirds and about 65 per cent.](figures/figure5_mem_decay.png)

**Figure 5.** Cumulative distribution of the decay ratio (ratios of at most 10), second article, published against corrected.

## References

1. DerSimonian R, Laird N. Meta-analysis in clinical trials. Control Clin Trials. 1986;7:177-188. doi:10.1016/0197-2456(86)90046-2.
2. Hartung J, Knapp G. On tests of the overall treatment effect in meta-analysis with normally distributed responses. Stat Med. 2001;20:1771-1782. doi:10.1002/sim.791.
3. Sidik K, Jonkman JN. A simple confidence interval for meta-analysis. Stat Med. 2002;21:3153-3159. doi:10.1002/sim.1262.
4. IntHout J, Ioannidis JPA, Borm GF. The Hartung-Knapp-Sidik-Jonkman method for random effects meta-analysis is straightforward and considerably outperforms the standard DerSimonian-Laird method. BMC Med Res Methodol. 2014;14:25. doi:10.1186/1471-2288-14-25. PMID: 24548571.
5. Röver C, Knapp G, Friede T. Hartung-Knapp-Sidik-Jonkman approach and its modification for random-effects meta-analysis with few studies. BMC Med Res Methodol. 2015;15:99. doi:10.1186/s12874-015-0091-1. PMID: 26573817.
6. Viechtbauer W. Conducting meta-analyses in R with the metafor package. J Stat Softw. 2010;36(3):1-48. doi:10.18637/jss.v036.i03.
7. Langan D, Higgins JPT, Jackson D, Bowden J, Veroniki AA, Kontopantelis E, et al. A comparison of heterogeneity variance estimators in simulated random-effects meta-analyses. Res Synth Methods. 2019;10:83-98. doi:10.1002/jrsm.1316.
8. Higgins JPT, Thompson SG, Spiegelhalter DJ. A re-evaluation of random-effects meta-analysis. J R Stat Soc Ser A Stat Soc. 2009;172:137-159. doi:10.1111/j.1467-985X.2008.00552.x. PMID: 19381330.
9. Mathes T, Klaßen P, Pieper D. Frequency of data extraction errors and methods to increase data extraction quality: a methodological review. BMC Med Res Methodol. 2017;17(1). doi:10.1186/s12874-017-0431-4. PMID: 29179685.
10. Ziemann M, Eren Y, El-Osta A. Gene name errors are widespread in the scientific literature. Genome Biol. 2016;17(1). doi:10.1186/s13059-016-1044-7. PMID: 27552985.
11. Abeysooriya M, Soria M, Kasu MS, Ziemann M. Gene name errors: lessons not learned. PLoS Comput Biol. 2021;17:e1008984. doi:10.1371/journal.pcbi.1008984. PMID: 34329294.
12. Murad MH, Wang Z. Guidelines for reporting meta-epidemiological methodology research. Evid Based Med. 2017;22:139-142. doi:10.1136/ebmed-2017-110713. PMID: 28701372.
13. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370:1453-1457. doi:10.1016/S0140-6736(07)61602-X.

## Appendix 1. Reporting topics and their fit

No published reporting guideline is specific to the correction of a computational pipeline in meta-research. The topics below are those of Murad and Wang [12], with the STROBE items [13] that apply to analyses of existing data; the wording is ours and is not either checklist.

| Topic | Reported in |
|---|---|
| Title and abstract identify a re-analysis and correction | Title; Abstract |
| Rationale and objectives | Introduction |
| Plan, and its timing | Methods: Design and reporting (no protocol; comparisons chosen after the fault was found) |
| Source of data | Methods: Corpus; Limitations |
| Eligibility and selection | Methods; Results: denominators |
| Data handling and effect measures | Methods: faults, rule, re-analysis |
| Statistical methods and outcome definitions | Methods |
| Non-independence within reviews | Methods: resampling reviews |
| Sensitivity analyses | Results: each fault alone; single overall estimate |
| Checks of calculations | Methods and Results: validation; re-implementation |
| Risk of bias of studies | Not applicable: the comparison is of arithmetic on the same data |
| Results with uncertainty | Results; Tables 1 to 5 |
| Limitations | Limitations |
| Funding, interests, data and code | Declarations |
