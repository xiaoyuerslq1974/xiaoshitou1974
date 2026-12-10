# benny

benny 给你两个针对 Slack issue 报告的 Cursor 自动化。一个分诊每份报告。另一个复现确认的 bug，并可能准备一个小的草稿修复。

这个目录里的文件是休眠的设置与自动化源码。它们不会作为斜杠技能出现。

## 设置

1. 让 Cursor 指向 [`FOR_AGENTS.md`](./FOR_AGENTS.md) 并点名目标仓库。
2. 让 setup 把这整个目录合并到目标的 `.cursor/automations/benny/`。它必须保留目标独有的文件、审查冲突，而不是覆盖本地编辑。
3. 让 setup 在目标仓库的 `.cursor/settings.json` 里为共享依赖启用 pstack：

```json
{
	"plugins": {
		"pstack": { "enabled": true }
	}
}
```

4. 把用户自有的配置放在被复制的包之外，比如 `.cursor/benny/`。改编 [`configuration.example.yaml`](./templates/configuration.example.yaml) 和 [`feature-map.example.md`](./skills/reproduce-and-fix-issues/references/feature-map.example.md)。
5. 在启用任一自动化之前，提交 `.cursor/settings.json`、`.cursor/automations/benny/` 以及任何不含秘密的配置。
6. 在每个自动化的编辑器里评审新的自动化草稿或更新现有自动化。然后发一份无害的测试报告，并验证每一条源频道发帖都留在原始线程里。
