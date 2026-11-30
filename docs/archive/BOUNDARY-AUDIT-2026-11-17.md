# 跨仓分工与边界审计（2026-11-17 晚）

> 范围：Project-Elyms（实例/内容）+ ElymsPrism（引擎）；代码、票、文档、机器分册。
> 结论：**架构边界清楚且详细；执行层的账已按 closeout 收口（#38/#11 关闭，#39/#18 已开），同步检查已落脚本。**

## 0. 一句话

ADR-0005 把两条轨的唯一技术耦合收敛到 **shot_play 一个进程接口**：Project 负责内容、场景、录制、剪辑；ElymsPrism 只画角色 pane。职责本身不混。真正的风险不是“边界不清”，是**两台机靠手拉同步**；Shot 2 执行票已开（#39），同步检查已落 tools/sync_check.py。

## 1. 当前进度

- **Shot 1 已交付**：19.45 s / 1920×1080 / 583 帧 / BGM；seg1 148 帧（4.94 s）+ seg2 436 帧（14.51 s），合成时丢拼接处 1 帧。
- 引擎只画角色 pane；fastfetch / btop / aether TUI、窗口编排、录制、编码都不归引擎。
- Prism：#14 / #15 / #17 已关；#16 已砍；#11 已关（剩余语义 → #18）；#10 仍开（契约 v3 字段）。
- Project：#38 已关（Shot 1 delivered）；#39 Shot 2 已开；#13 声音、#17 片子形态、#20 自录、#21 台词仍开；#26 / #37 已关。
- 下一段：Shot 2（6.93 s）；执行票 #39 已开；顶部有“第二次取样”闸门。

## 2. 分工矩阵

| 维度 | Project-Elyms（实例/内容） | ElymsPrism（引擎） |
| --- | --- | --- |
| 装什么 | 人格、设定、资产、片子、决定、研究 | 渲染核心、表面适配器、舞台布局 |
| 产出 | 束、场景画布、段轴、录屏、成片 | 帧 / ANSI 半块 / L1 透明格 |
| 知道对方内容吗 | 知道引擎地址与版本 | **不知道**，只认契约与 bundle 目录 |
| 耦合点 | 调 shot_play | 被调；不驱动桌面 |
| CI | 不跑引擎测试 | 只用合成夹具，不跨仓 |
| 单门文档 | docs/ENGINE.md | docs/UPSTREAM.md |

| 机器 | 职责 | 有 / 没有 |
| --- | --- | --- |
| **Windows** | 内容：录屏、重绘、素材、声音、剪辑 | 有 raw / rgb / rgba / habit / nte_extract；没有 Hyprland，不能跑 Shot 1 桌面录制 |
| **Arch** | 引擎 + 桌面录制 + 成片合成 | 有 Rust / Hyprland / foot / gpu-screen-recorder / work/shot1；raw 母版不在本机 |

## 3. 为什么说边界算清楚

1. **ADR-0005** 明确两条轨互不设卡：出片不等 L2/4K/输入层；引擎不等 18 段拍完；引擎不做桌面自动化。
2. **shot_play 接口**写死在 ADR-0005：bundle / timeline / track / wait-for / ready / start-at / hold-ms / hash / at。
3. **shot1 验收记录**明确“引擎画了什么 / 没画什么”：只有角色 pane；其余 pane 是真实程序。
4. **ENVIRONMENT 三件套**把 Windows / Arch 的目录、工具、算力分开；ENVIRONMENT-WINDOWS.md 与 ENVIRONMENT-ARCH.md 标题都写了机器名。
5. **#16 已砍**是一个正确的边界动作：出片用 hyprctl 写死窗口编排，没有把引擎拽成桌面自动化工具。

## 4. 本轮已修

| # | 位置 | 修正 |
| --- | --- | --- |
| 1 | docs/ENGINE.md | 开发 HEAD 从 001d03b 改到 36d815d（#17 验收 / #15 生产形状回归） |
| 2 | docs/film/shots/shot-02.md | 删除“等 #38 之后的镜头表”这个错误依赖；改为待开 #9 时间轴与转场；#38 不是 Shot 2 前置 |
| 3 | AGENTS.md | 当前默认从 #20 改为“Shot 1 已交付；下一步 Shot 2（先做第二次取样）” |
| 4 | docs/ENVIRONMENT.md | 增加“每次开工/收工同步检查”：两机两仓都 0/0；两边都 push；写“本机”必须标机器名 |
| 5 | Project #38 | cue 表从“供 ElymsPrism #16 消费”改为“给内容侧录制脚本 hyprctl / ffmpeg 消费；引擎不驱动桌面（ADR-0005）” |

