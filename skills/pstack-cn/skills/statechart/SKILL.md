---
name: statechart
description: "用 TLC 检查 TLA+ 模型、或用 Lean 4 证明，并画成 Mermaid 图。对 TLA+ 报告最短 bug 路径，对 Lean 4 报告平实英语的引理图、证明树、缺口、失败步骤、原生代码和自定义公理。用于 /statechart。"
disable-model-invocation: true
---

# Statechart（状态图）

用操作者的话，画出 TLA+ 系统如何在状态间移动，或一份 Lean 4 证明如何运作。

## 运行

`scripts/statechart` 用 Node 22.18 到 22.x、Node 23.6 或更高、Bun 1.1.5 或更高、或 Deno 2.0 或更高来跑 `scripts/statechart.ts`。在原生 Windows 上，用 Node 22.18 到 22.x 或 Node 23.6 更高，运行 `node --disable-warning=ExperimentalWarning <skill dir>/scripts/statechart.ts`。第一个位置参数选择 TLA+ 或 Lean 4 模式。两种模式下 `--out DIR` 都必须是全新或空的目录。

### TLA+ 模型

在仓库外的临时文件夹里工作，写一份 TLA+ spec 及其配置，然后运行：

```sh
<skill dir>/scripts/statechart SPEC.tla [--config FILE] [--view FILE] [--out DIR]
```

第一次 TLA+ 运行会用 mise 安装 TLC 和 Java，需要网络访问。`--tactics` 只适用于 `.lean` 文件，对 `.tla` 输入会以 2 退出。

### Lean 4 证明

对一个锁定到 Lean `v4.34.1` 的 `.lean` 文件运行，或一个没有 `lean-toolchain` 的独立 `.lean` 文件：

```sh
<skill dir>/scripts/statechart FILE.lean THEOREM [--view FILE] [--tactics] [--out DIR]
```

- `THEOREM` 取完整声明名，或 `FILE.lean` 里唯一的点分后缀。unsafe 声明和非定理定义会以 2 退出。
- 把 `--out` 指向仓库外的临时文件夹，让图不进入你的检出。不带 `--out` 时，输出放到 `FILE.lean` 旁边的 `<short-theorem>-proof`。
- `--view FILE` 把一个平实英语的视图模块应用到 `lemmas.mmd` 和 `proof.mmd`。
- `--tactics` 在 `proof.mmd` 的方框里显示原始 Lean 战术行。
- `--config` 只适用于 TLA+ spec，对 `.lean` 输入会以 2 退出。
- 工具链查找先查 `LEAN_SYSROOT`，再从包根目录查 `PATH` 上的 `lean` 和 `lake`，然后查固定的 `mise` `http:lean` 安装（`v4.34.1`）。每个解析到的二进制都必须报告 `v4.34.1`。任何其他固定版本或版本号都以 2 退出。
- 对 Lake 包的运行会在原地调用 `lake setup-file`。`lake setup-file` 会写被 gitignore 的 `.lake/` 文件夹，当包还没有 `lake-manifest.json` 时可能会创建它。先把 Lake 包复制到临时文件夹，让 `.lake/` 留在你的检出之外。

## TLA+ 工作流

### 写 spec

- 把操作者同意的每条规则写成 `INVARIANT`。一条规则可以检查一个画面、一个结果、一个存储值或一条消息。加上规则需要的任何变量，绝不为让它成立而削弱规则。
- 把 `Next` 写成若干动作的析取，比如 `YouPressPlay \/ YouPressStop`。否则 TLC 会把每一步都命名为 `Next`。
- 一个没有出边的状态会破坏 `NoDeadlock`，即便它是合法的终态。如果某个 `INVARIANT` 或 `PROPERTY` 已经用了 `NoDeadlock`，规则名就是 `CHECK_DEADLOCK`。给 `Next` 加一个空操作终态动作，比如 `Done == phase \in {"paid", "failed"} /\ UNCHANGED vars`，并在 `step()` 里给它标注。

### 选 TLA+ 图

把操作者的状态标签、箭头标签、阶段、颜色和标题放进一个 `--view FILE` 模块。它的 `state(vars)` 导出决定图的形状：

- 字符串画平面图：`export const state = (v) => (v.paid ? "Paid" : "Paying");`
- 数组画父状态：`export const state = (v) => v.main.split(".");`
- 对象画每个键一个并行区域：`export const state = (v) => ({ Playback: v.playback, Volume: v.volume });`

用操作者看到或关心的东西给状态命名，比如「Paying」或「Lease held, write pending」，不要带变量名。在 `vars` 里，TLA+ 序列是以 1 为键的对象，所以 `v.pc[1]` 就是 `pc[1]`。集合是数组。

导出 `step(action, from, to)`，从 TLC 动作名和前后 `vars` 给箭头标注。写出操作者看到发生的事，比如「你按下播放」或「连接失败」，不要写代码或 TLA+ 动作名。两个动作产生同一图形转移时给它们同一个标签，这样它们共用一支箭头。

