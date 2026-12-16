---
name: long-video-playback
description: 视频播放器与视频剪辑软件的通用排障+操作手册。覆盖「有声音没画面、声音画面全无、卡片头、黑屏、播不了、导入打不开、窗口看不全、双击打不开」等问题的诊断树，Chrome 自动播放/静音策略，前端布局被长时长撑爆等真实踩坑，以及导入→上轨→分割→转场/滤镜/关键帧→导出的完整操作步骤。来自小石头视频播放器 v0.16.1→v0.18.1 实战 + lossless-cut / hyperframes 逆向。触发词：视频播不了、有声音没画面、黑屏、画面不动、长视频、视频剪辑、导入视频、导出视频、moov、VFR、HDR、自动播放。
agent_created: true
---

# 视频播放与剪辑通用技能（小石头实战版）

来源：2026-12-16 小石头视频播放器 v0.16.1 → v0.18.1 的全部实战 + GitHub star 前二编辑器（mifi/lossless-cut、heygen-com/hyperframes）逆向。

## 0. 核心信条

1. **不要默认信任浏览器原生 `<video>` 解码**（长期方向）。工业播放器的解法是自己掌握解码权：探测通过走原生快速路径，探测失败就自动转标准代理流（H.264 + yuv420p + AAC + moov 前置）。
2. **先拿证据、再动代码**。任何「播不了」先做 20 秒诊断页拿数字，别上来猜编码。真机回传数据 > 截图 > 猜测。
3. **一次只排除一个变量**。每轮改动只验证一件事，并说清这轮排除了什么；同一个假设不要反复拿请求头/参数去试。
4. **画面与声音走两条路时，逐路查**。`<video>` 管画面（和自带音轨），WebAudio 管独立音频轨；「有声音没画面」多见于画面路被拦/被布局藏起来，而不是解码挂了。
5. **借鉴 → 验证 → 沉淀**。本地搞不定先去 GitHub 找别人踩完的坑（github-fix-hunter），验证后写成技能/案例，下次直接调用。

## 1. 排障决策树（按顺序，别跳）

**Step 0 环境确认**：在真机（用户真实 Chrome/桌面 app）复现。自动化/隔离浏览器**默认允许自动播放**，会掩盖自动播放策略类问题；受控浏览器的结论只能当参考。

**Step 1 查 `<video>` 几何尺寸**（最容易被忽略的一步）
```
v.getBoundingClientRect() / offsetWidth / getComputedStyle
document.documentElement.scrollWidth vs clientWidth
```
尺寸异常大（如宽 231826px）→ **CSS 布局问题**：原因常见于 grid/flex 容器列宽是隐式 `auto` 且子项未设 `min-width:0`，超长时间线（时长 × 像素每秒）把整列撑爆，`object-fit:contain` 把画面居中到屏幕外 → 有声音没画面。修法：`grid-template-columns: minmax(0,1fr)` + 子项 `min-width:0`。

**Step 2 查播放状态**：`paused / currentTime（是否推进）/ videoWidth×videoHeight / readyState / networkState / error?.code / muted`。
- `currentTime` 推进 + `videoWidth>0` + `error=null` → 解码与播放都正常，问题在**布局/遮挡/静音/显示层**，别去改编码。
- `currentTime` 卡 0 + `videoWidth=0` → 解码失败或播放被拦。

**Step 3 亮度采样**：`ctx.drawImage(video)` 算平均亮度。全黑但时间在走 → 多为**片头黑场**（跳黑段解决），不是解码失败；亮度正常 → 画面真的在播，查布局/遮挡。

**Step 4 错误码**：`error.code=4`（SRC_NOT_SUPPORTED）→ 编码/容器不支持 → 转码兜底；否则看 Step 5。

**Step 5 自动播放策略**：`play()` 被 `NotAllowedError` 拒 → 按第 2 节处理；注意 `AbortError`（code 20，被 pause 打断）是正常现象，吞掉不算失败。

**Step 6 检查诊断页自身**（别让诊断工具骗了你）：
- 未挂进 document 的 `document.createElement('video')` 不会加载媒体 → 必须把 video 挂进 DOM；
- `public/` 下静态 HTML 的 `<script type="module">` 不能用裸模块名 → 放 Vite 根入口；
- `canPlayType` 不可信（HEVC 可能返回空但实际能解）→ 以 drawImage 亮度为准。

**现象 → 先查 → 常见根因 → 修法：**

