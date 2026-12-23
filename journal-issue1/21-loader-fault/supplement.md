# Supplement. Two faults in a data-reading program and their effect on two published meta-research articles

Reference numbers refer to the main article. All analyses described as post hoc were chosen after the corrected headline was seen.

## Further methods

### Timing and versions

(i) The pipeline of the first article, with its definitions of the three kinds of change, its two methods and its table of minimal important differences: repository `cochrane-modern-re`, commit 1d0a84f, 13 June 2026. (ii) The pipeline of the second article: repository `mem-ecosystem-model`, commit 91fb8ac, 13 June 2026. (iii) The corrected loader: MetaAudit branch `fix-loader-grouping`, commit 18a3559, 8 December 2026 19:21 UTC, the only commit on that branch after `master`; `code/loader_fixed.py` is byte-identical to that commit and `code/loader_old.py` to `master` (7ebdc18), apart from line endings. The corrected rule has not changed since. The old and the corrected pipeline outputs were written on 9 December 2026 between 00:02 and 00:32 UTC, after the commit. The validation, the single-fault runs and the subgroup and standardised mean difference checks were run on 9 December, and the estimator and interval analyses on 10 December. The check of the unmatched binary rows (`code/21_unmatched_binary.py`) and the review-resampled interval for the correlation (`code/22_cluster_r.py`) were added on 22 December 2026, after all other results were known (post hoc). File times are weaker evidence than a registered protocol, and the folder of this study was not under version control while the work was done.

### Validation

For every study row with a stored Mean (102,199 rows in 20,555 analyses), we recomputed the study estimate from the raw columns under the data type assigned by a rule, with the candidate effect measures of that type: for binary data odds ratio, risk ratio, risk difference (0.5 added to every cell of a study if any cell is zero, studies with no events or all events in both arms excluded) and Peto odds ratio from the stored observed-minus-expected and variance columns; for continuous data mean difference and Hedges-adjusted standardised mean difference; for generic inverse variance data the stored effect or its exponential. A row matched if the recomputed value equalled the stored Mean to a relative tolerance of 1e-4 plus 1e-6 absolute. For each analysis the single measure matching the most rows was taken, so each rule had the same freedom. We report the proportion of rows matched by type, under the corrected rule and under the old rule (the type the old loader gave to the analysis's merged group). For binary data the old and the corrected rule give the same type, so the check adds nothing there, and choosing the best of several measures gives each rule some freedom to match. A list of 30 randomly chosen analyses (identifiers and flags only) is provided for comparison by hand with the published forest plots; we have not made that comparison. The script that regenerates their study rows locally is supplied; the rows are not shipped [OWNER TO CONFIRM: whether they may be released].

### Comparators, matched units and benchmark

Estimators of the between-study variance differ in bias and in how often they return zero, as simulation studies show [16]. The first article's comparator bundles three choices: the estimator of the between-study variance (REML), the HKSJ interval with t on k-1 degrees of freedom, and a floor on its standard error. To see which of them moves the verdict, we fitted every analysis that either loader produced (13,308 corrected, 6,386 old) with nine comparators, each compared with the same baseline (DerSimonian-Laird variance, Wald interval): REML with HKSJ, floored (the first article's comparator) and not floored (metafor `test = "knha"` as it is); REML with Wald; DerSimonian-Laird variance with HKSJ, floored and not floored; Paule-Mandel variance with HKSJ, floored and not floored; maximum likelihood (ML) with Wald; and Sidik-Jonkman with Wald. REML is the restricted likelihood solved by metafor, not a score approximation to it. The floor is the one of the first article: the HKSJ standard error is replaced by the Wald standard error at the same variance estimate when it is smaller, and the t critical value is kept. The significance verdict is whether the 95% interval excludes zero. We report the share of analyses whose verdict differs from the baseline, with intervals from resampling reviews, overall, by k (2, 3, 4, 5 to 9, 10 to 19, 20 or more) and for k of at least 5. Where an estimator did not converge the analysis is dropped for that comparator only.

