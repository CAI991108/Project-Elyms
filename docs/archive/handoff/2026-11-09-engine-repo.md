# 建仓 handoff —— 引擎仓（2026-11-09）

> 状态：**已执行（2026-11-09）**。仓库 https://github.com/CAI991108/ElymsPrism（private / MIT），首个提交 `811b135`，票 #1–#5。下文保留作执行记录。
> 依据：[ADR-0003](../../adr/0003-engine-and-instance-split.md)（已接受）。

## 1. 一句话

新仓装的是「帧缓冲 → 表面」的运行时：渲染核心 + 表面适配器 + 舞台布局。它**不认识曳尔沐**，只吃内容束、吐帧。本仓继续持有人格、资产、片子与决定。

## 2. 已经定了的

| 项 | 结论 |
| --- | --- |
| 分不分仓 | 分，切在「引擎 / 实例」 |
| 许可 | MIT，第一笔提交就带 LICENSE |
| 可见性 | **先私有** |
| v0 红线 | 不做 VT、不做 PTY、不做终端模拟器、浏览器放最后一级 |
| 名字 | **待选**（10 个候选已给） |

## 3. 建仓（定名后执行）

```
cd C:\Users\jim_c\Downloads\Project
gh repo create <NAME> --private --description "Framebuffer runtime: cells to pixels to surfaces" --clone
```

骨架（第一笔）：

```
<NAME>/
  README.md
  LICENSE                 # MIT
  docs/UPSTREAM.md        # 唯一面向实例仓的门
  docs/CONTRACT.md        # 内容束 v1
  fixtures/bundle/        # <=30 KB，3 帧，合成源，CI 用
  src/
  .github/workflows/check.yml
```

## 4. v0 范围：**只有 ANSI**

第一个能跑的东西 = 读一个内容束 → 输出 ANSI 流 → 在任何终端里动起来。

不做：键盘输入、交互、图像协议、浏览器。

理由：L1 是唯一必现路径，其它全是「加清晰度」。先把必现路径钉死，再往上加。

## 5. 跨仓互通协议 v0（本次重点）

### 5.1 两扇单门

| 仓 | 文件 | 只写一件事 |
| --- | --- | --- |
| 引擎 | docs/UPSTREAM.md | 内容从哪来、怎么取、什么绝不能进仓 |
| 实例 | docs/ENGINE.md | 引擎地址、钉住的版本、升级动作 |

**规则：只读对方那一份文档，不读对方目录结构。** 目录会变，文档是契约。

### 5.2 唯一过界的产物：内容束

```
bundle/
  bundle.json
  units/<slug>/meta.json
  units/<slug>/frames/0001.ppm ...
```

bundle.json（v1）字段：

- version（major.minor）
- generated_at / generated_by
- source_repo（URL）+ commit
- units[]：slug / kind / grid{cols,rows} / fps / frames / public / license / sha256

三条规则：

1. 引擎只认 major 号，未知 major **直接拒绝**，不猜。
2. 未知字段 → 报错，不忽略（沿用 funnel 的做法）。
3. 每个 unit 一个 sha256（对 frames 目录的规范序列做哈希）。

### 5.3 三条边界，一份格式

| 边界 | 用同一份 bundle 的哪一部分 |
| --- | --- |
| Windows → Arch | 整个 bundle（跨机同步） |
| 实例 → 引擎 | 整个 bundle（内容束） |
| 终端 ↔ 浏览器 | 同一条帧流，只是 transport 不同 |

### 5.4 版本与迁移

- **引擎改格式**：升 major/minor → 在 UPSTREAM.md 写迁移说明 → 实例改 ENGINE.md 的钉版本。
- **实例改格式**：先改协议（两边文档），再改两端代码。**协议先于实现。**

### 5.5 CI 不跨仓

- 引擎 CI 只用 fixtures/bundle（<=30 KB、3 帧、合成源、public:false）。
- 实例 CI 只校验 bundle 自洽（哈希、version、字段）。
- 目标：**任何一边单独 clone 都能跑测试**，不需要另一边的资产。

### 5.6 红线（两边文档都写）

- 引擎仓不出现：异环 / 曳尔沐 / 台词 / 设定 / 官方资产。
- public:false 的单元不得进任何发布物 —— 引擎的 publish 路径要能**拒绝**。
- 实例仓不复制引擎代码。

## 6. 新仓怎么回到本仓找东西

| 要找 | 去哪 |
| --- | --- |
| 人格 / 设定 / 语气 | persona/ |
| 原始素材（视频、截图） | assets/raw/（**本地，git 忽略**） |
| 解包资产（网格 / 贴图 / 动画） | work/nte_extract/（**本地**） |
| 已转换的单元 | work/funnel/（**本地**） |
| 外部事实与研究 | docs/research/ |
| 决定 | docs/adr/、docs/spec/ |
| 灵感与分流 | docs/inbox/ |
| 术语 | GLOSSARY-MAP.md（**尚未建**，见 §9） |

⚠️ **资产不在 git 里**。新仓 clone 下来看不到任何素材 —— 这是设计，不是缺陷。要素材走 §5 的内容束。

## 7. 首批票（建仓后立刻开）

1. **契约**：把内容束 v1 写成 docs/CONTRACT.md + JSON Schema + 严格解析器。
2. **渲染核心**：(state, t) → framebuffer 的纯函数骨架 + 3 帧 fixture 的黄金测试。
3. **ANSI 适配器**：半块 + 真彩 + 脏 cell + 游程。目标：160×90 单帧 < 100 KB（现在朴素写法约 500 KB）。
4. **舞台布局**：pane 分区（先不接输入，只切画布）。
5. **内容束生产者**（实例侧）：tools/funnel export，把现在的 meta.json 升级成 bundle.json。

## 8. 切换工作区的步骤

1. 定名 → gh repo create → 骨架。
2. 把本文件 §5、§6 抄进新仓 docs/UPSTREAM.md。
3. 在本仓建 docs/ENGINE.md（钉引擎仓 URL，版本 pending）。
4. 本仓 NEXT.md 加一行：引擎仓已开，工作重心迁移。
5. 新会话在新仓开工，第一批票从 §7 取。

## 9. 未决

- **名字**。
- 引擎语言与栈 —— 不在 ADR 里提前定。
- 地图 #1 的 Destination 是否改产品主轴。
- 术语表：单元 / 帧缓冲 / 表面 / 适配器 / 阶梯 五个词现在只活在 inbox 与 ADR 里，没有 GLOSSARY。要么建，要么明确「暂不建」。

## 10. 抄进新仓 README 的一段话

> 这不是终端模拟器。它不做 VT 解析、不做 PTY、不接管你的 shell。
> 它把帧缓冲画到你能看见的任何表面上 —— 先从字符格开始。
