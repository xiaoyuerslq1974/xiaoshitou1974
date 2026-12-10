# 配方与陷阱

值得复制的提示词，然后是每个人都会犯一次的错。把其中的路径和完成条件换成你自己的。这些配方故意写得随意。实践中它们就是那样被输入的，而技能对意图的读取足够好。

![她品尝一道完成的菜，机器人照着食谱盒做菜，台面上方钉着写着 /how、/tdd 和 /loop 的卡片。](./images/recipes.jpg)

## 理解一个陌生的子系统

```text
use /how first to understand how this initialization works. then use /why to figure out why it broke recently.
```

机制在前，历史在后。每个技能的报告都会告诉你它搜了哪些来源，所以你知道答案建立在什么之上。

## 碰代码前先复述一份嘈杂的报告

```text
/poteto-mode read this thread. restate the underlying issue in your own words, in plain english. don't change any code yet.
```

误读会在复述里暴露出来，在那里纠正它的代价是一条消息。在智能体说出它自己的看法之前，把你的理论藏在心里。`/in-your-own-words` 只要复述，不要 playbook。

## 发送前打磨一条提示词

```text
/sharpen write the onboarding doc for the new billing service.
```

智能体会说出一位专家会做而你没要求的那些事、他们会从哪些原始材料入手、他们的方法和工具，以及一次确认结果正确的外部检查。它交回你的提示词，重写成要求这些，并且不执行任务。当重写稿读起来对了，就发出去。

## 挑选前先做原型

```text
/poteto-mode prototype a few options for the settings layout. put them behind a switcher and send me screenshots of each.
```

你从能跑起来的东西里挑，而不是从描述里挑。智能体一路会回答它自己关于布局和时序的问题。

## 把定了的设计变成计划

```text
/poteto-mode turn this design into a plan. small verifiable PRs, each with its own proof.
```

只在设计定了之后才要求。计划就是交付物，并且它会点名将执行它的 playbook。

## 为一个设计征求第二意见

```text
ask /arena for a second opinion on this thread and our approach
```

你当前的设计成为若干候选之一，综合结论会告诉你评审团是否找到了更好的、还是确认了你原本的。相比一个撤销代价高的设计，这花不了什么。

## 并行检查独立的切片

```text
/swarm check every package under packages/ against its check.sh. one worker per package. one report.
```

每个工作者负责一个包。父级等待每个切片，返回一份 `PASS`、`ISSUES` 或 `BLOCKED` 报告，而不是原始的工作者输出倾倒。

## 用怀疑的眼光评审一条分支

```text
/interrogate the whole branch, but skeptically. don't change anything yet. no nitpicks unless it's an actual bug or regression in behavior.
```

这些限定词有实际作用。"don't change anything yet" 让它保持只读，而挑刺规则预先过滤掉噪声，让经证实的发现值得你花时间。

## 通过失败的测试修一个 bug

```text
/poteto-mode repro the duplicate write first. if there's a cheap test path, /tdd it. then fix and rerun.
```

"if there's a cheap test path" 很重要。用脆弱的 mock 硬塞一个测试，证明的东西比运行真实命令少，而 playbook 被允许直说这一点。

## 复现并修复一份报告，附带证据

```text
/poteto-mode repro this with /verify-<app>. if it repros on main, fix it and show me a video as proof.
```

"if it repros on main" 让运行能在 bug 已经消失时提前停止。视频让你在读 diff 之前就能检查修复。

## 证明测试很少触及的属性

```text
/create-formal-verification-skill the retry queue. a message must never be delivered twice.
```

你会得到一个在给定范围内覆盖所有情况的属性检查、如果代码已经破坏它则得到按你代码术语表达的反例、以及一个项目技能，让下一个智能体在该代码的任何改动上运行它。

## 发布一个数字前先审查它

```text
/benchmark-checklist vet this 40% speedup before it goes in the pr description
```

你会得到更快、更慢、无可测量差异或无定论，附运行次数、区间，以及限制该数字的因素。

## 别再手工纠正同一个错误

```text
/correct agents keep adding new config flags without registering them in the schema
```

修复会以架构、类型、lint 或测试的形式落地到仓库，让下一个智能体不可能再犯这个错。

## 只问怎么做，不启动工作

