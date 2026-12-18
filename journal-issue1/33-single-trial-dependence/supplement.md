# Supplement: How often is statistical significance lost when one study is removed?

## S1. Protocol and registration

`PROTOCOL.md` (version 1.0) was recorded with its SHA-256 value, `3cc608a12ed93361173467480b1962de3d8f0f175f9e4adb1a47ed3d25e114b5`, and UTC time (2026-12-12T18:11:58Z). The record is local; it was not lodged in a public registry and its time cannot be verified independently. The folder was not under version control, and the engine as first registered is kept only as a hash. The protocol is shipped unedited; it states that the data were used with Cochrane's permission as recorded by the project owner [OWNER TO CONFIRM: form, date, reference and scope of the permission, including automated download, processing by artificial intelligence tools and publication of derived summaries] (deviations D3, D8 and D10).

## S2. Flow of analyses

| Step | Analyses |
|---|---|
| Analyses in the data files | 21,288 |
| Older version of a review | 188 |
| Fewer than 3 usable studies | 12,036 |
| Repeated study label | 2,647 |
| Eligible | 6,417 |
| Significant under the primary model | 2,187 |
| Non-significant under the primary model | 4,230 |

Significant analyses left out for having fewer than 100 matching benchmark draws: 0. Every significant analysis in the primary set had 1,000 matching draws. Fits that did not converge in the final run: 0. In the primary set, tau-squared was zero in 775 analyses, and the HKSJ interval was used in 1,412.

## S3. Benchmark, step by step

For an analysis with study estimates y, variances v, restricted-maximum-likelihood variance tau2, weights w = 1/(v + tau2), pooled estimate m and Q = sum of w(y − m)^2:

1. Draw e_i from a normal distribution with mean 0 and variance v_i + tau2.
2. Subtract the weighted mean of e from each e_i.
3. Multiply by the square root of Q divided by the sum of w e^2.
4. Set y* = m + e. The pooled estimate and Q of y* at the original weights equal those observed.
5. Refit y* in full, including tau-squared. Keep it only if it is significant in the observed direction.
6. Refit every leave-one-out set of y* and record whether any removal loses significance.

Step 5 re-estimates tau-squared, so the full-analysis p value of y* is close to, but not identical with, the observed one.

## S4. Planted discrepant studies (post hoc)

Synthetic data were drawn from each analysis's fitted model, as for the positive control, and one study per analysis was shifted in the direction of the pooled estimate by 3, 6 or 10 times the square root of its variance plus tau-squared. The set of significant analyses changes with the shift, because a discrepant study enlarges tau-squared. The negative controls, with no shift, averaged 1.5 points.

**Table S1.** Observed minus expected dependence, in percentage points, after planting a discrepancy.

| Study shifted | Shift, SDs | Significant analyses | Observed % | Expected % | Difference (95% CI) |
|---|---|---|---|---|---|
| random (positive control) | 3 | 2,174 | 35.9 | 35.7 | 0.2 (−0.6 to 1.0) |
| random | 6 | 1,250 | 30.4 | 32.5 | −2.1 (−3.0 to −1.3) |
| random | 10 | 786 | 27.0 | 34.8 | −7.9 (−9.8 to −6.0) |
| largest | 3 | 2,624 | 38.0 | 32.9 | 5.2 (4.3 to 6.1) |
| largest | 6 | 1,742 | 35.5 | 34.2 | 1.4 (0.3 to 2.5) |
| largest | 10 | 1,174 | 33.5 | 36.0 | −2.5 (−3.9 to −0.9) |

The difference does not rise steadily with the amount of discrepancy and takes either sign. It therefore cannot be read as a measure of how many discrepant studies real analyses contain.

## S5. The pre-specified comparison in full

These values are reported because they were pre-specified. A difference near zero is not interpretable (see Table S1 and the main text). Twelve of 13 sensitivity analyses met the protocol's "about as chance" definition; DerSimonian-Laird with a Wald interval was classed as inconclusive.

**Table S2.** Observed and expected dependence by feature of the full analysis, primary model. Difference is in percentage points.

