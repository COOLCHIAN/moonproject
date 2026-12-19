#!/usr/bin/env python3
"""
Generate Figures 09-15 (300 DPI publication-grade scientific/engineering/financial charts)
for WANGSHU-ARC (望舒·玄穹) International Lunar Research Station.
"""

import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Circle
import matplotlib.gridspec as gridspec

plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "WenQuanYi Zen Hei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 300
plt.rcParams["savefig.dpi"] = 300

BASE = "/home/antigravity/COOLCHIAN/moonproject"
DATA_PATH = os.path.join(BASE, "data", "master_specs.json")
OUT_DIR = os.path.join(BASE, "assets", "charts")
os.makedirs(OUT_DIR, exist_ok=True)

with open(DATA_PATH, "r", encoding="utf-8") as f:
    M = json.load(f)

NAVY = "#0B132B"
SLATE = "#1C2541"
STEEL = "#3A506B"
MIST = "#F4F6F9"
ASH = "#5C677D"
GOLD = "#E09F3E"
CYAN = "#0096C7"
CORAL = "#D64933"
EMERALD = "#2A9D8F"
DARK_TEXT = "#111827"


def fig09_energy_evolution_and_fusion_dec():
    """Fig 09: Power Mix Evolution (2029-2045) + Non-Water D-3He Direct Energy Conversion Thermodynamics."""
    ef = M["energy_fusion"]
    tl = ef["power_timeline"]
    phy = ef["d_he3_physics"]

    fig = plt.figure(figsize=(15, 6.8), facecolor="white")
    gs = gridspec.GridSpec(1, 2, width_ratios=[1.15, 1.1], left=0.06, right=0.96, top=0.82, bottom=0.14, wspace=0.28)

    # Panel (a): Power Capacity vs Demand Evolution (Stacked Area/Bars)
    ax1 = fig.add_subplot(gs[0])
    yrs = [str(x["year"]) for x in tl]
    vsat = np.array([x["vsat_solar_mw"] for x in tl])
    fiss = np.array([x["fission_mw"] for x in tl])
    fus = np.array([x["fusion_dec_mw"] for x in tl])
    dem = np.array([x["demand_mw"] for x in tl])
    xp = np.arange(len(yrs))

    ax1.bar(xp, vsat, width=0.58, color=GOLD, label="南极垂直光伏塔阵 VSAT (2.0 MWe)")
    ax1.bar(xp, fiss, bottom=vsat, width=0.58, color=CYAN, label="月表模块化核裂变堆 FSP (2.4 MWe)")
    ax1.bar(xp, fus, bottom=vsat + fiss, width=0.58, color=CORAL, label="D-³He 脉冲FRC直接发电聚变站 (20.0 MWe)")
    ax1.plot(xp, dem, "-o", color=NAVY, lw=2.5, ms=6, label="基地总功率需求曲线 (含ISRU制水/烧结/采矿)")

    for i, (tot, d) in enumerate(zip(vsat + fiss + fus, dem)):
        if tot >= 0.4:
            ax1.text(i, tot + 0.5, f"{tot:.1f}", ha="center", fontsize=8.0, fontweight="bold", color=NAVY)
        else:
            ax1.text(i, tot + 0.4, f"{tot*1000:.0f}kW", ha="center", fontsize=7.5, fontweight="bold", color=NAVY)

    ax1.set_xticks(xp)
    ax1.set_xticklabels([f"{y}\n({x['phase']}期)" for y, x in zip(yrs, tl)], fontsize=8.2, fontweight="bold")
    ax1.set_ylim(0, 27.5)
    ax1.set_ylabel("发电装机容量 / 负荷功率 (MWe)", fontsize=10, fontweight="bold", color=NAVY)
    ax1.set_title("(a) 2029–2045“光伏→裂变→无水聚变”三代能源跃迁路线", fontsize=10.8, fontweight="bold", color=NAVY, pad=8)
    ax1.legend(loc="upper left", fontsize=8.2, framealpha=0.94)
    ax1.grid(axis="y", linestyle="--", alpha=0.38)

    # Panel (b): Non-Water DEC vs He-Xe Brayton vs Steam Rankine (Efficiency + Space Radiator Area!)
    ax2 = fig.add_subplot(gs[1])
    techs = ["传统水蒸汽朗肯循环\n(Steam Rankine)\nT_rad=400K · 需水工质",
             "闭式氦氙布雷顿循环\n(He-Xe Brayton)\nT_rad=520K · 无水涡轮",
             "本项目：脉冲FRC+静电\n直接能量转换 (DEC)\nT_rad=620K · 无水无涡轮"]
    effs = [phy["steam_rankine_eff_pct"], phy["brayton_he_xe_eff_pct"], phy["dec_net_efficiency_pct"]]
    rad_areas = [phy["radiator_area_steam_m2"], phy["radiator_area_brayton_m2"], phy["radiator_area_dec_m2"]]
    xt = np.arange(len(techs))

    b_eff = ax2.bar(xt - 0.18, effs, width=0.35, color=[ASH, CYAN, CORAL], edgecolor=NAVY, lw=0.8, label="净发电转化效率 η (%)")
    ax2.set_ylim(0, 118)
    ax2.set_ylabel("发电转化效率 η (%)", fontsize=10, fontweight="bold", color=NAVY)
    ax2.set_xticks(xt)
    ax2.set_xticklabels(techs, fontsize=8.3, fontweight="bold", color=DARK_TEXT)
    for b, e in zip(b_eff, effs):
        ax2.text(b.get_x() + b.get_width() / 2, e + 2.2, f"{e:.1f}%", ha="center", fontsize=9, fontweight="bold", color=NAVY)

    ax2b = ax2.twinx()
    b_rad = ax2b.bar(xt + 0.18, rad_areas, width=0.35, color="#FDE68A", edgecolor="#B45309", hatch="///", label="20 MWe所需月表真空散热器面积 (m², 对数轴)")
    ax2b.set_yscale("log")
    ax2b.set_ylim(200, 380000)
    ax2b.set_ylabel("真空辐射散热器面积 A_rad (m², 对数轴)", fontsize=9.8, fontweight="bold", color="#B45309")
    for b, a in zip(b_rad, rad_areas):
        ax2b.text(b.get_x() + b.get_width() / 2, a * 1.18, f"{int(a):,} m²", ha="center", fontsize=8.2, fontweight="bold", color="#B45309")

    ax2.annotate(f"摒弃水工质与蒸汽轮机！\nD+³He→⁴He+p 96.5%能量为带电粒子\n电磁感应+静电直接减速发电：\n• 散热器面积较水汽循环骤降 {phy['radiator_reduction_vs_steam_pct']}%\n• 20MWe年耗 ³He 仅 {phy['annual_he3_burn_kg']} kg！",
                 xy=(2 + 0.18, 25), xytext=(0.56, 86),
                 fontsize=8.2, fontweight="bold", color=NAVY,
                 bbox=dict(boxstyle="round,pad=0.38", facecolor="#FFF5F5", edgecolor=CORAL, lw=1.3))

    ax2.set_title("(b) 20 MWe 月表聚变电站“无水直接发电 (DEC)”热力学压倒性优势", fontsize=10.8, fontweight="bold", color=NAVY, pad=8)
    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.8, framealpha=0.94)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)

    fig.suptitle("图 6-1  基地兆瓦级能源演进规划与 D-³He 无水直接能量转换 (DEC) 聚变热力学分析", fontsize=14.2, fontweight="bold", color=NAVY, y=0.955)
    fig.text(0.5, 0.892, "基于 Stefan-Boltzmann 真空辐射散热定律与 Helion FRC 电磁感应/威尼斯百叶静电减速 (DEC) 耦合机理 · 彻底破解月面缺水与散热瓶颈",
             ha="center", fontsize=9.4, color=ASH)

    out = os.path.join(OUT_DIR, "fig09_energy_evolution_and_fusion_dec.png")
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print("Generated:", out)


