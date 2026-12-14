# BUILD：分层架构与契约测试

来源：2026-12-14 音乐播放器（Electron + Web 双形态，84+ 文件，293 测试全绿）。这套结构的价值不在"好看"，而在**把 bug 挡在分层边界上**。

## 一、目录分层（依赖方向单向，不许回头）

```
src/
  core/          纯逻辑，无 DOM 无平台 —— 测试最重的一块
    models/      数据模型
    queue/       业务语义（next/shuffle/enqueue…）
    diagnostics/ 错误码与承载位（每个码唯一作用域）
    identity.ts  身份键：绝对 vs 相对两个命名空间
  platform/      平台差异全收这里：三种桥 + 平台探测 + 大小写判据
  library/       扫描、元数据解析、文本可信度
  audio/         播放引擎（单个 HTMLAudioElement）
  persistence/   IndexedDB
  state/         zustand store（按业务域拆）
  components/    视图层
  i18n/          文案表（不写裸 hex、不用 emoji 当图标）
electron/
  fs/            扫描、路径、越界校验
  ipc/           各类 IPC
  preload.ts     contextBridge 注入
```

**一条命令查违规**（契约测试里写死）：
- `core` 不许 import `platform`
- `components` 不许 import `persistence`、不许 import `@/platform`、不许写裸 hex

## 二、一份代码，多形态收口

渲染层只依赖一个 `PlatformBridge` 接口，形态差异全在 `platform/` 的三个实现里：
- `electron.bridge.ts` → 桌面壳（`window.__PLAYER_BRIDGE__`）
- `fsa.bridge.ts` → 浏览器 File System Access API
- `input.bridge.ts` → 浏览器兜底（`<input webkitdirectory>`）

探测顺序固定：`electron → showDirectoryPicker → webkitdirectory`。**接口是缝，形态是可替换的插件**——加一种运行形态不用改业务逻辑。

## 三、语义要钉死（这是防 bug 的关键）

写进 `SPEC.md`，每条唯一定义，别让实现者猜：

- 队列 `cursor` = 「上一次播到的位置」，不是"当前曲目下标"，所以 `cursor + 1` 才是下一首；删除 cursor 位时 `cursor -= 1`（可为 -1）。
- 播放模式三态：`list_repeat` / `repeat_one` / `shuffle`；shuffle 下 `sequence` 与 `items` 分离。
- 视图四态有序判定：`empty` 必须先排除，否则空队列会被误判成 wrap-up。
- **身份键双命名空间**：`absolute:<path>` 和 `relative:<rootLabel>/<relPath>` 绝不混用；大小写折叠按平台白名单（只 win32/darwin）——**折叠过头会静默丢歌且零报错，折叠不足只是多一条看得见的重复项，两个方向代价不对等**，所以未知平台一律不折叠。
- 时长怎么算：见 `debug-playbook.md` 案例一，这就是"语义没钉死"的典型代价。

## 四、契约测试防假绿（重点，别省）

1. **stripComments**：从源码抽字面量做断言前，先剥掉注释。否则注释里出现目标字符串会让断言"假绿"——红绿都不代表语义。
2. **自检组**：专门写一组测试证明"提取器确实没把注释吃进来"。没有自检组的提取器不可信。
3. **逐字同形**：平台判据两侧的字面量集合必须相等且恰为 `{win32, darwin}`，多一个少一个都红。
4. **变异实测**：改一处实现，测试必须跟着红；不红说明测试没在测它。今天的项目用变异测试证明平台分支"不是摆设"。

## 五、四道门禁（全绿才算完）

```bash
npx tsc --noEmit      # 类型
npm test              # 单测 + 契约测试
npm run check:size    # 单文件 ≤ 300 行
npm run build         # 产物
```

手动链路（自动化打不进原生对话框的那种）必须人点一次，**如实记录**："按用户结论记录，未逐步留存截图或日志"——不假装自动验证过。

## 六、README 的"已知边界"怎么写

列清楚：只在哪个平台实测 / 哪些没法自动化 / 哪些没做真机验证 / 已知兜底缺陷及修法。**如实列边界反而增加可信度**，打包成"已完成"才是在挖坑。
