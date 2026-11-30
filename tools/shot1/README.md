# shot1 —— Shot 1 的制作管线（base 基线）

Shot 1 是 0.00–19.45 s 的一支成片，分两段拍、再合成。**当前交付是 v0.0.2 2K**
（2560×1440 / 584 f / silent base）；v0.0.1 的 1080p 版保留。

| 段 | 时长 | 内容 | 入口 |
| --- | --- | --- | --- |
| seg1 | 0.00–4.94 s | 手机 A/U3 拨号窗 + p1/p2/p3/status（1.25× 重排） | `seg1.py` |
| seg2 | 4.94–19.45 s | aether voice：角色回左 + VOICE 中列 + AUDIO/RENDER 右列 | `seg2.py` |
| full | 0–19.4667 s | 两段 silent 合成 584 f；BGM preview 单独出 | `stitch.py` |

**2K profile 的关键**：eDP-2 临时切 scale 1.0，场景 (0,0)，crop 2560×1440 1:1；
1080p 构图 ×1.25（term 15 / char 7.5），正文顶 33；顶栏用 1.25× 真实 bar
（`assets/bar/…png`）在 stitch 里 `overlay=0:0`。整套常量在 [`profile.py`](profile.py)。

**代码在这里（进 git），产物在 `work/shot1/`（不进 git）。** 两处路径都由
[`paths.py`](paths.py) 解析，不写死绝对路径（见 [../README.md](../README.md) §约定）。

## 跑一次

```sh
cd tools/shot1

# 2K 手机片（800×1350 silent）
/home/zcai/项目/Project-Elyms/work/shot2/.venv/bin/python seg1-phone-u3.py \
  --size 800x1350 --silent-only --no-bgm

# 1.25× 真实 shell bar（复用资产；换时间/壁纸时重抓）
python3 capture_bar.py --scale 1.25 --height 33 \
  --out ../../assets/bar/omarchy-shell-bar-2k-1.25x.png

# 2K 干跑 / 正录 / 拼接
SHOT1_PROFILE=1440p AWAKE_NO_RECORD=1 ./seg1.py
SHOT1_PROFILE=1440p AWAKE_NO_RECORD=1 ./seg2.py
SHOT1_PROFILE=1440p SEG1_TAG=v0.0.2 ./seg1.py
SHOT1_PROFILE=1440p SEG2_TAG=v0.0.2 ./seg2.py
SHOT1_PROFILE=1440p ./stitch.py                 # no-BGM master + silent 720p + stills
SHOT1_PROFILE=1440p ./stitch.py --bgm-preview   # + review-only BGM
SHOT1_PROFILE=1440p ./stitch.py --verify

# v0.0.1 的 1080p 角色 bundle 流程已被手机窗取代；旧代码在 git 历史。
# 当前 1080p profile 只用于对比布局，不再是 v0.0.1 的原样重录。
SEG1_TAG=wide2 ./seg1.py
SEG2_TAG=aether-voice ./seg2.py

# 2026-11-21 候选：手机拨号三版（只出窗口内容，不重录 base）
/home/zcai/项目/Project-Elyms/work/shot2/.venv/bin/python seg1-phone-dial.py --variant all

# A 选型后：正面化 U1/U2/U3 三张 PNG
/home/zcai/项目/Project-Elyms/work/shot2/.venv/bin/python seg1-phone-upright.py --layout all --time 3.3

# 定版 A / U3：640×1080 审阅版（BGM + silent + 360p + contact）
/home/zcai/项目/Project-Elyms/work/shot2/.venv/bin/python seg1-phone-u3.py --all

# 三个更大胆的后处理版
/home/zcai/项目/Project-Elyms/work/shot2/.venv/bin/python seg1-phone-u3-bolder.py --preset all --all
```

依赖：Hyprland（workspace 9、`hyprctl`）、foot、gpu-screen-recorder、ffmpeg、grim、
btop、fastfetch。引擎二进制默认取兄弟仓 `../ElymsPrism/target/release/examples/shot_play`，
两仓不同级时用 `ELYMSPRISM_SHOT_PLAY=/path/to/shot_play` 覆盖。

## 交付口径

- Shot 1 v0.0.2 的交付面是 **#40 no-BGM silent master**；shot1 没有 SFX/voice，
  所以 silent 就是 no-BGM base。`stitch.py` 默认不再出 BGM 版本。
- BGM preview、测试 take、分段中间件都收在
  `work/shot1/archive/2026-11-21-2k-review/`；canonical 只在 `renders/` +
  `takes/` 的 v0.0.2 silent/raw 里。

## 角色 / 手机 pane

- **seg2 仍由引擎渲染**：`shot_play` 在 foot 里按 `--bundle` + `--timeline` 逐帧输出
  ANSI 半块，`--wait-for` / `--ready` / `--hold-ms` 与录制对齐。
- **seg1 已换成手机窗**：`seg1-phone-u3.py` 出 800×1350 silent mp4，`seg1.py` 用
  mpv 窗（`--wayland-app-id=elyms-phone`）播放，Hyprland 规则做 opacity 0.65 /
  圆角 22；`seg1-char-fx.py` 不再叠。同步由裁切线外的 1 行标记窗 + `calibrate_marker`
  完成（手机与源帧 offset 0）。
