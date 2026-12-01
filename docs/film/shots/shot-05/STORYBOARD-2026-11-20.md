# Shot 5 分镜 / 舞台画布 · 2026-11-20

> 状态：**v0.0.1 base / 1080p**（v2 合成 + 真实 shell bar）。保留真实 Omarchy 顶栏布局；舞台/btop/
> nvim/主题卡/剪贴板/标注器回到最初合成的清晰版本；全亮 Elyms1 画布；`好呀` 承接；
> c02-02 live cam；标注窗拖拽回弹；SFX；branding/screensaver 文字居中修正。
>
> **v0.0.1 注**：顶栏保留真实 shell bar 布局，**不再画故事里的 Elyms 小部件**；
> 下文涉及“顶栏小部件 / 点一下在的”的拍点是旧概念，执行以
> `work/shot5/base/v0.0.1/` 为准。照片墙/自拍卡/`Elyms is here` toast 保留。
> 段 5 = 0:56.38–1:11.61，15.230 s / 30 fps / 457 帧时间轴（编码 456 帧）。
> 概念与时间拆分见 [CONCEPT-2026-11-20.md](CONCEPT-2026-11-20.md)；
> 预览代码：[tools/shot5/prototype_shot5.py](../../../../tools/shot5/prototype_shot5.py)；
> SFX 生成：[tools/shot5/make_sfx.py](../../../../tools/shot5/make_sfx.py)。

## 0. 一句话

Elyms 把 Omarchy 的功能当成街角小把戏，在 **shot4 刚换好的 Elyms1 桌面** 上表演；
用户拿截图当相机拍她，先拍到一张她出糗的抓拍，气得她要删；用户没删，反而把这张照片
留成 ASCII 屏保、照片墙和顶栏小部件——「我把你留下来了」。

- **开场 0.000–0.300**：接 shot4 最后一张 friendship 窗口雨；光标点中央 `[ 好呀 ]`
  （852,745），所有窗口向按钮收束、白闪，露出同一张 Elyms1 壁纸。
- **seg1 56.380–63.762（222 帧）「拍」**：玻璃摊位 + 舞台 + 三张截图 + 抓拍 +
  剪贴板/标注/OCR + 标注窗拖拽回弹 + 保存。
- **seg2 63.762–71.610（235 帧）「留」**：坏照片钉墙 → ASCII → 屏保 → 照片墙叠在
  Elyms1 壁纸上 → 顶栏小部件 → 自拍。

## 1. 舞台画布（1920×1080）

```
背景：shot4 seg2-07.45.png（1920×1080，全亮原图；不调暗、不模糊）
┌────────────────────────────────────────────────────────────────────┐
│ 顶栏 0–26：真实 Omarchy shell bar（workspace/日期/时间/天气）+ 剧情字  │
├──────────────────────────────┬─────────────────────────────────────┤
│                              │  omarchy theme   │  btop // nvim    │
│   舞台 stage://elyms         │  1040–1480       │  1500–1860       │
│   110,92 – 1010,940          │  92–420          │  92–420          │
│   c2 pose 实时渲染            ├──────────────────┼──────────────────┤
│   900×848 玻璃窗              │  clipboard       │  branding //     │
│                              │  1040–1480       │  screensaver     │
│                              │  440–740         │  1500–740        │
├──────────────────────────────┴──────────────────┴──────────────────┤
│ SHOTS 01 · 拍立得 ×N · PRINT SCREEN            keycap 提示           │
│ 电影条 110,956 – 1860,1044                                          │
└────────────────────────────────────────────────────────────────────┘
```

- **背景**：seg1/seg2 都用 shot4 参考帧 `seg2-07.45.png` 的全亮 Elyms1；
  **不调暗、不模糊、不压暗角**；玻璃 pane 用自己的深色 backplate/描边保证可读。
- **顶栏**：真实 Omarchy shell bar（26 px，从 workspace 9 的 1920×1080 区域录屏裁出），
  保留真实 workspace/日期/时间/天气布局；在它上面只叠 `stage://elyms ● REC` /
  `desktop://first-day ● KEPT` 的剧情字。
