---
name: typescript-best-practices
description: TypeScript 最佳实践。在读取或编辑任何 .ts 或 .tsx 文件时使用。
paths: ["**/*.ts", "**/*.tsx"]
disable-model-invocation: true
---

# TypeScript 最佳实践

先应用 **type-system-discipline** 原则技能。

| 规则 | 摘要 |
|------|------|
| 可辨识联合 | 用 `kind` 字面量判别式给变体建模，让不可能的状态无法被表示。不要用可选字段大杂烩。 |
| 品牌类型 | 用 `& { readonly __brand: "X" }` 给基本类型打品牌，避免混用。在边界校验一次。品牌必须来自验证型类型守卫（`input is AgentId`），绝不用 `as`。 |
| 构造式建模 | 构造出让非法值无法被创建的形态。非空用 `[T, ...T[]]`，偶数长度用 `[T, T][]`，区间用 `start` 加 `duration`。不靠运行时守卫，也不指望 refinement 类型。 |
| 最简单全函数类型 | 只要对 `T[]` 的每个操作都是全的（total），就保留 `T[]`。只有在松散类型迫使你用 `!`、类型断言或「不可能发生」的抛出时，才加强为 `NonEmpty<T>`。 |
| `unknown` 胜过 `any` | 外部数据是 `unknown`。 |
| schema 先于守卫 | 手写逐属性的类型守卫之前，先用仓库的运行时 schema 库，并从 schema 推断类型，比如 `z.infer`。 |
| 不用 `as` 断言 | 每一个 `as` 都是等着发生的运行时崩溃。只在校验之后才断言。 |
| 收窄层级 | 判别式 switch > `in` 操作符 > `typeof`/`instanceof` > 自定义类型守卫 > `as`。 |
| 类型守卫 | 必须验证其声明。说谎的守卫比 `as` 更糟，因为 bug 藏在一个说「安全」的名字后面。命名为 `isX` 或 `hasX`。 |
| 穷尽性 | 在 default 分支内联 `const _exhaustive: never = x;`，这样新增变体时编译器会报错。 |
| `satisfies` 胜过 `as` | 在不扩宽字面量类型的前提下校验值。 |
| 边界校验 | 在数据进入的地方解析成命名的领域类型。`Record<string, unknown>`（无论怎么写）就在那个解析处止步。内部信任类型。见 **boundary-discipline** 原则技能。 |
| schema 派生类型 | 声明新 interface 之前，先考虑 `Pick`/`Omit`/`Parameters`/`ReturnType`/`Awaited`/`typeof`。 |
| 对象参数 | 传对象，不要传位置参数，让参数顺序自文档化。热路径（逐帧渲染、分词器、解析器）除外。 |
| 真实测试 | 能跑的东西不要 mock。优先用框架的真实测试原语，配合泄漏/可释放检查，并在运行中的构建里验证 UI。只 mock 本地跑不了的东西。 |
| 结构化遥测 | 优先用结构化日志诊断，带足够上下文，能凭一个 id 就排查。发布代码里不要 `console.log`。 |

示例见 `references/patterns.md`。