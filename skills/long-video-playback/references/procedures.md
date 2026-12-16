# 操作步骤详解（playbook）

配套 `SKILL.md` 第 3、5 节，展开成可照抄的步骤。

## 一、日常使用小石头视频播放器（剪辑流程）

1. **打开**：双击桌面「小石头视频播放器」。启动器会检查 `127.0.0.1:5180`，没起就拉 dev/preview 服务，再用 Chrome/Edge `--app` 打开窗口（按逻辑分辨率设窗口大小 + 最大化）。
   - 如果双击没反应：先 `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:5180/` 看服务；再看是否有别的会话残留 chrome；清掉后重试。
2. **导入素材**：左上素材面板「＋ 导入」或直接拖入。导入即持久化到 IndexedDB（`blobs` store），刷新/重启不用重新导入；视频会自动探测时长/分辨率/帧率并做片头黑场检测。
3. **上轨**：空时间线时导入后自动加入时间线并触发自动播放；也可以手动「＋ 时间线」。
4. **预览播放**：空格 = 播放/暂停；←/→ 逐帧；Shift+←/→ 快退/快进 5 秒（按住连续）；Home/End 跳开头/结尾；播放中也可以直接拖进度条或点时间线跳转。首次自动播放若被浏览器拦，会静音起播并在画面顶部提示「🔇 点击画面任意处或按任意键即可开启声音」——点一下或按任意键即可开声。
5. **编辑**：
   - 选中片段后按 S（或时间线上的 ✂）在该位置分割；
   - 选中片段按 Delete/🗑 删除；
   - 右侧属性面板：速度、音量（含淡入淡出）、滤镜（6 项）、转场（7 种，拖到片段衔接处）、关键帧（位置/缩放/旋转/透明度等属性 + 缓动）；
   - 快捷键：Ctrl+Z 撤销；F 或顶栏「全屏」= 应用内沉浸模式，Esc 或「✕ 退出全屏」退出。
6. **导出**：Ctrl+E 或导出按钮 → 选分辨率/码率等预设 → 看进度（可取消）→ 完成后保存文件。导出走 WebCodecs，产物保存在本机，不上传。
7. **保存/重开**：工程状态在 IndexedDB（`xiaoshitou-video-editor` v6），下次打开自动回到上次工程（`xst:last-project`）。

## 二、修「播不了」的排障步骤（开发 / 诊断）

### 0. 先问清楚现象属于哪类
- 「有声音没画面」→ 查布局/几何尺寸（Step 1）
- 「声音画面全无」→ 查静音/自动播放策略（Step 5）
- 「卡黑屏/不动」→ 查 currentTime / drawImage 亮度（Step 2-3）
- 「双击没反应/白屏」→ 查服务 5180 / 会话残留 / 模块解析（E1-E4、D2）

### 1. 20 秒诊断页（标准模板）
1. 建一个能走**真实 App 链路**的页面：`localStorage.removeItem('xst:last-project')` → 渲染 App 或调用 `importOne(file)` → `saveAssetBlob` → `addAssetToTimeline` → 自动播放。
2. 页面每 1-1.5s 回传一次：
```js
const v = videoRef.current; const r = v.getBoundingClientRect();
fetch('http://127.0.0.1:5198/diag', { method:'POST', body: JSON.stringify({
  t: Date.now(), paused: v.paused, ct: +v.currentTime.toFixed(2),
  vw: v.videoWidth, vh: v.videoHeight, rs: v.readyState, ns: v.networkState,
  muted: v.muted, err: v.error?.code ?? null,
  rect: [r.left|0, r.top|0, r.width|0, r.height|0],
  sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
  playing: useEditor.getState().playing,
})}).catch(()=>{});
```
3. 本机起一个收集服务（Python `http.server`，`do_POST` 追加写 `_lv_report.json`，开 CORS `Access-Control-Allow-Origin:*`）。
4. 隔离/受控浏览器跑的结论只当参考；**最终要在真机桌面 Chrome 复现**。
5. 判读：
   - `rect` 宽远超窗口 → 布局问题（见 `pitfalls.md` A1/A2）
   - `paused=true, ct=0` → 自动播放被拦 / play 失败
   - `paused=false, ct 推进, vw>0, err=null` → 播放正常 → 查显示层/遮挡/静音
   - `vw=0, ct 不动` → 解码失败或加载卡住
6. 完事**清理**：删诊断 html/脚本/报告，TaskStop 回传服务。

### 2. 改完的验证与收尾
1. `cd C:/Users/xiaoy/WorkBuddy/Claw/video-editor && npm run gate`（typecheck + 单测 + 文件行数检查 + build，必须全绿）。
2. 文件行数门禁（`scripts/check-file-size.mjs`）超了就把纯函数/查询拆文件（例：`player/clipLookup.ts`、`player/soundGate.ts`、`player/introSkip.ts`）。
3. 真机重启：`Get-Process chrome | Stop-Process -Force` → `Invoke-Item "C:\Users\xiaoy\Desktop\小石头视频播放器.lnk"` → 确认服务 200、窗口标题「… · 小石头视频播放器」、真播一条实际素材。
4. 记录：`docs/DESIGN.md` 追加一条 + `App.tsx` footer 版本号 + 工作日志（`.workbuddy/memory/YYYY-MM-DD.md`）+ 案例库沉淀。

## 三、借鉴外部方案的标准流程（github-fix-hunter）

1. 把问题压成一句话：错误码/域名/客户端/约束。
2. 用 `gh_find.py search` 中英双语 + 错误码多策略搜索 → 三关评估（相关性/可信度/可落地）挑 1-2 个。
3. `gh_fetch.py`（API 逐文件 + 重试）下载到 `~/.workbuddy/skills/video-reverse-tools/`。
4. 逆向：读核心源码，抽「第一性原理」（如 lossless-cut 的「不信原生解码」、hyperframes 的「play 必须在手势栈内」），写进 `reverse-engineering-notes.md`。
5. 用真实数据验证；成功或失败都写进 `github-fix-hunter/references/cases.md`。
6. 打包到 `D:\WorkBuddy技能库\<技能名>.zip`（一个技能一个 zip，平铺根目录）。

## 四、后续可选改造路线（尚未做，按需推进）

- **L1 补强**：`play()` catch `AbortError` 分类、`defaultPlaybackRate`+`playbackRate` 双设、seek 钳制、首帧 canvas 占位已部分有，逐项核对补齐。
- **L2 治本**：`<video preload=metadata>` 探测 → 失败自动转标准代理（H.264 baseline + yuv420p + AAC + moov 前置）→ 播放用代理、导出用原片。项目已有 `media/proxy.ts` 与 mediabunny，把「大文件/长时长」纳入 `packages/core/src/media/proxy.ts` 的 `needsPerfProxy` 即可。
- **L3 可选**：MediaSource 分段流式、多音频流选择、按需跳片头黑场（已有 `introSkip.ts`）。
