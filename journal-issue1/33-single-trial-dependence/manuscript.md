# How often is statistical significance lost when one study is removed? A meta-epidemiological study of a collection of Cochrane meta-analyses

**Authors:** [OWNER TO CONFIRM: names, order, affiliations, ORCID, corresponding author]

**Article type:** Original research (meta-research)

## Abstract

**Background:** A statistically significant meta-analysis may lose significance when one study is left out. How often this happens in Cochrane reviews is unclear.

**Methods:** We analysed 595 Cochrane review data files from a collection whose selection is not fully documented. Eligible analyses (one outcome within one comparison) had at least three studies, none of which appeared twice. Random-effects models used restricted maximum likelihood, with the Hartung-Knapp interval when heterogeneity exceeded zero. We measured the proportion of significant analyses in which removing at least one study removed significance, counted over analyses (pre-specified) and averaged over reviews (post hoc). A chance-simulation comparison was planned. Confidence intervals (CIs) resampled reviews.

**Results:** Of 6,417 eligible analyses from 470 reviews, 2,187 from 334 reviews were significant. Removing at least one study removed significance in 782 (35.8%, 95% CI 31.7 to 39.9). Averaged over reviews, counting each review once, the proportion was 50.9% (46.7 to 55.0). Of the significant analyses, 517 were exact copies within their review; with one copy of each, the proportion was 616 of 1,670 (36.9%, 33.3 to 40.7; post hoc). Choosing one analysis per review before looking at significance gave 37.1% (post hoc). Among all significant analyses, copies included, it was 59.7% with three or four studies and 8.5% with 20 or more; 74.9% when p was 0.01 to under 0.05 and 11.3% when p was under 0.001; and 19.7% when the largest study had under 25% of the weight and 65.0% when it had half or more. The planned comparison with chance was uninformative, as were its positive and negative controls, so we cannot say whether these proportions differ from chance.

**Conclusions:** In this collection, about one third of significant outcome-level analyses with at least three studies lost significance when one study was removed, and about one half when reviews were weighted equally (post hoc). These are descriptive baseline rates, not evidence that the influential studies are weak or wrong. Readers should check which study a significant result rests on.

**Registration:** Protocol hash-stamped locally on 12 December 2026, before outcome computation; not in a public registry and with no version-control record.

**Keywords:** meta-analysis; systematic review; sensitivity analysis; leave-one-out; fragility; meta-epidemiology

## Introduction

A meta-analysis combines several studies, but its conclusion can rest on one of them. Removing each study in turn (leave-one-out analysis) is a common way to look for this [1, 2]. A related idea, the fragility index, counts how many patients' outcomes would have to change to alter significance, in single trials [3] and in meta-analyses [4]. In 906 Cochrane meta-analyses of binary outcomes, the median index for significant results was 12 patients, and it was five or fewer in 29% [4]. Later work examined the properties of that index in 3,758 Cochrane meta-analyses [5] and a reversed version in non-significant ones [6].

Removing a whole study is a different question. In a sample of Cochrane reviews, the most precise trial and the meta-analysis agreed on statistical significance in 96 of 132 meta-analyses of two or more trials (73%; our calculation from Table 2 of that study, whose reported 81% also counts reviews with a single trial) [7]. In 163 meta-analyses, the treatment effect estimated from all trials differed by more than 30% from that of the single most precise trial in 47 of 92 with subjective outcomes and 28 of 71 with objective outcomes [8]. Methods have been proposed to measure whether a finding is supported by more than one study [9, 10]; one preprint found sensitivity to removing one study in 13 of 21 breast cancer reviews and 2 of 6 influenza reviews [10]. A different robustness check, which caps the certainty that any single study can contribute, left 21 of 98 meta-analyses of biomarkers and cancer risk nominally significant at a 10% cap, against 43 without it [11]. Studies have also been excluded one after another in 1,011 Cochrane meta-analyses of binary outcomes, to reduce heterogeneity and not to test significance [12]. A 2026 preprint of 358 behavioural-science meta-analyses with at least ten estimates compared rules for handling outliers, one of which drops the single most extreme estimate; at least one of four rules, under one of two estimators, changed statistical significance in 11.5% [13]. Our search did not find an estimate, across a large collection of reviews, of how often a significant meta-analysis loses significance when any one of its studies is removed.