- v0.0.1 的 `shot1-char-v2` 链仍保留在下面「束的重建链」里，只服务旧 base/seg2。

## 文件

| 文件 | 是什么 |
| --- | --- |
| `paths.py` | 仓库根 / `work/shot1/` / 引擎二进制的唯一解析处 |
| `profile.py` | 1080p/1440p 两套常量；1.25× 几何、scale 1.0 切换（停 hyprmoncfgd + clamshell flock）、scene/crop |
| `run.py` | 共享 host 库：hyprctl dispatch、等窗口、移动/resize、关窗 |
| `seg1.py` | seg1 host：2K/1080p profile；手机 mpv 窗 + 玻璃；标记窗校准；silent 输出 |
| `seg1-tui-wide.py` | seg1 的 TUI（当前 B 版：宽 top + self-check + weights/status） |
| `seg1-tui-prism.py` | 共享 TUI 库 + Catppuccin palette（A/C main 是历史，不再默认跑） |
| `seg1-char-fx.py` | **v0.0.1 历史**：角色 pane 的透明 glitch / moiré overlay；v0.0.2 不再叠 |
| `seg1-make-thumbs.py` | 出 `work/shot1/cache/seg1-thumbs.bin` |
| `seg2.py` | seg2 host：1.25× 重排、两列→三列、60 Hz 收紧、菜单、aether TUI、录制、silent 切条 |
| `seg2-aether-tui.py` | 80×45 玻璃 aether runtime TUI |
| `seg2-old-tui.py` | 回放 seg1 wide TUI 的尾帧，随窗口推出画布 |
| `seg2-btop.conf` · `seg2-btop-catppuccin.theme` · `seg2-fastfetch80.jsonc` | seg2 的终端配置 |
| `seg1-axis.json` · `seg2-axis.json` | 段轴（tick / track / 段） |
| `make_shot1_char_bundle.py` | 出 `shot1-char-v1` |
| `seg1-make-char-v2.py` | v1 → `shot1-char-v2`（背景换成 key 色） |
| `seg2-make-fx.py` | 出 `seg2-fx-base`（三 pose + 扫线 + 卡面纹理，`VARIANTS["base"]`） |
| `make_character_contact.py` | 角色接触表 / GIF（也被 `make_shot1_char_bundle.py` 当库用） |
| `stitch.py` | 合成 2K：两段 silent → 584 f → `overlay` 1.25× bar → **no-BGM master + silent 720p + stills**；`--bgm-preview` 才出 review-only BGM；`--verify` 比 PSNR |
| `make_index.py` | 重建 `assets/shot1/`（MANIFEST + 接触表 + 合成版 720p 预览）；`--check` 逐文件校验 |
| `make_window_review.py` | 从成片出逐窗审阅包：scene map + window board + 每窗 strip/hero + 关键 GIF；产物进 `work/shot1/review/` |
| `seg1-phone-dial.py` | **2026-11-21 候选**：01-char-seg1 手机拨号三版（A 像素 / B 棱镜 / C 终端），640×1080 / 148 f；BGM 六音对 316651；产物进 `work/shot1/phone-dial/` |
| `phone_common.py` | 手机 plate / 像素 plate / 角色 RGBA / 5×7 像素字体 / homography / glitch 辅助 |
| `seg1-phone-upright.py` | **2026-11-21 正面化选型**：A 版手机正过来，U1 满幅机身 / U2 满幅屏幕 / U3 留边，640×1080 PNG + 看板 + 65% 预览 |
| `seg1-phone-u3.py` | **2026-11-21 定稿**：A / U3 手机拨号动画，640×1080 / 148 f；`--size 800x1350` 出 2K silent；产物进 `work/shot1/phone-dial/u3/` |
| `capture_bar.py` | **2026-11-21 顶栏**：eDP-2 临时 scale 1.25，抓 `2560×33` 真实 Omarchy bar 条到 `assets/bar/`；后续 shot 复用 |
| `seg1-phone-u3-bolder.py` | **2026-11-21 后处理（已否，归档）**：P1 抖动 / P2 乱码块 / P3 模糊重影；发起人判定用力过猛，产物在 `work/shot1/archive/2026-11-21-phone-dial/bolder/` |

## 束的重建链

```text
assets/bundles/shot0-2026-11-13                      （进 git）
        │  tools/shot0/derive_keyed_preview.py
        ▼
work/shot0/keyed-preview-2026-11-13/units            （本机）
        ├─ make_shot1_char_bundle.py → work/shot1/bundles/shot1-char-v1
        │        └─ seg1-make-char-v2.py → shot1-char-v2        ← v0.0.1 seg1 用
        └─ seg2-make-fx.py            → work/shot1/bundles/seg2-fx-base  ← seg2.py 用
```

## 历史

[`legacy/`](legacy/README.md) 放 2026-11-16 / 11-17 被取代的迭代（awake v0、grid、glass、
shot1 v1–v3）。它们**不维护**，也**没有**按「不写死绝对路径」改过。
