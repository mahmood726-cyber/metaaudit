# Two faults in a data-reading program and their effect on two published meta-research articles: a correction and re-analysis

**Article type:** Research note (meta-research; correction and re-analysis of earlier published analyses) [OWNER TO CONFIRM: article type to be used by the journal].

**Author:** [OWNER TO CONFIRM: full author list and order; as a journal editor the author should consider not being sole or senior author]

**Affiliations:** [OWNER TO CONFIRM]

**ORCID:** [OWNER TO CONFIRM]

**Correspondence:** [OWNER TO CONFIRM: name and e-mail address to publish]

**Running head:** Data loader faults

**Keywords:** Meta-Analysis as Topic; Data Accuracy; Reproducibility of Results; Software Validation; Systematic Reviews as Topic

## Abstract

**Background:** A program that read data from Cochrane reviews had two faults that produced no error message. It decided the type of data from which columns existed, not from what they contained, and it combined analyses that shared a number. The author had used it for two published articles.

**Methods:** We re-read 595 Cochrane review data files with the old and a corrected program, checked the corrected data types against the study results that Cochrane stores, and repeated both articles' analyses. These checks were planned after the faults were found.

**Results:** Of 21,288 analyses, 7,551 (35.5%) had been read as the wrong type of data and 17,587 (82.6%) had been combined with another analysis. The corrected reading reproduced 99.0% of 102,199 stored study results, against 61.7% before. The first article compared two ways of calculating a 95% confidence interval and reported that they disagreed about statistical significance in 8.2% of analyses; after correction this was 15.9% (95% interval 14.8 to 17.0). The two figures are for different sets of analyses (6,305 before and 13,249 after), because the faults changed which analyses exist. The figure depends on one of its method choices, a rule stopping the second interval from being narrower than a simpler one: without that rule it was 13.8% before and 15.0% after. In the second article, the typical ratio of the final to the early treatment effect changed from 0.66 to 0.76, the share of effects that shrank from 67.3% to 65.0%, and the share that reversed direction from 25.1% to 19.5%.

**Conclusions:** Several published figures in both articles are wrong and need correction. Other known weaknesses of the original analyses remain. The author wrote the program and both articles and sits on the journal's editorial board, so independent editorial handling is required.

## Introduction

Meta-research on the Cochrane Database of Systematic Reviews rests on software that turns each review's tables into analysable data. Errors at this step are easy to miss: the output is still numbers, the code still runs, and every later step treats the numbers as correct. In other fields, spreadsheet software silently converted gene names into dates, and the damage appeared in the supplementary files of many published papers [1,2]. In evidence synthesis, errors in extracting data from trials are frequent and can change conclusions [3,4].

The author wrote a loader for the Pairwise70 collection, which holds study-level data from Cochrane reviews, and used it in two short articles published in Synthēsis, on whose editorial board the author sits [5,6]. The first asked whether replacing the DerSimonian-Laird (DL) method [7] by restricted maximum likelihood (REML) with a Hartung-Knapp-Sidik-Jonkman (HKSJ) interval [8-10], floored so that it is never narrower than the usual (Wald) interval at the same between-study variance [11], and with a prediction interval [12], changes the conclusions of Cochrane meta-analyses; it reported that the significance verdict changed in 8.2% of analyses. The second asked whether early pooled effects shrink as evidence accumulates; it reported a median ratio of final to early effect of 0.66 and shrinkage in 67.3%. In December 2026 we found two faults in the loader. Here we describe them, measure how many analyses they touched, check a corrected rule against data stored in the collection, and recompute the figures of both articles. Only these two faults are corrected, so the corrected figures are re-analysed figures, not true values.

## Methods

### Design

This is a re-analysis and software-validation study of secondary aggregate data. No reporting guideline fits it exactly; we used, by analogy, the topics of Murad and Wang [13] and the applicable STROBE items [14] (Supplement). No protocol was registered. The two article pipelines and the corrected loader were fixed in version control before the corrected results existed: `cochrane-modern-re` commit 1d0a84f (13 June 2026) and `mem-ecosystem-model` commit 91fb8ac (13 June 2026) for the two pipelines, and MetaAudit commit 18a3559 (8 December 2026, 19:21 UTC) for the corrected loader; the corrected outputs were written on 9 December 2026 (Supplement). The old results were already known, and the validation, the single-fault runs and all sensitivity analyses were chosen after the corrected headline was seen (post hoc). The check of the unmatched binary rows, the exclusion of those analyses and the review-resampled interval for the correlation in the second article were added on 22 December 2026, also post hoc.

