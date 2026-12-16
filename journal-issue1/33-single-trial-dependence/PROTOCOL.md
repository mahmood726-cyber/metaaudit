# Protocol: How often does a statistically significant Cochrane meta-analysis depend on a single study?

Version 1.0, 12 December 2026. Written by an AI system (Claude, Anthropic). No human has checked this protocol.
Fixed before any leave-one-study-out result was computed for this study. Its SHA-256 and UTC time are in `PROTOCOL.sha256`.
This is a local, hash-stamped registration. It was not lodged in a public registry.

## 1. Question

Among Cochrane meta-analyses with a statistically significant pooled result, in what proportion does removing one study remove that significance, and is this more or less often than chance allocation of the between-study scatter would give?

## 2. What is already known, and what this adds

A PubMed search on 12 December 2026 (with a Consensus and a web search) found: a fragility index that changes event counts, not studies (Atal 2019); properties of that index on Cochrane data (Xing 2025); agreement of the single most precise trial with the meta-analysis in 200 Cochrane reviews (Glasziou 2010); and two unpublished-as-far-as-seen leave-one-out studies of 27 and 23 reviews (Shenhav et al., arXiv 1502.00088; Jaljuli et al., arXiv 1907.06856). No study found answers the question across a large corpus or compares the observed frequency with a chance benchmark. The search cannot prove that none exists.

## 3. Data, and prior access stated in full

- Pairwise70: 595 Cochrane review data files (591 distinct review numbers), used with Cochrane's permission as recorded by the project owner. No study-level data will be published.
- Loader: `load_rda_file` in `papers/21-loader-fault/code/loader_fixed.py` (groups rows by comparison and analysis number; judges data type from values). Its analysis list is checked against `true_analyses_fault_flags.csv` (21,288 analyses, SHA-256 `81b9d9d2c3076fbb4d09120d0e2f2e7303458bb4638e26aa6792656e72984a14`).
- Prior access: pooled results and their significance have been computed from this corpus in earlier work in the same project (loader fault, risk ratio versus risk difference, Hartung-Knapp floor, prediction intervals, subgroup tests). An earlier project of the same owner (FragilityAtlas) ran leave-one-out on 403 reviews, with a loader now known to be faulty, as one dimension of a multiverse analysis; it reported an agreement score and variance explained, not the quantities defined here. No leave-one-out result has been computed for this study.
- Design pilot: before this protocol, the two candidate benchmarks were tested on purely synthetic data in which the random-effects model is true (`code/00_pilot_calibration.py`, `results/pilot_calibration.json`). Under the primary model, observed dependence was 35.2%, the conditional benchmark (section 7) 34.6% and the plug-in benchmark 29.0%. The conditional benchmark was therefore made primary.

## 4. Eligible analyses

Unit: one analysis (comparison number and analysis number within a review).

1. Latest version of each review only.
2. Study estimates are computed on the measure that reproduces Cochrane's stored study-level estimate for most rows (relative tolerance 1e-4): binary odds ratio, risk ratio, Peto odds ratio or risk difference; continuous mean difference or standardised mean difference (Hedges); if none matches, odds ratio (binary) or mean difference (continuous). Generic inverse-variance data: the stored estimate and standard error on their own scale. Ratios are analysed as logarithms.
3. Rows without a finite estimate and positive variance are dropped. For ratio measures, studies with no events in either arm, or events in everyone in both arms, are dropped. For continuous data both standard deviations must be positive. 0.5 is added to the cells of a two-by-two table only if one of its cells is zero.
4. At least three studies remain.
5. No study label occurs twice in the analysis (so that "removing a study" is unambiguous).

Subgrouped analyses are pooled across subgroups. The data do not say whether the review itself reported that total (see section 10, sensitivity h).

## 5. Statistical model

Primary ("handbook" rule, following the Cochrane Handbook, chapter 10, section 10.10.4.4): random-effects inverse-variance pooling, between-study variance by REML; Hartung-Knapp-Sidik-Jonkman (HKSJ) interval with a t distribution on k-1 degrees of freedom when the estimated variance is above zero and there are more than two studies, otherwise a Wald (normal) interval. The rule is applied afresh to every leave-one-out analysis. Significant means a two-sided p below 0.05.

## 6. Primary outcome and estimand

