---
name: arena
description: "让 N 个并行候选做同一个任务，选一个作为基底，把落选者最强的部分嫁接进去。用于 /arena、『放进竞技场』、『扔进 arena』，或当对非平凡产物的一次尝试就会把形态定错时。"
disable-model-invocation: true
---

# Arena（竞技场）

在启动任何东西之前，开一个待办清单，每个阶段一项（定框、扇出、交叉评审、挑选、嫁接、验证）。

## Phase A：定框

每个候选拿到同一个提示词，所以提示词就是契约。

1. 陈述每个候选要产出的产物。
2. 推导评分标准：3–6 条具体的、可打分的判据，说明*这个*任务上成功长什么样。它是 Phase D 里挑选者的工具。候选只看得到任务。
3. 从 `~/.cursor/rules/pstack-models.mdc` 的 `arena runners` 行挑选选手，默认 `claude-fable-5-2-high`、`claude-opus-5-5-high-fast` 和 `gemini-4-neon-xhigh`。`auto` 或 `inherit-parent` 条目就是父模型，所以省略 `model`，派生 `generalPurpose`。如果 Task 工具拒绝某个 slug，用同家族最接近的有效 slug，或去掉那个席位，保留至少两个选手，并说明。家族按前缀分，最长匹配优先：去掉开头的 `cursor-` 后是 `claude-fable-*`、`claude-*`、`gemini-*`。任何其他 slug 的家族是它第一个连字符前的文本。多个设计方向就多派一些；当工作是生成驱动而非判断敏感时，可以重复同一个模型。按 **poteto-mode** 技能的 Subagents 一节挑选每个子智能体的推理级别。
4. 给每个候选自己的输出位置（可能的话用 git worktree，否则 `/tmp/arena-<slug>/candidate-<n>/`），遵循 **separate-before-serializing-shared-state** 原则技能。

## Phase B：扇出

在一条消息里派生全部 N 个子智能体，带 `run_in_background: true`，每个都给任务、共享背景材料的路径、它自己的输出路径，并要求产出产物和一份简短说明，点名它考虑过的备选和拒绝了什么。

如果某个候选没产出，用 N-1 继续，并注明掉线。

## Phase C：交叉评审

所有 Phase B 候选完成后，从 `~/.cursor/rules/pstack-models.mdc` 的 `arena cross-judge pool` 行派生一个只读评审者，默认 `claude-opus-5-5-high-fast`、`gemini-4-neon-xhigh`。评审者绝不来自父级厂商，而且在这项检查里 Fable 算作 Claude，所以用另一个厂商的第一个条目。`auto` 或 `inherit-parent` 条目就是父模型。如果你不知道父模型，用第一个真实 slug，并说明厂商检查没跑。如果 Task 工具拒绝某个 slug，用同家族最接近的有效 slug，再用下一个这样的条目，或跳过评审者，并说明。当你在 Phase D 阅读时，评审者按路径标签给每个候选的每条评分标准打分，并推荐一个基底。

## Phase D：挑基底

挑选之前把每个候选从头到尾读完。逐条对照评分标准给每个打分，不靠整体感觉；如果 Phase C 跑了评审者，就和它对照。基底一致就确认了选择。不一致意味着你们中有一方有偏见、或评分标准有歧义。决定前读双方的说明。

选一个未来的维护者最容易扩展、又不破坏不变式的基底。当两个感觉难分伯仲时，按惰性协议（Laziness Protocol）选更干净的边界或更小的 API。

## Phase E：嫁接

再把每个落选候选走一遍，找值得移植到基底里的东西，通常每个候选一到两件，而不是它的大部分。按 **redesign-from-first-principles** 原则技能，手工把每处嫁接折进去，让结果在单一思维模型下保持连贯。不要机械粘贴。

如果候选收敛到同一形态，那是强烈的共识。记下来，交付共识形态，不需要嫁接。如果它们严重分歧，说明 Phase A 界定不足。重新框定再跑，而不是把分歧平均一下。

## Phase F：验证

像验证任何其他输出一样验证综合产物，遵循 **prove-it-works** 原则技能。如果验证发现 arena 漏掉的问题，要么 Phase A 错了（重新框定再跑），要么某个候选抓住了而你漏掉了那处嫁接（回到 Phase E）。不要掩盖它。

## 输出

一个综合产物，旁边附一份简短的综合说明：点名基底及理由、交叉评审的结论或 Phase C 跳过了评审者、每处嫁接及其来源候选、拒绝了什么及原因、任何收敛或掉线，以及验证结果。