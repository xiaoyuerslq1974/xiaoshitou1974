# 在你睡觉时运行工作

这是前面一切的回报。一个你能信任它会验证自己工作的智能体，就是一个你能让它独自面对艰巨任务的智能体。让这件事安全的不是希望。而是一条可检查的完成条件、一个隔离的 worktree 或云端智能体，以及一份你早上要审计的决策日志。

![她在门口挥手道晚安，机器人让工厂继续运转，一个正在更新 DECISION LOG 墙板，上方挂着 BUILD LOOP ACTIVE 的牌子。](./images/overnight.jpg)

## 在循环之前先赢得信任

一个你不信任的循环，只是更快地产生未经检查的工作，而且混乱会随着每次迭代累积。在让它运行之前，检查它是否已经赢得了这份信任：

- 你已经亲手做过这个任务一次，或看着智能体做过，所以你知道好的结果长什么样。
- 智能体拥有你自己会用的工具和信号：验证技能、性能剖析器、日志。
- 每一阶段都证明自己的工作，并能在工作未达标时叫停整条线。
- 你读过几份对话记录，并把反复出现的失败变成了工具、技能或检查。

四条都成立之后，才让循环自主运行。在那之前，你盯着它跑。

## 通宵契约

一份好的交接包含目标、完成条件、权限和一条逃生通道。它不需要很长：

```text
/poteto-mode im going to bed. migrate every caller to the new parser in a fresh worktree off <base>.
done means zero old callers, all parser fixtures pass, old api deleted.
keep a decision log. don't ask me before committing.
/loop until done. if you're truly stuck after a few hours, stop and write up why.
```

逐行看看每一行给你买了什么：

- "im going to bed" 是一次会话覆盖。智能体停止提问，继续干。
- "done means..." 把目标变成每次迭代都能运行的检查。
- "fresh worktree off `<base>`" 让这次运行不与你打开的其他东西冲突。
- "don't ask me before committing" 预先回答了智能体本来会卡住等待的权限。
- `/loop` 是 Cursor 内置的唤醒机制，不是 pstack 技能。[Autonomous run playbook](../../skills/poteto-mode/playbooks/autonomous-run.md) 用它按事件或心跳重新检查完成条件。
- 逃生通道让它在真正走投无路时停下来、写下原因，这胜过八小时创造性地重新解释目标。

因为你会离开后再评审这份工作，`/poteto-mode` 会把它路由到 [`/figure-it-out`](../../skills/figure-it-out/SKILL.md)，它在任何代码之前设计这次运行的阶段，并接好决策日志。

要有意停止一次运行，就告诉智能体暂停，或说你即将离线或重启 Cursor。[Pause safely playbook](../../skills/poteto-mode/playbooks/pause-safely.md) 会完成或回退当前步骤、提交一个进行中的检查点、并写一份恢复说明。新对话会通过 Session pickup playbook 从那份说明接手。说 "keep going" 绝不会触发暂停。

## 循环整夜做什么

```mermaid
flowchart TD
    A[检查完成条件] --> B[做最小的、有依据的改动]
    B --> C[对照真实产物验证]
    C --> D{有进展吗?}
    D -->|是| E[提交]
    D -->|否| F[丢弃]
    E --> G[记录一行决策]
    F --> G
    G --> A
```

每次迭代：一个改动、一次检查、一行日志。没有帮助的改动被丢弃，而不是留着搭便车。停滞意味着转向，而不是停止，完成条件绝不会悄悄放宽来宣布胜利。

## 早上的审计

[`/show-me-your-work`](../../skills/show-me-your-work/SKILL.md) 让这次运行可被评审。每一行记录时间、阶段、决策、理由、一个证据指针和结果，放在 `decisions.tsv`（当多次运行共享一个目录时是 `.audit/<task-slug>.tsv`）。它默认留在本机。当工作足够有野心、评审者需要这条轨迹才能信任结果时，就提交它。

你回来后，要求以评审形式给出这次运行：

```text
/show-me-your-work catch me up on what you did last night
```

在技能交回它的总结之前，它会派生一个不同模型族的评审者去读轨迹和对话记录，回复以一个 Attention 章节结尾，列出值得你细看的东西。先读那一节，再读它指向的日志行。你是在审计决策，不是在重读整个夜晚。

如果你想要的是快速状态而不是审计，在运行工作的那个对话里运行 [`/ketchup`](../../skills/ketchup/SKILL.md)。它只读，用大白话告诉你自你上一条消息以来变了什么，附工作产生的截图和小图。然后它列出每一个等你处理的调用，比如一次合并、一次批准或选项之间的选择，附上它的选择、证据和风险，这样你仅凭回复就能决定。

