# Deviations from PROTOCOL.md (the protocol file was not edited)

All dated 12 December 2026.

## D1. REML engine corrected after the validation step (before any estimate was viewed)

The pre-specified metafor validation (section 11) was first run while the main run was also running. It found
disagreements. Neither `04_analyze.py` nor any summary of the outcome columns had been run.

- Cause 1 (validation script): metafor can return a between-study variance such as 1e-11 at the boundary; the R
  script treated this as above zero and switched to the Hartung-Knapp interval. The script now treats a value below
  1e-7 times the smallest study variance as zero.
- Cause 2 (engine): in a few fits Fisher scoring did not converge or stopped at a local maximum of the restricted
  likelihood. The engine now falls back to a grid and golden-section search when scoring does not converge, sets the
  variance to zero when the restricted likelihood at zero is at least as high, and applies the same 1e-7 rule.

The pilot, main run, control runs and validation were then all rerun. The engine as it was at registration has the
SHA-256 recorded in `PROTOCOL.sha256`; the corrected engine is `code/engine.py`.

## D2. A statement in section 2 of the protocol was wrong

The protocol calls both small leave-one-out studies unpublished as far as seen. Crossref shows that one of them was
published: Jaljuli I, Benjamini Y, Shenhav L, Panagiotou OA, Heller R. Statistics in Biopharmaceutical Research
2022;15(2):372-385, doi 10.1080/19466315.2022.2050291. The gap the study addresses is unchanged.

## D3. Permission wording

Section 3 of the protocol says the data were used with Cochrane's permission "as recorded by the project owner".
The AI author has not seen evidence of the permission. The paper states nothing about it and marks it
[OWNER TO CONFIRM].

## D4. Analyses added after the results were known (all labelled exploratory)

- Positive-control and negative-control values for the mirror question and the largest-study removal.
- Room for chance: analyses with benchmark probability at most 5% or at least 95%, and the rest.
- Difference relative to the mean of the negative controls.
- Calibration by tenths of benchmark probability (now Figure S2).
- Descriptive quantities (only one study critical; medians by dependence).

No pre-specified estimate, rule or decision was changed. The pre-specified criterion for the positive control
("O - E should be above zero") is met by the point estimate (0.18 points) but its interval includes zero and it is
below every negative control; the paper treats the control as failed.

## Note to D1

The corrected engine changes the pilot values quoted in section 3 of the protocol: observed 36.7% (was 35.2%),
conditional benchmark 35.6% (34.6%), plug-in benchmark 29.9% (29.0%). The choice of primary benchmark is unchanged.

## D5. Changes after the independent AI review of 12 December 2026 (made 16 December 2026; all post hoc)

The review file is internal and is not shipped. No pre-specified estimate, rule or decision was recomputed or changed.

- **Emphasis.** The pre-specified primary comparison (observed minus expected) and its rule are reported once. They are
  no longer used as a finding in the title, abstract, discussion or conclusions, because the benchmark could not
  discriminate. The paper's main result is now the observed proportion, which the protocol lists as reported
  alongside the primary estimand (section 6) but not as the primary estimand itself.
- **Title** changed; "with a chance benchmark" removed.
- **Added analyses** (`code/10_posthoc.py`, `code/11_planted_shifts.py`): analyses whose outcome the benchmark fixed;
  planted shifts of 3, 6 and 10 standard deviations in a random or the largest-weight study; classification with the
  full analysis's interval method held fixed; one analysis per review chosen before looking at significance.
- **Presentation.** Expected values and differences by stratum and sensitivity analysis moved to the supplement;
  Figure 1 now shows observed values only; the former Figures 2 and 3 are Figures S1 and S2.
- **Input data.** A manifest of the input files was added (`code/09_manifest.py`). The loader and the analysis table
  used by `01_prepare.py` were copied unchanged into this folder.

## D6. Interpretation of sensitivity analysis (i), "one analysis per review"

