# 流程细节与踩坑记录

来源：2026-07「AI 本体与 AI Native」成片 + making-of 视频两个真实项目。

## 时间轴计算（总装 index.html）

- 帧起点 = 前序 voice 时长累加（voice 时长 = 帧时长，来自 audio_meta.json）。
- **crossfade 转场**：入场帧 transition_in=crossfade 时，上一帧 scene 的 data-duration 加 0.5s 重叠；转场脚本里 outgoing `to opacity 0` + incoming `fromTo 0→1`（0.5s power2.inOut）。cut 转场帧时长取精确值。
- scene 的 track-index 0/1 交替（重叠期分层）；voice track 10；captions track 2；SFX track 20+ 逐个递增，volume 0.35。
- 根与 captions 的 data-duration = 全片总长；主 timeline 末尾加全跨度锚 `tl.to({}, { duration: TOTAL }, 0)`。

## 字幕（整句组）

- 数据源 audio_meta.json：`voices[].words` 为帧内相对时间，转绝对时间 = 帧起点 + word 时间。
- captions.html 内嵌 `var GROUPS = [...]`（一行 JSON）；渲染逻辑按组 set opacity 显隐，组间隙 >0.3s 时字幕短暂消失属正常。
- **每组只放一个 word span**（整句文本合一），多 span 会被 CSS 词间距拆开显示。
- 重建用 skill 的 `scripts/make_caption_groups.py`，会同时更新 caption_groups.json 并 splice captions.html。

## 帧动画规范（易错点）

- SVG path 自绘（dasharray/dashoffset）**绘制前必须 opacity:0**，起笔时 `tl.set(el,{opacity:1})`——否则圆头端帽在画面上露一个色点。
- 动画跟 VO 词点走时，画面会出现"合理的稀疏时刻"，判断是否空白要连同字幕一起看。
- 文字元素入场用 x/opacity 滑入，不用 scaleX（文字横向拉伸难看）；bar 才用 scaleX。
- 有界 swell/jitter 用 phase 对象 + `Math.sin`，禁 repeat:-1。
- 帧内布局：hero 锚 y≈0.42×1080；底部 y≥900 字幕带禁入。

## 并行子 agent 重制帧

- 每帧一个 agent，prompt 给足：规范文件路径、该帧 VO 词时间戳位置、"原 cue 时间与 data-duration 不许动"、不跑 npm/check（主会话统一跑）。
- agent 报错（API 中断/额度）先看文件：常见"写完才断"，文件其实完好（grep tween 数量判断）。
- 真没写完的帧，主会话按参考帧（同项目任一完成帧）自己补，比重开 agent 稳。

## 质检与交付

- `npm run check` 需 Node ≥22（nvm 路径见 SKILL.md）；对比度警告按它给出的建议色值改。
- 渲染后抽帧核验：`scripts/qa_frames.sh <mp4> <outdir> [时间点列表]`，必查 t=0.2、每帧首秒、每帧收尾。
- 提速：`ffmpeg -i in.mp4 -filter_complex "[0:v]setpts=PTS/1.15[v];[0:a]atempo=1.15[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -c:a aac -b:a 192k out.mp4`。
- HEIC 素材：`sips -s format jpeg --resampleWidth 2000 x.HEIC --out <scratchpad>/x.jpg`，不污染源目录。

## F5-TTS 声音克隆（HeyGen 不可用时）

```python
from f5_tts.api import F5TTS            # source ~/f5tts-env/bin/activate
tts = F5TTS()                            # MPS 自动；首次下 ~1.3GB
tts.infer(ref_file="ref.wav", ref_text="",  # 空 = 自动转写参考音频
          gen_text=text, file_wave=out, remove_silence=True, seed=42)
```

- 参考音频 <15s 最佳（现有配音直接切一段即可克隆同声线）。
- 生成后 whisper 补词时间戳：`npx hyperframes transcribe <wav> --model small`（非英文必须指定非 .en 模型）。
- "+"等符号按中文语境读"加"；台词里的英文品牌词（Claude Code、HyperFrames）可正常朗读。
