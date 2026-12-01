# docs 索引（2026-12-01）

> 目的：先看**当前有效**，再看**历史记录**。
> 约定：文件名带日期的，默认是**快照**，不再回改；当前文档不带日期。
> 新文档落盘后，在对应小节加一行；不要只靠 `find`。
>
> **段的目录约定**：段卡 = `film/shots/shot-NN.md`；该段过程记录 =
> `film/shots/shot-NN/`；新段卡模板 = `film/shots/_template.md`。

## 0. 入口（先读这 6 个）

| 文档 | 作用 |
| --- | --- |
| [CHARTER.md](CHARTER.md) | 六条不变式 + 附则；任何方案与它冲突以它为准 |
| [NEXT.md](NEXT.md) | 现在 / 下一步 |
| [REVIEW-2026-11-25.md](REVIEW-2026-11-25.md) | 发布后复盘 + 整理排序 + 执行记录 |
| [ENVIRONMENT.md](ENVIRONMENT.md) | 两台机的索引（2026-11-27 复核） |
| [ENGINE.md](ENGINE.md) | 与 ElymsPrism 的唯一跨界门 |
| [film/RELEASE-2026-11-23.md](film/RELEASE-2026-11-23.md) | 2026-11-23 发布记录与口径 |

## 1. 规格与决定

- [spec/](spec/)：`000-product` / `010-film` / `020-character` / `030-surfaces` /
  `040-production` / `050-assets` / `060-playback-format`；`spec/README.md` 是入口。
- [adr/](adr/)：0001 不绑骨 · 0002 Superseded · 0003 引擎 / 实例分仓 ·
  0004 成片级资产例外 · 0005 片子与引擎双轨。
- [agents/](agents/)：issue-tracker / triage-labels / domain。给 agent 的流程，不是设定。
- [../persona/README.md](../persona/README.md)：L0 / L1 / L2 / L3 语料分层与蒸馏管线。

## 2. 片子

| 文档 | 作用 | 状态 |
| --- | --- | --- |
| [film/README.md](film/README.md) | shot 1–6 + A1 3:44 的总索引 | 现行 |
| [film/inspiration/INDEX.md](film/inspiration/INDEX.md) | 4 条逐段灵感索引 | 原料，冻结 |
| [film/BAR-CONTRACT-2026-11-21.md](film/BAR-CONTRACT-2026-11-21.md) | 顶栏复用规则 | 现行 |
| [film/PUBLISH-PACK-2026-11-22.md](film/PUBLISH-PACK-2026-11-22.md) | 发布备料稿 | 已发布，仅历史 |
| [film/shots/shot-01.md](film/shots/shot-01.md) … [shot-18.md](film/shots/shot-18.md) | 18 段段卡；1–6 已拍，7–18 占位 | 1–6 现行，7–18 占位 |
| [film/EP-A1-3M44-2026-11-22.md](film/EP-A1-3M44-2026-11-22.md) | A1 3:44 的设计与验收 | 现行（母版） |
| [film/EP-3M44-2026-11-22.md](film/EP-3M44-2026-11-22.md) | 已否的制作板版 | 历史 |
| [film/CODA-DIRECTIONS-2026-11-22.md](film/CODA-DIRECTIONS-2026-11-22.md) | 尾段 6 稿方向 | 历史 |
| [film/A1-CODA-PLAN-2026-11-22.md](film/A1-CODA-PLAN-2026-11-22.md) | A1 尾段方案 | 历史（已执行） |
| [film/inspiration/](film/inspiration/) | 逐段灵感 | 原料，冻结 |

## 3. 各段

| 段 | 入口（段卡 / README） | 过程文档 |
| --- | --- | --- |
| Shot 0 | [archive/shot0/README.md](archive/shot0/README.md) | `POST` / `SHOT-0` / 接触表报告（历史实验） |
| Shot 1 | [film/shots/shot-01/README.md](film/shots/shot-01/README.md) | [film/shots/shot-01/](film/shots/shot-01/)：2K 重录、手机拨号、逐窗审阅、声音接缝 |
| Shot 2 | [film/shots/shot-02/README.md](film/shots/shot-02/README.md) | [film/shots/shot-02/](film/shots/shot-02/)：2K 重录、逐窗审阅 |
| Shot 3 | [film/shots/shot-03/README.md](film/shots/shot-03/README.md) | [film/shots/shot-03/](film/shots/shot-03/)：2K 重录、决定、逐窗审阅 |
| Shot 4 | [film/shots/shot-04/README.md](film/shots/shot-04/README.md) | [film/shots/shot-04/](film/shots/shot-04/)：2K 施工 / 结果、概念、决定、seg1/seg2 笔记、逐窗审阅 |
| Shot 5 | [film/shots/shot-05.md](film/shots/shot-05.md) | [film/shots/shot-05/](film/shots/shot-05/)：2K 施工 / 结果、概念、分镜、决定、逐窗审阅（无 README） |
| Shot 6 | [film/shots/shot-06.md](film/shots/shot-06.md) | [film/shots/shot-06/](film/shots/shot-06/)：2K 结果、概念、分镜、交接、逐窗审阅（无 README） |

