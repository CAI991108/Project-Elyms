# Handoff：内容束到 Arch（2026-11-11）

> 目的：Windows 出的内容单元，在 Arch 上直接可用。

## 已经进 git 的

| 路径 | 是什么 |
| --- | --- |
| `assets/bundles/chatbox-2026-11-10/` | 契约 v2 bundle：3 units / 18 帧 / 约 9.1 MB |
| `tools/habit/scenes/*.json` | 三个 scene：半身 / 全身 / 特写 |
| `tools/habit/habit.py` + `chatbox.py` | 产出工具（`scale`、`layout: portrait`） |
| `docs/habit/*.md` | 三张动作表 |

单元：

| slug | 画幅 | 单帧 | public | license |
| --- | --- | --- | --- | --- |
| `elyms-chatbox-2026-11-10` | 320×90 cell（320×180 px） | 172 KB | true | unlicensed |
| `elyms-chatbox-full-2026-11-10` | 320×120 cell（320×240 px） | 230 KB | true | unlicensed |
| `elyms-chatbox-portrait-2026-11-10` | 550×336 cell（550×672 px） | 1.11 MB | true | unlicensed |

官方短片 00:28–00:37 的量化版（不是重绘），源 sha256 `fa5afe8e…`。
高清 960×360 已按发起人 2026-11-11 决定取消；最大画幅是特写 550×336。

## Arch 上两步

```bash
git -C "$HOME/Project Elyms" pull
python "$HOME/ElymsPrism/tools/check_bundle.py" "$HOME/Project Elyms/assets/bundles/chatbox-2026-11-10"
```

期望：`OK: 3 unit(s), 18 frame(s), contract 2.0, bundle sha256 ca7719ab…`。

全量（13 个 bundle）：

```bash
for b in "$HOME/Project Elyms/assets/bundles"/*/; do
  python "$HOME/ElymsPrism/tools/check_bundle.py" "$b" || exit 1
done
```

期望：13 个 bundle 全 `OK`；逐 bundle 的 sha 见 `assets/bundles/README.md` 的总览表。

## 后续（2026-11-11 起）

- 6 段 clip 拆成 6 张票，各产各的 bundle（`assets/bundles/clip-NN-…`）；动画单元 fps 默认 30，L1 用 ≤160×90 cell。
- **2026-11-12：6 段已全部落地**（13 bundles / 27 units / 740 帧 / 约 116.5 MB，含 6 段透明键版），Arch pull 后按上面全量命令校验即可。
- 全部落地后可以做一次合并（一个 bundle 装多个 unit），避免引擎分多次加载。

## clip 序列（2026-11-11 / 11-12）

| 路径 | 是什么 |
| --- | --- |
| `assets/bundles/clip-01-2026-11-11/` | 3 units / 72 帧 / 12.3 MB；纯肖像，无聊天窗 |
| `assets/bundles/clip-01-cutout-2026-11-11/` | 1 unit / 60 帧 / 4.95 MB；洋红键透明背景 |
| `assets/bundles/clip-02-2026-11-11/` | 3 units / 76 帧 / 15.9 MB；纯肖像，无手机聊天窗 |
| `assets/bundles/clip-02-cutout-2026-11-11/` | 1 unit / 60 帧 / 5.2 MB；洋红键透明背景 |
| `assets/bundles/clip-03-2026-11-11/` | 3 units / 76 帧 / 15.9 MB；纯肖像，无存档菜单 / 右下角 Y 聊天小窗 |
| `assets/bundles/clip-03-cutout-2026-11-11/` | 1 unit / 60 帧 / 5.2 MB；洋红键透明背景，亮度 40 + 多边形 |
| `assets/bundles/clip-04-2026-11-11/` | 3 units / 76 帧 / 12.75 MB；纯肖像特写，无窗口蓝框 / 字幕 / 录制鼠标 |
| `assets/bundles/clip-04-cutout-2026-11-11/` | 1 unit / 60 帧 / 4.95 MB；洋红键透明背景 |
| `assets/bundles/clip-05-2026-11-11/` | 3 units / 31 帧 / 11.5 MB；纯肖像特写，抬手遮眉 |
| `assets/bundles/clip-05-cutout-2026-11-11/` | 1 unit / 15 帧 / 1.24 MB；洋红键透明背景 |
| `assets/bundles/clip-06-2026-11-11/` | 3 units / 76 帧 / 15.17 MB；只留 Elyms 特写，无紫发少年 / 窗口 / 字幕 |
| `assets/bundles/clip-06-cutout-2026-11-11/` | 1 unit / 60 帧 / 4.95 MB；洋红键透明背景，固定剪影 |

