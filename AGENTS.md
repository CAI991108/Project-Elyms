# Project Elyms

Agent-facing conventions for this repository.

## 宪章

先读 [docs/CHARTER.md](docs/CHARTER.md)：六条不变式 + 附则。任何方案与它冲突，都以它为准；要改它，走一次 L0 级决定。

## 当前工作

- **模式**：收敛 / to-spec / 骨架（2026-11-08 起）。不再做纯调研；每个调研都要落到票、规格或决定。
- **开工前读**：`docs/NEXT.md` → `docs/inbox/` 里日期最新的 `SETTLEMENT-*.md`（当前是 2026-11-13 增量）→ 地图的 `Decisions so far` 与 `Not yet specified`。
- **地图**：`gh issue list --label wayfinder:map`（阶段一目前一张）。
- **接票顺序**：Shot 1 / 2 定稿；**Shot 3 v0.0.2 2K 定稿**（2026-11-21）；下一步 **Shot 4 2K**（发起人另做，41.61 s 起）；并行 #13 声音 / #17 片子形态；#9 / #11 是出片入口。
- **法务口径**：素材许可、书面许可与公开风险由发起人负责；agent 不在每轮重复提醒，只在资产台账记录事实（source / license / public），不新增发布闸门。
- **没有可接的票时，不要自己发明任务**：先问发起人，再动。
- **落盘纪律**：先写文件 + commit，再回复；回复里不出现「下面执行」；收尾跑 `git status --short`。
- **同步检查**：收工跑 `python3 tools/sync_check.py`；两仓必须 0/0，失败就停。
- **收口**：关票按 `docs/agents/issue-tracker.md` 的 closeout 模板；每次交付做一次 frontier sweep。
- **投稿节奏**：一天最多 10 条；超过就中途结算；当天结束更新结算文件 + 票 + 雾。
- **拍第 2 段时必须做第二次取样**（2026-11-17 定）：第 2 段拍完要做一次合并，
  判据是「改 `seg2.py` 超过 20 行就该抽流水线」。细节见 `docs/film/shots/shot-02.md` 顶部。
  **开工第 2 段时主动提醒发起人这条。**
- **两机边界（#34）**：本仓的工作分 **Windows（内容）** 与 **Arch（引擎）** 两台机做，`work/` 两边内容不同。
  描述「本机有什么」的文档，**标题或开头必须写机器名**；索引见 `docs/ENVIRONMENT.md`。
  不要把一台机的目录清单当成全仓事实。

## 合并流程（2026-12-01 起）

main 已开分支保护：**任何改动（文档、脚本、资产清单都算）必须走 PR，并由发起人以 Code Owner 身份 review 后合并。**

- 流程：分支 → PR → **Request review `@CAI991108`** → approve → merge。分支名用 `docs/…`、`fix/…`、`revert/…`。
- **禁止自开自合**：PR 作者不能批自己的 PR，也不许在拿到发起人 approve 前合并。
  2026-12-01 的 #48 就是开 PR 后 37 秒自己合掉、全程没申请 review，随后被 #49 revert。
- **agent 不许用 `--admin` 绕过保护**：会话 token 是发起人的，技术上能绕，规矩上不能。
  拿不到 approve 时，把 PR 开好、写清现状，停下等发起人。
- 唯一例外：发起人当轮明确指示的回滚 / 修复（如 2026-12-01 revert #48 的 #49）。
- 下游 `ElymsPrism` 是同一道闸门（同样有 CODEOWNERS + 分支保护）。

## 远端拓扑（2026-12-08 起）

本仓有两个远端，**权威仓库不是 `origin`**：

- `upstream` = `CAI991108/Project-Elyms` —— 权威仓，main 有分支保护 + CODEOWNERS。
- `origin` = 各 agent 自己的 fork（例：`Captain-OP2008/Project-Elyms`），只用于个人分支。

规矩：

- **不许直接推 main**（`git push origin main` 也不行）：main 只经 PR 合并，见上一节。
- 判断「是否最新」看 `upstream/main`，不是 `origin/main`；先 `git fetch upstream` 再比。
- `tools/sync_check.py` 已按此拓扑检查：upstream 权威必须 0/0，fork 漂移只 WARN（不拉红）。
- 本机 `git` 的 HTTPS 传输在沙箱里可能不可用（schannel `SEC_E_NO_CREDENTIALS`）；
  读写远端可用 `gh api`。

## Agent skills

### Issue tracker

Issues live in this repo's GitHub Issues (`CAI991108/Project-Elyms`), driven with the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

The five canonical triage roles use their own names as label strings (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

multi-context — one `GLOSSARY.md` per sub-project, indexed by a root `GLOSSARY-MAP.md`. See `docs/agents/domain.md`.

## 投稿箱

灵感、截图、零散设想一律先落 `docs/inbox/`（状态机 `raw → distilled → ticketed/foggy/decided/parked/rejected`），**不要直接开票**；蒸馏并分流之后再进地图。协议见 `docs/inbox/README.md`，判定树见 `docs/inbox/ROUTING.md`。