- **舞台**：900×848 玻璃直播窗；标题 `stage://elyms` + `● LIVE`；c2 帧 `contain`
  居中，余下用同帧模糊 cover；每 4 行一条 9% 黑 scanline；下沿 `TAKE 01/04` +
  `frame 0000`。
- **四个摊位**：主题卡（7 张真 preview）、btop/nvim（bars + colors.toml）、
  剪贴板（照片堆）、品牌/屏保招牌（`I USE ARCH BTW`）。沿用 shot4 的 glass/chrome。
- **电影条**：每拍一张截图就滑出一张拍立得；卡面是 c2 帧 + 白边 + `shot_00N.png` + 时间。
- **光标**：白色箭头 + 四角取景框；按快门时闪白/对焦圈；开场点 `好呀` 时只显示箭头。
- **keycap**：底部浮层，按 `PRINT SCREEN` / `SUPER + CTRL + V` / `SUPER + CTRL + W` 亮一下。
- **色板**：Elyms1 的粉紫/青色 + `#07040e` 压暗；拍立得暖白 `#f6f1ec`；
  成功/保留薄荷绿，删除珊瑚红。

## 1.1 实拍实验（v1；最终只保留顶栏）

> v1 曾把真实 foot stage TUI / btop / nvim 合成进画面；发起人看后判定
> **seg1 的 live cam 太糊、颗粒太重**，不如最初合成的清晰版本。因此 v2：
> **只保留真实 shell bar 的顶部布局**（从 workspace 9 的 1920×1080 区域录屏里裁 26 px），
> 舞台/btop/nvim/主题卡/剪贴板/标注器全部回到合成版。
> 0.30 的硬切也取消：合成版不需要跨源硬切，直接走 `好呀` 收束 → 舞台 boot。

本机 DP-2 是 3440×1440；不录全屏，也不录 workspace 整屏。做法：

- 临时切到 **workspace 9**、Elyms 主题 + Elyms1 壁纸；
- 在 workspace 9 上开真实窗：
  - `foot` stage TUI（c2 半块字符，900×848，font 6）→ 真实终端；
  - `foot` btop（360×328，font 6）→ 真实 btop；
  - `foot` nvim（440×300，font 8）打开 `colors.toml` → 真实 nvim；
  - 真实顶栏（Elyms 主题，26 px）。
- 用 `gpu-screen-recorder -w region -region 1920x1080+263+0` 录 **1920×1080 区域**
  （monitor 原点 x=263；不是 3440 全屏），再按窗格/故事需要截取；
- seg2 的 host cam 单独开一个 640×432 的真实 foot c02-02 TUI，用
  `-region 640x432+373+92` 录，裁到 640×432；
- 捕获脚本在 `work/shot5/archive/v1-real-base/capture/`（不进 git）；脚本 `finally` 恢复原 workspace、
  `catppuccin` 主题和 Nanally 壁纸；
- v1 合成时：seg1 用真实 scene 录屏做 base；seg2 用全亮 Elyms1 + 真实 host cam；
  主题卡/剪贴板/标注器/ASCII 屏保/照片墙仍是离线 overlay。
- **v2 只取 scene 录屏顶部 26 px 作为真实 shell bar**；其余用合成版。

> 这样既保留 3440 屏上的真实 Omarchy 窗格，又不用把 3440 全屏硬塞进 1920 画布。

## 2. c2 pose 分配（8 个单元都用上）

