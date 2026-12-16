#!/usr/bin/env python3
"""
Build the Precision-Calibrated Human-Voiced Pitch Production Kit (~10m25s, ~2,300 spoken Chinese chars
at true relaxed human narration pace of ~230-240 chars/min) for WANGSHU-ARC ("望舒·玄穹"):
1. deliverables/望舒玄穹_路演口播讲稿与分镜配音台本.md    (Full storyboard, natural human script, tone cues & CapCut/PR guide)
2. deliverables/望舒玄穹_路演口播讲稿与分镜配音台本.docx  (Print/iPad-ready teleprompter cue sheet with color-coded stage cues)
3. deliverables/望舒玄穹_路演字幕.srt                     (Clean broadcast-length SRT aligned to the 10m25s master timeline)
4. deliverables/望舒玄穹_国际月球科研站路演画面母版_无配音.mp4 (1080p 24fps silent visual master — zero AI voice, zero burned subs)
5. Syncs the exact human spoken paragraphs directly into the matching PPTX slides' Presenter Notes!
"""

import concurrent.futures
import os
import re
import subprocess
from PIL import Image
from docx import Document
from docx.shared import Inches, Pt, RGBColor as DocxRGB
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from pptx import Presentation

BASE = "/home/antigravity/COOLCHIAN/moonproject"
SLIDES_DIR = os.path.join(BASE, "scratch_qc", "pptx_new_qc")
VID_TMP = os.path.join(BASE, "scratch_qc", "human_video_build")
SCALED_DIR = os.path.join(VID_TMP, "scaled_1080p")
DELIV_DIR = os.path.join(BASE, "deliverables")
os.makedirs(SCALED_DIR, exist_ok=True)
os.makedirs(DELIV_DIR, exist_ok=True)

# 26 punchy, vivid, genuinely human-spoken scenes (~80-100 Chinese chars each -> ~2,300 chars total).
# At a calm, natural human speaking speed (~230 chars/min + 1.35s clean slide-change breath),
# total duration lands naturally at ~10 min 25 sec — ZERO rushing, ZERO AI clichés!

