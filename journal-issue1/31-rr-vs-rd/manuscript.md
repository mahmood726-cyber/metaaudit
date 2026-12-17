# Risk ratio or risk difference? A meta-epidemiological study of how often statistical significance depends on the measure in 2,877 re-pooled Cochrane analyses

**Article type:** Original research (meta-research) [OWNER TO CONFIRM: article type used by the journal].

**Authors:** [OWNER TO CONFIRM: authors and order]

**Affiliations:** [OWNER TO CONFIRM]

**ORCID:** [OWNER TO CONFIRM]

**Correspondence:** [OWNER TO CONFIRM]

**Keywords:** Meta-Analysis as Topic; Risk; Odds Ratio; Data Interpretation, Statistical; Systematic Reviews as Topic

## Abstract

**Background:** Trials with yes-or-no outcomes can be combined as a risk ratio (how many times more or less likely an event is) or as a risk difference (how many more or fewer people in 100 have it). The same counts can give a statistically significant result on one measure only. We measured how often, and the role of the pooling method.

**Methods:** We re-analysed 2,877 Cochrane meta-analyses of at least three studies, using the same studies for both measures, mainly with inverse-variance random-effects pooling. We counted differences in direction, significance at the 5% level, and importance (risk ratio outside 0.80 to 1.25 versus risk difference of at least 2 percentage points). We compared results with simulations in which the true effect was the same in every study, and across pooling methods and event coding. The plan was written beforehand but not registered.

**Results:** The measures pointed in different directions in 6.6% of analyses (95% interval 5.4 to 7.7), never when either result was significant. Significance verdicts differed in 10.9% (9.2 to 12.7); of 1,163 analyses significant on at least one measure, 314 (27.0%) were significant on only one. Without exact copies of analyses (post hoc), verdicts differed in 9.9%. Importance verdicts differed in 31.3% (28.1 to 34.5). In post hoc simulations matched for how often results were significant, verdicts differed in 12.1% with one true risk ratio and 11.7% with one true risk difference. Post hoc, disagreement was 11.4% when the risk ratio always counted the rarer outcome and 2.8% when it always counted the commoner one, as arithmetic largely predicts. With Mantel-Haenszel fixed-effect pooling, where both measures share one numerator, it was 0.5% (0.2 to 0.8); with Mantel-Haenszel random-effects pooling, 12.0%.

**Conclusions:** With inverse-variance random-effects pooling, about one analysis in nine (one in ten without copies) was significant on one measure only, no more often than in our constant-effect simulations. It was much lower when the risk ratio counted the commoner outcome (largely by arithmetic), or with Mantel-Haenszel fixed-effect pooling, but not with Mantel-Haenszel random effects. A changed verdict is not by itself evidence that the treatment effect varies.

## Introduction

A meta-analysis of a yes-or-no outcome, such as death or recovery, has to express the treatment effect on some scale. Relative measures (risk ratio, RR; odds ratio, OR) and the absolute risk difference (RD) answer different clinical questions, and reporting both is widely advised [1]. Guidance on summary tables prefers pooling a relative measure and then applying it to a baseline risk to obtain absolute effects [2].

The choice of scale has been studied for decades. In 125 meta-analyses, the OR and RD mostly agreed about statistical significance and never pointed to significant effects in opposite directions, although the RD showed more heterogeneity (variation between studies beyond chance) [3]. Relative measures have been found on average more consistent than the RD across studies and across baseline risks [4,5]. In 235 meta-analyses re-analysed with all three measures, conclusions about significance rarely changed [6]. A comparison of 64,929 Cochrane meta-analyses found larger heterogeneity for the RD [7]. Whether any measure can be carried across populations with different baseline risks remains debated [8-10], and even the choice of which outcome to count as the event (death or survival) changes pooled RRs, with a change in significance in 9.6% of 2,071 Cochrane meta-analyses [11].

What a review author or reader needs to know is narrower: how often the pooled RR and the pooled RD from the same trials lead to different verdicts, whether this is more than would be expected if the treatment had one and the same effect in every trial, and whether it depends on how the trials were pooled. Pooling method may matter because the common inverse-variance method weights each trial by the precision of its own estimate, which differs between scales, whereas the Mantel-Haenszel fixed-effect method uses weights that behave better with sparse data [12-15]. We examined these questions in a large set of Cochrane analyses.

## Methods

### Design and pre-specification

