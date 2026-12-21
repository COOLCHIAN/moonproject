#!/usr/bin/env python3
"""
Generate Architecture-School Thesis Exhibition Board (ISO A2 Portrait: 420mm x 594mm)
for WANGSHU-ARC (望舒·玄穹) International Lunar Research Station.

Design philosophy:
  - Authentic Tsinghua / Tongji / ETH Zurich graduation exhibition board aesthetic
  - Warm archival gallery paper (#F5F3EE) + full-bleed cosmic hero masthead (#060910)
  - Zero Bootstrap/PPT rounded cards or drop shadows; pure Swiss 12-column grid,
    hairline rules, generous negative space, and unified architectural drawing language
  - Noto Serif CJK SC display + Noto Sans CJK SC technical body + DejaVu Sans Mono specs
  - Bilinear-smoothed real NASA LRO LOLA elevation contour wash + pure-white-normalized
    studio robot lineup seamlessly blended onto gallery paper + 100% pure-vector inline SVG
    masterplan, cutaway elevation datums, floor plans, workflow, metabolism & DCF curves
  - Outputs exact ISO A2 pure-vector PDF (420x594mm) + crisp 300 DPI PNG
"""

import json
import math
import os
import subprocess
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image

BASE = "/home/antigravity/COOLCHIAN/moonproject"
DATA_PATH = os.path.join(BASE, "data", "master_specs.json")
DELIV_DIR = os.path.join(BASE, "deliverables")
SCRATCH = os.path.join(BASE, "scratch_qc")
os.makedirs(DELIV_DIR, exist_ok=True)
os.makedirs(SCRATCH, exist_ok=True)

with open(DATA_PATH, "r", encoding="utf-8") as f:
    M = json.load(f)


def img_uri(rel_path):
    return "file://" + os.path.join(BASE, rel_path)


def prepare_clean_robot_lineup():
    """
    Normalize the cool-grey studio background of robot_fleet_lineup.jpg to pure #FFFFFF
    so mix-blend-mode: multiply dissolves the backdrop 100% seamlessly onto warm gallery paper!
    """
    src = os.path.join(BASE, "assets", "generated", "robot_fleet_lineup.jpg")
    im = Image.open(src).convert("RGB")
    arr = np.asarray(im, dtype=np.float32)

    # Sample top studio backdrop tone (~236, 238, 241) and stretch bright neutrals cleanly to 255
    bg = np.percentile(arr[:40, :, :].reshape(-1, 3), 80, axis=0)
    # Per-channel gentle white-point normalization so backdrop >= bg maps cleanly to 255
    scaled = np.clip(arr / bg[None, None, :] * 255.0, 0, 255)
    # Softly lift very-near-white background pixels (>242) to pure 255 while keeping crisp shadows
    lum = scaled.mean(axis=2, keepdims=True)
    sat = scaled.max(axis=2, keepdims=True) - scaled.min(axis=2, keepdims=True)
    bg_mask = np.clip((lum - 234.0) / 14.0, 0.0, 1.0) * np.clip((18.0 - sat) / 12.0, 0.0, 1.0)
    out = scaled * (1.0 - bg_mask) + 255.0 * bg_mask

    # Crop slightly tighter top/bottom studio dead space so the 6 robots fill the stage monumentally
    h, w, _ = out.shape
    out_crop = out[int(h * 0.24):int(h * 0.78), int(w * 0.01):int(w * 0.99)]
    out_path = os.path.join(SCRATCH, "robot_lineup_purewhite.png")
    Image.fromarray(out_crop.astype(np.uint8)).save(out_path, "PNG", optimize=True)
    return out_path


def generate_arch_lola_polar_map():
    """
    Generate a silky-smooth bilinear-interpolated architectural mineral-wash + drafting-ink
    topographic contour map of the Lunar South Pole (80°S–90°S) from real NASA LRO LOLA LDEM data.
    """
    tif_path = os.path.join(BASE, "assets", "official", "lola_global_ldem_4.tif")
    dem = np.asarray(Image.open(tif_path), dtype=np.float32)  # (720, 1440), native km
    nlat, nlon = dem.shape

    R_moon = 1737.4
    N = 640
    lim = 305.0
    xs = np.linspace(-lim, lim, N)
    ys = np.linspace(-lim, lim, N)
    XX, YY = np.meshgrid(xs, ys)
    RR = np.hypot(XX, YY)
    lon_deg = (np.degrees(np.arctan2(XX, YY)) + 360.0) % 360.0
    lat_deg = -90.0 + np.degrees(RR / R_moon)

    # Bilinear interpolation (eliminates all polar pixel blockiness!)
    row_f = np.clip((90.0 - lat_deg) / 180.0 * (nlat - 1), 0, nlat - 1.001)
    col_f = (((lon_deg + 180.0) % 360.0) / 360.0 * nlon) % nlon
    r0 = np.floor(row_f).astype(int)
    r1 = np.minimum(r0 + 1, nlat - 1)
    c0 = np.floor(col_f).astype(int) % nlon
    c1 = (c0 + 1) % nlon
    dr = row_f - r0
    dc = col_f - np.floor(col_f)

    z = (
        dem[r0, c0] * (1 - dr) * (1 - dc)
        + dem[r0, c1] * (1 - dr) * dc
        + dem[r1, c0] * dr * (1 - dc)
        + dem[r1, c1] * dr * dc
    )

    # Subtle architectural directional hillshade from lunar grazing sun (NW) for tactile relief
    gy, gx = np.gradient(z, 2 * lim / N)
    shade = np.clip(0.86 + 0.18 * (-gx * 0.7 - gy * 0.7), 0.72, 1.10)

    mask = RR > 300.0
    z_masked = np.ma.masked_where(mask, z)

    arch_cmap = LinearSegmentedColormap.from_list(
        "arch_lunar",
        [
            (0.00, "#183642"),  # deep PSR cold trap (-6 km)
            (0.28, "#385F6B"),  # low basin (-3 km)
            (0.50, "#889492"),  # lunar mid-datum (0 km)
            (0.72, "#C8BEB0"),  # highland stone (+2 km)
            (0.88, "#DFC69B"),  # sunlit ridge (+4 km)
            (1.00, "#F0E5CF"),  # peak crest (+6 km)
        ],
    )
    norm_z = np.clip((z + 5.8) / 11.6, 0.0, 1.0)
    rgba = arch_cmap(norm_z)
    rgba[..., :3] = np.clip(rgba[..., :3] * shade[..., None], 0.0, 1.0)
    rgba[mask, 3] = 0.0

    fig = plt.figure(figsize=(4.6, 4.6), dpi=360, facecolor="none")
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96], facecolor="none")
    ax.imshow(rgba, extent=[-lim, lim, -lim, lim], origin="lower", interpolation="bicubic")

    # Crisp smooth drafting-ink elevation contour lines every 1.2 km
    ax.contour(
        XX,
        YY,
        z_masked,
        levels=np.arange(-4.8, 5.5, 1.2),
        colors="#161D29",
        linewidths=0.42,
        alpha=0.35,
    )
    # Polar latitude rings (88°S, 85°S, 82°S, 80°S)
    theta = np.linspace(0, 2 * np.pi, 360)
    for lat_ring, lw, ls in [(-88, 0.55, "--"), (-85, 0.55, "--"), (-82, 0.55, "--"), (-80, 1.0, "-")]:
        rad = R_moon * math.radians(90.0 + lat_ring)
        ax.plot(rad * np.cos(theta), rad * np.sin(theta), color="#141923", lw=lw, ls=ls, alpha=0.52 if lat_ring != -80 else 0.85)

    ax.plot([-300, 300], [0, 0], color="#141923", lw=0.38, alpha=0.25)
    ax.plot([0, 0], [-300, 300], color="#141923", lw=0.38, alpha=0.25)

    ax.set_xlim(-308, 308)
    ax.set_ylim(-308, 308)
    ax.set_aspect("equal")
    ax.axis("off")

    out_png = os.path.join(SCRATCH, "arch_lola_sp_map.png")
    fig.savefig(out_png, dpi=360, transparent=True)
    plt.close(fig)
    return out_png


def site_xy(lat_deg, lon_deg):
    """Project (lat, lon) to 320x320 box centered at (160, 160), R=300km -> 144px."""
    R_moon = 1737.4
    r_km = R_moon * math.radians(90.0 + lat_deg)
    scale = 144.0 / 300.0
    rad = math.radians(lon_deg)
    x = 160.0 + r_km * math.sin(rad) * scale
    y = 160.0 - r_km * math.cos(rad) * scale
    return x, y