A proportion alone is hard to interpret. An analysis with three studies and a p value of 0.04 is likely to lose significance when any study is removed, whether or not that study is unusual. We therefore asked how often, in a collection of Cochrane reviews, a significant meta-analysis loses significance when one study is removed, and, as the pre-specified primary comparison, whether this differs from a simulation that redistributes the observed scatter among studies at random.

## Methods

### Protocol and reporting

The protocol fixed the estimand, eligibility rules, model, benchmark, controls, decision rules, sensitivity analyses and random seeds. Its SHA-256 value and time (12 December 2026, 18:11:58 UTC) were recorded before any leave-one-out result was computed on the data. This was a local record, not a public registration. The working folder was not under version control, so no version-control record exists, and the statistical engine as first registered is kept only as a hash. Departures are listed in the supplement. We followed guidance for reporting meta-epidemiological research [14].

Before the protocol was written, earlier and separate work had computed pooled results from these data, and leave-one-out results for 403 of the reviews to answer a different question, using software later found to misread some analyses. The quantities reported here had not been computed.

A search of PubMed on 12 December 2026, supplemented by Consensus and web searches on 12 and 17 December, used terms for fragility, leave-one-out, single-study influence, outliers and robustness of meta-analyses. It was not a systematic review.

### Data and eligibility

We used the 595 data files (591 distinct Cochrane review numbers) of Pairwise70, an R data package, at version 2.0.0 and public commit c9115b3 [15]. One of the authors maintains this package and is named as its author in the package's DESCRIPTION file. The data were used with Cochrane's permission [OWNER TO CONFIRM: form, date, reference and scope of the permission, including automated download, processing by artificial intelligence tools and publication of derived summaries]. The files were downloaded from the Cochrane Library with an automated (Selenium) web browser, using the access that one of the authors has as a Cochrane review author, and were analysed by an AI system. The package documentation at that public commit says instead that the data were extracted with the Library's "official API and data export functionality"; that is not how they were downloaded. It also dates the data to reviews as of 2024–2025, reports 501 unique datasets and says that the 595 files include versions of the same review and a few helper objects. These figures do not fit the files as counted here: they name 591 distinct Cochrane review numbers and carry 595 distinct review DOIs, not 501. A data manifest gives each file's review DOI and SHA-256 value. One analysis was one numbered outcome within one numbered comparison of a review. Rows were grouped by comparison and outcome number, and the resulting 21,288 analyses matched exactly a separately stored list of analyses (not released).

For each analysis, study estimates were computed on the measure that reproduced the estimates stored in the review data: odds ratio, risk ratio, Peto odds ratio, risk difference, mean difference, standardised mean difference, or the stored generic estimate. Ratios were analysed as logarithms. A value of 0.5 was added only to two-by-two tables with an empty cell, and studies with no events, or only events, in both arms were dropped from ratio analyses. We kept the latest version of each review, and analyses with at least three usable studies and no repeated study label. Subgroups within an analysis were pooled.

### Model and outcome

The primary model was inverse-variance random-effects meta-analysis with the between-study variance (tau-squared) estimated by restricted maximum likelihood (REML). Each eligible analysis was fitted once with all its studies and once for every study left out in turn, giving 6,417 full fits and 54,082 leave-one-out refits (60,499 fits in all). Following the Cochrane Handbook's description of when to use each interval, we used the Hartung-Knapp-Sidik-Jonkman (HKSJ) method when tau-squared exceeded zero and there were more than two studies, and a Wald interval otherwise [16–18]. The rule was applied again to every leave-one-out analysis, so the interval method could change when a study was removed. Significance meant two-sided p below 0.05.

A significant analysis **depended on a single study** if removing at least one of its studies gave a result that was no longer significant in the same direction.

### Simulation of chance

For each analysis we kept the number of studies, their variances, tau-squared, the pooled estimate and the weighted residual sum of squares. We drew new residuals from the random-effects model, centred them so that the pooled estimate was unchanged, and rescaled them to the same residual sum of squares. We kept draws that were significant in the observed direction, up to 1,000 per analysis, and recorded the fraction that depended on a single study. In words, the benchmark asks how often one study would carry the significance if studies of these sizes had this pooled result and this much scatter.

