# 终端能力矩阵（Project Elyms）

> 目标：为「终端里画像素画（半块字符 / 真图像协议）、做动作动画、接键盘鼠标输入，并跨 Windows/macOS/Linux」定出一条**可移植底线**和一层**可探测的增强层**。
>
> 调研日期：2026-11-07。原则：一手来源优先，给版本号与日期；没核实的一律写「未核实」，不推断。

## 0. 先给结论

1. **可移植底线只有一层**：24-bit 真彩色 + 半块字符（U+2580 / U+2584 / U+2588）+ 传统键盘/鼠标/焦点/括号粘贴。这一层在 14 个终端里全部可用（mlterm 自 3.1.6 起支持 `CSI 38;2` 真彩，见 [S28]；Warp / Tabby 的真彩按 xterm 兼容性推断，未逐项核实）。
2. **图像协议没有交集**。kitty graphics、Sixel、iTerm2 inline 三条线各自覆盖一部分终端，任何写死一条的实现在其余终端上都是**静默失败**（最多画出一串垃圾字符）。
3. **Kitty 键盘协议已不是 kitty 专属**，但默认值与版本门槛差异极大：WezTerm 默认关闭、Windows Terminal 1.25（2026）才有、xterm/mlterm 没有、VS Code/xterm.js 未见实现。
4. **像素画的纵横比只能运行时测**。「cell 高 = 字体字号」是错的：行高是用户可改配置（foot `line-height`、WezTerm `line_height`、Ghostty `adjust-cell-height`、VS Code `terminal.integrated.lineHeight`、kitty `modify_font`），一张按 cell 数排版的画在别人机器上就会拉长或压扁。
5. **多路复用器是最大的能力黑洞**：tmux 要显式打开 `allow-passthrough` 才转发、GNU screen 没有通用 passthrough（未核实到官方机制）、zellij 从 0.45 起自己渲染图像但依然要求外层终端支持。

---

## 1. 口径与图例

| 符号 | 含义 |
| --- | --- |
| ✅ | 一手文档/源码明确支持 |
| ⚠️ | 部分支持，或带前置条件（单元格里写条件） |
| ❌ | 一手文档明确不支持 / 未实现 |
| ❌* | 一手文档里**完全找不到**该能力，也没有正面否认声明（以文档缺失为依据） |
| 未核实 | 没找到一手依据，本文不做推断 |
| † | 依据「xterm 兼容终端」推断（鼠标/焦点/粘贴这类二十年未变的能力），未逐项核实 |

「同步刷新」= DECSET 2026（synchronized output）。「K 键盘」= Kitty keyboard protocol（CSI u 渐进增强）。

---

## 2. 版本基线（本次核实到的当前版本）

| 终端 | 本次核实的版本 | 日期 | 来源 |
| --- | --- | --- | --- |
| kitty | 0.50.0 | 2026-11-03 | [S3] |
| Alacritty | 0.17.0 | 2026-04-06 | [S4] |
| Ghostty | 1.4.0（另有 nightly） | 2026-11 | [S36] |
| WezTerm | 20240203-110809-5046fc22（稳定版；nightly 持续） | 2024-02-03 | [S8] |
| foot | 1.28.0 | 2026（CHANGELOG 头部） | [S13] |
| Windows Terminal | 1.25.2733.0（稳定）/ 1.26.2734.0（预览） | 2026-10-02 | [S18] |
| iTerm2 | 3.7.7 | 2026-11-03 | [S20] |
| Konsole | **未核实**（MR !594 状态 merged，2022-02 提交） | 2022-02 | [S21] |
| Rio | 0.5.29 | 2026-10-31 | [S23] |
| Warp | **未核实**（SaaS，随服务端推送） | — | [S24] |
| Tabby | 1.0.238 | 2026-10-07 | [S35] |
| VS Code 集成终端 | 1.145 | 2026-11 | [S31] |
| xterm | ctlseqs v1.748（patch 号未核实） | 2026-08-23 | [S25] |
| mlterm | 3.9.6 | 2026-11-03 | [S27] |

> 注意 WezTerm：稳定版停在 2024-02，官方推荐用 nightly。这会影响「跨平台可移植」判断——它是一个**功能完备但发布节奏慢**的终端。

---

## 3. 能力矩阵（终端 × 能力）