| 单元 | 原生格 | 帧 | 用在哪 | 表演 |
| --- | --- | --- | --- | --- |
| `c02-pose-01-idle` | 160×138 / 90 | 0.75–1.38 | seg1 开场 | 站在舞台上，拿法杖，等镜头 |
| `c02-pose-04-real` | 160×138 / 70 | 1.38–2.31 / 自拍卡 | 第一段表演 + 自拍卡 | 举法杖、笑、摆拍 |
| `c02-pose-05-real` | 160×138 / 28 | 2.31–3.23 | 第二个把戏 | 法杖举到额头、闭眼、脸红；主题卡翻色 |
| `c02-pose-02-real` | 160×138 / 23 | 3.45–3.68 / **7.38–15.23** | 快门冻结 + **seg2 live cam 全程** | 23 帧短段做 glitch；seg2 一直「讲话」的 live cam |
| `c02-pose-08-idle` | 160×144 / 90 | 3.23–3.45 / 3.68–3.95 | 抓拍本体 | 3/4 侧、半睁眼——「我看起来好无聊」 |
| `c02-pose-07-idle` | 160×194 / 90 | 3.95–5.08 | 被拍到后的反应 | 闭眼、张嘴、气鼓鼓 |
| `c02-pose-06-idle` | 160×194 / 90 | 5.08–7.38 / 顶栏 | 近景 / 顶栏小部件 | 睁眼、看着用户；小部件里是她的近景 |
| `c02-pose-09-idle` | 160×108 / 90 | 照片墙 / 自拍 | 全身、伸手、右上小面板 | 照片墙里的全身卡；自拍卡的备选 |

- **seg2 live cam 固定 `c02-pose-02-real`**：640×432 host cam、600×520 桌面
  live cam、320×220 屏保 live cam 都用它，循环「讲话」的 23 帧。
- **c2 帧没有 alpha**，所以不抠像：她始终在「舞台窗 / 拍立得 / live cam」里。
  窗就是舞台；紫网格保留。
- c2 和 shot1–4 的 `pose-01…06` 不是同一套；shot5 把她当「舞台上的真人」。

## 3. 四句 / 两段

| # | 歌词 | 起 | 止 | 拍 | 帧 |
| --- | --- | --- | --- | --- | --- |
| — | `[ 好呀 ]` / 窗口收束 | 56.380 | 56.680 | 0.65 | 0–8 |
| 1 | We took some pictures by the corner store | 56.380 | 60.070 | 8 | 0–110 |
| 2 | You said "Don't post that, oh I look so bored" | 60.070 | 63.762 | 8 | 111–221 |
| 3 | I will keep it anyway, keep it anyway | 63.762 | 67.455 | 8 | 222–331 |
| 4 | Cause I like having you, having you around | 67.455 | 71.147 | 8 | 332–442 |
| — | 气口 / 下一句引子 | 71.147 | 71.610 | 1 | 443–456 |

- **seg1 = 前两句**：56.380–63.762，7.382 s / 16 拍 / **222 帧**（0–221）。
- **seg2 = 后两句 + 1 拍尾**：63.762–71.610，7.848 s / 17 拍 / **235 帧**（222–456）。
- 剪接切点：**63.762（帧 222）**；第 2 句一落、第 3 句一进的正拍。

## 4. 开场 + seg1 逐拍（0.000–7.382）

| 相对 t | 帧 | c2 | 画面 / 动作 | 字 / 声 |
| --- | --- | --- | --- | --- |
| 0.000 | 0 | — | shot4 最后一张 friendship 窗口雨；光标从右下移到中央 `[ 好呀 ]` | SFX click（0.08） |
| 0.080 | 2 | — | 点击 `[ 好呀 ]`；白闪；窗口向按钮收束 | 收束 whoosh（0.10） |
| 0.300 | 9 | 01 | 露出同一张 Elyms1 壁纸；真实 shell bar 出现；摊位/舞台开始亮 | 顶栏 pop |
| 0.750 | 22 | 01 | 舞台长到 900×848；Elyms 拿法杖站在里面 | 无字 |
| 1.385 | 42 | 04 | 她举法杖、笑；光标变成取景框 | keycap `PRINT SCREEN` 亮 |
| 1.850 | 56 | 04 | 第一张：快门闪白；拍立得 `shot_001.png` 滑进电影条 | 快门 click |
| 2.308 | 69 | 05 | 第二个把戏：法杖举到额头、闭眼、脸红；主题卡翻色 | 轻柔 whoosh |
| 2.770 | 83 | 05 | 第二张：`shot_002.png` | 快门 click |
| 3.231 | 97 | 08 | 她转到 3/4 侧、半睁眼——「无聊」的那一帧 | — |
| 3.450 | 104 | 02→08 | 第三张抓拍：快门冻结 0.23 s，c2-02 短段制造半帧 glitch；大卡 `shot_003.png` 居中 | `frame 0x1A // eyes closed` |
| 3.690 | 111 | 07 | 第 2 句进；她发现抓拍，扑向镜头 | 气泡 `别发那张！我看起来好无聊` |
| 4.150 | 125 | 07 | 她伸手挡镜头；光标后退 | 卡轻微 tilt |
| 4.280 | 128 | 07 | `SUPER + CTRL + V`：剪贴板历史扇形展开，坏照片在最上面 | keycap 亮；`> bored` |
| 4.620 | 139 | 06 | 标注器 `omasnap // annotate` 打开；用户在她脸上画心 | 工具列 / OCR 面板 |
| 5.150 | 155 | 06 | 框选 `I look so bored`，OCR 抽到剪贴板 | `OCR → clipboard` |
| 5.550 | 167 | 06 | **她抓住标注窗标题栏往左拖 70 px / 上 18 px**；窗口跟着走，`✥` 在标题栏 | 拖动 spring |
| 5.760 | 173 | 06 | 窗口**橡皮筋回弹**，过冲几像素再落回原位 | 回弹 spring |
| 6.320 | 190 | 06 | 用户点 `KEEP` 而不是 `DELETE` | toast `saved to ~/Pictures/Screenshots`；chime |
| 6.750 | 203 | 06 | 她看卡片，又看用户；小小地笑 | 气泡 `……这张，真的留着？` |
| 7.382 | 222 | — | **硬切 seg2** | 第 3 句进；switch whoosh |

