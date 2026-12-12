"""Turns ALL-IN-ONE.md into DocDabba-Startup-Context.docx (headings, lists, tables, code). Run after build_all.py."""
import pathlib
import re

from docx import Document
from docx.shared import Pt, RGBColor

HERE = pathlib.Path(__file__).resolve().parent
lines = (HERE / "ALL-IN-ONE.md").read_text(encoding="utf-8").splitlines()

doc = Document()
doc.styles["Normal"].font.name = "Calibri"
doc.styles["Normal"].font.size = Pt(10.5)


def inline(par, text):
    """Bold (**x**), code (`x`) and markdown links [x](y) -> x."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if part.startswith("**") and part.endswith("**"):
            par.add_run(part[2:-2]).bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = par.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.color.rgb = RGBColor(0x0E, 0x4B, 0x45)
        elif part:
            par.add_run(part)


i = 0
while i < len(lines):
    line = lines[i]
    s = line.strip()
    if s.startswith("<!--") or s == "---":
        i += 1
        continue
    if s.startswith("```"):
        i += 1
        block = []
        while i < len(lines) and not lines[i].strip().startswith("```"):
            block.append(lines[i])
            i += 1
        p = doc.add_paragraph()
        run = p.add_run("\n".join(block))
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        i += 1
        continue
    if s.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                rows.append(cells)
            i += 1
        cols = max(len(r) for r in rows)
        table = doc.add_table(rows=len(rows), cols=cols)
        table.style = "Light Grid Accent 1"
        for r, row in enumerate(rows):
            for c in range(cols):
                cell = table.cell(r, c)
                cell.text = ""
                inline(cell.paragraphs[0], row[c] if c < len(row) else "")
                if r == 0:
                    for run in cell.paragraphs[0].runs:
                        run.bold = True
        doc.add_paragraph()
        continue
    m = re.match(r"(#{1,4}) (.*)", s)
    if m:
        doc.add_heading(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", m.group(2)), level=min(len(m.group(1)) - 1, 3) or 0)
    elif re.match(r"[-*] ", s):
        inline(doc.add_paragraph(style="List Bullet"), s[2:])
    elif re.match(r"\d+\. ", s):
        inline(doc.add_paragraph(style="List Number"), re.sub(r"^\d+\. ", "", s))
    elif s:
        inline(doc.add_paragraph(), s)
    i += 1

out = HERE / "DocDabba-Startup-Context.docx"
doc.save(out)
print("wrote", out.name)
