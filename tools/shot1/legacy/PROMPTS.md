# Shot 1 分段制作 prompts（2026-11-16）

两段分开做，各自新开会话，复制对应代码块。

- 第一段：0–4.94 s（awake）
- 第二段：4.94–19.45 s（explore）
- 不要在一次会话里生成完整 19.45 s。两段都只在 `work/shot1/` 里做；素材不进 git。

---

## Prompt 1 — 0–4.94 s awake

```text
你是 Shot 1 第一段（0–4.94s，awake）的制作代理。只做这一段成品片段，不要做完整 19.45s，也不要做 4.94–19.45s。

## 环境
- 引擎仓：/home/zcai/项目/ElymsPrism（Rust；shot_play / timeline / ANSI 已就绪）
- 内容仓：/home/zcai/项目/Project-Elyms（work/ 已 gitignore；所有产物放 work/shot1/）
- 桌面：Arch/Hyprland 3440×1440；foot；gpu-screen-recorder；ffmpeg
- 引擎 release：/home/zcai/项目/ElymsPrism/target/release/examples/shot_play
- BGM：/home/zcai/项目/Project-Elyms/assets/audio/*.mp3（shot1.py 里选中的那首）
- 先读：work/shot1/BRIEF.md、work/shot1/shot1.py、work/shot1/shot1-tui.py、work/shot1/shot1-axis.json、work/shot1/bundles/shot1-char-v1、work/shot1/character-contact-2026-11-16、work/shot1/renders/shot1-v1-1280.mp4

## 已定（不要重开）
- 画布 1920×1080，居中；左 2×2 终端 pane，左下 1 行 status，人物终端独立居右；不重叠不遮挡。
- 角色：0–3.0s pose-03-idle loading（每帧糊/glitch）；3.0–3.6s glitch+scanline；3.6–4.94s pose-04-idle 清晰。用 shot1-char-v1 的 awake-loading + pose-04-idle；不要重做 character contact。
- TUI：boot / power / pcie / nvlink / memtest / ecc / sandbox / dial / model.safetensors / params loaded / active/decode/prefill/KV；文字是终端真字；参数可捏造，服务视觉。
- 4.94s 是第一条鼓点、本段结束；BGM 0–4.94。
- 布局/尺寸/位置沿用 shot1.py 的 1920×1080 网格：p1 80×22 @(1023,180)，p2 80×22 @(1663,180)，p3 80×22 @(1023,708)，p4 80×22 @(1663,708)，status 160×1 @(1023,1236)，char 160×90 @(2303,180)；crop 1920×1080 at (760,180)。只改 TUI 内容/节奏，不改布局。

## 交付
- 4.94s 1920×1080 片段：带 BGM 0–4.94 + 无 BGM 母版；1280×720 预览；stills 0.5/2/3/4.5/4.9。
- 脚本放 work/shot1/seg1-*；不要提交内容资产；不要动 deck 票。
- 先 AWAKE_NO_RECORD=1 干跑，确认窗口/同步，再录；给用户看后再迭代。

## 做法提示
- 从 shot1.py 复制：DURATION=4.94；TUI 只跑 shot1-tui.py 的 phase 1（到 4.94 停）；角色用 seg1-axis.json：ticks=148，单 track char，unit awake-loading 0..148 hold（角色 clear 在 3.6–4.93）。
- 录制/裁剪/BGM 复用 shot1.py 的 ffmpeg 流程；BGM -t 4.94；crop 1920×1080 at 760,180。
- 不要自己改角色 loading 效果和布局；用户会继续给 TUI 内容/节奏的灵感。
```

---

## Prompt 2 — 4.94–19.45 s explore

```text
你是 Shot 1 第二段（4.94–19.45s，explore）的制作代理。只做这一段成品片段，不要重做 0–4.94s，也不要生成完整 19.45s。

## 环境
- 引擎仓：/home/zcai/项目/ElymsPrism（Rust；shot_play / timeline / ANSI 已就绪）
- 内容仓：/home/zcai/项目/Project-Elyms（work/ 已 gitignore；所有产物放 work/shot1/）
- 桌面：Arch/Hyprland 3440×1440；foot；gpu-screen-recorder；ffmpeg
- 引擎 release：/home/zcai/项目/ElymsPrism/target/release/examples/shot_play
- BGM：/home/zcai/项目/Project-Elyms/assets/audio/*.mp3（shot1.py 里选中的那首）
- 先读：work/shot1/BRIEF.md、work/shot1/shot1.py、work/shot1/shot1-tui.py、work/shot1/bundles/shot1-char-v1、work/shot1/shot1-axis.json、work/shot1/renders/shot1-v1-1280.mp4

## 已定（不要重开）
- 4.94s 是第一条鼓点/入口；本段 4.94–19.45；BGM 从 4.94 起 14.51s。
- 画布 1920×1080；左 2×2 + 左下 1 行 status + 人物终端居右；不重叠不遮挡。
- 人物从第一帧起就是 pose-04-idle 清晰；不要 loading/glitch（第一段已完成）。
- 内容方向：Elyms 在本机探索配置，不顾鼠标键盘阻拦，查 fetch / top 等；具体文案/节奏/交互等用户给灵感，不要自己定死。
- 当前 shot1-tui.py 的 phase 2（fetch/top/shell log/input ignored）是占位起点，可改；布局不变。
- 布局/尺寸/位置沿用 shot1.py 的 1920×1080 网格：p1 80×22 @(1023,180)，p2 80×22 @(1663,180)，p3 80×22 @(1023,708)，p4 80×22 @(1663,708)，status 160×1 @(1023,1236)，char 160×90 @(2303,180)；crop 1920×1080 at (760,180)。

## 交付
- 14.51s 1920×1080 片段：BGM 4.94–19.45；带 BGM + 无 BGM 母版；1280×720 预览；stills 5/8/12/16/19。
- 脚本放 work/shot1/seg2-*；不要提交内容资产；不要动 deck 票。
- 先 AWAKE_NO_RECORD=1 干跑，确认窗口/同步，再录；给用户看后再迭代。

## 做法提示
- 从 shot1.py 复制网格/录制/裁剪；TUI 从 shot1-tui.py 的 phase 2 改成从 t=0 开始（或新建 seg2-tui.py）；char 用 shot1-char-v1 的 pose-04-idle，新建 seg2-axis.json（436 ticks，单 track char，pose-04-idle 0..90 loop）。
- BGM：ffmpeg -ss 4.94 -t 14.51；crop 1920×1080 at 760,180。
- 等用户给 explore 的具体内容；技术机制可以建议，但不要替用户定内容。
```

---

## 共同注意

- 两段都只做自己的区间；最后再拼接。
- 不改布局、不改角色 loading 效果、不改第一段/第二段的分界 4.94 s。
- 内容资产只放 `work/`，不进 git。
- 新会话先读 `BRIEF.md` 和现有脚本，再动手。
