"""Resolve every reference of manuscript.md and the one in supplement.md: PMID via NCBI E-utilities, DOI via Crossref,
and a reference with only a web address by fetching the page and looking for the cited title.

Compares the year and title in the reference list with the resolved record and writes
results/references_checked.json. Usage: python 10_verify_refs.py
"""
import json
import re
import time
import urllib.parse
import urllib.request
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = {"User-Agent": "reference-check-script"}


def get(url):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=45) as r:
                return json.load(r)
        except Exception:
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"<[^>]+>", "", s).lower()).strip()


def similar(title, ref):
    t, r = norm(title), norm(ref)
    if t in r:
        return 1.0
    m = SequenceMatcher(None, t, r, autojunk=False).find_longest_match(0, len(t), 0, len(r))
    return m.size / max(len(t), 1)


def main():
    text = (HERE.parent / "manuscript.md").read_text(encoding="utf-8")
    block = text.split("\n## References", 1)[1]
    refs = re.findall(r"^(\d+)\. (.+)$", block, re.M)
    supp = (HERE.parent / "supplement.md").read_text(encoding="utf-8")
    refs += [("0", r) for r in re.findall(r"^Reference: (.+)$", supp, re.M)]      # numbered 0 in the output
    out, bad = [], 0
    for number, ref in refs:
        pmid = re.search(r"PMID:\s*(\d+)", ref)
        doi = re.search(r"doi:\s*(\S+?)\.?(?:\s|$)", ref)
        row = {"n": int(number), "pmid": pmid.group(1) if pmid else None, "doi": doi.group(1) if doi else None, "ok": True}
        if not (pmid or doi):
            url = re.search(r"Available from:? (https://\S+?)\.?(?:\s|$)", ref)
            chapter = re.search(r"(Chapter \d+: [^.(]+)", ref)
            row["url"] = url.group(1) if url else None
            row["ok"] = False
            if url and chapter:
                request = urllib.request.Request(url.group(1), headers=UA)
                with urllib.request.urlopen(request, timeout=90) as response:
                    page = response.read().decode("utf-8", "replace")
                row["ok"] = norm(chapter.group(1)) in norm(page)
            elif url and url.group(1).endswith(".pdf"):                        # online document: title is in the PDF
                import io
                from pypdf import PdfReader
                with urllib.request.urlopen(urllib.request.Request(url.group(1), headers=UA), timeout=90) as response:
                    first = PdfReader(io.BytesIO(response.read())).pages[0].extract_text()
                row["ok"] = norm(ref.split(". ")[1]) in norm(first)
        if pmid:
            rec = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + pmid.group(1))["result"][pmid.group(1)]
            row["pubmed_title"] = rec.get("title")
            row["title_match"] = round(similar(rec.get("title", "x"), ref), 2)
            row["year_match"] = rec.get("pubdate", "")[:4] in ref or rec.get("epubdate", "")[:4] in ref
            ids = {a["idtype"]: a["value"] for a in rec.get("articleids", [])}
            row["pubmed_doi"] = ids.get("doi")
            if doi and ids.get("doi"):
                row["doi_matches_pubmed"] = ids["doi"].lower() == doi.group(1).lower()
                row["ok"] &= row["doi_matches_pubmed"]
            row["ok"] &= row["title_match"] > 0.8 and row["year_match"]
            time.sleep(0.5)
        if doi:
            try:
                msg = get("https://api.crossref.org/works/" + urllib.parse.quote(doi.group(1), safe=""))["message"]
                row["crossref_title"] = (msg.get("title") or [""])[0]
                if not pmid:
                    row["title_match"] = round(similar(row["crossref_title"], ref), 2)
                    row["ok"] &= row["title_match"] > 0.8
            except Exception as error:
                row["crossref_error"] = str(error)[:100]
                if not pmid:
                    row["ok"] = False
        bad += not row["ok"]
        out.append(row)
    cited = set()
    body = text.split("\n## References", 1)[0]
    for group in re.findall(r"\[(\d[\d,\s\-]*)\]", body):
        for part in group.split(","):
            lo, _, hi = part.strip().partition("-")
            cited.update(range(int(lo), int(hi or lo) + 1))
    numbers = {int(n) for n, _ in refs if n != "0"}
    result = {"n_references": len(numbers), "n_supplement_references": len(refs) - len(numbers), "n_failed": bad, "cited_not_listed": sorted(cited - numbers),
              "listed_not_cited": sorted(numbers - cited), "references": out}
    (HERE.parent / "results" / "references_checked.json").write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "references"}))
    for r in out:
        if not r["ok"]:
            print("FAILED", r)


if __name__ == "__main__":
    main()