(i) The old and corrected rates are computed on different units (merged groups and analyses). We therefore compared the type rule on identical units: the corrected run against variant G on the analyses present in both, and the old run against variant T on the merged groups present in both. (ii) To test whether zero between-study variance explains the low old rate, we split the first article's comparison, floored and not floored, by whether the DerSimonian-Laird variance estimate is zero. (iii) The pipeline pools every binary analysis as a log odds ratio although most stored estimates are risk ratios; we re-expressed every binary analysis of the corrected loader as a log risk ratio (same per-study 0.5 correction) and repeated the comparison. (iv) As a benchmark we computed the share of analyses with at least 3 studies and a significant DerSimonian-Laird result that were not significant with the HKSJ interval, the quantity reported by IntHout and colleagues [10]. The effect-measure scale of standardised mean differences and the pooling of subgroup rows were not changed in the main results; their effects are reported by exclusion or stratification.

The single-fault runs keep the other fault, so their units differ from both main runs: variant T has the old grouping with the corrected type rule, and variant G the corrected grouping with the old type rule. The classification of differences above the minimal important difference was re-executed with the pipeline's own classifier and gave 38 of 1,332 (corrected) and 27 of 688 (old), as stored. For the headline the review-resampled interval to two decimals is 14.79 to 17.05.

## Further results

### Faults and validation

Judging each corrected analysis on its own with the old rule, without any merging, would still have misread 6,669 of the 21,288; the 7,551 above also includes types that merging itself changed. Of the 6,687 groups the old rule called binary, 2,159 held no events at all; by values 77 of these are binary analyses with no events, and 2,082 are not (1,689 continuous and 393 generic inverse variance).

In binary analyses 51,898 of 52,903 rows matched (98.1%; 10,888 of 11,206 analyses with every row matched). Of the 1,005 unmatched binary rows, in 318 analyses from 64 reviews, 391 had a zero cell. The Peto odds ratio computed from the counts, added after the main check (22 December 2026, post hoc), explains most of them (below). For the 7,520 analyses whose type the old rule got wrong and that have a stored estimate, the corrected rule matched all 39,043 rows; the old rule matched 919 (2.4%). The best-matching measure in the main check was the risk ratio in 9,829 binary analyses, the odds ratio in 1,258, the risk difference in 115 and the Peto odds ratio in 4; the mean difference in 6,467 and standardised mean difference in 1,383 continuous analyses; and the stored effect on the log scale in 575 and exponentiated in 924 generic inverse variance analyses.

The comparator converged in 13,249 of the 13,308 loaded analyses (6,305 of 6,386 before). Of the loaded analyses, 7,585 were binary, 4,615 continuous and 1,108 generic inverse variance (old: 5,669, 616 and 101).

| Verdict changed, by data type | Original run | Corrected |
|---|---|---|
| Binary | 7.0% | 13.0% |
| Continuous | 17.2% | 20.2% |
| Generic inverse variance | 15.8% | 18.1% |

The article did not publish these rates by data type; they are from its stored outputs.

### Why the old figure was low

In the old output the analyses touched by the type fault rarely changed verdict (type fault only: 2 of 939, 0.2%; both faults: 18 of 866, 2.1%), against 9.1% (257 of 2,820) for merged groups with the type read correctly and 14.1% (237 of 1,680) for analyses untouched by either fault. All 939 type-only analyses had a between-study variance estimated as zero by the DerSimonian-Laird method (and 92.8% of those with both faults), which is what one expects of effects that depend on arm sizes only; we did not test that explanation directly. Where the variance is zero the two methods give the same pooled estimate, and the verdict can change only through the wider interval of the Hartung-Knapp-Sidik-Jonkman method. So the old run counted several thousand analyses with almost no chance of a change, and they diluted the rate (Table S1).

**Table S1.** Significance verdict changes by what the old loader did to the analysis (corrected output, left; old output, right).