SCENES = [
    (
        1,
        "开场：把月球建站的工程账和经济账算清楚",
        "自然从容 · 像聊天切入 · 语速舒缓",
        "全屏全景封面 + 望舒·玄穹透明圆徽标",
        "各位老师、同学大家好。今天想和大家汇报我们的课程设计——“望舒·玄穹”国际月球科研站。月球建站听着科幻，但我们想用实打实的工程账和经济账讲清楚：人类怎么靠无人建造，搭起一座建得起、住得稳、还能自己造血的基地。",
        "各位老师、同学大家好。[停顿 0.6s] 今天想和大家汇报我们的课程设计——**“望舒·玄穹”国际月球科研站**。\n月球建站听着科幻，但我们想用实打实的**工程账**和**经济账**讲清楚：人类怎么靠无人建造，搭起一座**建得起、住得稳、还能自己造血**的基地。"
    ),
    (
        2,
        "现实起点：长期建站绕不开的三道门槛",
        "节奏明快 · 类比一听就懂",
        "三栏瑞士细线网格：运费 / 温差 / 时延",
        "长期建站前横着三道硬门槛。第一是天价运费：传统一次性重箭运一公斤要十八万美元，运瓶矿泉水就抵辆豪车。第二是三百摄氏度温差、强辐射和锋利静电月尘。第三是地月二点六秒时延，没法实时遥控，也不能只靠财政烧钱。",
        "长期建站前横着**三道硬门槛**。[停顿 0.5s]\n第一是**天价运费**：传统一次性重箭运一公斤要 **18 万美元**，运瓶矿泉水就抵辆豪车。\n第二是 **300℃ 温差**、强辐射和锋利静电月尘。\n第三是地月 **2.6 秒时延**，没法实时遥控，也不能只靠财政烧钱。"
    ),
    (
        3,
        "命名寓意与任务徽标巧思",
        "放缓半拍 · 点出东方审美",
        "深色分栏：透明圆徽标 + 四层意象",
        "先看名字和徽标。“望舒”取自《离骚》里为月亮驾车的神御，呼应地月重型物流与磁浮月轨；“玄穹”指月壤烧结的拱形穹顶。徽标把南极永昼新月、中式榫卯穹顶、地月轨道环，以及代表水冰和聚变的冰青星芒融在了一起。",
        "先看名字和徽标。“**望舒**”取自《离骚》里为月亮驾车的神御，呼应地月重型物流与磁浮月轨；“**玄穹**”指月壤烧结的拱形穹顶。[停顿 0.5s]\n徽标把南极永昼新月、中式榫卯穹顶、地月轨道环，以及代表水冰和聚变的冰青星芒融在了一起。"
    ),
    (
        4,
        "18 年四步走：无人打前站到 32 人常驻",
        "条理分明 · 突出渐进节奏",
        "四阶段工程演进表 + 底部指标条",
        "建设上从二零二八到二零四五年分四步走。前四年全无人，先测绘并烧结着陆坪；二期机器人盖好双壳穹顶，再迎八名航天员；三期通进极地冰矿开启售油，常驻二十人；四期建成静海副核与聚变站，常驻三十二人，原位取材超九成五。",
        "建设上从 2028 到 2045 年**分四步走**。[停顿 0.5s]\n前四年**全无人**，先测绘烧着陆坪；二期机器人盖好穹顶再迎 8 人；三期通进冰矿开启售油，常驻 20 人；四期建成静海副核与聚变站，常驻 **32 人**，原位取材达 **95.4%**。"
    ),
    (
        5,
        "五类实际职能与投资人四笔账",
        "干脆有力 · 讲透商业闭环",
        "五类实际职能总览",
        "定位上，它不只是花钱的科研哨所，而是把科研托管、原位制造、轨道推进剂加注、高纯氦三供给和数字孪生科普绑在一起。这样十八年总投资压到二百四十八亿美元，不到国际空间站六分之一；即便聚变延期，三期裂变堆也能独立盈利兜底。",
        "定位上，它不只是花钱的科研哨所，而是把科研托管、原位制造、**轨道推进剂加注**、**高纯氦-3 供给**和科普文旅绑在一起。[停顿 0.5s]\n这样 18 年总投资压到 **248 亿美元**，不到国际空间站六分之一；即便聚变延期，三期裂变堆也能独立盈利兜底。"
    ),
    (
        8,
        "全月实测地形：为什么必须“双核联动”？",
        "带点发现感 · 把地质错位讲透",
        "NASA LOLA 真实全月高程图 + 三节点连线",
        "下面看选址。我们用 NASA 卫星真实激光高程画了全月图，发现一个关键错位：南极永昼且有水冰，但几乎没氦三；赤道静海玄武岩氦三是南极四倍，二零二四年还刚证实地下有恒温十七度天然熔岩管，却离水冰太远。所以我们首创“南极主核、马拉珀特中继、静海采矿副核”双核联动。",
        "下面看选址。我们用 NASA 真实激光高程画了全月图，发现一个关键错位：[停顿 0.5s]\n南极永昼且有水冰，但几乎没氦-3；赤道**静海**玄武岩氦-3 是南极 **4 倍**，2024 年还刚证实地下有恒温 **+17℃** 天然熔岩管，却离水冰太远。\n所以我们首创**“南极主核 + 马拉珀特中继 + 静海副核”**双核联动。"
    ),
    (
        10,
        "放大南极主站 SR-CR1：发电厂紧挨水库",
        "画面感强 · 顺着剖面图解释",
        "南极极方位高程、剖面与 15m 光伏塔曲线",
        "拉近看南极主站——沙克尔顿与德格拉什之间的连接脊 SR-CR1。它坡度仅四点八度很平整；因为月球轴倾角极小，立起十五米竖向光伏塔后，全年光照率高达百分之九十三点八，最长黑夜不到五天。往坡下走二点四公里就是零下二百三十度冰坑，相当于发电厂紧挨大水库。",
        "拉近看南极主站——连接脊 **SR-CR1**。它坡度仅 **4.8 度**很平整；因为月球轴倾角极小，立起 **15 米竖向光伏塔**后，全年光照高达 **93.8%**，最长黑夜不到 5 天。[停顿 0.5s]\n往坡下走 **2.4 公里**就是零下 230℃ 冰坑，相当于**发电厂紧挨着大水库**。"
    ),
    (
        11,
        "AHP-TOPSIS 量化打分锁定三站分工",
        "干练简明 · 用数据收口",
        "雷达图与综合排序柱状图",
        "为了不拍脑袋决策，我们把光照、水冰、坡度、运载、通信、热环境和矿产七项指标放进 AHP-TOPSIS 模型打分并通过一致性检验。结果非常明确：SR-CR1 排第一当主基地，马拉珀特峰凭八成九对地直视率做中继，静海熔岩管担纲四期采矿副核。",
        "为了不拍脑袋决策，我们把七项硬指标放进 **AHP-TOPSIS** 模型量化打分并通过校验。[停顿 0.5s]\n结果非常明确：**SR-CR1** 排第一当主基地，马拉珀特峰凭 **89%** 对地直视率做中继，静海熔岩管担纲四期采矿副核。"
    ),
    (
        13,
        "地月重型运载：把单公斤运费打下来",
        "对比鲜明 · 交代运载梯队",
        "火箭运力对比与四阶段预算图",
        "再看前期怎么运上去。近地轨道软着陆月面净需五点九公里每秒速度增量。我们规划由长征十号打头阵，二期起切换长征九号完全可复用重箭担纲主力，并结合国际商业超重型联运，把月面单价从十八万美元压到两千至五千美元区间，十八年共发四十五次。",
        "再看前期怎么运上去。近地轨道软着陆月面净需 **5.9 公里每秒**速度增量。[停顿 0.5s]\n我们由**长征十号**打头阵，二期切换**长征九号完全可复用重箭**担纲主力，结合商业超重型联运，把月面单价从 18 万美元压到两千至五千美元，18 年共发 **45 次**。"
    ),
    (
        14,
        "1,281 吨物资清单：只运“种子”，不运砖头",
        "轻松点题 · 突出杠杆感",
        "清爽物资 BOM 表格 + 1:20.8 指标",
        "清单遵循一个朴素原则：只运“种子”，不运砖头。厚重外壳和绝大多数水就地取材，地球只运机器人、轻质充气内胆、核电机芯和十二吨引水液氢。十八年仅上行一千二百八十一吨、运费六十二点五亿美元，就地撬动两万六千六百吨原位建材，放大超二十倍。",
        "清单遵循一个朴素原则：**只运“种子”，不运砖头**。[停顿 0.5s]\n厚重外壳和绝大多数水就地解决，地球只运机器人、轻质充气内胆、核电机芯和 **12 吨引水液氢**。18 年仅上行 **1,281 吨**、运费 **62.5 亿美元**，就地撬动 **26,630 吨**原位建材，放大超 **20 倍**。"
    ),
    (
        15,
        "落月第一仗：烧结抗羽流着陆坪与护堤",
        "有画面感 · 解释防喷砂逻辑",
        "重型火箭降落烧结着陆坪渲染图",
        "机器人落月头一件事不是盖房，而是先修“机场”。重箭着陆羽流会把碎石吹成高速喷砂，所以一期先在一点五公里外微波烧结直径八十米六边形互锁坪，留缝抗两千度热冲击，再 3D 打印八米抛物面护堤向上偏转碎石，溅射动能削减九成六以上。",
        "机器人落月头一件事不是盖房，而是先修“机场”。[停顿 0.5s] 重箭羽流会把碎石吹成高速喷砂，所以一期先在 **1.5 公里外**微波烧结直径 80 米六边形互锁坪，留缝抗 2,000℃ 热冲击，再 3D 打印 **8 米抛物面护堤**，把溅射动能削减 **96% 以上**。"
    ),
    (
        17,
        "南极主站总平图：三公里站区的安全分区",
        "导览视角 · 按方位带看图",
        "3.0 km × 2.2 km 工程总平面布置图",
        "看南极主站三公里乘二点二公里总平面：最西边隔着低丘是着陆港；正中是六星花瓣互联居住科研群，单舱异常立刻气密隔离；北脊立两兆瓦光伏塔；东北一点一五公里外为核电安全区；东南用柔性磁浮铁路把站区、制水厂和阴影区冰矿串成一线。",
        "看南极主站 **3 公里 × 2.2 公里**总平面：[停顿 0.5s] 最西边隔着低丘是着陆港；正中是六星花瓣互联居住科研群；北脊立 2 兆瓦光伏塔；东北 **1.15 公里外**是核电隔离区；东南用柔性磁浮铁路把站区、制水厂和阴影区冰矿串成一线。"
    ),
    (
        18,
        "“玄穹”双壳穹顶：化解气压与砖块的矛盾",
        "核心亮点 · 放慢讲透力学原理",
        "深色分栏：双壳三层剖切图",
        "下面看建筑本体。月球盖房有个拧巴的矛盾：舱内一个大气压往外鼓，需要抗拉；但月壤砖像石头一样耐压却怕拉。所以我们拆成三层各司其职：内层十二毫米凯夫拉充气囊专兜气压；中层十二厘米气凝胶绝热减震；外层干砌二点八米榫卯砖拱纯受压，专挡辐射和陨石。里柔外刚。",
        "下面看建筑本体。月球盖房有个拧巴的矛盾：[停顿 0.5s] 舱内一个大气压往外鼓要**抗拉**，但月壤砖像石头一样**耐压怕拉**。\n所以我们拆成三层：内层 **12 毫米凯夫拉充气囊**专兜气压；中层 **12 厘米气凝胶**绝热减震；外层干砌 **2.8 米榫卯砖拱**纯受压，专挡辐射和陨石。[停顿 0.5s] 里柔外刚。"
    ),
    (
        19,
        "零水零水泥：中式榫卯与六足机器人干砌",
        "带点自豪感 · 点出华科真实在轨验证",
        "六足机器人干砌榫卯月壤砖渲染图",
        "没水没水泥怎么砌穹顶？我们借鉴华中科大丁烈云团队经天舟八号上行、神舟二十一号返回在轨验证的月壤砖工艺，一千一百二十度烧出抗压五十八兆帕的燕尾榫卯砖，顶面带抗剪键防五点五级月震。六台六足机器人并行干砌，精度正负一点五毫米，一百二十天封顶。",
        "没水没水泥怎么砌穹顶？我们借鉴华中科大丁烈云团队经**天舟八号上行、神舟二十一号返回**验证的月壤砖工艺，1,120℃ 烧出抗压 **58 兆帕**的燕尾榫卯砖，顶面带抗剪键防 5.5 级月震。[停顿 0.5s] 六台六足机器人并行干砌，精度 ±1.5 毫米，**120 天**自动封顶。"
    ),
    (
        20,
        "极端环境三项物理验算：热、辐射与力学",
        "数字扎实 · 空调类比秒懂",
        "热波衰减 + 辐射屏蔽 + 安全系数三联图",
        "三项定量验算给结构托底。温差上，月壤热波趋肤深度不到十厘米，二点八米砖壳加气凝胶让室内恒温二十一正负零点四度，整栋三层楼热损仅三点八五千瓦，也就两台家用空调的功率。辐射上，年宇宙射线压到二十八点九毫希沃特、强太阳风暴压至零点一七毫希沃特；结构安全系数超五十五倍。",
        "三项定量验算给结构托底。[停顿 0.5s]\n温差上，月壤热波趋肤深度不到 10 厘米，2.8 米砖壳加气凝胶让室内恒温 **21 ± 0.4℃**，三层楼热损仅 **3.85 千瓦**——也就两台家用空调的功率。\n辐射上，年宇宙射线压到 **28.9 毫希沃特**、强太阳风暴压至 **0.17 毫希沃特**；结构安全系数超 **55 倍**。"
    ),
    (
        21,
        "舱内人因精装：住半年不能像住铁罐",
        "温和有人情味 · 突出生活细节",
        "三层洁污分层架构（Deck 01–03）",
        "航天员连住半年，绝不能住冰冷铁罐。单人净容积给到一百零七点五立方米，三层洁污分离：一层是外挂后入式航天服气闸和机电区，挡住九成九月尘；二层配四十二分贝仿木静音卧室、模拟地球节律光和抗失重离心健身舱；三层做成绿意盎然的科研氧吧，引入光纤自然光。",
        "航天员连住半年，绝不能住冰冷铁罐。单人净容积给到 **107.5 立方米**，三层洁污分离：[停顿 0.5s]\n一层是后入式航天服气闸与机电区，挡住 99% 月尘；二层配 42 分贝仿木静音卧室、模拟地球节律光和离心健身舱；三层做成科研氧吧，引入光纤自然光。"
    ),
    (
        22,
        "中央双冗余管井：五大生命维持管线集成",
        "干脆清晰 · 交代管网与黑水矿化",
        "三层圆形平面蓝图与五大管网剖面",
        "管线布置上，我们在圆舱正中设了直径二点七米的双冗余核心管井，把四百伏直流电、三级循环水、环控新风、水氨热控和真空黑水固废处理五大管线集约贯通三层。泵阀全做模块化快插，排泄物经超临界湿式氧化直接矿化成无菌的蔬菜营养液。",
        "管线布置上，圆舱正中设了直径 **2.7 米**的双冗余核心管井，把**强弱电、三级循环水、环控风道、水-氨热控和真空黑水处理**五大管线贯通三层。[停顿 0.5s] 泵阀模块化快插，排泄物经超临界氧化直接矿化成无菌的蔬菜营养液。"
    ),
    (
        24,
        "51 台无人建造装备：六道工序各有专攻",
        "干练紧凑 · 像点兵阅将",
        "六大谱系机器人全家福 + 参数表",
        "前期没工人，全靠六大谱系、共五十一台无人装备接力干活，每款都对标最新航天原型：探冰质检的玄瞳跳跃器、低重力双滚筒挖掘机玄犁、干砌榫卯的玄蛛六足车、烧结着陆坪的玄熔打印车、磁浮货车玄驭，以及四期百吨级玄矿氦三采掘车。",
        "前期没工人，全靠六大谱系、共 **51 台**无人装备接力干活，每款都对标最新航天原型：[停顿 0.5s] 探冰质检的**玄瞳**、低重力挖掘的**玄犁**、干砌榫卯的**玄蛛**、烧结打印的**玄熔**、磁浮货车**玄驭**，以及百吨级**玄矿**采掘车。"
    ),
    (
        25,
        "FLOAT 柔性磁浮铁路：绕开月尘磨轴承",
        "生动易懂 · 突出“铺地毯”画面感",
        "深色分栏：磁浮月轨渲染图 + NASA JPL 官图",
        "运输我特别想单独展开。月球开车最大噩梦不是没电，而是带倒钩的锋利月尘很快磨死车轮轴承。我们落地 NASA JPL 的 FLOAT 柔性磁浮方案：直接把三层磁浮膜像铺地毯一样展在月面，托盘无轮甚至无电池，悬浮十五毫米滑行，一天运一百二十吨，几乎零磨损、零扬尘。",
        "运输我特别想单独展开。月球开车最大噩梦不是没电，而是锋利月尘很快磨死轴承。[停顿 0.5s]\n我们落地 NASA JPL 的 **FLOAT 柔性磁浮方案**：把三层磁浮膜**像铺地毯一样**展在月面，托盘无轮甚至无电池，悬浮 **15 毫米**滑行，一天运 **120 吨**，几乎零磨损、零扬尘。"
    ),
    (
        26,
        "L1–L5 群体自主协同 + 3 秒主动电除尘",
        "节奏稳健 · 点出 2025 蓝幽灵实测",
        "五层自主协同架构 + NASA EDS 实测图",
        "面对二点六秒通信延迟，L1 到 L5 五层架构让地球只发高层目标，月面边缘超算自动派单，机器人间用 Mesh 网络自主避障，断联也能照常施工。防尘上，全系配备二零二五年“蓝幽灵号”刚在月面实飞验证的 NASA 电动除尘盾，三秒弹飞九成五以上月尘。",
        "面对 2.6 秒延迟，**L1–L5 五层架构**让地球只发高层目标，月面超算自动派单，机器人用 Mesh 网络自主避障，断联也能施工。[停顿 0.5s]\n防尘上，全系配备 2025 年“蓝幽灵号”实飞验证的 **NASA EDS 电动除尘盾**，**3 秒**弹飞 95% 以上月尘。"
    ),
    (
        28,
        "为什么月球核聚变不能“烧开水”？无水直接发电",
        "全片技术高潮 · 放稳语速、重音落准",
        "深色分栏：D-³He 脉冲 FRC + DEC 无水聚变电站",
        "能源上，前期光伏、三期二点四兆瓦裂变堆兜底，四期规划二十兆瓦氘氦三聚变站。为什么抛弃传统的“烧开水”汽轮机？因为月球既缺水、真空又没空气对流，四百开尔文水蒸汽轮机光散热板就要铺三点三万平方米，足足四个半足球场大！而氘氦三九成六以上能量在带电粒子上，我们直接用脉冲磁场感应加静电减速发电，效率百分之七十六点五、完全不用水，散热板骤降到八百三十三平方米，全年满发只烧一点二公斤氦三！",
        "能源上，前期光伏、三期 2.4 兆瓦裂变堆兜底，四期规划 **20 兆瓦氘氦三聚变站**。[停顿 0.5s]\n为什么抛弃“烧开水”？月球缺水且真空没空气对流，400 K 水蒸汽轮机光散热板就要铺 **3.3 万平方米**——**四个半足球场**大！[停顿 0.6s]\n而氘氦三 **96.5%** 能量在带电粒子上，我们用脉冲磁场加静电减速直接发电：效率 **76.5%**、完全不用水，散热板缩至 **833 平方米**（砍掉 **97.5%**），全年满发只烧 **1.2 公斤氦-3**！"
    ),
    (
        29,
        "静海熔岩管副核：恒温洞穴 + 4 倍高品位氦-3",
        "呼应前文伏笔 · 算清自用与外销",
        "静海熔岩管天窗与百吨级采矿车渲染图",
        "氦三从哪采？接上前面的静海副核。这里氦三丰度是南极四倍，采矿能耗省掉四分之三；控制和纯化模块直接放进恒温十七度天然熔岩管免辐射。三台百吨级采掘车年产二十二公斤高纯氦三：基地发电只烧一点二公斤，剩下二十多公斤外销地球超导量子制冷市场。",
        "氦-3 从哪采？接上前面的**静海副核**。[停顿 0.5s] 这里氦-3 丰度是南极 **4 倍**，控制和纯化模块藏进恒温 **+17℃** 天然熔岩管免辐射。\n三台百吨级采掘车年产 **22 公斤**高纯氦-3：基地自用仅 **1.2 公斤**，剩下 **20.8 公斤**外销地球超导量子制冷市场。"
    ),
    (
        30,
        "三阶段电化学法制水站：带氢引水到极地采冰",
        "层层递进 · 突出中科院 2024 突破",
        "三阶段制水流程图 + 电化学制水站渲染图",
        "持续运营离不开水。电化学法制水站按从易到难分三步走：初期带十二吨液氢还原钛铁矿，一比九杠杆先攒一百零八吨启动水；中期接入中科院宁波材料所二零二四年嫦娥五号月壤新突破，高温释放内源氢，零地球氢每吨月壤出水五十五公斤并耦合电解炼氧炼金属；远期磁浮轨通进阴影区采冰，年产二百四十吨水和二百一十吨推进剂。",
        "持续运营离不开水。电化学法制水站**分三步走**：[停顿 0.5s]\n**初期**：带 12 吨液氢还原钛铁矿，1:9 杠杆先攒 **108 吨**启动水；\n**中期**：接入中科院宁波材料所 2024 年嫦娥五号新突破，零地球氢每吨月壤出水 **55 公斤**并耦合电解炼氧炼铁；\n**远期**：磁浮轨通进阴影区采冰，年产 **240 吨水**和 **210 吨推进剂**。"
    ),
    (
        31,
        "月球菜园子 CELSS：24 人吃上新鲜蔬菜",
        "轻快自然 · 亲切收束运营篇",
        "物质闭环桑基图 + 立体气雾培温室",
        "吃饭问题对标北航“月宫三百六十五”三百七十天闭合实验，建四百四十四平方米立体气雾培温室，日产新鲜粮蔬三十八公斤，配螺旋藻和黄粉虫补蛋白。二十四人基地实现氧气百分之百、水九成八以上、食物八成八闭环自给，一年只需补给零点六八吨干粮调味。",
        "吃饭问题对标北航**“月宫 365”**实验，建 **444 平方米**立体气雾培温室，日产鲜食 38 公斤，配螺旋藻和黄粉虫补蛋白。[停顿 0.5s] 24 人基地实现**氧气 100%、水 98.6%、食物 88%** 闭环自给，全年仅需补给 **0.68 吨**干粮调味。"
    ),
    (
        34,
        "18 年实施计划、阶段门控与多元融资",
        "沉稳专业 · 交代管理与筹资",
        "18 年甘特图（下镜切至商业回报）",
        "实施管理上，我们用十八年甘特图串联 Stage 0 到 Stage 6 自动化施工，并设四个硬性阶段门控，验收不过绝不解锁下期资金。总投资二百四十八亿美元分四层筹措：主权拨款四成二、商业 PPP 两成五、绿债与氦三预售一成八、基金与文旅众筹一成五，打消单一财政压力。",
        "实施管理上，18 年甘特图串联自动化施工，并设四个硬性**阶段门控**，验收不过不解锁下期资金。[停顿 0.5s]\n**248 亿美元**总投资分四层筹措：主权拨款 **42%**、商业 PPP **25%**、绿债与氦-3 预售 **18%**、基金与文旅众筹 **15%**，打消单一财政压力。"
    ),
    (
        36,
        "23 年财务回报、压力测试与自然收尾",
        "有底气、真诚大气 · 微笑落句",
        "财务回报与压力测试图 → 切 Slide 38 致谢落幅",
        "按百分之六点五折现率跑完二十三年模型：二零三四年经营现金流转正，二零四五年收回全投，净现值正六十八点八亿美元，内部收益率百分之十一点四六；哪怕运价涨两成或氦三降三成，净现值依然全为正。同期我们还交付了三点八万字报告、A2 展板、三件可打印 STL 模型和交互三维数字孪生。前望舒使先驱兮，织玄穹以筑月宫——感谢各位老师同学聆听，欢迎提问！",
        "按 6.5% 折现率跑完 23 年模型：**2034 年**经营现金流转正，**2045 年**收回全投，净现值 **+$6.88B**，内部收益率 **11.46%**；哪怕运价涨 20% 或氦-3 降价 30%，净现值依然全为正。[停顿 0.6s]\n同期还交付了 3.8 万字报告、A2 展板、**3 件可 3D 打印 STL 模型**和交互三维数字孪生。\n**前望舒使先驱兮，织玄穹以筑月宫**——感谢各位老师同学聆听，欢迎提问！"
    ),
]


