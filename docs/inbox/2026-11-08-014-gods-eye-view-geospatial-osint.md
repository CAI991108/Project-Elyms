---
id: 2026-11-08-014
title: God's Eye View：地理空间 OSINT 可视化 —— 视觉参考，不是管线
captured: 2026-11-08T14:13+08:00
source: 链接
phase: undecided
status: distilled
related: ["docs/CHARTER.md", "docs/inbox/2026-11-08-009-shaders-webgpu-components.md", "docs/inbox/2026-11-08-007-impeccable-design-vocabulary.md"]
---

## 原始材料

> https://github.com/bilawalsidhu/gods-eye-view
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：A spy satellite simulator in your browser, except the data is real. Live open source spatial intelligence on a photorealistic 3D globe.

## 我看到的是什么

- **规模**：63,442 star / 12,488 fork；2026-06-22 建仓，最后 push 2026-11-08；255 MB、3,019 个文件；JavaScript / Vue / Python；**代码 MIT，数据与素材不是**。
- **能力**：Cesium/WebGL 3D 地球；实时飞机、船只、卫星、地震、交通、公共摄像头；座舱视角、目标跟踪、语音白板、3D 机库、GLSL 传感器滤镜（CRT / NVG / FLIR / Noir）、检测框、军用 HUD、场景导演、分享链接、天气图层、卫星过境、语音/聊天 agent。
- **数据层**：Esri / Google / OSM、OpenSky / adsb.lol、AISStream、CelesTrak、USGS、OSM Overpass 等；每层独立模块。
- **许可分层**：代码 MIT；数据与 3D 模型第三方所有，各有各的许可。TeleGeography 海底电缆是 **CC BY-NC-SA 3.0（非商用）**；Bhote Koshi 影像是 **CC BY-NC 4.0**；OSM 提取是 ODbL；NASA FIRMS 是 CC0；实时源受各自条款约束。
- **配套**：本地 MCP、语音 agent、Pinokio / Docker 安装、DATA_SOURCES.md 逐源许可表。

## 机制假设

### 观察

1. **数据层模块化**：每个源单独一层，可开关、可替换。
2. **3D 地球是核心**：Cesium + 摄影测量地形 + 相机轨道；不是 2D 地图。
3. **传感器滤镜是 GLSL 后期**：CRT、NVG、FLIR、Noir，套在正常地球画面上。
4. **语音/聊天控制地图动作**：自然语言 → 相机、图层、追踪。
5. **场景导演**：捕获电影化的相机巡游；分享链接序列化相机/样式/图层/目标。
6. **逐源许可表**：代码 MIT，数据/模型另算，DATA_SOURCES.md 逐条列。

### 推测（标「推测」）

- 这是一个 **OSINT 可视化产品**，不是片子/TUI 管线；它的美术语言（轨道 HUD、传感器滤镜、座舱）可以启发一场戏，但要用 3D 渲染器才能实现，和我们的字符格/帧缓冲是两种介质。
- 数据许可对公开片子是雷区：海底电缆、洪水影像都是非商用；实时源还涉及隐私与平台条款。
- 真正可借的不是地球，是**「逐源许可台账 + 模块化图层 + 传感器滤镜词表」**这三个局部。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **逐源许可台账** | 资产台账：代码/数据/模型分开记 | 低 |
| 2 | **模块化图层** | 片子/壳的图层开关；不是核心 | 低 |
| 3 | **传感器滤镜词表**（CRT / NVG / FLIR / Noir） | 片子 post 的命名参考 | 低 |
| 4 | **场景导演 / 相机巡游** | 只作镜头运动的想法，不用它的 3D | 低 |
| 5 | **语音控制地图** | 交互参考；不是片子 | 低 |

**明确不吸纳**：

- **Cesium / 3D 地球栈**：不是我们的介质；硬接就是第二条渲染路径，违反 §3。
- **OSINT 实时追踪 / ALPR / 军事 HUD**：隐私与平台风险；与项目无关。
- **它的数据本体**：非商用/ODbL/第三方；不能进片子。
- **为一个镜头引入 3D 渲染器**：成本与宪章冲突。

### 与宪章 / ADR 的关系

- **§3**：3D 地球是独立渲染器，不是帧缓冲核心；只能作为另一个产品面，不能进片子。
- **§4**：终端底线是真彩 + 半块；它不是终端介质。
- **ADR-0001**：无关。
- **阶段**：P1/P2 都不需要；至多是 P3 的视觉参考。

### 怎么验证

- 如果你喜欢的是「世界/信号」的视觉，先用字符格/半块做一版抽象（地球 = ASCII 点阵、航迹 = 字符线），看能不能成立；不要先上 Cesium。
- 逐源许可台账可以直接拿它的 DATA_SOURCES.md 当格式参考，但不要拿它的数据。

## 影响面

- **阶段**：undecided；P1/P2 不需要。
- **模块**：视觉参考、许可台账；不是生产管线。
- **冲突**：数据许可、3D 渲染器、隐私。

## 待确认

- [ ] 你发这个仓库，是看中了某个画面/交互，还是想做一个 web demo？
- [ ] 具体是哪一幕打动了你？（轨道 HUD？传感器滤镜？座舱？）
- [ ] 我们是否要考虑 3D？宪章目前是 TUI/字符格。

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与宪章 §3/§4 有冲突（3D 渲染器）；Q2 不是决定；Q3 能成句；Q4 undecided；Q5 产物是「视觉参考」→ 候选 parked/rejected（不进 P1）。暂不建票。
