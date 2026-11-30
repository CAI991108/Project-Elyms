# 01-char-seg1 手机拨号动画（定稿：A / PIXEL + U3，2026-11-21）

> 发起人的要求：BGM 开头有一段拨号音，号码 **316651**；把 `01-char-seg1` 的
> 0.00–4.94 s 改成一部手机按 BGM 拨 316651 的动画；手机与屏幕样式参考发来的截图；
> 保留角色组装段的一些 glitch 特效；先单独做，给三种效果选。
>
> **2026-11-21 定稿：A / PIXEL，布局 U3（8 px 留边、整机可见）。**
> 主片 `work/shot1/phone-dial/u3/renders/phone-A-u3-640x1080-30fps-bgm.mp4`。
>
> **2026-11-30**：git 里的 `assets/shot1/phone-dial/archive/`（A/B/C、U1/U2/U3、P1/P2/P3）
> 已删；只保留 u3 canonical 与 360p 预览。归档只在 git 历史 / tag。
> P1/P2/P3 三个更大胆的后处理版被判定**用力过猛**，连同 A/B/C tilted、U1/U2/U3
> 选型稿一起归档到 `archive/2026-11-21/`；不再作为交付面。
>
> 本文件是这次定稿与过程的单一入口。**2026-11-21 15:42：2K 落地已完成**——手机片
> 重出 800×1350 silent，经 mpv + Hyprland 0.65 玻璃进入 shot1 v0.0.2（2560×1440 /
> 148 f）；v0.0.1 保留。结果见 [2K-RERECORD-2026-11-21.md](2K-RERECORD-2026-11-21.md) §8。
> 生成物在 `work/shot1/phone-dial/u3/`（本地），代码 `tools/shot1/seg1-phone-u3.py`
> + `tools/shot1/phone_common.py`；A/B/C、U1/U2/U3、P1/P2/P3 的代码保留，产物归档。

## 0. 先看什么（定稿）

| 文件 | 是什么 |
| --- | --- |
| `work/shot1/phone-dial/u3/renders/phone-A-u3-640x1080-30fps-bgm.mp4` | **定稿主片**：A / U3，640×1080 / 30 fps / 148 f / 4.933 s / BGM |
| `work/shot1/phone-dial/u3/renders/phone-A-u3-640x1080-30fps-silent.mp4` | 无音轨合成源 |
| `assets/shot1/phone-dial/u3/phone-A-u3-360x608-preview.mp4` | 360p 预览（进 git） |
| `assets/shot1/phone-dial/u3/phone-A-u3-contact.png` | 9 个时刻接触表（进 git） |
| `assets/shot1/phone-dial/u3/hero-03.30.png` | 3.30 s 原尺寸 hero（进 git） |
| `work/shot1/phone-dial/u3/MANIFEST.json` | 定稿主片/silent/360p/contact/hero/audio_env 的 sha256 |
| `assets/shot1/phone-dial/archive/2026-11-21/` | A/B/C tilted、U1/U2/U3 选型稿、P1/P2/P3 过猛版（**归档，不作交付**） |

定稿的 sha256：`24cd7b8316504a9b57147cd70fa15e113415933fa9790d3fe2be77308955c247`
（bgm，2,522,396 bytes）；silent 是 `38c55f00331f49a6f90d23ac0f0560233a62c7679ce8a23a089281aa9961274f`。

## 1. BGM 拨号音实测

对 `assets/audio/BV1NWxT6cEEe - 《异环》曳尔沐EP丨Here we are again.mp3` 的前 4.2 s
做 250–2200 Hz 带通 + 2 ms RMS 包络 + 峰值频率，前 1.5 s 基本静音，之后有 **六组**
短音（不是 DTMF 标准频率，是音乐里的拨号 motif，所以按“第几只音 = 第几位数字”对）：