当某一步需要条件时，用操作者的话把它追加在方括号里，比如 `you press play [while the file loads]`。在区域图里，其他区域省略方括号。命令会自动加上其他区域的条件，比如 `[when Offline]`，自定义方括号会覆盖它们。当一个未标注的值决定目标状态时，在标签里说出结果，比如「the roster read fails」。

视图还可以导出三个可选属性：

- `group(vars)` 返回阶段名。当一个图状态的各模型状态属于不同分组时，该状态不上色。
- `colors` 把每个组名映射到 `blue`、`orange`、`purple`、`yellow`、`teal`、`tan` 或 `pink`。
- `title` 设置图的标题。

让 `state()`、`group()` 和 `step()` 只依赖它们的参数。命令对每个模型状态最多调用一次 `state()` 和 `group()`，对每一步最多调用一次 `step()`，并把这些答案同时用于图和 `report.md`。

图会省略停留在同一状态标签内的步骤。当操作者必须看到这样一步时，就拆分那个标签。

目标是 20 支箭头或更少。先粗化 `state()` 标签。合并行为相似的值，去掉操作者不需要的细节，比如一个返回不改变任何东西的进行中调用。保留每条 bug 路径状态和每个标记。绝不要把 `breaks` 状态变成 `mayBreak`，也不要合并破坏不同规则的状态。如果图仍然太乱，对不需要的步骤让 `step()` 返回 `null`，比如通用重置或重复箭头。隐藏步骤时遵守四条规则：

- 让每个图状态都能从某个起始状态沿箭头到达。
- 对模型中能迈步的每个图状态，至少保留一支出边。
- 要么隐藏一支箭头背后的所有步骤，要么一个都不隐藏，这样不会收窄它的条件。
- 在交付说明里列出被隐藏的步骤。

### 读 TLA+ 报告

- 当某状态背后的每个模型状态都破坏规则时，它得到 `breaks`；只有部分破坏时得到 `mayBreak`。图例按标记列出被破坏的规则，并把多条规则合并到一个标记上，所以在交付说明里说清哪个状态破坏哪条规则。在区域图里，当包含某状态的每种区域状态组合都能破坏规则时，该状态得到一个标记。当某种组合能破坏规则、而其中没有任何状态有标记时，该组合里的每个状态都得到标记。
- TLC 会越过被破坏的状态继续探索，所以图包含 bug 之后的状态，无界模型可能永远跑下去。保持常量小，或加一个 `CONSTRAINT`。
- 有 `VIEW` 或 `SYMMETRY` 时，TLC 把等价状态折叠成一个代表。箭头可能指向那个代表，而不是该步实际到达的状态，`report.md` 会注明何时如此。
- TLC 会检查越过 `CONSTRAINT` 或 `ACTION_CONSTRAINT` 的状态上的规则，但不探索它们，也不检查它们是否死锁。只有当某条最短 bug 路径终止于某个越界状态时，图才画出它，`report.md` 给出那条路径。TLC 也会检查被 `ACTION_CONSTRAINT` 排除的步骤之后的规则，即便另一条路径到达了下一个状态。只有当某条最短 bug 路径以某个被排除的步骤结束时，图才画出它。
- 命令按原样配置、用单 worker 跑 TLC。当某条规则被破坏时，它丢掉那条规则、重跑 TLC，直到没有规则被破坏。第一次破坏之后的重跑在 10 万个不同状态处停止。如果某次重跑撞到上限或出错停止，`report.md` 在「Rules not checked」下列出跳过的规则，图不标记它们。那些规则可能成立也可能破坏。从配置里移除被破坏的规则或缩小模型来检查它们。因为上限模块改变了 TLC 的变量顺序，`PROPERTY` 重跑可能返回不同的反例。
- `tlc.out` 保存 TLC 对原样配置的输出。当图省略了某条被破坏规则的 bug 路径时，`tlc-RULE.out` 保存找到它的那次运行的输出。当 Java 带 `-XX:+UseParallelGC` 运行且 TLC 重复它的第一条警告时，`tlc.out` 只记录该警告一次，因为 TLC 在 `-tool` 输出里省略了重复项。

## Lean 4 工作流

一次运行会精化 `FILE.lean` 一次，并往 `--out` 写入最多四个文件：