## 5. seg2 逐拍（63.762–71.610，222–456）

> 下表 `相对 t` 是**相对 seg2 起点 63.762**；绝对时间 = 63.762 + 相对 t。
> 帧号 = 222 + round(相对 t × 30)。

| 相对 t | 帧 | c2 | 画面 / 动作 | 字 / 声 |
| --- | --- | --- | --- | --- |
| 0.000 | 222 | 02 | 坏照片钉在 Elyms1 壁纸前；左侧 **c02-02 live cam** 640×432；右 transcode 终端 | `$ cp shot_003.png ~/Pictures/keeps/` |
| 0.068 | 224 | 02 | transcode 命令逐行出现 | `$ omarchy transcode ascii ...` |
| 0.768 | 245 | 02 | ASCII 预览从照片上长出来 | `cells 160×90 · 14,400` |
| 1.848 | 277 | 02 | **全屏 ASCII 屏保**：`I USE ELYMS BTW`；右下 c02-02 live cam | `[ any key to wake ]` |
| 2.648 | 301 | 02 | 屏保淡出；照片墙叠在 Elyms1 壁纸上 | 全局 alpha 回收 |
| 2.768 | 305 | 02 | 桌面变成「她的」：Elyms1 + 照片墙 + 顶栏小部件；左下 c02-02 live cam | `SUPER + CTRL + W` keycap |
| 3.693 | 332 | 02 | 第 4 句进；她看四周，发现到处都是自己 | 气泡 `……嗯，我也喜欢有你在这里。`（4.068 起） |
| 4.068 | 344 | 02 | 气泡完整可读；live cam 一直讲话 | 气泡停留到 4.968 |
| 4.968 | 371 | 04 | 用户拍最后一张「我们」的自拍；selfie 卡落进照片墙 | `shot_006.png` / `14:47:03`；0.1 s 白闪 |
| 6.168 | 407 | 06 | 顶栏小部件脉冲；`Elyms is here` toast | `she kept the photo`；chime |
| 7.385 | 443 | 02 | 1 拍尾：照片墙 + 自拍卡 + 小部件静止；光标 blink | 无字 |
| 7.638 | 451 | 02 | 15.02 s 起轻微淡出到黑（预览用；成片可改硬切 shot6） | — |
| 7.848 | 457 | — | 段尾 | — |

### 5.1 实际 30 fps 收口

- seg2 到 71.610 是 235 帧；最后 1 拍 = **绝对 14.767–15.230**
  （seg2 相对 7.385–7.848）只做：
  - 照片墙 + 自拍卡 + 顶栏小部件静止；
  - live cam 继续 c02-02 讲话；
  - 15.02–15.23 轻微淡出到黑（预览用；成片可改硬切 shot6）。

## 6. 视觉语法（和 shot1–4 的延续）

