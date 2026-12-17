"""manuscript.md and supplement.md -> .docx (headings, paragraphs, lists, pipe tables, bold, figures).
Usage: python code/08_build_docx.py"""
import re
from pathlib import Path
import docx
from docx.shared import Inches, Pt

PAPER = Path(__file__).resolve().parent.parent
FIGS = {"1": "figure1_observed", "S1": "figureS1_difference", "S2": "figureS2_calibration"}


def build(name):
    d = docx.Document()
    d.styles["Normal"].font.size = Pt(10.5)
    rows = []

    def runs(p, text):
        for i, part in enumerate(text.replace("`", "").split("**")):
            if part:
                p.add_run(part).bold = bool(i % 2)

    def flush():
        if not rows:
            return
        t = d.add_table(rows=len(rows), cols=len(rows[0]))
        t.style = "Light Grid Accent 1"
        for i, r in enumerate(rows):
            for j, c in enumerate(r):
                t.cell(i, j).text = c.replace("`", "")
                for p in t.cell(i, j).paragraphs:
                    for run in p.runs:
                        run.font.size = Pt(9)
        rows.clear()

    lines = (PAPER / f"{name}.md").read_text(encoding="utf-8").splitlines()
    for line in lines:
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                rows.append(cells)
            continue
        flush()
        if not line.strip():
            continue
        h = re.match(r"(#+) (.*)", line)
        fig = re.match(r"\*\*Figure (S?\d)\.\*\*", line)
        image = re.match(r"!\[(.*)\]\((.*)\)\s*$", line)
        if image:
            d.add_picture(str(PAPER / image.group(2)), width=Inches(6.0))
            d.inline_shapes[-1]._inline.docPr.set("descr", image.group(1))
        elif h:
            d.add_heading(h.group(2), level=len(h.group(1)) - 1)
        elif fig and name != "manuscript":
            d.add_picture(str(PAPER / "figures" / f"{FIGS[fig.group(1)]}.png"),
                          width=Inches(6.0 if fig.group(1) != "S2" else 3.8))
            alt = line.split("Alternative text:", 1)[-1].strip()
            d.inline_shapes[-1]._inline.docPr.set("descr", alt)
            runs(d.add_paragraph(), line)
        elif line.startswith("- "):
            runs(d.add_paragraph(style="List Bullet"), line[2:])
        elif re.match(r"\d+\. ", line):
            runs(d.add_paragraph(), line)
        else:
            runs(d.add_paragraph(), line)
    flush()
    d.save(PAPER / f"{name}.docx")
    print("built", name)


for n in ("manuscript", "supplement"):
    build(n)