| # | 数字 | 起始 | 30 fps 帧（floor） | 说明 |
| --- | --- | --- | --- | --- |
| 1 | 3 | 1.584 s | 47 | 第一组短音 |
| 2 | 1 | 1.854 s | 55 | |
| 3 | 6 | 2.146 s | 64 | |
| 4 | 6 | 2.560 s | 76 | |
| 5 | 5 | 2.888 s | 86 | |
| 6 | 1 | 3.252 s | 97 | 六位完成 |

- 3.25–3.87 s 是一个持续音（ring/carrier），不是第七次按键；4.10 s 起按“接听/连接”处理。
- 4.94/4.95 s 是第一个鼓点（BRIEF 里记的 4.94 impact），最后 0.6 s 保持原段的
  glitch + 白闪，4.75 s 对全局 `[ AWAKE ]`。
- 每个按键在 **音头所在帧** 按下（`frame = floor(t×30)`），所以 1.584 s 的音落在
  47 帧（1.5667–1.600 s）的显示区间里，画面比采样网格最多早 17 ms，听感上不晚。
- 六个按键的逐帧抽检见 `work/shot1/phone-dial/stills/`；数字依次是
  `3 → 31 → 316 → 3166 → 31665 → 316651`，键位与显示对得上。

## 2. 三版（历史，已归档）

> 最早的 A/B/C 选型；A 被选中后做了正面化，B/C 不再采用。产物在 `archive/2026-11-21/a-b-c/`。

| | **A / PIXEL · 像素机体** | **B / PRISM · 棱镜全息** | **C / DIALUP · 终端拨号** |
| --- | --- | --- | --- |
| 手机 | 参考图裁切后 **160×270 / 40 色量化 / 4× 最近邻**，保留银边、宝石、新月、花饰 | 同一张 plate 做 cyan→lavender→pink 的渐变映射 + 边缘发光 + 扫描光束 | 同一张 plate 做亮度/色相分族的 **Bayer 4×4 抖动**，绿/青机身 + 紫宝石 |
| 屏幕 | 参考图的紫白城市壁纸压暗，叠 8-bit 拨号盘 + 像素数字 | 深蓝 HUD、细字、晶环 + 波形；键盘是半透水晶键 | 黑底 TUI：`ELYMS // DIALUP`、3×4 键框、DTMF 日志、方块波形 |
| 组装 | 自下而上的 **扫描前缘** + 8×8 块 + 扫描亮线 | 自上而下的 **扫描光束** + 8×16 块 + 光带 | 32×32 **块状 raster** + 行 glitch + 终端 boot log |
| 按键 | 键位反白、数字飞入显示、行/字符 glitch | 键位高亮 + 晶环脉冲 + 细光带 | 键位反白、DTMF 行逐条出现、行 glitch |
| 收尾 | 4.70–4.90 s 像素块溶解到 pose-04 | 棱镜块 + 白光 | 终端块 + 绿白闪 |
| 适合 | 最贴参考图、和像素角色同一套语言 | 最有“片子感”、适合做高光段 | 最贴 TUI/终端世界观、glitch 最重 |

三版共用同一套时间、同一张手机 plate、同一个 pose-04 收尾；差别是渲染语言，不是内容。
三版都是 **window content**：合成时仍由 `seg1.py` 的 foot 窗做 0.65 alpha + 18 px 圆角。
`phone-dial-glass-preview.png` 是 2.60 s 的 65% 预览，用来说明“放进玻璃窗之后”大概是什么样。

## 2026-11-21 追加：A 版正面化（U1 / U2 / U3）

> 发起人已选 **A / PIXEL**，但第一版的 plate 保留了参考图的透视，手机和屏幕在
> 640×1080 里仍然是歪的。要求：手机和虚拟屏幕正过来，**正正好好嵌满整个
> 01-char-seg1 窗口**。这一轮先出三张 PNG 选型稿，不动动画本身。

做法：不再用参考图的透视 plate 直接铺满，而是按 A 的像素语言**重绘正面**：
160×270 逻辑画布 → 4× 最近邻到 640×1080；屏幕是轴对齐的圆角矩形；UI 直接画在
屏幕矩形里（不再经 homography）；摄像头、心形 home、新月、花饰、蓝色括号和侧键
都保留。三版只是屏幕占位和机身留边不同：