For a significant analysis, it **depends on a single study** if removing at least one of its studies, one at a time, gives a result that is no longer significant in the same direction.

- O = proportion of significant analyses that depend on a single study.
- E = mean over the same analyses of each analysis's chance probability of dependence (section 7).
- **Primary estimand: O - E, in percentage points.** O, E and O/E are reported with it.

95% percentile confidence intervals from a bootstrap resampling reviews (2,000 resamples, seed 20261213).

## 7. Chance benchmark

Primary (conditional). For each analysis, keep the number of studies, their variances, the estimated between-study variance, the pooled estimate and the weighted residual sum of squares. Draw residuals from N(0, v_i + tau2), centre them so that the weighted mean equals the observed pooled estimate, and rescale them to the observed weighted residual sum of squares. Keep draws whose full-data result is significant in the same direction as observed. The chance probability is the fraction of kept draws that depend on a single study. Draw until 1,000 are kept or 20,000 have been drawn. An analysis with fewer than 100 kept draws is left out of O and E and counted.

This asks: given studies of these sizes, this pooled result and this much scatter, how often would the scatter fall so that one study carries the significance?

Secondary (plug-in). Draw y from N(pooled estimate, v_i + tau2), condition on significance in the same way. The pilot shows this benchmark is too low, because it treats an estimate selected for significance as the truth. It is reported for comparison only.

Seed: 20261214; analysis i (in sorted identifier order) uses seed 20261214 + i.

## 8. Decision rules (fixed now)

Applied to the 95% interval of O - E under the primary model and benchmark:
- **More than chance**: lower bound above +3 points.
- **About as chance**: the whole interval within -3 to +3 points.
- **Less than chance**: upper bound below -3 points.
- **Inconclusive**: otherwise.

## 9. Controls

- Negative control: five synthetic copies of the eligible corpus, each study result drawn from N(pooled estimate, v_i + tau2) of its analysis, run through the whole pipeline (conditional benchmark). O - E should be near zero. If the mean over the five copies lies outside -3 to +3 points, no comparison with chance will be claimed.
- Positive control: one such copy in which one randomly chosen study per analysis is shifted by 3*sqrt(v_i + tau2) in the direction of the pooled estimate. O - E should be above zero; if it is not, the method is judged unable to see outlying studies.
Seeds 20261215 (negative) and 20261216 (positive).

## 10. Secondary and sensitivity analyses

Secondary: (i) the same O and E for removal of the largest-weight study only; (ii) among dependent analyses, how often the largest-weight study is one whose removal matters, and how often only one study does; (iii) removal that reverses a significant result to significant in the opposite direction; (iv) strata by number of studies (3-4, 5-9, 10-19, 20 or more), data type, largest weight share (under 25%, 25% to under 50%, 50% or more) and p value of the full analysis (under 0.001, 0.001 to under 0.01, 0.01 to under 0.05); (v) the mirror question for non-significant analyses: how often removing one study makes them significant, with the same benchmark.

Sensitivity: (a) REML with Wald interval; (b) REML with HKSJ always; (c) REML with HKSJ and variance factor floored at 1; (d) DerSimonian-Laird with Wald; (e) fixed effect; (f) alpha 0.01 and (g) alpha 0.10 under the primary rule; (h) analyses without subgroup labels; (i) one analysis per review (smallest comparison then analysis number); (j) five or more studies; (k) reviews with at most 20 eligible analyses; (l) analyses with repeated study labels included, each row treated as a study; (m) analyses in which every study's stored estimate is reproduced.

Anything else is exploratory and will be labelled so.

## 11. Validation

On a random sample of 500 eligible analyses (seed 20261217), R `metafor` (REML, Fisher-scoring threshold 1e-10) repeats the full and every leave-one-out fit under the primary rule, REML-Wald, HKSJ and DerSimonian-Laird. Criterion: every significance state agrees, or each disagreement is explained.

## 12. Reporting

Per-analysis summaries only (no study rows). The result is reported whatever its direction. Deviations go to `DEVIATIONS.md` with date and reason; this file is not edited.

## 13. What this study cannot show

Dependence on one study is not error: a large, well-run trial can rightly carry a result. Losing significance is partly a loss of information. The benchmark tests only whether the scatter of results is arranged among studies as the random-effects model would arrange it. Analyses are not weighted by clinical importance, and primary outcomes cannot be identified from the data.
