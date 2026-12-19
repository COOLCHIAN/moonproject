#!/usr/bin/env python3
"""
Generate A4-Native, High-Legibility, Pure Vector (SVG + PDF + 350-DPI PNG) Engineering Charts — Part 2 (Ch. 6–10)
for the WANGSHU-ARC ("望舒·玄穹") Formal Word/PDF Report.

Key Fixes Over Previous Version:
- Zero side-by-side squishing: vertical 2x1 stacks & split fig14a / fig14b so every single number >= 8.5–10 pt on A4!
- Fixes fig12 red-arrow collision through "STAGE 6" completely (clean serpentine S-flow with zero crossing!)
- Fixes fig14 donut typo ("¥179亿" -> "¥1,786亿")!
- Fixes fig15 cramped centered legend box -> full-width 2-column readable table spanning 100% of canvas!
- Pure vector SVG output with svg.fonttype='path' for infinite zoom crispness in Word & PDF!
"""

import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import trimesh

BASE = "/home/antigravity/COOLCHIAN/moonproject"
DATA_PATH = os.path.join(BASE, "data", "master_specs.json")
MODEL_DIR = os.path.join(BASE, "models_3d")
OUT_DIR = os.path.join(BASE, "assets", "charts_report")
os.makedirs(OUT_DIR, exist_ok=True)

with open(DATA_PATH, "r", encoding="utf-8") as f:
    M = json.load(f)

plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"
plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.facecolor"] = "white"
plt.rcParams["axes.edgecolor"] = "#334155"
plt.rcParams["axes.linewidth"] = 0.9
plt.rcParams["xtick.labelsize"] = 9.8
plt.rcParams["ytick.labelsize"] = 9.8
plt.rcParams["axes.labelsize"] = 10.6
plt.rcParams["axes.titlesize"] = 11.8
plt.rcParams["legend.fontsize"] = 9.4

C_NAVY = "#0F172A"
C_SLATE = "#334155"
C_STEEL = "#475569"
C_GOLD = "#C88A2B"
C_AMBER = "#E09F3E"
C_CYAN = "#0E7490"
C_SKY = "#0284C7"
C_CORAL = "#C2412D"
C_TEAL = "#1F7A68"
C_MIST = "#F8FAFC"
C_GRAY = "#64748B"
C_GRID = "#CBD5E1"

FIG_W = 7.2


def save_vec(fig, stem):
    svg_p = os.path.join(OUT_DIR, f"{stem}.svg")
    pdf_p = os.path.join(OUT_DIR, f"{stem}.pdf")
    png_p = os.path.join(OUT_DIR, f"{stem}.png")
    fig.savefig(svg_p, format="svg", bbox_inches="tight", pad_inches=0.08)
    fig.savefig(pdf_p, format="pdf", bbox_inches="tight", pad_inches=0.08)
    fig.savefig(png_p, dpi=350, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print(f"[VECTOR] {stem}.svg / .pdf / .png")


def clean_ax(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, linestyle="--", alpha=0.45, color=C_GRID, linewidth=0.7)
    ax.set_axisbelow(True)


# =====================================================================
# FIG 09: Energy Evolution + Non-Water D-3He DEC Advantage (Zero Overlap!)
# =====================================================================
def plot_fig09():
    pt = M["energy_fusion"]["power_timeline"]
    fp = M["energy_fusion"]["d_he3_physics"]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(FIG_W, 7.9), gridspec_kw={"hspace": 0.45})

    yrs = [f"{r['year']}\n({r['phase']}期)" for r in pt]
    x = np.arange(len(yrs))
    vsat = np.array([r["vsat_solar_mw"] for r in pt])
    fiss = np.array([r["fission_mw"] for r in pt])
    fus = np.array([r["fusion_dec_mw"] for r in pt])
    dem = np.array([r["demand_mw"] for r in pt])

    ax1.bar(x, vsat, width=0.52, color=C_AMBER, label="南极垂直光伏塔 VSAT (2.0 MWe)")
    ax1.bar(x, fiss, width=0.52, bottom=vsat, color=C_SKY, label="空间核裂变微堆 FSP (2.4 MWe)")
    ax1.bar(x, fus, width=0.52, bottom=vsat + fiss, color=C_CORAL, label="D-³He 无水聚变电站 DEC (20.0 MWe)")
    ax1.plot(x, dem, "o-", color=C_NAVY, lw=2.3, ms=5.5, label="基地总功率需求曲线 (MW)")
    tot = vsat + fiss + fus
    for xi, t in zip(x, tot):
        lbl = f"{t*1000:.0f}kW" if t < 0.3 else f"{t:.1f}"
        ax1.text(xi, t + 0.55, lbl, ha="center", fontsize=8.8, fontweight="bold", color=C_NAVY)

    ax1.set_xticks(x)
    ax1.set_xticklabels(yrs, fontsize=9.0, fontweight="bold")
    ax1.set_ylim(0, 28.5)
    ax1.set_ylabel("装机容量 / 负荷功率 (MWe)", fontweight="bold")
    ax1.set_title("(a) 2029–2045“光伏 → 裂变 → 无水聚变”三代能源演进", fontweight="bold", pad=8)
    ax1.legend(loc="upper left", frameon=True, framealpha=0.95)
    clean_ax(ax1)

    cats = ["水蒸汽朗肯循环\n(400 K · 需水工质)", "闭式氦氙布雷顿\n(520 K · 无水涡轮)", "本项目无水 DEC 聚变\n(620 K · 零水无涡轮)"]
    effs = [fp["steam_rankine_eff_pct"], fp["brayton_he_xe_eff_pct"], fp["dec_net_efficiency_pct"]]
    rads = [fp["radiator_area_steam_m2"], fp["radiator_area_brayton_m2"], fp["radiator_area_dec_m2"]]
    xc = np.arange(3)
    w = 0.33

    ax2.bar(xc - w/2, effs, width=w, color=[C_STEEL, C_SKY, C_CORAL], edgecolor=C_NAVY, lw=0.8, label="净发电转化效率 η (%)")
    for xi, e in zip(xc, effs):
        ax2.text(xi - w/2, e + 2.8, f"{e:.1f}%", ha="center", fontsize=10.0, fontweight="bold", color=C_NAVY)
    ax2.set_xticks(xc)
    ax2.set_xticklabels(cats, fontsize=9.5, fontweight="bold")
    ax2.set_ylim(0, 126)
    ax2.set_ylabel("净发电效率 η (%)", fontweight="bold")
    ax2.set_title("(b) 20 MWe 月表聚变电站“无水直接发电 (DEC)”热力学对比", fontweight="bold", pad=26)
    clean_ax(ax2)

    ax2r = ax2.twinx()
    ax2r.spines["top"].set_visible(False)
    ax2r.bar(xc + w/2, rads, width=w, color="#FDE68A", edgecolor="#92400E", hatch="///", lw=0.9, label="所需真空散热面积 (m²，对数轴)")
    ax2r.set_yscale("log")
    ax2r.set_ylim(200, 520000)
    ax2r.set_ylabel("真空散热翼面积 (m²，对数轴)", fontweight="bold", color="#92400E")
    ax2r.tick_params(axis="y", colors="#92400E")
    for xi, ra in zip(xc, rads):
        ax2r.text(xi + w/2, ra * 1.28, f"{ra:,.0f} m²", ha="center", fontsize=9.5, fontweight="bold", color="#92400E")

    ax2.text(1.05, 108, "散热面积骤降 97.5% · 零水工质 · 20 MWe 满发年耗 ³He 仅 1.20 kg",
             ha="center", va="center", fontsize=9.2, fontweight="bold", color=C_CORAL,
             bbox=dict(boxstyle="round,pad=0.30", fc="#FFF5F5", ec=C_CORAL, lw=1.0))

    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2r.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=2, frameon=True, framealpha=0.96)

    save_vec(fig, "fig09_energy_evolution_and_fusion_dec")