def fig10_electrochemical_water_isru_flow():
    """Fig 10: 3-Stage Electrochemical & Solar-Thermal Lunar Water & Oxygen ISRU Process Flow Diagram (PFD)."""
    fig, ax = plt.subplots(figsize=(15.5, 7.6), facecolor="white")
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9.2)
    ax.axis("off")

    # Title banner
    ax.text(8.0, 8.85, "图 7-1  “三阶段梯级演进”月面电化学法水资源与氧/金属原位生产站工艺流程图 (PFD)",
            ha="center", va="center", fontsize=14, fontweight="bold", color=NAVY)
    ax.text(8.0, 8.35, "从初期“液氢引子九倍杠杆制水” → 中期“中科院宁波材料所内源氢热还原+熔融月壤电解” → 远期“PSR极地水冰开采+PEM电解燃料港”",
            ha="center", va="center", fontsize=9.6, color=ASH)

    def draw_box(x, y, w, h, fc, ec, title, body, title_col=NAVY, lw=1.8):
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.14", facecolor=fc, edgecolor=ec, lw=lw)
        ax.add_patch(box)
        ax.text(x + w / 2, y + h - 0.30, title, ha="center", va="top", fontsize=9.0, fontweight="bold", color=title_col)
        ax.text(x + w / 2, y + h - 0.68, body, ha="center", va="top", fontsize=7.6, color=DARK_TEXT, linespacing=1.35)

    def arrow(x1, y1, x2, y2, col=NAVY, lbl=""):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=2.0, mutation_scale=14))
        if lbl:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.16, lbl, ha="center", va="bottom",
                    fontsize=7.4, fontweight="bold", color=col,
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.8, alpha=0.88))

    # Stage 1 Row (Top: y=5.7..7.7)
    ax.add_patch(FancyBboxPatch((0.2, 5.55), 15.6, 2.35, boxstyle="round,pad=0.1", facecolor="#FFFBEB", edgecolor=GOLD, lw=1.2, linestyle="--"))
    ax.text(0.45, 7.68, "第一阶段 (2032–2035 · 过渡应急)：地球液氢引子 + 钛铁矿氢还原制水站", fontsize=9.2, fontweight="bold", color="#92400E")
    draw_box(0.45, 5.8, 3.0, 1.55, "white", GOLD, "地球上行液氢引子", "Phase II 携带 12 t 液氢 $\mathrm{LH_2}$\n+ 当地选矿富集钛铁矿\n$\mathrm{FeTiO_3}$ (磁选富集至 18%)")
    draw_box(4.35, 5.8, 3.8, 1.55, "#FEF3C7", CORAL, "流化床氢还原反应器 (900℃)", "$\mathrm{FeTiO_3}$ + $\mathrm{H_2}$ → Fe + $\mathrm{TiO_2}$ + $\mathrm{H_2O}$↑\n1 kg 液氢撬动 9 kg 月球水\n12 t $\mathrm{LH_2}$ → 净产水 108 吨！")
    draw_box(9.05, 5.8, 2.8, 1.55, "#E0F2FE", CYAN, "冷凝提纯与电化学电解", "PEM 质子交换膜电解槽\n2$\mathrm{H_2O}$ → 2$\mathrm{H_2}$↑(回流循环) + $\mathrm{O_2}$↑\n能耗 5.2 kWh/kg $\mathrm{H_2O}$")
    draw_box(12.65, 5.8, 2.9, 1.55, "#DCFCE7", EMERALD, "一期饮水与呼吸氧保障", "• 满足 8 名航天员首年供水\n• $\mathrm{H_2}$ 闭环回收持续产纯氧\n• 副产铁粉用于3D打印")
    arrow(3.55, 6.55, 4.25, 6.55, GOLD, "$\mathrm{H_2}$ + $\mathrm{FeTiO_3}$")
    arrow(8.25, 6.55, 8.95, 6.55, CORAL, "水蒸气")
    arrow(11.95, 6.55, 12.55, 6.55, CYAN, "高纯水/$\mathrm{O_2}$")

    # Stage 2 Row (Middle: y=3.0..5.2)
    ax.add_patch(FancyBboxPatch((0.2, 2.95), 15.6, 2.35, boxstyle="round,pad=0.1", facecolor="#F0F9FF", edgecolor=CYAN, lw=1.2, linestyle="--"))
    ax.text(0.45, 5.08, "第二阶段 (2034–2038 · 零地球氢依赖)：内源氢太阳光热制水 + 熔融月壤直接电解 (MRE)", fontsize=9.2, fontweight="bold", color="#0369A1")
    draw_box(0.45, 3.2, 3.0, 1.55, "white", CYAN, "太阳风注氢月壤原料", "玄犁挖掘表层成熟月壤\n钛铁矿亚纳米晶格通道\n天然捕获亿年太阳风质子 $\mathrm{H^+}$")
    draw_box(4.35, 3.2, 3.8, 1.55, "#E0F2FE", NAVY, "聚光熔融内源反应窑 (>1200 K)", "中科院宁波材料所 (2024) 路线\nFeO/$\mathrm{FeTiO_3}$ + H(内源) → Fe + $\mathrm{H_2O}$\n1 吨月壤实测产水 51–76 kg！")
    draw_box(9.05, 3.2, 2.8, 1.55, "#F1F5F9", CORAL, "熔融月壤电解槽 MRE (1600℃)", "无须任何地球化学试剂！\n硅酸盐熔体阳极直接析 $\mathrm{O_2}$\n能耗 12.5 kWh/kg $\mathrm{O_2}$")
    draw_box(12.65, 3.2, 2.9, 1.55, "#ECFDF5", EMERALD, "氧-水-金属联产枢纽", "• 年产液氧 LOX 85 吨\n• 联产 Fe/Ti/Al/Si 合金 110 吨\n• 彻底摆脱地球液氢依赖")
    arrow(3.55, 3.95, 4.25, 3.95, CYAN, "月壤进料")
    arrow(8.25, 3.95, 8.95, 3.95, NAVY, "熔渣进MRE")
    arrow(11.95, 3.95, 12.55, 3.95, CORAL, "$\mathrm{O_2}$ + 金属")

    # Stage 3 Row (Bottom: y=0.35..2.6)
    ax.add_patch(FancyBboxPatch((0.2, 0.35), 15.6, 2.35, boxstyle="round,pad=0.1", facecolor="#ECFDF5", edgecolor=EMERALD, lw=1.2, linestyle="--"))
    ax.text(0.45, 2.48, "第三阶段 (2037–2045 · 工业级规模化)：南极 PSR 永久阴影区水冰开采 + 推进剂加注港", fontsize=9.2, fontweight="bold", color="#065F46")
    draw_box(0.45, 0.6, 3.0, 1.55, "white", EMERALD, "PSR 极寒区热升华采冰", "沙克尔顿/德格拉什冷阱 (-230℃)\n微波/导热罩原位加热升华\n含冰品位 3.5 wt% · FLOAT 运回")
    draw_box(4.35, 0.6, 3.8, 1.55, "#D1FAE5", EMERALD, "多级低温捕集与催化氧化净化", "冷阱捕集粗冰 → 脱除 $\mathrm{H_2S}$/$\mathrm{NH_3}$/CO\n反渗透+紫外催化氧化+离子交换\n产出航天饮用级水 240 吨/年")
    draw_box(9.05, 0.6, 2.8, 1.55, "#E0F2FE", CYAN, "兆瓦级高压 PEM 电解液化站", "由裂变/D-³He聚变直供直流电\n电解制高纯 $\mathrm{O_2}$/$\mathrm{H_2}$ → 低温制冷液化\n零蒸发 (ZBO) 球罐储存")
    draw_box(12.65, 0.6, 2.9, 1.55, "#1E293B", GOLD, "地月经济推进剂母港", "• 年产 LOX/$\mathrm{LH_2}$ 推进剂 210 吨\n• 为返地飞船与火星任务加注\n• 售价 $450/kg (地球运价 1/8)", title_col=GOLD)
    # Fix text color in dark box
    ax.add_patch(FancyBboxPatch((12.65, 0.6), 2.9, 1.55, boxstyle="round,pad=0.14", facecolor=NAVY, edgecolor=GOLD, lw=2.0))
    ax.text(14.1, 1.85, "地月经济推进剂母港", ha="center", va="top", fontsize=9.0, fontweight="bold", color=GOLD)
    ax.text(14.1, 1.47, "• 年产 LOX/$\mathrm{LH_2}$ 推进剂 210 吨\n• 为返地飞船与深空任务加注\n• 售价 $450/kg (地球运价 1/8)",
            ha="center", va="top", fontsize=7.6, color="white", linespacing=1.35)

    arrow(3.55, 1.35, 4.25, 1.35, EMERALD, "粗冰/含冰土")
    arrow(8.25, 1.35, 8.95, 1.35, EMERALD, "240 t/yr $\mathrm{H_2O}$")
    arrow(11.95, 1.35, 12.55, 1.35, GOLD, "LOX / $\mathrm{LH_2}$")

    out = os.path.join(OUT_DIR, "fig10_electrochemical_water_isru_flow.png")
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Generated:", out)


