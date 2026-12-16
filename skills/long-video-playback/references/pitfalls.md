# 踩坑全记录（小石头视频播放器 v0.16.1 → v0.18.1，2026-12-16）

按主题分组，每条：现象 → 根因 → 修法 → 教训。都是真实踩过的，不是设想。

## A. 布局与显示（「有声音没画面」「画面被裁」的真凶区）

### A1. 长视频「有声音没画面」：网格列宽被时长撑爆（v0.18.1，最终真因）
- **现象**：48 分钟《绝命毒师》素材，有声音没画面，短测试片正常。
- **证据**：回传数据 `paused=false、currentTime 持续推进、videoWidth=1105、muted=false、error=null`，但 `getBoundingClientRect()` = `[221, 96, 231826, 425]` —— 宽 23 万 px。
- **根因**：`.workspace__center` 只设了 `grid-template-rows`，列宽是隐式 `auto`；时间线内容按「时长 × 像素每秒」把列撑到 23 万 px，预览面板一起被拉宽；`object-fit:contain` 把画面居中到 x≈11.6 万 px（屏幕外），只剩声音。短素材只撑出 1600px，看不出来。
- **修法**：`.workspace__center { grid-template-columns: minmax(0, 1fr) }` + 子项 `min-width: 0`。复测列宽 965、video 965×440、画面中心命中 video、scrollWidth 不溢出。
- **教训**：「有声音没画面」先看 `<video>` 的几何尺寸！别默认是解码。

### A2. 高 DPI（200%）下媒体 intrinsic 尺寸撑高 flex item
- **现象**：竖屏 1080×1920 视频把页面 scrollHeight 从 790 撑到 4086，控制栏和时间线被挤出屏，看起来「预览黑」。
- **修法**：`.preview-stage { flex: 1 1 0; min-height: 0; height: 0 }` + `.preview-video { position:absolute; inset:0; object-fit:contain }`。
- **教训**：200% 缩放下 DPR=2，媒体 intrinsic 尺寸翻倍；布局问题先量 `scrollHeight vs innerHeight` 和 DPR。

### A3. 竖屏视频「只剩 25%-30%」是 cover 裁切，不是黑屏
- 用户照片描述成黑屏，实为竖屏视频在横预览框里 `object-fit:cover` 裁切。正解就是 `contain`（已默认）。

## B. Chrome 自动播放与静音策略（声音时有时无区）

### B1. 无手势脚本 unmute → Chrome 直接暂停（v0.18.0）
- **现象**：v0.17.0 之后用户说「还是不行，声音画面全没有」。
- **根因**：Chrome 官方规则——没有用户手势时脚本把静音视频解除静音，会暂停播放。v0.17.0 的「静音起播成功 → 立即 `syncVideoMuted()` 解除」= 自己把自己暂停。
- **修法**（`player/soundGate.ts`）：
  - `playWithSoundPolicy`：先按意愿有声 play；被 `NotAllowedError` 拒 → 退回静音 play 并一直静音播；
  - `onceUserGesture`：捕获阶段一次性 `pointerdown/keydown`，手势内 `muted=false` + 若 paused 立即 `play()`；
  - 界面顶部提示「🔇 点击画面任意处或按任意键即可开启声音」（`.preview-sound-hint`）。
- **教训**：静音绕拦截只能用于「播放前」，不能「播成功立刻解除」。受控/隔离浏览器默认允许自动播放，会掩盖这类问题。

### B2. 恒静音 `<video>` 把视频自带音轨也丢了（v0.17.0）
- **现象**：从「有声音没画面」变成「声音画面都没有」。
- **根因**：`planPreviewAudio` 只排程 `kind === 'audio'` 的独立音频轨；视频轨素材自带音轨既不被 WebAudio 管，又被 `<video>` 静音 → 彻底无声。
- **修法**：起播策略改为「用户点静音才静音 / 被拦才静音」，独立音频轨仍归 WebAudio。
- **教训**：改静音前先看代码注释里的设计契约；画面 与 声音 是两条路，要逐路查。

