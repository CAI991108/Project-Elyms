---
id: 2026-11-08-013
title: VoiceStudio：本地 TTS 与 voice design —— 自建音色的可行路径
captured: 2026-11-08T14:10+08:00
source: 链接
phase: P1
status: distilled
related: ["docs/CHARTER.md", "docs/research/2026-11-08-art-asset-sourcing.md", "docs/inbox/2026-11-08-011-hindsight-agent-memory.md"]
---

## 原始材料

> https://github.com/debpalash/VoiceStudio
>
> 发起人原话（2026-11-08）：「下一个。」
>
> 仓库自述：VoiceStudio is the open-source, fully-local ElevenLabs alternative —— voice cloning, voice design, video dubbing, dictation, transcription & audiobook creation in 646 languages.

## 我看到的是什么

- **规模**：104,092 star / 11,574 fork；2026-04-09 建仓，最后 push 2026-11-08；185 MB、4,715 个文件；Python / TypeScript / Rust / Kotlin / Swift；**AGPL-3.0**。
- **能力**：voice cloning、**voice design**、视频配音、听写、转写、有声书、批量队列、本地 API、MCP、watch folder、AudioSeal 水印。
- **默认引擎**：k2-fsa/OmniVoice。
- **可选引擎**：VoxCPM2、CosyVoice 3、MOSS-TTS、KittenTTS、Kokoro、IndexTTS、dots.tts、Confucius4-TTS、gpt-sovits、sherpa-onnx、MLX-Audio 等。
- **许可分层**：
  - 应用本身 **AGPL-3.0**；商用可以，但按 AGPL 条款；Pro 另售商业许可（闭源构建）。
  - 模型权重、音色、生成输出各有各的许可；Model Manager 逐模型展示。
  - 默认 OmniVoice：**CC-BY-NC**（非商用），另有 Higgs Audio 2、Meta Llama 3 组件。
  - VoxCPM2：**Apache-2.0**（上游 model-card 元数据），支持 voice design，48 kHz，30 种语言（含日语、中文），CUDA / MPS / CPU。
  - CosyVoice3、MOSS-TTS、KittenTTS、Kokoro、dots.tts、Confucius4-TTS：Apache-2.0（元数据）。
  - IndexTTS：other；audio.cpp/Breeze-TTS：权重 research / non-commercial。
- **模型清单的口径**：63 条记录，**没有任何一条标 commercial_use: true**；false 同时覆盖「已知非商用」和「未完成审核」。所以 Apache-2.0 不等于已清权，仍要自己核 model card 与组件条款。
- **voice design**：文字描述直接生成音色，不需要参考音频。VoxCPM2 是唯一「纯文字设计」的引擎；OmniVoice 的 Design 只能从固定属性（性别、年龄、音高、耳语、英语口音、中文方言）里选；MLX 的 Qwen3-TTS 也支持 design，但只在 Apple Silicon。
- **硬件**：VoxCPM2 走 PyTorch/CUDA；本机 RTX 4060 Laptop 8 GB 可能偏紧，要先试。

## 机制假设

### 观察

1. **voice design 是「无参考」路径**：描述 → 音色，不涉及任何真人声纹。
2. **引擎许可差异极大**：默认引擎 CC-BY-NC；VoxCPM2 / CosyVoice3 / MOSS / Kokoro 是 Apache-2.0；IndexTTS other；Breeze 研究用。
3. **应用 AGPL**：可以本地用、可以商用（按 AGPL），但把代码并进我们的项目就会传染。
4. **模型清单只做披露**：没有一条通过商用清权；false ≠ 禁止，但也不等于许可。
5. **本地 API / MCP / 批量**：可以把「剧本 → 语音」接进片子管线。
6. **水印**：AudioSeal provenance watermark；是否可选需要确认。

### 推测（标「推测」）

