"""Shared helpers: locate corpus, load all review files read-only, cache to a scratch pickle."""
import os, sys, pickle, glob
from pathlib import Path
import pandas as pd, pyreadr

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent
def req(name):
    """Path from an environment variable; fail closed if unset (no machine-specific defaults in shipped code)."""
    v = os.environ.get(name)
    if not v: raise SystemExit(f"set environment variable {name} (see CHECKS.md, 'How to re-run')")
    return Path(v)
DATA = req("PAIRWISE70_DIR")   # folder with the 595 Pairwise70 .rda files
CACHE = Path(os.environ.get("LF_CACHE", PAPER / "results" / "_cache")) 
CACHE.mkdir(parents=True, exist_ok=True)

def load_all():
    """dict review_id -> DataFrame (all 595 .rda files, untouched)."""
    p = CACHE / "all_reviews.pkl"
    if p.exists():
        return pickle.load(open(p, "rb"))
    out = {}
    for f in sorted(DATA.glob("*.rda")):
        d = list(pyreadr.read_r(str(f)).values())[0]
        out[f.stem] = d
    pickle.dump(out, open(p, "wb"))
    return out
