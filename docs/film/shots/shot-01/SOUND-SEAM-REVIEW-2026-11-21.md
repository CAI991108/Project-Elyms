# Shot 1 声音 / 接缝 / P3 之外复核（2026-11-21）

> **2026-11-21 15:42 注**：本文测的是 v0.0.1（带 BGM 的 base）。v0.0.2 的 base 已按 #40
> 改成 **silent（无 BGM）**，BGM 只做 preview；shot1→shot2 的 20 ms 洞和 loudnorm
> 留到 #40 的连续 BGM 混音。本文的帧账/接缝结论仍适用于 v0.0.1。

> 范围：**shot1 的 BGM、4.94 内部接缝、shot1→shot2 成片接缝，以及 P3（WEIGHTS）
> 窗口之外的整体时间线**。不重看 P3 的数值（已在 P1/P2 收口）。
> 基线：
> - base：`work/shot1/renders/shot1-full-1080p-bgm.mp4`（583 f / 19.4333 s 视频 / 19.45 s 音频）
> - 成片：`work/film/renders/elyms-shot1-6-1080p-voice-bgm.mp4`（2369 f / 78.997 s）
> - A mix：`work/film/renders/elyms-shot1-4-1080p-voice-bgm-v4.mp4`（成片 shot1–4 的来源）
>
> 生成物在 `work/shot1/review/{audio,seam}/` 与 `work/film/review/seam/`（本地，不进 git）。
> 本文件只记录实测；不重复宪章 §6 的许可口径。

---

## 0. 一分钟结论

1. **base 的 BGM 很安静，成片的 shot1 很热。** base 积分 **-17.5 LUFS / LRA 10.7 /
   TP -6.0**；成片 shot1 段 **-14.2 LUFS / LRA 2.9 / TP -1.0**。相差 **3.3 LU**，
   而且成片把 intro/body 的动态压掉了（LRA 10.7 → 2.9）。文档写的
   「shot1–5 保留 loudnorm -16 / TP -1.5 / LRA 7」**和实测不符**。
2. **4.94 内部接缝不是「丢掉接缝重复帧」**。master 保留了 seg1 f147 和 seg2 f0
   （对各自源的 PSNR 43.9 / 40.7 dB），丢的是 **seg2 最后一帧 f435**（对 f434 42.6 dB，
   对 f435 34.2 dB）。两段 148+436=584，成片 583，少的是最后一帧，不是接缝帧。
   文档 `docs/film/shots/shot-01/README.md` 的「合成时丢掉拼接处的重复帧」需要改。
3. **shot1→shot2 成片接缝有一处 ~20 ms 静音**：成片 19.455–19.475 的 5 ms RMS
   是 0.0056 → 0.0000 → 0.0000 → 0.0000 → 0.0005；19.480 才回到 0.0345。
   A mix 里也有同样的洞，所以不是 1–6 mux 造成的，是 **shot1–4 A 的 shot1→shot2
   音频接缝**漏了 crossfade/pad。
4. **shot1→shot2 视频实际切在 19.4667，不是 19.433**：f583 还是 shot1，f584 才是
   shot2。成片里 shot1 段是 **584 帧**（README 写 583；shot2 的起点相应前移 1 帧，
   总帧 2369 不变）。视频比规格晚 1 帧（33.3 ms），音频洞正好落在切点上。
5. **4.94 的画面是硬切，不是无缝**：seg1 f147 vs seg2 f0 的 PSNR 只有 **24.2 dB**；
   两处可见跳变：p2 从 `pose-04 clearng` 变 `pose-04 clear`（一个字，P1-2b 重录后
   会消失）；角色从 **pose-04-idle** 变 **pose-04-talk**（嘴型/下巴跳）。
