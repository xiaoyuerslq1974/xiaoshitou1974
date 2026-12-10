# Claude Code 中的 pstack

pstack 技能用的是 Cursor 的名称。在 Claude Code 中，每个会话读一次这个文件，然后用下面的表格把技能里每个 Cursor 名称映射出来。`<pstack>` 指存放 `skills/` 和 `docs/` 的那个文件夹。如果某个 Cursor 字段没有对应的行，就去掉它并说明。绝不传递工具 schema 拒绝的字段或值。

## 工具

| Cursor | Claude Code |
| --- | --- |
| `Task` | `Agent` |
| `AskQuestion` | `AskUserQuestion`。在 `-p` 模式下它不存在，所以用纯文本提问。 |
| 打开一个 todolist，或把步骤复制进 todolist 工具 | 如果会话提供 `TodoWrite` 就用它。否则把列表留在你的回复里，并在每个阶段更新它。 |
| 运行另一个 pstack 技能（`/name` 或"**name** 技能"） | `Read` `<pstack>/skills/<name>/SKILL.md` 并遵循它。`Skill` 工具会拒绝大多数 pstack 技能。当你让用户去输入它时，写成 `/pstack:<name>`。 |
| `Grep`、`Glob` | 当会话没有 `Grep` 或 `Glob` 时，用带 `rg` 的 `Bash`。 |

## 子智能体字段

| Cursor | Claude Code |
| --- | --- |
| `subagent_type: generalPurpose` | `subagent_type: "general-purpose"` |
| `poteto-agent`、`comment-sicko` | `pstack:poteto-agent`、`pstack:comment-sicko` |
| `poteto-agent` 文件里的 `model:` 行 | 它装的是一个 Cursor slug。在每一次派生 `pstack:poteto-agent` 的 `Agent` 调用上传递 `model` 和 `effort`，按模型表映射，这样那个 slug 永远不会到达 API。 |
| `readonly: true` | `subagent_type: "Explore"`。它保留了 `Bash`，所以简报里还要说"不要编辑文件"，并且事后检查 `git status`。 |
| `readonly: false` | `general-purpose`。它保留会话的 MCP 服务器。 |
| `environment: "cloud"` | `isolation: "worktree"`。说清工作者要 checkout 的分支或提交。 |
| `environment: "local"` | 省略。 |
| `cloud_base_branch: <b>` | 告诉工作者先 checkout `<b>`。 |
| `run_in_background: true` | 省略。子智能体默认在后台运行，完成时通知你。 |
| `resume` | 派生一个新智能体，把先前的结果粘贴进它的简报。 |
| `file_attachments` | 在简报里列出这些路径。 |

## 模型

| Cursor | Claude Code |
| --- | --- |
| `claude-<family>-<version>-<effort>[-fast]`，比如 `claude-opus-5-5-xhigh` | `model: "opus"` 和 `effort: "xhigh"`。`model` 只接受 `opus`、`sonnet`、`haiku`、`fable`。去掉 `-fast`。 |
| 一个 `gemini-*` 或其他非 Claude slug | 省略 `model`，让智能体运行在会话模型上，并说明这一点。 |
| `auto` 或 `inherit-parent` | 省略 `model`。 |
| `pstack-models.mdc` 规则 `~/.cursor/rules/pstack-models.mdc` | `~/.claude/rules/pstack-models.md`。Claude Code 把它加载进每个新会话，所以它的角色行已经在上下文里。如果没有，就读这个文件。如果文件或某个角色行缺失，就用技能的默认 slug。 |
| 角色值 `<model> <effort>`，比如 `opus high` | `model: "opus"` 和 `effort: "high"`。 |

## setup-pstack

Claude Code 把 `~/.claude/rules/` 里的每个 `.md` 文件加载进每个新会话，所以 `setup-pstack` 把它的规则写在那里。遵循它的步骤，并做这些改动：

- 检测。检测到的模型就是 `Agent` 工具 schema 列出的 `model` 值，每个都带一个来自其 `effort` 值的推理档。把一个真实模型写成 `<model> <effort>`，比如 `opus xhigh`。推理档是最后一个 token，所以预算那一步照原样可用。
- 默认值。用上面的行映射每个默认 slug：`claude-opus-5-5-xhigh-fast` 是 `opus xhigh`，`claude-opus-5-5-high-fast` 是 `opus high`，`claude-fable-5-2-high` 是 `fable high`，而 `gemini-4-neon-xhigh` 是 `inherit-parent`。
- 写入。写 `~/.claude/rules/pstack-models.md`，不带 frontmatter，然后是注释行、`# budget` 行，以及第 5 步里每个角色一行。覆盖整个文件。绝不要把角色行放进 `CLAUDE.md` 或 `AGENTS.md`。

## 路径

| Cursor | Claude Code |
| --- | --- |
| `.cursor/skills/`、`~/.cursor/skills/` | `.claude/skills/`、`~/.claude/skills/` |
| `~/.cursor/plugins/`、`.cursor-plugin/plugin.json` | `~/.claude/plugins/`、`.claude-plugin/plugin.json` |
| `.cursor/rules/*.mdc`，始终生效的规则 | `CLAUDE.md`，若无 `CLAUDE.md` 则用 `AGENTS.md`。Claude Code 从不读取 `.mdc` 文件。模型规则是例外。见"模型"。 |
| `https://github.com/cursor/plugins/blob/main/pstack/<path>` | 当该文件存在时是 `<pstack>/<path>`。插件随附技能、`docs/guide/` 和 `README.md`。读本地副本，绝不去抓取它。当用户需要链接时，把 URL 给用户。 |
| `~/.cursor/projects/<slug>/agent-transcripts/` 里的对话记录 | `~/.claude/projects/<slug>/<session>.jsonl`。slug 是工作区路径，其中每个 `/` 和 `.` 都换成 `-`，所以 `/Users/you/proj` 是 `-Users-you-proj`。直接位于该文件夹里的最新 `.jsonl` 就是当前会话。它的 `<session>/subagents/` 文件夹存放子智能体的对话记录。只读这个工作区的文件夹。 |

## Cursor 专属功能

Claude Code 没有 Cursor Automations、Bugbot、Cursor 云端智能体或内置 PR 工具。当某一步需要其中之一时，在你的回复里放一行 `Skipped in Claude Code: <step>. <reason>.`，然后继续下一步。不要停、不要问、不要重试。当后面的步骤需要被跳过的那一步产生的东西，比如一个 URL 或一个 key，就留一个占位符，并在那一行里点名它。

| Cursor | Claude Code |
| --- | --- |
| Cursor Automations：routines、`update_state` 例程调用、`api2.cursor.sh/automations` webhook、routine 唤醒，以及 `SendToUser` 密钥请求 | 用那一行跳过。 |
| Bugbot | Bugbot 在 GitHub PR 上的评论就是普通的评审线程，所以用该步骤给出的 forge 命令分诊它们。当 PR 没有 Bugbot 检查或评论时，跳过那些启动、等待或配置 Bugbot 的步骤。 |
| Cursor 云端智能体 | `environment: "cloud"` 映射为一个 worktree，见"子智能体字段"。跳过那些需要云端智能体本身的步骤，比如它的仪表盘状态或它自己的机器。 |
| 内置 PR 工具 | 用该步骤给出的 forge 命令，比如 `gh pr create`。这不算跳过，所以不要写那一行。 |