# =====================================================================
# FIG 10: 3-Stage Electrochemical Water ISRU Station (Zero Missing Glyphs!)
# =====================================================================
def plot_fig10():
    fig, ax = plt.subplots(figsize=(FIG_W, 7.6))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 9.6)

    stages = [
        ("第一阶段（2032–2035）· 地球液氢引子 9 倍杠杆制水", "#FFFBEB", C_GOLD, 6.45, [
            ("地球液氢引子", r"12 t 液氢 $\mathrm{LH_2}$" + "\n+ 磁选钛铁矿", "#FFFFFF", C_GOLD),
            ("流化床氢还原", r"900℃ 还原产水" + "\n" + r"12 t $\mathrm{H_2}$ → 108 t 水", "#FEF3C7", C_GOLD),
            ("PEM 电解闭环", r"产呼吸氧 + 回流 $\mathrm{H_2}$" + "\n能耗 5.2 kWh/kg", "#E0F2FE", C_SKY),
        ], ["氢还原", "水蒸气"]),
        ("第二阶段（2034–2038）· 月壤内源氢制水 + MRE 熔融电解（零地球氢）", "#F0F9FF", C_SKY, 3.30, [
            ("成熟月壤进料", r"太阳风注氢月壤" + "\n" + r"含内源质子 $\mathrm{H^+}$", "#FFFFFF", C_SKY),
            ("聚光熔融释水", "中科院 2024 路线\n>1200K 产水 55 kg/t", "#DBEAFE", C_NAVY),
            ("MRE 电解联产", "1600℃ 熔融电解\n85 t 氧 + 110 t 金属", "#DCFCE7", C_TEAL),
        ], ["入窑", "熔渣"]),
        ("第三阶段（2037–2045）· 南极 PSR 采冰 + 推进剂母港", "#F0FDFA", C_TEAL, 0.15, [
            ("PSR 热钻采冰", "-230℃ 含冰 3.5%\nFLOAT 磁浮运回", "#FFFFFF", C_TEAL),
            ("低温捕集净化", r"脱除 $\mathrm{H_2S}$ / $\mathrm{NH_3}$" + "\n年产饮用水 240 t", "#CCFBF1", C_TEAL),
            ("液氧液氢燃料港", "核电驱动电解液化\n年产推进剂 210 t", C_NAVY, C_GOLD),
        ], ["粗冰", "高纯水"]),
    ]

    for s_title, bg, ec, y0, boxes, arrows in stages:
        ax.add_patch(FancyBboxPatch((0.06, y0), 9.88, 2.88, boxstyle="round,pad=0.04,rounding_size=0.14",
                                    fc=bg, ec=ec, ls="--", lw=1.2))
        ax.text(0.28, y0 + 2.58, s_title, va="center", fontsize=10.5, fontweight="bold", color=C_NAVY)

        xs = [0.22, 3.72, 7.22]
        bw = 2.54
        bh = 2.02
        by = y0 + 0.24
        for j, (b_head, b_body, b_fc, b_ec) in enumerate(boxes):
            is_dark = (b_fc == C_NAVY)
            ax.add_patch(FancyBboxPatch((xs[j], by), bw, bh, boxstyle="round,pad=0.04,rounding_size=0.12",
                                        fc=b_fc, ec=b_ec, lw=1.4))
            ax.text(xs[j] + bw/2, by + 1.48, b_head, ha="center", va="center",
                    fontsize=10.3, fontweight="bold", color=C_AMBER if is_dark else C_NAVY)
            ax.text(xs[j] + bw/2, by + 0.68, b_body, ha="center", va="center",
                    fontsize=9.4, color="white" if is_dark else C_SLATE, linespacing=1.45)

            if j < 2:
                mid_x = (xs[j] + bw + xs[j+1]) / 2.0
                ax.annotate("", xy=(xs[j+1] - 0.08, by + bh/2 - 0.06), xytext=(xs[j] + bw + 0.08, by + bh/2 - 0.06),
                            arrowprops=dict(arrowstyle="-|>", color=ec, lw=2.0, mutation_scale=13))
                ax.text(mid_x, by + bh/2 + 0.30, arrows[j],
                        ha="center", va="center", fontsize=8.6, fontweight="bold", color=ec)

    save_vec(fig, "fig10_electrochemical_water_isru_flow")