| 布局 | 名字 | 屏幕（逻辑 px） | 机身 | 适合 |
| --- | --- | --- | --- | --- |
| **U1** | 满幅机身 | 126×177 | 铺满 640×1080；摄像头 + 心形 home 可见 | **最稳**：既嵌满窗口，又保留“这是一部手机” |
| **U2** | 满幅屏幕 | 144×226 | 只留窄边框；摄像头刘海 + home 条 | **最沉浸**：终端窗口几乎就是手机屏 |
| **U3** | 留边机体 | 110×164 | 8 px 留边；整机可见 | 对照版：产品图感，但不满足“嵌满” |

三张 PNG 都是 **3.30 s**（六位号码已按完、`CALLING`、最后一个 `1` 键按下），
所以能同时看号码、状态、键位和屏幕比例：

| 文件 | 是什么 |
| --- | --- |
| `assets/shot1/phone-dial/archive/2026-11-21/upright/upright-U1.png` | U1 满幅机身，640×1080 |
| `assets/shot1/phone-dial/archive/2026-11-21/upright/upright-U2.png` | U2 满幅屏幕，640×1080 |
| `assets/shot1/phone-dial/archive/2026-11-21/upright/upright-U3.png` | U3 留边机体，640×1080 |
| `assets/shot1/phone-dial/archive/2026-11-21/upright/upright-board.png` | 三版并排看板 |
| `assets/shot1/phone-dial/archive/2026-11-21/upright/upright-glass-preview.png` | 三版 65% 玻璃预览 |
| `assets/shot1/phone-dial/archive/2026-11-21/upright/MANIFEST.json` | 尺寸 / sha256 / 时间 / 代码 |
| `work/shot1/archive/2026-11-21-phone-dial/upright/` | 本地同一套 PNG + 看板 + 预览 |

复跑：

```sh
cd tools/shot1
/home/zcai/项目/Project-Elyms/work/shot2/.venv/bin/python seg1-phone-upright.py --layout all --time 3.3
```

**下一步**：选 U1 / U2 / U3（或指定屏幕比例/留边）。选完后我把
`seg1-phone-dial.py` 的 A 版换成这个正面 plate，重出 A 的 bgm/silent 两支；
时间轴、六个按键、4.70–4.90 收尾 pose-04 都不变。当前 A 的 mp4 仍是第一版的
**歪 plate**，这三张 PNG 是选型稿，不是新视频。

**口径**：U1/U2 的“嵌满”是机身边缘贴住 640×1080 的边（圆角被窗口裁掉）；
U3 是整机 + 8 px 留边，故意不嵌满，用来对照。手机是像素重绘，不是把参考图
硬拉正；如果要保留参考图里的晶体盖/银边细节，可以在选定布局上再贴回纹理，
但屏幕仍保持轴对齐。

## A / U3 完整 render（2026-11-21）

选定 **A / PIXEL + U3 留边机体** 后，把 U3 从 PNG 选型稿扩展成完整动画：
**640×1080 / 30 fps / 148 帧 / 4.933 s**，窗口内容，可直接换掉 `01-char-seg1`
的角色 pane。

### 叙事

用户给 Elyms 打电话。链路不稳定：手机停在黑紫色的传输虚空里，背景是字符雨、
扫描线、像素块和信号 HUD；六次拨号音各触发一次强 glitch；3.3–3.9 s 的 carrier
是“信号快断了”的风暴；4.10 s 接通，手机屏里出现 Elyms 的实时画面（先花、后稳）；
4.70–4.90 s 通话窗从手机里长出来，经过白闪 / RGB split / 行撕裂 / 像素块溶解，
落到完整的 pose-04，4.90 s 干净收尾，4.94 s 接 seg2。

### 时间线

