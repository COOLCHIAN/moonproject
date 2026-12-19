# “望舒·玄穹” ISO A2 学术展示海报 · Nano Banana 3 生图提示词指南

> 本指南提供 **4 套经实测验证、零审美堆叠** 的博物馆/建筑双年展级竖版 A2 海报生图提示词（中英双语可直接复制至 Nano Banana 3 / Gemini 图像生成模型），其中前 3 套已由系统直接调用生成并导出为**标准 ISO A2（420×594 mm）高清打印 PDF 与 PNG**，存放于 `deliverables/posters_A2/`（默认主海报 `望舒玄穹_国际月球科研站_A2海报.pdf` 采用最兼顾审美与工程深度的 **方案二 · 建筑剖切专著风**）。

---

## 核心设计原则（告别传统 PPT 式“信息堆叠”）

1. **80% 视觉主体 + 20% 极简排版**：海报是站在 2 米外一眼看懂的核心视觉锚点，绝不是把报告里 10 张小图和表格缩成蚂蚁字糊满一整页。
2. **明确画幅比例**：ISO A2 竖版比例为 `1 : 1.414`，在 Nano Banana 3 中选择 **`2:3` 竖版比例**（`1:1.50`，最接近 A2，导出 A2 打印版几乎零裁切）。
3. **文字极度克制**：只放 **1 个大标题 + 1 句副标题 + 3–4 个精准指引标注或核心指标**，其余留给呼吸感与光影层次，彻底避免小字糊成一团。

---

## 方案一：建筑双年展极简巨构风（已生成：`poster_v1_monolith`）

**适用场景**：追求最高级、最具震撼力的建筑/航天展览视觉冲击，极简克制。

### 中文可直接复制提示词
> 博物馆级竖版 ISO A2（2:3 比例）国际月球科研站建筑展海报，瑞士编辑极简平面设计，留白克制、构图震撼，严禁卡片网格堆叠与密集小字。画面上三分之一为深空黑曜石夜空，远处悬着一颗半明半暗的蓝色地球；顶部居中采用高级象牙白衬线大字“望舒·玄穹”，下方配极细金色横线与克制英文字母“WANGSHU-ARC · INTERNATIONAL LUNAR RESEARCH STATION”。画面中央（占 60% 高度）为宏大超写实建筑主视觉：一座采用肋拱与中式榫卯玄武岩月壤砖砌筑的巨型月球栖息穹顶坐落在月球南极沙克尔顿连接脊上，弧形观景窗透出温暖的琥珀色室内光；前景月壤上优雅蜿蜒出一条发光的 FLOAT 磁浮轨道，旁有一台六足建造机器人作为尺度参照；远方山脊矗立着发光的垂直光伏高塔。底部为深色渐变留白区，仅以一根极细古铜横线分隔一行极简参数：“2028 — 2045 · SOUTH POLE SR-CR1 · 95.4% ISRU · 20 MWe D-³He DEC”。电影级逆光轮廓光，深空黑曜石、月岩银灰、建筑暖金与冰青高光配色，高清展板印刷质感。

### 英文高保真提示词（Nano Banana 3 推荐直接粘贴）
```text
Museum-grade vertical ISO A2 (2:3) architectural exhibition poster for an International Lunar Research Station named "WANGSHU-ARC". Dramatic Swiss editorial graphic design with generous negative space and breathtaking composition, NO cluttered boxes or text walls. Upper third: deep cosmic obsidian black sky with a glowing half-illuminated blue Earth hanging silently in the distance, ultra-clean minimal editorial title typography centered at the top in refined ivory-white serif and subtle metallic gold: large Chinese title "望舒·玄穹" with clean English subtitle "WANGSHU-ARC · INTERNATIONAL LUNAR RESEARCH STATION" and tiny gold hairline divider. Center monumental focal artwork (60% height): awe-inspiring ultra-detailed architectural hero view of a monumental ribbed basalt-sintered lunar dome habitat with warm golden illuminated glass observatory windows and exposed interlocking mortise-and-tenon masonry shell, perched on the sunlit Shackleton Connecting Ridge at the lunar South Pole; a sleek illuminated magnetic levitation railway curves gracefully across the textured regolith foreground with an autonomous six-legged construction robot in scale, and tall luminous vertical solar towers glow softly along the mountain ridge behind. Bottom margin: understated dark atmospheric fade with a single thin bronze hairline and minimal metadata "2028 — 2045 · SOUTH POLE SR-CR1 · 95.4% ISRU · 20 MWe D-³He DEC". Cinematic volumetric rim lighting, deep obsidian, lunar silver-grey, warm amber gold, subtle ice-cyan highlights.
```

