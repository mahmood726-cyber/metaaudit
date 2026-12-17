"""Resolve every reference from PubMed, Crossref or arXiv and save what the source returned.
Usage: python code/07_resolve_refs.py"""
import json, time, re, urllib.request, urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path

PAPER = Path(__file__).resolve().parent.parent
PMIDS = ["28701372", "30940600", "24508144", "40999337", "42025973", "20298582", "8861993", "26061377", "38318993", "24548571", "26573817", "25433443", "18424475", "25117131"]
DOIS = ["10.1080/19466315.2022.2050291", "10.18637/jss.v036.i03"]
ARXIV = ["1502.00088", "2607.23174"]


def get(url):
    for i in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "reference-check/1.0"})
            return urllib.request.urlopen(req, timeout=60).read()
        except Exception:
            time.sleep(3 + 3 * i)
    raise SystemExit("could not fetch " + url)


def text(el):
    return "".join(el.itertext()).strip() if el is not None else None


out = {}
x = ET.fromstring(get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id=" + ",".join(PMIDS)))
for a in x.findall(".//PubmedArticle"):
    pmid = a.findtext(".//MedlineCitation/PMID")
    ids = {i.get("IdType"): i.text for i in a.findall("./PubmedData/ArticleIdList/ArticleId")}
    out[pmid] = dict(source="PubMed", pmid=pmid, doi=ids.get("doi"), title=text(a.find(".//ArticleTitle")),
                     authors=[f"{u.findtext('LastName')} {u.findtext('Initials')}" for u in a.findall(".//Article/AuthorList/Author") if u.findtext("LastName")],
                     journal=a.findtext(".//Journal/ISOAbbreviation"), year=a.findtext(".//JournalIssue/PubDate/Year") or (a.findtext(".//JournalIssue/PubDate/MedlineDate") or "")[:4],
                     volume=a.findtext(".//JournalIssue/Volume"), issue=a.findtext(".//JournalIssue/Issue"), pages=a.findtext(".//Pagination/MedlinePgn"))
for doi in DOIS:
    m = json.loads(get("https://api.crossref.org/works/" + urllib.parse.quote(doi)))["message"]
    out[doi] = dict(source="Crossref", doi=m["DOI"], title=re.sub(r"\s+", " ", re.sub("<.*?>", "", m["title"][0])),
                    authors=[f"{u['family']} {''.join(p[0] for p in u.get('given', '').replace('.', ' ').split())}" for u in m["author"]],
                    journal=m["container-title"][0], year=str(m["issued"]["date-parts"][0][0]),
                    volume=m.get("volume"), issue=m.get("issue"), pages=m.get("page"))
    time.sleep(1)
for aid in ARXIV:
    x = ET.fromstring(get("https://export.arxiv.org/api/query?id_list=" + aid))
    ns = {"a": "http://www.w3.org/2005/Atom"}
    e = x.find("a:entry", ns)
    out[aid] = dict(source="arXiv", arxiv=aid, title=" ".join(e.findtext("a:title", namespaces=ns).split()),
                    authors=[u.findtext("a:name", namespaces=ns) for u in e.findall("a:author", ns)],
                    year=e.findtext("a:published", namespaces=ns)[:4])
missing = [k for k in PMIDS + DOIS + ARXIV if k not in out]
assert not missing, missing
json.dump(out, open(PAPER / "results" / "references_resolved.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for k, v in out.items():
    print(k, "|", ", ".join(v["authors"][:7]), "|", v["title"], "|", v.get("journal"), v["year"], v.get("volume"), v.get("issue"), v.get("pages"), v.get("doi"))
