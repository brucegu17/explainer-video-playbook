---
name: explainer-video-playbook
description: 按既定质量标准端到端制作 HyperFrames 讲解/复盘视频的完整打法（脚本→分镜→逐帧动画→配音→整句字幕→质检→渲染→提速交付），内置用户的硬性规范与常见坑修复。Use when 用户要制作讲解视频、复盘视频、faceless explainer、公众号配套视频，或任何 HyperFrames 视频项目进入配音/字幕/质检/渲染阶段时。与 /hyperframes 系列 skill 配合使用：本 skill 管"标准与流程"，hyperframes 系列管"框架语法"。
---

# 讲解视频制作 Playbook

先读 [references/hard-rules.md](references/hard-rules.md)（用户硬性规范，违反=返工）。
框架语法问题查 /hyperframes 系列 skill；本 skill 只管流程、标准和坑。

## 全流程 Checklist（按序执行，每步有产物）

1. **素材→知识**：原始素材（照片/文章/笔记）整理成结构化 MD；HEIC 用 `sips` 转 JPEG 到 scratchpad。
2. **脚本 SCRIPT.md**：内容压成 8–10 句旁白（60–90s），每句标播读方式；**先给用户过目再继续**。
3. **设计规范 frame.md + 分镜 STORYBOARD.md**：统一配色/字体/motion grammar/负面清单；每帧标 blueprint、逐场景拆解、VO 对齐点。
4. **TTS 配音**：走 hyperframes-media 的 audio 引擎（先 `npx hyperframes auth status`）；降级链见 hard-rules §4。产出 assets/voice/*.wav + audio_meta.json（word 级时间戳，字幕和动画同步全靠它）。
5. **逐帧动画**：可并行子 agent（每帧一个，给足：规范文件+词时间戳+原 cue 保留要求）；agent 挂掉先查文件是否已写完（可能写完才断）。
6. **整句字幕**：跑 `scripts/make_caption_groups.py`（按标点切整句，禁逐字碎片）；合成前肉眼核查 groups 文本。
7. **总装 index.html**：帧序列（crossfade 的上一帧时长 +0.5s 重叠）+ 每帧 voice + SFX + captions 层；无 BGM 需求就不挂。
8. **质检**：`npm run check` 必须 0 error；对比度警告按建议值改掉。
9. **渲染 + 逐帧核验**：渲染后跑 `scripts/qa_frames.sh` 抽帧（必含 t=0.2），逐图检查 hard-rules §1–2；不合格改完重渲。
10. **提速交付**：整片 1.15×（`ffmpeg -filter_complex "[0:v]setpts=PTS/1.15[v];[0:a]atempo=1.15[a]"`）；旧渲染移入 `renders/archive/` 防误看；成片用稳定文件名（含版本号）。

## 关键命令

```bash
export PATH="$HOME/.nvm/versions/node/v22.23.0/bin:$PATH"   # HyperFrames 要 Node ≥22
npm run check && npm run render                              # render 用 run_in_background
python3 <skill>/scripts/make_caption_groups.py --project .   # 整句字幕重建
bash <skill>/scripts/qa_frames.sh renders/xxx.mp4 out_dir    # 抽帧核验
```

## 用户交互节点（不可跳过）

脚本定稿 → 分镜/草图过目 → 成片交付。中间技术环节自主推进，不反复打断。

## 深入参考

- [references/hard-rules.md](references/hard-rules.md) — 字幕/画面/语速/密度硬性规范 + TTS 降级链
- [references/pipeline.md](references/pipeline.md) — 每步细节、时间轴计算方法、已踩过的坑与修法