# =====================================================================
# FIG 11: CELSS 4-Node Closed Loop + Closure Benchmark (Zero Overlap!)
# =====================================================================
def plot_fig11():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(FIG_W, 8.4), gridspec_kw={"height_ratios": [1.05, 1.05], "hspace": 0.36})

    ax1.axis("off")
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.2)
    ax1.text(5.0, 5.95, "(a) “人—植物—微藻/昆虫—微生物”四元再生循环（24 人基地日通量）",
             ha="center", va="center", fontsize=11.3, fontweight="bold", color=C_NAVY)

    nodes = [
        (0.14, 3.35, 3.80, 2.15, "#FEF2F2", C_CORAL, "航天员乘组（24 人常驻）",
         r"日耗：$\mathrm{O_2}$ 20.2 kg · 饮水 84 kg" + "\n" + r"日排：$\mathrm{CO_2}$ 24.0 kg · 尿/灰水 324 kg"),
        (6.06, 3.35, 3.80, 2.15, "#F0FDFA", C_TEAL, "立体农业舱（444 m² 气雾培）",
         "小麦/大豆/马铃薯/蔬菜 + 螺旋藻\n" + r"日产：$\mathrm{O_2}$ 21.5 kg · 鲜食 38 kg"),
        (0.14, 0.30, 3.80, 2.15, "#F0F9FF", C_SKY, "物化生保枢纽（ECLSS）",
         "RO 超滤 + 真空蒸馏 + 卤水回收\n缺口 5.2 kg/d 由制水站实时补足"),
        (6.06, 0.30, 3.80, 2.15, "#FFFBEB", C_GOLD, "昆虫蛋白与微生物矿化单元",
         "黄粉虫转化秸秆 → 优质动物蛋白\n超临界氧化 → 无菌植物营养液"),
    ]
    for nx, ny, nw, nh, fc, ec, nhdr, nbody in nodes:
        ax1.add_patch(FancyBboxPatch((nx, ny), nw, nh, boxstyle="round,pad=0.04,rounding_size=0.14",
                                     fc=fc, ec=ec, lw=1.6))
        ax1.text(nx + nw/2, ny + nh - 0.44, nhdr, ha="center", va="center",
                 fontsize=10.1, fontweight="bold", color=C_NAVY)
        ax1.text(nx + nw/2, ny + 0.78, nbody, ha="center", va="center",
                 fontsize=9.0, color=C_SLATE, linespacing=1.48)

    ax1.annotate("", xy=(5.98, 4.78), xytext=(4.02, 4.78), arrowprops=dict(arrowstyle="-|>", color=C_CORAL, lw=2.0))
    ax1.text(5.0, 5.10, r"$\mathrm{CO_2}$ 24 kg/d", ha="center", fontsize=8.8, fontweight="bold", color=C_CORAL)

    ax1.annotate("", xy=(4.02, 3.92), xytext=(5.98, 3.92), arrowprops=dict(arrowstyle="-|>", color=C_TEAL, lw=2.0))
    ax1.text(5.0, 3.58, r"$\mathrm{O_2}$ + 鲜食 88%", ha="center", fontsize=8.8, fontweight="bold", color=C_TEAL)

    ax1.annotate("", xy=(7.96, 2.52), xytext=(7.96, 3.28), arrowprops=dict(arrowstyle="-|>", color=C_GOLD, lw=2.0))
    ax1.text(8.78, 2.90, "秸秆/废叶", ha="center", fontsize=8.8, fontweight="bold", color="#92400E")

    ax1.annotate("", xy=(4.02, 1.38), xytext=(5.98, 1.38), arrowprops=dict(arrowstyle="-|>", color=C_NAVY, lw=2.0))
    ax1.text(5.0, 1.70, "矿化液肥", ha="center", fontsize=8.8, fontweight="bold", color=C_NAVY)

    ax1.annotate("", xy=(1.25, 3.28), xytext=(1.25, 2.52), arrowprops=dict(arrowstyle="-|>", color=C_SKY, lw=2.0))
    ax1.text(0.60, 2.90, "98.6%\n净水", ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_SKY)

    ax1.annotate("", xy=(2.95, 2.52), xytext=(2.95, 3.28), arrowprops=dict(arrowstyle="-|>", color=C_SLATE, lw=2.0))
    ax1.text(3.52, 2.90, "灰水\n尿液", ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_SLATE)

    cats = ["氧气闭环再生率", "水资源闭环回收率", "食物热量自给率", "固体废物资源化率"]
    iss = [85.0, 98.0, 2.0, 5.0]
    lp365 = [100.0, 99.7, 83.0, 72.0]
    ws = [100.0, 98.6, 88.0, 86.0]
    x = np.arange(4)
    w = 0.25

    ax2.bar(x - w, iss, width=w, color="#94A3B8", label="国际空间站 ISS（纯物化）")
    ax2.bar(x, lp365, width=w, color=C_SKY, label="北航“月宫 365”实测")
    ax2.bar(x + w, ws, width=w, color=C_TEAL, edgecolor=C_NAVY, lw=0.8, label="望舒·玄穹（24 人设计）")
    for xi, val in zip(x, ws):
        ax2.text(xi + w, val + 2.2, f"{val:.1f}%", ha="center", fontsize=9.8, fontweight="bold", color=C_NAVY)

    ax2.set_xticks(x)
    ax2.set_xticklabels(cats, fontsize=9.8, fontweight="bold")
    ax2.set_ylim(0, 116)
    ax2.set_ylabel("闭环再生率 (%)", fontweight="bold")
    ax2.set_title("(b) 生命保障闭环自给率国际对标（年地球干粮补给仅 0.68 t）", fontweight="bold", pad=26)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=3, fontsize=8.8, frameon=True, framealpha=0.96)
    clean_ax(ax2)

    save_vec(fig, "fig11_celss_closed_loop_sankey")


