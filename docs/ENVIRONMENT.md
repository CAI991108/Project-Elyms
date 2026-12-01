# 环境与换机：两台的索引

> 2026-11-30 复核；**2026-12-01 更新 Windows 栏**。这份仓库的工作**分两台机**做，两边的工作树不一样。
> 本机（ROG-Zephyrus-M16 / Arch）**已复核**；Windows 那台**仍在用**，但 2026-12-01 已清空重拉
> （本地资产全部删除、无副本，见 [ENVIRONMENT-WINDOWS.md](ENVIRONMENT-WINDOWS.md) §4）。
> 读任何描述「本机有什么」的文档前，先确认它说的是哪一台。

|  | [Windows](ENVIRONMENT-WINDOWS.md) | [Arch](ENVIRONMENT-ARCH.md) |
| --- | --- | --- |
| 角色 | **内容**：录屏、重绘、素材、声音、剪辑 | **引擎**：Rust 构建、桌面录制、成片合成 |
| 仓库 | 两个仓都 clone | 两个仓都 clone（兄弟目录） |
| 有 `assets/raw/`（母版，不可再生） | **没有**（2026-12-01 清空，无副本） | 没有 |
| 有 `assets/shot0/` 的 `rgb/` `rgba/` 像素 | **没有**（2026-12-01 清空） | 只有索引（12 MB） |
| 有 `work/habit/` `work/nte_extract/` `work/retired/` | **没有**（2026-12-01 清空） | 没有 |
| 有 `work/` 的保留集 | **没有**（重拉后只有 `work/README.md`） | **有：最终片 + 六段 base，约 780 MB**（2026-11-30） |
| 能跑 `cargo` | 没有 cargo/rustc | **1.99.1** |
| 能跑 Shot 1 的桌面录制 | 否（没 Hyprland） | **是**（Hyprland / foot / gpu-screen-recorder） |
| 能出声音（VoxCPM2） | 计划在这台 | 只做推理验证 |

> **2026-11-30 实测**：本机（Arch）`work/` **约 780 MB**，只保留最终片、六段定稿 base、
> voice / SFX stems、检查环境与重录 / 重渲输入；此前的 11 GB 中间物已清（见
> [work/README.md](../work/README.md)）。`assets/raw/` 与 `assets/shot0/**/rgb|rgba`
> 仍不在本机。**Windows 那台仍在用，两机边界保留**（Windows 内容 / Arch 引擎）；
> Arch 上的工作副本是渲染 / 合成需要，不改变分工。两台的清单都只描述各自机器。
> **2026-12-01**：Windows 整棵重拉，raw / 解包 / work 全清、无副本；
> 内容侧要重裁或重录 shot0/1/2，得先按原 BV 重新拿母版。

## 分工的由来

ADR-0003 把引擎和实例拆成两个仓；**仓拆了，机器没拆**是后来的事（#34）。
结果是：`work/` 里两份互不相交的东西，同名同结构，但内容完全不同。

## 文档怎么写（约定）

- **描述本机事实的文档，标题或开头必须写机器名**。本文、`ENVIRONMENT-WINDOWS.md`、
  `ENVIRONMENT-ARCH.md` 是这条的三个样板。
- 描述**跨机不变**的口径（宪章、契约、段轴、决定）时不用写 —— 那些两边一样。
- `work/README.md` 开头有「先看你在哪台机」，因为它的内容按机器分叉。
- `docs/archive/ASSETS-INVENTORY-2026-11-13.md` 是 **Windows 那台**的清点，已过期，不要当全仓事实读。

## 两件已定的事（2026-11-17）

1. **`assets/raw/` 只有一份，在 Windows。** 发起人已接受不做离线备份（2026-11-17）。
   它不可再生 —— 但那是发起人的风险决定，不是待办。
2. **两边靠手拉对齐。** 2026-11-17 这天 Arch 落后远端一个提交（`057a915` 的 18 张段卡）
   而无人察觉。**这一条仍然是待办**，但目前没有更好的机制证据；先靠收工纪律（两边都 push、
   都看 `0 ahead / 0 behind`）。

### 每次开工/收工的同步检查

在 Project-Elyms 仓跑：

    python3 tools/sync_check.py

它检查两个仓：工作区干净、分支 main、0 ahead / 0 behind；失败返回 1。
默认路径 ~/项目/Project-Elyms 与 ~/项目/ElymsPrism；可用 --project / --prism 覆盖，--no-fetch 离线。
失败就停，不要带着脏工作区开工/离开。

- 两边都 push 后再离开；不要只在一台机上 commit。
- 文档写“本机”时，标题或开头必须写机器名（见上文约定）。
