# pstack 中文版技能包

把土豆姐（Lauren Tan / @poteto）开源 pstack 的 60 个英文 Agent Skill 完整翻译成中文。

> 说明：本包只翻译 60 个 `SKILL.md` 正文。原仓库的 playbooks / references / scripts / docs 等辅助文件仍为英文，需要时见原仓库。技能命令名、代码、命令、路径、模型 slug 均保留原样，确保可对照使用。

## 统计

- 技能总数：60

- 译文总量：约 181 KB，正文全部中文化

- 分类：Bot 集成 1、快速同步 3、工程原则（24） 24、评审 · 代码 · 行文 12、验证 · 形式化 6、核心工作流 14


## 目录结构

```
skills/<技能名>/SKILL.md   # 中文正文
```


每个文件保留原 frontmatter：`name`（英文命令名，不改）、`description`（已中文化）、`disable-model-invocation`。


## 分类清单


### 核心工作流

- `/architect` — 在写代码之前先勾勒类型、签名和模块结构，然后在实现过程中持续跟进。用于 /architect、『设计一下这个』，或那些一上来就写代码会把形态定错的非平凡工作。
- `/automate-me` — 用于『自动化我』『创建/更新/刷新我的 -mode 技能』『把我的偏好或工作风格变成技能』，或想让智能体遵循用户的工作方式。通过 create-skill + unslop 起草或修订一个个人 -mode 技能，可选地从…
- `/bro` — 用平实的、没有人话黑话的语言复述上一条消息。
- `/figure-it-out` — 当没有更窄的剧本合适时，设计一份可审计的行动手册：大型迁移、雄心勃勃的多部分改动，或人离开一段时间后要评审的工作。按任务调整严谨度，跑假设循环，记录决策。用于 /figure-it-out 或『想个办法』。
- `/how` — 用于『X 是怎么工作的』、改东西之前的代码走读，以及归属/分层问题（『这该放哪』『哪个包负责这个』『这层对吗』）。解释子系统架构、运行时流程、上手所需的思维模型。动机问题请用 why。
- `/in-your-own-words` — 用你自己的话复述你认为用户的目标是什么、他们想解决什么问题。用于 /in-your-own-words。
- `/poteto-help` — 引导用户完成 pstack 设置、/poteto-mode，以及为任务挑选技能、剧本或原则。带上问题输入 /poteto-help。
- `/poteto-mode` — poteto 的智能体风格：简洁而详尽的回复、审慎使用子智能体、去 AI 味的行文、简单的代码、经过验证的工作。用于 poteto、/poteto-mode，或要求按这种风格工作时。
- `/reflect` — 从当前对话记录中挖掘可长期复用的经验，并把每一条落到对某个现有技能的具体修改上。当用户说 reflect 时使用。
- `/reframe` — 教给操作者描述他们正在造的东西的专家术语，从解决了同类问题的邻近领域借词，然后用这些词重写他们的描述。用于 /reframe。
- `/setup-pstack` — 配置 pstack 每个角色使用哪些模型、以及推理预算多少。检测你可用的模型，并写一条始终应用的规则覆盖技能默认值。用于 /setup-pstack、「配置 pstack 模型」、「pstack 预算」，或更改 psta…
- `/sharpen` — 让任务更深，而不是更大，然后重写提示词。用于 /sharpen。
- `/teach` — 平实地讲解一整套工作，让人真正理解它。运行 how 和 why 技能，把它们发现的东西编织成一份清晰的讲解。用于『教教我这个』『帮我真正理解 X』『给我讲讲这个改动或子系统』。
- `/why` — 用于『为什么 X 会这样』『为什么我们选了 Y』、设计原理、回归、事后复盘或有数据支撑的阈值。返回一份带引用的、关于决策与取舍的解读。运行时行为问题请用 how。

### 快速同步

- `/ketchup-video` — 像 /ketchup 一样给用户快速同步，但用一段带字幕的幻灯片短视频呈现发生了什么，等待用户决策的事项作为文字放在视频下方。用于 /ketchup-video。
- `/ketchup` — 用平实的文字和小幅图示，给用户快速同步这次聊天里自他们上一条消息以来的变化。列出每一件等着他们决策的事，并让仅凭回复就能做决定。用于 /ketchup。
- `/recall` — 从你自己的聊天历史、实时状态和共享记录（用户报告、既往修复、事故）重建你近期的工作上下文，然后交回一份紧凑的当前状态简报。用于『回忆我做 X 的进展』『同步一下』『我一直在做什么』『我停在哪了』，或在开始/恢复工作之前。

### 评审 · 代码 · 行文

