# Human check of 30 analyses: rule for judging agreement

Written 17 December 2026, before any completed sheet existed. The check has not been done.

## What the checker does
The sheet lists 30 significant analyses (10 or fewer studies). It does not show our classification. For each row the
checker opens the named review version, finds the comparison and outcome number, and fits the analysis with the
stated model: inverse-variance random effects, REML between-study variance, Hartung-Knapp interval when tau-squared is
above zero and there are more than two studies, Wald interval otherwise; then leaves each study out in turn, applying
the same interval rule again. The checker records all answers before anyone shows them our results.

## What counts as agreement, item by item
1. `studies_match_forest_plot`: yes only if the number of studies with usable data on the forest plot equals
   `studies` (for ratio measures, studies with no events, or only events, in both arms are not counted). This checks
   the number of studies, not every count. The paper must not say that study counts were verified unless the checker
   compared them and says so.
2. `full_result_significant_yes_no`: agreement if it equals our classification (two-sided p below 0.05, stated model).
3. `any_single_removal_loses_significance_yes_no`: agreement if it equals our classification (at least one removal
   gives a result no longer significant in the same direction).

A blank or "unclear" answer is counted as not assessed, not as agreement. If a different model was used (for example
Mantel-Haenszel, Peto or fixed effect), items 2 and 3 of that row are not assessed and the reason is noted. If the
named version is not available, the row is not assessed. No row is replaced.

## Reporting
Report, for each item: rows agreeing, rows disagreeing and rows not assessed, out of 30, with items 2 and 3 also split
by our classification; list every disagreement with its traced cause (source data, model or software settings, our
code, checker slip). There is no pass mark. If any disagreement is traced to our data handling or code, correct it,
rerun the whole analysis and report the change before submission. The check covers 30 analyses chosen with
restrictions, so the agreement count is not an estimate of accuracy over all analyses. Report who checked, the date,
and whether AI was used.
