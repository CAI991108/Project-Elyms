# Project Elyms

曳尔沐（Project Elyms）是一个长期项目：让她活在终端里，并用手工挑选的帧产出一支能传播的片子。

- **当前阶段**：阶段一已收工（2026-12-01）；阶段二 / 引擎轨道 parking 中，见 [docs/NEXT.md](docs/NEXT.md)。
- **片子**：2026-11-23 发布 `BV157yHzjE1h`，101 s / 2560×1440；发布件是 A1 3:44 母版的前 101 s。
  记录见 [docs/film/RELEASE-2026-11-23.md](docs/film/RELEASE-2026-11-23.md)。
- **下游引擎**：`ElymsPrism`（私有 / MIT，2026-11-30 起公开流程暂停）；边界见 [docs/ENGINE.md](docs/ENGINE.md)。

> 本仓是**内容与制作**仓，不是软件产品仓。大文件（母版视频、bundles、BGM）外置或不进 git，
> 见 [docs/ASSETS-EXTERNAL.md](docs/ASSETS-EXTERNAL.md)。

## 先读什么

| 顺序 | 文档 | 作用 |
| --- | --- | --- |
| 1 | [docs/CHARTER.md](docs/CHARTER.md) | 六条不变式 + 附则；任何方案与它冲突以它为准 |
| 2 | [docs/NEXT.md](docs/NEXT.md) | 现在 / 下一步 |
| 3 | [docs/INDEX.md](docs/INDEX.md) | docs 全量索引（当前有效 → 历史记录） |
| 4 | [AGENTS.md](AGENTS.md) | 给 agent 的开工约定、合并流程、落盘纪律 |
| 5 | [tools/README.md](tools/README.md) | 脚本地图：现在能跑什么、什么需要重建输入 |

## 仓库地图

| 目录 / 文件 | 放什么 | 是否进 git |
| --- | --- | --- |
| `docs/` | 宪章、规格、ADR、各段过程文档、投稿箱、journal | 是 |
| `tools/` | 我们自己写的脚本（渲染、拼接、混音、检查、预览） | 是 |
| `assets/` | 各段索引（MANIFEST / 接触表）、参考图、bar 条 | 只进索引与小图 |
| `work/` | 中间物、第三方二进制、最终片与定稿 base | 否（只跟踪 `work/README.md`） |
| `persona/` | L0–L3 语料分层与蒸馏管线 | 是 |
| `.github/` | CODEOWNERS、Issue / PR 模板 | 是 |

`work/` 与 `assets/raw/` 是**分机器**的：Windows 做内容，Arch 做引擎与渲染。
描述“本机有什么”时先看 [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)。

## 快速开始

环境：Python 3.10+、`ffmpeg` / `ffprobe`；渲染与检查另需 `numpy`、`Pillow`。
仓内没有 `requirements.txt`，按 [tools/README.md](tools/README.md) 的“前置”一列逐项安装。

```bash
# 1. 两仓同步检查（收工必跑；两仓都干净且与 origin/main 一致才算通过）
python3 tools/sync_check.py

# 2. 终端预览一个契约束（bundle 需先从外置包取回）
python3 tools/preview/play_bundle.py assets/bundles/<bundle>

# 3. 重拼 79 s 成片（会覆盖 work/film/ 下的母版，先看 tools/README.md 的警告）
python3 tools/film/assemble_shot1_6_2k.py
```

> `assemble_shot1_6_2k.py` 没有 `--help`，直接运行会重编并覆盖 79 s 母版与 720p 预览；
> 它只吃 `work/` 保留集，不要当只读命令。

## 约定（摘要）

- **不改宪章**：`docs/CHARTER.md` 的修改是一次 L0 级决定，先开票再改。
- **大文件不进 git**：单文件 > 2 MB 先压缩；压不下来就外链并在正文引用 URL。
- **灵感先落投稿箱**：先写 `docs/inbox/`，蒸馏分流后再进地图，不要直接开票。
- **产物写 `work/` 或 `assets/`**：不写进 `tools/`；不提交 `__pycache__`。

## 贡献

流程、分支命名、PR 评审与收工检查见 [CONTRIBUTING.md](CONTRIBUTING.md)；
agent 的完整开工约定见 [AGENTS.md](AGENTS.md)。

## 许可

本仓**没有 LICENSE，默认保留所有权利**（宪章 §6）。在做出正式开源决定之前，不追认任何许可。
