#!/usr/bin/env python3
"""
Build the 38-Slide Executive & Technical Pitch Deck (.pptx) with Full Timed Presenter Notes
for WANGSHU-ARC (望舒·玄穹) International Lunar Research Station.
Widescreen 16:9 (13.333" x 7.5"), cohesive Deep Space Navy / Solar Gold / Titanium Mist aerospace aesthetic.
"""

import json
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

BASE = "/home/antigravity/COOLCHIAN/moonproject"
DATA_PATH = os.path.join(BASE, "data", "master_specs.json")
DELIV_DIR = os.path.join(BASE, "deliverables")
os.makedirs(DELIV_DIR, exist_ok=True)

with open(DATA_PATH, "r", encoding="utf-8") as f:
    M = json.load(f)

FONT_ZH = "Noto Sans CJK SC"

# Brand Palette
C_NAVY = RGBColor(0x0B, 0x13, 0x2B)
C_SLATE = RGBColor(0x1C, 0x25, 0x41)
C_STEEL = RGBColor(0x3A, 0x50, 0x6B)
C_BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
C_CARD = RGBColor(0xFF, 0xFF, 0xFF)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_GOLD = RGBColor(0xE0, 0x9F, 0x3E)
C_GOLD_DARK = RGBColor(0xB4, 0x53, 0x09)
C_CYAN = RGBColor(0x00, 0x96, 0xC7)
C_CORAL = RGBColor(0xD6, 0x49, 0x33)
C_EMERALD = RGBColor(0x2A, 0x9D, 0x8F)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_MIST = RGBColor(0xE2, 0xE8, 0xF0)
C_ASH = RGBColor(0x5C, 0x67, 0x7D)
C_TEXT = RGBColor(0x1E, 0x29, 0x3B)

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_rgb, line_rgb=None, line_pt=0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_rgb
    if line_rgb is not None and line_pt > 0:
        sh.line.color.rgb = line_rgb
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    if rounded:
        sh.adjustments[0] = 0.06
    return sh


def add_text(slide, x, y, w, h, text, size=14, bold=False, color=C_TEXT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.2):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(3)
        r = p.add_run()
        r.text = line
        r.font.name = FONT_ZH
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def add_bullets(slide, x, y, w, h, items, size=13, color=C_TEXT, accent=C_GOLD, line_spacing=1.22):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_after = Pt(6)
        if "：" in item or ":" in item:
            sep = "：" if "：" in item else ":"
            head, body = item.split(sep, 1)
            r0 = p.add_run()
            r0.text = "▸ "
            r0.font.name = FONT_ZH
            r0.font.size = Pt(size)
            r0.font.bold = True
            r0.font.color.rgb = accent

            r1 = p.add_run()
            r1.text = head + sep
            r1.font.name = FONT_ZH
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = C_NAVY if color == C_TEXT else C_WHITE

            r2 = p.add_run()
            r2.text = body
            r2.font.name = FONT_ZH
            r2.font.size = Pt(size)
            r2.font.bold = False
            r2.font.color.rgb = color
        else:
            r0 = p.add_run()
            r0.text = "▸ " + item
            r0.font.name = FONT_ZH
            r0.font.size = Pt(size)
            r0.font.color.rgb = color
    return tb


