# Shot 0 — 原生透明 take 记录（2026-11-12 19:16，engine 910124c 后）

## 方向

角色在 foot 终端框里，保留默认半透明 + Hyprland 模糊；不做后期抠像。
cutout 键色 #FF00FF 在播放前映射成终端背景 #1E1E2E；foot alpha-mode=matching
让背景格参与默认透明/模糊，角色格不透明。

## 用了什么

- cutout 源：clip-01-cutout-2026-11-11，unit 0（160×90 / 30fps）
- 预处理：bundles/clip-01-cutout-termbg（make_termbg_bundle.py）
- 角色：foot size 7，默认 pad 14，alpha-mode=matching
  - 内容 800×1260；窗口 828×1288；位置 (80,26)
  - 默认终端边框/阴影；no_focus
- 终端 A：160×26，字号 12，位置 (950,26)
- 终端 B：160×26，字号 12，位置 (950,700)
- 屏幕：DP-1 3440×1440，scale 1，bar 26 px
- 布局：scrolling，Shot 0 窗口运行时 float，不改全局

## 产物

- 原始录屏：~/视频/screenrecording-2026-11-12_19-16-09.mp4
  - 3440×1440，60fps，21.6s
  - 旧的 19:10 take 有半块字符黑条，已替换
- 原生预览：renders/shot0-native.mp4（16s，1720×720，无后期 key）
- 预览帧：renders/shot0-native-frame.png

## 这次发现

1. 黑条根因不是 raw asset：ANSI adapter 对所有 cell 都发 U+2580；均匀背景格的
   fg 仍是实色 ink，foot 的 alpha 只作用于 bg，于是出现一条条。engine 910124c
   改成 uniform cell 发空格；raw cutout 不用改。
2. foot 背景键色映射成主题背景 #1E1E2E；否则洋红底。
3. 只加 alpha-mode=matching，不要改 alpha；默认 0.65 + blur 才是要的效果。
4. 角色窗口保留默认边框/阴影，不要 border_size=0/no_shadow。
5. 终端字号 12 / 26 行比默认 10 更可读，同时保持默认透明。
6. 鼠标移到角落后再录；hl.dsp.cursor.move_to_corner() 可用。
7. 当前壁纸很亮，终端文字对比度一般；如果不够，优先换暗一点的壁纸。

## 下一步

- 看这一版是否满足“角色在终端框里、默认透明/模糊、无后期抠像”。
- 如果满意，再录正式 take + 中文配音/字幕。
- 不满意就调：角色位置/字号/窗口格数、终端字号/尺寸、壁纸。
- Shot 0 稳定后做 #11 shot playback。
