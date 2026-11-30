---
id: 2026-11-08-024
title: Voicebox：MIT 的本地 voice studio，Qwen VoiceDesign 可做自建音色
captured: 2026-11-08T14:29+08:00
source: 链接
phase: P1
status: distilled
related: ["docs/inbox/2026-11-08-013-voicestudio-local-tts.md", "docs/inbox/2026-11-08-021-voxcpm2-upstream-voice-design.md", "docs/CHARTER.md"]
---

## 原始材料

> https://github.com/jamiepine/voicebox
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：The open-source AI voice studio. Clone, dictate, create.

## 我看到的是什么

- **规模**：60,027 star / 7,537 fork；2026-01-25 建仓，最后 push 2026-10-07；64 MB、633 个文件；TypeScript / Python / Rust；**MIT**。
- **形态**：本地 voice studio，Tauri（不是 Electron）；8 个 TTS 引擎：
  - Qwen3-TTS 0.6B / 1.7B（10 语言：英/中/日/韩/德/法/俄/葡/西/意）；
  - **Qwen VoiceDesign**：文字描述 → 音色，无参考音频；
  - Qwen CustomVoice：预置音色 + 自然语言语气控制；
  - Chatterbox Multilingual（23 语言）、Chatterbox Turbo（情感/副语言标签）；
  - LuxTTS（~1 GB VRAM，48 kHz）、TADA、Kokoro（50 预置音色）。
- **功能**：voice profile 管理、post-processing（pitch/reverb/delay/chorus/compressor/filter）、无限长分块、Stories 多轨、Whisper 听写、MCP agent voice（voicebox_speak）、voice personalities + 本地 Qwen3 LLM、REST API + MCP。
- **平台**：macOS MLX、Windows CUDA、Linux 源码构建、AMD ROCm、Docker。
- **许可**：应用 MIT；各引擎模型许可需逐个核（Kokoro Apache-2.0；Qwen3-TTS 待核；Chatterbox/TADA/LuxTTS 待核）。

## 机制假设

### 观察

1. **Voice design**：Qwen VoiceDesign，无参考；10 语言含日语。
2. **多引擎**：按语言/质量/显存选；Qwen 0.6B/1.7B 比 VoxCPM2 2B 小。
3. **Voice profile**：保存/复用设计出的音色；也可用生成的样本作参考（合成音色，不是真人）。
4. **后期**：pedalboard 效果；适合语音润色。
5. **MCP agent voice**：P3 的「她能说话」接口。
6. **Voice personalities + 本地 LLM**：L2 情境人格；P3。

### 推测（标「推测」）

- Voicebox 可能是 P1 最实用的语音工具：MIT、UI、voice design、小模型、后期、profile。
- Qwen3-TTS 1.7B 可能比 VoxCPM2 2B 更适合 8 GB；需实测。
- Qwen VoiceDesign 支持日语；好。
- 音色一致性用 profile 比每次调 seed 更稳。
- 模型许可是主要风险；Qwen3-TTS/Chatterbox/TADA/LuxTTS 要逐个核。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **Qwen VoiceDesign** | 自建音色；不克隆真人 | 中 |
| 2 | **Voice profile** | 多句台词的一致性 | 低 |
| 3 | **多引擎按语言/显存** | 日语/中文/轻量 | 低 |
| 4 | **Post-processing** | 成片语音润色 | 低 |
| 5 | **MCP agent voice** | P3 语音交互 | 低 |
| 6 | **Voice personalities + 本地 LLM** | L2 人格 | 中 |
| 7 | **MIT 应用** | 许可更宽松 | 低 |

**明确不吸纳**：

- **克隆真人**：不做；用 voice design。
- **听写/STT**：片子不需要。
- **Tauri 应用当我们的产品**：不是我们的介质。
- **未核实的模型许可**：先核再用。

### 与 013 / 021 的关系

- 013 VoiceStudio：AGPL，默认 OmniVoice CC-BY-NC；VoxCPM2 通过外壳。
- 021 VoxCPM2：Apache-2.0 模型，2B，30 语言，~8 GB。
- 024 Voicebox：MIT 应用，Qwen VoiceDesign，模型更小，UI/profile/后期；模型许可待核。
- P1 最实用可能是 024；许可最干净是 021。两者做同题对比。

### 与宪章 / ADR 的关系

- **§6**：不克隆真人；voice design 是干净路径。
- **阶段**：P1（配音）；P3（语音交互）。

### 怎么验证

- Linux 源码构建或 Docker；选 Qwen VoiceDesign；日语/中文各生成 3 段；存 profile；量显存/耗时。
- 核 Qwen3-TTS 模型许可；记录。
- 和 VoxCPM2 同题对比，按质量/显存/许可选。

## 影响面

- **阶段**：P1（配音）；P3（agent voice）。
- **模块**：声音、片子音频、persona。
- **冲突**：模型许可；8 GB 显存。

## 待确认

- [ ] 哪个引擎的许可可接受？
- [ ] 日语、中文，还是双语？
- [ ] Qwen VoiceDesign 在 8 GB 上跑得动吗？
- [ ] 要不要 voice profile 保证一致性？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与 §6 不冲突；Q2 不是决定；Q3 能成句；Q4 P1；Q5 产物是「音色 / 管线」→ 候选 prototype。暂不建票。
