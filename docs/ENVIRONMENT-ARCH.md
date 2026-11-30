# 环境与换机清单（Arch 机器）

> **本机 = ROG-Zephyrus-M16**（引擎侧：Rust 构建、桌面录制、成片合成）。**2026-11-30 复核。**
> Windows 那台（内容侧）见 [ENVIRONMENT-WINDOWS.md](ENVIRONMENT-WINDOWS.md)；分工见 [ENVIRONMENT.md](ENVIRONMENT.md)。
> **2026-11-30 变化**：`work/` 已压到 **约 780 MB**，只留最终片、六段定稿 base、混音 stem、
> 检查环境与重录 / 重渲输入。Windows 那台仍在用（其清单未在本机直接验证）。

## 1. 这是哪台机

| 项 | 实测值 |
| --- | --- |
| 发行版 | Omarchy（Arch-like，`ID=omarchy`），内核 `7.2.15-5-omarchy` |
| 内存 | **30 GiB** |
| 独显 | **NVIDIA RTX 4060 Laptop（AD107M）· 8188 MiB 显存** · 驱动 615.78.08 |
| 核显 | Intel Raptor Lake-P **Iris Xe** |
| Python | 3.14.10 |
| Rust | 1.99.1（rustup），targets `x86_64-unknown-linux-gnu` + `x86_64-unknown-linux-musl` |
| 桌面 | Hyprland；录制用 workspace 9 / **eDP-2（2560×1600@240，录 2K 时临时 scale 1.0）**；DP-1 3440×1440 未用于正式录制 |

> **两处「8 GB」不要混。** 文档里说「Arch 那台 8 GB」指的是 **4060M 的显存**，不是内存 ——
> 这台机的内存是 **30 GiB**。两条数字都真实，只是口径不同；`docs/journal/2026-11.md` 里
> 声音方案说「Arch（8 GB）只做推理验证」正是按显存算的。
>
> 对 #13 的意义：VoxCPM2 官方门槛约 8 GB 显存，这台**正好卡在边界**上 ——
> 能跑推理，但与 Rust 构建/渲染抢卡时要留意；LoRA 微调仍建议放 Windows（16 GB 显存）。
> 查法：`nvidia-smi --query-gpu=name,memory.total --format=csv`。

## 2. 仓库位置

```text
~/项目/ElymsPrism          引擎（Rust），本机主开发
~/项目/Project-Elyms       内容 / 实例
```

两仓是兄弟目录 —— `tools/shot1/paths.py` 靠这个关系找引擎二进制
（`../ElymsPrism/target/release/examples/shot_play`）；不同级时用
`ELYMSPRISM_SHOT_PLAY=/path/to/shot_play` 覆盖。

## 3. 工具链

```sh
# 非交互 shell 里 cargo 不在 PATH 上，先加：
export PATH="$HOME/.cargo/bin:$PATH"
rustc -V    # 1.99.1
cargo -V    # 1.99.1
```

`go` / `zig` **没有**安装（选型已定 Rust，不需要）。

录制链路需要的二进制，本机都在：

| 工具 | 用途 |
| --- | --- |
| `hyprctl` | 开窗、移动、workspace |
| `foot` | 玻璃终端（Shot 1 的所有 pane） |
| `gpu-screen-recorder` | 录屏；`-write-first-frame-ts yes` 给时间戳 |
| `ffmpeg` / `ffprobe` | 合成、预览、still、PSNR 校验 |
| `grim` | 干跑截图 |
| `btop` / `fastfetch` | seg2 的终端内容 |

## 4. 本机有什么、没有什么

**有**

- 引擎全部源码与 `target/`（含 `release/examples/shot_play`、`ansi_play`）。
- `assets/bundles/shot0-2026-11-13`（进 git，139.6 MB）。
- `assets/shot0/` 的**索引**（manifest + 接触表 + preview，12 MB）。
- `work/`（**约 780 MB**，2026-11-30 第三轮清理后）——只保留最终片、六段定稿 base、
  混音 stem、检查环境、重录 / 重渲输入：
  - `work/film/renders/` 2 条最终 master + 2 条 720p 预览（约 556 MB）；
  - shot1–6 定稿 base + voice / SFX stems（约 129 MB）；
  - `work/shot1/phone-dial/u3/`（14 MB）、`work/shot5/assets/`（7.4 MB）、
    `work/shot2/.venv/`（73 MB）。
  - 完整保留集与重建路径见 [work/README.md](../work/README.md)。

**没有**（都在 Windows 或只在本机别处）

- `assets/raw/`（母版视频，不可再生）—— 本机根本没有这个目录。
- `assets/shot0/**/rgb/` `rgba/`（原生像素，1.3 GB）—— 只有索引。
- `.env`（`NTE_AES_KEY` 等）—— 按宪章永远不进 git。

## 5. 怎么验证这台机是好的

```sh
# 引擎
cd ~/项目/ElymsPrism
export PATH="$HOME/.cargo/bin:$PATH"
python3 tools/check_bundle.py fixtures/bundle
python3 tools/check_bundle.py fixtures/bundle-multi
python3 tools/check_bundle.py fixtures/bundle-key
cargo test          # 94 passed

# 内容
cd ~/项目/Project-Elyms
python3 tools/shot1/make_index.py --check      # 29 个渲染对得上索引
python3 tools/shot1/stitch.py --verify         # 合成链路重出 master，PSNR ≥ 40
```

四条都过 = 这台机能独立重建 shot1。

## 6. 换机 / 重建清单

要在这台机上从零重建 Shot 1：

1. `git clone` 两个仓到 `~/项目/`（保持兄弟关系）。
2. `cd ElymsPrism && cargo build --release`（`shot_play` 在 `target/release/examples/`）。
3. `cd Project-Elyms && python3 tools/shot0/derive_keyed_preview.py`（产出 `work/shot0/keyed-preview-2026-11-13/units`）。
4. `cd tools/shot1 && ./make_shot1_char_bundle.py && ./seg1-make-char-v2.py && ./seg2-make-fx.py`（出三个束）。
5. `./seg1.py` → `SEG2_TAG=aether-voice ./seg2.py` → `python3 stitch.py`。

第 3 步只要 `assets/bundles/shot0-2026-11-13`（进 git）就能跑，**不需要 `assets/raw/`**。

## 7. 密钥

密钥不入库，也不进任何 md —— 唯一去处是仓库根的 `.env`（与 Windows 那台同一口径）。
本机不需要 `NTE_AES_KEY`：解包只在 Windows 做过，本机只消费已解包的成品。