| Group or analysis | Analyses | Observed % | Expected % | Difference (95% CI) |
|---|---|---|---|---|
| All | 2,187 | 35.8 | 35.9 | −0.1 (−1.2 to 0.9) |
| 3 or 4 studies | 484 | 59.7 | 61.7 | −2.0 (−4.4 to 0.3) |
| 5 to 9 studies | 703 | 44.0 | 42.9 | 1.0 (−1.3 to 3.3) |
| 10 to 19 studies | 622 | 24.4 | 24.7 | −0.2 (−2.0 to 1.4) |
| 20 or more studies | 378 | 8.5 | 8.2 | 0.3 (−2.9 to 3.4) |
| p under 0.001 | 906 | 11.3 | 11.5 | −0.2 (−1.6 to 1.1) |
| p 0.001 to under 0.01 | 529 | 22.1 | 24.1 | −2.0 (−4.4 to 0.7) |
| p 0.01 to under 0.05 | 752 | 74.9 | 73.6 | 1.3 (−1.4 to 3.6) |
| Largest weight under 25% | 1,166 | 19.7 | 20.4 | −0.6 (−2.1 to 0.7) |
| Largest weight 25% to under 50% | 598 | 46.3 | 45.3 | 1.0 (−1.3 to 3.5) |
| Largest weight 50% or more | 423 | 65.0 | 65.3 | −0.3 (−3.7 to 3.2) |
| Binary data | 1,133 | 40.9 | 40.9 | −0.0 (−1.7 to 1.5) |
| Continuous data | 868 | 28.7 | 28.9 | −0.2 (−1.8 to 1.4) |
| Generic inverse variance | 186 | 37.6 | 38.1 | −0.4 (−3.6 to 2.5) |

**Table S3.** Sensitivity analyses and controls.

| Group or analysis | Analyses | Observed % | Expected % | Difference (95% CI) |
|---|---|---|---|---|
| Wald interval | 2,719 | 35.9 | 36.8 | −0.9 (−2.2 to 0.3) |
| HKSJ always | 2,117 | 37.8 | 38.6 | −0.8 (−2.0 to 0.4) |
| HKSJ with variance floor | 1,793 | 36.4 | 36.7 | −0.3 (−1.8 to 1.1) |
| DerSimonian-Laird, Wald | 2,755 | 36.0 | 38.4 | −2.4 (−4.0 to −0.9) |
| Fixed effect | 3,480 | 35.2 | 34.4 | 0.8 (−0.3 to 2.0) |
| Significance level 0.01 | 1,435 | 39.2 | 39.1 | 0.1 (−1.6 to 1.5) |
| Significance level 0.10 | 2,712 | 33.9 | 33.3 | 0.6 (−0.9 to 2.0) |
| Analyses without subgroups | 970 | 41.2 | 41.0 | 0.2 (−1.1 to 1.5) |
| One significant analysis per review | 334 | 51.2 | 50.9 | 0.3 (−1.9 to 2.5) |
| Five or more studies | 1,703 | 28.9 | 28.5 | 0.4 (−0.8 to 1.6) |
| Reviews with up to 20 eligible analyses | 817 | 42.5 | 43.2 | −0.7 (−2.4 to 1.0) |
| Repeated study labels included | 3,247 | 32.8 | 33.2 | −0.4 (−1.3 to 0.4) |
| All stored estimates reproduced | 2,173 | 35.6 | 35.8 | −0.2 (−1.3 to 0.8) |
| Plug-in benchmark (biased; comparison only) | 2,187 | 35.8 | 27.9 | 7.8 (5.7 to 10.0) |
| Negative control 1 | 2,571 | 34.9 | 33.8 | 1.1 (0.3 to 1.9) |
| Negative control 2 | 2,578 | 35.8 | 34.3 | 1.5 (0.8 to 2.3) |
| Negative control 3 | 2,586 | 35.7 | 34.1 | 1.6 (0.8 to 2.3) |
| Negative control 4 | 2,546 | 35.0 | 33.7 | 1.4 (0.6 to 2.2) |
| Negative control 5 | 2,544 | 34.8 | 33.1 | 1.7 (1.1 to 2.4) |
| Positive control | 2,174 | 35.9 | 35.7 | 0.2 (−0.6 to 1.0) |

