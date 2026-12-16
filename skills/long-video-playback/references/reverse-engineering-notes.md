# 逆向笔记：两个标杆编辑器的播放核心

## A. lossless-cut（mifi/lossless-cut，47k stars，Electron + ffmpeg，GPLv3）

源码：`~/.workbuddy/skills/video-reverse-tools/reference-editors/lossless-cut-src/`

### fMP4 流式播放（compatPlayer）
`src/main/compatPlayer.ts` + `src/main/ffmpeg.ts:561 createMediaSourceProcess`

ffmpeg 实时转码输出到 stdout，关键参数：
```
-fflags +nobuffer+flush_packets+discardcorrupt
-avioflags direct
-ss <seekTo> -i <path>
-fps_mode passthrough
# 编码路径：
scale=...:out_color_matrix=bt709:out_range=tv, setparams=...bt709, format=yuv420p
libx264 -preset ultrafast -tune zerolatency -crf 10 -g 1
-f mp4 -movflags +frag_keyframe+empty_moov+default_base_moof -
```
- `empty_moov` 把 moov 前置，浏览器边下边播
- `firstChunk` 等待 + 10s 超时（`Promise.race`），确认真的开始输出才算成功
- backpressure：一次只读一个 chunk，`stdout.pause()/resume()`
- `forceColorspace` 兜底：捕获 `Unsupported input` 类 swscaler 错误后加 `colorspace=iall=bt709:all=bt709` 重试

### 单路音频修复
`getFixChannelLayoutFilter`：非法声道布局（DV/DVCPRO .mov）重贴标签后 aresample，否则重采样失败。

### 双 video 架构（MediaSourcePlayer.tsx）
- master video：原生播放，管时间轴/playhead（可能是 dummy 音轨）
- slave video：MediaSource 喂 fMP4，管真实画面
- `mimeCodec = video/mp4; codecs="avc1.42C01F, mp4a.40.2"`，先 `MediaSource.isTypeSupported` 校验
- `timestampOffset = seekTo - 1帧`，避免接缝问题
- 缓冲：`bufferThrottleSec=10`（预读），`bufferMaxSec=70`（总量），超出 `sourceBuffer.remove(0, removeTo)`
- 30ms interval 同步：偏差>1s 直接 `slave.currentTime = master.currentTime`；小偏差用 `getPreviewRateFactor()` 微调 playbackRate（钳制 0.0625~16）
- canvas 首帧：`drawImage(video)` 后 `showCanvas=true`，canplay 后隐藏，避免黑屏闪烁

### 播放模式决策（App.tsx:611-626）
```
compatPlayerRequired =
  (选了特定 video/audio 流 且 canHtml5PlayerPlayStreams() 为假) || 多音频流
compatPlayerWanted = 旋转设置 || usingDummyVideo
compatPlayerEnabled = (required || wanted) && 有视频或音频流
```
`canHtml5PlayerPlayStreams`（util/streams.ts:373）：检查 video.videoTracks/audioTracks 有无对应 index。

### html5ify 分级（useHtml5ify.tsx + useFfmpegOperations.ts:819）
- `fastest`：生成 dummy 音轨文件（anullsrc flac）+ compatPlayer → 最快，纯 ffmpeg 辅助
- `fast-audio`：视频 copy，音频低质 aac
- `fast`：视频 copy，音频 aac
- `slow`：视频 lq（scale=-2:400, libx264 baseline ultrafast crf28），音频 lq
- `slowest`：视频 hq（libx264 high slow crf17），音频 hq
- `enableAutoHtml5ify`：检测已知问题文件自动转（App.tsx:1519）

### play() 异常分类（useVideo.ts:122）
```
AbortError && code===20 → 打日志吞掉（play 被 pause 打断）
其他 → showPlaybackFailedMessage() → "Unable to playback this file. Try convert..."
```

## B. hyperframes（heygen-com/hyperframes，107k stars，AI 视频编辑，HTML→MP4，TypeScript）

源码：`~/.workbuddy/skills/video-reverse-tools/reference-editors/hyperframes-src/packages/player/`

### video-source.ts（createVideoSource）
```
video.playsInline = true; video.preload = "metadata";
events: loadedmetadata / durationchange / resize / play / pause / timeupdate / error / playRejected
adapter.seek(t) → video.currentTime = mediaElementTime(t)  // 钳制
adapter.play() → video.play().catch(err => if(!signal.aborted) onPlayRejected(err))
adapter.timeScale(rate) → video.defaultPlaybackRate = rate; video.playbackRate = rate;
destroy → abort listeners + pause + removeAttribute('src') + load() + remove()
```
关键：`play()` 必须在用户手势调用栈内同步执行（移动端 User Activation 不跨 iframe）。

### Events 区分（README）
- `error`：composition/video 加载失败（video 模式带 `{message, code}`，code 是 MediaError）
- `playbackerror`：`{source:"video", error}` —— 浏览器拒绝 play（如非静音 autoplay）
- 二者分开，界面能精确提示

### Audio lock 兜底（README「Audio lock」）
`audio-locked` 强制静音 + 隐藏音量条；但 host renderer（Claude desktop Electron）会剥离未知属性 → 额外用 `navigator.userAgent` 自检强制静音。与小石头踩过的「JSX muted 被 React 覆盖」同类。

### 移动端音频代理（README「Mobile audio」）
1. composition ready 后从 iframe DOM 提取所有 `audio[data-start]`/`video[data-start]`
2. 建父帧副本；iframe 原件去掉 src/data-start（阻止 runtime 再播）
3. `play()` 时父帧媒体在手势栈内同步 `.play()`
4. 两者自由运行，实时系统无需主动同步

### 确定性时钟（direct-timeline-clock.ts）
- rAF tick，读 `timeline.time()`
- `step = currentTime - lastTime`；`lookAhead = min(step, lastStep)`（最近两步较小值）
- `reachedStop()`：用 lookAhead 提前判断，防单帧卡顿/跳跃误判结束
- UI 更新节流 100ms；`poll()` 供隐藏标签页补一帧
- loop：restart()（seek+play）

### 媒体观察域（mediaObserverScope.ts）
MutationObserver 只挂 `[data-composition-id]` 顶层 host（subtree），过滤 body 层 telemetry 抖动；嵌套 host 跳过（祖先已覆盖）；孤儿 `audio[data-start]` 发 console.warn。