A second, plug-in benchmark drew studies from the fitted model without holding the pooled result fixed. Before writing the protocol we compared the two on 6,000 synthetic analyses in which the model was true. After correction of the variance estimator (supplement), observed dependence in significant synthetic analyses was 36.7%, the first benchmark gave 35.6% and the plug-in benchmark 29.9%. The plug-in version treats an estimate selected for being significant as the truth, so it expects results further from the threshold than they are. The first benchmark was therefore primary.

### Analysis

The primary estimand was observed minus expected proportion of dependent analyses, in percentage points. We took 95% percentile intervals from 2,000 bootstrap samples of reviews. The protocol defined "more than chance" as a lower limit above 3 points, "about as chance" as an interval within −3 to 3, "less than chance" as an upper limit below −3, and anything else as inconclusive.

Pre-specified secondary analyses were: removal of the largest-weight study only; strata by number of studies, data type, largest study weight and p value; and the mirror question, whether removing a study made a non-significant analysis significant in either direction. Thirteen sensitivity analyses changed the model, significance level or set of analyses (Table 2).

Two controls tested the method. For the negative control we replaced every analysis by synthetic results from its fitted model, five times; the difference should be near zero. For the positive control we did the same once and shifted one randomly chosen study per analysis by three standard deviations in the direction of the pooled estimate; the difference should rise above zero. 

Other analyses were added after the results were known and are labelled post hoc. A review often reports the same studies and numbers under more than one comparison or outcome number, so we counted exact copies (the same study estimates and variances within a review) and repeated the results keeping the first of each. We averaged each review's own proportion over reviews, held the full analysis's interval method fixed, chose one analysis per review before looking at significance, counted how often the simulation fixed the outcome, and planted shifts in synthetic data (Table S1). The decision to report the observed proportion as the main result, rather than the comparison with chance, was also made after the results were known.

On 500 randomly chosen analyses, R 4.6.0 with metafor 5.0.1 [19] repeated the full and every leave-one-out fit. All 4,832 fits gave the same significance classification under four models.

### Use of artificial intelligence

An AI system (Claude, Anthropic) searched the literature, wrote the protocol and code, ran and checked the analyses, and drafted and revised the text, under the direction of the authors; the latest revision used Claude Sonnet 5.5. No human has verified the code, the data, the results or the references. References were retrieved by program from PubMed, Crossref and arXiv; the Handbook text was read through an automated web fetch. [OWNER TO CONFIRM: model versions used for earlier stages, and what was checked by a person]

## Results

### Analyses included

Of 21,288 analyses, 188 belonged to older review versions, 12,036 had fewer than three usable studies and 2,647 had a repeated study label. The remaining 6,417 came from 470 reviews: 3,649 binary, 2,167 continuous and 601 generic inverse-variance analyses. Their 54,082 study results reproduced the stored estimate in 53,794 cases (99.5%). Under the primary model 2,187 analyses (34.1%) from 334 reviews were significant. They held 26,880 study results, with a median of 9 studies (interquartile range 5 to 15).

Of the eligible analyses, 1,258 were exact copies of an earlier analysis in the same review (151 reviews had copies), leaving 5,159 distinct ones. Among the significant analyses, 517 (23.6%) were copies, leaving 1,670.

### Dependence on a single study

Removing at least one study removed significance in 782 of 2,187 analyses (35.8%, 95% CI 31.7 to 39.9). Averaged over the 334 reviews, so that each review counts once, the proportion was 50.9% (46.7 to 55.0) (post hoc). The two differ because a few reviews supply many analyses: ten reviews held 504 (23.0%) of the significant analyses, one of them 141, and dependence was 24.4% in those ten and 39.2% in the rest. With one copy of each analysis, 616 of 1,670 were dependent (36.9%, 33.3 to 40.7), and the average over reviews was 51.1% (47.1 to 55.2).

No removal reversed a result to significance in the opposite direction. Among the 782 dependent analyses, removing the largest-weight study was enough in 518 (66.2%), and in 256 (32.7%) only one study's removal mattered. The latter are 11.7% of all significant analyses. The proportion varied widely with features of the full analysis (Table 1, Figure 1); keeping one copy of each analysis changed no stratum by more than 2.7 points.

**Table 1.** Significant analyses that depended on a single study, primary model, over all analyses (pre-specified) and with one copy of each (post hoc). 95% CIs from resampling reviews.