> 每段带日期的文档是**过程记录**；当前状态看段卡 `film/shots/shot-NN.md` 与该目录的 `README.md`。

## 4. 资产

- [../assets/STATUS.md](../assets/STATUS.md)：每段当前版本 / tag / 公开性 / 主文件（**先看这张**）。
- [TRACKED-CONTENT-2026-11-30.md](TRACKED-CONTENT-2026-11-30.md)：clean start 后的 tracked 清单（17.1 MB / 499 文件）。
- [ASSETS-EXTERNAL.md](ASSETS-EXTERNAL.md)：**外置资产取回说明**（bundles / BGM / previews / stills / 备份）。
- [../assets/README.md](../assets/README.md)：资产根目录分工。
- `assets/shot0–6/README.md`：各段索引；bundle 已外置。
- `assets/audio/README.md`：BGM 来源与转码；`assets/bar/README.md`：顶栏条。
- [ASSETS-INVENTORY-2026-11-13.md](archive/ASSETS-INVENTORY-2026-11-13.md)：Windows 机 2026-11-13 清点，**已过期**。

## 5. 流程

- [inbox/README.md](inbox/README.md)：投稿协议；[inbox/ROUTING.md](inbox/ROUTING.md)：五问判定树；
  [inbox/INDEX.md](inbox/INDEX.md)：38 条投稿索引（含 038）。
- [journal/2026-11.md](journal/2026-11.md)：过程记录与每日复盘。
- [../tools/README.md](../tools/README.md)：脚本地图（现行入口 / 历史 / 需重建输入的检查）。
- [agents/issue-tracker.md](agents/issue-tracker.md)：票的写法与 closeout；
  [agents/triage-labels.md](agents/triage-labels.md)：五个 triage 标签；
  [agents/domain.md](agents/domain.md)：术语表约定。

## 6. 历史（不删，不再更新）

- [archive/README.md](archive/README.md)：历史快照目录（健康检查 / 清点 / 审计 / NEXT 历史）。
- [HEALTH-2026-11-08](archive/HEALTH-2026-11-08.md) / [11-09](archive/HEALTH-2026-11-09.md) /
  [11-10](archive/HEALTH-2026-11-10.md) / [11-12](archive/HEALTH-2026-11-12.md) /
  [11-17](archive/HEALTH-2026-11-17.md) / [11-19](archive/HEALTH-2026-11-19.md)：历次健康检查。
- [NEXT-ARCHIVE-2026-11.md](archive/NEXT-ARCHIVE-2026-11.md)：NEXT 在 2026-11-22 – 11-27 的工作段落（2026-11-27 迁出）。
- [BOUNDARY-AUDIT-2026-11-17.md](archive/BOUNDARY-AUDIT-2026-11-17.md)：两仓边界审计。
- [archive/handoff/](archive/handoff/)：2026-11-09 至 11-13 的交接单（shot0 / 引擎 / 契约）。
- [archive/shot0/](archive/shot0/)：2026-11-12 的桌面原生终端实验记录（历史，不是当前流程）。
- [habit/](habit/)：早期 27 份习惯 / 场景文档；阶段一已不走这条路，但 `tools/habit/scenes/*.json` 仍把它当输入。
- [research/](research/)：一手来源调研；结论仍可引用，但日期在文件名里。
- 各 shot 的带日期过程文档：按段归档在 `film/shots/shot-NN/`。

## 7. 另一仓

- ElymsPrism：private / MIT；**2026-11-30 起公开流程暂停**（发起人先清票 / 过文档）。
  契约与边界见 [ENGINE.md](ENGINE.md)、[spec/060-playback-format.md](spec/060-playback-format.md)。
