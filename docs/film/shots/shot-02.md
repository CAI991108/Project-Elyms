# Shot 2 · 段 2

> **2026-11-30 clean start**：旧 commit/tag 已删；`assets/shot2` 只留 MANIFEST + contact，preview/stills 外置（[ASSETS-EXTERNAL](../../ASSETS-EXTERNAL.md)）。


> **v0.0.1 定稿（2026-11-19）**：voice+BGM 与 BGM-only 两版为 base；
> 索引 [assets/shot2](../../../assets/shot2/README.md)；tag `shot2-v0.0.1`。
>
> **v0.0.2 2K（2026-11-21）**：**2560×1440 / 30 fps / 208 f**，4/3 等比重出；
> 起幅 = shot1 v0.0.2 尾帧；base = voice + silent（无 BGM），BGM 只出 preview；
> 索引 [assets/shot2/v0.0.2-1440p](../../../assets/shot2/v0.0.2-1440p/)；
> tag `shot2-v0.0.2`；**2026-11-21 定稿收工**。确认单
> [2K-RERECORD-2026-11-21.md](../../shot2/2K-RERECORD-2026-11-21.md)；
> 过程物收纳在 `work/shot2/archive/2026-11-21-2k-final/`。

> 段表事实来自 [010-film.md](../../spec/010-film.md)（2026-11-16 定稿）。段轴与场景画布由发起人定。

| 事实 | 值 |
| --- | --- |
| index | 2 |
| t0 → t1 | 0:19.45 → 0:26.38 |
| dur | 6.93 s |
| 电平 | 0.67 |
| onset 密度 | 0.15 |
| 低频比 | 0.24 |
| 质心 | 2067 Hz |

## ⚠️ 开工前先看这条（2026-11-17 发起人定）

**第 2 段是「第二次取样」，拍完要做一次合并，不是复制 `seg2.py` 改一改。**

- 判据：**如果第 2 段需要改 `tools/shot1/seg2.py` 超过 20 行，就该抽公共层了** ——
  说明改动落在「流水线」而不是「这一段的内容」。
- 现在只有 1 个完成样本（shot1），正是抽象最便宜的时机；等有 18 个克隆再抽，代价线性增长。
- 分界线已经看得见：`monitor_geometry` / `scene_geometry` / `foot_common` / `wait_until` /
  `record` / `probe` / `wait_first_frame` / `run_ffmpeg` 这 8 个函数在两个 host 里是**两份拷贝**，
  属于流水线；`panes` 与 `choreography`（开哪几个窗、什么时候移、切什么）才是每段独有的内容。
- 拍完第 2 段后回来看一眼：`tools/shot1/` 是不是该出现一个 `pipeline.py`。

## 段轴（v0.0.1，2026-11-19 定稿）

| 字段 | 值 |
| --- | --- |
| section | first-contact / verse 前段 |
| unit | `shot0-2026-11-13` 的 `pose-04-talk` + `pose-06-talk`（180 帧循环） |
| hold / loop | 角色 talk 循环；hello 字 2.95 s 锁定；结尾 6.10 s toast |
| hyprland | 不适用：这一段走离线逐帧合成，不是 foot 实拍 |
| deliver | 6.93 s 尾帧停在 chatbox；26.38 硬切下一段 |

## 场景画布（v0.0.1，2026-11-19 定稿）

**起幅**：`shot1-full-1080p-bgm.mp4` 最后一帧，逐像素继承。
**清场**：旧 VOICE / AUDIO / RENDER 三块 pane 被暗色 slab 自上而下覆盖；
`elyms@prism:~$ clear --all` HUD 在中央打出。
**角色**：0.25–0.65 s 从画面左侧滑到右侧（614×1037 → 600×1012 浮在右侧）；1.55–2.05 s 再平滑缩进 612×980 的 foot 面板，角色卡 510×860，四周留 50 px 左右 / 50–60 px 上下的空。
**聊天框**：builder 日志窗口从 680×380 长到全画布（box 8,8→1912,1072）；左 server rail + 264 px 频道栏
+ 912 px 对话流 + 20 px 间隔 + 612 px 内嵌 foot 面板（角色卡 510×860）。常见聊天组件都在：标题栏、搜索、频道、
DM、文件、置顶、消息气泡、时间戳、HOST 徽章、reaction、read 回执、输入框、SEND、
附件/表情、在线状态、波形、CAPTURE 捕获框、CTA toast。
**hello hello**：2.05 s 起在消息卡里从乱码逐字锁定；2.28 s 语音 `hello hello` 进入；2.70–2.94 白闪 + 色差；
2.95 s 完全可读，下面是占位的 `hello_hello.wav` 播放器/波形/transcript。
**打招呼**：3.35 s 切 pose-04；第一条气泡从乱码锁成 `镜头对面的人，你好呀。`；
3.36 s 问候语音进入；5.72 s 第二条气泡 `你叫什么名字？`；5.96 s `first contact established` toast。
**收尾**：6.9 s 角色 foot 面板内轻微 push-in，画面停在聊天框。红绿黄窗口按钮在整体右上角（foot 面板上方）淡入。