def build_site_map_svg(map_png_path):
    """Pure vector architectural annotation layer over smooth LOLA polar contour wash."""
    cr_x, cr_y = site_xy(-89.45, -137.40)
    shk_x, shk_y = site_xy(-89.70, 129.20)
    mlt_x, mlt_y = site_xy(-86.02, 2.90)
    dg2_x, dg2_y = site_xy(-88.31, -88.30)
    cab_x, cab_y = site_xy(-84.90, -35.50)

    s = 212.0 / 320.0
    ox, oy = 8.0, 8.0
    p_cr = (ox + cr_x * s, oy + cr_y * s)
    p_shk = (ox + shk_x * s, oy + shk_y * s)
    p_mlt = (ox + mlt_x * s, oy + mlt_y * s)
    p_dg2 = (ox + dg2_x * s, oy + dg2_y * s)
    p_cab = (ox + cab_x * s, oy + cab_y * s)

    return f"""
    <svg viewBox="0 0 434 228" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <!-- Bilinear-Smoothed Real NASA LOLA South Pole Mineral-Wash Contour Map -->
      <image href="file://{map_png_path}" x="8" y="8" width="212" height="212" />

      <!-- Polar ring labels -->
      <g font-family="DejaVu Sans Mono, monospace" font-size="7.2" fill="#2A3240" text-anchor="middle">
        <text x="114" y="8" font-weight="bold">0° 对地方向 (EARTH)</text>
        <text x="114" y="38" fill="#F5F3EE" font-weight="bold">82°S</text>
        <text x="114" y="65" fill="#F5F3EE" font-weight="bold">85°S</text>
        <text x="114" y="96" fill="#F5F3EE" font-weight="bold">88°S</text>
      </g>

      <!-- Callout leaders cleanly routed outside the polar disc -->
      <!-- SR-MLT Relay -->
      <polyline points="{p_mlt[0]:.1f},{p_mlt[1]:.1f} 198,48 228,48" fill="none" stroke="#1E6B7B" stroke-width="1.0" />
      <polygon points="{p_mlt[0]:.1f},{p_mlt[1]-4.5:.1f} {p_mlt[0]-4:.1f},{p_mlt[1]+3.5:.1f} {p_mlt[0]+4:.1f},{p_mlt[1]+3.5:.1f}" fill="#1E6B7B" stroke="#F5F3EE" stroke-width="1.0"/>

      <!-- SR-CAB (cleanly parked in top-left open paper corner — ZERO overlap with rim!) -->
      <circle cx="{p_cab[0]:.1f}" cy="{p_cab[1]:.1f}" r="3.2" fill="#4A5260" stroke="#F5F3EE" stroke-width="0.9"/>
      <polyline points="{p_cab[0]:.1f},{p_cab[1]:.1f} 44,32 4,32" fill="none" stroke="#4A5260" stroke-width="0.8"/>
      <text x="4" y="21" font-family="DejaVu Sans Mono" font-size="7.2" fill="#2A3240" font-weight="bold">SR-CAB</text>
      <text x="4" y="30" font-family="Noto Sans CJK SC" font-size="7.0" fill="#525B6B">卡比厄斯</text>

      <!-- SR-DG2 -->
      <rect x="{p_dg2[0]-3:.1f}" y="{p_dg2[1]-3:.1f}" width="6" height="6" fill="#2D7A6E" stroke="#F5F3EE" stroke-width="0.9"/>

      <!-- SR-SHK -->
      <circle cx="{p_shk[0]:.1f}" cy="{p_shk[1]:.1f}" r="3.5" fill="#B57824" stroke="#F5F3EE" stroke-width="1.0"/>
      <polyline points="{p_shk[0]:.1f},{p_shk[1]:.1f} 184,162 228,162" fill="none" stroke="#B57824" stroke-width="0.95" />

      <!-- SR-CR1 Primary Site (Hero Vermilion Crosshair) -->
      <circle cx="{p_cr[0]:.1f}" cy="{p_cr[1]:.1f}" r="8.5" fill="none" stroke="#B8432E" stroke-width="1.05" stroke-dasharray="2.5 1.8"/>
      <circle cx="{p_cr[0]:.1f}" cy="{p_cr[1]:.1f}" r="4.0" fill="#B8432E" stroke="#F5F3EE" stroke-width="1.2"/>
      <polyline points="{p_cr[0]:.1f},{p_cr[1]:.1f} 172,104 228,104" fill="none" stroke="#B8432E" stroke-width="1.25" />

      <!-- Right Side Editorial Site Legend & Dual-Node Strategic Callout -->
      <g font-family="Noto Sans CJK SC, sans-serif">
        <defs>
          <linearGradient id="elevGrad" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stop-color="#183642"/>
            <stop offset="30%" stop-color="#385F6B"/>
            <stop offset="55%" stop-color="#889492"/>
            <stop offset="80%" stop-color="#C8BEB0"/>
            <stop offset="100%" stop-color="#F0E5CF"/>
          </linearGradient>
        </defs>
        <text x="234" y="14" font-size="7.3" fill="#525B6B" font-family="DejaVu Sans Mono, monospace">LOLA DEM ELEVATION (km)</text>
        <rect x="234" y="18" width="190" height="5.5" fill="url(#elevGrad)" stroke="#94A3B8" stroke-width="0.4"/>
        <text x="234" y="31" font-size="7.0" fill="#525B6B" font-family="DejaVu Sans Mono, monospace">-6</text>
        <text x="296" y="31" font-size="7.0" fill="#525B6B" font-family="DejaVu Sans Mono, monospace">-2</text>
        <text x="358" y="31" font-size="7.0" fill="#525B6B" font-family="DejaVu Sans Mono, monospace">+2</text>
        <text x="424" y="31" font-size="7.0" fill="#525B6B" font-family="DejaVu Sans Mono, monospace" text-anchor="end">+6 km</text>

        <text x="234" y="50" font-size="8.6" font-weight="bold" fill="#1E6B7B">▲ SR-MLT 马拉珀特峰顶（中继）</text>
        <text x="234" y="62" font-size="7.7" fill="#4A5260">86.02°S · 海拔 +4.85 km · 对地直连 89%</text>
        <text x="234" y="73" font-size="7.5" fill="#64748B">全天候光/微波接力，补盲南极通信</text>

        <line x1="234" y1="84" x2="426" y2="84" stroke="#CFC9BC" stroke-width="0.6"/>
        <text x="234" y="100" font-size="9.4" font-weight="bold" fill="#B8432E">★ SR-CR1 沙克尔顿连接脊（主站 #1）</text>
        <text x="234" y="113" font-size="8.0" font-weight="bold" fill="#141923">TOPSIS Ci = 0.7533  |  光照 93.8%</text>
        <text x="234" y="125" font-size="7.7" fill="#4A5260">89.45°S, 137.40°W · 坡度 4.8° 宽阔缓台</text>
        <text x="234" y="136" font-size="7.7" fill="#4A5260">距微冷阱 2.4 km · 距沙克尔顿冰坑 6.8 km</text>

        <line x1="234" y1="147" x2="426" y2="147" stroke="#CFC9BC" stroke-width="0.6"/>
        <text x="234" y="162" font-size="8.2" font-weight="bold" fill="#9A631B">● SR-SHK 沙克尔顿坑缘（#2 / Ci 0.682）</text>
        <text x="234" y="173" font-size="7.5" fill="#4A5260">距冰最近(1.2km)但坡度8.5°受限，作采冰靶区</text>

        <line x1="234" y1="184" x2="426" y2="184" stroke="#141923" stroke-width="0.7" stroke-dasharray="3 2"/>
        <text x="234" y="198" font-size="8.6" font-weight="bold" fill="#141923">◆ 双核联动：EQ-MTP 静海熔岩管副核</text>
        <text x="234" y="210" font-size="7.7" fill="#4A5260">8.33°N, 33.22°E · 洞穴恒温 +17℃ 零辐射</text>
        <text x="234" y="221" font-size="7.7" fill="#B57824" font-weight="bold">高钛月壤 ³He 21.5 ppb (4×南极) · 亚轨道联运</text>
      </g>
    </svg>
    """


def build_site_profile_svg():
    """Architectural site section cut + minimal AHP-TOPSIS ranking strip (generous headroom!)."""
    sites_top = [
        ("SR-CR1 连接脊", 0.753, "#B8432E"),
        ("SR-SHK 沙克尔顿", 0.682, "#64748B"),
        ("SR-DG2 德格拉什", 0.637, "#7D8796"),
        ("SR-MLT 马拉珀特", 0.518, "#1E6B7B"),
        ("EQ-MTP 静海洞穴", 0.303, "#B57824"),
    ]
    bars_svg = []
    for idx, (lbl, ci, col) in enumerate(sites_top):
        y = 22 + idx * 17.5
        w = ci * 90.0
        bars_svg.append(
            f'<text x="244" y="{y+9}" font-size="7.5" fill="#141923" font-weight="{"bold" if idx==0 else "normal"}">{lbl}</text>'
            f'<rect x="313" y="{y+1.5}" width="{w:.1f}" height="8.5" fill="{col}" opacity="{"0.95" if idx in (0,3,4) else "0.55"}"/>'
            f'<text x="{317+w:.1f}" y="{y+9}" font-family="DejaVu Sans Mono" font-size="7.3" fill="{col}" font-weight="bold">{ci:.3f}</text>'
        )

    return f"""
    <svg viewBox="0 0 434 118" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <pattern id="earthHatch" width="6" height="6" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">
          <line x1="0" y1="0" x2="0" y2="6" stroke="#9B9384" stroke-width="0.7" opacity="0.55"/>
        </pattern>
      </defs>

      <!-- Left: Architectural Terrain Section Cut (clear 16px separation between title & peak callout!) -->
      <text x="6" y="11" font-family="Noto Sans CJK SC" font-size="8.0" font-weight="bold" fill="#141923">A–A' 南极连接脊—永久阴影区地形纵剖面</text>
      <!-- PSR shading -->
      <rect x="6" y="24" width="52" height="78" fill="#1E6B7B" opacity="0.11"/>
      <rect x="166" y="24" width="60" height="78" fill="#1E6B7B" opacity="0.14"/>
      <!-- Sunlit plateau band -->
      <rect x="82" y="24" width="54" height="78" fill="#B57824" opacity="0.10"/>

      <!-- Terrain profile polygon -->
      <path d="M 6,74 Q 26,95 44,84 Q 72,56 108,44 Q 134,48 156,70 Q 180,97 202,95 L 226,76 L 226,102 L 6,102 Z"
            fill="url(#earthHatch)" stroke="none"/>
      <path d="M 6,74 Q 26,95 44,84 Q 72,56 108,44 Q 134,48 156,70 Q 180,97 202,95 L 226,76"
            fill="none" stroke="#141923" stroke-width="1.6"/>
      <line x1="6" y1="102" x2="226" y2="102" stroke="#141923" stroke-width="0.7"/>

      <!-- Grazing sunlight rays across 15m VSAT tower -->
      <line x1="108" y1="44" x2="108" y2="32" stroke="#B8432E" stroke-width="1.8"/>
      <line x1="56" y1="33" x2="156" y2="33" stroke="#B57824" stroke-width="0.8" stroke-dasharray="3 2"/>
      <circle cx="108" cy="44" r="3.2" fill="#B8432E" stroke="#F5F3EE" stroke-width="0.9"/>

      <!-- Section Callouts (ZERO overlap!) -->
      <text x="108" y="27" font-family="Noto Sans CJK SC" font-size="7.4" font-weight="bold" fill="#B8432E" text-anchor="middle">SR-CR1 (+1.98km · 15m塔光照93.8%)</text>
      <text x="31" y="54" font-family="Noto Sans CJK SC" font-size="7.1" fill="#1E6B7B" text-anchor="middle" font-weight="bold">德格拉什冷阱</text>
      <text x="31" y="64" font-family="DejaVu Sans Mono" font-size="6.7" fill="#1E6B7B" text-anchor="middle">2.4km · -230℃</text>
      <text x="196" y="58" font-family="Noto Sans CJK SC" font-size="7.1" fill="#1E6B7B" text-anchor="middle" font-weight="bold">沙克尔顿 PSR</text>
      <text x="196" y="68" font-family="DejaVu Sans Mono" font-size="6.7" fill="#1E6B7B" text-anchor="middle">6.8km · 含冰3.5%</text>
      <text x="112" y="113" font-family="DejaVu Sans Mono" font-size="6.9" fill="#525B6B" text-anchor="middle">0 km ───────── 20 km ───────── 42 km</text>

      <!-- Vertical hairline divider -->
      <line x1="236" y1="6" x2="236" y2="112" stroke="#CFC9BC" stroke-width="0.7"/>

      <!-- Right: AHP-TOPSIS Ranking -->
      <text x="244" y="11" font-family="Noto Sans CJK SC" font-size="8.0" font-weight="bold" fill="#141923">AHP-TOPSIS 综合排序 (CR=0.024)</text>
      {''.join(bars_svg)}
    </svg>
    """


