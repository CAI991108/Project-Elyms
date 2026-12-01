# assets / shot2 / v0.0.2-1440p

Shot 2「First Contact」的 **2560×1440 / 30 fps** 定稿索引（2026-11-21）。

- **交付面**：`base = voice + silent`（无 BGM）；`bgm-preview` 只做审阅。
  字节留在 `work/shot2/renders/`（不进 git），本目录只放索引、接触表、stills、720p。
- **规格**：2560×1440 / 30 fps / 208 f / 6.933333 s；H.264 High CRF 16；
  voice base 48 kHz stereo AAC 320k。
- **起幅**：shot1 v0.0.2 的最后一帧（2560×1440，含 33 px 1.25× 真实 bar），
  逐像素复制；首帧 PSNR ≥ 40。
- **布局**：4/3 等比重绘；角色卡 800×1350 @ (56,33)；`BOX` 2539×1419 @ (11,11)。
- **内容**：P1-1..P1-7 与 P2 默认已修；P2-6 浮卡越界保留；
  第二问仍只有字，没有语音。
- **tag**：`shot2-v0.0.2`；执行票 #41（已关）；2026-11-21 定稿收工。
- **过程物**：`work/shot2/archive/2026-11-21-2k-final/`（2K 审阅包 / v0.0.1 审阅 /
  测试帧；canonical 渲染仍在 `work/shot2/renders/`）。
- **确认单**：[docs/film/shots/shot-02/2K-RERECORD-2026-11-21.md](../../../docs/film/shots/shot-02/2K-RERECORD-2026-11-21.md)。

## 文件

| 文件 | 说明 |
| --- | --- |
| `MANIFEST.json` | 6 个 canonical 渲染 + 3 张 stills + 9 个音频/素材；`make_index.py --check` 通过 |
| `contact/shot2-contact-final.jpg` | 13 格接触表（480×270 缩略） |
| `preview/shot2-720p-preview.mp4` | voice base 的 720p 预览（2.2 MB） |
| `stills/shot2-final-{02.80,04.20,06.80}.png` | hello / greeting / tail 三张 2K still |

## 校验

```sh
cd tools/shot2
../../work/shot2/.venv/bin/python make_index.py --check
```

索引里的 sha256 对应 `work/shot2/renders/` 的本地产物；重建后重新跑
`make_index.py` 再 `--check`。
