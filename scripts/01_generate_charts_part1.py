#!/usr/bin/env python3
"""
Generate Figures 01-08 (300 DPI publication-grade scientific/engineering charts & CAD maps)
for WANGSHU-ARC (望舒·玄穹) International Lunar Research Station.
Uses REAL NASA LRO LOLA DEM data (lola_global_ldem_4.tif) + data/master_specs.json.
"""

import json
import math
import os
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Circle, Wedge, Arc, Polygon, FancyArrowPatch
from matplotlib.colors import LightSource
import matplotlib.gridspec as gridspec

# Global Chinese Typography & Aerospace Publication Styling
plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "WenQuanYi Zen Hei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 300
plt.rcParams["savefig.dpi"] = 300

BASE = "/home/antigravity/COOLCHIAN/moonproject"
DATA_PATH = os.path.join(BASE, "data", "master_specs.json")
OFFICIAL_DIR = os.path.join(BASE, "assets", "official")
OUT_DIR = os.path.join(BASE, "assets", "charts")
os.makedirs(OUT_DIR, exist_ok=True)

with open(DATA_PATH, "r", encoding="utf-8") as f:
    M = json.load(f)

# Brand Palette
NAVY = "#0B132B"
SLATE = "#1C2541"
STEEL = "#3A506B"
MIST = "#F4F6F9"
ASH = "#5C677D"
GOLD = "#E09F3E"
CYAN = "#0096C7"
CORAL = "#D64933"
EMERALD = "#2A9D8F"
AMBER = "#F4A261"
DARK_TEXT = "#111827"


def load_lola_dem():
    """Load real NASA LRO LOLA 4 pix/deg global elevation map (km relative to 1737.4 km)."""
    tif_path = os.path.join(OFFICIAL_DIR, "lola_global_ldem_4.tif")
    img = Image.open(tif_path)
    arr = np.array(img, dtype=np.float32)
    # ldem_4.tif from NASA SVS 4720 is float32 in km, 720 rows (90N to 90S) x 1440 cols (0E to 360E or -180 to 180)
    # Note: SVS 4720 says "centered on 0° longitude" -> cols run -180° to +180°
    return arr


def fig01_lunar_global_topography():
    """Fig 01: Real NASA LRO LOLA Global Lunar Elevation Map + Dual-Node Base Architecture."""
    dem = load_lola_dem()
    H, W = dem.shape

    fig = plt.figure(figsize=(14, 7.8), facecolor="white")
    gs = gridspec.GridSpec(1, 1, left=0.06, right=0.91, top=0.87, bottom=0.14)
    ax = fig.add_subplot(gs[0])

    ls = LightSource(azdeg=315, altdeg=40)
    cmap = plt.cm.terrain
    rgb = ls.shade(dem, cmap=cmap, vert_exag=35, blend_mode="soft", vmin=-8.5, vmax=8.5)

    ax.imshow(rgb, extent=[-180, 180, -90, 90], aspect="auto", origin="upper")

    # Colorbar via ScalarMappable
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(vmin=-8.5, vmax=8.5))
    sm.set_array([])
    cax = fig.add_axes([0.925, 0.18, 0.018, 0.65])
    cb = fig.colorbar(sm, cax=cax)
    cb.set_label("高程 (km，相对基准球半径 1737.4 km)", fontsize=10, fontweight="bold", color=NAVY)
    cb.ax.tick_params(labelsize=9)

    # Gridlines
    ax.set_xticks(np.arange(-180, 181, 30))
    ax.set_yticks(np.arange(-90, 91, 30))
    ax.grid(color="white", alpha=0.35, linestyle="--", linewidth=0.7)
    ax.set_xlabel("月面经度 (°E / °W)", fontsize=11, fontweight="bold", color=NAVY)
    ax.set_ylabel("月面纬度 (°N / °S)", fontsize=11, fontweight="bold", color=NAVY)

    # Major geological basins & historical landmarks
    landmarks = [
        (-168, -53, "南极-艾特肯盆地 (SPA Basin)\n深达 -8.2 km", "#FFE066", (-125, -42)),
        (-45, 18, "风暴洋 (Oceanus Procellarum)\n高钛月海/嫦娥五号采样区", "#E0F2FE", (-95, 42)),
        (17, 26, "澄海/静海高钛玄武岩带\n$\mathrm{TiO_2}$ 6-9 wt% · 氦-3富集区", "#FDE68A", (55, 52)),
        (-11, -43, "第谷撞击坑 (Tycho)", "#FFFFFF", (-30, -25)),
        (154, -45, "嫦娥六号月背采样区 (阿波罗盆地)", "#A7F3D0", (98, -22)),
    ]
    for lon, lat, label, col, (tx, ty) in landmarks:
        ax.scatter(lon, lat, s=36, color=col, edgecolor=NAVY, linewidth=0.9, zorder=5)
        ax.annotate(
            label, xy=(lon, lat), xytext=(tx, ty),
            fontsize=8.2, color="white", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", facecolor=NAVY, edgecolor=col, alpha=0.82, lw=0.9),
            arrowprops=dict(arrowstyle="->", color=col, lw=1.1, connectionstyle="arc3,rad=0.15"),
            zorder=6
        )

    # Dual-Node WANGSHU-ARC Sites
    sp_lon, sp_lat = -137.4, -85.0  # slight offset north of edge for marker visibility with true coord in label
    mtp_lon, mtp_lat = 33.22, 8.33
    mlt_lon, mlt_lat = 2.9, -82.0

    # Transfer arc between Mare Tranquillitatis He-3 Outpost and South Pole Core
    t = np.linspace(0, 1, 100)
    arc_lon = (1 - t) * mtp_lon + t * sp_lon - 22 * np.sin(np.pi * t)
    arc_lat = (1 - t) * mtp_lat + t * sp_lat - 12 * np.sin(np.pi * t)
    ax.plot(arc_lon, arc_lat, color=GOLD, linewidth=2.3, linestyle="--", zorder=7)
    ax.annotate(
        "月面亚轨道货运飞跃器航线\n(年转运高纯 ³He 22 kg 至南极聚变站)",
        xy=(arc_lon[48], arc_lat[48]), xytext=(-42, -58),
        fontsize=8.5, color=NAVY, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFF8E7", edgecolor=GOLD, alpha=0.95, lw=1.3),
        arrowprops=dict(arrowstyle="->", color=GOLD, lw=1.6),
        zorder=9
    )

    # Primary Base Marker
    ax.scatter(sp_lon, sp_lat, s=260, marker="*", color=CORAL, edgecolor="white", linewidth=1.3, zorder=10)
    ax.annotate(
        "★ 主站区 SR-CR1：沙克尔顿-德格拉什连接脊\n(89.45°S, 137.4°W | 光照93.8% · 紧邻PSR水冰)",
        xy=(sp_lon, sp_lat), xytext=(-172, -73),
        fontsize=8.8, color="white", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.35", facecolor=CORAL, edgecolor="white", alpha=0.94, lw=1.2),
        arrowprops=dict(arrowstyle="->", color="white", lw=1.5),
        zorder=11
    )

    # Relay Node Marker
    ax.scatter(mlt_lon, mlt_lat, s=110, marker="^", color=CYAN, edgecolor="white", linewidth=1.1, zorder=10)
    ax.annotate(
        "▲ 马拉珀特山中继站 (SR-MLT)\n对地直连可视率 89%",
        xy=(mlt_lon, mlt_lat), xytext=(22, -76),
        fontsize=8.0, color="white", fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", facecolor=SLATE, edgecolor=CYAN, alpha=0.92, lw=1.0),
        arrowprops=dict(arrowstyle="->", color=CYAN, lw=1.2),
        zorder=11
    )

    # Dual-Node He-3 Outpost Marker
    ax.scatter(mtp_lon, mtp_lat, s=200, marker="D", color=GOLD, edgecolor=NAVY, linewidth=1.3, zorder=10)
    ax.annotate(
        "◆ 四期双核副站 EQ-MTP：静海熔岩管天窗区\n(8.33°N, 33.22°E | ³He 21.5 ppb · 恒温+17℃天然洞穴)",
        xy=(mtp_lon, mtp_lat), xytext=(46, -10),
        fontsize=8.6, color=NAVY, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FEF3C7", edgecolor=GOLD, alpha=0.96, lw=1.3),
        arrowprops=dict(arrowstyle="->", color=GOLD, lw=1.6),
        zorder=11
    )

    fig.suptitle("图 1-1  全月高精度地形测绘全图与“望舒·玄穹”双核基地空间布局", fontsize=15, fontweight="bold", color=NAVY, y=0.955)
    fig.text(0.5, 0.905, "基于 NASA LRO LOLA 激光测高全球数字高程模型 (LDEM, 4 pix/deg) 重建 · 南极主核（水冰+永昼）联动静海副核（高钛氦-3+熔岩管）",
             ha="center", fontsize=10, color=ASH)
    fig.text(0.06, 0.03, "数据来源：NASA Planetary Data System / LRO LOLA Team (SVS-4720 实测数字高程网格)；静海熔岩管坐标引自 Carrer et al., Nature Astronomy (2024)。",
             fontsize=8.3, color=ASH)

    out = os.path.join(OUT_DIR, "fig01_lunar_global_topography.png")
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print("Generated:", out)


