---
id: 2026-11-08-016
title: img2threejs：参考图 → 代码模型的质量门工作流
captured: 2026-11-08T14:17+08:00
source: 链接
phase: P2
status: distilled
related: ["docs/inbox/2026-11-08-010-video-use-readable-timeline.md", "docs/inbox/2026-11-08-007-impeccable-design-vocabulary.md", "docs/inbox/2026-11-08-004-see-through-layer-decomposition.md"]
---

## 原始材料

> https://github.com/img2threejs/img2threejs
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：Rebuild the object in a reference image as a code-only, procedural, quality-gated, animation-ready Three.js model. Token-efficient image-to-3D.

## 我看到的是什么

- **规模**：20,763 star / 1,746 fork；2026-07-15 建仓，最后 push 2026-11-05；7.2 MB、371 个文件；Python / JavaScript；**Apache-2.0**。
- **产物**：一个 TypeScript 的 THREE.Group 工厂——只用 primitives、程序化 shader、生成几何体重建参考图里的物体；没有 mesh 文件，没有下载的美术包。
- **分阶段管线**：blockout → structural → form → material → surface → lighting → interaction → optimization；每个阶段有门，自纠正直到身份特征过阈值。
- **细节清单**：生成代码前先枚举 identity-defining 的小细节（光泽、倒角、螺丝、刻线、轮廓、污渍、磨损）；每个细节必须映射到真实组件或材质；清单不完整，严格门直接拦住生成。
- **可恢复状态**：forge/state.py 记录有序、带证据的 intake/pass 清单；forge/next.py --state 从断点继续。
- **确定性与判断分离**：Python 脚本做验证与门禁；模型 token 只花在视觉判断和写代码上。
- **置信度**：多视角轮廓雕刻、likeness 最大化、逐区域 confidence；看不见的区域标低置信，不编造。
- **agent 无关**：Hermes / Claude Code / Codex / OpenCode；skill + 插件。

## 机制假设

### 观察

1. **细节清单先于生成**：先列身份特征，再写代码；不完整就不让生成。
2. **分阶段门禁**：blockout、结构、形体、材质、表面、灯光、交互，每阶段过门才进下一步。
3. **状态可恢复**：清单 + 证据 + next 命令，中断后能接着跑。
4. **确定性脚本做门，LLM 只做判断**：token 花在视觉判断与代码，不花在验证。
5. **置信度显式**：看不见的地方标低置信，不假装知道。
6. **token 效率**：结构化中间表示，不把图片一股脑塞进上下文。

### 推测（标「推测」）

- 这个仓库的 3D 介质不是我们的；Three.js 进片子就是第二条渲染路径，违反 §3/§4。
- 但它的**质量门工作流**和介质无关，正好补我们 #9/#11 缺的「验收」。
- 细节清单可以直接映射到 L1：发夹、听筒、发、眼——每个身份锚点必须先映射到一个真实的 cell/资产，否则不准开工。
- 「确定性脚本做门、LLM 只做判断」和 video-use 的切点自检、Impeccable 的 detector 是同一个模式：**机器做可判定的检查，模型做需要品味的判断**。
- 可恢复状态对我们这种长周期制作很有用：镜头/习惯的生产不应靠上下文记忆。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **细节清单先于生成** | L1 锚点清单：每个身份特征 → 一个 cell/资产 | 低 |
| 2 | **分阶段门禁** | 片子/资产评审：剪影 → 结构 → 调色板 → 细节 → 动效 → post | 低 |
| 3 | **可恢复状态 + 证据** | 镜头/习惯的生产清单；中断可续 | 低 |
| 4 | **确定性脚本做门、LLM 只判断** | #11 的验收架构；与 video-use/Impeccable 合流 | 低 |
| 5 | **逐区域置信度** | 评审时标「没看清/没验证」，不编造 | 低 |
| 6 | **结构化中间表示** | 与 packed timeline 同构：读结构，不读原图 | 低 |

**明确不吸纳**：

- **Three.js / WebGL 3D**：不是我们的介质；进片子就是第二条渲染路径。
- **animation-ready / rigging**：ADR-0001 明确不做。
- **CS2 / GLB 插件**：与项目无关。
- **网页画廊 / 3D demo**：P2/P3 的另一个产品面，不是片子。
- **为一个镜头引入 3D**：成本与宪章冲突。

### 与宪章 / ADR 的关系

- **§3**：Three.js 是独立渲染器，不是帧缓冲核心。
- **§4**：终端底线是真彩 + 半块；3D 不是终端介质。
- **ADR-0001**：3D/绑骨明确不做。
- **阶段**：工具是 P2；工作流模式可以 P1 用。

### 怎么验证

- 拿 L1-7 / L1-8 / L1-10 写一张细节清单：每个锚点必须映射到一个 cell/资产；映射不上的标「待解决」，不准开工。
- 用分阶段门禁做一段 10 秒样片：剪影 → 结构 → 调色板 → 细节 → 动效 → post，每阶段留一张静帧 + 一句判定。
- 写一个 state.json 记录 3 个镜头的证据；中断后从 next 继续。

## 影响面

- **阶段**：P2（工具）；P1（工作流模式）。
- **模块**：资产/习惯生产、片子验收；不是核心 3D。
- **冲突**：若用 3D 画角色，违反 §3/§4/ADR-0001；只用工作流则不冲突。

## 待确认

- [ ] 要不要给 L1 锚点写一张细节清单？
- [ ] 片子的分阶段门禁要不要现在就定？
- [ ] 我们是否需要考虑任何 3D？（宪章目前是 TUI/字符格）

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与 §3/§4/ADR-0001 有冲突（3D 介质）；Q2 不是决定；Q3 能成句；Q4 P2 工具 / P1 工作流；Q5 产物是「流程 / 清单」→ 候选 task。暂不建票。