def add_img_fit(slide, rel_path, x, y, max_w, max_h, border_rgb=None):
    """Add image scaled cleanly to preserve aspect ratio inside (x, y, max_w, max_h) box."""
    abs_path = os.path.join(BASE, rel_path)
    with Image.open(abs_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = max_w / max_h
    if ratio > box_ratio:
        w = max_w
        h = max_w / ratio
    else:
        h = max_h
        w = max_h * ratio
    px = x + (max_w - w) / 2.0
    py = y + (max_h - h) / 2.0
    if border_rgb is not None:
        add_rect(slide, px - 0.04, py - 0.04, w + 0.08, h + 0.08, C_WHITE, line_rgb=border_rgb, line_pt=1.0)
    slide.shapes.add_picture(abs_path, Inches(px), Inches(py), width=Inches(w), height=Inches(h))
    return px, py, w, h


def add_header_footer(slide, section_tag, title, page_num, total_pages=38, dark=False):
    if not dark:
        set_bg(slide, C_BG_LIGHT)
        # Top thin navy accent strip
        add_rect(slide, 0, 0, 13.333, 0.08, C_NAVY)
        add_rect(slide, 0, 0.08, 3.2, 0.04, C_GOLD)
        # Eyebrow tag
        add_text(slide, 0.55, 0.22, 6.5, 0.3, section_tag.upper(), size=9.5, bold=True, color=C_GOLD_DARK)
        # Slide Title
        add_text(slide, 0.55, 0.46, 11.4, 0.58, title, size=22, bold=True, color=C_NAVY)
        # Subtle divider line
        add_rect(slide, 0.55, 1.08, 12.23, 0.02, C_BORDER)
        # Footer
        add_rect(slide, 0.55, 7.08, 12.23, 0.015, C_BORDER)
        add_text(slide, 0.55, 7.12, 9.0, 0.3, "《无人自主建造系统》课程综合设计  |  “望舒·玄穹”国际月球科研站 (WANGSHU-ARC)", size=8.5, color=C_ASH)
        add_text(slide, 11.4, 7.12, 1.4, 0.3, f"{page_num:02d} / {total_pages}", size=9.0, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT)
    else:
        set_bg(slide, C_NAVY)
        add_rect(slide, 0, 0, 13.333, 0.07, C_GOLD)
        add_text(slide, 0.55, 7.10, 9.0, 0.3, "WANGSHU-ARC · INTERNATIONAL LUNAR RESEARCH STATION", size=8.5, color=C_ASH)
        add_text(slide, 11.4, 7.10, 1.4, 0.3, f"{page_num:02d} / {total_pages}", size=9.0, bold=True, color=C_GOLD, align=PP_ALIGN.RIGHT)


def set_notes(slide, note_text):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = note_text


def add_kpi_card(slide, x, y, w, h, val, label, sub, accent=C_GOLD, dark=False):
    bg = C_SLATE if dark else C_CARD
    border = None if dark else C_BORDER
    add_rect(slide, x, y, w, h, bg, line_rgb=border, line_pt=1.0 if border else 0, rounded=True)
    add_rect(slide, x, y + 0.08, 0.07, h - 0.16, accent)
    add_text(slide, x + 0.18, y + 0.10, w - 0.25, 0.45, val, size=22, bold=True, color=accent if dark else C_NAVY)
    add_text(slide, x + 0.18, y + 0.56, w - 0.25, 0.30, label, size=11, bold=True, color=C_WHITE if dark else C_SLATE)
    add_text(slide, x + 0.18, y + 0.86, w - 0.25, h - 0.92, sub, size=9.2, color=C_MIST if dark else C_ASH, line_spacing=1.15)


def add_table_styled(slide, x, y, w, h, headers, rows, font_size=9.5):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    for j, htxt in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_ZH
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for i, rvals in enumerate(rows):
        is_last = (i == len(rows) - 1 and ("合计" in str(rvals[0]) or "总计" in str(rvals[0]) or "#1" in str(rvals[0])))
        bg = RGBColor(0xFE, 0xF3, 0xC7) if is_last else (RGBColor(0xF1, 0xF5, 0xF9) if i % 2 == 1 else C_WHITE)
        for j, val in enumerate(rvals):
            cell = tbl.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if j == 0 or len(str(val)) <= 12 else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_ZH
            r.font.size = Pt(font_size - 0.5)
            r.font.bold = (j == 0 or is_last)
            r.font.color.rgb = C_NAVY if (j == 0 or is_last) else C_TEXT
    return tbl_shape


def add_section_divider(prs, part_num, title, subtitle, bg_img_rel, page_num, note):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "", "", page_num, dark=True)
    # Right side framed hero visual
    add_img_fit(slide, bg_img_rel, 5.55, 0.75, 7.35, 5.95, border_rgb=C_GOLD)
    # Left narrative block
    add_rect(slide, 0.65, 1.55, 1.35, 0.36, C_GOLD, rounded=True)
    add_text(slide, 0.65, 1.57, 1.35, 0.32, f"PART {part_num:02d}", size=11, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
    add_text(slide, 0.65, 2.15, 4.65, 1.9, title, size=31, bold=True, color=C_WHITE, line_spacing=1.18)
    add_rect(slide, 0.65, 4.25, 2.2, 0.06, C_CYAN)
    add_text(slide, 0.65, 4.55, 4.6, 1.8, subtitle, size=13.5, color=C_MIST, line_spacing=1.35)
    set_notes(slide, note)
    return slide


def build_deck():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]
    pg = 0

    def new_slide(tag, title, note, dark=False):
        nonlocal pg
        pg += 1
        s = prs.slides.add_slide(blank)
        add_header_footer(s, tag, title, pg, 38, dark=dark)
        set_notes(s, note)
        return s

    # ================= SLIDE 1: COVER HERO =================
    pg += 1
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, C_NAVY)
    add_rect(s1, 0, 0, 13.333, 0.10, C_GOLD)
    # Right panorama panel
    add_img_fit(s1, "assets/generated/hero_base_panorama.jpg", 5.65, 0.45, 7.30, 6.55, border_rgb=C_GOLD)
    # Logo top-left
    add_img_fit(s1, "assets/generated/logo_wangshu_arc.jpg", 0.65, 0.55, 1.45, 1.45)
    add_text(s1, 2.25, 0.72, 3.2, 0.4, "WANGSHU-ARC", size=16, bold=True, color=C_GOLD)
    add_text(s1, 2.25, 1.12, 3.2, 0.6, "《无人自主建造系统》\n课程综合设计路演汇报", size=11, color=C_MIST)
    add_text(s1, 0.65, 2.35, 4.85, 1.6, "“望舒·玄穹”\n国际月球科研站", size=38, bold=True, color=C_WHITE, line_spacing=1.15)
    add_text(s1, 0.65, 4.10, 4.85, 0.75, "无人自主建造系统总体技术与商业实施方案\n前望舒使先驱兮 · 织玄穹以筑月宫", size=13.5, bold=True, color=C_GOLD, line_spacing=1.35)
    add_rect(s1, 0.65, 5.05, 4.4, 0.03, C_CYAN)
    add_text(s1, 0.65, 5.25, 4.8, 1.5,
             "• 选址构型：南极 SR-CR1 主核 + 马拉珀特中继 + 静海氦-3副核\n"
             "• 实施周期：2028 — 2045 (四阶段18年建设 · 23年财务评估)\n"
             "• 核心指标：95.4% ISRU 替代 | 20MWe 无水聚变 | IRR 11.46%\n"
             "• 汇报日期：2026年12月",
             size=10.5, color=C_MIST, line_spacing=1.35)
    set_notes(s1, "【0:00–0:20】各位评委老师、投资人大家好！今天我带来的课程综合设计作品是“望舒·玄穹”国际月球科研站（WANGSHU-ARC）无人自主建造系统总体方案。我们将围绕“技术方案可行、商业模式盈利”的双重标准，在9分半钟内为您全景呈现人类如何在月球南极建得起、住得稳、产得出、能赚钱。")

    # ================= SLIDE 2: CHALLENGE & PARADIGM SHIFT =================
    s = new_slide("PART 01 · 项目背景", "时代命题：从“旗帜与脚印”迈向“常驻与智造”的三大工程壁垒",
                  "【0:20–0:45】当前全球探月已步入ILRS与Artemis常驻建站新纪元，但传统方案面临天价运费、极端环境与2.6秒通信时延三大瓶颈。望舒·玄穹通过四大核心范式跃迁系统破局。")
    cards = [
        ("壁垒一：天价地月运载", "$183,000 / kg", "传统一次性重型火箭运费高企，若全从地球搬运建材，中型基地发射费将突破千亿美元。", C_CORAL,
         "破局：CZ-9R/Starship可复用重箭 + 95.4% 原位月壤/水冰替代，总运费压至 $6.25B"),
        ("壁垒二：极端复合环境", "+120℃ ~ -230℃", "高真空、1/6g低重力、致死太阳质子辐射、微陨石撞击及强静电锋利月尘五重耦合威胁。", C_GOLD,
         "破局：2.8m 榫卯烧结月壤双壳穹顶 + EDS静电防尘 + 零水工质 DEC 直接发电聚变"),
        ("壁垒三：地月时延与运维", "2.6 s 双向时延", "38万公里光速延迟令实时遥操作失效，传统基地“纯财政烧钱”更难维系长期运转。", C_CYAN,
         "破局：L1–L5 无人集群自主建造 + 推进剂/量子级³He五大商业引擎，IRR 达 11.46%"),
    ]
    for i, (h, num, desc, col, sol) in enumerate(cards):
        cx = 0.55 + i * 4.18
        add_rect(s, cx, 1.35, 3.92, 5.4, C_CARD, line_rgb=C_BORDER, line_pt=1.0, rounded=True)
        add_rect(s, cx, 1.35, 3.92, 0.10, col)
        add_text(s, cx + 0.22, 1.62, 3.5, 0.42, h, size=14.5, bold=True, color=C_NAVY)
        add_text(s, cx + 0.22, 2.15, 3.5, 0.65, num, size=24, bold=True, color=col)
        add_text(s, cx + 0.22, 2.90, 3.5, 1.35, desc, size=11.5, color=C_ASH, line_spacing=1.3)
        add_rect(s, cx + 0.18, 4.45, 3.56, 2.05, C_NAVY, rounded=True)
        add_text(s, cx + 0.32, 4.62, 3.28, 1.75, sol, size=11.5, bold=True, color=C_WHITE, line_spacing=1.35)

    # ================= SLIDE 3: NAME & LOGO CREATIVITY =================
    s = new_slide("PART 01 · 品牌与识别", "命名寓意与任务徽标（LOGO）创意解读",
                  "【0:45–1:10】项目命名“望舒·玄穹”取自《楚辞》月神御者望舒与月壤玄武岩穹庐之意；LOGO由深空靛蓝基底、琥珀金新月、榫卯测地穹顶、地月轨道环与冰青色聚变星芒精密融合。")
    add_img_fit(s, "assets/generated/logo_wangshu_arc.jpg", 0.65, 1.35, 4.75, 4.75, border_rgb=C_GOLD)
    add_text(s, 0.65, 6.22, 4.75, 0.65, "“前望舒使先驱兮 · 织玄穹以筑月宫”\nWANGSHU-ARC Mission Patch", size=11.5, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)

    add_rect(s, 5.75, 1.35, 7.0, 2.05, C_NAVY, rounded=True)
    add_text(s, 6.0, 1.50, 6.5, 0.38, "一、中英文命名内涵", size=14, bold=True, color=C_GOLD)
    add_bullets(s, 6.0, 1.92, 6.5, 1.4, [
        "望舒 (WANGSHU)：《离骚》月神御者，象征重型火箭物流先驱与 FLOAT 磁浮运输体系",
        "玄穹 (ARC)：月海玄武岩烧结穹顶建筑，英文兼寓拱穹 (Arch)、方舟 (Ark) 与自主科研建造"
    ], size=11.5, color=C_MIST, accent=C_CYAN)

    add_rect(s, 5.75, 3.60, 7.0, 3.25, C_CARD, line_rgb=C_BORDER, line_pt=1.0, rounded=True)
    add_text(s, 6.0, 3.76, 6.5, 0.38, "二、LOGO 四大视觉符号解构", size=14, bold=True, color=C_NAVY)
    add_bullets(s, 6.0, 4.22, 6.5, 2.55, [
        "琥珀金新月怀抱：代表月球本体与南极永昼高脊充沛太阳能，托举人类地外家园",
        "金色测地多面穹顶：提炼自“玄穹”中式榫卯烧结砖悬链拱结构，彰显东方营造美学",
        "钛银三维轨道环：象征地月转移轨道（TLI）与南极—静海双核亚轨道货运航线",
        "天顶冰青四角星芒：双关南极 PSR 珍贵水冰资源与 D-³He 可控核聚变能源灯塔"
    ], size=11.2, color=C_TEXT, accent=C_GOLD)

    # ================= SLIDE 4: MISSION GOALS (2028-2045) =================
    s = new_slide("PART 01 · 任务目标", "总体建设目标：2028—2045 四阶段渐进演进蓝图",
                  "【1:10–1:35】基地遵循“无人先行、由小到大、双核联动”路线，用18年分四阶段从0人无人着陆坪稳步建成32人常驻、24.4MWe供能、ISRU替代率达96.5%的双核月球工业与科研城。")
    add_table_styled(
        s, 0.55, 1.32, 12.23, 3.85,
        ["建设阶段", "周期", "常驻规模", "地球上行 / ISRU建材", "装机功率", "核心工程标志目标"],
        [
            ["第一阶段 · 先驱基建", "2028–2031", "0人 (全无人)", "36 t / 180 t (83.3%)", "0.16 MWe", "5cm语义测绘、烧结Ø80m着陆坪LP-1、马拉珀特激光中继塔"],
            ["第二阶段 · 自主建造", "2032–2035", "8人轮换", "245 t / 2,850 t (92.1%)", "1.00 MWe", "1.5km FLOAT磁浮轨、无人砌筑2座双壳穹顶、液氢制水站与首舱CELSS"],
            ["第三阶段 · 商业扩展", "2036–2040", "20人常驻", "420 t / 7,400 t (94.6%)", "3.60 MWe", "6.8km FLOAT通达PSR冰矿、年产240t水/210t推进剂、MRE冶炼投产"],
            ["第四阶段 · 双核聚变", "2041–2045", "32人 (峰40)", "580 t / 16,200 t (96.5%)", "24.4 MWe", "静海熔岩管氦-3副核（年产22kg）、20MWe无水DEC聚变站并网"],
            ["全周期总计", "18年建设", "最高40人", "1,281 t / 26,630 t (95.4%)", "24.4 MWe", "总CAPEX $24.8B · 运营现金流2034转正 · 2045收回全投"]
        ], font_size=10.0
    )
    add_kpi_card(s, 0.55, 5.42, 2.92, 1.45, "95.4%", "综合原位资源替代率", "节省超93%地球运力开支", C_GOLD, dark=True)
    add_kpi_card(s, 3.65, 5.42, 2.92, 1.45, "51 台", "六大谱系无人建造群", "L1–L5 集群自治施工", C_CYAN, dark=True)
    add_kpi_card(s, 6.75, 5.42, 2.92, 1.45, "24.4 MWe", "多能互补直流微网", "含 20MWe 无水 DEC 聚变", C_CORAL, dark=True)
    add_kpi_card(s, 9.85, 5.42, 2.93, 1.45, "双核联动", "南极主核 + 静海副核", "水冰永昼 × 高钛氦-3互补", C_EMERALD, dark=True)

    # ================= SLIDE 5: 5 FUNCTIONAL POSITIONINGS =================
    s = new_slide("PART 01 · 功能定位", "五大核心功能定位：科研筑基、工业赋能、商业反哺",
                  "【1:35–1:55】望舒·玄穹绝非单一纯科研哨所，而是集深空科研、月面工厂、推进剂母港、战略氦-3供给与太空文旅教育于一体的综合性月面经济体。")
    funcs = [
        ("01", "国际前沿科学实验平台", "承接全球月基射电天文、1/6g 生命科学、原始水冰冷阱钻探与深空材料付费托管载荷。", C_NAVY),
        ("02", "原位智造月面工厂 (ISRU)", "依托熔融月壤电解（MRE）与榫卯烧结窑，就地量产月壤砖、Fe/Ti/Si 合金及维修备件。", C_STEEL),
        ("03", "地月推进剂补给母港", "利用 PSR 采冰电解年产 210 t LOX/LH₂，轨道售价 $450/kg（地球运价1/8），服务登火任务。", C_CYAN),
        ("04", "量子与聚变级 ³He 供应中心", "静海副核年产 22 kg 高纯 ³He，自用 1.2 kg、外销 20.8 kg 满足全球超导量子制冷刚需。", C_GOLD),
        ("05", "高端太空文旅与数字孪生教育", "开放实时月面数字孪生漫游、机械臂科普遥操作、特种生物制药及高净值短期驻月体验。", C_EMERALD),
    ]
    for i, (num, title, desc, col) in enumerate(funcs):
        row = i // 3
        col_i = i % 3
        if row == 0:
            cx, cy, cw = 0.55 + col_i * 4.18, 1.38, 3.92
        else:
            cx, cy, cw = 2.60 + col_i * 4.30, 4.25, 4.05
        add_rect(s, cx, cy, cw, 2.55, C_CARD, line_rgb=C_BORDER, line_pt=1.0, rounded=True)
        add_rect(s, cx + 0.22, cy + 0.22, 0.55, 0.42, col, rounded=True)
        add_text(s, cx + 0.22, cy + 0.24, 0.55, 0.36, num, size=13, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
        add_text(s, cx + 0.90, cy + 0.24, cw - 1.1, 0.42, title, size=14, bold=True, color=C_NAVY)
        add_text(s, cx + 0.22, cy + 0.85, cw - 0.44, 1.50, desc, size=11.5, color=C_TEXT, line_spacing=1.35)

    # ================= SLIDE 6: INVESTOR USP =================
    s = new_slide("PART 01 · 投资人亮点", "为何投资“望舒·玄穹”？四大不可替代商业与工程护城河",
                  "【1:55–2:15】面对投资人最关心的成本与回报问题，我们用四大硬核护城河作答：十倍级降本、双核地质套利、三段阶梯变现、以及核裂变兜底的抗风险架构。")
    usps = [
        ("护城河 1：十倍级极致降本", "$24.8B 总投资", "95.4% 原位建材替代 + 可复用重箭联运，18年总投资不到国际空间站的1/6，财政可承受度极高。", C_CORAL),
        ("护城河 2：双核地质套利创新", "永昼水冰 × 4倍³He", "打破南极高地缺氦-3僵局，创新联动静海高钛熔岩管副核，一举拿下水、光、核燃料三大资源高地。", C_GOLD),
        ("护城河 3：阶梯式刚需现金流", "IRR 11.46% / +$6.88B", "先赚轨边推进剂与载荷托管钱，再吃量子制冷级 ³He ($15M-$20M/kg) 爆发红利，2045收回全投。", C_EMERALD),
        ("护城河 4：风险解耦与技术外溢", "4.5–7× 宏观乘数", "三期 2.4MWe 裂变堆独立兜底盈利，无惧聚变延期；无人矿山、无水发电与闭环制水技术同步反哺地球。", C_CYAN),
    ]
    for i, (t, kpi, d, col) in enumerate(usps):
        cx = 0.55 + (i % 2) * 6.25
        cy = 1.40 + (i // 2) * 2.75
        add_rect(s, cx, cy, 5.95, 2.48, C_NAVY if i % 2 == 0 else C_CARD, line_rgb=col, line_pt=1.8, rounded=True)
        dark_card = (i % 2 == 0)
        add_text(s, cx + 0.25, cy + 0.20, 3.15, 0.38, t, size=13.5, bold=True, color=col if dark_card else C_NAVY)
        add_text(s, cx + 3.25, cy + 0.20, 2.48, 0.38, kpi, size=13.0, bold=True, color=C_GOLD if dark_card else col, align=PP_ALIGN.RIGHT)
        add_rect(s, cx + 0.25, cy + 0.68, 5.45, 0.02, col)
        add_text(s, cx + 0.25, cy + 0.85, 5.45, 1.45, d, size=11.8, color=C_MIST if dark_card else C_TEXT, line_spacing=1.35)

    # ================= SLIDE 7: SECTION DIVIDER PART 2 =================
    pg += 1
    add_section_divider(prs, 2, "全月地形测绘与\n多准则科学选址",
                        "基于 NASA LRO LOLA 实测全球高程数据\n提出“南极主核 + 马拉珀特中继 + 静海副核”双核架构\n以 AHP-TOPSIS 定量锁定帕累托最优站址",
                        "assets/official/lola_south_pole_elevation.jpg", pg,
                        "【2:15–2:25】接下来进入第二部分：系统方案之全月地形测绘与多准则定量选址。")

    # ================= SLIDE 8: GLOBAL TOPOGRAPHY & DUAL NODE =================
    s = new_slide("PART 02 · 全月测绘与选址", "全月 LRO LOLA 实测地形全图与“双核联动”资源互补战略",
                  "【2:25–2:50】这是基于NASA LRO LOLA实测数据重构的全月地形图。我们洞察到月球资源存在极区水冰永昼与赤道月海高钛氦-3的天然错位，因此首创南极SR-CR1主核联动静海EQ-MTP熔岩管副核的双核空间布局。")
    add_img_fit(s, "assets/charts/fig01_lunar_global_topography.png", 0.50, 1.22, 8.75, 5.65, border_rgb=C_BORDER)
    add_rect(s, 9.45, 1.22, 3.35, 5.65, C_NAVY, rounded=True)
    add_text(s, 9.68, 1.42, 2.9, 0.4, "行星地质学核心洞察", size=14, bold=True, color=C_GOLD)
    add_bullets(s, 9.68, 1.92, 2.9, 4.75, [
        "南极主核 SR-CR1：全年光照 93.8%、紧邻沙克尔顿/德格拉什 PSR 水冰冷阱，最宜居住与制水",
        "马拉珀特中继 SR-MLT：海拔 +4.85 km，对地直连可视率 89%，构建全天候激光通信桥",
        "静海副核 EQ-MTP：TiO₂ 高达 7.8%、³He 丰度 21.5 ppb（南极4倍），且坐拥 2024《Nature Astronomy》证实的恒温 +17℃ 熔岩管洞穴",
        "亚轨道货运联运：月面飞跃器定期将 22 kg 高纯 ³He 运回南极聚变站与返地港"
    ], size=10.5, color=C_MIST, accent=C_CYAN, line_spacing=1.28)

    # ================= SLIDE 9: OFFICIAL NASA SOUTH POLE MAP =================
    s = new_slide("PART 02 · 南极实测地貌", "月球南极三维高程格局与永久阴影区（PSR）水冰分布特征",
                  "【2:50–3:10】聚焦月球南极：NASA LRO实测彩色编码高程图直观展现了沙克尔顿、德格拉什、马拉珀特山与卡比厄斯等30处地标。极低自转倾角造就了峰脊永昼与坑底-230℃水冰冷阱的绝佳相邻格局。")
    add_img_fit(s, "assets/official/lola_south_pole_elevation.jpg", 0.55, 1.25, 8.20, 5.55, border_rgb=C_BORDER)
    add_img_fit(s, "assets/official/lola_south_pole_illumination.jpg", 8.95, 1.25, 3.85, 2.65, border_rgb=C_BORDER)
    add_rect(s, 8.95, 4.10, 3.85, 2.70, C_CARD, line_rgb=C_BORDER, line_pt=1.0, rounded=True)
    add_text(s, 9.12, 4.22, 3.55, 0.35, "南极极地独特工程红利", size=12.5, bold=True, color=C_NAVY)
    add_bullets(s, 9.12, 4.62, 3.55, 2.05, [
        "1.54° 极小轴倾角：高脊近乎永昼，大幅削减极夜储能质量",
        "冷热比邻仅数公里：2.4 km 即可抵达 -230℃ 含冰微冷阱",
        "数据权威溯源：NASA LRO LOLA 100亿次激光测高 + 嫦娥七号南极靶区"
    ], size=10.2, color=C_TEXT, accent=C_GOLD)

    # ================= SLIDE 10: POLAR DEM, PROFILE & VSAT ILLUMINATION =================
    s = new_slide("PART 02 · 定量地形与光照", "80°S–90°S LOLA 极地高程、地形剖面与 15m 光伏塔永昼增益",
                  "【3:10–3:30】我们将LOLA实测高程投影至南极极方位网格，并提取连接脊纵剖面：SR-CR1位于海拔+1.98km缓坡台地，两侧直临德格拉什与沙克尔顿PSR，架设15米垂直光伏塔后全年光照率高达93.8%，最长月夜仅4.8天。")
    add_img_fit(s, "assets/charts/fig02_south_pole_site_selection.png", 0.50, 1.20, 12.33, 5.75, border_rgb=C_BORDER)

    # ================= SLIDE 11: AHP-TOPSIS QUANTITATIVE RANKING =================
    s = new_slide("PART 02 · 多准则选址决策", "六大候选场址 AHP-TOPSIS 定量评估与帕累托最优结论",
                  "【3:30–3:50】通过七维AHP-TOPSIS定量决策（一致性比率CR=0.024严格通过），SR-CR1连接脊以0.753相对贴近度夺魁担纲主基地，SR-MLT担纲通信中继，EQ-MTP凭满分的恒温洞穴与氦-3优势担纲四期工业副核。")
    add_img_fit(s, "assets/charts/fig03_ahp_topsis_radar.png", 0.50, 1.20, 12.33, 4.75, border_rgb=C_BORDER)
    add_rect(s, 0.55, 6.08, 12.23, 0.85, C_NAVY, rounded=True)
    add_text(s, 0.78, 6.18, 11.8, 0.65,
             "★ 选址决策结论：主基地 SR-CR1（89.45°S, 137.4°W，光照 93.8%，坡度 4.8°，距冷阱 2.4 km，Ci=0.7533）  |  中继站 SR-MLT（对地直连 89%）  |  四期副核 EQ-MTP（静海熔岩管，³He 21.5 ppb，管内恒温 +17℃）",
             size=11.0, bold=True, color=C_GOLD, valign=MSO_ANCHOR.MIDDLE)

    # ================= SLIDE 12: SECTION DIVIDER PART 3 =================
    pg += 1
    add_section_divider(prs, 3, "地月重型运输物流与\n前期物资预算规划",
                        "构建 CZ-10 / CZ-9R 可复用主力 + 国际商业联运谱系\n以 1,281 吨高价值“种子载荷”撬动 26,630 吨原位基建\n全周期物流总经费严控 62.5 亿美元",
                        "assets/generated/heavy_lift_landing_pad.jpg", pg,
                        "【3:50–3:58】第三部分，我们解析前期如何把关键物资高效、经济地运上月球。")

    # ================= SLIDE 13: ROCKETS & DELTA-V =================
    s = new_slide("PART 03 · 运载火箭能力谱系", "地月 Δv 动力学约束与 2028–2045 可复用重型火箭联运规划",
                  "【3:58–4:20】从近地轨道软着陆月表净需5.90 km/s速度增量。对比显示，采用长征九号可复用型（单价$3,816-$5,227/kg）并结合商业超重型联运，相比传统一次性SLS运价直降97%以上。")
    add_img_fit(s, "assets/charts/fig04_cislunar_logistics_budget.png", 0.50, 1.20, 12.33, 5.15, border_rgb=C_BORDER)
    add_rect(s, 0.55, 6.42, 12.23, 0.55, C_SLATE, rounded=True)
    add_text(s, 0.75, 6.46, 11.8, 0.45,
             "地月轨道 Δv 预算：地球→LEO 9.30 km/s  |  LEO→TLI 3.15 km/s  |  TLI→LLO 0.88 km/s  |  LLO→月面着陆 1.87 km/s  (LEO至月表净总计 5.90 km/s)",
             size=10.5, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # ================= SLIDE 14: PAYLOAD MANIFEST BOM =================
    s = new_slide("PART 03 · 物资清单与预算", "四阶段 1,281 吨地球上行物资清单（BOM）与“种子杠杆”逻辑",
                  "【4:20–4:42】第一阶段仅用36吨先驱机器人与光伏锚点率先烧结着陆坪；第二阶段精准投送12吨液氢引子（撬动108吨水）与轻量化Kevlar充气内胆，让数千吨厚重外壳全部就地取材，18年总运费仅62.5亿美元。")
    add_table_styled(
        s, 0.55, 1.28, 12.23, 4.30,
        ["上行物资大类", "一期 (28-31)", "二期 (32-35)", "三期 (36-40)", "四期 (41-45)", "18年合计", "核心代表装备与种子策略"],
        [
            ["机器人与施工装备", "11.5 t", "42.0 t", "65.0 t", "92.0 t", "210.5 t", "51台建造群、FLOAT柔性轨卷材、3台100t/h ³He采掘车"],
            ["能源与储能系统", "8.5 t", "48.0 t", "85.0 t", "185.0 t", "326.5 t", "15m VSAT光伏塔、2.4MWe裂变堆、20MWe无水DEC聚变机芯"],
            ["气密内胆与精装", "3.0 t", "68.0 t", "112.0 t", "115.0 t", "298.0 t", "Kevlar充气囊(单舱仅9.5t)、气凝胶毡、Suitport、声光内装"],
            ["ISRU制水与冶炼", "5.5 t", "45.0 t", "86.0 t", "110.0 t", "246.5 t", "12t初期LH₂引子、钛铁矿还原炉、MRE电解槽、PSR采冰站"],
            ["通信导航与超算", "4.0 t", "12.0 t", "22.0 t", "28.0 t", "66.0 t", "马拉珀特激光中继塔、5G-NTN蜂窝、月面边缘数字孪生超算"],
            ["生保农业与备件", "3.5 t", "30.0 t", "50.0 t", "50.0 t", "133.5 t", "WPA/UPA/BPA闭环水机、气雾培架、全光谱LED与医疗急救舱"],
            ["总计 / 物流预算", "36t ($0.58B)", "245t ($1.38B)", "420t ($1.95B)", "580t ($2.34B)", "1,281t ($6.25B)", "撬动 26,630 t 原位建材 · 平均到岸单价 $4,879/kg"]
        ], font_size=9.5
    )
    add_kpi_card(s, 0.55, 5.75, 3.85, 1.18, "45 发次", "全周期发射总次数", "CZ-10 + CZ-9R + 国际商业混编", C_CYAN)
    add_kpi_card(s, 4.74, 5.75, 3.85, 1.18, "1 : 20.8", "原位质量放大杠杆", "每上行1吨载荷转化20.8吨原位资源", C_GOLD)
    add_kpi_card(s, 8.93, 5.75, 3.85, 1.18, "省 93%+", "发射成本节约幅度", "较全地球直运方案省超千亿美元", C_EMERALD)

    # ================= SLIDE 15: SINTERED LANDING PAD =================
    s = new_slide("PART 03 · 航天港口基建", "抗羽流烧结着陆坪 LP-1 与 8m 抛物面防爆护堤",
                  "【4:42–4:58】重型火箭着陆的羽流会将月尘加速至每秒数公里喷砂毁伤基地。我们在一期优先采用微波烧结六边形互锁坪面与3D打印8米抛物面护堤，将溅射动能削减96%以上。")
    add_img_fit(s, "assets/generated/heavy_lift_landing_pad.jpg", 0.55, 1.28, 8.15, 5.55, border_rgb=C_BORDER)
    add_rect(s, 8.95, 1.28, 3.82, 5.55, C_CARD, line_rgb=C_BORDER, line_pt=1.0, rounded=True)
    add_text(s, 9.18, 1.48, 3.4, 0.42, "航天港三大工程创新", size=14.5, bold=True, color=C_NAVY)
    add_bullets(s, 9.18, 2.02, 3.4, 4.55, [
        "六边形榫卯烧结板：厚 35 cm、抗压 >50 MPa，模块拼缝自动吸收羽流 2,000℃ 瞬间热冲击膨胀不开裂",
        "8m 抛物面防爆护堤：由玄熔3D打印车原位逐层烧结，将水平喷射碎石向上偏转 60° 安全泄放",
        "1.5 km 安全隔离带：布设于主站区正西低丘后方，并设 LP-2 备份救生坪保障 72h 紧急撤离",
        "自动化装卸对接：坪缘直连 FLOAT 磁浮轨，重型货箱落地即由吊臂转运，全程零扬尘"
    ], size=10.8, color=C_TEXT, accent=C_CORAL, line_spacing=1.32)

    # ================= SLIDE 16: SECTION DIVIDER PART 4 =================
    pg += 1
    add_section_divider(prs, 4, "功能建筑主体设计\n极端防护与室内精装",
                        "3.0km×2.2km 城市级总平面规划\n首创“2.8m榫卯月壤砖 + 气凝胶 + Kevlar充气囊”双壳复式穹顶\n热控、辐射、结构力学严密校核与五大机电管网集成",
                        "assets/generated/habitat_cutaway_interior.jpg", pg,
                        "【4:58–5:06】第四部分深入月球基地的核心建筑本体设计、极端环境防护计算以及舱内精装与机电管网。")

    # ================= SLIDE 17: MASTER SITE PLAN =================
    s = new_slide("PART 04 · 基地总平面规划", "主站区（SR-CR1）3.0 km × 2.2 km 工程总平面布置图",
                  "【5:06–5:28】这是主站区总平面图：西部1.5公里外为抗羽流着陆港，中央为六星花瓣互联居住科研群，北部高脊为2MW垂直光伏阵，东北1.15公里外为核裂变与无水聚变隔离区，东南以FLOAT磁浮轨直贯ISRU工厂与PSR水冰矿区。")
    add_img_fit(s, "assets/charts/fig05_base_master_plan_2d.png", 0.50, 1.18, 12.33, 5.78, border_rgb=C_BORDER)

    # ================= SLIDE 18: DOUBLE-SHELL ARCHITECTURE =================
    s = new_slide("PART 04 · 核心建筑结构创新", "“玄穹”双壳复式穹顶：刚柔并济攻克真空内压与脆性砌体矛盾",
                  "【5:28–5:52】针对月壤耐压不抗拉与舱内常压张力的矛盾，我们融合华科丁烈云团队经天舟八号验证的榫卯月壤砖与充气内胆，独创三层解耦结构：内胆承压气密、气凝胶绝热减震、外层2.8米榫卯悬链拱抗辐射抗撞击。")
    add_img_fit(s, "assets/generated/habitat_cutaway_interior.jpg", 0.55, 1.25, 7.65, 5.55, border_rgb=C_BORDER)
    layers = [
        ("最外层：2.8m 中式榫卯烧结月壤砖穹顶", "抗压 58 MPa（普通红砖3倍+，神舟21号太空暴露一年验证完好）；悬链纯受压曲面承担辐射、微陨石与温差冲击。", C_NAVY),
        ("中间层：120mm 真空气凝胶 + MLI 隔热毯", "月面真空导热系数仅 0.015 W/(m·K)；柔性解耦砖壳月震/热变形，保护内胆零应力集中。", C_GOLD),
        ("最内层：12mm Kevlar-Vectran 充气气密囊", "折叠运抵月表3小时充气成型（Ø12m×9.2m三层）；独承 101.3 kPa 舱压（SF=55.3×），内衬 50mm HDPE 慢化中子。", C_CYAN),
    ]
    for i, (lt, ld, col) in enumerate(layers):
        cy = 1.30 + i * 1.88
        add_rect(s, 8.45, cy, 4.35, 1.70, C_CARD, line_rgb=col, line_pt=1.8, rounded=True)
        add_rect(s, 8.45, cy, 0.10, 1.70, col)
        add_text(s, 8.68, cy + 0.12, 3.98, 0.36, lt, size=11.8, bold=True, color=C_NAVY)
        add_text(s, 8.68, cy + 0.52, 3.98, 1.12, ld, size=10.0, color=C_TEXT, line_spacing=1.25)

    # ================= SLIDE 19: MORTISE-TENON ROBOTIC MASONRY =================
    s = new_slide("PART 04 · 建造工艺细节", "无粘结剂原位微波烧结制砖与六足机器人精准榫卯干砌工艺",
                  "【5:52–6:10】无需一滴地球水泥与粘结剂！通过1120℃聚光/微波液相烧结预制燕尾榫卯砖，由6台玄蛛六足机器人激光导引六扇区并行干砌，定位精度±1.5毫米，顶面八边形抗剪键抵御5.5级月震。")
    add_img_fit(s, "assets/generated/mortise_tenon_brick_assembly.jpg", 0.55, 1.25, 8.05, 5.55, border_rgb=C_BORDER)
    add_rect(s, 8.85, 1.25, 3.92, 5.55, C_NAVY, rounded=True)
    add_text(s, 9.08, 1.45, 3.48, 0.4, "东方榫卯 × 无人建造", size=14.5, bold=True, color=C_GOLD)
    add_bullets(s, 9.08, 2.00, 3.48, 4.6, [
        "零水零胶烧结：筛选 <1mm 玄武岩月壤，太阳聚光+2.45GHz 微波 1120℃ 烧结，单窑日产 180 块",
        "六自由度自锁几何：燕尾榫防水平拉开 + 顶部八边形抗剪键防月震错层（附实体可打印 STL 模型）",
        "机器视觉+超声全检：每块砖自动测距(±0.5mm)与超声强度筛分，次品粉碎回炉零废料",
        "六扇区并行砌筑：6台玄蛛六足力控装配，120天即可无人封顶一座 Ø17.6m 巨型穹顶"
    ], size=10.6, color=C_MIST, accent=C_CYAN, line_spacing=1.32)

    # ================= SLIDE 20: EXTREME ENV QUANTITATIVE VERIFICATION =================
    s = new_slide("PART 04 · 极端环境定量校核", "极端温差热波衰减、空间辐射屏蔽与结构安全裕度定量计算",
                  "【6:10–6:32】三大硬核物理校核证明方案万无一失：第一，月壤趋肤深度仅0.099米，2.8米砖壳配气凝胶让舱内恒温21±0.4℃，热损仅3.85kW；第二，546 g/cm²面密度将GCR压至28.9mSv/年、SPE压至0.17mSv；第三，结构安全系数全面超标。")
    add_img_fit(s, "assets/charts/fig06_habitat_structural_thermal_fem.png", 0.48, 1.18, 12.37, 4.70, border_rgb=C_BORDER)
    add_kpi_card(s, 0.55, 5.98, 2.92, 0.98, "21.0 ± 0.4℃", "舱内恒温控制 (热损3.85kW)", "300℃外部温差衰减 10⁻¹² 倍", C_CORAL)
    add_kpi_card(s, 3.65, 5.98, 2.92, 0.98, "28.9 mSv/yr", "舱内年 GCR 辐射剂量", "远低于 50 mSv/yr 职业红线", C_GOLD)
    add_kpi_card(s, 6.75, 5.98, 2.92, 0.98, "0.17 mSv", "极端 SPE 太阳风暴剂量", "强质子事件近乎 100% 屏蔽", C_EMERALD)
    add_kpi_card(s, 9.85, 5.98, 2.93, 0.98, "SF > 55×", "内胆承压与悬链拱余量", "抗 0.05g 月震与高速微陨石", C_CYAN)

    # ================= SLIDE 21: INTERIOR ARCHITECTURE & HUMAN FACTORS =================
    s = new_slide("PART 04 · 内部精装与人因工程", "Ø12m 三层栖息舱内部洁污分层装修与心理健康人因设计",
                  "【6:32–6:52】舱内绝非冰冷铁罐！单人净居住容积高达107.5立方米，底层布置无尘Suitport气闸与机电中枢，中层采用42分贝仿木吸声内饰、24小时昼夜节律光与抗骨流失离心健身舱，顶层则是绿意盎然的生态科研氧吧。")
    decks = [
        ("Deck 3 (+6.4m) · 科研与亲生物氧吧", C_EMERALD, [
            "立体气雾培绿色种植墙 + 螺旋藻管阵，降低长期封闭心理焦虑 >40%",
            "月壤密闭手套箱分析台、1/6g 生命科学实验室与基地数字孪生指挥席",
            "顶部六边形光纤导光天窗，引入真实南极阳光自然照明"
        ]),
        ("Deck 2 (+3.2m) · 声光舒居与康养生活", C_GOLD, [
            "4间独立睡眠舱：阻燃仿桦木微孔吸声墙板，背景噪声 < 42 dB（远优于 ISS 65 dB）",
            "24h 昼夜节律动态 LED（2700K–6500K），精准稳控褪黑素克服南极永昼失眠",
            "短臂离心抗骨流失健身区、远程医疗急救舱、微雾节水卫浴（<2.5L/次）与地球8K社交餐厅"
        ]),
        ("Deck 1 (+0.0m) · 无尘气闸与机电中枢", C_CYAN, [
            "4套后入式航天服舱口 (Suitport) + EDS 静电除尘风幕，阻断 99% 锋利月尘入舱",
            "集约隔离 WPA/UPA/BPA 水循环机、400V DC 配电柜、72h 固态电池 UPS",
            "真空集便与超临界湿式氧化固废处理室，洁污彻底分离零异味"
        ]),
    ]
    for i, (dt, col, bullets) in enumerate(decks):
        cy = 1.28 + i * 1.88
        add_rect(s, 0.55, cy, 12.23, 1.70, C_CARD, line_rgb=C_BORDER, line_pt=1.0, rounded=True)
        add_rect(s, 0.55, cy, 3.45, 1.70, C_NAVY)
        add_rect(s, 0.55, cy, 0.10, 1.70, col)
        add_text(s, 0.78, cy + 0.45, 3.10, 0.85, dt, size=13, bold=True, color=col, line_spacing=1.25)
        add_bullets(s, 4.20, cy + 0.16, 8.40, 1.45, bullets, size=10.8, color=C_TEXT, accent=col, line_spacing=1.22)

    # ================= SLIDE 22: FLOOR PLAN & 5 MEP PIPELINES =================
    s = new_slide("PART 04 · 平面布局与机电管网", "三层圆形建筑平面与五大生命维持/机电管网（MEP/ECLSS）集成",
                  "【6:52–7:10】通过中央直径2.7米的双冗余竖向核心管井，将400V直流微网、三级闭环水网、气体风道、水-氨双回路热控以及排泄物零排放矿化五大管线模块化集约贯通三层，快插易维护。")
    add_img_fit(s, "assets/charts/fig07_habitat_interior_mep_blueprint.png", 0.45, 1.20, 12.43, 5.75, border_rgb=C_BORDER)

    # ================= SLIDE 23: SECTION DIVIDER PART 5 =================
    pg += 1
    add_section_divider(prs, 5, "无人自主建造装备谱系与\n群体智能协同架构",
                        "51 台六大谱系特种月面机器人流水线协同\n引入 NASA NIAC FLOAT 柔性磁浮无尘铁路（日运 120 吨）\nL1–L5 分层自治破解 2.6 s 时延 + 蓝幽灵号实测级 EDS 主动防尘",
                        "assets/generated/robot_fleet_lineup.jpg", pg,
                        "【7:10–7:18】第五部分展示本课程最核心的无人自主建造机器人装备谱系与群体智能协同系统。")

    # ================= SLIDE 24: 6-ROBOT FLEET SHOWCASE =================
    s = new_slide("PART 05 · 无人建造装备谱系", "六大核心无人建造机器人谱系（总计 51 台）本体与效能总览",
                  "【7:18–7:38】这就是我们设计的51台六大谱系装备：玄瞳巡检跳跃器、玄犁双滚筒零反力挖掘机、玄蛛六足拼装蛛、玄熔微波/聚光3D打印车、玄驭FLOAT无源磁浮车以及四期静海100吨/小时玄矿氦-3采掘车。")
    add_img_fit(s, "assets/generated/robot_fleet_lineup.jpg", 0.55, 1.22, 12.23, 3.25, border_rgb=C_BORDER)
    add_table_styled(
        s, 0.55, 4.58, 12.23, 2.38,
        ["代号", "装备名称", "前沿原型对标", "质量 / 功率", "自由度 / 编队", "核心月面建造功能"],
        [
            ["WS-S1", "玄瞳·巡检跳跃器", "ETH MoonWalker+嫦娥7", "85kg / 320W", "16DoF / ×8", "5cm LiDAR测绘、PSR跳跃探冰、超声质检"],
            ["WS-E2", "玄犁·双滚筒挖掘机", "NASA RASSOR / IPEx", "420kg / 1.8kW", "10DoF / ×6", "1/6g 零反力连续采掘、场地推平 (12 t/h)"],
            ["WS-A3", "玄蛛·六足拼装蛛", "华科月蛛+ATHLETE", "680kg / 2.4kW", "32DoF / ×6", "±1.5mm 榫卯砖干砌、管线接驳、桁架吊装"],
            ["WS-P4", "玄熔·双模3D打印车", "ICON Olympus+ESA", "1450kg / 18kW", "9DoF / ×4", "太阳聚光/微波着陆坪烧结、防爆护堤 (0.45m³/h)"],
            ["WS-F5", "玄驭·FLOAT磁浮车", "NASA JPL FLOAT", "120kg / 0W无源", "3DoF / ×24", "无轮无尘柔性磁浮重载转运 (日运力120t)"],
            ["WS-H6", "玄矿·氦-3采掘车", "Interlune 100t/h", "3800kg / 65kW", "12DoF / ×3", "静海高钛月壤连续筛分脱气提氦 (100 t/h)"]
        ], font_size=8.6
    )

    # ================= SLIDE 25: FLOAT LUNAR MAGLEV RAILWAY =================
    s = new_slide("PART 05 · 月面无尘交通动脉", "FLOAT 柔性磁浮无尘月球铁路：彻底根治月尘车轮磨蚀顽疾",
                  "【7:38–7:55】在锋利月尘环境下，轮式货车轴承极易磨蚀卡死。我们落地NASA NIAC二期前沿技术FLOAT：将三层超薄柔性磁浮膜直接铺在月壤上，24台无源无电池托盘静音悬浮滑行，日运120吨直通PSR矿区。")
    add_img_fit(s, "assets/generated/float_railway_logistics.jpg", 0.55, 1.25, 7.65, 5.50, border_rgb=C_BORDER)
    add_img_fit(s, "assets/official/nasa_jpl_float_railway.png", 8.45, 1.25, 4.35, 3.05, border_rgb=C_BORDER)
    add_rect(s, 8.45, 4.45, 4.35, 2.30, C_NAVY, rounded=True)
    add_text(s, 8.65, 4.58, 3.95, 0.35, "FLOAT 月轨三大工程奇效", size=12.5, bold=True, color=C_GOLD)
    add_bullets(s, 8.65, 4.98, 3.95, 1.65, [
        "零轮轴零扬尘：热解石墨抗磁悬浮 15 mm，寿命 >10年",
        "免道碴快铺设：如铺地毯展放于粗平月壤，每公里仅重 1.8 t",
        "无源托盘群控：轨旁铜定子线性驱动，全线日运力 120 吨"
    ], size=9.8, color=C_MIST, accent=C_CYAN)

    # ================= SLIDE 26: L1-L5 AUTONOMY & EDS DUST SHIELD =================
    s = new_slide("PART 05 · 群体智能与防尘", "L1–L5 五层群体自主协同架构与蓝幽灵号实测级 EDS 主动防尘",
                  "【7:55–8:12】面向2.6秒地月时延，L1到L5五层架构实现本地边缘超算任务拍卖、CADRE式去中心化Mesh抗断联协作，并全系装备2025年蓝幽灵号实测成功的NASA电动力学防尘盾EDS，3秒弹离95%以上静电月尘。")
    add_img_fit(s, "assets/charts/fig08_robot_swarm_architecture.png", 0.50, 1.22, 9.15, 5.65, border_rgb=C_BORDER)
    add_img_fit(s, "assets/official/nasa_ksc_eds_dust_shield.jpg", 9.85, 1.22, 2.95, 2.50, border_rgb=C_BORDER)
    add_rect(s, 9.85, 3.88, 2.95, 2.98, C_CARD, line_rgb=C_CORAL, line_pt=1.5, rounded=True)
    add_text(s, 10.02, 4.02, 2.65, 0.35, "2025 月面实战防尘验证", size=11.5, bold=True, color=C_CORAL)
    add_bullets(s, 10.02, 4.42, 2.65, 2.35, [
        "EDS 主动静电除尘：1–2kV 三相行波脉冲(<5W)，3秒清除 >95% 月尘",
        "真空固体润滑：MoS₂/WSe₂ 纳米膜替代液态油脂，耐受 -230℃",
        "双模补能续航：无线快充桩 + 标准化电池包机械臂快换"
    ], size=9.5, color=C_TEXT, accent=C_CORAL)

    # ================= SLIDE 27: ENERGY EVOLUTION =================
    s = new_slide("PART 06 · 兆瓦级能源体系", "能源三代演进：垂直光伏 VSAT → 核裂变 FSP → 20MWe 无水聚变",
                  "【8:12–8:28】能源方面，基地分三代阶梯平滑演进：前期利用南极93.8%永昼架设2MW垂直光伏塔，二三期引入2.4MW模块化空间核裂变堆筑牢全天候底荷，四期实现20MW D-³He可控核聚变能源跨越。")
    add_img_fit(s, "assets/charts/fig09_energy_evolution_and_fusion_dec.png", 0.50, 1.22, 12.33, 5.65, border_rgb=C_BORDER)

    # ================= SLIDE 28: D-He3 ANEUTRONIC FUSION DEC =================
    s = new_slide("PART 06 · 无水直接发电聚变", "抛弃“烧开水”！D-³He 脉冲 FRC + 静电直接能量转换（DEC）电站",
                  "【8:28–8:48】这是本方案最具前瞻性的技术创新：月球缺水且真空排热受T⁴律严酷制约，传统水蒸汽轮机需3.3万平方米散热器根本不可行！D-³He聚变96.5%能量为带电粒子，经脉冲FRC磁感应与静电直接减速发电，效率达76.5%、零水工质、散热面积锐减97.5%，20MW全年仅耗1.2公斤氦-3！")
    add_img_fit(s, "assets/generated/he3_fusion_dec_plant.jpg", 0.55, 1.25, 7.65, 5.50, border_rgb=C_BORDER)
    add_rect(s, 8.45, 1.25, 4.35, 5.50, C_NAVY, rounded=True)
    add_text(s, 8.68, 1.42, 3.9, 0.4, "D + ³He → ⁴He + p (18.3 MeV)", size=13.5, bold=True, color=C_GOLD)
    add_bullets(s, 8.68, 1.92, 3.9, 3.55, [
        "零水工质 · 零蒸汽轮机：摒弃朗肯烧开水路线，消除高压水管冻裂与涡轮磨损",
        "双级直接发电 (DEC 76.5%)：Helion 式脉冲 FRC 电磁感应回收 (80%) + 端部静电威尼斯百叶减速 (70%)",
        "散热面积骤降 97.5%：20 MWe 废热仅 6.14 MW，620K 高温散热翼仅需 833 m²（水蒸汽循环需 33,270 m²！）",
        "极致燃料能量密度：585.4 TJ/kg ³He，20 MWe 满发全年仅烧 1.20 kg 氦-3！"
    ], size=10.3, color=C_MIST, accent=C_CYAN, line_spacing=1.28)
    add_rect(s, 8.68, 5.65, 3.90, 0.88, C_SLATE, line_rgb=C_GOLD, line_pt=1.2, rounded=True)
    add_text(s, 8.80, 5.75, 3.66, 0.70, "安全兜底：三期 2.4 MWe 核裂变已足以支撑商业盈利，聚变为增量跨越无生存单点风险。", size=9.6, bold=True, color=C_GOLD)

    # ================= SLIDE 29: MARE TRANQUILLITATIS HE-3 OUTPOST =================
    s = new_slide("PART 06 · 静海双核工业副核", "静海熔岩管（EQ-MTP）自动化氦-3采掘前哨与天然洞穴庇护",
                  "【8:48–9:02】为获取高品位氦-3，四期我们在静海高钛玄武岩区建站：利用2024年《自然·天文学》证实的恒温+17℃天然熔岩管庇护舱体，3台百吨级采掘车结合Cold Capture技术年产22公斤高纯氦-3，满足自用并大量创汇。")
    add_img_fit(s, "assets/generated/mare_tranquillitatis_outpost.jpg", 0.55, 1.25, 8.05, 5.50, border_rgb=C_BORDER)
    add_rect(s, 8.85, 1.25, 3.92, 5.50, C_CARD, line_rgb=C_BORDER, line_pt=1.0, rounded=True)
    add_text(s, 9.08, 1.45, 3.5, 0.4, "静海副核关键产销指标", size=14, bold=True, color=C_NAVY)
    add_bullets(s, 9.08, 1.98, 3.5, 4.55, [
        "地质品位优势：TiO₂ 7.8 wt%、³He 达 21.5 ppb（南极高地 4 倍）",
        "天然洞穴红利：75m 深天窗下百米熔岩管，常年恒温 +17℃、零宇宙辐射",
        "规模化产线：3台玄矿车 × 100 t/h × 700℃ 脱气 + Interlune 级 99.95% 低温纯化",
        "战略产能分配：年产高纯 ³He 22.04 kg → 1.20 kg 供南极自用 + 20.84 kg 外销地球超导量子/聚变市场"
    ], size=10.6, color=C_TEXT, accent=C_GOLD, line_spacing=1.32)

    # ================= SLIDE 30: ELECTROCHEMICAL WATER ISRU =================
    s = new_slide("PART 07 · 电化学法制水站", "“三阶段梯级演进”月面电化学水资源与氧/金属原位生产站",
                  "【9:02–9:16】在持续运营与水资源自给方面，我们构建三阶段电化学制水体系：初期携带12吨液氢9倍杠杆还原钛铁矿产水108吨；中期接入中科院宁波材料所2024年突破的内源氢热还原（1吨月壤产水55kg）与MRE熔融电解；远期全面转入PSR采冰年产240吨水与210吨推进剂。")
    add_img_fit(s, "assets/charts/fig10_electrochemical_water_isru_flow.png", 0.48, 1.18, 8.65, 5.72, border_rgb=C_BORDER)
    add_img_fit(s, "assets/generated/water_isru_electrochemical_plant.jpg", 9.28, 1.18, 3.52, 2.75, border_rgb=C_BORDER)
    add_rect(s, 9.28, 4.10, 3.52, 2.80, C_NAVY, rounded=True)
    add_text(s, 9.46, 4.24, 3.16, 0.35, "关键化学计量突破", size=12, bold=True, color=C_GOLD)
    add_bullets(s, 9.46, 4.65, 3.16, 2.15, [
        "初期：1kg LH₂ 撬动 9kg H₂O (12t→108t)",
        "中期：中科院嫦娥五号实测路线，零地球氢产水 55 kg/t 月壤 + MRE 联产 110 t 金属",
        "远期：PSR 年产水 240t / 推进剂 210t"
    ], size=9.6, color=C_MIST, accent=C_CYAN)

    # ================= SLIDE 31: CELSS AGRICULTURE =================
    s = new_slide("PART 07 · 生态农业与自给自足", "“月宫-望舒”四元受控生态生保系统（CELSS）与粮食自给",
                  "【9:16–9:30】参考北航“月宫365”370天高闭合实验，我们建有444平方米立体气雾培主粮蔬果工厂、螺旋藻光生物反应器及黄粉虫秸秆蛋白转化单元，24人基地实现氧气100%、水98.6%、食物88%高闭环自给。")
    add_img_fit(s, "assets/charts/fig11_celss_closed_loop_sankey.png", 0.48, 1.20, 8.35, 5.65, border_rgb=C_BORDER)
    add_img_fit(s, "assets/generated/celss_lunar_greenhouse.jpg", 8.98, 1.20, 3.82, 3.15, border_rgb=C_BORDER)
    add_rect(s, 8.98, 4.50, 3.82, 2.35, C_CARD, line_rgb=C_EMERALD, line_pt=1.5, rounded=True)
    add_text(s, 9.16, 4.64, 3.48, 0.35, "24人常驻生态自给核心成效", size=12, bold=True, color=C_EMERALD)
    add_bullets(s, 9.16, 5.04, 3.48, 1.70, [
        "18.5 m²/人 立体气雾培：小麦/大豆/马铃薯/草莓日产鲜食 38 kg",
        "年地球干粮补给压降至仅 0.68 吨",
        "特设 20 m² 微生物改良月壤原位农田试验槽"
    ], size=9.6, color=C_TEXT, accent=C_EMERALD)

    # ================= SLIDE 32: DIGITAL TWIN & GOVERNANCE =================
    s = new_slide("PART 07 · 智慧运维与管理方针", "通导遥一体化、AI 数字孪生“黑灯运维”与国际治理机制",
                  "【补充精讲】持续运营依赖强大软实力：鹊桥-LunaNet融合网络提供厘米级PNT与10Gbps激光回传；AI预测性维护支持无人黑灯值守；理事会+商业SPV三层治理兼顾国际外交合作与市场化商业效率。")
    add_img_fit(s, "assets/generated/digital_twin_control_hub.jpg", 0.55, 1.25, 7.65, 5.50, border_rgb=C_BORDER)
    gov_items = [
        ("鹊桥-LunaNet 融合通导遥", "兼容国际标准，月面 5G-NTN 微蜂窝 + 马拉珀特 10 Gbps 激光主干 + 亚米级 Lunar PNT。", C_CYAN),
        ("AI 预测维护与黑灯无人值守", "提前 72h 预警机械/电解槽退化并自动3D打印备件；人员轮换空窗期 100% 无人续存。", C_GOLD),
        ("理事会 + SPV 国际商业治理", "主权机构共享科研机时，商业 SPV 独立运作推进剂、³He 与港口盈利，严守冷阱生态保护红线。", C_EMERALD),
    ]
    for i, (gt, gd, col) in enumerate(gov_items):
        cy = 1.32 + i * 1.85
        add_rect(s, 8.45, cy, 4.35, 1.65, C_CARD, line_rgb=col, line_pt=1.5, rounded=True)
        add_text(s, 8.65, cy + 0.14, 3.95, 0.35, gt, size=12.5, bold=True, color=C_NAVY)
        add_text(s, 8.65, cy + 0.54, 3.95, 1.0, gd, size=10.2, color=C_TEXT, line_spacing=1.28)

    # ================= SLIDE 33: STAGE 0-6 CONSTRUCTION TECH FLOW =================
    s = new_slide("PART 08 · 实施技术流程", "Stage 0–6 端到端无人自主建造工艺全流程与质量门控",
                  "【进入实施方案】在实施技术流程上，我们将施工严密拆解为七大工艺段：先轨道精测与着陆坪烧结，再部署光伏中继与FLOAT磁浮轨，继而制砖砌穹、管网联调与生态预培养，最终实现“人未到、粮先行、氧已满”。")
    add_img_fit(s, "assets/charts/fig12_construction_tech_workflow.png", 0.48, 1.22, 12.37, 5.65, border_rgb=C_BORDER)

    # ================= SLIDE 34: MASTER GANTT & CPM =================
    s = new_slide("PART 08 · 实施计划流程", "2028—2045 全生命周期实施计划甘特图与 Stage-Gate 关键路径",
                  "【时间坐标】甘特图清晰标示了18年间14项WBS核心任务与8项关键路径，并设立2031、2035、2038、2044四大不可逾越的Stage-Gate阶段门控验收与资金解锁节点，确保投资节奏与工程成果严格咬合。")
    add_img_fit(s, "assets/charts/fig13_master_gantt_roadmap.png", 0.48, 1.20, 12.37, 5.72, border_rgb=C_BORDER)

    # ================= SLIDE 35: CAPEX & FINANCING STRUCTURE =================
    s = new_slide("PART 09 · 投资规模与融资策划", "18 年 $24.8B CAPEX 精细核算与“42-25-18-15”多元融资体系",
                  "【投资与融资】全周期建设总投资严控在248亿美元（年均仅13.8亿美元），采用多边主权拨款42%、商业PPP联投25%、深空绿债与氦-3远期预售18%、以及产业基金/ABS/文旅众筹15%的四维混合融资，彻底打消单一财政压力。")
    add_table_styled(
        s, 0.55, 1.30, 7.25, 4.15,
        ["投资分项 ($B USD)", "一期", "二期", "三期", "四期", "合计", "占比"],
        [
            ["地月发射与着陆物流", "0.58", "1.38", "1.95", "2.34", "6.25", "25.2%"],
            ["气密舱精装与环控生保", "0.32", "1.98", "2.35", "2.20", "6.85", "27.6%"],
            ["无人建造与采矿机器人", "0.62", "1.25", "1.10", "1.15", "4.12", "16.6%"],
            ["光伏/核裂变/无水聚变", "0.38", "1.02", "1.08", "2.00", "4.48", "18.1%"],
            ["ISRU制水/通信/应急", "0.50", "1.17", "1.12", "0.31", "3.10", "12.5%"],
            ["总计 CAPEX ($B)", "2.40", "6.80", "7.60", "8.00", "24.80", "100%"]
        ], font_size=9.5
    )
    add_rect(s, 8.05, 1.30, 4.72, 5.55, C_NAVY, rounded=True)
    add_text(s, 8.30, 1.48, 4.25, 0.4, "四维灵活商业融资结构", size=14.5, bold=True, color=C_GOLD)
    fin_cards = [
        ("42% · $10.42B", "多边主权政府专项拨款", "覆蓋一二期先驱高风险基建与信用背书", C_CYAN),
        ("25% · $6.20B", "商业航天/能源/量子 PPP 联投", "企业出资换取港口泊位与资源采购折扣", C_GOLD),
        ("18% · $4.46B", "深空绿债与 ³He/LOX 远期预售", "复制 Interlune 5亿美元预购长单模式", C_EMERALD),
        ("15% · $3.72B", "产业基金、ABS 与文旅 IP 众筹", "三期现金流 REITs 回笼 + 全民科普版权", C_CORAL),
    ]
    for i, (fv, ft, fd, col) in enumerate(fin_cards):
        cy = 2.02 + i * 1.18
        add_rect(s, 8.28, cy, 4.26, 1.02, C_SLATE, line_rgb=col, line_pt=1.0, rounded=True)
        add_text(s, 8.42, cy + 0.08, 1.65, 0.34, fv, size=11.5, bold=True, color=col)
        add_text(s, 10.05, cy + 0.08, 2.40, 0.34, ft, size=10.0, bold=True, color=C_WHITE)
        add_text(s, 8.42, cy + 0.48, 4.00, 0.46, fd, size=9.2, color=C_MIST)
    add_kpi_card(s, 0.55, 5.65, 7.25, 1.20, "¥1,785.6 亿 ($24.8B) · 年均仅 $13.8 亿", "极具现实可行性的国际合建投资强度", "不到国际空间站总成本的 1/6，且随 M1–M4 门控分期注资", C_GOLD)

    # ================= SLIDE 36: REVENUE, NPV, IRR & SENSITIVITY =================
    s = new_slide("PART 09 · 商业效益与财务回报", "五大商业营收引擎、现金流回收期与五维敏感性抗压验证",
                  "【赚钱硬指标】23年DCF财务模型验证：基地2034年运营现金流转正、2045年收回全部248亿美元投资，净现值NPV达+68.8亿美元，内部收益率IRR达11.46%，且在运价超支或氦-3降价30%的极端压力测试下仍全部保持正收益！")
    add_img_fit(s, "assets/charts/fig14_financial_capex_revenue_npv.png", 0.45, 1.18, 12.43, 5.75, border_rgb=C_BORDER)

    # ================= SLIDE 37: RISK FMEA & MULTIMEDIA/3D STL SHOWCASE =================
    s = new_slide("PART 10 · 风险管控与立体展示", "极端风险 FMEA 迁移管控、72h 应急救生与 3D 打印/数字孪生配套",
                  "【风险与配套】我们对9大极端月面风险完成FMEA缓解迁移并配备72小时随时返地应急救生艇。同时，本次大作业同步交付3套可切片打印的工程级3D STL模型、交互式三维数字孪生网页与ISO-A2高清海报。")
    add_img_fit(s, "assets/charts/fig15_risk_fmea_matrix.png", 0.50, 1.22, 6.20, 5.65, border_rgb=C_BORDER)
    add_img_fit(s, "assets/charts/fig16_stl_3d_preview.png", 6.88, 1.22, 5.92, 3.20, border_rgb=C_BORDER)
    add_rect(s, 6.88, 4.58, 5.92, 2.28, C_NAVY, rounded=True)
    add_text(s, 7.10, 4.72, 5.5, 0.36, "六大维度全栈交付物清单", size=13, bold=True, color=C_GOLD)
    add_bullets(s, 7.10, 5.12, 5.5, 1.65, [
        "正式 Word/PDF 设计报告（2.5万+字 · 24图12表）",
        "38 页路演 PPT + ISO-A2 (300DPI) 打印级展板海报",
        "3 套水密 3D 打印 STL 模型（穹顶 / 榫卯砖 / LOLA南极地形）",
        "交互式 3D 数字孪生仿真网页 + 8 分钟 AI 配音路演视频"
    ], size=9.8, color=C_MIST, accent=C_CYAN)

    # ================= SLIDE 38: CLOSING HERO =================
    pg += 1
    s38 = prs.slides.add_slide(blank)
    set_bg(s38, C_NAVY)
    add_rect(s38, 0, 0, 13.333, 0.10, C_GOLD)
    add_rect(s38, 0, 7.40, 13.333, 0.10, C_CYAN)
    add_img_fit(s38, "assets/generated/logo_wangshu_arc.jpg", 5.82, 0.72, 1.70, 1.70)
    add_text(s38, 1.0, 2.60, 11.33, 0.95, "前望舒使先驱兮 · 织玄穹以筑月宫", size=34, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    add_text(s38, 1.5, 3.60, 10.33, 0.65, "“望舒·玄穹”国际月球科研站（WANGSHU-ARC）\n让月球成为人类迈向星辰大海的第一座自给自足、自我造血的星际母港", size=15, color=C_GOLD, align=PP_ALIGN.CENTER, line_spacing=1.35)
    add_rect(s38, 4.66, 4.65, 4.0, 0.04, C_CYAN)
    add_text(s38, 1.5, 4.95, 10.33, 1.10, "感谢各位评审老师与投资人聆听！\n敬请批评指正 · Q & A", size=22, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, line_spacing=1.35)
    add_text(s38, 1.5, 6.45, 10.33, 0.45, "《无人自主建造系统》课程综合设计  |  2026年12月  |  38 / 38", size=10.5, color=C_ASH, align=PP_ALIGN.CENTER)
    set_notes(s38, "【9:30 结束】前望舒使先驱兮，织玄穹以筑月宫！“望舒·玄穹”不仅是一份面向2045年的深空工程方案，更是一张可落地、可盈利、可复制的人类星际文明蓝图。感谢各位老师和投资人的聆听，欢迎进入问答与交互3D数字孪生演示环节！")

    out_pptx = os.path.join(DELIV_DIR, "望舒玄穹_国际月球科研站路演汇报.pptx")
    prs.save(out_pptx)
    print(f"SUCCESS! Saved 38-Slide Pitch Deck: {out_pptx} (Total slides: {len(prs.slides)})")


if __name__ == "__main__":
    build_deck()