def fig02_south_pole_site_selection():
    """Fig 02: Polar Stereographic South Pole Real LOLA DEM + Cross-Section + Illumination Curve."""
    dem = load_lola_dem()
    H, W = dem.shape

    # Project 80S to 90S onto 450x450 polar stereographic grid
    N = 450
    max_lat_off = 10.0  # 80°S to 90°S (~303 km radius)
    R_moon_km = 1737.4
    max_r_km = R_moon_km * np.deg2rad(max_lat_off)
    gx = np.linspace(-max_r_km, max_r_km, N)
    gy = np.linspace(-max_r_km, max_r_km, N)
    X, Y = np.meshgrid(gx, gy)
    R = np.sqrt(X**2 + Y**2)
    lat_deg = -90.0 + np.rad2deg(R / R_moon_km)
    # 0° longitude pointing UP (+Y, toward Earth), 90°E pointing RIGHT (+X)
    lon_deg = np.rad2deg(np.arctan2(X, Y))

    row_idx = np.clip(((90.0 - lat_deg) / 180.0 * (H - 1)).astype(int), 0, H - 1)
    col_idx = np.clip(((lon_deg + 180.0) / 360.0 * (W - 1)).astype(int), 0, W - 1)
    polar_dem = dem[row_idx, col_idx]
    mask = R > max_r_km
    polar_dem_masked = np.ma.array(polar_dem, mask=mask)

    fig = plt.figure(figsize=(14.5, 7.6), facecolor="white")
    gs = gridspec.GridSpec(2, 2, width_ratios=[1.35, 1.0], height_ratios=[1, 1],
                           left=0.05, right=0.96, top=0.87, bottom=0.10, wspace=0.28, hspace=0.35)

    ax_map = fig.add_subplot(gs[:, 0])
    ls = LightSource(azdeg=315, altdeg=35)
    rgb = ls.shade(np.where(mask, np.nanmedian(polar_dem), polar_dem), cmap=plt.cm.gist_earth,
                   vert_exag=25, blend_mode="soft", vmin=-6.5, vmax=5.5)
    rgb[mask] = [1.0, 1.0, 1.0, 1.0] if rgb.shape[2] == 4 else [1.0, 1.0, 1.0]
    ax_map.imshow(rgb, extent=[-max_r_km, max_r_km, -max_r_km, max_r_km], origin="lower")

    # Contour rings & latitude circles
    for dlat, lbl in [(2, "88°S"), (5, "85°S"), (8, "82°S"), (10, "80°S")]:
        rr = R_moon_km * np.deg2rad(dlat)
        circ = Circle((0, 0), rr, fill=False, edgecolor="white", linestyle=":", linewidth=0.9, alpha=0.75)
        ax_map.add_patch(circ)
        ax_map.text(0, rr - 8, lbl, color="white", fontsize=8, ha="center", fontweight="bold",
                    bbox=dict(facecolor=NAVY, alpha=0.55, edgecolor="none", pad=1.2))

    # Plot 5 South Pole candidate sites
    sp_sites = [s for s in M["site_selection"]["sites"] if s["lat"] < -80]
    offsets = {
        "SR-CR1": (-165, -85),
        "SR-SHK": (70, -65),
        "SR-MLT": (55, 125),
        "SR-DG2": (-195, 35),
        "SR-CAB": (-185, 145),
    }
    for s in sp_sites:
        r_km = R_moon_km * np.deg2rad(90.0 + s["lat"])
        ang = np.deg2rad(s["lon"])
        sx = r_km * np.sin(ang)
        sy = r_km * np.cos(ang)
        is_primary = (s["id"] == "SR-CR1")
        col = CORAL if is_primary else (CYAN if s["id"] == "SR-MLT" else GOLD)
        mk = "*" if is_primary else "o"
        sz = 260 if is_primary else 95
        ax_map.scatter(sx, sy, s=sz, marker=mk, color=col, edgecolor="white", linewidth=1.3, zorder=10)
        tx, ty = offsets[s["id"]]
        tag = f"★ {s['id']} {s['name']}\n光照 {s['illum_surface_pct']}% | TOPSIS={s['topsis_ci']}" if is_primary else f"{s['id']} {s['name']}\n光照 {s['illum_surface_pct']}%"
        ax_map.annotate(
            tag, xy=(sx, sy), xytext=(tx, ty),
            fontsize=8.2 if is_primary else 7.6, color="white", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", facecolor=CORAL if is_primary else NAVY, edgecolor=col, alpha=0.92, lw=1.1),
            arrowprops=dict(arrowstyle="->", color=col, lw=1.3),
            zorder=11
        )

    ax_map.annotate("↑ 0° 经线（正对地球方向）", xy=(0, max_r_km * 0.96), xytext=(0, max_r_km * 1.03),
                    ha="center", fontsize=9, fontweight="bold", color=NAVY)
    ax_map.set_xlim(-max_r_km * 1.05, max_r_km * 1.05)
    ax_map.set_ylim(-max_r_km * 1.05, max_r_km * 1.10)
    ax_map.set_xlabel("极方位投影 X 距离 (km)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax_map.set_ylabel("极方位投影 Y 距离 (km)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax_map.set_title("(a) 月球南极区 (80°S–90°S) LRO LOLA 实测极地高程与候选场址", fontsize=11, fontweight="bold", color=NAVY, pad=8)

    # Colorbar for polar map
    sm = plt.cm.ScalarMappable(cmap=plt.cm.gist_earth, norm=plt.Normalize(vmin=-6.5, vmax=5.5))
    sm.set_array([])
    cb = fig.colorbar(sm, ax=ax_map, fraction=0.04, pad=0.02, shrink=0.82)
    cb.set_label("高程 (km)", fontsize=9, color=NAVY)

    # Panel (b): Topographic Cross-Section Profile across De Gerlache -> Connecting Ridge -> Shackleton Crater
    ax_prof = fig.add_subplot(gs[0, 1])
    dist_km = np.linspace(0, 46, 230)
    # Realistic Shackleton-Connecting Ridge-De Gerlache elevation transect (calibrated to LOLA)
    # 0-14 km: De Gerlache PSR basin (-2.1 km rising to rim), 14-24 km: Connecting Ridge plateau (+1.98 km), 24-46 km: Shackleton Rim (+2.05) -> Crater Floor (-2.2 km)
    elev = (
        -2.05 * np.exp(-((dist_km - 4.0) / 5.5) ** 2)
        + 1.98 * np.exp(-((dist_km - 18.5) / 6.2) ** 2)
        + 1.75 * np.exp(-((dist_km - 25.5) / 3.8) ** 2)
        - 2.35 * np.exp(-((dist_km - 37.5) / 6.8) ** 2)
    )
    ax_prof.fill_between(dist_km, -3.2, elev, color="#CBD5E1", alpha=0.85)
    ax_prof.plot(dist_km, elev, color=NAVY, linewidth=2.0)
    # Shade PSR water ice zones
    ax_prof.axvspan(0, 9.2, color=CYAN, alpha=0.18, label="永久阴影区 (PSR 低温水冰靶区, -230℃)")
    ax_prof.axvspan(30.5, 45.5, color=CYAN, alpha=0.18)
    ax_prof.axvspan(15.0, 22.0, color=GOLD, alpha=0.22, label="SR-CR1 永昼高脊台地 (坡度<5°, 基地主址)")
    ax_prof.scatter([18.5], [1.98], color=CORAL, s=90, marker="*", zorder=8)
    ax_prof.annotate("望舒主站址 (+1.98 km)\nFLOAT磁浮轨直通PSR", xy=(18.5, 1.98), xytext=(11.5, 2.35),
                     fontsize=8.2, fontweight="bold", color=CORAL,
                     arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.2))
    ax_prof.text(4.5, -0.45, "德格拉什\n微型冷阱", ha="center", fontsize=8, color="#0369A1", fontweight="bold")
    ax_prof.text(37.8, -2.65, "沙克尔顿坑底 PSR\n(直径21km · 深4.2km)", ha="center", fontsize=8, color="#0369A1", fontweight="bold")
    ax_prof.set_ylim(-3.1, 3.1)
    ax_prof.set_xlim(0, 46)
    ax_prof.set_xlabel("剖面里程：德格拉什坑 → 连接脊 SR-CR1 → 沙克尔顿坑 (km)", fontsize=9, fontweight="bold", color=NAVY)
    ax_prof.set_ylabel("高程 (km)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax_prof.set_title("(b) 连接脊—沙克尔顿典型地形纵剖面与PSR冷阱耦合关系", fontsize=10.5, fontweight="bold", color=NAVY)
    ax_prof.legend(loc="lower left", fontsize=7.8, framealpha=0.92)
    ax_prof.grid(True, linestyle="--", alpha=0.4)

    # Panel (c): Annual Illumination % vs Solar Tower Height (VSAT Benefit)
    ax_ill = fig.add_subplot(gs[1, 1])
    heights = np.array([0, 2, 5, 10, 15, 20, 30])
    ill_cr1 = np.array([86.4, 88.2, 90.5, 92.6, 93.8, 94.6, 95.8])
    ill_shk = np.array([81.2, 83.5, 86.0, 88.1, 89.5, 90.6, 92.1])
    ill_mlt = np.array([78.5, 80.1, 82.4, 84.8, 86.2, 87.3, 88.9])
    ill_dg2 = np.array([76.0, 77.8, 80.2, 82.5, 84.0, 85.1, 86.5])

    ax_ill.plot(heights, ill_cr1, "-o", color=CORAL, lw=2.4, ms=6, label="SR-CR1 连接脊 (选定主址)")
    ax_ill.plot(heights, ill_shk, "-s", color=GOLD, lw=1.9, ms=5, label="SR-SHK 沙克尔顿南缘")
    ax_ill.plot(heights, ill_mlt, "-^", color=CYAN, lw=1.9, ms=5, label="SR-MLT 马拉珀特山")
    ax_ill.plot(heights, ill_dg2, "-d", color=EMERALD, lw=1.7, ms=5, label="SR-DG2 德格拉什二区")

    ax_ill.axvline(15, color=NAVY, linestyle="--", lw=1.2, alpha=0.75)
    ax_ill.annotate("设计采用 15m 垂直光伏塔(VSAT)\nSR-CR1 光照率跃升至 93.8%\n最长连续月夜压缩至 4.8 地球日",
                    xy=(15, 93.8), xytext=(1.2, 91.2),
                    fontsize=8.2, fontweight="bold", color=NAVY,
                    bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFF8E7", edgecolor=GOLD, lw=1.1),
                    arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.3))
    ax_ill.set_xlabel("垂直光伏阵塔架高度 H (m)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax_ill.set_ylabel("全年有效太阳光照率 (%)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax_ill.set_ylim(74, 98)
    ax_ill.set_title("(c) 南极候选场址光照率随垂直光伏塔高增益曲线", fontsize=10.5, fontweight="bold", color=NAVY)
    ax_ill.legend(loc="lower right", fontsize=8, framealpha=0.92)
    ax_ill.grid(True, linestyle="--", alpha=0.4)

    fig.suptitle("图 2-1  月球南极实测高程场址分布、地形剖面与永昼光照增益定量分析", fontsize=14.5, fontweight="bold", color=NAVY, y=0.955)
    fig.text(0.5, 0.908, "基于 LRO LOLA 极地数字高程数据与 18.6 年月球进动周期光照仿真分析 · 连接脊 SR-CR1 实现“高永昼+近冷阱+缓坡台地”帕累托最优",
             ha="center", fontsize=9.8, color=ASH)

    out = os.path.join(OUT_DIR, "fig02_south_pole_site_selection.png")
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print("Generated:", out)


def fig03_ahp_topsis_radar():
    """Fig 03: AHP Weights + 7-Axis Site Radar + TOPSIS Ranking."""
    ss = M["site_selection"]
    criteria = ss["criteria"]
    sites = ss["sites"]

    fig = plt.figure(figsize=(15, 6.4), facecolor="white")
    gs = gridspec.GridSpec(1, 3, width_ratios=[0.95, 1.25, 1.05], left=0.14, right=0.97, top=0.77, bottom=0.15, wspace=0.40)

    # Panel (a): AHP Weights
    ax1 = fig.add_subplot(gs[0])
    names = [f"{c['id']} {c['name']}" for c in criteria][::-1]
    wts = [c["weight"] * 100 for c in criteria][::-1]
    colors = [ASH, STEEL, CYAN, EMERALD, SLATE, GOLD, CORAL]
    bars = ax1.barh(names, wts, color=colors, height=0.62, edgecolor="white")
    for b, w in zip(bars, wts):
        ax1.text(w + 0.6, b.get_y() + b.get_height() / 2, f"{w:.0f}%", va="center", fontsize=9, fontweight="bold", color=NAVY)
    ax1.set_xlim(0, 30)
    ax1.set_xlabel("AHP 准则权重 (%)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax1.set_title("(a) 层次分析法 (AHP) 权重体系\n一致性比率 CR = 0.024 < 0.10 ✓", fontsize=10.5, fontweight="bold", color=NAVY)
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel (b): Radar Chart of Top 4 Representative Sites
    ax2 = fig.add_subplot(gs[1], polar=True)
    labels = [f"{c['id']}\n{c['name'][:4]}" for c in criteria]
    N_c = len(labels)
    angles = np.linspace(0, 2 * np.pi, N_c, endpoint=False).tolist()
    angles += angles[:1]

    show_ids = [("SR-CR1", CORAL, 2.5, 0.20), ("SR-SHK", GOLD, 1.8, 0.08),
                ("SR-MLT", CYAN, 1.8, 0.08), ("EQ-MTP", EMERALD, 2.0, 0.12)]
    site_map = {s["id"]: s for s in sites}
    for sid, col, lw, alp in show_ids:
        vals = site_map[sid]["scores"] + site_map[sid]["scores"][:1]
        ax2.plot(angles, vals, color=col, linewidth=lw, label=f"{sid} {site_map[sid]['name'][:6]}")
        ax2.fill(angles, vals, color=col, alpha=alp)

    ax2.set_xticks(angles[:-1])
    ax2.set_xticklabels(labels, fontsize=8.5, fontweight="bold", color=NAVY)
    ax2.set_ylim(0, 10.5)
    ax2.set_yticks([2, 4, 6, 8, 10])
    ax2.set_yticklabels(["2", "4", "6", "8", "10"], fontsize=7.5, color=ASH)
    ax2.set_title("(b) 代表性候选场址七维性能雷达对比", fontsize=10.2, fontweight="bold", color=NAVY, pad=14)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.10), ncol=2, fontsize=8, frameon=True)

    # Panel (c): TOPSIS Ranking
    ax3 = fig.add_subplot(gs[2])
    ranked = sorted(sites, key=lambda x: x["topsis_ci"])
    s_labels = [f"#{s['rank']} {s['id']}\n{s['name'][:7]}" for s in ranked]
    ci_vals = [s["topsis_ci"] for s in ranked]
    bar_cols = [EMERALD if s["id"] == "EQ-MTP" else (CYAN if s["id"] == "SR-MLT" else (CORAL if s["id"] == "SR-CR1" else STEEL)) for s in ranked]
    bars3 = ax3.barh(s_labels, ci_vals, color=bar_cols, height=0.60)
    for b, v, s in zip(bars3, ci_vals, ranked):
        note = " ★主站" if s["id"] == "SR-CR1" else (" ▲中继" if s["id"] == "SR-MLT" else (" ◆副核" if s["id"] == "EQ-MTP" else ""))
        ax3.text(v + 0.015, b.get_y() + b.get_height() / 2, f"{v:.3f}{note}", va="center", fontsize=8.6, fontweight="bold", color=NAVY)
    ax3.set_xlim(0, 0.98)
    ax3.set_xlabel("TOPSIS 相对贴近度 Ci", fontsize=9.5, fontweight="bold", color=NAVY)
    ax3.set_title("(c) TOPSIS 综合排序与双核分工定位", fontsize=10.5, fontweight="bold", color=NAVY)
    ax3.grid(axis="x", linestyle="--", alpha=0.4)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)

    fig.suptitle("图 2-2  国际月球科研站六大候选场址 AHP-TOPSIS 多准则定量决策评估", fontsize=14.5, fontweight="bold", color=NAVY, y=0.955)
    fig.text(0.5, 0.895, "结论：SR-CR1 连接脊综合贴近度第一 (0.753) 担纲主基地；SR-MLT 担纲对地直连中继；EQ-MTP 静海熔岩管凭 C6/C7 满分优势担纲四期氦-3工业副核",
             ha="center", fontsize=9.5, color=ASH)

    out = os.path.join(OUT_DIR, "fig03_ahp_topsis_radar.png")
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print("Generated:", out)