| Group | All analyses: dependent/significant | % (95% CI) | One copy of each: dependent/significant | % (95% CI) |
|---|---|---|---|---|
| All | 782/2,187 | 35.8 (31.7 to 39.9) | 616/1,670 | 36.9 (33.3 to 40.7) |
| 3 or 4 studies | 289/484 | 59.7 (54.3 to 65.6) | 240/405 | 59.3 (54.2 to 64.7) |
| 5 to 9 studies | 309/703 | 44.0 (38.8 to 49.6) | 255/570 | 44.7 (39.5 to 50.2) |
| 10 to 19 studies | 152/622 | 24.4 (17.9 to 32.4) | 99/433 | 22.9 (18.0 to 28.7) |
| 20 or more studies | 32/378 | 8.5 (4.2 to 14.4) | 22/262 | 8.4 (4.3 to 13.7) |
| p under 0.001 | 102/906 | 11.3 (8.0 to 14.9) | 84/696 | 12.1 (9.0 to 15.9) |
| p 0.001 to under 0.01 | 117/529 | 22.1 (17.5 to 27.4) | 92/402 | 22.9 (18.3 to 27.8) |
| p 0.01 to under 0.05 | 563/752 | 74.9 (69.2 to 80.0) | 440/572 | 76.9 (72.8 to 81.0) |
| Largest weight under 25% | 230/1,166 | 19.7 (15.7 to 24.0) | 175/857 | 20.4 (16.9 to 24.4) |
| Largest weight 25% to under 50% | 277/598 | 46.3 (40.2 to 52.9) | 224/476 | 47.1 (42.0 to 52.3) |
| Largest weight 50% or more | 275/423 | 65.0 (59.2 to 71.5) | 217/337 | 64.4 (59.1 to 70.1) |
| Binary data | 463/1,133 | 40.9 (36.6 to 45.6) | 350/863 | 40.6 (36.1 to 45.4) |
| Continuous data | 249/868 | 28.7 (22.9 to 35.5) | 207/660 | 31.4 (25.7 to 37.4) |
| Generic inverse variance | 70/186 | 37.6 (26.4 to 49.5) | 59/147 | 40.1 (29.4 to 51.1) |

![dependence is 36% overall; it falls from about 60% with three or four studies to under 10% with 20 or more, rises from about 11% for p under 0.001 to about 75% for p between 0.01 and 0.05, and rises with the weight of the largest study.](figures/figure1_observed.png)

**Figure 1.** Percentage of significant analyses that depended on a single study, by feature of the full analysis, over all analyses; bars are 95% CIs from resampling reviews.

In 80 of the 782 dependent analyses, every removal that removed significance also changed the interval method (between Hartung-Knapp and Wald). With the full analysis's method held fixed, 759 of 2,187 (34.7%, 95% CI 30.7 to 38.8) were dependent: 47 analyses ceased to be classed as dependent and 24 became so (post hoc). Those 24 are all the significant three-study analyses with tau-squared above zero. Under the primary rule none of them was dependent, because the two remaining studies receive a Wald interval, which is much narrower than a Hartung-Knapp interval on one degree of freedom. With the method held fixed, all 24 were. For three or four studies the proportion was 61.2% with the method held fixed.

### Sensitivity analyses

Across the 13 pre-specified sensitivity analyses the proportion over analyses ranged from 28.9% (at least five studies) to 51.2% (one significant analysis per review) (Table 2). The latter takes each review's lowest-numbered significant analysis (median 5 studies). It counts each review once and is close to the average over reviews. Taking instead each review's lowest-numbered eligible analysis, 167 of 470 were significant, and 62 of these (37.1%, 95% CI 29.7 to 44.3) were dependent (post hoc). That figure covers only reviews whose first analysis was significant; why it is lower was not examined.

**Table 2.** Observed proportion of significant analyses that depended on a single study, under pre-specified sensitivity analyses and three post hoc ones, with 95% CI.