| 终端（版本） | 图像协议 | 色彩 | 刷新 | K 键盘 | 鼠标/焦点/粘贴 | 字体·布局 | 平台 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **kitty** 0.50.0 | ✅ Kitty（占位符 0.28+ / 相对放置 0.31+ / 帧合成 0.22+）；❌ Sixel；❌ iTerm2 | ✅ 24-bit | ✅ 2026 | ✅ 发起者，全 flags | ✅† | 连字✅ 回退✅ 行高✅（`modify_font`） | macOS / Linux；无原生 Windows |
| **Alacritty** 0.17.0 | ❌ 全部（escape 清单里没有任何图像协议） | ✅ 24-bit | ✅ 2026 | ✅ 0.13+，部分 flags | ✅（1000/1002/1006、1004、2004，见 [S5]） | 连字❌* 回退✅ 行高⚠️（只有 `offset.y` 像素级加空，[S6]） | Win / macOS / Linux |
| **Ghostty** 1.4.0 | ✅ Kitty；Sixel 未核实（官方特性表未列）；❌ iTerm2 | ✅ 24-bit | ✅ 2026（"synchronized rendering"） | ✅ | ✅† | 连字✅ 回退✅ 行高✅（`adjust-cell-height`，1.1.0+） | macOS / Linux；**Windows 仅计划中** |
| **WezTerm** 20240203 | ✅ Kitty；✅ Sixel（experimental）；✅ iTerm2 | ✅ 24-bit | ✅ | ⚠️ 支持但**默认关闭**（`enable_kitty_keyboard=false`） | ✅ | 连字✅ 回退✅ 行高✅（`line_height` / `cell_width`） | Win / macOS / Linux / FreeBSD / NetBSD |
| **foot** 1.28.0 | ❌ Kitty；✅ Sixel；❌ iTerm2 | ✅ 24-bit | ✅ | ✅（含 release 事件） | ✅† | 连字⚠️ 回退✅ 行高✅（`line-height` / `letter-spacing` / `vertical-letter-offset`） | **仅 Linux Wayland** |
| **Windows Terminal** 1.25.2733.0 | ❌ Kitty；✅ Sixel（1.22+）；❌ iTerm2 | ✅ 24-bit | ✅（1.25 起） | ✅（1.25 起） | ✅ | 连字✅ 回退✅ 行高未核实 | Windows（ConPTY） |
| **iTerm2** 3.7.7 | ✅ Kitty（含占位符）；✅ Sixel；✅ iTerm2（原生，支持动图 GIF） | ✅ 24-bit | ✅ 2026 | ✅ | ✅ | 连字✅ 回退✅ 行高未核实 | **仅 macOS** |
| **Konsole**（版本未核实） | ⚠️ Kitty（"based on"，动画与非 direct 传输不支持）；✅ Sixel；✅ iTerm2 | ✅ 24-bit | 未核实 | 未核实 | ✅† | 未核实 | Linux（X11 / Wayland） |
| **Rio** 0.5.29 | ✅ Kitty；✅ Sixel；✅ iTerm2 | ✅ 24-bit | 未核实 | ✅ | ✅† | 未核实 | Win / Linux / FreeBSD / macOS |
| **Warp**（版本未核实） | ✅ Kitty（kitty 官方文档列出）；Sixel 未核实；iTerm2 未核实 | ✅† | 未核实 | 未核实 | ⚠️（块状 UI，选择/点击由 Warp 接管） | 未核实 | macOS / Linux / Windows |
| **Tabby** 1.0.238 | 未核实（xterm.js 内核，README 无图像协议声明） | ✅† | 未核实 | 未核实 | ✅† | 连字✅；行高未核实 | Win / macOS / Linux（Electron） |
| **VS Code 终端** 1.145 | ❌ Kitty；✅ Sixel（1.80+）；✅ iTerm2（1.80+） | ✅ 24-bit | 未核实 | 未核实（xterm.js 侧无实现声明） | ✅ | 连字✅ 行高✅（`terminal.integrated.lineHeight`） 回退⚠️ | Win / macOS / Linux + Remote/WSL |
| **xterm**（ctlseqs 2026-08-23） | ❌ Kitty；⚠️ Sixel（编译期可选）；❌ iTerm2 | ✅ 24-bit（ISO-8613-6 direct color） | ❌（ctlseqs 无 2026） | ❌（只有 modifyOtherKeys） | ✅ | 连字❌* 回退⚠️ 行高❌* | X11 |
| **mlterm** 3.9.6 | ❌ Kitty；✅ Sixel（DECSIXEL，`--disable-image` 可关）；❌ iTerm2 | ✅ 24-bit（3.1.6+） | ❌（控制序列清单无 2026） | ❌ | ✅† | 连字未核实 回退✅（fontconfig） 行高未核实 | X11 等（`--with-gui` 多后端，README 提到 win32 走 ConPTY） |

**一眼结论**：只有「色彩 + 鼠标/焦点/粘贴」是全员 ✅；图像三条线互不覆盖；2026 同步刷新明确支持 7/14，明确不支持 2/14（xterm、mlterm），其余 5 个（Konsole、Rio、Warp、Tabby、VS Code）未核实。

---

## 4. 逐维细节

### 4.1 图像

