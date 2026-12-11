---
name: poteto-help
description: 引导用户完成 pstack 设置、/poteto-mode，以及为任务挑选技能、playbook或原则。带上问题输入 /poteto-help。
disable-model-invocation: true
---

# Poteto help（帮助）

回答用户关于 pstack 的问题，递给他们一条能直接发送的提示词，并链接答案出自的文件。对于求助类问题，不要开始干活。用户问的是怎么做，而一次 pstack 运行会花掉真实 token，所以让他们自己发送那条提示词。

一条要求干活的消息，比如「用 pstack 修这个 bug」，不是求助问题。读 [`poteto-mode`](../poteto-mode/SKILL.md)，在它之下把活干了，并提一次 Custom Mode 能让它保持开启。

本文件把问题映射到持有答案的技能和指南页。那些文件拥有细节。在引用某个文件之前先读你路由到的那个文件，当它与本映射不一致时相信它。这里的链接指向已安装的插件，用户可能打不开，所以给用户该文件的公开副本：`https://github.com/cursor/plugins/blob/main/pstack/` 后接它的路径。

## 弄清他们需要什么

从消息和对话里推断需求。一个点名的情形，比如「哪个技能评审 PR？」，直接转到它的章节。如果需求仍不清楚，问一个带这些选项的选择题，然后只回答他们选中的章节：

- 完成设置
- 用 `/poteto-mode` 开始一个任务
- 为某个情形挑技能
- 修一次跑歪的运行
- 把 pstack 变成我自己的

检查那些会改变答案的状态，且只在确实改变时才提：

- 没有 `~/.cursor/rules/pstack-models.mdc` 表示这位用户还没跑过 `/setup-pstack`，所以每个角色都用默认模型。
- 项目里没有 `verify-*` 技能或其他应用工具，表示智能体没有脚本化的方式驱动应用。当问题关于证明某个改动能用时，提 `/create-verification-skill`。
- 项目里没有形式化验证技能，表示除了测试触达的范围外没有其他属性被检查。当问题关于竞态、不变式或测试很少命中的情形时，提 `/create-formal-verification-skill`。当已有这样一个技能、且它覆盖的代码在它记录的最后同步提交之后变了时，若问题触及那段代码，提 `/maintain-formal-verification-skill`。

当模型规则缺失、且这很要紧时，问用户是否现在就为每个角色挑模型、并设定推理预算。以下情况要紧：用户是新手、问题关于设置或成本、或答案取决于跑哪些模型。每次聊天最多问一次。如果需求也不清楚，就把两个问题一起问。给两个选项：

- 现在：给他们 `/setup-pstack` 去输入，同时也回答他们的问题。
- 以后：回答他们的问题，并加一行说：在他们跑 `/setup-pstack` 之前，每个角色都保留默认模型。

## 完成设置

1. 在聊天里用 `/add-plugin pstack` 安装，或从侧边栏的 Customize 安装。
2. 运行 [`/setup-pstack`](../setup-pstack/SKILL.md)。它询问推理预算，为每个角色映射一个模型，并写一条规则。该规则对新聊天生效。然后它各提供一次为项目生成验证技能和形式化验证技能，除非项目已经有了。
3. 用一个真实任务、`/poteto-mode`、一个目标，以及一个能过能挂的检查来开始。

安装本身不改变任何东西，直到用户调用某个技能。只有 `/setup-pstack` 会从用户的话里加载。[README](../../README.md) 和[指南第 1 页](../../docs/guide/01-setup.md)有细节。按 [`references/prompting.md`](references/prompting.md) 主动提出帮他们把第一条提示词措辞好。

如果担心成本，说明 token 花在哪、怎么少花。pstack 把额外 token 花在子智能体和评审小组上。重跑 `/setup-pstack`，选更小的预算或更便宜的模型。设为 `auto` 或 `inherit-parent` 的角色跑在聊天模型上，当聊天跑在 Auto 或更便宜的模型上时就省 token。把 `/poteto-mode` 留给需要严谨度的活。

