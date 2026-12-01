# legacy —— 被取代的 Shot 1 迭代（2026-11-16 / 11-17）

**不维护。** 只作记录：当前基线（`docs/film/shots/shot-01/seg1.md` 与 `seg2.md`）之前那几版是
怎么做的。要找当前代码看 [../README.md](../README.md)。

⚠️ 这些文件**没有**按 [../../README.md](../../README.md) §约定改过：`ENGINE` / `ROOT` 仍是
`/home/zcai/项目/...` 的绝对路径。要重跑先改那两行，或把 `paths.engine()` 接进来。
之所以留着不改：它们是历史快照，改了就不再是当时那一版了。

| 文件 | 是哪一版 |
| --- | --- |
| `awake.py` · `awake-tui.py` | v0：2×2 终端 pane + 底部 status + 透明角色窗（2560×1414） |
| `awake-grid.py` · `awake-grid-tui.py` | v0 grid：左侧 2×2 平铺、人物独立居右（1920×1080） |
| `make_awake.py` | 从 `pose-01-idle` 首帧生成 148 帧 awake 单元（8×8 像素块 + 扫描带） |
| `glass-test.py` · `glass-tui.py` | 玻璃测试：全部 pane `alpha=0.62` + blur |
| `make_glass_char.py` · `make_glass_full.py` | 出 `shot1-char-glass` / `shot1-char-glass-full` |
| `shot1.py` · `shot1-tui.py` | Shot 1 v1（19.45 s）：2×2 + status + 人物居右 |
| `shot1-v2.py` | Shot 1 v2：角色 talk 轮播 + 轻微 live glitch |
| `shot1-v3-glass.py` | Shot 1 v3 玻璃版（19.45 s） |
| `make_shot1_char_v2.py` | 4 单元版 v2（后被 `../seg1-make-char-v2.py` 覆盖成 2 单元版） |
| `term-a.sh` · `term-b.sh` | v0 的两个预写输出终端 |
| `scene.json` · `axis.json` | v0 `run.py` 的场景与段轴 |
| `awake-axis.json` · `glass-axis.json` · `shot1-axis.json` · `shot1-axis-v2.json` · `shot1-axis-glass-full.json` | 上面各版的段轴 |
| `PROMPTS.md` | 当时的提示词与仓的说明 |