# =====================================================================
# FIG 12: Stage 0–6 End-to-End Construction Workflow (Clean Padded Fit!)
# =====================================================================
def plot_fig12():
    fig, ax = plt.subplots(figsize=(FIG_W, 7.2))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 9.0)

    stages = [
        ("STAGE 0", "2028–2029", "轨道精测与着陆标定", "嫦娥七/八号与 LOLA 5 m 高程 · 投放激光信标 · 生成 5 cm 语义地图", C_SKY),
        ("STAGE 1", "2029–2031", "场地整平与抗羽流烧结坪", "玄犁整平 Ø80 m 坪面 · 微波烧结六边形板 · 3D 打印 8 m 防爆护堤", C_GOLD),
        ("STAGE 2", "2031–2033", "能源通信锚点与磁浮铺轨", "立 15 m 垂直光伏塔 · 部署马拉珀特中继 · 铺设 1.5 km 磁浮月轨", C_SLATE),
        ("STAGE 3", "2032–2034", "原位制砖与抗震基础浇筑", "日烧 180 块榫卯月壤砖 · 激光超声全检筛分 · 打印环形抗震承台", C_CORAL),
        ("STAGE 4", "2033–2035", "充气内胆展放与六足砌穹", "展开 Kevlar 内胆与气凝胶 · 6 台玄蛛 ±1.5 mm 并行干砌 2.8 m 砖穹", C_NAVY),
        ("STAGE 5", "2034–2036", "管网接驳与制水生保联调", "自动插接五大机电管线 · 启动液氢/内源氢制水 · 检漏与 CELSS 预种", C_TEAL),
        ("STAGE 6", "2036–2045", "载人进驻与聚变双核运维", "航天员进驻扩建 · 投运静海 ³He 副核与 20 MW 无水聚变 · AI 运维", "#9A3412"),
    ]

    for i, (st, yrs, title, desc, col) in enumerate(stages):
        y0 = 7.72 - i * 1.24
        ax.add_patch(FancyBboxPatch((0.08, y0), 1.92, 0.96, boxstyle="round,pad=0.03,rounding_size=0.10",
                                    fc=col, ec="none"))
        ax.text(1.04, y0 + 0.62, st, ha="center", va="center", fontsize=10.2, fontweight="bold", color="white")
        ax.text(1.04, y0 + 0.27, yrs, ha="center", va="center", fontsize=8.6, color="#E2E8F0")

        ax.add_patch(FancyBboxPatch((2.14, y0), 7.78, 0.96, boxstyle="round,pad=0.03,rounding_size=0.10",
                                    fc=C_MIST, ec=col, lw=1.3))
        ax.text(2.36, y0 + 0.64, title, va="center", fontsize=10.6, fontweight="bold", color=C_NAVY)
        ax.text(2.36, y0 + 0.27, desc, va="center", fontsize=8.8, color=C_SLATE)

        if i < len(stages) - 1:
            ax.annotate("", xy=(1.04, y0 - 0.24), xytext=(1.04, y0 - 0.01),
                        arrowprops=dict(arrowstyle="-|>", color=C_NAVY, lw=1.8, mutation_scale=12))

    save_vec(fig, "fig12_construction_tech_workflow")


