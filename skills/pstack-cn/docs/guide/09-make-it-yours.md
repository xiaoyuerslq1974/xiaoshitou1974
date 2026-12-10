# 把它变成你的

poteto-mode 是一个人的风格。它底下的 playbook、路由和模型角色，换成你的风格一样好用。这一页涵盖：生成一个个人模式、从一次会话里捕获教训、修复仓库让智能体不再重复错误、精简面向智能体的文字、编写一个聚焦的技能，以及在信任之前先测试一次技能改动。

起步比你以为的要小。第一天你不需要很多技能，甚至不需要这整个插件。把提示词写清楚，观察智能体在哪里失败，当同样的失败出现两次时，再加一个技能或一项检查。

## 用 `/automate-me` 生成你自己的模式

```text
/automate-me
```

你不用描述你的风格，因为 [`/automate-me`](../../skills/automate-me/SKILL.md) 会从你的历史里读出来。它在当前工作区挖掘你最近的对话记录，找出反复出现的偏好——你喜欢的回复方式、委派、验证、代码、行文和流程，然后问你哪些模式真的是你。它通过 Cursor 内置的 `create-skill` 流程起草 `.cursor/skills/<你的名字>-mode/SKILL.md`，用 [`/unslop`](../../skills/unslop/SKILL.md) 跑一遍草稿，并从一个 worktree 开一个 PR，让你像评审其他改动一样评审它。

当你的习惯漂移时，再跑一次：

```text
/automate-me update my mode skill with everything since its last edit
```

Update mode 只挖掘该技能上次改动以来的历史。它保留你没有反驳过的规则，修订有新证据的规则，并只为新的模式添加章节。

## 用 `/reflect` 捕获一次会话的教训

就在一个让你有所领悟的任务之后，运行：

```text
/reflect that took way too long. capture what we learned so the next run doesn't repeat it.
```

[`/reflect`](../../skills/reflect/SKILL.md) 读取对话记录，只保留会改变未来智能体工作的教训，并把提议分成 `Accepted`（接受）、`Rejected`（拒绝）和 `Backlog`（待办）。在任何技能改动之前，它都等你批准。只有当一条提议会改变未来的决定时，才批准它。一次奇怪的会话只是轶事，不是规则。

## 用 `/correct` 修复环境

当你一次又一次为同样的错误纠正智能体时，修复属于仓库，而不是你的下一条提示词。按各项能多好地守住来排序：

1. 用架构或更好的数据结构让这个错误不可能发生。
2. 用类型、或用一个错误信息里点明修复方法的 lint 或 CI 检查来阻挡它。
3. 用测试抓住它。
4. 写成文档或智能体规则。智能体跳过一条规则时什么都不会失败，所以它排在最后。

人工评审不在这个列表里。一个必须在每个 PR 上抓同一个错误的评审者，正是这件事要解决的问题。[`/correct`](../../skills/correct/SKILL.md) 来做这件事：

```text
/correct agents keep calling the database client directly instead of going through the repository layer
```

它读取最近的提交、回退、评审意见和解释临时绕过的注释，然后把错误归成类。一类一旦发生过两次就算数。它按频率最高的类逐一提交修复，在起作用的最高层级上，并证明每项新检查能在一个真实的历史错误上失败。它还在智能体指令文件里维护一张表，把每条规则和强制执行它的东西配对，这样一条没人执行的规则会作为重复出现暴露出来。回复会列出每一类及其证据、所选层级、以及为什么更高层级不管用。

