# 桌宠 × TUI 像素角色：同类项目与技术骨架调研

> 研究日期：2026-11-07（UTC+8）
> 服务对象：Project Elyms —— 「活在终端里的赛博电子女鬼 / 桌宠」，阶段一在终端，后续接 LLM 人格
> 用途：判断**哪些现成项目可以借骨架、哪些必须自己造**

**方法与口径（影响可信度，请先读）**

- **活跃度**统一取「默认分支 HEAD 的最近一次提交时间」，数据来自 GitHub 的 commit atom feed（`https://github.com/<owner>/<repo>/commits/HEAD.atom`），抓取时间 2026-11-07 UTC。它不是「最后发版时间」，只是「最近有提交」。
- **许可证**取自仓库根目录许可证**原文**（不是 README 徽章、不是 GitHub 侧栏标签），下文会注明文件名；README 声称与许可证文件冲突时会两个都写。
- **不记录 star 数**；版本号只在仓库能给出确切值时写（例如 BongoCat 的 workspace `version = "2.4.1"`）。
- **本环境限制**：GitHub REST API 被限流（403 rate limit exceeded），因此改用 HTML / atom / raw 三条通道；Steam 商店页、itch.io 在本环境不可达；Live2D 官方手册部分路径 404。凡受此影响处均标「未核实」。
- 二手来源（媒体、攻略站）只在第 1 节个别闭源产品上作为补充，并明确标注。

---

## 0. 先给结论

**最值得复用的三样**

1. **ratatui + ratatui-image（Rust，MIT）** —— 已经替我们写好了「cell 帧缓冲 + 逐 cell 差分 + 多图形协议后端 + 终端能力探测」，是阶段一唯一不用重造的骨架。
2. **Shimeji-ee 的 `actions.xml` 动作描述模型（Java，Zlib）** —— 「动作 = 帧序列 + 锚点 + 边界类型（Floor/Wall）」这套数据模型，比任何桌宠的代码都更值得抄，且许可证极宽松。
3. **Character Card V2/V3 的字段划分（规范文本 / MIT）** —— 人格层的 JSON 结构已经被生态标准化，直接用可以白拿 SillyTavern 的整条工具链。

**最该自己造的两样**

1. **「像素精灵 → 终端像素」的实时降采样与增量上屏管线** —— 现有工具（chafa / timg / viu）全是「把一张图或一段视频一次性打到终端」，没有人为「每帧增量、带动画状态机、按终端能力自适应」做过。
2. **终端里的角色运行时（状态机 + 行为调度 + 与人格层的事件总线）** —— Shimeji 是 Java/XML、VPet 是 WPF、BongoCat 是 Live2D 桌面窗口，**没有任何一个能在字符网格里跑**。

---

## 1. 桌面宠物

### 1.1 总览

| 项目 | 技术栈 | 平台 | 动画/渲染方式 | 最近提交 | 许可证（依据文件） |
| --- | --- | --- | --- | --- | --- |
| **Shimeji-ee**（上游 Kilkakon 版） | Java + Swing | Windows（官网明说 "requires Java and runs only on Windows"） | 透明窗口 + PNG 精灵 + XML 动作/行为 | 源码以 zip 分发（shimejieesrc.zip），无官方 Git 仓库 | **Zlib**（LICENSE.txt，日文 zlib 正文＋英文对照） |
| **Shimeji-Desktop**（DalekCraft2 fork） | Java / Maven，JDK 25 | Windows + Linux + macOS | 同上游 | 2026-11-04 | **Zlib**（LICENSE.txt） |
| **VShimeji**（Valkryst fork） | Java / Maven | 跨平台 | 同上游 | 2025-09-03 | **Zlib** |
| **Oneko**（tie/oneko） | C11 + X11 / libXext，单文件 | X11 | 独立置顶窗口 + 逐帧精灵，鼠标跟随 | 2019-10-08 | **无 LICENSE 文件**（未核实） |
| **oneko.js**（WebNeko 现代版） | 纯 JS（无构建） | 浏览器 | div + 精灵图 + requestAnimationFrame | 2025-10-29 | **MIT**（LICENSE） |
| **WebNeko**（webneko.net） | 老式 DHTML/JS | 浏览器 | 多套猫皮肤，点击开始「追鼠标」 | 站点仍在线 | 站上未见源码与许可证（未核实） |
| **eSheep**（Adrianotiger/desktopPet） | C#（桌面版 + UWP 版） | Windows | 分层透明窗口 + Pets/名字/animations.xml 定义精灵表 | 2026-11-06 | **MIT**（LICENSE） |
| **Bongo Cat**（ayangweb/BongoCat） | Rust workspace（bongocat-* 20+ crates） | Windows / macOS | **Live2D 模型** + 键鼠/手柄事件驱动动作 + overlay 窗口 | 2026-10-28 | **Apache-2.0** |
| **VPet**（LorisYounger/VPet） | C# / WPF（.NET） | Windows（可作 NuGet 组件嵌入 WPF 应用） | 精灵帧 + 状态/物品/心情系统 + Steam Workshop | 2026-11-06 | **Apache-2.0** |
| **Desktop Goose** | 闭源 | 未核实（官网 desktopgoose.com 已失效/被抢注） | 未核实 | — | 专有免费（未核实） |
| **Desktop Mate** | 闭源（infiniteloop） | Windows，Steam 发行 | 3D 角色模型（格式未核实）；角色以 DLC 售卖 | — | 专有（未核实） |

