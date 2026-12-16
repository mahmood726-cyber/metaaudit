# Step 2a: fit RR, RD, OR for every binary analysis (plan E0, D1-D6). Restartable: one rds per review file.
# Usage: Rscript 01_fit_all.R <worker_index 0..W-1> <n_workers>
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "common.R"))
args <- commandArgs(TRUE); wi <- as.integer(args[1]); nw <- as.integer(args[2])
HERE <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
OUT <- normalizePath(file.path(HERE, "..", "results", "fits"), mustWork = FALSE); dir.create(OUT, recursive = TRUE, showWarnings = FALSE)
flags <- read.csv(normalizePath(file.path(HERE, "..", "inputs", "true_analyses_fault_flags.csv")), stringsAsFactors = FALSE)
bin <- flags[flags$fixed_type == "binary", ]
cat(sprintf("binary analyses in flags: %d across %d files\n", nrow(bin), length(unique(bin$review))))
files <- sort(unique(bin$review)); files <- files[(seq_along(files) - 1) %% nw == wi]
log <- file(file.path(OUT, sprintf("_log_worker%d.txt", wi)), open = "at")
for (f in files) {
  of <- file.path(OUT, paste0(f, ".rds")); if (file.exists(of)) next
  e <- new.env(); load(file.path(DATA, paste0(f, ".rda")), envir = e); d <- get(ls(e)[1], e)
  want <- bin[bin$review == f, ]
  rows <- list()
  for (i in seq_len(nrow(want))) {
    g <- want$group[i]; n <- want$number[i]
    x <- d[d$Analysis.group == g & d$Analysis.number == n, ]
    a1 <- as.numeric(x$Experimental.cases); n1 <- as.numeric(x$Experimental.N)
    a2 <- as.numeric(x$Control.cases);      n2 <- as.numeric(x$Control.N)
    use <- is.finite(a1) & is.finite(n1) & is.finite(a2) & is.finite(n2) & n1 > 0 & n2 > 0 & a1 >= 0 & a2 >= 0 & a1 <= n1 & a2 <= n2
    lab <- as.character(x$Study); sub <- x$Subgroup.number
    nsub <- if (is.null(sub)) 0L else length(unique(sub[!is.na(sub)]))
    dup <- any(duplicated(lab[use]))
    rec <- data.frame(review = f, group = g, number = n, name = as.character(x$Analysis.name[1]), rows = nrow(x), usable_rows = sum(use),
                      n_subgroups = nsub, dup_study = dup, review_doi = as.character(x$review_doi[1]), stringsAsFactors = FALSE)
    a1u <- a1[use]; n1u <- n1[use]; a2u <- a2[use]; n2u <- n2[use]
    # stored-measure check: does RR from counts reproduce stored Mean?
    mn <- suppressWarnings(as.numeric(x$Mean[use])); rrc <- (a1u / n1u) / (a2u / n2u)
    rec$stored_rr_match <- if (length(mn)) mean(is.finite(rrc) & is.finite(mn) & abs(rrc - mn) / mn < 0.01) else NA_real_
    dz <- (a1u == 0 & a2u == 0) | (a1u == n1u & a2u == n2u)          # no information on RR
    p1 <- !dz
    rec$k_usable <- length(a1u); rec$k_p1 <- sum(p1); rec$n_doublezero <- sum(dz)
    rec$n_zero_cell_p1 <- sum(p1 & (a1u == 0 | a2u == 0 | a1u == n1u | a2u == n2u))
    rec$any_zero_cell_p1 <- rec$n_zero_cell_p1 > 0
    rec$total_events <- sum(a1u + a2u); rec$total_n <- sum(n1u + n2u)
    cr <- (a2u / n2u)[p1]
    rec$ctrl_sd <- if (length(cr) >= 2) sd(cr) else NA_real_
    rec$ctrl_mean <- if (sum(p1) > 0) sum(a2u[p1]) / sum(n2u[p1]) else NA_real_
    rec$ctrl_min <- if (length(cr)) min(cr) else NA_real_; rec$ctrl_max <- if (length(cr)) max(cr) else NA_real_
    rec$year_min <- suppressWarnings(min(x$Study.year[use], na.rm = TRUE))
    if (sum(p1) >= 3) {
      A1 <- a1u[p1]; N1 <- n1u[p1]; A2 <- a2u[p1]; N2 <- n2u[p1]
      out <- list()
      for (m in c("RR", "RD", "OR")) out <- c(out, flat(paste0("reml_", m), fit1(A1, N1, A2, N2, m)))
      for (m in c("RR", "RD")) {
        out <- c(out, flat(paste0("knha_", m), fit1(A1, N1, A2, N2, m, knha = TRUE)))
        out <- c(out, flat(paste0("dl_", m), fit1(A1, N1, A2, N2, m, method = "DL")))
        out <- c(out, flat(paste0("mh_", m), fit1(A1, N1, A2, N2, m, mh = TRUE)))
        out <- c(out, flat(paste0("flip_", m), if (m == "RR") fit1(N1 - A1, N1, N2 - A2, N2, "RR") else fit1(A1, N1, A2, N2, "RD")))
      }
      # S-dz: RD with double-zero studies included
      out <- c(out, flat("dz_RD", fit1(a1u, n1u, a2u, n2u, "RD")))
      # S-nocc: no continuity correction, all four cells > 0
      ok4 <- a1u > 0 & a2u > 0 & a1u < n1u & a2u < n2u
      rec$k_nocc <- sum(ok4)
      if (sum(ok4) >= 3) for (m in c("RR", "RD")) out <- c(out, flat(paste0("nocc_", m), fit1(a1u[ok4], n1u[ok4], a2u[ok4], n2u[ok4], m)))
      rec <- cbind(rec, as.data.frame(out, stringsAsFactors = FALSE))
    }
    rows[[length(rows) + 1]] <- rec
  }
  allcols <- unique(unlist(lapply(rows, names)))
  rows <- lapply(rows, function(r) { for (cc in setdiff(allcols, names(r))) r[[cc]] <- NA; r[allcols] })
  saveRDS(do.call(rbind, rows), of)
  cat(sprintf("%s %s analyses=%d\n", format(Sys.time(), "%H:%M:%S"), f, nrow(want)), file = log); flush(log)
}
cat("worker", wi, "done\n")