- **桌面背景**：真实 Elyms1 壁纸，不是抽象渐变/夜市；shot4 换好的主题直接承接。
  玻璃摊位/舞台是叠在壁纸上的窗口，不是另一张壁纸。
- **窗口 chrome**：沿用 shot4 的 glass（`#11111B` / alpha 232 / 1px `#45475A` /
  圆角 12–18）；舞台是「直播窗」，标题栏 `● LIVE`。
- **拍立得**：白边 + 终端标题栏 + caption；这是 shot5 新增的「实体照片」层。
- **keycap**：shot4 的主题 picker 有键位提示；shot5 把键位做成可亮的 keycap。
- **c2 紫网格**：保留，不抠像；它是「舞台/相机」的纹理，不是要隐藏的背景。
- **ASCII**：屏保全屏 160×90 cell（12 px/格），从 c02-06 生成；live cam 仍然是 c02-02。
- **转场**：开场 `好呀`/窗口收束 0.30 s；seg1→seg2 硬切 63.762；屏保进出 0.16 s
  全局 alpha；自拍 0.1 s 白闪；结尾 0.2 s 淡出。
- **标注窗拖拽**：窗口整体平移（-70,-18）→ 0.20 s 弹簧回弹，过冲几像素；
  不是旋转/形变，先验证动作可读性。

## 7. 声音

- **BGM**：源曲 56.380–71.610，底噪下垫；无 voice。
- **SFX**（合成，见 `tools/shot5/make_sfx.py`）：
  - 0.080 click（好呀）；0.100 收束 whoosh
  - 1.850 / 2.770 / 3.450 / 12.350 shutter + card slide
  - 4.280 clipboard pop；4.620 annotation pop
  - 5.550 / 5.760 drag/spring
  - 6.320 save chime
  - 7.382 scene switch whoosh
  - 8.150 / 8.300 / 8.450 ASCII tick
  - 9.230 CRT/whoosh；10.150 wake pop + chime
  - 13.550 notification chime
- 峰值约 -13 dBFS，BGM 0.85；SFX 是「试试看」的版本，可整体调低/删。
- `window/toast SFX` 指的是：窗口弹入的短 pop/tick、toast 的轻 chime、
  快门/卡片滑动、屏保开关的 CRT/whoosh。它们让玻璃 UI 有「实体感」，不是音乐。

## 8. 资产 / 代码 / 预览

### 8.1 资产

- 画布：`work/shot4/seg2/stills/seg2-07.45.png`（全亮 Elyms1 1920×1080；
  预览副本 `work/shot5/assets/elyms1-bg.png`）。
- 壁纸源：`~/.config/omarchy/themes/elyms/backgrounds/Elyms1.jpg`
  （预览副本 `work/shot5/assets/Elyms1.jpg`）。
- shot4 尾帧：`work/shot4/friendship/b2/friendship-b2-1080p.mp4` 最后一帧
  （预览副本 `work/shot5/assets/shot4-last.png`；`[ 好呀 ]` 在 852,745）。
- c2 pose：`assets/bundles/shot0-2026-11-13/units/c02-pose-01-idle` /
  `-02-real` / `-04-real` / `-05-real` / `-06-idle` / `-07-idle` /
  `-08-idle` / `-09-idle`。
- 主题卡：`/usr/share/omarchy/themes/{catppuccin,tokyo-night,nord,catppuccin-latte}/preview.png` +
  `~/.config/omarchy/themes/{elyms,nanally,stellarblade}/preview.*`。
- 字体：JetBrainsMono Nerd Font / Noto Sans CJK（shot4 同一套）。

### 8.2 代码

- `tools/shot5/prototype_shot5.py` — **v0.0.1 最终合成器**（全亮 Elyms1 + 真实 shell bar + 合成 pane）。
- `tools/shot5/prototype_real.py` — v1 实拍 base 合成器（对照，不采用）。
- `tools/shot5/capture_real.py` — workspace 9 实拍捕获（v2 只用它裁真实 shell bar）。
- `tools/shot5/stage_tui.py` — 真实 foot 里的 c2 半块字符 TUI（v1 实验）。
- `tools/shot5/make_sfx.py` — SFX stem 生成器（numpy + wave）。
- 依赖：`work/shot2/.venv/bin/python`（Pillow 13 / numpy 2.5）。

