# pose-01 两个缓冲段：idle 3 s / talk 6 s（合成，2026-11-12 深夜）

> 起因：3–5 s 连续段在源片里不存在，但可以先**合成**两个缓冲段给 Arch 做准备。
> 产物在 `assets/shot0/pose-01-idle/` 与 `assets/shot0/pose-01-talk/`（work 不进 git）。
> 工具：[tools/shot0/synth_buffer.py](../../../tools/shot0/synth_buffer.py)。
> 真实切段：[2026-11-12-shot0-pose01-cut.md](2026-11-12-shot0-pose01-cut.md)；每 pose 规则：[2026-11-12-shot0-pose-rules.md](2026-11-12-shot0-pose-rules.md)。
>
> **2026-11-12 深夜第三版（发起人指出说话时嘴型穿帮后重做）**：
> 1. **说话段不再贴嘴**：每一帧直接就是源片真帧（见下「为什么改成真帧」）；贴嘴保留给「从别的 pose 借嘴型」的场合（`--paste`）。
> 2. 嘴型表从 5 张扩到 **7 张**（把 11 / 17 两个大嘴也从「同一个 W」里拆出来），重复感降低。
> 3. 起点从源帧 19 挪到 **21**（19/20 是转场残影），微颤再降到 **±2 / +3**。

## 结论

源片 21–55 帧是**同一张画 + 7 种嘴型**：除嘴部方框外逐像素相同（差 ≤ 0.21 / 通道）。

| 单元 | 时长 | 帧 | 做法 |
| --- | --- | --- | --- |
| `pose-01-idle` | **3.00 s** | 90 | 基帧源 26（闭嘴）+ 墨线微颤 + 3 个脏帧 |
| `pose-01-talk` | **6.00 s** | 180 | **整帧真帧**轮换（7 张嘴型）+ 墨线微颤 |

两个单元同一张画，可互切；画幅同切开段：`crop=420:472:1005:265`，不缩放。

## 为什么改成真帧（这是「嘴型穿帮」的根因）

第一版把「基帧 + 贴嘴」合成：嘴部方框内逐像素拷贝、框边 4 px 羽化。
量出来嘴部区域与源帧只差 0.3–2.5，但**框边羽化会把嘴周的线轻微糊掉**，放大看嘴比脸的其他线软一档，
在动起来时就像「贴上去的」。改成整帧直接取真帧后：

- 嘴的线宽、抗锯齿、噪点与整张脸完全一致；
- 工具原有的校验（「表里每一帧在嘴外必须与基帧相同」）保证这不会串画。

## 嘴型表（都是源片真实帧）

按嘴部方框做聚类（阈值 0.6 / 通道），21–37 帧正好分成 **7 张不同的嘴**：

| 档 | 源帧 | 窗口内序号 | 说明 |
| --- | --- | --- | --- |
| C（闭） | 26 | 6 | 26 / 24 / 25 / 27 / 28 同形 |
| S（小） | 21 | 1 | 21 / 22 同形 |
| M（中） | 32 | 12 | 32 / 33 / 34 同形 |
| W（大） | 23 | 3 | 单独一张 |
| W2（大） | 29 | 9 | 29 / 30 / 31 同形 |
| W3（大） | 35 | 15 | 35 / 36 / 37 同形 |

（另有一张在旧窗口第 1 帧 = 源 19，是转场残影，**已弃用**。）

## 节奏怎么来的

- 确定性的「开放度走」：从闭合开始，在 C/S/M/W 之间随机游走（不连跳同一档），每段 hold 2–6 帧
  （C 可到 6 帧当换气），W 档的 3 张按 run 轮流取；末尾 4 帧锁成和第 1 帧一样（闭嘴 + 同样微颤相位），
  所以**循环点上前后帧逐字节相同**。
- 实测（`work/shot0/syn/verify.py`）：180 帧里**嘴部帧间差均值 4.24、最大 21.1**（真实嘴型变化）；
  **整幅帧间差均值 0.10、最大 0.56** —— 除嘴以外几乎不动。
