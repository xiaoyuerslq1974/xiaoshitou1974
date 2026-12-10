# Bugbot 分诊

当 Babysit playbook（`../playbooks/babysit.md`）处理 Bugbot 或评审自动化评论时，使用这份参考。目标不是默认忽略 Bugbot。目标是停止把每一条评论都当成必需的代码改动。

## 决策评分表

在行动之前，对每条 Bugbot 线程分类：

- `fix`：该评论指出一个看起来可信的正确性、安全、隐私、数据丢失、鉴权、计费、迁移、幂等、竞态或交付行为问题。在最低层级的、拥有它的 PR 里修复它，然后用提交 SHA 回复并解决该线程。
- `dismiss`：该评论符合一个有文档记录的、低风险的噪声模式，且当前代码/上下文证明该担忧不需要代码改动。用简短理由回复并解决该线程。
- `ask`：该评论是新颖的、高严重度的、与安全/隐私/数据相关的，或含糊的。询问用户，而不是猜。

有疑问时，问。跳过一条噪声代码质量评论代价很小；跳过一个真实的数据或安全 bug 则不然。

## 已学模式的格式

按这种形状添加未来的模式：

```markdown
### <简短的模式名>

- Confidence（可信度）: candidate | recurring | strong
- Skip when（何时跳过）: <必须为真的条件>
- Do not skip when（何时不跳过）: <风险边界>
- Example signal（示例信号）: <识别该模式的短语或代码上下文>
- Source（来源）: <PR/评论 URL 或简短的历史说明>
```

一两个例子用 `candidate`。多次真实驳回后用 `recurring`。只有当模式狭窄、反复验证且低风险时才用 `strong`。

## 反复出现的跳过候选

### 有意的 UI 或设计系统视觉改动

- Confidence: candidate
- Skip when: PR 描述、截图、设计评审或附近代码让该视觉改动变得明确，而 Bugbot 评论只是重述某个共享视觉默认值变了。
- Do not skip when: 评论指向无障碍、焦点可见性、键盘导航、颜色对比度，或 PR 并未有意改动的组件 API 契约。
- Example signal: 关于焦点轮廓、按钮尺寸、间距或共享组件视觉默认值的评论，而负责人回复"有意的"或"本来就这样"。

### Bugbot 看不到的上游或栈内局部用法

- Confidence: candidate
- Skip when: Bugbot 把一个导出、组件、辅助函数或文件标为未使用，而当前 forge 的 PR 列表和 diff、上游栈的 diff 或 PR 上下文显示它被该栈里更后面的 PR 使用。
- Do not skip when: 当前 PR 不属于某个栈，该符号是公共 API，或所谓的上游用法无法核实。
- Example signal: "Exported component is never used"（导出的组件从未被使用）伴随一句人类回复，如 "used upstack"（上游用到了）。

### 并行实现期间的临时重复

- Confidence: candidate
- Skip when: PR 有意重复少量代码，以保持一条新路径与被删除、被替换或正在验证的旧路径并行。
- Do not skip when: 重复的代码改变了安全、计费、数据访问、API 行为，或一个长期存在的共享抽象显然会降低风险。
- Example signal: "Significant duplication"（大量重复）或 "duplicated validation logic"（重复的校验逻辑），而负责人解释旧路径将被删除、或重复逻辑有意保持局部。

### 已有的框架或组件不变量覆盖了警告

- Confidence: candidate
- Skip when: 该担忧已被一个共享组件、框架契约、类型不变量或在当前 diff 或附近代码里可见的唯一事实来源所保证。
- Do not skip when: 该不变量只是被假设而非强制执行、依赖时序，或跨越 async/状态边界（值可能在那里分叉）。
- Example signal: 关于内部 popover 缺少 max-height 的评论，而共享 popover 已强制视口边界；或关于可空值的评论，而局部检查过的值和传入的值共享同一来源。

### 负责人声明的后续项或推迟的清理

- Confidence: candidate
- Skip when: PR 负责人明确说该问题是一个已知的后续项，当前 PR 没有让该行为变差，且评论不涉及高风险领域。
- Do not skip when: 智能体在没有负责人输入的情况下行动，问题是中/高严重度的产品行为，或推迟会合并进一个新的回归。
- Example signal: "I'll worry about that later"（我以后再管）或 "we'll delete this eventually"（我们最终会删掉它）。

### 自我撤回或明确的误报规则评论

- Confidence: recurring
- Skip when: 评论正文或后来的一条 Bugbot 回复明确说该发现已撤回、已合规或是误报，且智能体能在本地核验相关规则。
- Do not skip when: 唯一的证据是某个人对一个高风险问题说"误报"却没有解释。
- Example signal: 一条文件命名规则的评论，其正文说该文件已经合规。

## 默认要问的类别

不要自动跳过这些类别，即使之前某个 PR 驳回过类似的东西：

