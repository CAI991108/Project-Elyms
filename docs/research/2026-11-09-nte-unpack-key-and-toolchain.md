# NTE 解包：密钥、命令、失效后去哪找

> 实测 2026-11-09。对象：本机国服客户端 `C:\Program Files\Neverness To Everness`。
> **本文件不含密钥。** 密钥在仓库根的 `.env`（`NTE_AES_KEY`，已被 git 忽略）；拿不到就问发起人。转 public 前先按宪章 §6 复核。

## 0. 一句话

本机 1.5 客户端（2026-11-06 补丁）**一把 key 就够**；`retoc list --path` 直接出 `../../../HT/Content/...` 全量路径；**usmap 只有 FModel 需要，retoc 不需要**。

## 1. 基线（本机实测）

| 项 | 值 |
| --- | --- |
| 客户端 | `C:\Program Files\Neverness To Everness`（`NTELauncher`；更新源 `yhcdn1.wmupd.com` → 国服） |
| 内容根 | `Client\WindowsNoEditor\HT\Content\`，下分 `Paks` / `PatchPaks` / `TagPatchPaks` / `Movies` / `RuntimeData` |
| 1.5 补丁 | `PatchPaks` 容器时间戳 **2026-11-06 22:15**；基础包 `Paks` 为 2026-09-24 |
| 引擎 / 容器 | UE 5.6；IoStore **v8**（`ReplaceIoChunkHashWithIoHash`）；`container_flags = Compressed \| Encrypted \| Signed \| Indexed`；压缩 Oodle |
| 规模 | `Paks` 330,662 条 / `PatchPaks` 420,338 条；去重后 **546,259** 条路径 |

## 2. 密钥（国服）

**不在本文件里。** 放在仓库根的 `.env`：

```
NTE_AES_KEY=<64 位十六进制>
```

`.env` 已被 git 忽略（`.gitignore` 有 `.env` / `.env.*`，只放行 `.env.example`）。新机器从 `.env.example` 复制一份，再向发起人要值。

> **历史遗留**：2026-11-09 的第一版把 key 写在本文件里并提交过。HEAD 已清除，**git 历史里仍有**。仓库转 public 前必须重写历史（`git filter-repo`），或认定该键已公开 —— 它是社区公开流传的解包键，不是我们的凭据。

两秒验证（成功会打印 `container_flags` / `chunks` / `packages`）：

```powershell
retoc --aes-key <key> info "<内容根>\PatchPaks\pakchunk0-Windows_0_P.utoc"
```

失效信号：`Error: missing encryption key`，或给了错 key 时的 `Error: failed to fill whole buffer`。

**区服差异**：社区另有一把**国际服**的键（AyakaMods 页面写的），在本机 `Paks` 与 `PatchPaks` 上都解不开。中文圈（Live2DHub）与英文圈（AyakaMods）各贴各的，两把不通用。第二把的值同样不进 md —— 来源见 §4。

## 3. 可复用命令

工具：`retoc` v0.1.5（<https://github.com/trumank/retoc/releases>；本机已放在 `work\retoc-test\retoc.exe`，sha256 与上游一致）。

```powershell
$r = "work\retoc-test\retoc.exe"
$k = $env:NTE_AES_KEY   # 从 .env 读，见 §2
$c = "C:\Program Files\Neverness To Everness\Client\WindowsNoEditor\HT\Content"

# 验 key
& $r --aes-key $k info "$c\PatchPaks\pakchunk0-Windows_0_P.utoc"

# 全量路径清单（关键：--path）
& $r --aes-key $k list --path --all "$c\Paks"      | Set-Content "work\nte_extract\list-Paks.txt"
& $r --aes-key $k list --path --all "$c\PatchPaks" | Set-Content "work\nte_extract\list-PatchPaks.txt"
```

坑（都实测过）：

1. **不能指 `Content` 根**：retoc 不递归，目录里没有 `.utoc` 就静默 `exit 0`、零输出。要指 `Paks` / `PatchPaks`。
2. **不加 `--path` 只有 chunk id**，没有资源路径；`list` 本身打的是 chunk 级。
3. `--all` 才列出被补丁覆盖的旧条目；默认按补丁去重。
4. 单个容器写成 `list --path "<某个.utoc>"`；一个目录则把所有容器一起列。
5. retoc 读的是 IoStore（`.utoc/.ucas`），不读 NTE 改过的 legacy `.pak`（`FPakInfo` 的 `IndexOffset` 被 −1）。

## 4. 下个版本怎么跟

1. 换版本先跑一次 `info`，看 key 还灵不灵（2 秒）。
2. 不灵了按这个顺序找：
   - **cs.rin.ru** 的 keys 主题 `/forum/viewtopic.php?f=10&t=100672`（要注册；未登录 401）—— [Gildor 的 NTE 帖](https://www.gildor.org/smf/index.php?topic=9257.0) 里 spiritovod 写的「AES key: in the same place as usual」指的就是这里；
   - [Live2DHub 讨论区](https://live2dhub.com/c/6-category/6)，搜「异环」，通常有人开帖求 key，`@bfloat16` 会回；
   - [AyakaMods 的 NTE mappings 页](https://ayakamods.com/mods/nte-unreal-mappings.3608/)（key 写在概述里，下载才要登录）；
   - FModel 官方 Discord `#game-keys`；NTE Modding Discord（`discord.gg/ZE3DAAWu85`）。
3. usmap（**只有 FModel 要**）：
   - [AyakaMods · NTE Unreal Mappings](https://ayakamods.com/mods/nte-unreal-mappings.3608/)（1.3，UE 5.6.1）
   - [AyakaMods · 原版 .usmap](https://ayakamods.com/mods/neverness-to-everness-unreal-mappings-usmap.2287/)（1.0）
   - [Live2DHub 帖 5936 的 7 楼](https://live2dhub.com/t/topic/5936/5)：附件 `5.6.1-0+UE5-HT.zip`，改后缀 `.usmap`
   - 新版通常先出现在 FModel Discord。

## 5. 边界

- 只读客户端：不写 pak、不改 `.sig`、不注入、不碰 ACE；产物只落 `work\nte_extract\`。
- 宪章 §6：官方素材只作 L3 参照与内部研究。本文件只记录「怎么取」，不存任何素材。

## 复核

- 下次复核：客户端大版本更新后（判据：`PatchPaks` 容器时间戳变化，或 `info` 报错）。
