#!/bin/bash
# usage: PIPELINE_DIR=<working copy of cochrane-modern-re> PAPER_DIR=<this paper folder> PAIRWISE70_DIR=<.rda folder> \
#        METAAUDIT_PKG=<metaaudit package folder> run_ablation.sh <variant_root>
# Runs variants T then G sequentially (one R process at a time); log in results/ablation/.  Build the variants first: make_variants.py <variant_root>
: "${PIPELINE_DIR:?set PIPELINE_DIR}" "${PAPER_DIR:?set PAPER_DIR}" "${PAIRWISE70_DIR:?set PAIRWISE70_DIR}"
cd "$PIPELINE_DIR" || exit 1
export PYTHONDONTWRITEBYTECODE=1 RENV_CONFIG_SYNCHRONIZED_CHECK=FALSE PYTHONIOENCODING=utf-8   # Rscript must be on PATH
mkdir -p "$PAPER_DIR/results/ablation"
for v in T G; do
  export METAAUDIT_DIR="$1/$v/metaaudit"
  python "$PAPER_DIR/code/04_ablation_run.py" $v "$1" "$PAPER_DIR/results/ablation" >> "$PAPER_DIR/results/ablation/ablation.log" 2>&1
done
echo ALL_DONE >> "$PAPER_DIR/results/ablation/ablation.log"