def build_masterplan_svg():
    """
    Competition-Grade Architectural Masterplan (SR-CR1 3.0 km x 2.2 km, Scale 1:15000).
    Strictly clipped inside frame, zero label overlaps, subtle paper text halos where crossing lines.
    """
    cx, cy = 228, 134
    petal_svg = []
    petal_angles = [30, 90, 150, 210, 270, 330]
    petal_fills = ["#E9DEC9", "#D7E8E1", "#E9DEC9", "#DCE7EE", "#E9DEC9", "#D7E8E1"]
    petal_lbls = ["H1", "G1", "H2", "L1", "H3", "G2"]
    for ang, fl, lbl in zip(petal_angles, petal_fills, petal_lbls):
        r = 24.5
        px = cx + r * math.cos(math.radians(ang))
        py = cy + r * math.sin(math.radians(ang))
        petal_svg.append(
            f'<line x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{py:.1f}" stroke="#141923" stroke-width="4.2"/>'
            f'<line x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{py:.1f}" stroke="#F5F3EE" stroke-width="2.0"/>'
        )
    for ang, fl, lbl in zip(petal_angles, petal_fills, petal_lbls):
        r = 24.5
        px = cx + r * math.cos(math.radians(ang))
        py = cy + r * math.sin(math.radians(ang))
        petal_svg.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="11.2" fill="{fl}" stroke="#141923" stroke-width="1.5"/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="7.4" fill="none" stroke="#141923" stroke-width="0.5" stroke-dasharray="1.8 1.2"/>'
            f'<text x="{px:.1f}" y="{py+2.6:.1f}" font-family="DejaVu Sans Mono" font-size="6.4" font-weight="bold" fill="#141923" text-anchor="middle">{lbl}</text>'
        )
    petal_svg.append(
        f'<circle cx="{cx}" cy="{cy}" r="9.8" fill="#141923" stroke="#F5F3EE" stroke-width="1.2"/>'
        f'<text x="{cx}" y="{cy+2.4}" font-family="DejaVu Sans Mono" font-size="5.6" font-weight="bold" fill="#E6C280" text-anchor="middle">HUB</text>'
    )

    vsat_svg = []
    for i in range(8):
        vx = 136 + i * 21
        vy = 32 + (i % 2) * 8 - (i * 0.6)
        vsat_svg.append(
            f'<rect x="{vx-3.5:.1f}" y="{vy-3.5:.1f}" width="7" height="7" fill="#B57824" stroke="#141923" stroke-width="0.8"/>'
            f'<circle cx="{vx:.1f}" cy="{vy:.1f}" r="1.4" fill="#FAF8F2"/>'
        )

    return f"""
    <svg viewBox="0 0 434 252" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <clipPath id="mpClip">
          <rect x="0.5" y="0.5" width="433" height="251"/>
        </clipPath>
      </defs>

      <g clip-path="url(#mpClip)">
        <!-- Warm stone architectural drawing sheet field -->
        <rect x="0" y="0" width="434" height="252" fill="#ECE8DE" />

        <!-- Fine 500m Architectural Coordinate Grid -->
        <g stroke="#D4CEBE" stroke-width="0.55">
          <line x1="72" y1="0" x2="72" y2="252"/><line x1="144" y1="0" x2="144" y2="252"/>
          <line x1="216" y1="0" x2="216" y2="252"/><line x1="288" y1="0" x2="288" y2="252"/>
          <line x1="360" y1="0" x2="360" y2="252"/>
          <line x1="0" y1="50" x2="434" y2="50"/><line x1="0" y1="100" x2="434" y2="100"/>
          <line x1="0" y1="150" x2="434" y2="150"/><line x1="0" y1="200" x2="434" y2="200"/>
        </g>

        <!-- Topographic Ridge Contour Loops -->
        <g fill="none" stroke="#B7AF9D" stroke-width="0.75">
          <path d="M 18,95 Q 110,18 245,22 Q 355,28 424,74"/>
          <path d="M 28,150 Q 130,62 248,66 Q 340,72 418,126"/>
          <path d="M 105,198 Q 195,112 292,126 Q 362,140 428,182"/>
          <ellipse cx="228" cy="128" rx="88" ry="52" stroke-dasharray="4 2.5"/>
        </g>

        <!-- Southeastern PSR Cold-Trap Slope Wash (-230°C Ice Corridor) -->
        <path d="M 326,252 Q 348,200 392,174 L 434,162 L 434,252 Z" fill="#1E6B7B" opacity="0.22"/>
        <path d="M 326,252 Q 348,200 392,174 L 434,162" fill="none" stroke="#1E6B7B" stroke-width="1.2" stroke-dasharray="4 2"/>
        <text x="386" y="218" font-family="Noto Sans CJK SC" font-size="8.0" font-weight="bold" fill="#144D5A" text-anchor="middle">PSR 永久阴影区</text>
        <text x="386" y="230" font-family="DejaVu Sans Mono" font-size="7.0" fill="#144D5A" text-anchor="middle">水冰采掘 · -230℃</text>

        <!-- 1.5 km Plume Blast Safety Buffer Arc (cleanly clipped inside sheet!) -->
        <circle cx="56" cy="144" r="110" fill="none" stroke="#B8432E" stroke-width="0.95" stroke-dasharray="5 3" opacity="0.72"/>
        <text x="172" y="238" font-family="Noto Sans CJK SC" font-size="7.4" fill="#B8432E" font-weight="bold"
              paint-order="stroke" stroke="#ECE8DE" stroke-width="3">1.5 km 羽流防溅射安全隔离带</text>

        <!-- Western Heavy-Lift Landing Pads (LP-1 / LP-2) + 8m Parabolic Blast Berm -->
        <path d="M 96,102 Q 112,144 96,186" fill="none" stroke="#4A5260" stroke-width="4.5" stroke-linecap="round"/>
        <path d="M 96,102 Q 112,144 96,186" fill="none" stroke="#F5F3EE" stroke-width="1.0" stroke-dasharray="3 2"/>
        <polygon points="56,110 72,119 72,137 56,146 40,137 40,119" fill="#D5D0C5" stroke="#141923" stroke-width="1.4"/>
        <text x="56" y="131" font-family="DejaVu Sans Mono" font-size="7.2" font-weight="bold" fill="#141923" text-anchor="middle">LP-1</text>
        <polygon points="56,154 70,162 70,178 56,186 42,178 42,162" fill="#DFDCD3" stroke="#141923" stroke-width="1.1"/>
        <text x="56" y="173" font-family="DejaVu Sans Mono" font-size="6.8" font-weight="bold" fill="#4A5260" text-anchor="middle">LP-2</text>
        <text x="56" y="99" font-family="Noto Sans CJK SC" font-size="7.8" font-weight="bold" fill="#141923" text-anchor="middle">重型着陆港区</text>
        <text x="56" y="199" font-family="Noto Sans CJK SC" font-size="7.0" fill="#525B6B" text-anchor="middle">Ø80m 烧结坪 + 8m 防爆堤</text>

        <!-- Northern Ridge 15m VSAT Vertical Solar Array -->
        {''.join(vsat_svg)}
        <text x="210" y="16" font-family="Noto Sans CJK SC" font-size="8.0" font-weight="bold" fill="#9A631B" text-anchor="middle">北部永昼高脊 · 8×15m 垂直光伏塔阵 (VSAT · 2.0 MWe)</text>

        <!-- Northeast Isolated Nuclear / Non-Water DEC Fusion Zone -->
        <path d="M 334,68 Q 370,40 406,68 Q 414,96 370,108 Q 326,96 334,68 Z" fill="#B8432E" opacity="0.12" stroke="#B8432E" stroke-width="1.1" stroke-dasharray="3 2"/>
        <rect x="348" y="68" width="44" height="16" fill="#141923" stroke="#B57824" stroke-width="1.2"/>
        <line x1="356" y1="68" x2="356" y2="56" stroke="#B57824" stroke-width="2.0"/>
        <line x1="384" y1="68" x2="384" y2="56" stroke="#B57824" stroke-width="2.0"/>
        <text x="370" y="79" font-family="DejaVu Sans Mono" font-size="6.3" font-weight="bold" fill="#FAF8F2" text-anchor="middle">20MW DEC</text>
        <text x="370" y="49" font-family="Noto Sans CJK SC" font-size="7.8" font-weight="bold" fill="#B8432E" text-anchor="middle">无水聚变/裂变能源隔离区</text>
        <text x="370" y="119" font-family="DejaVu Sans Mono" font-size="6.6" fill="#525B6B" text-anchor="middle">1.15km 隔离 + 4m 屏蔽堤</text>
        <!-- Underground 10kV HVDC Feeder (label parked cleanly below line with halo!) -->
        <path d="M 348,80 L 296,104 L 254,126" fill="none" stroke="#B57824" stroke-width="1.35" stroke-dasharray="4 2"/>
        <text x="310" y="109" font-family="DejaVu Sans Mono" font-size="6.6" fill="#9A631B" font-weight="bold"
              paint-order="stroke" stroke="#ECE8DE" stroke-width="3">10kV HVDC</text>

        <!-- Sweeping FLOAT Magnetic Levitation Railway Spine -->
        <path d="M 72,130 C 118,130 144,178 228,178 C 282,178 310,180 356,210"
              fill="none" stroke="#B8432E" stroke-width="3.0" stroke-linecap="round"/>
        <path d="M 72,130 C 118,130 144,178 228,178 C 282,178 310,180 356,210"
              fill="none" stroke="#FAF8F2" stroke-width="0.9" stroke-dasharray="5 3"/>
        <path d="M 228,178 L 228,162" fill="none" stroke="#B8432E" stroke-width="2.0"/>

        <!-- ISRU Brick Sintering & Electrochemical Water Plant -->
        <rect x="282" y="160" width="48" height="28" fill="#D5E3E6" stroke="#1E6B7B" stroke-width="1.4"/>
        <text x="306" y="172" font-family="Noto Sans CJK SC" font-size="7.2" font-weight="bold" fill="#141923" text-anchor="middle">ISRU 制水</text>
        <text x="306" y="182" font-family="Noto Sans CJK SC" font-size="6.8" fill="#1E6B7B" text-anchor="middle">烧结/MRE园</text>

        <!-- Central Six-Petal Dome Cluster (clean non-overlapping title with halo!) -->
        {''.join(petal_svg)}
        <text x="208" y="88" font-family="Noto Sans CJK SC" font-size="8.0" font-weight="bold" fill="#141923" text-anchor="middle"
              paint-order="stroke" stroke="#ECE8DE" stroke-width="3">六星花瓣穹顶群 (H 栖息 · G 农业 · L 科研)</text>
        <text x="190" y="196" font-family="Noto Sans CJK SC" font-size="7.4" font-weight="bold" fill="#B8432E" text-anchor="middle"
              paint-order="stroke" stroke="#ECE8DE" stroke-width="3">FLOAT 柔性磁浮无尘动脉 (6.8 km · 日运 120 t)</text>

        <!-- Architectural North Arrow & Scale Bar -->
        <g transform="translate(14, 214)">
          <circle cx="12" cy="12" r="10" fill="#F5F3EE" stroke="#141923" stroke-width="0.9"/>
          <polygon points="12,3 15.5,14 12,11.5 8.5,14" fill="#141923"/>
          <text x="12" y="21" font-family="DejaVu Sans Mono" font-size="6.2" font-weight="bold" fill="#141923" text-anchor="middle">N</text>
        </g>
        <g transform="translate(46, 226)">
          <rect x="0" y="0" width="36" height="3.5" fill="#141923"/>
          <rect x="36" y="0" width="36" height="3.5" fill="#F5F3EE" stroke="#141923" stroke-width="0.7"/>
          <text x="0" y="12" font-family="DejaVu Sans Mono" font-size="6.8" fill="#141923">0</text>
          <text x="36" y="12" font-family="DejaVu Sans Mono" font-size="6.8" fill="#141923" text-anchor="middle">0.5</text>
          <text x="72" y="12" font-family="DejaVu Sans Mono" font-size="6.8" fill="#141923" text-anchor="middle">1.0 km</text>
        </g>
      </g>
      <rect x="0.5" y="0.5" width="433" height="251" fill="none" stroke="#141923" stroke-width="0.75"/>
    </svg>
    """