- 安全、隐私、鉴权、计费、数据保留、训练数据和权限边界方面的发现。
- 高严重度的发现。
- 迁移、schema、幂等、并发和跨系统行为方面的发现。
- 建议的修复很小、且明显降低风险而不改变产品意图的评论。

历史数据显示，人有时会驳回安全/数据流方面的评论。把这些当作负责人的判断决策，而不是团队范围的跳过规则。

## 来自最近 babysit 的候选学习

在 babysit 期间或之后，当新的候选学习看起来对团队有用但还不成熟时，把它们追加到这里。一旦几个 PR 确认了某个模式，优先把反复出现的候选提升到上面的那一节。

### 对浏览器原生行为的手动重新实现

- Confidence: candidate
- Skip when: 几乎从不跳过。当一个 diff 用手动等价物替换浏览器原生行为（原生 sticky → JS 定位的克隆、原生滚动定位 → 转发的 wheel/touch 事件、绘制顺序遮挡 → 遮罩/clip-path），Bugbot 针对那些代码的逻辑 bug 发现一直都是合理的。
- Do not skip when: 该发现涉及事件转发的缺口（wheel 的 deltaMode、touch 平移、边缘处的滚动链式传递、tap slop）、遮罩/clip 的命中测试偏差，或这类代码里观察者与 React 状态之间的时序竞态。默认修复。
- Example signal: "masks do not affect hit-testing"（遮罩不影响命中测试）、"overlay blocks wheel scroll"（覆盖层阻塞滚轮滚动）、"ignores deltaMode"（忽略 deltaMode）、"runs in the IntersectionObserver callback before React applies state"（在 React 应用状态之前运行于 IntersectionObserver 回调里）。
- Source: 一个 sticky 遮挡 PR：六轮 Bugbot，约十八条发现，每一条都修复而非驳回。

### 契约测试漂移的声称很容易核验——先跑测试

- Confidence: candidate
- Skip when: 绝不跳过核验本身；它只花一条命令。当一个 PR 交付一个固定协议或文档措辞的契约测试（对 SKILL.md 的正则、文档措辞的快照），而 Bugbot 声称"测试不再匹配文档"（或反之），在分类之前先在 PR 的顶端跑那个测试。一次红运行凭经验确认该声称；一次绿运行是为驳回回复准备的具体反证。
- Do not skip when: n/a——这是一条核验捷径，不是驳回模式。注意重复轮次的偷懒驳回启发式在这里会误判：固定措辞的测试会漂移，正是因为较早的修复轮次编辑了措辞。
- Example signal: 在一个较早的修复提交改写过被固定段落的 PR 上，"Contract test omits the pre-fix wait"（契约测试漏掉了修复前的等待）；在顶端跑的测试恰好在被引用的那条断言上失败。
- Source: 一个固定措辞的 PR，八轮 Bugbot；该声称在第 7 轮是真实的，尽管之前每一轮都被修复并解决了。

### 同一 PR 后面已修复的过时安全评审发现

- Confidence: candidate
- Skip when: 一次智能体安全评审（或类似）声称缺少 authz/校验调用，而当前 PR 的顶端明确包含那个确切的门控（带测试），通常是在评审运行之后的一个加固提交里加的。
- Do not skip when: 被引用的辅助函数对所讨论的主体是空操作，检查运行在它所守护的副作用之后，或对所声称的主体缺少覆盖。
- Example signal: 一条 HIGH 级别的 "missing authorization check"（缺少鉴权检查）发现，而确切的守卫在顶端的副作用之前已经被调用。
- Source: 一个 webhook 端点的 PR，其加固提交晚于评审运行。

### 放宽一个刻意收窄的错误条件会掩盖真正的错误

- Confidence: candidate
- Skip when: 该发现要求把一个狭窄的错误条件（某个特定的 `errno`、错误码或状态类别）扩大成一个 catch-all，而那种狭窄编码了一个真实的区分。典型形状是一个以 `ENOENT` 为门控的依赖回退："二进制未安装"与"命令运行了但失败"是不同情况。对任何非零退出重试，会把一个合法的失败（未找到、鉴权过期、网络）拿去对回退重跑，然后报告回退的错误，掩盖真正的那个。
- Do not skip when: 该狭窄条件漏掉了同一类别里的一个情况（另一个"二进制不可用"的 errno 如 `EACCES`、另一个传输层失败），未处理的路径会丢数据或留下部分状态，或该重试是幂等的且原始错误仍然会被暴露。
- Example signal: "only retries when X fails with ENOENT … never tries the fallback even when a working Y exists"（仅在 X 以 ENOENT 失败时重试……即使有可用的 Y 也从不尝试回退），指向这样的代码——其回退是为依赖缺失而非操作失败而存在的。
- Source: 一个 CLI 重命名的 PR，其回退是为二进制缺失而非命令失败而存在的。