### B3. `<video muted>` 写在 JSX 里被 React 覆盖（v0.17.0）
- **现象**：命令式解除静音后，一重渲染又变回静音。
- **根因**：React 每次重渲染把 `muted` 属性设回 true。
- **修法**：静音只在 `PlayerService` 一处控制，JSX 不写 `muted` 属性。
- **教训**：同一状态只保留一处控制点。

### B4. 自动播放被拦时界面显示在播、画面不动（v0.18.0）
- **修法**：`play()` catch 里区分 `AbortError(code 20)`（被 pause 打断，正常）与真失败；真失败 `pause()` + `onError('浏览器拦截了自动播放，点一下 ▶ 播放即可')`。

## C. 解码误判区（很多「疑似编码问题」其实不是）

### C1. 先入为主怪 moov 在尾部 / 大 blob / VFR / 10bit
- **错判过程**：48min 素材 probe 报 VFR、moov 在尾、415MB，第一反应全是「原生解码不行」。
- **反证**：真实 App 链路（importOne → saveAssetBlob → addAssetToTimeline → 自动播放）在干净环境里 1105×622、currentTime 推进、无 error。
- **教训**：先拿 `paused/currentTime/videoWidth/error` 四件套，再谈编码。

### C2. `canPlayType` 不可信
- HEVC 素材 `canPlayType` 返回空字符串，但 Chrome/Edge 实际能解（drawImage 有画面）。
- **教训**：用 `ctx.drawImage(video)` + `getImageData` 算平均亮度为准。

### C3. 片头黑场 ≠ 解码失败
- 《绝命毒师》片头 0~2s 纯黑淡入，3s 后出画面。
- **修法**：`player/introSkip.ts` 的 `detectIntroBlackSec`（前 8s 每 0.2s 采样，亮度 > 8 返回时刻），`importOne` 里 await 并写 `localStorage: xst:intro-skip:<assetId>`，只在从片头起播时跳、续播不跳。
- **注意**：大视频 moov 在尾部时 seek 慢，单次 seek 超时要给 10s（4s 会误判失败）。

### C4. VFR 标签、代理 30min 闸门红字是干扰项
- probe 判 VFR 只影响代理转码决策；播放走原片时不看 VFR。代理超 30min 的红字也与「当前播不了」无关。
- **教训**：诊断先把「干扰项」标出来，不要被界面红字带跑。

## D. 诊断工具自身的坑

### D1. `document.createElement('video')` 不挂 DOM 不加载媒体
- 诊断页第一版 `metaMs=30003、w=0、events=[]`，误判为加载卡死。挂进 document 后 `metaMs=25、1105×622` 正常。
- **教训**：诊断页的 video 必须可见/在 DOM 里。

### D2. `public/` 下静态 HTML 用裸模块名
- `<script type="module"> import React from 'react'` 在 public 静态页解析失败白屏。
- **修法**：放 Vite 根入口（如 `apps/web/lvapp-real.html` + `src/...tsx`），或全用 `/@fs/` 绝对路径。

### D3. 应用有残留工程，没走「空时间线自动上轨」分支
- 复现自动播放失败时 `emptyBefore:false`，是 localStorage 里 `xst:last-project` 有旧工程。
- **修法**：诊断前 `localStorage.removeItem('xst:last-project')`。

### D4. 隔离浏览器 vs 真机差异
- 隔离/受控浏览器往往默认允许自动播放，所以「诊断显示能播」；真机 Chrome 按策略拦截。
- **教训**：结论分两层：「代码链路本身能播」也是有效结论 → 下一步转向浏览器策略/手势。

### D5. 回传用 POST 落盘，别靠截图
- 模板：页面 `fetch('http://127.0.0.1:5198/diag', {method:'POST', body: JSON.stringify({...})})`，Python `http.server` 写 jsonl。比读页面 DOM/截图可靠。
- **收尾必清**：临时诊断 html、`_lv*` 文件、回传脚本、`/d/WorkBuddyDiag`、后台 python 服务 TaskStop。

## E. 启动器、窗口与全屏