> Desktop Goose / Desktop Mate 的官方页、Steam 页在本环境均不可达；表中「平台/许可证」一栏据社区指南站（<https://desktop-mate.com/>）与二手报道，**未一手核实**，不要据此做法律判断。

### 1.2 逐项架构要点

**Shimeji-ee 系（最值得读的一套）**
- 官方站点：<https://kilkakon.com/shimeji/>。站点原文：「Shimeji-ee is an open source project…They said to use the BSD License, but then didn't even provide any terms for me to copy! So I've made one up for them instead: Copyright © Shimeji-ee Group All rights reserved. Redistribution and use in source and binary forms…」
- 实际仓库里的许可证是**日文 zlib 正文**（Copyright (c) 2009-2011 Yuki Yamada +「以下の制限に従う限り、商用アプリケーションを含めて、本ソフトウェアを任意の目的に使用し…」），末尾附英文 zlib 对照，并写明「日文优先」。**结论：Zlib，可商用，可闭源修改，只需保留声明。**
- 动作数据格式是这套东西真正的资产。`conf/actions.xml` 头部：

```xml
<Mascot xmlns="http://www.group-finity.com/Mascot" ...>
  <ActionList>
    <Action Name="Look" Type="Embedded" Class="com.group_finity.mascot.action.Look"/>
    <Action Name="Stand" Type="Stay" BorderType="Floor">
      <Animation>
        <Pose Image="/shime1.png" ImageAnchor="64,128" ...
```

  即：**动作（Action）→ 动画（Animation）→ 姿势（Pose：图片 + 锚点 + 时长）**，外加 BorderType 描述「站在地面/贴墙/任意」。这是「精灵动画 + 行为树」的最小完备描述，和终端无关，可以直接搬。
- Fork 谱系（来自 DalekCraft2/Shimeji-Desktop 的 README）：Shimeji-ee（原 Google Code）→ Kilkakon fork → DalekCraft2 fork → Valkryst/VShimeji。

**Oneko / oneko.js / WebNeko（「追鼠标」的最小实现）**
- `tie/oneko` 是单文件 C：只依赖 libX11、libXext，一个源文件编出可执行文件（README 给了完整 clang 命令行）。它的价值是**极小**：一个窗口 + 一张精灵表 + 「目标点 = 鼠标」，没有状态机。
- `oneko.js` README 自述 "A hacky script I wrote to put a cat on my site"，默认图 oneko.gif，可用 data-cat 换皮；生态上有 userscript / Vencord / Spicetify 三种分发形态。**这是「桌宠作为可嵌入组件」的最好样例。**
- webneko.net 是这套玩法的 Web 1.0 版本：一页可放多只猫，点一下开始/停止追鼠标。它证明了一件事——**「追光标」本身就是足够的情感交互**，不需要复杂 AI。

**eSheep（XML 描述宠物 + 精灵表切片）**
- 官网自述：「this application was a 16-bit version and it doesn't work anymore on Windows7/8/10, I wrote a little application in c#」；2019-07 迁到 GitHub；现版本 2.1（UWP）/ 1.2.1（桌面）。
- 每个宠物一个目录，Pets/<name>/animations.xml，带 XSD（https://adrianotiger.github.io/desktopPet/Resources/animations.xsd）。元素里明确有 image、tilesx、tilesy、skins/png——**一张大图按 tiles 切片**，比 Shimeji 的「每帧一个 PNG」更省 IO。
- 窗口透明为分层窗口实现（**未逐行核实**，仓库文件列表在本环境被截断）。

**Bongo Cat（唯一一个「现代 Rust + Live2D」的桌面宠物）**
- workspace 拆得非常干净，直接就是一张架构图：bongocat-live2d / bongocat-live2d-render / bongocat-live2d-playback / bongocat-overlay / bongocat-render / bongocat-input / bongocat-plugin-sdk / bongocat-plugin-manager / bongocat-model-store。
- 功能面：Windows/macOS，Live2D 猫，眼睛和爪子跟鼠标，响应每一个按键/鼠标键/手柄键，可自带模型。
- **它证明了「Rust 里跑 Live2D 并把窗口做成 overlay」是可行的**——但注意它同样受 Live2D 许可约束（见第 4 节）。

**VPet（工程化程度最高的中文开源桌宠）**
- README：「一个开源的桌宠软件，可以内置到任何 WPF 应用程序」，Steam 免费（app 1920960），核心库以 VPet-Simulator.Core 发到 NuGet。
- 动画量级：README 写「多达 32(种) × 4(状态) × 3(类型) 种动画」——即**动作 × 状态 × 变体**的三维组合，是把「情绪状态」做成动画选择维度的现成示范。
- 有 Steam Workshop，说明**模组/皮肤是外部文件而非编译进程序**，这一点应当照抄。

---

## 2. 终端里「活着的东西」

### 2.1 终端动画程序，四种帧循环写法

