# shot0 —— 从姿态素材到契约束

这里只放与具体角色内容无关的转换/预览工具；产出的帧/视频不进 git。

## 束与契约

| 文件 | 用途 |
| --- | --- |
| to_bundle.py | 当前转换器：按单元比例出 grid、出契约 v3、只用 ffmpeg |
| cut_pose.py | 按源帧号切姿态、crop 不缩放、出 PNG 序列 + manifest |
| synth_buffer.py | 用真实帧合成 idle/talk 缓冲段，校验嘴部方框外一致 |
| contract_preview.py | L1 / 2× / 原生三栏对比片 |

## 派生 keyed 预览（shot1 的输入）

| 文件 | 用途 |
| --- | --- |
| derive_keyed_preview.py | 从 `assets/bundles/shot0-2026-11-13` 派生 `work/shot0/keyed-preview-2026-11-13/units`（key 透明预览） |

**shot1 的两个 canonical 束都从这里来**：`tools/shot1/seg2-make-fx.py` 与
`tools/shot1/make_shot1_char_bundle.py` 都读 `work/shot0/keyed-preview-2026-11-13/units`。
这条链以前只在本机 `work/` 里，删了就断；2026-11-17 收进 git。见
[docs/archive/shot0/keyed-preview-2026-11-13-report.md](../../docs/archive/shot0/keyed-preview-2026-11-13-report.md)。

## 桌面 take（2026-11-12/13/16 的实验驱动）

| 文件 | 用途 |
| --- | --- |
| take0.sh · stop0.sh | v0 原生 take 的起停 |
| take-opaque-grid.sh · stop-opaque-grid.sh | 不透明 grid take 的起停 |
| take-lively.py · take-lively2.py | 随机开窗顺序的 take（动感取版） |
| take-random.py | 随机 take 三版（v1–v3） |
| play-reals-loop.sh | 在单个 foot 窗口里按 cue 播真实单元 |
| term-a.sh · term-b.sh | 两个预写输出终端 |
| hyprland-shot0.lua | Hyprland 规则 |
| make_termbg_bundle.py | 终端背景束 |
| make_motion_sheet.py | 19 单元动效总览表 |

## 约定

- import_pose.py 与 RAW-CUT.md 已移除：前者写死 160×180/grid、依赖 ImageMagick，已由
  to_bundle.py 取代；后者是已完成的 raw 切段交接。
- 产物写 `work/shot0/`；契约束写 `assets/bundles/shot0-2026-11-13/`。
- 具体切法 / 验收见 [docs/archive/handoff/2026-11-13-shot0-contract-preview.md](../../docs/archive/handoff/2026-11-13-shot0-contract-preview.md)
  与 [docs/archive/shot0/](../../docs/archive/shot0)。
