# audio —— 成片用的声音素材索引

> **2026-11-30 clean start**：MP3 已移出 git，只在
> `assets-full-2026-11-30.tar.gz` / 本地备份。本目录只留来源记录与 `info.json`；
> 取回见 [docs/ASSETS-EXTERNAL.md](../../docs/ASSETS-EXTERNAL.md)。

> 2026-11-16 新建。这里只放**成片定稿**的音频，不放开源样本、不放松散的试验导出。
> 单文件会超过宪章附则 A 的 2 MB，按 [ADR-0004](../../docs/adr/0004-film-grade-asset-exception.md) 的成片级常态例外处理。

## 现有

| 文件 | 是什么 | 时长 | 规格 | 位置 |
| --- | --- | --- | --- | --- |
| `BV1NWxT6cEEe - 《异环》曳尔沐EP丨Here we are again.mp3` | **BGM 定稿**（发起人 2026-11-16 指定） | 224.341 s（3:44） | MP3 192 kbps / 48 kHz / 立体声 | **外置** |
| `BV1NWxT6cEEe.info.json` | 来源与转码记录（yt-dlp 元数据子集） | — | — | 本目录 |

## 来源与许可

- 页面：<https://www.bilibili.com/video/BV1NWxT6cEEe/>（投稿者：异环，官方）
- 取的是 **30280 = m4a / 193 kbps AAC**（非大会员能拿到的最高音轨），转码：

  ```bash
  yt-dlp -f 30280 -o work/ep-tmp/ep.%(ext)s https://www.bilibili.com/video/BV1NWxT6cEEe/
  ffmpeg -i work/ep-tmp/ep.m4a -vn -c:a libmp3lame -b:a 192k -ar 48000 \
         -map_metadata -1 "assets/audio/BV1NWxT6cEEe - 《异环》曳尔沐EP丨Here we are again.mp3"
  ```

  192 kbps 是**就着源**选的：源是 193 kbps AAC，再往上编码不会多出信息。
- 许可：**未授权**（官方录音）。公开分发按宪章 §6 由发起人负责；台账 `docs/spec/050-assets.md` S-020。

## 节奏网格

BGM 的速度与八拍网格由 [tools/film/beatgrid.py](../../tools/film/beatgrid.py) 测出：

```bash
# 先取回 MP3：tar -xzf assets-full-2026-11-30.tar.gz -C .
python tools/film/beatgrid.py --audio "assets/audio/BV1NWxT6cEEe - 《异环》曳尔沐EP丨Here we are again.mp3" \
    --out work/film/beat
```

输出（`work/`，不进 git）：`beat.json` / `beatgrid.md`（段轴表）/ `click.wav` / `click-mix.mp3`（原曲+点击，用来耳朵验收）。

实测：**130.00 BPM · 首拍 0.058 s · 八拍 3.6923 s · 485 拍 · 61 个八拍单位**。见 [010-film.md](../../docs/spec/010-film.md)。

## 规矩

- 一首曲子一个文件；**不要在这里做剪辑版**（剪切属于片子，落 `work/`）。
- 转码就保留 `*.info.json`：源 URL、投稿者、时长、用了哪条音轨。
- 换 BGM = 换文件 + 改 010-film 的网格 + 更新台账，不要覆盖。