6. **声音的 big hit 不在 4.94，在 5.25。** 4.94 是 intro→body 的起点（RMS 0.0005 →
   0.095）；真正的大瞬态在 **5.25**（RMS 0.289–0.333）。角色右移从 **5.24** 起，
   正好压在这个 hit 上；4.94 的切和 5.24 的移动是**两拍**，不是一拍。这个设计是好的，
   但文档把 4.94 说成「第一条鼓点」会让 review 误判。

---

## 1. BGM 实测

### 1.1 响度

| 对象 | 积分 | LRA | True Peak | 备注 |
| --- | --- | --- | --- | --- |
| base `shot1-full-1080p-bgm` | **-17.5 LUFS** | 10.7 LU | -6.0 dBFS | 未做 loudnorm；intro 很轻 |
| 成片 shot1 段（0–19.45） | **-14.2 LUFS** | 2.9 LU | -1.0 dBFS | A mix 已经过 limiter/loudnorm；比文档的 -16 热 1.8 LU |
| 目标（README 口径） | -16 LUFS | 7 LU | -1.5 dBFS | 成片 shot1 不满足；#11 母版要重定 |

- base 的 TP -6.0 有 4.5 dB 余量；成片 -1.0 只有 0.5 dB 余量（相对 -1.5 目标超了 0.5 dB）。
- 成片的 LRA 2.9 说明 A mix 的动态被压得很平；base 的 intro/body 对比在成片里被削掉。
- 如果 #11 母版继续按 -16 / -1.5 / LRA7，成片 shot1 要先回到 base 的动态，再做 loudnorm；
  不能直接在 -14.2 的 A mix 上再压。

### 1.2 intro / body

- 0–4.85 的 5 ms RMS 基本在 **0.0001–0.0009**（约 -60 dBFS 以下）；4.93 才到 0.0227，
  4.95 到 0.0951，5.25 到 0.333。
- 也就是说 **前 4.9 s 几乎听不见**，4.94 的切是 intro→body 的入口；这不是「鼓点前有轻微拨号音」，
  是「几乎静音 → body」。
- 5.25 的大瞬态和 5.24 的角色右移对齐；4.94 的切只落在 intro→body 的第一下。
- **审阅问题**：前 4.9 s 的近乎静音是有意的吗？如果是，成片的 loudnorm 把它抬起来
  （LRA 2.9）会破坏这个对比；如果不是，base 的 intro 需要加一点底噪/拨号音。

### 1.3 事件 vs 峰值

| 视觉事件 | 成片 t | 最近的 BGM 峰值 | 差 | 判断 |
| --- | --- | --- | --- | --- |
| 4.94 切 | 4.94 | intro→body，4.95 RMS 0.095 | +0.01 | ✅ 对齐 |
| 角色右移 | 5.24 | 5.25 RMS 0.289 | +0.01 | ✅ 对齐（大 hit） |
| 菜单打开 | 5.61 | 5.70 RMS 0.288 | +0.09 | 可接受（不是硬 sync 点） |
| 插入 Aether 列 | 7.54 | 7.09 RMS 0.265 | -0.45 | 偏离；BGM 密集，非硬 sync |
| APPLY | 12.34 | 12.16 RMS 0.291 | -0.18 | 可接受 |
| 角色回左 | 12.84 | 12.62 RMS 0.271 | -0.22 | 可接受 |
| VOICE 出现 | 13.29 | 13.54 RMS 0.297 | +0.25 | 可接受 |
| 终局三列 | 13.49 | 13.54 RMS 0.297 | +0.05 | ✅ 对齐 |
| pose-05 | 15.81 | 15.86 RMS 0.266 | +0.05 | ✅ 对齐 |
| pose-04 | 18.74 | 18.16 / 19.09 | ±0.35–0.58 | BGM 密集，非硬 sync |

> 结论：**只有 4.94 和 5.24/5.25 是结构 sync 点**；其余事件落在密集的 body 里，
> 不必逐个对峰值。真正要修的是 1.1/1.2 的 loudness 和 3 的音频洞。

---

## 2. 4.94 内部接缝

### 2.1 帧与 PSNR

