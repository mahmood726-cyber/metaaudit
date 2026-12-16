# Human check of 40 analyses (plan item H1) - NOT YET DONE

Purpose: a person compares a sample of analyses with the published Cochrane reviews.
The sample was fixed by the plan: 40 analyses with 3 to 15 studies and a review DOI, 20 in which the
risk ratio (RR) and risk difference (RD) disagree about significance and 20 in which they agree,
seed 20261209. The check is not blind (both P values are in the sheet). About 4 to 5 minutes each.

Files
- `results/human_check_sheet.csv`: one row per analysis, with our results and empty answer columns.
- `not_for_release/human_check_studies.csv`: study counts for the 40 analyses. Cochrane study-level
  data: never publish, share or commit it.
- `not_for_release/human_check_key.csv`: which rows were drawn as discordant.

To regenerate (only if the sheet is absent): set PAIRWISE70_DIR, then `Rscript code/05_human_sheet.R`.

Steps for each row
1. Work on a copy of the sheet. Open the review from `review_doi_or_url`, and find the version named in
   `review_file` (the `pubN` part). Note it if only another version is available.
2. Find the analysis (`analysis_group` = comparison number, `analysis_number`, `analysis_name`).
3. `check_a_counts_match_forest_plot_YN`: compare events and totals of every study marked
   `used_in_our_analysis = yes` with the forest plot. Also note studies on the plot that we lack.
4. `check_b_review_pooled_direction_agrees_YN`: does the review's pooled estimate point the same way as ours?
5. `review_reported_measure_and_estimate`: copy the review's measure, model and pooled estimate with interval
   (for example "RR, M-H, random, 0.82 (0.70 to 0.96)"). `MH_RR` and `MH_RD` are fixed-effect values.
6. `check_c_event_is_benefit_or_harm`: write benefit, harm or unclear.
7. Put anything odd in `notes` (subgroups we missed, duplicate studies, a wrong data type).

When finished: record who checked, the date, and the counts of N answers. Any mismatch in check a
must be traced before submission. Until then the paper must keep saying that no person has checked the
analyses against the reviews.
