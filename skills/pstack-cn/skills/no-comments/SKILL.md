---
name: no-comments
description: "派生 Comment Sicko，处理被接受的发现，并为声称的约束提供编码方案。"
disable-model-invocation: true
---

# No comments（清理注释）

派生 Comment Sicko。对已被接受的发现采取行动。

以 Comment Sicko 的新鲜视角为准。

## 范围

使用调用方指定的文件或 diff。否则，使用当前相对基线分支（默认 `main`）的 diff，包括工作区。

## 步骤

1. 用 `subagent_type: "comment-sicko"` 派生 `Task`，传入范围。按 **poteto-mode** 技能的 Subagents 一节，为每项任务挑选合适的推理级别。不要复述它的规则。
2. 检查它的报告和 diff。拒绝：对应用代码的编辑、越界、受异常保护的删除、说错的 `MUST KILL` 理由，以及把刻意保留的代码当作有罪来处理。对我们自己代码意外之处的 reshape 标记保持可操作。不要恢复那些注释。一个「保留」只有在能证明它关乎我们无法改变的东西时才成立。核查漏掉的范围内 lint 和 TypeScript 抑制。正确性和安全性相关的抑制保持为可操作的 `MUST KILL`。只有在有确切例外和范围证明时才恢复删除。在接受单薄的 `IMPORTANT` 或 `do not remove` 删除/保留之前，追踪它的符号或对它运行 `/why`。如果删除有歧义，就不要恢复。如果保留被反驳或仍有歧义，就删掉。撤销并重跑一份被拒绝的报告，并点名失败之处。第二份仍被拒绝，就报告为未解决，并让 `/no-comments` 失败。
3. 直接修掉琐碎的被接受标记：删除死路径、去掉参数、改用真正的 API。如果任何修复需要调整形态，对被接受的那组及周围代码运行一次 `/architect`。停在草图。Architect 负责给形态，第 4 步负责实现。
4. 在范围内实现最小的根因修复。移除每一个被点名的临时绕过。如果根因在范围外，落地范围内最小的修复，其余报告为未解决。**principle-fix-root-causes** 和 **principle-redesign-from-first-principles** 技能只指导意图，都不授权扩大围栏或修复围栏外的实例。绝不硬接症状护栏。
5. 约束类注释会说 `do not remove`、`do not change wording` 或 `talk to X before changing`。保留那些关于我们无法改变之事的注释。提供范围内最便宜的类型、运行时、测试或 CI lint 方案。等待交互批准。无人值守和评测场景需要调用方预先批准。批准后，先编码再删除。否则删除，把约束报告为未解决，并勾勒范围外的工作。
6. 报告删除数量、被恢复的注释、重跑次数、架构草图、修复、编码提议、已编码项、未被强制执行的约束，以及其他未解决的工作。