pstack 为 Cursor 而造，也能用 `/plugin marketplace add cursor/plugins`、再用 `/plugin install pstack@cursor-plugins` 装进 Claude Code。在那里，每个命令带 `pstack:` 前缀，比如 `/pstack:poteto-mode`。[Claude Code 适配器](../../docs/harness/claude-code.md)映射 Cursor 的名字；需要 Cursor 专属功能（如 Bugbot 或 Automations）的步骤会被跳过，并附一行说明。

其他工具也能读这些技能，因为它们用的是 Agent Skills 格式。但多数工作流技能，包括 `/poteto-mode`、`/how` 和 `/teach`，会派生 Cursor 子智能体，有些带按角色的模型，而 Custom Modes 和 `/loop` 是 Cursor 特性，所以那些部分在那里可能不工作。

## 用 `/poteto-mode` 开始任务

`/poteto-mode` 把任务匹配到一个playbook，把playbook的步骤复制进待办清单，并在步骤需要时运行其他技能。一条好提示词陈述目标和如何判断完成。它不列技能，因为手写的序列容易丢掉或打乱playbook本会保留的步骤。在帮忙措辞前读 [`references/prompting.md`](references/prompting.md)。[指南第 2 页](../../docs/guide/02-poteto-mode.md)有例子。

`/poteto-mode` 是否保持开启，取决于用户怎么启动它：

- 用 Enter 敲 `/poteto-mode`，把技能附加到一条消息上。随着聊天推进它会淡出。
- 在 Mac 上用 Option+Enter，在 Windows 上用 Alt+Enter，或在技能条目里选 Use as Mode，会让它成为 Custom Mode。它在每一轮都留在上下文里，直到用户退出该模式，且不进入随便聊天的轮次。
- Cursor 的文档在 Agents Window 和 CLI 里列出 Custom Modes。在其他地方，每个新任务都以 `/poteto-mode` 开始。