def fig11_celss_closed_loop_sankey():
    """Fig 11: CELSS Bioregenerative Life Support 24-Crew Closed-Loop Diagram & Closure Rate Chart."""
    wc = M["water_celss"]["celss"]

    fig = plt.figure(figsize=(15, 6.8), facecolor="white")
    gs = gridspec.GridSpec(1, 2, width_ratios=[1.35, 1.0], left=0.04, right=0.96, top=0.82, bottom=0.17, wspace=0.22)

    # Left: Closed-Loop Ecosystem Material Cycle Diagram (4 Nodes: Crew, Plant/Algae, Insect/Microbe, Phys-Chem ECLSS)
    ax1 = fig.add_subplot(gs[0])
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 8.5)
    ax1.axis("off")
    ax1.set_title("(a) “人—植物—微藻/昆虫—微生物”四元生物再生循环 (24人基地日通量)", fontsize=10.8, fontweight="bold", color=NAVY)

    nodes = [
        (0.5, 5.4, 3.6, 2.3, "#FFF7ED", CORAL, "航天员乘组 (24人常驻)",
         "日耗：$\mathrm{O_2}$ 20.2 kg | 饮食用水 84 kg\n洗浴水 288 kg | 干粮 15.6 kg\n日排：$\mathrm{CO_2}$ 24.0 kg | 尿液 36 kg\n粪便 3.6 kg | 汗液呼吸水汽 52 kg"),
        (5.9, 5.4, 3.6, 2.3, "#ECFDF5", EMERALD, "立体农业舱 (444 m² 气雾培)",
         "小麦/大豆/马铃薯/生菜/草莓\n+ 螺旋藻光生物反应器\n全光谱LED调光 · 改良月壤试验田\n光合日产：$\mathrm{O_2}$ 21.5 kg | 鲜食 38 kg"),
        (5.9, 0.8, 3.6, 2.3, "#FEF3C7", GOLD, "昆虫蛋白与微生物矿化单元",
         "黄粉虫 (Tenebrio molitor) 消化\n不可食植物秸秆 → 优质动物蛋白\n超临界湿式氧化 + 好氧菌床\n粪便与残渣矿化为植物营养液"),
        (0.5, 0.8, 3.6, 2.3, "#E0F2FE", CYAN, "物化生保协同枢纽 (ECLSS)",
         "冷凝水+灰水反渗透膜过滤 (WPA)\n尿液真空蒸馏+卤水回收 (UPA/BPA)\n$\mathrm{CO_2}$分子筛缓冲 + Sabatier 稳压\n缺口由 ISRU 制水站日补 5.2 kg"),
    ]
    for x, y, w, h, fc, ec, title, txt in nodes:
        ax1.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15", facecolor=fc, edgecolor=ec, lw=2.0))
        ax1.text(x + w / 2, y + h - 0.25, title, ha="center", va="top", fontsize=9.0, fontweight="bold", color=NAVY)
        ax1.text(x + w / 2, y + h - 0.65, txt, ha="center", va="top", fontsize=7.6, color=DARK_TEXT, linespacing=1.35)

    # Arrows connecting the 4 nodes
    def arw(p1, p2, col, txt, rad=0.0):
        ax1.annotate("", xy=p2, xytext=p1,
                     arrowprops=dict(arrowstyle="-|>", color=col, lw=2.2, connectionstyle=f"arc3,rad={rad}", mutation_scale=15))
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        if rad > 0:
            my -= 0.32
        elif rad < 0:
            my += 0.32
        ax1.text(mx, my, txt, ha="center", va="center", fontsize=7.6, fontweight="bold", color=col,
                 bbox=dict(facecolor="white", edgecolor=col, boxstyle="round,pad=0.2", lw=0.8))

    arw((4.25, 6.9), (5.75, 6.9), CORAL, "$\mathrm{CO_2}$ 24 kg/d", rad=-0.12)
    arw((5.75, 6.1), (4.25, 6.1), EMERALD, "$\mathrm{O_2}$ + 鲜食 88%", rad=-0.12)
    arw((7.7, 5.25), (7.7, 3.25), GOLD, "秸秆/废叶", rad=0.0)
    arw((5.75, 1.95), (4.25, 1.95), STEEL, "矿化滤液", rad=0.0)
    arw((2.75, 5.25), (2.75, 3.25), STEEL, "灰水/尿液", rad=0.0)
    arw((3.9, 3.25), (6.1, 5.25), EMERALD, "净化营养水", rad=0.0)
    arw((1.10, 3.25), (1.10, 5.25), CYAN, "98.6% 净水", rad=0.0)

    # Right: Closure Rate Benchmark Comparison (ISS vs Lunar Palace 365 vs WANGSHU-ARC Phase IV)
    ax2 = fig.add_subplot(gs[1])
    metrics = ["氧气闭环\n再生率", "水资源闭环\n回收率", "食物热量\n自给率", "固体废物\n资源化率"]
    iss_vals = [85.0, 98.0, 2.0, 5.0]
    lp365_vals = [100.0, 99.7, 83.0, 72.0]
    ws_vals = [wc["o2_closure_pct"], wc["water_closure_pct"], wc["food_closure_pct"], 86.0]

    x = np.arange(len(metrics))
    w = 0.25
    ax2.bar(x - w, iss_vals, width=w, color="#94A3B8", label="国际空间站 ISS (纯物化ECLSS)")
    ax2.bar(x, lp365_vals, width=w, color=CYAN, label="北航“月宫365”实测 (370天)")
    b3 = ax2.bar(x + w, ws_vals, width=w, color=EMERALD, edgecolor=NAVY, lw=0.9, label="望舒·玄穹 (24人长期设计值)")

    for b, v in zip(b3, ws_vals):
        ax2.text(b.get_x() + b.get_width() / 2, v + 2.0, f"{v:.1f}%", ha="center", fontsize=8.5, fontweight="bold", color=NAVY)

    ax2.set_ylim(0, 118)
    ax2.set_xticks(x)
    ax2.set_xticklabels(metrics, fontsize=8.8, fontweight="bold")
    ax2.set_ylabel("系统物质闭环再生率 (%)", fontsize=10, fontweight="bold", color=NAVY)
    ax2.set_title("(b) 生命保障闭环再生率对标分析", fontsize=10.8, fontweight="bold", color=NAVY)
    ax2.legend(loc="upper right", fontsize=8.0, framealpha=0.92)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.text(0.5, -0.13, f"24人常驻基地年水净补给仅 {wc['annual_water_makeup_t']} t（由ISRU本地全覆盖），地球干粮补给压降至 {wc['annual_food_resupply_t']} t/年",
             transform=ax2.transAxes, ha="center", fontsize=8.2, fontweight="bold", color="#065F46",
             bbox=dict(facecolor="#ECFDF5", edgecolor=EMERALD, boxstyle="round,pad=0.3"))

    fig.suptitle("图 7-2  “月宫-望舒”受控生态生保系统 (CELSS) 物质循环与自给率定量设计", fontsize=14.2, fontweight="bold", color=NAVY, y=0.955)
    fig.text(0.5, 0.892, "基于北航“月宫一号”370天高闭合实验数据与 NASA BVAD 乘员代谢基准，实现氧气 100%、水 98.6%、食物 88% 高度自力更生",
             ha="center", fontsize=9.4, color=ASH)

    out = os.path.join(OUT_DIR, "fig11_celss_closed_loop_sankey.png")
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print("Generated:", out)


