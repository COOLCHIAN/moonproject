#!/usr/bin/env python3
"""
Generate Museum-Grade ISO A2 Portrait Exhibition Poster (420mm x 594mm)
for WANGSHU-ARC (望舒·玄穹) International Lunar Research Station.
Exports print-ready vector PDF + 300 DPI ultra-sharp PNG via Headless Chrome + pdftoppm.
"""

import os
import subprocess

BASE = "/home/antigravity/COOLCHIAN/moonproject"
DELIV_DIR = os.path.join(BASE, "deliverables")
SCRATCH = os.path.join(BASE, "scratch_qc")
os.makedirs(DELIV_DIR, exist_ok=True)
os.makedirs(SCRATCH, exist_ok=True)


def img_uri(rel_path):
    return "file://" + os.path.join(BASE, rel_path)


HTML_CONTENT = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<title>望舒·玄穹 国际月球科研站 A2 学术展板海报</title>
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
    font-family: "Noto Sans CJK SC", "WenQuanYi Zen Hei", sans-serif;
    background: #F4F6F9;
    color: #1E293B;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  /* ===== HERO MASTHEAD (88mm) ===== */
  .masthead {{
    position: relative;
    width: 420mm;
    height: 86mm;
    background: linear-gradient(125deg, #060B19 0%, #0B132B 52%, #172544 100%);
    overflow: hidden;
    border-bottom: 2.2mm solid #E09F3E;
    padding: 7mm 10mm 5mm 10mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .masthead-bg {{
    position: absolute;
    right: 0;
    top: 0;
    width: 225mm;
    height: 86mm;
    object-fit: cover;
    opacity: 0.36;
    mask-image: linear-gradient(to left, rgba(0,0,0,0.95) 35%, rgba(0,0,0,0) 100%);
    -webkit-mask-image: linear-gradient(to left, rgba(0,0,0,0.95) 35%, rgba(0,0,0,0) 100%);
  }}
  .mast-top {{
    position: relative;
    z-index: 2;
    display: flex;
    align-items: center;
    gap: 7mm;
  }}
  .logo-box {{
    width: 34mm;
    height: 34mm;
    border-radius: 50%;
    border: 0.9mm solid #E09F3E;
    overflow: hidden;
    box-shadow: 0 3mm 8mm rgba(0,0,0,0.5);
    flex-shrink: 0;
  }}
  .logo-box img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
  }}
  .title-block {{
    flex: 1;
  }}
  .eyebrow {{
    font-size: 9.5pt;
    font-weight: 700;
    letter-spacing: 1.6pt;
    color: #E09F3E;
    margin-bottom: 1.8mm;
  }}
  .main-title {{
    font-size: 26.8pt;
    font-weight: 900;
    color: #FFFFFF;
    letter-spacing: 0.4pt;
    line-height: 1.12;
    white-space: nowrap;
  }}
  .sub-title {{
    font-size: 11.5pt;
    color: #CBD5E1;
    margin-top: 2mm;
    font-weight: 500;
  }}
  .motto-badge {{
    position: relative;
    z-index: 2;
    background: rgba(224, 159, 62, 0.16);
    border: 0.5mm solid #E09F3E;
    border-radius: 3mm;
    padding: 3.5mm 6mm;
    text-align: right;
  }}
  .motto-zh {{
    font-size: 13pt;
    font-weight: 800;
    color: #FDE68A;
    letter-spacing: 0.8pt;
  }}
  .motto-en {{
    font-size: 8.5pt;
    color: #E2E8F0;
    margin-top: 1mm;
  }}

  /* KPI Ribbon inside masthead */
  .kpi-strip {{
    position: relative;
    z-index: 2;
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 3.5mm;
    margin-top: 3mm;
  }}
  .kpi-pill {{
    background: rgba(28, 37, 65, 0.88);
    border: 0.35mm solid rgba(255,255,255,0.16);
    border-top: 0.9mm solid #E09F3E;
    border-radius: 2.2mm;
    padding: 2.2mm 3.2mm;
  }}
  .kpi-pill.cyan {{ border-top-color: #00A8E8; }}
  .kpi-pill.emerald {{ border-top-color: #2A9D8F; }}
  .kpi-pill.coral {{ border-top-color: #D64933; }}
  .kpi-val {{
    font-size: 15.5pt;
    font-weight: 900;
    color: #FFFFFF;
    line-height: 1.1;
  }}
  .kpi-val span {{
    font-size: 8.5pt;
    color: #FDE68A;
    font-weight: 700;
  }}
  .kpi-lbl {{
    font-size: 7.8pt;
    color: #CBD5E1;
    margin-top: 0.8mm;
  }}

  /* ===== MAIN 3-COLUMN EXHIBITION GRID (486mm) ===== */
  .grid-body {{
    width: 420mm;
    height: 486mm;
    padding: 5.5mm 7.5mm 5mm 7.5mm;
    display: grid;
    grid-template-columns: 127mm 143mm 127mm;
    gap: 4mm;
  }}
  .col {{
    display: flex;
    flex-direction: column;
    gap: 4mm;
    height: 100%;
  }}
  .card {{
    background: #FFFFFF;
    border: 0.35mm solid #CBD5E1;
    border-radius: 3mm;
    padding: 3.8mm 4.2mm;
    box-shadow: 0 1.2mm 3mm rgba(11,19,43,0.06);
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }}
  .card.navy {{
    background: #0B132B;
    color: #F1F5F9;
    border-color: #1C2541;
  }}
  .sec-hdr {{
    display: flex;
    align-items: center;
    gap: 2.2mm;
    padding-bottom: 1.8mm;
    margin-bottom: 2.4mm;
    border-bottom: 0.55mm solid #E09F3E;
  }}
  .sec-hdr.cyan {{ border-bottom-color: #0096C7; }}
  .sec-hdr.coral {{ border-bottom-color: #D64933; }}
  .sec-hdr.emerald {{ border-bottom-color: #2A9D8F; }}
  .sec-num {{
    background: #0B132B;
    color: #E09F3E;
    font-size: 8.5pt;
    font-weight: 900;
    padding: 0.8mm 2.2mm;
    border-radius: 1.2mm;
  }}
  .card.navy .sec-num {{
    background: #E09F3E;
    color: #0B132B;
  }}
  .sec-title {{
    font-size: 11.5pt;
    font-weight: 800;
    color: #0B132B;
    letter-spacing: 0.2pt;
  }}
  .card.navy .sec-title {{
    color: #FFFFFF;
  }}
  p, li {{
    font-size: 7.9pt;
    line-height: 1.42;
    color: #334155;
  }}
  .card.navy p, .card.navy li {{
    color: #E2E8F0;
  }}
  ul {{
    padding-left: 3.8mm;
  }}
  li {{
    margin-bottom: 0.9mm;
  }}
  li strong {{
    color: #0B132B;
  }}
  .card.navy li strong {{
    color: #FDE68A;
  }}
  .fig-wrap {{
    margin: 1.8mm 0;
    text-align: center;
    background: #F8FAFC;
    border: 0.25mm solid #E2E8F0;
    border-radius: 1.8mm;
    padding: 1.2mm;
  }}
  .card.navy .fig-wrap {{
    background: #1C2541;
    border-color: #334155;
  }}
  .fig-wrap img {{
    width: 100%;
    height: auto;
    display: block;
    border-radius: 1.2mm;
    object-fit: contain;
  }}
  .fig-cap {{
    font-size: 6.9pt;
    color: #64748B;
    margin-top: 1mm;
    font-weight: 600;
  }}
  .card.navy .fig-cap {{
    color: #94A3B8;
  }}
  .two-figs {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2.2mm;
  }}
  table.mini-tbl {{
    width: 100%;
    border-collapse: collapse;
    margin-top: 1.5mm;
    font-size: 7.2pt;
  }}
  table.mini-tbl th {{
    background: #0B132B;
    color: #FFFFFF;
    padding: 1.3mm 1.5mm;
    text-align: center;
    font-weight: 700;
    border: 0.2mm solid #334155;
  }}
  table.mini-tbl td {{
    padding: 1.1mm 1.5mm;
    border: 0.2mm solid #CBD5E1;
    text-align: center;
  }}
  table.mini-tbl tr:nth-child(even) td {{
    background: #F8FAFC;
  }}
  table.mini-tbl tr.hl td {{
    background: #FEF3C7;
    font-weight: 800;
    color: #0B132B;
  }}
  .stat-row {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 2mm;
    margin: 1.8mm 0;
  }}
  .stat-mini {{
    background: #F1F5F9;
    border-left: 0.8mm solid #0096C7;
    padding: 1.5mm 2mm;
    border-radius: 1.2mm;
  }}
  .stat-mini.coral {{ border-left-color: #D64933; }}
  .stat-mini.gold {{ border-left-color: #E09F3E; }}
  .stat-mini.emerald {{ border-left-color: #2A9D8F; }}
  .stat-mini .v {{ font-size: 10.5pt; font-weight: 900; color: #0B132B; }}
  .stat-mini .k {{ font-size: 6.7pt; color: #475569; }}

  /* ===== FOOTER BAR (22mm) ===== */
  .footer {{
    width: 420mm;
    height: 22mm;
    background: #0B132B;
    border-top: 1.4mm solid #00A8E8;
    padding: 3mm 10mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    color: #CBD5E1;
  }}
  .footer-left {{
    font-size: 8.2pt;
    line-height: 1.45;
  }}
  .footer-left strong {{
    color: #E09F3E;
    font-size: 9pt;
  }}
  .footer-right {{
    text-align: right;
    font-size: 7.5pt;
    color: #94A3B8;
    line-height: 1.45;
  }}
</style>
</head>
<body>

  <!-- HERO MASTHEAD -->
  <header class="masthead">
    <img class="masthead-bg" src="{img_uri('assets/generated/hero_base_panorama.jpg')}" alt="panorama" />
    <div class="mast-top">
      <div class="logo-box">
        <img src="{img_uri('assets/generated/logo_wangshu_arc.jpg')}" alt="LOGO" />
      </div>
      <div class="title-block">
        <div class="eyebrow">《无人自主建造系统》课程综合设计 · INTERNATIONAL LUNAR RESEARCH STATION (ILRS)</div>
        <div class="main-title">“望舒·玄穹”国际月球科研站无人自主建造总体方案</div>
        <div class="sub-title">WANGSHU-ARC: Dual-Node Autonomous Lunar Construction, Non-Water D-³He Fusion DEC & Self-Sustaining Commercial Hub (2028–2045)</div>
      </div>
      <div class="motto-badge">
        <div class="motto-zh">前望舒使先驱兮 · 织玄穹以筑月宫</div>
        <div class="motto-en">南极主核 SR-CR1 + 马拉珀特中继 + 静海熔岩管氦-3副核</div>
      </div>
    </div>

    <div class="kpi-strip">
      <div class="kpi-pill">
        <div class="kpi-val">93.8% <span>永昼</span></div>
        <div class="kpi-lbl">SR-CR1 连接脊 + 15m VSAT 塔</div>
      </div>
      <div class="kpi-pill cyan">
        <div class="kpi-val">95.4% <span>ISRU</span></div>
        <div class="kpi-lbl">1,281t 上行撬动 26,630t 原位建材</div>
      </div>
      <div class="kpi-pill coral">
        <div class="kpi-val">51 台 <span>无人群</span></div>
        <div class="kpi-lbl">六大谱系 L1–L5 自治 + FLOAT 磁浮</div>
      </div>
      <div class="kpi-pill">
        <div class="kpi-val">20 MWe <span>无水聚变</span></div>
        <div class="kpi-lbl">D-³He 直接发电 76.5% · 散热降 97.5%</div>
      </div>
      <div class="kpi-pill emerald">
        <div class="kpi-val">98.6% <span>水闭环</span></div>
        <div class="kpi-lbl">三阶段制水 240t/yr · CELSS 88%自给</div>
      </div>
      <div class="kpi-pill cyan">
        <div class="kpi-val">11.46% <span>IRR</span></div>
        <div class="kpi-lbl">CAPEX $24.8B · NPV +$6.88B · 2045回本</div>
      </div>
    </div>
  </header>

  <!-- 3-COLUMN EXHIBITION GRID -->
  <main class="grid-body">

    <!-- ===== COLUMN 1: SITE SELECTION, LOGISTICS, ROADMAP ===== -->
    <section class="col">
      <!-- 01 Site Selection -->
      <div class="card" style="flex: 1.25;">
        <div class="sec-hdr">
          <span class="sec-num">01</span>
          <span class="sec-title">全月测绘与“双核联动”多准则科学选址</span>
        </div>
        <p>基于 NASA LRO LOLA 实测全月数字高程与南极 5m DEM，打破单点局限，独创<strong>“南极主核（水冰+永昼）+ 马拉珀特中继 + 静海熔岩管副核（高钛氦-3）”</strong>双核联动范式。</p>
        <div class="fig-wrap">
          <img src="{img_uri('assets/charts/fig02_south_pole_site_selection.png')}" style="max-height: 60mm;" />
          <div class="fig-cap">NASA LOLA 南极实测极方位高程、连接脊剖面与 VSAT 永昼增益</div>
        </div>
        <div class="fig-wrap">
          <img src="{img_uri('assets/charts/fig03_ahp_topsis_radar.png')}" style="max-height: 46mm;" />
          <div class="fig-cap">六大候选场址 AHP (CR=0.024) - TOPSIS 七维定量排序</div>
        </div>
        <table class="mini-tbl">
          <tr><th>场址</th><th>坐标 / 光照</th><th>PSR距离</th><th>TOPSIS Ci</th><th>双核分工</th></tr>
          <tr class="hl"><td>SR-CR1 连接脊</td><td>89.45°S / 93.8%</td><td>2.4 km</td><td>0.7533 (#1)</td><td>★ 主基地核心</td></tr>
          <tr><td>SR-MLT 马拉珀特</td><td>86.02°S / 86.2%</td><td>18.0 km</td><td>0.5182 (#5)</td><td>▲ 对地直连中继</td></tr>
          <tr><td>EQ-MTP 静海洞穴</td><td>8.33°N / 50.0%</td><td>³He 21.5ppb</td><td>恒温+17℃</td><td>◆ 四期氦-3副核</td></tr>
        </table>
      </div>

      <!-- 02 Heavy-Lift Logistics -->
      <div class="card" style="flex: 0.95;">
        <div class="sec-hdr cyan">
          <span class="sec-num">02</span>
          <span class="sec-title">地月重型运输与 1,281 t 物资预算</span>
        </div>
        <ul>
          <li><strong>Δv 与运载谱系：</strong>LEO→月表净需 5.90 km/s；主力采用长征九号可复用型 CZ-9R/9R+ ($3.8k–$5.2k/kg) + CZ-10 载人 + 商业超重联运，较 SLS 降本 97%。</li>
          <li><strong>种子杠杆策略：</strong>45发次仅上行 <strong>1,281 t</strong> 关键装备（运费严控 <strong>$6.25B</strong>），撬动 <strong>26,630 t</strong> 原位建材与水冰（ISRU 达 <strong>95.4%</strong>）。</li>
        </ul>
        <div class="fig-wrap">
          <img src="{img_uri('assets/charts/fig04_cislunar_logistics_budget.png')}" style="max-height: 52mm;" />
          <div class="fig-cap">主力火箭单价运力对比与四阶段上行 BOM / ISRU 演进</div>
        </div>
      </div>

      <!-- 03 Master Roadmap -->
      <div class="card" style="flex: 0.92;">
        <div class="sec-hdr coral">
          <span class="sec-num">03</span>
          <span class="sec-title">2028–2045 全周期实施计划与关键路径</span>
        </div>
        <div class="fig-wrap">
          <img src="{img_uri('assets/charts/fig13_master_gantt_roadmap.png')}" style="max-height: 60mm;" />
          <div class="fig-cap">四阶段 14 项 WBS 甘特图、关键路径 (CPM) 与 M1–M4 Stage-Gate 门控</div>
        </div>
        <ul>
          <li><strong>M1 (2031)：</strong>LP-1 烧结坪与中继就绪 → 解锁二期 $6.8B。</li>
          <li><strong>M2 (2035)：</strong>双壳穹顶验收，8 人首批进驻；<strong>M3 (2038)：</strong>推进剂港投运现金流转正；<strong>M4 (2045)：</strong>20MW聚变并网与全投回收。</li>
        </ul>
      </div>
    </section>

    <!-- ===== COLUMN 2: HABITAT ARCHITECTURE, EXTREME SHIELDING, ROBOTS ===== -->
    <section class="col">
      <!-- 04 Architectural Cutaway & Master Plan -->
      <div class="card navy" style="flex: 1.22;">
        <div class="sec-hdr">
          <span class="sec-num">04</span>
          <span class="sec-title">“玄穹”双壳复式建筑主体、极端防护与室内精装机电</span>
        </div>
        <div class="fig-wrap">
          <img src="{img_uri('assets/generated/habitat_cutaway_interior.jpg')}" style="max-height: 75mm;" />
          <div class="fig-cap">Ø17.6m（内径 Ø12m）三层双壳栖息主舱剖切：2.8m 榫卯月壤砖壳 + 120mm 气凝胶 + Kevlar 内胆</div>
        </div>
        <div class="stat-row">
          <div class="stat-mini coral" style="background:#1C2541;">
            <div class="v" style="color:#FDE68A;">21.0±0.4℃</div>
            <div class="k" style="color:#CBD5E1;">趋肤δ=0.099m · 热损3.85kW</div>
          </div>
          <div class="stat-mini gold" style="background:#1C2541;">
            <div class="v" style="color:#38BDF8;">28.9 mSv/yr</div>
            <div class="k" style="color:#CBD5E1;">SPE 0.17mSv · 安全线<50</div>
          </div>
          <div class="stat-mini emerald" style="background:#1C2541;">
            <div class="v" style="color:#34D399;">SF > 55×</div>
            <div class="k" style="color:#CBD5E1;">砖强58MPa · 抗0.05g月震</div>
          </div>
        </div>
        <ul>
          <li><strong>三层洁污分离精装：</strong>Deck 1 后入式 Suitport 气闸 + EDS 防尘 + 机电水网；Deck 2 仿木 42dB 吸声睡眠舱 + 24h 昼夜节律光 + 离心健身；Deck 3 科研实验室 + 亲生物生态氧吧（人均 NHV 107.5 m³）。</li>
          <li><strong>五大机电生保管线：</strong>中央双冗余竖井集成 400V DC 直流母线、98.6% 三级水网、O₂/CO₂ 风道、水-氨双回路热控及排泄物超临界氧化液肥管线。</li>
        </ul>
        <div class="fig-wrap">
          <img src="{img_uri('assets/charts/fig05_base_master_plan_2d.png')}" style="max-height: 66mm;" />
          <div class="fig-cap">SR-CR1 3.0 km × 2.2 km 工程总平面布置图（1.5 km 羽流隔离 · 六星花瓣穹顶群 · FLOAT 脊柱）</div>
        </div>
      </div>

      <!-- 05 Autonomous Robotics & FLOAT Railway -->
      <div class="card" style="flex: 1.05;">
        <div class="sec-hdr cyan">
          <span class="sec-num">05</span>
          <span class="sec-title">51 台无人自主建造集群、FLOAT 磁浮月轨与群体智能</span>
        </div>
        <div class="fig-wrap">
          <img src="{img_uri('assets/generated/robot_fleet_lineup.jpg')}" style="max-height: 55mm;" />
          <div class="fig-cap">六大谱系（左→右）：WS-S1玄瞳巡检 / WS-E2玄犁挖掘 / WS-A3玄蛛拼装 / WS-P4玄熔3D打印 / WS-F5玄驭磁浮 / WS-H6玄矿采掘</div>
        </div>
        <div class="two-figs">
          <div class="fig-wrap">
            <img src="{img_uri('assets/generated/mortise_tenon_brick_assembly.jpg')}" style="max-height: 41mm;" />
            <div class="fig-cap">六足玄蛛 ±1.5mm 激光伺服榫卯砌穹</div>
          </div>
          <div class="fig-wrap">
            <img src="{img_uri('assets/generated/float_railway_logistics.jpg')}" style="max-height: 41mm;" />
            <div class="fig-cap">FLOAT 无源柔性磁浮月轨（日运 120t）</div>
          </div>
        </div>
        <ul>
          <li><strong>L1–L5 分层群体自治：</strong>边缘 AI 5cm 数字孪生 + CADRE 去中心化 Mesh 破解 2.6s 地月通信时延。</li>
          <li><strong>极端防尘与机械耐久：</strong>全系装备 2025 蓝幽灵号实测成功之 NASA EDS 主动静电防尘盾（3s 清尘 >95%）+ MoS₂ 真空固体润滑 + 无线快充换电。</li>
        </ul>
      </div>

      <!-- 06 Verification & 3D STL -->
      <div class="card" style="flex: 0.58;">
        <div class="sec-hdr emerald">
          <span class="sec-num">06</span>
          <span class="sec-title">极端环境物理校核与可 3D 打印实体 STL 模型库</span>
        </div>
        <div class="two-figs">
          <div class="fig-wrap">
            <img src="{img_uri('assets/charts/fig06_habitat_structural_thermal_fem.png')}" style="max-height: 35mm;" />
            <div class="fig-cap">热波衰减 / 辐射屏蔽 / 结构安全系数</div>
          </div>
          <div class="fig-wrap">
            <img src="{img_uri('assets/charts/fig16_stl_3d_preview.png')}" style="max-height: 35mm;" />
            <div class="fig-cap">3套水密 STL（穹顶 / 榫卯砖 / LOLA地形）</div>
          </div>
        </div>
      </div>
    </section>

    <!-- ===== COLUMN 3: NON-WATER FUSION DEC, ELECTROCHEMICAL WATER & CELSS, FINANCIALS ===== -->
    <section class="col">
      <!-- 07 Non-Water D-He3 Fusion DEC -->
      <div class="card" style="flex: 1.05;">
        <div class="sec-hdr coral">
          <span class="sec-num">07</span>
          <span class="sec-title">能源跃迁：D-³He 无水直接发电（DEC）聚变站</span>
        </div>
        <div class="fig-wrap">
          <img src="{img_uri('assets/generated/he3_fusion_dec_plant.jpg')}" style="max-height: 55mm;" />
          <div class="fig-cap">20 MWe 线性脉冲 FRC 电磁感应 + 静电直接发电站（零冷却塔 · 纯辐射翼）</div>
        </div>
        <ul>
          <li><strong>彻底摒弃“烧开水”：</strong>D + ³He → ⁴He + p 96.5% 能量为带电粒子；经脉冲 FRC 磁感应 (80%) + 静电减速 (70%) 耦合直接发电，净效率 <strong>76.5%</strong>（传统蒸汽仅 32%），<strong>零水工质</strong>！</li>
          <li><strong>破解真空散热瓶颈：</strong>620K 高温散热翼面积仅 <strong>833 m²</strong>，较水蒸汽循环（33,270 m²）骤降 <strong>97.5%</strong>；20 MWe 全年仅烧 <strong>1.20 kg ³He</strong>。</li>
          <li><strong>静海副核自给+出口：</strong>3 台 100 t/h 采掘车 + Cold Capture 年产 <strong>22.04 kg</strong> 高纯 ³He（自用 1.2 kg + 外销 20.8 kg 创汇）。</li>
        </ul>
      </div>

      <!-- 08 Electrochemical Water & CELSS -->
      <div class="card" style="flex: 1.05;">
        <div class="sec-hdr emerald">
          <span class="sec-num">08</span>
          <span class="sec-title">电化学制水站与“月宫-望舒”CELSS 自给循环</span>
        </div>
        <div class="two-figs">
          <div class="fig-wrap">
            <img src="{img_uri('assets/generated/water_isru_electrochemical_plant.jpg')}" style="max-height: 41mm;" />
            <div class="fig-cap">聚光内源氢制水窑 + MRE + LOX球罐</div>
          </div>
          <div class="fig-wrap">
            <img src="{img_uri('assets/generated/celss_lunar_greenhouse.jpg')}" style="max-height: 41mm;" />
            <div class="fig-cap">444m² 立体气雾培 + 螺旋藻生态舱</div>
          </div>
        </div>
        <ul>
          <li><strong>三阶段梯级电化学制水：</strong>① 初期携带 12t 液氢按 1:9 杠杆还原钛铁矿产水 108t；② 中期接入中科院宁波材料所 2024 内源氢熔融路线（55 kg H₂O/t 月壤）+ 1600℃ MRE 联产 85t 液氧/110t 金属；③ 远期 PSR 采冰年产水 <strong>240t</strong> 与推进剂 <strong>210t</strong>。</li>
          <li><strong>四元 CELSS 生态闭环：</strong>对标北航“月宫365”，24人基地实现 <strong>O₂ 100%、水 98.6%、食物 88%</strong> 再生自给，年地球干粮补给仅 0.68 吨！</li>
        </ul>
      </div>

      <!-- 09 Financial Model & Risk -->
      <div class="card" style="flex: 1.05;">
        <div class="sec-hdr">
          <span class="sec-num">09</span>
          <span class="sec-title">248 亿美元混合融资、五大变现引擎与投资回报</span>
        </div>
        <div class="fig-wrap">
          <img src="{img_uri('assets/charts/fig14_financial_capex_revenue_npv.png')}" style="max-height: 75mm;" />
          <div class="fig-cap">“42-25-18-15”融资结构 · 五大营收引擎 · 23年现金流 · NPV 敏感性压力测试</div>
        </div>
        <ul>
          <li><strong>多元化低风险盈利：</strong>量子制冷级 ³He（$15M-$20M/kg）+ 轨边推进剂（$450/kg）+ 商业科研托管 + 港口算力 + 太空文旅，2045 年营收达 <strong>$7.2B/yr</strong>。</li>
          <li><strong>卓越财务回报：</strong>2034 运营转正，2045 收回全投，NPV(6.5%)=<strong>+$6.88B</strong>、IRR=<strong>11.46%</strong>、BCR=<strong>1.27</strong>，全不利压力测试下均为正净现值。</li>
        </ul>
      </div>
    </section>

  </main>

  <!-- FOOTER BAR -->
  <footer class="footer">
    <div class="footer-left">
      <strong>“望舒·玄穹”国际月球科研站 (WANGSHU-ARC) — 全栈交付成果体系</strong><br/>
      正式工程设计报告 (DOCX/PDF) · 38页路演PPT · ISO-A2高清海报 · 3套水密3D打印STL模型 · 交互式三维数字孪生网页 · 8分钟AI配音路演视频
    </div>
    <div class="footer-right">
      权威数据与前沿溯源：NASA LRO LOLA (SVS-4720/5127) · CNSA ILRS / 嫦娥七八号 · 华中科大丁烈云榫卯月壤砖(天舟八号/神舟21号)<br/>
      中科院宁波材料所嫦娥五号内源氢制水 (The Innovation 2024) · 北航月宫365 · NASA JPL FLOAT & Blue Ghost EDS (2025) · Interlune & Helion (2026)
    </div>
  </footer>

</body>
</html>
"""

def main():
    html_path = os.path.join(SCRATCH, "poster_a2.html")
    pdf_path = os.path.join(DELIV_DIR, "望舒玄穹_国际月球科研站_A2海报.pdf")
    png_prefix = os.path.join(DELIV_DIR, "望舒玄穹_国际月球科研站_A2海报_tmp")
    final_png = os.path.join(DELIV_DIR, "望舒玄穹_国际月球科研站_A2海报.png")

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(HTML_CONTENT)

    # Render exact ISO A2 PDF using headless google-chrome
    cmd_pdf = [
        "google-chrome",
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--allow-file-access-from-files",
        f"--print-to-pdf={pdf_path}",
        "--print-to-pdf-no-header",
        f"file://{html_path}"
    ]
    subprocess.run(cmd_pdf, check=True)

    # Convert A2 PDF to 300 DPI ultra-sharp PNG (approx 4961 x 7016 px) + QC thumbnail
    subprocess.run(["pdftoppm", "-png", "-r", "300", "-singlefile", pdf_path, png_prefix], check=True)
    os.replace(png_prefix + ".png", final_png)

    # Also render 120 DPI preview for fast inspection
    qc_prefix = os.path.join(SCRATCH, "poster_a2_qc")
    subprocess.run(["pdftoppm", "-png", "-r", "96", "-singlefile", pdf_path, qc_prefix], check=True)

    print("SUCCESS! Generated ISO-A2 Poster PDF:", pdf_path)
    print("SUCCESS! Generated ISO-A2 Poster 300 DPI PNG:", final_png)
    subprocess.run(["pdfinfo", pdf_path], check=False)


if __name__ == "__main__":
    main()