clip-02 三个单元：

| slug | 画幅 | 帧 / fps | 说明 |
| --- | --- | --- | --- |
| `elyms-clip02-portrait-anim-160x90-2026-11-11` | 160×90 cell（160×180 px） | 60 / 30 | 9.0–10.88 s 真实逐帧动效 |
| `elyms-clip02-portrait-pose-320x120-2026-11-11` | 320×120 cell（320×240 px） | 8 / 1 | 8 个离散姿态，4:3 胸像 |
| `elyms-clip02-portrait-pose-550x336-2026-11-11` | 550×336 cell（550×672 px） | 8 / 1 | 同 8 个姿态，1:1 特写 |

```bash
python "$HOME/ElymsPrism/tools/check_bundle.py" "$HOME/Project Elyms/assets/bundles/clip-02-2026-11-11"
```

期望：`OK: 3 unit(s), 76 frame(s), contract 2.0, bundle sha256 2453da45…`。

cutout 版单独校验：

```bash
python "$HOME/ElymsPrism/tools/check_bundle.py" "$HOME/Project Elyms/assets/bundles/clip-02-cutout-2026-11-11"
```

期望：`OK: 1 unit(s), 60 frame(s), contract 2.0, bundle sha256 f8f1b987…`。

### clip-03

3 units / 76 帧 / 15.9 MB；源是 `03_01m58s-02m08s.mp4`（239 帧 / 9.97 s）。

| slug | 画幅 | 帧 / fps | 说明 |
| --- | --- | --- | --- |
| `elyms-clip03-portrait-anim-160x90-2026-11-11` | 160×90 cell（160×180 px） | 60 / 30 | 1.6–3.57 s 真实逐帧动效 |
| `elyms-clip03-portrait-pose-320x120-2026-11-11` | 320×120 cell（320×240 px） | 8 / 1 | 8 个离散姿态，4:3 胸像 |
| `elyms-clip03-portrait-pose-550x336-2026-11-11` | 550×336 cell（550×672 px） | 8 / 1 | 同 8 个姿态，1.62 倍放大特写 |

```bash
python "$HOME/ElymsPrism/tools/check_bundle.py" "$HOME/Project Elyms/assets/bundles/clip-03-2026-11-11"
```

期望：`OK: 3 unit(s), 76 frame(s), contract 2.0, bundle sha256 3ff29716…`。

### clip-03 cutout

1 unit / 60 帧 / 5.2 MB；同一批 60 帧的洋红键透明版，帧数 / 时序 / 取景与 `clip-03-2026-11-11` 的 160×90 动画一致。

| slug | 画幅 | 帧 / fps | 说明 |
| --- | --- | --- | --- |
| `elyms-clip03-portrait-cutout-anim-160x90-2026-11-11` | 160×90 cell（160×180 px） | 60 / 30 | 洋红键 `#FF00FF`；算法抠像，已知边界见动作表 |

```bash
python "$HOME/ElymsPrism/tools/check_bundle.py" "$HOME/Project Elyms/assets/bundles/clip-03-cutout-2026-11-11"
```

期望：`OK: 1 unit(s), 60 frame(s), contract 2.0, bundle sha256 7b8a98ff…`。

