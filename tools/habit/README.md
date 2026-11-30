# habit —— 视频段 → 离散关键姿态 → 契约单元

Z 链的第一段：把一段视频拆成**离散状态**，装进 ElymsPrism 的契约 v2。
不是视频管线：不抽连续帧、不做插值、不装视频模型、不装 rembg。

```
python tools/habit/habit.py shots --src <视频> --start 28.2 --end 37.3 --out work/habit/shots.json
python tools/habit/habit.py build \
    --spec tools/habit/scenes/elyms-chatbox-2026-11-10.json \
    --spec tools/habit/scenes/elyms-chatbox-full-2026-11-10.json \
    --out work/habit/bundle --work work/habit/build
```

`--spec` 可以重复：一次 build 出一个 bundle、多个 unit（同一场景的不同取景 / 不同画幅）。
每个 scene 自己的动作表由 spec 里的 `table` 决定；一个 bundle 里 unit 按 slug 排序算整束摘要。

`build` 做七件事，每个 scene 一份：

1. 按 `segment` 切一段（libx264，独立文件，供后续复现）；
2. 跑一次 scdet，把切点写进 `work/<slug>/shots.json`（切点只作记录，取哪几帧由 `keys` 指定）；
3. 每帧：`-ss` 取一帧 → `crop` 取肖像区 → 缩到 `portrait` 尺寸；
4. 背景差分抠剪影（`mask: false` 时跳过，直接用裁窗真图）：按行取边缘色当背景，阈值 → 开运算 → 填洞 → 取最大连通块；
5. 把这一 scene 的所有剪影拼成一条 strip，`palettegen` 出一份**共享调色板**（按 spec，当前 23 色）；
6. 每帧量化到这份调色板，再交给 `chatbox.draw_frame` 画聊天窗（窗口、菜单、消息列、输入行、状态栏都是图元画的）；
7. 写 `bundle.json` + `units/<slug>/meta.json` + `units/<slug>/frames/*.ppm`。

产物在 `work/habit/`，不进 git。校验在引擎仓：

```
python ..\ElymsPrism\tools\check_bundle.py work/habit/bundle
```

## scene 规格

`tools/habit/scenes/*.json` 是**进 git** 的，因为单元要能重建。字段：

| 字段 | 含义 |
| --- | --- |
| slug | 契约单元名，`[a-z0-9-]` |
| scale | 整数倍布局：1 = 320 列（320×180 / 320×240 px），3 = 960 列（960×720 px） |
| grid | 字符格；列 = 320×scale，行 = 90×scale 或 120×scale |
| segment | 切段起止（秒，源视频时间） |
| crop | 肖像区在原片里的像素矩形 |
| portrait | 剪影缩到的像素尺寸（宽×高） |
| palette_colors | 共享调色板色数 |
| public | 三态；这里**从源素材来判**，不从「画得好不好」来判 |
| source | 路径、A/B/C 类、license、note；note 会进动作表 |
| table | 动作表 md 的输出路径（可省略） |
| mask | `true`（默认）走背景差分抠剪影；`false` 直接裁窗内真图，只做量化（肖像窗这种自带渐变的取景用 false） |
| mask_mode | `edge`（默认，按行取边缘色当背景）、`fit`（对边框环拟二次曲面算背景再灌水；抠成透明键时用这个，挡住渐变背景）、`bright`（亮度阈值 + 最大连通块 + 填洞；亮角色压在深色网格上时用，clip-02 手机窗）或 `cool`（亮度 + 冷色判定 + 最大连通块 + 填洞；浅蓝/白角色压在红/品红故障墙上时用，clip-04 故障场景） |
| mask_threshold | `bright` / `cool` 模式的亮度阈值（`max(R,G,B)`），默认 110；角色比背景亮多少决定它 |
| mask_pink | `bright` 模式下是否把粉紫色块当背景（默认 false）；clip-02 的粉色像素装饰用 true |
| mask_g_gap | `cool` 模式的绿通道容差：`G ≥ R − mask_g_gap` 才算前景，默认 40 |
| mask_b_gap | `cool` 模式的蓝通道容差：`B ≥ R − mask_b_gap` 才算前景，默认 20 |
| mask_erode | 抠完腐蚀几个像素，默认 0；缩放过的高频边缘用 1 去掉混色环 |
| mask_polygon | 可选；`[x,y]` 列表（肖像像素坐标），只给 `bright` 模式，限定角色区域，挡掉背景亮文字 / 图标 |
| mask_exclude | 可选；`[x,y,w,h]` 矩形列表，直接从掩膜里排除已知菜单图标 |
| background | 不填 = 按画幅铺底（不透明）；`key` = 背景写洋红 `#FF00FF` 当透明键，帧就是裁好的剪影（契约 v2 没有 alpha 通道） |
| sequence | `true` 时是序列单元：`keys` 上限从 8 放到 120，`fps` 照写，用于 30 fps 动画/循环 |
| keys | 每帧：`t`（源时间）、姿态/情境/动作/能量/进出场、消息列、光标 |

