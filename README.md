# Project Elyms

曳尔沐（Elyms）—— 一个先活在终端里的角色。长期方向是「LLM 与智能体的多模态感知与交互」；
阶段一的目标是让她活在 TUI 里，并产出一支能传播的片子。

**当前状态（2026-12-01）**：阶段一已收工。片子已发布 —— `BV157yHzjE1h`，
101 s / 2560×1440 / 2026-11-23；仓库保持私有。

## 先读什么

| 想知道 | 读 |
| --- | --- |
| 全部文档的入口 | [docs/README.md](docs/README.md)：入口 / 规格 / 片子 / 各段 / 资产 / 流程 / 历史 |
| 项目为什么这样约束自己 | [docs/CHARTER.md](docs/CHARTER.md)：六条不变式 + 附则 |
| 现在 / 下一步 | [docs/NEXT.md](docs/NEXT.md) |
| 片子怎么做的 | [docs/film/README.md](docs/film/README.md) |
| 资产版本与公开性 | [assets/STATUS.md](assets/STATUS.md) |
| 两台机的分工 | [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md) |
| 给 agent 的约定 | [AGENTS.md](AGENTS.md) |

## 目录

```text
assets/   资产索引与接触表；bundle / BGM / previews / stills 多数已外置（见 docs/ASSETS-EXTERNAL.md）
docs/     所有文档；入口是 docs/README.md
persona/  L0–L3 语料分层与蒸馏管线
tools/    我们自己的脚本；地图在 tools/README.md
work/     本机工作区，不进 git（只跟踪 work/README.md）
```

段（shot）的约定：段卡 = `docs/film/shots/shot-NN.md`，该段过程记录 = `docs/film/shots/shot-NN/`。

## 常用命令

```bash
python3 tools/sync_check.py                     # 两仓同步检查（Windows 上用 py -3）
python3 tools/preview/play_bundle.py <bundle>   # 终端预览一个契约束
```

成片重拼、节拍 / 切点分析等入口见 [tools/README.md](tools/README.md)。

## 边界

- 引擎（ElymsPrism）是另一个仓；唯一的跨界门是 [docs/ENGINE.md](docs/ENGINE.md)。
- 本仓**没有 LICENSE**，默认保留所有权利；素材许可与公开风险由发起人负责
  （[docs/CHARTER.md](docs/CHARTER.md) §6）。
- 工作分两台机：Windows（内容）/ Arch（引擎），见 [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md)。