| Analysis | Significant analyses | Dependent % (95% CI) |
|---|---|---|
| Wald interval | 2,719 | 35.9 (32.6 to 39.8) |
| HKSJ always | 2,117 | 37.8 (33.7 to 42.3) |
| HKSJ with variance floor | 1,793 | 36.4 (31.6 to 41.4) |
| DerSimonian-Laird, Wald | 2,755 | 36.0 (32.3 to 39.8) |
| Fixed effect | 3,480 | 35.2 (32.2 to 38.5) |
| Significance level 0.01 | 1,435 | 39.2 (33.8 to 44.7) |
| Significance level 0.10 | 2,712 | 33.9 (30.3 to 37.6) |
| Analyses without subgroups | 970 | 41.2 (36.4 to 46.2) |
| One significant analysis per review | 334 | 51.2 (45.7 to 56.5) |
| Five or more studies | 1,703 | 28.9 (24.9 to 33.4) |
| Reviews with up to 20 eligible analyses | 817 | 42.5 (37.7 to 47.9) |
| Repeated study labels included | 3,247 | 32.8 (29.5 to 36.2) |
| All stored estimates reproduced | 2,173 | 35.6 (31.5 to 39.7) |
| Interval method held fixed (post hoc) | 2,187 | 34.7 (30.7 to 38.8) |
| First eligible analysis per review (post hoc) | 167 | 37.1 (29.7 to 44.3) |
| One copy of each analysis (post hoc) | 1,670 | 36.9 (33.3 to 40.7) |

### The pre-specified comparison with chance

The protocol's primary estimand was observed minus expected dependence. The simulation expected 35.9% (32.1 to 39.9), and the difference was −0.1 percentage points (−1.2 to 0.9), which meets the protocol's definition of "about as chance". The comparison could not discriminate, and we draw no conclusion about chance from it.

The simulated probability was exactly 0 or 1 in 1,369 analyses (62.6%), and the observed outcome matched it in all of them, so they contributed nothing to the difference. They also narrow the interval for the whole sample, which therefore does not show how precisely a departure could be measured. In synthetic data, planting a discrepancy of 3, 6 or 10 standard deviations gave differences from −7.9 to 5.2 points, of either sign, depending on its size and on whether it was placed in a random study or the largest one (Table S1). The pre-specified positive control, the smallest random shift, gave 0.2 points (−0.6 to 1.0). This point estimate meets the protocol's criterion (above zero), but the interval includes zero and the value is below every negative control, so we judged that it had not detected the planted studies; the five negative controls averaged 1.5 points, although they should have been near zero. Neither control was informative. The pre-specified secondary comparisons, and the comparison by stratum and sensitivity analysis, are in the supplement (Tables S2, S3 and S5).

## Discussion

In this collection, about one third of significant outcome-level analyses with at least three studies were no longer significant after removal of one study. When each review counted once, the figure was about one half (post hoc). The difference matters for the question being asked. The first describes analyses; the second is the chance that a randomly chosen significant analysis, from a randomly chosen review that has one, depends on one study. It is not the figure for a review's first-listed eligible analysis, which gave 37.1% (post hoc) and may be nearer to a main outcome; primary outcomes could not be identified.

The strata are baseline rates, not risk factors. With few studies, one dominant study or a p value near 0.05, losing significance on removal is common. Loss of significance does not by itself show that a study is wrong, weak or unusual. It does identify the study on which the statistical conclusion rests, which a reader can then examine for risk of bias and applicability. Influence diagnostics that look at changes in the estimate and heterogeneity, not only at significance, serve a different purpose [1, 2].

Our figures are not directly comparable with the fragility index, which changes individual outcomes and not whole studies [4, 5], or with earlier leave-one-out work in selected clinical areas, which used other models and counted reviews [9, 10].

### Limitations