| 项目 | 栈 | 循环怎么写 | 输入怎么处理 | 最近提交 | 许可证 |
| --- | --- | --- | --- | --- | --- |
| **cmatrix** | C + ncurses | 主循环里 napms(update * 10) 控制节奏，resizeterm() 处理窗口变化 | timeout(0) 把 getch 设为**非阻塞**，每帧轮询一次按键 | 2023-12-09 | **GPL-3.0** |
| **sl** | C + curses | for (x = COLS - 1; ; --x) 推进，帧间 usleep(40000)（≈25fps） | 基本不处理输入（只认信号），mvcur() 直接搬光标 | 2017-04-20 | **自定义宽松许可**（LICENSE 原文："Everyone is permitted to do anything on this program…unless you try to pretend that you wrote it"） |
| **nyancat** | C，无 curses | 帧数据单独成表，主循环按帧号取；SIGWINCH 重算居中；-e 控制 ESC 延迟 | 不处理输入，纯输出 | 2024-04-19 | **BSD-3-Clause**（src/nyancat.c 头，含第三条 "Neither the names…"） |
| **pipes.sh** | Bash | 无限 while + tput（smcup/civis）+ 每帧 sleep | 只处理 -r 重绘与信号 trap，无交互 | 2018-04-22 | **MIT** |
| **asciiquarium** | Perl + Term::Animation（依赖 Curses） | 用 Term::Animation 的**实体系统**：每条鱼是 Entity，有位置/速度，框架每 tick 更新并重绘 | 键盘增删鱼、退出 | 2012-08-23 | **GPL-2.0-or-later**（脚本头 "either version 2 … or any later version"） |

**四种范式，正好对应我们要选的路线：**