**kitty graphics protocol**（[S1]）是三条线里唯一「为程序化绘制设计」的：image id + placement + z-index（负值可把图画到文字下面）+ 任意像素坐标 + 相对放置 + 帧合成。关键版本：

- 0.20.0 起可禁止放置后移动光标（`C=1`）；
- 0.22.0 起支持**帧合成**（`a=c`，局部更新动画帧，省带宽）；
- 0.28.0 起支持 **Unicode placeholders**：用 U+10EEEE + 组合变音符（行/列/高位 ID）当「占位字符」，图片就跟着文本一起被 tmux/vim 搬迁；
- 0.31.0 起支持相对放置（`P=` / `Q=`）。

代价：placeholders 的 image id 编码在**前景色**里，256 色模式下只有 8 位；tmux 里多个 pane 会撞 ID。官方也给了探测方式：发 `a=q` 查询 + DA1，收到 graphics 回包才算支持（[S1]）。

**Sixel** 是「老」协议：调色板 + 按行压缩，本质是内联在文本流里的位图，**没有 z-index、没有 image id、没有 alpha**。xterm 的实现是编译期可选（[S25]），mlterm 也是编译期开关（`--disable-image`，[S27]），Windows Terminal 1.22（2024-08）才加入（[S16]），VS Code 1.80（2023-06）加入（[S29]）。

**iTerm2 inline images**（OSC 1337 `File=`）覆盖最窄，但 iTerm2 自己、WezTerm、Konsole、Rio、VS Code 都实现了（[S19][S21][S22][S29]；WezTerm 见 [S7]）。iTerm2 的动图 GIF 支持自 2.9.20150512 起（[S19]）——三条线里唯一**文档明示**支持动图的。

> 结论：**动画面向 kitty graphics 的帧合成做**，其余协议按「整帧重发」降级。

### 4.2 色彩

14 个终端全部支持 24-bit（Warp / Tabby 按 xterm 兼容性推断）。注意两点：

- **COLORTERM** 不可靠：Alacritty 会设 `COLORTERM=truecolor`（[S4]），但经过 tmux 后 TERM 会被改写；tmux 需要在 `terminal-features` 里声明 `RGB` 才会向应用通告真彩（[S32] 的 terminfo 能力表里有 `RGB`、`sixel`、`sync`）。
- 256 色调色板是底线里的底线，但**用调色板做像素画会被用户主题改色**（OSC 4/10/11 可被用户覆盖）。像素画应当走真彩 + 显式 RGB。

### 4.3 刷新

DECSET 2026 的语义是「在 2026h 与 2026l 之间的输出合并成一次呈现」，不保证帧率，也不保证 16 ms。已确认支持：kitty（[S3] changelog 里有它的实现与 bug 修复）、Alacritty（0.13 起从旧 DCS 变体切到 `CSI 2026`，[S4]）、WezTerm（[S8] "Synchronized Rendering"）、foot（[S11]）、iTerm2（[S20] "Add DECSET 2026 for synchronized updates"）、Windows Terminal（1.25，[S17]）。

明确**没有**：xterm（ctlseqs 2026-08-23 里没有 2026，[S25]）、mlterm（控制序列清单里没有，[S27]）。

**帧率上限**：没有任何一个终端在官方文档里给出「FPS 上限」这种参数——实际上限由显示器垂直同步与合成器决定（GPU 终端普遍按刷新率呈现），所以本文不填具体数字。**不要按 60 fps 设计**：真正的约束是每帧字节数与终端解析速度。

**撕裂**的根源不是终端，而是你在一帧里写了多次：中间任何一次 flush 都可能被呈现在屏幕上。所以「一帧一次 write」比开 2026 更重要；2026 只是让这一次 write 里的多次改动原子化。

### 4.4 输入

- **Kitty 键盘协议**（[S2]）用 `CSI = flags ; mode u` 打开，flags 位含义：1=disambiguate、2=report event types、4=report alternate keys、8=report all keys as escape codes、16=report associated text。探测方式：发 `CSI ? u` + DA1，只收到 DA1 回包就是不支持（[S2]）。
- 覆盖面（本次核实）：kitty / Ghostty / foot / Alacritty / iTerm2 / Windows Terminal 1.25 / Rio / WezTerm（默认关）。
- **没有**：xterm（只有 modifyOtherKeys）、mlterm。**未核实**：Konsole、Warp、Tabby、VS Code。
- **鼠标**：SGR 1006 是事实标准；Alacritty 的 escape 清单明示 1000/1002/1005/1006 全支持（[S5]）。
- **焦点**：DECSET 1004，全部 xterm 系终端都有（†）。
- **粘贴**：DECSET 2004 括号粘贴，全部 xterm 系终端都有（†）；Tabby README 明示支持（[S35]）。

### 4.5 字体与布局

