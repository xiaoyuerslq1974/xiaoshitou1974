# 验证结果并开一个 PR

"能编译"不是证据。[Prove It Works 原则](../../skills/principle-prove-it-works/SKILL.md)让智能体在报告成功之前检查真实产物，而你的工作就是让"真实产物"可被检查。这一页涵盖：陈述完成条件、审查一个测量出的数字、为你的应用生成一个验证技能、对测试很少触及的属性做形式化验证、开 PR，以及把它推进到合并。

在大多数智能体工作里，验证是最慢的一步，因为它通常是等待人的那一步。让智能体能够自己做验证，你就不再是瓶颈。跳过它，跑更多智能体只会给你更多未经检查的工作去评审。

![一架原型飞机飞过真实的测试航线，她用秒表计时，机器人拍摄并核对清单；终端显示 verify: pass, evidence: captured。](./images/verification.jpg)

## 一开始就陈述完成条件

把"完成"是什么意思放进第一条提示词，用什么词都行：

```text
/poteto-mode add json output to this command. text output stays byte-identical, the json parses, both run against the sample project. show me the evidence.
```

现在智能体有三项可以运行的检查，而不是一种要取悦的情绪。回复回来时，它应该带上确切的命令和输出。如果某项检查无法运行，好的回复会说 "inconclusive"（无定论）。一条自信却没有证据的回复是个警告信号。

让检查匹配改动：

- CLI 改动，运行真实命令。
- UI 改动，在运行中的应用里走一遍改动的流程。当必须逐像素匹配参考图时，[Visual parity playbook](../../skills/poteto-mode/playbooks/visual-parity.md) 会把截图和冻结的基线做 diff，而不是靠眼睛判断。
- 解析器或迁移，重放一份保存的输入。
- 性能改动，对比前后剖析。
- 存储改动，读回写入的值。

把证据要成一份你能亲自检查的产物：先失败的测试、再通过的测试、前后对比视频、追踪、截图。如果修复已经合并，在 main 上再要一次同样的检查。产物胜过一套听起来合理的解释，因为你可以在不重跑整个过程的情况下质疑它。

对一个你不完全信任的小 diff，[`/blast-radius`](../../skills/blast-radius/SKILL.md) 会找出它可能在别处破坏什么。它找到让改动安全的那一个事实，并通过运行代码来证明该事实，而不是靠论证。

## 用 `/benchmark-checklist` 审查测量出的数字

前后对比的数字是最容易在无意中搞错的证据。一次热缓存、一侧是 debug 构建，或者根本没跑在计时区间内的工作，都能产生一个令人信服的加速。在你报告一个数字或据此行动之前，输入：

```text
/benchmark-checklist vet the export speedup before it goes in the pr
```

[`/benchmark-checklist`](../../skills/benchmark-checklist/SKILL.md) 问七个问题，每一个都想要来自一次运行的证据：

1. 是什么限制了这个数字，为什么它不是两倍？
2. 每一侧是不是都按生产环境的方式调优运行？
3. 结果是否突破了物理限制，比如磁盘带宽或核心数？
4. 有没有什么东西报错或返回了错误输出？
5. 它是否在交替运行中复现，带中位数和区间？
6. 它在端到端、在用户等待的那条路径上是否重要？
7. 工作是否真的发生在计时区间内？

结论以更快、更慢、无可测量差异或无定论返回，并附运行次数、区间和限制因素。当它说不出限制因素、或某一侧未调优时，会说无定论。`/poteto-mode` 已经在 Perf issue 和 Hillclimb playbook 内部运行这份清单，所以当你在它们之外测了什么东西、或别人的数字好得可疑时，你自己输入它。它是 [Explain the Number 原则](../../skills/principle-explain-the-number/SKILL.md)的可操作形式。

## 创建项目验证技能

上面 UI 那一条掩盖了一个真实的需求。智能体需要一种脚本化的方式来驱动你的应用。如果你的项目有，很好。如果没有，运行：

```text
/create-verification-skill
```

[`/create-verification-skill`](../../skills/create-verification-skill/SKILL.md) 采访的是仓库，不是你。它弄清用户会碰什么、应用如何在本地启动、什么能驱动它（优先现成的 harness，否则浏览器加 CDP、一个 PTY，或纯 HTTP）、什么证据能证明行为，以及两个实例能否并行运行。它只问代码回答不了的问题。