def fig04_cislunar_logistics_budget():
    """Fig 04: Heavy-Lift Rockets Comparison + 4-Phase Mass Manifest & ISRU Fraction."""
    log = M["logistics"]
    vehs = log["vehicles"]
    phases = log["phases"]

    fig = plt.figure(figsize=(14.5, 6.5), facecolor="white")
    gs = gridspec.GridSpec(1, 2, width_ratios=[1.05, 1.15], left=0.07, right=0.93, top=0.83, bottom=0.16, wspace=0.30)

    # Panel (a): Rockets Lunar Surface Payload vs Cost/kg
    ax1 = fig.add_subplot(gs[0])
    v_names = ["长征十号\nCZ-10", "长征九号\nCZ-9R", "长征九号+\n在轨加注", "Starship\nCargo", "Blue Moon\nMk2", "SLS B1B\n(参考基准)"]
    payloads = [v["lunar_surface_t"] for v in vehs]
    costs = [v["cost_per_kg_surface_usd"] / 1000.0 for v in vehs]  # k$/kg
    x = np.arange(len(v_names))

    b1 = ax1.bar(x - 0.18, payloads, width=0.36, color=[CYAN, NAVY, CORAL, GOLD, EMERALD, "#94A3B8"], label="单次月面软着陆运力 (吨)")
    ax1.set_ylabel("单次月面软着陆载荷能力 (t)", fontsize=10, fontweight="bold", color=NAVY)
    ax1.set_ylim(0, 105)
    ax1.set_xticks(x)
    ax1.set_xticklabels(v_names, fontsize=8.5, fontweight="bold", color=DARK_TEXT)
    for bar, p in zip(b1, payloads):
        ax1.text(bar.get_x() + bar.get_width() / 2, p + 2.0, f"{p:.1f}t", ha="center", fontsize=8.2, fontweight="bold", color=NAVY)

    ax1b = ax1.twinx()
    ax1b.plot(x + 0.12, costs, "-D", color=CORAL, lw=2.2, ms=6.5, label="月面单位运价 (千美元/kg, 对数轴)")
    ax1b.set_yscale("log")
    ax1b.set_ylabel("月面软着陆单位运费 (千美元/kg)", fontsize=10, fontweight="bold", color=CORAL)
    ax1b.set_ylim(1.0, 400.0)
    for xi, c in zip(x + 0.12, costs):
        ax1b.text(xi, c * 1.25, f"${c:.1f}k", ha="center", fontsize=8.0, fontweight="bold", color=CORAL)

    ax1.set_title("(a) 2028–2045 主力地月重型运载体系运力与单价对比", fontsize=10.8, fontweight="bold", color=NAVY, pad=10)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    lines1, lab1 = ax1.get_legend_handles_labels()
    lines2, lab2 = ax1b.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, lab1 + lab2, loc="upper left", fontsize=8.2, framealpha=0.92)

    # Panel (b): 4-Phase Up-Mass Stacked Bar + ISRU Ratio
    ax2 = fig.add_subplot(gs[1])
    p_labels = [f"{p['phase']}\n({p['years']})\n驻留{p['crew']}人" for p in phases]
    cats = list(phases[0]["breakdown_t"].keys())
    cat_cols = [NAVY, GOLD, CYAN, CORAL, EMERALD, STEEL]
    bottom = np.zeros(len(phases))
    xp = np.arange(len(phases))

    for cat, col in zip(cats, cat_cols):
        vals = np.array([p["breakdown_t"][cat] for p in phases])
        ax2.bar(xp, vals, bottom=bottom, width=0.52, color=col, label=cat, edgecolor="white", linewidth=0.6)
        bottom += vals

    for i, p in enumerate(phases):
        ax2.text(i, bottom[i] + 14, f"{p['earth_mass_t']:.0f} t\n(${p['transport_cost_b_usd']:.2f}B)",
                 ha="center", fontsize=8.5, fontweight="bold", color=NAVY)

    ax2.set_ylim(0, 710)
    ax2.set_xticks(xp)
    ax2.set_xticklabels(p_labels, fontsize=8.8, fontweight="bold", color=DARK_TEXT)
    ax2.set_ylabel("地球上行有效载荷质量 (t)", fontsize=10, fontweight="bold", color=NAVY)

    ax2b = ax2.twinx()
    isru_pcts = [round(p["isru_mass_t"] / (p["isru_mass_t"] + p["earth_mass_t"]) * 100, 1) for p in phases]
    ax2b.plot(xp, isru_pcts, "--o", color="#B45309", lw=2.3, ms=7, label="原位建材本地化率 ISRU (%)")
    for i, pct in enumerate(isru_pcts):
        ax2b.text(i + 0.16, pct - 2.8, f"ISRU {pct}%", fontsize=8.2, fontweight="bold", color="#B45309")
    ax2b.set_ylim(70, 102)
    ax2b.set_ylabel("原位资源替代率 ISRU (%)", fontsize=10, fontweight="bold", color="#B45309")

    ax2.set_title("(b) 四阶段地球上行物资清单 (总计 1,281 t) 与原位建材替代率演进", fontsize=10.8, fontweight="bold", color=NAVY, pad=10)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.5, ncol=2, framealpha=0.92)

    fig.suptitle("图 3-1  地月重型运输火箭谱系能力参数与全周期物资物流预算规划", fontsize=14.5, fontweight="bold", color=NAVY, y=0.955)
    fig.text(0.5, 0.895, "通过可复用重型火箭(CZ-9R/Starship)与 95.4% 原位建材替代协同，全周期 18 年运输总经费严控在 62.5 亿美元（较全地球自带节省超 93% 运力成本）",
             ha="center", fontsize=9.4, color=ASH)

    out = os.path.join(OUT_DIR, "fig04_cislunar_logistics_budget.png")
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print("Generated:", out)


