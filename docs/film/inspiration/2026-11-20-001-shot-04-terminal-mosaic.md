---
id: 2026-11-20-001-shot-04-terminal-mosaic
shot: 4
segment: seg2–seg3
title: 第四段：终端先拼成她，再换成她的壁纸
captured: 2026-11-20T12:26+08:00
source: 截图+文字
status: distilled
related: ["docs/film/shots/shot-04/CONCEPT-2026-11-20.md"]
---

## 原始材料

![截图 1](../assets/2026-11-20-001-shot-04-terminal-mosaic/001.jpg)

![截图 2](../assets/2026-11-20-001-shot-04-terminal-mosaic/002.png)

![截图 3](../assets/2026-11-20-001-shot-04-terminal-mosaic/003.png)

## 原话

画面的 story telling 承接 shot3 结尾，需要一个镜头从 warning 范红转向正常桌面颜色的理由；承接当前场景，我想做一个多开终端的效果，就是 Elyms 很着急在桌面乱叠终端，这些终端以不同大小、分辨率、特效、动画、或者不同形式的 ASCII 或者字符块，总之是一种气急败坏的感觉；打开非常多的终端像中电脑病毒一样、然后都在说“你不许看她！”。

然后这些堆叠铺开的终端以组合的渲染的方式，一起拼接出渲染的 pose-01-talk 动画；我这么说可能不太好理解？就是画布铺满桌面堆叠，一个窗口可能渲染袖子和手臂，一个渲染侧脸；所有堆叠的终端呈现的最终渲染效果就是渲染出来完整的 pose-01-talk 这样，这是我设想的第二个场景，而且也正好是画面恢复员色彩的合理理由；前面气急败坏，后面 Elyms 为了让用户只看她，让满屏幕的终端堆叠铺开都是她！然后顺势恢复原彩的显示效果。

然后下一个场景是 Elyms 收敛这些终端的显示内容，全部拿去“表演”成搜索当前 OS 系统的壁纸替换逻辑，以及尝试合成有关她自己的壁纸；然后顺势引出 Omarchy 的【super + ctrl + shift + space】的主题切换设计，然后切换成她自己做好的壁纸（当然这一切都是表演出来的，实际上我已经为 Elyms 做好了壁纸）这样她切换了自己的壁纸然后就开心了，就顺势继续视频的 story telling flow。

## 场景构想

> 由 agent 蒸馏：具体到镜头 / 动作 / 节奏 / 窗口。发起人可以改。

**seg2（45.30–50.84）**：终端不是随机内容，全是同一帧 `pose-01-talk` 的 crop。
脸、头发、袖子、领口、两侧镜像各占一个窗口；先乱飞、错位、过冲，再一块块吸回
wallpaper 上的正确位置。`ACCESS DENIED // 你不许看她！` 压住胸口，最后被推开；
9.23 全部同步，整张画开始说话。

**seg3（50.84–56.38）**：终端收敛成壁纸搜索/合成日志（`grep -R wallpaper
~/.config/omarchy`、`ls themes`、`magick compose`），拼图缝收成一张干净的
1920×1080 她的壁纸；按 `SUPER + CTRL + SHIFT + SPACE` 打开 Omarchy 主题
picker，选 `elyms`，换成她准备好的壁纸；小 Elyms 开心卡收尾。

完整逐拍、拍点与 Omarchy 事实：`docs/film/shots/shot-04/CONCEPT-2026-11-20.md`。

## 段轴影响（待确认）

- unit：`pose-01-talk`（160×180 / 180 帧 / 30 fps）；开心用 `pose-05-boil`
- hold / loop：seg2 末尾 9.231 同步后 loop 到 seg3；seg3 换完壁纸 hold 到段尾
- hyprland：代码渲染的 1920×1080；中央 960×1080 完整 pose + 两侧 480 px 镜像；26 窗
- deliver：壁纸切换完成 + 开心卡；下一段硬切或从桌面继续

## 待确认

- [ ] 2 / 3 / 3 还是 2 / 4 / 2？
- [ ] 第一块终端放整张脸还是眼睛/侧脸？
- [ ] 正式 `elyms` 壁纸文件/主题目录在哪？
- [ ] seg3 收尾是小卡开心还是整屏 pose-05-boil？
- [ ] `你不许看她！` 要不要出声？

## 分流记录

- 2026-11-20：`raw` 建档（截图 3 张）。
- 2026-11-20：蒸馏为三段概念稿 `docs/film/shots/shot-04/CONCEPT-2026-11-20.md`；状态 `distilled`。
