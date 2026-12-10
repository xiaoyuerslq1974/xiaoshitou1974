### 开一个 PR

在每个其他 playbook 结束时调用。

从一个基于 trunk 的 git worktree 工作，把无关的工作排除在外。rebase 成细小的、可落地的提交。提交前用 `cursor-team-kit` 的 `/deslop` 过一遍 diff。

标题：`type(scope): subject`，当一个符号承载了该改动时就点出那个真实符号。正文：一份 40 行以内的、一分钟的简报，按以下 `##` 标题顺序，去掉空的那些：`## Why`、`## What changed`、`## Scope`、`## Tradeoffs`（只写评审者否则会问的、被否决的备选）、`## Blast Radius`、`## Verification`。

按 base 分支叠加后续改动。通过本次运行的 PR 工具以 `draft: false` 开好就绪的 PR。没有该工具时，用不带 `--draft` 的 `gh pr create`，或在 Origin 的 CLI 能解析该仓库时用 `origin pr create --status open`。开 PR 不会启动 babysit。