---

## 方案二：建筑剖切专著展板风（默认主海报：`望舒玄穹_国际月球科研站_A2海报.pdf`）

**适用场景**：课程答辩展板最推荐！既有震撼建筑艺术美感，又一眼向评委展示“2.8 m 榫卯砖壳 + 三层室内生态/舒居/气闸 + FLOAT 磁浮轨 + 四大核心硬指标”。

### 中文可直接复制提示词
> 顶级竖版 ISO A2（2:3）月球科研站建筑专著展板海报，深空黑曜石极简暗色底，留白考究、光影精准，无任何多余圆角卡片与杂乱表格。顶部 20% 区域居中排布象牙白大号衬线字“望舒·玄穹”，下方古铜色副标题“国际月球科研站 · 无人自主建造总体方案”，配极细金线与“WANGSHU-ARC · 2028 — 2045”。中央 64% 为极具细节的轴测建筑剖切主视觉：坐落于南极高脊与半明蓝色地球之下的玄武岩双壳穹顶——左半保留厚重 2.8m 榫卯月壤砖肋拱外壳，一台六足蜘蛛机器人正精确砌筑砖块；右半以温暖灯光剖开展示三层舱内空间（顶层茂密立体气雾培绿色温室、中层暖木纹静音居住舱、底层航天服气闸与机电管廊）；下方引出流线型发光 FLOAT 磁浮月轨通向远方的垂直光伏塔与聚变信标。画面中仅保留 4 根极细白色工程引线与清晰中文标注：“2.8m 榫卯月壤砖壳”、“立体气雾培温室”、“静音人因居住舱”、“FLOAT 磁浮月轨”。底部 12% 极简深色信息带用一根古铜细线分隔，均匀排布 4 组金白大字指标：“93.8% 永昼光照”、“95.4% 原位建造”、“20 MWe 无水聚变”、“11.46% 内部收益率”。

### 英文高保真提示词（Nano Banana 3 推荐直接粘贴）
```text
Award-winning vertical ISO A2 (2:3) architectural exhibition poster for a lunar research station, minimal dark deep-space obsidian aesthetic with generous breathing room and dramatic lighting, NO cluttered card grids, NO fake university or biennale names. Top header zone (20% height): monumental elegant ivory-white Chinese serif title "望舒·玄穹" centered cleanly, with metallic bronze Chinese subtitle directly underneath "国际月球科研站 · 无人自主建造总体方案", followed by a single refined thin gold horizontal rule and small crisp subtitle "WANGSHU-ARC · 2028 — 2045". Central heroic focal artwork (64% height): a breathtaking architectural axonometric cutaway of a monumental ribbed basalt-sintered lunar habitat dome perched on the sunlit lunar South Pole ridge under a starry black sky and glowing half-lit blue Earth — the left exterior half reveals the thick 2.8m interlocking mortise-and-tenon grey basalt masonry arch with a six-legged hexapod construction robot assembling blocks, while the right half opens cleanly in warm golden light showing three refined habitable interior decks: lush green vertical hydroponic greenhouse on the top floor, warm Scandinavian wood acoustic crew quarters on the middle floor, and futuristic spacesuit airlock and life-support conduits on the ground floor; curving gracefully out from the lower portal across the cratered grey regolith is a sleek illuminated magnetic levitation rail leading toward tall glowing vertical solar towers and a distant pulsed fusion beacon. Include ONLY 4 ultra-clean thin white pointer callouts in Chinese with tiny dots: "2.8m 榫卯月壤砖壳", "立体气雾培温室", "静音人因居住舱", "FLOAT 磁浮月轨". Bottom footer strip (12% height): clean dark obsidian band separated by a thin bronze horizontal line displaying ONLY 4 evenly spaced minimal KPI columns in crisp gold and white: "93.8% / 永昼光照", "95.4% / 原位建造", "20 MWe / 无水聚变", "11.46% / 内部收益率".
```

