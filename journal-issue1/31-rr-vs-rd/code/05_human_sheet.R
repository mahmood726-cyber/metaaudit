# Step 2e: prepare the hand-verification sheet (plan H1): 40 analyses, seed 20261209, k 3-15,
# 20 drawn among significance-discordant (RR vs RD) and 20 among concordant. [HUMAN CHECK PENDING]
# The sheet (one row per analysis) goes to results/. Study counts and the list of which analyses are
# discordant go to not_for_release/, which must never be shipped. Instructions: HUMAN_CHECK.md.
# Refuses to overwrite a sheet, so that a filled-in copy is never lost.
HERE <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
RES <- normalizePath(file.path(HERE, "..", "results")); DATA <- Sys.getenv("PAIRWISE70_DIR")
if (!nzchar(DATA)) stop("set PAIRWISE70_DIR to the folder holding the Pairwise70 .rda files")
S <- read.csv(file.path(RES, "primary_set.csv"), stringsAsFactors = FALSE)
S$disc <- (S$reml_RR_p < 0.05) != (S$reml_RD_p < 0.05); E <- S[S$k_p1 >= 3 & S$k_p1 <= 15 & !is.na(S$review_doi), ]
if (file.exists(file.path(RES, "human_check_sheet.csv"))) stop("results/human_check_sheet.csv exists; move it first")
PRIVATE <- file.path(dirname(RES), "not_for_release"); dir.create(PRIVATE, showWarnings = FALSE)
set.seed(20261209)
pick <- rbind(E[E$disc, ][sample.int(sum(E$disc), 20), ], E[!E$disc, ][sample.int(sum(!E$disc), 20), ])
pick <- pick[sample.int(nrow(pick)), ]; pick$sheet_id <- sprintf("H%02d", seq_len(nrow(pick)))
head <- data.frame(sheet_id = pick$sheet_id, review_file = pick$review, review_doi_or_url = pick$review_doi, analysis_group = pick$group, analysis_number = pick$number, analysis_name = pick$name, k_used = pick$k_p1,
  our_RR = round(exp(pick$reml_RR_est), 3), our_RR_95CI = sprintf("%.3f to %.3f", exp(pick$reml_RR_lo), exp(pick$reml_RR_hi)), our_RR_p = signif(pick$reml_RR_p, 3), our_RD = round(pick$reml_RD_est, 4), our_RD_95CI = sprintf("%.4f to %.4f", pick$reml_RD_lo, pick$reml_RD_hi), our_RD_p = signif(pick$reml_RD_p, 3), MH_RR = round(exp(pick$mh_RR_est), 3), MH_RD = round(pick$mh_RD_est, 4),
  check_a_counts_match_forest_plot_YN = "", check_b_review_pooled_direction_agrees_YN = "", review_reported_measure_and_estimate = "", check_c_event_is_benefit_or_harm = "", notes = "")
# which analyses were drawn as discordant (it can also be seen from the two P values; the check is not blind)
write.csv(head, file.path(RES, "human_check_sheet.csv"), row.names = FALSE)
write.csv(data.frame(sheet_id = pick$sheet_id, discordant_RR_vs_RD = pick$disc), file.path(PRIVATE, "human_check_key.csv"), row.names = FALSE)
st <- list()
for (i in seq_len(nrow(pick))) {
  s <- pick[i, ]; e <- new.env(); load(file.path(DATA, paste0(s$review, ".rda")), envir = e); d <- get(ls(e)[1], e)
  x <- d[d$Analysis.group == s$group & d$Analysis.number == s$number, c("Study", "Study.year", "Experimental.cases", "Experimental.N", "Control.cases", "Control.N")]
  a <- as.numeric(x$Experimental.cases); n1 <- as.numeric(x$Experimental.N); b <- as.numeric(x$Control.cases); n2 <- as.numeric(x$Control.N)
  u <- is.finite(a) & is.finite(n1) & is.finite(b) & is.finite(n2) & n1 > 0 & n2 > 0 & a >= 0 & b >= 0 & a <= n1 & b <= n2
  u <- u & !((a == 0 & b == 0) | (a == n1 & b == n2)); stopifnot(sum(u) == s$k_p1)
  x$used_in_our_analysis <- ifelse(u, "yes", "no")
  st[[i]] <- cbind(sheet_id = s$sheet_id, x)
}
write.csv(do.call(rbind, st), file.path(PRIVATE, "human_check_studies.csv"), row.names = FALSE)
cat("sheet rows:", nrow(head), " discordant:", sum(pick$disc), "\n")