- 对我们要的「自建合成音色、不克隆雨宫天」，**VoxCPM2 的 voice design 是最干净的路径**：Apache-2.0、日语/中文、48 kHz、无需参考音频。
- 默认 OmniVoice 是个陷阱：CC-BY-NC 意味着公开片子只能非商用；如果以后要商单/付费观看，得换引擎。
- AGPL 的处理方式应是**把 VoiceStudio 当独立本地工具**：生成 WAV，再进我们的管线；不 vendor 代码、不把它托管成服务。
- 8 GB 显存是实际门槛；VoxCPM2 可能能跑，但速度和稳定性要实测。

### 对我们的启发（可吸纳清单）

| # | 可吸纳 | 用在哪 | 成本 |
| --- | --- | --- | --- |
| 1 | **voice design（VoxCPM2）** | 她的自建合成音色；文字描述 + 固定 seed 保证一致性 | 中 |
| 2 | **按许可选引擎** | 公开片子避开 CC-BY-NC 的 OmniVoice | 低 |
| 3 | **本地 API / MCP / 批量** | 剧本 → 逐句 TTS → WAV 的管线 | 中 |
| 4 | **模型许可清单** | 我们的资产台账：引擎、权重、输出分开记 | 低 |
| 5 | **consent 纪律** | 只做 design，不 clone 真人 | 低 |
| 6 | **AGPL 边界** | 独立工具，不并代码 | 低 |
| 7 | **AudioSeal 水印** | 确认是否可选；若强制，片子要不要接受 | 低 |
| 8 | **watch folder / 批量** | 多句台词批量生成 | 低 |

**明确不吸纳**：

- **克隆雨宫天或任何真人声线**：没有许可；且我们已经决定自建音色。
- **默认 OmniVoice 出公开片子**：CC-BY-NC。
- **把 AGPL 代码并进仓库**：传染。
- **Pro / Cloud**：不需要。
- **Electron 应用本体**：我们只用它的引擎能力。

### 与宪章 §6 / 声音口径的关系

- 宪章 §6：声纹公开前单独过一遍；我们已经重定为「自建合成音色，不克隆雨宫天」。
- VoxCPM2 voice design 正好满足「自建」：没有参考音频、没有真人声纹。
- 但 Apache-2.0 是上游元数据，不等于完整清权；仍要核 model card、组件条款、输出使用范围，并记进资产台账。
- AGPL 是应用层约束，不是输出层；用工具生成 WAV 不改变我们的代码许可，但不要把应用代码并进来。

### 怎么验证

- 本地装 VoiceStudio，切到 VoxCPM2；用 3 段文字描述生成 3 个音色候选（年轻女性、温暖、轻微沙哑；日语/中文各一版），记录显存、耗时、听感。
- 确认 AudioSeal 水印是否可选；如果强制，评估对片子的影响。
- 核 VoxCPM2 的 model card 与组件条款；记进资产台账。
- 固定 seed + 固定描述，验证同一音色能否稳定复现。

## 影响面

- **阶段**：P1（片子配音）；P3（语音交互、实时 TTS）。
- **模块**：声音、persona、片子后期。
- **冲突**：OmniVoice CC-BY-NC；应用 AGPL；真人克隆的许可边界。
- **与 #7 的关系**：声音是片子的一个输入；它不属于出片管线，但会进 #11 的音频验收。

## 待确认

- [ ] 片子是纯非商用，还是可能商用/接商单？这决定 CC-BY-NC 引擎能不能用。
- [ ] 她的声音是日语、中文，还是双语？
- [ ] VoxCPM2 在 8 GB 4060 上跑得动吗？速度能不能接受？
- [ ] AudioSeal 水印是否可选？如果强制，接受吗？
- [ ] 要不要固定一个 voice profile（seed + 描述）作为「她的声音」？

## 分流记录

- 2026-11-08：raw → distilled。判定树初判：Q1 与宪章 §6 不冲突（design 不克隆）；Q2 不是决定；Q3 能成句；Q4 P1；Q5 产物是「音色 / 管线」→ 候选 prototype。暂不建票，等本轮投稿批量结算。
