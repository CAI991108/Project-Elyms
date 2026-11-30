# 2026-11-13 收工结算（增量）

> 状态：已收敛（增量）。接续 [2026-11-09 结算](SETTLEMENT-2026-11-09.md) 与 [NEXT](../NEXT.md) 顶部。
> 范围：引擎 #13、shot0 本地视觉预览、收工同步。无新投稿。

## 1. 今天完成

- 引擎 #13（L1 透明格编码）完成于 ElymsPrism 9c4a7b3：Cell 上下透明位、Replayer 精确键色、ANSI 四情形 + SGR 49、脏格含透明状态；mode:none 流逐字节回归不变；81 tests。已推引擎 origin/main。
- Arch 侧用现有 shot0-2026-11-13 的帧派生 mask，生成了 19 单元 keyed 预览；随后按发起人要求做了 3 版 opaque shot0 随机 take（v1–v3）：
  - term A/B 静止，只有角色窗移动，移动者 focus + bring_to_top；
  - 角色随机铺满 3440×1440，安全边距 80 px，移动过程夹紧，不出桌面；
  - 开窗顺序：pose-01-talk 先就位 → term A → term B → 其余 7 个角色，每个 1s；
  - 移动后不回位，落点保留。
- 当前 shot0-2026-11-13 内容未改，仍是 transparency: none。3 版 take 是本地预览，不是正式 keyed 导出。

## 2. 票与状态

- 引擎 #13：closed。
- 引擎 #11：open；等发起人验收 3 版视觉/鲜活度，再定 L1 160 vs 2×/L2，之后做 shot playback。
- 上游 #37：open；正式 keyed 内容仍等源 rgba/，派生 mask 只用于预览。
- 无新票、无新投稿；地图 Not yet specified 不变。

## 3. 文件与远端

- 引擎提交：9c4a7b3（已推）。
- 本地预览（gitignored，不随远端）：
  - work/shot0/renders/shot0-v1-2026-11-13.mp4
  - work/shot0/renders/shot0-v2-2026-11-13.mp4
  - work/shot0/renders/shot0-v3-2026-11-13.mp4
  - work/shot0/renders/shot0-3versions-contact-sheet.png
  - work/shot0/keyed-preview-2026-11-13-report.md
- 复现脚本：work/shot0/take-random.py（SHOT0_SEED / SHOT0_OUT）。

## 4. 下一步

1. 发起人回来验收 v1–v3：选一版或给调整方向。
2. 定 L1 160 是否够；不够则回引擎 #6 选 L2 / 2×，2× 需从源重新导出，不能从 160 上采样。
3. 清晰度定后进引擎 #11 shot playback；正式 Shot 0 重录放最后。
