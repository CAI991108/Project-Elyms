> ⚠️ **已过期（2026-11-17 起）。** 这份清点只描述 **Windows 那台机**，且此后 Windows 侧
> 是否变化未再核对；Arch 上 `work/` 只有 `shot0/` 与 `shot1/`（1.6 GB），与下文完全不同。
> 不要把它当作全仓事实。当前口径见 [ENVIRONMENT.md](../ENVIRONMENT.md) 与
> [work/README.md](../../work/README.md)。

# 资产清点（2026-11-13）

> 范围：`C:\Users\jim_c\Downloads\Project\Project Elyms` 整个目录（不含同级其他仓）。
> 口径：宪章 §2 / §6 与附则 A、[assets/README.md](../../assets/README.md)、[work/README.md](../../work/README.md)、[050-assets.md](../spec/050-assets.md)、[ADR-0004](../adr/0004-film-grade-asset-exception.md)。
> **本页是 02:45 的第四版**（00:10 首盘 → 01:47 重盘 → 02:05 成果迁出 → 02:45 成束 + 旧资产退出 git）。数字都是递归实数。
> 本文只做清点与提议，**不代替任何决定**。

## 0. 一页结论

**工作树 7,512.2 MB / 35,415 文件（另有 `.git/` 23.96 MB）；git 跟踪 2,046 个文件 / 152.3 MB。**

1. **Arch 的输入只剩一份**：`assets/bundles/shot0-2026-11-13` —— 契约 v3、19 单元、1,783 帧、五种 grid（160×90 / 69 / 97 / 72 / 54）、139.61 MB、`sha256 bcab5d54…`。引擎检查器 `OK: 19 unit(s), 1783 frame(s), contract 3.0`。
2. **之前那 13 个旧 bundle 已退出 git**（chatbox + clip-01…06 的不透明 / 透明两版，116.61 MB），落在 `work/retired/bundles/`，**没删**：可从 `tools/habit/scenes/` 重建，也在 git 历史 `b1b534f` 里。
3. **原生素材 `assets/shot0/`（1,304.8 MB）只在本地**：像素不进 git，只有 19 份 manifest + 接触表 + 预览（60 文件 / 11.5 MB）跟仓库走。
4. **`.git` 从 16.6 → 23.96 MB**（加了 139.6 MB 的 PPM，只涨 7.4 MB —— PPM 在这类平涂画面上压缩率约 19×）。**退出的 116.6 MB 仍占着历史里约 12 MB**，要回收得改写历史（没做）。
5. 跟踪量 **152.3 MB**，低于 200 MB 阈值。**不需要 LFS。**

## 0.1 四次快照的增量

| | 00:10 | 01:47 | 02:05 | 02:45 |
| --- | --- | --- | --- | --- |
| 工作树（不含 `.git`） | 5,493.9 MB / 29,206 | 7,314.7 MB / 33,388 | 7,359.3 MB / 33,441 | **7,512.2 MB / 35,415** |
| `assets/bundles/` | 13 束 / 116.6 MB | 未变 | 未变 | **1 束 / 139.61 MB** |
| 旧 13 束 | 在 git | 在 git | 在 git | **退出 git → `work/retired/`** |
| `assets/shot0/`（原件） | —（在 `work/`） | —（在 `work/`） | 1,304.8 MB | 1,304.8 MB |
| 跟踪文件 | 953 | 959 | 1,024 | **2,046 / 152.3 MB** |
| `.git` | 16.6 MB | 16.6 MB | 16.6 MB | **23.96 MB** |

## 1. 五桶分级

| 桶 | 意思 | 是不是成果 | 进 git | 能不能重建 | 丢了会怎样 |
| --- | --- | --- | --- | --- | --- |
| **U 可用** | 契约 v3 单元，检查器通过，**Arch 的唯一输入** | 是 | **是** | 能（需 `assets/shot0/` + `to_bundle.py`） | 重跑一次转换 |
| **N 原件** | `assets/shot0/` 的 pose 原生帧 + manifest | 是 | **索引进、像素不进** | 理论上能 | 要重跑切段与合成 |
| **S 原料** | 母版视频 / 解包产物，只读 | 不是，但是**一手** | 否，留本机 | **不能** | **永久损失** |
| **M 过程** | 构建中间物 / 探针 / 预览 / **退出 git 的旧束** | 不是（旧束曾是） | 否 | 能 | 重跑时间 |
| **X 垃圾** | 一次性脚本、过期副本、缓存 | 不是 | 否 | 无价值 | 无 |

