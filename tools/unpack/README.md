# unpack —— 解包辅助脚本

四个小工具，全部**只读**：探封装、扫 bank、切 bank。不写 pak、不碰 `.sig`、不注入。

| 文件 | 作用 | 用法 |
| --- | --- | --- |
| `probe_pak.py` | 读 `.pak` 尾部，找 `0x5A6F12E1` 魔数，报 version / index 位置 | `python probe_pak.py <file.pak>` |
| `find_banks.py` | 扫 `BKHD` 块，报 offset / 版本 / bank id（含 Wwise FNV-1 哈希） | `python find_banks.py <file>` |
| `scan_wwise.py` | 数 `BKHD` / `RIFF` / `DIDX` 出现次数，判断文件是不是音频容器 | `python scan_wwise.py <file>` |
| `extract_bank.py` | 按 `BKHD` 把单个 bank 切出来 | `python extract_bank.py <file> <offset> <outdir> <stem>` |

依赖：只用标准库（`sys` / `os` / `struct`），不需要 pip 装东西。

## 来源

2026-11-09 从 `Downloads\nte_extract\` 收编。写得急，够用就好；等 #21 收口时再整理成正经 CLI。

## 口径

产物落 `work/nte_extract/`，不进 git（见 `docs/spec/050-assets.md`）。密钥不写进代码——一律走 `--aes-key` 参数或环境变量。