def fig12_construction_tech_workflow():
    """Fig 12: End-to-End Automated Lunar Construction Technical Workflow (Stages 0 to 6)."""
    fig, ax = plt.subplots(figsize=(15.5, 6.6), facecolor="white")
    ax.set_xlim(0, 15.5)
    ax.set_ylim(0, 7.6)
    ax.axis("off")

    ax.text(7.75, 7.22, "图 8-1  “望舒·玄穹”月面无人自主建造端到端施工技术工艺全流程",
            ha="center", va="center", fontsize=14.2, fontweight="bold", color=NAVY)
    ax.text(7.75, 6.72, "全链路实现“先锚点、后基建、再栖息、终闭环”的无人化施工节拍，以数字孪生闭环质检确保零返工",
            ha="center", va="center", fontsize=9.6, color=ASH)

    steps = [
        ("STAGE 0", "轨道精测与着陆标定", "2028–2029", CYAN,
         "• 嫦娥七/八号及LOLA 5m DEM\n• 投放激光信标与玄瞳巡检蛛\n• 生成 5 cm 三维地质语义图"),
        ("STAGE 1", "场地整平与抗羽流烧结坪", "2029–2031", GOLD,
         "• 玄犁双滚筒平整 Ø80m 坪面\n• 玄熔微波/聚光烧结六边形坪\n• 3D打印 8m 抛物面防爆护堤"),
        ("STAGE 2", "能源通信锚点与磁浮铺轨", "2031–2033", STEEL,
         "• 竖立 15m VSAT 垂直光伏塔\n• 部署马拉珀特激光中继站\n• 铺设 1.5km FLOAT 柔性月轨"),
        ("STAGE 3", "原位制砖与穹顶基座浇筑", "2032–2034", CORAL,
         "• 烧结窑日产 180 块榫卯月壤砖\n• 激光雷达与超声无损强度筛选\n• 打印环形抗月震基础承台"),
        ("STAGE 4", "充气内胆展放与六足砌穹", "2033–2035", NAVY,
         "• 展开 Kevlar 充气舱与气凝胶层\n• 6台玄蛛六足机器协同干砌2.8m\n• 顶部合龙并覆土压实防辐射"),
        ("STAGE 5", "管网接驳与制水生保联调", "2034–2036", EMERALD,
         "• 自动插接水电气热五大管线\n• 启动液氢还原/MRE电化学制水\n• 充压检漏与CELSS生态预培养"),
        ("STAGE 6", "载人进驻与聚变双核运维", "2036–2045", "#B45309",
         "• 航天员进驻与人机协同扩建\n• 投运静海 ³He 矿区与20MW聚变\n• AI数字孪生预测性自主运维"),
    ]

    # Arrange in 2 clean snake rows: top row 4 cards (0..3), bottom row 3 cards (4..6)
    positions = [
        (0.35, 3.65, 3.35, 2.55),
        (4.15, 3.65, 3.35, 2.55),
        (7.95, 3.65, 3.35, 2.55),
        (11.75, 3.65, 3.35, 2.55),
        (1.65, 0.50, 3.75, 2.55),
        (5.85, 0.50, 3.75, 2.55),
        (10.05, 0.50, 3.75, 2.55),
    ]

    for (stg, title, yr, col, body), (x, y, w, h) in zip(steps, positions):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.12", facecolor="#F8FAFC", edgecolor=col, lw=2.0))
        ax.add_patch(FancyBboxPatch((x, y + h - 0.62), w, 0.62, boxstyle="round,pad=0.06", facecolor=col, edgecolor="none"))
        ax.text(x + 0.16, y + h - 0.31, f"{stg}  ({yr})", ha="left", va="center", fontsize=8.4, fontweight="bold", color="white")
        ax.text(x + w / 2, y + h - 0.90, title, ha="center", va="center", fontsize=9.3, fontweight="bold", color=NAVY)
        ax.text(x + 0.18, y + h - 1.25, body, ha="left", va="top", fontsize=7.9, color=DARK_TEXT, linespacing=1.45)

    # Arrows top row left->right
    for i in range(3):
        x1 = positions[i][0] + positions[i][2] + 0.08
        x2 = positions[i + 1][0] - 0.08
        yc = positions[i][1] + positions[i][3] / 2
        ax.annotate("", xy=(x2, yc), xytext=(x1, yc), arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=2.2, mutation_scale=15))

    # Connector from Stage 3 down to Stage 4 cleanly through the y=3.35 corridor (never crosses Stage 6!)
    sx3 = positions[3][0] + positions[3][2] / 2
    sy3 = positions[3][1] - 0.10
    sx4 = positions[4][0] + positions[4][2] / 2
    sy4 = positions[4][1] + positions[4][3] + 0.10
    ymid = 3.35
    ax.plot([sx3, sx3, sx4], [sy3, ymid, ymid], color=CORAL, lw=2.2, solid_capstyle="round")
    ax.annotate("", xy=(sx4, sy4), xytext=(sx4, ymid),
                arrowprops=dict(arrowstyle="-|>", color=CORAL, lw=2.2, mutation_scale=15))

    # Arrows bottom row left->right
    for i in [4, 5]:
        x1 = positions[i][0] + positions[i][2] + 0.08
        x2 = positions[i + 1][0] - 0.08
        yc = positions[i][1] + positions[i][3] / 2
        ax.annotate("", xy=(x2, yc), xytext=(x1, yc), arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=2.2, mutation_scale=15))

    out = os.path.join(OUT_DIR, "fig12_construction_tech_workflow.png")
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Generated:", out)