| 时间 | 画面 / 事件 |
| --- | --- |
| 0.00–0.55 | 手机自下而上从字符雨里显影；扫描前缘 + 雨；HUD `SEARCHING` / `NO CARRIER` |
| 0.55–1.55 | 手机全显；屏幕 `DIAL TONE`；字符雨 / 扫描线 / 信号条；HUD `DIAL TONE` |
| 1.584 | 按 `3`；键位反白 + 数字落位 + 行/块位移 + RGB split + 屏幕扫描 + 雨爆 |
| 1.854 / 2.146 / 2.560 / 2.888 / 3.252 | 按 `1 / 6 / 6 / 5 / 1`；每次同样的 burst，逐步到 `316651` |
| 3.30–3.90 | `CALLING`；carrier 风暴：`SIGNAL LOST`、`PKT LOSS`、连续 glitch、屏幕雨、行撕裂 |
| 4.10 | `CONNECTED`；手机屏切成 Elyms 的 live 画面（`LIVE / ELYMS-01 / 31.2k`），先有 glitch，4.45 后稳定 |
| 4.70–4.84 | 通话窗从屏幕矩形开始长大；手机 body 做 ghost 淡出；白闪 + RGB split + 行撕裂 |
| 4.84–4.90 | 完整 pose-04 从通话窗里出现；块 mask + 行 glitch + 扫描带；4.90 干净 |
| 4.90–4.933 | 干净 pose-04（尾帧），交给 4.94 s 的 seg2 |

### 特效

- **音频驱动**：`audio_env.json` 是同一段 BGM 的 148 帧 RMS / low / mid / high /
  transient；字符雨密度、扫描线强度、信号条、`PKT LOSS`、块位移和 glitch 幅度都用它。
  六次按键另有精确的 `KEY_FRAME` burst，不依赖包络的窗口。
- **linescan**：背景扫描带 + 屏幕内扫描线 + 按键时的快速白带。
- **像素块位移**：160×270 逻辑层上 8–20 px 块随机横移；严重时叠加 640 层的行撕裂。
- **字符雨**：远处模糊层 + 环境层 + 前景层；风暴时再加一层裁到屏幕内的雨；
  颜色是绿/青/紫/粉，头部白色。
- **glitch**：RGB split、行撕裂、块位移、静态噪声、帧内扫描带、HUD 字符闪烁。
- **模糊 / 景深**：背景 bokeh、远雨、手机阴影都做 Gaussian blur；手机和 UI 保持
  像素锐利；live 画面用 BOX 下采样避免摩尔纹，再叠 CRT 扫描线。
- **转场**：通话窗扩大 → 白闪 → 块溶解 → 完整角色 RGB split → 干净尾帧；
  4.75 的白闪和 4.84 的扫描带把 close-up 到全身的尺度切换藏进 glitch 里。

### 文件

| 路径 | 是什么 |
| --- | --- |
| `work/shot1/phone-dial/u3/renders/phone-A-u3-640x1080-30fps-bgm.mp4` | **主审片**，640×1080 / 148 f / BGM |
| `work/shot1/phone-dial/u3/renders/phone-A-u3-640x1080-30fps-silent.mp4` | 无音轨合成源 |
| `assets/shot1/phone-dial/u3/phone-A-u3-360x608-preview.mp4` | 360p 预览（进 git） |
| `assets/shot1/phone-dial/u3/phone-A-u3-contact.png` | 9 个时刻接触表（进 git） |
| `assets/shot1/phone-dial/u3/hero-03.30.png` | 3.30 s 原尺寸 still（进 git） |
| `assets/shot1/phone-dial/u3/MANIFEST.json` | 每个文件的 sha256 / 字节 / 参数 |
| `work/shot1/phone-dial/u3/stills/` | 本地 stills |
| `work/shot1/phone-dial/u3/audio_env.json` | 148 帧音频包络 |
| `tools/shot1/seg1-phone-u3.py` | 渲染 / 编码 / 预览 / manifest |

复跑：

