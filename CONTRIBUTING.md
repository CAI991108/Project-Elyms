# 贡献指南

面向人类贡献者的入口。给 agent 的完整约定在 [AGENTS.md](AGENTS.md)，两者冲突时以 AGENTS.md 为准。

## 先读

1. [docs/CHARTER.md](docs/CHARTER.md)：六条不变式；方案与它冲突时以它为准。
2. [docs/NEXT.md](docs/NEXT.md)：现在做什么、下一步做什么。
3. [docs/agents/issue-tracker.md](docs/agents/issue-tracker.md)：票怎么写、怎么关。

## 分支与 PR

`main` 有分支保护：**任何改动（文档、脚本、资产清单都算）都必须走 PR**，并由发起人以 Code Owner 身份 review 后合并。

```bash
git switch -c docs/<short-name>   # 或 fix/…、revert/…
# …改动…
git add -A && git commit -m "docs: …"
git push -u origin HEAD
```

然后在 GitHub 开 PR，**Request review `@CAI991108`**，等 approve 再 merge。

- **禁止自开自合**：PR 作者不能批自己的 PR，也不能在拿到 approve 前合并。
- **禁止 `--admin` 绕过保护**：技术上能绕，规矩上不能。
- 拿不到 approve 时，把 PR 开好、写清现状，停下等发起人。
- 唯一例外：发起人当轮明确指示的回滚 / 修复。

## 提交什么

| 可以进 git | 不进 git |
| --- | --- |
| `docs/`、`tools/`、`persona/` 的文档与脚本 | `work/` 下的中间物与二进制（只跟踪 README） |
| `assets/` 的索引、MANIFEST、接触表、小图 | 母版视频、bundles、BGM、previews（外置） |
| 根目录配置与模板 | `__pycache__`、`.venv/`、`.env`、密钥 |

单文件 > 2 MB 先压缩；压不下来就外链并在正文引用 URL。细则见宪章附则 A。

## 想法与投稿

灵感、截图、零散设想**先落 `docs/inbox/`**，不要直接开 issue 或改地图。
协议见 [docs/inbox/README.md](docs/inbox/README.md)，分流判定树见 [docs/inbox/ROUTING.md](docs/inbox/ROUTING.md)。

## 收工检查

```bash
git status --short          # 应干净
python3 tools/sync_check.py # 两仓必须 0/0
```

同步检查失败就停下，不要带着 drift 继续。
