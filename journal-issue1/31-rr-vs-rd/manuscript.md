# Risk ratio or risk difference? A meta-epidemiological study of how often statistical significance depends on the measure in 2,877 re-pooled Cochrane analyses

**Article type:** Original research (meta-research) [OWNER TO CONFIRM: article type used by the journal].

**Authors:** [OWNER TO CONFIRM: authors and order]

**Affiliations:** [OWNER TO CONFIRM]

**ORCID:** [OWNER TO CONFIRM]

**Correspondence:** [OWNER TO CONFIRM]

**Keywords:** Meta-Analysis as Topic; Risk; Odds Ratio; Data Interpretation, Statistical; Systematic Reviews as Topic

## Abstract
**Background:** Trials with yes-or-no outcomes can be combined as a risk ratio (how many times more or less likely an event is) or as a risk difference (how many more or fewer people in 100 have it). The same counts can be significant on one measure only. We measured how often, and how pooling method and counted event matter.

**Methods:** We re-analysed 2,877 Cochrane meta-analyses (three or more studies each) from a collection whose selection is not documented. The main analysis used inverse-variance random-effects pooling. We also simulated data with the same true effect in every study. The plan was unregistered; later analyses are labelled post hoc.

**Results:** Significance verdicts differed in 10.9% of analyses (95% interval 9.2 to 12.7), and in 9.9% without exact copies of analyses (post hoc). In 90% of disagreements at least one z statistic was within 0.5 of the significance limit (post hoc). The measures were never both significant in opposite directions. Direction differed in 6.6% (5.4 to 7.7), but in 8.2% when only the first analysis of each review was used, so that result is not stable. The importance verdict differed in 31.3% (28.1 to 34.5). Five of six pooling methods gave significance disagreement of 10.4% to 13.3%; Mantel-Haenszel fixed-effect pooling gave 0.5%. Post hoc, disagreement was 11.4% when the risk ratio always counted the rarer outcome and 2.8% when it always counted the commoner one. Simulations with a constant effect, calibrated post hoc, also produced disagreement (12.1% and 11.7%; 3.5% with no effect); added between-study variation raised it by at most 1.1 points (post hoc), so they cannot show whether effects varied.

**Conclusions:** With inverse-variance random-effects pooling, 10 to 11% of analyses (one in nine to one in ten) were significant on one measure only. This depended on the counted outcome (about 9 points) and on the pooling method (up to 13 points). Disagreement can arise even when the simulated effect is constant, so a changed verdict is not by itself evidence that the treatment effect varies. Reviews should fix the measure, the counted outcome and the pooling method in advance.

## Introduction

A meta-analysis of a yes-or-no outcome has to express the treatment effect on a scale. Relative measures (risk ratio, RR; odds ratio, OR) and the absolute risk difference (RD) answer different questions, and reporting both is widely advised [1]. Guidance on summary tables prefers pooling a relative measure and then applying it to a baseline risk [2].

The choice of scale has been studied for decades. In 125 meta-analyses, the OR and RD mostly agreed about significance and never pointed to significant effects in opposite directions, although the RD varied more between studies [3]. Relative measures have on average been more consistent than the RD across studies and baseline risks [4,5]. In 235 meta-analyses re-analysed with all three measures, conclusions about significance rarely changed [6], and among 64,929 Cochrane meta-analyses heterogeneity was larger for the RD [7]. Whether any measure carries across populations with different baseline risks is debated [8-10]. Even the choice of which outcome to count as the event changed significance in 9.6% of 2,071 Cochrane meta-analyses [11].

We asked how often the pooled RR and pooled RD from the same trials lead to different verdicts, whether this is more than expected when the treatment has the same effect in every trial, and whether it depends on the pooling method. Method may matter because inverse-variance pooling weights each trial by the precision of its own estimate, which differs between scales, whereas the Mantel-Haenszel fixed-effect method uses weights that behave better with sparse data [12-15].

## Methods

### Design and plan

This is a meta-epidemiological re-analysis of study counts from published systematic reviews. The analysis plan was completed on 9 December 2026, before any pooled RR or RD, disagreement rate or eligibility count had been computed; column names, four rows of one data file and abstracts of earlier work had been seen. The plan was not registered or under version control, so its timing rests on a file time stamp. The same AI system wrote the plan, the code and this article. Analyses added after results were seen are labelled post hoc; deviations are listed in the Supplement (Table S1).

