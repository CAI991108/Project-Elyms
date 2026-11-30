---
id: 2026-11-08-008
title: REA 逆向工程 MCP：证据契约与使用边界
captured: 2026-11-08T14:02+08:00
source: 链接
phase: undecided
status: distilled
related: ["docs/CHARTER.md", "docs/inbox/2026-11-08-003-code-rendered-tui-pv.md", "docs/research/2026-11-08-art-asset-sourcing.md"]
---

## 原始材料

> https://github.com/morluto/rea
>
> 发起人原话（2026-11-08）：「继续下一个仓库。」
>
> 仓库自述：Reverse engineer anything with agents, from app behavior down to native binaries. One MCP for reverse engineering across binaries, applications, and runtime behavior.

## 我看到的是什么

- **规模**：441,568 star / 109,237 fork；2026-04-14 建仓，最后 push 2026-11-08（今天）；129 MB、7,616 个文件；TypeScript 为主；**MIT**。
- **形态**：一个 MCP server + CLI + agent skills；把逆向工程工具接给 agent。
- **能分析的目标**：原生二进制（Hopper / Ghidra / IDA / Kuna）、JS/Electron、.NET、Android APK / 设备、固件、模型文件（GGUF / safetensors）、IL2CPP、Godot PCK、WASM、SQLite、崩溃转储、网络抓包、进程行为、PyInstaller、Apple IPS、内核模块等。
- **依赖的外部工具**：Frida、GDB / pwndbg、pwntools、mitmproxy、JADX、JEB、adb、binwalk / unblob、tshark、sigrok 等；REA 本身不安装这些。
- **接入**：Claude Code、Codex、Cursor、Gemini CLI、Grok Build，以及 **DeepSeek Harness**（docs 里给了 dsh 的配置）。
- **skills**：reverse-engineer-anything、rea-tool-design、rea-ci-tests-audit、rea-changelog-update、rea-analysis-optimization。
- **输出契约**：每个结论带 Evidence、coverage、unknowns、limitations；明确区分静态检查与运行时捕获；运行时操作会改目标状态。
- **路由原则**：按目标类型选工具；**如果源码就在手边，不要用 REA**——普通仓库分析就够了。
- **免责声明**：只支持合法分析（安全研究、恶意软件分析、漏洞研究、互操作、软件保存、调试自有软件）；明确不做 DRM / 许可校验 / 反作弊绕过，不做游戏外挂，不做未授权认证绕过，不复制专有软件或其受保护代码与素材。
- **能力组合**：领域契约与 provider 适配器分离；每个 capability 的构造、清理、所有权明确；CLI 与 MCP 复用同一套工厂。

## 机制假设

### 观察

1. **证据优先**：工具返回的不是「结论」，而是「证据 + 覆盖范围 + 未知 + 限制」；agent 再基于这些解释。
2. **目标决定工具**：ASAR、ELF、PE、APK、固件、模型文件各有自己的入口与 provider。
3. **静态与运行时分开**：静态读取不会执行目标；运行时捕获需要授权，且会改状态。
4. **源码优先**：如果目标有源码，REA 明确说不要用它。
5. **红线写进产品**：免责声明把「复制专有代码/素材」「绕过 DRM/反作弊」列为不支持。

### 推测（标「推测」）

- 这个仓库真正的资产是**证据契约 + capability 组合**，不是某个逆向技巧；技巧会过时，契约不会。
- 对我们来说，唯一合法的用法是分析**自有或开源**的产物，或者研究**公开可观察**的行为；拿它去拆《异环》的模型/语音/动画，会同时撞上游戏 ToS、工具免责声明和宪章 §6。
- 它是一个系统权限很深的 MCP（Frida / GDB / adb / mitmproxy）；为一个我们不急需的能力装它，风险大于收益。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **证据契约**（Evidence / coverage / unknowns / limitations） | 研究文档与 agent 报告的格式 | 低 |
| 2 | **源码优先，RE 最后** | 研究纪律：有源码就先读源码，不做二进制 | 低 |
| 3 | **目标路由**（按产物类型选工具） | agent 工具的入口设计 | 低 |
| 4 | **能力组合**（契约 / provider / 生命周期分离） | 如果以后做自己的工具链 | 中 |
| 5 | **授权与影响面清单** | 任何运行时/抓包/设备操作的边界 | 低 |

**明确不吸纳 / 不做**：

- **扒《异环》的模型、语音、动画、UI 资源**：撞游戏 ToS、工具免责声明、宪章 §6；且与「重绘 + 自建音色」的既定口径矛盾。
- **绕过 DRM / 许可校验 / 反作弊**：工具本身明确拒绝。
- **复制专有代码或素材**：同上。
- **把整套 MCP 装进项目环境**：Frida/Ghidra/adb/mitmproxy 权限太深，当前不需要。
- **为「研究她怎么动/怎么说」上二进制逆向**：公开实机录屏 + 官方公开文案已经够用；不够再谈授权。

### 与宪章 / ADR 的关系

- **宪章 §6**：官方素材只作 L3 参照与内部研究；逆向提取出来的模型/语音仍然是官方素材，不能进公开片子。
- **游戏 ToS**：多数游戏禁止逆向；即使法律上存在互操作抗辩，也不等于可以复制资产。
- **声音**：提取语音会叠加声优人格权问题；我们已经决定自建合成音色，这条路不需要逆向。
- **ADR-0001**：无关。

### 怎么验证

- 如果真要用，先写清**目标 + 授权 + 影响面**：只对自有或开源产物，或明确授权的目标。
- 先问「公开行为/源码能不能回答」；不能，再考虑二进制，且只取证据、不复制资产。
- 把证据契约试用到一篇研究文档：每条结论加 Evidence / coverage / unknown。

## 影响面

- **阶段**：undecided；P1 不需要，P2/P3 也未必需要。
- **模块**：研究工具、安全；不是生产管线。
- **冲突**：宪章 §6、游戏 ToS、工具免责声明。
- **与 #7 的关系**：无关；它不产出帧、不产出片子。

## 待确认

- [ ] 你发这个仓库，想逆向的目标是什么？如果是《异环》的资源/语音，这条我建议直接不做。
- [ ] 如果是自有或开源产物，授权范围是什么？
- [ ] 我们需要二进制级证据吗？还是公开行为 + 源码就够？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与宪章 §6 有硬冲突（若目标是官方资源）；Q2 不是决定；Q3 能成句；Q4 undecided；Q5 产物是「分析工具」→ 候选 parked/rejected（游戏资源提取），合法分析用途留 undecided。暂不建票。
- 2026-11-09：**「明确不做：扒《异环》的模型、语音、动画、UI 资源」被发起人推翻（仅限本机研究、不外分发）。** 见 [#24](https://github.com/CAI991108/Project-Elyms/issues/24)：`090_elyms` 5,188 个文件已取到仓库外。宪章 §6 的公开分发红线不变；本条原文保留作历史。
