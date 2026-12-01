# assets/shot6 —— Shot 6 索引（像素不进 git）

2026-11-30 clean start 后只留 `MANIFEST` + contact；preview / stills 外置。

| 目录 / 文件 | 是什么 | 体积 |
| --- | --- | --- |
| `v0.0.2-1440p/` | `MANIFEST.json` + `contact/`（16 格） | 约 1.6 MB |
| `MANIFEST.json` | 跨版本索引：current = 0.0.2；0.0.1 只留历史标记 | 4 KB |

- 2K 画面 base：`work/shot6/base/v0.0.2-2k/shot6-v0.0.2-1440p-silent.mp4`；
  SFX stem：`work/shot6/sfx/shot6-sfx.wav`。
- 旧 tag `shot6-v0.0.2` / `shot6-v0.0.1` 已删；旧版只在外置 bundle。
- preview / stills 在 `assets-full-2026-11-30.tar.gz`；取回见
  [docs/ASSETS-EXTERNAL.md](../../docs/ASSETS-EXTERNAL.md)。

代码：`tools/shot6/prototype_shot6.py --pass1 --2k`；打包：`tools/shot6/assemble_shot6_2k.py`；
结果：[docs/film/shots/shot-06/2K-RENDER-2026-11-22.md](../../docs/film/shots/shot-06/2K-RENDER-2026-11-22.md)；
段卡：[docs/film/shots/shot-06.md](../../docs/film/shots/shot-06.md)。
