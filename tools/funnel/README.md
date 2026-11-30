# 资产漏斗（契约 v2 生产者）

ffmpeg → 无损 P6 PPM 像素帧 → **契约 v2 内容束** → ANSI。产物形状由 ElymsPrism 的
`docs/CONTRACT.md` 定义，本工具不定义格式；`tools/gen` 也直接产同一种束。帧尺寸是
grid 的 `cols × (rows*2)`，每个字符格对应上下两个像素。

`funnel.py` 只用 Python 标准库，ffmpeg 是唯一外部程序，没有 PIL / numpy。

## 跑

```
python tools/funnel/funnel.py make --src <输入> --out work/funnel/bundle --slug demo --grid 48x24
python tools/funnel/funnel.py verify --bundle work/funnel/bundle --src <输入>
python tools/funnel/funnel.py render --bundle work/funnel/bundle --slug demo --frame 1 --mode block --out work/funnel/frame1.ansi
python tools/funnel/funnel.py preview --bundle work/funnel/bundle --slug demo --out work/funnel/preview.ansi
```

完整一致性检查在引擎仓：

```
python ..\ElymsPrism\tools\check_bundle.py work/funnel/bundle
```

一条命令跑通合成源（lavfi，不使用仓库素材）→ make → verify → preview → checker：

```powershell
pwsh -File tools/funnel/demo.ps1
```

## 产物

`make` 写一个**只含一个单元**的契约 v2 bundle（要合并多个单元请分别建束，或等后续工具）：

```
<out>/
  bundle.json                 # 索引 + 整束摘要
  units/<slug>/meta.json      # 单元元数据（权威）
  units/<slug>/frames/0001.ppm ...
```

- `bundle.json`：`version: "2.0"`、`generated_at`、`generated_by`、`source_repo`、
  `source_commit: null`、`units[]`、`sha256`。
- `meta.json`：契约 §3 的字段；`source` 只有 `{repo, note}`，note 里记源 sha256 与
  ffmpeg 版本（内容寻址，不写文件名/路径）。**绝对路径不进束**（CONTRACT §8）。
- `public` 默认写 `null`（未判定），不猜 `true`。
- 摘要按契约 §5；实现只有一份：`tools/contract.py`，与 `tools/gen` 共用。

读回时未知字段直接报错；已有坏 bundle、或已有别的单元的 bundle，`make` 拒绝覆盖。

## 确定性

同一源、同一 ffmpeg、同一参数，`bundle.json` 逐字节相同：没有墙钟参与。

- `generated_at` 默认取**源文件 mtime**（UTC RFC3339），不是运行时刻；
- 可用 `--generated-at <RFC3339>` 或 `SOURCE_DATE_EPOCH` 覆盖；
- `verify --src` 会用原 bundle 的 `generated_at` 重建一次并比较 `bundle.json`。

## 不再有旧形状

旧的私有单元素 meta（逐帧哈希、`ffmpeg` 块、绝对的 `source.path` 等）已删除，不再生成；
见 #27。仓库里只有契约 v2 一种 meta 形状。

## 还缺的

源必须是本地普通文件（不接受 URL/lavfi/管道）；没有音频、没有调色板/压缩（PPM 是原始
字节，单元会很大）、没有跨机器打包与校验清单；preview 没有帧间节奏（`cat` 时所有帧
一次灌给终端）；没有终端能力探测；`license` 只是声明（当前写死 `self-made`）。
verify 的确定性只对同一台机器、同一 ffmpeg 版本负责；完整契约一致性以 ElymsPrism 的
检查器为准。
