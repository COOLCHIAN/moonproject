#!/usr/bin/env python3
"""
Polish & regenerate all charts that had minor glyph/spacing items in visual QC:
  - Replace all Unicode subscripts (₂, ₃, ⁺) with crisp Matplotlib mathtext ($\mathrm{H_2O}$ etc.)
  - Fix fig02 annotation box position, fig03 margins/wspace, fig05 box widths, fig07 wedge font size,
    fig08 y-axis ceiling (140,000), fig09 annotation box, fig11 arrow label offset, fig14 wspace.
"""
import os
import re

BASE = "/home/antigravity/COOLCHIAN/moonproject/scripts"

def sub_chem(txt):
    # Replace unicode subscripts/superscripts with Matplotlib mathtext (safe inside normal strings)
    repls = [
        ("FeTiO₃", r"$\mathrm{FeTiO_3}$"),
        ("TiO₂", r"$\mathrm{TiO_2}$"),
        ("H₂O", r"$\mathrm{H_2O}$"),
        ("CO₂", r"$\mathrm{CO_2}$"),
        ("H₂S", r"$\mathrm{H_2S}$"),
        ("NH₃", r"$\mathrm{NH_3}$"),
        ("LH₂", r"$\mathrm{LH_2}$"),
        ("H₂", r"$\mathrm{H_2}$"),
        ("O₂", r"$\mathrm{O_2}$"),
        ("N₂", r"$\mathrm{N_2}$"),
        ("H⁺", r"$\mathrm{H^+}$"),
    ]
    for a, b in repls:
        txt = txt.replace(a, b)
    return txt

# --- Patch Part 1 ---
p1 = os.path.join(BASE, "01_generate_charts_part1.py")
with open(p1, "r", encoding="utf-8") as f:
    s1 = f.read()

s1 = sub_chem(s1)

# Fix fig02 panel (b) label & panel (c) annotation collision with legend
s1 = s1.replace(
    'ax_prof.text(4.5, -2.55, "德格拉什\\n微型冷阱"',
    'ax_prof.text(4.5, -0.45, "德格拉什\\n微型冷阱"'
)
s1 = s1.replace(
    'xy=(15, 93.8), xytext=(17.2, 80.5),',
    'xy=(15, 93.8), xytext=(1.2, 91.2),'
)

# Fix fig03 left margin, top margin, wspace, and short labels
s1 = s1.replace(
    'gs = gridspec.GridSpec(1, 3, width_ratios=[1.0, 1.25, 1.05], left=0.06, right=0.97, top=0.82, bottom=0.14, wspace=0.30)',
    'gs = gridspec.GridSpec(1, 3, width_ratios=[0.95, 1.25, 1.05], left=0.14, right=0.97, top=0.77, bottom=0.15, wspace=0.40)'
)
s1 = s1.replace(
    'ax2.set_title("(b) 代表性候选场址七维性能雷达对比", fontsize=10.5, fontweight="bold", color=NAVY, pad=18)',
    'ax2.set_title("(b) 代表性候选场址七维性能雷达对比", fontsize=10.2, fontweight="bold", color=NAVY, pad=14)'
)