- The planned comparison with chance failed. Conditioning on each analysis's estimate and scatter fixed most outcomes, and planted discrepant studies shifted the difference in no consistent direction. A random-effects model absorbs a discrepant study into a larger tau-squared, which is one likely reason.
- Analyses within a review are related, and many are copies. Only exact copies were identified; analyses that share most of their studies, or the same data on another effect measure, remain.
- The result depends on the weighting: analyses and reviews give different figures.
- The interval method can change when a study is removed; this affects the classification of some analyses, especially with three studies.
- Losing significance is partly a loss of information. Significance is a threshold, and a small change in p can cross it.
- Primary outcomes could not be identified, and clinically trivial and important outcomes count equally.
- The data do not show whether a review reported an overall total for a subgrouped analysis. Restricting to analyses without subgroups gave a higher proportion (41.2%).
- Analyses used inverse-variance methods, not the Mantel-Haenszel or Peto methods that many reviews use, so individual results may differ from the published ones.
- How reviews were selected into the collection is not fully documented, and the public package documentation does not describe the download correctly. The files may not represent the Cochrane Library. They are described as reviews as of 2024–2025 and may be out of date.
- Study designs were not checked; "study" may include non-randomised designs.
- Only Cochrane reviews were studied. Results may differ in other systematic reviews.
- The protocol was recorded by a local hash and time only; there is no version-control or third-party record.
- Classes of open limitation. Class X (fundamental; disclosed, not removable): the planned comparison with chance is uninformative by design, and the selection of reviews into the collection is undocumented. Class H (needs a person): the data permission, author and funding facts, a human check of code, data and references, a rerun from the raw review files (the analysis table is not public), confirmation of the engine correction timing, correction of the public package documentation, and a check of the reporting checklist against its source.
- No human has checked any part of this work.

## Conclusions

Loss of significance on removing one study is common among significant Cochrane meta-analyses with at least three studies in this collection, especially small ones and those near the significance threshold: about one third of analyses, and about one half when reviews count equally (post hoc). Our data do not show whether this is more or less often than chance, or whether the influential studies are anomalous. Readers should check which study a significant result rests on.

## Declarations

**Data availability:** Released with the article: a manifest of the 595 input files (name, review DOI, size and SHA-256 value) and aggregate result files on eligibility counts, post hoc analyses, the main results, exact copies and review weighting, planted shifts, the design pilot, the check against metafor and the reference check. Tables 1 and 2 can be rebuilt from these files. Not released: the per-analysis summaries, the table of analyses used by the data loader and the sheet for the human check, which are derived analysis by analysis from Cochrane review data. No study-level data are distributed. The study-level inputs are Cochrane content, obtainable from the Cochrane Library through the review DOIs under Cochrane's terms; they were used in this study with Cochrane's permission [OWNER TO CONFIRM: form, date, reference and scope of the permission, including automated download, processing by artificial intelligence tools and publication of derived summaries]; the files used are those of the collection cited as [15]. Of the 595 DOIs, 594 were registered at doi.org when checked on 16 December 2026; the other (10.1002/14651858.CD015151.pub2) is listed in PubMed (PMID 41363177). [OWNER TO CONFIRM: repository, DOI, licence]

**Code availability:** The scripts (including the data loader), a list of software versions, the protocol, its recorded SHA-256 value and the deviations log are released. The number check runs from the released files. Because the table of analyses used by the data loader is not released, the data preparation and analysis scripts cannot be run from the public copy alone. [OWNER TO CONFIRM: repository and DOI]

**Funding:** [OWNER TO CONFIRM]

**Competing interests:** One author works for Cochrane [OWNER TO CONFIRM: which author and what role]. One author is a Cochrane review author, and the access that this gives was used to download the data files. One author maintains the Pairwise70 package, the source of the data files, and is named as its author. [OWNER TO CONFIRM: which authors these statements concern, and all other competing interests] [OWNER TO CONFIRM: whether any author is an editor or editorial board member of the journal of submission (state the role and journal); if so, an independent editor must handle the manuscript and that author takes no part in decisions about it]

**Ethics:** Secondary analysis of published aggregate data with no individual participant data. [OWNER TO CONFIRM: whether an ethics statement or waiver is required]

**Author contributions:** [OWNER TO CONFIRM]

**Acknowledgements:** [OWNER TO CONFIRM]

## References