## 2. 仓库总账

| 区 | 文件 | 体积 | git | 桶 |
| --- | --- | --- | --- | --- |
| `assets/bundles/shot0-2026-11-13/` | 1,803 | **139.61 MB** | **跟踪** | U |
| `assets/bundles/README.md` | 1 | 0.01 MB | 跟踪 | — |
| `assets/shot0/` | 3,627 | **1,304.79 MB** | 索引跟踪 / 像素忽略 | N |
| `assets/raw/` | 36 | 1,098.90 MB | 忽略 | S |
| `work/habit/` | 8,454 | 1,943.49 MB | 忽略 | M |
| `work/nte_extract/` | 15,440 | 1,402.54 MB | 忽略 | S |
| `work/shot0/`（syn/probe/test） | 1,885 | 933.25 MB | 忽略 | M |
| `work/retired/`（旧 13 束） | 780 | 116.61 MB | 忽略 | M |
| `work/` 其余（含根 128 个散文件） | 3,197 | 571.53 MB | 忽略 | M / X |
| `docs/` | 116 | 0.76 MB | 跟踪 | — |
| `tools/` | 67 | 0.68 MB | 跟踪 56 | — |
| `persona/` | 3 | 0.004 MB | 跟踪 | — |
| 根文件 | 5 | 0.003 MB | 跟踪 4 | — |
| **工作树合计（不含 `.git`）** | **35,415** | **7,512.2 MB** | **2,046 跟踪** | — |
| `.git/`（gc 后） | 59 | **23.96 MB** | — | — |

## 3. `assets/` —— 2,543.3 MB / 5,468 文件

| 路径 | 是什么 | 文件 | 体积 | git | 桶 |
| --- | --- | --- | --- | --- | --- |
| `bundles/shot0-2026-11-13/` | **Arch 的唯一输入**：契约 v3 / 19 单元 / 1,783 帧 | 1,803 | **139.61 MB** | **跟踪** | U |
| `shot0/` | **原件**：19 单元 / 1,783 帧 × (rgb+rgba) + manifest | 3,627 | **1,304.79 MB** | 像素忽略、索引跟踪 | N |
| `raw/bilibili/` | 12 个 mp4（9 投稿，A 类 4 / B 类 8）+ 12 个 `.info.json` | 24 | 1,057.0 MB | 忽略 | S |
| `raw/clips/BV1PWxT6cE4E_p1/` | 官方短片切 6 段 | 9 | 41.9 MB | 忽略 | S |

## 4. `work/` —— 4,967.4 MB / 29,756 文件（只跟踪 `work/README.md`）

| 路径 | 是什么 | 文件 | 体积 | 桶 |
| --- | --- | --- | --- | --- |
| `habit/` | 旧 13 束的构建中间物（8 个 `build*` 世代 + 每 clip 一套 rebuild/test/preview） | 8,454 | 1,943.49 MB | M |
| `nte_extract/` | 解包：`assets/` 5,188 + `legacy/` 10,242 + 音频 + 全量路径清单 | 15,440 | 1,402.54 MB | S |
| `shot0/syn/` | clip 01/02 抽帧 + 260 个一次性分析脚本 + 转契约对比片 | 1,509 | 约 883 MB | M（仍在用） |
| **`retired/bundles/`** | **退出 git 的旧 13 束**（2026-11-13） | 780 | **116.61 MB** | M |
| `inspect/` `clip*-probe/` `clip*-preview/` `clip*-inspect/` `clip*-mask/` | 逐 clip 抠像扫描与预览 | — | 416.1 MB | M |
| `shot0/probe/` `shot0/test/` | pose 探针 + 试渲染 | 158 | 49.9 MB | M |
| `verify/` | **过期仓库副本** | 138 | 21.18 MB | **X** |
| `retoc-test/` `repak-test/` | 解包工具二进制 | 14 | 16.5 MB | M |
| `gen/` `funnel/` `prism-fixture/` | 程序生成资产族（S-004 唯一副本）+ 夹具 | 447 | 7.2 MB | M |
| 根散文件 + `__pycache__` | 70 `.py` + 45 `.md` + 7 `.json` + 6 `.txt` + 缓存 | 132 | 0.4 MB | **X** |

