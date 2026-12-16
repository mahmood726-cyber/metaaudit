"""Identify the input data: one row per data file with its review DOI, size and SHA-256, and check that each DOI
is registered (doi.org handle service). Post hoc, added after the panel review of 12 December 2026.
DOIs come from the pickle written by 01_prepare.py (the review_doi column of each file).
Usage: PAIRWISE70_DIR=<rda folder> python code/09_manifest.py <scratch folder>"""
import sys, os, csv, json, time, pickle, hashlib, urllib.request, urllib.parse, urllib.error
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

PAPER = Path(__file__).resolve().parent.parent


def registered(doi):
    """True if the DOI has a handle record; False if the service says it does not exist."""
    url = "https://doi.org/api/handles/" + urllib.parse.quote(doi)
    for i in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "reference-check/1.0"})
            return json.load(urllib.request.urlopen(req, timeout=60)).get("responseCode") == 1
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return False
        except Exception:
            pass
        time.sleep(3 + 3 * i)
    raise SystemExit("could not check " + doi)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


files = sorted(Path(os.environ["PAIRWISE70_DIR"]).glob("*.rda"))
dois = pickle.load(open(Path(sys.argv[1]) / "elig.pkl", "rb"))["dois"]
dois = {k: (str(v).strip() if isinstance(v, str) else "") for k, v in dois.items()}
with ThreadPoolExecutor(8) as pool:
    wanted = sorted({d for d in dois.values() if d})
    ok = dict(zip(wanted, pool.map(registered, wanted)))
rows = []
for f in files:
    d = dois.get(f.stem, "")
    cd = f.stem.split("_")[0]
    rows.append(dict(file=f.name, review_doi=d, doi_names_this_review=int(cd.lower() in d.lower()),
                     doi_registered=int(ok.get(d, False)), bytes=f.stat().st_size, sha256=sha(f)))
with open(PAPER / "results" / "data_manifest.csv", "w", encoding="utf-8", newline="") as h:
    w = csv.DictWriter(h, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
out = dict(files=len(rows), files_with_doi=sum(bool(r["review_doi"]) for r in rows), distinct_dois=len(wanted),
           files_doi_names_review=sum(r["doi_names_this_review"] for r in rows),
           files_doi_registered=sum(r["doi_registered"] for r in rows),
           loader_sha256=sha(PAPER / "code" / "loader_fixed.py"),
           analysis_table_sha256=sha(PAPER / "results" / "true_analyses_fault_flags.csv"))
json.dump(out, open(PAPER / "results" / "data_manifest_summary.json", "w"), indent=1)
print(json.dumps(out, indent=1))
