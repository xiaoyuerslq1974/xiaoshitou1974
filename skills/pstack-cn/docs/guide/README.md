# pstack 指南

当你不再微观管理智能体时，pstack 的效果最好。你描述想要什么、以及怎么算完成。`/poteto-mode` 挑选 playbook、在步骤需要时运行其他技能，并把证据展示给你。本指南用真实的提示词教你这个习惯。

你将学到：

1. [安装 pstack](./01-setup.md)。安装插件并选择模型。
2. [通过 `/poteto-mode` 路由工作](./02-poteto-mode.md)。给它一个目标，看它挑选 playbook。
3. [理解代码](./03-understand.md)。一次只读调查，然后在动手改任何东西之前用 `/how`、`/why`、`/teach` 和 `/recall`。
4. [设计改动](./04-design.md)。在代码锁定形态之前，用 `/architect`、`/arena`、`/swarm`、`/interrogate`、原型和计划。
5. [构建并清理改动](./05-build-and-clean.md)。构建类 playbook、`/tdd`、`/unslop` 和 `/no-comments`。
6. [验证并交付](./06-verify-and-ship.md)。在真实应用上证明行为，对测试很少触及的部分做形式化验证，用 `/benchmark-checklist` 审查数字，然后开一个聚焦的 PR 并推进到合并。
7. [在你睡觉时运行工作](./07-overnight.md)。循环之前的信任、一份通宵契约、一份可审计的决策日志，以及能超越单个智能体扩展的 Projects 和 automations。
8. [用原则名来驾驭](./08-principles.md)。能在任务中途改变智能体方向的 24 个名字。
9. [把它变成你的](./09-make-it-yours.md)。你自己的模式、用 `/correct` 处理重复错误，以及如何测试一次技能改动。
10. [配方与陷阱](./10-recipes-and-pitfalls.md)。可复制的提示词和要避开的错误。

第一次请按顺序读这些页面。之后，每一页都可以独立阅读。

当你卡住、或分不清该用哪个技能时，带上你的问题输入 [`/poteto-help`](../../skills/poteto-help/SKILL.md)：

```text
/poteto-help which skill should i use to review this branch?
```

它会给出答案、递给你一条可发送的提示词，并链接到答案所来自的技能或指南页。它不会开始工作，因为一次 pstack 运行会花掉真实的 token，所以你准备好时再发送那条提示词。它只在你输入它时运行。

## 如果你只记住一件事

用你自己的话，给智能体一个目标和一个检查它的办法：

```text
/poteto-mode the export writes duplicate rows when a retry lands mid-run. repro first, then fix and verify.
```

你不需要点名某个 playbook 或列出技能。"repro first" 和一个可检查的结果，就是 `/poteto-mode` 所需的全部路由信号。它匹配到 Bug fix playbook，把步骤复制进 todo 列表，并在每一步触发时调用合适的技能。

下一步：[安装 pstack](./01-setup.md)。
