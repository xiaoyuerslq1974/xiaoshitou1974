---
name: unslop
description: 去除任何文字中的 AI 腔。
disable-model-invocation: true
---

# Unslop（去 AI 味）

编辑文字，去除 AI 模式。扫描下面的模式，然后重写。保留原意，匹配目标语气。

规则编号是其他技能引用的稳定 ID。删掉一条规则会留下空号。

3. 不要用不增加事实的拖尾 "-ing" 短语（"highlighting..."、"ensuring..."）。
5. 不要用模糊归因（"experts believe"）。写出来源，否则删掉。
7. 不要用 AI 词汇：additionally、crucial、delve、enhance、foster、landscape、pivotal、showcase、testament、underscore、vibrant。
8. 用 "is" 或 "has"，不要用 "serves as"、"stands as"、"boasts"、"features"。
9. 不要用 "not just X, but Y"。直接陈述观点。
10. 不要把观点硬凑成三点。
11. 一个东西只用一个名字，然后重复用它。
12. 不要用 "from X to Y"，除非 X 和 Y 处在一个真实的尺度上。
13. 不要用破折号（em dash、en dash），也不要用连字符当破折号，更不要用括号代替。用句号或逗号。
14. 冒号只用于列表或例子之前，绝不在句中当连接词。
15. 不要给每个专有名词或首字母缩写都加粗。
16. 不要用加粗标签加冒号来复述本行（"**Performance:** Performance improved..."）。以句号结尾并补充新细节的加粗引导语是可以的。
17. 标题用句子式大小写（首词大写，其余按句子规则）。
18. 不要用装饰性 emoji。
19. 用直引号。
20. 不要用聊天机器人套话（"I hope this helps!"、"Let me know if..."）。
22. 不要用赞美或认同开场。直接回应。
23. 删掉废话。"In order to" 改成 "to"。删掉 "it is important to note that"。
24. 最多用一个模糊限制词："may"。
25. 不要用空泛结论。陈述具体的计划或事实。
26. 不要用抽象隐喻名词：substrate、wedge、vector、nexus、primitive、harness、surface、scaffolding、paradigm、ratchet、north star、flywheel。用具体的词。
27. 说它做什么，而不是感觉如何。点名机制或数字。删掉那种原样出现在别的项目文档里也成立的句子。
28. 一句一个观点。拆掉读者必须重读的句子。
29. 主动语态。点名动作发起者，除非未知或无关紧要。
30. 删掉副词，或换一个更强的动词。给出数字。
31. 用平实的词："use"，而不是 "utilize" 或 "leverage"。
32. 有字面说法时，不要用隐喻、格言、拟人化的代码或比喻性动词。
33. 写完整的句子，带上冠词和动词。把箭头和缩写展开写全。