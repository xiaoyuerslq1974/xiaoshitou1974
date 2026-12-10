---
name: setup-pstack
description: 配置 pstack 每个角色使用哪些模型、以及推理预算多少。检测你可用的模型，并写一条始终应用的规则覆盖技能默认值。用于 /setup-pstack、「配置 pstack 模型」、「pstack 预算」，或更改 pstack 的模型选择。
---

# Setup pstack

写 `~/.cursor/rules/pstack-models.mdc`，一条始终应用的规则，按角色设置 pstack 的模型。

## 步骤

### 1. 检测可用模型

枚举本会话中你能传给 `Task` 子智能体的模型 slug。那是可靠的来源。如果 Cursor 还暴露了列出用户有权使用模型的 API 或 CLI，优先用它以求完整。如果一个都检测不到，就让用户粘贴他们能用的 slug。绝不写入你没确认可用的真实 slug。别名 `inherit-parent` 和 `auto` 始终有效，即便它们不是检测到的 slug。

### 2. 载入当前状态

默认的角色到模型映射就是第 5 步展示的规则形态。如果 `~/.cursor/rules/pstack-models.mdc` 已存在，读它，把它的 `# budget` 行和角色值当作当前选择。否则从那些默认值开始。角色不在第 5 步里的行（比如 `hardest tasks`、`architect runners`、`reflect tooling`、`why investigators`）来自已退役的角色，丢掉。

更旧的默认值曾把另一个 Gemini 模型、再往前是 `gemini-4-neon-high` 放在评审席位。所以在任何规则里，面板角色（`arena runners`、`arena cross-judge pool`、`interrogate reviewers`）中的 `gemini-4-neon-high` 条目、或除 `gemini-4-neon-*` 以外的 `gemini-4-*` 条目，都是旧默认值。每一处都改成 `gemini-4-neon-xhigh`。其他任何层级的 Gemini 4 Neon 条目是用户的选择，保留。告诉用户你替换了哪些条目。

没有 `# defaults: 3` 行的规则来自更旧的设置。那套设置为每个角色都写了一行，所以其中一些值是旧默认值而非选择。在第 3 步之前，替换这些值：

- 一个恰好由一个 `claude-fable-*` 条目、一个 `claude-opus-*` 条目和一个 `gemini-*` 条目（任意顺序）组成的 `arena cross-judge pool` 列表，改用该角色第 5 步的列表。Fable 和 Opus 属于同一厂商，所以 Fable 条目能评审的地方，Opus 条目也能。
- 一行 `# budget: unlimited` 改为 `large`，因为没有任何角色跑在 `xhigh` 之上。
- 如果规则也没有 `# defaults: 2` 行，那么旧 slug 就是匹配 `grok-*` 的那些。`feature, refactoring`、`bug-fix`、`perf-issue`、`hillclimb` 或 `swarm workers` 里的旧 slug，改用该角色第 5 步的默认值。在面板角色（`arena runners`、`arena cross-judge pool`、`interrogate reviewers`）里，一个恰好由一个 `claude-opus-*` 条目和一个旧 slug（任意顺序）组成的列表，改用该角色第 5 步的列表。在任何其他列表里，每个旧 slug 改成 `claude-opus-5-5-high-fast`。

其他每个值都是用户的选择，保留，包括任何其他角色里的旧 slug，以及每个 `inherit-parent` 或 `auto` 值。告诉用户你替换了哪些值。

### 3. 预算、映射并确认

**(a) 询问预算。** 优先用 AskQuestion 而不是自由文本。提供这三个选项，标签要完全一致，并在规则记录了当前预算时说出它。没有规则时，说明 `large` 与技能默认值一致。

- `large — xhigh reasoning`（xhigh 推理）
- `medium — high reasoning`（high 推理）
- `small — medium reasoning`（medium 推理）