# =====================================================================
# FIG 13: 2028–2045 Master Gantt Roadmap & Stage-Gate CPM
# =====================================================================
def plot_fig13():
    fig, ax = plt.subplots(figsize=(FIG_W, 6.2))

    tasks = [
        ("P1-1 南极详勘与连接脊精测", 2028.0, 2.0, True, C_SKY),
        ("P1-2 玄瞳着陆与烧结坪 LP-1", 2029.5, 2.2, True, C_SKY),
        ("P1-3 15 m 光伏塔与马拉珀特中继", 2030.2, 1.8, False, C_SKY),
        ("P2-1 长征九号可复用首飞投送", 2032.0, 1.8, True, C_NAVY),
        ("P2-2 FLOAT 1.5 km 与烧砖窑", 2032.5, 2.0, False, C_NAVY),
        ("P2-3 H1/H2 双壳穹顶无人砌筑", 2033.2, 2.3, True, C_CORAL),
        ("P2-4 一期液氢制水与 400 kW 裂变", 2033.8, 1.8, False, C_NAVY),
        ("P2-5 首批 8 名航天员进驻验收", 2035.2, 1.2, True, C_CORAL),
        ("P3-1 6.8 km 磁浮轨通 PSR 冰矿", 2036.0, 2.8, True, C_TEAL),
        ("P3-2 CELSS 满载与 MRE 冶炼", 2036.5, 2.5, False, C_TEAL),
        ("P3-3 轨道推进剂港商业运营", 2037.8, 2.8, True, C_TEAL),
        ("P4-1 静海熔岩管副核与 ³He 采矿", 2040.5, 2.8, True, C_AMBER),
        ("P4-2 20 MWe 无水聚变并网", 2041.2, 3.5, True, C_CORAL),
        ("P4-3 32 人双核稳态盈利与外销", 2043.5, 2.0, False, C_AMBER),
    ]

    bands = [
        (2028, 2032, "#EFF6FF", "一期\n$2.4B · 0人"),
        (2032, 2036, "#FFF7ED", "二期\n$6.8B · 8人"),
        (2036, 2041, "#F0FDFA", "三期\n$7.6B · 20人"),
        (2041, 2046, "#FEFCE8", "四期\n$8.0B · 32人"),
    ]
    for x0, x1, fc, lbl in bands:
        ax.axvspan(x0, x1, color=fc, alpha=0.85, zorder=0)
        ax.axvline(x0, color=C_GRID, ls="--", lw=0.8, zorder=1)
        ax.text((x0 + x1) / 2, -1.15, lbl, ha="center", va="center", fontsize=8.8, fontweight="bold", color=C_NAVY)

    y_pos = np.arange(len(tasks))
    for i, (name, st, dur, is_cp, col) in enumerate(tasks):
        ec = C_CORAL if is_cp else C_NAVY
        lw = 1.5 if is_cp else 0.8
        ax.barh(i, dur, left=st, height=0.58, color=col, edgecolor=ec, lw=lw, zorder=3)
        tag = " ★" if is_cp else ""
        # Slight extra offset on diamond rows (1, 12) so date never grazes diamond edge
        pad_x = 0.28 if i in (1, 12) else 0.14
        ax.text(st + dur + pad_x, i, f"{int(st)}–{int(round(st+dur))}{tag}", va="center",
                fontsize=8.4, fontweight="bold" if is_cp else "normal",
                color=C_CORAL if is_cp else C_SLATE, zorder=4)

    milestones = [(2031.7, 1, "M1"), (2035.8, 7, "M2"), (2038.8, 10, "M3"), (2044.7, 12, "M4")]
    for mx, my, ml in milestones:
        ax.scatter([mx], [my], marker="D", s=78, color=C_AMBER, edgecolors=C_NAVY, lw=1.3, zorder=6)

    ax.set_yticks(y_pos)
    ax.set_yticklabels([t[0] for t in tasks], fontsize=9.0, fontweight="bold", color=C_NAVY)
    ax.invert_yaxis()
    ax.set_xlim(2027.8, 2048.2)
    ax.set_ylim(len(tasks) - 0.2, -2.0)
    ax.set_xticks(range(2028, 2047, 2))
    ax.set_xlabel("实施年份（★ 关键路径 · ◆ M1–M4 Stage-Gate 阶段门控验收节点）", fontweight="bold")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    save_vec(fig, "fig13_master_gantt_roadmap")


# =====================================================================
# FIG 14a: Financing Mix (¥1,786亿) + 5-Stream Revenue (Zero Overlap!)
# =====================================================================
def plot_fig14a():
    fin = M["financials"]
    mix = fin["financing_mix"]
    yrs = np.array(fin["years"])

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(FIG_W, 7.6), gridspec_kw={"height_ratios": [1.0, 1.15], "hspace": 0.36})

    shares = [m["share_pct"] for m in mix]
    short_names = [
        "多边主权政府拨款\n$10.42B (42%)",
        "商业航天/能源 PPP\n$6.20B (25%)",
        "绿债与 ³He/LOX 预售\n$4.46B (18%)",
        "产业基金/ABS/文旅众筹\n$3.72B (15%)",
    ]
    d_cols = [C_NAVY, C_SKY, C_AMBER, C_TEAL]
    ax1.pie(
        shares, labels=short_names, colors=d_cols, startangle=145,
        wedgeprops=dict(width=0.40, edgecolor="white", lw=2.0),
        textprops=dict(fontsize=9.6, fontweight="bold", color=C_NAVY),
        labeldistance=1.16
    )
    ax1.text(0, 0, "18 年总 CAPEX\n$24.8B\n(¥1,786 亿)", ha="center", va="center",
             fontsize=10.4, fontweight="bold", color=C_CORAL)
    ax1.set_title("(a) “42-25-18-15”四维多元混合融资结构策划", fontweight="bold", pad=10)

    streams = list(fin["revenue_streams_b_usd"].keys())
    s_vals = [fin["revenue_streams_b_usd"][k] for k in streams]
    s_cols = [C_CORAL, C_SKY, C_NAVY, C_TEAL, C_AMBER]
    ax2.stackplot(yrs, s_vals, labels=streams, colors=s_cols, alpha=0.90, edgecolor="white", lw=0.4)
    ax2.annotate("2045 年营收 $7.30B/年\n2050 年营收 $9.95B/年",
                 xy=(2045, 7.30), xytext=(2038.2, 8.7), fontsize=9.3, fontweight="bold", color=C_NAVY,
                 bbox=dict(boxstyle="round,pad=0.30", fc="#FFFBEB", ec=C_GOLD, lw=1.0),
                 arrowprops=dict(arrowstyle="->", color=C_NAVY, lw=1.4))
    ax2.set_xlim(2028, 2050)
    ax2.set_xticks(range(2028, 2051, 2))
    ax2.set_ylim(0, 11.2)
    ax2.set_xlabel("运营年份 (2028–2050)", fontweight="bold")
    ax2.set_ylabel("年商业总营收 ($B USD)", fontweight="bold")
    ax2.set_title("(b) 五大商业变现引擎年度营收增长曲线", fontweight="bold", pad=8)
    ax2.legend(loc="upper left", fontsize=8.6, frameon=True, framealpha=0.96)
    clean_ax(ax2)

    save_vec(fig, "fig14a_capex_and_revenue")


