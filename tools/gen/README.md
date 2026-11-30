# gen —— 程序生成资产族

纯标准库 + 图元绘制，不依赖 PIL / numpy。产出**离散帧**（不是插值采样），按 ElymsPrism 的**契约 v2** 装成内容束。

## 跑

```
python tools/gen/gen.py list
python tools/gen/gen.py build --out work/gen/bundle
python tools/gen/gen.py preview --bundle work/gen/bundle --out work/gen/preview.ansi
python tools/gen/gen.py build --out work/gen/bundle --only signal --grid 64x32
```

## 九族（48×24 格 = 48×48 px，8 fps，共 43 帧）

| 族 | 帧 | 是什么 |
| --- | --- | --- |
| signal | 5 | 五档信号条，逐格点亮，当前档为粉 |
| glitch | 6 | 横向故障带 + 噪点，逐帧不同位移 |
| scan | 6 | 扫描线在 6 个离散位置之一 |
| static | 4 | 电视雪花，固定种子 |
| pulse | 6 | 方形雷达环逐帧外扩，旧环留作余晖 |
| tear | 6 | 竖向撕裂：接缝右侧整半屏上下错位 |
| blocks | 5 | 12×12 宏块独立位移 / 噪声 / 纯色 |
| beacon | 4 | 离散灯态：亮 → 余晖 → 暗 → 熄 |
| pane | 1 | 单帧 pane 边框：角括线 + 标题缺口 + 分隔线 |

## 第二波（#28）为什么是这五族

- **补空间，不补语义**：`pulse` 把「信号」从条状扩成空间里的雷达环；`tear` / `blocks` 换两种位移策略（整半屏错位、按块独立错位），与 `glitch` 的横带位移并列。
- **补明暗档**：`beacon` 是四档离散灯态，不是正弦、不是缓动；循环回到第一帧。
- **补舞台元**：`pane` 是单帧、可随 `--grid` 缩放的边框，角落括线与标题缺口服务引擎 #5 的 pane 布局。
- **不碰状态词表**：加载 / 忙 / 完成 / 失败 / 等待的语义归 #15；这里只画灯，不画状态。
- **不加 3 / 8 档强度条**：`signal` 已有 5 档；再加近似的强度条只会增加重复资产，等真有消费端需求再开。

## 为什么是这几族

程序生成画不出她 —— 它擅长的是**环境**：信号、故障、扫描、噪声、灯、边框。这些既服务片子的 glitch 气质，也能让 TUI 里她周围"有电"。

她的身体要靠画或录，不在这一族的范围。

## 产物

- `work/gen/bundle/` —— 契约 v2 内容束，**不进 git**
- `work/gen/preview.ansi` —— 能直接 `cat` 的真彩半块预览

## 自检

```
python ..\ElymsPrism\tools\check_bundle.py work/gen/bundle
```

确定性：同一输入重建两次，`bundle.json` 逐字节相同（种子固定、无墙钟参与摘要）。摘要实现与 `tools/funnel` 共用 `tools/contract.py`（契约 §5）。
