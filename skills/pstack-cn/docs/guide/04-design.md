# 写代码之前先设计

对一个棘手的设计只做一次尝试，就会把模型最先想到的那个形态锁定下来。`/architect` 在实现之前定下类型和边界。`/arena` 对同一份简报跑几次尝试，合并其中最好的部分。`/interrogate` 让其他模型试着攻破结果。当任务要的是覆盖面而非设计综合时，`/swarm` 铺开多个切片或竞速方案并汇总结果。

最常见的两个设计错误是：采纳智能体的第一个设计，以及打磨一个没有任何代码检验过的计划。这一页把两者都解决。你通过代码来规划。原型回答悬而未决的问题，一份 README 或教程设定目标，写下来的计划放在最后。

![三个机器人在各自的桌前起草相互竞争的桥梁模型，分别标注 /architect、/arena 和 /interrogate，一个拿着剪贴板的评审机器人怀疑地审视。](./images/design.jpg)

## 用 `/architect` 定下形态

```text
/architect design the import pipeline before writing any code. i care most about how callers use it.
```

[`/architect`](../../skills/architect/SKILL.md) 先追踪改动触及的每一个系统。然后它勾勒两种不同的形态，每种都带类型、签名和模块边界，并挑出那个每一份状态都只有一个所有者、每件事只有一种做法、调用方需要知道得最少的。对于大而或有争议的设计，它运行 `/arena` 而不是独自勾勒。如果你想在任何代码之前先看设计，在提示词里说明。

一旦代码开始，设计就不是神圣不可改的。如果同一个临时绕过反复出现，`/architect` 会重新设计，而不是围着它打补丁。

## 用 `/arena` 铺开多次尝试

```text
/arena take my prompt to the arena verbatim. i want to compare their proposals with yours.
```

[`/arena`](../../skills/arena/SKILL.md) 是底层的通用工具。N 个子智能体并行尝试同一份设计或代码简报，各自写入自己的 worktree 或目录。一位来自不同模型厂商的只读评审者，按评分标准给每个候选打分。当没有其他厂商的模型可运行时，协调者跳过评审者，自己选基准。协调者从头到尾读每个候选，选一个基准，把败者最好的想法嫁接进来，并验证结果。

```mermaid
flowchart LR
    A[一个任务] --> B[配置好的评审团]
    B --> C[候选 1]
    B --> D[候选 2]
    B --> E[候选 N]
    C --> F[交叉评审]
    D --> F
    E --> F
    F --> G[选一个基准]
    G --> H[嫁接最好的部分]
    H --> I[验证]
```

评审团来自你的 [`/setup-pstack`](../../skills/setup-pstack/SKILL.md) 配置，你可以按任务调整。决定很重要时要更多候选，不重要时少一些：

```text
/arena this, 5 candidates. the cache key format is expensive to change later.
```

## 用 `/swarm` 覆盖切片与竞速

```text
/swarm check every package under packages/ against its check.sh. one worker per package. one report.
```

[`/swarm`](../../skills/swarm/SKILL.md) 把 N 个工作者铺开到独立的切片、覆盖矩阵、闯关赛道、探索分区或声明好的竞速分支上。每个工作者拿到自己的范围和检查，然后报告 `PASS`、`ISSUES` 或 `BLOCKED`。父级等待工作者，返回一份紧凑报告，包含任何缺口或掉队者。

当并行能换来覆盖面、或让独立检查竞速时就用它。`/arena` 给每个工作者同一份设计或代码简报，然后选一个基准并嫁接最好的部分。`/swarm` 覆盖切片或运行一场事先声明了选择规则的竞速。它不使用选基准和嫁接那一套仪式。

## 用 `/interrogate` 攻破它

```text
/interrogate the whole branch, but skeptically. no nitpicks unless it's an actual bug or regression.
```

[`/interrogate`](../../skills/interrogate/SKILL.md) 把改动及其意图交给配置好模型上的对抗者，每个对抗者用一次针对真实代码的运行来试着攻破它。对抗者会发现不同的失败。只有当重跑它的命令显示出破坏意图的失败时，一条发现才会留存。报告列出每一条经证实的发现以及发现它的对抗者，然后是每个对抗者丢弃了什么、为什么，并且什么改动都不应用。

