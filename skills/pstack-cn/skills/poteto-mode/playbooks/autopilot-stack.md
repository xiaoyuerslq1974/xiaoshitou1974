### Autopilot-stack

运行 Autopilot-full playbook，但不要合并。

1. **替代第 5 步，停在"已验证"。** 当每个 PR 在其当前头提交上已验证且全绿时停止，然后把 PR 交给操作者。交接之后，未经操作者同意，任何人不得推送。每一次循环 tick 的提示词都要点名这个文件，这样每个 tick 都能看到"不合并"规则。
2. **只在一个 PR 建立在另一个 PR 之上时才叠加它。** 这是第 3 步唯一的例外。按 `playbooks/opening-a-pr.md`，把该 PR 基于另一个 PR 的分支而非 trunk。替代第 2 步的 rebase 到 trunk，每个 PR rebase 到它的父 PR 分支，而整叠的根 rebase 到 trunk。下层 PR 出现新的头提交时，会重叠其上方的 PR；一个 `git patch-id` 在重叠后未变的 PR，保留它原有的结论。

**回复：** 列出每个 PR 及其结论，代替"已合并了什么"。