### Corpus and faults

We used the 595 review files of the Pairwise70 collection on the author's computer [OWNER TO CONFIRM: how and when the files were obtained, the licence and terms of use of the underlying Cochrane content, and whether the collection may be shared]: 595 files with 591 distinct Cochrane review identifiers (four reviews appear in two versions, both kept). The collection's README says 501 reviews; we could not reproduce that number. A **corrected analysis** is one combination of review, comparison (Analysis.group) and analysis number, as the corrected rule defines it; there are 21,288. The type the corrected rule gives is called the corrected type. Neither is shown to be the true one: the validation below supports the type but cannot prove it.

*Fault 1, data type.* The old loader called an analysis binary whenever the columns for event counts existed and held any non-missing value; failing that, continuous if the mean column held any value; failing that, generic inverse variance. Unused columns usually hold 0 rather than a missing value, so a continuous analysis was often read as binary data with no events in either arm. Its study effects then depend on the arm sizes, not on the outcome.

*Fault 2, grouping.* The old loader grouped rows by analysis number alone. Analysis numbers restart in every comparison, so analyses from different comparisons were pooled.

*Corrected rule.* Grouping is by comparison and analysis number. The type is judged from values: generic inverse variance if some row has a non-zero effect and a positive standard error; binary if any event count is above zero; continuous if any standard deviation is above zero; generic inverse variance if any standard error is above zero; otherwise binary if the arm sizes are positive, otherwise by which columns exist.

### Validation

Cochrane stores an estimate for most study rows. For every such row we recomputed it from the raw columns under the type assigned by a rule, trying the effect measures of that type and keeping, for each analysis, the one that matched most rows (tolerance and measures in the Supplement). A wrong type rule cannot reproduce the stored value. This checks the data type, not the pooling. It cannot discriminate between the rules for binary analyses: the old and the corrected rule give the same type to all but one of them (Table 1), and because the best-matching measure is chosen per analysis from several, a high match rate is expected for any binary analysis whose type is right and is weak evidence by itself. The evidence that separates the rules lies in the continuous and generic inverse variance (GIV) rows (Table 2).

### Re-analysis of the first article

For each analysis the article's pipeline computes a study effect (log odds ratio for binary data, mean difference for continuous data, the stored effect for generic inverse variance data) and requires at least two studies. For binary data 0.5 is added to all four cells of a study when at least one cell is zero (the same rule in the validation, in the second article's script and, by its own function, in the first article's pipeline). It compares DL with a Wald interval (baseline) against REML with a floored HKSJ interval using t on k-1 degrees of freedom, where k is the number of studies. It records whether the verdict on significance changes (one 95% interval excludes no effect and the other does not), whether the direction of the pooled effect changes, and whether the two estimates differ by more than a minimal important difference (available for a minority of analyses). The old and corrected results had been produced with the old and corrected loader. We re-fitted both methods to every analysis in our own script using metafor [15], which reproduced the stored estimates and interval limits to within 1e-9 and the counts of verdict and direction changes exactly. Post hoc, we compared the baseline with eight further estimator and interval combinations, because variance estimators differ in bias and in how often they return zero [16]. We also ran the pipeline with one fault fixed at a time. Intervals for proportions come from resampling whole reviews (2,000 resamples), because analyses within a review are not independent.

### Re-analysis of the second article

The article's script groups rows by analysis and subgroup number, computes for groups with at least six studies a cumulative fixed-effect meta-analysis in order of year, and takes the decay ratio: the absolute final effect divided by the absolute effect after three studies. It treats a review as binary data if the event-count columns exist. We ran it unchanged on the Pairwise70 files of the 415 reviews behind its published velocity table (how fast studies accumulated), then changed two lines: grouping also uses the comparison, and a group is analysed as binary only if the corrected rule says so. Ratios of at most 10 are analysed; shrinkage is a ratio below 1; a sign reversal is a change of sign between early and final effect, and a meaningful reversal has both absolute log odds ratios above 0.2. Its publication-bias scores and composite index come from a file we could not recompute.

### Use of AI

