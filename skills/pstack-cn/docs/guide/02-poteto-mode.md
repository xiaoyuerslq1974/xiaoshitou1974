# 通过 `/poteto-mode` 路由工作

`/poteto-mode` 是前门。你给它一个目标，它匹配 22 个 playbook 中的一个，把那个 playbook 的步骤复制到 todo 列表里，并在步骤需要时调用其他技能。这一页你会学到一条好提示词长什么样，以及你其实只需要写多少。

![一名调度员拉下开关杆，把轨道手推车上的机器人引向亮起的闸门，上方是一块 /poteto-mode 出发牌，列着 BUG FIX、FEATURE 和 INVESTIGATION。](./images/router.jpg)

## 你的提示词会经历什么

```mermaid
flowchart TD
    A[你的提示词] --> B[poteto-mode]
    B --> C[读取原则部分]
    C --> D{匹配任务}
    D -->|只读问题| E[调查]
    D -->|缺陷| F[Bug 修复]
    D -->|新行为| G[功能]
    D -->|仅结构| H[重构]
    D -->|可测量的变慢| I[性能问题]
    D -->|大工作或无匹配| J[figure-it-out]
    E --> K[验证并报告]
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
```

这张图展示的是常见路由。另外还有一些 playbook，用于对某个指标做爬坡式改进、诊断运行时症状和捕获的追踪、做原型、逐像素对齐、编写与评测技能、自主运行、开 PR、把 PR 或一叠 PR 推进到可合并、交付一个已验证的技术栈、让 PR 队列或一叠 PR 自动运行、会话接管、安全暂停、多阶段计划，以及 worktree 清理。[playbook 目录](../../skills/poteto-mode/playbooks/)有完整清单。

## 说目标，别说形式

你不写规格。你说哪里不对或你想要什么，再加上任何你已经知道的、能省智能体时间的东西：

```text
/poteto-mode users get two notifications after a retry. repro first, then fix and verify.
```

这是一条 Bug fix 提示词。"repro first" 是一条真实的约束，不是客套，playbook 会遵守它。看着 todo 列表被 Bug fix 的步骤填满。

## 提示词里放什么

一条有用的提示词最多携带五样东西，每样都用一句话装下：

- **目标。** 说哪里不对，或你想要什么。
- **完成检查。** 它必须能通过或失败。"做得更好"和"忙一小时"都不是检查。
- **你想看到的证据。** 要真实的命令输出、流程录像、存下来的值，或前后对比的数字。
- **你已经知道的。** 一个症状、一条复现步骤、一行日志或一个链接，都能省掉智能体一次搜索。
- **真实的约束。** "先复现"、"先别改任何代码"、"零行为变化"、"让我先评审再继续"，每一条都会改变智能体的做法。

这里有一条把五样都齐了的提示词：

```text
/poteto-mode the csv export drops its last row since yesterday's deploy. failing job id is 4812. repro first, then fix. done means the 60k-row fixture exports every row. show me the row counts before and after.
```

有两样值得省略：

- **怎么做。** 说要达成什么，给智能体余地去找一条比你会选的更好的路。列一串技能也是一样，见下面的陷阱。
- **一开始你关于原因的理论。** 一个说出口的猜测会把搜索范围缩到你指的那个地方。先让智能体复述问题，再分享你的直觉。

对于嘈杂的报告，比如一个长线程或一个含糊的 bug，把复述设为第一步：

```text
/poteto-mode read this thread. restate the underlying issue in your own words, in plain english. don't change any code yet.
```

误读会在复述里暴露出来，早于任何代码产生。在那里纠正它，代价是一条消息，而不是一次错误的修复。只要复述、不要 playbook，就运行 [`/in-your-own-words`](../../skills/in-your-own-words/SKILL.md)。它会复述智能体认为你的目标是什么、你想解决什么问题。

当你不确定一条提示词是不是瞄对了，在发送前对它运行 [`/sharpen`](../../skills/sharpen/SKILL.md)：

```text
/sharpen write a migration guide for the v2 config format.
```

智能体会说出一位顶尖专业人士会做而你没要求的那些事、他们会从最原始的材料入手、会用的方法和工具，以及除你或智能体之外谁能证明结果是对的。然后它重写你的提示词，让它恰好要求这些，更深但不更大。重写稿要求智能体对任何实验能定的选择先做原型，并根据观察推荐一个选项；产品层面的和偏好层面的选择则留给你。它不执行任务。读一遍重写稿再发送，比如用 `/poteto-mode` 发。

