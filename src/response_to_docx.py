"""Convert response.md (отклик) to a simple styled Word document."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Calibri"
ACCENT = RGBColor(0x63, 0x66, 0xF1)
BODY = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x64, 0x74, 0x8B)
LINK = RGBColor(0x43, 0x38, 0xCA)

LINK_RE = re.compile(r"\[(.+?)\]\((.+?)\)")
URL_RE = re.compile(r"(https?://[^\s)]+)")


def _run(paragraph, text: str, *, size=11, bold=False, italic=False, color=BODY):
    run = paragraph.add_run(text)
    run.font.name = FONT
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    return run


def _add_hyperlink(paragraph, url: str, text: str, *, size=11):
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    color_el = OxmlElement("w:color")
    color_el.set(qn("w:val"), f"{LINK[0]:02X}{LINK[1]:02X}{LINK[2]:02X}")
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(size * 2)))
    r_pr.extend([color_el, u, sz])
    new_run.append(r_pr)
    text_el = OxmlElement("w:t")
    text_el.text = text
    new_run.append(text_el)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def _write_inline(paragraph, text: str, *, size=11, base_bold=False):
    parts = re.split(r"(\*\*.+?\*\*|\*.+?\*|https?://[^\s)]+|\[[^\]]+\]\([^)]+\))", text)
    for part in parts:
        if not part:
            continue
        link = LINK_RE.match(part)
        if link:
            _add_hyperlink(paragraph, link.group(2), link.group(1), size=size)
        elif part.startswith("**") and part.endswith("**"):
            _run(paragraph, part[2:-2], size=size, bold=True)
        elif part.startswith("*") and part.endswith("*"):
            _run(paragraph, part[1:-1], size=size, italic=True)
        elif URL_RE.fullmatch(part):
            _add_hyperlink(paragraph, part, part, size=size)
        else:
            _run(paragraph, part, size=size, bold=base_bold)


def _section_heading(doc, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    _run(p, text, size=13, bold=True, color=ACCENT)


def _sub_heading(doc, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    _run(p, text, size=11.5, bold=True, color=BODY)


def _body(doc, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    _write_inline(p, text)


def _bullet(doc, text: str, *, level=0) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5 + 0.4 * level)
    p.paragraph_format.space_after = Pt(3)
    _run(p, "• ", size=11, color=ACCENT)
    _write_inline(p, text)


def _numbered(doc, num: str, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.space_after = Pt(4)
    _run(p, f"{num}. ", size=11, bold=True, color=ACCENT)
    _write_inline(p, text)


def _parse_table(lines: list[str]) -> tuple[list[str], list[list[str]]] | None:
    rows = [ln for ln in lines if ln.strip().startswith("|")]
    if len(rows) < 2:
        return None
    header = [c.strip() for c in rows[0].strip("|").split("|")]
    body_rows = []
    for row in rows[2:]:
        if set(row.replace("|", "").replace("-", "").strip()) <= {""}:
            continue
        body_rows.append([c.strip() for c in row.strip("|").split("|")])
    return header, body_rows


def _add_table(doc, header: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(header))
    table.style = "Table Grid"
    for i, h in enumerate(header):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        _run(p, h, size=10, bold=True, color=ACCENT)
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = ""
            p = cell.paragraphs[0]
            _write_inline(p, val, size=10)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(8)


def build_docx(md_path: Path, out_path: Path) -> None:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2)

    i = 0
    while i < len(lines):
        line = lines[i]

        if line.strip() == "---":
            i += 1
            continue

        if line.startswith("## "):
            _section_heading(doc, line[3:].strip())
            i += 1
            continue

        if line.startswith("### "):
            _sub_heading(doc, line[4:].strip())
            i += 1
            continue

        if line.startswith("|"):
            block = []
            while i < len(lines) and (lines[i].startswith("|") or lines[i].strip() == ""):
                if lines[i].startswith("|"):
                    block.append(lines[i])
                i += 1
            parsed = _parse_table(block)
            if parsed:
                _add_table(doc, parsed[0], parsed[1])
            continue

        if re.match(r"^\d+\.\s", line):
            m = re.match(r"^(\d+)\.\s+(.*)", line)
            if m:
                _numbered(doc, m.group(1), m.group(2))
            i += 1
            continue

        if line.startswith("- "):
            text = line[2:]
            level = 0
            if i + 1 < len(lines) and lines[i + 1].startswith("  - "):
                _bullet(doc, text, level=0)
                i += 1
                while i < len(lines) and lines[i].startswith("  - "):
                    _bullet(doc, lines[i].strip()[2:], level=1)
                    i += 1
                continue
            _bullet(doc, text)
            i += 1
            continue

        if line.strip() == "":
            i += 1
            continue

        _body(doc, line.strip())
        i += 1

    doc.save(out_path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert response.md to DOCX")
    parser.add_argument("-i", "--input", default="response.md")
    parser.add_argument("-o", "--output", default="response.docx")
    args = parser.parse_args(argv)
    md_path = Path(args.input)
    if not md_path.exists():
        raise SystemExit(f"File not found: {md_path}")
    build_docx(md_path, Path(args.output))
    print(Path(args.output).resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