| 对比 | PSNR | 说明 |
| --- | --- | --- |
| master f147 vs seg1 f147 | **43.92 dB** | master 保留了 seg1 最后一帧 |
| master f148 vs seg2 f000 | **40.65 dB** | master 保留了 seg2 第一帧 |
| seg1 f147 vs seg2 f000 | **24.22 dB** | 接缝是硬切，不是重复帧 |
| master f582 vs seg2 f434 | **42.60 dB** | master 最后一帧 = seg2 f434 |
| master f582 vs seg2 f435 | **34.22 dB** | seg2 f435 被丢掉 |

- 两段 148 + 436 = 584；master 583；丢的是 **seg2 f435**，不是接缝处的重复帧。
- `stitch.py` 的 `trim=end_frame=583` 确实丢最后一帧；文档把原因写成「接缝重复帧」是错的。
- master 视频 19.4333 s（583/30），音频 19.45 s；最后 16.7 ms 只有音频，视频保持 f582。
  这是 **半帧尾巴**，不是接缝问题，但会让 19.45 的音频和 19.4333 的视频在播放器里
  差 16.7 ms。

### 2.2 接缝画面

`work/shot1/review/seam/seam-sheet.png`（3×2，含 PSNR 标签）。

- **p2 文本 pop**：seg1 f147 是 `pose-04 clearng`，seg2 f0 是 `pose-04 clear`。
  P1-2b 的 `phase(t).ljust(15)` 重录后会消除；v0.0.1 base 里仍在。
- **角色 pose pop**：seg1 尾帧是 `pose-04-idle`，seg2 首帧是 `pose-04-talk`；
  s1-147 嘴闭，s2-000 嘴开。文档说 seg2「接 seg1 尾帧，pose-04-talk」，
  但 seg1 的尾帧 unit 其实是 `pose-04-idle`。这是 **4.94 硬切上的嘴型跳**。
  如果这是「醒来开口」的设计，保留；如果要无缝，seg2 应该从 pose-04-idle 起，
  或在 4.94 加 0.1 s 的 crossfade/glitch 遮住。
- **status bar**：两边都是 `00:04.88`；seg2-old 从 4.88 起，12.5 Hz 重绘；
  4.94 后才跳到 4.94。0.06 s 的滞后，几乎看不到。
- **p3 旧值**：两边都是 v0.0.1 的 `8x GPU / sm_120 / 32768 MiB`；
  P1/P2 重录后会一起变成新值，接缝不会再有 p3 的 pop。

---

## 3. shot1→shot2 成片接缝

### 3.1 视频切点

- 成片 f583（19.433）**仍然是 shot1**；f584（19.467）才是 shot2 第一帧。
  实际视频切点 = **19.4667**，不是 README 的 19.433。
- 成片里 shot1 段 = **584 帧**（f0–f583）；README 写 shot1 583 / shot2 208。
  总帧数 2369 不变，差的是 shot1→shot2 的 1 帧；shot2→shot3 的实际切点也以帧号为准。
- 原因在 **A mix**（`elyms-shot1-4-1080p-voice-bgm-v4.mp4`）：A 的 shot1 段已经是
  584 帧；1–6 只是 stream copy 继承。比 base 多出的 1 帧来自 A 的组装（CFR/`fps=30`
  补齐或 A 源本身；具体点在 A 的组装脚本），所以视频切点晚 1 帧。
- 修法：A 的 shot1→shot2 切点用 583 f（19.4333）或把 shot1 的 19.45 s 音频裁到
  19.4333；同时把 shot2 的 208 f 补回。

### 3.2 音频洞

成片/A mix 的 19.400–19.520 5 ms RMS：