### Data

We used 595 data files of Cochrane reviews (591 review numbers) from Pairwise70, an R data package (version 2.0.0, public commit c9115b3; https://github.com/mahmood726-cyber/Pairwise70) that one of the authors maintains and is named as author of. How reviews were selected into it is not documented. The data were used with Cochrane's permission [OWNER TO CONFIRM: form, date, reference and scope of the permission, including automated download, processing by artificial intelligence tools and publication of derived summaries]. The files were downloaded from the Cochrane Library with an automated (Selenium) web browser, using the access that one of the authors has as a Cochrane review author, and were analysed by an AI system. The package's public documentation does not describe the download correctly. [OWNER TO CONFIRM: download dates] An analysis was one numbered outcome within one numbered comparison of a review, and its data type was judged from its values; 11,903 analyses were binary.

We dropped study rows with missing or impossible counts, and studies with no events, or only events, in both groups, because these carry no information on the RR. Both measures were computed from the same studies, at least three per analysis. To keep one estimate per analysis we excluded analyses with two or more subgroups or with a study listed twice. The "event" is whatever the review counted; we did not classify it as benefit or harm.

### Pooling and outcomes

We added 0.5 to all four cells of a study only if one was zero. The primary analysis was inverse-variance random-effects meta-analysis, with between-study variance estimated by restricted maximum likelihood (REML), a normal-theory 95% confidence interval and significance at two-sided P below 0.05 (metafor 5.0.1, R 4.6.0 [16]). The REML search started at the best value on a grid and ran to a threshold of 1e-10, because the default is coarse for the small variances of RDs (Table S1). Other methods were the DerSimonian-Laird estimator [17], the Hartung-Knapp adjustment without a floor [18], Mantel-Haenszel fixed-effect pooling and, post hoc, inverse-variance fixed-effect and Mantel-Haenszel random-effects pooling. The last follows the published Review Manager algorithms [19,20] in our own implementation, not Review Manager itself.

The three primary outcomes were: (1) pooled log RR and RD have different signs; (2) one is significant and the other is not; (3) the RR is outside 0.80 to 1.25 while the absolute RD is below 0.02, or the reverse. These thresholds are conventions, not clinical judgements. Proportions have 95% intervals from resampling whole reviews. As planned, we repeated them using one analysis per review and averaging within reviews. Planned sensitivity analyses and subgroups are in Tables S2 and S3. Post hoc, we kept one of each set of exact copies (analyses of the same review with identical counts in every informative study), and compared results by whether the counted event was the rarer outcome (pooled control-group risk of 0.5 or less) or the commoner one.

### Why the two measures weight studies differently

Table 1 shows an invented example (not from any review) with four studies. Each study has a risk ratio and a risk difference. In inverse-variance pooling each study is weighted by the inverse of the variance of its own estimate. The variance of the log RR is 1/a - 1/n1 + 1/c - 1/n2 (a and c events among n1 treated and n2 control participants), so a study with few events has a large variance and little weight. The variance of the RD is p1(1 - p1)/n1 + p2(1 - p2)/n2, which is small when events are rare. Study D, with one event in each group, therefore carries almost no weight for the RR but about half of the weight for the RD. Here the RR is significant and the RD is not. The example uses fixed-effect pooling so that it can be followed by hand; the main analysis adds a between-study variance to each variance.

**Table 1.** Invented example: the same four studies pooled as RR and as RD (inverse-variance, fixed effect)

| Study | Events/participants, treated | Events/participants, control | Study RR | Study RD (per 100) | Weight for RR, % | Weight for RD, % |
|---|---|---|---|---|---|---|
| A | 240/400 | 200/400 | 1.20 | 10 | 53.9 | 23.4 |
| B | 180/300 | 150/300 | 1.20 | 10 | 40.4 | 17.6 |
| C | 25/100 | 50/100 | 0.50 | -25 | 5.6 | 6.6 |
| D | 1/60 | 1/60 | 1.00 | 0 | 0.1 | 52.5 |
| Pooled | | | 1.14 (1.04 to 1.25) | 2.5 (-0.9 to 5.8) | 100 | 100 |

### Simulations

Simulations asked how often the two verdicts differ when the true effect is the same in every study. Simulated data kept the study sizes, were drawn as binomial counts and were analysed as the real data were, with our own REML code. The planned run (1,500 sampled analyses) proved to be flawed and more often significant than the observed data; it is reported in the Supplement (Table S4a). The post hoc run used all 2,877 analyses with 40 replicates, smoothed control-group risks, (events + 0.5)/(participants + 1), and one common log RR or RD equal to the pooled estimate multiplied by 1, 0.8, 0.7 or 0.6. The factor matching the observed frequency of significance, 0.7, was chosen after seeing the results. A post hoc positive control added a normally distributed study effect to the matched simulations (standard deviation 0.1, 0.3 or 0.5 on the log RR; 0.01, 0.03 or 0.05 on the RD). The rule, written before the run, was that the simulations respond to such variation if disagreement rises by more than 1.5 points.

### Checks and use of artificial intelligence

A second program, written in Python without metafor, re-read the raw files and recomputed every eligible analysis, taking the list of binary analyses as given. It found the same 2,877 analyses; pooled estimates agreed to within 1e-7 and every random-effects and Mantel-Haenszel fixed-effect verdict matched. It did not cover Mantel-Haenszel random effects. An AI system (Claude, Anthropic) [OWNER TO CONFIRM: model versions and dates] searched the literature, wrote the plan and all code, ran the analyses, drew the figures and wrote this text, at the direction of the authors. No human has re-run or verified the work, and the second program is not independent review.

## Results

### Analyses included

Of 11,903 binary analyses, 4,933 had at least three informative studies and 2,877 of these had a single estimate (Figure 1). They came from 342 reviews. The median number of studies was 5 (interquartile range 3 to 9), 1,469 analyses had at least one zero cell, and the median control-group risk was 11.3%.

![Flow diagram in three boxes. 11,903 binary analyses; 6,970 excluded for fewer than three studies with usable counts and information on the risk ratio, leaving 4,933; 2,056 excluded for two or more subgroups or a study listed twice, leaving 2,877 analysed.](figures/fig1_flow.png)

**Figure 1.** Selection of analyses. Of 11,903 binary analyses, 6,970 were excluded because fewer than three studies remained (6,378 had fewer than three studies with usable counts; 592 fell below three after studies with no events, or only events, in both groups were dropped), leaving 4,933. Of these, 2,056 were excluded (1,131 with two or more subgroups, 925 with a study listed twice), leaving 2,877 analyses from 342 reviews.

### How often the two measures disagreed

Results are in Table 2. The RR and RD had opposite signs in 190 analyses (6.6%); in none was either result significant. Significance verdicts differed in 314 analyses (10.9%): the RR alone was significant in 215 and the RD alone in 99. Of 1,163 analyses significant on at least one measure, 27.0% were significant on only one.

**Table 2.** Disagreement between pooled RR and pooled RD (primary analysis)

| Outcome | All 2,877 analyses, % (95% interval) | Number | First analysis per review (n = 342), % | Random analysis per review, mean % (range) | Mean of within-review proportions, % |
|---|---|---|---|---|---|
| Opposite direction | 6.6 (5.4 to 7.7) | 190 | 8.2 | 6.3 (3.2 to 9.9) | 6.2 |
| One significant, one not | 10.9 (9.2 to 12.7) | 314 | 9.4 | 9.4 (5.8 to 13.5) | 9.5 |
| Different importance verdict | 31.3 (28.1 to 34.5) | 901 | 33.9 | 33.3 (27.8 to 39.2) | 33.4 |
| Both significant, opposite directions | 0 | 0 | 0 | 0 | 0 |

The plan required these results to stay within the main interval when one analysis per review was used. Significance and importance disagreement did; direction disagreement with the first analysis per review was 8.2%, outside 5.4 to 7.7, so by the plan's rule the direction result is not stable. Across the planned inverse-variance sensitivity analyses, significance disagreement stayed between 9.4% and 13.3% (Table S2).

Of the 2,877 analyses, 499 (from 72 reviews) were exact copies of an earlier analysis in the same review (post hoc). With one of each, 2,378 analyses remained, and significance differed in 9.9% (8.7 to 11.2), direction in 6.6% and importance in 32.2% (Table S9).

### The pooling method

Five of the six methods gave significance disagreement of 10.4% to 13.3% (Table 3). With Mantel-Haenszel fixed-effect pooling the two measures never had opposite signs and differed in significance in 14 of 2,851 analyses (0.5%); the rest had no Mantel-Haenszel fixed-effect RR. The agreement in direction is an identity: the log RR is positive exactly when the sum over studies of (a × n2 − c × n1)/N is positive (a and c events among n1 treated and n2 control participants, N = n1 + n2), and that sum is also the numerator of the RD. Mantel-Haenszel random effects did not share this agreement (12.0%), nor did inverse-variance weighting without between-study variance (10.4%).

**Table 3.** Disagreement between RR and RD by pooling method

| Pooling method | Analyses | Opposite direction, % | One significant, one not, % (95% interval) |
|---|---|---|---|
| Mantel-Haenszel, fixed effect | 2,851 | 0.0 | 0.5 (0.2 to 0.8) |
| Mantel-Haenszel, DerSimonian-Laird random effects (post hoc) | 2,851 | 6.4 | 12.0 (10.0 to 13.8) |
| Inverse variance, fixed effect (post hoc) | 2,877 | 9.8 | 10.4 (8.7 to 12.1) |
| Inverse variance, DerSimonian-Laird | 2,877 | 6.8 | 10.7 (9.1 to 12.2) |
| Inverse variance, REML (primary) | 2,877 | 6.6 | 10.9 (9.2 to 12.7) |
| Inverse variance, REML with Hartung-Knapp | 2,877 | 6.6 | 13.3 (11.3 to 15.4) |

### How common the counted event was

Where the counted event was the rarer outcome (2,573 analyses), the RR of events disagreed with the RD in 11.5% and the RR of non-events in 2.4%. Where it was the commoner outcome (304 analyses), the figures were 5.9% and 10.2%. Coding every analysis so that the RR counted the rarer outcome gave disagreement in 11.4% (95% interval 9.8 to 12.9); counting the commoner outcome gave 2.8% (2.1 to 3.6). This is largely arithmetic: when events are rare, the log RR of the non-event is close to a rescaled RD (Supplement). Counting non-events is therefore not in itself safer, and the closer agreement does not show which verdict is right.

Post hoc, disagreement was also concentrated where the two measures differed in heterogeneity: it was 3.9% where their I² values (the share of variation between studies beyond chance) were within 5 points, and 23.9% where that of the RD was higher by more than 25 points. This is an association, which the simulations do not test.

### What the simulations showed

With the pooled estimates as truth, verdicts differed in 13.1% under one common RR and 12.4% under one common RD. With effects multiplied by 0.7, so that the frequency of significance approximately matched, the figures were 12.1% and 11.7%, and 3.5% with no effect (Monte Carlo standard error at most 0.09 points). Disagreement therefore arises readily without any variation in the effect.

We had meant to compare these rates with the observed 10.9%, to see whether effect variation adds disagreement. The positive control shows that the comparison cannot do this: planted between-study variation raised disagreement by at most 1.1 points (Table S10). It also made simulated results less often significant. We therefore draw no conclusion from the difference between observed and simulated rates, which is reported in the Supplement (Tables S4b and S9, Figure S3). The planned expectation that disagreement would rise with the spread of control-group risk was not met (Table S3).

## Discussion

### Main findings

With inverse-variance random-effects pooling, RR and RD from the same studies disagreed about significance in 10 to 11% of Cochrane analyses (one in nine, or one in ten without exact copies). They never supported significant effects in opposite directions. Simulated data with a constant effect also produced disagreement, but the simulations cannot tell whether effects varied in the real analyses. Disagreement was much less frequent with Mantel-Haenszel fixed-effect pooling, but not with Mantel-Haenszel random effects, and much less frequent when the RR counted the commoner outcome.

### Relation to earlier work

The absence of significant conclusions in opposite directions repeats what was found for OR and RD in 125 meta-analyses [3], and larger heterogeneity on the RD scale (median I² 26.0% against 6.8% for the RR; Supplement) repeats several studies [3-5,7]. Earlier work described changes of significance between measures as uncommon [3,6]. We add the size of the disagreement in a larger set and the contrast between pooling methods. Weights explain part of that contrast. A study with very few events has a large variance for the log RR but a small one for the RD, so the two inverse-variance results can emphasise different studies; Engels and colleagues traced their two exceptions to study weights [3]. Weighted least-squares estimators of the RR and RD are known to be biased with sparse data, unlike Mantel-Haenszel fixed-effect estimators [12,14,15], results also depend on zero-cell corrections [13], and simulations under a constant effect found inverse-variance pooling less reliable than Mantel-Haenszel fixed-effect pooling for rare events [21].

### Disagreement near the significance limit

A disagreement in significance is a property of two dichotomised tests, not of the estimates themselves. Two nearly identical results on either side of P = 0.05 count as a disagreement, so the rate must depend on how many analyses have a P value near 0.05. In 90% of the disagreements at least one z statistic was within 0.5 of the limit (post hoc). The 10.9% therefore describes how often a verdict near the threshold flips between measures. It does not mean that the two measures describe different effects.

### Collapsibility, portability and guidance

The RR and RD answer different questions and behave differently when baseline risk varies between studies. A constant RR implies an RD that changes with baseline risk, and the reverse; which of them is closer to constant is an empirical question, and relative measures were on average more consistent in earlier work [4,5]. Whether a pooled relative measure can be carried to a population with another baseline risk is debated [8-10], and the odds ratio, the RR and the RD are not interchangeable for that purpose. Cochrane Handbook chapter 10, as we read it on 23 December 2026, advises against pooling risk differences by default because relative measures are on average more consistent, and the GRADE guidance pools a relative measure and applies it to baseline risk [2]. Our data cannot say which scale is closer to constant, because that would need ground truth, and we did not examine baseline-risk variation beyond the spread of control-group risk (Table S3). They show that the two measures weight the same studies differently (Table 1) and that a verdict near the threshold can then change with the scale. Differing verdicts can therefore be expected without any error in either analysis, although in our data disagreement did not rise with the spread of control-group risk (Table S3).

### Implications

A significant RR beside a non-significant RD, or the reverse, is common enough that it should not by itself be read as a sign that the effect differs between populations. Review authors should state the measure, the counted outcome and the pooling method in advance and not change them after seeing results. As existing guidance advises, they can pool on one scale and derive absolute effects from stated baseline risks [2].

Mantel-Haenszel fixed-effect tests on the two scales nearly coincide, but that agreement is built into the method and does not show that either test is correct, and the method assumes a common effect. It should not be confused with the "Mantel-Haenszel" random-effects option in Review Manager, which uses the DerSimonian-Laird estimator with inverse-variance weights [19]. REML is now Review Manager's default for random effects [20]; with REML, disagreement was 10.9%.

### Limitations

This is a descriptive study: with no ground truth it cannot say which verdict is right, only how often two dichotomised tests differ, and its intervals, from resampling reviews, describe this collection and not Cochrane analyses in general. The plan was not registered and its timing cannot be verified. The data are one derived collection of Cochrane reviews whose selection, provenance and completeness we have not established. Only 2,877 of 11,903 binary analyses were eligible, mostly because most have fewer than three informative studies; including subgrouped analyses changed little. Analyses from one review often share studies, and only exact copies were removed. We did not know whether events were benefits or harms, and applied each method to every analysis, not the measure and model each review chose. Significance at 5% is a crude summary: in 90% of disagreements at least one z statistic was within 0.5 of the significance limit (post hoc). The importance thresholds are generic. The simulations take estimated effects as truth, and the matching factor was chosen after seeing the results. Whether disagreement exceeds what a constant effect produces remains unanswered, because the simulations barely responded to planted variation. The Mantel-Haenszel random-effects results come from our implementation, and a second implementation written by the same AI system from the same published algorithm reproduced them (Table S6); neither is Review Manager. We did not study bivariate or binomial mixed models. No human has checked the analysis against the source reviews.

## Conclusions

The choice between RR and RD changed the significance verdict in 10 to 11% of inverse-variance random-effects meta-analyses (one in nine, or one in ten without exact copies), with no case of significant effects in opposite directions. This rate depended on the counted event (11.4% against 2.8%) and on the pooling method (0.5% for Mantel-Haenszel fixed effect, 10.4% to 13.3% for five others), that is about 9 and up to 13 points; both are choices that a review makes, often without stating them. Simulated data with a constant effect also produced such differences. Measure, event and method should be fixed together and in advance.

## Declarations

**Ethics approval and consent:** Not sought; the study used aggregate counts from published systematic reviews and involved no individual participant data [OWNER TO CONFIRM: that no approval is required at the author's institution].

**Reporting guidelines:** The reporting items for meta-epidemiological studies [22] are addressed one by one in Table S7. The simulations follow the aims, data-generating mechanisms, estimands, methods and performance measures framework [23], laid out in Table S11. No guideline fits an analysis of this design exactly (STROBE concerns observational studies of people), so both are adaptations.

**Funding:** [OWNER TO CONFIRM]

**Competing interests:** One author works for Cochrane [OWNER TO CONFIRM: which author and what role]. One author is a Cochrane review author, and the access that this gives was used to download the data files. One author maintains the Pairwise70 package, the source of the data files, and is named as its author. [OWNER TO CONFIRM: which authors these statements concern]. [OWNER TO CONFIRM: the author is an editor or editorial board member of the journal to which this may be submitted (state the role and journal); if so, an independent editor must handle the manuscript and the author must take no part in decisions about it]. [OWNER TO CONFIRM: any other interests.]

**Author contributions:** [OWNER TO CONFIRM]

**Acknowledgements:** [OWNER TO CONFIRM]

**Data availability:** Released with the article: the analysis scripts, figures, aggregate results (summary tables, simulation summaries, JSON files and run logs) and a manifest of the 595 data files (name, review DOI, size and SHA-256 value). Not released, because they are derived analysis by analysis from Cochrane review data: the per-analysis result files, the two input tables, the simulation replicate files and the sheet for the human check. Study-level data are not redistributed; each review can be found in the Cochrane Library. The data were used with Cochrane's permission [OWNER TO CONFIRM: form, date, reference and scope of the permission, including automated download, processing by artificial intelligence tools and publication of derived summaries]. [OWNER TO CONFIRM: repository, DOI and licence]

**Code availability:** The scripts, including the data reader and the code that builds the input tables, are released. Given the data files listed in the manifest, they rebuild the tables that are not released. The number check needs those rebuilt files. [OWNER TO CONFIRM: public repository and archived DOI.]

## References

1. Sinclair JC, Bracken MB. Clinically useful measures of effect in binary analyses of randomized trials. J Clin Epidemiol. 1994;47(8):881-889. PMID: 7730891. doi: 10.1016/0895-4356(94)90191-0
2. Guyatt GH, Oxman AD, Santesso N, Helfand M, Vist G, Kunz R, et al. GRADE guidelines: 12. Preparing summary of findings tables-binary outcomes. J Clin Epidemiol. 2013;66(2):158-172. PMID: 22609141. doi: 10.1016/j.jclinepi.2012.01.012
3. Engels EA, Schmid CH, Terrin N, Olkin I, Lau J. Heterogeneity and statistical significance in meta-analysis: an empirical study of 125 meta-analyses. Stat Med. 2000;19(13):1707-1728. PMID: 10861773. doi: 10.1002/1097-0258(20000715)19:13<1707::aid-sim491>3.0.co;2-p
4. Deeks JJ. Issues in the selection of a summary statistic for meta-analysis of clinical trials with binary outcomes. Stat Med. 2002;21(11):1575-1600. PMID: 12111921. doi: 10.1002/sim.1188
5. Furukawa TA, Guyatt GH, Griffith LE. Can we individualize the 'number needed to treat'? An empirical study of summary effect measures in meta-analyses. Int J Epidemiol. 2002;31(1):72-76. PMID: 11914297. doi: 10.1093/ije/31.1.72
6. Papageorgiou SN, Tsiranidou E, Antonoglou GN, Deschner J, Jäger A. Choice of effect measure for meta-analyses of dichotomous outcomes influenced the identified heterogeneity and direction of small-study effects. J Clin Epidemiol. 2015;68(5):534-541. PMID: 25666885. doi: 10.1016/j.jclinepi.2015.01.004
7. Zhao Y, Slate EH, Xu C, Chu H, Lin L. Empirical comparisons of heterogeneity magnitudes of the risk difference, relative risk, and odds ratio. Syst Rev. 2022;11(1):26. PMID: 35151340. doi: 10.1186/s13643-022-01895-7
8. Xiao M, Chen Y, Cole SR, MacLehose RF, Richardson DB, Chu H. Controversy and debate: questionable utility of the relative risk in clinical research: paper 2: is the odds ratio "portable" in meta-analysis? Time to consider bivariate generalized linear mixed model. J Clin Epidemiol. 2022;142:280-287. PMID: 34384876. doi: 10.1016/j.jclinepi.2021.08.004
9. Doi SA, Furuya-Kanamori L, Xu C, Chivese T, Lin L, Musa OAH, et al. The odds ratio is "portable" across baseline risk but not the relative risk: time to do away with the log link in binomial regression. J Clin Epidemiol. 2022;142:288-293. PMID: 34380019. doi: 10.1016/j.jclinepi.2021.08.003
10. Murad MH, Wang Z, Xiao M, Chu H, Lin L. Variability of relative treatment effect among populations with low, moderate and high control group event rates: a meta-epidemiological study. BMC Med Res Methodol. 2024;24(1):263. PMID: 39487397. doi: 10.1186/s12874-024-02388-y
11. Tsujimoto Y, Kataoka Y, Tsutsumi Y, So R, Furukawa TA. Flipping death-to-survival event coding shifted pooled risk ratios and GRADE imprecision ratings in 2,071 Cochrane meta-analyses. J Clin Epidemiol. 2026;201:112553. PMID: 42880678. doi: 10.1016/j.jclinepi.2026.112553
12. Greenland S, Robins JM. Estimation of a common effect parameter from sparse follow-up data. Biometrics. 1985;41(1):55-68. PMID: 4005387.
13. Sweeting MJ, Sutton AJ, Lambert PC. What to add to nothing? Use and avoidance of continuity corrections in meta-analysis of sparse data. Stat Med. 2004;23(9):1351-1375. PMID: 15116347. doi: 10.1002/sim.1761
14. Bradburn MJ, Deeks JJ, Berlin JA, Russell Localio A. Much ado about nothing: a comparison of the performance of meta-analytical methods with rare events. Stat Med. 2007;26(1):53-77. PMID: 16596572. doi: 10.1002/sim.2528
15. Bakbergenuly I, Hoaglin DC, Kulinskaya E. Pitfalls of using the risk ratio in meta-analysis. Res Synth Methods. 2019;10(3):398-419. PMID: 30854785. doi: 10.1002/jrsm.1347
16. Viechtbauer W. Conducting meta-analyses in R with the metafor package. J Stat Softw. 2010;36(3):1-48. doi: 10.18637/jss.v036.i03
17. DerSimonian R, Laird N. Meta-analysis in clinical trials. Control Clin Trials. 1986;7(3):177-188. PMID: 3802833. doi: 10.1016/0197-2456(86)90046-2
18. IntHout J, Ioannidis JPA, Borm GF. The Hartung-Knapp-Sidik-Jonkman method for random effects meta-analysis is straightforward and considerably outperforms the standard DerSimonian-Laird method. BMC Med Res Methodol. 2014;14:25. PMID: 24548571. doi: 10.1186/1471-2288-14-25
19. Deeks JJ, Higgins JPT, on behalf of the Cochrane Statistical Methods Group. Statistical algorithms in Review Manager. May 2022. Accessed 16 December 2026. Available from https://documentation.cochrane.org/revman-kb/files/210600101/210600103/1/1654774257333/Statistical_methods_in_revman.pdf
20. Deeks JJ, Higgins JP, Altman DG, McKenzie JE, Veroniki AA, Simmonds M, editors. Chapter 10: Analysing data and undertaking meta-analyses (last updated November 2026). In: Higgins JP, Thomas J, Chandler J, Cumpston M, Li T, Page MJ, et al., editors. Cochrane Handbook for Systematic Reviews of Interventions, version 6.5.1. Cochrane; 2026. Accessed 16 December 2026. Available from https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-10
21. Piaget-Rossel R, Taffé P. Meta-analysis of rare events under the assumption of a homogeneous treatment effect. Biom J. 2019;61(6):1557-1574. PMID: 31172565. doi: 10.1002/bimj.201800381
22. Murad MH, Wang Z. Guidelines for reporting meta-epidemiological methodology research. Evid Based Med. 2017;22(4):139-142. PMID: 28701372. doi: 10.1136/ebmed-2017-110713
23. Morris TP, White IR, Crowther MJ. Using simulation studies to evaluate statistical methods. Stat Med. 2019;38(11):2074-2102. PMID: 30652356. doi: 10.1002/sim.8086