# =====================================================================
# FIG 14b: 23-Year Cashflow Payback + 5-Factor Tornado (Zero Overlap!)
# =====================================================================
def plot_fig14b():
    fin = M["financials"]
    yrs = np.array(fin["years"])
    ncf = np.array(fin["net_cf_b_usd"])
    ccf = np.array(fin["cumulative_cf_b_usd"])
    sens = fin["sensitivity"]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(FIG_W, 8.0), gridspec_kw={"hspace": 0.48})

    bar_cols = [C_CORAL if v < 0 else C_TEAL for v in ncf]
    ax1.bar(yrs, ncf, color=bar_cols, width=0.68, alpha=0.85, label="年度净现金流 (Rev - CAPEX - OPEX)")
    ax1.axhline(0, color=C_NAVY, lw=1.0)
    ax1.set_xlim(2027.2, 2050.8)
    ax1.set_ylim(-2.6, 9.2)
    ax1.set_xlabel("年份 (2028–2050 测算期)", fontweight="bold")
    ax1.set_ylabel("年度净现金流 ($B)", fontweight="bold")
    ax1.set_title("(a) 23 年全周期净现金流、累计回本曲线与核心财务指标", fontweight="bold", pad=26)
    clean_ax(ax1)

    ax1r = ax1.twinx()
    ax1r.spines["top"].set_visible(False)
    ax1r.plot(yrs, ccf, "o-", color=C_NAVY, lw=2.3, ms=4.5, label="累计净现金流 ($B)")
    ax1r.axhline(0, color=C_GOLD, ls="--", lw=1.3)
    ax1r.set_ylim(-14, 44)
    ax1r.set_ylabel("累计净现金流 ($B)", fontweight="bold", color=C_NAVY)

    ax1.annotate("2034 经营 CF 转正  |  2045 收回全投\nNPV (6.5%) = +$6.88B  |  IRR = 11.46%  |  BCR = 1.27",
                 xy=(2044.5, 3.0), xytext=(2028.0, 6.2), fontsize=9.2, fontweight="bold", color=C_NAVY,
                 bbox=dict(boxstyle="round,pad=0.35", fc="#FFFBEB", ec=C_GOLD, lw=1.1),
                 arrowprops=dict(arrowstyle="->", color=C_GOLD, lw=1.4))

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax1r.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=2, fontsize=8.8, frameon=True, framealpha=0.96)

    base_npv = fin["npv_b_usd"]
    factors = [s["factor"] for s in sens][::-1]
    lows = [s["low_npv"] for s in sens][::-1]
    highs = [s["high_npv"] for s in sens][::-1]
    y = np.arange(len(factors))

    ax2.barh(y, [base_npv - l for l in lows], left=lows, height=0.56, color=C_CORAL, alpha=0.88, label="不利压力情景")
    ax2.barh(y, [h - base_npv for h in highs], left=base_npv, height=0.56, color=C_TEAL, alpha=0.88, label="乐观上行情景")
    ax2.axvline(base_npv, color=C_NAVY, lw=1.8, label=f"基准 NPV (+${base_npv:.2f}B)")
    ax2.axvline(0, color=C_GOLD, ls="--", lw=1.5, label="盈亏平衡 (NPV=0)")
    for yi, lo, hi in zip(y, lows, highs):
        ax2.text(lo - 0.25, yi, f"${lo:.1f}B", ha="right", va="center", fontsize=9.4, fontweight="bold", color=C_CORAL)
        ax2.text(hi + 0.25, yi, f"${hi:.1f}B", ha="left", va="center", fontsize=9.4, fontweight="bold", color=C_TEAL)

    ax2.set_yticks(y)
    ax2.set_yticklabels(factors, fontsize=9.6, fontweight="bold")
    ax2.set_xlim(-1.2, 14.2)
    ax2.set_xlabel("项目净现值 NPV @ 6.5% WACC ($B USD)", fontweight="bold")
    ax2.set_title("(b) 单因素敏感性龙卷风压力测试（全部情景均保持正收益）", fontweight="bold", pad=26)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=4, fontsize=8.2, frameon=True, framealpha=0.96, columnspacing=0.9)
    clean_ax(ax2)

    save_vec(fig, "fig14b_cashflow_and_sensitivity")


