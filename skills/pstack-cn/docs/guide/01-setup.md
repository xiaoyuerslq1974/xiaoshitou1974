# 安装 pstack

这一页你会安装插件、选择 pstack 用哪些模型，并运行第一个任务。安装就是一条命令加一段简短对话。

## 安装插件

在 Cursor 对话里，运行：

```text
/add-plugin pstack
```

Cursor 会确认插件已安装。

在 Claude Code 里，运行 `/plugin marketplace add cursor/plugins`，然后 `/plugin install pstack@cursor-plugins`。Claude Code 会给插件命令加前缀，所以本指南里每条命令在那里都要带一个 `pstack:` 前缀，比如 `/pstack:setup-pstack`，它把模型规则写入 `~/.claude/rules/pstack-models.md`。[Claude Code 适配器](../harness/claude-code.md)覆盖了其他差异。

## 选择模型

运行：

```text
/setup-pstack
```

[`/setup-pstack`](../../skills/setup-pstack/SKILL.md) 会检测你能访问哪些模型，询问一个推理预算，展示每个角色（代码委派、判断、评审团），并问你想要什么。回答这些问题。它会写入 `~/.cursor/rules/pstack-models.mdc`，一条每个 pstack 技能都会读取的小规则。

默认值和 `large` 预算一样。代码、行文和判断运行在 `xhigh` 推理档的 Opus 5.5 上，评审团和 swarm 工作者运行在 `high`。没有任何角色运行在 `xhigh` 之上。在评审团之外，Fable 5.2 只在你为某个任务点名它、或同一份简报的两次 Opus 5.5 运行都未通过检查时才会运行。`medium` 把每个角色降一级，`small` 降两级，二者都花更少的 token。

你只覆盖你在意的部分。规则里没有哪一行的角色，就保留技能的默认值。要恢复默认，删掉那个角色的那一行。重跑 `/setup-pstack` 会保留模型与默认值不同的任何角色。默认值变化时，变化之前写下的规则仍会钉住旧默认值，直到你再次运行 `/setup-pstack`。那次运行会替换它认识的旧默认值、告诉你替换了哪些，并保留你的其他选择。要去掉一条它不认识的钉住规则，先删掉那个角色的那一行或整个文件。

你可能在想，如果用 Auto 会怎样。把一个角色设为 `inherit-parent` 或 `auto`，pstack 就会省略子智能体的 `model` 字段，于是子智能体继承你父对话的模型。两个值意思相同，都不是模型 slug。对评审团角色，这个值是一个列表，每个条目运行一个子智能体，所以列表长度决定评审团规模。setup 还会配置 `swarm workers`，即每个 `/swarm` 工作者的默认模型，除非某次竞速为每个分支指定了模型。

## 接受验证提议，或者不接受

在 setup 末尾，`/setup-pstack` 会寻找一种在你的项目里证明应用行为的方式，要么是一个 `verify-*` 技能，要么是一个已有的 harness。如果两者都没找到，它会提供一次机会，用 [`/create-verification-skill`](../../skills/create-verification-skill/SKILL.md) 生成一个。

答应，它就会写入 `.cursor/skills/verify-<app>/`，一个项目本地技能，教智能体像用户一样驱动你的应用。它在交付之前会先证明这个技能可用一次。拒绝，setup 就继续往下。你可以随时自己运行 `/create-verification-skill`。[验证并交付](./06-verify-and-ship.md#create-a-project-verification-skill)会深入讲它。

如果你是 pstack 新手，答应。一个能检查自己工作的智能体会一直干到检查通过。一个不能的智能体，会把每个结果都交回给你手工检查。在本指南所有内容里，验证技能的回报最大。

然后 setup 会提供一次机会，用 [`/create-formal-verification-skill`](../../skills/create-formal-verification-skill/SKILL.md) 生成一个形式化验证技能，除非项目已经有了一个。测试检查的是有人想到要写的用例。形式化验证技能检查你代码的一个关键属性，比如"一个任务绝不会同时运行两次"，在给定范围内覆盖所有情况。当你的代码有并发、重试、状态机或解析器，且 bug 代价高、测试又很少触达到崩溃的用例时，就答应。否则拒绝，等情况变化了再运行。[验证并交付](./06-verify-and-ship.md#prove-a-property-with-a-formal-verification-skill)有讲解。

setup 之后，开启一个新对话。模型规则对新会话生效。

## 控制成本

pstack 会在子智能体和评审团上多花 token。这是严谨性的代价。要少花一些：

- 重跑 `/setup-pstack`，选一个更小的推理预算或更便宜的模型。主对话用强模型、代码角色用更便宜更快的模型，是个不错的搭配。
- 把一个角色设为 `auto` 或 `inherit-parent`，让它运行在对话自身的模型上。
- 缩短评审团列表。每个条目运行一个子智能体。
- 把 `/poteto-mode` 留给需要严谨性的工作。一个细小、明显的改动不需要。

## 运行第一个任务

挑一个真实但小的事情，像你会向同事描述的那样描述它：

```text
/poteto-mode add a --json flag to this command. text output stays byte-identical. verify both.
```

盯着 todo 列表。它最前面的几项就是匹配到的 playbook 的步骤，这里是 Feature playbook，逐字复制而来。

从这儿你可以输入正常的后续。要让 `/poteto-mode` 在整个对话里保持开启，用 Option+Enter（Mac）或 Alt+Enter（Windows）而不是 Enter，从 `/` 菜单选中它。这会让它成为一个[自定义模式](https://cursor.com/docs/skills#using-a-skill-as-a-custom-mode)，每一回合都留在上下文里，直到你退出它。自定义模式在智能体窗口和 CLI 里都可用。直接按 Enter 只会把技能附加到一条消息上，随着对话推进它会淡出。

下一步：[通过 `/poteto-mode` 路由工作](./02-poteto-mode.md)。