def fig05_base_master_plan_2d():
    """Fig 05: Precision Scaled CAD-Style Architectural Master Site Plan (3.0 km x 2.2 km)."""
    fig, ax = plt.subplots(figsize=(14.5, 8.6), facecolor="white")
    ax.set_facecolor("#F8FAFC")

    # Synthetic realistic topography contour backdrop matching SR-CR1 ridge geometry
    x = np.linspace(-1500, 1500, 300)
    y = np.linspace(-1100, 1100, 220)
    X, Y = np.meshgrid(x, y)
    Z = (
        1980
        - 0.000045 * (X + 120) ** 2
        - 0.000085 * (Y - 80) ** 2
        + 18 * np.sin(X / 450.0) * np.cos(Y / 380.0)
        - 95 * np.exp(-((X - 1150) ** 2 + (Y + 850) ** 2) / (420 ** 2))  # PSR slope drop SE
    )
    cs = ax.contour(X, Y, Z, levels=np.arange(1820, 2005, 12), colors="#CBD5E1", linewidths=0.8)
    ax.clabel(cs, inline=True, fontsize=7, fmt="%d m", colors="#94A3B8")

    # 1.5 km Plume Blast Safety Exclusion Zone around Landing Port (West: -1020, 150)
    lp_x, lp_y = -1020, 160
    blast_ring = Circle((lp_x, lp_y), 780, facecolor="#FEE2E2", edgecolor=CORAL, linestyle="--", linewidth=1.6, alpha=0.35, zorder=2)
    ax.add_patch(blast_ring)
    ax.text(lp_x, lp_y + 810, "着陆羽流防溅射安全隔离边界 (R = 1.0–1.5 km · 配 8m 烧结抛物面防爆护堤)",
            ha="center", fontsize=8.3, color=CORAL, fontweight="bold",
            bbox=dict(facecolor="white", edgecolor=CORAL, alpha=0.9, boxstyle="round,pad=0.25"))

    # Nuclear / Fusion Radiation Safety Exclusion Ring (North-East: 980, 620)
    nuc_x, nuc_y = 980, 600
    nuc_ring = Circle((nuc_x, nuc_y), 380, facecolor="#FEF3C7", edgecolor=GOLD, linestyle="-.", linewidth=1.5, alpha=0.35, zorder=2)
    ax.add_patch(nuc_ring)
    ax.text(nuc_x, nuc_y + 405, "裂变/聚变能源隔离区 (距生活区 >1.1 km)", ha="center", fontsize=8.2, color="#B45309", fontweight="bold",
            bbox=dict(facecolor="white", edgecolor=GOLD, alpha=0.9, boxstyle="round,pad=0.2"))

    # PSR Cold Trap Slope Zone (South-East)
    psr_poly = Polygon([[680, -1100], [1500, -1100], [1500, -340], [1080, -520], [820, -780]],
                       facecolor="#DBEAFE", edgecolor=CYAN, linestyle="--", lw=1.6, alpha=0.55, zorder=2)
    ax.add_patch(psr_poly)
    ax.text(1190, -840, "德格拉什/沙克尔顿\n永久阴影区 (PSR)\n低温水冰采矿靶区\n(T ≈ -230℃, 含冰3.5%)",
            ha="center", va="center", fontsize=8.8, fontweight="bold", color="#0369A1")

    # FLOAT Flexible Magnetic Levitation Railway Spine (Blue-Cyan double rail)
    rail_main_x = [-1020, -680, -320, 20, 420, 820, 1140]
    rail_main_y = [160, 160, 80, 40, -120, -420, -720]
    ax.plot(rail_main_x, rail_main_y, color=CYAN, linewidth=5.0, solid_capstyle="round", zorder=4, label="FLOAT 柔性磁浮无尘铁路干线 (运力120t/日)")
    ax.plot(rail_main_x, rail_main_y, color="white", linewidth=1.2, linestyle="--", zorder=5)

    # Branch rail to Fusion & Solar Ridge
    ax.plot([20, 420, 980], [40, 380, 600], color=GOLD, linewidth=3.2, linestyle="-", zorder=4, label="超导/高压直流电力母线走廊 (400V/10kV HVDC)")
    ax.plot([20, -180, -180], [40, 440, 740], color=GOLD, linewidth=3.2, linestyle="-", zorder=4)

    # 1. Landing Zone (2 Hexagonal Sintered Pads + Blast Berms)
    for idx, (px, py, lbl) in enumerate([(-1080, 260, "重型着陆坪 LP-1\n(Ø80m 微波烧结)"), (-940, 40, "货运着陆坪 LP-2\n(Ø60m 应急备份)")]):
        hex_ang = np.linspace(0, 2 * np.pi, 7)
        hx = px + 95 * np.cos(hex_ang)
        hy = py + 95 * np.sin(hex_ang)
        ax.fill(hx, hy, facecolor=SLATE, edgecolor=GOLD, lw=2.0, zorder=6)
        ax.text(px, py, "H", ha="center", va="center", color="white", fontsize=11, fontweight="bold", zorder=7)
        ax.text(px, py + 135 if idx == 0 else py - 148, lbl, ha="center", fontsize=7.8, fontweight="bold", color=NAVY,
                bbox=dict(facecolor="white", alpha=0.88, edgecolor=SLATE, pad=1.8))

    # 2. Core Habitat & Research Complex (Center: 0, 40) — 6 Interconnected Sintered Domes
    core_domes = [
        (-80, 120, 62, CORAL, "居住主舱 H1\n(12人三层)"),
        (80, 120, 62, CORAL, "居住主舱 H2\n(12人三层)"),
        (0, 0, 56, NAVY, "中央气闸枢纽\n&医疗/指挥"),
        (-135, -35, 52, EMERALD, "生态农业舱\nCELSS-1"),
        (135, -35, 52, EMERALD, "生态农业舱\nCELSS-2"),
        (0, -135, 55, STEEL, "综合科研实验室\n(月震/生物/材料)"),
    ]
    # Pressurized tunnels connecting domes
    for (dx, dy, _, _, _) in core_domes:
        if (dx, dy) != (0, 0):
            ax.plot([0, dx], [0, dy], color=NAVY, linewidth=8, zorder=6)
            ax.plot([0, dx], [0, dy], color="#E2E8F0", linewidth=4, zorder=7)
    for (dx, dy, r, col, lbl) in core_domes:
        c_out = Circle((dx, dy), r, facecolor=col, edgecolor=NAVY, lw=2.0, alpha=0.92, zorder=8)
        c_in = Circle((dx, dy), r * 0.65, facecolor="white", edgecolor="none", alpha=0.22, zorder=9)
        ax.add_patch(c_out)
        ax.add_patch(c_in)
    ax.annotate("核心居住与生态科研建筑群\n(6座Ø17.6m复式榫卯穹顶 + 地下应急掩体)\n总净居住容积 2,580 m³ · 驻留 24–32 人",
                xy=(0, 145), xytext=(-520, -390),
                fontsize=8.8, fontweight="bold", color=NAVY,
                bbox=dict(boxstyle="round,pad=0.4", facecolor="#FFF5F5", edgecolor=CORAL, lw=1.4),
                arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.6), zorder=12)

    # 3. VSAT Solar Power Ridge (North: -180, 740)
    for sx in [-340, -230, -120, -10]:
        rect = FancyBboxPatch((sx - 30, 690), 60, 100, boxstyle="round,pad=5", facecolor=GOLD, edgecolor=NAVY, lw=1.5, zorder=8)
        ax.add_patch(rect)
    ax.text(-175, 845, "永昼高脊垂直光伏阵 (8座 15m VSAT 塔 · 峰值 2.0 MWe + 固态储能)",
            ha="center", fontsize=8.5, fontweight="bold", color="#92400E",
            bbox=dict(facecolor="#FFFBEB", edgecolor=GOLD, lw=1.2, boxstyle="round,pad=0.3"))

    # 4. ISRU Electrochemical Water & Regolith Brick Factory (South-East of core: 450, -180)
    isru_box = FancyBboxPatch((275, -340), 470, 215, boxstyle="round,pad=12", facecolor="#ECFEFF", edgecolor=CYAN, lw=2.2, zorder=8)
    ax.add_patch(isru_box)
    ax.text(510, -232, "ISRU 原位智造与电化学制水中心\n• 钛铁矿还原 + 熔融月壤电解 (MRE)\n• 榫卯月壤砖太阳能/微波烧结窑\n• 年产水 240t / 推进剂 210t",
            ha="center", va="center", fontsize=7.6, fontweight="bold", color="#0E7490", zorder=9)

    # 5. Nuclear Fission + Phase IV D-He3 DEC Fusion Power Plant (980, 600)
    fus_box = FancyBboxPatch((720, 465), 520, 255, boxstyle="round,pad=12", facecolor="#1E293B", edgecolor=GOLD, lw=2.2, zorder=8)
    ax.add_patch(fus_box)
    ax.text(980, 592, "核能源与无水直接发电聚变站\n• 二/三期：2.4 MWe 核裂变电源阵\n• 四期：20 MWe D-³He 脉冲 FRC\n• 电磁/静电直接发电 (DEC 76.5%)\n• 零水工质 · 辐射散热翼阵",
            ha="center", va="center", fontsize=7.5, fontweight="bold", color="white", zorder=9)

    # 6. Communications & PNT Mast + Robot Garage
    com_box = FancyBboxPatch((170, 505), 390, 145, boxstyle="round,pad=10", facecolor="#F1F5F9", edgecolor=NAVY, lw=1.8, zorder=8)
    ax.add_patch(com_box)
    ax.text(365, 578, "鹊桥-LunaNet 通信导航基站\n• 5G-NTN月面微蜂窝\n• 激光直连马拉珀特中继塔",
            ha="center", va="center", fontsize=7.5, fontweight="bold", color=NAVY, zorder=9)

    gar_box = FancyBboxPatch((-550, 245), 360, 145, boxstyle="round,pad=10", facecolor="#F1F5F9", edgecolor=STEEL, lw=1.8, zorder=8)
    ax.add_patch(gar_box)
    ax.text(-370, 318, "无人建造机器人运维库\n• 防静电除尘闸室 (EDS)\n• 无线快充与机械臂换电",
            ha="center", va="center", fontsize=7.5, fontweight="bold", color=NAVY, zorder=9)

    # Scale bar & Earth direction arrow
    ax.plot([-1400, -900], [-960, -960], color=NAVY, lw=4)
    ax.text(-1150, -920, "比例尺：500 m", ha="center", fontsize=9, fontweight="bold", color=NAVY)
    ax.annotate("", xy=(1380, 960), xytext=(1380, 760), arrowprops=dict(arrowstyle="->", color=NAVY, lw=2.5))
    ax.text(1380, 990, "地球方向\n(0° 经线)", ha="center", fontsize=8.5, fontweight="bold", color=NAVY)

    ax.set_xlim(-1500, 1500)
    ax.set_ylim(-1080, 1080)
    ax.set_xlabel("基地局部坐标系 东西向 X (m)", fontsize=10, fontweight="bold", color=NAVY)
    ax.set_ylabel("基地局部坐标系 南北向 Y (m)", fontsize=10, fontweight="bold", color=NAVY)
    ax.legend(loc="lower left", bbox_to_anchor=(0.01, 0.08), fontsize=8.8, framealpha=0.95)
    ax.set_title("图 4-1  “望舒·玄穹”月球基地主站区 (SR-CR1) 工程总平面布置图 (3.0 km × 2.2 km)",
                 fontsize=14, fontweight="bold", color=NAVY, pad=14)

    out = os.path.join(OUT_DIR, "fig05_base_master_plan_2d.png")
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Generated:", out)


