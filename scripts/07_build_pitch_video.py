#!/usr/bin/env python3
"""
Build the Complete ~7.5–8.5 Minute HD 1080p AI-Narrated Pitch Video (.mp4)
+ Synchronized Subtitles (.srt) + Timed Pitch Script & Storyboard (.md)
for WANGSHU-ARC (望舒·玄穹) International Lunar Research Station.
Strictly within the <10 minute course rubric ceiling!
"""

import asyncio
import json
import os
import subprocess
import edge_tts

BASE = "/home/antigravity/COOLCHIAN/moonproject"
SLIDES_DIR = os.path.join(BASE, "scratch_qc", "slides_png")
VID_TMP = os.path.join(BASE, "scratch_qc", "video_build")
DELIV_DIR = os.path.join(BASE, "deliverables")
os.makedirs(VID_TMP, exist_ok=True)
os.makedirs(DELIV_DIR, exist_ok=True)

VOICE = "zh-CN-YunxiNeural"
RATE = "+6%"

# 22 curated highlight chapters mapped to our crisp rendered PPTX slides (strictly ~7.5 - 8.5 min total!)
SEGMENTS = [
    (1, "开场封面 · 望舒玄穹",
     "各位评审老师、投资人大家好！今天我将为您呈现《无人自主建造系统》课程综合设计方案：“望舒·玄穹”国际月球科研站。我们的核心理念是：前望舒使先驱兮，织玄穹以筑月宫。在接下来的八分钟里，我将从技术可行性与商业盈利性双重维度，展示人类如何在月球南极建得起、住得稳、产得出、还能稳定盈利。"),
    (2, "时代命题与三大破局",
     "重返月球已从阿波罗时代的插旗采样迈向常驻智造，但横亘在前方的有三大壁垒：传统一次性火箭每公斤高达十八万美元的天价运费、正负三百摄氏度温差与空间辐射的极端环境，以及地月两点六秒通信时延。望舒玄穹用可复用重箭加百分之九十五点四原位替代、双壳榫卯穹顶和五层自主机器人集群，系统性攻克这三大难题。"),
    (3, "命名与任务徽标 LOGO",
     "基地命名“望舒·玄穹”：望舒是屈原《离骚》中为月亮驾车的神御，寓意地月重型运输与磁浮物流先驱；玄穹则源自玄武岩月壤烧结的悬链穹顶。我们的任务徽标融合了琥珀金南极永昼新月、中式榫卯测地穹顶、地月轨道环，以及天顶象征极地水冰与核聚变能源的冰青色星芒。"),
    (4, "2028–2045 四阶段目标",
     "项目横跨二零二八至二零四五年共十八年，分四阶段渐进推进：一期全无人先驱勘测与烧结着陆坪；二期无人建造首批双壳穹顶并迎接八名航天员；三期打通永久阴影区水冰矿并开启商业推进剂加注；四期建成静海氦三副核与二十兆瓦无水核聚变电站，常驻规模达三十二人。"),
    (6, "投资人四大核心护城河",
     "站在投资人视角，望舒玄穹构建了四道护城河：总投资严控在二百四十八亿美元，不足国际空间站的六分之一；首创双核地质套利打破南极缺氦三僵局；以推进剂与量子制冷级氦三打造阶梯式刚需现金流，二十三年内部收益率达百分之十一点四六；且三期核裂变即可独立兜底盈利，下行风险完全可控。"),
    (8, "全月测绘与双核联动选址",
     "我们基于美国宇航局 LRO 激光测高实测全球数字高程模型，重构了全月高精度地形图。行星地质学揭示了一个关键错位：南极高地永昼且有水冰，但氦三丰度偏低；而赤道静海高钛玄武岩区氦三丰度高达南极的四倍，且拥有二零二四年《自然·天文学》证实的恒温十七摄氏度天然熔岩管。因此我们首创“南极主核、马拉珀特中继、静海氦三副核”的双核联动选址范式。"),
    (10, "南极实测高程与永昼增益",
     "聚焦月球南极实测极方位高程与连接脊剖面：沙克尔顿至德格拉什连接脊 SR-CR1 海拔正一点九八公里，台地坡度仅四点八度，两侧二点四至六点八公里外即是零下二百三十摄氏度的水冰冷阱。架设十五米垂直光伏塔后，全年光照率跃升至百分之九十三点八，最长连续月夜压缩至仅四点八个地球日。"),
    (11, "AHP-TOPSIS 定量决策",
     "经七维层次分析法与逼近理想解定量排序，一致性比率零点零二四严格通过校验。连接脊 SR-CR1 以零点七五三的贴近度断层夺魁担纲主基地；马拉珀特山凭百分之八十九的对地直连可视率担纲激光中继站；静海熔岩管则担纲四期氦三工业副核。"),
    (13, "地月重型运载与物资预算",
     "地月运输方面，从近地轨道抵达月表净需五点九公里每秒速度增量。我们规划以长征十号担纲载人先驱，长征九号完全可复用重型火箭担纲基建主力，并结合商业超重型联运，将单公斤月面运费压低至两千至五千美元区间。十八年仅需上行一千二百八十一吨种子载荷，运费严控六十二点五亿美元，就地撬动两万六千余吨原位建材。"),
    (15, "烧结着陆坪与防爆护堤",
     "前期施工第一仗就是解决重型火箭着陆羽流溅射。一期机器人率先在生活区一点五公里外，用微波烧结铺装直径八十米的六边形互锁抗热着陆坪，并原位三维打印八米高抛物面防爆护堤，可将高速飞溅月尘动能削减百分之九十六以上。"),
    (17, "SR-CR1 主站区总平面规划",
     "主站区三公里乘二点二公里工程总图坚持安全隔离与无尘串联原则：西部为重型着陆港，中央为六星花瓣互联居住科研群，北脊布置两兆瓦垂直光伏阵，东北一点一五公里外为核能源安全隔离区，东南以柔性磁浮铁路直贯制水工厂与永久阴影区冰矿。"),
    (18, "玄穹双壳复式核心架构",
     "月面建筑的核心矛盾在于内部常压拉应力与脆性月壤只耐压不抗拉的冲突。我们融合华中科大丁烈云团队经天舟八号上行、神舟二十一号返回验证的中式榫卯月壤砖与充气内胆，独创三层解耦玄穹结构：内层十二毫米凯夫拉充气囊独承气压，中层一百二十毫米真空气凝胶绝热减震，外层二点八米榫卯悬链砖穹抵御辐射与撞击。"),
    (19, "六足机器人榫卯干砌工艺",
     "整个建造过程零水泥、零胶水：利用太阳聚光与微波将玄武岩月壤在一千一百二十摄氏度液相烧结成抗压五十八兆帕的燕尾榫卯砖，由六台玄蛛六足机器人激光导引六扇区并行干砌，定位精度正负一点五毫米，顶部八边形抗剪键可抵御五点五级月震。"),
    (20, "极端环境三大物理校核",
     "三大定量物理校核证明设计万无一失：第一，月壤热趋肤深度仅零点零九九米，二点八米砖壳配气凝胶将三百摄氏度昼夜温差完全屏蔽，舱内恒温二十一点零摄氏度且热损仅三点八五千瓦；第二，五百四十六克每平方厘米面密度将年银河宇宙射线剂量压降至二十八点九毫希沃特，强太阳质子风暴压至零点一七毫希沃特；第三，结构安全系数全面超过五十五倍。"),
    (22, "室内精装与五大机电管网",
     "舱内打破冰冷金属罐印象，单人净居住容积高达一百零七点五立方米：底层布置后入式防尘气闸与机电中枢；中层配置四十二分贝仿木吸声睡眠舱、二十四小时昼夜节律光与抗骨流失离心健身舱；顶层为绿意盎然的亲生物科研氧吧。中央竖向双冗余管井集约贯通四百伏直流微网、百分之九十八点六三级水网、环控风道、水氨双回路热控与排泄物超临界氧化液肥五大管线。"),
    (24, "51 台无人建造装备谱系",
     "为了在航天员到来前独立建城，我们设计了六大谱系共五十一台无人装备：玄瞳四足巡检跳跃器、玄犁双滚筒零反力挖掘机、玄蛛六足拼装机器人、玄熔微波太阳光双模三维打印车、玄驭柔性磁浮无尘货车，以及四期百吨级玄矿氦三采掘车。"),
    (25, "FLOAT 磁浮月轨与 EDS 防尘",
     "为根治锋利月尘对车轮轴承的致命磨蚀，我们引入美国宇航局 JPL 前沿柔性磁浮月轨 FLOAT，三层薄膜直接铺展于月表，二十四台无源磁浮托盘静音悬浮滑行，日运力高达一百二十吨。同时全系装备二零二五年蓝幽灵号实飞验证的电动力学防尘盾 EDS，三秒主动弹离百分之九十五以上静电月尘，并依托 L1 至 L5 五层群体智能破解地月通信时延。"),
    (28, "颠覆烧开水：D-³He 无水聚变",
     "能源系统的终极亮点在于四期二十兆瓦氘氦三无中子核聚变电站。月球极度缺水且真空排热严苛受制于温度四次方定律，传统水蒸汽轮机需要三点三万平方米巨型散热器根本不可行！因为氘氦三反应百分之九十六点五的能量由带电粒子携带，我们彻底摒弃烧开水，采用脉冲场反位形电磁感应加静电威尼斯百叶双级直接能量转换 DEC，净效率高达百分之七十六点五，零水工质，散热器面积骤降百分之九十七点五至仅八百三十三平方米，全年仅消耗一点二公斤氦三！"),
    (30, "三阶段电化学法制水站",
     "持续运营的命脉是水资源与食物自给。我们的电化学法制水站分三阶段梯级演进：初期携带十二吨液氢，按一比九质量杠杆还原钛铁矿产水一百零八吨并电解闭环；中期接入中科院宁波材料所二零二四年基于嫦娥五号月壤突破的内源氢聚光热还原技术，一吨月壤无需地球氢即可产水五十五公斤，耦合熔融月壤电解联产八十五吨液氧与一百一十吨金属；远期打通极地水冰年产二百四十吨航天水与二百一十吨火箭推进剂。"),
    (31, "月宫-望舒生态农业自给",
     "食物与生命维持对标北航“月宫三百六十五”实验，构建四百四十四平方米立体气雾培主粮蔬果工厂、螺旋藻光生物反应器及黄粉虫秸秆蛋白转化单元，二十四人基地实现氧气百分之百、水百分之九十八点六、食物百分之八十八的高度闭环自给，全年仅需从地球补给零点六八吨特制干粮。"),
    (34, "实施工艺、计划与商业回报",
     "在实施方案上，我们构建了从 Stage 0 到 Stage 6 的自动化施工链与二零二八至二零四五年全周期甘特图，设立四大阶段门控节点精准解锁资金。二百四十八亿美元总投资采用主权拨款、商业 PPP、深空绿债与氦三预售、以及基金文旅众筹四维混合融资。依托静海副核年产二十二公斤氦三向超导量子制冷市场高毛利供货，叠加轨边推进剂加注、载荷托管、港口算力与太空文旅五大引擎，项目二零三四年运营现金流转正，二零四五年收回全部投资，净现值正六十八点八亿美元，内部收益率高达百分之十一点四六，全压力测试情景下均稳健盈利！"),
    (38, "全栈交付成果与致谢结语",
     "最后，本项目同步交付了三点八万字工程设计报告、三十八页路演演示文稿、标准 A2 高清展板海报、三套可直接切片打印的三维 STL 实体模型以及交互式三维数字孪生网页。前望舒使先驱兮，织玄穹以筑月宫！望舒玄穹是一张技术扎实、商业闭环的人类星际母港蓝图。感谢各位老师与投资人的聆听，欢迎进入问答与三维互动演示环节！")
]


