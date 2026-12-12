"""Resolve every cited DOI on CrossRef; write results/references_resolved.json (title, journal, year, volume, pages, authors)."""
import json, urllib.request, sys
dois = sys.argv[1:]
out = {}
for d in dois:
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request("https://api.crossref.org/works/" + d, headers={"User-Agent": "reference-check/1.0"}), timeout=30))["message"]
        out[d] = dict(title=r["title"][0], journal=(r.get("container-title") or [""])[0], year=(r.get("issued", {}).get("date-parts") or [[None]])[0][0],
                      volume=r.get("volume"), issue=r.get("issue"), pages=r.get("page"), authors=[(a.get("family"), a.get("given")) for a in r.get("author", [])][:6], n_authors=len(r.get("author", [])))
    except Exception as e:
        out[d] = dict(error=str(e))
json.dump(out, open("../results/references_resolved.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for d, v in out.items(): print(d, "|", v.get("title", v.get("error"))[:90], "|", v.get("journal"), v.get("year"), v.get("volume"), v.get("pages"), v.get("authors", [""])[:1])
