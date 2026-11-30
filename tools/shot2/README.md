# shot2 —— Shot 2 的制作管线（First Contact）

Shot 2 是 0:19.45–0:26.38 的 6.93 s 段，**2560×1440 / 30 fps**（v0.0.2）。
这一版是**离线逐帧合成**：角色帧取自 `assets/bundles/shot0-2026-11-13` 的
`pose-04-idle` / `pose-04-talk` / `pose-06-talk`，终端 UI 与特效由 Pillow 逐帧绘制，
ffmpeg 编码。它不是 foot/Hyprland 实拍，但保留了 shot1 的 Catppuccin 玻璃、
常驻扫描线/摩尔纹、角色卡纹理和 30 fps 节奏。

场景写在 1920×1080 设计坐标里，`profile.py` 的 1440p profile 把所有 Canvas 坐标、
字号、面板、裁切按 **4/3** 画到 2560×1440；不是把 1080p 成片拉大。

**v0.0.2 2K（2026-11-21）**：base = `voice` + `silent`；BGM 只出 preview；
起幅 = shot1 v0.0.2 尾帧；tag `shot2-v0.0.2`。
**v0.0.1（2026-11-19）**：1080p voice+BGM / BGM-only 两版；tag `shot2-v0.0.1`；
过程物在 `work/shot2/archive/2026-11-19-pre-v0.0.1/`。

## 跑一次

```sh
# 依赖：Python 3.14 + Pillow + numpy + ffmpeg；字体 JetBrainsMono NF / Noto Sans CJK SC
python3 -m venv work/shot2/.venv
uv pip install --python work/shot2/.venv/bin/python pillow numpy

cd tools/shot2
../../work/shot2/.venv/bin/python render.py --still 2.7     # 单帧
../../work/shot2/.venv/bin/python render.py --stills        # 关键帧 + 接触表
../../work/shot2/.venv/bin/python render.py --video --preview   # 1440p silent + 720p
../../work/shot2/.venv/bin/python voice_mix.py                  # voice base + BGM preview
../../work/shot2/.venv/bin/python post.py                       # 关键帧 / 接触表 / poster
../../work/shot2/.venv/bin/python make_index.py                 # 索引 + 720p + contact
../../work/shot2/.venv/bin/python make_index.py --check         # 定稿校验
```

产物在 `work/shot2/renders/`（不进 git）：

| 文件 | 说明 |
| --- | --- |
| `shot2-first-contact-1440p-voice.mp4` | **base**：H.264 + 两段 voice（无 BGM） |
| `shot2-first-contact-1440p-silent.mp4` | 无音轨，供后期配音 |
| `shot2-first-contact-1440p-bgm-preview.mp4` | 只做审阅：voice + BGM |
| `shot2-first-contact-1440p-720p-preview.mp4` | voice base 的 720p |
| `stills-2k/shot2-final-*.png` · `shot2-contact-final.png` | 关键帧与接触表（`post.py`） |

## 文件

| 文件 | 是什么 |
| --- | --- |
| `profile.py` | 1080p / 1440p 两套常量；4/3、角色卡锚点、旧 pane、输出名 |
| `render.py` | CLI：单帧 / 关键帧 / 视频 / 720p 预览；只出 silent 画面 |
| `post.py` | 从 master 抽关键帧、拼接触表、出两张 poster |
| `make_index.py` | 出 `assets/shot2/v0.0.2-1440p/` 索引：MANIFEST + contact + stills + 720p |
| `voice_mix.py` | 两段语音 → voice base；BGM 只出 preview |
| `scene.py` | 主时间线：清场、角色右移、builder、chatbox、hello、greeting、post；2K 由 profile 缩放 |
| `characters.py` | 读 shot0 角色帧、缩放、扫描线/摩尔纹/块 corrupt/RGB fringe |
| `hello.py` | “hello hello”特效字：像素字、渐变、glow、色差、乱码锁字 |
| `tui.py` | Pillow 版 TUI 工具箱：面板、玻璃、文字、徽章、进度条、波形 |
| `palette.py` | Catppuccin Mocha |
| `paths.py` | 仓库根 / work 路径 |

## 时间线（30 fps）