An AI system (Claude, Anthropic, through Claude Code) wrote the analysis, checking and figure scripts, ran them and drafted the text, under the author's direction. Its checks of its own work are not independent human verification. In this paper "we" is a shorthand for the author together with the AI system working under the author's direction; the AI system is not an author, and the author alone is responsible for the content. "The author" is used where the author's own role matters (writing the loader and the two earlier articles, sitting on the editorial board).

## Results

### Analyses touched by the faults

The old grouping produced 7,545 groups from the 21,288 corrected analyses; 3,844 (50.9%) combined two or more comparisons and 1,433 combined different data types. By the corrected rule the analyses are 11,903 binary, 7,861 continuous and 1,524 generic inverse variance; the old rule called 6,687 of the 7,545 groups binary (Table 1, Figure 1).

**Table 1.** Analyses touched by each fault (n = 21,288 corrected analyses).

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

### Validation of the corrected rule

Under the corrected rule 99.0% of the 102,199 study rows with a stored estimate reproduced Cochrane's value (Table 2, Figure 2). For binary analyses the old rule scored the same 98.1%, so this check does not separate the rules there; the discriminating rows are the continuous and GIV ones, where the old rule reproduced 24.3% and 16.0% and the corrected rule all of them. All continuous and generic inverse variance rows matched; 1,005 binary rows (318 analyses) did not. Post hoc, we recomputed the Peto odds ratio from the four counts, which the main check had not done (it used only the stored observed-minus-expected and variance columns, which are empty for these rows): this reproduced 882 of the 1,005 rows, and in 245 of the 318 analyses every row matches a Peto odds ratio. The remaining 123 rows lie in 73 analyses, 117 of them with a zero cell, and we did not test why they differ (a zero-cell rule other than ours is the likely reason). Without the 318 analyses the verdict changed in 16.0% (2,085 of 13,015; 14.9 to 17.2) of corrected analyses and 8.2% (505 of 6,141; 7.2 to 9.3) of old ones, against 15.9% and 8.2% with them (Supplement).

**Table 2.** Study rows reproducing Cochrane's stored estimate, by data type under the corrected rule.

| Group | Analyses | Rows with a stored estimate | Matched, corrected rule (%) | Matched, old rule (%) |
|---|---|---|---|---|
| Binary | 11,206 | 52,903 | 98.1 | 98.1 |
| Continuous | 7,850 | 39,466 | 100.0 | 24.3 |
| Generic inverse variance | 1,499 | 9,830 | 100.0 | 16.0 |
| All | 20,555 | 102,199 | 99.0 | 61.7 |
| Analyses the old rule misread | 7,520 | 39,043 | 100.0 | 2.4 |

### First article

The old loader produced 6,386 analyses with at least two usable studies from 582 reviews. The corrected loader produced 13,308 from 571 reviews; 7,980 of the 21,288 (37.5%) were skipped, 7,960 of them because they have a single study. The verdict on significance changed in 15.9% (2,108 of 13,249; 95% interval 14.8 to 17.0), against 8.2% (514 of 6,305; 7.2 to 9.1) in the original run (Table 3). Nearly all changes were losses of significance (2,079 of 2,108, 98.6%).

**Table 3.** First article: original run and corrected run.

| Quantity | Original run | Corrected |
|---|---|---|
| Reviews contributing | 582 | 571 |
| Analyses loaded (two or more studies) | 6,386 | 13,308 |
| Significance verdict changed | 8.2% (514/6,305) | 15.9% (2,108/13,249) |
| Its 95% interval, resampling reviews | 7.2 to 9.1 | 14.8 to 17.0 |
| Direction of pooled effect changed | 0.6% (36/6,305) | 0.5% (62/13,249) |
| Difference above the minimal important difference | 3.9% (27/688) | 2.9% (38/1,332) |
| Verdict changed, fewer than 5 studies | 12.1% | 19.9% |
| Verdict changed, 5 to 9 studies | 7.9% | 14.8% |
| Verdict changed, 10 to 19 studies | 5.7% | 8.3% |
| Verdict changed, 20 or more studies | 3.8% | 4.8% |

The article itself reports 6,386 analyses, 582 reviews, 8.2%, 0.6% and 3.9% (514 of 6,305 appears only in the metadata of its JATS XML file). The other values in the "Original run" column are from its stored outputs and were not published.

With only the type rule fixed the proportion was 13.4% (838 of 6,276); with only the grouping fixed it was 9.7% (1,287 of 13,272). On identical analyses or merged groups, correcting the type rule raised the rate by about five to six points; the effect of the grouping fault alone is not identified, because merging changes the units (Supplement).

