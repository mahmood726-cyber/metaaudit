"""Check every value this paper attributes to the two published articles against the public article pages, PDF and JATS XML.
Writes results/published_articles.json (value -> the formats it was found in). Exit 1 if a listed value is not found. Needs internet and pypdf."""
import html, io, json, re, sys, urllib.request
from pathlib import Path
from pypdf import PdfReader
B = "https://synthesis-medicine.org/index.php/journal/article/"
ART = {"cochrane-modern-re": (524, 525), "mem-ecosystem-model-e156": (532, 533)}
VALUES = {
    "cochrane-modern-re": ["6,386", "582", "8.2%", "0.6%", "3.9%", "one in twelve", "approximately twice", "continuous small-k", "514/6305"],
    "mem-ecosystem-model-e156": ["501 Cochrane reviews", "3,651", "415 reviews", "381 reviews", "3,062", "2,817", "834", "16-year", "0.66", "0.32–1.23", "67.3%", "39.0%", "769 (25.1%)", "105 (3.4%)",
                                 "r=−0.002", "r=+0.001", "r=−0.19", "n = 2,650", "binary"]}
def fetch(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "reference-check/1.0"}), timeout=60).read()
def text(b):
    if b[:4] == b"%PDF":
        t = " ".join(p.extract_text() for p in PdfReader(io.BytesIO(b)).pages)
    else:
        s = b.decode("utf-8", "replace")
        metas = " ".join(re.findall(r'<meta name="citation_(?:title|abstract)"[^>]*content="([^"]*)"', s))
        t = metas + " " + re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(html.unescape(t)))
out, bad = {}, 0
for slug, (pdf, xml) in ART.items():
    docs = {"page": text(fetch(B + "view/" + slug)), "pdf": text(fetch(f"{B}download/{slug}/{pdf}")), "xml": text(fetch(f"{B}download/{slug}/{xml}"))}
    rec = {v: [k for k, t in docs.items() if v.replace(" ", "") in t.replace(" ", "")] for v in VALUES[slug]}
    bad += sum(not f for f in rec.values()); out[slug] = dict(url=B + "view/" + slug, found_in=rec)
    for v, f in rec.items(): print(slug, repr(v).encode("ascii", "replace").decode(), ",".join(f) or "NOT FOUND")
json.dump(out, open(Path(__file__).resolve().parent.parent / "results" / "published_articles.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
sys.exit(1 if bad else 0)