| t | 动作 |
| --- | --- |
| 0.00 | **shot1 尾帧**（逐像素继承） |
| 0.03–0.18 | `clear --all` HUD；三块旧 pane 被暗色 slab 向下覆盖 |
| 0.25–0.65 | 角色卡从左侧滑到右侧；614×1037 → 600×1012，0.65 浮在右侧 |
| 0.72–1.55 | builder HUD 打出构建日志；chatbox 从 680×380 长到全画布 |
| 0.88–1.06 | chatbox 玻璃淡入；右侧 foot 面板出现 |
| 1.55–2.05 | 角色从浮动位置平滑缩进 510×860 的 foot 面板；capture 框跟随；1.96–2.12 面板 chrome 淡入 |
| 1.55–2.02 | 对话流、输入框就位；输入框逐字打出 `hello hello` |
| 2.02 | SEND 闪一下，消息发出 |
| 2.28 | `hello-trim.mp3` 进入；2.31–2.98 发声，和 2.95 的锁字对齐 |
| 2.05–2.95 | 大字从乱码逐字锁定成 **hello hello**；2.70–2.94 白闪 + 色差 |
| 2.95–3.20 | 消息落定、read 回执、reaction、播放器波形；**chatbox 成形共 2.48 s** |
| 3.35 | 角色切回 pose-04（打招呼）；第一条中文气泡从乱码锁定；3.36 s 问候语音进入 |
| 4.0–4.4 | `镜头对面的人，你好呀。` 可读；voice chip `00:03` |
| 5.72–6.06 | 第二条气泡 `你叫什么名字？`（等语音；现在只有字） |
| 5.96–6.68 | `first contact established` toast |
| 6.9 | 尾帧；角色 foot 面板内轻微 push-in |

## 布局（设计坐标 → 1440p 输出）

```text
[ server rail 68 ][ sidebar 264 ][ thread 912 ][ gap 20 ][ char foot 612 ]
box 8,8 → 1912,1072             → 2539×1419 @ (11,11)
char panel 1272,64 → 1884,1044  → 816×1307 @ (1696,85)
char image 1323,120 → 1833,980  → 680×1147 @ (1764,160)
char start 614×1037 @ (19,11)   → 800×1350 @ (56,33)
```

旧 shot1 面板在 2K 尾帧里的位置：`(884,33,2504,693)` / `(884,708,1684,1368)` /
`(1704,708,2504,1368)` / `(884,1383,2504,1413)`；清场 slab 用这四块 +
角色原位 `(56,33,856,1383)`。

## 调整入口

- **时间**：`scene.py` 顶部 `T_*` 常量；`T_FORM0..T_FORM_END` 是 2.5 s 预算。
- **空间**：`BOX` / `RAIL` / `SIDEBAR` / `THREAD` / `VIEW` / `CHAR_*`。
- **hello 特效**：`hello.py` 的 `GRADIENT`、`size`、`lock` 曲线；`scene.draw_hello_message`
  里的位置 `(801, 288)` 与设计字号 `104`（1440p 输出 139 px）。
- **角色**：`characters.py` 的 `POSE_NAMES`、`apply_fx` 的扫描线/摩尔纹/glitch 参数。
- **内嵌 foot**：`VIEW` / `CHAR_FLOAT` / `CHAR_INSET` / `T_EMBED0..T_EMBED1`；窗口按钮在 `draw_window_controls`。
- **聊天框字号**：`tui.UI_SCALE = 1.15`（不影响大号 hello 字）。
- **语音**：`voice_mix.py` 的 `HELLO_AT=2.28` / `GREETING_AT=3.36` / `BGM_VOLUME=0.78` / `VOICE_DB=-12`；侧链电平 `HELLO_SIDECHAIN=0.75` / `GREETING_SIDECHAIN=0.60`；音频源在 `work/shot2/audio/`。
- **索引**：`make_index.py --check`；产物在 `assets/shot2/v0.0.2-1440p/`。
- **第二问**：`scene.py` 的 `T_NAME=5.72`，等以后加“你叫什么名字”的语音时再对。
- **BGM**：`voice_mix.py` 的 `prepare_bgm()`（19.45 起切）；源是 `assets/audio/` 的第一首 mp3。

## 已知开口

- 第二问仍只有字，没有语音；`hello_hello.wav` 播放器仍是表演用的占位。
- 没有把这一版搬回 Hyprland/foot 实拍；若后续决定回实拍，时间线可直接复用。
- 2K 逐窗审阅在 `work/shot2/archive/2026-11-21-2k-final/review-2k/`；v0.0.1 的 1080p 审阅仍是历史。
- tag `shot2-v0.0.2`；索引 `assets/shot2/v0.0.2-1440p/MANIFEST.json`。