> `work/shot0/raw/` 是空壳目录（句柄被占用，重启后可删）。

## 5. 两份资产的关系

```text
assets/raw/clips/…（S，本机母版，不在 git）
        └─ tools/shot0/{cut_pose,synth_buffer}.py
              └─ assets/shot0/<slug>/{rgb,rgba}/… + manifest.json   （N，1,304.8 MB，像素不进 git）
                    └─ tools/shot0/to_bundle.py --cell-width 160 --colors 32
                          └─ assets/bundles/shot0-2026-11-13/          （U，139.61 MB，进 git，Arch 读它）
```

- 原件的完整清单与重建命令：[assets/shot0/README.md](../../assets/shot0/README.md)。
- 束的画幅 / grid / 校验：`assets/bundles/README.md`（2026-11-30 已随 bundles 外置；见 [ASSETS-EXTERNAL](../ASSETS-EXTERNAL.md)）。
- `public` 三态：束是 `true`（沿用 2026-11-10 授权），`license` 仍是 `unlicensed`。

## 6. 哪些「能用」

### 6.1 直接能用（U）—— 只有 `shot0-2026-11-13`

| 族（原件画幅） | 单元 | 帧 | grid |
| --- | --- | --- | --- |
| 420×472 | `pose-01` … `pose-06-talk`（11） | 1,212 | 160×90 |
| 680×584 | `c02-pose-01-idle` / `-02-real` / `-04-real` / `-05-real` | 211 | 160×69 |
| 460×556 | `c02-pose-06-idle` / `-07-idle` | 180 | 160×97 |
| 640×574 | `c02-pose-08-idle` | 90 | 160×72 |
| 852×576 | `c02-pose-09-idle` | 90 | 160×54 |

**Arch 上现在能渲染的只有这 19 个单元。** 那 27 个旧单元（clip-01…06 三档 + 透明键 + chatbox）已退出 git。

### 6.2 原件（N）—— 只在 Windows

`assets/shot0/` 的原生像素比束清晰得多（束是 cell 宽 160 + 32 色，PSNR 21.77 dB；发起人 2026-11-13 确认够用）。**Arch 不需要它们** —— Arch 没有 `assets/raw/clips/`，本来也重跑不出。

### 6.3 只能当原料（S）

`assets/raw/`（母版 + 切段）、`work/nte_extract/`（解包）。**不可再生**，留本机。

## 7. git 跟踪现状

| 顶层 | 跟踪文件 | 体积 | 说明 |
| --- | --- | --- | --- |
| `assets/` | 1,866 | 151.1 MB | `bundles/shot0-2026-11-13` 1,803 + `shot0/` 索引 61 + 2 个 README |
| `docs/` | 116 | 0.76 MB | 只有 md |
| `tools/` | 56 | 0.68 MB | `habit` 34 / `shot0` 7 / `unpack` 5 / `preview` 3 / `gen` 2 / `contract.py` 1 / README 1 |
| `persona/` | 3 | 0.004 MB | L0/L1/README |
| 根 | 4 | 0.003 MB | `AGENTS.md` / `.gitignore` / `.gitattributes` / `.env.example` |
| `work/` | 1 | 0.002 MB | 只有 `README.md` |
| **合计** | **2,046** | **152.3 MB** | — |

`.gitignore` 里仍然挡着的：

```gitignore
assets/raw/              # 母版与切段
assets/shot0/**/rgb/     # shot0 原件像素
assets/shot0/**/rgba/
work/*                   # 只留 work/README.md
```

## 8. 体积账（结论：152.3 MB，低于阈值，不需要 LFS）

| 项 | 字节（工作树） | `.git` 里的成本 |
| --- | --- | --- |
| 旧 13 束 | 116.61 MB（已退出） | 约 12 MB，**仍在历史里** |
| `shot0-2026-11-13` | 139.61 MB（跟踪） | **约 7.4 MB**（PPM 平涂画面压缩率约 19×） |
| `assets/shot0/` 像素 | 1,304.79 MB（忽略） | 0 |
| `assets/raw/` + `work/nte_extract/` | 2,501.4 MB（忽略） | 0 |
| **跟踪合计** | **152.3 MB** | `.git` 共 23.96 MB |