`public` 的判法见 `docs/habit/<日期>-<slug>.md` 的备注：量化不是重绘，
A/B 类素材的单元默认 `false`；`null` 只留给「口径还没定」的情况。

2026-11-10 的例外：发起人明确授权直接使用官方素材（权限由其负责与异环官方沟通），
所以 `elyms-chatbox-2026-11-10` / `elyms-chatbox-full-2026-11-10` 是 `public: true`，
`license` 仍写 `unlicensed`（书面许可待补）。见 `docs/spec/050-assets.md` S-005。

## 特殊背景：cutout_poly.py

`bright` 的阈值是全局的：clip-03 的存档菜单有亮文字和图标，会把它们一起抠进剪影。
`cutout_poly.py` 在进程内替换 `habit._mask_bright`，加 `mask_polygon` / `mask_exclude`，
再走同一 build / palette / 契约写入：

```
python tools/habit/cutout_poly.py \
  --spec tools/habit/scenes/elyms-clip03-portrait-cutout-anim-160x90-2026-11-11.json \
  --out assets/bundles/clip-03-cutout-2026-11-11 \
  --work work/habit/clip-03-cutout
```

只支持 `layout: portrait` + `mask_mode: bright`；多边形坐标是肖像像素，换画幅要重画。
本版 `mask_erode: 0`：腐蚀会削掉呆毛，所以保留原始硬边。

## 特殊背景：cutout_glitch.py

clip-05 的背景（手群 / 青色品红闪电 / 故障块）和她同亮度、同色系，`bright` / `cool` 都会把背景一起抠进来。
`cutout_glitch.py` 在进程内替换 `habit._mask_bright`，换一套两段式「亮 + 低饱和」matte：

1. `max(R,G,B) > mask_threshold`（默认 150）且 `max-min <= 110`；
2. 去小块 → 闭运算 1 px → 保留 ≥1500 px 的块（接回被故障条切断的躯干）；
3. 灌水填洞 → 裁 4 px 边框 → 去 40 px 以下碎点 → 再腐蚀 `mask_erode` px。

```
python tools/habit/cutout_glitch.py \
  --spec tools/habit/scenes/elyms-clip05-portrait-cutout-anim-160x90-2026-11-11.json \
  --out assets/bundles/clip-05-cutout-2026-11-11 \
  --work work/habit/clip-05-cutout
```

它仍是二值硬边剪影：贴着她手的故障玻璃碎片会留下，边缘会锯齿。要柔边得等契约 v3 alpha 或 matte 链。
只支持 `layout: portrait`；参数写在脚本顶部，换 clip 要重新调阈值。

## 确定性

同一份源、同一 ffmpeg、同一 scene 规格 → `bundle.json` 与全部帧逐字节相同。
`generated_at` 取**源文件 mtime**（UTC），不是运行时刻；多 scene 取最晚的那份。

## 还缺的

- 剪影靠「平滑背景 + 差分」，遇到花背景或人物与背景同色会漏；rembg 那条链没接（等发起人点头）。
- clip-03 的算法剪影仍有菜单「前」字 / 蓝线残留；发起人 2026-11-12 口径是「先算法，后续可用 rembg 替换」。
- 不是重绘：量化保留了源插画的形与色，默认 `public` 由源类别决定（本次经发起人明确授权为 `true`）。
- 没有音频、没有逐帧时长、没有变帧率。契约 v2 只有整段 `fps`，所以「每个姿态 hold 0.33 s」只能靠重复帧表达（见 `elyms-portrait-anim-160x90-2026-11-11`）；等 ElymsPrism v3 的逐帧时长再压。
- 聊天窗布局是手调的（320 列、固定标题/菜单高度）；换画幅要改 `chatbox.py`。
- 选帧还是人来点（`keys` 的 `t` 是手选的，工具不做自动选帧）。

## 相关

- 契约：ElymsPrism `docs/CONTRACT.md`
- 动作表：`docs/habit/2026-11-10-chatbox.md`（半身）、`...-full.md`（全身）、`...-hd.md`（高清）
- 2026-11-13 起，**Arch 只读 `assets/bundles/shot0-2026-11-13`**（由 `tools/shot0/to_bundle.py` 出）；
  这条管线产出的 13 个 bundle 已移出 git，落在 `work/retired/bundles/`，随时可按下面的命令重建。
- 素材三类：`assets/README.md`；台账：`docs/spec/050-assets.md`
- 约束：宪章 §2（离散习惯）、ADR-0001（入库闸门）
