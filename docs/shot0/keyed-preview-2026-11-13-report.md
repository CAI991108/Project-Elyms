# keyed-preview-2026-11-13 — 19-unit derived-mask acceptance

预览束：work/shot0/keyed-preview-2026-11-13（gitignored，未提交）。
源：assets/bundles/shot0-2026-11-13（19 单元 / 1,783 帧，transparency: none）。

## 方法

- 从每个单元的现有 bundle 帧反推一张二值剪影 mask；使用源 manifest 记录的 mask_mode / mask_tol / mask_threshold。
- 按 manifest 的 coverage 选择 0/1/2 px erode（在输出分辨率上）。
- mask 外的像素写成 #FF00FF，meta 写 transparency: {mode: key, color: #FF00FF}。
- 这是预览，不是正式导出；正式导出应使用源 rgba/ alpha。

## 校验

- Python checker 与 cargo run -- check 都通过：19 units / 1,783 frames / contract 3.0。
- 原帧里没有 #FF00FF 碰撞。
- 引擎 PTY 预览：透明区使用 SGR 49，没有键色上屏。

## 每单元 mask

| unit | grid | frames | mode | erode | coverage src | coverage derived |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| c02-pose-01-idle | 160x69 | 90 | bright | 0 | 0.3702 | 0.3578 |
| c02-pose-02-real | 160x69 | 23 | bright | 0 | 0.3708 | 0.3610 |
| c02-pose-04-real | 160x69 | 70 | bright | 0 | 0.4403 | 0.4360 |
| c02-pose-05-real | 160x69 | 28 | bright | 0 | 0.4321 | 0.4175 |
| c02-pose-06-idle | 160x97 | 90 | bright | 0 | 0.5483 | 0.5532 |
| c02-pose-07-idle | 160x97 | 90 | bright | 0 | 0.5497 | 0.5545 |
| c02-pose-08-idle | 160x72 | 90 | bright | 0 | 0.5152 | 0.5120 |
| c02-pose-09-idle | 160x54 | 90 | bright | 1 | 0.6187 | 0.6025 |
| pose-01 | 160x90 | 44 | fit | 1 | 0.5358 | 0.5368 |
| pose-01-idle | 160x90 | 90 | fit | 1 | 0.5358 | 0.5398 |
| pose-01-talk | 160x90 | 180 | fit | 1 | 0.5358 | 0.5398 |
| pose-02-idle | 160x90 | 90 | fit | 1 | 0.5244 | 0.5345 |
| pose-03-idle | 160x90 | 90 | fit | 1 | 0.4431 | 0.4400 |
| pose-04-idle | 160x90 | 90 | fit | 1 | 0.5017 | 0.5075 |
| pose-04-talk | 160x90 | 180 | fit | 1 | 0.5017 | 0.5071 |
| pose-05-boil | 160x90 | 88 | fit | 1 | 0.4370 | 0.4365 |
| pose-05-idle | 160x90 | 90 | fit | 1 | 0.4370 | 0.4413 |
| pose-06-idle | 160x90 | 90 | fit | 1 | 0.4892 | 0.4892 |
| pose-06-talk | 160x90 | 180 | fit | 1 | 0.4892 | 0.4888 |

## 视觉验收素材

截图是 foot -f monospace:size=8、原生 160 cell 宽；不是缩放后的示意图。

- renders/pose-06-talk-160x90.png — 160×90 清晰度样本
- renders/pose-01-talk-green-alpha1.png — 绿色终端背景，透明区跟随
- renders/pose-01-talk-green-alpha065.png — alpha 0.65 + blur，透明区跟随，角色本体不透明
- renders/pose-01-talk-alpha-compare.png — alpha 1.0 vs 0.65 并排对照
- renders/c02-pose-01-idle-160x69.png / renders/c02-pose-09-idle-160x54.png — bright-mask 单元，保留少量源 UI/背景（源 alpha 可能同样保留）
- renders/pose-03-idle-160x90.png — fit-mask 单元
- renders/all-19-checkerboard-contact-sheet.png — 19 单元棋盘背景总览

## 重录 take（派生 mask，供视觉验收）

- takes: renders/shot0-keyed-2026-11-13.mp4 — 10.0s / 1720x720 / 60fps / h264；take0 场景 + pose-01-talk，foot alpha-mode=matching，无后期 key。
- 取帧：renders/shot0-keyed-frame.png。
- 动图：renders/shot0-keyed-preview.gif（8s / 960x402）。
- 原始录屏：renders/shot0-keyed-raw2-2026-11-13.mp4（3440x1440 / 60fps / 20.9s，保留作回退）。

## real / talk montage take（无 idle）

- 成片：renders/shot0-reals-montage-2026-11-13.mp4 — 30.7s / 720x1058 / 30fps；8 段串接，带每段标签。
- 单元（按出现顺序）：c02-pose-02-real、c02-pose-04-real、c02-pose-05-real、pose-01、pose-01-talk、pose-04-talk、pose-05-boil、pose-06-talk。
- 排除全部 idle；保留 real / talk / boil（boil 不是 idle，是线条微颤动画）。
- c02 三段是 160x69，放在 160x90 的 foot 框里，底部会留出终端背景区；这是 content 本身的高度，不是裁切错误。
- 原始录屏：renders/shot0-reals-raw3-2026-11-13.mp4（3440x1440 / 60fps / 43.5s）。
- 播放脚本：work/shot0/play-reals-loop.sh；逐单元 keyed 束：work/shot0/keyed-reals-chunks-2026-11-13。
- 截图索引：renders/shot0-reals-contact-sheet.png。