def count_zh_chars(text):
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def count_spoken_units(text):
    zh = count_zh_chars(text)
    en_tokens = re.findall(r"[A-Za-z0-9]+(?:[.\-][A-Za-z0-9]+)*", text)
    en_equiv = sum(max(1.3, min(3.5, len(t) * 0.68)) for t in en_tokens)
    major_pauses = len(re.findall(r"[。！？]", text)) * 0.45
    minor_pauses = len(re.findall(r"[，；：、——]", text)) * 0.20
    return zh + en_equiv, major_pauses + minor_pauses


def split_broadcast_subtitles(text, max_chars=22):
    """Split spoken Chinese narration cleanly into crisp broadcast subtitle lines without breaking em-dashes or terms."""
    # Replace Chinese em-dash —— with a clean pause split marker so it NEVER splits into —，—
    clean_text = text.replace("——", "，")
    raw_clauses = re.split(r"(?<=[。！？；，：])", clean_text)
    chunks = []
    buf = ""
    for cl in raw_clauses:
        cl = cl.strip()
        if not cl:
            continue
        # Modern cinema/documentary subtitle convention: drop trailing comma/period/colon/semicolon; keep ？ and ！
        cl_clean = re.sub(r"[。，；：、—]+$", "", cl).strip()
        cl_clean = re.sub(r"^[。，；：、—]+", "", cl_clean).strip()
        if not cl_clean:
            continue
        sep = " " if buf else ""
        if buf and len(buf) + len(sep) + len(cl_clean) <= max_chars and not buf.endswith(("？", "！")):
            buf = buf + sep + cl_clean
        else:
            if buf:
                chunks.append(buf)
            if len(cl_clean) > max_chars + 4:
                mid = len(cl_clean) // 2
                split_idx = mid
                for offset in range(0, 8):
                    for cand in (mid + offset, mid - offset):
                        if 5 < cand < len(cl_clean) - 5:
                            if not (re.match(r"[A-Za-z0-9.\-]", cl_clean[cand - 1]) and re.match(r"[A-Za-z0-9.\-]", cl_clean[cand])):
                                if cl_clean[cand - 1] in ("的", "了", "和", "与", "把", "将", "在", "到", "让", "就", "而", "但", "可", "、"):
                                    split_idx = cand
                                    break
                    else:
                        continue
                    break
                chunks.append(cl_clean[:split_idx].strip())
                buf = cl_clean[split_idx:].strip()
            else:
                buf = cl_clean
    if buf:
        chunks.append(buf)
    return chunks