def build_cutaway_svg():
    """
    Hero Architectural Section Cutaway + Synchronized Right Elevation Datum Column.
    Includes a soft dark-space corner wash on upper-left so ALL 3 shell callouts read at 100% contrast!
    """
    cut_uri = img_uri("assets/generated/habitat_cutaway_interior.jpg")
    return f"""
    <svg viewBox="0 0 720 332" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="leftCornerShade" x1="0" y1="0" x2="1" y2="0.45">
          <stop offset="0%" stop-color="#070B13" stop-opacity="0.90"/>
          <stop offset="62%" stop-color="#070B13" stop-opacity="0.72"/>
          <stop offset="100%" stop-color="#070B13" stop-opacity="0.00"/>
        </linearGradient>
      </defs>

      <!-- Crisp Architectural Cutaway Image -->
      <image href="{cut_uri}" x="0" y="0" width="558" height="312" preserveAspectRatio="xMidYMid slice" />
      <!-- Subtle upper-left atmospheric vignette behind the 3 shell callouts so text NEVER competes with grey rock -->
      <rect x="0" y="0" width="215" height="145" fill="url(#leftCornerShade)" />
      <rect x="0.5" y="0.5" width="557" height="311" fill="none" stroke="#141923" stroke-width="0.8"/>

      <!-- Left Top Dark-Sky Vector Callouts (100% high contrast!) -->
      <g font-family="Noto Sans CJK SC, sans-serif">
        <!-- 1. Outer 2.8m Mortise-and-Tenon Regolith Brick Shell -->
        <polyline points="184,38 152,22 12,22" fill="none" stroke="#FAF8F2" stroke-width="1.05"/>
        <circle cx="184" cy="38" r="2.8" fill="#D4A153" stroke="#FAF8F2" stroke-width="0.9"/>
        <text x="12" y="17" font-size="8.6" font-weight="bold" fill="#FAF8F2">外层 · 2.8 m 榫卯月壤砖壳</text>
        <text x="12" y="33" font-size="7.2" fill="#E2DDD2">原位烧结 58 MPa · 546 g/cm² 防辐射</text>

        <!-- 2. Middle 120mm Aerogel Thermal Decoupling Layer -->
        <polyline points="164,68 134,62 12,62" fill="none" stroke="#E3BD78" stroke-width="1.05"/>
        <circle cx="164" cy="68" r="2.8" fill="#E3BD78" stroke="#FAF8F2" stroke-width="0.9"/>
        <text x="12" y="57" font-size="8.4" font-weight="bold" fill="#F2D18A">中层 · 120 mm 真空气凝胶</text>
        <text x="12" y="73" font-size="7.2" fill="#E2DDD2">λ=0.015 W/m·K · 隔热且解耦形变</text>

        <!-- 3. Inner 12mm Kevlar Inflatable Pressure Liner -->
        <polyline points="162,102 134,102 12,102" fill="none" stroke="#8CE0F2" stroke-width="1.05"/>
        <circle cx="162" cy="102" r="2.8" fill="#8CE0F2" stroke="#FAF8F2" stroke-width="0.9"/>
        <text x="12" y="97" font-size="8.4" font-weight="bold" fill="#A5E5F2">内层 · 12 mm Kevlar 气密胆</text>
        <text x="12" y="113" font-size="7.2" fill="#E2DDD2">101.3 kPa 常压承拉 · SF = 55.3×</text>
      </g>

      <!-- Architectural Width Dimension Bar along bottom of Cutaway -->
      <g stroke="#141923" stroke-width="0.85">
        <line x1="64" y1="314" x2="64" y2="328"/>
        <line x1="494" y1="314" x2="494" y2="328"/>
        <line x1="64" y1="322" x2="210" y2="322"/>
        <line x1="348" y1="322" x2="494" y2="322"/>
        <line x1="60" y1="326" x2="68" y2="318" stroke-width="1.2"/>
        <line x1="490" y1="326" x2="498" y2="318" stroke-width="1.2"/>
      </g>
      <text x="279" y="325.5" font-family="DejaVu Sans Mono, Noto Sans CJK SC" font-size="8.0" font-weight="bold" fill="#141923" text-anchor="middle">Ø17.6 m 外径  /  Ø12.0 m 净内径</text>

      <!-- Right Architectural Elevation Datum Margin -->
      <!-- Datum 1: Apex +9.2 m -->
      <line x1="286" y1="18" x2="558" y2="18" stroke="#FAF8F2" stroke-width="0.7" stroke-dasharray="3 2.5" opacity="0.8"/>
      <line x1="558" y1="18" x2="574" y2="18" stroke="#B57824" stroke-width="1.2"/>
      <polygon points="574,18 568,14.5 568,21.5" fill="#B57824"/>
      <text x="580" y="16" font-family="DejaVu Sans Mono" font-size="8.2" font-weight="bold" fill="#B57824">+9.2 m</text>
      <text x="622" y="16" font-family="Noto Sans CJK SC" font-size="8.6" font-weight="bold" fill="#141923">拱顶锁芯封壳</text>
      <text x="580" y="29" font-family="Noto Sans CJK SC" font-size="7.5" fill="#4A5260">悬链线纯受压 · 抗微陨石 34×</text>
      <text x="580" y="40" font-family="Noto Sans CJK SC" font-size="7.5" fill="#4A5260">内壁 50mm HDPE 富氢慢化层</text>

      <!-- Datum 2: Deck 3 +6.4 m -->
      <line x1="416" y1="96" x2="558" y2="96" stroke="#FAF8F2" stroke-width="0.8" stroke-dasharray="3 2" opacity="0.85"/>
      <line x1="558" y1="96" x2="574" y2="96" stroke="#1E6B7B" stroke-width="1.3"/>
      <polygon points="574,96 568,92.5 568,99.5" fill="#1E6B7B"/>
      <text x="580" y="94" font-family="DejaVu Sans Mono" font-size="8.2" font-weight="bold" fill="#1E6B7B">+6.4 m</text>
      <text x="622" y="94" font-family="Noto Sans CJK SC" font-size="8.8" font-weight="bold" fill="#141923">DECK 3 生态科研</text>
      <text x="580" y="108" font-family="Noto Sans CJK SC" font-size="7.6" fill="#4A5260">• 立体气雾培绿洲 + 螺旋藻墙</text>
      <text x="580" y="120" font-family="Noto Sans CJK SC" font-size="7.6" fill="#4A5260">• 月壤手套箱与 1/6g 实验室</text>
      <text x="580" y="132" font-family="Noto Sans CJK SC" font-size="7.6" fill="#4A5260">• 数字孪生 AI 协同调度指挥席</text>

      <!-- Datum 3: Deck 2 +3.2 m -->
      <line x1="444" y1="176" x2="558" y2="176" stroke="#FAF8F2" stroke-width="0.8" stroke-dasharray="3 2" opacity="0.85"/>
      <line x1="558" y1="176" x2="574" y2="176" stroke="#B57824" stroke-width="1.3"/>
      <polygon points="574,176 568,172.5 568,179.5" fill="#B57824"/>
      <text x="580" y="174" font-family="DejaVu Sans Mono" font-size="8.2" font-weight="bold" fill="#B57824">+3.2 m</text>
      <text x="622" y="174" font-family="Noto Sans CJK SC" font-size="8.8" font-weight="bold" fill="#141923">DECK 2 静音舒居</text>
      <text x="580" y="188" font-family="Noto Sans CJK SC" font-size="7.6" fill="#4A5260">• 仿桦木微孔吸声舱 (&lt;42 dB)</text>
      <text x="580" y="200" font-family="Noto Sans CJK SC" font-size="7.6" fill="#4A5260">• 24h 昼夜节律 LED 模拟天窗</text>
      <text x="580" y="212" font-family="Noto Sans CJK SC" font-size="7.6" fill="#4A5260">• 医疗手术区 + 短臂离心健身</text>
      <text x="580" y="224" font-family="Noto Sans CJK SC" font-size="7.6" fill="#4A5260">• 8K 地球直播窗环形社交餐厅</text>

      <!-- Datum 4: Deck 1 ±0.0 m -->
      <line x1="446" y1="260" x2="558" y2="260" stroke="#FAF8F2" stroke-width="0.8" stroke-dasharray="3 2" opacity="0.85"/>
      <line x1="558" y1="260" x2="574" y2="260" stroke="#141923" stroke-width="1.3"/>
      <polygon points="574,260 568,256.5 568,263.5" fill="#141923"/>
      <text x="580" y="258" font-family="DejaVu Sans Mono" font-size="8.2" font-weight="bold" fill="#141923">±0.0 m</text>
      <text x="622" y="258" font-family="Noto Sans CJK SC" font-size="8.8" font-weight="bold" fill="#141923">DECK 1 气闸机电</text>
      <text x="580" y="272" font-family="Noto Sans CJK SC" font-size="7.6" fill="#4A5260">• 4× 后入式 Suitport 阻尘 99%</text>
      <text x="580" y="284" font-family="Noto Sans CJK SC" font-size="7.6" fill="#4A5260">• EDS 主动静电除尘气闸过渡间</text>
      <text x="580" y="296" font-family="Noto Sans CJK SC" font-size="7.6" fill="#4A5260">• 400V 直流母线 + 72h 固态 UPS</text>
      <text x="580" y="308" font-family="Noto Sans CJK SC" font-size="7.6" fill="#4A5260">• 98.6% 三级闭环水处理 + 固废</text>
    </svg>
    """


def build_floorplans_svg():
    """Three crisp pure-vector Architectural Floor Plans (generous inner space, zero label rim touching!)."""
    def wedge_path(cx, cy, r_in, r_out, a0_deg, a1_deg):
        a0, a1 = math.radians(a0_deg), math.radians(a1_deg)
        x0o, y0o = cx + r_out * math.cos(a0), cy + r_out * math.sin(a0)
        x1o, y1o = cx + r_out * math.cos(a1), cy + r_out * math.sin(a1)
        x1i, y1i = cx + r_in * math.cos(a1), cy + r_in * math.sin(a1)
        x0i, y0i = cx + r_in * math.cos(a0), cy + r_in * math.sin(a0)
        large = 1 if abs(a1_deg - a0_deg) > 180 else 0
        return f"M {x0o:.1f},{y0o:.1f} A {r_out},{r_out} 0 {large},1 {x1o:.1f},{y1o:.1f} L {x1i:.1f},{y1i:.1f} A {r_in},{r_in} 0 {large},0 {x0i:.1f},{y0i:.1f} Z"

    decks = [
        (
            74,
            "DECK 1  ±0.0 m",
            "防尘气闸 · 机电中枢",
            [
                (-150, -30, "#DDE8EE", "防尘气闸", "4×Suitport", 0.50),
                (-30, 95, "#EFE5CC", "400V 配电", "72h UPS", 0.46),
                (95, 210, "#DCEBE4", "水循环", "98.6%", 0.46),
            ],
        ),
        (
            224,
            "DECK 2  +3.2 m",
            "静音舒居 · 医疗康养",
            [
                (-155, -25, "#F0E5CC", "4×静音卧室", "<42 dB", 0.50),
                (-25, 95, "#DEE9EE", "社交餐厅", "微雾卫浴", 0.46),
                (95, 205, "#EFE0DC", "医疗健身", "离心抗阻", 0.46),
            ],
        ),
        (
            374,
            "DECK 3  +6.4 m",
            "立体农业 · 科研指挥",
            [
                (-155, -25, "#DAEBE1", "立体气雾培", "螺旋藻墙", 0.50),
                (-25, 95, "#DEE7EF", "数字孪生", "AI 指挥", 0.46),
                (95, 205, "#EAE2EE", "月壤实验", "1/6g 科研", 0.46),
            ],
        ),
    ]

    parts = []
    cy = 104
    r_outer = 64
    r_inner = 52
    r_core = 13.5
    for cx, title, sub, sectors in decks:
        parts.append(
            f'<text x="{cx}" y="13" font-family="DejaVu Sans Mono" font-size="8.4" font-weight="bold" fill="#141923" text-anchor="middle">{title}</text>'
            f'<text x="{cx}" y="26" font-family="Noto Sans CJK SC" font-size="7.7" fill="#525B6B" text-anchor="middle">{sub}</text>'
        )
        parts.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r_outer}" fill="url(#planHatch)" stroke="#141923" stroke-width="1.5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r_inner+2.0}" fill="#F5F3EE" stroke="#B57824" stroke-width="1.3"/>'
        )
        for a0, a1, fl, l1, l2, r_frac in sectors:
            parts.append(f'<path d="{wedge_path(cx, cy, r_core, r_inner, a0, a1)}" fill="{fl}" stroke="#141923" stroke-width="0.9"/>')
            amid = math.radians((a0 + a1) / 2.0)
            lr = r_core + (r_inner - r_core) * r_frac
            tx = cx + lr * math.cos(amid)
            ty = cy + lr * math.sin(amid)
            parts.append(
                f'<text x="{tx:.1f}" y="{ty-1.2:.1f}" font-family="Noto Sans CJK SC" font-size="6.9" font-weight="bold" fill="#141923" text-anchor="middle">{l1}</text>'
                f'<text x="{tx:.1f}" y="{ty+8.0:.1f}" font-family="DejaVu Sans Mono, Noto Sans CJK SC" font-size="6.2" fill="#4A5260" text-anchor="middle">{l2}</text>'
            )
        parts.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r_core}" fill="#141923" stroke="#F5F3EE" stroke-width="1.0"/>'
            f'<text x="{cx}" y="{cy-1}" font-family="Noto Sans CJK SC" font-size="6.2" font-weight="bold" fill="#FAF8F2" text-anchor="middle">管井</text>'
            f'<text x="{cx}" y="{cy+6.8}" font-family="DejaVu Sans Mono" font-size="5.5" fill="#E6C280" text-anchor="middle">Ø2.7m</text>'
        )

    return f"""
    <svg viewBox="0 0 448 176" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <pattern id="planHatch" width="5" height="5" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">
          <rect width="5" height="5" fill="#CFCAC0"/>
          <line x1="0" y1="0" x2="0" y2="5" stroke="#525B6B" stroke-width="0.8"/>
        </pattern>
      </defs>
      {''.join(parts)}
      <line x1="8" y1="173" x2="440" y2="173" stroke="#CFC9BC" stroke-width="0.6"/>
    </svg>
    """


