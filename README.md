# “望舒·玄穹”国际月球科研站（WANGSHU-ARC）
### 《无人自主建造系统》课程综合设计 · 全栈工程与商业总体实施方案

> **“前望舒使先驱兮 · 织玄穹以筑月宫”**  
> 2028—2045 双核联动国际月球自主建造基地 · 南极主核 SR-CR1（89.45°S, 137.40°W）+ 马拉珀特中继 + 静海熔岩管氦-3副核（8.33°N, 33.22°E）

---

## 核心工程与商业指标速览

| 维度 | 核心指标 | 关键技术支撑 |
|---|---|---|
| **科学选址** | TOPSIS #1 `Ci = 0.7533` · 全年永昼 **93.8%** | 基于 NASA LRO LOLA 实测全月/南极高程；SR-CR1 距 PSR 仅 2.4 km，联动静海熔岩管（³He 21.5 ppb、管内恒温 +17℃） |
| **地月物流** | 18 年地球上行 **1,281 t** · 原位替代率 **95.4%** | CZ-10 / CZ-9R 可复用重箭 + 国际商业联运；45 发次运费严控 **$6.25B**，撬动 **26,630 t** 原位建材 |
| **功能建筑** | 舱内恒温 **21.0±0.4℃** · 辐射 **28.9 mSv/yr** | “玄穹”三层双壳穹顶：2.8m 华科天舟八号验证级中式榫卯烧结月壤砖 + 120mm 真空气凝胶 + 12mm Kevlar 充气内胆 |
| **无人装备** | 六大谱系 **51 台** · 日运力 **120 t** | 玄瞳/玄犁/玄蛛/玄熔/玄驭/玄矿；NASA JPL **FLOAT** 柔性磁浮无尘月轨 + 蓝幽灵号实测级 **EDS** 静电除尘 + L1–L5 群体智能 |
| **无水聚变** | **20 MWe** · 效率 **76.5%** · 零水工质 | D-³He 脉冲 FRC 电磁感应 + 静电直接发电（DEC）；散热翼仅 **833 m²**（较蒸汽循环降 **97.5%**）；年耗 ³He 仅 **1.20 kg** |
| **制水与农业** | 年产水 **240 t** · O₂ **100%** / 水 **98.6%** / 粮 **88%** | 12t 液氢 9 倍杠杆 → 中科院宁波材料所内源氢熔融 (55 kg/t) + MRE → PSR 采冰；444 m² “月宫-望舒”立体气雾培 + 螺旋藻 + 黄粉虫 |
| **商业回报** | 18 年 CAPEX **$24.8B** · IRR **11.46%** · NPV **+$6.88B** | 42-25-18-15 四维混合融资；量子级 ³He + 轨边推进剂 + 科研托管 + 港口算力 + 太空文旅五大变现引擎，2045 收回全投 |

---

## 全栈交付成果目录