| t | RMS | 说明 |
| --- | --- | --- |
| 19.445 | 0.1018 | shot1 音频还在 |
| 19.450 | 0.1087 | 最后一个有声音的 5 ms |
| 19.455 | 0.0056 | 掉下去 |
| 19.460 | 0.0000 | 静音 |
| 19.465 | 0.0000 | 静音 |
| 19.470 | 0.0000 | 静音 |
| 19.475 | 0.0005 | 还没回来 |
| 19.480 | 0.0345 | shot2 音频起来 |

- **19.455–19.475 ≈ 20 ms 静音**，正好在 19.4667 的视频切点上。
- A mix 里也有，所以不是 1–6 mux；是 shot1–4 A 的 shot1→shot2 音频接缝
  （shot2 的 AAC priming / 没有 crossfade）。
- 修法：在 A 的 shot1→shot2 音频加 **5–10 ms crossfade**，或用 PCM 拼接 + 5 ms
  fade（和 1–6 的 A/B/C join 一样），把 19.455–19.480 填平。
- 这是这条 review cut 的 **P0 声音接缝**；20 ms 在全黑/画面切点上很可能听成一个小掉音。

### 3.3 画面

`work/film/review/seam/film-seam-sheet.png`（f582–f585）。

- f582/f583 是 shot1 的 VOICE/AUDIO/RENDER 终局；f584/f585 是 shot2 首帧，
  仍然是同一桌面，但 VOICE 位置出现一个深色聊天框（`aether // clear` / `elyms`）。
- 这是 shot2 的聊天框在 shot1 终局布局上打开，属于设计内的连续；不是穿帮。
- 但 f583 的 `00:14.47` 和 f582 的 `00:14.37` 说明它不是上一帧的复制，而是
  shot1 多出来的 1 帧；和 3.1 的 584 f 一致。

---

## 4. P3 之外的整体时间线（声音对齐）

- **4.94 切**：intro→body 的入口；切在 body 第一下，不是 big hit。
- **5.24 角色右移**：压在 5.25 的大瞬态上，这是全片最强的「画面/声音」对齐。
- **5.61 菜单 / 7.54 插入 / 12.34 APPLY / 12.84 回左**：都落在 body 的密集峰值附近
  （±0.1–0.45 s），不是硬 sync 点；BGM 本身没有明显空拍，所以不需要逐个吸附。
- **13.49 终局三列 / 15.81 pose-05**：和 13.54/15.86 的峰值差 0.05 s，很准。
- **18.74 pose-04**：最近的峰值在 18.16/19.09，差 0.35–0.58 s；这是全片尾部，
  BGM 在 19.09 还有一个 0.302 的峰，正好接 shot1→shot2 的切点（19.4667 在它之后）。
- **结论**：P3 之外的内容在节奏上没有系统性问题；真正的两个硬问题是
  **3.2 的 20 ms 音频洞**和 **3.1 的 1 帧切点漂移**，加上 **1.1 的 loudness 口径**。

---

## 5. 优先级与建议

### P0 · 成片声音接缝

| # | 问题 | 证据 | 建议 |
| --- | --- | --- | --- |
| S0-1 | A mix / 成片在 19.455–19.475 有 ~20 ms 静音，正好在 shot1→shot2 切点 | 5 ms RMS 0.0056→0→0→0→0.0005→0.0345 | 在 A 的 shot1→shot2 加 5–10 ms crossfade 或 PCM 5 ms fade；重出 A，再重出 1–6 |
| S0-2 | 成片 shot1→shot2 视频切点 19.4667（584 f），不是 19.433（583 f） | f583 仍是 shot1，f584 是 shot2 | 让 A 的 shot1 段保持 583 f，或把 shot1 音频裁到 19.4333；shot2 段按 base 的 208 f 补齐 |

### P1 · base / 文档