| 终端 | 行高可调 | 连字 | 回退 | 备注 |
| --- | --- | --- | --- | --- |
| kitty | ✅ `modify_font`（旧的 `adjust_line_height` 已弃用） | ✅ | ✅ | |
| Alacritty | ⚠️ 只有 `offset.y`（整数像素加空） | ❌* | ✅ | 无独立行高倍率 |
| Ghostty | ✅ `adjust-cell-height` | ✅ | ✅ | 1.1.0+ |
| WezTerm | ✅ `line_height` / `cell_width` | ✅ | ✅ | 默认回退含 Nerd Font Symbols |
| foot | ✅ `line-height`（pt 或 px） | ⚠️ | ✅ | 另有 `letter-spacing` / `vertical-letter-offset` |
| Windows Terminal | 未核实 | ✅ | ✅ | 1.22 起 grapheme cluster |
| iTerm2 | 未核实 | ✅ | ✅ | |
| Konsole | 未核实 | 未核实 | 未核实 | |
| Rio | 未核实 | 未核实 | 未核实 | |
| Warp | 未核实 | 未核实 | 未核实 | |
| Tabby | 未核实 | ✅ | 未核实 | |
| VS Code | ✅ `terminal.integrated.lineHeight`（倍率） | ✅ | ⚠️ | 另有 `letterSpacing`（像素） |
| xterm | ❌* | ❌* | ⚠️ | 行高只能靠换字体 |
| mlterm | 未核实 | 未核实 | ✅ | fontconfig |

**宽字符 / emoji 宽度**：Unicode UAX #11 把 East Asian Wide 定义为 2 列、Ambiguous 由终端决定（[S34]）。实际差异出现在 ZWJ 序列、变体选择符（FE0F）、旗帜与肤色上：Windows Terminal 到 1.22（2024-08）才做 grapheme cluster（[S16]），mlterm 到 3.9.x 才处理 emoji 变体选择符（[S28]）。**同一串 emoji 在 14 个终端里可能占 1 列也可能占 2 列**，任何按列数排版的画都会错位。

### 4.6 性能与多路复用

**写吞吐：本次未实测。** 给出机制性结论而不是数字：

- 纯文本吞吐的瓶颈通常在「解析 + 重绘」，不在 PTY；GPU 渲染终端（kitty / Ghostty / WezTerm / Alacritty / Rio / Windows Terminal）把上限抬到「解析速率」。
- **同步刷新会把帧合并**：一帧拆成多次 write 时，2026 只会减少撕裂，不会提高帧率。
- **图像走 base64**：kitty 与 iTerm2 的 payload 都是 base64，带宽膨胀 4/3；Sixel 也做 RLE 但调色板量化有损。动画要优先用 kitty 帧合成（`a=c`）而不是整帧重传。
- **ConPTY 多一层中转**（见 §6）。

建议的测量方法：`vtebench`（Alacritty 项目维护的终端吞吐基准）在同一台机器、同一字体、同一 80×24 下跑，记录 `dense_cells` / `scrolling` 两项；别用终端作者自报的数字。

**多路复用器 passthrough**：

| 复用器 | 图像透传 | 依据 |
| --- | --- | --- |
| tmux | ⚠️ 需显式 `set -g allow-passthrough on`（或 `all`），且序列要写成 `\ePtmux;...\e\e`（内层 ESC 双写）；不显式打开就不会转发 | [S32] |
| GNU screen | ❌ 无通用 passthrough（未核实到官方机制） | 未核实 |
| zellij | ✅ 0.45 起**自己实现** kitty graphics 与 Sixel 渲染，而不是透传；且只在外层终端支持时才宣告 Sixel | [S33] |

> tmux 的 terminfo 能力表里虽然有 `sixel` / `sync` / `RGB`（[S32]），那是**向应用通告**的能力，不等于 tmux 自己能合成图像。tmux 的屏幕模型里没有图像这一层。

### 4.7 平台

| 平台 | 关键事实 |
| --- | --- |
| **Windows** | 应用面对的是 **ConPTY** 的伪终端（[S37]），输入输出多一层转译；Sixel 直到 1.22（2024-08）才进 Windows Terminal（[S16]），conhost 侧另有独立 PR（[S38]）。win32-input-mode 与 Kitty 键盘协议在 ConPTY 下的可用性取决于**宿主终端**而不是 shell。 |
| **macOS** | iTerm2（3.7.7）与 kitty / Ghostty / WezTerm / Alacritty / Rio 都在；iTerm2 与 Rio 都是「三条图像协议全有」的 macOS 终端。 |
| **Linux** | 分裂最严重：foot 只有 Wayland 且只支持 Sixel；Konsole 走 KDE 系；xterm/mlterm 是「有 Sixel 但没有 2026、没有 Kitty 键盘」的老派实现。 |
| **WSL** | WSL 里的 `TERM` 通常是 `xterm-256color`，**不能**用它判断图像能力——真实宿主是 Windows Terminal（有 Sixel、1.25 起有 Kitty 键盘）。反过来，从 WSL 连到 ssh 远端时 TERM 又会变。**永远做运行时探测，不要信 TERM。** |