1. **全屏重绘派**（cmatrix、nyancat）：每帧重算整屏字符，靠 ESC[H 归位 + 全量写。简单、抗撕裂，但带宽大。
2. **curses 差量派**（sl）：curses 自己维护屏幕缓冲，程序只需 mvaddch；差分由库做。
3. **脚本逐帧派**（pipes.sh）：没有帧缓冲概念，靠 tput 与光标控制逐字符画。
4. **实体框架派**（asciiquarium）：把「谁在动」抽象成 entity + tick，最接近游戏循环。

**共同点（这才是可复用的部分）**：**固定 tick + 非阻塞输入轮询 + 信号驱动 resize**。cmatrix 的 timeout(0) + wgetch() 每帧轮询，是终端里「动画 + 交互」共存的标准解，直接对应我们桌宠的 poll_event() -> tick() 主循环。

### 2.2 图像渲染工具链

| 工具 | 栈 | 能力 | 许可证 | 最近提交 |
| --- | --- | --- | --- | --- |
| **chafa** | C 库 + CLI，GLib | 图片/动图 → 彩色字符画；核心是可复用的 C 库 API | **LGPL-3.0+**（chafa/chafa.h 头声明；注意仓库 COPYING 是 GPLv3 全文，两者不一致，以头文件与 README 为准） | 2026-11-01 |
| **libsixel** | C | DEC SIXEL 编解码；img2sixel 能解 GIF 动画 | **MIT** | 2026-11-05 |
| **viu** | Rust（viuer 前端） | iTerm / Kitty 协议优先，否则半块字符；$TERM/$COLORTERM 自动判协议；Sixel 需 feature flag（实验性） | **MIT** | 2025-12-15 |
| **timg** | C++ | Sixel / Kitty / iTerm2 / quarter-block / half-block 五种模式，-p 手动指定 | **LGPL-3.0** | 2026-08-05 |

**要点：**

- **chafa 的降采样 + 调色板量化是我们要的算法**，但它把「一整帧」当输入、输出一坨字符串，没有「增量」。LGPL 意味着可以动态链接调用，改它自身则要开源。
- **libsixel 是 MIT**，是唯一可以随便塞进闭源二进制的 sixel 编码器；img2sixel 支持 GIF 动画这一点值得注意——**sixel 能播动画，但不是协议层动画，是客户端连续推帧**。
- **viu 与 timg 都不提供「可嵌入的帧接口」**：viu 是「打一张图就退出」的一次性工具；timg 确实能播视频（README 自述 "Terminal Image and Video Viewer"，有 `-V` 视频子系统），但它面向的是「看文件」的 CLI，没有「给我下一帧的增量」这种 API。**能播 ≠ 能当渲染后端。**

### 2.3 对 Elyms 的映射

- 「像素画在 TUI 里动起来」在字符网格上只有两种物理实现：
  - **半块/四分之一块**：一个字符格 = 2×2 或 2×1 个「像素」，24-bit 前景/背景色。80×24 终端 → 160×48 或 160×24 的有效像素。**这就是我们能拿到的分辨率上限**，画 32×32 的像素角色刚好，画 64×64 就吃力。
  - **图形协议**（Kitty / Sixel / iTerm2）：真像素，可以到 512×512，但见 3.3 的代价。
- 终端里**没有「窗口」概念**，桌宠的「在屏幕上乱跑」要重新定义为「在**终端网格**里移动」——这反而更简单：位置就是 (col,row)，边界就是 cols/rows，resize 用 SIGWINCH。
- **鼠标跟随可以做**：终端支持 SGR 鼠标上报（1006 模式），能拿到光标坐标，oneko 的核心玩法在终端里完全成立。

---

## 3. TUI 框架与渲染库

### 3.1 总览

| 框架 | 语言 | 渲染模型 | 帧率控制 | 最近提交 | 许可证 |
| --- | --- | --- | --- | --- | --- |
| **ratatui** | Rust | 立即模式；Buffer 保存整屏 cell，Terminal::draw 时算差分 | 无内置，自己写 loop | 2026-11-07 | **MIT** |
| **bubbletea** | Go | Elm 架构（Model/Update/View），整帧字符串交给 renderer | 内置：默认 **60fps**，上限 **120**（tea.go 注释与 ticker） | 2026-10-28 | **MIT** |
| **textual** | Python | 保留模式 + CSS；compositor 计算区域更新 | 内置：MAX_FPS 默认 **60**，可用 TEXTUAL_FPS 覆盖 | 2026-10-09 | **MIT** |
| **ink** | JS/TS | React reconciler + Yoga 布局，重渲染整棵树 | 无（状态驱动） | 2026-10-31（v8.0.0） | **MIT** |
| **blessed** | JS | 自己实现了一套 ncurses（解析 terminfo/termcap），用 CSR/BCE 优化 | 无 | 2016-01-04 | **MIT** |
| **neo-blessed** | JS | 同上（社区 fork） | 无 | 2018-07-15 | **MIT** |
| **notcurses** | C | 平面（plane）合成 + blitter；支持 Sixel/Kitty 位图 | 无 | 2026-05-18 | **Apache-2.0**（README 明写） |
| **ratatui-image** | Rust | ratatui 图像控件，多协议后端 | 跟随宿主 loop | 2026-10-18 | **MIT** |

### 3.2 「帧缓冲 + 脏矩形 + 60fps」逐框架可行性

先说结论：**在字符网格上，60fps 不是渲染问题，是终端写入带宽问题。**

粗算：80×24 = 1920 格。若每格都变且用 24-bit 真彩 SGR，单格约 15–25 字节（光标定位 + 前景色 + 背景色 + 字符），**一帧 ≈ 30–50KB；60fps ≈ 2–3MB/s**。本地 iTerm/kitty 尚可，SSH 或 Windows Terminal 会直接卡死。**实践上 15–30fps + 只重绘变化格**才是稳的。

| 框架 | 差分粒度 | 60fps 可行性 | 判断 |
| --- | --- | --- | --- |
| **ratatui** | **cell 级**：Buffer::diff() 返回 Vec<(u16, u16, &Cell)>（源码 ratatui-core/src/buffer/buffer.rs），后端只写这些 cell | 高（唯一有真正「脏 cell」抽象的） | ✅ 首选 |
| **bubbletea** | 整帧字符串 → renderer flush | 中：渲染器按 fps 打点，但字符串生成是整帧 | ⚠️ 须自己压帧率 |
| **textual** | 区域级：compositor 产出 ChopsUpdate（Region 级更新） | 中高：MAX_FPS=60 是内置的 | ⚠️ Python 侧 CPU 会成为瓶颈 |
| **ink** | 整棵树 render → 整帧字符串 | 低 | ❌ 不适合逐帧动画 |
| **blessed / neo-blessed** | README 称只重绘变化行（CSR/BCE） | 低（十年停更，Node 版终端栈） | ❌ |
| **notcurses** | 平面合成 + blitter，可整帧走图形协议 | 高**但只对图形协议成立** | ⚠️ 路线不同，见 3.3 |

**「脏矩形」在终端里要降级理解**：字符网格的「矩形」通常不比「脏 cell 列表」省——终端一次光标跳转就能写任意位置，矩形反而要处理行内断裂。**只有图形协议下「脏矩形」才是真收益**（重传一块图像 vs 重传整帧）。

### 3.3 图形协议这条路（决定能不能 60fps 播像素动画）

| 协议 | 传输方式 | 动画能力 | alpha | 备注 |
| --- | --- | --- | --- | --- |
| **Kitty graphics** | escape 直接传（base64，**每块 ≤4096 字节**，m=1/0 分块）、临时文件 t=t、共享内存 t=s | **协议层支持动画帧**：a=f 传帧，i 图像 id、p 放置 id、z z-index（**负值画在文字下**）；e=f 查询终端是否支持动画 | 支持（RGBA） | 规范 <https://sw.kovidgoyal.net/kitty/graphics-protocol/>，源文 docs/graphics-protocol.rst |
| **Sixel** | DEC 图形，字符网格内嵌 | 无协议级动画，靠客户端连续推帧 | 有限（调色板 + 透明参数，逐终端差异大） | 编码器可用 **libsixel（MIT）** |
| **iTerm2** | escape 传图 | 无 | 支持 | 生态覆盖窄 |

**关键发现：Kitty 的 a=f 让「终端自己播帧」成为可能**——客户端只需把帧数据推进去，播放节奏由终端管。这是真正能绕开「每帧重画整屏」的唯一方案。而且 z 支持负值，**意味着精灵可以画在文字下面**，做「女鬼藏在终端文本背后」的效果是协议层原生支持的。

**ratatui-image 已经把这个判断做成了轮子**：它解决三件事——① 探测终端支持哪些协议（先看环境变量，失败再发控制序列查询）；② 查询终端字体像素尺寸，把图像像素映射到字符格；③ 都没有就回退半块字符。README 原文："Unify terminal image rendering across Sixels, Kitty, and iTerm2 protocols"。**这一个库覆盖了阶段一 80% 的渲染选型问题。**

---

## 4. VTuber 与 2D 绑骨管线

### 4.1 总览

| 项目 | 类型 | 栈 | 模型/数据格式 | 许可证 | 最近提交 |
| --- | --- | --- | --- | --- | --- |
| **Live2D Cubism SDK**（Native/Web/Unity/Java） | 官方 SDK | C++ / TS / C# / Java | .model3.json → moc3 + 纹理 + physics3.json + pose3.json + exp3.json + motion | **专有**：Live2D Proprietary Software License + Live2D Open Software License；发布还需 **Cubism SDK Release License** | 2026-04-02（samples） |
| **VTube Studio** | 应用（闭源）+ 插件 API（公开） | Unity 应用；API 走 WebSocket | 载入 VTS 模型（Live2D）；参数可读写 | 应用闭源；**插件文档仓库 MIT** | 2026-11-02 |
| **Inochi2D** | 开源运行时 | D | .inp（Puppet）/ .inx | **BSD-2-Clause** | 2026-10-03 |
| **Inox2D** | Rust 移植 | Rust | 解析 INP / INX | **BSD-2-Clause** | 2026-09-23 |
| **OpenSeeFace** | 人脸追踪库 | Python + ONNX Runtime | 模型 .ipf；输出为 UDP 追踪数据 | **BSD-2-Clause** | 2026-09-18 |
| **VSeeFace** | 应用（闭源免费） | Unity | VRM 头像 + 摄像头追踪 | 专有（官网有 Terms of use） | — |
| **Warudo** | 应用（闭源） | 3D（Unity） | 未核实 | 专有 | — |
| **VMagicMirror** | 开源应用 | Unity / C# | VRM 头像，键盘/鼠标联动 | **MIT** | 2026-11-02 |

### 4.2 动作数据长什么样

**Live2D：参数化变形，不是「骨骼」**
Haru.model3.json 的实际内容（Live2D/CubismWebSamples，Samples/Resources/Haru/）：

```json
{
  "Version": 3,
  "FileReferences": {
    "Moc": "Haru.moc3",
    "Textures": ["Haru.2048/texture_00.png", "Haru.2048/texture_01.png"],
    "Physics": "Haru.physics3.json",
    "Pose": "Haru.pose3.json",
    "DisplayInfo": "Haru.cdi3.json",
    "Expressions": [{ "Name": "F01", "File": "expressions/F01.exp3.json" }]
  }
}
```

即：**一个 moc3 二进制（网格 + 变形器 + 参数绑定）+ 若干纹理 + 物理/姿势/表情/动作（motion3）**。动起来靠的是**参数曲线**（ParamAngleX 之类），不是骨骼 FK/IK。**这意味着「导出骨骼参数」= 导出每帧每个 param 的数值**，是完全可行的，格式就是一张 {time, paramId, value} 表。

**Inochi2D：真正的「2D 网格变形」开源实现**
- 自述："a library for realtime 2D puppet animation and the reference implementation of the Inochi2D Puppet standard. Inochi2D works by deforming 2D meshes created from layered art at runtime based on parameters"。
- **这就是开源版 Live2D**，许可证 BSD-2，可商用。
- Inox2D（Rust）README 明确："Both INP and INX files get parsed correctly"，但同时写明「**prototype state, not recommended for production**」。**想用 Rust 绑骨，这是唯一选项，但要有踩坑准备。**

**OpenSeeFace：追踪数据，不是动画数据**
- facetracker.py（Python 3.7+）从摄像头或视频跑 ONNX 模型，**把追踪结果通过 UDP 发出去**；OpenSee Unity 组件收包后填 trackingData。它只产出「人脸关键点 / blendshape」这类**输入信号**，不产出模型动画。

**VTube Studio：把「外部驱动」做成了正式 API**
- WebSocket 服务在 ws://localhost:8001（端口可改），每条消息带 "apiName": "VTubeStudioPublicAPI" 与版本号。
- 能力清单（README 目录）：触发 hotkey、读写**单个/全部 Live2D 参数**、增删自定义参数、注入参数数据、表情开关、ArtMesh 染色、物理参数覆盖、场景物品与后处理。**这就是「LLM 人格 → 表情/动作」的现成中间层设计范式。**

### 4.3 能不能导出成「逐帧」或「骨骼参数」

| 管线 | 逐帧图像 | 骨骼/参数数据 | 终端可用性 |
| --- | --- | --- | --- |
| Live2D Cubism | 可以（渲染到离屏缓冲再读回，但 Cubism Core 闭源、许可受限） | **可以**：参数曲线本就是数据 | 只能「先渲染成图，再转字符/图形协议」 |
| Inochi2D | Inochi Creator 带 **FFMPEG 视频导出**（文档「Exporting Video」章节） | 可以（节点/参数） | 同上，但许可证友好 |
| VTube Studio | 屏幕捕获 | 通过 API 读参数 | 不适合做嵌入式运行时 |
| OpenSeeFace | — | 只有人脸追踪量 | 阶段二「摄像头驱动表情」时用 |
| VRM（VSeeFace/Warudo/VMagicMirror） | 3D 渲染 | 骨骼 + BlendShape | 3D 进终端成本极高，不建议 |

**核心判断：所有绑骨管线的终点都是「光栅化成一张图」。** 进终端就必须再走一次「图 → 字符/协议」。所以：

- **阶段一不要绑骨**。像素画逐帧 + 状态机，成本和可控性都远好于「Live2D 渲染 → 降采样 → 字符」。
- **阶段二如果要表情丰富**，用 Inochi2D（BSD-2）离屏渲染成帧序列，再接我们的帧管线；**永远不要**在阶段一把 Live2D 的专有 Core 塞进链路——商业发布要签 Publication License（个人/小规模企业可豁免，门槛是年营业额 1000 万日元级别，"Expandable Application" 另有规定）。

---

## 5. 人格 / 角色卡生态

### 5.1 Character Card V2（生态事实标准）

规范原文：<https://github.com/malfoyslastname/character-card-spec-v2>（spec_v2.md，2023-05-17 校验通过；仓库**未见 LICENSE 文件**，规范文本本身按事实标准使用）。

```ts
type TavernCardV2 = {
  spec: 'chara_card_v2'
  spec_version: '2.0'
  data: {
    // V1 已有
    name, description, personality, scenario, first_mes, mes_example
    // V2 新增
    creator_notes, system_prompt, post_history_instructions,
    alternate_greetings: string[],
    character_book?: CharacterBook,
    tags: string[], creator, character_version,
    extensions: Record<string, any>   // 必须保留未知字段，不得销毁
  }
}
```

character_book 就是**世界书**，字段设计非常值得抄：

```ts
type CharacterBook = {
  name?, description?, scan_depth?, token_budget?, recursive_scanning?,
  entries: [{
    keys: string[], content: string, enabled: boolean,
    insertion_order: number,        // 数字越小越靠前
    case_sensitive?, selective?,
    secondary_keys?: string[],      // selective=true 时需同时命中
    constant?: boolean,             // 无视关键词，永远注入
    position?: 'before_char' | 'after_char',
    priority?, id?, comment?
  }]
}
```

**这套设计的精髓**：不是「一段长设定」，而是**「一堆带关键词、可排序、可条件触发的小条目」**——这正是 LLM 上下文预算下唯一可扩展的设定组织方式。

### 5.2 Character Card V3

<https://github.com/kwaroran/character-card-spec-v3>（SPEC_V3.md，**MIT**，2024-07-20）。相对 V2 的增量：

- spec: 'chara_card_v3'、spec_version: '3.0'；
- character_book 类型改叫 Lorebook；
- 新增 assets: [{type, uri, name, ext}]（**多模态资源正式进卡片**——立绘、语音、表情包都能挂）、nickname、creator_notes_multilingual、source: string[]、group_only_greetings、creation_date。

**对我们的意义**：V3 的 assets 正好能装「精灵图 + 语音 + 表情表」，卡片即角色包。

### 5.3 SillyTavern（AGPL-3.0，只借结构）

- 仓库：<https://github.com/SillyTavern/SillyTavern>，2026-09-14，**AGPL-3.0**。**许可证决定了：不能把它的代码链进闭源产品**，只能读它的组织方式。
- 它把「角色」拆成四层：**角色卡（静态设定）/ World Info（检索式世界书）/ 预设与提示词覆盖 / 聊天历史与作者注释**，分别对应 CCv2 的 `description`+`personality`+`mes_example` / `character_book` / `system_prompt`+`post_history_instructions` / 会话与 `extensions`。
- World Info 文档：<https://docs.sillytavern.app/usage/core-concepts/worldinfo/>（本环境只取到页面骨架，未逐条读正文）。

### 5.4 主流 AI 伴侣应用的设定组织（只取结构）

闭源产品（Character.AI、Replika、Talkie 等）的内部 schema 不公开，本环境也没有取得其官方文档，**不做产品评价、不臆测字段**。但从 CCv2/V3 与 SillyTavern 收敛出来的结构，已经是这类产品的共识分层，可以直接作为我们的设计基线：

| 层 | 作用 | 对应 CCv2/V3 字段 | 我们的落点 |
| --- | --- | --- | --- |
| **人设（静态）** | 她是谁、怎么说话 | description / personality / mes_example | persona.md |
| **世界书（检索）** | 按话题注入的背景设定 | character_book.entries[] | lorebook.json |
| **场景（当前）** | 此刻在哪、在干嘛 | scenario / first_mes / alternate_greetings | scene.toml |
| **指令（行为约束）** | 系统提示、越狱防线 | system_prompt / post_history_instructions | prompt/*.j2 |
| **记忆（滚动）** | 长期关系与事实 | extensions（生态各自实现） | memory.sqlite |
| **状态（实时）** | 情绪、好感、体力 | extensions | state.json ← **接桌宠动画的钩子** |

**最后一行是关键**：把「情绪状态」放进卡片的 extensions，就能让**人格层直接驱动动画层**（state.mood = "sleepy" → 播睡觉动画），而不需要两套系统各说各话。

---

## 6. 结论：三档

### 6.1 可直接复用（拿来就用，许可无碍）

| 东西 | 一句话理由 |
| --- | --- |
| **ratatui**（MIT） | cell 缓冲 + Buffer::diff() 脏 cell + 事件循环，是终端帧渲染的现成底座。 |
| **ratatui-image**（MIT） | 一个库解决「协议探测 + 字体像素尺寸 + sixel/kitty/iTerm2/半块四后端」，省掉整块选型工作。 |
| **Shimeji actions.xml 数据模型**（Zlib） | 「动作 = 帧序列 + 锚点 + 边界类型」与终端无关，可原样定义我们的动作文件。 |
| **Character Card V2/V3 字段**（规范 / MIT） | 人格层不用发明格式，还能白拿生态工具与素材。 |
| **libsixel**（MIT） | 需要 sixel 时唯一能随便链接进闭源二进制的编码器。 |
| **eSheep 的 tilesx/tilesy 精灵表约定**（MIT） | 一张图切片比「每帧一个 PNG」省 IO，XML+XSD 的描述方式可照抄。 |

### 6.2 可参考但要改（思路能用，代码不能直接搬）

| 东西 | 一句话理由 |
| --- | --- |
| **cmatrix 的帧循环**（GPL-3.0） | timeout(0) 非阻塞轮询 + napms 定拍是标准解，但代码是 GPL，只能自己重写。 |
| **bubbletea 的 Elm 架构**（MIT） | Model/Update/View 的消息模型很适合「人格事件 → 动作」，但生态在 Go；且它的渲染是整帧字符串，要换成我们的差分。 |
| **textual 的 compositor 分区域更新**（MIT） | ChopsUpdate 的区域级重绘思路可借，但 Python 的性能上限撑不住 60fps 像素动画。 |
| **notcurses 的 plane 合成**（Apache-2.0） | 平面/z-order 模型与 Kitty 的 z 语义天然吻合，但整体走 C + 图形协议路线，和我们的字符网格路线不同。 |
| **VPet 的「动作 × 状态 × 变体」与 Workshop 外置**（Apache-2.0） | 三维动画组合和外置模组是产品级设计，但绑定 WPF，只能借架构不能借码。 |
| **BongoCat 的 crate 切分**（Apache-2.0） | live2d / render / overlay / plugin-sdk 的边界划得很准，是 Rust 桌宠的架构范本；但依赖 Live2D Core，许可证风险要单独评估。 |
| **Inochi2D / Inox2D**（BSD-2） | 唯一可商用的开源 2D 绑骨，Rust 端口可用但 README 自认 prototype；建议阶段二再引入。 |
| **OpenSeeFace**（BSD-2） | 摄像头驱动表情的最佳起点，UDP 输出解耦得很干净，但属阶段二/三。 |
| **VTube Studio 的插件 API 设计**（文档 MIT） | 「外部进程通过 WebSocket 读写参数」是人格层驱动表情的正确形状，但 VTS 本身不能嵌入。 |
| **oneko.js 的「追光标」交互**（MIT） | 最小可行情感交互，终端里用 SGR 鼠标上报可复刻。 |

### 6.3 不适用（明确排除）

| 东西 | 一句话理由 |
| --- | --- |
| **Live2D Cubism SDK 本体** | 商业发布要签 Publication License 并付费（个人/小规模可豁免），Core 闭源，且它与「像素画」是两条美术路线。 |
| **SillyTavern 本体**（AGPL-3.0） | AGPL 传染性 + 重度耦合 Web 前端，碰了就没法闭源。 |
| **blessed / neo-blessed** | 最后提交停在 2016 / 2018，且 JS 终端栈对逐帧像素渲染没有优势。 |
| **ink** | React 保留模式 + 整帧字符串，天生不适合 60fps 动画。 |
| **Desktop Goose / Desktop Mate / Warudo / VSeeFace** | 全部闭源，无代码可借；Desktop Goose 的官方分发页在本环境已失效。 |
| **Oneko（C/X11）本体** | 依赖 X11，与终端无关；只借「追光标」这一个交互。 |
| **VRM 3D 管线** | 3D 渲染进终端的分辨率/带宽账算不过来，与「像素画」路线冲突。 |

### 6.4 建议的阶段一骨架

```
elyms/
  render/    帧缓冲、脏 cell 差分、写终端（crossterm）
  surface/   后端：halfblock / quarterblock / kitty / sixel（借 ratatui-image）
  sprite/    像素帧解码、调色板量化、tiles 切片
  anim/      动作片段（Shimeji 式 XML/TOML）、状态机、混合
  runtime/   固定 tick、非阻塞输入（含 SGR 鼠标）、SIGWINCH、fps 自适应
  persona/   卡片加载（CCv2/V3）、lorebook 检索、记忆、state.json → 动作事件
```

**两个必须自己造的核心**：

1. **sprite/ + surface/ 的实时增量上屏**：把一帧像素量化到终端调色板、映射成半块/四分之一块 cell、与上一帧做 cell 级差分、按终端能力选协议、按实测带宽自适应降帧。**chafa 只做「一次转换」，没人做「每帧增量」。**
2. **anim/ + runtime/ 的角色运行时**：动作片段调度、打断/排队、边界与重力（终端网格版）、以及 persona → state → action 的事件总线。**Shimeji 有行为引擎但没有终端版，TUI 框架有循环但没有角色语义。**

---

## 7. 未核实 / 风险清单

1. **Desktop Goose**：官网 desktopgoose.com 在本环境返回跨域重定向失败（疑似域名失效），Steam/itch 页不可达 → 平台、许可证、作者署名均**未一手核实**。
2. **Desktop Mate**：仅从第三方指南站 desktop-mate.com 得到「infiniteloop 出品、Steam 发行」，官方页未取得；模型格式（是否为 VRM）**未核实**。
3. **Warudo / VSeeFace**：官网可访问但未逐页读许可条款，**闭源**这点从「只提供二进制与 Unity 组件」推断，未逐条核实。
4. **tie/oneko**：仓库**没有 LICENSE 文件**，原 oneko 的许可证状态未核实；若要复用代码必须先确认。
5. **webneko.net**：站点在线但未见源码与许可证，**未核实**。
6. **eSheep 的窗口透明实现**：仓库文件列表在本环境被截断（jsDelivr 返回 10 万字符上限），只核实了 Pets/*/animations.xml 与 tilesx/tilesy。
7. **chafa 许可证不一致**：README 与源码头写 LGPL-3.0+，但仓库 COPYING 是 GPLv3 全文。**用之前须按发行版元数据或逐文件头再确认。**
8. **60fps 未实测**：本报告的带宽估算与帧率建议来自协议规范与代码阅读，**没有在真实终端上跑过基准**。这个数必须在阶段一第一周内实测（iTerm2 / Windows Terminal / kitty / SSH 四种场景）。
9. **SillyTavern World Info 文档页**只取到页面骨架（正文由前端渲染），字段细节引用的是 CCv2 规范原文而非 ST 文档。

---

## 8. 来源清单

### 8.1 仓库（一手）

| 仓库 | 用途 | 许可 |
| --- | --- | --- |
| <https://github.com/DalekCraft2/Shimeji-Desktop> | Shimeji 架构、conf/actions.xml、许可证原文 | Zlib |
| <https://github.com/Valkryst/VShimeji> | Fork 谱系说明 | Zlib |
| <https://kilkakon.com/shimeji/> | 官方站、许可证沿革、"only Windows" | — |
| <https://github.com/tie/oneko> | X11 oneko 单文件实现 | 无 LICENSE |
| <https://github.com/adryd325/oneko.js> | 浏览器桌宠最小实现 | MIT |
| <https://webneko.net/> | WebNeko 玩法原型 | 未核实 |
| <https://github.com/Adrianotiger/desktopPet> | eSheep，Pets/*/animations.xml | MIT |
| <https://esheep.petrucci.ch/> | eSheep 官方说明（"wrote a little application in c#"） | — |
| <https://github.com/ayangweb/BongoCat> | Rust + Live2D 桌宠，crate 切分 | Apache-2.0 |
| <https://github.com/LorisYounger/VPet> | WPF 桌宠，状态/模组系统 | Apache-2.0 |
| <https://desktop-mate.com/> | Desktop Mate 第三方指南站（二手） | — |

### 8.2 终端动画与图像工具

| 仓库 | 用途 | 许可 |
| --- | --- | --- |
| <https://github.com/abishekvashok/cmatrix> | 非阻塞输入 + 定拍主循环 | GPL-3.0 |
| <https://github.com/mtoyoda/sl> | curses + usleep(40000) | 自定义宽松 |
| <https://github.com/klange/nyancat> | 全屏重绘 + SIGWINCH | BSD-3-Clause |
| <https://github.com/pipeseroni/pipes.sh> | Bash 逐帧 + tput | MIT |
| <https://github.com/cmatsuoka/asciiquarium> | Perl Term::Animation 实体系统 | GPL-2.0-or-later |
| <https://github.com/hpjansson/chafa> | 图像 → 字符画，降采样算法 | LGPL-3.0+（见 §7.7） |
| <https://github.com/saitoha/libsixel> | SIXEL 编解码 | MIT |
| <https://github.com/atanunq/viu> | iTerm/Kitty 协议 + 半块回退 | MIT |
| <https://github.com/hzeller/timg> | 五种像素化模式 + 视频播放 | LGPL-3.0 |

### 8.3 TUI 框架

| 仓库 | 用途 | 许可 |
| --- | --- | --- |
| <https://github.com/ratatui/ratatui> | Buffer::diff() 脏 cell 差分 | MIT |
| <https://github.com/ratatui/ratatui-image> | 多协议图像后端 | MIT |
| <https://github.com/charmbracelet/bubbletea> | Elm 架构、fps 默认 60/上限 120 | MIT |
| <https://github.com/Textualize/textual> | MAX_FPS=60、compositor | MIT |
| <https://github.com/vadimdemedes/ink> | React + Yoga | MIT |
| <https://github.com/chjj/blessed> | 自实现 ncurses | MIT |
| <https://github.com/Rich-Harris/neo-blessed> | 社区 fork | MIT |
| <https://github.com/dankamongmen/notcurses> | plane + blitter + 位图协议 | Apache-2.0 |
| <https://sw.kovidgoyal.net/kitty/graphics-protocol/> | Kitty 图形协议规范（源文 docs/graphics-protocol.rst） | 文档 |

### 8.4 VTuber / 绑骨 / 人格

| 来源 | 用途 | 许可 |
| --- | --- | --- |
| <https://github.com/Live2D/CubismWebSamples> | Haru.model3.json 结构、SDK 版本 | 专有（Cubism SDK Release License） |
| <https://www.live2d.com/en/sdk/license/> | Publication License 条款说明 | — |
| <https://github.com/DenchiSoft/VTubeStudio> | 插件 API（WebSocket ws://localhost:8001） | MIT（文档仓库） |
| <https://github.com/Inochi2D/inochi2d> | Inochi2D puppet 运行时 | BSD-2-Clause |
| <https://github.com/Inochi2D/inox2d> | Rust 移植（prototype） | BSD-2-Clause |
| <https://docs.inochi2d.com/> | Inochi Creator 文档（含视频导出） | — |
| <https://github.com/emilianavt/OpenSeeFace> | UDP 追踪数据输出 | BSD-2-Clause |
| <https://www.vseeface.icu/> | VSeeFace 官方页 | 专有 |
| <https://warudo.app/> | Warudo 官方页 | 专有 |
| <https://github.com/malaybaku/VMagicMirror> | Unity 虚拟形象联动 | MIT |
| <https://github.com/malfoyslastname/character-card-spec-v2> | CCv2 规范原文 | 无 LICENSE 文件 |
| <https://github.com/kwaroran/character-card-spec-v3> | CCv3 规范原文 | MIT |
| <https://github.com/SillyTavern/SillyTavern> | 角色四层组织 | AGPL-3.0 |
| <https://docs.sillytavern.app/usage/core-concepts/worldinfo/> | World Info 概念页 | — |
