#!/usr/bin/env python3
"""
Build the Redesigned 38-Slide Editorial & Engineering Pitch Deck (.pptx)
for WANGSHU-ARC ("望舒·玄穹"国际月球科研站).

Design Philosophy (Anti-AI-Template Craft):
- Warm Architectural Paper (#F5F4F0) & Deep Lunar Obsidian (#0B0F17) alternating rhythm
- Restraint in color: Lunar Bronze (#C88A2B / #E2A84B) & Telemetry Teal (#1A759F / #48BFE3)
- Editorial typography pairing: Noto Serif CJK SC (display) + Noto Sans CJK SC (body) + Noto Sans Mono (metrics/coords)
- Zero default PowerPoint drop shadows (stripped cleanly from XML)
- Full-bleed gradient-scrimmed cinema hero slides & edge-to-edge split panels (no repetitive rounded-card boxes)
- Natural, clear, human-written engineering copy free of AI buzzwords
"""

import hashlib
import json
import os
from PIL import Image, ImageDraw, ImageEnhance
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn

BASE = "/home/antigravity/COOLCHIAN/moonproject"
DATA_PATH = os.path.join(BASE, "data", "master_specs.json")
DELIV_DIR = os.path.join(BASE, "deliverables")
CACHE_DIR = os.path.join(BASE, "scratch_qc", "ppt_img_cache")
os.makedirs(DELIV_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

with open(DATA_PATH, "r", encoding="utf-8") as f:
    M = json.load(f)

FONT_SERIF = "Noto Serif CJK SC"
FONT_SANS = "Noto Sans CJK SC"
FONT_MONO = "Noto Sans Mono"

# Refined Editorial Aerospace Palette
C_OBSIDIAN = RGBColor(0x0B, 0x0F, 0x17)     # Deep basalt night
C_DARK_CARD = RGBColor(0x13, 0x1A, 0x26)    # Subtle elevated dark surface
C_DARK_LINE = RGBColor(0x27, 0x33, 0x46)    # Hairline on dark
C_PAPER = RGBColor(0xF5, 0xF4, 0xF0)        # Warm architectural paper
C_PAPER_ALT = RGBColor(0xEC, 0xEA, 0xE2)    # Subtle warm tint for bands/tables
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_INK = RGBColor(0x14, 0x19, 0x23)          # Deep charcoal ink
C_BODY = RGBColor(0x2D, 0x37, 0x48)         # Technical body text
C_MUTED = RGBColor(0x64, 0x70, 0x82)        # Captions & metadata
C_LINE = RGBColor(0xD4, 0xD0, 0xC6)         # Warm hairline rule

C_BRONZE = RGBColor(0xB8, 0x7B, 0x22)       # Accent 1 on light
C_GOLD = RGBColor(0xE2, 0xA8, 0x4B)         # Accent 1 on dark
C_TEAL = RGBColor(0x16, 0x6D, 0x92)         # Accent 2 on light
C_CYAN = RGBColor(0x52, 0xB8, 0xDC)         # Accent 2 on dark
C_RUST = RGBColor(0xB5, 0x46, 0x34)         # Sparingly for warnings/baseline
C_SAGE = RGBColor(0x2B, 0x7A, 0x67)         # Sparingly for ecology/positive
C_MIST = RGBColor(0xD6, 0xDE, 0xE8)         # Body text on dark
C_SOFT_DARK = RGBColor(0x8C, 0x9A, 0xAE)    # Muted caption on dark

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
TOTAL_PAGES = 38


# ================= LOW-LEVEL VISUAL POLISH HELPERS =================

def strip_shadow(shape):
    """Eliminate PowerPoint & LibreOffice default drop shadows from both spPr and p:style effectRef."""
    shape.shadow.inherit = False
    sp = shape._element
    spPr = sp.spPr
    for child in list(spPr):
        if child.tag.endswith("effectLst") or child.tag.endswith("effectDag"):
            spPr.remove(child)
    spPr.append(parse_xml(f"<a:effectLst {nsdecls('a')}/>"))
    # Crucial for LibreOffice Impress: zero out theme effectRef idx="2" -> "0"
    style_el = sp.find(qn("p:style"))
    if style_el is not None:
        eff_ref = style_el.find(qn("a:effectRef"))
        if eff_ref is not None:
            eff_ref.set("idx", "0")


def smart_kpi_font(text):
    """Use crisp monospace for pure numeric/ASCII KPIs, and clean sans for mixed CJK+ASCII KPIs."""
    return FONT_SANS if any("\u4e00" <= ch <= "\u9fff" for ch in text) else FONT_MONO


def add_logo_circle(slide, rel_path, x, y, size_in):
    """Render circular mission patch with crisp transparent alpha outside its golden outer ring."""
    key = f"circle_logo|{rel_path}"
    out = _cache_path(key, "png")
    if not os.path.exists(out):
        abs_path = os.path.join(BASE, rel_path)
        im = Image.open(abs_path).convert("RGBA")
        w, h = im.size
        s = min(w, h)
        # Center crop tight around the circular gold emblem (radius ~38.8% of original square)
        pad = int(s * 0.112)
        im = im.crop((pad, pad, s - pad, s - pad))
        cw, ch = im.size
        # Supersampled antialiased circular mask
        scale = 4
        mask = Image.new("L", (cw * scale, ch * scale), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((2, 2, cw * scale - 3, ch * scale - 3), fill=255)
        mask = mask.resize((cw, ch), Image.Resampling.LANCZOS)
        im.putalpha(mask)
        im.save(out)
    slide.shapes.add_picture(out, Inches(x), Inches(y), width=Inches(size_in), height=Inches(size_in))


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_rgb=None, line_rgb=None, line_pt=0.75):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill_rgb is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill_rgb
    else:
        sh.fill.background()
    if line_rgb is not None and line_pt > 0:
        sh.line.color.rgb = line_rgb
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    strip_shadow(sh)
    return sh


def add_rule(slide, x, y, w, color=C_LINE, thickness=0.012):
    """Ultra-crisp horizontal architectural hairline."""
    return add_rect(slide, x, y, w, thickness, fill_rgb=color)


def add_vrule(slide, x, y, h, color=C_LINE, thickness=0.012):
    """Ultra-crisp vertical architectural hairline."""
    return add_rect(slide, x, y, thickness, h, fill_rgb=color)


def add_text(slide, x, y, w, h, text, size=13, bold=False, color=C_BODY,
             font=FONT_SANS, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP,
             line_spacing=1.28, space_after=4):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = line
        r.font.name = font
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def add_editorial_items(slide, x, y, w, h, items, size=11.5, head_color=C_INK,
                        body_color=C_BODY, accent=C_BRONZE, line_spacing=1.28, gap=10):
    """Clean editorial list: subtle dash/square marker + bold lead phrase + crisp concise explanation."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_after = Pt(gap)

        r_mark = p.add_run()
        r_mark.text = "▪  "
        r_mark.font.name = FONT_SANS
        r_mark.font.size = Pt(max(8.5, size - 2))
        r_mark.font.color.rgb = accent

        if isinstance(item, tuple):
            head, body = item
            r1 = p.add_run()
            r1.text = head + "  "
            r1.font.name = FONT_SANS
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = head_color

            r2 = p.add_run()
            r2.text = body
            r2.font.name = FONT_SANS
            r2.font.size = Pt(size - 0.3)
            r2.font.bold = False
            r2.font.color.rgb = body_color
        else:
            r1 = p.add_run()
            r1.text = item
            r1.font.name = FONT_SANS
            r1.font.size = Pt(size)
            r1.font.color.rgb = body_color
    return tb


def _cache_path(key, ext="jpg"):
    h = hashlib.md5(key.encode("utf-8")).hexdigest()[:12]
    return os.path.join(CACHE_DIR, f"img_{h}.{ext}")


def make_fullbleed_scrim(rel_path, direction="left", dark_rgb=(11, 15, 23),
                         max_alpha=238, fade_start=0.28, fade_end=0.78, brightness=0.88):
    """Create a 1920x1080 full-bleed cinematic backdrop with smooth editorial gradient scrim."""
    key = f"fb|{rel_path}|{direction}|{dark_rgb}|{max_alpha}|{fade_start}|{fade_end}|{brightness}"
    out = _cache_path(key, "jpg")
    if os.path.exists(out):
        return out

    abs_path = os.path.join(BASE, rel_path)
    im = Image.open(abs_path).convert("RGB")
    tw, th = 1920, 1080
    iw, ih = im.size
    scale = max(tw / iw, th / ih)
    nw, nh = int(round(iw * scale)), int(round(ih * scale))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    # Bias slightly so focal object stays visible on the uncovered side
    if direction == "left":
        left = int((nw - tw) * 0.35)
    elif direction == "right":
        left = int((nw - tw) * 0.65)
    else:
        left = (nw - tw) // 2
    top = (nh - th) // 2
    im = im.crop((left, top, left + tw, top + th))
    if brightness != 1.0:
        im = ImageEnhance.Brightness(im).enhance(brightness)

    im = im.convert("RGBA")
    overlay = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    if direction == "left":
        for x in range(tw):
            t = x / tw
            if t <= fade_start:
                a = max_alpha
            elif t >= fade_end:
                a = 28
            else:
                u = (t - fade_start) / (fade_end - fade_start)
                # smoothstep
                u = u * u * (3 - 2 * u)
                a = int(max_alpha * (1 - u) + 28 * u)
            draw.line([(x, 0), (x, th)], fill=(*dark_rgb, a))
    elif direction == "bottom":
        for y in range(th):
            t = y / th
            if t < fade_start:
                a = 50
            elif t > fade_end:
                a = max_alpha
            else:
                u = (t - fade_start) / (fade_end - fade_start)
                u = u * u * (3 - 2 * u)
                a = int(50 * (1 - u) + max_alpha * u)
            draw.line([(0, y), (tw, y)], fill=(*dark_rgb, a))
    elif direction == "full":
        overlay = Image.new("RGBA", (tw, th), (*dark_rgb, max_alpha))

    out_im = Image.alpha_composite(im, overlay).convert("RGB")
    out_im.save(out, quality=93)
    return out


def add_img_cover(slide, rel_path, x, y, w, h, focal_x=0.5, focal_y=0.5):
    """Edge-to-edge object-fit:cover crop for photography & renders (zero letterbox gaps)."""
    key = f"cov|{rel_path}|{w:.3f}|{h:.3f}|{focal_x}|{focal_y}"
    out = _cache_path(key, "jpg")
    if not os.path.exists(out):
        abs_path = os.path.join(BASE, rel_path)
        im = Image.open(abs_path).convert("RGB")
        iw, ih = im.size
        target_ratio = w / h
        img_ratio = iw / ih
        if img_ratio > target_ratio:
            new_w = int(round(ih * target_ratio))
            max_left = iw - new_w
            left = int(round(max_left * focal_x))
            im = im.crop((left, 0, left + new_w, ih))
        else:
            new_h = int(round(iw / target_ratio))
            max_top = ih - new_h
            top = int(round(max_top * focal_y))
            im = im.crop((0, top, iw, top + new_h))
        im.save(out, quality=93)
    slide.shapes.add_picture(out, Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def add_img_fit(slide, rel_path, x, y, max_w, max_h, frame_color=None):
    """Exact aspect-preserving contain for scientific charts, maps & emblems."""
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
    if frame_color is not None:
        add_rect(slide, px - 0.02, py - 0.02, w + 0.04, h + 0.04, fill_rgb=None, line_rgb=frame_color, line_pt=0.6)
    slide.shapes.add_picture(abs_path, Inches(px), Inches(py), width=Inches(w), height=Inches(h))
    return px, py, w, h


def add_chrome(slide, eyebrow, title, page_num, dark=False, subtitle=None):
    """Minimalist Swiss architectural slide header & footer (zero heavy bars, zero shadows)."""
    if not dark:
        set_bg(slide, C_PAPER)
        # Delicate top-left bronze index rule
        add_rect(slide, 0.58, 0.28, 0.42, 0.04, fill_rgb=C_BRONZE)
        add_text(slide, 1.12, 0.20, 6.5, 0.26, eyebrow, size=9.2, bold=True, color=C_BRONZE, font=FONT_SANS)
        add_text(slide, 0.58, 0.46, 12.15, 0.56, title, size=22.5, bold=True, color=C_INK, font=FONT_SERIF, line_spacing=1.12)
        if subtitle:
            add_text(slide, 0.58, 1.00, 12.15, 0.30, subtitle, size=10.5, color=C_MUTED, font=FONT_SANS)
            add_rule(slide, 0.58, 1.32, 12.17, color=C_LINE)
        else:
            add_rule(slide, 0.58, 1.06, 12.17, color=C_LINE)
        # Quiet footer
        add_rule(slide, 0.58, 7.06, 12.17, color=C_LINE, thickness=0.010)
        add_text(slide, 0.58, 7.11, 8.5, 0.28, "望舒·玄穹（WANGSHU-ARC）  ·  《无人自主建造系统》课程综合设计", size=8.2, color=C_MUTED)
        add_text(slide, 11.4, 7.11, 1.35, 0.28, f"{page_num:02d} / {TOTAL_PAGES}", size=8.6, bold=True, color=C_INK, font=FONT_MONO, align=PP_ALIGN.RIGHT)
    else:
        set_bg(slide, C_OBSIDIAN)
        add_rect(slide, 0.58, 0.28, 0.42, 0.04, fill_rgb=C_GOLD)
        add_text(slide, 1.12, 0.20, 6.5, 0.26, eyebrow, size=9.2, bold=True, color=C_GOLD, font=FONT_SANS)
        add_text(slide, 0.58, 0.46, 12.15, 0.56, title, size=22.5, bold=True, color=C_WHITE, font=FONT_SERIF, line_spacing=1.12)
        if subtitle:
            add_text(slide, 0.58, 1.00, 12.15, 0.30, subtitle, size=10.5, color=C_SOFT_DARK, font=FONT_SANS)
            add_rule(slide, 0.58, 1.32, 12.17, color=C_DARK_LINE)
        else:
            add_rule(slide, 0.58, 1.06, 12.17, color=C_DARK_LINE)
        add_rule(slide, 0.58, 7.06, 12.17, color=C_DARK_LINE, thickness=0.010)
        add_text(slide, 0.58, 7.11, 8.5, 0.28, "WANGSHU-ARC  ·  INTERNATIONAL LUNAR RESEARCH STATION", size=8.0, color=C_SOFT_DARK, font=FONT_MONO)
        add_text(slide, 11.4, 7.11, 1.35, 0.28, f"{page_num:02d} / {TOTAL_PAGES}", size=8.6, bold=True, color=C_GOLD, font=FONT_MONO, align=PP_ALIGN.RIGHT)


def set_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def style_table_borders(table):
    """Apply clean editorial horizontal-only borders (Economist/McKinsey style, zero cluttered vertical grid)."""
    nrows = len(table.rows)
    ncols = len(table.columns)
    for r in range(nrows):
        for c in range(ncols):
            tcPr = table.cell(r, c)._tc.get_or_add_tcPr()
            for side in ("lnL", "lnR", "lnT", "lnB"):
                for el in tcPr.findall(qn(f"a:{side}")):
                    tcPr.remove(el)
            # No left/right borders
            tcPr.append(parse_xml(f'<a:lnL {nsdecls("a")} w="0"><a:noFill/></a:lnL>'))
            tcPr.append(parse_xml(f'<a:lnR {nsdecls("a")} w="0"><a:noFill/></a:lnR>'))
            # Top border on header & summary row
            if r == 0:
                tcPr.append(parse_xml(f'<a:lnT {nsdecls("a")} w="19050"><a:solidFill><a:srgbClr val="141923"/></a:solidFill></a:lnT>'))
                tcPr.append(parse_xml(f'<a:lnB {nsdecls("a")} w="12700"><a:solidFill><a:srgbClr val="141923"/></a:solidFill></a:lnB>'))
            elif r == nrows - 1:
                tcPr.append(parse_xml(f'<a:lnT {nsdecls("a")} w="9525"><a:solidFill><a:srgbClr val="B87B22"/></a:solidFill></a:lnT>'))
                tcPr.append(parse_xml(f'<a:lnB {nsdecls("a")} w="19050"><a:solidFill><a:srgbClr val="141923"/></a:solidFill></a:lnB>'))
            else:
                tcPr.append(parse_xml(f'<a:lnT {nsdecls("a")} w="0"><a:noFill/></a:lnT>'))
                tcPr.append(parse_xml(f'<a:lnB {nsdecls("a")} w="6350"><a:solidFill><a:srgbClr val="D4D0C6"/></a:solidFill></a:lnB>'))


def add_editorial_table(slide, x, y, w, h, headers, rows, font_size=9.5, col_widths=None):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    if col_widths:
        for idx, cw in enumerate(col_widths):
            tbl.columns[idx].width = Inches(cw)

    for j, htxt in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_OBSIDIAN
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.08)
        cell.margin_right = Inches(0.08)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if j == 0 or j == len(headers) - 1 else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_SANS
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for i, rvals in enumerate(rows):
        is_total = (i == len(rows) - 1 and any(k in str(rvals[0]) for k in ("合计", "总计", "全周期")))
        bg = RGBColor(0xF6, 0xEC, 0xD8) if is_total else (C_PAPER_ALT if i % 2 == 1 else C_WHITE)
        for j, val in enumerate(rvals):
            cell = tbl.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            p = cell.text_frame.paragraphs[0]
            if j == 0 or (j == len(rvals) - 1 and len(str(val)) > 10):
                p.alignment = PP_ALIGN.LEFT
            else:
                p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_SANS
            r.font.size = Pt(font_size - 0.4)
            r.font.bold = (j == 0 or is_total)
            r.font.color.rgb = C_INK if (j == 0 or is_total) else C_BODY

    style_table_borders(tbl)
    return tbl_shape


def add_metric_strip(slide, y, metrics, dark=False):
    """Minimalist hairline-separated horizontal KPI strip (replaces chunky rounded boxes)."""
    n = len(metrics)
    total_w = 12.17
    col_w = total_w / n
    x0 = 0.58
    line_c = C_DARK_LINE if dark else C_LINE
    add_rule(slide, x0, y, total_w, color=line_c)
    for i, (val, label, note, accent) in enumerate(metrics):
        cx = x0 + i * col_w
        if i > 0:
            add_vrule(slide, cx - 0.12, y + 0.14, 0.92, color=line_c)
        add_text(slide, cx + 0.04, y + 0.10, col_w - 0.24, 0.42, val,
                 size=21, bold=True, color=accent, font=smart_kpi_font(val))
        add_text(slide, cx + 0.04, y + 0.53, col_w - 0.24, 0.26, label,
                 size=10.2, bold=True, color=C_WHITE if dark else C_INK)
        add_text(slide, cx + 0.04, y + 0.79, col_w - 0.24, 0.30, note,
                 size=8.8, color=C_SOFT_DARK if dark else C_MUTED)


def add_cinema_divider(prs, part_num, title, lead, img_rel, page_num, note):
    """Full-bleed cinematic chapter opener with subtle left gradient & oversized serif index."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = make_fullbleed_scrim(img_rel, direction="left", max_alpha=242, fade_start=0.30, fade_end=0.76, brightness=0.90)
    s.shapes.add_picture(bg, Inches(0), Inches(0), width=SLIDE_W, height=SLIDE_H)

    # Oversized understated chapter index with crisp vertical separation
    add_text(s, 0.72, 0.88, 3.0, 1.25, f"{part_num:02d}", size=62, bold=True,
             color=RGBColor(0x3E, 0x4E, 0x68), font=FONT_MONO)
    add_rect(s, 0.76, 2.38, 0.65, 0.045, fill_rgb=C_GOLD)
    add_text(s, 1.54, 2.27, 3.8, 0.30, f"CHAPTER {part_num:02d}", size=10.5, bold=True, color=C_GOLD, font=FONT_MONO)
    add_text(s, 0.76, 2.75, 5.4, 1.75, title, size=34, bold=True, color=C_WHITE, font=FONT_SERIF, line_spacing=1.22)
    add_text(s, 0.76, 4.68, 5.1, 1.65, lead, size=13.0, color=C_MIST, font=FONT_SANS, line_spacing=1.45)

    add_text(s, 0.76, 7.04, 7.5, 0.28, "望舒·玄穹（WANGSHU-ARC）  ·  国际月球科研站建造方案", size=8.5, color=C_SOFT_DARK)
    add_text(s, 11.4, 7.04, 1.35, 0.28, f"{page_num:02d} / {TOTAL_PAGES}", size=8.8, bold=True, color=C_GOLD, font=FONT_MONO, align=PP_ALIGN.RIGHT)
    set_notes(s, note)
    return s


# ================= BUILD ALL 38 SLIDES =================

def build_deck():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]
    pg = 0

    def new_slide(eyebrow, title, note, dark=False, subtitle=None):
        nonlocal pg
        pg += 1
        s = prs.slides.add_slide(blank)
        add_chrome(s, eyebrow, title, pg, dark=dark, subtitle=subtitle)
        set_notes(s, note)
        return s

    # ================= SLIDE 01: FULL-BLEED CINEMA COVER =================
    pg += 1
    s1 = prs.slides.add_slide(blank)
    bg1 = make_fullbleed_scrim("assets/generated/hero_base_panorama.jpg", direction="left",
                               max_alpha=245, fade_start=0.33, fade_end=0.76, brightness=0.92)
    s1.shapes.add_picture(bg1, Inches(0), Inches(0), width=SLIDE_W, height=SLIDE_H)
    add_rect(s1, 0, 0, 13.333, 0.055, fill_rgb=C_GOLD)

    # Clean emblem + course header
    add_logo_circle(s1, "assets/generated/logo_wangshu_arc.jpg", 0.72, 0.56, 1.15)
    add_text(s1, 2.06, 0.68, 4.2, 0.34, "WANGSHU-ARC  ·  ILRS", size=12.5, bold=True, color=C_GOLD, font=FONT_MONO)
    add_text(s1, 2.06, 1.04, 4.2, 0.56, "《无人自主建造系统》课程综合设计", size=11.5, color=C_MIST)

    # Monumental Serif Title
    add_text(s1, 0.72, 2.28, 5.9, 1.70, "“望舒 · 玄穹”\n国际月球科研站", size=42, bold=True,
             color=C_WHITE, font=FONT_SERIF, line_spacing=1.18)
    add_text(s1, 0.74, 4.18, 5.5, 0.75, "无人自主建造系统总体技术与商业实施方案\n前望舒使先驱兮 · 织玄穹以筑月宫",
             size=13.5, color=C_GOLD, font=FONT_SANS, line_spacing=1.42)
    add_rule(s1, 0.74, 5.10, 4.6, color=C_DARK_LINE, thickness=0.015)

    # Clean metadata grid
    add_text(s1, 0.74, 5.30, 5.4, 1.55,
             "选址构型　南极 SR-CR1 主核 + 马拉珀特中继 + 静海氦-3副核\n"
             "建设周期　2028 — 2045（四阶段 18 年建造 · 23 年财务评估）\n"
             "核心指标　95.4% 原位取材 ｜ 20 MWe 无水聚变 ｜ IRR 11.46%\n"
             "汇报日期　2026 年 12 月",
             size=10.2, color=C_MIST, line_spacing=1.45)
    set_notes(s1, "【镜01 · 开场】各位老师、同学大家好。今天想和大家汇报我们的《无人自主建造系统》课程综合设计——“望舒·玄穹”国际月球科研站。")

    # ================= SLIDE 02: THREE REAL-WORLD OBSTACLES (SWISS COLUMNS) =================
    s = new_slide("01  项目背景", "在月球长期建站，必须先跨过三道现实门槛",
                  "【镜02 · 三道门槛】把人送去插面旗帜和在月球上盖一座能住几十年的基地，完全是两回事。前面摆着三道实打实的工程门槛：天价运费、极端月面环境和地月通信时延。",
                  subtitle="从阿波罗时代的短期采样，走向常驻运转的科研工业站，核心难点落在运价、环境与时延三个维度。")

    cols = [
        ("01 / 运载成本", "$183,000", "每公斤传统月面运费",
         "按传统一次性重型火箭测算，运一瓶矿泉水上月球的运费就堪比一辆豪车；全靠地球运建材，中型基地发运费将超千亿美元。",
         "应对思路", "可复用重型火箭 + 95.4% 原位月壤与水冰替代，18 年总运费压至 $6.25B。", C_RUST),
        ("02 / 月面环境", "300℃ 温差", "+120℃ 至 -230℃ 耦合威胁",
         "高真空、1/6g 低重力、太阳质子辐射、高速微陨石，加上带静电、像玻璃碴一样的锋利月尘，常规地面建材与机械极易失效。",
         "应对思路", "2.8 m 榫卯月壤砖双壳穹顶 + EDS 静电除尘 + 零水工质直接发电聚变。", C_BRONZE),
        ("03 / 时延与续存", "2.6 秒延迟", "38 万公里光速双向限制",
         "地月通信存在天然时延，无法像在地球那样实时遥控施工机械；同时，如果基地只靠财政长期输血，同样难以持续运营。",
         "应对思路", "L1–L5 无人集群本地自主施工 + 推进剂与氦-3 商业造血，实现 IRR 11.46%。", C_TEAL),
    ]
    for i, (tag, big, unit, prob, sol_t, sol, acc) in enumerate(cols):
        cx = 0.58 + i * 4.16
        if i > 0:
            add_vrule(s, cx - 0.18, 1.58, 5.15, color=C_LINE)
        add_rect(s, cx, 1.58, 0.50, 0.045, fill_rgb=acc)
        add_text(s, cx, 1.72, 3.8, 0.28, tag, size=10.5, bold=True, color=acc, font=FONT_SANS)
        add_text(s, cx, 2.08, 3.8, 0.65, big, size=32, bold=True, color=C_INK, font=smart_kpi_font(big))
        add_text(s, cx, 2.74, 3.8, 0.28, unit, size=10.5, bold=True, color=C_MUTED)
        add_text(s, cx, 3.16, 3.82, 1.55, prob, size=11.0, color=C_BODY, line_spacing=1.42)
        add_rule(s, cx, 4.86, 3.82, color=C_LINE)
        add_text(s, cx, 5.02, 3.8, 0.28, sol_t, size=9.8, bold=True, color=acc)
        add_text(s, cx, 5.34, 3.82, 1.35, sol, size=11.0, bold=True, color=C_INK, line_spacing=1.40)

    # ================= SLIDE 03: NAME & EMBLEM (DARK EDITORIAL SPLIT) =================
    s = new_slide("01  命名与标识", "“望舒 · 玄穹”的命名来源与任务徽标设计",
                  "【镜03 · 命名与徽标】望舒取自《离骚》中为月亮驾车的神御，对应地月重型物流与磁浮月轨；玄穹指用玄武岩月壤烧结的拱穹建筑。",
                  dark=True)
    # Left circular mission patch floating cleanly on obsidian
    add_logo_circle(s, "assets/generated/logo_wangshu_arc.jpg", 0.90, 1.55, 4.42)
    add_text(s, 0.68, 6.24, 4.85, 0.45, "“前望舒使先驱兮 · 织玄穹以筑月宫”", size=12.0, bold=True,
             color=C_GOLD, font=FONT_SERIF, align=PP_ALIGN.CENTER)

    add_vrule(s, 5.85, 1.42, 5.30, color=C_DARK_LINE)
    add_text(s, 6.22, 1.42, 6.4, 0.34, "一 · 中英文命名含义", size=13.5, bold=True, color=C_GOLD, font=FONT_SERIF)
    add_editorial_items(s, 6.22, 1.88, 6.45, 1.55, [
        ("望舒 WANGSHU", "取自屈原《离骚》月神御者，隐喻地月重型运载与月面磁浮运输干线。"),
        ("玄穹 ARC", "月海玄武岩烧结穹顶建筑；英文兼具拱穹 Arch、方舟 Ark 与自主建造三重含义。")
    ], size=11.2, head_color=C_WHITE, body_color=C_MIST, accent=C_CYAN, gap=10)

    add_rule(s, 6.22, 3.60, 6.45, color=C_DARK_LINE)
    add_text(s, 6.22, 3.82, 6.4, 0.34, "二 · 任务徽标的四层视觉意象", size=13.5, bold=True, color=C_GOLD, font=FONT_SERIF)
    add_editorial_items(s, 6.22, 4.28, 6.45, 2.55, [
        ("琥珀金新月", "代表月球本体与南极永昼高脊充足的太阳光照。"),
        ("金色测地穹顶", "提炼自中式榫卯烧结砖悬链拱结构，体现结构与营造之美。"),
        ("钛银轨道环", "勾勒地月转移轨道以及南极主站与静海副站的货运连接。"),
        ("冰青四角星芒", "呼应极地永久阴影区水冰与 D-³He 可控核聚变能源。")
    ], size=11.0, head_color=C_WHITE, body_color=C_MIST, accent=C_GOLD, gap=8)

    # ================= SLIDE 04: 2028-2045 FOUR-PHASE ROADMAP =================
    s = new_slide("01  建设目标", "2028—2045 四阶段渐进建设蓝图",
                  "【镜04 · 四阶段目标】我们没有幻想一步建成月球大都市，而是按无人先行、由小到大、双核联动的节奏，分18年、四个阶段稳步推进。",
                  subtitle="先由无人机器人平整场地并烧结着陆坪，再逐步扩展为 32 人常驻、24.4 MWe 供能的双核科研工业站。")
    add_editorial_table(
        s, 0.58, 1.52, 12.17, 3.72,
        ["建设阶段", "周期", "驻站规模", "地球上行 / 原位建材", "装机功率", "阶段核心标志成果"],
        [
            ["一期 · 先驱基建", "2028–2031", "0 人（全无人）", "36 t / 180 t (83.3%)", "0.16 MWe", "5 cm 精测、烧结 Ø80 m 着陆坪 LP-1、马拉珀特中继塔"],
            ["二期 · 自主建造", "2032–2035", "8 人轮换", "245 t / 2,850 t (92.1%)", "1.00 MWe", "1.5 km 磁浮轨、无人砌筑 2 座双壳穹顶、液氢制水站与首舱农业"],
            ["三期 · 商业扩展", "2036–2040", "20 人常驻", "420 t / 7,400 t (94.6%)", "3.60 MWe", "6.8 km 磁浮轨直达 PSR 冰矿，年产 240 t 水与 210 t 推进剂"],
            ["四期 · 双核聚变", "2041–2045", "32 人（峰 40）", "580 t / 16,200 t (96.5%)", "24.4 MWe", "静海熔岩管氦-3 副核投产（22 kg/yr），20 MWe 无水聚变并网"],
            ["全周期合计", "18 年建设", "常驻 32 人", "1,281 t / 26,630 t (95.4%)", "24.4 MWe", "总投资 $24.8B · 2034 经营现金流转正 · 2045 收回全投"]
        ], font_size=9.8, col_widths=[1.75, 1.15, 1.25, 2.15, 1.05, 4.82]
    )
    add_metric_strip(s, 5.58, [
        ("95.4%", "综合原位替代率", "每 1 t 地球种子撬动 20.8 t 本土建材", C_BRONZE),
        ("51 台", "无人建造装备集群", "六大功能谱系，L1–L5 分层自主作业", C_TEAL),
        ("24.4 MWe", "三代演进直流微网", "光伏 + 裂变兜底 + 20 MWe 无水聚变", C_RUST),
        ("双核联动", "南极主核 + 静海副核", "水冰永昼与高钛氦-3 地质互补", C_SAGE),
    ])

    # ================= SLIDE 05: FIVE CORE FUNCTIONS (OPEN EDITORIAL GRID) =================
    s = new_slide("01  功能定位", "不只做科研哨所：基地承担的五类实际职能",
                  "【镜05 · 五大职能】如果只靠纯科研拨款，月球基地很难长期维持。望舒·玄穹从一开始就同步布局科研、原位制造、推进剂补给、氦-3 提取和太空科普文旅五项职能。",
                  subtitle="把科研实验与月面工业生产结合在一起，让基地从单纯的成本中心逐步转向能自我运转的月面枢纽。")
    funcs = [
        ("01", "国际前沿科学实验平台", "承接月背/极区射电天文、1/6g 生命科学、原始冷阱水冰钻探及深空材料付费托管实验。", C_INK),
        ("02", "原位制造月面工厂", "依托熔融月壤电解（MRE）与微波烧结窑，就地生产月壤砖、铁钛硅合金结构件与维修备件。", C_TEAL),
        ("03", "地月推进剂补给母港", "电解极地水冰年产 210 t 液氧/液氢推进剂，轨道售价 $450/kg（地球运价的 1/8），服务深空探测。", C_BRONZE),
        ("04", "量子与聚变级 ³He 供给", "静海副核年产 22.04 kg 高纯 ³He：自用 1.20 kg 发电，其余 20.84 kg 供应全球超导量子制冷市场。", C_RUST),
        ("05", "数字孪生科普与太空文旅", "向全球高校与公众开放实时月面数字孪生漫游、机械臂科普遥操作及远期高净值短期驻月体验。", C_SAGE),
    ]
    # Top row: 3 open hairline columns; Bottom row: 2 open hairline columns
    for i in range(3):
        num, title, desc, col = funcs[i]
        cx = 0.58 + i * 4.16
        if i > 0:
            add_vrule(s, cx - 0.18, 1.56, 2.35, color=C_LINE)
        add_text(s, cx, 1.54, 0.9, 0.45, num, size=22, bold=True, color=col, font=FONT_MONO)
        add_text(s, cx + 0.68, 1.62, 3.1, 0.36, title, size=14.0, bold=True, color=C_INK, font=FONT_SERIF)
        add_text(s, cx, 2.15, 3.82, 1.65, desc, size=11.0, color=C_BODY, line_spacing=1.42)

    add_rule(s, 0.58, 4.18, 12.17, color=C_LINE)

    for i in range(2):
        num, title, desc, col = funcs[3 + i]
        cx = 0.58 + i * 6.22
        if i > 0:
            add_vrule(s, cx - 0.22, 4.46, 2.25, color=C_LINE)
        add_text(s, cx, 4.44, 0.9, 0.45, num, size=22, bold=True, color=col, font=FONT_MONO)
        add_text(s, cx + 0.68, 4.52, 5.1, 0.36, title, size=14.0, bold=True, color=C_INK, font=FONT_SERIF)
        add_text(s, cx, 5.05, 5.75, 1.55, desc, size=11.0, color=C_BODY, line_spacing=1.42)

    # ================= SLIDE 06: FOUR REASONS FOR INVESTORS (QUADRANT HAIRLINE MATRIX) =================
    s = new_slide("01  投资逻辑", "为什么值得投入：从工程降本到商业回本的四笔账",
                  "【镜06 · 四笔账】面对投资人最直接的疑问——要花多少钱、靠什么赚钱、技术延期怎么办，我们用四笔清楚的账来回答。",
                  dark=True, subtitle="把技术路线选择和财务抗压能力绑在一起，避免高投入却看不到回报的传统航天困境。")
    quads = [
        ("第一笔账 · 成本账", "$24.8B", "18 年全周期总投资",
         "95.4% 建材就地取材，配合可复用重型火箭，总投资不到国际空间站的 1/6，年均投入约 $13.8 亿，多国与商业共担可行。", C_GOLD),
        ("第二笔账 · 资源账", "水冰 × 4 倍 ³He", "双核地质互补布局",
         "南极高地虽有水冰和永昼，但氦-3 极低；联动静海高钛玄武岩副核后，同步拿下极地水源与 4 倍丰度的战略核燃料。", C_CYAN),
        ("第三笔账 · 收益账", "IRR 11.46%", "NPV +$6.88B · 2045 回本",
         "前期靠轨边推进剂与载荷托管建立现金流，后期靠量子制冷级 ³He（$15M–$20M/kg）放量盈利，2034 经营现金流转正。", C_GOLD),
        ("第四笔账 · 风控账", "2.4 MWe 裂变兜底", "无单点技术生死风险",
         "即便四期无水聚变研发推迟，三期 2.4 MWe 空间核裂变堆也足以独立支撑采冰、制氧与采矿盈利，且技术可反哺地面。", C_CYAN),
    ]
    # Clean central crosshair dividing 4 editorial quadrants
    add_rule(s, 0.58, 4.18, 12.17, color=C_DARK_LINE)
    add_vrule(s, 6.66, 1.54, 5.25, color=C_DARK_LINE)
    for i, (tag, kpi, sub, desc, acc) in enumerate(quads):
        col_i = i % 2
        row_i = i // 2
        cx = 0.58 + col_i * 6.38
        cy = 1.56 + row_i * 2.86
        add_text(s, cx, cy, 3.0, 0.28, tag, size=10.0, bold=True, color=acc)
        add_text(s, cx, cy + 0.34, 3.4, 0.52, kpi, size=24, bold=True, color=C_WHITE, font=smart_kpi_font(kpi))
        add_text(s, cx + 3.15, cy + 0.44, 2.65, 0.34, sub, size=10.5, bold=True, color=acc, align=PP_ALIGN.RIGHT)
        add_text(s, cx, cy + 0.98, 5.80, 1.35, desc, size=10.8, color=C_MIST, line_spacing=1.42)

    # ================= SLIDE 07: CHAPTER 02 DIVIDER =================
    pg += 1
    add_cinema_divider(
        prs, 2, "全月地形测绘与\n双核联动选址",
        "直接解析 NASA LRO LOLA 实测全球高程数据\n破解“南极有水缺氦、月海有氦无冰”的资源错位\n以 AHP-TOPSIS 量化锁定三节点协同布局",
        "assets/official/lola_south_pole_elevation.jpg", pg,
        "【镜07 · 章节转场】下面进入第二部分：基地究竟建在月球的哪里？为什么不能只选一个点？"
    )

    # ================= SLIDE 08: GLOBAL LOLA TOPOGRAPHY & DUAL NODE =================
    s = new_slide("02  全月测绘与选址", "全月 LRO LOLA 实测地形与“南极 + 静海”双核互补构型",
                  "【镜08 · 双核选址洞察】基于 NASA LRO 激光测高实测数据重构全月高程图。月球资源天然存在空间错位：南极高地永昼且有水冰，但氦-3 极少；静海高钛玄武岩区氦-3 含量是南极四倍，还有恒温 17 度的天然熔岩管。因此我们首创双核联动布局。")
    add_img_fit(s, "assets/charts/fig01_lunar_global_topography.png", 0.54, 1.24, 8.75, 5.65)
    add_vrule(s, 9.48, 1.30, 5.52, color=C_LINE)
    add_text(s, 9.72, 1.32, 3.05, 0.38, "为什么必须“双核联动”？", size=14.0, bold=True, color=C_INK, font=FONT_SERIF)
    add_editorial_items(s, 9.72, 1.84, 3.05, 4.95, [
        ("南极主核 SR-CR1", "年光照 93.8%，紧邻永久阴影区水冰冷阱，最适合人类居住、发电与制水。"),
        ("马拉珀特中继 SR-MLT", "海拔 +4.85 km，对地直视率 89%，充当南极与地球间的稳定激光通信桥。"),
        ("静海副核 EQ-MTP", "TiO₂ 达 7.8%、³He 达 21.5 ppb（南极 4 倍），并坐拥 2024《Nature Astronomy》实证的恒温 +17℃ 熔岩管。"),
        ("亚轨道货运联运", "月面货运飞跃器定期将 22 kg 高纯 ³He 运回南极聚变站与返地港口。")
    ], size=10.3, head_color=C_INK, body_color=C_BODY, accent=C_BRONZE, gap=11)

    # ================= SLIDE 09: OFFICIAL NASA SOUTH POLE MAPS =================
    s = new_slide("02  南极实测地貌", "月球南极实测高程与永久阴影区（PSR）水冰分布特征",
                  "【镜09 · 南极地形特征】月球自转轴倾角只有 1.54 度，让南极出现一种极其难得的地理现象：山脊峰顶几乎全年晒太阳，几公里外的陨石坑底却永远见不到光、常年零下 230 度锁着水冰。")
    add_img_fit(s, "assets/official/lola_south_pole_elevation.jpg", 0.56, 1.24, 8.15, 5.58)
    add_img_fit(s, "assets/official/lola_south_pole_illumination.jpg", 8.92, 1.24, 3.85, 2.75)
    add_rule(s, 8.92, 4.18, 3.85, color=C_LINE)
    add_text(s, 8.92, 4.32, 3.85, 0.34, "南极选址的三大自然红利", size=13.0, bold=True, color=C_INK, font=FONT_SERIF)
    add_editorial_items(s, 8.92, 4.74, 3.85, 2.15, [
        ("1.54° 极小轴倾角", "高脊接近永昼，大幅减轻漫长月夜的储能负担。"),
        ("冷热比邻仅数公里", "往坡下走 2.4 km 即达 -230℃ 含冰冷阱，发电厂紧挨水库。"),
        ("权威实测溯源", "采用 NASA LRO 百亿次激光测高与嫦娥七号南极靶区数据。")
    ], size=10.0, head_color=C_INK, body_color=C_BODY, accent=C_TEAL, gap=8)

    # ================= SLIDE 10: POLAR DEM, PROFILE & VSAT ILLUMINATION =================
    s = new_slide("02  定量地形与光照", "80°S–90°S 极地高程、连接脊剖面与 15 m 光伏塔光照增益",
                  "【镜10 · 连接脊剖面】看沙克尔顿到德格拉什之间的这条连接脊 SR-CR1：海拔 +1.98 公里，平均坡度只有 4.8 度，非常平整。只需架起 15 米高的竖向光伏塔，就能躲开周围山影，把全年光照率提到 93.8%，最长连续黑夜缩短到 4.8 天。")
    add_img_fit(s, "assets/charts/fig02_south_pole_site_selection.png", 0.54, 1.22, 12.25, 5.70)

    # ================= SLIDE 11: AHP-TOPSIS RANKING =================
    s = new_slide("02  多准则选址决策", "六处候选场址 AHP-TOPSIS 量化评估结果",
                  "【镜11 · 量化选址】我们将光照、水冰距离、坡度、运载代价、通信、热环境和矿产七项指标放进 AHP-TOPSIS 模型评估，一致性比率 0.024 通过校验，结果非常清晰地锁定了三站分工。")
    add_img_fit(s, "assets/charts/fig03_ahp_topsis_radar.png", 0.54, 1.20, 12.25, 4.78)
    add_rule(s, 0.58, 6.12, 12.17, color=C_LINE)
    add_text(s, 0.58, 6.24, 12.17, 0.65,
             "选址结论　主站 SR-CR1（89.45°S, 137.4°W · 15 m 光照 93.8% · 坡度 4.8° · 距冰区 2.4 km · Ci = 0.7533）\n"
             "　　　　　中继站 SR-MLT（马拉珀特峰 · 对地直视 89%）　｜　四期副核 EQ-MTP（静海熔岩管 · ³He 21.5 ppb · 洞内恒温 +17℃）",
             size=10.3, bold=True, color=C_INK, line_spacing=1.42)

    # ================= SLIDE 12: CHAPTER 03 DIVIDER =================
    pg += 1
    add_cinema_divider(
        prs, 3, "地月重型运输与\n前期物资预算",
        "构建长征十号 / 长征九号可复用主力与国际商业联运梯队\n用 1,281 吨“种子载荷”撬动 26,630 吨月面原位基建\n18 年全周期物流预算严控在 62.5 亿美元",
        "assets/generated/heavy_lift_landing_pad.jpg", pg,
        "【镜12 · 章节转场】选好位置后，下一步就是解决怎么把第一批机器和物资以合理价格送上月球。"
    )

    # ================= SLIDE 13: ROCKETS & DELTA-V =================
    s = new_slide("03  运载火箭谱系", "地月轨道 Δv 约束与 2028—2045 可复用重型火箭联运规划",
                  "【镜13 · 运载方案】从近地轨道飞到月面软着陆，净需要 5.9 公里每秒的速度增量。对比不同火箭可以看到，长征九号完全可复用型配合国际商业超重型火箭，能把月面单价从传统一次性火箭的 18 万美元压到 2 千至 5 千美元区间。")
    add_img_fit(s, "assets/charts/fig04_cislunar_logistics_budget.png", 0.54, 1.20, 12.25, 5.15)
    add_rule(s, 0.58, 6.46, 12.17, color=C_LINE)
    add_text(s, 0.58, 6.56, 12.17, 0.36,
             "地月 Δv 拆解：地球 → LEO 9.30 km/s  ｜  LEO → TLI 3.15 km/s  ｜  TLI → LLO 0.88 km/s  ｜  LLO → 月面着陆 1.87 km/s  （LEO 至月面净总计 5.90 km/s）",
             size=9.8, bold=True, color=C_TEAL, font=FONT_MONO, align=PP_ALIGN.CENTER)

    # ================= SLIDE 14: PAYLOAD MANIFEST BOM =================
    s = new_slide("03  物资清单与预算", "1,281 吨地球上行物资清单：只运“种子”，不运砖头",
                  "【镜14 · 种子载荷清单】我们把 18 年里每类上行物资都细化到了吨级。核心原则很朴素：凡是重的、体积大的砖瓦水泥和绝大多数水，绝不从地球运；地球只负责运机器人、轻质气密内胆、聚变机芯和初期 12 吨液氢引子。")
    add_editorial_table(
        s, 0.58, 1.28, 12.17, 4.18,
        ["上行物资大类", "一期 28–31", "二期 32–35", "三期 36–40", "四期 41–45", "18 年合计", "核心代表装备与减重策略"],
        [
            ["机器人与施工装备", "11.5 t", "42.0 t", "65.0 t", "92.0 t", "210.5 t", "51 台建造群、FLOAT 磁浮轨卷材、3 台 100 t/h 氦-3 采掘车"],
            ["能源与储能系统", "8.5 t", "48.0 t", "85.0 t", "185.0 t", "326.5 t", "15 m 垂直光伏塔、2.4 MWe 裂变堆、20 MWe 无水聚变机芯"],
            ["气密内胆与精装", "3.0 t", "68.0 t", "112.0 t", "115.0 t", "298.0 t", "Kevlar 折叠充气内胆（单舱仅 9.5 t）、气凝胶毡、Suitport 气闸"],
            ["制水与冶炼设备", "5.5 t", "45.0 t", "86.0 t", "110.0 t", "246.5 t", "初期 12 t 液氢引子、钛铁矿还原炉、MRE 电解槽、PSR 采冰站"],
            ["通信导航与算力", "4.0 t", "12.0 t", "22.0 t", "28.0 t", "66.0 t", "马拉珀特激光中继、月面 5G-NTN、本地边缘数字孪生超算"],
            ["生保农业与备件", "3.5 t", "30.0 t", "50.0 t", "50.0 t", "133.5 t", "闭环水处理机、立体气雾培架、全光谱 LED 与医疗急救单元"],
            ["全周期总计", "36 t ($0.58B)", "245 t ($1.38B)", "420 t ($1.95B)", "580 t ($2.34B)", "1,281 t ($6.25B)", "撬动 26,630 t 原位建材 · 平均到岸单价 $4,879 / kg"]
        ], font_size=9.3, col_widths=[1.82, 1.05, 1.08, 1.08, 1.08, 1.38, 4.68]
    )
    add_metric_strip(s, 5.72, [
        ("45 发次", "全周期重型发射", "长征十号 / 九号与商业重箭混编", C_TEAL),
        ("1 : 20.8", "原位质量放大倍率", "每 1 t 上行物资转化为 20.8 t 工程体量", C_BRONZE),
        ("$6.25B", "18 年总运输预算", "较全地球搬运方案节省超 93% 运费", C_SAGE),
    ])

    # ================= SLIDE 15: SINTERED LANDING PAD (EDGE-TO-EDGE SPLIT) =================
    s = new_slide("03  先驱航天港", "进场第一仗：烧结抗羽流着陆坪 LP-1 与 8 m 防爆护堤",
                  "【镜15 · 着陆坪建设】重型火箭着陆时，发动机羽流会把月面碎石加速到每秒数公里，就像喷砂枪一样击毁周边设施。所以一期机器人落月后的头等大事，就是在生活区 1.5 公里外先烧出一块硬质着陆坪并筑起防爆护堤。")
    add_img_cover(s, "assets/generated/heavy_lift_landing_pad.jpg", 0.58, 1.26, 7.65, 5.58, focal_x=0.5, focal_y=0.55)
    add_text(s, 8.55, 1.32, 4.2, 0.42, "航天港四项工程设计", size=15.0, bold=True, color=C_INK, font=FONT_SERIF)
    add_rule(s, 8.55, 1.82, 4.2, color=C_BRONZE, thickness=0.025)
    add_editorial_items(s, 8.55, 2.02, 4.2, 4.75, [
        ("六边形榫卯烧结板", "厚 35 cm、抗压超 50 MPa；拼缝可吸收发动机 2,000℃ 瞬间热冲击膨胀，避免整板爆裂。"),
        ("8 m 抛物面防爆护堤", "由 3D 打印车逐层烧结成型，将水平飞溅的月尘碎石向上偏转 60° 泄放，削减 96% 以上溅射动能。"),
        ("1.5 km 安全隔离带", "选在主站正西低丘背后，并配 LP-2 备份坪保障 72 小时紧急撤离。"),
        ("落地直连磁浮轨", "着陆坪边缘直接对接 FLOAT 磁浮干线，重型货箱下船即无尘转运。")
    ], size=10.8, head_color=C_INK, body_color=C_BODY, accent=C_RUST, gap=13)

    # ================= SLIDE 16: CHAPTER 04 DIVIDER =================
    pg += 1
    add_cinema_divider(
        prs, 4, "月面建筑主体设计\n极端防护与室内精装",
        "3.0 km × 2.2 km 站区总体布局\n“2.8 m 榫卯月壤砖 + 气凝胶 + Kevlar 内胆”三层解耦双壳穹顶\n热控、辐射、力学定量校核与三层人因精装管网",
        "assets/generated/habitat_cutaway_interior.jpg", pg,
        "【镜16 · 章节转场】着陆坪建好后，真正的重头戏来了：在真空、强辐射、昼夜温差 300 度的月球上，房子该怎么盖、里面又该怎么住？"
    )

    # ================= SLIDE 17: MASTER SITE PLAN =================
    s = new_slide("04  站区总平面规划", "南极主站（SR-CR1）3.0 km × 2.2 km 工程总平面布置",
                  "【镜17 · 站区总平】整个南极主站按“安全隔离、无尘串联”规划：西边 1.5 公里是火箭着陆港；正中是六星花瓣互联的居住科研群；北边高脊立 2 兆瓦垂直光伏塔；东北 1.15 公里外是核电安全隔离区；东南由磁浮轨直连制水厂和阴影区冰矿。")
    add_img_fit(s, "assets/charts/fig05_base_master_plan_2d.png", 0.52, 1.20, 12.29, 5.72)

    # ================= SLIDE 18: DOUBLE-SHELL HABITAT (EDGE-TO-EDGE DARK SPLIT) =================
    s = new_slide("04  核心建筑结构", "“玄穹”双壳穹顶：把气压、保温和防辐射拆给三层各自承担",
                  "【镜18 · 双壳结构】在月球盖房子有个最拧巴的力学矛盾：舱内 1 个大气压往外鼓，需要抗拉；但月壤砖像石头一样耐压却怕拉。所以我们把功能彻底解耦——里层充气囊兜气压、中层气凝胶隔温减震、外层 2.8 米榫卯砖壳挡辐射和微陨石。",
                  dark=True)
    add_img_cover(s, "assets/generated/habitat_cutaway_interior.jpg", 0.58, 1.26, 7.55, 5.58, focal_x=0.5, focal_y=0.5)
    layers = [
        ("OUTER · 最外层", "2.8 m 中式榫卯烧结月壤砖拱壳",
         "抗压 58 MPa（普通红砖 3 倍以上，参考华科丁烈云团队经天舟八号上行、神舟二十一号返回在轨验证的模拟月壤砖工艺）；悬链曲面纯受压，专职阻挡辐射、陨石与剧烈温差。", C_GOLD),
        ("MIDDLE · 缓冲层", "120 mm 真空气凝胶 + 多层绝热毯",
         "真空下导热系数低至 0.015 W/(m·K)；同时柔性吸收外层砖壳的月震微动与热胀冷缩，避免应力传到气密内胆。", C_CYAN),
        ("INNER · 气密层", "12 mm Kevlar-Vectran 充气内胆",
         "折叠运抵月面后 3 小时充气成型（Ø12 m × 9.2 m 三层复式），独立承受 101.3 kPa 舱压（安全系数 55.3×），内衬 50 mm 高密度聚乙烯慢化中子。", C_GOLD),
    ]
    for i, (tag, head, desc, acc) in enumerate(layers):
        cy = 1.32 + i * 1.88
        if i > 0:
            add_rule(s, 8.45, cy - 0.14, 4.30, color=C_DARK_LINE)
        add_text(s, 8.45, cy, 4.30, 0.25, tag, size=9.2, bold=True, color=acc, font=FONT_MONO)
        add_text(s, 8.45, cy + 0.27, 4.30, 0.34, head, size=12.8, bold=True, color=C_WHITE, font=FONT_SERIF)
        add_text(s, 8.45, cy + 0.65, 4.30, 1.05, desc, size=10.1, color=C_MIST, line_spacing=1.35)

    # ================= SLIDE 19: MORTISE-TENON ROBOTIC MASONRY =================
    s = new_slide("04  无水砌筑工艺", "零水泥、零胶水：1,120℃ 原位烧砖与六足机器人榫卯干砌",
                  "【镜19 · 榫卯干砌】月球上没有水泥也没有水拌砂浆，怎么把几万块砖稳稳垒成 17.6 米宽的穹顶？我们把中国传统榫卯结构搬上了月球：用太阳聚光和微波把月壤直接烧成带燕尾榫和顶部抗剪键的砖块，六台六足机器人并行干砌，120 天就能封顶。")
    add_img_cover(s, "assets/generated/mortise_tenon_brick_assembly.jpg", 0.58, 1.26, 7.80, 5.58, focal_x=0.45, focal_y=0.5)
    add_text(s, 8.70, 1.32, 4.05, 0.42, "四步无人砌筑闭环", size=15.0, bold=True, color=C_INK, font=FONT_SERIF)
    add_rule(s, 8.70, 1.82, 4.05, color=C_BRONZE, thickness=0.025)
    add_editorial_items(s, 8.70, 2.02, 4.05, 4.75, [
        ("聚光 + 微波烧结制砖", "筛取 <1 mm 玄武岩月壤，1,120℃ 液相烧结成型，抗压 58 MPa，单窑日产 180 块。"),
        ("六自由度榫卯自锁", "侧面燕尾榫防水平拉脱，顶面八边形抗剪键防 5.5 级月震错层（附可打印 1:2 STL 模型）。"),
        ("视觉与超声全数质检", "出窑自动测距（±0.5 mm）并超声探伤，裂纹次品当场粉碎回炉，零废料浪费。"),
        ("六扇区并行力控干砌", "6 台“玄蛛”六足机器人激光导引协同砌筑，定位精度 ±1.5 mm，120 天封顶一座穹顶。")
    ], size=10.6, head_color=C_INK, body_color=C_BODY, accent=C_BRONZE, gap=13)

    # ================= SLIDE 20: EXTREME ENV VERIFICATION =================
    s = new_slide("04  极端环境校核", "热波衰减、空间辐射屏蔽与结构力学三项定量验算",
                  "【镜20 · 物理验算】三组核心物理计算验证了这套双壳结构的可靠性：月壤导热极慢，热波趋肤深度不到 10 厘米，2.8 米砖壳把 300 度外温波动彻底挡在门外，室内恒温 21 度、稳态热损只有 3.85 千瓦，约两台家用空调的功率；辐射和力学安全系数同样大幅留有余量。")
    add_img_fit(s, "assets/charts/fig06_habitat_structural_thermal_fem.png", 0.52, 1.18, 12.29, 4.55)
    add_metric_strip(s, 5.84, [
        ("21.0 ± 0.4℃", "室内恒温 · 热损 3.85 kW", "热趋肤深度 0.099 m，衰减 300℃ 外温", C_RUST),
        ("28.9 mSv/yr", "舱内年 GCR 辐射剂量", "546 g/cm² 屏蔽，远低于 50 mSv 红线", C_BRONZE),
        ("0.17 mSv", "强太阳质子风暴剂量", "极端 SPE 粒子冲击近乎完全阻断", C_SAGE),
        ("55.3× / 313×", "内胆与砖拱安全系数", "可抵御 0.05g 月震与高速微陨石", C_TEAL),
    ])

    # ================= SLIDE 21: INTERIOR ARCHITECTURE (CLEAN THREE-DECK STACK) =================
    s = new_slide("04  室内精装与人因", "Ø12 m 三层栖息舱：洁污分层装修与长期驻留心理舒缓",
                  "【镜21 · 舱内人因设计】航天员要在这里连续工作半年以上，房子绝不能做成冰冷压抑的铁罐子。单人净居住容积达到 107.5 立方米，三层按“底层机电防尘、中层舒居康养、顶层科研绿洲”明确分层。",
                  subtitle="单舱净居住容积 860 m³（8 人常驻 · 107.5 m³/人），以声学、节律光与亲生物空间缓解长期密闭焦虑。")
    decks = [
        ("DECK 03", "+6.4 m", "科研与亲生物氧吧", C_SAGE, [
            ("立体绿色种植墙", "螺旋藻管阵与气雾培蔬菜形成自然绿视率，降低长期封闭心理压力 >40%。"),
            ("实验与指挥区", "布置月壤密闭手套箱、1/6g 生命科学台及数字孪生指挥席，顶部配光纤导光天窗引入真实阳光。")
        ]),
        ("DECK 02", "+3.2 m", "舒居生活与康养层", C_BRONZE, [
            ("静音私密睡眠舱", "4 间独立舱室采用阻燃仿桦木微孔吸声板，背景噪声压至 <42 dB（远低于 ISS 的 65 dB）。"),
            ("节律光与抗失重", "2700K–6500K 模拟地球 24 小时节律照明克服永昼失眠；配套短臂离心健身、微雾卫浴与 8K 社交餐厅。")
        ]),
        ("DECK 01", "+0.0 m", "防尘气闸与机电层", C_TEAL, [
            ("Suitport 后入气闸", "4 套外挂后入式航天服接口 + EDS 静电除尘风幕，将 99% 锋利月尘挡在居住区外。"),
            ("机电与固废隔离", "集中布置水循环机、400V 直流配电、72 h 固态电池 UPS 及真空集便/超临界氧化处理室，洁污完全分离。")
        ]),
    ]
    for i, (code, elev, title, col, items) in enumerate(decks):
        cy = 1.54 + i * 1.78
        if i > 0:
            add_rule(s, 0.58, cy - 0.14, 12.17, color=C_LINE)
        # Left architectural elevation indicator (open, clean)
        add_rect(s, 0.58, cy + 0.04, 0.08, 1.38, fill_rgb=col)
        add_text(s, 0.82, cy + 0.02, 2.75, 0.30, f"{code}  ·  {elev}", size=10.5, bold=True, color=col, font=FONT_MONO)
        add_text(s, 0.82, cy + 0.36, 2.75, 0.44, title, size=15.0, bold=True, color=C_INK, font=FONT_SERIF)
        add_vrule(s, 3.68, cy + 0.04, 1.38, color=C_LINE)
        add_editorial_items(s, 3.94, cy + 0.04, 8.80, 1.48, items, size=10.8, head_color=C_INK, body_color=C_BODY, accent=col, gap=8)

    # ================= SLIDE 22: FLOOR PLAN & 5 MEP PIPELINES =================
    s = new_slide("04  平面与五大管网", "三层圆形平面布局与中央核心筒五大机电/生保管线",
                  "【镜22 · 五大管网】为了方便检修又不占用生活空间，我们在圆舱正中央设置了直径 2.7 米的双冗余核心管井，把 400V 直流供电、三级循环水网、环控风道、水-氨双回路热控和真空黑水排泄物管线集约贯通三层，所有接口都支持快插更换。")
    add_img_fit(s, "assets/charts/fig07_habitat_interior_mep_blueprint.png", 0.52, 1.20, 12.29, 5.72)

    # ================= SLIDE 23: CHAPTER 05 DIVIDER =================
    pg += 1
    add_cinema_divider(
        prs, 5, "无人建造装备谱系与\n群体智能协同",
        "六大谱系 51 台月面机器人流水线自主施工\n引入 NASA NIAC FLOAT 柔性磁浮铁路破解月尘轮轴磨蚀\nL1–L5 分层自治应对 2.6 s 时延 + 实飞级 EDS 静电防尘",
        "assets/generated/robot_fleet_lineup.jpg", pg,
        "【镜23 · 章节转场】房子画得再好，前几年月球上是没有建筑工人的。谁来把这些工程真正干出来？接下来看我们的无人建造装备集群。"
    )

    # ================= SLIDE 24: 6-ROBOT FLEET SHOWCASE =================
    s = new_slide("05  无人装备谱系", "六大功能谱系、共 51 台无人建造装备配置总览",
                  "【镜24 · 51台装备谱系】我们按照“勘测、挖土、砌砖、烧结、运输、采矿”六道工序，配置了 51 台专业分工的机器人，每款机型都对标了全球最新的航天验证原型，避免纸上谈兵。")
    add_img_fit(s, "assets/generated/robot_fleet_lineup.jpg", 0.58, 1.18, 12.17, 3.12)
    add_editorial_table(
        s, 0.58, 4.42, 12.17, 2.50,
        ["代号", "装备名称", "技术原型对标", "单重 / 功率", "编队", "核心月面施工任务"],
        [
            ["WS-S1", "玄瞳 · 巡检跳跃器", "ETH MoonWalker + 嫦娥七号", "85 kg / 320 W", "×8", "5 cm LiDAR 精测、PSR 跳跃探冰、砖体超声质检"],
            ["WS-E2", "玄犁 · 双滚筒挖掘机", "NASA RASSOR / IPEx", "420 kg / 1.8 kW", "×6", "1/6g 零反力连续挖土、场地推平（产能 12 t/h）"],
            ["WS-A3", "玄蛛 · 六足拼装蛛", "华科“月蛛” + ATHLETE", "680 kg / 2.4 kW", "×6", "±1.5 mm 榫卯砖干砌、管线快插、光伏塔吊装"],
            ["WS-P4", "玄熔 · 双模打印车", "ICON Olympus + ESA", "1,450 kg / 18 kW", "×4", "聚光/微波烧结着陆坪与 8 m 防爆护堤（0.45 m³/h）"],
            ["WS-F5", "玄驭 · FLOAT 磁浮车", "NASA JPL NIAC FLOAT", "120 kg / 0 W 无源", "×24", "无轮无尘抗磁浮重载转运（全线日运力 120 t）"],
            ["WS-H6", "玄矿 · 氦-3 采掘车", "Interlune 100 t/h 原型", "3,800 kg / 65 kW", "×3", "静海高钛月壤连续筛分、700℃ 脱气提氦（100 t/h）"]
        ], font_size=8.6, col_widths=[0.90, 2.05, 2.35, 1.55, 0.65, 4.67]
    )

    # ================= SLIDE 25: FLOAT LUNAR MAGLEV RAILWAY (DARK SPLIT) =================
    s = new_slide("05  无尘月面交通", "FLOAT 柔性磁浮铁路：没有车轮，彻底绕开月尘轴承磨蚀",
                  "【镜25 · FLOAT 磁浮轨】在月球上开车最怕的不是没电，而是像玻璃碴一样的月尘钻进车轮轴承。我们引入 NASA JPL 的 FLOAT 方案：把三层超薄磁浮膜像铺地毯一样直接铺在月壤上，货车不带轮子也不带电池，悬浮 15 毫米安静滑行，一天能运 120 吨。",
                  dark=True)
    add_img_cover(s, "assets/generated/float_railway_logistics.jpg", 0.58, 1.26, 7.60, 5.58, focal_x=0.5, focal_y=0.55)
    add_img_fit(s, "assets/official/nasa_jpl_float_railway.png", 8.45, 1.26, 4.30, 2.85)
    add_rule(s, 8.45, 4.26, 4.30, color=C_DARK_LINE)
    add_text(s, 8.45, 4.40, 4.30, 0.34, "为什么用柔性磁浮替代轮式卡车？", size=13.0, bold=True, color=C_GOLD, font=FONT_SERIF)
    add_editorial_items(s, 8.45, 4.82, 4.30, 2.05, [
        ("零轮轴、零扬尘", "热解石墨抗磁悬浮 15 mm，彻底避开月尘磨蚀，寿命超 10 年。"),
        ("像铺地毯一样快铺", "免道碴展放于粗平月壤，每公里仅重 1.8 t，可随时拆迁改线。"),
        ("无源托盘群控重载", "轨旁定子线性驱动，24 台无电池托盘协同实现日运 120 吨。")
    ], size=9.8, head_color=C_WHITE, body_color=C_MIST, accent=C_CYAN, gap=7)

    # ================= SLIDE 26: L1-L5 AUTONOMY & EDS DUST SHIELD =================
    s = new_slide("05  群体智能与防尘", "L1–L5 分层自主协同架构与实飞验证级 EDS 静电防尘盾",
                  "【镜26 · 自主协同与防尘】面对 2.6 秒地月时延，我们用五层架构让地球只下发高层施工目标，月面边缘超算自主派单，机器人间用 Mesh 网络去中心化防碰撞。防尘方面，全系加装 2025 年蓝幽灵号刚在月面实飞验证的 NASA 电动除尘盾 EDS，3 秒即可弹飞 95% 以上的月尘。")
    add_img_fit(s, "assets/charts/fig08_robot_swarm_architecture.png", 0.52, 1.22, 9.05, 5.65)
    add_img_fit(s, "assets/official/nasa_ksc_eds_dust_shield.jpg", 9.78, 1.22, 2.98, 2.45)
    add_rule(s, 9.78, 3.84, 2.98, color=C_LINE)
    add_text(s, 9.78, 3.98, 2.98, 0.34, "月面实飞级防尘与续航", size=12.2, bold=True, color=C_RUST, font=FONT_SERIF)
    add_editorial_items(s, 9.78, 4.40, 2.98, 2.45, [
        ("EDS 主动除尘", "1–2 kV 三相行波电脉冲（<5 W），3 秒清除 95% 以上静电月尘。"),
        ("真空固体润滑", "MoS₂ / WSe₂ 纳米膜替代液态油脂，耐受 -230℃ 极寒不冻结。"),
        ("快充 + 换电双模", "无线感应充电桩配合机械臂电池快换，实现连续作业。")
    ], size=9.6, head_color=C_INK, body_color=C_BODY, accent=C_RUST, gap=8)

    # ================= SLIDE 27: ENERGY EVOLUTION =================
    s = new_slide("06  兆瓦级能源体系", "能源三代平滑演进：高塔光伏 → 核裂变兜底 → 20 MWe 无水聚变",
                  "【镜27 · 能源演进】基地用电量从初期几十千瓦一路涨到四期的近 20 兆瓦。我们采取务实的“三代接力”：前期靠南极永昼竖向光伏，二三期用 2.4 兆瓦空间核裂变堆筑牢全天候底荷，四期引入 20 兆瓦氘氦三无水核聚变实现工业级供电跨越。")
    add_img_fit(s, "assets/charts/fig09_energy_evolution_and_fusion_dec.png", 0.52, 1.20, 12.29, 5.70)

    # ================= SLIDE 28: D-He3 NON-WATER DEC FUSION (DARK CINEMA SPLIT) =================
    s = new_slide("06  无水直接发电聚变", "为什么月球聚变不能“烧开水”：D-³He 直接能量转换（DEC）方案",
                  "【镜28 · 抛弃烧开水】月球既缺水、真空又没有空气对流，废热只能靠散热板辐射排走。如果沿用 400 K 的水蒸汽轮机发 20 兆瓦电，光散热板就要铺 3.3 万平方米，足足四个半足球场大！而氘氦三聚变 96.5% 的能量在带电粒子上，我们直接用电磁感应加静电减速把带电粒子动能变成电，净效率 76.5%、零水工质，散热面积骤降 97.5% 到 833 平方米。",
                  dark=True)
    add_img_cover(s, "assets/generated/he3_fusion_dec_plant.jpg", 0.58, 1.26, 7.55, 5.58, focal_x=0.5, focal_y=0.5)
    add_text(s, 8.45, 1.30, 4.30, 0.38, "D + ³He → ⁴He (3.6 MeV) + p (14.7 MeV)", size=12.2, bold=True, color=C_GOLD, font=FONT_SANS)
    add_rule(s, 8.45, 1.76, 4.30, color=C_GOLD, thickness=0.020)
    add_editorial_items(s, 8.45, 1.96, 4.30, 3.65, [
        ("零水工质、零汽轮机", "彻底跳过朗肯“烧开水”循环，消除高压水管月夜冻裂与涡轮高速磨蚀。"),
        ("双级直接发电（76.5%）", "脉冲 FRC 磁场膨胀感应回收（80%）+ 端部静电威尼斯百叶减速（70%）。"),
        ("散热面积骤降 97.5%", "20 MWe 废热仅 6.14 MW，620 K 高温散热翼仅需 833 m²（水蒸汽轮机需 33,270 m²）。"),
        ("极致燃料密度", "585.4 TJ/kg ³He，20 MWe 满发全年仅烧 1.20 kg 氦-3。")
    ], size=10.3, head_color=C_WHITE, body_color=C_MIST, accent=C_CYAN, gap=11)
    add_rule(s, 8.45, 5.82, 4.30, color=C_DARK_LINE)
    add_text(s, 8.45, 5.96, 4.30, 0.85,
             "工程兜底声明：三期 2.4 MWe 空间核裂变堆已可独立支撑基地常驻与商业盈利，四期聚变为高成长跨越项，无单点生存风险。",
             size=9.5, color=C_GOLD, line_spacing=1.38)

    # ================= SLIDE 29: MARE TRANQUILLITATIS HE-3 OUTPOST =================
    s = new_slide("06  静海工业副核", "静海熔岩管（EQ-MTP）：4 倍高品位氦-3 采矿与天然洞穴庇护",
                  "【镜29 · 静海氦-3 副核】聚变要烧氦-3，地球量子制冷市场更急缺氦-3，从哪采？四期我们在赤道静海高钛玄武岩区建起无人采矿副核：把控制舱和纯化设备放进 2024 年刚证实的恒温 17 度天然熔岩管里避辐射，地面 3 台百吨级采掘车全年可产出 22 公斤高纯氦-3。")
    add_img_cover(s, "assets/generated/mare_tranquillitatis_outpost.jpg", 0.58, 1.26, 7.80, 5.58, focal_x=0.5, focal_y=0.5)
    add_text(s, 8.70, 1.32, 4.05, 0.42, "静海副核的产销账", size=15.0, bold=True, color=C_INK, font=FONT_SERIF)
    add_rule(s, 8.70, 1.82, 4.05, color=C_BRONZE, thickness=0.025)
    add_editorial_items(s, 8.70, 2.02, 4.05, 4.75, [
        ("4 倍品位差距", "表层 TiO₂ 达 7.8 wt%、³He 达 21.5 ppb，是南极高地的 4 倍，采矿能耗直接缩减 75%。"),
        ("免费天然洞穴庇护", "75 m 深天窗下的百米熔岩管常年恒温 +17℃、几乎零辐射，大幅节省建造成本。"),
        ("连续脱气与低温纯化", "3 台 100 t/h 采掘车 700℃ 加热脱气，结合 Interlune 级 99.95% 低温捕集提纯。"),
        ("自用 5% · 外销 95%", "年产 22.04 kg 高纯 ³He：仅 1.20 kg 供南极 20 MWe 聚变发电，20.84 kg 外销地球创收。")
    ], size=10.6, head_color=C_INK, body_color=C_BODY, accent=C_BRONZE, gap=13)

    # ================= SLIDE 30: THREE-STAGE ELECTROCHEMICAL WATER STATION =================
    s = new_slide("07  持续运营 · 制水站", "三阶段电化学法制水站：从“带氢引水”到“零氢产水与采冰”",
                  "【镜30 · 三阶段制水站】长期驻月离不开水。我们设计了三步走的电化学制水路线：初期带 12 吨液氢当引子，1 公斤氢换 9 公斤水；中期接上中科院宁波材料所 2024 年基于嫦娥五号月壤的新发现——高温释放月壤内源氢，零地球氢每吨月壤出水 55 公斤并耦合 MRE 炼氧炼铁；远期打通极地水冰，年产 240 吨水和 210 吨推进剂。")
    add_img_fit(s, "assets/charts/fig10_electrochemical_water_isru_flow.png", 0.52, 1.20, 8.55, 5.70)
    add_img_cover(s, "assets/generated/water_isru_electrochemical_plant.jpg", 9.28, 1.22, 3.48, 2.68, focal_x=0.5, focal_y=0.5)
    add_rule(s, 9.28, 4.06, 3.48, color=C_LINE)
    add_text(s, 9.28, 4.20, 3.48, 0.34, "三阶段化学计量递进", size=12.5, bold=True, color=C_TEAL, font=FONT_SERIF)
    add_editorial_items(s, 9.28, 4.62, 3.48, 2.25, [
        ("一期 · 液氢 9 倍杠杆", "12 t 地球液氢还原钛铁矿，撬动 108 t 启动水。"),
        ("二期 · 内源氢 + MRE", "嫦娥五号实测路线：零地球氢产水 55 kg/t，联产 85 t 氧与 110 t 金属。"),
        ("三期 · 极地采冰量产", "PSR 热钻提冰，年产 240 t 水与 210 t 推进剂。")
    ], size=9.6, head_color=C_INK, body_color=C_BODY, accent=C_TEAL, gap=8)

    # ================= SLIDE 31: CELSS CLOSED-LOOP AGRICULTURE =================
    s = new_slide("07  持续运营 · 食物闭环", "“月宫-望舒”四元受控生态农业（CELSS）：让驻月人员吃上新鲜菜",
                  "【镜31 · 生态自给农业】参考北航“月宫 365”370 天高闭合实验数据，我们用 444 平方米立体气雾培种植小麦、大豆、土豆和蔬菜，搭配螺旋藻与黄粉虫转化秸秆蛋白，让 24 人常驻基地实现氧气 100%、水 98.6%、食物 88% 闭环自给。")
    add_img_fit(s, "assets/charts/fig11_celss_closed_loop_sankey.png", 0.52, 1.20, 8.30, 5.68)
    add_img_cover(s, "assets/generated/celss_lunar_greenhouse.jpg", 9.02, 1.22, 3.74, 3.00, focal_x=0.5, focal_y=0.5)
    add_rule(s, 9.02, 4.38, 3.74, color=C_LINE)
    add_text(s, 9.02, 4.52, 3.74, 0.34, "24 人常驻农业核心指标", size=12.5, bold=True, color=C_SAGE, font=FONT_SERIF)
    add_editorial_items(s, 9.02, 4.94, 3.74, 1.95, [
        ("18.5 m² / 人立体栽培", "无土气雾培日产新鲜粮蔬 38 kg，兼顾营养与心理慰藉。"),
        ("极低外部补给依赖", "全年仅需从地球补给 0.68 t 调味与特制干粮。"),
        ("月壤改良农田试验", "专设 20 m² 微生物改良月壤种植槽，为远期扩产探路。")
    ], size=9.6, head_color=C_INK, body_color=C_BODY, accent=C_SAGE, gap=8)

    # ================= SLIDE 32: DIGITAL TWIN & GOVERNANCE (DARK SPLIT) =================
    s = new_slide("07  运维与管理方针", "通导遥融合网络、AI 数字孪生运维与国际商业治理框架",
                  "【镜32 · 智慧运维与治理】基地建成后怎样长期稳健运行？硬件上依托鹊桥-LunaNet 融合网络和 AI 预测性维护，即便人员轮换空窗也能无人值守；制度上采用“政府理事会管科研安全 + 商业 SPV 独立管经营”的双轨治理。",
                  dark=True)
    add_img_cover(s, "assets/generated/digital_twin_control_hub.jpg", 0.58, 1.26, 7.55, 5.58, focal_x=0.5, focal_y=0.5)
    gov_items = [
        ("COMMUNICATION · 通导遥一体化", "鹊桥 — LunaNet 国际兼容网络",
         "月面 5G-NTN 微蜂窝覆盖全站，马拉珀特峰提供 10 Gbps 激光对地回传与亚米级月面定位导航（Lunar PNT）。", C_CYAN),
        ("OPERATIONS · 无人值守运维", "数字孪生预测性维护与原位备件",
         "AI 提前 72 小时预警电机或电解槽退化，自动触发月面金属 3D 打印备件；人员轮换空窗期可 100% 无人续存。", C_GOLD),
        ("GOVERNANCE · 国际治理机制", "主权理事会 + 商业 SPV 双轨分工",
         "多国科研机构按贡献共享实验机时与科学数据；商业 SPV 独立负责推进剂、氦-3 与港口运营，严守冷阱保护红线。", C_CYAN),
    ]
    for i, (tag, head, desc, acc) in enumerate(gov_items):
        cy = 1.36 + i * 1.86
        if i > 0:
            add_rule(s, 8.45, cy - 0.14, 4.30, color=C_DARK_LINE)
        add_text(s, 8.45, cy, 4.30, 0.25, tag, size=9.0, bold=True, color=acc, font=FONT_MONO)
        add_text(s, 8.45, cy + 0.28, 4.30, 0.34, head, size=13.0, bold=True, color=C_WHITE, font=FONT_SERIF)
        add_text(s, 8.45, cy + 0.66, 4.30, 1.00, desc, size=10.1, color=C_MIST, line_spacing=1.36)

    # ================= SLIDE 33: CONSTRUCTION TECH WORKFLOW =================
    s = new_slide("08  实施技术流程", "Stage 0–6 端到端无人自主建造工艺链与质量门控",
                  "【镜33 · 施工技术流程】在具体施工组织上，我们把整座基地拆成 Stage 0 到 Stage 6 七道连贯工序：先做轨道与地面精测、烧出着陆坪，再拉通光伏电和磁浮轨，接着无人烧砖砌穹、接通五大管网并提前种下第一茬菜——真正做到“人还没到，氧已满舱、菜已长成”。")
    add_img_fit(s, "assets/charts/fig12_construction_tech_workflow.png", 0.52, 1.20, 12.29, 5.70)

    # ================= SLIDE 34: MASTER GANTT ROADMAP =================
    s = new_slide("08  实施计划流程", "2028—2045 全周期实施甘特图与 Stage-Gate 阶段门控",
                  "【镜34 · 进度与阶段门控】这张甘特图排出了 18 年里 14 项核心工程任务的并行关系与 8 条关键路径，并设置了 2031、2035、2038 和 2044 四个硬验收节点——上一阶段没验收通过，下一阶段资金不解锁，把超支和延期锁死在门控之内。")
    add_img_fit(s, "assets/charts/fig13_master_gantt_roadmap.png", 0.52, 1.20, 12.29, 5.70)

    # ================= SLIDE 35: CAPEX & FINANCING STRUCTURE =================
    s = new_slide("09  投资与融资方案", "18 年 $24.8B CAPEX 拆分与“42-25-18-15”多元融资结构",
                  "【镜35 · 投资与融资】接下来看钱从哪来。18 年总建设投资 248 亿美元（合 1,785.6 亿人民币），年均不到 14 亿美元。我们不用单一财政硬扛，而是设计了主权拨款、商业 PPP、绿债与氦-3 预售、产业基金与文旅众筹四层组合融资。")
    add_editorial_table(
        s, 0.58, 1.32, 7.35, 4.10,
        ["投资分项（$B）", "一期", "二期", "三期", "四期", "合计", "占比"],
        [
            ["地月发射与着陆物流", "0.58", "1.38", "1.95", "2.34", "6.25", "25.2%"],
            ["气密舱精装与环控生保", "0.32", "1.98", "2.35", "2.20", "6.85", "27.6%"],
            ["无人建造与采矿机器人", "0.62", "1.25", "1.10", "1.15", "4.12", "16.6%"],
            ["光伏 / 裂变 / 无水聚变", "0.38", "1.02", "1.08", "2.00", "4.48", "18.1%"],
            ["制水 / 通信 / 应急冗余", "0.50", "1.17", "1.12", "0.31", "3.10", "12.5%"],
            ["总计 CAPEX（$B）", "2.40", "6.80", "7.60", "8.00", "24.80", "100%"]
        ], font_size=9.5, col_widths=[2.45, 0.72, 0.72, 0.72, 0.72, 0.96, 1.06]
    )
    add_rule(s, 0.58, 5.64, 7.35, color=C_BRONZE, thickness=0.022)
    add_text(s, 0.58, 5.76, 7.35, 0.44, "¥1,785.6 亿（$24.8B）  ·  年均仅 $13.8 亿", size=19.5, bold=True, color=C_INK, font=FONT_SANS)
    add_text(s, 0.58, 6.26, 7.35, 0.50, "不到国际空间站总成本的 1/6，且随 M1–M4 四个阶段门控验收分批注资。", size=10.2, color=C_MUTED)

    # Right clean vertical financing breakdown
    add_vrule(s, 8.18, 1.32, 5.42, color=C_LINE)
    add_text(s, 8.45, 1.32, 4.30, 0.40, "四层混合商业融资设计", size=14.5, bold=True, color=C_INK, font=FONT_SERIF)
    fin_items = [
        ("42%", "$10.42B", "多边主权政府专项拨款", "覆盖一二期先驱高风险基建并提供信用背书。", C_INK),
        ("25%", "$6.20B", "商业航天与能源 PPP 联投", "企业出资换取港口泊位与月面资源优先采购折扣。", C_TEAL),
        ("18%", "$4.46B", "深空绿债与 ³He/LOX 远期预售", "参考 Interlune 5 亿美元量子客户承购预付款模式。", C_BRONZE),
        ("15%", "$3.72B", "产业基金、ABS 与文旅 IP 众筹", "三期依托稳定现金流发行资产证券化，叠加科普版权。", C_SAGE),
    ]
    for i, (pct, amt, name, desc, col) in enumerate(fin_items):
        cy = 1.92 + i * 1.24
        if i > 0:
            add_rule(s, 8.45, cy - 0.12, 4.30, color=C_LINE)
        add_text(s, 8.45, cy, 1.00, 0.42, pct, size=20, bold=True, color=col, font=FONT_MONO)
        add_text(s, 9.48, cy + 0.02, 3.25, 0.30, f"{name}（{amt}）", size=10.5, bold=True, color=C_INK)
        add_text(s, 9.48, cy + 0.36, 3.25, 0.65, desc, size=9.5, color=C_BODY, line_spacing=1.32)

    # ================= SLIDE 36: FINANCIAL RETURN & SENSITIVITY =================
    s = new_slide("09  商业效益测算", "2028—2050 五大营收来源、现金流回本与五维压力测试",
                  "【镜36 · 商业回报与抗压】通过 23 年现金流折现模型测算：2034 年经营现金流转正，2045 年收回全部 248 亿美元投资，净现值 NPV 为正 68.8 亿美元，内部收益率 IRR 达到 11.46%。在运价超支 20%、氦-3 降价 30% 等五项极端压力测试下，NPV 全部保持为正。")
    add_img_fit(s, "assets/charts/fig14_financial_capex_revenue_npv.png", 0.50, 1.18, 12.33, 5.74)

    # ================= SLIDE 37: RISK FMEA & COMPLETE DELIVERABLES =================
    s = new_slide("10  风险管控与配套成果", "九类月面极端风险 FMEA 管控与立体实物 / 数字成果配套",
                  "【镜37 · 风险与成果配套】安全方面，我们对 9 类极端月面风险做了 FMEA 缓解设计，并常驻 72 小时应急返地救生艇。同时，本次课程设计同步完成了 3.8 万字报告、A2 展板、3 件水密可打印 STL 模型和离线交互三维数字孪生网页。")
    add_img_fit(s, "assets/charts/fig15_risk_fmea_matrix.png", 0.52, 1.22, 6.22, 5.62)
    add_vrule(s, 6.92, 1.28, 5.52, color=C_LINE)
    add_img_fit(s, "assets/charts/fig16_stl_3d_preview.png", 7.12, 1.22, 5.62, 3.12)
    add_rule(s, 7.12, 4.46, 5.62, color=C_LINE)
    add_text(s, 7.12, 4.60, 5.62, 0.36, "本课程设计同步交付的实物与数字配套", size=13.2, bold=True, color=C_INK, font=FONT_SERIF)
    add_editorial_items(s, 7.12, 5.04, 5.62, 1.85, [
        ("工程设计报告", "38,144 字 / 52 页正式 Word 与 PDF 报告（26 图 12 表 · 24 篇权威文献）。"),
        ("路演与展板套件", "38 页重制演示文稿 + 标准 ISO A2（300 DPI）印刷展板 + 10 分钟口播配音套件。"),
        ("3D 打印与数字孪生", "3 套水密可切片 STL 模型（穹顶 / 榫卯砖 / LOLA 南极地形）+ 交互式三维数字孪生网页。")
    ], size=9.8, head_color=C_INK, body_color=C_BODY, accent=C_BRONZE, gap=7)

    # ================= SLIDE 38: FULL-BLEED CINEMA CLOSING =================
    pg += 1
    s38 = prs.slides.add_slide(blank)
    bg38 = make_fullbleed_scrim("assets/generated/hero_base_panorama.jpg", direction="full",
                                dark_rgb=(11, 15, 23), max_alpha=215, brightness=0.80)
    s38.shapes.add_picture(bg38, Inches(0), Inches(0), width=SLIDE_W, height=SLIDE_H)
    add_rect(s38, 0, 0, 13.333, 0.055, fill_rgb=C_GOLD)
    add_rect(s38, 0, 7.445, 13.333, 0.055, fill_rgb=C_CYAN)

    add_logo_circle(s38, "assets/generated/logo_wangshu_arc.jpg", 5.92, 0.86, 1.48)
    add_text(s38, 1.0, 2.62, 11.33, 0.90, "前望舒使先驱兮 · 织玄穹以筑月宫", size=35, bold=True,
             color=C_WHITE, font=FONT_SERIF, align=PP_ALIGN.CENTER)
    add_text(s38, 1.6, 3.62, 10.13, 0.72,
             "“望舒·玄穹”国际月球科研站（WANGSHU-ARC）\n一座建得起、住得稳、产得出、也能自我造血的月球科研与工业母港",
             size=14.0, color=C_GOLD, font=FONT_SANS, align=PP_ALIGN.CENTER, line_spacing=1.45)
    add_rule(s38, 4.90, 4.68, 3.53, color=C_DARK_LINE, thickness=0.018)
    add_text(s38, 1.5, 5.00, 10.33, 1.05, "感谢各位老师与同学聆听\n欢迎批评指正 · 进入问答与 3D 数字孪生演示",
             size=20.0, bold=True, color=C_WHITE, font=FONT_SERIF, align=PP_ALIGN.CENTER, line_spacing=1.45)
    add_text(s38, 1.5, 6.55, 10.33, 0.38, "《无人自主建造系统》课程综合设计  ·  2026 年 12 月  ·  38 / 38",
             size=9.8, color=C_SOFT_DARK, font=FONT_SANS, align=PP_ALIGN.CENTER)
    set_notes(s38, "【镜26 · 结语】前望舒使先驱兮，织玄穹以筑月宫。希望这份设计能向大家证明，月球建站不只停留在科幻想象里，而是每一笔物理账和经济账都能算通的工程蓝图。感谢各位老师和同学，欢迎大家提问和体验我们的三维数字孪生系统！")

    out_pptx = os.path.join(DELIV_DIR, "望舒玄穹_国际月球科研站路演汇报.pptx")
    prs.save(out_pptx)
    print(f"SUCCESS! Saved Redesigned 38-Slide Editorial Pitch Deck: {out_pptx} (Total slides: {len(prs.slides)})")


if __name__ == "__main__":
    build_deck()
