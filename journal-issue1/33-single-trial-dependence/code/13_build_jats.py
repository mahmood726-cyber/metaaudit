"""manuscript.md -> jats/article.xml (JATS 1.3 Journal Publishing). With --check <folder holding NLM's DTD and PMC
Style Checker> the XML is validated and compared with the manuscript.
ISSN 0000-0000, the article number and the publication date are PLACEHOLDERS for a preview, not facts; the journal
title and publisher are [OWNER TO CONFIRM].
Usage: python code/13_build_jats.py [--check <pmc-tools folder>]"""
import re, sys, shutil
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

PAPER = Path(__file__).resolve().parent.parent
OUT = PAPER / "jats"
FIGS = {"1": "figure1_observed"}
md = (PAPER / "manuscript.md").read_text(encoding="utf-8")
ATTR = {'"': "&quot;"}


def inline(text):
    t = escape(text.replace("`", ""))
    t = re.sub(r"\*\*(.+?)\*\*", r"<bold>\1</bold>", t)

    def cite(m):
        out = []
        for part in m.group(1).split(","):
            part = part.strip()
            if "–" in part:
                a, b = map(int, part.split("–"))
                out.append(f'<xref ref-type="bibr" rid="r{a}">{a}</xref>–<xref ref-type="bibr" rid="r{b}">{b}</xref>')
            else:
                out.append(f'<xref ref-type="bibr" rid="r{part}">{part}</xref>')
        return "[" + ", ".join(out) + "]"

    t = re.sub(r"\[(\d+(?:(?:, |–)\d+)*)\]", cite, t)
    return t


sections = re.split(r"^## ", md, flags=re.M)
title = sections[0].split("\n", 1)[0].lstrip("# ").strip()
S = {x.split("\n", 1)[0].strip(): x.split("\n", 1)[1] for x in sections[1:]}

# ---- abstract and keywords
abstract, keywords = S["Abstract"].split("**Keywords:**")
asec = []
for m in re.finditer(r"^\*\*(\w+):\*\* (.+)$", abstract, flags=re.M):
    asec.append(f"<sec><title>{m.group(1)}</title><p>{inline(m.group(2))}</p></sec>")
kwd = "".join(f"<kwd>{escape(k.strip())}</kwd>" for k in keywords.strip().split(";"))