```sh
cd tools/shot1
/home/zcai/项目/Project-Elyms/work/shot2/.venv/bin/python seg1-phone-u3.py --all
# 单张
/home/zcai/项目/Project-Elyms/work/shot2/.venv/bin/python seg1-phone-u3.py --still 3.3
```

### 还没做的

- 640×1080 审阅件保留；2K 版是 800×1350（raw pipe 最近邻 1.25×），已进 v0.0.2；
  见 [2K-RERECORD-2026-11-21.md](2K-RERECORD-2026-11-21.md) §8。
- P3 的 `ATDT 555-0117` **已改成 316651**（v0.0.2，2026-11-21）。
- 手机机身仍是 A 的像素重绘；如果要贴回参考图的银边/晶体细节，可以在 U3 body 上
  再叠纹理，但屏幕保持轴对齐。

## 2026-11-21 追加（已否，归档）：三个“更大胆”的 A / U3 版本（P1/P2/P3）

> **结论：发起人看过三版后判定“用力过猛”，不采用；定稿仍是 U3 基础片。**
> 本节的看板/预览/全片已移到 `archive/2026-11-21/bolder/`，只作过程记录。

> 发起人看过 U3 完整 render 后觉得“还是太清晰”，要更夸张的抖动 glitch、字符块乱码、
> 模糊特效字符块；先再做三版选。三版都复用同一条 U3 基础片（同一叙事、同一时间轴、
> 同一音频包络），只在基础片之后加**后处理**，不改变手机/屏幕/角色的内容。

| 版本 | 名字 | 核心手段 | 观感 |
| --- | --- | --- | --- |
| **P1** | SHOCK / 冲击抖动 | 全画面相机抖动（按键/风暴 ~15 px）、6 段整帧行撕裂、8 px RGB split、静态噪声、小号锐利 code 片段、HUD 字符乱码 | 像 VHS/CRT 被电击；手机仍可读，最“动” |
| **P2** | CODE / 乱码块 | data-mosh 横条、22 个大号 hex/乱码 tile、黑/品红实心块、屏幕内腐化、HUD 全乱码 | 手机被代码块吃掉；最大胆、最抽象 |
| **P3** | BLOOM / 模糊重影 | ghost 重影、全局 blur 2.6 px、bloom、彩边、大号模糊 glyph slab | 像隔着坏掉的镜头看；最“糊”、最氛围 |

三版共同点：

- 基础片是 `seg1-phone-u3.py` 的 640×1080 / 30 fps / 148 f；六次按键、3.3–3.9 s
  carrier 风暴、4.10 s live face、4.70–4.90 s 转场都不变。
- 后处理强度由 `audio_env.json` 的 RMS/low/mid/high、六次 `KEY_FRAME` burst 和
  storm 共同驱动；静态噪声、code tile、抖动、撕裂都会跟着拨号节奏起伏。
- 4.88 s 之后收掉会盖脸的实心块/撕裂，只留边缘 code 片段、RGB split、扫描线或
  bloom；4.90 s 的 Elyms 仍然看得清，4.94 s 接 seg2。
- 基础 U3 片仍在：`work/shot1/phone-dial/u3/renders/`；P1/P2/P3 是它的后处理变体。

### 文件

| 路径 | 是什么 |
| --- | --- |
| `work/shot1/archive/2026-11-21-phone-dial/bolder/phone-A-u3-bolder-3up-compare.mp4` | **三版并排 + BGM**，1464×850 / 148 f；先看这个 |
| `work/shot1/archive/2026-11-21-phone-dial/bolder/p{1,2,3}/renders/phone-A-u3-P*-640x1080-30fps-bgm.mp4` | 单版主片，8–12 MB（高熵噪声） |
| `…-silent.mp4` | 无音轨合成源 |
| `assets/shot1/phone-dial/archive/2026-11-21/bolder/phone-A-u3-P*-360x608-preview.mp4` | 单版 360p 预览（进 git） |
| `assets/shot1/phone-dial/archive/2026-11-21/bolder/phone-A-u3-bolder-board.png` | 三版 × 8 时刻看板（进 git） |
| `assets/shot1/phone-dial/archive/2026-11-21/bolder/MANIFEST.json` | 全部文件 sha256 / 字节 |
| `work/shot1/archive/2026-11-21-phone-dial/bolder/p*/stills/` + `contact/` | 本地 stills / 单版接触表 |
| `tools/shot1/seg1-phone-u3-bolder.py` | 后处理 / 编码 / 3-up / 看板 |

