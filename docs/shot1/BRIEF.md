# Shot 1 brief — 发起人灵感（2026-11-16）

> 记录发起人的原始构思；不是技术方案，也不是定稿。

## 时间结构

- **00:00–约 00:04/05**：intro，无鼓点，只有简单的拨号音。
- **第一个鼓点约 00:04–00:05**：画面转化 / 动画的 entry point。
- 因此分成两段画面内容设计：**鼓点前 / 鼓点后**。

## 鼓点前：终端 awake

- 一个终端醒来的场景。
- 角色从像素、或别的视觉元素、或类似终端命令启动之后，有一个被渲染出来的过程。
- 可引入 TUI 风格的视觉元素；可引入拨号元素。

## 鼓点后（待细化）

- Elyms 在自己探索本机配置，不顾鼠标键盘的阻拦，自己去查 fetch / top 等内容。
- 这一段晚点再决定和讨论。

## 当前优先

先把前 4 s 的 awake 动画做成成品；第二段后置。

## 待补

- 第一个鼓点的精确时间（BGM 实测见下，待发起人耳朵确认）。
- awake 里希望出现哪些 TUI 元素 / 拨号元素。
- 角色从什么视觉元素里被“渲染”出来（像素、扫描线、字符、命令输出……）。
- 角色用哪个 unit / 哪一帧作为完成态。
- 这段是否需要声音设计（拨号音、终端提示音）还是只用 BGM。
- 画面比例 / 窗口摆法 / 是否加终端 frame。

## BGM 实测（2026-11-16，工程侧，待耳朵确认）

用前 8s 的单声道能量 + 低/高频分段粗测：

- 1.6–3.8 s：几组拨号式短音（能量 blips）。
- 4.26–4.76 s：低频 riser / 持续段。
- 4.94 s：宽频 impact（低 + 高都有）。
- 5.22 s：强低频 kick / drop。

“第一个鼓点”的候选是 **4.94 s** 或 **5.22 s**；4.3–4.7 更像 transition 的 riser。

## 2026-11-16 补充：awake 的 TUI 内容与画布

