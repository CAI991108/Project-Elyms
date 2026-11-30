---
id: 2026-11-08-021
title: VoxCPM2：自建音色的上游 —— voice design + Apache-2.0
captured: 2026-11-08T14:26+08:00
source: 链接
phase: P1
status: distilled
related: ["docs/inbox/2026-11-08-013-voicestudio-local-tts.md", "docs/CHARTER.md"]
---

## 原始材料

> https://github.com/OpenBMB/VoxCPM
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：VoxCPM2: Tokenizer-Free TTS for Multilingual Speech Generation, Creative Voice Design, and True-to-Life Cloning.

## 我看到的是什么

- **规模**：41,500 star / 4,738 fork；2025-09-16 建仓，最后 push 2026-11-05；10 MB、82 个文件；Python；**Apache-2.0（权重 + 代码，可商用）**。
- **VoxCPM2**：2B，30 种语言（含日语、中文），**voice design**（文字描述生成音色，无参考音频），可控克隆，48kHz；tokenizer-free 扩散自回归。
- **Voice design 写法**：描述放在文本开头的括号里，例如 (A young woman, gentle and sweet voice)你好；固定 seed 可复现。
- **显存**：~8 GB；RTF 在 RTX 4090 上约 0.30；Nano-vLLM 约 0.13。
- **其他版本**：VoxCPM1.5（0.6B，~6 GB，仅 zh/en，无 design）；VoxCPM-0.5B（~5 GB，仅 zh/en，无 design）。
- **训练/部署**：SFT / LoRA；WebUI；CLI；vLLM / Nano-vLLM OpenAI 兼容服务；llama.cpp-omni GGUF 端侧。
- **风险**：voice design 结果会波动，官方建议生成 1–3 次挑一个；禁止冒充/诈骗；30 语言之外需测试或微调。

## 机制假设

### 观察

1. **voice design 无参考**：描述 + seed + cfg/timesteps，直接生成音色。
2. **三档模型**：2B 才有 design + 30 语言；1.5/0.5B 只做 zh/en TTS。
3. **48kHz 输出**，比 VoiceStudio 默认的 24kHz 更适合成片。
4. **LoRA/SFT**：可以把一个音色 profile 固化下来。
5. **服务化**：vLLM/Nano-vLLM 适合批量台词；GGUF 适合端侧。
6. **Apache-2.0**：权重与代码都可商用。
7. **风险**：design 不稳定；克隆有滥用风险。

### 推测（标「推测」）

- 这是 013 里 VoxCPM2 的上游；直接用上游模型比装 VoiceStudio 更干净：没有 AGPL 外壳、依赖更少。
- 本机 4060 Laptop 8 GB 正好卡在 VoxCPM2 的 ~8 GB 边界；能跑但可能紧。
- 如果跑不动：用云端 GPU 生成候选音色（一次几毛钱），或者只做音色候选 + 固定 seed，不在本机批量跑。
- 1.5/0.5B 不满足 voice design，不能用。
- seed + 描述 + LoRA 可以做出「她的声音」的稳定 profile。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **VoxCPM2 voice design** | 她的自建合成音色；不克隆真人 | 中 |
| 2 | **(描述)文本 + 固定 seed** | 可复现的音色 profile | 低 |
| 3 | **48kHz 输出** | 成片音质 | 低 |
| 4 | **LoRA/SFT** | 固定音色、稳定语气 | 中 |
| 5 | **vLLM 服务** | 批量台词生成 | 中 |
| 6 | **GGUF 端侧** | P3 本地语音 | 低 |
| 7 | **Apache-2.0** | 商用友好 | 低 |

**明确不吸纳**：

- **克隆雨宫天或任何真人**：不做；用 design。
- **VoiceStudio 的 AGPL 外壳**：不需要。
- **1.5/0.5B 当 voice design 用**：它们没有。
- **实时流式**：片子不需要。

### 与 013 的关系

- 013 推荐「VoxCPM2 via VoiceStudio」；021 把外壳去掉，直接用上游模型。
- 013 的引擎许可对比仍然有用；但我们的路径是 **VoxCPM2 上游 + 固定 seed**。
- AGPL 顾虑消失，模型许可变成 Apache-2.0。

### 与宪章 / ADR 的关系

- **§6**：不克隆真人；voice design 是干净路径。
- 不涉及渲染/绑骨。
- **阶段**：P1（片子配音）；P3（端侧语音）。

### 怎么验证

- 装 voxcpm，下载 VoxCPM2；用 3 段描述（日语/中文各一版）生成，固定 seed；量显存、RTF、听感。
- 若 OOM：试更低精度/offload，或租 GPU 生成候选；再决定是否 LoRA。
- 核 model card 与组件条款（MiniCPM-4 backbone、AudioVAE 等），记进资产台账。
- 选一个 voice profile，保存描述 + seed。

## 影响面

- **阶段**：P1（配音）；P3（端侧）。
- **模块**：声音、片子音频、persona 语气。
- **冲突**：8 GB 显存；真人克隆边界。

## 待确认

- [ ] VoxCPM2 在 8 GB 4060 上跑得动吗？
- [ ] 她的声音是日语、中文，还是双语？
- [ ] 要不要 LoRA 固化音色，还是 seed + 描述就够？
- [ ] 片子商用吗？（Apache-2.0 允许，但仍要核组件）

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与宪章 §6 不冲突（design 不克隆）；Q2 不是决定；Q3 能成句；Q4 P1；Q5 产物是「音色 / 管线」→ 候选 prototype。暂不建票。
