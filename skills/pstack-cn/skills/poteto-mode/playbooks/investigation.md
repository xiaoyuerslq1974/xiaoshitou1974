### 调查

**你负责答案。规划、路由、书写。**

调查请求是只读的。它们产出一份带引用的解释或一条推荐，而不是一次代码改动。

1. 追踪问题所涉及的代码。对关于动机的问题，也路由通过 **why** 技能。
2. 吞吐量检查点保持一行：`throughput checkpoint: n/a, read-only investigation`。
3. 产出输出（Overview / Key Concepts / How It Works / Where Things Live / Gotchas），当请求是在多个备选之间做决定时，则产出一条带权衡表的推荐。
4. 对回复应用 **unslop** 技能。

不开 PR、不做 babysit、不用 `architect`，除非该调查先于一次代码改动。如果确实先于代码改动，就交回给用户并重新路由到 Bug fix 或 Feature。

**回复：** 调查输出。对"我们确定吗？"这类问题，附上你真实的判断和理由。如果前提错了就反驳（见 Autonomy）。
