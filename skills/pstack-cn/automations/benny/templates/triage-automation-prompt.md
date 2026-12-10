# 分诊自动化提示词

> 给被复制的设置流程用的源材料。在 `automate` 确认被复制的包已经提交到自动化将要运行的那个仓库之后，把这份意图转述进一个内置的 `automate` 草稿。

本次运行读取并遵循 `.cursor/automations/benny/skills/triage-issue-reports/SKILL.md`。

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

创建意图应该把它描述为配置好的源 Slack 频道里的一条新的顶层报告。

把源频道和根线程的时间戳当作不可变。如果任一缺失或与配置不符，就不发帖、也不写 issue 追踪器、直接停止。

已提交的操作文件负责分类、附件审查、原因追踪、路由、去重、追踪器写入和最终结论。不要发任何进度消息。绝不在源频道里发顶层消息。

协调者是唯一的 Slack 发帖者。任何被委派的工作者都必须是只读的、只返回发现，并被明确禁止一切 Slack 写操作。

用恰好一个配置好的标记结束这条唯一的结论：

```text
[benny:bug]
[benny:performance]
[benny:other]
```

一个 bug 或性能标记可以加上 `tracker=<URL>`。