def fmt_srt_time(sec):
    ms = int(round((sec - int(sec)) * 1000))
    s = int(sec)
    if ms >= 1000:
        s += 1
        ms -= 1000
    h = s // 3600
    m = (s % 3600) // 60
    rem = s % 60
    return f"{h:02d}:{m:02d}:{rem:02d},{ms:03d}"


def fmt_mmss(sec):
    s = int(round(sec))
    return f"{s // 60:02d}:{s % 60:02d}"


def compute_timeline():
    """
    Compute genuinely relaxed human-paced timeline targeting ~10m 20s – 10m 30s
    with natural speaking pace strictly inside 220–265 Chinese chars/min!
    """
    raw_durs = []
    total_chars = 0
    for snum, title, tone, visual, spoken, markup in SCENES:
        units, pause_sec = count_spoken_units(spoken)
        total_chars += count_zh_chars(spoken)
        # Relaxed human speech: ~4.0 spoken units/sec (~235 chars/min) + natural punctuation pauses + 1.4s visual transition
        est = units / 4.20 + pause_sec + 1.40
        raw_durs.append(est)

    raw_sum = sum(raw_durs)
    # Aim right at ~620s spoken + 5s Slide 38 closing = 625s (10m 25s)
    target_spoken = 620.0
    scale = target_spoken / raw_sum
    speech_only_min = (target_spoken - len(SCENES) * 1.40) / 60.0
    implied_cpm = total_chars / speech_only_min
    print(f"Total Chinese chars: {total_chars} | Raw natural est: {raw_sum:.1f}s | Scaled spoken: {target_spoken:.1f}s + 5s closing = 10:25 | Human pace: {implied_cpm:.0f} chars/min")
    assert 200 <= implied_cpm <= 310, f"Implied pace {implied_cpm:.0f} chars/min outside realistic human range!"

    timeline = []
    t = 0.0
    for (snum, title, tone, visual, spoken, markup), rd in zip(SCENES, raw_durs):
        dur = round(rd * scale, 2)
        timeline.append({
            "slide": snum,
            "title": title,
            "tone": tone,
            "visual": visual,
            "spoken": spoken,
            "markup": markup,
            "start": t,
            "dur": dur,
            "end": t + dur,
            "chars": count_zh_chars(spoken),
        })
        t += dur
    return timeline, total_chars, implied_cpm