| What the old loader did | Corrected output: analyses compared, changed (%) | Old output: analyses compared, changed (%) |
|---|---|---|
| Neither fault | 1,679; 237 (14.1) | 1,680; 237 (14.1) |
| Type misread only | 935; 210 (22.5) | 939; 2 (0.2) |
| Merged only | 6,941; 960 (13.8) | 2,820; 257 (9.1) |
| Both | 3,694; 701 (19.0) | 866; 18 (2.1) |

The left block classifies each corrected analysis by what the old loader did to it; the right block classifies each old analysis by the type its merged group should have had; the two blocks therefore describe different units; the first row differs by one analysis only (1,679 against 1,680). For the 1,685 analyses untouched by both faults, old and new outputs agreed in the pooled estimate, the HKSJ interval and the verdict in every case (1,685 of 1,685; 1,679 of them have a significance verdict in the new output and 1,680 groups in the old, the rest have no significance verdict), which shows that the pipeline itself behaved the same and the difference comes from the loader.

### Each fault alone and matched units

With only the type rule fixed (old grouping) the proportion was 13.4% (838 of 6,276). With only the grouping fixed (old type rule) it was 9.7% (1,287 of 13,272). Both fixed: 15.9% (Figure S2). The faults interact, since merging changes the number of studies and the type decides which data are used, so the two single-fault differences do not add up to the total.

The old and corrected rates describe different units (6,305 merged groups and 13,249 analyses), so the single-fault runs were compared on identical units. On the 13,248 analyses present both in the corrected run and in variant G (correct grouping, old type rule) the verdict changed in 15.9% (2,108; 95% interval 14.8 to 17.0) with the corrected type rule and in 9.7% (1,287; 8.6 to 10.9) with the old rule; the verdicts differed in 827 analyses. On the 6,247 merged groups present both in the old run and in variant T (old grouping, corrected type rule) the rate was 8.2% (509; 7.2 to 9.1) with the old rule and 13.3% (833; 12.2 to 14.5) with the corrected rule; the verdicts differed in 360. The type fault alone therefore raises the rate by about five to six points on identical units, with either grouping. The effect of the grouping fault alone is not identified: merging changes the units, so no matched set exists, and the two single-fault runs do not add up to the total.

### Binary rows that did not reproduce (post hoc, 22 December 2026)

The main check could not reproduce 1,005 study rows of 318 binary analyses (64 reviews). Cochrane stores the observed-minus-expected and variance columns of the Peto method as empty for these rows, so the main check could not test it. We therefore recomputed the Peto odds ratio from the four counts (observed events minus expected under the hypergeometric distribution, divided by its variance), with the same tolerance and the same rule of one best measure per analysis (`code/21_unmatched_binary.py`; per-analysis results in `results/unmatched_binary_by_analysis.csv`).

With it, 1,548 of the 1,671 rows of these 318 analyses matched, against 666 before: 882 of the 1,005 unmatched rows are explained. In 245 analyses every row matched a Peto odds ratio; the other 73 analyses (123 rows still unmatched, 117 with a zero cell) matched best as a risk ratio (51) or an odds ratio (22). Over all binary analyses 52,780 of 52,903 rows then match. The 73 analyses probably use a zero-cell rule that differs from ours; we did not test this.

The pipeline pools every binary analysis as an ordinary log odds ratio with 0.5 added to zero cells, so the 245 Peto analyses are pooled by a method other than the one Cochrane used. To bound the effect on the headline, we removed all 318 analyses (234 of the 13,308 loaded corrected analyses; 168 of the 6,386 old merged groups, removed if any constituent analysis is in the set) and recomputed the proportion whose significance verdict changed (95% interval by resampling reviews, 2,000 resamples).

**Table S4.** Significance verdict changed, with and without the 318 binary analyses whose stored estimate the main check did not reproduce.