The protocol reads "smallest comparison then analysis number". The code (`04_analyze.py`), from its first run, took
each review's lowest-numbered analysis among the SIGNIFICANT ones (334 reviews). The wording also allows choosing the
analysis before looking at significance (first eligible analysis, then kept if significant: 167 reviews). The two give
different proportions. Both are now reported; the first keeps its place as the pre-specified row, and the second is
labelled post hoc.

## D7. Version control

The paper's folder was not under git. There is no version-control evidence of the protocol's timing, and none can be
created retrospectively. The engine as registered survives only as a hash, so the change in D1 cannot be inspected.

## D8. Data source and permission (not a change to the analysis; revised 16 December 2026)

The authors state (16 December 2026) that Cochrane allowed the data to be used, and that the files were downloaded with
an automated (Selenium) web browser using the access that one of them has as a Cochrane review author. The public
documentation of the Pairwise70 package describes the source differently (an "official API and data export
functionality"). No written permission is recorded in this folder [OWNER TO CONFIRM]. This supersedes the last two
sentences of D3.

## D9. Changes after the second independent AI review (16 December 2026; all post hoc)

- **Exact copies** (`code/12_duplicates_weighting.py`): 1,258 of the eligible analyses, 517 of the significant ones, repeat
  another analysis of the same review. Protocol eligibility did not remove them. The protocol's result stays as
  computed; the one-copy result is reported beside it.
- **Weighting:** the proportion averaged over reviews was added. The protocol's proportion is over analyses.
- **Emphasis:** the abstract now carries the descriptive result and one sentence on the failed comparison; the
  secondary comparisons with the simulation moved to the supplement (S8).
- **Reference 7:** the agreement figure quoted is now derived from the source's Table 2 (96 of 132), not the 81% of its
  abstract.
- **Data source:** the paper cites what public commit c9115b3 says and gives the authors' account separately (D8).
- The paper's review history was removed from Methods; it is recorded here (D5 and D9).
- Final text edits after the round-2 review (no analysis was rerun): wording only. One reference was added (Patsopoulos 2008).

## D10. Permission, data source and release wording (17 December 2026; no analysis was rerun)

- The project owner states (17 December 2026) that the data were used with Cochrane's permission and that the owner works for Cochrane. The paper now says so; the form, date, reference and scope of the permission are [OWNER TO CONFIRM]. This supersedes D3 and the last two sentences of D8.
- The paper states that an author maintains the data package and that the public package documentation does not describe the download correctly.
- The availability statements were rewritten to match what the public copy holds. The status line at the head of the article was removed; the same facts remain in the AI statement and Limitations.
- The rule for judging the human check was written (`code/HUMAN_CHECK.md`), before any completed sheet existed.

## D11. Prior work, wording and release list (17 December 2026; no analysis was rerun)

- Two references were added after a further AI review: Dechartres et al. 2014 (read as PubMed abstract) and Havranek et al. 2026, a preprint (read as arXiv abstract and parts of the full text). The sentence on what the search did not find was narrowed to match.
- The abstract now says "at least one study" and that the stratum figures are over all significant analyses, copies included.
- `results/results.json` (aggregate values; no review or study identifiers) and `PROTOCOL.sha256` are now part of the public copy, so Tables 1 and 2 can be rebuilt and the number check run from it. This supersedes the statement in D10 that they are held back.
- The Word file now places Figure 1 after Table 1.

## D12. Statements about released files and declarations (17 December 2026; no analysis was rerun)

- Methods said that the stored list of analyses accompanies the code. It is not released; the sentence now says so.
- An instruction left in Competing interests was replaced by an [OWNER TO CONFIRM] item, and the supplement no longer points to a README that is not in the released copy.

## 23 December 2026: no new deviations from PROTOCOL.md

The edits made after REVIEW_fresh_22dec.md (reference 16 wording, abstract and results wording on the controls, a count of leave-one-out refits in Methods, class labels in Limitations) change no analysis, estimand, rule or seed. The refit count is a descriptive total computed from existing per-analysis results. Not a protocol deviation; recorded here for completeness. PROTOCOL.md and PROTOCOL.sha256 were not edited.