def fig13_master_gantt_roadmap():
    """Fig 13: 2028-2045 Full-Lifecycle Phased Master Schedule (Gantt Chart + Critical Path)."""
    tasks = [
        ("P1-1 嫦娥七/八号南极详勘与连接脊精测", 2028.0, 2.0, CYAN, True),
        ("P1-2 玄瞳巡检群着陆与烧结着陆坪 LP-1 建成", 2029.5, 2.2, CYAN, True),
        ("P1-3 首座 15m VSAT 光伏塔与马拉珀特中继建站", 2030.2, 1.8, CYAN, False),
        ("P2-1 长征九号可复用首飞与重型机器人集群投送", 2032.0, 1.8, NAVY, True),
        ("P2-2 FLOAT 1.5km 磁浮轨与月壤烧结砖窑投产", 2032.5, 2.0, NAVY, False),
        ("P2-3 H1/H2 双壳栖息穹顶无人砌筑与管网联调", 2033.2, 2.3, CORAL, True),
        ("P2-4 一期液氢还原制水站与 400kW 核裂变投运", 2033.8, 1.8, NAVY, False),
        ("P2-5 首批 8 名驻站航天员进驻 (Phase II 验收)", 2035.2, 0.8, CORAL, True),
        ("P3-1 6.8km FLOAT 轨直通 PSR 与水冰采矿站投产", 2036.0, 2.8, EMERALD, True),
        ("P3-2 CELSS 生态农业舱满载与 MRE 金属冶炼厂", 2036.5, 2.5, EMERALD, False),
        ("P3-3 地月轨道推进剂加注港与商业科研舱对外租赁", 2037.8, 2.8, EMERALD, True),
        ("P4-1 静海熔岩管副核建站与 3 台 ³He 采掘车投产", 2040.5, 2.8, GOLD, True),
        ("P4-2 5 MWe → 20 MWe D-³He 无水 DEC 聚变站并网", 2041.2, 3.5, CORAL, True),
        ("P4-3 32 人常驻双核基地稳定商业盈利与外销 ³He", 2043.5, 2.0, GOLD, False),
    ]

    fig, ax = plt.subplots(figsize=(15, 7.6), facecolor="white")
    y_pos = np.arange(len(tasks))[::-1]

    # Phase vertical background bands
    phase_bands = [
        (2028, 2032, "#EFF6FF", "第一阶段：先驱勘测与锚点基建\n(投资 $2.4B · 0人无人)"),
        (2032, 2036, "#FFF7ED", "第二阶段：核心站区自主建造\n(投资 $6.8B · 驻留8人)"),
        (2036, 2041, "#ECFDF5", "第三阶段：生态扩展与商业运营\n(投资 $7.6B · 驻留20人)"),
        (2041, 2046, "#FEFCE8", "第四阶段：双核工业与聚变跨越\n(投资 $8.0B · 驻留32人)"),
    ]
    for s, e, col, lbl in phase_bands:
        ax.axvspan(s, e, color=col, alpha=0.65, zorder=0)
        ax.axvline(s, color="#CBD5E1", linestyle="--", lw=1.0, zorder=1)
        ax.text((s + e) / 2, len(tasks) + 0.15, lbl, ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=NAVY)

    for idx, (name, start, dur, col, is_cp) in enumerate(tasks):
        y = y_pos[idx]
        edge = CORAL if is_cp else NAVY
        lw = 2.0 if is_cp else 0.9
        ax.barh(y, dur, left=start, height=0.58, color=col, edgecolor=edge, linewidth=lw, alpha=0.92, zorder=3)
        end_yr = start + dur
        cp_tag = " ★关键路径" if is_cp else ""
        ax.text(end_yr + 0.12, y, f"{start:.0f}–{end_yr:.0f}{cp_tag}", va="center", fontsize=7.8,
                fontweight="bold" if is_cp else "normal", color=CORAL if is_cp else DARK_TEXT, zorder=4)

    # Milestone diamonds
    milestones = [
        (2031.7, 12, "M1 着陆坪就绪"),
        (2035.8, 6, "M2 首批载人进驻"),
        (2038.8, 3, "M3 运营现金流转正"),
        (2044.7, 1, "M4 20MW聚变并网"),
    ]
    for mx, my, mlbl in milestones:
        ax.scatter(mx, my, s=95, marker="D", color=GOLD, edgecolor=NAVY, lw=1.3, zorder=6)

    ax.set_yticks(y_pos)
    ax.set_yticklabels([t[0] for t in tasks], fontsize=8.8, fontweight="bold", color=NAVY)
    ax.set_xlim(2027.8, 2047.5)
    ax.set_ylim(-0.8, len(tasks) + 1.3)
    ax.set_xticks(range(2028, 2047, 1))
    ax.set_xlabel("实施年份 (Stage-Gate 阶段门控里程碑体系)", fontsize=10, fontweight="bold", color=NAVY)
    ax.grid(axis="x", linestyle=":", alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.suptitle("图 8-2  “望舒·玄穹”国际月球科研站 2028–2045 全生命周期实施计划甘特图与关键路径 (CPM)",
                 fontsize=14, fontweight="bold", color=NAVY, y=0.965)

    out = os.path.join(OUT_DIR, "fig13_master_gantt_roadmap.png")
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Generated:", out)


def fig14_financial_capex_revenue_npv():
    """Fig 14: 4-Panel Investor Financial Model (Financing Mix, Revenue Streams, Cash Flow & Payback, Sensitivity Tornado)."""
    fin = M["financials"]
    yrs = np.array(fin["years"])

    fig = plt.figure(figsize=(15.5, 9.2), facecolor="white")
    gs = gridspec.GridSpec(2, 2, left=0.06, right=0.97, top=0.87, bottom=0.08, wspace=0.45, hspace=0.38)

    # Panel (a): Diversified Financing Mix Donut
    ax1 = fig.add_subplot(gs[0, 0])
    fmix = fin["financing_mix"]
    labels = [f"{x['source']}\n${x['amount_b_usd']:.2f}B ({x['share_pct']}%)" for x in fmix]
    sizes = [x["share_pct"] for x in fmix]
    cols = [NAVY, CYAN, GOLD, EMERALD]
    wedges, texts = ax1.pie(sizes, labels=labels, colors=cols, startangle=140,
                            wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2),
                            textprops=dict(fontsize=8.2, fontweight="bold", color=NAVY))
    ax1.text(0, 0.08, "18年总CAPEX", ha="center", va="center", fontsize=9, color=ASH, fontweight="bold")
    ax1.text(0, -0.14, f"${fin['capex_18yr_b_usd']:.1f}B\n(¥{fin['capex_18yr_b_cny']*10:,.0f}亿)", ha="center", va="center", fontsize=11, color=CORAL, fontweight="bold")
    ax1.set_title("(a) 多元混合融资结构策划 (政府+PPP+绿债/预售+基金)", fontsize=10.8, fontweight="bold", color=NAVY, pad=6)

    # Panel (b): 5 Commercial Revenue Streams Stacked Area (2028-2050)
    ax2 = fig.add_subplot(gs[0, 1])
    rkeys = list(fin["revenue_streams_b_usd"].keys())
    rvals = [fin["revenue_streams_b_usd"][k] for k in rkeys]
    rcols = [CORAL, CYAN, NAVY, EMERALD, GOLD]
    ax2.stackplot(yrs, rvals, labels=rkeys, colors=rcols, alpha=0.88, edgecolor="white", linewidth=0.5)
    ax2.set_xlim(2028, 2050)
    ax2.set_ylabel("年商业营收 ($B USD)", fontsize=9.8, fontweight="bold", color=NAVY)
    ax2.set_xlabel("年份", fontsize=9.2, fontweight="bold", color=NAVY)
    ax2.set_title("(b) 五大高价值商业变现引擎营收增长曲线 (2045达 $7.2B/年)", fontsize=10.8, fontweight="bold", color=NAVY, pad=6)
    ax2.legend(loc="upper left", fontsize=7.6, framealpha=0.94)
    ax2.grid(True, linestyle="--", alpha=0.35)

    # Panel (c): Annual Cash Flow & Cumulative Payback Curve
    ax3 = fig.add_subplot(gs[1, 0])
    net_cf = np.array(fin["net_cf_b_usd"])
    cum_cf = np.array(fin["cumulative_cf_b_usd"])
    bar_cols = [EMERALD if v >= 0 else CORAL for v in net_cf]
    ax3.bar(yrs, net_cf, color=bar_cols, alpha=0.82, width=0.68, label="年度净现金流 (Rev - CAPEX - OPEX)")
    ax3.axhline(0, color=NAVY, lw=1.1)
    ax3.set_ylabel("年度净现金流 ($B USD)", fontsize=9.8, fontweight="bold", color=NAVY)
    ax3.set_xlabel("年份 (2028–2050 测算期)", fontsize=9.2, fontweight="bold", color=NAVY)

    ax3b = ax3.twinx()
    ax3b.plot(yrs, cum_cf, "-o", color=NAVY, lw=2.4, ms=4, label="累计净现金流 ($B USD)")
    ax3b.axhline(0, color=GOLD, linestyle="--", lw=1.2)
    ax3b.set_ylabel("累计净现金流 ($B USD)", fontsize=9.8, fontweight="bold", color=NAVY)

    pb_yr = fin["cumulative_payback_year"]
    ax3b.annotate(f"投资回收期：{pb_yr}年\n运营CF转正：{fin['operating_cf_positive_year']}年\nNPV(6.5%) = +${fin['npv_b_usd']:.2f}B\nIRR = {fin['irr_pct']:.1f}% | BCR = {fin['bcr']:.2f}",
                  xy=(pb_yr, 0), xytext=(2030.5, max(cum_cf) * 0.45),
                  fontsize=8.3, fontweight="bold", color=NAVY,
                  bbox=dict(boxstyle="round,pad=0.38", facecolor="#FFFBEB", edgecolor=GOLD, lw=1.3),
                  arrowprops=dict(arrowstyle="->", color=GOLD, lw=1.6))

    ax3.set_title("(c) 项目全周期现金流、静态回收期与核心财务指标", fontsize=10.8, fontweight="bold", color=NAVY, pad=6)
    h1, l1 = ax3.get_legend_handles_labels()
    h2, l2 = ax3b.get_legend_handles_labels()
    ax3.legend(h1 + h2, l1 + l2, loc="lower left", fontsize=7.8, framealpha=0.92)
    ax3.grid(axis="y", linestyle="--", alpha=0.35)

    # Panel (d): Tornado Sensitivity Analysis on NPV ($B)
    ax4 = fig.add_subplot(gs[1, 1])
    sens = fin["sensitivity"]
    base_npv = fin["npv_b_usd"]
    y_s = np.arange(len(sens))[::-1]
    for idx, item in enumerate(sens):
        y = y_s[idx]
        lo = item["low_npv"]
        hi = item["high_npv"]
        ax4.barh(y, lo - base_npv, left=base_npv, height=0.55, color=CORAL, alpha=0.88, label="不利情景" if idx == 0 else "")
        ax4.barh(y, hi - base_npv, left=base_npv, height=0.55, color=EMERALD, alpha=0.88, label="乐观情景" if idx == 0 else "")
        ax4.text(lo - 0.25, y, f"${lo:.1f}B", ha="right", va="center", fontsize=8.0, fontweight="bold", color=CORAL)
        ax4.text(hi + 0.25, y, f"${hi:.1f}B", ha="left", va="center", fontsize=8.0, fontweight="bold", color=EMERALD)

    ax4.axvline(base_npv, color=NAVY, lw=1.8, linestyle="-")
    ax4.axvline(0, color=GOLD, lw=1.4, linestyle="--", label="盈亏平衡线 (NPV = 0)")
    ax4.set_yticks(y_s)
    ax4.set_yticklabels([s["factor"] for s in sens], fontsize=8.5, fontweight="bold", color=NAVY)
    ax4.set_xlim(-2.5, max(s["high_npv"] for s in sens) + 3.2)
    ax4.set_xlabel("项目净现值 NPV @ 6.5% WACC ($B USD)", fontsize=9.8, fontweight="bold", color=NAVY)
    ax4.set_title("(d) 单因素敏感性龙卷风分析 (全场景抗风险能力校核)", fontsize=10.8, fontweight="bold", color=NAVY, pad=6)
    ax4.legend(loc="lower right", fontsize=8.0, framealpha=0.92)
    ax4.grid(axis="x", linestyle="--", alpha=0.35)

    fig.suptitle("图 9-1  “望舒·玄穹”项目投资规模、多元融资策划、商业盈利模型与财务敏感性分析",
                 fontsize=14.5, fontweight="bold", color=NAVY, y=0.96)
    fig.text(0.5, 0.915, f"以“近期推进剂加注+中期量子级³He+远期聚变能源”构筑商业护城河 · 23年周期 IRR={fin['irr_pct']}%、NPV=+${fin['npv_b_usd']}B，具备显著投资吸引力",
             ha="center", fontsize=9.6, color=ASH)

    out = os.path.join(OUT_DIR, "fig14_financial_capex_revenue_npv.png")
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print("Generated:", out)