构建：`python tools/habit/cutout_poly.py --spec tools/habit/scenes/elyms-clip03-portrait-cutout-anim-160x90-2026-11-11.json --out assets/bundles/clip-03-cutout-2026-11-11 --work work/habit/build`。

### clip-04

3 units / 76 帧 / 12.75 MB；源是 `04_02m37s-02m42s.mp4`（120 帧 / 5.00 s）。
只留 Elyms 肖像特写：窗口蓝框、字幕、录制鼠标都不进帧；不是整段故障场景。

| slug | 画幅 | 帧 / fps | 说明 |
| --- | --- | --- | --- |
| `elyms-clip04-portrait-anim-160x90-2026-11-11` | 160×90 cell（160×180 px） | 60 / 30 | 2.85–4.62 s 真实逐帧（张臂 / 凝视 / 右眼裂纹），末尾 6 帧 hold |
| `elyms-clip04-portrait-pose-320x120-2026-11-11` | 320×120 cell（320×240 px） | 8 / 1 | 8 个离散状态，4:3 胸像 |
| `elyms-clip04-portrait-pose-550x240-2026-11-11` | 550×240 cell（550×480 px） | 8 / 1 | 同 8 个状态，1:1 原生特写 |

```bash
python "$HOME/ElymsPrism/tools/check_bundle.py" "$HOME/Project Elyms/assets/bundles/clip-04-2026-11-11"
```

期望：`OK: 3 unit(s), 76 frame(s), contract 2.0, bundle sha256 721298fb…`。

550×240 不是笔误：550×672 的取景必然把源里 y≈570 的录制鼠标带进画面，按发起人「可适当调整 cell」改矮，保住 550 宽 + 1:1。
身体姿态只有 3 种（合掌 / 抬手 / 张臂），8 个状态把表情 / 头部 / 故障叠层一起记。

透明键版单独校验：

```bash
python "$HOME/ElymsPrism/tools/check_bundle.py" "$HOME/Project Elyms/assets/bundles/clip-04-cutout-2026-11-11"
```

期望：`OK: 1 unit(s), 60 frame(s), contract 2.0, bundle sha256 23f3e765…`。
背景一律 `#FF00FF` 当透明键；抠像走 `mask_mode: "cool"`（亮度 + 冷色判定 → 最大连通块 → 填洞 → 腐蚀 1 px），不装模型。

### clip-05

3 units / 31 帧 / 11.5 MB；源是 `05_02m45s-02m51s.mp4`（143 帧 / 5.96 s）。
只留 Elyms 肖像特写：手群 / 闪电 / 故障条纹留在背景，存档弹窗（`是否读取存档？` + YES）、多重残影、故障压脸帧都不进帧；不是整段手群故障场景。

| slug | 画幅 | 帧 / fps | 说明 |
| --- | --- | --- | --- |
| `elyms-clip05-portrait-anim-160x90-2026-11-11` | 160×90 cell（160×180 px） | 15 / 30 | 3.58–4.17 s 真实逐帧（站立 → 抬手遮眉 → 放下），末尾 5 帧 hold |
| `elyms-clip05-portrait-pose-320x120-2026-11-11` | 320×120 cell（320×240 px） | 8 / 1 | 8 个离散状态，4:3 胸像 |
| `elyms-clip05-portrait-pose-550x336-2026-11-11` | 550×336 cell（550×672 px） | 8 / 1 | 同 8 个状态，1:1 原生特写（不放大） |

```bash
python "$HOME/ElymsPrism/tools/check_bundle.py" "$HOME/Project Elyms/assets/bundles/clip-05-2026-11-11"
```

期望：`OK: 3 unit(s), 31 frame(s), contract 2.0, bundle sha256 177865e5…`。

身体姿态只有 2 种（站立 / 抬手遮眉）：这段是快速故障蒙太奇，干净窗口只有 0.0–0.4 / 1.0 / 3.58–4.17 s；8 个状态按「头部 + 眼 + 手」记。
没取「双手捂耳」（2.4–2.95 s，故障条纹把脸切碎）、多重残影（不止一个她）、结尾推近（存档弹窗压脸）。