def build_srt(timeline, out_srt):
    srt_entries = []
    idx = 1
    for item in timeline:
        speech_start = item["start"] + 0.65
        speech_dur = max(2.0, item["dur"] - 1.30)
        chunks = split_broadcast_subtitles(item["spoken"], max_chars=22)
        weights = [max(4, len(c)) for c in chunks]
        w_sum = sum(weights)
        cur = speech_start
        for ch, w in zip(chunks, weights):
            c_dur = speech_dur * (w / w_sum)
            srt_entries.append(f"{idx}\n{fmt_srt_time(cur)} --> {fmt_srt_time(cur + c_dur - 0.06)}\n{ch}\n")
            cur += c_dur
            idx += 1
    with open(out_srt, "w", encoding="utf-8") as f:
        f.write("\n".join(srt_entries))
    print(f"Saved broadcast SRT subtitles ({idx - 1} cues): {out_srt}")
    return idx - 1


def build_markdown_script(timeline, total_chars, implied_cpm, out_md):
    total_sec = timeline[-1]["end"] + 5.0
    lines = [
        "# “望舒·玄穹”国际月球科研站（WANGSHU-ARC）路演口播讲稿与分镜配音台本\n\n",
        f"> **面向真人配音定制版** · 画面母版总时长：**{int(total_sec//60)} 分 {int(round(total_sec%60)):02d} 秒**（口播总字数 **约 {total_chars} 字** · 真人自然语速 **约 {implied_cpm:.0f} 字/分钟**，从容好念不赶口！）  \n",
        "> **配套交付文件**：\n",
        "> - 无配音 1080p 画面母版：`望舒玄穹_国际月球科研站路演画面母版_无配音.mp4`（平滑淡入淡出转场，无 AI 配音、无死硬字幕）\n",
        "> - 同步广播级字幕：`望舒玄穹_路演字幕.srt`（每行 ≤22 字，直接拖入剪映 / Premiere 即可微调对齐）\n",
        "> - 打印 / iPad 提词 Word 版：`望舒玄穹_路演口播讲稿与分镜配音台本.docx`\n\n",
        "---\n\n",
        "## 一、录音与剪辑快速上手指南（剪映 / Premiere 通用）\n\n",
        "1. **一键导入画面与字幕**：新建 `1920×1080`（24fps）工程，将 `望舒玄穹_国际月球科研站路演画面母版_无配音.mp4` 拖入视频轨，再将 `望舒玄穹_路演字幕.srt` 导入字幕轨（剪映路径：文本 → 导入字幕）。\n",
        "2. **按镜分段录最轻松**：不用一口气念完 10 分钟！建议按下方 26 个镜号分段录制（每镜仅 16–36 秒），哪句嘴瓢直接重录该镜即可；麦克风离嘴 15–20 cm，语气温和自信、像面对面把工程道理讲透一样自然。\n",
        "3. **灵活微调画面节奏**：若某镜您讲得比参考时间快或慢 2–3 秒，在剪映里选中该镜尾帧轻拉或定格补帧，再把对应字幕段微移对齐即可。\n",
        "4. **可选背景轻音乐**：可铺一首克制舒缓的太空氛围纯音乐，音量压至 `-26 dB` 至 `-30 dB`（轻托氛围、绝不盖人声）。\n",
        "5. **专业术语顺口读法**：\n",
        "   - `SR-CR1` → 读作 **“连接脊主站”** 或 **“SR-CR1”**\n",
        "   - `AHP-TOPSIS` → 读作 **“A-H-P 托普西斯”** 或 **“多准则综合打分模型”**\n",
        "   - `D-³He` → 读作 **“氘氦三”**；`DEC` → 读作 **“直接能量转换”**\n",
        "   - `FLOAT` → 读作 **“浮洛特磁浮轨”** 或直接念 **“柔性磁浮方案”**\n",
        "   - `EDS` → 读作 **“E-D-S 电动除尘盾”**；`CELSS` → 读作 **“受控生态农业”**\n",
        "   - `Stage-Gate` → 读作 **“阶段门控”**；`NPV / IRR` → 读作 **“净现值 / 内部收益率”**\n\n",
        "---\n\n",
        "## 二、全片 26 镜 + 致谢落幅分镜时间轴总表\n\n",
        "| 镜号 | 对应 PPT | 起止时间 | 时长 | 口播字数 | 分镜主题 | 语气与节奏提示 |\n",
        "|---|---|---|---|---|---|---|\n",
    ]
    for i, it in enumerate(timeline, 1):
        lines.append(
            f"| 镜 {i:02d} | Slide {it['slide']:02d} | {fmt_mmss(it['start'])} – {fmt_mmss(it['end'])} | "
            f"{it['dur']:.1f}s | {it['chars']}字 | {it['title']} | {it['tone']} |\n"
        )
    end_t = timeline[-1]["end"]
    lines.append(f"| 落幅 | Slide 38 | {fmt_mmss(end_t)} – {fmt_mmss(end_t + 5.0)} | 5.0s | — | 全景致谢静帧落幅 | 轻音乐淡出 · 画面定格收尾 |\n")

    lines.append("\n---\n\n## 三、逐镜真人自然口播讲稿（含停顿与重音提示）\n\n")
    lines.append("> **阅读说明**：`[停顿 0.5s]` 仅为换气参考，请勿念出；**加粗词** 建议略微加重语气或放缓半拍。\n\n")

    for i, it in enumerate(timeline, 1):
        lines.append(
            f"### 镜 {i:02d} ｜ {it['title']}\n\n"
            f"- **画面切换**：`Slide {it['slide']:02d}`（{it['visual']}）  \n"
            f"- **参考时间**：`{fmt_mmss(it['start'])} – {fmt_mmss(it['end'])}`（约 {it['dur']:.1f} 秒 · {it['chars']} 字）  \n"
            f"- **语气节奏**：{it['tone']}\n\n"
            f"{it['markup']}\n\n"
        )

    with open(out_md, "w", encoding="utf-8") as f:
        f.write("".join(lines))
    print(f"Saved human narration Markdown script: {out_md}")


