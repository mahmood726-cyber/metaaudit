"""manuscript.md -> manuscript.docx (headings, paragraphs, bullet lists, pipe tables, images with alt text, **bold**, *italic*)."""
import re, sys
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
ROOT = Path(__file__).resolve().parent.parent
SRC = sys.argv[1] if len(sys.argv) > 1 else "manuscript"
md = (ROOT / f"{SRC}.md").read_text(encoding="utf-8").split("\n")
doc = Document(); st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(11)
def runs(p, text):
    for piece in re.split(r"(\*\*.+?\*\*|\*[^*\s][^*]*?\*|`.+?`)", text):
        if not piece: continue
        if piece.startswith("**") and piece.endswith("**"): r = p.add_run(piece[2:-2]); r.bold = True
        elif piece.startswith("`") and piece.endswith("`"): r = p.add_run(piece[1:-1]); r.font.name = "Consolas"
        elif piece.startswith("*") and piece.endswith("*") and len(piece) > 2: r = p.add_run(piece[1:-1]); r.italic = True
        else: p.add_run(piece)
def set_alt(inline, alt):
    d = inline._inline.docPr; d.set("descr", alt); d.set("title", alt[:60])
i = 0
while i < len(md):
    ln = md[i]
    if ln.startswith("|"):
        rows = []
        while i < len(md) and md[i].startswith("|"):
            if not re.match(r"^\|[\s\-:|]+\|$", md[i]): rows.append([c.strip() for c in md[i].strip().strip("|").split("|")])
            i += 1
        t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"
        for a, row in enumerate(rows):
            for b, c in enumerate(row):
                cell = t.cell(a, b); cell.text = ""; runs(cell.paragraphs[0], c)
                for r in cell.paragraphs[0].runs:
                    r.font.size = Pt(8.5); r.bold = r.bold or a == 0
        doc.add_paragraph(); continue
    m = re.match(r"^(#{1,4}) (.*)", ln)
    if m: doc.add_heading(m.group(2), level=len(m.group(1)) if len(m.group(1)) > 1 else 0); i += 1; continue
    m = re.match(r"^!\[(.*)\]\((.*)\)\s*$", ln)
    if m:
        pic = doc.add_picture(str(ROOT / m.group(2)), width=Inches(6.0)); set_alt(doc.inline_shapes[-1], m.group(1)); i += 1; continue
    if ln.startswith("- "):
        p = doc.add_paragraph(style="List Bullet"); runs(p, ln[2:]); i += 1; continue
    if re.match(r"^\d+\. ", ln):
        p = doc.add_paragraph(); runs(p, ln); i += 1; continue
    if ln.strip() == "": i += 1; continue
    p = doc.add_paragraph(); runs(p, ln); i += 1
# Core properties: no library defaults and no author names (authorship is not yet confirmed)
from datetime import datetime, timezone
cp = doc.core_properties
title = next(x[2:] for x in (ROOT / "manuscript.md").read_text(encoding="utf-8").split("\n") if x.startswith("# "))
cp.title = title if SRC == "manuscript" else f"Supplement: {title}"[:255]
cp.subject = "Meta-research manuscript" if SRC == "manuscript" else "Supplement to a meta-research manuscript"
cp.author = cp.last_modified_by = cp.comments = cp.category = cp.keywords = ""
cp.created = cp.modified = datetime.now(timezone.utc).replace(microsecond=0, tzinfo=None)
cp.revision = 1
doc.save(ROOT / f"{SRC}.docx"); print("saved", f"{SRC}.docx")