### E1. 窗口跑到屏幕外 / 看不全
- 高 DPI 200%：物理 3072×1920 → 逻辑 1536×960；启动参数写死 1560×960 且未定位。
- **修法**：`window-size.ps1` 读逻辑分辨率算 92%（clamp 1024×680~1440×880），`--window-position=0,0 --start-maximized`。

### E2. 隔离桌面残留 chrome 占用配置锁 → 真桌面双击打不开
- 会话 4 测试残留的 chrome 进程把启动请求转发到会话 4，真桌面（会话 3）无窗口。
- **修法**：清残留；单实例检测 `Where-Object { ... -and $_.SessionId -eq $cur }`；测试完清该会话残留。

### E3. `--app` 窗口调 Fullscreen API 是半吊子
- 出现「按 Esc 退出全屏」提示条，但窗口尺寸不变、任务栏还在。
- **修法**：应用内沉浸模式（body class 收起面板 + 悬浮退出按钮 + F/Esc）。

### E4. 单实例「已开就退出」让用户以为没生效
- 改为：先 `CloseMainWindow` 同会话旧窗口再重开。

### E5. PowerShell / Bash 工具会话与路径
- PowerShell 工具跑在用户桌面会话 3；Bash 工具不在。Python 要写全路径 `C:/Users/xiaoy/.workbuddy/binaries/python/versions/3.13.12/python.exe`；`Add-Type` 常被策略拦，用 python ctypes 替代。

## F. 借鉴 / 下载 / 协作

### F1. tarball(codeload) 通道对超大仓库不稳
- hyperframes tarball 反复 SSL 截断/卡 8 分钟；改用 API `gh_fetch.py file` 逐文件+重试。
- **批量小文件**：`file` 循环 + 重试（`dir` 一次几十个会 `SSL UNEXPECTED_EOF`）。

### F2. 用户节奏
- 用户说「一步一步来」「不要着急」时：先备料、出思路、给选项，等明确批准再改代码；备工具与修 bug 分开。

## G. 播放跳转与快进（v0.19.0）

### G1. 「播放中不能快进 / 拖进度条没反应」
- **现象**：视频正在播时，拖进度条、点时间线、按跳转键都没有反应，播放头跳回原位；且界面本来也没有快退/快进按钮或快捷键（←/→ 只是逐帧）。
- **根因**：`SeekBar` 与 `TimelinePanel` 只调 `store.setPlayhead()`；而 `PreviewStage` 里同步 `<video>` 的 effect 写了 `if (player && !player.isPlaying())` —— **播放中根本不 seek**，下一帧 `tickLoop` 又用 `video.currentTime` 反算把播放头覆盖回去。等于「播放中所有跳转都是空操作」。
- **修法**：
  - 新增 `player/transport.ts`（`SKIP_STEP_SEC=5`、`skipTarget(current, deltaSec, total)` 夹在 [0,total]）。
  - 跳转统一走事件：`SeekBar` / `TimelinePanel`（点击、拖动、关键帧菱形）派发 `player:seek`；`PreviewPanel` 监听后 `setPlayhead + player.setCurrentTick + player.seek`（播放中 seek 不 pause，音频重排，`tickLoop` 继续）。
  - `PlayerService.seek()` 开头先 `this.lastTick = tick`，避免异步/旧值把播放头拉回。
  - 控制栏加 ⏪ / ⏩（±5 秒，派发 `player:skip`）；hotkeys：`Shift+←/→` = ±5 秒、`Home/End` = 首尾。
  - 顺带修状态不同步：`player:step` 事件里 `setPlaying(false)`（按钮也改走同一事件）；`onPause` 同步 `setPlaying(false)`；时间线「停止」改派发 `player:pause`。
- **测试**：`tests/unit/transport.test.ts`（边界/换算）+ `player-service.test.ts`「播放中 seek/快进：立刻改 video.currentTime，继续播放不被旧位置拉回」。
- **教训**：**「播放中才能做的操作」别只看暂停路径的 effect**；有 `!isPlaying()` 守护的同步逻辑，要专门给播放中留命令通道（事件 → seek），否则用户最常见的动作恰恰失效。改 seek 相关逻辑务必检查三处：谁改 store、谁改 video、谁每帧反算覆盖。