**The interval and the floor.** Table 4 varies the comparator. The floored rate is similar with the DL or REML variance, whereas REML with a Wald interval changes few verdicts (2.5%): the disagreement comes mainly from the interval. The size of the correction depends on the floor. Without it the rate rose only from 13.8% to 15.0%. In the old data the unfloored interval gained significance in 537 analyses and lost it in 336, and the floor removed nearly all the gains (3 left); in the corrected data the figures were 442 and 1,550 without the floor and 29 and 2,079 with it.

**Table 4.** Share of analyses (%) whose significance verdict differs from DL with a Wald interval (number changed / number compared).

| Comparator | Old loader % (changed/compared) | Corrected loader % (changed/compared) | Corrected, 95% interval | Old, k at least 5 | Corrected, k at least 5 |
|---|---|---|---|---|---|
| REML, HKSJ, floored (first article) | 8.2 (514/6,305) | 15.9 (2,108/13,249) | 14.8 to 17.0 | 6.0 | 11.2 |
| REML, HKSJ, not floored | 13.8 (873/6,305) | 15.0 (1,992/13,249) | 14.1 to 16.0 | 14.1 | 11.1 |
| REML, Wald | 1.5 (97/6,305) | 2.5 (328/13,249) | 2.0 to 3.0 | 2.0 | 3.9 |
| DL variance, HKSJ, floored | 7.5 (479/6,386) | 15.7 (2,092/13,308) | 14.6 to 16.9 | 5.3 | 11.0 |

With the floor the rate was 21.6%, 19.0% and 17.0% for 2, 3 and 4 studies (original run 12.8%, 12.4% and 10.6%), and 11.2% (95% interval 9.8 to 12.6) for 5 or more (original run 6.0%, 5.1 to 7.0). The t interval on very few degrees of freedom explains why the level is high in small analyses, not why it rose: with the floor it also rose with five or more studies.

The corrected run still pools rows from several subgroups. In the 9,773 analyses with a single overall estimate the verdict changed in 16.9%. Excluding the 1,383 continuous analyses stored as standardised mean differences, which the pipeline pools as raw mean differences, it changed in 15.8%. Treating binary outcomes as risk ratios gave 13.1% against 13.0% for odds ratios in the same analyses. This matters for the scale: in the validation the measure that reproduced most stored rows was the risk ratio in 9,829 of the 11,206 binary analyses (87.7%), the odds ratio in 1,258 (11.2%), the risk difference in 115 and the Peto odds ratio in 4, whereas the pipeline pools every binary analysis as a log odds ratio.

### Second article

The unchanged script reproduced the published output files exactly (3,651 velocity and 3,062 decay trajectories), so the published output is a product of this code and these data. Of the 3,062 decay trajectories, 2,152 (70.3%) merged two or more comparisons, 1,679 (54.8%) contained an analysis that is not binary, and 516 (16.9%) were free of both faults. With both faults fixed, the median decay ratio was 0.76 (95% interval 0.69 to 0.82) against 0.66 (0.61 to 0.71), shrinkage 65.0% against 67.3%, and sign reversals 19.5% against 25.1% (Table 5).

**Table 5.** Second article: original run and corrected run.

| Quantity | Original run | Corrected |
|---|---|---|
| Velocity trajectories | 3,651 (article: 501 reviews in title and abstract, 415 in its text) | 4,563 (336 reviews) |
| Median studies per year | 0.82 | 0.69 |
| Median span, years | 16 | 15 |
| Decay trajectories (reviews) | 3,062 (381) | 2,245 (222) |
| Decay ratio at most 10 | 2,817 | 2,156 |
| Median decay ratio (interquartile range) | 0.66 (0.32 to 1.23) | 0.76 (0.40 to 1.23) |
| Shrinkage (ratio below 1) | 67.3% | 65.0% |
| Marked shrinkage (ratio below 0.5) | 39.0% | 31.6% |
| Sign reversals | 25.1% (769/3,062) | 19.5% (437/2,245) |
| Meaningful reversals | 3.4% (105/3,062) | 3.2% (71/2,245) |
| Correlation of velocity with decay ratio | -0.002 (article); -0.005 (our figure from its files, n = 2,817) | -0.051 (n = 2,156) |

In the "Original run" column, median studies per year and the correlation of -0.005 come from the stored output files; they are not in the article. The other values are stated in the article.

