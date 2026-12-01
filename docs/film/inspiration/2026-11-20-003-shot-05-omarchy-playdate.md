---
id: 2026-11-20-003-shot-05-omarchy-playdate
shot: 5
segment: 全段 56.38–71.61
title: 第五段：街角演出 / 截图日记——和用户一起逛 Omarchy
captured: 2026-11-20T18:15+08:00
source: 文字
status: distilled
related: ["docs/film/shots/shot-05/CONCEPT-2026-11-20.md"]
---

## 原始材料

（纯文字，无截图）

## 原话

我在构思 shot5 的场景内容，0:56.38-1:11.61 一共 15.23 的场景内容要填的，我从歌词的听感上觉得可以拆成四段歌词，然后两段歌词一个完整的段落场景，这样就做两个 seg1 和 seg2 即可，请根据听感帮我拆分好对应的 seg1 和 seg2 的对应段落长度时间戳。

然后本次画布的两个场景，我是打算让 Elyms 表演和用户交互探索 omarchy 相关的内容？我现在还在 brainstorm 的一个过程，我觉得是两个参考：一个是你去找 omarchy 的 manual，看看有什么有意思的特色的功能场景可以表演交互的，然后还有可能就是 /home/zcai/文档/deepseek-harness/default-workspace 我这里的本地文件记录了一些我本机使用 omarchy 曾经的一些修改记录，看看有没有什么灵感。

总之 shot5 的场景就是 Elyms 表演着和用户的交互然后探索 omarchy 中有意思的 feature，请你也帮我想想灵感。

## 场景构想

> 由 agent 蒸馏：具体到镜头 / 动作 / 节奏 / 窗口。发起人可以改。
> 完整稿见 [docs/film/shots/shot-05/CONCEPT-2026-11-20.md](../shots/shot-05/CONCEPT-2026-11-20.md)；
> 可拍版 / c2 pose 分配 / 预览见 [docs/film/shots/shot-05/STORYBOARD-2026-11-20.md](../shots/shot-05/STORYBOARD-2026-11-20.md)。

**时间拆分（按本机 mp3 的 130 BPM 拍点 + 人声气口）**

| # | 歌词 | 起 | 止 | 拍 | 帧 |
| --- | --- | --- | --- | --- | --- |
| 1 | We took some pictures by the corner store | 56.380 | 60.070 | 8 | 0–110 |
| 2 | You said "Don't post that, oh I look so bored" | 60.070 | 63.762 | 8 | 111–221 |
| 3 | I will keep it anyway, keep it anyway | 63.762 | 67.455 | 8 | 222–331 |
| 4 | Cause I like having you, having you around | 67.455 | 71.147 | 8 | 332–442 |
| — | 气口 / 下一句引子 | 71.147 | 71.610 | 1 | 443–456 |

- **seg1 = 前两句**：56.380–63.762，7.382 s / 16 拍 / 222 帧。
- **seg2 = 后两句 + 1 拍尾**：63.762–71.610，7.848 s / 17 拍 / 235 帧。

**推荐概念：《街角演出 / 截图日记》**

Elyms 把 Omarchy 功能当街角小把戏表演，用户拿「相机」（截图）拍她；先拍到一张她
出糗的抓拍，再把它留成桌面的一部分。

- seg1「拍」：接 shot4 最后一帧，0.3 s 点 `[ 好呀 ]` + 窗口收束，露出 Elyms1 壁纸；
  7 张主题卡当摊位；她摆拍/搞怪；第三张抓拍到
  `c02-pose-08-idle` 的 3/4 侧、半睁眼；她扑向镜头说「别发那张！我看起来好无聊」；用户打开
  剪贴板历史（`Super+Ctrl+V`）、标注她、OCR 抽出 `I look so bored`；最后点
  「保存」而不是「删除」。
- seg2「留」：坏照片被钉在 Elyms1 桌面上；`omarchy transcode ascii` 把她变成字符；
  设为屏保（`I USE ELYMS BTW`）、照片墙叠在 Elyms1 壁纸上、顶栏长出 Elyms 小部件；
  seg2 左侧 live cam 全程 `c02-pose-02-real` 讲话；
  她小声说「……嗯，我也喜欢有你在这里」；最后一张「我们」的自拍，hold 到段尾。

## 段轴影响（待确认）

- unit：`c02-pose-01-idle` / `-02-real`（seg2 live cam 全程）/ `-04-real` / `-05-real` /
  `-06-idle` / `-07-idle` / `-08-idle` / `-09-idle`；窗口 mock 沿用 shot4 的 glass/chrome。
- hold / loop：四句各 8 拍，第四句后 1 拍气口；seg1 222 帧、seg2 235 帧；
  段尾 0.46 s hold。
- hyprland：先 mock 桌面夜市（窗口摊位 + 顶栏灯串 + 拍立得）；真 Omasnap /
  剪贴板 / 屏保录屏后补。
- deliver：接 shot4 之后的干净桌面（Elyms1 壁纸；friendship 窗口雨已收束）→ 拍/留两段 → 干净拼贴桌面 + 顶栏小部件，
  硬切给 shot6。

## 待确认

- [ ] S1 四句拆分：56.380 / 60.070 / 63.762 / 67.455 / 71.147（建议接受）。
- [ ] S2 seg1/seg2 切点：63.762（拍点，建议）/ 63.90（气口）。
- [ ] S3 主概念：《截图日记》（建议）/《听写二重唱》/《窗口乐团》/《屏保魔术》。
- [ ] S4 seg1 开场：点 shot4 留下的 `好呀` 按钮 → 窗口收束 → 夜市（建议）/ 直接硬切蒙太奇。
- [ ] S5 抓拍 pose：`c02-pose-08-idle`（建议）/ `c02-pose-07-idle` / 别的。
- [ ] S6 seg2「留」的层次：屏保 + 壁纸 + 顶栏小部件（建议）；系统快照当彩蛋。
- [ ] S7 结尾台词：`……嗯，我也喜欢有你在这里。`（建议）/ 不说。
- [ ] S8 voxtype 彩蛋：不要（建议）/ 要。
- [ ] S9 真录屏 vs mock：先 mock（建议）/ 直接真录。
- [ ] S10 壁纸：另做「今天」的拼贴（建议）/ 用现成 `elyms`。

## 预览（2026-11-20 v0）

- v0.0.1 base + BGM + SFX：
  `work/shot5/base/v0.0.1/shot5-v0.0.1-1080p-bgm.mp4`（主）
- 720p preview：`work/shot5/preview/shot5-v0.0.1-720p-preview.mp4`
- GIF：`work/shot5/preview/shot5-preview.gif`
- contact：`work/shot5/contact/shot5-contact.jpg`
- film shot1–5：`work/film/renders/elyms-shot1-5-1080p-voice-bgm.mp4`
- 代码：`tools/shot5/prototype_shot5.py`

## 分流记录

- 2026-11-20：`raw` 建档（纯文字）。
- 2026-11-20：蒸馏出四句/两段的时间拆分 + 《街角演出 / 截图日记》推荐概念；
  状态 `distilled`。完整稿见 [docs/film/shots/shot-05/CONCEPT-2026-11-20.md](../shots/shot-05/CONCEPT-2026-11-20.md)。
- 2026-11-20：发起人确认走《街角演出 / 截图日记》，要求尽量使用 c2 pose；出 v0 预览
  （MP4/GIF/contact），可拍版进 [STORYBOARD-2026-11-20.md](../shots/shot-05/STORYBOARD-2026-11-20.md)。