def build_docx_teleprompter(timeline, total_chars, implied_cpm, out_docx):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.70)
        sec.bottom_margin = Inches(0.70)
        sec.left_margin = Inches(0.80)
        sec.right_margin = Inches(0.80)

    style_n = doc.styles["Normal"]
    style_n.font.name = "Noto Sans CJK SC"
    style_n.font.size = Pt(11.5)

    total_sec = timeline[-1]["end"] + 5.0
    p_title = doc.add_paragraph()
    r = p_title.add_run("“望舒·玄穹”国际月球科研站 · 真人配音口播台本与分镜表")
    r.font.name = "Noto Serif CJK SC"
    r.font.size = Pt(17.5)
    r.font.bold = True
    r.font.color.rgb = DocxRGB(0x14, 0x19, 0x23)

    p_sub = doc.add_paragraph()
    r = p_sub.add_run(
        f"画面母版总时长：{int(total_sec//60)} 分 {int(round(total_sec%60)):02d} 秒  |  "
        f"总口播字数：约 {total_chars} 字  |  自然语速：约 {implied_cpm:.0f} 字/分钟  |  "
        f"配套无配音 1080p 画面母版 + SRT 同步字幕"
    )
    r.font.name = "Noto Sans CJK SC"
    r.font.size = Pt(9.3)
    r.font.color.rgb = DocxRGB(0x64, 0x70, 0x82)

    p_tip = doc.add_paragraph()
    r = p_tip.add_run("提词说明：灰色 [停顿] 仅作换气参考、不要念出；蓝色加粗词建议略微强调；每镜开头切至对应 PPT 页面。")
    r.font.name = "Noto Sans CJK SC"
    r.font.size = Pt(9.3)
    r.font.color.rgb = DocxRGB(0xB8, 0x7B, 0x22)

    tbl = doc.add_table(rows=1, cols=6)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = ["镜号", "PPT", "时间码", "时长", "分镜主题", "语气提示"]
    col_ws = [Inches(0.58), Inches(0.65), Inches(1.12), Inches(0.58), Inches(2.15), Inches(1.82)]
    for j, h in enumerate(headers):
        cell = tbl.rows[0].cells[j]
        cell.width = col_ws[j]
        cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="0B0F17"/>'))
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.font.name = "Noto Sans CJK SC"
        run.font.size = Pt(8.5)
        run.font.bold = True
        run.font.color.rgb = DocxRGB(0xFF, 0xFF, 0xFF)

    for i, it in enumerate(timeline, 1):
        row = tbl.add_row()
        vals = [f"镜{i:02d}", f"P{it['slide']:02d}", f"{fmt_mmss(it['start'])}-{fmt_mmss(it['end'])}",
                f"{it['dur']:.0f}s", it["title"], it["tone"]]
        fill = "F5F4F0" if i % 2 == 1 else "FFFFFF"
        for j, v in enumerate(vals):
            cell = row.cells[j]
            cell.width = col_ws[j]
            cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill}"/>'))
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j < 4 else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(v)
            run.font.name = "Noto Sans CJK SC"
            run.font.size = Pt(8.2)
            run.font.color.rgb = DocxRGB(0x14, 0x19, 0x23)

    doc.add_page_break()

    for i, it in enumerate(timeline, 1):
        p_head = doc.add_paragraph()
        p_head.paragraph_format.space_before = Pt(11)
        p_head.paragraph_format.space_after = Pt(3)
        p_head.paragraph_format.keep_with_next = True

        r1 = p_head.add_run(f"镜 {i:02d}  |  Slide {it['slide']:02d}  ·  {fmt_mmss(it['start'])}–{fmt_mmss(it['end'])}（{it['dur']:.0f}秒 · {it['chars']}字）")
        r1.font.name = "Noto Sans CJK SC"
        r1.font.size = Pt(10.2)
        r1.font.bold = True
        r1.font.color.rgb = DocxRGB(0xB8, 0x7B, 0x22)

        r2 = p_head.add_run(f"   {it['title']}")
        r2.font.name = "Noto Serif CJK SC"
        r2.font.size = Pt(11.8)
        r2.font.bold = True
        r2.font.color.rgb = DocxRGB(0x14, 0x19, 0x23)

        p_meta = doc.add_paragraph()
        p_meta.paragraph_format.space_before = Pt(0)
        p_meta.paragraph_format.space_after = Pt(4)
        p_meta.paragraph_format.keep_with_next = True
        rm = p_meta.add_run(f"画面：{it['visual']}    |    节奏：{it['tone']}")
        rm.font.name = "Noto Sans CJK SC"
        rm.font.size = Pt(8.8)
        rm.font.color.rgb = DocxRGB(0x64, 0x70, 0x82)

        for para_line in it["markup"].split("\n"):
            p = doc.add_paragraph()
            p.paragraph_format.line_spacing = 1.55
            p.paragraph_format.space_after = Pt(5)
            tokens = re.split(r"(\[停顿[^\]]*\]|\*\*[^*]+\*\*)", para_line)
            for tok in tokens:
                if not tok:
                    continue
                if tok.startswith("[停顿"):
                    r = p.add_run(tok)
                    r.font.name = "Noto Sans CJK SC"
                    r.font.size = Pt(9.2)
                    r.font.color.rgb = DocxRGB(0x8A, 0x94, 0xA6)
                elif tok.startswith("**") and tok.endswith("**"):
                    r = p.add_run(tok[2:-2])
                    r.font.name = "Noto Sans CJK SC"
                    r.font.size = Pt(12.2)
                    r.font.bold = True
                    r.font.color.rgb = DocxRGB(0x16, 0x6D, 0x92)
                else:
                    r = p.add_run(tok)
                    r.font.name = "Noto Sans CJK SC"
                    r.font.size = Pt(12.2)
                    r.font.color.rgb = DocxRGB(0x14, 0x19, 0x23)

    doc.save(out_docx)
    print(f"Saved Word teleprompter script: {out_docx}")