The article also reported that decay was independent of velocity (r = -0.002) and of the publication-bias score (r = +0.001), and that velocity and bias were weakly correlated (r = -0.19). On the published data we obtain -0.005 for velocity with the decay ratio (95% interval -0.04 to 0.03; the article's figure legend gives 2,650 complete cases, those that also had a bias score), and on the corrected data -0.051 (-0.09 to -0.01, not allowing for clustering by review): still a very small correlation. Post hoc, resampling whole reviews (2,000 resamples) gives -0.051 to 0.036 for the published data and -0.083 to -0.005 for the corrected data, so the corrected correlation stays negative but its interval almost reaches zero. The article's statements that decay is uncorrelated with velocity, with |r| below 0.01 in its figure legend, do not hold for the corrected data. Correlations involving the bias score were not recomputed. The article's title and abstract refer to 501 reviews; its own text gives 415 for the velocity trajectories, which matches its output files, and 336 contribute after correction.

## Discussion

The type rule failed because it asked which columns exist, not what they hold, in data where unused columns are filled with zeros, and the grouping fault compounded it. Together they touched about nine in ten analyses. In the first article the share of changed verdicts is 15.9% against the published 8.2% with its floor, and 15.0% against 13.8% without it. About two thirds of the changes occur in analyses with two to four studies (67.8%, 1,430 of 2,108; Supplement, Estimators and intervals), where the t critical value on one to three degrees of freedom makes a change likely, although with the floor the rise after correction is also seen with five or more studies. We have not explained the whole difference between the old and corrected rates (Supplement). The second article's central finding of shrinkage survives, with a smaller average shrinkage and fewer sign reversals.

### A general lesson

Three features made the fault silent. The wrong type produced numbers, not errors. Merged analyses looked plausible, because each group had a name and a count. And tests of the pooling arithmetic passed, because the arithmetic was correct for the wrong inputs. The remedy used here is cheap: when a data set stores a derived quantity, test every inference of type, scale or grouping by asking whether it reproduces that quantity, and count the units a second way (here 7,545 against 21,288). The spreadsheet conversions of gene names [1,2] are an analogy, not evidence that the same remedy would work there.

### Relation to earlier work

Our searches were targeted, not systematic, and found no study of errors of this kind in code that reads extracted data. Related work concerns other points in the chain from trial report to pooled estimate. In a re-extraction of the data of 34 reviews of one Cochrane group, errors were found in 20, and all errors in handling the data changed summary results but none changed a review conclusion [17]. In an umbrella review of meta-analyses of depression and inflammatory biomarkers, 118 of 521 primary studies (22.6%) had extraction errors and 11 of 37 pooled effect sizes changed by more than 0.1 after correction [18]. In 33 psychology meta-analyses, almost half of 500 sampled primary effect sizes (224) could not be reproduced from the reported information, with small discrepancies in means, intervals or heterogeneity estimates in 13 of the 33 [20], and the sharing of data and calculations has been proposed as a remedy [19]. Those studies examine what people extract or report; ours examines software that reads the stored data afterwards. The collection read here also has features that make a silent fault consequential: most analyses of the Cochrane Database of Systematic Reviews hold few studies, the median being three in a 2008 sample [21], and a type or grouping fault changes the number of studies directly.

### Implications for the published articles

Table 6 lists the statements that the corrected analysis affects. The study does not show which of the first article's two methods is better. [OWNER TO CONFIRM: how the two articles are corrected, with editorial handling independent of the author; this article is not itself the correction notice.]

**Table 6.** Statements in the two published articles and their status.

| Article and statement | Published | Corrected | Status |
|---|---|---|---|
| First: significance verdict changes | 8.2% | 15.9% (95% interval 14.8 to 17.0) | Wrong; replace |
| First: "one in twelve" analyses change verdict | one in twelve | about one in six | Wrong; replace |
| First: direction changes | 0.6% | 0.5% (62 of 13,249) | Little changed. The article's 0.6% was found in its text, but the sentence around it was not compared with this row; the owner is to check that it needs no change |
| First: clinically important changes | 3.9% | 2.9% (38 of 1,332) | Changed; rests on few analyses |
| First: analyses and reviews | 6,386; 582 | 13,308; 571 | Wrong; replace |
| First: effect concentrated in analyses with few studies | stated | 19.9% with fewer than 5 studies, 4.8% with 20 or more | Holds |
| First: largest effect in continuous analyses with few studies | stated | 24.8% with fewer than five studies | Holds |
| First: non-reproducible reviews are approximately twice as method-sensitive | stated | not recomputed | Unverified |
| Second: reviews analysed (title and abstract) | 501 | 336 (415 before correction) | Wrong; replace |
| Second: velocity trajectories | 3,651 | 4,563 | Wrong; replace |
| Second: median span, years | 16 | 15 | Changed |
| Second: analyses are of binary outcomes | stated | 1,679 of 3,062 old trajectories included a non-binary analysis | Wrong for the published analysis |
| Second: decay ratios in range, of all decay trajectories | 2,817 of 3,062 | 2,156 of 2,245 | Wrong; replace |
| Second: median decay ratio | 0.66 | 0.76 | Wrong; replace |
| Second: shrinkage (ratio below 1) | 67.3% | 65.0% | Conclusion holds, figure changes |
| Second: marked shrinkage (ratio below 0.5) | 39.0% | 31.6% | Wrong; replace |
| Second: sign reversals | 25.1% | 19.5% | Wrong; replace |
| Second: meaningful reversals | 3.4% | 3.2% | Little changed |
| Second: decay uncorrelated with velocity (absolute r below 0.01) | r = -0.002 | -0.051 | No longer below 0.01; still very small |
| Second: velocity and bias weakly correlated | r = -0.19 | not recomputed | Unverified |
| Second: figures using the publication-bias score or composite index | as published | not recomputed | Unverified |

## Limitations

**Data.** Pairwise70 is a derived collection; its provenance, reuse terms and maintainer [OWNER TO CONFIRM] are not settled here. Four reviews are counted in two versions; removing the older ones (69 analyses of the corrected set, 36 of the old set) left the headline unchanged.

**Scope of the correction.** Only type and grouping were fixed. The pipeline still pools rows from several subgroups in 26.6% of analyses, pools standardised mean differences as raw mean differences, and pools every binary analysis as a log odds ratio. The rates are those of a pipeline corrected on two points, not true rates.

**Validation.** 733 analyses have no stored estimate, and 318 binary analyses have rows our main formulas do not reproduce; the Peto odds ratio computed from counts explains most of them, but 123 rows in 73 analyses remain unexplained. The pipeline pools every binary analysis as an ordinary log odds ratio, including the Peto analyses. The check would pass a type error that left the stored estimate reproducible. A sample of 30 analyses for comparison with the published forest plots has not been checked by hand.

**Partial recomputation.** The reproducibility comparison in the first article, and the bias score and composite index in the second, were not recomputed; the second article's own input folder is absent. Figures in the articles that were drawn from the old data were not redrawn here. Other projects that import the old loader were not recomputed.

**Open items and their class.** Several points need a person other than the author and cannot be closed by the analysis (class H, a short human step). H1: the facts marked [OWNER TO CONFIRM] (authors, funding, ethics wording, provenance and licence of the data, repository and archive, CRediT roles, wording on AI use, how the two articles are corrected). H2: an independent handling editor must be named, since the author sits on the editorial board and wrote the loader and both articles; correction notices for [5,6] are an editorial decision. H3: the 30 analyses in the sample file have not been compared by hand with the published forest plots. H4: no second person has re-run the work on a second machine. H5: whether other projects that import the old loader need their own corrections is not settled. H6: the sentence around the first article's direction-change figure (0.6%) was not compared with Table 6. No point is class X (one that would invalidate the study).

**Independence.** One person wrote the loader, both articles and this re-analysis, the comparisons were chosen after the fault was found, and no outside person has checked the work. All runs were on one computer.

## Conclusions

A loader that decided data type from which columns held values, and grouped by analysis number alone, misread the type of more than a third of the analyses in a collection of Cochrane meta-analyses and merged comparisons in four fifths. The corrected rule reproduces Cochrane's own study estimates. With it, the proportion of analyses whose significance verdict differs between the first article's two methods is 15.9% against the published 8.2%. The disagreement itself comes mainly from the interval method rather than the variance estimator. Without the floor the corresponding figures are 13.8% and 15.0%. The second article's median decay ratio is 0.76 rather than 0.66. The published figures in both articles need correction [OWNER TO CONFIRM: how].

## Abbreviations

DL, DerSimonian-Laird; HKSJ, Hartung-Knapp-Sidik-Jonkman; REML, restricted maximum likelihood; k, number of studies in an analysis.

## Declarations

**Author contributions (CRediT):** [OWNER TO CONFIRM: roles actually performed by each named author; the AI system is not an author]. Suggested for the owner to accept or change: Mahmood Ahmad: conceptualization, supervision, writing (review and editing).

**Funding:** [OWNER TO CONFIRM: funding, or "No specific funding was received."]

**Competing interests:** The author wrote the loader whose faults are described, both articles being corrected and this re-analysis, and is [OWNER TO CONFIRM: whether the author is the maintainer of the Pairwise70 collection]. The published articles describe the author as a former Editor-in-Chief and current honorary member of the Synthēsis editorial board, the journal to which this paper is submitted [OWNER TO CONFIRM]. This paper and the correction of the two articles should be handled by an independent editor named in the published record, with outside peer review, and the author should take no part in any editorial decision about them. Correction notices for [5,6] are to be linked to this article [OWNER TO CONFIRM]. [OWNER TO CONFIRM: any other interests.]

**Ethics approval and consent:** The study used aggregate data from published reviews. No individual participant data were used and ethics committee approval was not sought [OWNER TO CONFIRM].

**Consent for publication:** Not applicable.

**Data availability:** Per-analysis results (identifiers, assigned types, fault flags, validation results and verdicts) accompany the code. Study-level data come from Cochrane reviews and are not redistributed; each review can be found by its identifier in the Cochrane Library. [OWNER TO CONFIRM: repository, DOI and licence, and whether Pairwise70 may be cited or shared.]

**Code availability:** All scripts are in `code/`, with result files in `results/`: the old and corrected loaders (`loader_old.py`, `loader_fixed.py`), the analysis scripts numbered in run order, the number check (`12_verify_numbers.py`) and the check of the published articles' values (`20_published_articles.py`). Python 3.13 and R 4.6.0 with metafor 5.0.1 were used. Automated tests (`tests/`, run with pytest) check the type and grouping rules on small constructed fixtures and run the number check. [OWNER TO CONFIRM: public repository and archived DOI.]

**Use of AI:** See Methods. AI is not an author. [OWNER TO CONFIRM wording, and that the author has checked the content and takes responsibility for it.]

**Acknowledgements:** [OWNER TO CONFIRM, or "None."]

## Supplementary material

One supplementary document: further methods, further results (Tables S1 and S2, Figures S1 to S3) and reporting topics (Table S3). The main text has Figures 1 and 2; Figures S1 to S3 are used only in the supplement. Alt text for every figure is kept as a separate field in `figures/alt_text.md`, apart from the legends.

## Figure legends and figures

![Two bar charts. A: of 21,288 analyses, 2,300 (10.8 per cent) were touched by neither fault, 1,401 (6.6) by the data type fault only, 11,437 (53.7) by merging only and 6,150 (28.9) by both. B: the old rule read 6,267 continuous and 1,219 generic inverse variance analyses as binary, 64 generic inverse variance as continuous and 1 binary as continuous.](figures/figure1_faults.png)

**Figure 1.** Analyses touched by each fault. A: by fault class. B: data type misreads by type pair (type under the corrected rule, read as old type).

![Grouped bars of the percentage of study rows reproducing Cochrane's stored estimate, old rule against corrected rule. Binary analyses: 98.1 and 98.1. Continuous: 24.3 and 100. Generic inverse variance: 16.0 and 100.](figures/figure2_validation.png)

**Figure 2.** Study rows reproducing Cochrane's stored study estimate, by data type under the corrected rule, under the old and the corrected rule.

## References

1. Ziemann M, Eren Y, El-Osta A. Gene name errors are widespread in the scientific literature. Genome Biol. 2016;17:177. doi:10.1186/s13059-016-1044-7. PMID: 27552985.
2. Abeysooriya M, Soria M, Kasu MS, Ziemann M. Gene name errors: lessons not learned. PLoS Comput Biol. 2021;17:e1008984. doi:10.1371/journal.pcbi.1008984. PMID: 34329294.
3. Mathes T, Klaßen P, Pieper D. Frequency of data extraction errors and methods to increase data extraction quality: a methodological review. BMC Med Res Methodol. 2017;17:152. doi:10.1186/s12874-017-0431-4. PMID: 29179685.
4. Gøtzsche PC, Hróbjartsson A, Maric K, Tendal B. Data extraction errors in meta-analyses that use standardized mean differences. JAMA. 2007;298:430-437. doi:10.1001/jama.298.4.430. PMID: 17652297.
5. Ahmad M. Modern random-effects methods change the significance judgement of Cochrane pairwise meta-analyses in 8.2% of cases. Synthēsis. 2026;2(6). https://synthesis-medicine.org/index.php/journal/article/view/cochrane-modern-re
6. Ahmad M. The Meta-Analysis Ecosystem Model: evidence velocity, effect decay, and a Future-Proof Index across 501 Cochrane reviews. Synthēsis. 2026;2(6). https://synthesis-medicine.org/index.php/journal/article/view/mem-ecosystem-model-e156
7. DerSimonian R, Laird N. Meta-analysis in clinical trials. Control Clin Trials. 1986;7:177-188. doi:10.1016/0197-2456(86)90046-2.
8. Hartung J, Knapp G. On tests of the overall treatment effect in meta-analysis with normally distributed responses. Stat Med. 2001;20:1771-1782. doi:10.1002/sim.791.
9. Sidik K, Jonkman JN. A simple confidence interval for meta-analysis. Stat Med. 2002;21:3153-3159. doi:10.1002/sim.1262.
10. IntHout J, Ioannidis JPA, Borm GF. The Hartung-Knapp-Sidik-Jonkman method for random effects meta-analysis is straightforward and considerably outperforms the standard DerSimonian-Laird method. BMC Med Res Methodol. 2014;14:25. doi:10.1186/1471-2288-14-25. PMID: 24548571.
11. Röver C, Knapp G, Friede T. Hartung-Knapp-Sidik-Jonkman approach and its modification for random-effects meta-analysis with few studies. BMC Med Res Methodol. 2015;15:99. doi:10.1186/s12874-015-0091-1. PMID: 26573817.
12. Higgins JPT, Thompson SG, Spiegelhalter DJ. A re-evaluation of random-effects meta-analysis. J R Stat Soc Ser A Stat Soc. 2009;172:137-159. doi:10.1111/j.1467-985X.2008.00552.x. PMID: 19381330.
13. Murad MH, Wang Z. Guidelines for reporting meta-epidemiological methodology research. Evid Based Med. 2017;22:139-142. doi:10.1136/ebmed-2017-110713. PMID: 28701372.
14. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370:1453-1457. doi:10.1016/S0140-6736(07)61602-X.
15. Viechtbauer W. Conducting meta-analyses in R with the metafor package. J Stat Softw. 2010;36(3):1-48. doi:10.18637/jss.v036.i03.
16. Langan D, Higgins JPT, Jackson D, Bowden J, Veroniki AA, Kontopantelis E, et al. A comparison of heterogeneity variance estimators in simulated random-effects meta-analyses. Res Synth Methods. 2019;10:83-98. doi:10.1002/jrsm.1316.
17. Jones AP, Remmington T, Williamson PR, Ashby D, Smyth RL. High prevalence but low impact of data extraction and reporting errors were found in Cochrane systematic reviews. J Clin Epidemiol. 2005;58:741-742. doi:10.1016/j.jclinepi.2004.11.024. PMID: 15939227.
18. Lee S, Lee KH, Park KM, Park SJ, Kim WJ, Lee J, et al. Impact of data extraction errors in meta-analyses on the association between depression and peripheral inflammatory biomarkers: an umbrella review. Psychol Med. 2023;53:2017-2030 (published online 2021). doi:10.1017/S0033291721003767. PMID: 34749836.
19. Lakens D, Hilgard J, Staaks J. On the reproducibility of meta-analyses: six practical recommendations. BMC Psychol. 2016;4:24. doi:10.1186/s40359-016-0126-3. PMID: 27241618.
20. Maassen E, van Assen MALM, Nuijten MB, Olsson-Collentine A, Wicherts JM. Reproducibility of individual effect sizes in meta-analyses in psychology. PLoS One. 2020;15:e0233107. doi:10.1371/journal.pone.0233107. PMID: 32459806.
21. Davey J, Turner RM, Clarke MJ, Higgins JPT. Characteristics of meta-analyses and their component studies in the Cochrane Database of Systematic Reviews: a cross-sectional, descriptive analysis. BMC Med Res Methodol. 2011;11:160. doi:10.1186/1471-2288-11-160. PMID: 22114982.