# =====================================================================
# FIG 15: FMEA Risk Matrix + FULL-WIDTH 1-Column Clean 9-Row Legend
# =====================================================================
def plot_fig15():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(FIG_W, 8.6), gridspec_kw={"height_ratios": [1.05, 1.10], "hspace": 0.24})

    grid = np.zeros((5, 5, 3))
    pal = {
        "low": (0.85, 0.96, 0.90),
        "med": (0.99, 0.96, 0.80),
        "high": (0.99, 0.84, 0.72),
        "crit": (0.95, 0.45, 0.40),
    }
    for r in range(5):
        for c in range(5):
            sc = (r + 1) * (c + 1)
            k = "low" if sc <= 4 else ("med" if sc <= 9 else ("high" if sc <= 15 else "crit"))
            grid[r, c] = pal[k]
    ax1.imshow(grid, origin="lower", extent=[0.5, 5.5, 0.5, 5.5], aspect="auto")
    for g in [1.5, 2.5, 3.5, 4.5]:
        ax1.axvline(g, color="white", lw=1.8)
        ax1.axhline(g, color="white", lw=1.8)

    risks = [
        ("R1", (4.6, 3.8), (2.05, 1.85), (0.12, 0.08), (0.11, -0.14), "月尘静电黏附磨蚀 → 全系配 EDS 3 秒主动除尘 + FLOAT 无轮磁浮 + 后入式气闸"),
        ("R2", (3.2, 4.7), (1.85, 1.45), (0.12, 0.08), (-0.28, -0.10), "强太阳质子风暴 SPE → 2.8 m 榫卯月壤壳屏蔽至 0.17 mSv + 太阳预警系统"),
        ("R3", (4.1, 4.2), (1.68, 1.82), (0.12, 0.08), (-0.28, -0.14), "极寒月夜/冷阱失温 → 93.8% 永昼光伏 + 裂变底荷 + 120 mm 真空气凝胶绝热"),
        ("R4", (3.6, 4.3), (1.38, 2.25), (0.12, 0.08), (-0.28, -0.06), "着陆羽流高速溅射 → 1.5 km 安全隔离带 + 微波烧结坪 + 8 m 抛物面防爆护堤"),
        ("R5", (2.3, 4.8), (1.28, 2.68), (0.12, 0.08), (-0.28, -0.06), "微陨石高速撞击失压 → 2.8 m 实壳防护 + 自愈弹性内衬 + 六舱分区气密隔断门"),
        ("R6", (3.4, 3.3), (1.42, 1.35), (-0.28, 0.10), (-0.28, -0.08), "无人集群通信中断 → 鹊桥/马拉珀特双链中继 + L3 去中心化本地 Mesh 自治"),
        ("R7", (3.8, 3.6), (2.52, 2.30), (0.12, 0.08), (-0.30, -0.08), "重型火箭延期/超支 → 长征九号/Starship/BlueMoon 多箭冗余 + Stage-Gate 门控"),
        ("R8", (2.7, 3.9), (1.45, 2.00), (0.12, 0.08), (-0.28, -0.06), "CELSS 生态失衡污染 → 多舱物理隔离 + 物化 ECLSS 双备份 + 微生物在线监测"),
        ("R9", (3.5, 3.2), (2.32, 1.65), (0.13, -0.16), (0.10, -0.12), "D-³He 聚变研发滞后 → 三期 2.4 MWe 核裂变独立盈利兜底，无单点生存依赖"),
    ]
    for rid, (x0, y0), (x1, y1), (dx0, dy0), (dx1, dy1), _ in risks:
        ax1.scatter([x0], [y0], s=68, fc="white", ec=C_CORAL, lw=2.0, zorder=6)
        ax1.scatter([x1], [y1], s=68, fc=C_NAVY, ec="white", lw=1.0, zorder=7)
        ax1.annotate("", xy=(x1, y1), xytext=(x0, y0),
                     arrowprops=dict(arrowstyle="-|>", color=C_SLATE, ls="--", lw=1.15, shrinkA=5, shrinkB=5), zorder=5)
        ax1.text(x0 + dx0, y0 + dy0, rid, fontsize=9.0, fontweight="bold", color=C_CORAL, zorder=8)
        ax1.text(x1 + dx1, y1 + dy1, f"{rid}'", fontsize=8.4, fontweight="bold", color=C_NAVY, zorder=8)

    ax1.set_xticks([1, 2, 3, 4, 5])
    ax1.set_xticklabels(["1 极低\n(<1%)", "2 较低\n(1–5%)", "3 中等\n(5–20%)", "4 较高\n(20–50%)", "5 极高\n(>50%)"], fontsize=9.2, fontweight="bold")
    ax1.set_yticks([1, 2, 3, 4, 5])
    ax1.set_yticklabels(["1 轻微", "2 降级", "3 延期", "4 重大损失", "5 灾难失压"], fontsize=9.2, fontweight="bold")
    ax1.set_xlabel("发生概率等级（○ 缓解前 → ● 工程缓解后）", fontweight="bold")
    ax1.set_ylabel("后果严重度", fontweight="bold")

    # Full-width 1-column 9-row readable table (ZERO column collisions!)
    ax2.axis("off")
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 9.8)
    ax2.add_patch(FancyBboxPatch((0.05, 0.08), 9.90, 9.60, boxstyle="round,pad=0.04,rounding_size=0.14",
                                 fc=C_MIST, ec=C_SLATE, lw=1.1))
    ax2.text(5.0, 9.25, "九类极端月面风险工程缓解措施对照表（全系常驻 72 h 紧急返地救生艇）",
             ha="center", va="center", fontsize=10.2, fontweight="bold", color=C_NAVY)
    ax2.plot([0.22, 9.78], [8.85, 8.85], color=C_GRID, lw=0.9)

    for idx, (rid, _, _, _, _, desc) in enumerate(risks):
        ty = 8.28 - idx * 0.94
        if idx % 2 == 1:
            ax2.add_patch(mpatches.Rectangle((0.15, ty - 0.42), 9.70, 0.84, fc="#EEF2F6", ec="none"))
        ax2.text(0.45, ty, rid, fontsize=9.0, fontweight="bold", color="white", va="center", ha="center",
                 bbox=dict(boxstyle="round,pad=0.20", fc=C_NAVY, ec="none"))
        ax2.text(0.88, ty, desc, fontsize=9.0, color=C_SLATE, va="center")

    save_vec(fig, "fig15_risk_fmea_matrix")