复跑：

```sh
cd tools/shot1
/home/zcai/项目/Project-Elyms/work/shot2/.venv/bin/python seg1-phone-u3-bolder.py --preset all --all
# 单版、单张
/home/zcai/项目/Project-Elyms/work/shot2/.venv/bin/python seg1-phone-u3-bolder.py --preset 2 --still 3.3
```

### 选型口径（历史）

- 想要“**还是能看清手机，但画面在抖/在撕**”→ P1。
- 想要“**手机被乱码块吃掉、最疯**”→ P2。
- 想要“**糊、重影、彩边、大字块，氛围优先**”→ P3。
- 三版都能再调：抖幅、code tile 数量/透明度、blur 半径、HUD 乱码比例都是
  `PRESETS` 里的一个数；选定后可以把其中一版作为 U3 的正式后处理，再合成
  1920×1080 的 shot1 seg1 样片。

## 3. 手机资产：翻转、裁切、重绘（历史 A/B/C plate）

参考图：`assets/shot1/refs/phone-reference-2026-11-21.webp`（1319×867，
sha256 `1904bad9…acab9efe`，发起人 2026-11-21 提供）。

1. 以 (700,460) 为中心 **+9°** 旋正机身；
2. 裁 `(168,172)–(1288,837)`，得到 1120×665 的机身（含铰链/上下盖的晶体）；
3. **逆时针 90°** 转成竖屏（椭圆宝石到顶部当摄像头，心形宝石到底部当 home 键）；
4. 缩放到 640×1080，得到全窗 plate。

屏幕玻璃在 plate 上的四边形（TL/TR/BR/BL）：
`(120,338) (470,250) (478,716) (208,786)`。UI 画在 340×470 的矩形画布上，再用
homography 贴到这个四边形；像素版先把 UI 画在 85×118，4× 放大到 340×472 后用
NEAREST 贴，所以 UI 的像素和手机 plate 的 4 px 网格对得上。

角色收尾用的是现有束的 `pose-04-idle` 第 1 帧（160×180），按现有 pane 的
**4×6** 最近邻放大到 640×1080，洋红键 #FF00FF 只去掉与画框连通的背景，
保留领口的粉色。这样 4.94 s 交给 seg2 的仍然是同一张角色卡面。

## 4. 时间线

| 时间 | 画面 |
| --- | --- |
| 0.00–0.90 | 手机装配（A 下→上扫描 / B 上→下扫描 / C 块状 raster） |
| 0.90–1.55 | 屏幕 boot：拨号盘、`DIAL TONE`、空号位；1.55 前不按键 |
| 1.584 / 1.854 / 2.146 / 2.560 / 2.888 / 3.252 | 按 3 / 1 / 6 / 6 / 5 / 1；键位反白 + 数字落位 + 局部 glitch |
| 3.30 | `CALLING` / `CALLING...`，波形与晶环加快 |
| 4.10 | `CONNECTED` / `CONNECT 56000`，数字全亮 |
| 4.70–4.90 | 块状溶解回 pose-04；4.75 的全局 `[ AWAKE ]` 附近有白闪 |
| 4.90–4.933 | 干净 pose-04，最后一个静帧，供 4.94 s 切 seg2 |

## 5. 复跑

依赖：`ffmpeg` / `ffprobe`、Python 3.14、`numpy` / `scipy` / `Pillow`
（本机用 `work/shot2/.venv/bin/python`；系统 python 没装 numpy）。

