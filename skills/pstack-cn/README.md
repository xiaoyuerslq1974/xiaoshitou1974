# pstack

我是 [poteto](https://x.com/poteto)。我不是总统也不是 CEO，但我在 Meta、Netflix 和 Cursor 处理过数百万行代码。我也是 React 核心团队成员，参与构建和维护 React Compiler。

越来越多的人觉得 AI 写出的代码满是垃圾（slop）。我同意。我不想让交付看起来像二十个垃圾艺术家组成的团队。只追求吞吐量不是我向往的目标。想快，先往深里走。

**pstack 就是我的答案。** 这些就是我每天在 Cursor 用来交付高质量代码的同一批技能。它把 Cursor 变成一个真正的工程团队。目标不是把代码行数最大化——恰恰相反。pstack 帮你写得更少，但质量更高。

**pstack 给你无畏的并行能力。** 当你能在一个智能体身上深入下去、并信任它写出良好且可验证的代码时，你才能真正有信心地并行。用 `poteto-mode` 启动多个智能体，相信它们会把严谨的工程原则用到工作上。

**Cursor 让你兼得各家之长。** 每个前沿模型都有自己的强项和弱点。pstack 可以搭配任意模型。事实上，我的很多技能都用多模型工作流，来发挥每个模型独特的长处。

fork 它，改进它，把它变成你的。欢迎 PR！

## 安装

```bash
/add-plugin pstack
```

在 Claude Code 里：

```bash
/plugin marketplace add cursor/plugins
/plugin install pstack@cursor-plugins
```

Claude Code 默认对第三方 marketplace 关闭自动更新，所以 pstack 会停留你安装的那个版本。要打开自动更新，运行 `/plugin`，打开 **marketplaces** 标签页，选中 `cursor-plugins`，然后选择 **enable auto-update**。要手动更新一次，运行 `claude plugin update pstack@cursor-plugins`。

Claude Code 会给插件命令和智能体加前缀，所以 `/poteto-mode` 变成 `/pstack:poteto-mode`。[Claude Code 适配器](./docs/harness/claude-code.md)映射了其他所有 Cursor 名称。在 Claude Code 里，`/pstack:setup-pstack` 会把你的模型选择写入 `~/.claude/rules/pstack-models.md`，而需要 Cursor 专属功能（如 bugbot 或 automations）的步骤会被跳过，并附一行说明。

Claude Code 会安装一份生成的 pstack 副本，包括这份 readme 和指南，来自仓库根目录的 [`harness/pstack/`](https://github.com/cursor/plugins/tree/main/harness/pstack)。改动 pstack 之后，从仓库根目录运行 `node scripts/generate-pstack-harness-trees.mjs` 并提交结果。生成副本过期时 CI 会失败。

## 开始上手

两步：

1. 运行 [`/setup-pstack`](./skills/setup-pstack/SKILL.md)，选一个推理预算，再选择你想用哪些模型。
2. 做任何需要严谨性的事情时，都用 [`/poteto-mode`](./skills/poteto-mode/SKILL.md)。

第一次来？[pstack 指南](./docs/guide/README.md)会带你走完第一个真实任务，从安装和提示词，到验证和通宵运行。卡住了，或不确定该用哪个技能？问 [`/poteto-help`](./skills/poteto-help/SKILL.md)。

就这样。其他技能都是场景化的，模式技能会按需替你调用它们。开箱即用时，代码委派（feature、refactoring、bug fix、perf、hillclimb）、行文和判断都走 xhigh 档的 opus 5.5，没有任何角色运行在 xhigh 之上。在评审团之外，fable 5.2 只在你点名它、或同一份简报的两次 opus 5.5 运行都失败后才会运行。默认评审团是 fable 5.2 / opus 5.5 / gemini 4 neon。[`/setup-pstack`](./skills/setup-pstack/SKILL.md)可以改动其中任何一项。

## 用法

在任务一开始就使用 [`/poteto-mode`](./skills/poteto-mode/SKILL.md)。它读取你的请求，从一组 playbook 里做选择，并在步骤需要时运行其他技能。

在输入任务之前，先从 `/` 菜单里挑 `/poteto-mode`，这样 Cursor 会把这个技能附加到这条消息上。

### 直接用 [`/poteto-mode`](./skills/poteto-mode/SKILL.md)

这个技能是主入口。每当我需要智能体做严谨的工程工作时就用它。它自带 22 个 playbook：

```
/poteto-mode this pr has a subtle bug where the scroll drifts every 750ms even when idle. repro
first, then fix and verify.
```

```
/poteto-mode i'm going to bed. land the stack even if ci flakes. i want everything merged by
morning.
```

<details>
<summary>22 个 playbook</summary>

| playbook | 适用场景 |
|---|---|
| [investigation](./skills/poteto-mode/playbooks/investigation.md) | 一个只读问题。x 是怎么工作的，y 为什么这样构建，我们确定吗。 |
| [bug fix](./skills/poteto-mode/playbooks/bug-fix.md) | 复现一个缺陷、找到根本原因，并用运行时证据修复。 |
| [perf](./skills/poteto-mode/playbooks/perf-issue.md) | 追踪一次可测量的变慢，并对照基线改进它。 |
| [hillclimb](./skills/poteto-mode/playbooks/hillclimb.md) | 对照一个目标，对一个指标做持续、科学的改进，循环提出假设并做前后测量，每个被接受的收益提交一次。 |
| [runtime forensics](./skills/poteto-mode/playbooks/runtime-forensics.md) | 从插桩数据诊断一个活着的症状（泄漏、空闲时 CPU 空转、卡顿）。 |
| [trace forensics](./skills/poteto-mode/playbooks/trace-forensics.md) | 诊断一份捕获的性能剖析产物（cpuprofile、trace、spindump、堆快照）。 |
| [feature](./skills/poteto-mode/playbooks/feature.md) | 新的或改变的行为，从一个指定的数据结构出发构建。 |
| [refactoring](./skills/poteto-mode/playbooks/refactoring.md) | 保持行为不变的、对结构或形态的改动。 |
| [prototype](./skills/poteto-mode/playbooks/prototype.md) | 一次性的草图，用来低成本地做一个设计或行为决策，或通过观察来定下一个经验性分歧。 |
| [visual parity](./skills/poteto-mode/playbooks/visual-parity.md) | 两个实现之间逐像素一致的 UI 等价性。 |
| [authoring a skill](./skills/poteto-mode/playbooks/authoring-a-skill.md) | 编写或编辑一个 SKILL.md。 |
| [eval](./skills/poteto-mode/playbooks/eval.md) | 以盲法测试一次技能或提示词改动如何影响智能体行为。 |
| [babysit](./skills/poteto-mode/playbooks/babysit.md) | 把一个 PR 或一叠 PR 推进到可合并状态：冲突、评审线程、CI。 |
| [shipping](./skills/poteto-mode/playbooks/shipping.md) | 独立验证一个全绿的技术栈，然后默认通过 GitHub（可用时通过 origin）自底向上落地这段连续的、已验证的提交。 |
| [autonomous run](./skills/poteto-mode/playbooks/autonomous-run.md) | 驱动一个长任务直到完成，中途不停。 |
| [autopilot-full](./skills/poteto-mode/playbooks/autopilot-full.md) | 让多个独立 PR 运行到合并，每个 PR 一个负责人。一个 swarm 验证每个代码就绪的头提交，之后对该补丁的每次改动都会得到一次全新检查。 |
| [autopilot-stack](./skills/poteto-mode/playbooks/autopilot-stack.md) | autopilot-full 但不合并。构建并验证 PR 供操作者评审和落地，一个 PR 只叠加在它所依赖的 PR 之上。 |
| [session pickup](./skills/poteto-mode/playbooks/session-pickup.md) | 恢复或接管前一个智能体进行到一半的工作。 |
| [pause safely](./skills/poteto-mode/playbooks/pause-safely.md) | 干净地挂起进行中的工作，以便稍后恢复。 |
| [multi-phase plan](./skills/poteto-mode/playbooks/multi-phase-plan.md) | 跨阶段或跨叠加 PR 的工作。 |
| [worktree cleanup](./skills/poteto-mode/playbooks/worktree-cleanup.md) | 通过清理已合并或废弃的 worktree 和过期的 iOS 模拟器来回收磁盘，带安全门控。 |
| [opening a pr](./skills/poteto-mode/playbooks/opening-a-pr.md) | 从一组细小的、有序的提交开启一个就绪的 PR，使用 conventional commits 标题和简报式的正文。在每个其他 playbook 结束时调用。 |

</details>



调用时它会：

1. 把你的任务匹配到一个 [playbook](./skills/poteto-mode/playbooks/)，打开一个 todo 列表，最前面的几项就是逐字复制而来的该 playbook 的步骤。
2. 在这些步骤触发时路由到其他技能。
3. 写出去掉 AI 味、面向使用者和维护者的回复。

完整规则和 playbook 在 [`skills/poteto-mode/SKILL.md`](./skills/poteto-mode/SKILL.md)。

要让 [`/poteto-mode`](./skills/poteto-mode/SKILL.md) 跨回合保持开启，从 `/` 菜单选中它，然后按 option+enter（mac）或 alt+enter（windows）而不是 enter。这会让它成为一个[自定义模式](https://cursor.com/docs/skills#using-a-skill-as-a-custom-mode)，Cursor 在智能体窗口和 CLI 里提供该模式。它会每一回合都留在上下文里，直到你退出该模式。直接按 enter 只会把它附加到一条消息上。

[`/poteto-mode`](./skills/poteto-mode/SKILL.md) 与 Cursor 的 `/loop` 命令配合得极好。你可以让 Cursor 连续工作好几个小时而不牺牲严谨性。

## 技能

当某个步骤需要时，[`/poteto-mode`](./skills/poteto-mode/SKILL.md) 会替你运行其中大多数（`why`、`architect`、`arena`、`swarm`、`interrogate`、`unslop`、`no-comments`、`technical-writing`、`tdd`，以及那些 principles）。下面这张表是给想直接单独调用的情况：

```
/how do we cancel runs? do we have an n+1 when we look up every run to cancel?
```

```
/interrogate review this pr.
```

<details>
<summary>全部技能</summary>

| 技能 | 何时使用 |
|---|---|
| [`/poteto-mode`](./skills/poteto-mode/SKILL.md) | 任何非平凡任务的默认入口。 |
| [`/poteto-help`](./skills/poteto-help/SKILL.md) | 你刚接触 pstack，或不确定该用哪个技能、playbook 或原则。它会弄清你想做什么，回答那部分，再递给你一条可以输入的提示词。只在你输入 `/poteto-help` 时运行。 |
| [`/in-your-own-words`](./skills/in-your-own-words/SKILL.md) | 你想让智能体在动手之前，先复述你的目标和问题。只在你输入 `/in-your-own-words` 时运行。 |
| [`/sharpen`](./skills/sharpen/SKILL.md) | 你想在发送前把一条提示词做得更深、而不是更大：一位顶尖专业人士会做而你没要求的那些事、他们会从哪些原始材料入手、他们的方法和工具，以及一次确认结果正确的外部检查。它会交回重写后的提示词，其中要求智能体对任何实验能定的选择先做原型，把产品和偏好层面的选择留给你。它不执行任务。只在你输入 `/sharpen` 时运行。 |
| [`/reframe`](./skills/reframe/SKILL.md) | 你说不出自己在构建什么，所以没法清楚地向智能体提出要求。它从你的文件和你自己的话出发。如果它们可能描述不止一个问题，它会列出可能是的那两三个，附上区分 each 的迹象，并挑出最可能的一个。然后给出 8 到 12 个专家术语，按它们会多大程度改变你所构建的东西排序，每个都对应到你描述里提到的那部分，以及一个它核对过链接的真实项目。它从用其他名字解决同一问题的 2 到 3 个相邻领域借用术语，说明每种类比在哪里失效，然后用新词重写你的描述。只在你输入 `/reframe` 时运行。 |
| [`/how`](./skills/how/SKILL.md) | 你想了解某个子系统是怎么工作的。 |
| [`/why`](./skills/why/SKILL.md) | 你想知道某样东西为什么这样构建。它从记录而非代码中回答：引入它的提交和 PR 讨论，以及之后每一次改动；当线索稀少时还会查其他来源。它引用作者写下的话、标注自己的推断，并说明记录没有回答什么。 |
| [`/recall`](./skills/recall/SKILL.md) | 你要开始或恢复工作，想用你自己的聊天记录和共享记录，把某个主题最近的上下文重建起来，交回一份紧凑的当前状态简报。 |
| [`/ketchup`](./skills/ketchup/SKILL.md) | 你想知道自你上一条消息以来这次对话里变了什么，用大白话和小图表示，每一件等你决定的事都列出来，并且仅凭回复就能拍板——哪怕因此回复很长。 |
| [`/ketchup-video`](./skills/ketchup-video/SKILL.md) | 你想把 `/ketchup` 的追进度变成一个带字幕的幻灯片短视频，等你处理的调用以文字形式放在视频下方。 |
| [`/blast-radius`](./skills/blast-radius/SKILL.md) | 你有一个看起来很小的改动，想知道它还可能破坏什么，并且它之所以安全的那一个事实是靠运行代码证明的，而不是嘴上说的。 |
| [`/architect`](./skills/architect/SKILL.md) | 你即将写一段跨越函数边界的代码，想先把调用方的用法、类型和模块形态确定下来。 |
| [`/arena`](./skills/arena/SKILL.md) | 你想对同一件事做 N 次并行尝试，然后取各家精华。 |
| [`/swarm`](./skills/swarm/SKILL.md) | 你想让 N 个并行的智能体覆盖不同的切片或竞速方案，然后产出一份汇总报告。 |
| [`/interrogate`](./skills/interrogate/SKILL.md) | 你有一个 diff，想让不同的模型试着攻破它，只保留被某次运行证实的发现。 |
| [`/automate-me`](./skills/automate-me/SKILL.md) | 你想拥有一个自己的 `-mode` 技能，它根据你实际的工作方式起草出来。 |
| [`/make-bot-ui`](./skills/make-bot-ui/SKILL.md) | 你想要一个页面或仪表盘，其按钮通过 webhook 唤醒一个 Grok Bot，包括 sender-key 的交接和 Tailscale。 |
| [`/setup-pstack`](./skills/setup-pstack/SKILL.md) | 你想选择 pstack 每个角色用哪个模型。它检测你可用的模型并写一条配置规则。 |
| [`/reflect`](./skills/reflect/SKILL.md) | 一个长任务落地了，你想把其中的做法固化成对技能的编辑。 |
| [`/correct`](./skills/correct/SKILL.md) | 你一直在为同样的错误纠正智能体。它从历史里挖掘错误的类别，在起作用的最高层级逐一修复（先是架构，然后类型、lint 和 CI，再是测试，文档放最后），并维护一张表把每条规则和强制执行它的东西配对。 |
| [`/no-prose`](./skills/no-prose/SKILL.md) | 你想削减面向智能体的 markdown 冗余。它盘点文档、规则和技能，把可强制执行的断言换成代码、类型、lint 或测试，删掉死文字，并去掉那些在盲法消融测试中通不过的残留文本。 |
| [`/teach`](./skills/teach/SKILL.md) | 你想真正理解一个改动或子系统，而不只是被总结。它运行 how + why，并编织出一份通俗解释，一张图一张图地构建。 |
| [`/tdd`](./skills/tdd/SKILL.md) | 你在修一个 bug，而且有一条便宜的本地测试路径。先写失败的测试，再写修复。 |
| [`/benchmark-checklist`](./skills/benchmark-checklist/SKILL.md) | 你跑了一个基准测试，或测出了一个加速比或回归。在你报告或据此行动之前，它先审查这个数字（限制因素、调优、误差、重复运行、端到端相关性）。 |
| [`/no-comments`](./skills/no-comments/SKILL.md) | 评审前去掉注释；派生出 Comment Sicko，修复被接受的发现，并为声称的约束提供编码方案。 |
| [`/typescript-best-practices`](./skills/typescript-best-practices/SKILL.md) | 你在阅读或编辑 TypeScript。它把 type-system-discipline 原则落到具体语法上。 |
| [`/figure-it-out`](./skills/figure-it-out/SKILL.md) | 没有现成的 playbook 合适。它为这个任务设计一套严谨、可审计的 playbook。 |
| [`/show-me-your-work`](./skills/show-me-your-work/SKILL.md) | 你想要一条可评审的决策轨迹。它把决策记录到一个你可以提交的 tsv 里。 |
| [`/create-verification-skill`](./skills/create-verification-skill/SKILL.md) | 你的项目没有脚本化的方式来证明应用行为。它为任意语言或平台生成一个项目本地的 verify 技能，带一张功能地图。 |
| [`/maintain-verification-skill`](./skills/maintain-verification-skill/SKILL.md) | 你 verify 技能的功能地图已经和应用脱节。一次来源梳理 + 一次实跑，最多产出一个经过证实的修正 PR。 |
| [`/create-formal-verification-skill`](./skills/create-formal-verification-skill/SKILL.md) | 测试触达不到那个让竞态、重试、状态机、解析器或不安全代码崩溃的用例。它用合适的工具验证一个属性，并生成一个项目本地的技能，在每次改动时重新检查它。 |
| [`/maintain-formal-verification-skill`](./skills/maintain-formal-verification-skill/SKILL.md) | 你的形式化验证覆盖的代码自上次检查后变了。它更新模型、harness 或属性以匹配代码，重新运行，并说明每次失败到底是验证的漂移还是代码里的 bug。 |
| [`/statechart`](./skills/statechart/SKILL.md) | 拥有该行为或证明的人需要看到它，而不是读一份规格。它检查一个 TLA+ 模型或 Lean 4 证明，把它画成 mermaid，标出每一处规则违反或未证明的缺口，并给出到每个缺口的最短路径。 |
| [`/unslop`](./skills/unslop/SKILL.md) | 你在清理文字。它去除 AI 痕迹。 |
| [`/bro`](./skills/bro/SKILL.md) | 你想用大白话重述上一条消息，不用术语。 |
| [`/technical-writing`](./skills/technical-writing/SKILL.md) | 分层文档标准（Diátaxis + Google developer style + STE + Global English），用于文档、RFC、readme、PR 描述和提交信息。 |

</details>



### 示例

大多数时候，我在任务开始输入 [`/poteto-mode`](./skills/poteto-mode/SKILL.md)，让它路由到某个 playbook。其他技能在步骤需要时触发。有几个我会直接调用。


<details>
<summary>全部示例</summary>

```
bug fix:           /poteto-mode this pr has a subtle bug where the scroll drifts every 750ms even
                   when idle. repro first, then fix and verify.
perf:              /poteto-mode a big list takes a second or two to load even though we virtualize.
                   run a cpu trace and tell me why.
feature:           /poteto-mode build a small feature behind a feature flag. verify it really works.
prototype:         /poteto-mode build two prototypes of the markdown renderer so we can compare.
                   spawn an agent for each.
multi-phase:       /poteto-mode open source these skills as a plugin. nothing internal leaks, work
                   in a temp dir, show me the dependency graph first.
overnight run:     /poteto-mode i'm going to bed. land the stack even if ci flakes. i want
                   everything merged by morning.
babysit:           /poteto-mode check on pr 123. anything outstanding?
visual parity:     /poteto-mode the row spacing is too tall when this flag is on. the second image
                   is correct. repro and fix until it matches.
figure it out:     /poteto-mode i'm stepping away. migrate every caller from the synchronous store
                   to the new async one, keeping behavior identical. i want to trust it was done
                   right when i'm back.
how:               /how do we cancel runs? do we have an n+1 when we look up every run to cancel?
why:               /why is this feature flag not on yet?
architect:         design this instrumentation to be high signal with no false positives. /architect
                   this first.
arena:             /arena take my prompt to the arena verbatim. i want to compare their proposals
                   with yours.
swarm:             /swarm check every package under packages/ against its check.sh. one worker per
                   package. one report.
interrogate:       /interrogate review this pr.
tdd:               /tdd implement
unslop:            can we unslop and tighten the new changes?
reflect:           /reflect that took too long. capture what we learned so the next run doesn't
                   repeat it.
correct:           /correct
no-prose:          /no-prose
show-me-your-work: /show-me-your-work keep a decision trail i can review when i'm back.
automate-me:       /automate-me
help:              /poteto-help which skill should i use to review this branch?
```

</details>

## `poteto-agent` 和 Comment Sicko 子智能体

[`/poteto-mode`](./skills/poteto-mode/SKILL.md) 在接收它的那个对话里运行。那个对话拥有 playbook、todo 列表和每一次子智能体的派生。

pstack 还附带 [`subagent_type: "poteto-agent"`](./agents/poteto-agent.md)，作为运行期间派生出的委派智能体的包装器。它在做任何工作之前，会完整读取 `poteto-mode`，包括它内嵌的原则索引。换成 `generalPurpose` 会跳过这次读取并产生漂移。不要派生 `poteto-agent` 去运行 playbook 本身。

[`/poteto-mode`](./skills/poteto-mode/SKILL.md) 和 [`subagent_type: "poteto-agent"`](./agents/poteto-agent.md) 走的是同一条包装路径。

pstack 还附带 [Comment Sicko](./agents/comment-sicko.md)，一个只读的注释评审者，可通过 `subagent_type: "comment-sicko"` 使用。通常通过 [`/no-comments`](./skills/no-comments/SKILL.md) 调用它，而不是直接调用。

## 原则

24 个简短技能，每个对应一条原则。`poteto-mode` 在行内索引它们，并在任务开始时读取该索引。独立文件的存在，是为了让其他技能能按名字引用某条原则，也让索引能指向每条的完整规则。

<details>
<summary>全部 24 条原则</summary>

| 原则 | 分组 | 规则 |
|---|---|---|
| [laziness-protocol](./skills/principle-laziness-protocol/SKILL.md) | 核心 | 偏向删除，以及能解决问题的最小改动。 |
| [foundational-thinking](./skills/principle-foundational-thinking/SKILL.md) | 核心 | 在写逻辑之前先应用：选好核心类型和数据结构，安排好脚手架与功能的先后顺序，问清并发的行为者共享什么。把数据结构弄对，下游代码自然就清楚了。 |
| [redesign-from-first-principles](./skills/principle-redesign-from-first-principles/SKILL.md) | 核心 | 把需求当作从第一天起就是一条基础假设那样重新设计，而不是硬拼上去。 |
| [attack-the-premise](./skills/principle-attack-the-premise/SKILL.md) | 核心 | 当两个或更多共享同一前提的修复都栽在同一个关卡上时应用。把前提写下来并直接检验它，然后再写一个假设它成立的修复。 |
| [subtract-before-you-add](./skills/principle-subtract-before-you-add/SKILL.md) | 核心 | 先移除负担、冗余的校验器和占位引用，再在更简单的基线上构建。 |
| [minimize-reader-load](./skills/principle-minimize-reader-load/SKILL.md) | 核心 | 数一数从问题到答案之间有几层，以及读者脑中的隐藏状态；折叠只有一个调用方的包装层，缩小可变作用域。 |
| [outcome-oriented-execution](./skills/principle-outcome-oriented-execution/SKILL.md) | 核心 | 在有明确阶段边界的计划性重写和迁移中应用。收敛到目标架构；不要用一次性的兼容代码去维持平滑的中间状态。 |
| [experience-first](./skills/principle-experience-first/SKILL.md) | 核心 | 选让用户愉悦，而不是实现方便；少交付几个精致的功能，胜过多交付几个粗糙的功能。 |
| [exhaust-the-design-space](./skills/principle-exhaust-the-design-space/SKILL.md) | 核心 | 构建 2-3 个相互竞争的原型，在定案前并排比较。 |
| [build-the-lever](./skills/principle-build-the-lever/SKILL.md) | 核心 | 适用于任何非平凡工作，不只是批量工作：编辑、迁移、分析、检查。去构建那个能做它或证明它的工具（codemod、脚本、生成器，或一个让你的子智能体遵循的技能），而不是手工干活。这个工具就是评审者能重新运行的那个产物。 |
| [model-the-domain](./skills/principle-model-the-domain/SKILL.md) | 架构 | 把领域编码进一个结构，而不是散落的条件判断。 |
| [boundary-discipline](./skills/principle-boundary-discipline/SKILL.md) | 架构 | 把守卫集中在系统边界（CLI、配置、网络、外部 API）；信任内部类型，把业务逻辑放在纯函数里。 |
| [type-system-discipline](./skills/principle-type-system-discipline/SKILL.md) | 架构 | 让非法的状态无法表达，给语义化原子类型打品牌，在边界解析外部数据，穷尽所有变体，从权威 schema 派生。 |
| [make-operations-idempotent](./skills/principle-make-operations-idempotent/SKILL.md) | 架构 | 无论之前是否部分运行过，都收敛到同一个终态。 |
| [migrate-callers-then-delete-legacy-apis](./skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | 架构 | 在同一波里迁移调用方并删除旧 API，而不是保留兼容层。 |
| [separate-before-serializing-shared-state](./skills/principle-separate-before-serializing-shared-state/SKILL.md) | 架构 | 先消除共享；只有当单一共享写入者是一条真正的不变量时，才在结构上做串行化。 |
| [prove-it-works](./skills/principle-prove-it-works/SKILL.md) | 验证 | 完成任务之后、宣布完成之前应用。对照真实产物验证（运行这个功能、读取实际的值、检查 diff），而不是代理指标、自报或"能编译"。 |
| [fix-root-causes](./skills/principle-fix-root-causes/SKILL.md) | 验证 | 把每个症状追溯到系统第一次出错的地方，并在那里修复。只有当某个守卫要处理的状态是合法的，它才算一个修复。 |
| [sequence-verifiable-units](./skills/principle-sequence-verifiable-units/SKILL.md) | 验证 | 适用于多步骤工作（扫描、迁移、一连串相似编辑）以及你如何堆叠提交和 PR。把工作拆成一个个都以可验证状态结束的小单元，每一个都检查后再做下一个，并安排交付顺序，让这个序列本身向评审者证明自己。 |
| [test-behavior-not-implementation](./skills/principle-test-behavior-not-implementation/SKILL.md) | 验证 | 编写、修改或保留测试时应用。断言代码使用者能观察到的东西，这样当那个行为被破坏时测试会失败，而只有内部实现变化时测试仍通过。 |
| [explain-the-number](./skills/principle-explain-the-number/SKILL.md) | 验证 | 在你信任、报告一个你测出的数字或据此行动之前应用：加速比、回归、吞吐量、延迟或评测结果。找出限制它的因素，并排除它测到的其实不是你以为的那件事。 |
| [guard-the-context-window](./skills/principle-guard-the-context-window/SKILL.md) | 委派 | 把批量工作路由给子智能体；在主线程里只留摘要，不要留原始载荷。 |
| [never-block-on-the-human](./skills/principle-never-block-on-the-human/SKILL.md) | 委派 | 继续做、把结果呈现出来、让人事后纠正方向；把确认只留给不可逆的动作。 |
| [encode-lessons-in-structure](./skills/principle-encode-lessons-in-structure/SKILL.md) | 元 | 把规则编码成 lint、元数据标记、运行时检查或脚本，而不是更多的文字。 |

</details>

## 这里没有随附的东西

有几样东西 `poteto-mode` 会引用但不打包：

- `/deslop` 和 `deslop` 技能随 `cursor-team-kit` 插件提供。
- `control-cli`（用于 CLI 和 TUI）和 `control-ui`（用于浏览器、Electron、web）也随 `cursor-team-kit` 提供。
- `/create-skill` 是 Cursor 内置技能。Cursor 还内置了一个监视 PR 的 `/autopilot`。在 `poteto-mode` 内部，PR 状态请求会改走 [babysit playbook](./skills/poteto-mode/playbooks/babysit.md)。

如果你想要完整的一套，就把 `cursor-team-kit` 和 pstack 一起安装。

## 为什么没有规划技能？

Cursor 已经有一个很棒的 plan mode，和 pstack 配合得很好。但就我个人而言，我不相信规划。最好的规格就是代码。如果你确实想做计划，[`/poteto-mode`](./skills/poteto-mode/SKILL.md) 能覆盖，但它不是默认选项。

## 把它变成你的

`poteto-mode` 是我的风格。你可能不想要完全一样的。

输入 [`/automate-me`](./skills/automate-me/SKILL.md)。它挖掘你最近的对话记录，根据你实际的工作方式起草一个 `<你的名字>-mode` 技能，底层仍然通过 pstack 路由。你保留 pstack 作为底座，最终得到一个和 `poteto-mode` 并列的、属于你自己的路由技能。

模型也是可配置的。输入 [`/setup-pstack`](./skills/setup-pstack/SKILL.md)。它检测你能访问哪些模型，并写一条小巧的、始终生效的规则，把每个角色（代码、判断、评审团）映射到一个模型。每个技能都会读取它，在规则缺失时回退到合理的默认值，所以你只覆盖你想改的部分。

默认值变化时，在变化之前写下的规则仍会钉住旧的默认值，直到你再次运行 `/setup-pstack`。那次运行会替换它认识的旧默认值，并保留模型与默认值不同的其他角色。要去掉一条它不认识的钉住规则，先删掉那个角色的那一行或整个文件。

## automations

pstack 还附带一个休眠的 [benny automation pack](./automations/benny/)。benny 会分诊 Slack 上的 issue 报告，然后用真实的 UI 证据复现并修复确认的 bug。它的文件不会注册成斜杠技能。

要设置它，让 Cursor 指向 [`FOR_AGENTS.md`](./automations/benny/FOR_AGENTS.md)。setup 会把这个包复制到目标仓库的 `.cursor/automations/benny/`，在那里为共享技能启用 pstack，并把用户配置留在复制的包之外。benny 运行在 Cursor automations 上，所以只在 Cursor 可用。

## 许可

MIT


## 辅助文档（54 篇）

除 60 个技能正文外，本包另含 54 篇辅助文档，均已中文化，按原目录结构放置：

- `docs/guide/` — 10 章使用指南 + 索引（从安装、提示词到验证、通宵运行）
- `docs/harness/claude-code.md` — Claude Code 适配器
- `skills/poteto-mode/playbooks/` — 22 个 playbook
- `skills/*/references/`、`worker.md` — 参考与契约
- `automations/benny/` — 自动化包
- `agents/` — 两个子智能体

打开 `index.html` 可按类别筛选、全文搜索、展开阅读全部 114 篇译文。
