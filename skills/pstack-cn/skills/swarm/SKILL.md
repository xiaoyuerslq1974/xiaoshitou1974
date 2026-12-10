---
name: swarm
description: "扇出 N 个并行 worker，收干它们，返回一份报告。用于 /swarm、『swarm 一下』，或并行覆盖、竞赛、闯关和探查。"
disable-model-invocation: true
---

# Swarm（蜂群）

## 开始

在启动任何东西之前，开一个待办清单，每个阶段一项。

1. 定框
2. 扇出
3. 聚合
4. 报告

## Phase A：定框

1. 陈述完成判据，以及蜂群必须返回的产物或报告。
2. 选择形态：切成片、让 N 个 worker 用相同简报竞赛，或两者混合。对于竞赛或混合形态，在派生前声明 `first pass`、`rank all` 或 `best-of`。
3. 从 `~/.cursor/rules/pstack-models.mdc` 里的 `swarm workers` 行挑选 worker 模型。如果规则或那行缺失，用 `claude-opus-5-5-high-fast`。对于 `auto` 或 `inherit-parent`，不设 `model`，让 worker 跑在父模型上。如果 Task 工具拒绝某个 slug，用默认值并说明。如果拒绝默认值，用错误信息里同家族最接近的有效 slug。对于模型竞赛，预先说出每一臂的模型。按 **poteto-mode** 技能的 Subagents 一节，为每项任务挑选子智能体的推理级别。
4. 当 worker 会写东西时，给它各自可写的输出。当 worker 验证或测量提交时，每份简报点名确切的 SHA。测量简报还要点名方法（样本数、一个样本是什么、顺序）。worker 把两者都记进结果里。

## Phase B：扇出

在一条消息里派生全部 N 个 worker，带 `subagent_type: generalPurpose`、`environment: "cloud"`、`run_in_background: true`，以及第 3 步的模型（`auto` 或 `inherit-parent` 时不设）。只有在 worker 需要访问用户电脑上的东西时才用 `environment: "local"`。

当 worker 必须从一个非默认的已推送分支开始时，传 `cloud_base_branch`。

每份简报都独立自足。包含目标、范围、确切的切片或竞赛臂、如何验证，以及要报告什么。报告用 `PASS`、`ISSUES` 或 `BLOCKED`，并附证据。一个能证明某缺陷的 worker 报告 `ISSUES`，并列出它能证明的每一个问题，而不只是第一个。

如果某个 worker 掉线，用 N-1 继续，并注明。

## Phase C：聚合

读终端结果。丢掉没有记录其简报要求的 SHA 和方法的结果，并重新派生那个 worker 一次。第二次仍缺失，就记一个缺口。缺口不算通过。对于覆盖，每个必需的切片都要有结果。对于竞赛，应用预先声明的选取规则：first pass、rank all 或 best-of。不要粘贴原始的 worker 输出堆。

## Phase D：报告

返回一份整合的对话内报告，含结果表、问题一句话摘要、缺口或掉线情况，以及使用的竞赛规则。