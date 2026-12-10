### Worktree 与模拟器清理

1. 快照并审计。记录 `df -h /`，然后运行 `scripts/worktree-audit.sh [-b <pr-base-ref>] [repo-path]`（principle-build-the-lever）。不带 `-b` 时它用 `MERGED` 对照 `origin/HEAD`，所以当 PR  targeting 另一条分支时，传 `-b origin/<branch>`。它从 `git worktree list` 读取路径，绝不手工输入，因为手输的 `myrepo-worktrees/x` 会漏掉位于 `.cursor/worktrees/myrepo/x` 的那个（principle-encode-lessons-in-structure）。它按大小、存在时长、合并状态、未提交工作、PR 状态和最近碰过它的对话，对每个 worktree 分类，并建议一个桶。对话记录扫描很慢，所以放到后台。
2. 桶只是建议，不是许可。固定（pinned）的对话和活跃的对话才是真实产物（principle-prove-it-works）。从用户或侧边栏取得那个集合，并交叉核对每个候选。这个杠杆曾把一个用户固定的 worktree 标成 `safe`，所以固定的集合说了算。
3. 删除前先核实使用情况。对每一个 `verify-recent-chat` 行、或任何你怀疑的对象，派生子智能体去读对话记录并报告该对话是否被固定或仍在进行、以及它触及哪些 worktree（principle-guard-the-context-window，对话记录属于批量）。一个固定的对话会通过后台子智能体把 arena 和复现用的树派生到兄弟 worktree 里，即使它们的名字从未出现在侧边栏，那些也在使用中。按 Subagents 一节为每个子智能体按工作挑选推理档。
4. 面对不可逆的损失要暂停。`wip:N` 表示 N 处被跟踪的未提交编辑。先展示 diff 并取得决定，因为删除一个干净的 worktree 可以从它的分支恢复，但未提交的工作就没了。`scratch:N` 是未被跟踪的一次性文件，可安全丢弃，但要说出文件名。按 Autonomy，干净、已合并、且未使用的就继续。`wip` 和使用中的要暂停。
5. 修剪确认的集合。逐个路径执行 `git worktree remove --force <path>`。如果目录因被忽略的构建产物而残留，就 `rm -rf` 它，然后 `git worktree prune`。分支引用会保留，所以没有提交丢失。用 `df -h /` 确认并重新列出。
6. 模拟器和其他可回收项。模拟器通常是下一个最大的收获。`xcrun simctl --set testing delete all`（XCTestDevices 克隆）、`xcrun simctl delete unavailable`，以及 `xcrun simctl runtime list` 然后对旧 runtime 执行 `runtime delete <id>`。更多按需：Xcode 的 `DerivedData` 和 `iOS DeviceSupport`、`~/Library/Application Support/Cursor`（`state.vscdb.backup`，以及当某个 `<root>` 以你作为工作区打开的文件夹命名而膨胀时的 `snapshots/roots/<root>`）、包缓存（pnpm、uv、brew、yarn）。只清理用户没说要保留的缓存。

这是唯一一个会删除用户状态、且没有代码评审来抓失误的 playbook，所以上面的门控就是评审。

**回复：** 前后的 `df -h /` 及回收的空间、被修剪的 worktree，以及每个被保留项的一行原因（被哪个对话使用，或有未提交工作）。
