# explainer-video-playbook

一个 Claude Code Agent Skill：按既定质量标准端到端制作 HyperFrames 讲解/复盘视频的完整打法。

> 脚本 → 分镜 → 逐帧动画 → 配音 → 整句字幕 → 质检 → 逐帧核验 → 渲染 → 1.15× 提速交付

从一次真实项目（「28 张现场照片 → 一支动画讲解视频」）中沉淀，内置硬性质量规范与常见坑的修复方案。

## 内容

```
explainer-video-playbook/
├── SKILL.md                        # 主文件：10 步全流程 checklist + 关键命令
├── references/
│   ├── hard-rules.md               # 硬性规范：字幕整句 / 无空白帧 / 逐帧核验 / 语速+15%
│   └── pipeline.md                 # 各环节详细做法与产物清单
└── scripts/
    ├── make_caption_groups.py      # 整句字幕重建（按标点切分，杜绝逐字碎片）
    └── qa_frames.sh                # 渲染后抽帧核验（必含 t=0.2 开头检查）
```

## 安装

```bash
git clone https://github.com/brucegu17/explainer-video-playbook.git \
  ~/.claude/skills/explainer-video-playbook
```

重启 Claude Code 会话后，说 "用 explainer-video-playbook 做一支视频" 或输入
`/explainer-video-playbook` 即可。

## 依赖

- [Claude Code](https://claude.com/claude-code)
- HyperFrames CLI（Node ≥ 22）及其 `/hyperframes` 系列 skill —— 本 skill 管"标准与流程"，hyperframes 系列管"框架语法"
- ffmpeg（抽帧核验与整片提速）
- 可选：HeyGen 账号（TTS 首选）；无额度时降级 F5-TTS 本地克隆声线

## 硬性规范（核心）

1. **字幕**：整句完整同步展示，禁止单字弹出、禁止拆分英文单词；合成前必须核查。
2. **画面**：杜绝开头空白页；杜绝无文字标识的"装饰性空画面"；正式渲染前逐帧核验。
3. **交付**：整片 1.15× 提速（音画字幕同步压缩）；旧渲染归档防误看；成片用带版本号的稳定文件名。
