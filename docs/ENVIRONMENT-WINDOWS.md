> ⚠️ **本文只描述 Windows 那台机**（内容侧：录屏、重绘、素材、声音）。
> Arch 那台（引擎侧）见 [ENVIRONMENT-ARCH.md](ENVIRONMENT-ARCH.md)；两台的分工见 [ENVIRONMENT.md](ENVIRONMENT.md)。
> 文中 `work/` 的目录清单在 Arch 上不成立 —— 那台只有 `shot0/` 与 `shot1/`。

# 环境与换机清单（Windows 主推进机）

> 2026-11-09。仓库只含 md；raw 资产、解包资产都在仓库外。
> 这份清单不是决定，是「换机时别丢东西」的检查表。

**2026-12-01：本机已清空重拉。** 整棵仓库删除后从远端 `main` 重新 clone（`ae92d89`）；
`assets/raw/`、`assets/shot0/**/rgb|rgba`、`work/`（约 5 GB）与旧 `.git`
（含 clean start 之前的 305 个提交）一起删掉，**没有留副本**。
现在本机只有远端 tracked 的 500 个文件 + `.env`。§4 因此改成历史口径。

## 1. 克隆与 Git

- git clone https://github.com/CAI991108/Project-Elyms
- git config core.autocrlf false（仓库已用 .gitattributes 强制 LF）
- git config core.longpaths true（可选，路径不长）
- 验证：git status -sb；git log --oneline -1；应为 0 ahead / 0 behind

## 2. 运行时

- Git、Python 3.12+、Node 20+（按票需要）、ffmpeg、uv
- 按 #20：**今天不装视频模型**；L 链（rembg）等发起人点头
- 终端：Windows Terminal；ConPTY；真彩；等宽字体（半块字符要无缝）

## 3. 密钥与本地配置

- .env 不进 git（已在 .gitignore）；.env.example 可以进
- **当前要配的：`NTE_AES_KEY`**（解包用）。值向发起人要，或按 [research](research/2026-11-09-nte-unpack-key-and-toolchain.md) §4 自己找
- **密钥只进 `.env`**：不进 docs、不进 issue、不进提交。docs 里只写「去哪找」
- 注意历史：2026-11-09 的旧提交里曾有明文 key；仓库转 public 前必须重写历史（`git filter-repo`）或按宪章 §6 复核

  **2026-11-17 复核（精确范围）**：明文 AES key 出现在
  `docs/research/2026-11-09-nte-unpack-key-and-toolchain.md` 的 `$k = "…"` 一行里，
  引入于 `d0a5465`，其后 `46622279` 仍含，直到 `c578372` 才清除。
  所以**转 public 之前**必须对这段历史做一次 `git filter-repo`（或整仓重写），
  只删当前文件不够 —— 当前工作树已经不含有它。仓库现在是 **private**，风险限于协作者与账号安全。
  **2026-11-17：发起人决定接受这个风险，不再复提。** 仓库保持 private；**转 public 前仍需处理**。
  复核命令（只列提交，不打印值）：
  ```
  git log --all --oneline -S'$k = "' -- docs/research/2026-11-09-nte-unpack-key-and-toolchain.md
  ```

## 4. 仓库外资产（换机重点）

### 4.1 assets/raw（B 站参照素材）—— 已删，无副本

- 旧清单（历史）：9 个投稿 / 12 个文件 / 约 1.0 GB；A 类 4、B 类 8。
- **2026-12-01 本机删除；raw 现在 Windows 与 Arch 都没有副本。**
  再要母版只能按原 BV 重新下载 —— `MANIFEST.json` 也随目录删了，没法再逐文件核 sha256。
- 重下后照旧：不要 git add（`assets/raw/` 已忽略）。

### 4.2 解包资产（曳尔沐本体）—— 已删

- 旧路径：`%USERPROFILE%\Downloads\nte_extract\{assets,legacy}\`
  （5,188 + 5,054 个文件）与 `work/nte_extract/`（1.4 GB）；**2026-12-01 已删**。
- 重建：游戏客户端还在（§4.3），用 `.env` 里的 `NTE_AES_KEY` 重解；工具链见 research。
- 均不进 git；只作内部研究。
- research 里的 C:\Users\jim_c\... 是旧机实测路径；换机后替换成自己的路径

### 4.3 游戏客户端

- 默认路径：C:\Program Files\Neverness To Everness
- 解包全程只读；不写 pak、不改 .sig、不注入、不碰 ACE

## 5. 终端与编码

- chcp 65001（UTF-8）
- 真彩：Windows Terminal 默认支持；老 conhost 不行
- 半块字符：选无缝等宽字体；行高可调会把像素拉长
- SSH / tmux：Windows 本地没有 tmux；远程时注意 TERM 与 passthrough

## 6. 第一天的命令

1. git pull
2. 读 docs/NEXT.md
3. 读 docs/inbox/SETTLEMENT-2026-11-09.md
4. 按 #20 跑 10 秒自录链；不要先装视频模型

## 7. 不要带过去的东西

- .env、个人 key
- out/ 里的渲染/语音产物（可重新生成）
- node_modules / .venv（按需重装）