# ---- body
def table(rows, caption, n):
    head, *body = [[c.strip() for c in r.strip("|").split("|")] for r in rows if not re.fullmatch(r"[|\-: ]+", r)]
    h = "".join(f"<th>{inline(c)}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
    return (f'<table-wrap id="t{n}" position="float"><label>Table {n}</label><caption><p>{inline(caption)}</p></caption>'
            f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></table-wrap>")


def blocks(text):
    out, items, rows, caption = [], [], [], None

    def flush():
        nonlocal caption
        if items:
            out.append('<list list-type="bullet">' + "".join(f"<list-item><p>{inline(i)}</p></list-item>" for i in items) + "</list>")
            items.clear()
        if rows:
            out.append(table(rows, caption[1], caption[0]))
            rows.clear()
            caption = None

    for line in text.split("\n"):
        if line.startswith(("![", "**Figure ")):   # the figure element is inserted once, below
            continue
        if line.startswith("- "):
            items.append(line[2:])
            continue
        if line.startswith("|"):
            rows.append(line)
            continue
        if not line.strip():
            if items or rows:
                flush()
            continue
        flush()
        m = re.match(r"\*\*Table (\d+)\.\*\* (.*)", line)
        if m:
            caption = (m.group(1), m.group(2))
        else:
            out.append(f"<p>{inline(line)}</p>")
    flush()
    return "".join(out)


alt = re.search(r"^!\[(.*)\]\(figures/figure1_observed\.png\)$", md, flags=re.M).group(1)
legend = re.search(r"^\*\*Figure 1\.\*\* (.+)$", md, flags=re.M).group(1)
figure = (f'<fig id="f1" position="float"><label>Figure 1</label><caption><p>{inline(legend.strip())}</p></caption>'
          f"<alt-text>{escape(alt.strip())}</alt-text><graphic xlink:href=\"{FIGS['1']}.tif\"/></fig>")


def sec(name, sid):
    parts = re.split(r"^### ", S[name], flags=re.M)
    x = f'<sec id="{sid}"><title>{name}</title>{blocks(parts[0])}'
    for i, p in enumerate(parts[1:], 1):
        head, rest = p.split("\n", 1)
        x += f'<sec id="{sid}-{i}"><title>{inline(head)}</title>{blocks(rest)}</sec>'
    return x + "</sec>"


body = "".join(sec(n, f"s{i}") for i, n in enumerate(("Introduction", "Methods", "Results", "Discussion", "Conclusions"), 1))
# the figure follows the first paragraph that cites it
at = body.index("Figure 1)")
at = body.index("</p>", at) + 4
body = body[:at] + figure + body[at:]

# ---- declarations
D = dict(re.findall(r"^\*\*(.+?):\*\* (.+)$", S["Declarations"], flags=re.M))

# ---- references
refs = []
for n, text in re.findall(r"^(\d+)\. (.+)$", S["References"], flags=re.M):
    t = escape(text)
    t = re.sub(r"doi:(10\.\d+/[^\s]+?)(\.?)(?=\s|$)", r'doi:<pub-id pub-id-type="doi">\1</pub-id>\2', t)
    t = re.sub(r"PMID: (\d+)", r'PMID: <pub-id pub-id-type="pmid">\1</pub-id>', t)
    t = re.sub(r"(https://[^\s,]+?)(?=[,.]?(\s|$))", r'<ext-link ext-link-type="uri" xlink:href="\1">\1</ext-link>', t)
    kind = "data" if "R data package" in text else "webpage" if "Cochrane Handbook" in text else "preprint" if "[preprint]" in text else "journal"
    refs.append(f'<ref id="r{n}"><label>{n}</label><mixed-citation publication-type="{kind}">{t}</mixed-citation></ref>')

licence = "https://creativecommons.org/licenses/by/4.0/"
xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE article PUBLIC "-//NLM//DTD JATS (Z39.96) Journal Publishing DTD v1.3 20210610//EN" "https://jats.nlm.nih.gov/publishing/1.3/JATS-journalpublishing1-3.dtd">
<!-- PREVIEW. ISSN, article number and publication date are placeholders, not facts. -->
<article xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:ali="http://www.niso.org/schemas/ali/1.0/" article-type="research-article" dtd-version="1.3" xml:lang="en">
<front>
<journal-meta><journal-id journal-id-type="publisher-id">preview</journal-id>
<journal-title-group><journal-title>[OWNER TO CONFIRM: journal title]</journal-title></journal-title-group>
<issn publication-format="electronic">0000-0000</issn>
<publisher><publisher-name>[OWNER TO CONFIRM: publisher]</publisher-name></publisher></journal-meta>
<article-meta>
<article-id pub-id-type="publisher-id">paper-33</article-id>
<article-categories><subj-group subj-group-type="heading"><subject>Original research</subject></subj-group></article-categories>
<title-group><article-title>{inline(title)}</article-title></title-group>
<contrib-group><contrib contrib-type="author"><collab>[OWNER TO CONFIRM: authors, affiliations, ORCID, corresponding author]</collab></contrib></contrib-group>
<author-notes><fn fn-type="coi-statement"><p><bold>Competing interests:</bold> {inline(D["Competing interests"])}</p></fn></author-notes>
<pub-date date-type="pub" publication-format="electronic" iso-8601-date="2026-12-16"><day>16</day><month>12</month><year>2026</year></pub-date>
<pub-date date-type="collection" publication-format="electronic"><year>2026</year></pub-date>
<volume>1</volume><issue>1</issue><elocation-id>PREVIEW-33</elocation-id>
<permissions><copyright-statement>© 2026 [OWNER TO CONFIRM: authors]</copyright-statement><copyright-year>2026</copyright-year><copyright-holder>[OWNER TO CONFIRM: authors]</copyright-holder>
<license license-type="open-access" xlink:href="{licence}"><ali:license_ref>{licence}</ali:license_ref><license-p>[OWNER TO CONFIRM: licence]. Proposed: <ext-link ext-link-type="uri" xlink:href="{licence}">{licence}</ext-link>.</license-p></license></permissions>
<abstract>{"".join(asec)}</abstract>
<kwd-group kwd-group-type="author">{kwd}</kwd-group>
<funding-group><funding-statement>{inline(D["Funding"])}</funding-statement></funding-group>
</article-meta>
</front>
<body>{body}</body>
<back>
<ack><p>{inline(D["Acknowledgements"])}</p></ack>
<sec sec-type="data-availability" id="das"><title>Data availability</title><p>{inline(D["Data availability"])}</p></sec>
<sec id="code"><title>Code availability</title><p>{inline(D["Code availability"])}</p></sec>
<sec id="ethics"><title>Ethics</title><p>{inline(D["Ethics"])}</p></sec>
<sec id="contrib"><title>Author contributions</title><p>{inline(D["Author contributions"])}</p></sec>
<app-group><app id="app1"><title>Supplementary material</title><supplementary-material id="sm1" xlink:href="supplement.docx"><label>Supplement</label><caption><p>Supplementary tables, figures and methods.</p></caption></supplementary-material></app></app-group>
<ref-list><title>References</title>{"".join(refs)}</ref-list>
</back>
</article>
'''
OUT.mkdir(exist_ok=True)
(OUT / "article.xml").write_text(xml, encoding="utf-8", newline="\n")
from PIL import Image
Image.open(PAPER / "figures" / f"{FIGS['1']}.png").convert("RGB").save(OUT / f"{FIGS['1']}.tif", compression="tiff_lzw", dpi=(300, 300))
shutil.copy(PAPER / "supplement.docx", OUT / "supplement.docx")
print("jats/article.xml written;", len(refs), "references,", xml.count("<table-wrap "), "tables")

if "--check" in sys.argv:
    from lxml import etree
    tools = Path(sys.argv[sys.argv.index("--check") + 1]).resolve()
    dtd_file = next(tools.rglob("JATS-journalpublishing1-3.dtd"))
    path = str(OUT / "article.xml")
    dtd = etree.DTD(str(dtd_file))
    tree = etree.parse(path, etree.XMLParser(load_dtd=False, no_network=True))
    valid = dtd.validate(tree)
    text = re.sub(r'(<!DOCTYPE article PUBLIC "[^"]*") "[^"]*"', lambda m: f'{m.group(1)} "{dtd_file.as_uri()}"', xml)
    style = etree.XSLT(etree.parse(str(next(tools.rglob("nlm-stylechecker.xsl")))))

    def run(t):
        doc = etree.fromstring(t.encode("utf-8"), etree.XMLParser(load_dtd=True, no_network=True)).getroottree()
        return style(doc, style=etree.XSLT.strparam("article")).getroot()

    res = run(text)
    found = {k: [" ".join("".join(e.xpath(".//text()[not(ancestor::tlink)]")).split()) for e in res.iter(k)] for k in ("error", "warning")}
    control = len(list(run(re.sub(r"<(?:issn|elocation-id)[ >][^<]*</(?:issn|elocation-id)>", "", text)).iter("error")))
    # every number in the manuscript (status line to end) must be in the XML at least as often
    num = lambda t: Counter(re.findall(r"\d+(?:[.,]\d+)*", t))
    plain = " ".join(tree.getroot().xpath("//text()"))
    src = re.sub(r"^\d+\. ", "", re.sub(r"^!\[.*$", "", md[md.index("## Abstract"):], flags=re.M), flags=re.M)
    missing = num(src) - num(plain)
    report = [f"DTD {'valid' if valid else 'INVALID'}",
              f"PMC Style Checker ran: {next(res.iter('article'), None) is not None}; errors {len(found['error'])}, warnings {len(found['warning'])}",
              f"negative control (ISSN and article number removed): {control} errors",
              f"numbers in the manuscript missing from the XML: {dict(missing)}"]
    report += [f"  DTD: {e.message[:200]}" for e in list(dtd.error_log)[:10]]
    report += [f"  {k}: {m[:300]}" for k in found for m in found[k]]
    (OUT / "validation.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    sys.exit(0 if valid and control and not found["error"] and not found["warning"] and not missing else 1)