def build_workflow_logistics_svg():
    """Stage 0–6 Autonomous Construction Sequence + 4-Phase Logistics & ISRU Bar."""
    stages = [
        ("S0", "精测标定", "28–29", "#1E6B7B"),
        ("S1", "烧结护堤", "29–31", "#B57824"),
        ("S2", "光伏磁浮", "31–33", "#3B4A5E"),
        ("S3", "制砖承台", "32–34", "#B8432E"),
        ("S4", "展胆砌穹", "33–35", "#141923"),
        ("S5", "联调预种", "34–36", "#2A7A68"),
        ("S6", "驻留聚变", "36–45", "#9A5B1A"),
    ]
    st_svg = []
    for i, (code, name, yr, col) in enumerate(stages):
        x = 4 + i * 56.8
        st_svg.append(
            f'<rect x="{x:.1f}" y="18" width="49" height="14" fill="{col}"/>'
            f'<text x="{x+24.5:.1f}" y="27.5" font-family="DejaVu Sans Mono" font-size="7.4" font-weight="bold" fill="#FAF8F2" text-anchor="middle">{code}</text>'
            f'<text x="{x+24.5:.1f}" y="44" font-family="Noto Sans CJK SC" font-size="7.6" font-weight="bold" fill="#141923" text-anchor="middle">{name}</text>'
            f'<text x="{x+24.5:.1f}" y="55" font-family="DejaVu Sans Mono" font-size="6.8" fill="#64748B" text-anchor="middle">{yr}</text>'
        )
        if i < 6:
            st_svg.append(
                f'<line x1="{x+50:.1f}" y1="25" x2="{x+55.8:.1f}" y2="25" stroke="#141923" stroke-width="1.0"/>'
            )

    phases = M["logistics"]["phases"]
    ph_svg = []
    max_earth = 580.0
    for i, p in enumerate(phases):
        y = 84 + i * 24.5
        ew = (p["earth_mass_t"] / max_earth) * 134.0
        isru_pct = p["isru_mass_t"] / (p["earth_mass_t"] + p["isru_mass_t"]) * 100.0
        col = ["#3B4A5E", "#1E6B7B", "#B57824", "#B8432E"][i]
        ph_svg.append(
            f'<text x="4" y="{y+9}" font-family="DejaVu Sans Mono" font-size="7.6" font-weight="bold" fill="#141923">{p["phase"]}</text>'
            f'<text x="4" y="{y+19}" font-family="DejaVu Sans Mono" font-size="6.7" fill="#64748B">{p["years"]}</text>'
            f'<rect x="64" y="{y+2}" width="{max(ew, 12):.1f}" height="12" fill="{col}"/>'
            f'<text x="{68+max(ew,12):.1f}" y="{y+11}" font-family="DejaVu Sans Mono, Noto Sans CJK SC" font-size="7.4" font-weight="bold" fill="#141923">{p["earth_mass_t"]:.0f}t (${p["transport_cost_b_usd"]:.2f}B)</text>'
            f'<text x="396" y="{y+11}" font-family="DejaVu Sans Mono" font-size="7.6" font-weight="bold" fill="#B57824" text-anchor="end">ISRU {isru_pct:.1f}% ({p["isru_mass_t"]:,.0f}t)</text>'
            f'<line x1="4" y1="{y+23}" x2="396" y2="{y+23}" stroke="#DFD9CE" stroke-width="0.5"/>'
        )

    return f"""
    <svg viewBox="0 0 400 186" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <text x="4" y="11" font-family="Noto Sans CJK SC" font-size="8.2" font-weight="bold" fill="#141923">端到端无人自主建造工艺序列（STAGE 0 → STAGE 6）</text>
      {''.join(st_svg)}
      <line x1="4" y1="64" x2="396" y2="64" stroke="#141923" stroke-width="0.6"/>
      <text x="4" y="77" font-family="Noto Sans CJK SC" font-size="8.2" font-weight="bold" fill="#141923">四阶段地月运输与原位杠杆（总上行 1,281 t · 运费 $6.25B · 45 发）</text>
      {''.join(ph_svg)}
    </svg>
    """


def build_fusion_bars_svg():
    """Minimalist Architectural Comparison: Radiator Area & Efficiency (Steam vs Brayton vs DEC)."""
    return """
    <svg viewBox="0 0 220 132" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <text x="2" y="11" font-family="Noto Sans CJK SC" font-size="8.2" font-weight="bold" fill="#141923">20 MWe 真空散热翼面积与效率对比</text>
      <text x="2" y="22" font-family="Noto Sans CJK SC" font-size="7.1" fill="#525B6B">无水 DEC 较水蒸汽循环散热面积骤降 97.5%</text>

      <text x="2" y="42" font-family="Noto Sans CJK SC" font-size="7.7" fill="#4A5260">水蒸汽朗肯 (400K · 需水)</text>
      <text x="218" y="42" font-family="DejaVu Sans Mono" font-size="7.5" fill="#4A5260" text-anchor="end">η 32.0% · 33,270 m²</text>
      <rect x="2" y="46" width="214" height="10" fill="#A9B2BC"/>

      <text x="2" y="74" font-family="Noto Sans CJK SC" font-size="7.7" fill="#1E6B7B">闭式氦氙布雷顿 (520K)</text>
      <text x="218" y="74" font-family="DejaVu Sans Mono" font-size="7.5" fill="#1E6B7B" text-anchor="end">η 38.0% · 8,944 m²</text>
      <rect x="2" y="78" width="128" height="10" fill="#1E6B7B" opacity="0.72"/>

      <text x="2" y="106" font-family="Noto Sans CJK SC" font-size="8.0" font-weight="bold" fill="#B8432E">★ 无水 DEC 聚变 (620K · 零水)</text>
      <text x="218" y="106" font-family="DejaVu Sans Mono" font-size="7.9" font-weight="bold" fill="#B8432E" text-anchor="end">η 76.5% · 833 m²</text>
      <rect x="2" y="110" width="26" height="12" fill="#B8432E"/>
      <text x="34" y="119.5" font-family="Noto Sans CJK SC" font-size="7.4" font-weight="bold" fill="#B8432E">-97.5% 面积 · 年耗 ³He 仅 1.20 kg</text>
    </svg>
    """


def build_water_celss_svg():
    """3-Stage Electrochemical Water Cascade + CELSS Closed-Loop Architectural Gauges."""
    celss_uri = img_uri("assets/generated/celss_lunar_greenhouse.jpg")
    gauges = [
        ("O₂ 再生闭合", 100.0, "#1E6B7B"),
        ("水资源闭环", 98.6, "#2A7A68"),
        ("食物热量自给", 88.0, "#B57824"),
        ("固废资源化", 86.0, "#4A5260"),
    ]
    g_svg = []
    for i, (lbl, pct, col) in enumerate(gauges):
        y = 116 + i * 25
        w = pct / 100.0 * 232.0
        g_svg.append(
            f'<text x="212" y="{y}" font-family="Noto Sans CJK SC" font-size="7.9" font-weight="bold" fill="#141923">{lbl}</text>'
            f'<text x="444" y="{y}" font-family="DejaVu Sans Mono" font-size="8.2" font-weight="bold" fill="{col}" text-anchor="end">{pct:.1f}%</text>'
            f'<rect x="212" y="{y+4}" width="232" height="7" fill="#E3DED4"/>'
            f'<rect x="212" y="{y+4}" width="{w:.1f}" height="7" fill="{col}"/>'
        )

    return f"""
    <svg viewBox="0 0 448 214" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <text x="2" y="11" font-family="Noto Sans CJK SC" font-size="8.4" font-weight="bold" fill="#141923">三阶段梯级电化学制水与氧/金属/推进剂联产路线</text>

      <!-- Stage I -->
      <rect x="2" y="18" width="136" height="62" fill="#EFEBE1" stroke="#B57824" stroke-width="1.1"/>
      <rect x="2" y="18" width="136" height="15" fill="#B57824"/>
      <text x="70" y="28.5" font-family="Noto Sans CJK SC" font-size="7.5" font-weight="bold" fill="#FAF8F2" text-anchor="middle">Ⅰ 初期应急 · 2032–35</text>
      <text x="8" y="45" font-family="Noto Sans CJK SC" font-size="7.6" font-weight="bold" fill="#141923">12t 液氢 1:9 杠杆还原</text>
      <text x="8" y="57" font-family="Noto Sans CJK SC" font-size="7.3" fill="#4A5260">900℃ 钛铁矿流化床产水</text>
      <text x="8" y="70" font-family="DejaVu Sans Mono, Noto Sans CJK SC" font-size="7.4" font-weight="bold" fill="#9A631B">→ 108 t 水 + PEM 闭环产氧</text>

      <line x1="140" y1="49" x2="152" y2="49" stroke="#141923" stroke-width="1.3"/>
      <polygon points="154,49 149,46 149,52" fill="#141923"/>

      <!-- Stage II -->
      <rect x="156" y="18" width="136" height="62" fill="#E8EFF2" stroke="#1E6B7B" stroke-width="1.1"/>
      <rect x="156" y="18" width="136" height="15" fill="#1E6B7B"/>
      <text x="224" y="28.5" font-family="Noto Sans CJK SC" font-size="7.5" font-weight="bold" fill="#FAF8F2" text-anchor="middle">Ⅱ 零地球氢 · 2034–38</text>
      <text x="162" y="45" font-family="Noto Sans CJK SC" font-size="7.6" font-weight="bold" fill="#141923">中科院 2024 内源氢熔融</text>
      <text x="162" y="57" font-family="Noto Sans CJK SC" font-size="7.3" fill="#4A5260">&gt;1200K 产水 55 kg/t 月壤</text>
      <text x="162" y="70" font-family="DejaVu Sans Mono, Noto Sans CJK SC" font-size="7.4" font-weight="bold" fill="#1E6B7B">+ MRE 联产 85t 氧 / 110t 金属</text>

      <line x1="294" y1="49" x2="306" y2="49" stroke="#141923" stroke-width="1.3"/>
      <polygon points="308,49 303,46 303,52" fill="#141923"/>

      <!-- Stage III -->
      <rect x="310" y="18" width="136" height="62" fill="#141923" stroke="#141923" stroke-width="1.1"/>
      <rect x="310" y="18" width="136" height="15" fill="#2A7A68"/>
      <text x="378" y="28.5" font-family="Noto Sans CJK SC" font-size="7.5" font-weight="bold" fill="#FAF8F2" text-anchor="middle">Ⅲ 工业母港 · 2037–45</text>
      <text x="316" y="45" font-family="Noto Sans CJK SC" font-size="7.6" font-weight="bold" fill="#FAF8F2">南极 PSR 采冰 + 液化港</text>
      <text x="316" y="57" font-family="Noto Sans CJK SC" font-size="7.3" fill="#CBD5E1">脱除 H₂S/NH₃ 年产水 240 t</text>
      <text x="316" y="70" font-family="DejaVu Sans Mono, Noto Sans CJK SC" font-size="7.4" font-weight="bold" fill="#E6C280">→ 210 t/yr 液氧液氢推进剂</text>

      <!-- Bottom: CELSS Greenhouse Photo + Closed-Loop Regeneration Gauges -->
      <image href="{celss_uri}" x="2" y="94" width="198" height="114" preserveAspectRatio="xMidYMid slice"/>
      <rect x="2.5" y="94.5" width="197" height="113" fill="none" stroke="#141923" stroke-width="0.7"/>
      <rect x="2" y="189" width="198" height="19" fill="#141923" opacity="0.82"/>
      <text x="101" y="201.5" font-family="Noto Sans CJK SC" font-size="7.4" font-weight="bold" fill="#FAF8F2" text-anchor="middle">“月宫-望舒”444m² 立体气雾培 + 螺旋藻 + 黄粉虫</text>

      <text x="212" y="102" font-family="Noto Sans CJK SC" font-size="8.3" font-weight="bold" fill="#141923">24 人四元 CELSS 闭环（年补干粮仅 0.68 t）</text>
      {''.join(g_svg)}
    </svg>
    """