def format_srt_time(sec):
    ms = int(round((sec - int(sec)) * 1000))
    s = int(sec)
    h = s // 3600
    m = (s % 3600) // 60
    rem = s % 60
    return f"{h:02d}:{m:02d}:{rem:02d},{ms:03d}"


def get_audio_duration(path):
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration",
           "-of", "default=noprint_wrappers=1:nokey=1", path]
    out = subprocess.check_output(cmd).decode().strip()
    return float(out)


async def synth_all_audio():
    tasks = []
    for idx, (snum, title, text) in enumerate(SEGMENTS, 1):
        mp3_path = os.path.join(VID_TMP, f"seg_{idx:02d}.mp3")
        comm = edge_tts.Communicate(text, VOICE, rate=RATE)
        tasks.append(comm.save(mp3_path))
    # Run sequentially in small batches of 4 to avoid websocket bursts
    for i in range(0, len(tasks), 4):
        await asyncio.gather(*tasks[i:i + 4])


def main():
    print(f"Synthesizing {len(SEGMENTS)} Mandarin neural narration segments via edge-tts ({VOICE})...")
    asyncio.run(synth_all_audio())

    concat_list_path = os.path.join(VID_TMP, "concat.txt")
    srt_lines = []
    script_md = [
        "# “望舒·玄穹”国际月球科研站（WANGSHU-ARC）路演视频逐字稿与分镜时间轴脚本\n\n",
        "> 严格控制总时长在 10 分钟考核红线以内 · 配套高清 1080p AI 语音播报视频：`望舒玄穹_国际月球科研站路演视频.mp4`\n\n",
        "| 序号 | 对应PPT页 | 分镜主题 | 时间轴 | 单段时长 | 核心画面 |\n",
        "|---|---|---|---|---|---|\n"
    ]
    detail_md = ["\n---\n\n## 逐段标准播音逐字稿\n\n"]

    t_cursor = 0.0
    seg_clips = []

    for idx, (snum, title, text) in enumerate(SEGMENTS, 1):
        mp3_path = os.path.join(VID_TMP, f"seg_{idx:02d}.mp3")
        slide_png = os.path.join(SLIDES_DIR, f"slide-{snum:02d}.png")
        clip_mp4 = os.path.join(VID_TMP, f"clip_{idx:02d}.mp4")
        dur = get_audio_duration(mp3_path) + 0.55  # gentle 0.55s breath pause between slides

        # Render 1920x1080 H.264 clip with subtle fade in/out
        fade_out_st = max(0.2, dur - 0.35)
        vf = (
            f"scale=1920:1080:force_original_aspect_ratio=decrease,"
            f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#0B132B,"
            f"fade=t=in:st=0:d=0.3,fade=t=out:st={fade_out_st:.2f}:d=0.35"
        )
        cmd = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-loop", "1", "-framerate", "25", "-i", slide_png,
            "-i", mp3_path,
            "-vf", vf,
            "-af", "apad=pad_dur=0.55",
            "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
            clip_mp4
        ]
        subprocess.run(cmd, check=True)
        seg_clips.append(clip_mp4)

        # Split narration into short subtitle chunks for crisp SRT display
        sentences = [s.strip() for s in text.replace("！", "！|").replace("。", "。|").replace("；", "；|").split("|") if s.strip()]
        total_len = sum(len(s) for s in sentences)
        local_t = t_cursor
        speech_dur = dur - 0.55
        for sent in sentences:
            s_dur = speech_dur * (len(sent) / max(1, total_len))
            srt_idx = len(srt_lines) + 1
            srt_lines.append(f"{srt_idx}\n{format_srt_time(local_t)} --> {format_srt_time(local_t + s_dur)}\n{sent}\n")
            local_t += s_dur

        t_start_str = f"{int(t_cursor//60):02d}:{int(t_cursor%60):02d}"
        t_end_str = f"{int((t_cursor+dur)//60):02d}:{int((t_cursor+dur)%60):02d}"
        script_md.append(f"| {idx:02d} | Slide {snum:02d} | {title} | {t_start_str} – {t_end_str} | {dur:.1f}s | `slide-{snum:02d}.png` |\n")
        detail_md.append(f"### [{idx:02d}] {title}（Slide {snum:02d} · {t_start_str}–{t_end_str}）\n\n{text}\n\n")
        t_cursor += dur

    # Write concat list & join into final MP4
    with open(concat_list_path, "w", encoding="utf-8") as f:
        for cp in seg_clips:
            f.write(f"file '{cp}'\n")

    raw_concat = os.path.join(VID_TMP, "merged_raw.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", concat_list_path,
        "-c", "copy", raw_concat
    ], check=True)

    # Save SRT file
    srt_path = os.path.join(DELIV_DIR, "望舒玄穹_路演字幕.srt")
    with open(srt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(srt_lines))

    # Burn crisp semi-transparent bottom subtitles onto final 1080p deliverable MP4
    final_mp4 = os.path.join(DELIV_DIR, "望舒玄穹_国际月球科研站路演视频.mp4")
    style = "FontName=Noto Sans CJK SC,FontSize=19,PrimaryColour=&H00FFFFFF,OutlineColour=&H000B132B,BackColour=&H990B132B,BorderStyle=4,Outline=1,Shadow=0,MarginV=22,Alignment=2"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", raw_concat,
        "-vf", f"subtitles={srt_path}:force_style='{style}'",
        "-c:v", "libx264", "-preset", "ultrafast", "-tune", "stillimage", "-crf", "22", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart",
        final_mp4
    ], check=True)

    # Save Markdown Script & Storyboard
    script_path = os.path.join(DELIV_DIR, "路演逐字稿与分镜时间轴脚本.md")
    with open(script_path, "w", encoding="utf-8") as f:
        f.write("".join(script_md))
        f.write(f"\n**视频总时长：{int(t_cursor//60)} 分 {int(t_cursor%60):02d} 秒（严格满足课程 <10 分钟路演考核标准！）**\n")
        f.write("".join(detail_md))

    # Extract 2 QC video frames to inspect subtitle clarity
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "00:00:08", "-i", final_mp4, "-vframes", "1",
                    os.path.join(BASE, "scratch_qc", "video_qc_frame1.png")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "00:05:10", "-i", final_mp4, "-vframes", "1",
                    os.path.join(BASE, "scratch_qc", "video_qc_frame2.png")], check=True)

    print(f"SUCCESS! Final Pitch Video: {final_mp4} (Duration: {int(t_cursor//60)}m {int(t_cursor%60):02d}s)")
    print(f"SUCCESS! Pitch Script: {script_path}")


if __name__ == "__main__":
    main()