---

## 方案三：NASA JPL 复古未来主义丝网版画风（已生成：`poster_v3_jpl_vision`）

**适用场景**：追求极强艺术辨识度、10 米外一眼吸睛的经典航天海报美学。

### 英文高保真提示词（Nano Banana 3 推荐直接粘贴）
```text
Iconic vertical ISO A2 (2:3) aerospace art poster inspired by NASA JPL "Visions of the Future" modernist mid-century geometric screenprint illustration style, clean bold vector-like shapes, rich subtle archival paper grain, dramatic architectural symmetry, ZERO clutter or tiny text walls. Color palette strictly limited to deep midnight cosmos indigo, warm lunar amber gold, bone ivory white, muted slate grey, and glacier ice-cyan accents. Top 22%: expansive deep starry indigo sky with a large glowing crescent Earth and sleek subtle golden orbital arc; centered clean bold Chinese display typography in bone ivory: "望舒·玄穹" with smaller tracked gold subtitle "国际月球科研站 · 南极永昼建城计划" and poetic Chinese tagline "前望舒使先驱兮 · 织玄穹以筑月宫". Central 64% bold geometric modernist illustration: dramatic low-angle monumental perspective looking up a curving luminous golden-and-cyan magnetic levitation rail leading toward a majestic ribbed basalt lunar dome glowing with warm amber windows perched on the sunlit Shackleton ridge, framed by three towering glowing vertical solar beacons on the left and a sleek pulsed fusion star-tower glowing ice-cyan on the right, with a silhouette of an autonomous hexapod robot in the foreground. Bottom 14%: clean bold geometric footer bar in deep navy with crisp ivory typography "WANGSHU-ARC · SOUTH POLE SR-CR1 · 2028—2045".
```

---

## 方案四（扩展备用）：瑞士浅底极简工程蓝图风（供您自行在 Nano Banana 3 尝试）

**适用场景**：偏爱明亮、通透的浅色美术馆/工业设计展板风格（暖岩白底 + 墨黑与古铜线稿）。

```text
Minimalist Swiss gallery vertical ISO A2 (2:3) architectural design poster on warm off-white archival cotton paper (#F4F1EA), refined Dieter Rams / Swiss International Typographic Style, generous calm whitespace. Top left asymmetric editorial typography in deep charcoal serif: large Chinese title "望舒·玄穹", crisp subtitle "国际月球科研站无人自主建造系统", small bronze tag "WANGSHU-ARC · 2028—2045". Center-right heroic exploded architectural line-and-wash illustration (occupying 65% of poster): clean technical ink-and-watercolor architectural exploded axonometric drawing showing three floating aligned layers of the lunar dome — top ribbed basalt mortise-and-tenon masonry outer shell in cool slate grey, middle translucent golden aerogel thermal blanket, bottom warm timber-lined three-story interior habitat with lush green hydroponic deck — hovering delicately above a subtle topographic contour map of the lunar South Pole Shackleton Ridge. Bottom edge: single fine 0.5pt charcoal horizontal line with 4 clean understated metrics: "SR-CR1 南极连接脊 · 95.4% 原位取材 · 20 MWe 无水聚变 · IRR 11.46%". Ultra-refined editorial print aesthetic, zero boxes, zero visual noise.
```