---

## 5. 可移植底线（建议）

> **一句话：底线 = 24-bit 真彩色 + 半块字符（U+2580/U+2584/U+2588）逐 cell 上色 + 传统键盘/鼠标/焦点/括号粘贴。图像协议、Kitty 键盘、DECSET 2026 全部归入「探测后再用」的增强层。**

理由：

1. 这四项在 14 个终端里**全部**可用（色彩见 §4.2；半块字符只需要「等宽 + 能上色」，任何终端都能画；输入见 §4.4）。
2. 半块字符的分辨率是 **1 cell 宽 × 2 像素高**（上半个 + 下半个），每个 cell 两个颜色（前景/背景）。对像素画这是 1×2 的子像素网格，配合真彩足够做 64×64 级别的角色动画。
3. 它**不依赖任何探测**，也不受 tmux/screen/ConPTY 影响——字符流到哪里都是字符流。

底线的代价（必须在设计里接受）：

- 半块方案的「方像素」只在 cell 宽高比恰好 2:1 时成立；实测比例常见于 1:2 附近但不精确，用户改行高后偏离更多，画会被拉长或压扁；
- 半块字符的对齐依赖字体是否「无缝隙」：等宽字体里 U+2580/2584 未必无缝拼接，会看到 1px 亮线；
- 用户改行高/字体/缩放，画布尺寸就变。

---

## 6. 增强层（探测后叠加）

### 6.1 建议的探测顺序

```text
1) 是否在 tmux/screen/zellij 里？  TMUX / STY / ZELLIJ 环境变量
   ├─ tmux 且 allow-passthrough=off  → 图像能力按「无」处理（除非走 tmux 原生图像支持）
   └─ zellij ≥0.45 → 图像能力 = 外层终端能力（zellij 自己渲染）

2) kitty graphics：发 a=q,t=d,s=1,v=1,i=31 + DA1
   ├─ 收到 APC G 回包 → L3
   └─ 否则 3)

3) Sixel：DECRQM 查 DECSDM(私有模式 80) 或 XTSMGRAPHICS(CSI ? 1 ; 2 ; 4 S)
   ├─ 支持 → L2
   └─ 否则 4)

4) iTerm2 inline（OSC 1337）：iTerm2 系可用 TERM_PROGRAM=iTerm.app 预判 + 发一张 1×1 试探
   ├─ 成功 → L2'
   └─ 否则 → L1（半块）
```

补充探测（与图像正交）：

- **Kitty 键盘**：`CSI ? u` + DA1，只回 DA1 = 不支持（[S2]）。
- **同步刷新**：DECRQM `CSI ? 2026 $ p` 或直接发 2026h/l（不支持时终端会忽略，无害）。
- **cell 像素尺寸**：`TIOCGWINSZ` 的 `ws_xpixel/ws_ypixel` 除以行列数（kitty 文档给的正是这个方法，[S1]）；拿不到就退回「按字体名义 1:2 估算」并允许用户手动校准。

### 6.2 分层与代价

| 层 | 覆盖终端 | 得到什么 | 代价 |
| --- | --- | --- | --- |
| **L3 kitty graphics** | kitty、Ghostty、WezTerm、Konsole(部分)、Rio、Warp、iTerm2 | 任意像素定位、z-index、alpha、帧合成动画、placeholders 跟着文本走 | tmux 需 passthrough；image id 生命周期要自己管；Konsole 只支持 direct 传输 |
| **L2 Sixel** | foot、Windows Terminal 1.22+、VS Code 1.80+、mlterm、Konsole、iTerm2、WezTerm、Rio、xterm（若编译进） | 真位图，无 alpha、无 z-index | 每帧整图重发（带宽大）、调色板量化、滚动语义分裂（见 §7.3） |
| **L2' iTerm2 inline** | iTerm2、WezTerm、Konsole、Rio、VS Code | 真位图 + GIF 动图 | 覆盖面最窄；base64 内联；tmux 下需要 passthrough |
| **L1 半块字符** | 全部 14 个 | 1×2 子像素网格、真彩 | 分辨率低、依赖字体无缝隙、行高变化即失真 |

**建议的落地策略**：L1 永远实现并且是默认路径；L2/L3 只作为「同一份画布的更高分辨率后端」，用同一套 `Canvas → backend` 抽象，保证降级不改变游戏逻辑。

---

## 7. 会咬人的细节（实战坑）

### 7.1 行高 ≠ 字符高度——像素画会被拉伸

