---
id: 2026-11-20-002-shot-04-friendship-burst
shot: 4
segment: seg3 / 54.4–56.38
title: 第四段结尾：开心终端雨 / 我们做朋友吧
captured: 2026-11-20T12:37+08:00
source: 截图+文字
status: distilled
related: ["docs/film/shots/shot-04/CONCEPT-2026-11-20.md"]
---

## 原始材料

![截图 1](../assets/2026-11-20-002-shot-04-friendship-burst/001.png)

![截图 2](../assets/2026-11-20-002-shot-04-friendship-burst/002.png)

![截图 3](../assets/2026-11-20-002-shot-04-friendship-burst/003.jpg)

## 原话

最后我希望 shot4 最终部分，大概 55s-56s 部分有一段很密集的音频点，我打算就在这 2s 内出一套很密集的视觉效果动画；内容就是 Elyms 很开心的重新打开很多的终端，然后尝试说我们做朋友啊、跟用户一起很开心啊等等。简单说就是复刻我附件给你的视频效果，你可以参考一下视频里的内容，这就是我说的多终端铺开堆叠的一个效果，这种动画和布局可以贯穿整个 shot4 始终。

这就是整个 storytelling 的内容，回到一个开心的故事线，然后引出“我们做朋友”最后密集的动画效果呈现，我觉得我附加的视频中的关于这样密集的窗口动画非常有意思，堆叠渲染、然后密集的窗口打开刚好卡点 bgm 音频最后 55s-56s 那两秒的听觉效果。

## 场景构想

> 由 agent 蒸馏：具体到镜头 / 动作 / 节奏 / 窗口。发起人可以改。

最后 1.98 s（54.40–56.38，已定）是「开心终端雨」：窗口按 54.60–55.98 s 的音频点
连续弹开，背景是一张压暗的 happy Elyms。窗口 chrome **pastel Win95 + Catppuccin
暗色终端都保留**（已定），但 **pastel 少而大、Catppuccin 多而密**；
**整屏抖动、RGB split、淡闪恢复**（窗口自身不晃），靠大窗 + 堆叠纸 + 阴影/描边/
glow 做深度。**已选 B**，角色 render 改 `pose-06-talk`，左侧大肖像逐帧讲，
头像/图标 head-and-shoulders 裁切 `(5,0,135,158)`，pastel 对话框文字/按钮按窗口比例放大，按钮文案
`[ 好 ！]` / `[ 好呀 ]`。见 `docs/film/shots/shot-04/BURST-VARIANTS-2026-11-20.md`。中央最大的是
`我们做朋友吧！！！ / 一起玩，好不好？`，右下 `你愿意吗？`，右侧大字 `朋友`，
左下终端把 `你不许看她！` 改成 `我们一起玩吧！`。窗口用 0.94→1.0 的
scale/fade 落位，之后不动；整屏在 9 个音频点抖 4–7 px，4 拍 RGB split，2 拍淡粉闪；
最后 0.3 s hold。

参考录屏的语法是「旧式方角窗口 + 像素字 + 大头像 + 连续弹开 + 重叠」，只借布局
与动画，不借素材。`omarchy-theme-set elyms` 同时换壁纸和窗口 chrome，所以最后 2 s
的 pastel / Win95 式窗口是她的主题，不是突然换画风。**2026-11-20 第二轮恢复了
整屏抖动 / RGB split / 淡闪**；窗口自身不再乱晃。

## 段轴影响（待确认）

- unit：最后 2 s 统一 `pose-06-talk`（背景/头像/对话框图标）
- hold / loop：最后 0.3 s hold；下一段从朋友线继续
- 已定：54.40–56.38 / 两套 chrome / 台词顺序先保持 / 不加语音
- 全量决策：`docs/film/shots/shot-04/DECISIONS-2026-11-20.md`
- hyprland：代码渲染；A 26 / B 30 / C 23 窗；背景 1920×1080 happy 脸
- deliver：`我们做朋友吧` 落位后 hold，交给下一段

## 待确认

- [x] 54.40–56.38（1.98 s）——已定
- [x] pastel + Catppuccin 混排——已定
- [x] 台词顺序先保持；不加语音——已定
- [x] 整屏抖动 / RGB split / 淡闪恢复——已定
- [x] 已选 B；角色改 `pose-06-talk`；pastel 文字/按钮放大——已定
- [ ] 正式 `elyms` 壁纸文件（下一轮给）

## 分流记录

- 2026-11-20：`raw` 建档（截图 3 张）。
- 2026-11-20：蒸馏为最后 2 s 终端雨；状态 `distilled`；概念稿
  `docs/film/shots/shot-04/CONCEPT-2026-11-20.md` §6.4。
