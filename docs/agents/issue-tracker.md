# Issue tracker: GitHub

Issues and specs for this repo live as GitHub issues in `CAI991108/Project-Elyms` (private). Use the `gh` CLI for all operations.

## Conventions

- **Create an issue**: `gh issue create --title "..." --body "..."`. Use a heredoc for multi-line bodies.
- **Read an issue**: `gh issue view <number> --comments`, filtering comments by `jq` and also fetching labels.
- **List issues**: `gh issue list --state open --json number,title,body,labels,comments --jq '[.[] | {number, title, body, labels: [.labels[].name], comments: [.comments[].body]}]'` with appropriate `--label` and `--state` filters.
- **Comment on an issue**: `gh issue comment <number> --body "..."`
- **Apply / remove labels**: `gh issue edit <number> --add-label "..."` / `--remove-label "..."`
- **Close**: `gh issue close <number> --comment "..."`

Infer the repo from `git remote -v`; `gh` does this automatically when run inside a clone.

## 收口（closeout）

票不是「代码合了就关」。按票型：

| 票型 | 关闭条件 | 必须留下 |
| --- | --- | --- |
| decision / grilling | 决定已记录，不要求实现完成 | 决定 + 备选 + 理由 + 落点（ADR/spec）；实现票另开 |
| task / 实现 | 验收物存在，不只是代码合了 | 交付物链接 + 验收证据 + 后续票 |
| prototype | 采纳/否决已记录 | 结论 + 证据；不要求产物进主线 |
| research | 报告落盘 | 报告链接 + 被哪张票消费 |

关票时贴同一段：

    Delivered: <commit / 文件 / MANIFEST / 成片>
    Evidence: <测试 / 哈希 / 截图 / 验收记录>
    Docs: <ADR / spec / NEXT / shot 卡>
    Follow-up: <新票号，或 none>
    Closed as: delivered / superseded / moved / not planned

跨仓引用：关票前在两个仓 grep 票号；被新票取代的写 Superseded by #n；指向已砍票的引用要改。

Frontier sweep：每次交付后 10 分钟，只做三件事——这次交付的票能不能关；跨仓还有没有旧票号；NEXT 的当前下一步是不是只剩 3–5 张活跃票。

## 改动的落法（PR 闸门）

`main` 受分支保护，改动一律走 PR；完整规则与例外见 AGENTS.md 的「合并流程」。要点：

- 开 PR 就带上 reviewer：`gh pr create --reviewer CAI991108 ...`，或事后 `gh pr edit <n> --add-reviewer CAI991108`；确认 review 请求真的挂上了。
- 作者不能自审，也不能在没拿到 approve 时 `gh pr merge`。
- 不要 `git push origin main`、不要 `gh pr merge --admin`：token 是发起人的，能绕过不等于可以绕过。
- approve 之后再合；合完 `python3 tools/sync_check.py`，两仓必须 0/0。

## Pull requests as a triage surface

**PRs as a request surface: no.** External PRs are reviewed like any other change (see [CONTRIBUTING.md](../../CONTRIBUTING.md)); they don't enter the triage queue. `/triage` reads this switch — external PRs only enter the triage queue when it is `yes`.

When set to `yes`, PRs run through the same labels and states as issues, using the `gh pr` equivalents:

- **Read a PR**: `gh pr view <number> --comments` and `gh pr diff <number>` for the diff.
- **List external PRs for triage**: `gh pr list --state open --json number,title,body,labels,author,authorAssociation,comments` then keep only `authorAssociation` of `CONTRIBUTOR`, `FIRST_TIME_CONTRIBUTOR`, or `NONE` (drop `OWNER`/`MEMBER`/`COLLABORATOR`).
- **Comment / label / close**: `gh pr comment`, `gh pr edit --add-label`/`--remove-label`, `gh pr close`.

GitHub shares one number space across issues and PRs, so a bare `#42` may be either: resolve with `gh pr view 42` and fall back to `gh issue view 42`.

## When a skill says "publish to the issue tracker"

Create a GitHub issue.

## When a skill says "fetch the relevant ticket"

Run `gh issue view <number> --comments`.

## Wayfinding operations

Used by `/wayfinder`. The **map** is a single issue with **child** issues as tickets.

- **Map**: a single issue labelled `wayfinder:map`, holding the Notes / Decisions-so-far / Fog body. `gh issue create --label wayfinder:map`.
- **Child ticket**: an issue linked to the map as a GitHub sub-issue (`gh api` on the sub-issues endpoint). Where sub-issues aren't enabled, add the child to a task list in the map body and put `Part of #<map>` at the top of the child body. Labels: `wayfinder:<type>` (`research`/`prototype`/`grilling`/`task`). Once claimed, the ticket is assigned to the driving dev.
- **Blocking**: GitHub's **native issue dependencies**, the canonical, UI-visible representation. Add an edge with `gh api --method POST repos/<owner>/<repo>/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-db-id>`, where `<blocker-db-id>` is the blocker's numeric **database id** (`gh api repos/<owner>/<repo>/issues/<n> --jq .id`, _not_ the `#number` or `node_id`). GitHub reports `issue_dependencies_summary.blocked_by` (open blockers only, the live gate). Where dependencies aren't available, fall back to a `Blocked by: #<n>, #<n>` line at the top of the child body. A ticket is unblocked when every blocker is closed.
- **Frontier query**: list the map's open children (`gh issue list --state open`, scoped to the map's sub-issues / task list), drop any with an open blocker (`issue_dependencies_summary.blocked_by > 0`, or an open issue in the `Blocked by` line) or an assignee; first in map order wins.
- **Claim**: `gh issue edit <n> --add-assignee @me`, the session's first write.
- **Resolve**: `gh issue comment <n> --body "<answer>"`, then `gh issue close <n>`, then append a context pointer (gist + link) to the map's Decisions-so-far.
