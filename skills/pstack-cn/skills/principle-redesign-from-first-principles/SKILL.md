---
name: principle-redesign-from-first-principles
description: "在把新需求整合进既有设计时适用。"
disable-model-invocation: true
---

# 从第一性原理重新设计

整合一项改动时，不要把它硬接到既有设计上。要像这个需求从一开始就是基础性假设那样去重新设计。

- 读完所有受影响的文件，理解当前设计
- 问：「如果我们带着这个新需求从头写，会造出什么？」
- 让改动贯穿每一处引用：类型、文档、示例、原理说明章节
- 先想清楚整体重设计，再增量交付

这是在对既有设计做整合时保住选择权（option value）的方法。