1. Viechtbauer W, Cheung MW. Outlier and influence diagnostics for meta-analysis. Res Synth Methods. 2010;1(2):112-125. doi:10.1002/jrsm.11. PMID: 26061377.
2. Meng Z, Wang J, Lin L, Wu C. Sensitivity analysis with iterative outlier detection for systematic reviews and meta-analyses. Stat Med. 2024;43(8):1549-1563. doi:10.1002/sim.10008. PMID: 38318993.
3. Walsh M, Srinathan SK, McAuley DF, Mrkobrada M, Levine O, Ribic C, et al. The statistical significance of randomized controlled trial results is frequently fragile: a case for a Fragility Index. J Clin Epidemiol. 2014;67(6):622-628. doi:10.1016/j.jclinepi.2013.10.019. PMID: 24508144.
4. Atal I, Porcher R, Boutron I, Ravaud P. The statistical significance of meta-analyses is frequently fragile: definition of a fragility index for meta-analyses. J Clin Epidemiol. 2019;111:32-40. doi:10.1016/j.jclinepi.2019.03.012. PMID: 30940600.
5. Xing A, Xing X, Murad MH, Lin L. Evaluating the properties of the fragility index of meta-analyses. BMC Med Res Methodol. 2025;25(1):212. doi:10.1186/s12874-025-02648-5. PMID: 40999337.
6. Sharifan A, Harrod C, Dobrescu A, Gartlehner G. Reverse fragility index shows high fragility in Cochrane meta-analyses with P values between 0.05 and 0.20: a meta-epidemiological study. J Clin Epidemiol. 2026;195:112285. doi:10.1016/j.jclinepi.2026.112285. PMID: 42025973.
7. Glasziou PP, Shepperd S, Brassey J. Can we rely on the best trial? A comparison of individual trials and systematic reviews. BMC Med Res Methodol. 2010;10:23. doi:10.1186/1471-2288-10-23. PMID: 20298582.
8. Dechartres A, Altman DG, Trinquart L, Boutron I, Ravaud P. Association between analytic strategy and estimates of treatment outcomes in meta-analyses. JAMA. 2014;312(6):623-630. doi:10.1001/jama.2014.8166. PMID: 25117131.
9. Jaljuli I, Benjamini Y, Shenhav L, Panagiotou OA, Heller R. Quantifying replicability and consistency in systematic reviews. Stat Biopharm Res. 2022;15(2):372-385. doi:10.1080/19466315.2022.2050291.
10. Shenhav L, Heller R, Benjamini Y. Quantifying replicability in systematic reviews: the r-value. arXiv:1502.00088 [preprint]. 2015.
11. Papatheodorou SI, Tsilidis KK, Evangelou E, Ioannidis JPA. Application of credibility ceilings probes the robustness of meta-analyses of biomarkers and cancer risk. J Clin Epidemiol. 2015;68(2):163-174. doi:10.1016/j.jclinepi.2014.09.004. PMID: 25433443.
12. Patsopoulos NA, Evangelou E, Ioannidis JPA. Sensitivity of between-study heterogeneity in meta-analysis: proposed metrics and empirical evaluation. Int J Epidemiol. 2008;37(5):1148-1157. doi:10.1093/ije/dyn065. PMID: 18424475.
13. Havranek T, Irsova Z, Luskova M, Stanley TD. Do decisions about outliers and influential effects matter? Evidence from 358 behavioral science meta-analyses. arXiv:2607.23174 [preprint]. 2026.
14. Murad MH, Wang Z. Guidelines for reporting meta-epidemiological methodology research. Evid Based Med. 2017;22(4):139-142. doi:10.1136/ebmed-2017-110713. PMID: 28701372.
15. Arai M. Pairwise70: comprehensive Cochrane pairwise meta-analysis dataset collection. R data package, version 2.0.0, dated 15 January 2026. https://github.com/mahmood726-cyber/Pairwise70, commit c9115b3acde1a0c4df2834de3b57ce1f74322f85. Accessed 16 December 2026.
16. Deeks JJ, Higgins JPT, Altman DG, McKenzie JE, Veroniki AA, Simmonds M, editors. Chapter 10: Analysing data and undertaking meta-analyses. In: Cochrane Handbook for Systematic Reviews of Interventions. Cochrane. https://cochrane.org/handbook. Read 12 December 2026 (the edition and update date shown on the page were not recorded).
17. IntHout J, Ioannidis JP, Borm GF. The Hartung-Knapp-Sidik-Jonkman method for random effects meta-analysis is straightforward and considerably outperforms the standard DerSimonian-Laird method. BMC Med Res Methodol. 2014;14:25. doi:10.1186/1471-2288-14-25. PMID: 24548571.
18. Röver C, Knapp G, Friede T. Hartung-Knapp-Sidik-Jonkman approach and its modification for random-effects meta-analysis with few studies. BMC Med Res Methodol. 2015;15:99. doi:10.1186/s12874-015-0091-1. PMID: 26573817.
19. Viechtbauer W. Conducting meta-analyses in R with the metafor package. J Stat Softw. 2010;36(3). doi:10.18637/jss.v036.i03.