参考：[MisakaZentai/world-execute-me-dsh-pv](https://github.com/MisakaZentai/world-execute-me-dsh-pv) 的 intro / awake 终端动画；只借结构与文字气质，不拷素材。

### TUI 内容

- 模型部署时的系统自检：`power` / `pcie` / `nvlink` / `memtest` / `ecc` / `sandbox`。
- 轻量的乱码终端 print。
- `model.safetensors` 权重加载动画、`params loaded`。
- 终端 UI 组件 awake、初始化参数 `active` / `decode` / `prefill` / `kv`。
- 参数服务于视觉效果，可以捏造 / 伪装，不要求严谨。

### 做法

- awake 单元用像素块、扫描线、色阶组装。
- 角色窗做成透明终端，叠在真终端窗口上；TUI 文字用终端真字；文字和角色分开迭代。
- 两个窗口不用严格对齐；野性不对齐也是美观。
- TUI 文字 / 拨号波形 / 角色组装都是好方向。

### 画布

- 画布场景是整个桌面，至少 1920×1080。
- 终端可以是 160×90，但布局要填满录制范围：左右 split，或铺满 1080p 桌面。

## v0 工程落地（2026-11-16）

- `awake.py`：host。2×2 终端 panes（p1 boot / p2 dial / p3 weights / p4 runtime）+ 底部 status strip + 透明角色窗。场景 2560×1414，居中在 3440×1440 桌面上；裁掉顶部桌面条。
- `awake-tui.py`：每个 pane 一个进程，等同一个 start epoch；文字是终端真字。
- `make_awake.py`：从 keyed `pose-01-idle` 首帧生成 148 帧 awake 单元（8×8 像素块 + 扫描带 + 色阶 + 末尾 glitch/白闪），contract v3 key 透明。
- `awake-axis.json`：30 fps / 148 ticks / 单 track `awake`。
- 产物：`renders/awake-v0-1280.mp4`（1280×708，带 BGM）、`awake-v0-audio.mp4`（2560×1414）、`awake-still-*.png`。
- v0 是草稿：pane 文案、构图、角色完成态、TUI 密度都可以按发起人下一步灵感改。

## 2026-11-16 第一幕布局（v0 grid）

- **不重叠、不遮挡**。
- 左侧 **2×2** 平铺剩余窗口：p1 boot / p2 dial / p3 weights / p4 runtime；底部加 1 行 status。
- **人物终端独立居右**，一列。
- 画布 **1920×1080**；场景居中；裁掉桌面条。
- 文件：`awake-grid.py` / `awake-grid-tui.py`；产物 `awake-grid-v0-1280.mp4`（带 BGM）/ `awake-grid-v0-audio.mp4` / `awake-grid-still-*.png`。

## 2026-11-16 完整 Shot 1 v1（19.45 s）

- 角色：`pose-03-idle` loading（90f，整段糊/glitch）→ glitch+scanline（18f / 0.60s）→ `pose-04-idle` 清晰（90f）→ pose-04 idle loop 到 19.45s。
- TUI：0–4.94s boot/dial/weights/runtime；4.94–19.45s explore（fetch / top / shell log / input ignored）。
- 布局：2×2 + 状态行 + 人物终端居右；1920×1080；不重叠。
- 产物：`renders/shot1-v1-1280.mp4`（带 BGM）、`renders/shot1-v1-audio.mp4`（1920×1080）。

## 2026-11-16 完整 Shot 1 v2（角色 talk 轮播 + 轻微 live glitch）

- 角色 v2：`awake-loading` 148f（loading → glitch+scanline → pose-04 clear）→ `pose-01-talk` 145f → `pose-04-talk` 145f → `pose-06-talk` 146f；每段约 4.83s。
- 全帧轻微 moiré / scanline / 1px RGB / 1px row jitter；每个 pose 切换（148 / 293 / 438 tick）加 5 帧短 glitch（~0.17s）。
- TUI phase 2 状态行显示 `pose 01-talk / 04-talk / 06-talk`。
- 新 bundle：`bundles/shot1-char-v2`（4 units / 688 frames）；轴：`shot1-axis-v2.json`；host：`shot1-v2.py`。
- 产物：`renders/shot1-v2-1280.mp4`（1280×720，带 BGM）、`renders/shot1-v2-audio.mp4`（1920×1080）。

## 2026-11-16 玻璃测试（8s explore）

- TUI 2×2 + status + 人物终端都 `alpha=0.62` / `blur=yes`；壁纸透过来。
- 人物用 keyed talk 帧（`shot1-char-glass`），背景透明，人物本体不透明；pose-01-talk → pose-04-talk（4s 切换）。
- 测试 TUI 从 explore 开始，BGM 4.94–12.94；产物 `renders/shot1-glass-test-1280.mp4` / `shot1-glass-test-audio.mp4`。

## 2026-11-16 完整 Shot 1 v3 玻璃版（19.45 s）

- 全部终端 alpha=0.62 / blur=yes；人物用 keyed glass-full 帧，背景透明，人物本体不透明。
- 角色：awake-loading（glass）→ pose-01-talk → pose-04-talk → pose-06-talk；轻微 glitch + 5 帧切换效果保留。
- TUI：0–4.94 boot；4.94–19.45 explore；玻璃状态行显示 pose。
- bundle：`bundles/shot1-char-glass-full`；轴：`shot1-axis-glass-full.json`；host：`shot1-v3-glass.py`。
- 产物：`renders/shot1-v3-glass-1280.mp4` / `shot1-v3-glass-audio.mp4`。

## 2026-11-17 完整 Shot 1 合成（seg1 wide-prism + seg2 aether-tiling）

- seg1-wide-prism-1080p：0–4.94 s；seg2-aether-tiling-1080p：4.94–19.45 s；1920×1080。
- 主版：两段 silent 画面 + 完整 BGM 0–19.45（避免两段 AAC 接缝）：`renders/shot1-full-1080p-bgm.mp4`。
- 对照：直接用两段 -bgm 的 concat：`renders/shot1-full-1080p-bgm-seg-audio.mp4`（19.471 s）。
- 预览：`renders/shot1-full-720p-preview.mp4`；stills：`shot1-full-still-*.png`。
