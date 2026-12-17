# Human check of 40 analyses (plan item H1) - NOT YET DONE

Purpose: a person compares a sample of analyses with the published Cochrane reviews.
The sample was fixed by the plan: 40 analyses with 3 to 15 studies and a review DOI, 20 in which the
risk ratio (RR) and risk difference (RD) disagree about significance and 20 in which they agree,
seed 20261209. The check is not blind (our estimates and both P values are in the sheet). About 4 to 5 minutes each.

Files
- `human_check_sheet.csv` (not released): one row per analysis, with our results and empty answer columns.
  It was sent to the checker on 16 December 2026. It holds no study counts.
- Study counts and the list of which analyses were drawn as discordant are private files that are never released.

Steps for each row
1. Work on a copy of the sheet. Open the review from `review_doi_or_url`, and find the version named in
   `review_file` (the `pubN` part). Note it if only another version is available.
2. Find the analysis (`analysis_group` = comparison number, `analysis_number`, `analysis_name`).
3. `check_a_counts_match_forest_plot_YN`: compare the studies on the forest plot with `k_used`, and events and
   totals with our counts if you have them.
4. `check_b_review_pooled_direction_agrees_YN`: does the review's pooled estimate point the same way as ours?
5. `review_reported_measure_and_estimate`: copy the review's measure, model and pooled estimate with interval
   (for example "RR, M-H, random, 0.82 (0.70 to 0.96)"). `MH_RR` and `MH_RD` are fixed-effect values.
6. `check_c_event_is_benefit_or_harm`: write benefit, harm or unclear.
7. Put anything odd in `notes` (subgroups we missed, duplicate studies, a wrong data type).

When finished: record who checked, the date, and the counts of N answers. Until then the paper must keep
saying that no person has checked the analyses against the reviews.

## Rule for judging agreement (written 17 December 2026, before any completed sheet was returned)

This rule was written after the sheet was sent and before answers were received. The sheet was not changed.

**(a) Studies.** `k_used` counts only informative studies: studies with no events in either arm, or events in
everyone in both arms, are excluded, as are rows with missing or impossible counts. So a forest plot may show more
studies than `k_used`.
- *Agrees (number)*: after leaving out studies of those kinds, the number of studies on the plot equals `k_used`.
- *Agrees (counts)*: in addition, the checker compared events and totals in both arms for every such study and all
  match. Possible only if the checker has our counts. If they do not, report that numbers of studies were checked and
  counts were not.
- A Y in the sheet is read as number-level agreement unless the checker states that counts were compared.

**(b) Pooled result.** Agrees if the review's pooled estimate lies on the same side of no effect as ours on the
corresponding scale (RR for an RR, odds ratio or Peto review; RD for an RD review). If the review reports a
Mantel-Haenszel fixed-effect RR or RD, also record whether it is within 0.02 (RR, relative) or 0.002 (RD, absolute)
of `MH_RR` or `MH_RD`; differences from zero-cell handling are noted. Our random-effects values are not expected to
equal a review's estimate under another model. An estimate of exactly no effect, or no pooled estimate in the
review, is "not assessed".

**(c) Event meaning** is descriptive (benefit, harm, unclear) and has no agreement rule.

**Not assessed.** A blank or unclear answer, or a review version that cannot be opened, is not assessed, not
agreement. No row is replaced.

**Reporting.** For (a) and (b): rows agreeing, disagreeing and not assessed, out of 40, overall and separately for
the 20 discordant and 20 concordant rows; every disagreement with its traced cause (source data, extraction or
reader fault, our code, version difference, checker slip). There is no pass mark. Any disagreement traced to our
data handling or code must be corrected, the whole analysis rerun and the change reported before submission.
Report who checked, the date, whether AI was used, and that the check was not blind.