它会写入 `.cursor/skills/verify-<app>/`，一份面向智能体的指令，带有确切的 Launch、Doctor、Drive、Evidence 和 Cleanup 章节，一个 Helpers 章节放它附带的所有脚本，外加 `features/` 下的一张功能地图，索引应用做什么、什么结果证明每个功能有效。这个技能附带一个[完整的功能地图示例](../../skills/create-verification-skill/references/feature-map-example/)，带 README 索引，每个功能一个文件、使用四个必需的 H2。在交付之前，生成器会端到端证明这个技能一次：启动、doctor 检查、驱动一个功能、抓取证据、清理，然后确认证据在清理后仍然存在。如果这次证明失败，就不要用它的产物。

从那以后，"在应用里验证一下"就是任何智能体都能执行的一个步骤，在这个仓库里，无需安装对话。当你想要特定形式的证明时，在提示词里点名它：

```text
/poteto-mode build the bulk-archive action. use /verify-<app> to verify your changes and show me a video and screenshots as proof.
```

```text
/poteto-mode repro this with /verify-<app>. if it repros on main, fix it and show me a video as proof.
```

验证技能一旦可用，一个 [`/swarm`](../../skills/swarm/SKILL.md) 就能按功能地图条目拆分一整轮检查并汇总结果。一群验证者还能在足够大的样本上确认一次性能收益，或在 PR 交付前对应用做回归 fuzz。

把验证技能当作基础设施，而不是一次性的东西。提交它，让团队里的每个人、每个智能体都用同样的方式驱动应用。然后[构建杠杆](../../skills/principle-build-the-lever/SKILL.md)。当智能体不断写一次性脚本去点击应用时，要求提供一个技能调用的小型控制 CLI。智能体花更少的 token，每次运行也变得可重复。一个被智能体用得好的 CLI 有这些特征：

- 少量可组合的命令，每条都做实事，而不是许多单薄的命令。
- 任何破坏性操作都有 `--dry-run` 选项。
- 子命令逐步暴露功能，而不是一次全倒出来。
- 错误信息告诉接下来该做什么。
- 丰富的 `--help` 文本。
- 机器可读的输出，比如 JSON。

顺手也让开发环境可重复：种子数据、测试用户，以及一条每次都以相同方式拉起环境的命令。

## 保持验证技能诚实

应用会变，功能地图会过期。至少每天运行一次，最好来自一个定时自动化，这样没人需要记着：

```text
/maintain-verification-skill
```

[`/maintain-verification-skill`](../../skills/maintain-verification-skill/SKILL.md) 审查生成的技能：每个功能并行一个只读的来源读取者，然后一次实跑，驱动每一条已映射的功能。它恰好以三种结果之一结束。`clean` 表示覆盖完整、没有东西要交付。`changed` 表示一次经过证实的修正 PR，局限于验证技能自己的目录。`blocked` 指出阻碍。它从不编辑产品代码。如果实跑抓到一处产品回归，它会报告该回归，而不是用一次文档编辑把它藏起来。

## 用形式化验证技能证明一个属性

验证技能证明的是你驱动的那些路径。有些 bug 活在没人驱动的路径上：两次重叠的重试、写入中途过期的一把锁、乱序到达的状态变更。测试很少触及这些情况。对这类 bug 代价高的代码，运行：

```text
/create-formal-verification-skill
```

[`/create-formal-verification-skill`](../../skills/create-formal-verification-skill/SKILL.md) 从代码里选目标：代码做出的一个承诺，破坏它会伤害用户，而测试很少触及破坏它的那个用例。它选最强的目标，而不是最容易验证的。要从一个区域或一个 bug 入手，就点名它：

```text
/create-formal-verification-skill the job lease and retry logic. a job must never run twice at once.
```

问题决定工具。事件是否会以糟糕的顺序发生，适合用一个针对小型设计模型跑的模型检查器，任何语言下 TLA+ 都是这方面的默认。代码是否对每一个输入都表现正确，适合用一个直接跑在代码上的验证器。如果你的语言没有可用的验证器，智能体会直说，并用生成的输入测试真实代码，而不是一个手写的函数模型。一个必须在每种规模下都成立的属性，可能需要一份证明。智能体会告诉你它选了哪个工具、为什么。

