# 改代码之前先理解它

编辑你不理解的代码，正是细微回归被交付出去的原因——这对智能体和你都一样。智能体通常以两种方式之一失败：它们误读了你想要什么，或者它们没有把工作做对的上下文。[提示词里放什么](./02-poteto-mode.md#what-goes-in-a-prompt)处理第一种。这一页处理第二种。

pstack 给你四条入手路径。`/how` 解释代码现在做什么。`/why` 挖出它为什么长成那样。`/teach` 把两者编织成一份解释。`/recall` 重建你自己在某个主题上最近的上下文。每一个都会让智能体用你能核对的话解释自己。这就是你监督一个可能比你更懂代码的智能体的方式。

![一名侦探用放大镜研究机器蓝图，机器人则在取案卷；她身后的证据板用 /how 和 /why 把线索连起来。](./images/understanding.jpg)

## 从一次只读调查开始

当原因不明时，要发现，不要修复：

```text
/poteto-mode investigate why background jobs time out every few hours. give me what we know, what data you used, and your best hypotheses. don't change any code yet.
```

"don't change any code yet" 会把它路由到 [Investigation playbook](../../skills/poteto-mode/playbooks/investigation.md)。它追踪代码，对关于动机的问题加上 `/why`，并返回一份带引用的解释。面对选项之间的取舍，它返回一条推荐和一张权衡表。问"你用了什么数据"会让智能体把证据和猜测分开。当发现指向某个修复时，把修复作为一个新任务开始。

## 用 `/how` 追踪行为

```text
/how do we dedupe notifications? is there an n+1 when we look up subscribers?
```

问你真正有的那个问题。[`/how`](../../skills/how/SKILL.md) 读取代码，并以一位资深工程师带你上手这个子系统的层次回答，包含运行时流程、关键类型和那些不显眼的部分。它会启动一个只读子智能体去探索代码并写出解释。

## 用 `/why` 挖出历史

```text
/why was the retry limit set to five? does the reason still hold?
```

[`/why`](../../skills/why/SKILL.md) 从记录而非代码中回答。它读取引入代码的提交和 PR 讨论，以及之后每一次改动；当线索稀少时还会看其他来源。答案会引用作者写下的话，把智能体自己的推断标注为推断，并说明记录没有回答什么——因为"没人写下原因"本身就是一个答案。

两者天然可以组合。当你怀疑历史能解释这团乱麻时，`do why first then how` 是一条好提示词。

## 用 `/teach` 真正理解

```text
/teach me how this PR changes retries. convince me it fixes the cause and not the symptom.
```

[`/teach`](../../skills/teach/SKILL.md) 用在一份总结不够的时候。它运行 `/how` 和 `/why`，对小改动也许只跑其中一个，把发现编织成一份通俗解释，一张图一张图地构建。"convince me" 这个说法值得复用。它把解释变成一条你可以检验的论证，而不是一次导览。

它对智能体自己的选择也有效：

```text
/teach me why you implemented it this way and not with a queue. what did you trade off, and why?
```

讲解对智能体的帮助不亚于对你的。一个必须解释自己工作的智能体，得去读代码、用证据支撑每一条断言，而不是自信地说完就往下走。

## 用 `/recall` 重建你自己的上下文

```text
/recall catch me up on the export work from last week
```

[`/recall`](../../skills/recall/SKILL.md) 挖掘你自己最近的对话加上共享记录（issue、先前的修复、仍在触发的错误），交回一份关于现状和下一步的简报。你的旧对话里有新智能体缺失的上下文，所以在旧主题上开始新工作时，先加载它、再交入新输入：

```text
/recall my work on the virtualized list from yesterday, then read this bug report.
```

如果你想恢复某一个具体的对话，那是下面的 Session pickup playbook，不是 `/recall`。

## 用 Session pickup 接管先前的工作

当另一个智能体（或上周的你）把一条分支留在半途：

```text
/poteto-mode take over this branch. read the decision log, figure out what's done, and continue from there. don't redo finished work.
```

[Session pickup playbook](../../skills/poteto-mode/playbooks/session-pickup.md) 把先前的轨迹当作权威。它重建分支状态和决策，指出恢复点，并对照原始目标核验继承来的断言，而不是从头重新推导一切。

**陷阱：** 别因为"反正智能体会读代码"就跳过这一页的技能。一个没有追踪模型就开始编辑的智能体，倾向于在第一个看似合理的地方修症状。先 `/how` 比修第二个 bug 便宜。

下一步：[设计改动](./04-design.md)。