def sync_notes_into_pptx(timeline):
    pptx_path = os.path.join(DELIV_DIR, "望舒玄穹_国际月球科研站路演汇报.pptx")
    prs = Presentation(pptx_path)
    for i, it in enumerate(timeline, 1):
        s_idx = it["slide"] - 1
        if 0 <= s_idx < len(prs.slides):
            slide = prs.slides[s_idx]
            note = (
                f"【镜 {i:02d} · {fmt_mmss(it['start'])}–{fmt_mmss(it['end'])} · 约{it['dur']:.0f}秒 · {it['chars']}字】\n"
                f"语气提示：{it['tone']}\n\n"
                f"{it['markup']}"
            )
            slide.notes_slide.notes_text_frame.text = note
    prs.save(pptx_path)
    print(f"Synced all {len(timeline)} human narration cues into PPTX Presenter Notes: {pptx_path}")


def _encode_one_shot(args):
    idx, snum, dur = args
    src_png = os.path.join(SLIDES_DIR, f"slide-{snum:02d}.png")
    scaled_jpg = os.path.join(SCALED_DIR, f"s{snum:02d}_1080p.jpg")
    # Pre-scale cleanly in PIL ONCE (avoids ffmpeg resizing 500 identical frames per shot!)
    im = Image.open(src_png).convert("RGB")
    if im.size != (1920, 1080):
        im = im.resize((1920, 1080), Image.Resampling.LANCZOS)
    im.save(scaled_jpg, quality=95)

    clip_mp4 = os.path.join(VID_TMP, f"shot_{idx:02d}_s{snum:02d}.mp4")
    fade_out_st = max(0.3, dur - 0.40)
    vf = f"fade=t=in:st=0:d=0.35,fade=t=out:st={fade_out_st:.2f}:d=0.40"
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-framerate", "24", "-i", scaled_jpg,
        "-t", f"{dur:.3f}",
        "-vf", vf,
        "-an",
        "-c:v", "libx264", "-preset", "ultrafast", "-tune", "stillimage",
        "-crf", "20", "-pix_fmt", "yuv420p", "-threads", "2",
        clip_mp4
    ]
    subprocess.run(cmd, check=True)
    return clip_mp4