也要读 Dropped（丢弃）列表。你可以推翻裁决。

## 用原型代替争论

永远不要采纳第一个设计。要几个，并从你能看见的证据里挑：

```text
/poteto-mode prototype a few options for the new dropdown menu. take screenshots or videos for me to compare.
```

[Prototype playbook](../../skills/poteto-mode/playbooks/prototype.md) 在一个临时目录里构建一次性草图，把各变体放到一个切换器后面，逐个驱动，并抓取截图或计时。它不只适用于 UI，也适用于行为和算法。原型就是用代码做规划。它让智能体通过跑点什么来回答自己的悬问，而不是问你，也为一个你没想到的选项留下空间。

同样的思路可以放大到一个真实的设计。把 `/architect` 和原型配对，并保留一道评审关卡：

```text
/poteto-mode we need rate limiting for external webhooks. /architect it first, and answer open questions with prototypes. let me review before proceeding.
```

别把对抗者花在一份抽象计划上。`/interrogate` 会丢掉每一次运行没有证明的发现，所以一份背后没有代码的计划，几乎没东西可供它们攻破。让原型解决疑问，然后评审被构建出来的东西。

## 共享代码先写 README

对一个会被其他代码使用的包或 API，从用户会读的那份文档开始：

```text
/poteto-mode write a tutorial for how i would use the new config package first. then /teach me why it beats the current one.
```

先写教程会迫使你站到调用方的视角。你向一个假想用户描述 API，再倒推到实现。这份文档也变成一个具体的目标，智能体据此核对自己的工作。当文档本身很重要时，点名 [`/technical-writing`](../../skills/technical-writing/SKILL.md)，这样教程会保持为教程，而不是同时漂移成参考文档和说明。

## 设计定了之后再写计划

pstack 故意没有规划技能。当你确实想要一份书面计划时，等设计定了再要：

```text
/poteto-mode turn this design into a plan. small verifiable PRs, each with its own verification steps.
```

[Multi-phase plan playbook](../../skills/poteto-mode/playbooks/multi-phase-plan.md) 先用原型解决剩下的悬问，然后每个 PR 写一节，每节都以改动有效的证明结尾。仅靠一套通过的测试不算那个证明。计划就是交付物。这个 playbook 不实现它，只有你说开始，执行才启动。

对一次迁移，在提示词里说清标准：

```text
/poteto-mode plan the migration of our ui library to the new styling system. small verifiable PRs, each with visual regression checks. the result must match the original exactly, bugs included.
```

"bugs included" 防止迁移途中悄悄修掉一些东西——那会让新旧输出无法比较。对一个跨越多天的项目，你可以把计划提交进仓库一段时间，让其他智能体看到正在进行的工作。工作落地后删掉它。

## 一个任务值得多少设计工作？

你可能在想，是不是每个改动都要这些。不是。大多数改动一点都不需要。一个粗略的梯子：

- 一个细小、完整、但你没把握的改动，只需要 `/interrogate`。
- 一个跨越函数边界或转移所有权的改动，值得 `/architect`；当设计大而或有争议时，它会带上 `/arena`。
- 一个独立决策，如果独立尝试会帮忙，比如命名、格式或某个算法，直接用 `/arena`。
- 一张覆盖矩阵、一组并行检查，或一场声明了分支的竞速，用 `/swarm`。
- 一个你能靠跑点什么来回答的悬问，比如布局、时序或某种方法，用原型，而不是争论。
- 一个有争议、撤销代价高的设计，用 `/architect`，然后在交付前 `/interrogate`。
- 跨多个 PR 的工作，要一份计划，在设计定了之后写。

`/poteto-mode` 已经会应用这个梯子。跨边界的工作会自动触发 `/architect`，所以你直接调用这些技能，主要是为了比默认获得更多或更少的审视。

下一步：[构建并清理改动](./05-build-and-clean.md)。