**Figure S1.** Observed minus expected dependence for the primary analysis, sensitivity analyses and controls. The shaded band is the protocol margin of 3 points either side of zero. Nearness to zero is not interpretable, because the comparison did not respond consistently to planted discrepancies. Alternative text: data-based differences lie near zero, the DerSimonian-Laird interval extends below the band, the plug-in benchmark is near 8 points, negative controls near 1.5 and the positive control near zero; these positions do not show whether discrepant studies are present.

**Figure S2.** Exploratory. Observed against expected dependence in tenths of analyses ordered by benchmark probability. The five lowest tenths coincide at zero. Agreement here mostly reflects outcomes that the benchmark fixes. Alternative text: the points lie close to the line of equality from 0% to 100%.

## S6. Interval method inside leave-one-out (post hoc)

The primary rule uses the Hartung-Knapp interval when tau-squared is above zero and there are more than two studies. It was applied afresh after each removal. Of 782 dependent analyses, 80 (10.2%) lost significance only through removals that also changed the method. Holding the full analysis's method fixed, 759 of 2,187 were dependent: 47 changed from dependent to not and 24 from not to dependent. There were 24 significant three-study analyses with tau-squared above zero; 0 were dependent under the primary rule and 24 with the method held fixed.

## S7. Features of dependent analyses (exploratory descriptive values)

**Table S4.** Features by dependence.

| Quantity | Dependent | Not dependent |
|---|---|---|
| Median number of studies | 5 | 11 |
| Median weight of the largest study, % | 36.7 | 16.1 |

Two or more different studies were each able to remove significance in 526 analyses.

## S8. Pre-specified secondary comparisons with the simulation

Of 4,230 non-significant analyses, 1,015 (24.0%) became significant, in either direction, when some study was removed, against 28.5% expected (difference −4.5, −5.9 to −3.2). Removing only the largest-weight study removed significance in 23.7% of significant analyses, against 26.0% expected (difference −2.3, −4.1 to −0.7). Neither is interpreted as evidence about outlying studies: the simulation did not respond consistently to planted discrepancies, and other departures from the model, for example heterogeneity that differs between small and large studies, could produce such differences. This was not tested.

**Table S5.** Secondary comparisons in the observed and control data, in percentage points.

| Data | Mirror question: observed − expected | Largest study only: observed − expected |
|---|---|---|
| Observed | −4.5 | −2.3 |
| Negative controls, mean (range) | −0.2 (−0.8 to 0.5) | 1.2 (0.7 to 1.6) |
| Positive control | −12.1 (−13.2 to −11.0) | −0.2 |

The significant analyses in the negative controls numbered 2,544 to 2,586, more than in the observed data (2,187), because synthetic results drawn from fitted models keep the fitted effects but not the observed arrangement of the data.

In the positive control, restricted to the 466 analyses whose benchmark probability was between 5% and 95%, the difference was 0.8 points (−2.9 to 4.8). Under the fixed-effect model the positive control gave 0.9 points.

## S9. Design pilot on synthetic data

6,000 synthetic analyses with a true random-effects model; values for significant analyses under the primary model, rerun with the corrected engine: observed 36.7%, conditional benchmark 35.6%, plug-in benchmark 29.9%. All eight model variants are in `results/pilot_calibration.json`.

## S10. Validation

500 analyses, 4,832 full and leave-one-out fits, R 4.6.0 and metafor 5.0.1 (restricted maximum likelihood, Fisher-scoring threshold 1e-10). Disagreements in significance classification: 0 for the primary rule, 0 for Wald, 0 for HKSJ, 0 for DerSimonian-Laird. A first run found disagreements that led to the correction described under D1 in `DEVIATIONS.md`.

## S11. Reporting checklist

