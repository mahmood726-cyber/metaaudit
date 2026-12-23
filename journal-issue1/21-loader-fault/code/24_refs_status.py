"""Per-reference status table from results/references_verified.json (written by 15_verify_refs.py): writes results/references_status.csv.
Reads the saved file only (no network). Status words: DOI resolved on CrossRef; PMID resolved on PubMed and agrees on DOI; URL only (no DOI: journal page, title matched)."""
import csv, json, re
from pathlib import Path
P = Path(__file__).resolve().parent.parent
V = json.load(open(P / "results" / "references_verified.json", encoding="utf-8"))
txt = (P / "manuscript.md").read_text(encoding="utf-8")
refs = {int(l.split(".")[0]): l for l in txt.split("## References")[1].splitlines() if re.match(r"\d+\. ", l)}
assert set(map(str, refs)) == set(V), "reference numbers differ between manuscript.md and references_verified.json"
rows = []
for n in sorted(refs):
    r = V[str(n)]
    if "doi" in r:
        cr = "resolved" if r.get("crossref_ok") else "FAILED"
        pm = ("agrees on DOI" if r.get("pubmed_ok") else "FAILED") if r.get("pmid") else "no PMID given"
        st = "DOI resolved" if cr == "resolved" and not r["problems"] else "PROBLEM"
        rows.append([n, r["doi"], r.get("pmid") or "", cr, pm, st])
    else:
        rows.append([n, "none (URL only)", "", "n/a", "n/a", "URL only, no DOI; journal page title matched" if not r["problems"] else "PROBLEM"])
with open(P / "results" / "references_status.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(["ref", "doi", "pmid", "crossref", "pubmed", "status"]); w.writerows(rows)
for r in rows: print(*r, sep=" | ")
print("references:", len(rows), "problems:", sum(r[5] == "PROBLEM" for r in rows))