- `/arena` — 让 N 个并行候选做同一个任务，选一个作为基底，把落选者最强的部分嫁接进去。用于 /arena、『放进竞技场』、『扔进 arena』，或当对非平凡产物的一次尝试就会把形态定错时。
- `/blast-radius` — 在改动发布之前，找出它可能在别处破坏什么，越过 diff 之外，并通过运行真实代码来证明它所依赖的那一个安全事实，而不是写下来。用于『X 的影响范围』『这可能会破坏什么』，或评审一个你还不敢信任的小 diff。
- `/correct` — 找出智能体在这个仓库里反复犯的错，让每一个都不可能再犯。先试架构，再试类型，然后是错误消息点名修法的 lint，再是测试，文档最后写。证明每条检查都能在一个真实的过去错误上失败。每次操作者纠正你时都重复这一套。用于 /c…
- `/interrogate` — 用于『审问』『对抗式评审』『多模型评审』『挑战这个』『压力测试这段代码』『找盲点』或『把它撕碎』。对抗者试图破坏一个改动或设计，只有被一次运行证明的发现才算数。
- `/no-comments` — 派生 Comment Sicko，处理被接受的发现，并为声称的约束提供编码方案。
- `/no-prose` — 审查无结构的、面向智能体的散文，用代码、类型、lint 和测试替换可强制执行的规则，并通过盲法消融裁剪剩下的文字。用于 /no-prose。
- `/show-me-your-work` — 为长时间运行或无人值守的工作保留一条可评审的决策轨迹：一个 TSV 日志，每条决策一行（做了什么、为什么、证据、结果）。默认本地保存；当评审者需要这条轨迹才能信任结果时再提交。用于 /show-me-your-work、…
- `/swarm` — 扇出 N 个并行 worker，收干它们，返回一份报告。用于 /swarm、『swarm 一下』，或并行覆盖、竞赛、闯关和探查。
- `/tdd` — 仅在用户明确要求 TDD、失败测试或回归测试时使用，或当 bug 有一个明显、便宜的本地测试目标时使用。当测试路径不明确、代价高、偏集成或未要求时跳过。
- `/technical-writing` — 分层的技术写作标准：Diátaxis 结构、Google 开发者风格句子、STE 指令规则、Global English 语法。用于 /technical-writing，或撰写/评审文档、RFC、README、PR 描…
- `/typescript-best-practices` — TypeScript 最佳实践。在读取或编辑任何 .ts 或 .tsx 文件时使用。
- `/unslop` — 去除任何文字中的 AI 腔。

### 验证 · 形式化

- `/benchmark-checklist` — 在报告或依据一个性能测量行动之前，审查它（限制因素、调优、上限、错误、可重复性、相关性，以及工作是否真的发生了）。当你跑基准测试，或报告你测得的加速或回归时使用。
- `/create-formal-verification-skill` — 生成一个项目本地技能，对『bug 代价最高、测试最少触及』的代码做形式化验证，任何语言皆可，用最合适的验证工具。用于 /create-formal-verification-skill、『对这个竞态做模型检查』、『证明这…
- `/create-verification-skill` — 生成一个项目本地的验证技能，它像用户一样驱动你的应用——任何语言、框架或平台。用于 /create-verification-skill、『给这个仓库做个控制技能』，或当项目没有脚本化的方式证明 UI/CLI/服务行为时…
- `/maintain-formal-verification-skill` — 在代码变化后让项目的形式化验证重新与代码一致：找到触碰过被验证代码的提交，更新模型、工具或属性以描述代码现在的样子，重跑，并说明每次失败是验证的漂移还是代码的 bug。用于 /maintain-formal-verifi…
- `/maintain-verification-skill` — 周期性巡检，保持一个项目的验证技能和功能地图不过时：每个功能配并行的源码阅读者，一个实时会话驱动所有功能，最多一个含已证明修正的 PR。用于 /maintain-verification-skill 或『审计一下 ver…
- `/statechart` — 用 TLC 检查 TLA+ 模型、或用 Lean 4 证明，并画成 Mermaid 图。对 TLA+ 报告最短 bug 路径，对 Lean 4 报告平实英语的引理图、证明树、缺口、失败步骤、原生代码和自定义公理。用于 /…

### Bot 集成

- `/make-bot-ui` — >-

### 工程原则（24）