| 现象 | 先查 | 常见根因 | 修法 |
|---|---|---|---|
| 有声音没画面 | video 几何尺寸 | grid/flex 列宽 auto 被长时长撑爆 | `minmax(0,1fr)` + `min-width:0` |
| 声音画面全无 | paused / muted / currentTime | 静音起播后脚本立即 unmute 触发 Chrome 暂停；恒静音把自带音轨也丢了 | 见第 2 节起播音量门 |
| 只黑屏、声音在 | drawImage 亮度 | 片头黑场 | 跳黑段（按 assetId 缓存，续播不跳） |
| currentTime 不动、videoWidth=0 | error.code / networkState | 编码不支持 | 转标准代理兜底 |
| 窗口看不全 / 画面被裁 | DPR、scrollHeight vs innerHeight | 高 DPI 下媒体 intrinsic 尺寸撑高 flex item；cover 裁切 | `flex:1 1 0;min-height:0;height:0` + `object-fit:contain` + 按逻辑分辨率设窗口 |
| 双击快捷方式没反应 | 服务 5180、Chrome 进程所在 SessionId | 隔离桌面/别的会话残留 chrome 占用配置锁；单实例判断没按会话过滤 | 单实例检测加 `SessionId -eq 当前会话`，清残留进程后重开 |

## 2. 起播与静音策略（对齐 Chrome 规则，必须照做）

1. `play()` 先按用户意愿试有声。
2. 被 `NotAllowedError` 拒 → 退回**静音起播并一直静音播下去**（静音自动播放恒允许），画面/进度正常走；同时挂一次性 `pointerdown/keydown` 捕获监听，界面顶部提示「🔇 点击画面任意处或按任意键即可开启声音」。
3. 用户手势触发时：`muted=false` → `syncVideoMuted()` → 若 `paused` 则立即 `play()` 续上（同一手势栈内）。
4. **绝不静音起播成功后用脚本立刻解除静音**——Chrome 对「无用户手势的 unmute」会直接暂停播放，表现就是「声音画面都没了」。
5. 静音控制只保留一处（service 的命令式），**不要在 JSX 里写 `<video muted>`**：React 重渲染会把它设回 true，覆盖命令式解除。
6. 视频自带音轨也要出声：不要把 `<video>` 恒静音（只有 `planPreviewAudio` 管独立音频轨，视频轨音轨靠 video 自己）。

## 3. 视频软件操作步骤（使用向）

**剪辑主流程**：导入（＋导入 / 拖入）→ 自动上轨（空时间线时自动加）→ 播放预览（空格 播放/暂停，←→ 逐帧，Shift+←→ 快退/快进 5 秒，Home/End 首尾；播放中也可直接拖进度条/点时间线跳转）→ 分割（S / ✂）→ 选中片段改属性（速度 / 音量淡入淡出 / 滤镜 / 关键帧）→ 片段间拖转场 → 导出（Ctrl+E，进度条，可取消）。
- 素材持久化：导入即存 IndexedDB `blobs`，刷新/重开不用重导入；`originalUrl` 优先读本体。
- 导出：WebCodecs 编码；预设可选分辨率/码率；导出前检查工程。
- 快捷键：空格 播放/暂停、←/→ 逐帧、Shift+←/→ 快退/快进 5 秒、Home/End 首尾、S 分割、Delete 删片段、F 全屏（或顶栏按钮）、Esc 退出全屏、I/O 预览区间、X 清除、Ctrl+Z 撤销。
- 桌面启动：双击桌面「小石头视频播放器」→ `xst-video-editor.cmd` → 检查/拉起 127.0.0.1:5180 服务 → Chrome/Edge `--app` 窗口（`window-size.ps1` 按逻辑分辨率给尺寸 + `--start-maximized`）。
- 全屏：`--app` 窗口下不要用浏览器 Fullscreen API（会弹提示条但窗口不变），用**应用内沉浸模式**（body class 收起面板 + 悬浮退出按钮）。
- 排查启动问题：① curl 5180；② 查 Chrome 进程 SessionId 是否等于当前会话；③ 清残留 → `Invoke-Item 桌面.lnk` 冷启。

## 4. 踩坑速查表（Top 16）

