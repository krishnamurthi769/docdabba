"""Joins every topic file into ALL-IN-ONE.md. Run after editing any file: python build_all.py"""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
parts = sorted(HERE.glob("[0-9][0-9]-*.md"), key=lambda p: (p.name != "00-founder-positioning.md", p.name))
out = ["# DocDabba: complete startup context (all files joined)\n",
       "Generated from the numbered files in this folder by build_all.py. Edit those, not this file.\n"]
for p in parts:
    out.append(f"\n\n---\n\n<!-- source: {p.name} -->\n\n" + p.read_text(encoding="utf-8").strip() + "\n")
(HERE / "ALL-IN-ONE.md").write_text("".join(out), encoding="utf-8")
print(len(parts), "files joined")