谈到这点时，链接 [Cursor 的技能文档](https://cursor.com/docs/skills)。聊天中途说「新任务」会让该模式匹配一个新playbook。`/poteto-mode` 已经为它playbook步骤派生的子智能体使用 `poteto-agent`。若想让自己派生的子智能体也有同样风格，用 `subagent_type: "poteto-agent"` 派生它。

## 挑技能

默认答案是 `/poteto-mode`，它在步骤需要时会运行其他大多数技能。当用户想要比playbook给的更多或更少某个东西时，直接点名技能。推荐前先读那个技能，并给一条示例提示词。

| 用户想做的事 | 技能 |
|---|---|
| 以严谨度做任何非平凡任务 | [`/poteto-mode`](../poteto-mode/SKILL.md) |
| 在智能体动手前确认它理解了目标和问题 | [`/in-your-own-words`](../in-your-own-words/SKILL.md) |
| 在发送前把提示词改得更深、而非更大：顶尖高手会加什么、他们的原始素材和方法、以及一个外部检查。它返回提示词、不做任务 | [`/sharpen`](../sharpen/SKILL.md) |
| 学会描述所造之物的专家术语，包括从邻近领域借的词，每个引用来源都核实过，并用这些词重写他们的描述 | [`/reframe`](../reframe/SKILL.md) |
| 知道代码现在怎么运作，或新代码该放哪 | [`/how`](../how/SKILL.md) |
| 知道代码为什么长这样，或某个数字从哪来 | [`/why`](../why/SKILL.md) |
| 平实地理解一个改动或子系统 | [`/teach`](../teach/SKILL.md) |
| 快速同步自己最近在某个话题上的工作 | [`/recall`](../recall/SKILL.md) |
| 快速同步这次聊天自用户上一条消息以来的变化，用平实文字和小幅图示，列出每件等他们决策的事、且仅凭回复就能决定 | [`/ketchup`](../ketchup/SKILL.md) |
| 像 `/ketchup` 那样快速同步，但用一段带字幕的幻灯片短视频，把待决策事项作为文字放在下方 | [`/ketchup-video`](../ketchup-video/SKILL.md) |
| 知道一个小 diff 可能在它之外破坏什么 | [`/blast-radius`](../blast-radius/SKILL.md) |
| 在跨越函数边界的代码之前定下类型和模块形态 | [`/architect`](../architect/SKILL.md) |
| 对同一简报拿到数份尝试、并入最好的一份 | [`/arena`](../arena/SKILL.md) |
| 作为云端智能体跨切片并行检查、或让 worker 竞赛 | [`/swarm`](../swarm/SKILL.md) |
| 让不同模型评审一个 diff 并试图破坏它 | [`/interrogate`](../interrogate/SKILL.md) |
| 当有便宜的本地测试时，以测试先行修 bug | [`/tdd`](../tdd/SKILL.md) |
| 对 `.ts` 或 `.tsx` 工作应用 TypeScript 规则 | [`/typescript-best-practices`](../typescript-best-practices/SKILL.md) |
| 评审前清掉注释，用一个没写过它们的人来评审 | [`/no-comments`](../no-comments/SKILL.md) |
| 去掉散文里的 AI 痕迹 | [`/unslop`](../unslop/SKILL.md) |
| 按标准写文档、RFC、README、PR 描述或提交信息 | [`/technical-writing`](../technical-writing/SKILL.md) |
| 用平实的话再听一遍上一条回复 | [`/bro`](../bro/SKILL.md) |
| 给智能体一条脚本化方式驱动应用、证明行为 | [`/create-verification-skill`](../create-verification-skill/SKILL.md) |
| 让验证技能及其功能地图重新与应用一致 | [`/maintain-verification-skill`](../maintain-verification-skill/SKILL.md) |
| 形式化验证竞态、不变式或测试很少命中的其他属性 | [`/create-formal-verification-skill`](../create-formal-verification-skill/SKILL.md) |
| 在被覆盖代码变化后让形式化验证回到一致，并弄清一次失败是漂移还是 bug | [`/maintain-formal-verification-skill`](../maintain-formal-verification-skill/SKILL.md) |
| 把 TLA+ 模型或 Lean 4 证明画成 Mermaid 图，给出到每处规则破坏或未证明缺口的最短路径 | [`/statechart`](../statechart/SKILL.md) |
| 在报告或依据一个性能数字行动前审查它 | [`/benchmark-checklist`](../benchmark-checklist/SKILL.md) |
| 跑一个大型或跨领域改动，或一个要离开一段时间后再评审的改动 | [`/figure-it-out`](../figure-it-out/SKILL.md) |
| 在运行中保留决策日志，之后评审它 | [`/show-me-your-work`](../show-me-your-work/SKILL.md) |
| 为每个角色挑模型、并设定推理预算 | [`/setup-pstack`](../setup-pstack/SKILL.md) |
| 把自己的工作习惯变成个人 mode 技能 | [`/automate-me`](../automate-me/SKILL.md) |
| 把一次完成的任务带来的教训变成技能修改 | [`/reflect`](../reflect/SKILL.md) |
| 阻止智能体在这个仓库里重复同样的错误 | [`/correct`](../correct/SKILL.md) |
| 审查面向智能体的散文，用代码和检查替换可执行规则，并用盲法消融裁掉其余部分 | [`/no-prose`](../no-prose/SKILL.md) |
| 做一个页面，让它的按钮通过 webhook 唤醒 Grok Bot | [`/make-bot-ui`](../make-bot-ui/SKILL.md) |
| 在 pstack 里找到方向 | `/poteto-help` |

如果本文件旁边某个技能目录没在表里，读它的 frontmatter 并按其 description 路由。`principle-*` 目录在下面的原则里覆盖。

容易混淆的：

- `/how` 解释代码做什么。`/why` 解释原因。`/teach` 跑其中一个或两个，并平实解释结果。
- `/arena` 给每个 worker 同一简报、并入最好的部分。`/swarm` 把工作切成片或做竞赛，返回一份报告。
- `/interrogate` 评审 diff。`/blast-radius` 找 diff 之外的破坏，并证明让改动安全的那一个事实。
- `/recall` 跨最近聊天重建上下文。`/ketchup` 只覆盖这次聊天自用户上一条消息以来。恢复某一具体聊天或分支属于 Session pickup playbook。
- `/figure-it-out` 设计一次严谨的运行。Autonomous run playbook把一个任务推到完成条件。
- `/correct` 从智能体反复犯的错出发、把修复编码进去。`/no-prose` 自上而下审查现有文档、规则和技能，删掉没通过盲法消融的散文。

不在 pstack 里：

- `/deslop`、`control-cli` 和 `control-ui` 随 `cursor-team-kit` 插件提供。
- `/loop` 和 `/create-skill` 是 Cursor 内置。
- pstack 没有 `/orchestrate` 技能。如果斜杠菜单里出现 `/orchestrate`，那是另一个插件提供的。

## playbook与原则

playbook是 `/poteto-mode` 内部的步骤清单，不是技能，所以没有斜杠命令。在 `/poteto-mode` 里，描述任务就会选中一个，而这些短语直接点名一个：

- 「babysit this pr」或「check on pr 123」运行 Babysit。它把 PR 推到可合并状态就停下。除非用户要求合并、落地或交付，否则它不合并。
- 「land the stack」运行 Shipping。
- 「take over this branch」运行 Session pickup。
- 「pause safely」运行 Pause safely。
- 「full autopilot on this queue」运行 Autopilot-full。「autopilot, don't merge」运行 Autopilot-stack。
- 「run the eval playbook」运行 Eval。

不带 `/poteto-mode` 时，像「babysit this pr」这样的短语可能启动 Cursor 自己做同一件事的技能。[`poteto-mode`](../poteto-mode/SKILL.md) 的 Playbooks 一节列出每个playbook。[指南第 6 页](../../docs/guide/06-verify-and-ship.md)覆盖开 PR、看护和落地 PR。

pstack 没有规划技能。Cursor 的 Plan Mode 与它并用。对于跨阶段或叠 PR 的工作，向 `/poteto-mode` 要一份计划会运行 [Multi-phase plan playbook](../poteto-mode/playbooks/multi-phase-plan.md)，它写出计划但不实现。对于设计问题，Prototype playbook或 `/architect` 先用代码定下来。

原则是一些单条规则的技能，`/poteto-mode` 读取它们并在回复里引用。用户很少直接调用；他们用名字来引导，比如「apply prove it works. show me the real output.」。输入 `/principle-<name>` 仍可按需加载一个。[指南第 8 页](../../docs/guide/08-principles.md)列出它们。

## 修一次跑歪的运行

| 症状 | 修法 |
|---|---|
| 模式几轮后就不再生效 | 它是用 Enter 启动的。把它作为 Custom Mode 启动，或每个任务都以 `/poteto-mode` 开始。 |
| 一个问题被当成上一个任务的下一步 | 说「new task」，或说明这一轮不需要该模式。 |
| 换了新模型却没效果 | `/setup-pstack` 的规则对新聊天生效。开一个新聊天。 |
| 运行比预期费钱 | 见「完成设置」下的成本段落。 |
| 某技能没有自行加载 | 只有 `/setup-pstack` 会从用户的话里加载。其他技能在用户敲出它们、或 `/poteto-mode` 运行它们时加载，而后者不会运行每个技能。 |
| 并行智能体互相覆盖 | 给每个智能体自己的 worktree，或作为云端智能体运行，它们各有一台机器。 |
| 通宵运行有进展却没完成任何东西 | `/loop` 需要一个能过能挂的检查，而不是一段时长。见[指南第 7 页](../../docs/guide/07-overnight.md)。 |
| 回复凭绿色构建就宣称成功 | 索要真实的命令、流程、存储值或性能剖析。那就是 prove-it-works 原则。 |

对于跑偏的运行，[`references/prompting.md`](references/prompting.md) 有一行式的引导。[指南第 10 页](../../docs/guide/10-recipes-and-pitfalls.md)有更多坑和值得照抄的配方。

## 把 pstack 变成我自己的

- [`/automate-me`](../automate-me/SKILL.md) 从用户自己的历史起草一份个人 mode 技能，与 `/poteto-mode` 并用。
- 一次会话后用 [`/reflect`](../reflect/SKILL.md)，把教训变成用户批准的技能修改。
- `/poteto-mode write a skill for <workflow>` 运行编写playbook。评测playbook在盲法下测试一次技能改动。
- 修一个行为不端的技能，在它自己的 PR 里改，而不是在它出错的那个功能工作里改。

[指南第 9 页](../../docs/guide/09-make-it-yours.md)覆盖以上每一项。

## 回复

先给答案。代码块里最多给一条示例提示词，合适时改编自 [`references/recipes.md`](references/recipes.md)，然后给那个文件的链接。保持简短，除非用户要整张映射。