| Run | All analyses: % (changed/compared) | Without the 318 analyses: % (changed/compared) | Without, 95% interval | Only the 318 analyses: % (changed/compared) |
|---|---|---|---|---|
| Corrected | 15.9 (2,108/13,249) | 16.0 (2,085/13,015) | 14.9 to 17.2 | 9.8 (23/234) |
| Old | 8.2 (514/6,305) | 8.2 (505/6,141) | 7.2 to 9.3 | not computed |

The headline therefore does not depend on these analyses. The 234 corrected analyses in the set changed less often (9.8%, 23 of 234; 2.7 to 17.4), but they are too few to affect the total.

### Subgroup pooling and standardised mean differences

Of the 13,308 loaded analyses, 9,773 (73.4%) have a single overall estimate by the weight criterion; the other 26.6% pool rows from several subgroups. In the 9,773 the verdict changed in 16.9% (1,645 of the 9,732 with a comparable verdict); direction in 0.5% (44); clinically important in 3.4% (36 of 1,062). In the remaining analyses 13.2% (463 of 3,517). The rate is not lower where there is a single overall estimate, so pooling of subgroup rows does not account for the headline; it remains in the pipeline. A second check, added post hoc, concerns the 1,383 continuous analyses whose stored estimate is a standardised mean difference but which the pipeline pools as raw mean differences: excluding them the verdict changed in 15.8% (1,892 of 11,970); among continuous analyses whose stored estimate is a mean difference it changed in 21.4% (713 of 3,327), against 16.9% (216 of 1,279) for the standardised ones. The headline does not depend on these analyses; they remain pooled as raw mean differences in the main results.

### Estimators and intervals

**Table S2.** Share of analyses (%) whose significance verdict differs from DL with a Wald interval, by comparator (number changed / number compared).

| Comparator | Old loader % (changed/compared) | Corrected loader % (changed/compared) | Corrected, 95% interval | Old, k at least 5 | Corrected, k at least 5 |
|---|---|---|---|---|---|
| REML, HKSJ, floored (first article) | 8.2 (514/6,305) | 15.9 (2,108/13,249) | 14.8 to 17.0 | 6.0 | 11.2 |
| REML, HKSJ, not floored | 13.8 (873/6,305) | 15.0 (1,992/13,249) | 14.1 to 16.0 | 14.1 | 11.1 |
| REML, Wald | 1.5 (97/6,305) | 2.5 (328/13,249) | 2.0 to 3.0 | 2.0 | 3.9 |
| DL variance, HKSJ, floored | 7.5 (479/6,386) | 15.7 (2,092/13,308) | 14.6 to 16.9 | 5.3 | 11.0 |
| DL variance, HKSJ, not floored | 13.7 (877/6,386) | 15.0 (1,999/13,308) | 14.1 to 16.0 | 14.0 | 11.3 |
| Paule-Mandel, HKSJ, floored | 7.4 (473/6,365) | 15.7 (2,077/13,247) | 14.6 to 16.8 | 5.2 | 11.0 |
| Paule-Mandel, HKSJ, not floored | 14.0 (890/6,365) | 15.2 (2,017/13,247) | 14.4 to 16.2 | 14.4 | 11.6 |
| ML, Wald | 2.8 (180/6,362) | 5.0 (665/13,295) | 4.5 to 5.5 | 2.6 | 4.6 |
| Sidik-Jonkman, Wald | 5.5 (352/6,386) | 7.0 (929/13,308) | 6.2 to 7.8 | 7.0 | 10.9 |

Without the floor, the Hartung-Knapp standard error was smaller than the Wald standard error at the same REML variance in 67.7% of corrected analyses (8,971 of 13,249) and 80.7% of old ones (5,087 of 6,305); this is the mechanism by which the floor changes the rate.