- `lemmas.mmd` 画定理依赖图 `flowchart TD`，上限 60 个节点。每个引理以它的 docstring 摘要开头，在词或子句边界截断，位于短名之上，图例注明 `Arrows mean uses`。实线边只跨越编译器辅助物。虚线 `via def` 边跨越用户定义、opaque 或归纳类型。粗线追踪最短的未证明路径。
- `proof.mmd` 当定理有战术步骤时画证明树 `flowchart TD`，上限 40 个块。方框省略类型和绑定器前言，并剥掉嵌套拆分里重复的父前缀，比如 `mp.`。它把标准 Lean case 标签 `mp`、`mpr`、`inl`、`inr`、`zero`、`succ`、`nil`、`cons`、`true`、`false` 翻译成平实英语。不带 `--tactics` 时，方框省略原始战术脚本，显示主张、新的局部假设、调用的引理和结果：`Proven`、`Unproven gap (sorry)`、`Failing step`、`Open goal` 或 `Depends on unproven gap`。
- `report.md` 列出审计结论、最短未证明路径、完整公理清单、未截断的假设、每个块的目标和战术脚本、引理声明，以及限定在目标定理范围内的 Lean 诊断。
- `facts.json` 保存来自 `scripts/lean/Extract.lean` 的 `format: 1` JSON。

### 写 Lean 4 视图

把平实英语的标题、主张摘要、组名和分支描述放进一个 `--view FILE` 模块：

- `title` 是字符串，或 `{ lemmas?: string, proof?: string }`。
- `lemma(info)` 返回平实英语字符串、`{ label, group?, hide? }`、用于隐藏一个干净辅助引理的 `null`、或 `undefined`。
- `group(info)` 返回平实英语的子图标题来替代原始模块名、`null` 或 `undefined`。
- `branch(info)` 对证明树节点返回平实英语字符串或 `{ label, detail? }`。`info` 带稳定的 `id` 值，比如 `"root"` 和 `"root.0"`，外加 `goal`、`newHyps`、`tactics`、`lemmas`、`status`、`caseTag`、`rawCaseTag`、`depth`、`isRoot`、`isLeaf` 和 `times`。当 `times > 1` 折叠了目标不同的分支时，`info.goal` 为 `""` 且 `info.newHyps` 为空。
- `caseLabel(tag, info)` 对拆分分支返回平实英语的边标签，或 `undefined`。

编译器强制三条可靠性规则：

- 视图绝不能隐藏目标定理、任何带 `sorry` 或失败步骤的节点、任何自定义公理、任何原生计算节点，或任何依赖于未证明缺口或公理的引理。如果视图试图隐藏其中一个，命令以 2 退出。
- 视图绝不能改变信任类别，或把未证明的分支变绿。状态类别、红色或琥珀色形状、粗边和信任徽章始终来自 Lean 的事实。
- 当视图隐藏一个干净的辅助引理时，编译器会跨越它桥接传递依赖边，保留所有公理使 `checkAxioms` 仍与 `Lean.collectAxioms` 一致，并在图例和 `report.md` 里记录隐藏计数。

### 退出码与信任边界

- 退出 `0` 表示一个封闭的证明，且最多只用了 `propext`、`Classical.choice` 和 `Quot.sound`。
- 退出 `1` 表示一项审计发现：`sorry`、目标定理里的失败步骤、未闭合的目标、未经检查的原生代码（如 `native_decide` 或 `Lean.ofReduceBool`），或自定义公理。
- 退出 `2` 表示参数无效、`--view` 导出有问题或违反可靠性、不支持的 Lean 固定版本、`module` 头文件的文件、缺失或有歧义的定理，或 `checkAxioms`/`checkTree` 不变式失败。
- 退出 `130` 或 `143` 表示 `SIGINT` 或 `SIGTERM` 停止了运行、杀掉了 worker 进程组，且没有写入任何东西。

战术提取会精化包代码，所以 Lean 图用于解释证明，不能替代独立的构建或公理验证关卡。

## 展示图

把 TLA+ 的 `chart.mmd`，或 Lean 4 的 `lemmas.mmd` 优先展示（把 `proof.mmd` 作为可选深入），作为 `mermaid` 代码块。

对 TLA+，图的预算是 500 个状态，按原样配置由 TLC 计数。超过 500 状态时，命令只画 bug 路径，且没有规则被破坏时不写 `chart.mmd`。它仍检查每条规则，`report.md` 给出状态数和每条 bug 路径。缩小模型以画出整张图。

当操作者要图片，或图太大、作为文本读不了时，按 `references/render.md` 用 Pele 渲染图。除非操作者要求，否则不要用别的渲染器。

## 交付

把每张图、它的 Mermaid 文本，以及把文件重新生成到一个新 `--out` 文件夹的命令交给操作者。

- 对 TLA+，每条 bug 加一行，含规则、操作者对该规则的那句话，以及来自 `report.md` 的编号路径。说明模型忽略了什么，以及任何被 `--view` 隐藏的步骤。
- 对 Lean 4，以平实英语的引理图 `lemmas.mmd` 开头，把 `proof.mmd` 作为可选深入。列出每条未证明路径和来自 `report.md` 的退出结论，并注明任何被 `--view` 隐藏的辅助引理。

当一个 TLA+ 模型描述代码时，把每条 bug 路径作为测试或实时复现，在真实代码上一步步回放。如果某个 bug 没出现，就视模型为错，直到你证明并非如此。