当你说不清自己想要什么时，先对你自己的描述和文件运行 [`/reframe`](../../skills/reframe/SKILL.md)：

```text
/reframe the settings page saves some fields right away and others only on submit, and people lose edits.
```

智能体会给出 8 到 12 个专家术语，按每个会多大程度改变你所构建的东西排序。每个都附带它对应的你描述中的那部分、一个使用它的真实项目（链接经过核对），以及它让你能向智能体要求什么。它还会从用其他名字解决同一问题的 2 到 3 个相邻领域借用术语，并说明每种类比在哪里失效。然后用新词重写你的描述。把重写稿发出去，或者对它运行 `/sharpen`。

## 后续要短

当对话里已经有上下文时，提示词可以缩到几乎没有。下面这些都够了：

```text
/poteto-mode do it
```

```text
continue
```

```text
keep going until done
```

短之所以有效，是因为 playbook 持有结构，而自定义模式让 `/poteto-mode` 每一回合都在上下文里。[安装 pstack](./01-setup.md#run-your-first-task)展示了如何开启一个自定义模式。你的话承载意图，技能承载严谨性。

## 用"新任务"切换任务

长对话会累积上一个任务的上下文。当你换话题时，明确说出来：

```text
/poteto-mode new task. figure out why the cache entry survives logout. don't change any code yet.
```

"new task" 告诉 `/poteto-mode` 重新匹配，而不是继续之前的 playbook。"don't change any code yet" 把这一条钉在 Investigation 上。没有这两个短语，一个正处于 Feature 中途的模式，容易把你的问题当成下一步功能。

## 给并行工作配一台自己的机器

如果你在一台电脑上对同一个仓库跑好几个智能体，它们会争抢工作树、端口和构建产物。最干净的隔离是[云端子智能体](https://cursor.com/docs/subagents#cloud-subagents)。每一个都有自己的虚拟机和分支，所以它能安装依赖、运行你的应用、录制结果视频，而不碰你的机器。在任务前输入 `/in-cloud`，或者让父对话把工作交给云端子智能体。

当工作必须留在本地时，一开始就要求一个 worktree：

```text
/poteto-mode new task. branch off <base> in a fresh worktree, then port the parser change there.
```

每个任务都在自己的分支和 worktree 里，意味着没有智能体踩到别人的文件。worktree 消耗磁盘和机器资源，所以一台笔记本一次只能跑几个。[开 PR 的 playbook](../../skills/poteto-mode/playbooks/opening-a-pr.md) 已经在一个 worktree 里处理代码改动，所以通常只有在某个特定的 base 或位置很重要时，你才需要说这句。

worktree 会不断累积。当磁盘吃紧时，问：

```text
/poteto-mode what's eating my disk? prune the worktrees that are safe to prune.
```

[worktree 清理 playbook](../../skills/poteto-mode/playbooks/worktree-cleanup.md) 会按合并状态、未提交的工作、以及还有哪些对话在碰它，对每个 worktree 分类。它只删除证据能放行的那些，并对任何还持有未提交工作的对象暂停下来等你决定。

## 让它一直跑

当你离开时，说清怎样算完成，然后走：

```text
/poteto-mode im stepping away. keep going until the migration check reports zero old callers. log your decisions.
```

你稍后会评审的工作，会路由到 [`/figure-it-out`](../../skills/figure-it-out/SKILL.md)，它设计这次运行的阶段，并维护一份 [`/show-me-your-work`](../../skills/show-me-your-work/SKILL.md) 决策日志。[在你睡觉时运行工作](./07-overnight.md)覆盖了完整的通宵契约。

**陷阱：** 不要在提示词里枚举技能（"用 /architect，然后 /arena，然后 /interrogate……"）。playbook 已经给它们排好了顺序，手写的顺序通常会重排或丢掉 playbook 本会保留的步骤。只有当你想覆盖某个具体选择时，才点名技能。

读 [`poteto-mode`](../../skills/poteto-mode/SKILL.md) 本身，了解完整的路由规则。

下一步：[理解代码](./03-understand.md)。
