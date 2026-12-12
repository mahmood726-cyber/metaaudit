"""Single-fault ablation of the cochrane-modern-re pipeline.
Run from the copy of the pipeline (the working copy of the cochrane-modern-re pipeline):
    python <this file> <variant T|G> <variant_root> <out_dir>
Restartable: each (scale, method) batch is written to <out_dir>/<variant>/batch_<scale>_<method>.parquet
and skipped if present.  One R subprocess at a time.  Then writes flips for DL vs REML_HKSJ_PI."""
import sys, logging, json
from dataclasses import asdict
from pathlib import Path
import pandas as pd
sys.path.insert(0, ".")
from src.loaders import iter_mas_with_log
from src.methods import run_batch
from src.flip_classifier import classify_flip
from src.ma_types import MethodResult
from ruamel.yaml import YAML

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("ablation")
variant, root, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]) / sys.argv[1]
out.mkdir(parents=True, exist_ok=True)
res = iter_mas_with_log(pairwise70_dir=Path(__import__("os").environ["PAIRWISE70_DIR"]), metaaudit_dir=root / variant / "metaaudit")
mas = res.mas
log.info("variant %s: %d MAs loaded, %d skipped", variant, len(mas), len(res.skip_log))
by_scale = {}
for m in mas: by_scale.setdefault(m.effect_scale, []).append(m)
rows = []
for scale, group in by_scale.items():
    for method in ("DL", "REML_HKSJ_PI"):
        f = out / f"batch_{scale}_{method}.parquet"
        if f.exists():
            log.info("skip existing %s", f.name); rows += pd.read_parquet(f).to_dict("records"); continue
        log.info("running %s %s n=%d", scale, method, len(group))
        r = [asdict(x) for x in run_batch(method=method, effect_scale=scale, mas=group)]
        pd.DataFrame(r).to_parquet(f, index=False); rows += r
mr = pd.DataFrame(rows); mr.to_parquet(out / "method_results.parquet", index=False)
mid = YAML(typ="safe").load(open("data/mid_lookup.yaml", encoding="utf-8"))
by = {n: g.set_index("ma_id") for n, g in mr.groupby("method")}
def mk(i, row):
    n = lambda v: None if (v is None or pd.isna(v)) else v
    return MethodResult(ma_id=i, method=row["method"], estimate=n(row["estimate"]), se=n(row["se"]), ci_lo=n(row["ci_lo"]),
        ci_hi=n(row["ci_hi"]), tau2=n(row["tau2"]), i2=n(row["i2"]), pi_lo=n(row["pi_lo"]), pi_hi=n(row["pi_hi"]),
        k_effective=int(row["k_effective"]), converged=bool(row["converged"]), rhat=None, ess=None, reason_code=str(row.get("reason_code") or ""))
fl = []
for m in mas:
    if m.ma_id in by["DL"].index and m.ma_id in by["REML_HKSJ_PI"].index:
        fl.append(asdict(classify_flip(mk(m.ma_id, by["DL"].loc[m.ma_id]), mk(m.ma_id, by["REML_HKSJ_PI"].loc[m.ma_id]),
                                       effect_scale=m.effect_scale, outcome_code=m.outcome_code, mid_table=mid)))
F = pd.DataFrame(fl); F.to_parquet(out / "flips.parquet", index=False)
summ = {}
for t in ("tier1_sig_flip", "tier2_direction_flip", "tier3_mid_flip"):
    s = F[t].dropna(); summ[t] = dict(n=int(len(s)), flips=int((s == True).sum()), pct=round(100 * (s == True).mean(), 2))  # noqa
json.dump(summ, open(out / "summary.json", "w"), indent=1); log.info("done %s", summ)