## 当夜里是一场队列而非一个任务

上面的契约把一个任务推进到一个完成条件。有些夜里装得更多：一队独立的改动，或一整个计划。两个 playbook 和一个技能把同样的信任放大。

[Autopilot-full](../../skills/poteto-mode/playbooks/autopilot-full.md) 把一队独立的 PR 运行到合并。每个 PR 配一个负责人智能体，把它从构建带到合并，而任何负责人都不会凭自己的判断合并。一群全新的验证者检查负责人的代码就绪头提交。之后的 rebase 或小修会得到一个全新的验证者，只有新行为或大的新 diff 才会再次调用完整 swarm。只有对那个即将合并的补丁给出干净结论，才授权合并：

```text
/poteto-mode full autopilot on this queue. each item is independent. i want them merged by morning.
```

[Autopilot-stack](../../skills/poteto-mode/playbooks/autopilot-stack.md) 是去掉合并的 Autopilot-full。你醒来面对的是已验证的 PR，每个带结论，你亲自评审和落地。一个 PR 只叠加在它所依赖的 PR 上。当你想在任何东西合并前亲眼看看工作时，选它而不是 Autopilot-full：

```text
/poteto-mode autopilot these five changes, but don't merge. i'll land them in the morning.
```

一整个计划，比如跨多个包的迁移，没有自己的 playbook。`/poteto-mode` 把大的或横切的工作路由到 [`/figure-it-out`](../../skills/figure-it-out/SKILL.md)，它为工作设计一次严谨的运行：

```text
/poteto-mode migrate every package to the new store. own it until each one is converted and merged. i'll check in twice a day.
```

## 并行运行多个项目

一个 [Cursor Project](https://cursor.com/blog/projects) 给一个协调者智能体一条持久的线程。协调者不写代码。它指挥子智能体，子智能体默认在云端运行，所以你的笔记本合上时工作仍在继续。给协调者的提示词以 `/poteto-mode` 开头，它派生的子智能体遵循 playbook。它启动的每个智能体先读 [`worker.md`](../../skills/poteto-mode/worker.md)，这样工作者会守住启动时的标准、对可逆的决定自己做主而不是问你、并开好可供评审的 PR。

几个习惯有帮助：

- 给每一块工作一个自己的 Project，比如一个功能、一次迁移、一轮性能攻坚或一次技术债清理。几个可以并行。
- 把相关的对话拖进 Project，已完成的也算。它们会成为其中每个智能体的上下文。
- 每个 PR 在合并前给它一个验证 swarm，让 Autopilot-stack 或 Autopilot-full 承载队列。
- 向协调者要一份有数据支撑的计划，让它在问你之前用原型回答悬问。

一条提示词就能承载一整个 Project，从调研到执行：

```text
/poteto-mode refactor this repo so its architecture is more agent friendly. use /correct and /architect on past commits and review comments to find the mistakes agents make most here. use /recall for context from past chats. answer open questions with prototypes instead of asking me. come back with a plan backed by real data. once i approve it, run it with autopilot-stack or autopilot-full, and ask me which.
```

## 让循环自己启动

上面每一个循环仍然要等你启动。定时或事件驱动的自动化去掉了这一步。软件维护会分成很适合它的几个阶段：分诊一份报告、复现它、修复它、验证修复。两条规则让这样一条流水线值得信任：

- 每一阶段都能叫停整条线。分诊可以判定报告是预期行为，复现可以复现不出来，修复者可以判断改动风险太大。这些结果每一个都有用，因为它们防止糟糕的工作到达下一阶段——在那里撤销的代价更高。
- 每一阶段都交接证据。复现附上崩溃状态的截图和视频，修复附上前后对比证明。这样人能在读一行代码之前，就检查智能体是否修对了东西。

pstack 把这套东西作为一个休眠的[自动化包](../../automations/benny/README.md)随附，针对 Slack 的 issue 报告。一个自动化分诊每份报告。另一个复现确认的 bug，并可能准备一个小的草稿修复。让一个智能体指向它的 [`FOR_AGENTS.md`](../../automations/benny/FOR_AGENTS.md) 并点名目标仓库即可设置。

**陷阱：** 时长不是完成条件。"干这件事 4 小时"没给智能体任何可检查的东西，你醒来会得到四小时的动作而不是一个结果。给 `/loop` 一个能通过或失败的谓词。

下一步：[用原则名来驾驭](./08-principles.md)。
