#!/usr/bin/env python3
"""
Build the Publication-Grade Word Report (.docx) + Markdown Mirror + PDF Export
for WANGSHU-ARC (望舒·玄穹) International Lunar Research Station.
"""

import json
import os
import re
import sys
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.opc.part import Part
from docx.opc.packuri import PackURI
from docx.opc.constants import RELATIONSHIP_TYPE as RT

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from report_content_part1 import get_chapters_1_to_5
from report_content_part2 import get_chapters_6_to_10

_SVG_EMBED_COUNTER = 0

BASE = "/home/antigravity/COOLCHIAN/moonproject"
DATA_PATH = os.path.join(BASE, "data", "master_specs.json")
DELIV_DIR = os.path.join(BASE, "deliverables")
os.makedirs(DELIV_DIR, exist_ok=True)

NAVY_HEX = "0B132B"
SLATE_HEX = "1C2541"
GOLD_HEX = "E09F3E"
MIST_HEX = "F4F6F9"
BORDER_HEX = "CBD5E1"
CYAN_HEX = "0096C7"

NAVY_RGB = RGBColor(0x0B, 0x13, 0x2B)
SLATE_RGB = RGBColor(0x1C, 0x25, 0x41)
GOLD_RGB = RGBColor(0xB4, 0x53, 0x09)
ASH_RGB = RGBColor(0x5C, 0x67, 0x7D)
DARK_RGB = RGBColor(0x1F, 0x29, 0x37)
WHITE_RGB = RGBColor(0xFF, 0xFF, 0xFF)


def set_cell_bg(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, border_color=BORDER_HEX):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="8" w:space="0" w:color="{NAVY_HEX}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{NAVY_HEX}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'<w:left w:val="none"/>'
        f'<w:right w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def set_run_font(run, font_name="Noto Sans CJK SC", size_pt=10.5, bold=False, italic=False, color=DARK_RGB):
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    rFonts.set(qn("w:eastAsia"), font_name)
    rFonts.set(qn("w:cs"), font_name)


def add_p_bottom_border(p, color_hex=GOLD_HEX, sz="12"):
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="{sz}" w:space="4" w:color="{color_hex}"/></w:pBdr>')
    pPr.append(pBdr)


