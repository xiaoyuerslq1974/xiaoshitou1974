# benny 自动化意图

## 我想自动化什么

我想要两个在同一个 Slack issue 频道里协同工作的 Cursor 自动化。

### 自动化 1：分诊 issue 报告

- 触发：当有人在我配置好的源 Slack 频道里发一条新的顶层报告时，我想要这个自动化从那份报告开始，并保留它原始的线程坐标。
- 行为：我想要它读线程和附件，把报告分类为 bug 或性能问题、功能请求、问题或反馈，或改派，并在路由之前追踪可能拥有它的层。
- 追踪器：我想要它在我配置好的追踪器里搜重复项，更新一个确信的重复项，并只为清晰的全新 bug 建一张工单。
- 工具：我想要 Slack 线程读取和回复权限、我配置好的追踪器集成，以及我可选的路由图。
- 结果：我想要在源线程里恰好一条回复，带一句简短结论和 `[benny:bug]`、`[benny:performance]` 或 `[benny:other]`。一个 bug 或性能标记可以包含追踪器 URL。
- 边界：我绝不想要这个自动化在源频道里发一条顶层消息。

### 自动化 2：复现并修复确认的 bug

- 触发：我想要这个自动化从同一条新的顶层报告开始，或在设置期间选定的另一个支持的触发开始，然后等待原始线程里可信的分诊标记。
- 门控：当有人明确拥有该修复时，我想要它停下。如果某个已有的 pull request 或已合并的提交可能修复该报告，我想要验证，而不是做一个竞争的改动。
- 行为：我想要它使用我配置好的控制适配器和功能地图，通过真实 UI 把确切的症状复现两次，并抓取截图、视频和一次只读的状态交叉核对。
- 修复：我想要它验证已有的 pull request，而不在其上另写。在一次确认的复现之后，它可以尝试一次有界的根本原因修复，当测试便宜时用 tdd，对影响范围做冒烟，并仅当前后对比证据通过时才开一个草稿 pull request。
- 工具：我想要 Slack 线程读取和回复权限、仓库和历史访问权限、草稿 pull request 创建、我配置好的追踪器，以及我的控制适配器。
- 结果：我想要证据和一份验证过的结果放在源线程或可选的操作线程里，外加一个可选的草稿 pull request。更新要简洁。
- 边界：我绝不想要这个自动化在源频道里发一条顶层消息。

### 共享规则

- 我想要源频道和根线程的坐标在整个运行期间保持不变。
- 我把工具和 debug 机器人当作证据，而不是委派或修复的拥有者。
- 我允许子智能体帮忙，但它们不能往 Slack 发帖，也不能接收 Slack 凭据。
- 我想要这整个包作为 `.cursor/automations/benny/` 提交在目标仓库里。它的 `SKILL.md` 文件是直接自动化指令，不是已注册的插件技能。
- 我想要 pstack 仅通过目标仓库已提交的 `.cursor/settings.json` 启用，只用于共享依赖，比如 `why`、`tdd`、`unslop` 和必需的原则技能。
- 我想要每条活的自动化提示词直接读取它已提交的操作文件。我不想要插件缓存路径、复制的摘录或斜杠技能发现。
- 我把用户自有的配置、功能地图、路由图和秘密留在 `.cursor/automations/benny/` 之外，这样包的刷新不会覆盖它们。
- 我想要两个自动化在频道坐标、追踪器访问、控制适配器或功能地图缺失或不确定时都失败关闭（fail closed）。
- 我只想要草稿 pull request。不要合并或部署。

### 我的配置

- 源 Slack 频道：`<channel>`
- 可选操作频道：`<channel or none>`
- 仓库和默认分支：`<repo>`、`<branch>`
- 追踪器：`<type, team, project, labels, intake status>`
- 路由图：`<path or none>`
- 分诊身份：`<slack identity>`
- 控制技能：`<configured skill or adapter>`
- 功能地图：`<committed same-repo path outside the copied pack, or behavior to paraphrase>`
- 模型：`<triage, reproduce, code, media review>`
- 状态 emoji 字符串：`<seen, reproducing, reproduced, blocked, fixing, failed, pull request opened>`
- 预算：`<polling, verdict wait, follow-up, repro, rejection, fix>`
- 可选的 bot token 能力：`<none, file download, or editable operations status>`

从 [`configuration.example.yaml`](./templates/configuration.example.yaml) 和 [`feature-map.example.md`](./skills/reproduce-and-fix-issues/references/feature-map.example.md) 开始。在这个包之外复制并填写它们，比如在 `.cursor/benny/` 下。把秘密值留在秘密管理器或环境变量里。

## 给智能体

人通过把 Cursor 指向这个文件来进入设置。不要寻找或调用一个被发现的 benny 斜杠技能。

1. 问要由哪个仓库运行这些自动化。
2. 把包含这个 `FOR_AGENTS.md` 的目录当作源包。
3. 把整个源包合并到 `<目标仓库>/.cursor/automations/benny/`。
4. 保留每一个目标独有的文件。永不删除无关文件，或覆盖用户自有的配置、功能地图或路由图。
5. 当一个源管理的路径上存在的目标文件不同时，审查 diff 并合并，不丢弃本地编辑。如果所有权含糊，就在替换它之前停下并询问。
6. 核实复制过去的 `FOR_AGENTS.md` 和 `skills/setup-benny/SKILL.md` 存在于目标仓库中。
7. 直接从目标仓库读取并遵循 `.cursor/automations/benny/skills/setup-benny/SKILL.md`。

我想要你把这条条目合并进目标仓库的 `.cursor/settings.json`：

```json
{
	"plugins": {
		"pstack": { "enabled": true }
	}
}
```

保留每一个无关的设置和插件。当现有文件使用 jsonc 时，保留注释和合法的 jsonc 语法。

我想要来自一个扎根在目标仓库的全新智能体的核验。确认 pstack 的 `why`、`tdd`、`unslop` 以及 benny 用到的原则技能能在项目范围内解析。不要把从当前会话加载的技能、或用户范围安装里的技能算进去。

如果项目范围的插件不可用，或任何共享依赖无法解析，就停下并解释什么失败了。不要把 `.cursor/automations/benny/skills/` 加进插件清单，或期望它的文件出现在斜杠技能列表里。

告诉我在任一自动化启用之前，必须提交 `.cursor/settings.json`、`.cursor/automations/benny/` 以及任何被引用的、不含秘密的配置。在我明确要求之前，不要创建或更新自动化。

首次创建时，用内置的 `/automate` 一次做分诊、一次做复现与修复。在完成第一个自动化的草稿评审、批准、就绪检查和 Automations 编辑器交接之后，再开始第二个。

把这份意图和完成的配置转述进每个草稿。分诊提示词必须读取并遵循 `.cursor/automations/benny/skills/triage-issue-reports/SKILL.md`。复现提示词必须读取并遵循 `.cursor/automations/benny/skills/reproduce-and-fix-issues/SKILL.md`。只有在 `/automate` 确认这些路径已提交到自动化将要运行的那个仓库之后，才使用这些仓库相对路径。

对已有的自动化，不要用 `/automate` 去检查或更新它们。核验配置，然后用复制过来的设置文件里那份精简的字段清单，让我能在各自的编辑器里直接编辑每个自动化。不要创建重复项。