First, the corrected rate does not depend on which variance estimator is used with the HKSJ interval and the floor: 15.9% with REML, 15.7% with DerSimonian-Laird variance and 15.7% with Paule-Mandel. What moves the verdict is the interval, not the estimator: REML with a Wald interval changes the verdict in only 2.5% (328 of 13,249). Maximum likelihood with a Wald interval (5.0%) and Sidik-Jonkman with a Wald interval (7.0%) change it more, because their variance estimates differ more from the DerSimonian-Laird one (the variance estimate was zero in 47.8% of the analyses with DerSimonian-Laird, 47.6% with ML and 0.6% with Sidik-Jonkman). Second, the size of the correction depends on the floor. With the floor of the first article the rate nearly doubles, from 8.2% to 15.9%. Without the floor it rises from 13.8% to 15.0%, by 1.2 points. In the old data the unfloored interval gained significance in 537 analyses and lost it in 336; the floor removed nearly all the gains (3 left). In the corrected data the unfloored interval gained significance in 442 and lost it in 1,550; with the floor 29 and 2,079. So the published 8.2% was low partly because the loader fault and the floor acted together, and the corrected 15.9% is close to the unfloored 15.0%; we did not test why the floor mattered more in the old data, but its analyses had a DerSimonian-Laird variance of zero more often (63.8% against 47.8%). Third, the number of studies. With the first article's comparator the rate was 21.6%, 19.0% and 17.0% for 2, 3 and 4 studies (old 12.8%, 12.4% and 10.6%), and 11.2% (95% interval 9.8 to 12.6) for 5 or more (old 6.0%, 5.1 to 7.0). With the floor, the correction roughly doubles the rate at 5 or more studies as well, so the headline does not come from the small analyses. The high rate at 2 to 4 studies reflects the t critical value on 1 to 3 degrees of freedom (12.7 for two studies, against 1.96 for the Wald interval) more than a disagreement between estimators: REML with a Wald interval changed 0 of 3,642 verdicts at 2 studies. Fourth, the direction of the pooled effect changed in 62 analyses with REML, 60 with Paule-Mandel, 228 with ML and 261 with Sidik-Jonkman; the HKSJ interval with DerSimonian-Laird variance has the baseline estimate and changes none. Removing the older version of each of the four reviews present twice left the headline unchanged: corrected 15.9% (2,090 of 13,180; 69 analyses removed), old 8.2% (511 of 6,269; 36 removed).

Analyses with 2 to 4 studies are 54.1% of the corrected analyses (7,173 of 13,249) and 67.8% of the changes (1,430 of 2,108); in the old set they are 35.1% (2,215 of 6,305) and 51.9% (267 of 514). The rate for 5 or more studies (11.2% corrected, 6.0% old) is as much a headline as the overall rate. The three comparators that use the HKSJ interval with the floor share the same interval, so their agreement with each other (Table S2) is weak evidence of robustness; the comparators without HKSJ change 2.5% to 7.0% of verdicts, and the unfloored HKSJ comparators are the independent check on the floor (15.0% to 15.2% corrected). A permutation or Bayesian comparator was not run.

### Whether zero between-study variance explains the low old rate

Among corrected analyses with a DerSimonian-Laird variance above zero (6,941) the first article's comparator changed 15.6% of verdicts with the floor and 15.0% without; with variance zero (6,308) 16.3% and 15.0%. Among old analyses with variance above zero (2,296) the figures were 10.9% and 9.4%; with variance zero (4,009) 6.6% and 16.4%. The floor suppresses the old rate chiefly where the variance estimate is zero. But old analyses with a positive variance also changed less often than corrected ones (10.9% against 15.6%), so a dilution by zero-variance analyses does not account for the whole difference, and we cannot say what does; the old and corrected sets also differ in composition.

### Benchmark

IntHout and colleagues [10] reported, for 689 Cochrane meta-analyses with at least 3 studies, that 25.1% of the findings significant with DerSimonian-Laird were not significant with HKSJ. In the corrected data, among analyses with at least 3 studies and a significant DerSimonian-Laird result, 24.2% (968 of 4,006) were not significant with DerSimonian-Laird variance and an unfloored HKSJ interval, and 32.6% (1,305) with the floor; in the old data 15.6% (242 of 1,548) and 23.3% (361). The sets of reviews and the denominators differ, so the agreement is approximate.

