"""Export the analyses (study effects and variances) that the cochrane-modern-re loader produces, under the
corrected loader (F) or the old loader (O), to JSON for 10_sensitivity.R.  Reads the corpus and the pipeline
copy only.  Usage (from the pipeline copy, recompute/cochrane-modern-re):
    python <this file> <F|O> <scratch_dir> <out.json>
The metaaudit package is copied to <scratch_dir>/<F|O>/metaaudit with loader.py replaced by code/loader_fixed.py
(F) or code/loader_old.py (O); nothing in the source repositories is changed."""
import sys, json, shutil, os
from pathlib import Path
here = Path(__file__).resolve().parent
variant, scratch, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
src_pkg = Path(os.environ["METAAUDIT_PKG"])
d = scratch / variant / "metaaudit"
if d.exists():
    shutil.rmtree(d)
shutil.copytree(src_pkg, d, ignore=shutil.ignore_patterns("__pycache__"))
(d / "loader.py").write_text((here / {"F": "loader_fixed.py", "O": "loader_old.py"}[variant]).read_text(encoding="utf-8"), encoding="utf-8")
sys.path.insert(0, ".")
from src.loaders import iter_mas_with_log
res = iter_mas_with_log(pairwise70_dir=Path(os.environ["PAIRWISE70_DIR"]), metaaudit_dir=scratch / variant / "metaaudit")
rows = [dict(ma_id=m.ma_id, review=m.review_id, scale=m.effect_scale, outcome_code=m.outcome_code,
             yi=[s.yi for s in m.studies], vi=[s.vi for s in m.studies]) for m in res.mas]
json.dump(rows, open(out, "w"))
print(variant, "MAs", len(rows), "skipped", len(res.skip_log))