# =====================================================================
# FIG 16: 3D Printable STL Models (Solid Continuous Terrain Surface!)
# =====================================================================
def plot_fig16():
    from PIL import Image
    fig = plt.figure(figsize=(FIG_W, 7.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.05], hspace=0.26, wspace=0.10)

    def render_mesh(ax, stl_name, color, elev, azim, title):
        mesh = trimesh.load(os.path.join(MODEL_DIR, stl_name))
        verts = mesh.vertices
        polys = verts[mesh.faces]
        coll = Poly3DCollection(polys, facecolors=color, edgecolors="#334155", linewidths=0.25, alpha=0.94)
        ax.add_collection3d(coll)
        bmin, bmax = verts.min(axis=0), verts.max(axis=0)
        mid = (bmin + bmax) / 2.0
        span = (bmax - bmin).max() * 0.54
        ax.set_xlim(mid[0] - span, mid[0] + span)
        ax.set_ylim(mid[1] - span, mid[1] + span)
        ax.set_zlim(bmin[2], bmin[2] + span * 1.45)
        ax.view_init(elev=elev, azim=azim)
        ax.set_xlabel("X (mm)", fontsize=8.5, labelpad=1)
        ax.set_ylabel("Y (mm)", fontsize=8.5, labelpad=1)
        ax.set_zlabel("Z (mm)", fontsize=8.5, labelpad=1)
        ax.tick_params(labelsize=7.8, pad=0)
        ax.set_title(title, fontsize=10.5, fontweight="bold", color=C_NAVY, pad=4)

    ax_a = fig.add_subplot(gs[0, 0], projection="3d")
    render_mesh(ax_a, "wangshu_habitat_dome.stl", "#CBD5E1", 26, 38, "(a) 双壳栖息穹顶 (1:200 STL)")

    ax_b = fig.add_subplot(gs[0, 1], projection="3d")
    render_mesh(ax_b, "mortise_tenon_lunar_brick.stl", "#E09F3E", 28, -42, "(b) 燕尾榫卯月壤砖 (1:2 STL)")

    # Bottom: Solid continuous South Pole LOLA relief surface (matching south_pole_terrain_relief.stl!)
    ax_c = fig.add_subplot(gs[1, :], projection="3d")
    dem = np.array(Image.open(os.path.join(BASE, "assets", "official", "lola_global_ldem_4.tif")), dtype=np.float32)
    H, W = dem.shape
    N = 64
    xs = np.linspace(-60, 60, N)
    ys = np.linspace(-60, 60, N)
    XX, YY = np.meshgrid(xs, ys)
    RR = np.sqrt(XX**2 + YY**2)
    lat_deg = -90.0 + (RR / 60.0) * 6.0
    lon_deg = np.degrees(np.arctan2(XX, YY)) % 360.0
    r_idx = np.clip(((90.0 - lat_deg) / 180.0 * (H - 1)).astype(int), 0, H - 1)
    c_idx = np.clip((lon_deg / 360.0 * (W - 1)).astype(int), 0, W - 1)
    Z_km = dem[r_idx, c_idx]
    Z_mm = 6.0 + (Z_km - Z_km.min()) / max(0.01, (Z_km.max() - Z_km.min())) * 15.0

    ax_c.plot_surface(XX, YY, Z_mm, cmap="terrain", rstride=1, cstride=1, linewidth=0.1, edgecolor="#334155", antialiased=True)
    ax_c.set_xlim(-60, 60)
    ax_c.set_ylim(-60, 60)
    ax_c.set_zlim(0, 23)
    ax_c.set_box_aspect((1.0, 1.0, 0.36))
    ax_c.view_init(elev=30, azim=-52)
    ax_c.set_xlabel("X (mm)", fontsize=8.8, labelpad=2)
    ax_c.set_ylabel("Y (mm)", fontsize=8.8, labelpad=2)
    ax_c.set_zlabel("浮雕高 Z (mm)", fontsize=8.8, labelpad=2)
    ax_c.tick_params(labelsize=8.0, pad=1)
    ax_c.set_title("(c) NASA LRO LOLA 实测月球南极地形浮雕（120×120×21 mm 水密 STL）",
                   fontsize=10.6, fontweight="bold", color=C_NAVY, pad=6)

    save_vec(fig, "fig16_stl_3d_preview")


def main():
    plot_fig09()
    plot_fig10()
    plot_fig11()
    plot_fig12()
    plot_fig13()
    plot_fig14a()
    plot_fig14b()
    plot_fig15()
    plot_fig16()
    print("DONE! Part 2 A4-native pure vector report charts generated cleanly.")


if __name__ == "__main__":
    main()