def build_financial_svg():
    """23-Year DCF Cash Flow & Payback Curve (2028–2050) + 42-25-18-15 Financing Segmented Bar."""
    fin = M["financials"]
    yrs = fin["years"]
    net_cf = fin["net_cf_b_usd"]
    cum_cf = fin["cumulative_cf_b_usd"]

    x0, x1 = 26.0, 260.0
    y_top, y_bot = 68.0, 178.0
    y_zero = 148.0
    bar_scale = (y_zero - y_top) / 8.5
    cum_scale = (y_zero - y_top) / 40.0

    n = len(yrs)
    step = (x1 - x0) / (n - 1)
    bars = []
    pts = []
    for i, (yr, ncf, ccf) in enumerate(zip(yrs, net_cf, cum_cf)):
        cx = x0 + i * step
        bh = abs(ncf) * bar_scale
        by = y_zero - bh if ncf >= 0 else y_zero
        bcol = "#1E6B7B" if ncf >= 0 else "#B8432E"
        bars.append(f'<rect x="{cx-3.1:.1f}" y="{by:.1f}" width="6.2" height="{bh:.1f}" fill="{bcol}" opacity="0.74"/>')
        cy = y_zero - ccf * cum_scale
        pts.append(f"{cx:.1f},{cy:.1f}")

    idx45 = yrs.index(2045)
    pb_x = x0 + idx45 * step
    pb_y = y_zero - cum_cf[idx45] * cum_scale

    xt_svg = []
    for yr in [2028, 2034, 2040, 2045, 2050]:
        tx = x0 + yrs.index(yr) * step
        xt_svg.append(
            f'<line x1="{tx:.1f}" y1="{y_bot}" x2="{tx:.1f}" y2="{y_bot+3}" stroke="#141923" stroke-width="0.7"/>'
            f'<text x="{tx:.1f}" y="{y_bot+12}" font-family="DejaVu Sans Mono" font-size="7.0" fill="#4A5260" text-anchor="middle">{yr}</text>'
        )

    return f"""
    <svg viewBox="0 0 268 202" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <text x="2" y="10" font-family="Noto Sans CJK SC" font-size="8.0" font-weight="bold" fill="#141923">“42-25-18-15”混合融资（18年 CAPEX $24.8B）</text>
      <rect x="2" y="16" width="110.5" height="12" fill="#141923"/>
      <rect x="113.5" y="16" width="65.8" height="12" fill="#1E6B7B"/>
      <rect x="180.3" y="16" width="47.3" height="12" fill="#B57824"/>
      <rect x="228.6" y="16" width="37.4" height="12" fill="#64748B"/>
      <g font-family="DejaVu Sans Mono" font-size="6.8" font-weight="bold" fill="#FAF8F2" text-anchor="middle">
        <text x="57" y="24.5">42% 主权</text>
        <text x="146" y="24.5">25% PPP</text>
        <text x="204" y="24.5">18% 预售</text>
        <text x="247" y="24.5">15%</text>
      </g>
      <text x="2" y="39" font-family="Noto Sans CJK SC" font-size="7.1" fill="#525B6B">主权拨款 $10.4B · 商业PPP $6.2B · 绿债/³He预售 $4.5B · 基金/文旅 $3.7B</text>

      <line x1="2" y1="47" x2="266" y2="47" stroke="#CFC9BC" stroke-width="0.6"/>
      <text x="2" y="60" font-family="Noto Sans CJK SC" font-size="8.0" font-weight="bold" fill="#141923">2028–2050 净现金流与累计回本曲线 ($B)</text>

      <line x1="{x0}" y1="{y_zero}" x2="{x1}" y2="{y_zero}" stroke="#141923" stroke-width="0.8"/>
      <line x1="{x0}" y1="{y_zero - 4*bar_scale:.1f}" x2="{x1}" y2="{y_zero - 4*bar_scale:.1f}" stroke="#D5D0C5" stroke-width="0.5" stroke-dasharray="2 2"/>
      <line x1="{x0}" y1="{y_top}" x2="{x1}" y2="{y_top}" stroke="#D5D0C5" stroke-width="0.5" stroke-dasharray="2 2"/>

      <text x="22" y="{y_zero+2.5}" font-family="DejaVu Sans Mono" font-size="6.8" fill="#525B6B" text-anchor="end">0</text>
      <text x="22" y="{y_zero - 4*bar_scale + 2.5:.1f}" font-family="DejaVu Sans Mono" font-size="6.8" fill="#525B6B" text-anchor="end">+4</text>
      <text x="22" y="{y_top+3}" font-family="DejaVu Sans Mono" font-size="6.8" fill="#525B6B" text-anchor="end">+8</text>
      <text x="22" y="{y_bot-2}" font-family="DejaVu Sans Mono" font-size="6.8" fill="#525B6B" text-anchor="end">-3</text>

      {''.join(bars)}
      <polyline points="{' '.join(pts)}" fill="none" stroke="#141923" stroke-width="1.95"/>

      <circle cx="{pb_x:.1f}" cy="{pb_y:.1f}" r="3.6" fill="#B57824" stroke="#F5F3EE" stroke-width="1.1"/>
      <line x1="{pb_x:.1f}" y1="{pb_y-4:.1f}" x2="{pb_x-18:.1f}" y2="92" stroke="#B57824" stroke-width="0.9"/>

      <rect x="34" y="70" width="150" height="44" fill="#F5F3EE" stroke="#B57824" stroke-width="0.9"/>
      <text x="40" y="82" font-family="Noto Sans CJK SC" font-size="7.4" font-weight="bold" fill="#141923">2034 运营转正 · 2045 全投回收</text>
      <text x="40" y="95" font-family="DejaVu Sans Mono" font-size="7.6" font-weight="bold" fill="#B8432E">NPV +$6.88B | IRR 11.46%</text>
      <text x="40" y="107" font-family="Noto Sans CJK SC" font-size="7.0" fill="#4A5260">BCR 1.27 · 全压力测试均为正收益</text>

      <line x1="{x0}" y1="{y_bot}" x2="{x1}" y2="{y_bot}" stroke="#4A5260" stroke-width="0.6"/>
      {''.join(xt_svg)}
    </svg>
    """