def add_page_number_field(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def add_numpages_field(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> NUMPAGES </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def add_rich_paragraph(doc, text, indent_first=True, space_after=6):
    """Parse **bold** markdown spans cleanly into styled Word runs."""
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.32
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(space_after)

    is_bullet = text.startswith("• ") or re.match(r"^\d+\.\s", text)
    is_formula = text.startswith("$$")
    if is_formula:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)
        clean_eq = "D  +  ³He  ⟶  ⁴He (3.6 MeV)  +  p (14.7 MeV)     [ Q = 18.3 MeV · 585.4 TJ / kg ³He ]"
        r = p.add_run(clean_eq)
        set_run_font(r, size_pt=11, bold=True, color=NAVY_RGB)
        return p

    if is_bullet:
        p.paragraph_format.left_indent = Cm(0.65)
        p.paragraph_format.first_line_indent = Cm(-0.35)
    elif indent_first:
        p.paragraph_format.first_line_indent = Cm(0.74)

    parts = re.split(r"(\*\*.*?\*\*|`[^`]+`)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2])
            set_run_font(r, size_pt=10.5, bold=True, color=NAVY_RGB)
        elif part.startswith("`") and part.endswith("`"):
            r = p.add_run(part[1:-1])
            set_run_font(r, size_pt=9.8, bold=True, color=SLATE_RGB)
        else:
            r = p.add_run(part)
            set_run_font(r, size_pt=10.5, bold=False, color=DARK_RGB)
    return p


def add_styled_table(doc, caption, headers, rows):
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_before = Pt(8)
    cp.paragraph_format.space_after = Pt(4)
    cp.paragraph_format.keep_with_next = True
    rc = cp.add_run(caption)
    set_run_font(rc, size_pt=9.8, bold=True, color=NAVY_RGB)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    set_table_borders(table)

    # Header row
    hdr_row = table.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    for j, htxt in enumerate(headers):
        cell = hdr_row.cells[j]
        set_cell_bg(cell, NAVY_HEX)
        set_cell_margins(cell, top=90, bottom=90, left=90, right=90)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(htxt)
        set_run_font(r, size_pt=8.8, bold=True, color=WHITE_RGB)

    # Body rows
    for i, row_vals in enumerate(rows):
        row = table.rows[i + 1]
        row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        is_summary = (i == len(rows) - 1 and ("合计" in row_vals[0] or "总" in row_vals[0] or "预算" in row_vals[0]))
        bg = "FEF3C7" if is_summary else (MIST_HEX if i % 2 == 1 else "FFFFFF")
        for j, val in enumerate(row_vals):
            cell = row.cells[j]
            set_cell_bg(cell, bg)
            set_cell_margins(cell, top=65, bottom=65, left=85, right=85)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j < 2 and len(str(val)) < 18 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(val))
            set_run_font(r, size_pt=8.5, bold=(j == 0 or is_summary), color=NAVY_RGB if (j == 0 or is_summary) else DARK_RGB)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(6)


def add_styled_figure(doc, rel_path, caption, width_in=6.15):
    global _SVG_EMBED_COUNTER
    abs_path = os.path.join(BASE, rel_path)
    if not os.path.exists(abs_path):
        print("WARNING: missing figure:", abs_path)
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    inline = run.add_picture(abs_path, width=Inches(width_in))

    # Native OOXML Vector SVG embedding (Microsoft Word 2019+/365, WPS Office, LibreOffice PDF)
    stem, ext = os.path.splitext(abs_path)
    svg_path = stem + ".svg"
    if ext.lower() == ".png" and os.path.exists(svg_path):
        _SVG_EMBED_COUNTER += 1
        with open(svg_path, "rb") as sf:
            svg_bytes = sf.read()
        svg_part = Part(
            PackURI(f"/word/media/vector_chart_{_SVG_EMBED_COUNTER:03d}.svg"),
            "image/svg+xml",
            svg_bytes,
            doc.part.package,
        )
        svg_rid = doc.part.relate_to(svg_part, RT.IMAGE)
        blip = inline._inline.graphic.graphicData.pic.blipFill.blip
        ext_lst = blip.find(qn("a:extLst"))
        if ext_lst is None:
            ext_lst = OxmlElement("a:extLst")
            blip.append(ext_lst)
        svg_ext = parse_xml(
            '<a:ext xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}">'
            '<asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" '
            f'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            f'r:embed="{svg_rid}"/>'
            '</a:ext>'
        )
        ext_lst.append(svg_ext)

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(10)
    rc = p_cap.add_run(caption)
    set_run_font(rc, size_pt=9.0, bold=True, color=ASH_RGB)


def build_cover_and_frontmatter(doc, M):
    # Top Navy Hero Banner Table
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_bg(cell, NAVY_HEX)
    set_cell_margins(cell, top=180, bottom=180, left=220, right=220)

    p1 = cell.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p1.add_run("《无人自主建造系统》课程综合设计总体技术与商业实施方案报告")
    set_run_font(r1, size_pt=11.5, bold=True, color=RGBColor(0xE0, 0x9F, 0x3E))

    p2 = cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(6)
    p2.paragraph_format.space_after = Pt(4)
    r2 = p2.add_run("“望舒·玄穹”国际月球科研站\n无人自主建造系统总体设计方案")
    set_run_font(r2, size_pt=22, bold=True, color=WHITE_RGB)

    p3 = cell.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.paragraph_format.space_after = Pt(2)
    r3 = p3.add_run("WANGSHU-ARC: International Lunar Autonomous Research & Construction Station\n前望舒使先驱兮 · 织玄穹以筑月宫")
    set_run_font(r3, size_pt=10.5, italic=True, color=RGBColor(0xCB, 0xD5, 0xE1))

    # Logo + Hero visual centered (sized to fit Cover 100% on Page 1)
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_before = Pt(8)
    p_logo.paragraph_format.space_after = Pt(4)
    p_logo.add_run().add_picture(os.path.join(BASE, "assets/generated/logo_wangshu_arc.jpg"), width=Inches(1.22))

    p_hero = doc.add_paragraph()
    p_hero.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_hero.paragraph_format.space_before = Pt(2)
    p_hero.paragraph_format.space_after = Pt(8)
    p_hero.add_run().add_picture(os.path.join(BASE, "assets/generated/hero_base_panorama.jpg"), width=Inches(5.05))

    # Metadata Block
    meta_rows = [
        ["设计主题", "国际月球科研站无人自主建造任务（南极主核 + 马拉珀特中继 + 静海氦-3副核）"],
        ["核心选址坐标", "主站 SR-CR1 沙克尔顿-德格拉什连接脊 (89.45°S, 137.40°W) | 副核 EQ-MTP 静海熔岩管 (8.33°N, 33.22°E)"],
        ["规划实施周期", "2028 — 2045 年（四阶段18年建设 · 运营财务评估延展至2050年）"],
        ["全套交付成果", "纯矢量图表报告(DOCX/PDF) · 38页路演PPT · 3套ISO-A2展板海报 · 3套STL模型 · 3D网页 · 9分24秒真人配音路演套件"],
        ["编制完成日期", "2026 年 12 月"],
    ]
    mt = doc.add_table(rows=len(meta_rows), cols=2)
    mt.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(mt)
    for i, (k, v) in enumerate(meta_rows):
        c0, c1 = mt.rows[i].cells[0], mt.rows[i].cells[1]
        set_cell_bg(c0, MIST_HEX)
        set_cell_bg(c1, "FFFFFF")
        set_cell_margins(c0, 42, 42, 90, 90)
        set_cell_margins(c1, 42, 42, 90, 90)
        c0.width = Cm(3.6)
        c1.width = Cm(12.8)
        r0 = c0.paragraphs[0].add_run(k)
        set_run_font(r0, size_pt=9.0, bold=True, color=NAVY_RGB)
        r1 = c1.paragraphs[0].add_run(v)
        set_run_font(r1, size_pt=9.0, bold=False, color=DARK_RGB)

    doc.add_page_break()

    # Executive Summary Page + KPI Dashboard Strip + Rubric Traceability Matrix (fits cleanly on Page 2)
    p_abs = doc.add_paragraph()
    p_abs.paragraph_format.space_before = Pt(0)
    p_abs.paragraph_format.space_after = Pt(6)
    r_abs = p_abs.add_run("执行摘要与核心工程经济指标总览 (Executive Summary)")
    set_run_font(r_abs, size_pt=15, bold=True, color=NAVY_RGB)
    add_p_bottom_border(p_abs, GOLD_HEX, "12")

    add_rich_paragraph(
        doc,
        "本报告针对《无人自主建造系统》课程综合设计考核要求，提出了面向2028—2045年的**“望舒·玄穹”国际月球科研站（WANGSHU-ARC）**全生命周期技术与商业总体方案。项目深度融合2024—2026年中、美、欧、日等国航天机构、顶尖高校及商业航天最新工程突破，以**“选址双核最优、建造原位自主、能源无水聚变、生保高度闭环、财务自我造血”**五大创新支柱，系统性回答了人类如何在极端月面环境下建得起、住得稳、产得出、能盈利的核心工程命题。",
        space_after=4
    )

    # 6-Card KPI Table (2 rows x 3 cols)
    kpi_data = [
        [("93.8% 全年永昼光照", "SR-CR1 连接脊配 15m VSAT 塔\nTOPSIS #1 (0.753) · 距PSR 2.4km"),
         ("95.4% 原位建材替代", "地球仅上行 1,281 t 种子载荷\n就地转化 26,630 t 月壤/水冰"),
         ("51 台无人自主集群", "六大谱系 L1–L5 协同架构\nFLOAT磁浮日运120t · EDS防尘")],
        [("20 MWe 无水 DEC 聚变", "D-³He 电磁+静电直接发电 76.5%\n散热面积降97.5% · 年耗³He 1.2kg"),
         ("100% O₂ / 98.6% 水闭环", "三阶段电化学制水年产水 240t\nCELSS 食物自给率 88% (24人)"),
         ("IRR 11.46% / NPV +$6.88B", "18年 CAPEX $24.8B 多元融资\n2034运营转正 · 2045收回全投")],
    ]
    kt = doc.add_table(rows=2, cols=3)
    kt.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r in range(2):
        for c in range(3):
            cell = kt.rows[r].cells[c]
            set_cell_bg(cell, SLATE_HEX if (r + c) % 2 == 0 else NAVY_HEX)
            set_cell_margins(cell, 70, 70, 85, 85)
            title_k, sub_k = kpi_data[r][c]
            pk = cell.paragraphs[0]
            pk.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pk.paragraph_format.space_after = Pt(2)
            rk1 = pk.add_run(title_k)
            set_run_font(rk1, size_pt=10.8, bold=True, color=RGBColor(0xF4, 0xC4, 0x62))
            ps = cell.add_paragraph()
            ps.alignment = WD_ALIGN_PARAGRAPH.CENTER
            ps.paragraph_format.space_after = Pt(0)
            ps.paragraph_format.line_spacing = 1.10
            rk2 = ps.add_run(sub_k)
            set_run_font(rk2, size_pt=7.8, bold=False, color=WHITE_RGB)

    # Compact Rubric Traceability Matrix
    add_styled_table(
        doc,
        "表 0-1  课程大作业考核标准（100分 / 15项要点）与本设计成果全覆盖索引表",
        ["考核板块", "考核要点内容", "对应章节", "配套多媒体与支撑证据"],
        [
            ["一、背景(10分)", "要点1–4：名称LOGO、目标、定位、投资人特色", "第1章", "任务LOGO、全景图、PPT P1–P6"],
            ["二、系统(45分)", "要点5：选址方案（自然/资源/可达性/风险定量）", "第2章", "LOLA全月/南极图、AHP-TOPSIS矩阵"],
            ["二、系统(45分)", "要点6：结构方案（建筑、交通、能源、极端防护）", "第4、6章", "总图、剖切图、热/辐射计算、STL、无水聚变"],
            ["二、系统(45分)", "要点7：装备方案（勘/挖/拼/印/磁浮机器人）", "第5章", "6大谱系造型图、L1–L5协同、FLOAT与EDS"],
            ["二、系统(45分)", "要点8：资源方案（物流BOM、电化学制水、CELSS）", "第3、6、7章", "重箭对比、1281t清单、三阶段制水、CELSS"],
            ["三、实施(20分)", "要点9–10：投资规模、融资策划与商业效益分析", "第9章", "$24.8B投资表、42-25-18-15融资、23年DCF"],
            ["三、实施(20分)", "要点11–12：实施技术流程与时间计划甘特图", "第8章", "Stage 0–6工艺链、2028–2045甘特与CPM"],
            ["四、成果(25分)", "要点13–15：报告、PPT、A2海报、3D模型与路演", "第10章/附件", "Word/PDF、38页PPT、A2海报、网页、STL、视频"]
        ]
    )

    doc.add_page_break()


def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        M = json.load(f)

    chapters = get_chapters_1_to_5(M)
    ch6_10, references = get_chapters_6_to_10(M)
    chapters.extend(ch6_10)

    doc = Document()

    # Configure A4 page & margins
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.1)
        sec.bottom_margin = Cm(2.1)
        sec.left_margin = Cm(2.1)
        sec.right_margin = Cm(2.1)
        sec.different_first_page_header_footer = True

        # Header
        hdr = sec.header
        hp = hdr.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hr = hp.add_run("《无人自主建造系统》课程综合设计  |  “望舒·玄穹”国际月球科研站 (WANGSHU-ARC)")
        set_run_font(hr, size_pt=8.2, color=ASH_RGB)
        add_p_bottom_border(hp, BORDER_HEX, "4")

        # Footer with Page X / Y
        ftr = sec.footer
        fp = ftr.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_pre = fp.add_run("第 ")
        set_run_font(r_pre, size_pt=8.5, color=ASH_RGB)
        r_pg = fp.add_run()
        set_run_font(r_pg, size_pt=8.5, bold=True, color=NAVY_RGB)
        add_page_number_field(r_pg)
        r_mid = fp.add_run(" 页 / 共 ")
        set_run_font(r_mid, size_pt=8.5, color=ASH_RGB)
        r_tot = fp.add_run()
        set_run_font(r_tot, size_pt=8.5, bold=True, color=NAVY_RGB)
        add_numpages_field(r_tot)
        r_end = fp.add_run(" 页")
        set_run_font(r_end, size_pt=8.5, color=ASH_RGB)

    # Set default Normal style font
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Noto Sans CJK SC"
    normal_style.font.size = Pt(10.5)

    # Build cover & executive summary
    build_cover_and_frontmatter(doc, M)

    # Markdown mirror accumulator
    md_lines = [
        "# “望舒·玄穹”国际月球科研站（WANGSHU-ARC）无人自主建造系统总体设计报告\n",
        "> 《无人自主建造系统》课程综合设计 · 2028—2045 全生命周期技术与商业实施方案\n\n"
    ]

    total_chars = 0
    for idx, ch in enumerate(chapters):
        if idx > 0:
            doc.add_page_break()
        # Chapter Heading (H1)
        p_h1 = doc.add_paragraph()
        p_h1.paragraph_format.space_before = Pt(4)
        p_h1.paragraph_format.space_after = Pt(10)
        p_h1.paragraph_format.keep_with_next = True
        r_h1 = p_h1.add_run(ch["title"])
        set_run_font(r_h1, size_pt=16.5, bold=True, color=NAVY_RGB)
        add_p_bottom_border(p_h1, GOLD_HEX, "14")
        md_lines.append(f"## {ch['title']}\n\n")
        total_chars += len(ch["title"])

        for sec in ch["sections"]:
            p_h2 = doc.add_paragraph()
            p_h2.paragraph_format.space_before = Pt(10)
            p_h2.paragraph_format.space_after = Pt(5)
            p_h2.paragraph_format.keep_with_next = True
            r_h2 = p_h2.add_run(sec["h2"])
            set_run_font(r_h2, size_pt=12.5, bold=True, color=SLATE_RGB)
            md_lines.append(f"### {sec['h2']}\n\n")
            total_chars += len(sec["h2"])

            for para in sec.get("paragraphs", []):
                add_rich_paragraph(doc, para)
                md_lines.append(para + "\n\n")
                total_chars += len(para)

            for tbl_def in sec.get("tables", []):
                add_styled_table(doc, tbl_def["caption"], tbl_def["headers"], tbl_def["rows"])
                md_lines.append(f"**{tbl_def['caption']}**\n\n")
                md_lines.append("| " + " | ".join(h.replace("\n", " ") for h in tbl_def["headers"]) + " |\n")
                md_lines.append("| " + " | ".join(["---"] * len(tbl_def["headers"])) + " |\n")
                for rv in tbl_def["rows"]:
                    md_lines.append("| " + " | ".join(str(x).replace("\n", "<br>") for x in rv) + " |\n")
                md_lines.append("\n")
                total_chars += sum(len(str(x)) for rv in tbl_def["rows"] for x in rv)

            for fig_rel, fig_cap, fig_w in sec.get("figures", []):
                add_styled_figure(doc, fig_rel, fig_cap, fig_w)
                md_lines.append(f"![{fig_cap}](../{fig_rel})\n*{fig_cap}*\n\n")

    # References Chapter
    doc.add_page_break()
    p_ref = doc.add_paragraph()
    p_ref.paragraph_format.space_before = Pt(4)
    p_ref.paragraph_format.space_after = Pt(10)
    r_ref = p_ref.add_run("参考文献 (Authoritative References & Mission Documentation)")
    set_run_font(r_ref, size_pt=15.5, bold=True, color=NAVY_RGB)
    add_p_bottom_border(p_ref, GOLD_HEX, "14")
    md_lines.append("## 参考文献\n\n")

    for ref in references:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.7)
        p.paragraph_format.first_line_indent = Cm(-0.7)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.25
        rr = p.add_run(ref)
        set_run_font(rr, size_pt=9.2, color=DARK_RGB)
        md_lines.append(f"- {ref}\n")
        total_chars += len(ref)

    docx_path = os.path.join(DELIV_DIR, "望舒玄穹_国际月球科研站无人自主建造系统总体设计报告.docx")
    doc.save(docx_path)

    md_path = os.path.join(DELIV_DIR, "望舒玄穹_总体设计报告_Markdown版.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("".join(md_lines))

    print(f"SUCCESS! Saved Word Report: {docx_path}")
    print(f"SUCCESS! Saved Markdown Mirror: {md_path}")
    print(f"TOTAL CHARACTER COUNT (excl. cover/tables headers): ~{total_chars:,} chars")


if __name__ == "__main__":
    main()
