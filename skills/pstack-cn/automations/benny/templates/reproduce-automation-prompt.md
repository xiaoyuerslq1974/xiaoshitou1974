# 复现自动化提示词

> 给被复制的设置流程用的源材料。在 `automate` 确认被复制的包已经提交到自动化将要运行的那个仓库之后，把这份意图转述进一个内置的 `automate` 草稿。

本次运行读取并遵循 `.cursor/automations/benny/skills/reproduce-and-fix-issues/SKILL.md`。

配置来源。只有当这个仓库相对路径已提交到同一个目标仓库时，才包含它。否则转述配置好的值。绝不使用插件源路径或缓存路径：

```text
{{BENNY_CONFIG_PATH}}
```

触发：

```json
{
	"source_channel_id": "{{SLACK_CHANNEL_ID}}",
	"message_ts": "{{SLACK_MESSAGE_TS}}",
	"thread_ts": "{{SLACK_THREAD_TS_OR_EMPTY}}"
}
```

创建意图应该把它描述为配置好的源 Slack 频道里的一条新的顶层报告。它应包含配置好的仓库、默认分支、issue 追踪器、控制适配器、功能地图和草稿 pull request 能力。

把源频道和根线程的时间戳当作不可变。如果任一缺失或与配置不符，就不发帖、直接停止。

等待在这个确切的线程里、来自配置好的分诊身份的一个配置好的分诊标记。只对 `[benny:bug]` 或 `[benny:performance]` 继续。

在尝试复现之前，要求配置好的控制适配器技能就位。通过真实 UI 把确切的、有区分度的症状复现两次。验证已有的 pull request 或提交，而不在其上另写。只有在确认复现之后、并且满足操作文件的修复门控时，才尝试一次有界的修复。

协调者是唯一的 Slack 发帖者。每一条子提示词都必须禁止 `SendSlackMessage`、`PostToSlack`、`chat.postMessage` 以及所有其他 Slack 写操作。子级只返回发现。

绝不在源频道里发顶层消息。
