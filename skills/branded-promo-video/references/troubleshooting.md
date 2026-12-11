# 排障与实测数据

## 依赖

```bash
pip install edge-tts pillow imageio-ffmpeg
```

`imageio-ffmpeg` 自带 ffmpeg 可执行文件（无需单独装系统 ffmpeg）。用 `imageio_ffmpeg.get_ffmpeg_exe()` 取路径。注意它**不带 ffprobe**，查时长/分辨率用 `ffmpeg -i` 解析 stderr，别调 ffprobe。

## 本机实测数据（2026-12-11）

- 31 秒竖屏（1080×1920、30fps、953 帧）+ 6 段配音：全程约 3 分 25 秒
- 成片 1.4MB，H.264/yuv420p，AAC 音频，中文（微软雅黑）渲染正常无缺字
- 快速估算：渲染耗时 ≈ 时长 × 7（即每 1 秒成片约 7 秒制作时间）

## 常见问题

**edge-tts 报 IncompleteAudio / 1006 断连**
微软 TTS 服务偶发提前关闭连接。`build.py` 内置 6 次指数退避重试（1.5s、3s、4.5s…），已验证可自愈。若全部失败，检查网络后重跑；只改画面没改文案时加 `--no-vo` 复用已有配音。

**中文缺字/方框**
字体路径写错。Windows 用 `C:/Windows/Fonts/msyh.ttc`（微软雅黑）或 `msyhbd.ttc`（粗体）。macOS/Linux 换对应中文字体，改 `build.py` 的 `make_font()` 候选列表。

**配音被截断或时长对不上**
`GAP`（段间停顿）不要小于 0.2 秒，否则拼接时尾音可能被吃掉。字幕淡入延迟（`subtitle(..., local-0.7)`）要小于该段时长，否则最后一段看不到字幕。

**画面卡在 30 秒做不了更长**
技术无硬上限，瓶颈是等待时间和临时磁盘帧缓存（约每帧 200KB，10 分钟片约 1.8GB）。长片建议：降到 24fps、`--no-vo` 分段渲染再拼、或改用 moneyprinterturbo-video 技能（素材拼接型，更快但没有逐帧动画）。

**想横屏**
配置里 `W, H = 1920, 1080`，字号按 `W` 比例自动缩放（`build.py` 的字号基于 `W`），无需改渲染逻辑。

**场景 type 拼错 / 颜色名未定义**
`config.validate()` 会在启动时断言拦截，报出具体场景序号和非法值，按提示改配置即可。