```text
/poteto-help how do i get poteto-mode to stay on every turn?
```

你会得到一个答案、一条可发送的提示词，和一个指向来源的链接。在你发送那条提示词之前，什么都不会运行。

## 你离开时保持一次运行诚实

```text
im going to bed, keep going autonomously until every fixture passes. do not stop. keep a decision log i can audit in the morning.
```

完整的契约在[通宵页](./07-overnight.md)。当任务和完成条件已经在对话里时，简短形式就能用。

## 把一次跑偏的运行拉回来

驾驭提示词只有一行：

```text
i said the goal is to repro. i did not ask for a fix yet.
```

```text
apply prove it works. show me the real output, not the build log.
```

```text
/unslop that, no emdashes
```

你很少需要更多的话。你需要的是对的名字，而[原则页](./08-principles.md)就是那份词汇表。

## 用大白话拿到回复

```text
/bro
```

这就是整条提示词。[`/bro`](../../skills/bro/SKILL.md) 像一个人对另一个人说话那样重述上一条消息，没有术语，更短。当一条回复技术上很周全、而你仍然不知道它说了什么时，用它。

## 追上一条你让它跑着的对话

```text
/ketchup
```

[`/ketchup`](../../skills/ketchup/SKILL.md) 用大白话告诉你自你上一条消息以来变了什么，然后列出每个等你处理的调用及其选择、证据和风险。它在报告时什么都不会改。

要看成视频的追进度，运行 [`/ketchup-video`](../../skills/ketchup-video/SKILL.md)。它用一个带字幕的幻灯片短视频展示发生了什么，并把等你处理的调用以文字列在视频下方。

## 那些陷阱

- **在提示词里枚举技能。** "用 /architect 然后 /arena 然后 /interrogate" 会重排 playbook 已经排好的步骤。陈述目标和约束。只有在覆盖默认值时才点名技能。
- **模糊的完成条件。** "做得更好" 没给 `/loop` 任何可检查的东西。给一条能通过或失败的命令或产物。
- **先抛出你对原因的理论。** 智能体会在你指的地方搜索。让它先复述问题，再分享你的直觉。
- **采纳第一个设计。** 一次尝试就锁定了模型最先想到的形态。要原型或 `/architect`，从证据里挑。
- **打磨一份抽象计划。** 对一份背后没有代码的计划做对抗评审，会凭空发明永远不会发生的风险。用原型解决悬问，然后评审被构建出来的东西。
- **并行智能体共用一个 worktree。** 它们会互相覆盖，没人分得清哪个智能体改了什么。把它们作为云端智能体运行，或说"每次尝试各自拥有 worktree"。
- **在你信任循环之前就让它循环。** 一个不能验证自己工作的循环，只会让未经检查的工作变得更快。先让验证技能可用。
- **相信一个未审查的数字。** 一次热缓存或一段被跳过的代码路径就能伪造出加速。在数字出现在任何地方之前，运行 `/benchmark-checklist`。
- **手工纠正同一个错误。** 对话里的一次纠正只帮一次运行。`/correct` 修复仓库，让后续运行不再重复。
- **用 `/arena` 做覆盖。** `/arena` 重复同一份设计或代码简报，然后选一个基准并嫁接最好的部分。`/swarm` 划分切片或声明好的竞速分支，并汇总成一份报告。
- **接受每一条评审意见。** 机器人和人都把真实发现和噪声混在同一个列表里。`/interrogate` 只保留重跑能证实的发现，并列出它丢弃了什么、为什么，而你可以在两个方向上推翻它。
- **把 `auto` 当作模型 slug。** `auto` 和 `inherit-parent` 的意思是"省略 model 字段，让子智能体继承父对话的模型"。[安装](./01-setup.md)涵盖了这些角色。
- **凭一个全绿构建报告成功。** 构建只证明它能编译。要真实的命令、流程、存储值或剖析，并期待回复里有证据。
- **手写一个 `SKILL.md`。** 让它走 [Authoring or modifying a skill playbook](../../skills/poteto-mode/playbooks/authoring-a-skill.md)，这样校验和评审才会发生。

指南到此结束。如果你跳着读的，回到[安装](./01-setup.md)跑一个真实任务。习惯是靠使用养成的，不是靠读。

返回[指南索引](./README.md)。