终端里一个 cell 的高度是「字体行高 × 终端修正」，而**行高是用户可改的配置**：foot `line-height`（pt 或 px，[S12]）、WezTerm `line_height`（缩放字体行高，[S10]）、Ghostty `adjust-cell-height`（1.1.0+，[S15]）、VS Code `terminal.integrated.lineHeight`（倍率，[S30]）、kitty `modify_font`（[S3]，旧的 `adjust_line_height` 已弃用）。

后果：你用 `TIOCGWINSZ` 拿到 `ws_ypixel` 除以行数得到 cell 高，比拿字体名义值安全得多。**永远用实测 cell 尺寸换算像素**，并且在 `SIGWINCH` 时重新测。

### 7.2 宽字符 / emoji 宽度不可假设

UAX #11 只定义「Wide = 2 列」，ZWJ 序列、FE0F、旗帜、肤色由终端自己决定（[S34]）。Windows Terminal 1.22 才做 grapheme cluster（[S16]），mlterm 3.9.x 才处理 emoji 变体选择符（[S28]）。**一个 emoji 多吃一列，整行像素就整体右移**。

对策：像素画只用几何字符（U+2580 系、U+2590 系、U+1FB00 系 legacy computing 符号——注意后者在旧终端缺字），绝不用 emoji 当像素；对必须显示的文本按 `wcwidth` 自己算列宽，不信任终端。

### 7.3 Sixel 的滚动语义在标准层面就是分裂的

xterm 的文档把这段历史写得很清楚：VT330/VT340 手册说「DECSDM 置位时启用 Sixel Scrolling」，VT382 的日文/泰文手册却说反；DEC STD 070 自身也自相矛盾（[S25]）。所以**不要依赖「画完图光标自动换行」**：显式定位、显式清屏、每帧重画，把 sixel 当「贴在光标位置的位图」而不是「文本流的一部分」。

### 7.4 tmux passthrough 的三重陷阱

