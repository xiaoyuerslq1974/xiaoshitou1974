# 用原则名来驾驭

pstack 把 24 条原则作为独立技能随附。`/poteto-mode` 在每个多步骤任务开始时读取它们的索引，应用任务触发的那些，并在回复里点名每条被应用的原则以及它改变了哪个决定。

你不用调用原则。你用它们的名字来驾驭。每个名字指向一条智能体已经读过的完整规则，所以一个短语比一整段指令更精确地改变工作方向。

## 实践中的驾驭

假设智能体正要往三个已有的适配器上再硬拼一个新适配器：

```text
use subtract before you add. delete the obsolete adapters first, then design what's left.
```

假设它因为构建通过就声称成功：

```text
apply prove it works. run the real import flow and show me the written records.
```

假设两个并行尝试正要写入同一条分支：

```text
separate before serializing shared state. give each attempt its own worktree, no locks.
```

每个短语都能奏效，是因为它背后的规则很具体。智能体仍然得在回复里说出该规则改变了哪个决定。一条原则引用而背后没有决定，意味着智能体只是说出了规则的名字却没有应用它。

## 24 条，简述

核心原则决定要构建多少、以及何时重新思考设计：

- [Laziness Protocol（惰性协议）](../../skills/principle-laziness-protocol/SKILL.md)偏好删除，以及能解决问题的最小改动。
- [Foundational Thinking（基础思维）](../../skills/principle-foundational-thinking/SKILL.md)在写逻辑之前先选好核心数据结构。
- [Redesign from First Principles（从第一性原理重新设计）](../../skills/principle-redesign-from-first-principles/SKILL.md)把新需求当作从第一天起就存在那样整合进来。
- [Attack the Premise（攻击前提）](../../skills/principle-attack-the-premise/SKILL.md)写下两次或更多失败修复所共享的前提，并在下一次修复前直接检验它。
- [Subtract Before You Add（先减后加）](../../skills/principle-subtract-before-you-add/SKILL.md)在其之上构建之前先移除负担。
- [Minimize Reader Load（最小化读者负担）](../../skills/principle-minimize-reader-load/SKILL.md)折叠读者必须在脑中记住的层和隐藏状态。
- [Outcome-Oriented Execution（结果导向执行）](../../skills/principle-outcome-oriented-execution/SKILL.md)让重写收敛到目标设计，而不是保留一次性的兼容状态。
- [Experience First（体验优先）](../../skills/principle-experience-first/SKILL.md)选择用户的结果，而不是实现的方便。
- [Exhaust the Design Space（穷尽设计空间）](../../skills/principle-exhaust-the-design-space/SKILL.md)在没有先例时构建两三个相互竞争的原型。
- [Build the Lever（构建杠杆）](../../skills/principle-build-the-lever/SKILL.md)构建那个能做或证明工作的脚本，让评审者能重新运行它。当一个智能体不断手工做同一件事时，让它写出它希望拥有的那个工具或技能。如果一个脚本能以相同方式完成某一步，就用脚本，把智能体留给需要判断的决策。

架构原则决定状态、校验和兼容性放在哪里：

- [Model the Domain（建模领域）](../../skills/principle-model-the-domain/SKILL.md)把重复的规则编码进一个结构，而不是散落的条件判断。
- [Boundary Discipline（边界纪律）](../../skills/principle-boundary-discipline/SKILL.md)在边界校验，信任内部类型。
- [Type System Discipline（类型系统纪律）](../../skills/principle-type-system-discipline/SKILL.md)让非法的状态无法表达。
- [Make Operations Idempotent（让操作幂等）](../../skills/principle-make-operations-idempotent/SKILL.md)让重试收敛到同一个终态。
- [Migrate Callers Then Delete Legacy APIs（先迁移调用方再删除遗留 API）](../../skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md)在同一波里迁移和删除。
- [Separate Before Serializing Shared State（串行化共享状态前先分离）](../../skills/principle-separate-before-serializing-shared-state/SKILL.md)在加入协调之前先消除共享。

验证原则定义什么才算证明：

- [Prove It Works（证明它有效）](../../skills/principle-prove-it-works/SKILL.md)验证真实产物，而不是代理指标。
- [Fix Root Causes（修复根本原因）](../../skills/principle-fix-root-causes/SKILL.md)在改代码之前先复现并追溯到原因。
- [Sequence Work into Verifiable Units（把工作排成可验证的单元）](../../skills/principle-sequence-verifiable-units/SKILL.md)让每个小单元以一次检查结束，再开始下一个。
- [Test Behavior, Not Implementation（测试行为而非实现）](../../skills/principle-test-behavior-not-implementation/SKILL.md)断言代码使用者能观察到的东西，这样当行为破坏时测试会失败，而内部改变时测试仍能通过。
- [Explain the Number（解释数字）](../../skills/principle-explain-the-number/SKILL.md)在任何人信任或报告一个测量出的数字之前，指出限制它的因素，并排除它测到的是别的东西。[`/benchmark-checklist`](../../skills/benchmark-checklist/SKILL.md)把它变成你要从真实运行回答的七个问题。

委派原则让并行工作保持理智：

- [Guard the Context Window（守护上下文窗口）](../../skills/principle-guard-the-context-window/SKILL.md)把批量读取路由给子智能体，把发现留在主对话里。
- [Never Block on the Human（绝不在人这里卡住）](../../skills/principle-never-block-on-the-human/SKILL.md)对可逆的工作继续做，并把结果呈现出来。

还有一条元原则：

- [Encode Lessons in Structure（把教训编码进结构）](../../skills/principle-encode-lessons-in-structure/SKILL.md)把你已经重复过两次的建议变成 lint、检查或脚本。[`/correct`](../../skills/correct/SKILL.md)把它应用到整个仓库，见[把它变成你的](./09-make-it-yours.md#fix-the-environment-with-correct)。

不要背这张清单。现在快速浏览一遍，等下次你抓到智能体在做某个这里的名字本可避免的事情时，再回来查。词汇就是这样记住的。

下一步：[把它变成你的](./09-make-it-yours.md)。