## opaque grid take（非透明，原始背景，8 窗口）

- 成片（大）：renders/shot0-opaque-grid-2580-2026-11-13.mp4 — 17.5s / 2580x1080 / 30fps。
- 成片（小）：renders/shot0-opaque-grid-2026-11-13.mp4 — 17.5s / 1720x720 / 30fps。
- 取帧：renders/shot0-opaque-grid-frame.png — 8 个窗口都打开后的布局。
- 原始录屏：renders/shot0-opaque-grid-raw-2026-11-13.mp4 — 3440x1440 / 30fps / 21.9s。
- 播放：work/shot0/take-opaque-grid.sh；清理：work/shot0/stop-opaque-grid.sh；逐单元 opaque 束：work/shot0/opaque-reals-chunks-2026-11-13。
- 内容：源 assets/bundles/shot0-2026-11-13（transparency: none），原帧背景，foot alpha=1.0 / blur=no，无 mask。
- 顺序：pose-01-talk、pose-04-talk、pose-06-talk、c02-pose-02-real、c02-pose-04-real、c02-pose-05-real、pose-01、pose-05-boil；每 1s 开下一个。
- 布局：字号 4.5；每窗口 -W 原生 cols x rows；第一行 6 个（x=20/580/1140/1700/2260/2820, y=26），第二行 2 个（x=300/2000, y=620）叠在上面。

## lively take（opaque，8 角色 + term A/B，带换位）

- 成片：renders/shot0-lively-2026-11-13.mp4 — 24.0s / 2580x1080 / 30fps。
- 原始：renders/shot0-lively-raw-2026-11-13.mp4 — 3440x1440 / 30fps / 26.5s。
- 取帧：renders/shot0-lively-frame.png；动图：renders/shot0-lively-preview.gif。
- 脚本：work/shot0/take-lively.py；内容：8 个 opaque real/talk/boil 单元素材 + term-a.sh / term-b.sh。
- 布局：角色窗 480x810/621，左侧 x=20/480 两列堆叠；term A/B 1280x624 在 x=980，logo 右下 ELYMS 留空。
- 动画：term A/B 在各自区域内漂移；角色窗在左侧随机换位；程序平滑移动，不是鼠标拖拽。
- foot：alpha=1.0 / blur=no；原帧背景色，不做透明/键色。

## final random take（term 静止，只动角色，随机铺满）

- 成片：renders/shot0-random-2026-11-13.mp4 — 32.5s / 2580x1080 / 30fps。
- 原始：renders/shot0-random-raw-2026-11-13.mp4 — 3440x1440 / 30fps / 33.1s。
- 取帧：renders/shot0-random-frame.png；动图：renders/shot0-random-preview.gif。
- 脚本：work/shot0/take-random.py；内容：8 个 opaque real/talk/boil 单项 + term-a.sh / term-b.sh。
- 开窗顺序：pose-01-talk（录制前已就位）→ term A → term B → 其余 7 个角色，每个 1s。
- 布局：角色完全随机铺满 3440×1440；term A/B 固定在右侧，不移动。
- 动画：角色在随机间隔移动到随机落点，缓动 + 轻微弧线；移动中的角色 focus + bring_to_top，落在新位置不再返回。term 全程静止。

## three final random versions（v1–v3）

- v1：seeds 20261113；renders/shot0-v1-2026-11-13.mp4（32.5s / 2580x1080）。
- v2：seeds 20261114；renders/shot0-v2-2026-11-13.mp4。
- v3：seeds 20261115；renders/shot0-v3-2026-11-13.mp4。
- 每版原始：renders/shot0-vN-raw-2026-11-13.mp4（3440x1440 / 30fps / 33.1s）。
- 每版取帧：renders/shot0-vN-frame.png；动图：renders/shot0-vN-preview.gif。
- 总览：renders/shot0-3versions-contact-sheet.png。
- 规则：term A/B 静止；只有角色窗移动；移动者 focus + bring_to_top；移动后不回位；初始与移动落点带 SAFE=80 边距并夹紧，不会出桌面。
- 脚本：work/shot0/take-random.py（SHOT0_SEED / SHOT0_OUT）。

## 已知边界

- bright mask 的 c02 单元会保留少量源画面里的粉色 UI / 小头像面板；老 cutout bundle 也保留粉色碎片，推测源 alpha 同样包含它们。若要更干净，需要用源 rgba/ 或手工 mask。
- 角色边缘是硬边，可能有 1 px 白边；契约 v3 没有柔和 alpha。
- 当前只有 160 cell 宽的预览；2×/L2 需要从源重新导出，不能从 160 预览上采样。

## 待决定

L1 160 宽是否够清晰：

- 够 → 做 #11 shot playback；
- 不够 → 回 #6 选 L2 / 2×。
