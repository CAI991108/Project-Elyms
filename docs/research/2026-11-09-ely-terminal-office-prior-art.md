# ELYTerminal / ElyOffice 先例研究 —— 管线、工程流程、技术栈

> 对应票：[#23](https://github.com/CAI991108/Project-Elyms/issues/23)（`wayfinder:research`，已结）。
> 服务票 [#7](https://github.com/CAI991108/Project-Elyms/issues/7)（拆「代码出片」模块）、[#8](https://github.com/CAI991108/Project-Elyms/issues/8)（渲染核心）、[#9](https://github.com/CAI991108/Project-Elyms/issues/9)（时间轴）、[#11](https://github.com/CAI991108/Project-Elyms/issues/11)（交付）、[#14](https://github.com/CAI991108/Project-Elyms/issues/14)（治理验收）、[#15](https://github.com/CAI991108/Project-Elyms/issues/15)（DESIGN/清单）、[#20](https://github.com/CAI991108/Project-Elyms/issues/20)（录屏→习惯链路）。
> 快照（`git rev-parse HEAD` 已核，与任务给定一致）：ELYTerminal `fdca49aca4400467ed08bd8d873f82348de797a3`（0.2.3，2026-11-05）；ElyOffice `dc32744d5daa5aedb6e1204a18010a20e8a68302`（0.1.15，2026-11-07）。克隆在 `%TEMP%\ely-research\`，仓库内无副本。
> 方法：只读一手文件（README/PRD/AGENTS/TASKS/Cargo/CI/scripts/docs/src/site）；`vendor/`、`reference/`、`engines/` 视为第三方，不作本仓库设计证据。
> 口径：本项目**尚未定语言、无代码**。故本文区分「可借的机制」与「只是因为他们用 Rust/GPUI 才成立的选择」。
> 时点：#22 已于 2026-11-09 01:02 关闭（措辞 1，只澄清 §2 的适用范围）；ADR-0001 同日放宽「手写」为「可手写，也可由外部渲染提炼」。下文按当前 `docs/CHARTER.md` 与 ADR-0001 核对，旧口径不再引用。

## 0. 结论先行

1. **可借**：把「人读分镜」与「机器 EDL」做成同一套时间网格的两份表示——`STORYBOARD.md`（112 BPM / 42 小节 / 90.000 s，切点全在拍上）与 `edit/plan.json`（每段 `anchors: [[拍点, 秒], …]`，第一个数是拍偏移，不是帧号）。落到 [#9](https://github.com/CAI991108/Project-Elyms/issues/9)。
2. **可借**：`edit/check.sh` 的验收手法——按**切点边界帧**抽固定帧号列表、批量做 contact sheet。这是「按边界抽帧」而非「随机抽帧」，正是 #14 缺的那一步。
3. **可借**：需求 → 证据 → 状态的逐条验收表，且**未验证项必须点名**（ELYTerminal `tasks/acceptance.md` 用 `Pass/Partial/Open`；ElyOffice `docs/acceptance.md` 用「过审 / 不修 / 未过审」，形状相近、状态词不同）。落到 [#14](https://github.com/CAI991108/Project-Elyms/issues/14) / [#15](https://github.com/CAI991108/Project-Elyms/issues/15)。
4. **可借**：`Frame`/`Ink`/`Paint`/`boxes` 的四段分层，以及「U+2500–259F 与半块**当几何画、不走字体**」。落到 [#8](https://github.com/CAI991108/Project-Elyms/issues/8)，与宪章 §4 同向。
5. **不借**：`src/pet/` 的 `Bone` 枚举 + 逐层矩阵 + `look/curves.rs` 连续缓动。这是宪章 §2 明确排除的骨骼-绑定路线；`#22` 只澄清了「素材来源」，没放宽运行时。ADR-0001 同日放宽了「手写」来源（可由外部渲染提炼），但第 1/3/4 条未动——不绑骨、不插值、运行时只采样播放；自动产出只是候选，进库要人确认 + 映射闸门。
6. **技术栈不借**：Rust/GPUI 是桌面 GUI 栈，阶段一的 TUI 不因此选 Rust；`alacritty_terminal`/`vte`/ConPTY 是终端模拟器的复杂度，我们不需要。P2 若做桌面壳再回来看。

## 1. ELYTerminal

### 1.1 它到底是什么

- **一个 GPUI 桌面终端模拟器**，不是 TUI，也不是框架：单二进制 crate `elyterminal`，0.2.3，edition 2024，Rust 1.95，MIT。见 [Cargo.toml](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/Cargo.toml#L1-L9)、[README](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/README.md#L12)。
- 卖点是「左边会话、中间终端、右边 Git/Files」+ 每个设置都有控件 + 静音无遥测（[PRD §1](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/PRD.md#L7-L15)）。
- 引擎不是自研 VT：网格/解析器/PTY 来自 `alacritty_terminal` 0.26，经 `[patch.crates-io]` 换成本组织 fork；`vte` 0.15 同样是 fork（[Cargo.toml L12, L76-82](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/Cargo.toml#L76-L82)）。**这是「借引擎、自持应用层」的典型**，与「自研渲染」无关。

### 1.2 架构与管线（PTY → 状态 → 渲染 → 字体 → 输入 → 配置）

五段，边界清楚，全部在 `src/term/` 内（[mod.rs](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/src/term/mod.rs)）：

1. **PTY + tap（旁路扫描）**：`pty` 起程序，`tap` 包住 reader，在**解析器之前**扫 OSC 0/2/7/9/99/133/777/5522/7501、CSI 22t/23t、鼠标模式、win32-input-mode（[AGENTS.md L51](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/AGENTS.md#L51)）。因为 vte 会丢 OSC 7，所以「先扫后解析」是必需而非风格。
2. **状态**：alacritty 的 `Term`/网格 + ELYTerminal 自己的 `titles`/`marks`/`status`/`notify`/`reports`（同上）。OSC 7501 的程序状态被做成「按 id 的记录表」，新提示符丢 working/blocked/idle、保留 done/error（[PRD §5 L49](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/PRD.md#L49)）。
3. **帧**：`frame::Frame { rows: Vec<Row>, cursor, caret }`，每 `Row` 是「一行文本 + `(byte offset, Style)` 的 run + 单独定位的簇」（[frame.rs L27-L66](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/src/term/frame.rs#L27-L66)）。**注意：这是终端语义帧，不是像素帧缓冲**——别把两者等同。
4. **色**：`ink::Ink` 把主题 16 色 + 程序用 OSC 4/10/11/12 设的色合成一张解析表（[ink.rs L9-L45](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/src/term/ink.rs#L9-L45)）。
5. **绘制**：`paint` 画行与装饰；`boxes` 把制表符/块元素/powerline **当几何**画——`Shape::Rect { x,y,w,h,alpha }` 或 `Shape::Fill(polygon)`，`drawn()` 判定 `'\u{2500}'..='\u{259F}' | '\u{E0B0}'..='\u{E0B7}'`（[boxes.rs L6-L24](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/src/term/boxes.rs#L6-L24)）。理由写得很直白：整设备像素、线宽取下划线宽、每格自裁，**线条跨格才接得上，与字体无关**（[AGENTS.md L79](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/AGENTS.md#L79)）。
6. **字体**：JetBrains Mono 默认 + 有序 fallback + 单独 CJK 字体 + 私有区图标用随包 Nerd Font（[PRD §5 L56](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/PRD.md#L56)）。字体测试要自带 `main`，因为 gpui 只在主线程建 macOS platform（`[[test]] name="fonts" harness=false`，[Cargo.toml L90-92](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/Cargo.toml#L90-L92)）。
7. **输入**：xterm 编码 + kitty keyboard protocol + Windows win32-input-mode + IME/死键 + 点击移光标（[PRD §5 L58-L61](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/PRD.md#L58-L61)）。规则细节全在 AGENTS 的「Decisions」里按日期留存。
8. **配置**：单一 `settings.json`；**未知字段拒绝**、坏文件停机且**永不覆写**、写临时文件再 rename、唯一写者 `SettingsStore`（[store.rs L84-L128](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/src/settings/store.rs#L84-L128)、[AGENTS.md L97](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/AGENTS.md#L97)）。测试里专门有「两个写者重叠保存后只剩一个完整文件」。

### 1.3 工程流程（这是最值得看的一半）

四层文档，各司其职，且**有强制耦合**：

| 层 | 文件 | 作用 | 规模 |
| --- | --- | --- | --- |
| 需求 | `PRD.md` | 按构建顺序分章，一章一交付 | 185 行 |
| 进度 | `TASKS.md` | T01–T170，一条一行；勾选条件是「codex/Claude 复审通过」 | 309 行 |
| 审查 | `tasks/reviews*.md` | 每条 ≤3 轮，记 commit、PASS/FAIL、缺陷、怎么修的 | 4 文件 |
| 验收 | `tasks/acceptance.md` | PRD **逐行** → 任务号 → 证据 → `Pass/Partial/Open` | 109 KB |

- 门：`scripts/check.sh` = `cargo fmt --check` + `clippy -D warnings` + `cargo test` + **500 行上限** + **禁止多行注释**（[check.sh](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/scripts/check.sh)）。500 行规则连非代码文件一起数，只豁免 `Cargo.lock`/`package-lock.json`。
- CI：`ci.yml` 四 job——macOS 自托管跑 `check.sh`、Windows ARM64 托管、Windows x86_64 自托管、Linux 在容器里**降权到普通用户**跑（因为 root 会忽略测试要查的文件权限）（[ci.yml](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/.github/workflows/ci.yml)）。
- 发布：手工 dispatch 的 `release.yml` 只在**带签名身份的 macOS runner** 上出 dmg 并公证；Windows/Linux 产物由各自脚本先出、人工挂到 draft（[release.yml](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/.github/workflows/release.yml)、[PRD §15](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/PRD.md#L176-L181)）。
- 打包：每平台一个脚本（`mac-app.sh` / `windows-zip.ps1` / `linux-packages.sh`），Linux 一次构建出 tar/deb/rpm/AppImage + `.sha256`；Homebrew cask 与 winget 清单由 `package-managers.sh` **从发布产物的摘要生成**（[packaging/](https://github.com/ELY-Open-Source/ELYTerminal/tree/fdca49a/packaging)）。
- 测试：单元测试 + `tests/fonts.rs`、`tests/ime.rs`；UI 靠 `examples/shot`——把真实按键/鼠标/拖放脚本化成 `SPECS`，跑真程序并截图（[AGENTS.md L22-L31](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/AGENTS.md#L22-L31)）。**这套 UI driver 只在 macOS 可用**。
- 基准：**我没有在仓库里找到 `benches/` 或 criterion 配置**（见 §6）。性能证据是零散的实测记录（如 T161「1,049,760 例对比」）。

### 1.4 技术栈与依赖治理

- 单 crate，无 workspace；依赖全部锁精确版本（`=0.26.0`、`=0.3.8`）；`ely-gpui-component` 用 git + `rev` 钉死。
- `[patch.crates-io]` 同时换 4 类东西：alacritty fork、vte fork、三个 gpui 平台 fork、本地 `vendor/xim-ctext`（[Cargo.toml L76-L82](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/Cargo.toml#L76-L82)）。每个 fork 都写「crates.io 的什么版本 + 哪几处改动」，并在 README 里写「什么时候可以去掉」。
- 没有 `deny.toml`；许可证治理靠**人工清单**（见下）。

### 1.5 许可边界（Ghostty 是「行为标尺」，不是「代码来源」）

这是本次最该记住的一条工程判断：

- 仓库 MIT（[LICENSE](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/LICENSE)），另设 `LICENSE-GHOSTTY`：**只**把 box drawing 的 sprite 规则与按键编码这两处按 Ghostty 的 MIT 代码来实现（[README L63](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/README.md#L63)、[AGENTS.md L79-L80](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/AGENTS.md#L79-L80)）。
- **Ghostty 的 shell-integration 脚本是 GPL，他们没有抄**，而是自己重写了一套注入脚本（zsh 走 `ZDOTDIR`、bash 走 `--rcfile`、fish 走 `XDG_DATA_DIRS`、PowerShell 走 `-NoExit -Command`），并在 AGENTS 里明写「ELYTerminal's own scripts (not Ghostty's, which are GPL)」（[AGENTS.md L52](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/AGENTS.md#L52)）。
- 其余资产逐项挂许可：主题来自 iTerm2-Color-Schemes（MIT，`assets/themes` 内附 LICENSE）、字体 OFL、`vendor/xim-ctext` 的表来自 libX11（SunSoft/Bruno Haible 声明）、ConPTY MIT（[README L63](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/README.md#L63)）。
- 结论：**「按某实现的规格重写」与「复制其代码」被当成两件事分别处理**，且许可差异（MIT vs GPL）是重写的直接理由。

## 2. ElyOffice

### 2.1 它到底是什么

- **离线优先的办公套件**：8 个桌面 app（Doc/Table/Show/PDF/Mail/Tree/Mark/Agent），Rust + GPUI，无账号无云（[README L3-L16](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/README.md#L3-L16)）。
- 文档内核**不自研**：Doc/Table/Show 走 LibreOfficeKit（独立工作进程），PDF 走 MuPDF + Tesseract，Markdown 走 `pulldown-cmark` 自建树（[agents.md 技术栈表](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/agents.md)）。

### 2.2 monorepo 的 app / crate 边界

- `[workspace] members = ["apps/*", "crates/*"]`，`exclude = ["engines", "reference"]`，resolver 3，全工作区 0.1.15 / Rust 1.98 / MIT（[Cargo.toml L1-L12](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/Cargo.toml#L1-L12)）。
- 边界按**「谁编 C/C++」**切，这是关键：`ely-lok`、`ely-pdf-worker` 是唯一编引擎的包；`ely-pdf-engine` 只放协议与客户端（纯 Rust）；`ely-ui`/`ely-platform` 是横切；`ely-office` 是「文档应用共用外壳」（标签、会话、保存、关闭询问、冲突、密码）。
- 扩展机制：**没有插件系统**。扩展靠 `Host` trait + 组合（应用实现格式表 `Kind`、每标签附加数据、内核回报钩子；共用逻辑以扩展 trait 提供），见 [docs/decisions.md 2026-10-04](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/docs/decisions.md)。
- 文件格式：全部交给引擎（DOCX/ODT/XLSX/ODS/PPTX/ODP/PDF）；自有格式只有恢复点（AES-256-GCM，密钥进系统凭据库）。保存是「暂存写入 + 校验 + 原子替换」，失败留原文件与未保存内容（同上）。
- **渲染边界**：界面在 GPUI 里画，**文档页面不在**——由引擎进程出图块（LibreOfficeKit `paintTile`；PDF 由 MuPDF worker 渲染），应用只做命中、滚动、缩放与装饰。这条「引擎进程 + 图块表面」的切法让崩溃隔离与许可证隔离同时成立（[docs/decisions.md 2026-10-01/10-04](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/docs/decisions.md)）。
- 与本项目的关系：**他们的「文档模型」是别人的**（LOK/MuPDF），所以文档模型那层没什么可借；可借的是「重的一端放进程外、轻的一层归自己」这条边界直觉（对应 Elyms 的「渲染核心是纯函数」）。

### 2.3 出片管线（`site/video/`，与本项目最相关）

- **节拍网格**：112 BPM，4/4，42 小节，90.000 s；一拍 0.5357 s，一小节 2.1429 s；**所有切点与落位都在拍上**；「画面不留空：每一拍都有东西落下、移动或切换」（[STORYBOARD.md](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/site/video/STORYBOARD.md)）。
- **人读分镜**：按小节列「画面」，逐段写清镜头运动、字幕、strong beat 落在哪。
- **机器 EDL**：`edit/plan.json` —— 一个 `window` 框 + 每段 `app/title/en/zh` + `pieces`，每个 piece 是 `anchors: [[拍点, 秒], …]`（第一个数是小节内的拍偏移，`edit.py` 再乘 `60/112` 换成秒；[plan.json](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/site/video/edit/plan.json)、[edit.py](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/site/video/edit/edit.py)）。**同一时间轴，两种读者**。
- **V1–V6 任务链**：分镜与节拍 → 代码合成配乐（WAV，无版权问题）→ 六应用真录屏（1920×1080 60fps，逐帧核过）→ 等轴场景（无头浏览器固定帧时间）→ 合成（字幕中英、音画按拍对齐）→ 导出与核对（H.264+AAC，逐段查画面与声音）（[TASKS.md](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/site/video/TASKS.md)）。
- **脚本化录屏** `record/lib.sh`：新 `HOME` + **预写确定性的 `settings.json`**（窗口位置/尺寸/面板）→ 启动 → `wait_log` 等日志文本 → 按 AX 元素名求点击坐标 → 以 ~12 字/秒带抖动输入 → `ffmpeg avfoundation` 60fps 录窗口 → **`mark` 把关键时刻记成「片内秒数」** → `record_stop` 转 1920×1080 / CRF 16 并**抽 start/middle/end 三帧**到 check 目录（[record/lib.sh](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/site/video/record/lib.sh)）。
- **切点验收** `edit/check.sh`：`ffprobe` 先报格式，再用 `select='eq(n,…)'` 按**固定帧号列表（切点边界与修正点）**抽 PNG，然后每 12 张拼一张 640×360 的 contact sheet（[edit/check.sh](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/site/video/edit/check.sh)）。
- **语义验收** `scenes/verify.mjs`：起 Vite + 无头 Chromium，逐帧断言「转场帧上六块屏位置不跳、每块只放自己那条录屏的第 N 帧、淡出后才消失」——**断言的是「对不对」，不是「像不像」**（[verify.mjs](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/site/video/scenes/verify.mjs)）。
- **15 秒竖版**：`BRIEF.md` 用 frontmatter 固定 `workflow/flow/storyboard/aspect/language/length/destination/message`；`SCRIPT.md` 给逐秒表 + 整段连读 + 「配乐 −16 LUFS，叠口播时把音乐压低 8–10 dB」（[BRIEF.md](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/site/video/bilibili-15s/BRIEF.md)、[SCRIPT.md](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/site/video/bilibili-15s/SCRIPT.md)）。
- **HyperFrames 是第三方框架**：`hyperframes.json` 指 schema/registry，`AGENTS.md` 是 HyperFrames 自带的项目说明（钉 CLI 版本、`data-start` 计时、`window.__timelines`、禁止 `Date.now()/Math.random()`/网络、改完必须 `npm run check` 再看帧）（[hyperframes.json](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/site/video/bilibili-15s/hyperframes.json)、[AGENTS.md](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/site/video/bilibili-15s/AGENTS.md)）。**这份 AGENTS.md 是框架脚手架，不是 ElyOffice 自己的约定**——引用时要分清。

### 2.4 CI / 发布 / 打包 / 依赖治理

- **PR 门**（`pr.yml`，只用 GitHub 托管机）：项目规则 `scripts/check.sh` → **记录一致性**（`records.py` + `test-map.py`，然后 `git diff --exit-code docs/test-map.md`）→ 许可/公告/来源（`scripts/deny.sh`）→ **panic 计数与基线对比**（`scripts/panics.py`）→ clippy `-D warnings` → 免引擎测试（显式 `--exclude` 八个引擎包）（[pr.yml](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/.github/workflows/pr.yml)）。
- `scripts/check.sh`：500 行上限（**排除 `vendor/`、`reference/`、`patches/`**）+ 注释规则 + 行尾规则（[check.sh](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/scripts/check.sh)）。
- **依赖治理**：`deny.toml` —— `yanked = "deny"`、`unsound = "all"`、`multiple-versions = "deny"` + 显式 skip 清单、`unknown-registry/unknown-git = "deny"`、`allow-git` 只放自家组件库（[deny.toml](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/deny.toml)）。
- **三种「上游」被分开对待**：`reference/`（只读上游源码，按 `scripts/fetch-references.sh` 钉 commit，不审）、`patches/`（对 LibreOffice/MuPDF 的补丁，随源码发行）、`vendor/`（crates.io 副本 + 本项目修复，经 `[patch.crates-io]` 换入，**首个提交为原样，其后才是修复**）（[agents.md 目录节](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/agents.md)）。
- **打包**：`packaging/apps.tsv` 一张表驱动八个应用的二进制名/桌面分类/发布批次/**许可证表达式**/一句话简介（如 `ely-pdf` 是 `MIT AND AGPL-3.0-or-later`），Linux、Nix、WinGet 都从这张表取字段（[apps.tsv](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/packaging/apps.tsv)、[nix/release.json](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/nix/release.json)）。
- **审查**：`scripts/review.sh` 在 herdr 分栏里交给另一个 Claude Code，≤3 轮；TASKS 的状态语义是 `[x]` 过审 / `[~]` 三轮用尽但末轮缺陷已修并有回归 / `[!]` 外部阻塞（[tasks/TASKS.md](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/tasks/TASKS.md)）。
- **文档**：`PRD.md`（需求）/ `agents.md`（技术栈+规则+命令，单一事实来源）/ `tasks/TASKS.md`（进度真相）/ `docs/decisions.md`（按日期决策）/ `docs/acceptance.md`（审计逐条结论与证据）/ `docs/test-map.md`（**由脚本生成**）/ `docs/licenses.md`。

## 3. 横向对比

| 维度 | ELYTerminal | ElyOffice | 对本仓库 |
| --- | --- | --- | --- |
| 形态 | 单 crate 桌面终端 | 8 app + 10 crate 办公套件 | 都太重；只借**边界切法** |
| 时间/分镜 | 无 | `STORYBOARD.md` + `plan.json` 双表示 | **可借**（#9） |
| 出片验收 | `examples/shot` 驱动真 UI 截图（macOS only） | 切点抽帧 + contact sheet + 语义 verify | **可借**（#14） |
| 需求→证据 | `acceptance.md` 逐行表（109 KB） | `acceptance.md` 审计表 + 生成式 `test-map.md` | **可借形状，不借体量** |
| 规则门 | `check.sh`：fmt/clippy/test/500 行/禁多行注释 | `check.sh`：500 行/注释/行尾 + deny + panic + 漂移检查 | 500 行可借，其余暂缓 |
| 依赖治理 | `[patch]` 四类 fork，无 deny | `deny.toml` + vendor/patches/reference 三分 | 三分法可借（#16 台账） |
| 许可 | 逐资产挂许可，GPL 部分**重写而非复制** | 逐 app 许可证表达式，AGPL 引擎如实标注 | **可借纪律**（#16） |
| 配置/清单 | 严格解析 + 原子写 + 永不覆写 | 恢复点/索引同样「暂存后原子替换」 | **可借**（#20） |
| 状态机 | 程序状态记录表（OSC 7501） | 文档会话八态 + 保存票据 | 参考 |
| 与宪章 §2 | `pet/` 有 `Bone` + 矩阵 + 缓动 | 无 | **不借** |

### 3.1 技术栈判断

- **不要因为这两个仓库用 Rust/GPUI 就选 Rust/GPUI。** 两个仓库都是桌面 GUI：ELYTerminal 是终端模拟器，ElyOffice 是 Office 套件；阶段一是 TUI + 代码出片，介质不同。把「他们用 Rust」当默认值，会跳过 #3 的终端选型。
- **不要引入 `alacritty_terminal` / `vte` / ConPTY。** 我们不需要 VT 语义、PTY、OSC 扫描；那是终端模拟器的复杂度，不是我们的。
- **P2 才看 GPUI。** 若将来做桌面壳，ELYTerminal 是 GPUI 终端集成、IME、剪贴板、跨平台打包的强参考；ElyOffice 是多应用壳、worker 隔离、离线文件模型的强参考。现在不建票。
- **真正可搬的「技术栈」是工具链**：ffmpeg/ffprobe、Python、Playwright、固定版本的 CLI、contact sheet、确定性 seed。它们不绑定语言。

## 4. 对本仓库的建议（≤5）

1. **借「双表示时间轴」**：一份人读 `STORYBOARD.md`（BPM/小节/拍/切点），一份机器 EDL（`cuts[].at` 用秒且断言落在拍上）。落到 [#9](https://github.com/CAI991108/Project-Elyms/issues/9)；若 #17 定下时长与曲速，再把镜头表写进 `docs/spec/010-film.md`。
   **代价**：两份要同步，必须加一个 `beats.py`/`beats.ts` 式校验（否则就是 ELYTerminal `T168` 那种「文档陈旧」缺陷）。**与宪章**：不冲突；§3 帧缓冲不受影响（EDL 是输入，不是渲染路径）。
2. **借「按边界抽帧 + contact sheet」做 #14 的机械验收**：从 EDL 的 cut 秒生成帧号列表，抽帧、拼图、人工看。落到 [#14](https://github.com/CAI991108/Project-Elyms/issues/14)。
   **代价**：依赖 ffmpeg；Windows 上要先确认可用（可用 `winget` 装）。**与宪章**：不冲突，属验收工具，不进运行时。
3. **借「需求→证据→Pass/Partial/Open」的表，但按镜/按集分片**：一镜一表（十行级），不要一张 100 KB 的总表。落到 [#15](https://github.com/CAI991108/Project-Elyms/issues/15) 的交付前清单。
   **代价**：需要每次出片后手填证据路径；建议至少让「证据」列指向具体文件与行。**与宪章**：不冲突。
4. **借 `Frame`/`Ink`/`Paint` 的分层名与「半块当几何画」**：`(state,t) → Frame`（语义帧：cell + 前/背景色）→ 调色板解析 → 绘制；U+2580/2584/2588 用矩形而非字体字形，避免字体接缝。落到 [#8](https://github.com/CAI991108/Project-Elyms/issues/8)。
   **代价**：要自己定 cell 几何与 device-pixel 对齐规则（他们为此写了 305 行表 + 只取 3 个字符即可，**只借判断，不抄表**）。**与宪章**：**加强** §4（真彩 + 半块的可移植底线），不碰 §3。
5. **借「严格解析 + 原子写」到 #20 的中间产物**：`shots.json` / habit manifest 一律「未知字段拒绝、坏文件不覆写、临时文件 + rename、单一写者」。落到 [#20](https://github.com/CAI991108/Project-Elyms/issues/20)。
   **代价**：要现在定 schema 版本字段（他们**没有**迁移，坏文件直接停机；Elyms 的中间产物会反复改版，必须自带 `version` + 显式迁移或拒绝）。**与宪章**：不冲突（§附则 A 只管大文件进 git）。

## 5. 不适用与风险

- **`src/pet/` 是边界案例，不是方案**。可借的只有三件：① `Mood`（Calm/Done/Working/Error/Waiting）→ `Act`（Calm/Doze/Cheer/Work/Wait/Fret/Wink）的**离散映射**，且「最紧迫的 mark 决定 mood」是一条可测规则（[look.rs L15-L61](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/src/pet/look.rs#L15-L61)）；② 测试写法——断言具体时刻的具体值（「3.48 s 眼闭合 < 0.1」「mark 是淡出不是消失」），这是习惯库最该有的回归形状（[look/tests.rs](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/src/pet/look/tests.rs)）；③ 窗口行为纪律——**永不从终端抢键**（macOS 面板非必要不 key、Windows 按下不激活、X11/Wayland 按下不移焦点）（[AGENTS.md L128](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/AGENTS.md#L128)），在 TUI 里等价于「不夺输入、不抢 alternate screen」。
  **明确不借**：`Bone` 枚举（Body/Head/Lid/Iris/Arc/Lines/Brows/Blush/Mouth/Lock/Ahoge/Hand/Mark）+ 每层 `TransformationMatrix` + pivot 的 turn/grow/shift（[rig.rs L20-L60, L180-L234](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/src/pet/rig.rs#L180-L234)），以及 `look/curves.rs` 的连续缓动（正弦呼吸、`smooth`/`overshoot`/`wiggle` 关键帧插值）（[curves.rs](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/src/pet/look/curves.rs)）。理由：宪章 §2 排除骨骼/绑定/混合树/物理/逐帧求解；ADR-0001 第 3 条要求「运行时只采样与播放」，第 1 条仍是不绑骨（第 2 条只是把「手写」放宽为「可手写，也可由外部渲染提炼」）。`pose(t)` 是**算出来的**连续函数，方向相反。
  **#22 / ADR-0001 的现状（只登记，不替它决定）**：#22 已关闭，采「措辞 1（只澄清）」——§2 写明「本条约束运行时与资产单位，不约束素材来源」（[CHARTER.md §2](../CHARTER.md)）。ADR-0001 同日放宽了第 2 条的「手写」：习惯可手写，也可由外部渲染提炼；但自动产出只是**候选**，进库要人确认，且新增第 7 条「情境→动作映射」闸门（[ADR-0001 修订记录](../adr/0001-no-skeleton-habit-bank.md)）。**素材来源不撞 §2，但 `Bone`/矩阵/连续缓动仍撞第 1/3/4 条**；所以 pet 不能当运行时或资产单位，最多只能作为「外部渲染 → 候选姿态」的素材来源，且要过人工确认与映射闸门。本文不建议现在走这条路。
- **Rust / GPUI / 单 crate 不构成建议**：两个仓库都是桌面 GUI，TUI 阶段一的约束（帧缓冲唯一中间表示、半块字符、终端交集）与它们的技术栈没有因果关系。把它们的选择当默认值，会违反「还没定语言」的前提。
- **alacritty/vte/ConPTY 那一套不可搬**：那是 VT 模拟器的引擎，Elyms 要的是**从帧缓冲出发**的渲染，没有 VT 语义要兼容。
- **HyperFrames 专属，不可借**：`hyperframes.json` 的 schema/registry、`data-start`/`class="clip"`/`window.__timelines` 契约、`preview --background` 的 Studio 交接、`npm run check` 的 lint 家族。可借的只有三条**通用**约定：钉死渲染器版本、禁止 `Date.now()/Math.random()`/网络（确定性）、改完必须看帧再回复。
- **风险：许可**。仓库当前无 LICENSE（宪章 §6），按项目口径**不直接搬代码**——ELYTerminal 的做法（GPL 部分重写、MIT 部分挂 `LICENSE-GHOSTTY`）说明「照规格重写」是可行路径；Elyms 借鉴时应停在**机制与规则**层面，不复制代码与素材。这是项目判断，不是法律意见。
- **风险：派生文档会漂**。两仓库都出现过：ELYTerminal `T168` 因「settings 计数与任务陈旧」被判 FAIL（[reviews.md T168](https://github.com/ELY-Open-Source/ELYTerminal/blob/fdca49a/tasks/reviews.md)）；ElyOffice `Cargo.toml` 是 0.1.15 而 `nix/release.json` 仍写 0.1.13（[Cargo.toml L8](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/Cargo.toml#L8) vs [nix/release.json L2](https://github.com/ELY-Open-Source/ElyOffice/blob/dc32744/nix/release.json#L2)）。**结论：能生成的别手写**（ElyOffice 的 `test-map.md` + `git diff --exit-code` 是对的方向），手写的就要有漂移检查。
- **风险：体量**。109 KB 的验收表与 41 KB 的决策日志，对人是资产，对 agent 是上下文税。本次任务本身就被要求「不要通读」，这本身就是证据。

## 6. 未证实

- **ELYTerminal 没有基准套件**：我在 `Cargo.toml`、目录树与 AGENTS 的 Commands 里都没找到 `benches/`/criterion；这是「我没找到」，不是「他们没有」。
- **`examples/shot` 是否能在非 macOS 用**：AGENTS 明写 macOS，且提到需要屏幕录制权限；其他平台未验证。
- **ELYTerminal 的测试总数**：`reviews.md` T170 记「447 tests（Windows x86_64）」，acceptance 里另处记 alacritty fork 的 144/190；两者不同层，我未统一核对。
- **ElyOffice 许可证口径**：根 `LICENSE` 是 MIT，但 `packaging/apps.tsv` 逐 app 写 `MIT AND MPL-2.0` / `AND AGPL-3.0-or-later`；`tasks/TASKS.md` C01.1 又提到「AGPL 许可字段」。三者如何调和（根 MIT 是否覆盖引擎链接）我未查证，**不要引用为结论**。
- **`site/video/update-0.1.5` / `update-0.1.10` / `update-0.1.12` 是否仍在维护**：结构差异大（0.1.5 是 React/Remotion 风，0.1.10 是 liquid/WebGL，0.1.12 更薄），我未确认哪条是现行管线；本文的管线结论只基于 `STORYBOARD.md`、`plan.json`、`check.sh`、`lib.sh`、`verify.mjs` 这几个顶层文件。
- **HyperFrames「钉版本即可重渲染一致」**：这是其 AGENTS.md 的主张，我未复现。
- **节拍与切点的机械一致性**：`STORYBOARD.md` 声称「所有切点都在拍上」，`plan.json` 的 anchors 是「拍点+秒」；我**没有**逐条验算 42 小节 × 每拍是否真的对齐（只抽查了 4.29/8.57 一类的边界值吻合小节长 2.1429）。
- **`pet/` 的性能与开销**：AGENTS 记「working 12.5 fps 而非每刷新一帧」，我未测。

## 7. 关联

- 票：#7（代码出片）、#8（渲染核心）、#9（时间轴）、#11（交付）、#14（治理）、#15（DESIGN/清单）、#20（录屏→习惯）、#22（§2 澄清，已关闭）。
- 投稿：003（代码 TUI PV）、010（可读时间线）、018（HyperFrames）、032（录屏→分层）。
- 约束：宪章 §2 / §3 / §4 / §5；ADR-0001（2026-11-09 修订）。