# Fix fig05 master plan box widths & LP-1 label position so zero text overflows boxes
s1 = s1.replace(
    'ax.text(px, py - 145, lbl, ha="center", fontsize=8.0, fontweight="bold", color=NAVY,',
    'ax.text(px, py + 135 if idx == 0 else py - 148, lbl, ha="center", fontsize=7.8, fontweight="bold", color=NAVY,'
)
s1 = s1.replace(
    'isru_box = FancyBboxPatch((320, -270), 260, 165, boxstyle="round,pad=12", facecolor="#ECFEFF", edgecolor=CYAN, lw=2.2, zorder=8)\n    ax.add_patch(isru_box)\n    ax.text(450, -188, "ISRU 原位智造与电化学制水中心\\n• 钛铁矿还原 + 熔融月壤电解 (MRE)\\n• 榫卯月壤砖太阳能/微波烧结窑\\n• 年产水 240t / 液氧液氢推进剂 210t",\n            ha="center", va="center", fontsize=8.0, fontweight="bold", color="#0E7490", zorder=9)',
    'isru_box = FancyBboxPatch((275, -340), 470, 215, boxstyle="round,pad=12", facecolor="#ECFEFF", edgecolor=CYAN, lw=2.2, zorder=8)\n    ax.add_patch(isru_box)\n    ax.text(510, -232, "ISRU 原位智造与电化学制水中心\\n• 钛铁矿还原 + 熔融月壤电解 (MRE)\\n• 榫卯月壤砖太阳能/微波烧结窑\\n• 年产水 240t / 推进剂 210t",\n            ha="center", va="center", fontsize=7.6, fontweight="bold", color="#0E7490", zorder=9)'
)
s1 = s1.replace(
    'fus_box = FancyBboxPatch((820, 500), 320, 195, boxstyle="round,pad=12", facecolor="#1E293B", edgecolor=GOLD, lw=2.2, zorder=8)\n    ax.add_patch(fus_box)\n    ax.text(980, 598, "核能源与无水直接发电聚变站\\n• 二/三期：2.4 MWe 核裂变电源阵\\n• 四期：20 MWe D-³He 脉冲 FRC\\n  电磁/静电直接发电 (DEC 76.5%)\\n• 零水工质 · 辐射散热翼阵",\n            ha="center", va="center", fontsize=7.8, fontweight="bold", color="white", zorder=9)',
    'fus_box = FancyBboxPatch((720, 465), 520, 255, boxstyle="round,pad=12", facecolor="#1E293B", edgecolor=GOLD, lw=2.2, zorder=8)\n    ax.add_patch(fus_box)\n    ax.text(980, 592, "核能源与无水直接发电聚变站\\n• 二/三期：2.4 MWe 核裂变电源阵\\n• 四期：20 MWe D-³He 脉冲 FRC\\n• 电磁/静电直接发电 (DEC 76.5%)\\n• 零水工质 · 辐射散热翼阵",\n            ha="center", va="center", fontsize=7.5, fontweight="bold", color="white", zorder=9)'
)
s1 = s1.replace(
    'com_box = FancyBboxPatch((260, 520), 220, 110, boxstyle="round,pad=10", facecolor="#F1F5F9", edgecolor=NAVY, lw=1.8, zorder=8)\n    ax.add_patch(com_box)\n    ax.text(370, 575, "鹊桥-LunaNet 通信导航基站\\n• 5G-NTN月面微蜂窝\\n• 激光直连马拉珀特中继塔",\n            ha="center", va="center", fontsize=7.8, fontweight="bold", color=NAVY, zorder=9)',
    'com_box = FancyBboxPatch((170, 505), 390, 145, boxstyle="round,pad=10", facecolor="#F1F5F9", edgecolor=NAVY, lw=1.8, zorder=8)\n    ax.add_patch(com_box)\n    ax.text(365, 578, "鹊桥-LunaNet 通信导航基站\\n• 5G-NTN月面微蜂窝\\n• 激光直连马拉珀特中继塔",\n            ha="center", va="center", fontsize=7.5, fontweight="bold", color=NAVY, zorder=9)'
)
s1 = s1.replace(
    'gar_box = FancyBboxPatch((-460, 260), 210, 100, boxstyle="round,pad=10", facecolor="#F1F5F9", edgecolor=STEEL, lw=1.8, zorder=8)\n    ax.add_patch(gar_box)\n    ax.text(-355, 310, "无人建造机器人运维库\\n• 防静电除尘闸室 (EDS)\\n• 无线快充与机械臂换电",\n            ha="center", va="center", fontsize=7.8, fontweight="bold", color=NAVY, zorder=9)',
    'gar_box = FancyBboxPatch((-550, 245), 360, 145, boxstyle="round,pad=10", facecolor="#F1F5F9", edgecolor=STEEL, lw=1.8, zorder=8)\n    ax.add_patch(gar_box)\n    ax.text(-370, 318, "无人建造机器人运维库\\n• 防静电除尘闸室 (EDS)\\n• 无线快充与机械臂换电",\n            ha="center", va="center", fontsize=7.5, fontweight="bold", color=NAVY, zorder=9)'
)