def fig15_risk_fmea_matrix():
    """Fig 15: 5x5 Extreme Lunar Risk FMEA Matrix + Mitigation Coverage."""
    fig, ax = plt.subplots(figsize=(13.5, 7.2), facecolor="white")

    # Background 5x5 risk severity color grid
    grid_colors = [
        ["#DCFCE7", "#DCFCE7", "#FEF9C3", "#FEF9C3", "#FED7AA"],
        ["#DCFCE7", "#FEF9C3", "#FEF9C3", "#FED7AA", "#FECACA"],
        ["#FEF9C3", "#FEF9C3", "#FED7AA", "#FECACA", "#FECACA"],
        ["#FEF9C3", "#FED7AA", "#FECACA", "#FCA5A5", "#FCA5A5"],
        ["#FED7AA", "#FECACA", "#FCA5A5", "#F87171", "#EF4444"],
    ]
    for r in range(5):
        for c in range(5):
            ax.add_patch(plt.Rectangle((c + 0.5, r + 0.5), 1, 1, facecolor=grid_colors[r][c], edgecolor="white", lw=2.0))

    # Plot 12 key engineering risks (Pre-mitigation hollow -> Post-mitigation filled arrow!)
    risks = [
        ("R1 月尘静电黏附磨蚀", 4.6, 3.8, 2.0, 1.8, "EDS主动静电除尘+FLOAT无轮磁浮+后入式气闸"),
        ("R2 强太阳质子辐射事件(SPE)", 3.2, 4.7, 1.8, 1.5, "2.8m榫卯月壤壳(SPE衰减至0.17mSv)+太阳预警"),
        ("R3 极寒月夜/PSR冷阱失温", 4.1, 4.2, 1.6, 1.9, "93.8%永昼VSAT+核裂变底荷+120mm真空气凝胶"),
        ("R4 着陆发动机羽流高速溅射", 3.6, 4.3, 1.4, 2.2, "1.5km安全隔离+微波烧结坪+8m抛物面护堤"),
        ("R5 微陨石超高速撞击失压", 2.3, 4.8, 1.3, 2.6, "2.8m烧结砖壳+自愈弹性内衬+分区气密隔断门"),
        ("R6 无人机器人集群通信中断", 3.4, 3.3, 1.5, 1.4, "鹊桥+马拉珀特双链+L3去中心化本地Mesh自治"),
        ("R7 重型火箭发射延期/超支", 3.8, 3.6, 2.5, 2.3, "CZ-9R/Starship/BlueMoon多箭冗余+Stage-Gate拨款"),
        ("R8 CELSS生物生态失衡污染", 2.7, 3.9, 1.5, 2.0, "多舱物理隔离+物化ECLSS双备份+微生物在线监测"),
        ("R9 D-³He聚变堆研发进度滞后", 3.5, 3.2, 2.3, 1.7, "三期2.4MW核裂变兜底，聚变属增量跨越非生存依赖"),
    ]

    for idx, (lbl, px, py, mx, my, mit) in enumerate(risks):
        ax.scatter(px, py, s=80, facecolor="white", edgecolor=CORAL, lw=1.8, zorder=5)
        ax.scatter(mx, my, s=110, facecolor=NAVY, edgecolor="white", lw=1.4, zorder=7)
        ax.annotate("", xy=(mx, my), xytext=(px, py),
                    arrowprops=dict(arrowstyle="-|>", color=STEEL, lw=1.3, linestyle="--", alpha=0.8), zorder=6)
        ax.text(px + 0.08, py + 0.09, lbl[:2], fontsize=8.0, fontweight="bold", color=CORAL, zorder=8)
        ax.text(mx - 0.14, my - 0.14, f"{lbl[:2]}'", fontsize=8.0, fontweight="bold", color=NAVY, zorder=8)

    ax.set_xlim(0.5, 5.5)
    ax.set_ylim(0.5, 5.5)
    ax.set_xticks([1, 2, 3, 4, 5])
    ax.set_xticklabels(["1 极低 (<1%)", "2 较低 (1-5%)", "3 中等 (5-20%)", "4 较高 (20-50%)", "5 极高 (>50%)"], fontsize=9.2, fontweight="bold")
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(["1 轻微影响", "2 局部降级", "3 任务延期", "4 重大损失", "5 灾难性失压/伤亡"], fontsize=9.2, fontweight="bold")
    ax.set_xlabel("发生概率等级 (Probability)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax.set_ylabel("后果严重度等级 (Severity)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax.set_title("图 10-1  极端月面建造与运维 FMEA 风险迁移矩阵 (○ 缓解前 → ● 工程缓解后)", fontsize=13.5, fontweight="bold", color=NAVY, pad=14)

    # Right side legend table
    legend_text = "\n".join([f"• {r[0]}：{r[5]}" for r in risks])
    fig.text(0.50, -0.02, "核心工程缓解措施对照表：\n" + legend_text,
             ha="center", va="top", fontsize=8.3, color=DARK_TEXT, linespacing=1.45,
             bbox=dict(boxstyle="round,pad=0.55", facecolor="#F8FAFC", edgecolor=NAVY, lw=1.2))

    out = os.path.join(OUT_DIR, "fig15_risk_fmea_matrix.png")
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Generated:", out)


if __name__ == "__main__":
    fig09_energy_evolution_and_fusion_dec()
    fig10_electrochemical_water_isru_flow()
    fig11_celss_closed_loop_sankey()
    fig12_construction_tech_workflow()
    fig13_master_gantt_roadmap()
    fig14_financial_capex_revenue_npv()
    fig15_risk_fmea_matrix()
    print("PART 2 CHARTS (09-15) COMPLETED!")