1. 需要显式打开：`allow-passthrough` 只有 `on`/`all` 两种放行语义（[S32]），不设就不会转发——**不要指望它默认开**；
2. 序列要包：`ESC P tmux ; <内层序列，其中 ESC 双写> ESC \`（[S32]）；
3. 只对**可见** pane 生效（`on` 模式），后台 pane 的图会被吞。

而且 tmux 的 terminfo 里有 `sixel`/`sync`/`RGB` 只代表「它愿意向应用通告」，不代表它会渲染（[S32]）。

### 7.5 ConPTY 让「Windows 上的终端」变成两层

应用写的是 VT，ConPTY 会解析再重排给宿主（[S37]）。后果：延迟比 Unix PTY 高、某些查询（DA/DSR）的回包时序不同、鼠标/键盘事件可能被宿主改写。**探测必须带超时**（500 ms 级），不能假设「发出去必有回包」。

### 7.6 光标闪烁与 DECTCEM

光标是终端画的：动画循环里如果每帧都显示/隐藏光标，或者改光标形状（DECSCUSR），会引入额外的重绘与闪烁。做法：进全屏时一次性 `CSI ?25l` 隐藏，退出/异常时恢复；不要在帧循环里反复开关。

### 7.7 「开了 2026 就流畅」是错觉

DECSET 2026 只保证「区间内的改动原子呈现」。如果你一帧要 30 ms 才画完，终端仍然会在下一帧才显示——它降低撕裂，不提高帧率。真正的帧率来自「减少每帧字节数」（帧合成、脏矩形、半块字符只重画变化的 cell）。

### 7.8 真彩色会遇到 TERM 撒谎

Alacritty 主动设 `COLORTERM=truecolor`（[S4]），但 tmux 会改写 TERM；WSL 里 TERM 常是 `xterm-256color` 而宿主其实是 Windows Terminal。**用能力探测（DA、DECRQM、试发 SGR 38;2 再读回）而不是读 TERM/COLORTERM。**

### 7.9 kitty image id 是全局命名空间

ID 冲突在多 pane / 多进程下真实存在；placeholders 把 ID 编进**前景色**，256 色模式下只有 8 位（[S1]）。做法：进程启动随机化 ID 段、退出时 `a=d` 删除、不要复用 ID 表达「同一张图的不同帧」（那是 `a=c` 帧合成该干的事）。

### 7.10 字体连字 / Nerd Font 会破坏像素网格

连字会把相邻 cell 合成一个 glyph，回退字体的宽度也可能不是整数 cell。WezTerm 甚至专门有 `allow_square_glyphs_to_overflow_width` 这类开关（[S8] 的配置项列表）。像素画要么选无连字字体，要么在终端里关掉连字——但**这是用户配置，你控制不了**，所以只能接受「像素网格可能不齐」并在渲染时留 1px 容差。

### 7.11 半块字符不是无缝的

U+2580/U+2584 的理论拼接依赖字体把上下半块画到 cell 边界。多数等宽字体有 1px 抗锯齿缝隙，表现为画面上出现细横线。缓解：选块状字形完整的等宽字体、或用 U+2588（整块）做底色再叠半块、或直接上 L2/L3 图像后端。

---

## 8. 未核实清单（明确交出去的部分）

- Konsole 的**当前版本号**，以及 Sixel / Kitty graphics 首次进入的发行版本；Konsole 的 DECSET 2026 与 Kitty 键盘支持情况。
- Warp 的 Sixel / iTerm2 支持、Kitty 键盘、行高设置；Warp 的具体版本号（SaaS 无版本）。
- Tabby 的图像协议支持情况（xterm.js 内核但没有官方声明）。
- VS Code 终端的 DECSET 2026 与 Kitty 键盘支持（xterm.js 侧未见实现声明）。
- Rio 的 DECSET 2026、行高、连字。
- 所有终端的**写吞吐实测数字**（本次没有跑基准，只给了测量方法）。
- GNU screen 的 passthrough（未找到官方机制说明）。
- xterm 的具体 patch 号。
- iTerm2 / Windows Terminal / mlterm 的行高调节能力。
- 各终端的帧率上限 / vsync 行为（官方文档均未给出数值）。

---

## 9. 来源清单

一手来源（官方文档 / 源码 / 官方发布页），均为 2026-11-07 抓取：

- **[S1]** kitty, *Terminal graphics protocol*, master 分支文档 — https://github.com/kovidgoyal/kitty/blob/master/docs/graphics-protocol.rst （含 "Unicode placeholders" 0.28.0、"Relative placements" 0.31.0、"frame composition" 0.22.0、终端实现列表）
- **[S2]** kitty, *Comprehensive keyboard handling in terminals* — https://github.com/kovidgoyal/kitty/blob/master/docs/keyboard-protocol.rst
- **[S3]** kitty, *CHANGELOG*（0.50.0, 2026-11-03；`modify_font` 取代 `adjust_line_height`）— https://github.com/kovidgoyal/kitty/blob/master/docs/changelog.rst
- **[S4]** Alacritty, *CHANGELOG*（0.17.0, 2026-04-06；"Synchronized updates now use CSI 2026"）— https://github.com/alacritty/alacritty/blob/master/CHANGELOG.md
- **[S5]** Alacritty, *alacritty-escapes(7)*（支持的 escape 清单：`CSI ? h` 支持 1/3/6/7/12/25/1000/1002/1004/1005/1006/1007/1042/1049/2004/2026）— https://github.com/alacritty/alacritty/blob/master/extra/man/alacritty-escapes.7.scd
- **[S6]** Alacritty, *alacritty(5)*（`offset` 的 y 修改行距）— https://github.com/alacritty/alacritty/blob/master/extra/man/alacritty.5.scd
- **[S7]** WezTerm, *Features*（iTerm2 image / Kitty graphics / Sixel experimental）— https://github.com/wez/wezterm/blob/main/docs/features.md
- **[S8]** WezTerm, *Change Log*（20240203-110809；Synchronized Rendering；Kitty Keyboard Protocol since 20220624）— https://github.com/wez/wezterm/blob/main/docs/changelog.md
- **[S9]** WezTerm, *enable_kitty_keyboard*（默认 `false`）— https://wezterm.org/config/lua/config/enable_kitty_keyboard.html
- **[S10]** WezTerm, *Fonts*（`line_height` / `cell_width` / fallback / ligatures）— https://github.com/wez/wezterm/blob/main/docs/config/fonts.md
- **[S11]** foot, *README*（Synchronized Updates、Sixel、True Color）— https://codeberg.org/dnkl/foot/src/branch/master/README.md
- **[S12]** foot, *foot.ini(5)*（`line-height` / `letter-spacing` / `vertical-letter-offset`）— https://codeberg.org/dnkl/foot/src/branch/master/doc/foot.ini.5.scd
- **[S13]** foot, *CHANGELOG*（1.28.0；kitty keyboard 的 release events）— https://codeberg.org/dnkl/foot/src/branch/master/CHANGELOG.md
- **[S14]** Ghostty, *Features*（Kitty graphics、Kitty keyboard、synchronized rendering、ligatures、grapheme clustering；Windows 计划中）— https://ghostty.org/docs/features
- **[S15]** Ghostty, *Config reference*（`adjust-cell-width` / `adjust-cell-height`，since 1.1.0）— https://ghostty.org/docs/config/reference
- **[S16]** Microsoft, *Windows Terminal Preview 1.22 Release*（2024-08-27；Sixel image support、Grapheme Cluster Support）— https://devblogs.microsoft.com/commandline/windows-terminal-preview-1-22-release/
- **[S17]** Microsoft, *Windows Terminal Preview 1.25 Release*（2026-03-05；Kitty 键盘协议、Synchronized Output）— https://devblogs.microsoft.com/commandline/windows-terminal-preview-1-25-release/
- **[S18]** Windows Terminal releases feed（v1.25.2733.0, 2026-10-02；v1.26.2734.0 preview）— https://github.com/microsoft/terminal/releases.atom
- **[S19]** iTerm2, *Inline Images Protocol*（并注明同时支持 Kitty graphics protocol；动图 GIF 自 2.9.20150512）— https://iterm2.com/documentation-images.html
- **[S20]** iTerm2, *Downloads / Changelog*（3.7.7, 2026-11-03；"Add DECSET 2026 for synchronized updates"）— https://iterm2.com/downloads.html
- **[S21]** KDE, Konsole merge request !594 *Add support for graphics in terminal*（状态 merged，2022-02；sixel + iTerm2 + "A protocol based on kitty graphics protocol. Animation and transfer modes other than direct are not supported."）— https://invent.kde.org/utilities/konsole/-/merge_requests/594
- **[S22]** Rio, *Features*（iTerm2 Image Protocol、Kitty graphics protocol、Kitty keyboard protocol、Sixel protocol）— https://rioterm.com/docs/features
- **[S23]** Rio releases feed（v0.5.29, 2026-10-31）— https://github.com/raphamorim/rio/releases.atom
- **[S24]** Warp 实现 kitty graphics 的记录（由 kitty 协议文档 [S1] 的终端列表引用到 Warp changelog 2025-03-26）— https://docs.warp.dev/getting-started/changelog#id-2025.03.26-v0.2025.03.26.08.10
- **[S25]** xterm, *Control Sequences*（ctlseqs.ms v1.748, 2026-08-23；DECSIXEL / DECSDM 与 Sixel Scrolling 的史料；无 DECSET 2026）— https://invisible-island.net/xterm/ctlseqs/ctlseqs.html
- **[S26]** xterm, *xterm(1) man page*（v1.948, 2026-08-09）— https://invisible-island.net/xterm/manpage/xterm.html
- **[S27]** mlterm 3.9.6, *Supported control sequences*（DECSIXEL / DECSDM；无 2026、无 kitty）— https://github.com/arakiken/mlterm/blob/3.9.6/doc/en/ControlSequences
- **[S28]** mlterm 3.9.6, *Release Note*（3.1.6 起 `ESC[38;2;r;g;bm`；P2=1 in sixel；emoji variation selectors；win32 ConPTY）— https://github.com/arakiken/mlterm/blob/3.9.6/doc/en/ReleaseNote
- **[S29]** VS Code, *1.80 release notes*（2023-06；Terminal Image support：sixel + iTerm2 inline，`terminal.integrated.enableImages`）— https://code.visualstudio.com/updates/v1_80
- **[S30]** VS Code, *Terminal Appearance*（`terminal.integrated.lineHeight` 倍率、`letterSpacing`）— https://code.visualstudio.com/docs/terminal/appearance
- **[S31]** VS Code releases feed（1.145 stable / 1.146 insiders）— https://code.visualstudio.com/feed.xml
- **[S32]** tmux, *tmux(1)*（2026-10-29；`allow-passthrough on|off|all`、`\ePtmux;...\e\e`、terminal-features 含 sixel/sync/RGB）— https://github.com/tmux/tmux/blob/master/tmux.1
- **[S33]** zellij, *CHANGELOG*（0.45.x；PR #5428 实现 kitty graphics，PR #5432 仅在外层终端支持时宣告 Sixel）— https://github.com/zellij-org/zellij/blob/main/CHANGELOG.md
- **[S34]** Unicode, *UAX #11 East Asian Width* — https://www.unicode.org/reports/tr11/
- **[S35]** Tabby, *README*（v1.0.238；Font ligatures、bracketed paste；无图像协议声明）— https://github.com/Eugeny/tabby/blob/master/README.md
- **[S36]** Ghostty releases feed（v1.4.0）— https://github.com/ghostty-org/ghostty/releases.atom
- **[S37]** Microsoft, *Creating a Pseudoconsole session*（ConPTY）— https://learn.microsoft.com/en-us/windows/console/creating-a-pseudoconsole-session
- **[S38]** Microsoft Terminal PR #17421 *Add support for Sixel images in conhost* — https://github.com/microsoft/terminal/pull/17421

---

## 附：给实现的一句话

**先做 L1（半块 + 真彩 + 传统输入）并让它成为唯一必现路径；把 kitty/sixel/iTerm2 做成同 canvas 的第二后端，全部走运行时探测；所有尺寸换算来自 `TIOCGWINSZ` 实测，永远不信任 TERM、行高、emoji 宽度和复用器。**