布局（设计 1920×1080 → v0.0.2 2560×1440 ×4/3）：

```text
[ server rail 68 ][ sidebar 264 ][ thread 912 ][ gap 20 ][ char foot 612 ]
box 8,8 → 1912,1072                 → 2539×1419 @ (11,11)
char panel 1272,64 → 1884,1044      → 816×1307 @ (1696,85)
char image 1323,120 → 1833,980      → 680×1147 @ (1764,160)
char start 614×1037 @ (19,11)       → 800×1350 @ (56,33)
```

成形预算：0.72 → 3.20 s = 2.48 s ≤ 2.5 s。
当前产物（本地，不进 git）：
`work/shot2/renders/shot2-first-contact-1440p-voice.mp4`（base）+
`-silent.mp4` + `-bgm-preview.mp4`；v0.0.1 的 1080p 版本保留。
实现与调整入口：[docs/shot2/README.md](../../shot2/README.md) · `tools/shot2/`。

## 灵感索引

（暂无 —— 用 `python tools/film/new_inspiration.py --shot 2 ...` 追加）

## 执行

- **窗口审阅（2026-11-21）**：[WINDOW-REVIEW-2026-11-21.md](../../shot2/WINDOW-REVIEW-2026-11-21.md)：
  6 个状态 / 16 个窗口区域的逐窗审阅包；生成器 `tools/shot2/make_window_review.py`。
- **2026-11-21 决策**：S0 ✅；P0-1 b；**整段 shot2 2K**；base = silent + voice，
  BGM 只出 preview；B–G 默认见审阅包 §0.5。
- **2K 开工前确认单**：[2K-RERECORD-2026-11-21.md](../../shot2/2K-RERECORD-2026-11-21.md)
  （已拍板、已执行）。eDP-2 是 2560×1600，shot1 2K 是 2560×1440；shot2 是离线
  Pillow 合成，不是实机录屏。4/3 / 2560×1440 / P2-6 保留。
- 执行票：v0.0.1 [#39](https://github.com/CAI991108/Project-Elyms/issues/39)；
  v0.0.2 2K [#41](https://github.com/CAI991108/Project-Elyms/issues/41)。
  上游 #9 时间轴与转场仍待做；#38 是 Shot 1 场景票（已关），不是 Shot 2 的前置。
- 资产：`assets/bundles/shot0-2026-11-13`（契约 v3，19 单元）。
- v0.0.1（2026-11-19）：`tools/shot2/` 离线逐帧合成；产物在 `work/shot2/renders/`；
  索引 `assets/shot2/MANIFEST.json`（`make_index.py --check` 通过）；tag `shot2-v0.0.1`。
  两个 base：`shot2-first-contact-1080p-voice-bgm.mp4` + `shot2-first-contact-1080p-bgm.mp4`。
  预 v0.0.1 过程物在 `work/shot2/archive/2026-11-19-pre-v0.0.1/`。
- **第二次取样**：本段没有改 `tools/shot1/seg2.py`，因此不触发「>20 行」的抽取判据；
  结论是**不抽** `pipeline.py`：shot1 保留实拍 host，shot2 保留离线管线，两条生产路径各自成立。
  执行票 #39 收口（2026-11-19）。
- **v0.0.2 2K 收工（2026-11-21 17:50）**：tag `shot2-v0.0.2`；#41 已关；
  canonical 在 `work/shot2/renders/`；审阅包/测试帧在
  `work/shot2/archive/2026-11-21-2k-final/`。下一步 Shot 3（新对话）。