# Fix fig07 wedge font size slightly smaller so zero boundary touching
s1 = s1.replace("fontsize=6.9, fontweight=\"bold\"", "fontsize=6.0, fontweight=\"bold\"")
s1 = s1.replace("fontsize=6.8, fontweight=\"bold\"", "fontsize=6.0, fontweight=\"bold\"")
s1 = s1.replace("3.75 * np.cos(ang), 3.75 * np.sin(ang)", "3.68 * np.cos(ang), 3.68 * np.sin(ang)")

# Fix fig08 right panel y-limit so 18kW & 65kW fit comfortably + cleaner labels
s1 = s1.replace("ax2.set_ylim(40, 12000)", "ax2.set_ylim(35, 160000)")
s1 = s1.replace(
    'codes = [f"{r[\'code\']}\\n{r[\'name\'][:4]}" for r in robots]',
    'short_names = ["玄瞳巡检", "玄犁挖掘", "玄蛛拼装", "玄熔打印", "玄驭磁浮", "玄矿采掘"]\n    codes = [f"{r[\'code\']}\\n{sn}" for r, sn in zip(robots, short_names)]'
)

with open(p1, "w", encoding="utf-8") as f:
    f.write(s1)

# --- Patch Part 2 ---
p2 = os.path.join(BASE, "02_generate_charts_part2.py")
with open(p2, "r", encoding="utf-8") as f:
    s2 = f.read()

s2 = sub_chem(s2)

# Fix fig09 panel (b) annotation box overlapping 8,979 m^2 bar
s2 = s2.replace("ax2.set_ylim(0, 105)", "ax2.set_ylim(0, 118)")
s2 = s2.replace("ax2b.set_ylim(200, 120000)", "ax2b.set_ylim(200, 380000)")
s2 = s2.replace(
    'xy=(2 + 0.18, 25), xytext=(0.42, 62),',
    'xy=(2 + 0.18, 25), xytext=(0.56, 86),'
)

# Fix fig11 left-side vertical arrow labels overlapping each other + bottom callout padding
s2 = s2.replace(
    'arw((2.3, 5.25), (2.3, 3.25), CYAN, "灰水/尿液/冷凝水", rad=0.0)',
    'arw((2.75, 5.25), (2.75, 3.25), STEEL, "灰水/尿液", rad=0.0)'
)
s2 = s2.replace(
    'arw((1.4, 3.25), (1.4, 5.25), CYAN, "98.6% 再生净水", rad=0.0)',
    'arw((1.10, 3.25), (1.10, 5.25), CYAN, "98.6% 净水", rad=0.0)'
)
s2 = s2.replace(
    'ax2.text(0.5, -0.17,',
    'ax2.text(0.5, -0.13,'
)
s2 = s2.replace(
    'gs = gridspec.GridSpec(1, 2, width_ratios=[1.35, 1.0], left=0.04, right=0.96, top=0.82, bottom=0.12, wspace=0.22)',
    'gs = gridspec.GridSpec(1, 2, width_ratios=[1.35, 1.0], left=0.04, right=0.96, top=0.82, bottom=0.17, wspace=0.22)'
)

# Fix fig14 wspace between Panel (c) right y-axis and Panel (d) y-tick labels
s2 = s2.replace(
    'gs = gridspec.GridSpec(2, 2, left=0.06, right=0.96, top=0.87, bottom=0.08, wspace=0.25, hspace=0.36)',
    'gs = gridspec.GridSpec(2, 2, left=0.06, right=0.97, top=0.87, bottom=0.08, wspace=0.45, hspace=0.38)'
)

with open(p2, "w", encoding="utf-8") as f:
    f.write(s2)

print("PATCHED BOTH CHART SCRIPTS SUCCESSFULLY!")