### Effect measure of binary analyses

Re-expressing every binary analysis of the corrected loader as a log risk ratio (the stored measure of most of them) gave a verdict change in 13.1% (985 of 7,536; 95% interval 11.8 to 14.4) with the first article's comparator, against 13.0% (979 of 7,523) for the same analyses as log odds ratios; 13.8% (894 of 6,469) among those whose stored measure is a risk ratio; and 13.4% without the floor. The choice of binary effect measure therefore does not move the rate. Together with the checks on subgroup pooling and on standardised mean differences above, this bounds the three remaining pipeline limitations for the headline (15.8% to 16.9% on excluding the subgroup-pooled or standardised-mean-difference analyses, against 15.9% overall; the binary analyses alone 13.0% to 13.8% under the three measures), but none of them is fixed in the main results, and the continuous and generic inverse variance analyses are still pooled on the scale the pipeline assumes.

### Check of the stored results

In the random sample of 1,200 analyses, 1,197 could be recomputed (three were not converged or had too few valid studies). The Python re-implementation agreed with the stored verdict in all 1,197 (204 changes in both). The DerSimonian-Laird estimates agreed to 2.4e-13; the REML-HKSJ estimates to 1.4e-5 at worst, and interval limits to 0.27% of interval width at worst (eight analyses above 1e-4), a difference we attribute to the optimiser tolerance of our re-implementation without having shown it.

### Figures

![Two panels of grouped bars with 95 per cent Wilson intervals, original run against corrected percentage of analyses whose significance verdict changes. A, by data type: binary 7.0 and 13.0, continuous 17.2 and 20.2, generic inverse variance 15.8 and 18.1. B, by number of studies: fewer than 5, 12.1 and 19.9; 5 to 9, 7.9 and 14.8; 10 to 19, 5.7 and 8.3; 20 or more, 3.8 and 4.8.](figures/figure3_flip_rates.png)

**Figure S1.** Significance verdict changes, original run against corrected, by data type and number of studies. Wilson intervals, ignoring clustering by review.

![Four bars of the percentage of analyses whose significance verdict changes: original run, both faults, 8.2; type rule fixed only, 13.4; grouping fixed only, 9.7; both fixed, 15.9.](figures/figure4_ablation.png)

**Figure S2.** Effect of fixing each fault alone on the share of changed verdicts. Wilson intervals, ignoring clustering by review.

![Two cumulative distribution curves of the decay ratio between 0 and 4, original run and corrected. The original curve lies above the corrected curve over most of the range, with medians 0.66 and 0.76; both cross the value 1 at about two thirds and about 65 per cent.](figures/figure5_mem_decay.png)

**Figure S3.** Cumulative distribution of the decay ratio (ratios of at most 10), second article, original run against corrected.

## Reporting topics

No published reporting guideline is specific to the correction of a computational pipeline in meta-research. The topics below are those of Murad and Wang [13], used by analogy, with the STROBE items [14] that apply to analyses of existing data; the wording is ours and is not either checklist.

**Table S3.** Reporting topics and where each is reported.

| Topic | Reported in |
|---|---|
| Title and abstract identify a re-analysis and correction | Title; Abstract |
| Rationale and objectives | Introduction |
| Plan, and its timing | Methods: Design; Supplement: Timing and versions |
| Source of data | Methods: Corpus; Limitations |
| Eligibility and selection | Methods; Results |
| Data handling and effect measures | Methods: faults, rule, re-analyses |
| Statistical methods and outcome definitions | Methods; Supplement: Further methods |
| Non-independence within reviews | Methods: resampling reviews |
| Sensitivity analyses | Results: First article; Supplement |
| Checks of calculations | Methods: Validation; Supplement: Check of the stored results |
| Risk of bias of studies | Not applicable: the comparison is of arithmetic on the same data |
| Results with uncertainty | Results; Tables 1 to 6, S1 and S2 |
| Limitations | Limitations |
| Funding, interests, data and code | Declarations |
