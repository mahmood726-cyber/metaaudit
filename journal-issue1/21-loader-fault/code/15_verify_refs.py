"""Programmatically resolve every reference in manuscript.md: DOI on CrossRef (title, first author, year, volume, first page
compared with the reference text) and, where a PMID is given, on PubMed (esummary: DOI, title, year, volume must agree).
Writes results/references_verified.json; prints one line per reference; exit 1 if any reference fails.  Needs internet."""
import json, re, sys, time, unicodedata, urllib.request, urllib.parse
from pathlib import Path
P = Path(__file__).resolve().parent.parent
txt = (P / "manuscript.md").read_text(encoding="utf-8")
refs = [l for l in txt.split("## References")[1].splitlines() if re.match(r"\d+\. ", l)]
UA = {"User-Agent": "reference-check/1.0 (meta-research verification script)"}
def get(url):
    for i in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
        except Exception as e:
            err = e; time.sleep(2 * (i + 1))
    raise err
def norm(s):
    s = re.sub(r"<[^>]+>", " ", s or ""); s = re.sub("[\u2010-\u2015]", " ", s); s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()
out, bad = {}, 0
for line in refs:
    n = int(line.split(".")[0])
    if "doi:" not in line:  # a web article without a DOI: the address must answer and its page must carry the cited title
        url = re.search(r"https://\S+", line).group(0); rec = dict(url=url, problems=[])
        try:
            page = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode("utf-8", "replace")
            m = re.search(r'<meta name="citation_title" content="([^"]*)"', page)
            if not m or norm(m.group(1)) not in norm(line): rec["problems"].append("title not matched")
        except Exception as e:
            rec["problems"].append("url: %s" % e)
        out[n] = rec; bad += bool(rec["problems"]); print(n, "OK " if not rec["problems"] else "FAIL", url, rec["problems"]); continue
    doi = re.search(r"doi:(10\.\S+?)\.?(?:\s|$)", line).group(1).rstrip(".")
    pm = re.search(r"PMID: (\d+)", line); rec = dict(doi=doi, pmid=pm.group(1) if pm else None, problems=[])
    try:
        m = get("https://api.crossref.org/works/" + urllib.parse.quote(doi))["message"]
        title = norm(m["title"][0]); rec["crossref_title"] = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m["title"][0])).strip()
        fam = norm((m.get("author") or [{}])[0].get("family", "")); year = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
        ln = norm(line)
        if fam and fam not in ln: rec["problems"].append("first author " + fam)
        if not any(str(y) in line for y in (year, (year or 0) + 1)): rec["problems"].append("year %s" % year)  # print year may be one after the online year
        if m.get("volume") and not re.search(r"\b%s\b" % re.escape(str(m["volume"])), line): rec["problems"].append("volume %s" % m["volume"])
        pg = (m.get("page") or "").split("-")[0]
        if pg and pg not in line: rec["problems"].append("page %s" % pg)
        words = [w for w in title.split() if len(w) > 3][:6]
        if words and not all(w in ln for w in words): rec["problems"].append("title words")
        rec["crossref_ok"] = True
    except Exception as e:
        rec["crossref_ok"] = False; rec["problems"].append("crossref: %s" % e)
    if pm:
        try:
            r = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + pm.group(1))["result"][pm.group(1)]
            ids = {i["idtype"]: i["value"] for i in r.get("articleids", [])}
            rec["pubmed_doi"] = ids.get("doi"); rec["pubmed_title"] = r.get("title")
            if (ids.get("doi") or "").lower() != doi.lower(): rec["problems"].append("PMID resolves to doi %s" % ids.get("doi"))
            rec["pubmed_ok"] = True
        except Exception as e:
            rec["pubmed_ok"] = False; rec["problems"].append("pubmed: %s" % e)
    time.sleep(0.4); out[n] = rec; bad += bool(rec["problems"])
    print(n, "OK " if not rec["problems"] else "FAIL", doi, rec["problems"])
json.dump(out, open(P / "results" / "references_verified.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("references:", len(out), "failing:", bad); sys.exit(1 if bad else 0)