- idle：90 帧全部判为闭口；整幅帧间差均值 **0.01**、最大 0.19。

## 抖动与脏帧

- **墨线微颤**：把墨色像素（亮度 < 100）整体 +2 / −2 / +3，每 6–9 帧换一次 —— 模拟重画一遍线，不移动任何东西。
- **不做 1 px 轻推**（第一版整幅跳 1 px 太明显，已去掉）。
- **脏帧**：idle 第 **17 / 47 / 74** 帧，各贴 2 个 2–3 px 的斑点（72–80% 亮度），只落在 `y ≥ 300` 的衣服区，避开脸。

## 产物

| 路径 | 是什么 |
| --- | --- |
| `assets/shot0/pose-01-idle/rgb/0001…0090.png` | 主交付（源背景） |
| `assets/shot0/pose-01-idle/rgba/…` | 同像素 + 固定剪影 alpha（剪影来源） |
| `assets/shot0/pose-01-idle/preview.mp4` · `contact-sheet.jpg` · `dirt-zoom.png` | 3 s 预览 / 90 帧一览 / 脏帧 1:1 前后对照 |
| `assets/shot0/pose-01-idle/manifest.json` | rollup `aa392a88…` |
| `assets/shot0/pose-01-talk/rgb/0001…0180.png` · `rgba/…` | 同上，180 帧 |
| `assets/shot0/pose-01-talk/preview.mp4` · `contact-sheet.jpg` · `mouth-strip.jpg` | 6 s 预览 / 180 帧一览 / 嘴型时间轴 |
| `assets/shot0/pose-01-talk/manifest.json` | 含嘴型表、`compose: whole-frame`，rollup `0ca9ab1f…` |

复现：

    python tools/shot0/synth_buffer.py \
      --video assets/raw/clips/BV1PWxT6cE4E_p1/01_00m28s-00m37s.mp4 \
      --start-frame 21 --end-frame 55 --base 6 --mode idle --frames 90 \
      --dirt "17,47,74" \
      --out assets/shot0/pose-01-idle --sheet --preview --force

    python tools/shot0/synth_buffer.py \
      --video assets/raw/clips/BV1PWxT6cE4E_p1/01_00m28s-00m37s.mp4 \
      --start-frame 21 --end-frame 55 --base 6 --mode talk \
      --chart "C:6;S:1;M:12;W:3,9,15" --frames 180 \
      --out assets/shot0/pose-01-talk --sheet --preview --force

## 透明背景：现在做，还是留到 #37？

按 2026-11-12 已定的口径（[060-playback-format.md](../../spec/060-playback-format.md) §2.2 + 票 [#37](https://github.com/CAI991108/Project-Elyms/issues/37)）：

1. **透明是单元的属性**：v3 给 meta 加必有字段 `transparency`（`none` / `key`），引擎按表面实现（ElymsPrism #12/#13）。
2. **v3 没有 alpha 通道**（#37 边界：不改帧像素、真 alpha 留以后 major）→ 落到帧上仍是**洋红键**。
3. **预合成只是退路**；一旦烤死不可逆（060 §2.3）。

所以：现在只把 alpha 留在 `rgba/` 当剪影来源，**不烤进 PPM、不入 git**；#37 时一条命令换成键色 + 声明即可，动画不重做。
若 Arch 要看终端效果，用引擎 #12 读 `assets/bundles/shot0-2026-11-13`；`import_pose.py` 已移除，改由 `to_bundle.py` 出 v3。

## 已知边界

- **没有眨眼**：这个画法下没有闭眼帧。
- **头完全静止**：talk 只有嘴在动。
- **7 张嘴型仍然有限**：单字口型是源画给的，长句会感到重复。
- **alpha 是固定剪影**（基帧算一次），二值硬边。
- **不是新画**：所有嘴型都来自源片真实帧；重排、微颤、斑点是程序生成。

## 待发起人审

1. 这次嘴型是否不再穿帮（重点看 `preview.mp4` 与 `mouth-strip.jpg`）；
2. 时长 / 节奏 / 接缝是否合适；
3. 要不要补眨眼（需要新的真实帧）。