- `/principle-attack-the-premise` — 当两个或多个基于同一前提的修复都栽在同一个关卡时适用。先把前提写下来并直接验证它，然后再写下一个假定它成立的修复。
- `/principle-boundary-discipline` — 在接线校验、错误处理或框架适配器时适用。把护栏集中在系统边界（CLI、配置、网络、外部 API）；信任内部类型，把业务逻辑放在纯函数里。
- `/principle-build-the-lever` — 适用于任何非平凡的工作，不只是批量工作：编辑、迁移、分析、检查。去造一个能完成它或能证明它的工具（codemod、脚本、生成器，或子智能体遵循的技能），而不是手工去做。这个工具就是评审者可以重跑的成果物。
- `/principle-encode-lessons-in-structure` — 当你发现自己第二次写下同一条指令，或注意到某个纠正反复出现时适用。把规则编码成 lint、元数据标志、运行时检查或脚本，而不是更多的文字。
- `/principle-exhaust-the-design-space` — 当面对代码库里没有先例的全新 UI 交互或架构决策时适用。先做 2–3 个相互竞争的原型并并排比较，然后再定稿。
- `/principle-experience-first` — 当出现产品、UX 或功能范围的取舍时适用。选用户愉悦，而不是实现便利；宁可少而精，不要多而糙。
- `/principle-explain-the-number` — 在你测量之前，以及在你信任、报告或依据一个测得的数字行动之前适用：加速比、回归、吞吐量、延迟或评测结果。找出限制它的因素，并排除它测到的其实不是你以为的那件事。
- `/principle-fix-root-causes` — 调试时适用。把每个症状追溯到系统第一次出错的地方，并在那里修复。只有当某个护栏要处理的状态是合法的时，护栏才算修复。
- `/principle-foundational-thinking` — 在写逻辑之前适用：选择核心类型和数据结构、安排脚手架与功能的工作顺序、追问并发参与者之间共享了什么。把数据结构弄对，让下游代码变得显而易见。
- `/principle-guard-the-context-window` — 当上下文快被填满时适用：大量输出、超长文件、重复读取、扇出规划。把批量任务路由给子智能体；主线程里只留摘要，不要留原始负载。
- `/principle-laziness-protocol` — 在重构、评估改动大小，或忍不住想加抽象、加层、加信号传递时适用。偏向删除，以及能解决问题的最小改动。
- `/principle-make-operations-idempotent` — 在设计会在崩溃、重启和重试中运行的命令、生命周期步骤或处理循环时适用。无论之前部分运行到哪，都要收敛到同一个终态。
- `/principle-migrate-callers-then-delete-legacy-apis` — 在引入新内部 API 而旧调用方仍存在时适用。在同一波里迁移调用方并删除旧 API，而不是保留兼容层。
- `/principle-minimize-reader-load` — 在评审或改造难以追踪的代码时适用。数一数从问题到答案之间隔了几层，以及读者脑中藏了多少状态；折叠只有单个调用方的包装层，缩小可变状态的范围。
- `/principle-model-the-domain` — 在写有状态逻辑时适用，或在代码大量分支、跨文件重复同一个形态假设时适用。
- `/principle-never-block-on-the-human` — 当你忍不住想在可逆的工作上问『我要不要做 X？』时适用。
- `/principle-outcome-oriented-execution` — 在有明确阶段边界的计划性重写和迁移中适用。收敛到目标架构；不要用一次性的兼容代码去维持平滑的中间状态。
- `/principle-prove-it-works` — 在完成任务之后、宣布完成之前适用。对照真实产物验证（运行功能、读取实际的值、检查 diff），而不是靠代理指标、自报或『能编译』。
- `/principle-redesign-from-first-principles` — 在把新需求整合进既有设计时适用。
- `/principle-separate-before-serializing-shared-state` — 当并发参与者可能写同一个文件、分支、键或状态对象时适用。先消除共享；只有当单一共享写入方是真实的不变式时，才从结构上做串行化。
- `/principle-sequence-verifiable-units` — 适用于多步骤的工作（扫荡式修改、迁移、一连串相似编辑），以及你如何堆叠提交和 PR。把工作拆成一个个都以可验证状态结束的小单元，每个都检查过再进下一个，并安排交付顺序，让这一序列向评审者自证。
- `/principle-subtract-before-you-add` — 在安排一次增加、重构或重写的顺序时适用。先删掉死代码、冗余校验器和桩引用，然后在更简单的基础上构建。
- `/principle-test-behavior-not-implementation` — 在你编写、修改或保留一个测试时适用。断言代码的使用者能观察到的东西，让测试在该行为被破坏时失败、在只有内部实现变化时继续通过。
- `/principle-type-system-discipline` — 在设计类型、评审函数签名，或用任何静态类型语言写代码时适用。让非法状态无法被表示，给语义化基本类型打品牌，在边界解析外部数据，穷尽所有变体，从权威 schema 派生类型。

## 术语表

见同目录 `术语表.md`。核心约定：智能体=agent、技能=skill、唯一事实来源=source of truth、幂等=idempotent、护栏=guardrail。


## 来源与致谢

- 原仓库：https://github.com/cursor/plugins/tree/main/pstack

- 方法论作者：Lauren Tan（@poteto），前 Cursor / Meta / Netflix，React Compiler 核心成员

- 中文整理：`index.html` 可搜索查看全部译文；提示词版权归原作者所有