| # | 坑 | 现象 | 正解 |
|---|---|---|---|
| 1 | `.workspace__center` 网格列宽 auto | 48min 素材把 video 撑到 23 万 px，有声音没画面 | `grid-template-columns:minmax(0,1fr)`+子项 `min-width:0` |
| 2 | 无手势脚本 unmute | 静音起播成功→立刻解除→自己把自己暂停，声音画面全无 | 静音一直播，等真实手势再开声 |
| 3 | `<video muted>` 写进 JSX | React 重渲染覆盖命令式解除，声音时有时无 | 静音只在 service 一处控制 |
| 4 | `<video>` 恒静音 | 只挂视频轨的素材彻底没声音 | 视频自带音轨靠 video 自己出声 |
| 5 | 诊断 video 未挂 DOM | metaMs 30003ms、events 空，误判加载卡死 | video 必须进 document |
| 6 | `public/` 静态页裸 import | 白屏/模块解析失败 | 走 Vite 根入口页面 |
| 7 | 隔离浏览器默认允许自动播放 | 「诊断能播」掩盖策略问题 | 用真实 App 链路真机复现 |
| 8 | canPlayType 返回空 | 误判 HEVC 播不了 | 用 drawImage 采样亮度为准 |
| 9 | 先入为主怪 moov 在尾/VFR/大 blob | 反复改解码方向，没证据 | 先 Step1-3 拿数据；本案例解码正常 |
| 10 | 高 DPI 200% 下媒体撑高 flex | 预览黑/控制栏被挤出屏 | `flex:1 1 0;min-height:0;height:0` + contain |
| 11 | `--app` 窗口调 Fullscreen API | 提示条出现、窗口不变 | 应用内沉浸模式 + Esc 退出 |
| 12 | 隔离桌面残留 chrome 进程 | 真桌面双击打不开 | 清该会话残留；单实例检测按 SessionId 过滤 |
| 13 | VFR 标签 / 代理 30min 闸门红字 | 误当播放失败原因 | 播放走原片时不相关，属干扰项 |
| 14 | React 未走空时间线分支 | 自动上轨没触发 | 复现前清 `xst:last-project` |
| 15 | 临时诊断文件/服务忘清理 | 残留进程占端口、误提交 | 诊断完删页面+脚本+报告，TaskStop 服务 |
| 16 | 只看截图就下结论 | 反复误判 | 尽量 POST 回传 JSON 到本机 http.server 落盘 |

## 5. 诊断与验证 SOP

- **诊断页最小集**：真实 App 链路（importOne → saveAssetBlob → addAssetToTimeline → 自动播放）→ 每秒回传 `t/paused/ct/vw·vh/rs/ns/muted/err/rect/chain/scrollWidth/playing` → `fetch POST http://127.0.0.1:5198` 写入本地 JSON 文件（`output/_lv_report.json`）。跑完 TaskStop 服务并清文件。
- **改完必跑门禁**：`cd video-editor && npm run gate`（typecheck + 单测 + 文件行数检查 + build，全绿才算完）。
- **真机验证**：`Get-Process chrome | Stop-Process -Force` → `Invoke-Item "C:\Users\xiaoy\Desktop\小石头视频播放器.lnk"` → 服务 200、窗口标题正确、真播一条实际素材。
- **收尾**：`docs/DESIGN.md` 记一条 + `App.tsx` footer 版本号 + 工作日志/案例库沉淀 + 技能打包 D 盘。

## 6. 逆向资产与索引

- 逆向源码：`~/.workbuddy/skills/video-reverse-tools/reference-editors/`（lossless-cut 233 文件 + hyperframes player 31 文件）
- 逆向笔记：`~/.workbuddy/skills/long-video-playback/references/reverse-engineering-notes.md`
- 踩坑详解：`~/.workbuddy/skills/long-video-playback/references/pitfalls.md`
- 操作步骤详解：`~/.workbuddy/skills/long-video-playback/references/procedures.md`
- 项目内文档：`video-editor/docs/LONG_VIDEO_PLAYBACK_PLAYBOOK.md`、`docs/DESIGN.md`
- 更多案例：`~/.workbuddy/skills/github-fix-hunter/references/cases.md`

**标杆速查**

| 场景 | 看谁的源码 | 文件 |
|---|---|---|
| 任意视频转标准流 | lossless-cut | `main/ffmpeg.ts:561` fMP4 参数 |
| 色彩空间黑屏兜底 | lossless-cut | `main/compatPlayer.ts:104` + `main/ffmpeg.ts:578-628` |
| 双 video 同步 | lossless-cut | `renderer/.../MediaSourcePlayer.tsx` |
| 播放模式决策 / html5ify 分级 | lossless-cut | `App.tsx:611-626` + `hooks/useFfmpegOperations.ts:819` |
| 自动播放拦截 / 手势内 play | hyperframes | `packages/player/src/video-source.ts` + README |
| 确定性 rAF 时钟 | hyperframes | `direct-timeline-clock.ts` |
| 时间钳制 / 变速双设 | hyperframes | `video-source.ts`（`defaultPlaybackRate` + `playbackRate`） |

## 7. 后续路线（L1 / L2 / L3，尚未全做，留给以后）

- L1（部分已做）：起播音量门、AbortError 区分、变速双设、seek 钳制 + 首帧 canvas 占位。
- L2（建议做）：`<video preload=metadata>` 探测 → 失败自动转标准代理（H.264 baseline + yuv420p + AAC + moov 前置）→ 代理优先播放、原片只用于导出；项目已有 mediabunny + 降分辨率代理（`proxy.ts`），把「大文件/长时长」也纳入 `needsPerfProxy` 即可复用。
- L3（可选）：MediaSource 分段流式、多音轨选择器、首帧跳黑段（已有 `introSkip.ts`）。