def build_html(lola_map_png, robot_clean_png):
    site_map_svg = build_site_map_svg(lola_map_png)
    site_profile_svg = build_site_profile_svg()
    masterplan_svg = build_masterplan_svg()
    cutaway_svg = build_cutaway_svg()
    floorplans_svg = build_floorplans_svg()
    workflow_svg = build_workflow_logistics_svg()
    fusion_bars_svg = build_fusion_bars_svg()
    water_celss_svg = build_water_celss_svg()
    financial_svg = build_financial_svg()

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8"/>
<title>望舒·玄穹 国际月球科研站 — 建筑学展板风 ISO A2 海报</title>
<style>
  @page {{
    size: 420mm 594mm;
    margin: 0;
  }}
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}
  html, body {{
    width: 420mm;
    height: 594mm;
    overflow: hidden;
    background: #F5F3EE;
    color: #141923;
    font-family: "Noto Sans CJK SC", "Liberation Sans", sans-serif;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  /* =========================================================
     BAND 1: FULL-BLEED COSMIC ARCHITECTURAL HERO (146 mm)
     ========================================================= */
  .hero {{
    position: relative;
    width: 420mm;
    height: 146mm;
    background: #060910;
    overflow: hidden;
    border-bottom: 1.4mm solid #B57824;
  }}
  .hero-img {{
    position: absolute;
    left: 0;
    bottom: 0;
    width: 420mm;
    height: 132mm;
    object-fit: cover;
    object-position: center 52%;
  }}
  /* Serene obsidian top sky for title + full visible solar towers, domes & sweeping FLOAT maglev train */
  .hero-fade {{
    position: absolute;
    inset: 0;
    background: linear-gradient(
      to bottom,
      rgba(6, 9, 16, 1.00) 0%,
      rgba(6, 9, 16, 0.94) 22%,
      rgba(6, 9, 16, 0.28) 38%,
      rgba(6, 9, 16, 0.00) 56%,
      rgba(6, 9, 16, 0.00) 76%,
      rgba(6, 9, 16, 0.68) 100%
    );
  }}
  .hero-content {{
    position: relative;
    z-index: 2;
    width: 100%;
    height: 100%;
    padding: 10mm 14mm 8mm 14mm;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
  }}
  .hero-title-group {{
    max-width: 268mm;
  }}
  .hero-eyebrow {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 7.8pt;
    letter-spacing: 2.2pt;
    color: #E0AE5B;
    text-transform: uppercase;
    margin-bottom: 2.4mm;
  }}
  .hero-main-row {{
    display: flex;
    align-items: baseline;
    gap: 7mm;
  }}
  .hero-title {{
    font-family: "Noto Serif CJK SC", serif;
    font-size: 40pt;
    font-weight: 700;
    color: #FAF8F2;
    letter-spacing: 5pt;
    line-height: 1.04;
    text-shadow: 0 2px 14px rgba(0, 0, 0, 0.65);
  }}
  .hero-motto {{
    font-family: "Noto Serif CJK SC", serif;
    font-size: 10.2pt;
    color: #E6C280;
    letter-spacing: 2.0pt;
    border-left: 0.45mm solid rgba(224, 174, 91, 0.7);
    padding-left: 4.5mm;
    text-shadow: 0 1px 8px rgba(0, 0, 0, 0.75);
  }}
  .hero-sub {{
    font-family: "Noto Serif CJK SC", serif;
    font-size: 13.5pt;
    font-weight: 400;
    color: #EAE5DA;
    letter-spacing: 1.6pt;
    margin-top: 2.4mm;
    text-shadow: 0 1px 10px rgba(0, 0, 0, 0.75);
  }}

  .hero-spec {{
    border-left: 0.4mm solid rgba(224, 174, 91, 0.65);
    padding-left: 5mm;
    margin-top: 1.8mm;
    display: flex;
    flex-direction: column;
    gap: 2.2mm;
  }}
  .spec-row {{
    display: flex;
    gap: 3.5mm;
    font-size: 7.8pt;
    line-height: 1.3;
  }}
  .spec-k {{
    font-family: "DejaVu Sans Mono", monospace;
    color: #E0AE5B;
    width: 22mm;
    flex-shrink: 0;
    letter-spacing: 0.6pt;
  }}
  .spec-v {{
    color: #F1EDE4;
    font-weight: 500;
  }}

  .hero-caption {{
    position: absolute;
    left: 14mm;
    bottom: 4.2mm;
    z-index: 3;
    font-family: "DejaVu Sans Mono", "Noto Sans CJK SC", sans-serif;
    font-size: 7.6pt;
    color: #FAF8F2;
    letter-spacing: 0.5pt;
    text-shadow: 0 1px 5px rgba(0, 0, 0, 0.95);
  }}

  /* =========================================================
     MAIN ARCHITECTURAL SHEET BODY (392mm editorial width)
     ========================================================= */
  .sheet {{
    width: 420mm;
    height: 448mm; /* 146 + 448 = 594mm exact ISO A2 */
    padding: 0 14mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  /* BAND 2: THESIS STATEMENT + 5-KPI ARCHITECTURAL RIBBON (33 mm) */
  .thesis-band {{
    height: 33mm;
    padding: 5mm 0 4mm 0;
    border-bottom: 0.55mm solid #141923;
    display: grid;
    grid-template-columns: 122mm 1fr;
    gap: 9mm;
    align-items: center;
  }}
  .thesis-copy {{
    padding-right: 7mm;
    border-right: 0.28mm solid #CFC9BC;
  }}
  .thesis-lead {{
    font-family: "Noto Serif CJK SC", serif;
    font-size: 9.8pt;
    font-weight: 700;
    color: #141923;
    letter-spacing: 1.0pt;
    margin-bottom: 1.5mm;
  }}
  .thesis-desc {{
    font-size: 8.1pt;
    line-height: 1.5;
    color: #3B4250;
  }}
  .kpi-ribbon {{
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 4mm;
    align-items: baseline;
  }}
  .kpi-item {{
    padding-left: 3.5mm;
    border-left: 0.25mm solid #CFC9BC;
  }}
  .kpi-item:first-child {{
    border-left: none;
    padding-left: 0;
  }}
  .kpi-num {{
    font-family: "Noto Serif CJK SC", serif;
    font-size: 20.5pt;
    font-weight: 700;
    line-height: 1.05;
    color: #141923;
    letter-spacing: -0.3pt;
  }}
  .kpi-num.ochre {{ color: #B57824; }}
  .kpi-num.teal {{ color: #1E6B7B; }}
  .kpi-num.rust {{ color: #B8432E; }}
  .kpi-num span {{
    font-size: 10.5pt;
    font-weight: 700;
  }}
  .kpi-title {{
    font-size: 8.3pt;
    font-weight: 700;
    color: #141923;
    margin-top: 1.3mm;
  }}
  .kpi-sub {{
    font-size: 7.2pt;
    color: #5C6472;
    margin-top: 0.5mm;
  }}

  /* ARCHITECTURAL SECTION HEADER */
  .sec-head {{
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    padding-bottom: 1.6mm;
    margin-bottom: 3.0mm;
    border-bottom: 0.35mm solid #141923;
  }}
  .sec-head-left {{
    display: flex;
    align-items: baseline;
    gap: 2.5mm;
  }}
  .sec-idx {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 10.5pt;
    font-weight: 700;
    color: #B57824;
  }}
  .sec-name {{
    font-family: "Noto Serif CJK SC", serif;
    font-size: 11.4pt;
    font-weight: 700;
    color: #141923;
    letter-spacing: 0.4pt;
  }}
  .sec-meta {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 7.2pt;
    color: #5C6472;
    letter-spacing: 0.4pt;
  }}

  /* =========================================================
     BAND 3: CORE ARCHITECTURAL STAGE (223 mm)
     ========================================================= */
  .core-band {{
    height: 223mm;
    padding: 5mm 0 4.5mm 0;
    border-bottom: 0.55mm solid #141923;
    display: grid;
    grid-template-columns: 147mm 1fr;
    gap: 9mm;
  }}
  .col-left {{
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding-right: 4.5mm;
    border-right: 0.28mm solid #CFC9BC;
  }}
  .col-right {{
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  .block-site {{
    display: flex;
    flex-direction: column;
  }}
  .site-map-wrap {{
    height: 67mm;
    margin-bottom: 2.5mm;
  }}
  .site-profile-wrap {{
    height: 35mm;
  }}

  .block-masterplan {{
    display: flex;
    flex-direction: column;
  }}
  .masterplan-wrap {{
    height: 76mm;
  }}
  .mp-note {{
    font-size: 7.7pt;
    line-height: 1.44;
    color: #4A5260;
    margin-top: 2mm;
  }}
  .mp-note strong {{ color: #141923; }}

  .block-cutaway {{
    display: flex;
    flex-direction: column;
  }}
  .cutaway-wrap {{
    height: 104mm;
  }}
  .envelope-strip {{
    margin-top: 2.8mm;
    padding-top: 2.6mm;
    border-top: 0.25mm solid #CFC9BC;
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 4mm;
  }}
  .env-item {{
    padding-left: 3mm;
    border-left: 0.6mm solid #B57824;
  }}
  .env-item.teal {{ border-left-color: #1E6B7B; }}
  .env-item.rust {{ border-left-color: #B8432E; }}
  .env-item.ink {{ border-left-color: #141923; }}
  .env-val {{
    font-family: "DejaVu Sans Mono", "Noto Sans CJK SC", sans-serif;
    font-size: 10.2pt;
    font-weight: 700;
    color: #141923;
    line-height: 1.15;
  }}
  .env-lbl {{
    font-size: 7.3pt;
    color: #4A5260;
    margin-top: 0.8mm;
    line-height: 1.32;
  }}

  .block-plans-tectonics {{
    padding-top: 3.5mm;
    border-top: 0.28mm solid #CFC9BC;
    display: grid;
    grid-template-columns: 147mm 1fr;
    gap: 7mm;
  }}
  .sub-kicker {{
    font-family: "Noto Serif CJK SC", serif;
    font-size: 9.2pt;
    font-weight: 700;
    color: #141923;
    margin-bottom: 1.8mm;
    display: flex;
    justify-content: space-between;
    align-items: baseline;
  }}
  .sub-kicker span {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 7.0pt;
    color: #64748B;
    font-weight: 400;
  }}
  .plans-svg-wrap {{
    height: 55mm;
  }}
  .mep-line {{
    font-size: 7.4pt;
    color: #4A5260;
    line-height: 1.4;
    margin-top: 1.2mm;
  }}
  .mep-line strong {{ color: #141923; }}

  .tectonic-detail {{
    display: flex;
    flex-direction: column;
  }}
  .tectonic-photo {{
    width: 100%;
    height: 44mm;
    object-fit: cover;
    border: 0.25mm solid #141923;
  }}
  .tectonic-cap {{
    font-size: 7.6pt;
    line-height: 1.45;
    color: #3B4250;
    margin-top: 2.2mm;
  }}
  .tectonic-cap strong {{ color: #141923; }}

  /* =========================================================
     BAND 4: SYSTEMS, METABOLISM & VIABILITY (166 mm)
     ========================================================= */
  .systems-band {{
    height: 166mm;
    padding: 5mm 0 4.5mm 0;
    border-bottom: 0.55mm solid #141923;
    display: grid;
    grid-template-columns: 134mm 152mm 1fr;
    gap: 8mm;
  }}
  .sys-col {{
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .sys-col.ruled {{
    padding-right: 4.5mm;
    border-right: 0.28mm solid #CFC9BC;
  }}

  /* Zone 04: Pure-White-Normalized Robot Lineup seamlessly standing on Warm Paper! */
  .robot-stage {{
    position: relative;
    height: 48mm;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
  }}
  .robot-stage img {{
    width: 100%;
    height: auto;
    mix-blend-mode: multiply;
  }}
  .robot-ticks {{
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 1.5mm;
    padding: 1.8mm 0 2.4mm 0;
    border-top: 0.25mm solid #141923;
    border-bottom: 0.25mm solid #CFC9BC;
    text-align: center;
  }}
  .rt-code {{
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 6.8pt;
    font-weight: 700;
    color: #B57824;
  }}
  .rt-name {{
    font-size: 7.4pt;
    font-weight: 700;
    color: #141923;
  }}
  .rt-qty {{
    font-size: 6.7pt;
    color: #5C6472;
  }}
  .editorial-p {{
    font-size: 7.8pt;
    line-height: 1.48;
    color: #3B4250;
    margin: 2.2mm 0;
  }}
  .editorial-p strong {{ color: #141923; }}
  .workflow-wrap {{
    height: 66mm;
  }}

  .fusion-pair {{
    display: grid;
    grid-template-columns: 71mm 1fr;
    gap: 4.5mm;
    align-items: center;
    margin-bottom: 2.2mm;
  }}
  .fusion-photo {{
    width: 100%;
    height: 41mm;
    object-fit: cover;
    border: 0.25mm solid #141923;
  }}
  .fusion-bars-wrap {{
    height: 43mm;
  }}
  .water-celss-wrap {{
    height: 75mm;
    padding-top: 3mm;
    border-top: 0.28mm solid #CFC9BC;
  }}

  .fin-chart-wrap {{
    height: 74mm;
  }}
  .rev-ledger {{
    padding-top: 3mm;
    border-top: 0.28mm solid #CFC9BC;
  }}
  .ledger-title {{
    font-family: "Noto Serif CJK SC", serif;
    font-size: 8.6pt;
    font-weight: 700;
    color: #141923;
    margin-bottom: 2mm;
    display: flex;
    justify-content: space-between;
  }}
  .ledger-title span {{
    font-family: "DejaVu Sans Mono", monospace;
    color: #B8432E;
    font-size: 8.2pt;
  }}
  .ledger-row {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    padding: 1.4mm 0;
    border-bottom: 0.2mm solid #DCD6CA;
    font-size: 7.6pt;
  }}
  .ledger-row:last-child {{ border-bottom: none; }}
  .lr-k {{ color: #2D3440; }}
  .lr-v {{
    font-family: "DejaVu Sans Mono", monospace;
    font-weight: 700;
    color: #141923;
  }}
  .gate-strip {{
    margin-top: 2.8mm;
    padding-top: 2.4mm;
    border-top: 0.28mm solid #141923;
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 2.2mm 3mm;
  }}
  .gate-item {{
    font-size: 7.2pt;
    line-height: 1.35;
    color: #3B4250;
  }}
  .gate-item strong {{
    font-family: "DejaVu Sans Mono", monospace;
    color: #B57824;
  }}

  /* =========================================================
     BAND 5: ARCHITECTURAL DRAWING COLOPHON FOOTER (26 mm)
     ========================================================= */
  .colophon {{
    height: 26mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8mm;
  }}
  .colo-left {{
    display: flex;
    align-items: center;
    gap: 4mm;
  }}
  .colo-logo {{
    width: 15mm;
    height: 15mm;
    border-radius: 50%;
    border: 0.45mm solid #B57824;
    object-fit: cover;
  }}
  .colo-brand {{
    font-family: "Noto Serif CJK SC", serif;
    font-size: 10.5pt;
    font-weight: 700;
    color: #141923;
    letter-spacing: 0.8pt;
  }}
  .colo-sub {{
    font-size: 7.6pt;
    color: #4A5260;
    margin-top: 0.8mm;
  }}
  .colo-refs {{
    flex: 1;
    font-size: 7.1pt;
    line-height: 1.48;
    color: #5C6472;
    border-left: 0.25mm solid #CFC9BC;
    border-right: 0.25mm solid #CFC9BC;
    padding: 0 5mm;
  }}
  .colo-stamp {{
    text-align: right;
    font-family: "DejaVu Sans Mono", monospace;
    font-size: 7.4pt;
    line-height: 1.5;
    color: #141923;
    white-space: nowrap;
  }}
  .colo-stamp strong {{
    color: #B57824;
    font-size: 8.6pt;
  }}
</style>
</head>
<body>

  <!-- BAND 1: FULL-BLEED COSMIC ARCHITECTURAL HERO -->
  <header class="hero">
    <img class="hero-img" src="{img_uri('assets/generated/hero_base_panorama.jpg')}" alt="WANGSHU-ARC Panorama"/>
    <div class="hero-fade"></div>
    <div class="hero-content">
      <div class="hero-title-group">
        <div class="hero-eyebrow">INTERNATIONAL LUNAR RESEARCH STATION · AUTONOMOUS CONSTRUCTION DESIGN · 2028—2045</div>
        <div class="hero-main-row">
          <div class="hero-title">望舒·玄穹</div>
          <div class="hero-motto">前望舒使先驱兮 · 织玄穹以筑月宫</div>
        </div>
        <div class="hero-sub">国际月球科研站无人自主建造系统总体设计方案</div>
      </div>
      <div class="hero-spec">
        <div class="spec-row"><span class="spec-k">PRIMARY</span><span class="spec-v">SR-CR1 沙克尔顿连接脊 · 89.45°S, 137.40°W</span></div>
        <div class="spec-row"><span class="spec-k">DUAL NODE</span><span class="spec-v">EQ-MTP 静海熔岩管副核 · 8.33°N, 33.22°E</span></div>
        <div class="spec-row"><span class="spec-k">CAPACITY</span><span class="spec-v">24–32 人常驻 · 6 舱组网 · 51 台无人建造集群</span></div>
        <div class="spec-row"><span class="spec-k">COURSE</span><span class="spec-v">《无人自主建造系统》课程综合设计展示板</span></div>
      </div>
    </div>
    <div class="hero-caption">FIG. 00  南极连接脊主站区全景视角 — 六星花瓣双壳榫卯穹顶群、15m 垂直光伏塔阵与 FLOAT 柔性磁浮无尘月轨</div>
  </header>

  <!-- MAIN ARCHITECTURAL SHEET -->
  <div class="sheet">

    <!-- BAND 2: THESIS STATEMENT + 5-KPI ARCHITECTURAL RIBBON -->
    <section class="thesis-band">
      <div class="thesis-copy">
        <div class="thesis-lead">双核联动 · 原位筑城 · 无水聚变 · 闭环永续</div>
        <div class="thesis-desc">
          立足 NASA LRO LOLA 实测地形，以南极永昼主核（水冰+光照）耦合静海高钛熔岩管副核（氦-3），仅凭 1,281 t 地球种子载荷撬动 26,630 t 原位建造，构筑面向 2045 的自持商业月球科研城。
        </div>
      </div>
      <div class="kpi-ribbon">
        <div class="kpi-item">
          <div class="kpi-num">93.8<span>%</span></div>
          <div class="kpi-title">全年永昼光照</div>
          <div class="kpi-sub">SR-CR1 + 15m 垂直塔</div>
        </div>
        <div class="kpi-item">
          <div class="kpi-num ochre">95.4<span>%</span></div>
          <div class="kpi-title">原位建材替代</div>
          <div class="kpi-sub">1,281 t → 26,630 t ISRU</div>
        </div>
        <div class="kpi-item">
          <div class="kpi-num">2.8<span> m</span></div>
          <div class="kpi-title">榫卯月壤砖壳</div>
          <div class="kpi-sub">21±0.4℃ · 28.9 mSv/yr</div>
        </div>
        <div class="kpi-item">
          <div class="kpi-num teal">20<span> MWe</span></div>
          <div class="kpi-title">无水聚变 DEC</div>
          <div class="kpi-sub">效率 76.5% · 散热降 97.5%</div>
        </div>
        <div class="kpi-item">
          <div class="kpi-num rust">11.46<span>%</span></div>
          <div class="kpi-title">全周期 IRR</div>
          <div class="kpi-sub">CAPEX $24.8B · 2045 回本</div>
        </div>
      </div>
    </section>

    <!-- BAND 3: CORE ARCHITECTURAL COMPOSITION -->
    <section class="core-band">

      <!-- LEFT COLUMN: 01 SITE & 02 MASTERPLAN -->
      <div class="col-left">
        <div class="block-site">
          <div class="sec-head">
            <div class="sec-head-left">
              <span class="sec-idx">01 /</span>
              <span class="sec-name">双核科学选址与南极地形分析</span>
            </div>
            <span class="sec-meta">NASA LRO LOLA DEM · 80°S–90°S</span>
          </div>
          <div class="site-map-wrap">{site_map_svg}</div>
          <div class="site-profile-wrap">{site_profile_svg}</div>
        </div>

        <div class="block-masterplan">
          <div class="sec-head">
            <div class="sec-head-left">
              <span class="sec-idx">02 /</span>
              <span class="sec-name">SR-CR1 主站区总体规划总平面</span>
            </div>
            <span class="sec-meta">SCALE 1:15000 · 3.0 × 2.2 km</span>
          </div>
          <div class="masterplan-wrap">{masterplan_svg}</div>
          <div class="mp-note">
            <strong>五大规划法则：</strong>西部着陆港距生活区 <strong>1.5 km</strong> 并筑 8m 抛物面防爆堤隔绝羽流；中央六星花瓣穹顶由埋土气密廊道互联，单舱受损 3 秒自动隔断；FLOAT 无源磁浮动脉零磨损贯通冰矿。
          </div>
        </div>
      </div>

      <!-- RIGHT COLUMN: 03 HERO ARCHITECTURAL CUTAWAY, ENVELOPE SPECS & FLOOR PLANS -->
      <div class="col-right">
        <div class="block-cutaway">
          <div class="sec-head">
            <div class="sec-head-left">
              <span class="sec-idx">03 /</span>
              <span class="sec-name">“玄穹”双壳复式栖息主舱 · 建筑剖面与空间解析</span>
            </div>
            <span class="sec-meta">SECTION 1:120 · NHV 860 m³ (107.5 m³/人)</span>
          </div>
          <div class="cutaway-wrap">{cutaway_svg}</div>
          <div class="envelope-strip">
            <div class="env-item">
              <div class="env-val">21.0 ± 0.4℃</div>
              <div class="env-lbl">热趋肤 δ=0.099 m · 热损仅 3.85 kW<br/>抵御 +120℃~-180℃ 昼夜交变</div>
            </div>
            <div class="env-item teal">
              <div class="env-val">28.9 mSv/yr</div>
              <div class="env-lbl">546 g/cm² 月壤 + 50mm HDPE 屏蔽<br/>SPE 压至 0.17 mSv（限值 &lt;50）</div>
            </div>
            <div class="env-item rust">
              <div class="env-val">SF = 313.5×</div>
              <div class="env-lbl">1/6g 悬链拱压应力仅 0.185 MPa<br/>0.05g 浅源月震抗剪 SF 48.5×</div>
            </div>
            <div class="env-item ink">
              <div class="env-val">Ø2.7 m 核心井</div>
              <div class="env-lbl">双冗余装配式竖向管井快插维护<br/>集成电/水/气/热/固废五大生命线</div>
            </div>
          </div>
        </div>

        <div class="block-plans-tectonics">
          <div>
            <div class="sub-kicker">三层圆形建筑平面分区图<span>PLANS 1:300 · 洁污竖向分层</span></div>
            <div class="plans-svg-wrap">{floorplans_svg}</div>
            <div class="mep-line">
              <strong>五大机电生保管网：</strong>400V DC 直流母线 · RO+UPA+BPA 三级闭环水网 (98.6%) · 光合/电解双路风道 · 水-氨双回路热控 · 真空集便 SCWO 超临界氧化液肥闭环。
            </div>
          </div>
          <div class="tectonic-detail">
            <div class="sub-kicker">中式榫卯月壤砖干砌构造<span>TECTONICS · 天舟八号验证</span></div>
            <img class="tectonic-photo" src="{img_uri('assets/generated/mortise_tenon_brick_assembly.jpg')}" alt="Mortise Tenon Brick Assembly"/>
            <div class="tectonic-cap">
              <strong>无粘结剂微波/聚光烧结：</strong>240×120×90 mm 燕尾榫卯自锁砖（抗压 <strong>58 MPa</strong>，日产 180 块）；6 台玄蛛六足机器人沿 60° 扇区并行，激光伺服 <strong>±1.5 mm</strong> 精准干砌成穹。
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- BAND 4: AUTONOMOUS SWARM, ENERGY/WATER METABOLISM & COMMERCIAL VIABILITY -->
    <section class="systems-band">

      <!-- ZONE 04: AUTONOMOUS ROBOT SWARM & CONSTRUCTION SEQUENCE -->
      <div class="sys-col ruled">
        <div>
          <div class="sec-head">
            <div class="sec-head-left">
              <span class="sec-idx">04 /</span>
              <span class="sec-name">51 台无人建造集群与施工时序</span>
            </div>
            <span class="sec-meta">L1–L5 SWARM</span>
          </div>
          <div class="robot-stage">
            <img src="file://{robot_clean_png}" alt="6-Family Lunar Robot Fleet"/>
          </div>
          <div class="robot-ticks">
            <div><div class="rt-code">WS-S1</div><div class="rt-name">玄瞳巡检</div><div class="rt-qty">×8 · 85kg</div></div>
            <div><div class="rt-code">WS-E2</div><div class="rt-name">玄犁挖掘</div><div class="rt-qty">×6 · 12t/h</div></div>
            <div><div class="rt-code">WS-A3</div><div class="rt-name">玄蛛拼装</div><div class="rt-qty">×6 · ±1.5mm</div></div>
            <div><div class="rt-code">WS-P4</div><div class="rt-name">玄熔打印</div><div class="rt-qty">×4 · 18kW</div></div>
            <div><div class="rt-code">WS-F5</div><div class="rt-name">玄驭磁浮</div><div class="rt-qty">×24 · 120t/d</div></div>
            <div><div class="rt-code">WS-H6</div><div class="rt-name">玄矿采掘</div><div class="rt-qty">×3 · 100t/h</div></div>
          </div>
          <div class="editorial-p">
            <strong>破解 2.6 s 地月时延与月尘磨损：</strong>L4 月面边缘超算 5 cm 数字孪生 + L3 CADRE 去中心化 Mesh 自治；全系集成 2025 蓝幽灵号实测 <strong>NASA EDS 静电除尘</strong>（3 s 清尘 &gt;95%）+ MoS₂ 真空固体润滑 + <strong>FLOAT 无源磁浮轨</strong>。
          </div>
        </div>
        <div class="workflow-wrap">{workflow_svg}</div>
      </div>

      <!-- ZONE 05: NON-WATER FUSION DEC + ELECTROCHEMICAL WATER & CELSS -->
      <div class="sys-col ruled">
        <div>
          <div class="sec-head">
            <div class="sec-head-left">
              <span class="sec-idx">05 /</span>
              <span class="sec-name">无水直接发电聚变与生态制水闭环</span>
            </div>
            <span class="sec-meta">ENERGY &amp; METABOLISM</span>
          </div>
          <div class="fusion-pair">
            <img class="fusion-photo" src="{img_uri('assets/generated/he3_fusion_dec_plant.jpg')}" alt="20 MWe D-He3 DEC Plant"/>
            <div class="fusion-bars-wrap">{fusion_bars_svg}</div>
          </div>
          <div class="editorial-p">
            <strong>彻底摒弃“烧开水”：</strong>D-³He 96.5% 聚变能由带电粒子携带，经脉冲 FRC 磁感应 (80%) + 静电减速 (70%) 耦合直接发电（净效 <strong>76.5%</strong>、零冷却水）；静海副核年产 <strong>22.04 kg ³He</strong>（自用 1.2 kg + 外销 20.8 kg）。
          </div>
        </div>
        <div class="water-celss-wrap">{water_celss_svg}</div>
      </div>

      <!-- ZONE 06: ECONOMICS, REVENUE LEDGER & STAGE-GATE MILESTONES -->
      <div class="sys-col">
        <div>
          <div class="sec-head">
            <div class="sec-head-left">
              <span class="sec-idx">06 /</span>
              <span class="sec-name">商业模式与财务校核</span>
            </div>
            <span class="sec-meta">2028–2050 DCF</span>
          </div>
          <div class="fin-chart-wrap">{financial_svg}</div>
        </div>

        <div class="rev-ledger">
          <div class="ledger-title">五大高毛利商业变现引擎 (2045)<span>$7.30B/yr</span></div>
          <div class="ledger-row"><span class="lr-k">量子制冷级 / 聚变级 ³He 供应</span><span class="lr-v">$2.30B</span></div>
          <div class="ledger-row"><span class="lr-k">地月轨道 LOX/LH₂ 推进剂加注</span><span class="lr-v">$1.65B</span></div>
          <div class="ledger-row"><span class="lr-k">商业科研载荷托管与微重力智造</span><span class="lr-v">$1.30B</span></div>
          <div class="ledger-row"><span class="lr-k">月面港口物流·通导·算力服务</span><span class="lr-v">$1.05B</span></div>
          <div class="ledger-row"><span class="lr-k">高端航天文旅与数字孪生 IP</span><span class="lr-v">$1.00B</span></div>

          <div class="gate-strip">
            <div class="gate-item"><strong>M1 2031</strong><br/>LP-1 烧结坪与中继就绪</div>
            <div class="gate-item"><strong>M2 2035</strong><br/>双壳穹顶验收 · 8 人进驻</div>
            <div class="gate-item"><strong>M3 2038</strong><br/>冰矿燃料港投运 · CF 转正</div>
            <div class="gate-item"><strong>M4 2045</strong><br/>20MW 聚变并网 · 全投回收</div>
          </div>
        </div>
      </div>
    </section>

    <!-- BAND 5: ARCHITECTURAL DRAWING SHEET COLOPHON -->
    <footer class="colophon">
      <div class="colo-left">
        <img class="colo-logo" src="{img_uri('assets/generated/logo_wangshu_arc.jpg')}" alt="WANGSHU-ARC Logo"/>
        <div>
          <div class="colo-brand">WANGSHU-ARC · 望舒·玄穹国际月球科研站</div>
          <div class="colo-sub">全栈交付：61页纯矢量报告 · 38页路演PPT · ISO-A2建筑展板 · 3套水密STL · 3D数字孪生网页 · 9分24秒真人配音路演套件</div>
        </div>
      </div>
      <div class="colo-refs">
        权威技术溯源：NASA LRO LOLA (SVS-5127) · CNSA ILRS / 嫦娥七八号 · 华中科大丁烈云榫卯月壤砖（天舟八号/神舟21号）·<br/>
        中科院宁波材料所嫦娥五号内源氢制水 (The Innovation 2024) · 北航月宫 365 · NASA JPL FLOAT &amp; Blue Ghost EDS (2025) · Interlune &amp; Helion (2026)
      </div>
      <div class="colo-stamp">
        <strong>SHEET A2-01</strong><br/>
        ISO A2 · 420 × 594 mm<br/>
        REV 2026.12
      </div>
    </footer>

  </div>
</body>
</html>
"""


def main():
    lola_map_png = generate_arch_lola_polar_map()
    robot_clean_png = prepare_clean_robot_lineup()
    html_content = build_html(lola_map_png, robot_clean_png)

    html_path = os.path.join(SCRATCH, "poster_a2_arch_thesis.html")
    pdf_path = os.path.join(DELIV_DIR, "望舒玄穹_国际月球科研站_A2海报.pdf")
    png_prefix = os.path.join(DELIV_DIR, "望舒玄穹_国际月球科研站_A2海报_tmp")
    final_png = os.path.join(DELIV_DIR, "望舒玄穹_国际月球科研站_A2海报.png")

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    # Render exact ISO A2 pure-vector PDF via Headless Chrome
    cmd_pdf = [
        "google-chrome",
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--allow-file-access-from-files",
        f"--print-to-pdf={pdf_path}",
        "--print-to-pdf-no-header",
        f"file://{html_path}",
    ]
    subprocess.run(cmd_pdf, check=True)

    # Export crisp 300 DPI PNG (4961 x 7016 px) + full QC + 4 detailed close-up crops
    subprocess.run(["pdftoppm", "-png", "-r", "300", "-singlefile", pdf_path, png_prefix], check=True)
    os.replace(png_prefix + ".png", final_png)

    qc_dir = os.path.join(SCRATCH, "poster_arch_qc")
    os.makedirs(qc_dir, exist_ok=True)
    qc_full = os.path.join(qc_dir, "full_preview")
    subprocess.run(["pdftoppm", "-png", "-r", "96", "-singlefile", pdf_path, qc_full], check=True)

    im = Image.open(final_png)
    w, h = im.size
    crops = {
        "crop_top_hero_kpi.png": (0, 0, w, int(h * 0.34)),
        "crop_mid_left_site_mp.png": (0, int(h * 0.29), int(w * 0.44), int(h * 0.70)),
        "crop_mid_right_cutaway.png": (int(w * 0.38), int(h * 0.29), w, int(h * 0.70)),
        "crop_bottom_systems.png": (0, int(h * 0.67), w, h),
    }
    for name, box in crops.items():
        c = im.crop(box)
        c.thumbnail((2200, 2200), Image.Resampling.LANCZOS)
        c.save(os.path.join(qc_dir, name), "PNG", optimize=True)

    print(f"SUCCESS! Pure-Vector ISO A2 PDF: {pdf_path} ({os.path.getsize(pdf_path)/1e6:.2f} MB)")
    print(f"SUCCESS! 300 DPI ISO A2 PNG:     {final_png} ({os.path.getsize(final_png)/1e6:.2f} MB)")
    subprocess.run(["pdfinfo", pdf_path], check=False)


if __name__ == "__main__":
    main()
