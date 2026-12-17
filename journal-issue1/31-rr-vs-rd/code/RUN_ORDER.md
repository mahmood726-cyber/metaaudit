# Run order

Set `PAIRWISE70_DIR` to the folder holding the 595 data files listed in `../results/data_manifest.csv`.
R scripts that take `<worker> <n>` can be run as n parallel processes, worker 0 to n-1.

1. `python 00c_build_inputs.py` (checks the data files, builds the two tables in `../inputs/`)
2. `Rscript 01_fit_all.R <worker> <n>`, then `Rscript 02_summarize.R`
3. `Rscript 03_sim.R <worker> <n>`, `Rscript 03b_sim_summary.R`
4. `Rscript 03c_sim_matched.R <worker> <n>` (start with an empty `../results/sim_matched`), `Rscript 03d_sim_matched_summary.R`
5. `Rscript 06_mechanism.R`, `python 07_independent_check.py`, `Rscript 08_posthoc.R`, `Rscript 14_posthoc_panel.R`, `Rscript 15_exact_copies.R`
6. `Rscript 16_sim_planted.R <worker> <n>`, then `Rscript 16_sim_planted.R summary`
7. `python 09_figures.py`, `python 12_make_supplement.py`, `python 13_build_docx.py manuscript` (and `supplement`), `python verify_numbers.py`

`11_compare_runs.py` compares with an earlier fit at metafor's default convergence threshold, which these
steps do not rebuild; its saved result is `../results/compare_runs.json`.