**关键事实**：`.git` 只有 24 MB。ADR-0004 的 200 MB 阈值说的是**跟踪字节**（现在 152.3 MB，余量 47.7 MB），不是 `.git` 大小。

**要真把仓库变小**，只能改写历史去掉那 12 MB 旧对象：

```bash
git filter-repo --path assets/bundles/clip-01-2026-11-11 --path ... --invert-paths   # 或按路径前缀批量
git push --force
```

**没做**，也不建议现在做：私仓 1 个协作者，12 MB 换一次历史改写 + 两台机重新 clone，不划算。等以后真到几百 MB 再说。

## 9. 规范建议

### 9.1 结构：已完成

| 动作 | 状态 |
| --- | --- |
| `work/shot0/raw/*` → `assets/shot0/*` | ✅ 02:05 |
| `assets/shot0/` 出契约束 `assets/bundles/shot0-2026-11-13` | ✅ 02:45 |
| 旧 13 束退出 git → `work/retired/bundles/` | ✅ 02:45 |
| `import_pose.py` → `to_bundle.py`（按比例出 grid、出 v3、不依赖 ImageMagick） | ✅ 02:45 |

### 9.2 清理：三档（**发起人说先不清理**）

| 档 | 动作 | 回收 | 风险 |
| --- | --- | --- | --- |
| 一（安全） | `work/verify/`、`work/` 根 128 个散文件、两处 `__pycache__/`、`work/preview/` | **131.8 MB** | 无 |
| 二（需重跑） | `work/habit/` + 11 个 `work/*-probe/-preview/-inspect/-mask` | **2,359.6 MB** | 只损失时间（27 spec 在 `tools/habit/scenes/`） |
| 三（等 shot0 定档） | `work/shot0/{syn,probe,test}` + `work/retired/` | **1,049.9 MB** | 对比片与旧束的本地副本；旧束还能从 git 历史取 |

三档全做完：`work/` 4,967.4 → 1,426.1 MB；工作树 7,512.2 → 约 3,972.9 MB。

### 9.3 已知的小毛病（不影响使用）

- **39 个文本文件在库里是 CRLF**（18 份 `docs/habit/*.md`、19 个 `tools/habit/scenes/*.json`、`docs/spec/050-assets.md`），与 `.gitattributes` 的 `* text=auto eol=lf` 不一致。**这是历史遗留，不是本次引入**；要修得单独一次全量重规范化（会有一大坨 diff），先记着。
- `work/shot0/raw/` 空壳目录（句柄占用，重启后删）。

## 10. 待发起人定

1. **清理授权** —— 三档见 §9.2，发话就动。
2. **要不要改写历史回收那 12 MB**（不建议，见 §8）。
3. **要不要把 39 个 CRLF 文件一次性规范化成 LF**（建议单独一次提交）。

已答完的（记在这里免得再问）：

- 清晰度：**L1 够**（2026-11-13）。
- `c02-pose-06/07` 的 grid：**160×97**（超自家 L1 口径 7 行，发起人选的）。
- 进 git：**139.61 MB 的束进**；19 个全转全进。
- 旧资产：**退出 git**，`work/retired/` 留本地。
- `c02-pose-08`/`09`：都留。
- 源帧 232–247：近景「睁眼 + 张嘴」，见 [clip 02 pose 卡 §八](../handoff/2026-11-13-shot0-clip02-poses-card.md)。

---

## 附：可复现命令

```powershell
# 总账
git ls-files | Measure-Object -Line
git count-objects -vH
# 逐目录（递归实数）
[System.IO.Directory]::GetFiles((Resolve-Path 'assets\bundles\shot0-2026-11-13').Path,'*',
  [System.IO.SearchOption]::AllDirectories) |
  ForEach-Object { (New-Object System.IO.FileInfo $_).Length } | Measure-Object -Sum
# 成束 + 校验
python tools/shot0/to_bundle.py --unit assets/shot0/<slug> ... --cell-width 160 --colors 32 `
    --out assets/bundles/shot0-2026-11-13 --public true --force
python ..\ElymsPrism\tools\check_bundle.py assets\bundles\shot0-2026-11-13
# 转契约视觉对比 + 体积实测
python tools/shot0/contract_preview.py --unit assets/shot0/c02-pose-04-real --out work/shot0/syn/contract
python work/shot0/syn/contract_size.py
# 有没有漏
git status --short --untracked-files=all
```