它验证一个属性，并展示该属性在代码的一个被破坏的变体上失败，因为一个你从未见它失败的检查什么都证明不了。如果当前代码已经破坏了该属性，你会得到反例——按你代码术语表达的一小串步骤。属性保持原样陈述，所以发现仍然是发现。除非你要求，产品代码不改。

它会写一个项目本地技能，告诉下一个智能体：一次改动是否触及被验证的代码、如何用一条命令运行检查、如何区分真 bug 和建模错误。在交付之前，生成器会在一个破坏该属性的临时改动上照着这个技能走一遍，检查必须抓到它。交付说明会写清验证了什么、用什么工具和边界、检查发现了什么、以及它不覆盖什么。一次通过覆盖的是模型或边界，不是整个系统。

这个技能还记录每条检查覆盖哪些代码、以及检查上次与代码匹配时的提交。跳过该技能的合并和重构，可能让检查在一个已经不存在的代码描述上依然通过。在那之后，运行 [`/maintain-formal-verification-skill`](../../skills/maintain-formal-verification-skill/SKILL.md)。它从代码更新验证、重跑、展示每条更新后的检查仍能失败，并告诉你每次失败到底是验证的漂移还是代码里的 bug。

## 用状态图展示行为

用模型术语表达的反例能说服你。而拥有该行为的产品经理或设计师，需要用他们的术语看到它。运行：

```text
/statechart what the user sees when they edit a note offline
```

[`/statechart`](../../skills/statechart/SKILL.md) 画一张用户所见内容的 Mermaid 状态图，从 TLA+ 模型生成，这样图和被检查的模型不会彼此漂移。读者自己的规则（"离线时你绝不会看到 Synced"）变成不变量。图上标出每一处违反规则的状态，报告用读者的话给出到它的最短路径。在交付之前，智能体会在真实代码里复现每条 bug 路径，这样一个建模错误不会当作 bug 传到读者手里。它还会把一份 Lean 4 证明编译成引理依赖流程图和证明树，标出未证明的缺口、失败的步骤、原生代码和自定义公理。

## 开 PR

```text
/poteto-mode open the pr. small ordered commits, evidence in the description.
```

[Opening a PR playbook](../../skills/poteto-mode/playbooks/opening-a-pr.md) 从一个 worktree 工作，把工作 rebase 成细小的、可落地的提交，清理 diff，写一份一分钟简报作为正文，并开好就绪的 PR。叠加的后续改动胜过一条不断变长的分支。

## 用 Babysit 把 PR 推进到可合并

一个打开的 PR 立刻开始收集阻碍。检查失败、评审者留言、主干移动。把这种折腾交给 [Babysit playbook](../../skills/poteto-mode/playbooks/babysit.md)：

```text
/poteto-mode babysit this pr. get it green.
```

Babysit 监视 PR，在可用时使用捆绑在 GitHub 或 Origin CLI 上的监视器，并按顺序处理阻碍：先是冲突，然后是评审线程，再是 CI。它从不 rebase 或强推。冲突或过期的 base 会连同一条需要 rebase 的分支一起回到你手里。对评论的分诊是怀疑式的，因为人和机器人会把真实的发现和噪声混在同一个列表里。真实的发现会得到修复，噪声则被驳回，并在线程上贴出反证。当你只想要状态时，问得更小，Babysit 会回答而不启动这个循环：

```text
/poteto-mode check on pr 123. anything outstanding?
```

Babysit 停在可合并状态。它从不合并，即使一切全绿，因为合并是一个不同的决定。

## 用 Shipping 落地整叠 PR

全绿不等于安全。当你准备好落地时，说出来：

```text
/poteto-mode land the stack.
```

[Shipping playbook](../../skills/poteto-mode/playbooks/shipping.md) 在任何东西进入待发状态之前，独立验证每个 PR。每个 PR 配一个全新的智能体，在真实环境里证明行为，而评判改动的智能体绝不是写它的那个。然后 Shipping 只从底部落地那段连续的、已验证的提交，默认通过 GitHub、在其 CLI 可用时通过 Origin，一次一个 PR，并报告第一个打破链条的 PR。一个已验证的 PR 如果位于某个未验证的 PR 之上，就要等待，因为合并它会把那个缺口拉到自己下面。

下一步：[在你睡觉时运行工作](./07-overnight.md)。