```sh
cd tools/shot1

# 三版全量：静音 + BGM + stills + 看板 + 3-up
/home/zcai/项目/Project-Elyms/work/shot2/.venv/bin/python seg1-phone-dial.py --variant all

# 单版；--still 出一张
/home/zcai/项目/Project-Elyms/work/shot2/.venv/bin/python seg1-phone-dial.py --variant b --still 2.6

# 不要角色收尾（手机一直留到 4.93）
/home/zcai/项目/Project-Elyms/work/shot2/.venv/bin/python seg1-phone-dial.py --variant all --no-reveal

# 重建 plate / 像素 plate / 角色 RGBA 缓存
/home/zcai/项目/Project-Elyms/work/shot2/.venv/bin/python seg1-phone-dial.py --variant all --rebuild
```

产物：

| 路径 | 规格 | 备注 |
| --- | --- | --- |
| `work/shot1/archive/2026-11-21-phone-dial/a-b-c/renders/phone-A-pixel-640x1080-30fps-bgm.mp4` | 640×1080 / 30 fps / 148 f / 4.933 s / ~1.8 MB | 带 BGM，给人看 |
| `…-silent.mp4` | 同上，无音轨 | 合成源 |
| `…phone-B-prism-…` / `…phone-C-dialup-…` | 同上 | 2.5–2.7 MB |
| `…/phone-dial-3up-compare.mp4` | 1464×850 / 148 f / BGM / ~2.2 MB | 三版并排 |
| `…/stills/{a,b,c}-*.png` | 8 个时刻/版 | 看板与逐帧抽检 |
| `…/contact/phone-dial-board.png` | 1974×~1450 | 三版 × 8 格 |
| `…/timing.json` | — | 六个音头/帧号 |
| `…/MANIFEST.json` | — | sha256 / ffprobe |

## 6. 要发起人定的

1. **选哪一版**：A 最贴参考图；B 最“片子”；C 最 TUI。也可以混（例如 A 的机身 +
   C 的 TUI 屏）。
2. **收尾**：现在三版都在 4.70–4.90 s 溶解回 pose-04，保住 4.94→seg2 的接续。
   如果希望手机一直留到 4.93、在 4.94 硬切回角色，用 `--no-reveal` 重出。
3. **P3 的号码对不上**：`tools/shot1/seg1-tui-prism.py` 现在的 modem 头是
   `ATDT 555-0117 / CONNECT 56000`。**2026-11-21 已改成 `ATDT 316651`**（v0.0.2 重录时）。
4. **是否作为 v0.0.2 的 seg1 输入**：本候选只做窗口内容，没有重录 base；真正落地
   按 [2K-RERECORD-2026-11-21.md](2K-RERECORD-2026-11-21.md) 在 eDP-2 上录
   2560×1440，手机片重出 800×1350。
5. **手机是否要裁得更干净**：现在保留了参考图的上下晶体盖（左侧大晶体像一片翼），
   这是“翻转+裁切”后的自然轮廓；如果要只留中间机身，需要再裁一刀并重画边缘。

## 7. 已知边界

- BGM 里的六组音不是标准 DTMF 双频，频谱是音乐化的两组峰；本动画按“第几次短音 =
  第几位数字”对，不声称是真实电话信令。
- 1.584 s 的第一组音与 1.55 s 前的 boot 间隔很短；如果觉得第一下太赶，可以把
  boot 压到 0.75 s（改 `render_*` 的 `t/0.90`），但会牺牲装配的可读性。
- 三个 mp4 是 **窗口内容**，没有做 0.65 alpha / 圆角 / 玻璃模糊；这些在 `seg1.py`
  的 foot 窗里做。`phone-dial-glass-preview.png` 只是 2.60 s 的近似预览。
- 本版没有新增音效；按键声就在 BGM 里。若要“按键 click / DTMF beep”另做 SFX，
  那是 #40 音频管线的事，不在这条里。
- 参考图是发起人提供的截图，原始出处待补；只作内部参考与派生重绘。资产台账
  记为 S-021，`public` 未判定，不新增发布闸门。