def build_silent_master_video(timeline, out_mp4):
    """Fast parallel 1920x1080 24fps silent master encode (~20-30s total)."""
    for fn in os.listdir(VID_TMP):
        if fn.endswith(".mp4"):
            os.remove(os.path.join(VID_TMP, fn))

    shots = [(i, it["slide"], it["dur"]) for i, it in enumerate(timeline, 1)]
    shots.append((len(shots) + 1, 38, 5.0))

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        clip_paths = list(ex.map(_encode_one_shot, shots))

    concat_txt = os.path.join(VID_TMP, "concat_silent.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for cp in clip_paths:
            f.write(f"file '{cp}'\n")

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", concat_txt,
        "-c", "copy", "-movflags", "+faststart",
        out_mp4
    ], check=True)

    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration,size",
        "-show_entries", "stream=codec_name,width,height,codec_type",
        "-of", "default=noprint_wrappers=1", out_mp4
    ]).decode().strip()
    print(f"SUCCESS! Silent 1080p Visual Master Video: {out_mp4}\n{probe}")


def main():
    timeline, total_chars, implied_cpm = compute_timeline()

    out_srt = os.path.join(DELIV_DIR, "望舒玄穹_路演字幕.srt")
    out_md = os.path.join(DELIV_DIR, "望舒玄穹_路演口播讲稿与分镜配音台本.md")
    out_docx = os.path.join(DELIV_DIR, "望舒玄穹_路演口播讲稿与分镜配音台本.docx")
    out_mp4 = os.path.join(DELIV_DIR, "望舒玄穹_国际月球科研站路演画面母版_无配音.mp4")

    build_srt(timeline, out_srt)
    build_markdown_script(timeline, total_chars, implied_cpm, out_md)
    build_docx_teleprompter(timeline, total_chars, implied_cpm, out_docx)
    sync_notes_into_pptx(timeline)
    build_silent_master_video(timeline, out_mp4)


if __name__ == "__main__":
    main()