**(b) 应用。** 从技能默认值构建工作表；重跑时，保留你按家族、列表或别名（`inherit-parent`、`auto`）改过的任何角色。家族就是 **arena** 技能的 Phase A 定义的那些，所以 Fable 是独立家族。每个角色有一个目标投入度，即把它默认值的投入度按预算移动。`large` 保持不变，`medium` 降一级，`small` 降两级，阶梯是 `xhigh` > `high` > `medium` > `low`。没有角色跑在 `xhigh` 之上，处于阶梯底部的目标就留在那里。大多数默认值在 `xhigh`，每个预算标签都点名了它们落在哪。把角色里每个真实 slug 的投入度标记（包括面板条目）设为该角色的目标。投入度标记是最后一个 token，或者尾随 `fast` 前的那个。如果结果不是检测到的 slug，就用同家族中投入度不高于目标且最高的那个已检测 slug，否则把该角色标为需要选择。`inherit-parent` 和 `auto` 不变。所以 `medium` 把 `claude-opus-5-5-xhigh-fast` 变成 `claude-opus-5-5-high-fast`，把 `claude-opus-5-5-high-fast` 变成 `claude-opus-5-5-medium-fast`；`small` 把它们变成 `claude-opus-5-5-medium-fast` 和 `claude-opus-5-5-low-fast`。Opus 5.5 始终跑它的 `-fast` slug，所以每个 Opus 5.5 值都以 `-fast` 结尾。Fable 5.2 和 Gemini 没有 fast slug，绝不要写一个。Gemini 4 Neon 的 slug 从 `low` 到 `xhigh`，没有 `max` 或 `fast` slug，所以它的席位跑在 `gemini-4-neon-xhigh`，它的最高 slug。面板角色里的 Gemini 4 Neon 条目取它自己的目标，即 `xhigh` 按预算移动，所以 `large` 保留 `gemini-4-neon-xhigh`，`medium` 写 `gemini-4-neon-high`，`small` 写 `gemini-4-neon-medium`。

**(c) 展示角色并确认。** 展示每个角色及其模型，把任何不在检测集合里的真实 slug 标为需要选择。还要列出第 2 步丢掉的每一行。问是按原样接受还是改特定角色，提供 `xhigh` 或以下的已检测模型，加上 `inherit-parent` 和 `auto`（两者都表示：该角色跑在父聊天模型上，这也是 Auto 用户保持在 Auto 的方式）作为选项。优先用 AskQuestion 而不是自由文本。对于面板角色（arena runners、interrogate reviewers），值是一个列表，每个条目跑一个子智能体，别名条目也算，所以列表长度决定数量。`arena cross-judge pool` 也是列表，但 Arena 只跑一个评审者。它只按列表顺序尝试来自父级以外厂商的值，所以按偏好排序。Fable 和其他 Claude 模型属于同一厂商。`inherit-parent` 或 `auto` 值永不评审。`swarm workers` 是每个 worker 的默认模型，除非某次竞赛或比较按臂指定了别的模型。

### 4. 校验

写入的每个真实 slug 都必须在检测集合里，且为 `xhigh` 或以下。`inherit-parent` 和 `auto` 始终通过。如果选定的真实 slug 不可用，停下再问一次。

### 5. 写规则

写 `~/.cursor/rules/pstack-models.mdc`，带 `alwaysApply: true`、`# defaults: 3` 行、一条带所选标签及该标签所命名投入度的 `# budget` 行，每个角色一行，使用 poteto-mode 用的同样标签。覆盖整个文件，让重跑保持幂等。形态：

```
---
description: pstack per-role model choices (overrides skill defaults)
alwaysApply: true
---
# pstack model configuration. One line per role. Delete a line to fall back to the skill default.
# `inherit-parent` or `auto` as a value: the role runs on the parent chat model (omit Task `model` and spawn `generalPurpose`). Alias entries in a panel list still count toward its fan-out.
# defaults: 3
# budget: large (xhigh)
feature, refactoring: claude-opus-5-5-xhigh-fast
bug-fix: claude-opus-5-5-xhigh-fast
perf-issue: claude-opus-5-5-xhigh-fast
hillclimb: claude-opus-5-5-xhigh-fast
judgment and prose: claude-opus-5-5-xhigh-fast
arena runners: claude-fable-5-2-high, claude-opus-5-5-high-fast, gemini-4-neon-xhigh
arena cross-judge pool: claude-opus-5-5-high-fast, gemini-4-neon-xhigh
swarm workers: claude-opus-5-5-high-fast
interrogate reviewers: claude-fable-5-2-high, claude-opus-5-5-high-fast, gemini-4-neon-xhigh
```

### 6. 确认

告诉用户规则已写入，且适用于新会话。重跑这个技能会更新它。

### 7. 提供验证技能（可选）

检查项目是否有驱动真实应用做证明的方式（一个 `verify-*` 技能，或现成的工具）。如果没有，提供一次：「要不要一个项目本地验证技能，让智能体像用户一样驱动应用、证明改动真的能用？我可以用 /create-verification-skill 生成一个。」同意就调用 `/create-verification-skill`（无论 pstack 装在工作区、用户目录还是插件里都能解析）。不同意就继续，不强推。

### 8. 提供形式化验证技能（可选）

检查项目是否已有形式化验证技能（一个对代码跑模型检查器、证明或其他验证器的项目技能）。如果没有，提供一次：「要不要一个形式化验证技能，让智能体证明你代码的一个关键属性在范围内每种情况下都成立，而不只是测试触达的情况？我可以用 /create-formal-verification-skill 生成一个。」同意就调用 `/create-formal-verification-skill`（无论 pstack 装在工作区、用户目录还是插件里都能解析）。不同意就继续，不强推。