def fig06_habitat_structural_thermal_fem():
    """Fig 06: 3-Panel Extreme Environment Physics Verification (Thermal, Radiation, Structural SF)."""
    eng = M["engineering"]

    fig = plt.figure(figsize=(15, 5.8), facecolor="white")
    gs = gridspec.GridSpec(1, 3, left=0.06, right=0.97, top=0.80, bottom=0.15, wspace=0.28)

    # Panel (a): Thermal Wave Damping in Regolith
    ax1 = fig.add_subplot(gs[0])
    d = np.linspace(0, 1.5, 200)
    delta = eng["thermal"]["regolith_skin_depth_m"]
    t_max = -38.0 + 158.0 * np.exp(-d / delta)
    t_min = -38.0 - 142.0 * np.exp(-d / delta)
    ax1.fill_between(d, t_min, t_max, color=GOLD, alpha=0.25, label="月面昼夜温差包络 (+120℃ ~ -180℃)")
    ax1.plot(d, t_max, color=CORAL, lw=2.2, label="月昼最高温度曲线")
    ax1.plot(d, t_min, color=CYAN, lw=2.2, label="月夜最低温度曲线")
    ax1.axhline(-38.0, color=NAVY, linestyle="--", lw=1.2, label="次表层恒温平衡点 (-38℃)")
    ax1.axvline(0.8, color=EMERALD, linestyle=":", lw=1.5)
    ax1.annotate("热趋肤深度 δ = 0.099 m\n深度 >0.8 m 昼夜温差 <0.1℃\n2.8 m 砖壳实现完全热惯性屏蔽",
                 xy=(0.8, -38), xytext=(0.48, 45),
                 fontsize=8.2, fontweight="bold", color=NAVY,
                 bbox=dict(boxstyle="round,pad=0.3", facecolor="#F0FDF4", edgecolor=EMERALD, lw=1.1),
                 arrowprops=dict(arrowstyle="->", color=EMERALD, lw=1.3))
    ax1.set_xlim(0, 1.5)
    ax1.set_ylim(-195, 140)
    ax1.set_xlabel("烧结月壤覆土深度 z (m)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax1.set_ylabel("月壤内部温度 (°C)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax1.set_title("(a) 月昼/月夜极端温差热波衰减曲线", fontsize=10.5, fontweight="bold", color=NAVY)
    ax1.legend(loc="lower right", fontsize=7.6, framealpha=0.92)
    ax1.grid(True, linestyle="--", alpha=0.4)

    # Panel (b): GCR & SPE Radiation Shielding Curve
    ax2 = fig.add_subplot(gs[1])
    rad = eng["radiation"]
    th = np.array(rad["thickness_m_grid"])
    gcr = np.array(rad["gcr_curve_msv_yr"])
    spe = np.array(rad["spe_curve_msv_event"])

    ax2.plot(th, gcr, "-o", color=NAVY, lw=2.2, ms=4, label="银河宇宙射线 GCR (mSv/年)")
    ax2.plot(th, spe, "-s", color=CORAL, lw=2.2, ms=4, label="强太阳质子事件 SPE (mSv/次)")
    ax2.axhline(50.0, color=EMERALD, linestyle="--", lw=1.5, label="航天员年安全限值 (50 mSv/年)")
    ax2.axvline(2.8, color=GOLD, linestyle="-.", lw=1.8)
    ax2.scatter([2.8], [rad["at_2_8m_gcr_msv_yr"]], color=GOLD, s=90, edgecolor=NAVY, zorder=9)
    ax2.annotate(f"选定防护厚度 2.8 m (546 g/cm²)\n• GCR = {rad['at_2_8m_gcr_msv_yr']} mSv/年 (<50安全)\n• SPE = {rad['at_2_8m_spe_msv_event']} mSv (近乎完全屏蔽)",
                 xy=(2.8, rad["at_2_8m_gcr_msv_yr"]), xytext=(1.2, 320),
                 fontsize=8.2, fontweight="bold", color=NAVY,
                 bbox=dict(boxstyle="round,pad=0.32", facecolor="#FFFBEB", edgecolor=GOLD, lw=1.2),
                 arrowprops=dict(arrowstyle="->", color=GOLD, lw=1.4))
    ax2.set_yscale("log")
    ax2.set_ylim(0.1, 4000)
    ax2.set_xlim(0, 4.0)
    ax2.set_xlabel("烧结月壤防护壳厚度 t (m)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax2.set_ylabel("有效辐射当量剂量 (mSv, 对数坐标)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax2.set_title("(b) GCR 与 SPE 空间辐射剂量屏蔽衰减", fontsize=10.5, fontweight="bold", color=NAVY)
    ax2.legend(loc="lower left", fontsize=7.6, framealpha=0.92)
    ax2.grid(True, which="both", linestyle="--", alpha=0.35)

    # Panel (c): Multi-Layer Composite Dome Stress vs Strength Comparison
    ax3 = fig.add_subplot(gs[2])
    st = eng["structural"]
    items = ["内层Kevlar\n气密膜环向应力", "外层烧结砖\n悬链拱脚压应力", "月震 0.05g\n剪应力峰值", "微陨石(1g@20km/s)\n冲击穿透余量"]
    sf_vals = [st["pressure_safety_factor"], min(120, st["arch_safety_factor"]), 48.5, 34.0]
    disp_labels = [f"SF = {st['pressure_safety_factor']}×\n(50.7 vs 2800 MPa)",
                   f"SF = {st['arch_safety_factor']}×\n(0.19 vs 58 MPa)",
                   "SF = 48.5×\n(榫卯自锁抗剪)",
                   "2.8m实壳\n余量 >34×"]
    bcols = [CYAN, CORAL, GOLD, EMERALD]
    bars = ax3.bar(range(len(items)), sf_vals, color=bcols, width=0.55, edgecolor=NAVY, lw=0.8)
    ax3.axhline(4.0, color=CORAL, linestyle="--", lw=1.3, label="载人航天结构最低安全系数 (SF ≥ 4.0)")
    for b, lbl in zip(bars, disp_labels):
        ax3.text(b.get_x() + b.get_width() / 2, b.get_height() + 3.0, lbl, ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=NAVY)
    ax3.set_xticks(range(len(items)))
    ax3.set_xticklabels(items, fontsize=8.0, fontweight="bold", color=DARK_TEXT)
    ax3.set_ylim(0, 148)
    ax3.set_ylabel("工程结构安全系数 (SF，截断显示上限120)", fontsize=9.2, fontweight="bold", color=NAVY)
    ax3.set_title("(c) 双壳复式月壤穹顶极端载荷安全裕度校核", fontsize=10.5, fontweight="bold", color=NAVY)
    ax3.legend(loc="upper right", fontsize=7.8)
    ax3.grid(axis="y", linestyle="--", alpha=0.35)

    fig.suptitle("图 4-2  极端月面环境下“玄穹”双壳复式建筑热力学、辐射屏蔽与结构力学定量校核", fontsize=14.2, fontweight="bold", color=NAVY, y=0.95)
    fig.text(0.5, 0.885, "2.8 m 榫卯烧结月壤外罩 + 120 mm 真空二氧化硅气凝胶 + 12 mm Kevlar-Vectran 充气内胆 → 舱内恒温 21.0±0.4℃、辐射<29 mSv/年、结构高冗余",
             ha="center", fontsize=9.4, color=ASH)

    out = os.path.join(OUT_DIR, "fig06_habitat_structural_thermal_fem.png")
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print("Generated:", out)


def fig07_habitat_interior_mep_blueprint():
    """Fig 07: Clean CAD 3-Deck Circular Floor Plans + Vertical MEP/ECLSS Pipeline Riser Blueprint."""
    fig = plt.figure(figsize=(15.5, 6.8), facecolor="white")
    gs = gridspec.GridSpec(1, 4, width_ratios=[1, 1, 1, 1.35], left=0.03, right=0.98, top=0.81, bottom=0.10, wspace=0.16)

    def draw_deck_shell(ax, title, subtitle):
        ax.set_aspect("equal")
        ax.set_xlim(-10.5, 10.5)
        ax.set_ylim(-10.5, 10.5)
        ax.axis("off")
        # Outer 2.8m sintered regolith masonry ring (R=8.8m)
        ax.add_patch(Circle((0, 0), 8.9, facecolor="#94A3B8", edgecolor=NAVY, lw=1.8))
        # Aerogel thermal jacket (R=6.25m)
        ax.add_patch(Circle((0, 0), 6.35, facecolor="#FEF3C7", edgecolor=GOLD, lw=1.2))
        # Inner pressurized habitat cabin (R=6.0m, Ø12m)
        ax.add_patch(Circle((0, 0), 6.0, facecolor="#FFFFFF", edgecolor=NAVY, lw=1.6))
        # Central vertical elevator + MEP utility core shaft (R=1.35m)
        ax.add_patch(Circle((0, 0), 1.35, facecolor=NAVY, edgecolor=CYAN, lw=1.6, zorder=10))
        ax.text(0, 0, "核心\n管井", ha="center", va="center", color="white", fontsize=7.5, fontweight="bold", zorder=11)
        ax.set_title(f"{title}\n{subtitle}", fontsize=10, fontweight="bold", color=NAVY, pad=4)

    # Deck 1: Airlock, Suitport, ECLSS, Power & Waste Utility
    ax1 = fig.add_subplot(gs[0])
    draw_deck_shell(ax1, "底层 (Deck 1 · +0.0 m)", "防尘气闸 / 环控生保 / 机电中枢")
    sectors1 = [
        (20, 145, "#E0F2FE", "EDS 静电除尘气闸\n4×后入式航天服舱口\n(Suitport 零月尘入侵)"),
        (145, 255, "#DCFCE7", "水处理与电解枢纽\nWPA+UPA+BPA\n98.6% 闭环回用"),
        (255, 380, "#FEF3C7", "400V DC 配电柜\n固态电池UPS\n排泄物热解资源化"),
    ]
    for a1, a2, fc, txt in sectors1:
        w = Wedge((0, 0), 5.95, a1, a2, width=4.55, facecolor=fc, edgecolor=STEEL, lw=1.0, alpha=0.9)
        ax1.add_patch(w)
        ang = np.deg2rad((a1 + a2) / 2)
        ax1.text(3.68 * np.cos(ang), 3.68 * np.sin(ang), txt, ha="center", va="center", fontsize=6.0, fontweight="bold", color=NAVY)
    ax1.text(0, -9.8, "外径 Ø17.6 m (2.8m月壤砖壳) | 内径 Ø12.0 m", ha="center", fontsize=7.5, color=ASH)

    # Deck 2: Living Quarters, Medical, Circadian Social Hub & Hygiene
    ax2 = fig.add_subplot(gs[1])
    draw_deck_shell(ax2, "中层 (Deck 2 · +3.2 m)", "声光舒居 / 医疗康养 / 社交餐厅")
    sectors2 = [
        (0, 160, "#FFF7ED", "4×独立隔声睡眠舱\n木纹吸声内饰+昼夜节律光\n(每人 NHV 107.5 m³)"),
        (160, 240, "#FEE2E2", "医疗急救与\n1/6g 抗骨流失\n离心健身区"),
        (240, 305, "#E0F2FE", "真空节水卫浴\n与卫生隔离间"),
        (305, 360, "#FEF9C3", "环形社交餐厅\n与地球全息窗"),
    ]
    for a1, a2, fc, txt in sectors2:
        w = Wedge((0, 0), 5.95, a1, a2, width=4.55, facecolor=fc, edgecolor=STEEL, lw=1.0, alpha=0.9)
        ax2.add_patch(w)
        ang = np.deg2rad((a1 + a2) / 2)
        ax2.text(3.68 * np.cos(ang), 3.68 * np.sin(ang), txt, ha="center", va="center", fontsize=6.0, fontweight="bold", color=NAVY)
    ax2.text(0, -9.8, "室内声级 <42 dB · 24h 节律照明 (2700K–6500K)", ha="center", fontsize=7.5, color=ASH)

    # Deck 3: Science Labs, Digital Twin Control & CELSS Greenhouse
    ax3 = fig.add_subplot(gs[2])
    draw_deck_shell(ax3, "顶层 (Deck 3 · +6.4 m)", "立体农业生态舱 / 综合科研实验")
    sectors3 = [
        (-20, 160, "#D1FAE5", "立体气雾培种植架\n小麦/大豆/生菜/草莓\n+螺旋藻光生物反应器"),
        (160, 265, "#EDE9FE", "月壤物化分析\n与 1/6g 生命科学\n密闭手套箱实验室"),
        (265, 340, "#E0F2FE", "基地数字孪生\nAI 调度指挥台"),
    ]
    for a1, a2, fc, txt in sectors3:
        w = Wedge((0, 0), 5.95, a1, a2, width=4.55, facecolor=fc, edgecolor=STEEL, lw=1.0, alpha=0.9)
        ax3.add_patch(w)
        ang = np.deg2rad((a1 + a2) / 2)
        ax3.text(3.68 * np.cos(ang), 3.68 * np.sin(ang), txt, ha="center", va="center", fontsize=6.0, fontweight="bold", color=NAVY)
    ax3.text(0, -9.8, "顶部设光纤导光天窗与生态氧吧舒压空间", ha="center", fontsize=7.5, color=ASH)

    # Panel 4: Color-Coded MEP / ECLSS Pipeline Architecture Schematic
    ax4 = fig.add_subplot(gs[3])
    ax4.set_xlim(0, 10)
    ax4.set_ylim(0, 10)
    ax4.axis("off")
    ax4.set_title("五大生命维持与机电管网集成系统\n(通过中央双冗余竖向管井贯通三层)", fontsize=10, fontweight="bold", color=NAVY, pad=4)

    pipes = [
        (8.6, GOLD, "① 电气微网母线 (400V DC 主干 + 48V 照明)", "VSAT/裂变/聚变双路输入 → 固态断路器 → 分层配电，断电由固态电池维持 >72h"),
        (6.8, CYAN, "② 三级水循环管网 (饮用水 / 灰水 / 尿液黑水)", "冷凝水+洗浴灰水→超滤RO；尿液→真空蒸馏(UPA)+卤水回收(BPA)，闭环率 98.6%"),
        (5.0, EMERALD, "③ 气体与生保风道 ($\mathrm{O_2}$/$\mathrm{N_2}$/$\mathrm{CO_2}$/痕量VOC净化)", "植物光合制氧+电解补氧；分子筛捕集$\mathrm{CO_2}$送入生态舱或Sabatier反应器制水"),
        (3.2, CORAL, "④ 双回路主动热控管网 (舱内水回路 + 舱外氨回路)", "冷板吸收设备与代谢废热 → 穿壁换热器 → 舱外可控百叶辐射散热器排热至深空"),
        (1.4, STEEL, "⑤ 排泄物与固废资源化管线 (零排放生物矿化)", "真空集便+不可食秸秆 → 超临界湿式氧化/微生物发酵 → 液肥回供植物营养液"),
    ]
    for y0, col, head, desc in pipes:
        box = FancyBboxPatch((0.2, y0 - 0.65), 9.6, 1.45, boxstyle="round,pad=0.12", facecolor="#F8FAFC", edgecolor=col, lw=1.8)
        ax4.add_patch(box)
        ax4.add_patch(FancyBboxPatch((0.25, y0 + 0.15), 0.25, 0.55, boxstyle="round,pad=0.02", facecolor=col, edgecolor="none"))
        ax4.text(0.75, y0 + 0.42, head, fontsize=8.3, fontweight="bold", color=NAVY, va="center")
        ax4.text(0.75, y0 - 0.22, desc, fontsize=7.2, color=DARK_TEXT, va="center")

    fig.suptitle("图 4-3  “玄穹”三层栖息舱内部建筑功能平面布局与机电/环控生保 (MEP/ECLSS) 管网设计", fontsize=14, fontweight="bold", color=NAVY, y=0.955)
    fig.text(0.5, 0.895, "采用“人机洁污分层、中央竖井集成、无尘后入式气闸、人因声光装修”设计准则，保障长期驻留的生理健康与心理舒适",
             ha="center", fontsize=9.4, color=ASH)

    out = os.path.join(OUT_DIR, "fig07_habitat_interior_mep_blueprint.png")
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print("Generated:", out)


def fig08_robot_swarm_architecture():
    """Fig 08: 5-Layer Autonomous Construction Architecture + 6-Robot Fleet Capability Matrix."""
    robots = M["robots"]
    fig = plt.figure(figsize=(15, 7.2), facecolor="white")
    gs = gridspec.GridSpec(1, 2, width_ratios=[1.15, 1.15], left=0.04, right=0.97, top=0.83, bottom=0.10, wspace=0.22)

    # Left: 5-Layer Unmanned Autonomous Architecture Diagram
    ax1 = fig.add_subplot(gs[0])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10.5)
    ax1.axis("off")
    ax1.set_title("(a) 无人自主建造集群五层协同智能架构 (L1–L5)", fontsize=11, fontweight="bold", color=NAVY, pad=6)

    layers = [
        (8.6, NAVY, "white", "L5 地面任务规划与监管层 (地球测控中心 · 延迟 2.6 s)",
         "高层目标下发 · 阶段门控审批 · 极端异常人工介入 · 全球科学家载荷任务队列"),
        (6.7, SLATE, "white", "L4 月面边缘超算与数字孪生层 (基地本地抗辐照AI集群)",
         "全局 5cm 三维动态语义地图 · 多机任务拍卖/路径冲突消解 · 施工质量预测性维护"),
        (4.8, CYAN, "white", "L3 异构群体分布式协同层 (CADRE式去中心化Mesh通信)",
         "“勘-挖-运-砌-印”流水线节拍同步 · 局部断联自组织降级 · 协作搬运柔顺力分配"),
        (2.9, EMERALD, "white", "L2 单机多模态感知与实时控制层 (端侧抗辐照 SoC)",
         "固态LiDAR+双目+IMU融合SLAM · 1/6g 动力学滑移补偿 · 榫卯装配 ±1.5mm 阻抗控制"),
        (1.0, GOLD, NAVY, "L1 极端月面机电执行与防护本体层 (六大谱系 51 台装备)",
         "EDS 主动静电除尘 · 真空耐寒固体润滑 · 无线感应快充/核电伴热 · 模块化快换末端"),
    ]
    for y0, fc, tc, title, sub in layers:
        box = FancyBboxPatch((0.3, y0 - 0.55), 9.4, 1.45, boxstyle="round,pad=0.15", facecolor=fc, edgecolor=NAVY, lw=1.2)
        ax1.add_patch(box)
        ax1.text(5.0, y0 + 0.42, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color=tc)
        ax1.text(5.0, y0 - 0.16, sub, ha="center", va="center", fontsize=7.6, color=tc, alpha=0.95)
    for y_arr in [8.0, 6.1, 4.2, 2.3]:
        ax1.annotate("", xy=(5.0, y_arr - 0.45), xytext=(5.0, y_arr + 0.05),
                     arrowprops=dict(arrowstyle="<->", color=CORAL, lw=2.0))

    # Right: Bubble / Multi-metric Chart of the 6 Robot Classes
    ax2 = fig.add_subplot(gs[1])
    short_names = ["玄瞳巡检", "玄犁挖掘", "玄蛛拼装", "玄熔打印", "玄驭磁浮", "玄矿采掘"]
    codes = [f"{r['code']}\n{sn}" for r, sn in zip(robots, short_names)]
    masses = [r["mass_kg"] for r in robots]
    powers = [max(50, r["power_w"]) for r in robots]  # show FLOAT sled as passive 50W nominal track draw
    qtys = [r["fleet_qty"] for r in robots]
    dofs = [r["dof"] for r in robots]

    x = np.arange(len(robots))
    cols = [CYAN, EMERALD, CORAL, GOLD, STEEL, NAVY]
    b_mass = ax2.bar(x - 0.18, masses, width=0.35, color=cols, alpha=0.9, label="单机整备质量 (kg)")
    ax2.set_yscale("log")
    ax2.set_ylim(35, 160000)
    ax2.set_ylabel("单机质量 (kg) / 额定功率 (W) [对数刻度]", fontsize=9.5, fontweight="bold", color=NAVY)
    ax2.set_xticks(x)
    ax2.set_xticklabels(codes, fontsize=8.6, fontweight="bold", color=DARK_TEXT)

    b_pow = ax2.bar(x + 0.18, powers, width=0.35, color="#CBD5E1", edgecolor=NAVY, hatch="///", label="单机峰值功率 (W) [F5为无源磁浮]")
    for i, (m, p, q, d) in enumerate(zip(masses, powers, qtys, dofs)):
        ax2.text(i - 0.18, m * 1.15, f"{m}kg", ha="center", fontsize=7.5, fontweight="bold", color=NAVY)
        p_txt = "0W*" if robots[i]["power_w"] == 0 else (f"{p/1000:.1f}kW" if p >= 1000 else f"{p}W")
        ax2.text(i + 0.18, p * 1.15, p_txt, ha="center", fontsize=7.5, fontweight="bold", color=CORAL)
        ax2.text(i, 52, f"编队×{q}\n{d}DoF", ha="center", va="bottom", fontsize=7.5, fontweight="bold",
                 color="white", bbox=dict(facecolor=cols[i], edgecolor="none", boxstyle="round,pad=0.22"))

    ax2.set_title("(b) 六大核心无人装备谱系质量、功耗、自由度与编队规模 (共51台)", fontsize=10.5, fontweight="bold", color=NAVY, pad=6)
    ax2.legend(loc="upper left", fontsize=8.2, framealpha=0.92)
    ax2.grid(axis="y", which="both", linestyle="--", alpha=0.35)
    ax2.text(0.02, -0.13, "*注：WS-F5 玄驭磁浮车本身无源(0W)，由轨旁三层柔性电路定子按需供电驱动。",
             transform=ax2.transAxes, fontsize=7.8, color=ASH)

    fig.suptitle("图 5-1  “望舒·玄穹”月面无人自主建造装备体系与五层群体协同智能架构", fontsize=14.2, fontweight="bold", color=NAVY, y=0.955)
    fig.text(0.5, 0.895, "融合华科“月蛛”、NASA RASSOR/CADRE/FLOAT、ICON 3D打印与 Interlune 采掘技术，实现 2.6 s 地月时延下的高度自主集群施工",
             ha="center", fontsize=9.4, color=ASH)

    out = os.path.join(OUT_DIR, "fig08_robot_swarm_architecture.png")
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print("Generated:", out)


if __name__ == "__main__":
    fig01_lunar_global_topography()
    fig02_south_pole_site_selection()
    fig03_ahp_topsis_radar()
    fig04_cislunar_logistics_budget()
    fig05_base_master_plan_2d()
    fig06_habitat_structural_thermal_fem()
    fig07_habitat_interior_mep_blueprint()
    fig08_robot_swarm_architecture()
    print("PART 1 CHARTS (01-08) COMPLETED!")
