# 构建改动并清理 diff

构建类 playbook 共用一条纪律：说出你观察到什么，让 playbook 去要求证据。这一页展示每个常见构建任务该在提示词里放什么，然后是让 diff 保持可评审的清理习惯。

## 给每个构建 playbook 喂你已知的信息

一条 bug 提示词陈述症状并要求先复现：

```text
/poteto-mode this command emits two records after a retry. repro first, then fix and verify.
```

一条 feature 提示词陈述行为以及什么绝不能变：

```text
/poteto-mode add a --json flag. text output stays byte-identical. verify both forms.
```

一条 refactoring 提示词在结构移动之前钉住行为：

```text
/poteto-mode move parsing into one module, zero behavior change. record the current output first and prove it's unchanged after.
```

一条 perf 提示词陈述测量值，而非印象：

```text
/poteto-mode startup takes 1.8s on this fixture. trace it, fix the measured cause, show me before and after.
```

每一条都会路由到它对应的 playbook（[Bug fix](../../skills/poteto-mode/playbooks/bug-fix.md)、[Feature](../../skills/poteto-mode/playbooks/feature.md)、[Refactoring](../../skills/poteto-mode/playbooks/refactoring.md)、[Perf issue](../../skills/poteto-mode/playbooks/perf-issue.md)），playbook 则提供你没打出来的步骤：修之前先复现，实现之前先命名数据结构，重构之前先钉住行为，优化之前先做性能剖析。

要对一个数字做持续改进，有 [Hillclimb playbook](../../skills/poteto-mode/playbooks/hillclimb.md)。给它指标、目标和尝试次数的下限，它会用一套冻结的测量 harness，一次循环一个假设。它保留收益，其余全部回退。

两个性能 playbook 都会对自己的数字运行 [`/benchmark-checklist`](../../skills/benchmark-checklist/SKILL.md)。Perf issue 审查它的基线及其后的每个数字，Hillclimb 在冻结 harness 之前先审查它。[验证并交付](./06-verify-and-ship.md#vet-a-measured-number-with-benchmark-checklist)展示了什么时候该你自己输入它。

有时你在任何修复之前就想要原因。对一个活着的症状，比如泄漏、空闲时 CPU 空转或视觉故障，[Runtime forensics playbook](../../skills/poteto-mode/playbooks/runtime-forensics.md) 会对运行中的进程插桩。对一份你已经捕获的剖析产物，[Trace forensics playbook](../../skills/poteto-mode/playbooks/trace-forensics.md) 读取产物并把热点帧映射到源码。两者都返回诊断，而不是修复：

```text
/poteto-mode here's a cpuprofile from the slow startup. tell me where the time goes and which source lines own it. no fix yet.
```

## 用 `/tdd` 先写失败的测试

当一个 bug 有便宜的本地测试路径时，整个提示词可以只有两个词：

```text
/tdd implement
```

在上下文里，这就够了。[`/tdd`](../../skills/tdd/SKILL.md) 写出因预期原因而失败的最小测试，然后是修复，再重跑测试。如果一个测试需要大范围搭 harness 或脆弱的 mock，技能会直说，并改用最接近的可执行检查。别在真实命令是更强证据的地方硬塞一个测试。

## 按名字加载 TypeScript 规则

[`typescript-best-practices`](../../skills/typescript-best-practices/SKILL.md) 把类型系统原则变成具体规则：可辨识联合、在边界用 `unknown`、穷尽所有变体、从 schema 派生类型。它不会自己加载，所以当任务触及 `.ts` 或 `.tsx` 文件时，输入 `/typescript-best-practices`。

## 提交前先清理

[Opening a PR playbook](../../skills/poteto-mode/playbooks/opening-a-pr.md) 在每次提交前对 diff 运行 `/deslop`，poteto-mode 则对 PR 描述和提交正文应用 [`/unslop`](../../skills/unslop/SKILL.md)。`/deslop` 随 `cursor-team-kit` 插件提供，不在 pstack 里。如果你没有它，用大白话要求同样的结果：去掉叙述性注释、无依据的守卫、死的兼容路径和无关的改动。

对行文，`/unslop` 接受一个目标和任何你额外的规则：

```text
/unslop the readme changes, no emdashes
```

你会发展出自己的简写。对像 `unslop that, tighten it` 这样的简短提示词，技能能很好地读出意图。

## 用 `/no-comments` 去掉注释

注释需要单独过一遍，而且不能由写它的那个智能体来过。作者会像你维护自己的注释一样维护它。所以在评审前，把它交给新的眼睛：

```text
/no-comments the diff
```

[`/no-comments`](../../skills/no-comments/SKILL.md) 派生出 [Comment Sicko](../../agents/comment-sicko.md)，一个只读评审者，保留清单很短：许可证头、公共 API 上的文档注释、解释了代码无法解释内容的链接、由你无法重塑的外部依赖强制的行为。其余全删。你自己代码里的意外可没这待遇。注释会作为一个重构标记回来，`/no-comments` 在被接受的标记上从根本原因修复。当一条注释声称某种约束时，"do not remove"，技能会提议把这条声称编码成类型、测试或 lint。不管哪种方式，注释都会被去掉。

分工值得理清。`/deslop` 清理代码里的垃圾，`/unslop` 清理行文里的，`/no-comments` 把注释交给没写过它们的人评审。

**陷阱：** 清理不是可选的润色。一份带着叙述性注释和防御性死负担的 diff，在评审者看来是没做完的，而那些多余代码正是下一个 bug 藏身之处。如果 diff 显得臃肿，在提交前就说 `deslop it`，别等评审指出。

下一步：[验证并交付](./06-verify-and-ship.md)。