不带参数运行它，它会自己从历史里找出错误类别。`/reflect` 和 `/correct` 分工不同。`/reflect` 从一次会话改进技能。`/correct` 改变仓库，让某一类错误回不来。当修复是一个新边界时，把它和 `/architect` 配对。[并行运行多个项目](./07-overnight.md#run-many-projects-in-parallel)里有一条提示词，能对整个仓库同时做这两件事。

## 用 `/no-prose` 精简面向智能体的文字

```text
/no-prose
```

[`/no-prose`](../../skills/no-prose/SKILL.md) 审查范围内的非结构化、面向智能体的 markdown（`AGENTS.md`、`CLAUDE.md`、`.cursor/rules/**`、`.cursor/skills/**` 和架构文档），把机械上可强制执行的断言编码成代码、类型、lint 或测试，并删除代码或已有检查已经强制的断言。如果有文字幸存，它按 [Eval playbook](../../skills/poteto-mode/playbooks/eval.md) 做一次三臂盲法消融，删掉任何达不到预先注册的精简标准的文本。

`/correct` 和 `/no-prose` 分工不同。`/correct` 从智能体反复犯的错误出发并编码修复。`/no-prose` 自上而下审查现有的文档、规则和技能，删掉盲法消融测试不过的文字。

## 编写一个聚焦的技能

当你已经知道要捕获的工作流时：

```text
/poteto-mode write a skill for verifying database migrations in this repo
```

编写一个技能会走 [Authoring or modifying a skill playbook](../../skills/poteto-mode/playbooks/authoring-a-skill.md)，它经由 Cursor 内置的 `create-skill`，校验 frontmatter 和链接，并通过 Opening a PR playbook 交付结果。面向智能体的文字有更高的标准，因为一句没用的话会变成未来某个智能体遵循的指令。让这个 playbook 守住那条标准，而不是手写一个 `SKILL.md`。

两种特殊情况各有自己的生成器。一个必须驱动你的应用并证明行为的技能，是验证技能，改用 [`/create-verification-skill`](../../skills/create-verification-skill/SKILL.md) 和 [`/maintain-verification-skill`](../../skills/maintain-verification-skill/SKILL.md)。一个用模型检查器、证明或其他验证器检查你代码某个属性的技能，是形式化验证技能，改用 [`/create-formal-verification-skill`](../../skills/create-formal-verification-skill/SKILL.md) 和 [`/maintain-formal-verification-skill`](../../skills/maintain-formal-verification-skill/SKILL.md)。[验证并交付](./06-verify-and-ship.md#prove-a-property-with-a-formal-verification-skill)覆盖了这两种。

## 用 `/technical-writing` 按标准写文档

技能不是你交付的唯一文字。对文档、RFC、readme、PR 描述和提交信息：

```text
/technical-writing review the readme changes
```

[`/technical-writing`](../../skills/technical-writing/SKILL.md) 应用一套分层标准。它的目标是让一个疲惫的工程师第一遍就能读懂的文字。它先定文档的形态（教程、操作指南、参考或解释），然后逐句推敲：谁做什么、一句一个想法、没有任何能读出两种意思的地方。用它评审你或智能体刚写的东西，或在你要一份文档时提前点名它。

## 盲测一次技能改动

一次技能编辑会影响每一个未来的会话，所以要像对待实验一样测试它。采用别人的技能也一样。在保留它之前，先检查它是否让你的工作变好。

```text
/poteto-mode run the eval playbook on this skill change. same task for both variants, candidates stay blind.
```

当一个技能总是做不到、而你知道它该做什么时，在一个任务里改它并测试它：

```text
/poteto-mode update the review skill so it flags missing migrations, and eval the change.
```

提前要求评测能让这次编辑保持诚实。根据一次糟糕会话写出的修复，容易过拟合那次会话，经过多次编辑后技能会漂移。评测会在它交付前抓住漂移。

[Eval playbook](../../skills/poteto-mode/playbooks/eval.md) 围绕一种失效模式构建：观察者效应。一个知道自己正被评估的智能体，行为会不一样。所以候选智能体拿到的是一个看起来自然的任务、在清理过的目录里，绝不出现 "eval" 或 "candidate" 这样的词，也绝不知道彼此的存在。一位评审者用中立的标签给所有输出打分，而链路遵循程度根据每个候选实际读了哪些文件来评分，而不是根据它声称读了什么。

在接受结论之前，自己读每一份输出。如果你不同意评审者，先怀疑评分标准，再怀疑你的判断。

## 用 `/make-bot-ui` 构建 bot 界面

有一个场景化技能是给 Grok Bot 用户用的。[`/make-bot-ui`](../../skills/make-bot-ui/SKILL.md) 构建一个小页面，其按钮通过一个 webhook 例程唤醒 bot。比如，你可以刷过一个评审队列，每次滑动都让 bot 处理那一项。你机器上的一台服务器持有 webhook 的 sender key，所以这个 key 永远不会到达浏览器或对话。这个技能还涵盖如何在 Tailscale 上暴露该页面。

**陷阱：** 不要因为技能表现异常就在任务中途编辑它。在它自己的 PR 里修它，让当前任务继续。一次技能编辑如果缠进功能工作里交付，对评审不可见，也无法评测。

下一步：[配方与陷阱](./10-recipes-and-pitfalls.md)。