## 5. 仍然不清晰 / 待定

| 严重度 | 事项 | 现状 | 建议 |
| --- | --- | --- | --- |
| **高** | 两机同步靠手拉 | 2026-11-17 Arch 曾落后一个提交而无人察觉；现在只有文档纪律，没有机制 | 开工/收工各跑一次 git status -sb；两仓都 0/0 才走。下一步可做一个小脚本，但先别引入新工具 |
| **中** | #38 已关（20:xx） | Shot 1 delivered；场景画布进 shot-01.md | 不再作为成品票；后续迭代另开票 |
| **中** | #11 已关（20:xx） | Decision delivered；#15 实现；剩余语义 → #18 | 保留 #18 跟进 583.5 取整 / 切点归属 / pause-seek / 多窗口同步 |
| **中** | ~~Shot 2 没有执行票~~ → 已开 **#39** | `docs/film/shots/shot-02.md` 卡 + 第二次取样闸门 + #39 票面（判据已写进票） | 段轴 / 场景画布仍由发起人填；填完即可开工 |
| **低** | 历史文档里的“本机”没标机器 | 11-08/11-09 的 inbox、research、settlement 仍是单机时代写法 | 在当前仍被引用的 docs/research/2026-11-09-elyms-asset-inventory.md 开头加“Windows 实测”；历史 inbox 可不逐条改 |
| **低** | 11-17 健康报告的“合成没脚本”已过期 | stitch.py 已固化；报告是 18:40 的快照 | **2026-11-19 已在报告里加一行指针**，正文不改（快照留原样） |
| **观察** | 仓库体积 | 已跟踪 **166.4 MB**（2,168 文件）；.git 47 MB；ADR-0004 的 LFS 阈值 200 MB | 下一批成品索引前先看余量；接近 200 MB 就迁 LFS 或外链 |

## 6. 健康度

| 检查 | 结果 |
| --- | --- |
| Git | 两仓 0 ahead / 0 behind，工作区干净 |
| Prism 测试 | cargo test 全绿；cargo clippy 无警告 |
| Project 索引 | python3 tools/shot1/make_index.py --check → OK: 30 render(s) |
| 投稿 | 37 个文件 / 37 行索引；2 decided / 32 distilled / 3 ticketed |
| 内部链接 | 全通；唯一“断链”是 assets/README 的示例占位 assets/xxx.png |
| 符号链接 / Windows 非法名 | 无 |
| 大文件 | 2 个 >2 MiB：5.4 MB 720p 预览、5.2 MB BGM；均在 ADR-0004 的成片级例外记录内 |
| 未跟踪的非预期文件 | 无；work/ 按设计忽略 |

## 7. 建议的收口顺序

1. **已执行： #38 / #11 已关；剩余语义 #18；Shot 2 #39 已开。**
2. **Shot 2 开工时开执行票**，并把第二次取样判据写进票面。
3. **每次换机/收工**跑同步检查；这是目前唯一真实会咬人的边界风险。
4. 下一批成品索引前看 166.4 MB → 200 MB 的余量（**约 34 MB**）。

## 8. 结论

**分工和明细是清楚的**：仓、机、轨、接口、验收记录都对得上；ADR-0005 是这套边界的硬约束。票已按 closeout 收口，跨机同步已有 sync_check.py 兜底；现在欠的是下一次交付时继续执行，而不是再补架构。

## 9. 执行记录（2026-11-17 20:xx）

- #38 关闭：delivered；Shot 1 场景画布进 shot-01.md；后续 #39。
- #11 关闭：decision delivered；#15 实现；剩余语义 #18。
- #39 开：Shot 2 完整 6.93 s，第二次取样写进票面。
- #18 开：583.5 取整 / 切点归属 / pause-seek / 多窗口同步。
- tools/sync_check.py 落地并实跑：两仓 0/0，clean。
- docs/agents/issue-tracker.md 增补 closeout 模板；AGENTS 增收口/同步纪律。

### 2026-11-19 跨仓对账

- 两仓 0/0，`tools/sync_check.py` 绿；引擎自 2026-11-17 起无新提交。
- 修 4 处漂移：引擎 `README.md` 的 #11（已关，剩余语义 → #18）、本审计的「Shot 2 没有执行票」
  （已开 #39）、体积数（171.6 → **166.4 MB**）、健康报告第 2 条加「合成已固化」指针。
- `#39` 补 `wayfinder:task` 标签（此前为空；票面里那条「只读权限打不上标签」的说明是错的，已能打）。