No checklist fits this design exactly. The items below are adapted from meta-epidemiological reporting guidance (Murad and Wang 2017) and summarised by an AI system; a person should check them against the published guideline.

| Item | Status |
|---|---|
| Identified as meta-research | Title and article type |
| Structured abstract | Yes |
| Rationale and objective | Introduction |
| Protocol and registration | Yes; local hash only, no version-control record |
| Eligibility of analyses | Methods |
| Source of reviews and how they were selected | Partly: collection, version and file checksums identified; how reviews entered the collection is not fully documented |
| Search for prior work | Targeted, not systematic |
| Data extraction | By program; no human check |
| Unit of analysis and dependence | Outcome-level analyses; bootstrap by review |
| Statistical methods | Methods and S3 |
| Sensitivity and added analyses labelled | Yes |
| Flow of analyses | S2 |
| Results with precision | Table 1, Table 2, Tables S1 to S6 |
| Limitations | Discussion |
| Funding, competing interests, ethics | Declarations [OWNER TO CONFIRM] |
| Data and code availability | Declarations; repository [OWNER TO CONFIRM] |

## S12. Human check that remains to be done

A sheet lists 30 significant analyses with 10 or fewer studies, 15 classed as dependent and 15 as not, in random order and without their classification. The sheet and the per-analysis files are not released. A person should open each review's forest plot, leave each study out in turn with the stated model, record the answers, and only then see the study's classification. Published analyses that use Mantel-Haenszel or Peto methods or a fixed-effect model may differ from the model used here. The rule for judging agreement (`code/HUMAN_CHECK.md`) was written on 17 December 2026, before any completed sheet existed.

## S13. Exact copies and review weighting (post hoc)

A copy is an analysis with the same set of study estimates and variances as an earlier analysis in the same review (ordered by comparison and outcome number). Of 6,417 eligible analyses, 1,899 had at least one twin; keeping the first of each set removed 1,258.

**Table S6.** Main quantities over all analyses and with one copy of each. Differences are observed minus expected, in percentage points.

| Quantity | All analyses | One copy of each |
|---|---|---|
| Eligible analyses | 6,417 | 5,159 |
| Significant analyses | 2,187 | 1,670 |
| Dependent, % | 35.8 | 36.9 |
| Averaged over reviews, % | 50.9 | 51.1 |
| Primary difference | −0.1 (−1.2 to 0.9) | −0.2 (−1.2 to 0.7) |
| Non-significant gaining significance, difference | −4.5 (−5.9 to −3.2) | −4.0 (−5.2 to −2.8) |
| Largest study only, difference | −2.3 (−4.1 to −0.7) | −3.0 (−4.6 to −1.3) |

## S14. Deviations

See `DEVIATIONS.md` (D1 to D12).

## S15. Input data and how to re-run

The input is 595 files from the Pairwise70 package (version 2.0.0, public commit c9115b3). The package's public documentation does not describe the download correctly (see Methods). `results/data_manifest.csv` gives each file's name, review DOI, size and SHA-256 value. The files are Cochrane content and are not distributed with this article.

With the data folder in the environment variable `PAIRWISE70_DIR` and a scratch folder `<s>` outside the paper folder, from the paper folder: `python code/00_pilot_calibration.py`; `python code/01_prepare.py <s>`; `python code/02_run.py <s> main`, then the same with `repeated`, `neg1` to `neg5` and `pos`; `python code/03_validate.py <s> <path to Rscript>`; `python code/04_analyze.py`; `python code/05_figures.py`; `python code/06_human_sample.py <s>`; `python code/07_resolve_refs.py`; `python code/09_manifest.py <s>`; `python code/10_posthoc.py <s>`; `python code/11_planted_shifts.py <s>`; `python code/12_duplicates_weighting.py <s>`; `python code/08_build_docx.py`; `python code/13_build_jats.py`; `python code/verify_numbers.py`. The data loader (`code/loader_fixed.py`) is released. The analysis table it is checked against and the per-analysis files are not (see Data availability), so the public copy lacks files that these commands read. Software versions are listed in `code/requirements.txt`; the commands above are in the order in which the scripts are run.
