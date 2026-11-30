# assets/shot1 —— Shot 1 索引（像素不进 git）

2026-11-30 clean start 后只留索引与接触表；preview / stills 外置。

| 目录 / 文件 | 是什么 | 体积 |
| --- | --- | --- |
| `v0.0.2-1440p/` | `MANIFEST.json` + `contact/`（10 格） | 约 0.7 MB |
| `phone-dial/` | 01-char-seg1 手机拨号 A / U3 定稿审阅件（`u3/`） | 1.9 MB |
| `refs/` | 手机参考截图（只作参考，S-021） | 0.1 MB |

- 2K 画面 base：`work/shot1/renders/shot1-v0.0.2-1440p-silent.mp4`。
- 旧 tag `shot1-v0.0.2` / `shot1-v0.0.1` 已在 orphan 重写中删除；旧版只在外置
  `Project-Elyms-full-2026-11-30.bundle`。
- preview / stills 在 `assets-full-2026-11-30.tar.gz`；取回见
  [docs/ASSETS-EXTERNAL.md](../../docs/ASSETS-EXTERNAL.md)。
- `tools/shot1/make_index.py --check` 依赖 work 旧渲染，已不可直接跑；见
  [tools/README](../../tools/README.md)。

## v0.0.2 · 2K

| 文件 | 是什么 |
| --- | --- |
| `v0.0.2-1440p/MANIFEST.json` | base 路径 / 大小 / sha256；contact；preview / stills 已标外置 |
| `v0.0.2-1440p/contact/shot1-v0.0.2-1440p-contact.jpg` | 10 格 2K 接触表 |

## phone-dial · A / U3

`phone-dial/u3/` 是审阅件（360p / contact / hero / MANIFEST）；主片与 silent 在
`work/shot1/phone-dial/u3/renders/`。归档候选已于 2026-11-30 删除。
详见 [phone-dial/README.md](phone-dial/README.md)。