| # | 问题 | 证据 | 建议 |
| --- | --- | --- | --- |
| S1-1 | base BGM -17.5 LUFS / LRA 10.7 / TP -6.0；成片 shot1 -14.2 / 2.9 / -1.0；文档写 -16 / 7 / -1.5 | ebur128 两条 | 定一个口径：base 是否预归一？成片 shot1 是否重做 loudnorm？#11 母版前必须定 |
| S1-2 | `docs/film/shots/shot-01/README.md` 说 583 = 584 −「接缝重复帧」 | master f147/f148 都在；丢的是 seg2 f435 | 改成「丢 seg2 最后一帧；接缝 f147/f148 都保留」 |
| S1-3 | 4.94 接缝 p2 `clearng` → `clear` | seam-sheet | P1-2b 重录后消失；v0.0.1 base 里仍在，若复用旧 base 要后期遮 |
| S1-4 | 4.94 角色 pose-04-idle → pose-04-talk，嘴型跳 | s1-147 vs s2-000 | 确认是「醒来开口」的设计，还是要在 4.94 加 crossfade/glitch |

### P2 · 观感

| # | 问题 | 备注 |
| --- | --- | --- |
| S2-1 | 前 4.9 s 几乎静音（RMS < 0.001） | 如果成片 loudnorm 抬起来（LRA 2.9），intro 的「安静 → 爆」对比会没了；确认要保哪个 |
| S2-2 | 5.25 的 big hit 比 4.94 大很多 | 4.94 是切，5.24 是移动；两拍设计是好的，文档把 4.94 叫「第一条鼓点」会误导 |
| S2-3 | 成片 shot1 的 TP -1.0，目标 -1.5 | #11 母版留 0.5 dB 余量；review cut 可以先不改 |

---

## 6. 复跑

```sh
# 4.94 内部接缝帧与 PSNR
cd work/shot1/review/seam
ffmpeg -i master.mp4 -vf "select='eq(n,147)'" -frames:v 1 m-147.png
ffmpeg -i m-147.png -i s1-147.png -lavfi psnr -f null -

# 响度
ffmpeg -i work/shot1/renders/shot1-full-1080p-bgm.mp4 -filter_complex "ebur128=peak=true" -f null -
ffmpeg -t 19.45 -i work/film/renders/elyms-shot1-6-1080p-voice-bgm.mp4 -filter_complex "ebur128=peak=true" -f null -

# 接缝音频 5 ms RMS
ffmpeg -i work/film/renders/elyms-shot1-4-1080p-voice-bgm-v4.mp4 -vn -ac 1 -ar 48000 -f f32le - | ...
```

- 5 ms RMS 脚本：读 mono PCM，按 240 samples 一窗算 RMS；本轮的 `shot1-mono.wav` 在
  `work/shot1/review/audio/`，A mix 的 mono 在 `work/film/review/seam/a-mono.wav`。
- 帧计数：`ffprobe -select_streams v:0 -count_frames -show_entries stream=nb_read_frames`。

## 7. 产物

| 文件 | 内容 |
| --- | --- |
| `work/shot1/review/audio/waveform.png` | 0–19.45 的波形 + 视觉事件线 |
| `work/shot1/review/audio/hit-zoom.png` | 4.50–5.50 放大：4.94 切 / 5.25 hit |
| `work/shot1/review/audio/spectrogram-raw.png` | 0–19.45 频谱图 |
| `work/shot1/review/seam/seam-sheet.png` | 4.94 接缝 6 帧 + PSNR |
| `work/film/review/seam/film-seam-sheet.png` | shot1→shot2 f582–f585 + 切点/音频洞注记 |

## 8. 边界

- 声音只做**测量**，没有做主观试听；20 ms 音频洞的「听感」仍建议发起人戴耳机过一遍。
- 成片 shot1 的 loudness 是 A mix 的测量；A mix 的内部 loudnorm/limiter 参数没有在
  本文件展开，见 `tools/film/assemble_shot1_6.py` 和上一版 1–4 脚本。
- 视频切点用帧号量；如果播放器/容器把 19.4333 和 19.45 的尾巴按不同方式处理，
  以解码帧为准。
- P3 窗口的数值已在 P1/P2 收口；本文件只把它当「P3 之外」的边界，不重复。