#### clip-05 cutout

`clip-05-cutout-2026-11-11` 是同一批 15 帧的洋红键透明背景版：1 unit / 15 帧 / 1.24 MB，bundle sha `cd6ef9c8…`。

```bash
python "$HOME/ElymsPrism/tools/check_bundle.py" "$HOME/Project Elyms/assets/bundles/clip-05-cutout-2026-11-11"
```

期望：`OK: 1 unit(s), 15 frame(s), contract 2.0, bundle sha256 cd6ef9c8…`。

抠像走 `tools/habit/cutout_glitch.py`（不装模型）。已知边界：手边的青/品红玻璃碎片保留（源片叠在她手前的故障特效）、边缘二值、底部裁切线、边框少量故障条。

### clip-06

3 units / 76 帧 / 15.17 MB；源是 `06_02m56s-03m07s.mp4`（261 帧 / 10.89 s）。
只留 Elyms 特写：票正文原写「紫发少年」，实际这段在少年（X）与 Elyms（Y）之间对切；少年镜头、窗口边框、标题栏、字幕都不进帧。

| slug | 画幅 | 帧 / fps | 说明 |
| --- | --- | --- | --- |
| `elyms-clip06-portrait-anim-160x90-2026-11-11` | 160×90 cell（160×180 px） | 60 / 30 | 2.40–4.37 s 真实逐帧（微笑 / 数据故障 / 说话 / 眨眼+故障条） |
| `elyms-clip06-portrait-pose-320x120-2026-11-11` | 320×120 cell（320×240 px） | 8 / 1 | 8 个离散状态，4:3 面部特写 |
| `elyms-clip06-portrait-pose-550x336-2026-11-11` | 550×336 cell（550×672 px） | 8 / 1 | 同 8 个状态，1:1 特写 |

```bash
python "$HOME/ElymsPrism/tools/check_bundle.py" "$HOME/Project Elyms/assets/bundles/clip-06-2026-11-11"
```

期望：`OK: 3 unit(s), 76 frame(s), contract 2.0, bundle sha256 5c4f52a4…`。

取景从 y=70 起，避开标题栏与字幕；动画最后 0.6 s 是故障条压眼的闭 → 睁 → 闭闪断，循环接缝是硬切，不是无缝循环。

### clip-06 cutout

1 unit / 60 帧 / 4.95 MB；同一批 60 帧的洋红键透明版，帧数 / 时序 / 取景与 `clip-06-2026-11-11` 的 160×90 动画一致。

| slug | 画幅 | 帧 / fps | 说明 |
| --- | --- | --- | --- |
| `elyms-clip06-portrait-cutout-anim-160x90-2026-11-11` | 160×90 cell（160×180 px） | 60 / 30 | 固定剪影掩膜 + 洋红键 `#FF00FF` |

```bash
python "$HOME/ElymsPrism/tools/check_bundle.py" "$HOME/Project Elyms/assets/bundles/clip-06-cutout-2026-11-11"
```

期望：`OK: 1 unit(s), 60 frame(s), contract 2.0, bundle sha256 2d0b6753…`。

构建：`python tools/habit/cutout_static.py --spec tools/habit/scenes/elyms-clip06-portrait-cutout-anim-160x90-2026-11-11.json --out assets/bundles/clip-06-cutout-2026-11-11 --work work/habit/clip-06-cutout`。
掩膜：`tools/habit/masks/elyms-clip06-portrait-160x180.ppm`（白=保留）。已知边界：顶部 / 两侧发梢被裁、故障条留在剪影内、底部颈部裁切线。

## 关联

- 契约：`ElymsPrism/docs/CONTRACT.md`
- 素材规则与例外：`assets/README.md`、`docs/spec/050-assets.md`（S-005）
- 播放/格式输入：`docs/spec/060-playback-format.md`
