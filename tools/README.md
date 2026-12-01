# tools —— 我们自己的代码（进 git）

> 2026-11-30 梳理：**205 文件 / 2.0 MB**；无 `__pycache__`。
> 这里只放**我们自己写的**东西；第三方二进制与机器产物在 `work/`（见 `work/README.md`）。

## 现在能跑的入口

| 任务 | 命令 | 前置 |
| --- | --- | --- |
| 两仓同步检查 | `python3 tools/sync_check.py` | 无 |
| 79 s 成片重拼 | `work/shot2/.venv/bin/python tools/film/assemble_shot1_6_2k.py` | `work/` 保留集（六段 base + stems + BGM） |
| 节拍 / 切点分析 | `python3 tools/film/beatgrid.py` / `find_cuts.py` / `structure.py` | `assets/audio/` |
| 终端预览 | `python3 tools/preview/play_bundle.py` | 一个契约束（`assets/bundles/`） |

> ⚠️ `assemble_shot1_6_2k.py` **没有 `--help`**；直接运行会重编并覆盖 79 s 母版与 720p 预览。
> 它只吃 `work/` 保留集；不要把它当只读命令。

### 需要重建输入的检查

以下脚本本身没坏，但依赖的 `work/` 输入已按 2026-11-30 的精简方案删除：

| 脚本 | 缺什么 |
| --- | --- |
| `shot1/make_index.py --check` | `work/shot1/renders/` 的旧 stills / 分段 |
| `shot2/make_index.py --check` | `work/shot2/audio/` 的裁剪语音源 |
| `shot3/make_index.py --check` | `work/shot3/base/v0.0.2/…-sfx.mp4` / `…-bgm-preview.mp4` |
| `shot4/check_shot4_2k.py` | `work/shot3/handoff-2k/` |
| `shot5/check_shot5_2k.py` | `work/shot5/base/v0.0.1/`（旧 1080p base） |
| `shot6/assemble_shot6_2k.py` | `work/shot6/prototype/` 中间件（SFX 已移 `shot6/sfx/`） |

验收记录在对应 `docs/shotN/…-RENDER-*.md`；重跑前先按该 README 重建输入。

## 目录地图

| 目录 | 现行入口 | 历史 / 候选 | 产物 |
| --- | --- | --- | --- |
| `film/` | `assemble_shot1_6_2k.py`、`assemble_ep_a1_2k.py`、`a1_coda.py`、`beatgrid.py`、`find_cuts.py`、`structure.py`、`new_inspiration.py` | `assemble_shot1_4*.py`、`assemble_shot1_5.py`、`assemble_shot1_6.py`、`assemble_ep_2k.py`、`coda_ep.py`、`seam_glitch.py` | `work/film/` |
| `shot0/` | `cut_pose.py`、`synth_buffer.py`、`to_bundle.py`、`derive_keyed_preview.py`、`make_motion_sheet.py`、`make_termbg_bundle.py`、`contract_preview.py`、`take-*` | — | `assets/bundles/`；shot0 像素在 Windows |
| `shot1/` | `seg1.py`、`seg2.py`、`stitch.py`、`make_index.py`、`capture_bar.py`、`profile.py`、`paths.py`、`make_shot1_char_bundle.py`、`seg1-make-char-v2.py`、`seg2-make-fx.py`、`seg1-phone-u3.py`、`phone_common.py`、`make_character_contact.py`、`run.py`、`make_window_review.py` | `seg1-phone-dial.py`、`seg1-phone-upright.py`、`seg1-phone-u3-bolder.py`、`seg1-tui-*.py`、`seg2-*-tui.py`、`seg1-make-thumbs.py`、`legacy/` | `work/shot1/`、`assets/shot1/` |
| `shot2/` | 全部 13 个（`render.py`、`voice_mix.py`、`post.py`、`make_index.py`、`scene.py`、`tui.py` 等） | — | `work/shot2/`、`assets/shot2/` |
| `shot3/` | `render_master.py`、`render.py`、`render_b.py`、`make_audio.py`、`make_index.py`、`make_window_review.py`、`scene.py`、`scene_b.py` | `audio_b.py`、`audio_mix.py` | `work/shot3/`、`assets/shot3/` |
| `shot4/` | `assemble_shot4_2k.py`、`check_shot4_2k.py`、`render_scale.py`、`make_opening_2k.py`、`prototype_seg1.py`、`prototype_seg2.py`、`prototype_friendship_b2.py`、`make_window_review.py` | `assemble_shot4.py`/`_v2`/`_v3`、`build_v0_0_4.py`、`preview_crt.py`、`prototype_mosaic.py`、`prototype_wallpaper.py`、`prototype_stack.py`、`prototype_friendship.py`、`sample_opening_v4*.py` | `work/shot4/`、`assets/shot4/` |
| `shot5/` | `prototype_shot5.py`、`assemble_shot5_2k.py`、`check_shot5_2k.py`、`make_sfx.py`、`make_window_review.py`、`stage_tui.py` | `capture_real.py`、`prototype_real.py` | `work/shot5/`、`assets/shot5/` |
| `shot6/` | `prototype_shot6.py`、`assemble_shot6_2k.py`、`make_sfx.py`、`make_window_review.py` | — | `work/shot6/`、`assets/shot6/` |
| `funnel/` `gen/` | `funnel.py` / `gen.py`：契约 v2 资产链 | — | `assets/bundles/` |
| `habit/` | `habit.py`、`chatbox.py`、`cutout_*.py`：早期 Z 链 | — | `assets/bundles/` |
| `preview/` | `play_bundle.py`、`make_preview.py`：终端预览 | — | 终端 / 预览片 |
| `unpack/` | `probe_pak.py`、`find_banks.py`、`scan_wwise.py`、`extract_bank.py` | — | `work/nte_extract/`（Windows） |

## 历史脚本不删

tag / 文档 / 旧渲染仍引用它们；删了会断链。以下**已不能直接重跑**：

- `shot4/prototype_stack.py`：读 `work/shot3/stills/`（已删）；
- `shot5/prototype_real.py` / `capture_real.py`：读 `work/shot5/archive/v1-real-base/`（已删）；
- `shot6/assemble_shot6_2k.py`：读 `work/shot6/prototype/` 中间件（已删；SFX 已移到 `work/shot6/sfx/`）；
- 旧 film assemblers：需要旧 cuts / coda 中间件；
- `shot1/legacy/*`：写死 `/home/zcai/...` 绝对路径；
- `shot4/prototype_friendship.py`、`prototype_mosaic.py`、`prototype_wallpaper.py`：概念稿，不参与最终片。

`check_shot4_2k.py` 依赖 `work/shot3/handoff-2k/`，该目录已按 work 精简方案删除；
验收记录见 [docs/film/shots/shot-04/2K-RENDER-2026-11-22.md](../docs/film/shots/shot-04/2K-RENDER-2026-11-22.md)。

## 约定

- 脚本只吃命令行参数，**不写死绝对路径**。例外：`film/a1_coda.py` 的壁纸目录、`shot1/legacy/`。
- 产物写 `work/` 或 `assets/`，不写进 `tools/`。
- **per-shot 的 `characters.py` / `hello.py` / `palette.py` / `tui.py` 是故意的副本**：
  每段渲染要逐字节可复现，不抽公共库。
- 不提交 `__pycache__`；本地清理：
  `find tools -name __pycache__ -prune -exec rm -rf {} +`。
- 每个子目录尽量有 README；没有的以本页为准。