```text
moonproject/
├── deliverables/                                          # 【核心提交成果包】
│   ├── 望舒玄穹_国际月球科研站无人自主建造系统总体设计报告.docx   # 3.8万+字 61页 正式排版Word报告 (原生嵌入19幅SVG纯矢量图表+13幅渲染/官方图)
│   ├── 望舒玄穹_国际月球科研站无人自主建造系统总体设计报告.pdf    # 100% 矢量图表无损导出PDF版报告（任意放大零模糊）
│   ├── 望舒玄穹_总体设计报告_Markdown版.md                   # 结构化Markdown源码版报告
│   ├── 望舒玄穹_国际月球科研站路演汇报.pptx                  # 38页 重制编辑排版16:9路演PPT (零阴影/去AI化/含9分24秒真人口播备注)
│   ├── 望舒玄穹_国际月球科研站路演汇报.pdf                   # PPT高清导出PDF
│   ├── 望舒玄穹_国际月球科研站_A2海报.pdf                    # 严格 ISO A2 (420×594mm) 主展板：建筑剖切专著风打印海报
│   ├── 望舒玄穹_国际月球科研站_A2海报.png                    # 高清主展板 PNG 预览版
│   ├── posters_A2/                                        # 【三套馆藏级艺术风格 ISO A2 备选海报合集】
│   │   ├── 方案1_建筑双年展极简巨构风_A2.pdf / .png          # 风格一：深空极简建筑巨构风
│   │   ├── 方案2_建筑剖切专著展板风_A2.pdf / .png            # 风格二：建筑剖切专著展板风（默认主展板）
│   │   └── 方案3_NASA_JPL复古未来版画风_A2.pdf / .png        # 风格三：NASA JPL 复古未来主义版画风
│   ├── A2海报_NanoBanana3生图提示词指南.md                  # 四套可直接复制调用 Nano Banana 3 的中英双语海报生图提示词手册
│   ├── 望舒玄穹_国际月球科研站路演画面母版_无配音.mp4        # 9分24秒 1080p无配音纯画面母版 (严格<10 min，供剪映/PR直接配音)
│   ├── 望舒玄穹_路演字幕.srt                                 # 精确对齐9分24秒时间轴的176条广播级中文字幕
│   ├── 望舒玄穹_路演口播讲稿与分镜配音台本.md                # 真人口播自然讲稿、26镜分镜表、术语读法与剪映操作指南
│   └── 望舒玄穹_路演口播讲稿与分镜配音台本.docx              # 打印/iPad大字提词版Word配音台本 (含停顿与重音标色)
├── models_3d/                                             # 【可直接切片3D打印实体模型库】
│   ├── wangshu_habitat_dome.stl                           # 1:200 “玄穹”肋拱悬链栖息穹顶 (水密STL)
│   ├── mortise_tenon_lunar_brick.stl                      # 1:2 中式燕尾榫卯自锁月壤砖 (水密STL)
│   └── south_pole_terrain_relief.stl                      # NASA LRO LOLA 实测月球南极地形浮雕 (水密STL)
├── web/
│   └── index.html                                         # 零依赖离线可运行 交互式3D数字孪生与仿真网页平台
├── data/
│   └── master_specs.json                                  # 全项目单一可信数据源 (工程物理+AHP+23年财务模型)
├── assets/
│   ├── official/                                          # NASA LRO LOLA 实测DEM、SVS南极图、JPL FLOAT、KSC EDS
│   ├── generated/                                         # 12幅高精度概念渲染、任务徽标LOGO及3套Nano Banana原画海报
│   ├── charts_report/                                     # 19幅A4原尺寸纯矢量报告图表 (.svg / .pdf / 350DPI .png)
│   └── charts/                                            # 16幅16:9宽屏路演PPT专用高清工程图表
└── scripts/                                               # 全链路可复现Python建模、矢量制图、STL、文档、海报与路演套件脚本
```

---

## 一键复现构建流程

所有数据、矢量图表、3D 模型、报告、PPT、A2 海报及真人配音路演套件均由 Python 工程流水线自动生成，保证全套成果数据 100% 严格同源一致：

```bash
python3 scripts/00_engineering_model.py                    # 工程物理/热辐射/AHP-TOPSIS/23年财务模拟 -> data/master_specs.json
python3 scripts/09_generate_report_vector_charts_part1.py  # 生成报告第2–5章 A4原尺寸纯矢量图表 (.svg/.pdf/.png)
python3 scripts/10_generate_report_vector_charts_part2.py  # 生成报告第6–10章 A4原尺寸纯矢量图表 (.svg/.pdf/.png)
python3 scripts/01_generate_charts_part1.py                # 生成PPT宽屏工程图01–08
python3 scripts/02_generate_charts_part2.py                # 生成PPT宽屏工程图09–15
python3 scripts/03_generate_3d_stl_models.py               # 导出3套可3D打印水密STL模型
python3 scripts/04_build_word_report.py                    # 生成3.8万+字Word报告（原生OOXML SVG矢量嵌入）与Markdown版
python3 scripts/05_build_pptx.py                           # 生成38页重制编辑排版路演PPT
python3 scripts/06_build_a2_poster.py                      # 封装3套馆藏级 Nano Banana 艺术展板为精确 ISO A2 (420×594mm) PDF/PNG
python3 scripts/07_build_human_pitch_kit.py                # 生成9分24秒(<10 min)真人口播讲稿(MD/DOCX)+SRT字幕+1080p无配音母版
```