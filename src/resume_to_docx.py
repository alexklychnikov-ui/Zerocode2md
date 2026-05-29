"""Convert resume.md to styled Word document."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

# Vibecode / modern AI-dev palette
SIDEBAR_BG = RGBColor(0x0F, 0x17, 0x2A)
SIDEBAR_TEXT = RGBColor(0xE2, 0xE8, 0xF0)
SIDEBAR_MUTED = RGBColor(0x94, 0xA3, 0xB8)
ACCENT = RGBColor(0x63, 0x66, 0xF1)
ACCENT_LIGHT = RGBColor(0x81, 0x8C, 0xF8)
BODY_TEXT = RGBColor(0x1E, 0x29, 0x3B)
BODY_MUTED = RGBColor(0x64, 0x74, 0x8B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Calibri"
MONO = "Consolas"


def _set_cell_shading(cell, hex_color: str) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tc_pr.append(shd)


def _remove_table_borders(table) -> None:
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    if tbl_pr is None:
        tbl_pr = OxmlElement("w:tblPr")
        tbl.insert(0, tbl_pr)
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tbl_pr.append(borders)


def _set_col_widths(table, widths_cm: list[float]) -> None:
    for row in table.rows:
        for idx, width in enumerate(widths_cm):
            row.cells[idx].width = Cm(width)


def _run(paragraph, text: str, *, size=10.5, bold=False, italic=False, color=None, font=FONT):
    run = paragraph.add_run(text)
    run.font.name = font
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color
    return run


def _add_hyperlink(paragraph, url: str, text: str, *, color=ACCENT_LIGHT, size=9.5):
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
    color_el.set(qn("w:val"), f"{color[0]:02X}{color[1]:02X}{color[2]:02X}")
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    r_pr.append(color_el)
    r_pr.append(u)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(size * 2)))
    r_pr.append(sz)
    new_run.append(r_pr)
    text_el = OxmlElement("w:t")
    text_el.text = text
    new_run.append(text_el)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def _sidebar_heading(cell, text: str) -> None:
    p = cell.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    run = _run(p, text.upper(), size=9, bold=True, color=ACCENT_LIGHT)
    run.font.all_caps = True
    bar = cell.add_paragraph()
    bar.paragraph_format.space_after = Pt(4)
    run = _run(bar, "━" * 18, size=8, color=ACCENT)


def _main_heading(doc, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(8)
    _run(p, text.upper(), size=11, bold=True, color=ACCENT)
    line = doc.add_paragraph()
    line.paragraph_format.space_after = Pt(10)
    _run(line, "─" * 42, size=8, color=RGBColor(0xE2, 0xE8, 0xF0))


def _strip_md(text: str) -> str:
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\[(.+?)\]\(.+?\)", r"\1", text)
    return text.strip()


def _parse_link(line: str) -> tuple[str, str | None]:
    m = re.search(r"\[(.+?)\]\((.+?)\)", line)
    if m:
        return m.group(1), m.group(2)
    return _strip_md(line), None


def build_docx(md_path: Path, out_path: Path) -> None:
    text = md_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    name = _strip_md(lines[0].lstrip("# ").strip()) if lines else "Resume"
    tagline = ""
    location = ""
    for line in lines[2:6]:
        if line.startswith("**") and not tagline:
            tagline = _strip_md(line)
        elif "·" in line and not line.startswith("#"):
            location = line.strip()

    doc = Document()
    section = doc.sections[0]
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    section.top_margin = Cm(0)
    section.bottom_margin = Cm(0)
    section.left_margin = Cm(0)
    section.right_margin = Cm(0)

    table = doc.add_table(rows=1, cols=2)
    _remove_table_borders(table)
    _set_col_widths(table, [6.2, 14.8])
    left = table.cell(0, 0)
    right = table.cell(0, 1)
    _set_cell_shading(left, "0F172A")
    _set_cell_shading(right, "FFFFFF")

    # --- Sidebar header ---
    lp = left.add_paragraph()
    lp.paragraph_format.space_before = Pt(28)
    lp.paragraph_format.space_after = Pt(4)
    _run(lp, name.split()[0], size=22, bold=True, color=WHITE)
    lp2 = left.add_paragraph()
    lp2.paragraph_format.space_after = Pt(2)
    _run(lp2, " ".join(name.split()[1:]), size=22, bold=True, color=WHITE)
    lp3 = left.add_paragraph()
    lp3.paragraph_format.space_after = Pt(10)
    _run(lp3, tagline, size=9.5, color=SIDEBAR_MUTED)
    if location:
        lp4 = left.add_paragraph()
        lp4.paragraph_format.space_after = Pt(16)
        _run(lp4, location, size=9, color=SIDEBAR_TEXT)

    badge = left.add_paragraph()
    badge.paragraph_format.space_after = Pt(20)
    _run(badge, "  VIBECODE / AI DEV  ", size=8, bold=True, color=WHITE)

    # Parse sections from markdown
    sections: dict[str, list[str]] = {}
    current = "_meta"
    sections[current] = []
    for line in lines:
        if line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
        elif line.startswith("---"):
            continue
        else:
            sections.setdefault(current, []).append(line)

    # Contacts sidebar
    _sidebar_heading(left, "Контакты")
    contacts = sections.get("Контакты", [])
    for line in contacts:
        if "|" in line and "**" in line:
            parts = [p.strip() for p in line.split("|") if p.strip()]
            if len(parts) >= 2 and not parts[0].startswith("-"):
                label = _strip_md(parts[0])
                value = parts[1]
                _, url = _parse_link(value)
                plain = _strip_md(value)
                cp = left.add_paragraph()
                cp.paragraph_format.space_after = Pt(2)
                _run(cp, label, size=8.5, bold=True, color=SIDEBAR_MUTED)
                cp2 = left.add_paragraph()
                cp2.paragraph_format.space_after = Pt(8)
                if url:
                    _add_hyperlink(cp2, url, plain, color=SIDEBAR_TEXT, size=9.5)
                else:
                    _run(cp2, plain, size=9.5, color=SIDEBAR_TEXT)

    # Skills sidebar
    _sidebar_heading(left, "Стек")
    for line in sections.get("Ключевые навыки", []):
        if line.startswith("**") and ":" in line:
            label, vals = line.split(":", 1)
            sp = left.add_paragraph()
            sp.paragraph_format.space_before = Pt(4)
            sp.paragraph_format.space_after = Pt(2)
            _run(sp, _strip_md(label), size=8.5, bold=True, color=ACCENT_LIGHT)
            sp2 = left.add_paragraph()
            sp2.paragraph_format.space_after = Pt(6)
            _run(sp2, vals.strip(), size=9, color=SIDEBAR_TEXT)

    # Education sidebar
    _sidebar_heading(left, "Образование")
    for line in sections.get("Образование и обучение", []):
        if not line.strip():
            continue
        ep = left.add_paragraph()
        ep.paragraph_format.space_after = Pt(4)
        if line.startswith("**"):
            _run(ep, _strip_md(line), size=9.5, bold=True, color=SIDEBAR_TEXT)
        else:
            _run(ep, line.strip(), size=9, color=SIDEBAR_MUTED)

    # Extra sidebar
    _sidebar_heading(left, "Дополнительно")
    for line in sections.get("Дополнительно", []):
        if line.startswith("- "):
            bp = left.add_paragraph()
            bp.paragraph_format.space_after = Pt(4)
            bp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            _run(bp, "▸ ", size=9, color=ACCENT_LIGHT)
            _run(bp, _strip_md(line[2:]), size=9, color=SIDEBAR_TEXT)

    # --- Main column ---
    rp = right.add_paragraph()
    rp.paragraph_format.space_before = Pt(24)
    rp.paragraph_format.space_after = Pt(4)
    _run(rp, name, size=26, bold=True, color=BODY_TEXT)
    rp2 = right.add_paragraph()
    rp2.paragraph_format.space_after = Pt(6)
    _run(rp2, tagline, size=12, color=ACCENT)
    accent_bar = right.add_paragraph()
    accent_bar.paragraph_format.space_after = Pt(16)
    _run(accent_bar, "█" * 3 + "  Python · AI · Telegram · Automation  " + "█" * 3, size=8, color=ACCENT_LIGHT)

    # Summary
    _main_heading(right, "Summary")
    for line in sections.get("Summary", []):
        if line.strip():
            sp = right.add_paragraph()
            sp.paragraph_format.space_after = Pt(8)
            sp.paragraph_format.line_spacing = 1.15
            _run(sp, _strip_md(line), size=10.5, color=BODY_TEXT)

    # Value prop
    _main_heading(right, "Чем полезен заказчику")
    for line in sections.get("Чем полезен заказчику", []):
        if line.startswith("- "):
            bp = right.add_paragraph()
            bp.paragraph_format.space_after = Pt(6)
            bp.paragraph_format.left_indent = Cm(0.3)
            _run(bp, "▸ ", size=10, bold=True, color=ACCENT)
            content = line[2:]
            parts = re.split(r"(\*\*.+?\*\*)", content)
            for part in parts:
                if part.startswith("**") and part.endswith("**"):
                    _run(bp, part[2:-2], size=10.5, bold=True, color=BODY_TEXT)
                elif part:
                    _run(bp, part, size=10.5, color=BODY_TEXT)

    # Experience
    _main_heading(right, "Опыт и проекты")
    exp_lines = sections.get("Опыт и проекты", [])
    i = 0
    while i < len(exp_lines):
        line = exp_lines[i]
        if line.startswith("### "):
            gp = right.add_paragraph()
            gp.paragraph_format.space_before = Pt(12)
            gp.paragraph_format.space_after = Pt(8)
            _run(gp, _strip_md(line[4:]), size=10.5, bold=True, color=BODY_MUTED)
            i += 1
            continue
        if line.startswith("**") and not line.startswith("—"):
            title = _strip_md(line)
            stack = ""
            bullets: list[str] = []
            link_text = link_url = None
            i += 1
            while i < len(exp_lines):
                nxt = exp_lines[i]
                if nxt.startswith("### ") or (nxt.startswith("**") and not nxt.startswith("—")):
                    break
                if nxt.startswith("**Сертификаты"):
                    break
                if not stack and nxt.strip() and not nxt.startswith("—") and not nxt.startswith("→"):
                    stack = nxt.strip()
                    i += 1
                    continue
                if nxt.startswith("—"):
                    bullets.append(_strip_md(nxt.lstrip("— ").strip()))
                    i += 1
                    continue
                if nxt.startswith("→"):
                    link_text, link_url = _parse_link(nxt.lstrip("→ ").strip())
                    i += 1
                    continue
                if not nxt.strip():
                    i += 1
                    continue
                break

            tp = right.add_paragraph()
            tp.paragraph_format.space_before = Pt(6)
            tp.paragraph_format.space_after = Pt(2)
            _run(tp, title, size=11.5, bold=True, color=BODY_TEXT)
            if stack:
                st = right.add_paragraph()
                st.paragraph_format.space_after = Pt(4)
                _run(st, stack, size=9, italic=True, color=ACCENT, font=MONO)
            for b in bullets:
                bp = right.add_paragraph()
                bp.paragraph_format.space_after = Pt(3)
                bp.paragraph_format.left_indent = Cm(0.4)
                _run(bp, "• ", size=10, color=ACCENT)
                _run(bp, b, size=10, color=BODY_TEXT)
            if link_url:
                lp = right.add_paragraph()
                lp.paragraph_format.space_after = Pt(10)
                _add_hyperlink(lp, link_url, link_text or link_url, size=9)
            continue
        if line.startswith("**Сертификаты"):
            cp = right.add_paragraph()
            cp.paragraph_format.space_before = Pt(6)
            cp.paragraph_format.space_after = Pt(12)
            _run(cp, _strip_md(line), size=10, color=BODY_MUTED)
            i += 1
            continue
        i += 1

    doc.save(out_path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert resume.md to styled DOCX")
    parser.add_argument(
        "-i", "--input", default="resume.md", help="Input markdown file"
    )
    parser.add_argument(
        "-o", "--output", default="resume.docx", help="Output Word file"
    )
    args = parser.parse_args(argv)
    md_path = Path(args.input)
    out_path = Path(args.output)
    if not md_path.exists():
        raise SystemExit(f"File not found: {md_path}")
    build_docx(md_path, out_path)
    print(out_path.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
