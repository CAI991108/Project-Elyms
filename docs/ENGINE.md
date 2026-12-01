# ENGINE —— 唯一一扇通往引擎的门

> 本仓与引擎仓 [ElymsPrism](https://github.com/CAI991108/ElymsPrism) 之间的所有交互，都写在这一份文档里。
> **只读那一份 `docs/UPSTREAM.md`，不要按对方的目录结构写东西。** 目录会变，文档是契约。

## 1. 关系

| | 本仓（实例） | 引擎仓（ElymsPrism） |
| --- | --- | --- |
| 装什么 | 人格、设定、资产、片子、决定、研究 | 渲染核心、表面适配器、舞台布局 |
| 依赖方向 | **→ 引擎**（钉版本） | 不依赖本仓 |

引擎是一段**帧缓冲运行时**：格 → 像素 → 表面。它知道 `Elyms` 这个名字，但不持有她的内容 —— 这是刻意的。

## 2. 它是什么 / 不是什么

**是**：一条渲染阶梯，每级一个表面适配器 —— L1 ANSI 半块、L2 sixel / kitty、L3 浏览器、L4 文件导出。v0 只做 L1。

**不是**：终端模拟器。不做 VT 解析、不做 PTY、不接管 shell。（ADR-0003 四条红线）

## 3. 怎么给引擎内容

内容以**内容束**（content bundle）形式过界。格式定义在引擎仓的 `docs/CONTRACT.md` —— **那是唯一权威**，本仓不复制一份，只在这边引用。

现在（v0 未发布）：

1. `python tools/funnel/funnel.py make --src <源> --out <bundle> --slug <slug> --grid <cols>x<rows>` 直接产出契约 v2 bundle（PPM P6，像素帧 = cols × rows×2）
2. `python tools/shot0/to_bundle.py --unit assets/shot0/<slug> … --cell-width 160 --out assets/bundles/shot0-2026-11-13` 产出**契约 v3** 束（meta 带 `transparency`；每个单元按自己的裁剪比例出 grid，不统一画幅）
3. `python <ElymsPrism>/tools/check_bundle.py <bundle>` 校验
4. 把目录路径交给引擎

`tools/gen` 也直接产同一种束。两边的摘要实现只有一份：`tools/contract.py`（2026-11-10，#27）。

`tools/shot0/import_pose.py` 与 `RAW-CUT.md` 已移除（写死 160×180 px/grid、依赖 ImageMagick、只出 v2）；由 `to_bundle.py` 与 `cut_pose.py` 取代。

## 4. 版本

| 项 | 值 |
| --- | --- |
| 引擎仓 | https://github.com/CAI991108/ElymsPrism |
| 钉住的版本 | **`v0.1.1`**（2026-12-01 release；init 提交 `811b135`） |
| 当前开发 HEAD | `c889da2`（v0.1.1：`--wait-for` 超时） |
| 最后功能提交 | `c889da2`（v0.1.1 握手超时）+ `faf351e`（#15 host 段轴 + shot 播放器）+ `9c4a7b3`（#13 L1 透明格 `SGR 49`）+ `dffa175`（#15 生产形状回归） |
| 本仓产物契约 major | **3**（`assets/bundles/shot0-2026-11-13`） |
| 引擎解析器接受的 major | **2 + 3**；`fixtures/bundle-key` 与 shot0 束均可读，CLI 与 checker 输出逐行一致 |
| 引擎在成片里的位置 | `shot_play` 例程渲染 Shot 1 的角色 pane（2026-11-17，见下） |

> **当前没有跨仓阻塞。** `shot0-2026-11-13` 能被引擎 `check` 读取（19 单元 / 1,783 帧 / contract 3.0）；
> [#13](https://github.com/CAI991108/ElymsPrism/issues/13)（L1 键色透明格）已于 `9c4a7b3` 落地，
> Shot 1 用的两个束（`shot1-char-v2` / `seg2-fx-base`）都是 `transparency: key`，走 `SGR 49`。

**引擎已经进成片（2026-11-17）。** Shot 1 的角色 pane 不是录屏素材，是引擎画的：
`tools/shot1/seg1.py` 与 `seg2.py` 起 `shot_play --bundle … --timeline … --track char`，
由它逐帧输出 ANSI 半块到 foot；`--wait-for` / `--ready` 跟录制对齐，`--hold-ms` 保持尾帧。
所以本仓现在**既产出束、也消费引擎的渲染**，这条链已经跑通一次 19.45 s。

**升级动作**：引擎发版 → 改这一行的钉版本 → 跑一次本仓的内容束检查 → 确认帧数/摘要没变。

变更记录：

- 2026-11-13：引擎 `9a05fb1` 让 Rust 解析器接受 major 2 + 3 并校验 `transparency`；shot0 束已能进引擎。
- 2026-11-17：`9c4a7b3`（#13）让 L1 真能画透明格；`faf351e` / `001d03b`（#15）让段轴播放进成片。
  2026-11-30：引擎发 **`v0.1.0`**（release + tag）；钉版本从 pending 改为 `v0.1.0`。
- 2026-12-01：引擎发 **`v0.1.1`** —— `--wait-for` 加了 deadline（默认 30 s，`--wait-timeout` 可调），
  宿主不写 start 文件时播放器报错退出而不是无限挂住；`playback::resolve_start` 与 `Timeline::tick_at` 进库。
  **契约与束格式未变**，v2 / v3 解析路径逐字节不变，夹具 sha256 一致。
  钉版本改为 `v0.1.1`。
  **内容束复检已补跑（2026-12-01）**：外置包在 `~/项目/备份/Project-Elyms-2026-11-30/`
  （`sha256sum -c SHA256SUMS` 全部通过）。解出 `shot0-bundle-2026-11-13.tar.gz` 后用 v0.1.1 检查：

  ```
  OK: 19 unit(s), 1783 frame(s), contract 3.0,
      bundle sha256 bcab5d541c01ea8a58095f63808742212a97f763fe1ef9881fbbe88bb0b48713
  ```

  与 v0.1.0 时期的记录**逐字节相同**；Python 检查器与 Rust CLI 输出 `diff` 为空。
  另在真实内容上跑了重放：`pose-04-talk` 180 ticks 两次哈希一致；
  `--at` 在 5.9833 s / 9.0 s 均正确钳到 tick 179；`--wait-timeout 0.3` 在真实束上同样 421 ms 退出。
  → 没有跨仓回归。

## 5. 不能传过去的东西

- 她的**内容**：台词、设定、人格文本、素材 —— 引擎可以知道名字，但不该分发内容。
- `public: false` 的素材进任何发布物。引擎的发布路径要能**拒绝**，不是靠人记得。
- 解包资产、录屏、官方素材。测试夹具必须是合成源。

## 6. CI 不跨仓

引擎的 CI 只用它自己仓库里的 3 帧合成夹具。**本仓的资产不会、也不该出现在它的 CI 里。**

这条不为了优雅：断网、换机、把引擎开源出去的时候，它还能自己验证自己。

## 7. 什么时候回来看

- 引擎改了契约的 major → 先回来改本仓的产物，再回引擎
- 本仓要加 v1 不含的东西（音频 / 逐帧时长 / 层 / 锚点）→ 先在引擎仓开契约票，**不要**在 funnel 里偷偷加字段