This is a meta-epidemiological re-analysis of study counts from published systematic reviews. A written analysis plan was completed on 9 December 2026, before any pooled RR or RD, any disagreement rate, or any eligibility count had been computed. Before writing it, column names and four rows of one data file, and abstracts of earlier work, had been inspected. The plan was not registered and was not under version control, so its timing rests only on the file's time stamp; the same AI system wrote the plan, the code and this article. The plan fixed the data source, eligibility, the common study set, the estimator, the three primary outcomes and their thresholds, the clustering rules, the simulation scenarios, sensitivity analyses and negative-control comparisons. Analyses added after the results were seen are labelled post hoc. Deviations are listed in the Supplement (Table S1).

### Data

We used 595 data files of Cochrane reviews (591 review numbers) from Pairwise70, an R data package (version 2.0.0; https://github.com/mahmood726-cyber/Pairwise70) that one of the authors maintains and is named as author of. The data were used with Cochrane's permission [OWNER TO CONFIRM: form, date, reference and scope of the permission, including automated download, processing by artificial intelligence tools and publication of derived summaries]. The files were downloaded from the Cochrane Library with an automated (Selenium) web browser, using the access that one of the authors has as a Cochrane review author, and were analysed by an AI system. The package's public documentation does not describe the download correctly. [OWNER TO CONFIRM: download dates] An analysis was defined by review file, comparison and analysis number. Analyses were classed as binary by a data reader that had been corrected for two faults (wrong data type and merged analyses) [OWNER TO CONFIRM: citation for the correction report, if published]; 11,903 analyses were binary.

Within an analysis we dropped study rows with missing or impossible counts, and studies with no events in either group or events in everyone in both groups, because these carry no information on the RR. RR and RD were always computed from exactly the same studies. We required at least three such studies. To keep one estimate per analysis we excluded analyses with two or more subgroups or with the same study listed twice. The "event" is whatever the review counted; we did not classify it as a benefit or a harm.

### Pooling

For each study we added 0.5 to all four cells only if one of them was zero. The primary analysis was a random-effects meta-analysis with inverse-variance weights, the between-study variance estimated by restricted maximum likelihood (REML), and a normal-theory 95% confidence interval, using metafor 5.0.1 in R 4.6.0 [16]. A result was called significant if its two-sided P value was below 0.05. The search for the REML estimate was started at the best value on a grid and run to a convergence threshold of 1e-10. The software's default threshold is coarse for the small variances of risk differences (Table S1).

Sensitivity analyses used the DerSimonian-Laird estimator [17], the Hartung-Knapp adjustment without any floor [18], Mantel-Haenszel fixed-effect pooling (no zero-cell correction in the pooled estimate), all analyses regardless of subgroups, double-zero studies kept for the RD, only studies without zero cells, at least ten studies, other importance thresholds, a 1% significance level, and the latest version of each review.

### Outcomes

The three primary outcomes, for each analysis, were: (1) the pooled log RR and pooled RD have different signs; (2) one is significant and the other is not; (3) the RR is outside 0.80 to 1.25 while the absolute RD is below 0.02, or the reverse. These thresholds are conventions chosen in advance, not clinical judgements for any particular outcome. We also summarised results by the standard deviation of control-group risk across the studies of an analysis (0.05 or less; above 0.05 to 0.10; above 0.10), and by number of studies, heterogeneity and number of events.

Proportions have 95% intervals from resampling whole reviews (2,000 resamples), because analyses within a review are not independent. As planned, we repeated the primary outcomes using one analysis per review (the first eligible; a random one, 200 times) and averaging within reviews.

### Simulation benchmark

The aim was to find how often the two verdicts differ when the true effect is the same in every study. The performance measure was the proportion of simulated data sets in which one result was significant and the other was not, averaged over analyses with equal weight. Simulated data sets kept the study sizes, were drawn as binomial counts, and were analysed as the real data were, using our own REML code. Data sets with fewer than three informative studies were discarded. Simulations were run in R 4.6.0 with fixed seeds (base 20261209 for the planned run and 20261212 for the post hoc run), and we report Monte Carlo standard errors.

*Planned run.* For a random sample of 1,500 eligible analyses we kept the observed control-group risks and drew 100 replicates under each of three truths: one common RR equal to the pooled RR, one common RD equal to the pooled RD, and no effect. Simulated treatment risks were limited to at most 0.99 (common RR) or to 0.001 to 0.999 (common RD). This design had two weaknesses, seen only after the results. Under a common RR, a study with no observed control events was given a treatment risk of zero, so it could never contribute. And simulated results were more often significant than observed ones.

*Post hoc run.* For all 2,877 analyses we drew 40 replicates, with control-group risks set to (events + 0.5)/(participants + 1) and the same limits on treatment risks. The common effect was the pooled estimate (log RR or RD) multiplied by 1, 0.8, 0.7 or 0.6. We took as matched the factor whose average frequency of significance, over both measures and both truths, was closest to the observed one. This was 0.7, chosen after seeing the results. Intervals for observed minus simulated differences come from resampling reviews.

There is no between-study variation in these simulations; they are a benchmark, not a formal test.

### Post hoc analyses

After seeing the planned results we added: inverse-variance fixed-effect pooling; comparisons of other analytic choices beyond the two planned negative controls (RR against OR, and the RR of non-events against the RD); the paired difference between observed and simulated disagreement; the signal-matched simulation; how close disagreements lay to the significance limit; and a check of whether direction disagreements involved any significant result. After review of a draft we added: Mantel-Haenszel random-effects pooling; disagreement by whether the counted event was the rarer outcome (pooled control-group risk of 0.5 or less) or the commoner one; disagreement by the difference in I² between the measures; and an interval for observed minus simulated disagreement in the lowest-spread group (Table S8).

After a further review on 17 December 2026 we added a sensitivity analysis that keeps one of each set of exact copies: analyses of the same review (any version) with identical two-by-two counts in every informative study, in any order. The first was kept, and the saved simulation replicates were summarised on the same set without being re-run.

For Mantel-Haenszel random effects we followed the published Review Manager algorithms [19,20]: the DerSimonian-Laird estimator, with the heterogeneity statistic taken about the Mantel-Haenszel fixed-effect estimate, and inverse-variance weights. This is our own implementation, with the same zero-cell correction of study estimates as the main analysis, not output from Review Manager. The same code with the statistic taken about the inverse-variance estimate reproduced every DerSimonian-Laird verdict of metafor.

### Verification

A second program, written in Python without metafor, re-read the raw files, re-applied the eligibility rules and recomputed every eligible analysis (the list of binary analyses was taken as given). It found the same 2,877 analyses with the same number of studies; pooled estimates agreed to within 1e-7, and every significance verdict matched, for random-effects and Mantel-Haenszel fixed-effect pooling. In analyses from reviews that reported RRs, the stored study-level RR was reproduced from the counts, within 1%, in 19,650 of 19,650 study rows. A script checks the numbers in this article against the saved result files. The second program did not cover Mantel-Haenszel random effects. No person has re-run the analysis or compared a sample of analyses with the published reviews.

### Use of artificial intelligence

An AI system (Claude, Anthropic) [OWNER TO CONFIRM: model versions and dates] searched the literature, wrote the analysis plan and all code, ran the analyses, drew the figures and wrote this text, at the direction of the authors. No human has re-run or independently verified the work. The second program and the number check were written by the same AI system and are not independent review.

## Results

### Analyses included

Of 11,903 binary analyses, 4,933 had at least three informative studies and 2,877 of these had a single estimate (Figure 1). They came from 342 reviews. The median number of studies was 5 (interquartile range 3 to 9), 1,469 analyses had at least one zero cell, and the median control-group risk was 11.3%. The stored effect measure of the review was the RR in 2,607 analyses, the OR in 237 and the RD in 33; the RR and RD disagreed about significance in 10.9%, 11.8% and 9.1% of these (post hoc).

![flow diagram from 11,903 binary analyses to 2,877 analysed.](figures/fig1_flow.png)

**Figure 1.** Selection of analyses.

### Main results

Results are in Table 1. The RR and RD had opposite signs in 190 analyses (6.6%); in none of these was either result significant. There was no analysis in which both were significant in opposite directions. Significance verdicts differed in 314 analyses (10.9%): the RR alone was significant in 215 and the RD alone in 99. Among analyses with a significant RR, the RD interval included no difference in 20.2%; among those with a significant RD, the RR interval included no difference in 10.4%. By the planned labels this is a "modest" rate (5% to 15%).

**Table 1.** Disagreement between pooled RR and pooled RD (primary analysis)

| Outcome | All 2,877 analyses, % (95% interval) | Number | First analysis per review (n = 342), % | Random analysis per review, mean % (range) | Mean of within-review proportions, % |
|---|---|---|---|---|---|
| Opposite direction | 6.6 (5.4 to 7.7) | 190 | 8.2 | 6.3 (3.2 to 9.9) | 6.2 |
| One significant, one not | 10.9 (9.2 to 12.7) | 314 | 9.4 | 9.4 (5.8 to 13.5) | 9.5 |
| Different importance verdict | 31.3 (28.1 to 34.5) | 901 | 33.9 | 33.3 (27.8 to 39.2) | 33.4 |
| Both significant, opposite directions | 0 | 0 | 0 | 0 | 0 |

The importance rule labelled a similar share of analyses important on each scale (RR 52.1%, RD 53.3%) but not the same ones. This is largely built into the two definitions, since the RD equals the RR's relative change multiplied by the baseline risk.

The two measures agreed on significance in 89.1% of analyses (kappa 0.76). The median ratio of the absolute z statistics (RD to RR) was 1.00. When the RR was computed for non-events instead of events, its verdict differed from that of the RD in 94 analyses (3.3%, 95% interval 2.4 to 4.3), a planned negative control. The RR and OR differed in 2.6%, also as planned.

The effect of event coding was mainly an effect of how common the counted event was (post hoc). Where it was the rarer outcome (2,573 analyses), the RR of events disagreed with the RD in 11.5% and the RR of non-events in 2.4%. Where it was the commoner outcome (304 analyses), the figures were 5.9% and 10.2%. Coding every analysis so that the RR counted the rarer outcome gave disagreement in 11.4% (95% interval 9.8 to 12.9); counting the commoner outcome gave 2.8% (2.1 to 3.6). The low figure for non-events in the whole set therefore arises because most events in these analyses are rare; counting non-events is not in itself safer.

Much of this is arithmetic. When events are rare, the log RR of the non-event, log((1 − p1)/(1 − p0)), is approximately −RD/(1 − p0), where p1 and p0 are the risks with treatment and control; it is close to a rescaled RD. In the 1,348 analyses with pooled control-group risk of 0.10 or less, the RR of non-events disagreed with the RD about significance in 0.8% (median difference in absolute z 0.02), against 12.0% (0.34) for the RR of events (post hoc). Agreement between the RD and the RR of the commoner outcome is therefore expected, just as agreement under Mantel-Haenszel fixed-effect pooling follows from the two statistics sharing a numerator; neither says anything about which verdict is right.

The plan required the headline results to stay within the intervals of the main analysis when one analysis per review was used. Significance and importance disagreement did. Direction disagreement with the first analysis per review was 8.2%, outside 5.4 to 7.7, so by the plan's rule the direction result is not stable.

### Exact copies

The plan did not provide for analyses that repeat one another (post hoc). Of the 2,877 analyses, 499 (from 72 reviews) were exact copies of an earlier analysis in the same review. With one of each, 2,378 analyses remained. The RR and RD then differed in direction in 6.6% (95% interval 5.4 to 7.6), in significance in 9.9% (8.7 to 11.2; 236 analyses, about one in ten) and in importance in 32.2% (29.6 to 34.9). With Mantel-Haenszel fixed-effect pooling significance differed in 0.6%, and with the other five pooling methods in 9.5% to 12.7%. Disagreement was 10.6% when the RR always counted the rarer outcome and 2.7% when it always counted the commoner one. On the same 2,378 analyses, the simulations at the matching factor of 0.7, which still matched best, gave 11.5% under one common RR and 11.2% under one common RD. Observed minus simulated was -1.5 points (95% interval -2.7 to -0.4) and -1.3 points (-2.4 to -0.1). On this set the observed rate was therefore slightly below both simulations, with intervals that exclude zero; with copies included, the intervals included zero. Neither version shows more disagreement than the constant-effect benchmark (Table S9).

### Comparison with constant-effect simulations

In the planned simulations, verdicts differed in 12.5% of replicates under one common RR, 12.6% under one common RD and 3.5% with no effect (Monte Carlo standard error at most 0.08 points). On the same analyses the observed rate was 1.5 points lower than under a common RR (95% interval 3.2 lower to 0.3 higher) and 1.6 points lower than under a common RD (3.2 lower to 0.1 higher). However, simulated results were more often significant (RR 47.4% under a common RR) than observed ones (36.1%), and 1,387 analyses could be simulated under a common RR against 1,496 under a common RD.

In the post hoc run on all analyses, with the pooled estimates as truth, verdicts differed in 13.1% under one common RR and 12.4% under one common RD, and simulated results were again more often significant than observed ones. When the effects were multiplied by 0.7, so that the frequency of significance approximately matched, the figures were 12.1% and 11.7%, and 3.5% with no effect (Monte Carlo standard error at most 0.09 points). Observed minus simulated was -1.2 points (95% interval -2.6 to 0.4) and -0.7 points (-2.2 to 0.8). Among analyses significant on at least one measure, the share significant on only one was 27.0% observed and 30.1% and 28.9% in the two matched simulations. The other factors gave the same reading: the observed rate was not above either constant-effect simulation on average (Table S4b). The observed rate was therefore not higher than in this benchmark of a constant effect on either scale. This does not show that effects were constant: we did not test whether the benchmark would detect real effect modification.

The planned expectation that disagreement would rise with the spread of control-group risk was not met: observed rates were 11.1%, 8.0% and 12.3% in the three groups (Figure 2). By the plan's reading rule, an observed rate above both constant-effect simulations counts as evidence of divergence driven by heterogeneity or baseline risk. This happened in the group with the least spread, in the planned run (12.0% against 11.0% and 10.8%) and in the matched run (11.1% against 10.5% and 9.1%). In the matched run the differences were 0.6 points (95% interval -1.4 to 2.7) and 2.0 points (-0.2 to 3.9); both intervals include zero, so we do not regard this as clear evidence. Disagreement also did not rise with the heterogeneity of the RR (RR I² 25% or less, 11.2%; above 25% to 75%, 11.5%; above 75%, 7.4%). The RD was nevertheless more heterogeneous than the RR (median I² 26.0% against 6.8%; RD I² more than 5 points higher in 41.5% of analyses and lower in 12.6%), in line with earlier work [7]. Estimated between-study variance was zero in 46.3% of analyses for the RR and 39.0% for the RD.

Disagreement was, however, concentrated where the two measures differed in heterogeneity (post hoc). It was 3.9% (95% interval 2.7 to 5.4) in the 1,322 analyses with I² values within 5 points of each other, 9.5% (5.7 to 13.3) where the I² of the RD was higher by more than 5 and up to 25 points, 23.9% (19.4 to 28.5) where it was higher by more than 25 points, and 17.1% (12.3 to 22.7) where it was lower by 5 points or more. This is an association. The simulations did not save I², so we do not know how much of it chance alone would produce.

![grouped bar chart; observed bars are slightly above the two constant-effect simulations in the lowest-spread group, below them in the other two, and well above the no-effect simulation in all three.](figures/fig2_simulation.png)

**Figure 2.** Observed disagreement in significance and disagreement in the signal-matched simulations (post hoc), by spread of control-group risk, all 2,877 analyses.

### The pooling method

We compared six pooling methods (Table 2, Figure 3). Five gave significance disagreement of 10.4% to 13.3%; only Mantel-Haenszel fixed effect differed. With Mantel-Haenszel fixed-effect pooling, the RR and RD never had opposite signs and their significance differed in 14 of 2,851 analyses (0.5%); the other 26 had no Mantel-Haenszel fixed-effect RR. The agreement in direction is an identity: the Mantel-Haenszel fixed-effect log RR is positive exactly when the sum over studies of (a × n2 − c × n1)/N is positive (a and c events among n1 treated and n2 control participants, N = n1 + n2), and that same sum is the numerator of the Mantel-Haenszel fixed-effect RD. The two tests are therefore built on one quantity and differ in the scale on which it is tested and in how its variance is estimated. With inverse-variance weights and no between-study variance (post hoc), disagreement was 10.4% for significance and 9.8% for direction, so it does not depend on the random-effects variance.

Mantel-Haenszel random-effects pooling (post hoc) did not give the agreement seen with the fixed-effect method: significance differed in 342 of 2,851 analyses (12.0%) and direction in 6.4%. With 0.5 also added to zero cells in the Mantel-Haenszel estimate, which then exists for all 2,877 analyses, significance differed in 12.0%.

**Table 2.** Disagreement between RR and RD by pooling method

| Pooling method | Analyses | Opposite direction, % | One significant, one not, % (95% interval) |
|---|---|---|---|
| Mantel-Haenszel, fixed effect | 2,851 | 0.0 | 0.5 (0.2 to 0.8) |
| Mantel-Haenszel, DerSimonian-Laird random effects (post hoc) | 2,851 | 6.4 | 12.0 (10.0 to 13.8) |
| Inverse variance, fixed effect (post hoc) | 2,877 | 9.8 | 10.4 (8.7 to 12.1) |
| Inverse variance, DerSimonian-Laird | 2,877 | 6.8 | 10.7 (9.1 to 12.2) |
| Inverse variance, REML (primary) | 2,877 | 6.6 | 10.9 (9.2 to 12.7) |
| Inverse variance, REML with Hartung-Knapp | 2,877 | 6.6 | 13.3 (11.3 to 15.4) |

![two scatter plots; under inverse-variance random effects the points form a broad cloud with disagreements around the significance limits, under Mantel-Haenszel fixed-effect pooling they lie close to a single line.](figures/fig3_zscores.png)

**Figure 3.** Verdict on the RR plotted against verdict on the RD for every analysis. z is the estimate divided by its standard error; dashed lines mark the 5% significance limits; values beyond 8 are drawn at the edge.

### Other analytic choices and sensitivity analyses

On the same analyses (Figure 4; the comparisons in this paragraph other than RR against OR are post hoc), switching from the RR to the OR changed the significance verdict in 2.6%, and switching from REML to DerSimonian-Laird changed the RR verdict in 2.4%. Larger changes came from applying the Hartung-Knapp adjustment to the RR (12.2%), from moving the RR from REML to Mantel-Haenszel fixed-effect pooling (11.9%; 17.1% for the RD), and from counting non-events instead of events in the RR (12.9%). The last comparison is related to, but broader than, the published finding for death and survival outcomes [11].

![dot plot of twelve comparisons ranging from 0.5% to 17.1%.](figures/fig4_comparisons.png)

**Figure 4.** Share of analyses in which the significance verdict differs between two analytic choices. Orange: RR against RD. Blue: other choices.

In the planned sensitivity analyses with inverse-variance pooling, significance disagreement stayed between 9.4% and 13.3% and direction disagreement between 5.8% and 7.0% (Table S2). It was lower when analyses had 20 or more studies (2.4%) or 20 or fewer events (4.0%, where few results were significant at all); other subgroups are in Table S3.

## Discussion

### Main findings

With inverse-variance random-effects pooling, RR and RD from the same studies disagreed about significance in about one Cochrane analysis in nine, or one in ten when exact copies were removed (post hoc). They never supported significant effects in opposite directions. Disagreement was no more frequent than in simulations with the same effect in every study, including simulations matched for how often results were significant. It was much less frequent with Mantel-Haenszel fixed-effect pooling, but not with Mantel-Haenszel random effects (12.0%).

Two features of an analysis help to say when to expect disagreement, both found post hoc. First, how common the event is: the RR of the commoner outcome usually agreed with the RD about significance (disagreement 2.8%), whereas the RR of the rarer outcome often did not (11.4%). This first feature is largely built into the two measures and does not show which verdict is right. Second, how differently heterogeneous the two measures are: disagreement ranged from 3.9% where their I² values were close to 23.9% where the RD was far more heterogeneous.

### Relation to earlier work

The absence of significant conclusions in opposite directions repeats what was found for OR and RD in 125 meta-analyses [3], and larger heterogeneity on the RD scale repeats several studies [3-5,7]. Earlier work described changes of significance between measures as uncommon [3,6]. Our figures add the size of the disagreement in a larger set, a benchmark for how much arises without any difference in the treatment effect between studies, and the contrast between weighting methods. Engels and colleagues traced their two exceptions to the weights given to individual trials [3], and simulations under a homogeneous effect have found inverse-variance pooling less reliable than Mantel-Haenszel fixed-effect pooling for rare events [21]. Inverse-variance weights depend on the scale: a study with very few events has a large variance for the log RR but a small one for the RD, so the two pooled results can emphasise different studies. Weighted least-squares estimators of the RR and RD are known to be biased with sparse data, unlike Mantel-Haenszel fixed-effect estimators [12,14,15], and results in sparse data also depend on zero-cell corrections [13]. Our study shows how often verdicts differ; it does not show which verdict is correct.

### Implications

A reader who sees a significant RR and a non-significant RD (or the reverse) should not take this alone as a sign that the effect varies between populations. Authors of reviews should state the measure and pooling method in advance, pool on one scale and derive absolute effects from stated baseline risks, as existing guidance advises [2], and avoid switching measure after seeing results. Mantel-Haenszel fixed-effect tests on the two scales nearly coincide, but agreement does not show that either is correct, and the method assumes a common effect. Restricted maximum likelihood has been available in Review Manager since 2024 and is now its default [20]. The fixed-effect method is also not the "Mantel-Haenszel" random-effects option of Review Manager, which is a form of the DerSimonian-Laird method: it uses that estimator and weights studies by inverse variance, differing from the inverse-variance option only in how the heterogeneity statistic is computed [19,20]; in our implementation the two measures then disagreed in 12.0%. The sizes of effect on the two scales still differ in meaning.

### Limitations

First, the plan was not registered and its timing cannot be verified independently. Second, the data come from one derived collection of Cochrane reviews whose selection, provenance and completeness we have not established; results may not apply to other reviews. Third, only 2,877 of 11,903 binary analyses were eligible: most have fewer than three informative studies, and subgrouped analyses were excluded, although including them changed little. Fourth, analyses from one review often share studies; resampling by review allows for this only partly. Exact copies were removed only in a post hoc analysis, which gave significance disagreement of 9.9% rather than 10.9%; analyses that share only some studies remain, and studies shared between reviews were not identified. Fifth, we did not know whether events were benefits or harms, and we applied one method to every analysis, not the measure and model each review chose. Sixth, significance at 5% is a crude summary: in a post hoc look, in 90% of disagreements at least one of the two z statistics was within 0.5 of the significance limit, so many reflect small numerical differences near a threshold. Seventh, the importance thresholds are generic. Eighth, the simulations use estimated effects, scaled or not, as truth and assume no between-study variation; the matching factor was chosen after seeing the results; and we did not test whether the benchmark would detect real effect modification. Ninth, the Mantel-Haenszel random-effects results come from our implementation of the published algorithm, and Review Manager may treat zero cells differently. Tenth, we did not study the bivariate or binomial mixed models that avoid zero-cell corrections. Finally, no human has checked the analysis against the source reviews.

## Conclusions

In inverse-variance random-effects meta-analysis, the choice between RR and RD changed the significance verdict in roughly one analysis in nine (one in ten without exact copies), with no case of significant effects in opposite directions. Differences of this size arose when the simulated effect was constant. Five of six pooling methods gave disagreement of 10.4% to 13.3%; only Mantel-Haenszel fixed effect differed. The rate was also much lower when the RR counted the commoner outcome, largely because that RR is then close to a rescaled RD. Measure, event and method should be fixed together and in advance.

## Declarations

**Ethics approval and consent:** Not sought; the study used aggregate counts from published systematic reviews and involved no individual participant data [OWNER TO CONFIRM: that no approval is required at the author's institution].

**Funding:** [OWNER TO CONFIRM]

**Competing interests:** One author works for Cochrane [OWNER TO CONFIRM: which author and what role]. One author is a Cochrane review author, and the access that this gives was used to download the data files. One author maintains the Pairwise70 package, the source of the data files, and is named as its author. [OWNER TO CONFIRM: which authors these statements concern]. [OWNER TO CONFIRM: the author is an editor or editorial board member of the journal to which this may be submitted (state the role and journal); if so, an independent editor must handle the manuscript and the author must take no part in decisions about it]. [OWNER TO CONFIRM: any other interests.]

**Author contributions:** [OWNER TO CONFIRM]

**Acknowledgements:** [OWNER TO CONFIRM]

**Data availability:** Released with the article: the analysis scripts, the figures and aggregate results (summary tables, simulation summaries, JSON files and run logs). Not released, because they are derived analysis by analysis from Cochrane review data: the per-analysis result files (identifiers, counts, estimates, intervals and verdicts), the two per-analysis input tables, the simulation replicate files and the sheet for the human check. Study-level data are not redistributed; each review can be found in the Cochrane Library. The data were used with Cochrane's permission [OWNER TO CONFIRM: form, date, reference and scope of the permission, including automated download, processing by artificial intelligence tools and publication of derived summaries]. [OWNER TO CONFIRM: repository, DOI and licence]

**Code availability:** The scripts are in `code/`. They read the Pairwise70 data files and input tables and per-analysis files that are not released, so the public copy cannot be run as it stands; this includes the number check, `code/verify_numbers.py`. [OWNER TO CONFIRM: public repository and archived DOI.]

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
