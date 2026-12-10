# 搜索笔记

"搜索"让用户按标题或正文查找笔记、查看匹配的笔记，并区分"没有匹配"和"搜索不可用"。

## 子功能

- `search-open` 从每个支持的浏览器入口点打开搜索。
- `search-match` 返回标题和正文的匹配，不改变笔记数据。
- `search-open-result` 在笔记编辑器里打开一条结果。
- `search-empty` 对没有匹配的查询显示完整的空状态。
- `search-clear` 清除查询并恢复最近笔记视图。
- `search-cli` 从终端返回相同的匹配笔记。

## 如何到达（用户视角）

- 在浏览器工具栏里选 `Search` 按钮。
- 当焦点在可编辑字段之外时，在浏览器里按 `/`。
- 在终端运行 `notes search <query>`。

## 用 control-notes 驱动

前置条件：

- Notes 在 `http://127.0.0.1:4173` 健康检查通过。
- 一次性数据目录包含 `Quarterly plan`，正文为 `Draft budget`。
- `control-notes doctor` 报告预期的 URL 和数据目录。

- **工具栏入口。** 选 `Search` 按钮。运行 `control-notes browser click --role button --name "Search"`。出现一个名为 `Search notes` 的对话框，焦点在其搜索框里。
- **键盘入口。** 关掉对话框，把焦点放到页面上，按 `/`。运行 `control-notes browser press --key "/"`。同一个对话框出现，且页面没有插入斜杠。
- **标题匹配。** 输入 `quarterly`。运行 `control-notes browser fill --role searchbox --name "Search notes" --value "quarterly"`。`Search results` 列表包含 `Quarterly plan`，不包含 `Grocery list`。
- **正文匹配。** 把查询换成 `budget`。运行 `control-notes browser fill --role searchbox --name "Search notes" --value "budget"`。结果 `Quarterly plan` 仍然可见，带一段正文匹配的摘录。
- **打开结果。** 选 `Quarterly plan`。运行 `control-notes browser click --role link --name "Quarterly plan"`。对话框关闭，编辑器标题显示 `Quarterly plan`。
- **空状态。** 重新打开搜索，输入 `volcano`。运行 `control-notes browser fill --role searchbox --name "Search notes" --value "volcano"`。搜索完成后出现一个名为 `No matching notes` 的状态。
- **清除查询。** 选 `Clear search`。运行 `control-notes browser click --role button --name "Clear search"`。搜索框为空，`Recent notes` 区域取代结果列表。
- **CLI 匹配。** 从终端搜索。运行 `control-notes cli -- notes search "quarterly" --format json`。退出码 `0`，stdout 包含一个标题为 `Quarterly plan` 的对象。
- **CLI 未命中。** 搜索一个不存在的值。运行 `control-notes cli -- notes search "volcano" --format json`。退出码 `0`，stdout 为 `[]`。
- **证据。** 抓取有结果的状态。运行 `control-notes browser snapshot --aria --path artifacts/search/results.aria.txt` 和 `control-notes browser screenshot --path artifacts/search/results.png`。两件产物都能识别出 Notes、查询和 `Quarterly plan`。

## 坑

- 当编辑器或搜索框有焦点时按 `/`，会插入文本，而不是打开搜索。
- 结果在短暂的防抖之后更新。等结果列表或空状态，而不是固定 sleep。
- 归档的笔记会被排除，除非用户启用了 `Include archived`。
- CLI 默认输出人类可读格式。用 `--format json` 做稳定断言。
- 打开一条结果会改变浏览器状态。在证明另一个查询之前，重新打开搜索。