### 8.3 预览产物（本机 work/，不进 git）

- `work/shot5/base/v0.0.1/shot5-v0.0.1-1080p-bgm.mp4` — **当前 v0.0.1 base（主）**：
  1920×1080 / 30 fps / 456 帧（编码）/ BGM + SFX。
- `work/shot5/preview/shot5-v0.0.1-720p-preview.mp4` — 720p 快速预览。
- `work/shot5/contact/shot5-contact.jpg` / `work/shot5/preview/shot5-preview.gif` — contact/GIF。
- `work/film/renders/elyms-shot1-5-1080p-voice-bgm.mp4` — 已接进 shot1–5
  （71.618 s；56.367→56.380 接缝，0.06 s acrossfade）。
- `work/shot5/archive/v1-real-base/real/shot5-real-v1-1080p-bgm-sfx.mp4` — v1 实拍 base 对照（舞台太糊，已不采用）。
- `shot5-v0.3-1080p-bgm-sfx.mp4` — 更早的全 mock pane 对照。
- `shot5-sfx.wav` / `shot5-sfx-events.json` — SFX stem 与事件表。
- `work/shot5/archive/v1-real-base/real/stills/shot5-real-*.png` — 24 张 1080p 关键帧。

## 9. 验收点（请发起人看）

1. **开场承接**：shot4 窗口雨 → 点 `好呀` → 收束到按钮 → 露出 Elyms1 壁纸；够不够顺？
2. **真实 shell bar**：26 px 真实顶栏布局保留；剧情字叠在中间。够不够「她活在 Omarchy 里」？
3. **合成 pane**：舞台/btop/nvim 回到清晰合成版；和真实 bar 混在一起是否协调？
4. **c2 live cam**：seg2 一直用 c02-02 讲话；和 seg1 的表演 pose 区分得开吗？
5. **标注窗拖拽**：5.55–5.95 的「拖走 → 回弹」；动作读得懂吗？要不要更夸张？
6. **branding/screensaver 文字**：v2 已把 `I USE ARCH BTW`/`(doge)` 居中到 pane
   内容区；0.6/9.5 两处看是否还有位移。
7. **SFX**：快门/窗口/toast/spring 的音量和质感；要不要再轻/再重/删掉？
8. **结尾密度**：照片墙 + 自拍卡 + `Elyms is here`；会不会太满？
9. **仍不加 voice**：确认。

## 10. 已知简化

- 标注窗拖拽是**整体平移 + 弹簧回弹**，没有旋转/拉伸/形变；先验证动作可读性。
- v0.0.1 合成：舞台/btop/nvim/主题卡/剪贴板/标注器是清晰合成版；只有顶栏是真实 shell bar。
- 真实顶栏显示的是捕获时刻的真实时间（20:25），不是故事里的 14:32。
- 真实 shell bar 没有 Elyms 小部件；v0.0.1 不再加小部件，保留真实布局。
- v1 的真实 foot stage TUI 因为 900×848 / font 6 下颗粒太重，已不采用。
- 1080p master 已出；720p 只用于快速预览。
- c2 pose 循环是简单取模；成片可按拍点做更细的 hold/loop。
- SFX 是合成音，不是最终混音；可以整体调低/删。
- 开头 `好呀` 用的是 shot4 B2 最后一帧的抽帧；成片应直接用 shot4 母版尾帧。

## 11. 关联

- 概念/时间拆分：[CONCEPT-2026-11-20.md](CONCEPT-2026-11-20.md)
- 段卡：[shot-05.md](../shot-05.md)
- 原始灵感：[2026-11-20-003-shot-05-omarchy-playdate](../../inspiration/2026-11-20-003-shot-05-omarchy-playdate.md)
- shot4 窗口语法：[CONCEPT-2026-11-20.md](../shot-04/CONCEPT-2026-11-20.md)
- c2 单元卡：[2026-11-13-shot0-clip02-poses-card.md](../../../archive/handoff/2026-11-13-shot0-clip02-poses-card.md)
