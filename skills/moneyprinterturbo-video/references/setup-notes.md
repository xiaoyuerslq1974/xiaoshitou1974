# 环境搭建与排障笔记（本机实测，2026-12-10）

## 已验证的完整事实

- 项目根：`D:/利奇和小石头文学创作/视频工具/MoneyPrinterTurbo`，550 个文件全部到位（源码包 141,854,683 字节，通过「直连+自动重试续传」下载 13 分钟完成）。
- Python 3.13.14，`.venv` 独立环境；`requirements.txt` 87 个包全部装完，耗时 1 小时 42 分。
- 清华 pip 源对 `moviepy==2.2.1` 返回 `from versions: none`；阿里云源正常。
- `cli.py --help` 可用；`--video-script` 可跳过 LLM，`--video-source local` 可跳过素材库。
- 首次无 key 生成：40 秒出片，18 秒配音（edge-tts），13 条字幕，1080×1920 / 30fps / H.264 + AAC，1.3MB，中文字体 `STHeitiMedium.ttc`。
- OllamaSetup.exe 的真实体积为 2,027,628,024 字节（1.89GB）；经 dev-sidecar 实测 304 KB/s；`ollama.com/download` 会跳转到 GitHub release，必须走加速器。
- `registry.ollama.ai/v2/` 可达（404 是 registry 根目录正常响应，不是被墙）。

## dev-sidecar 证书问题的完整解法

安装后根证书可能落在 `Cert:\CurrentUser\CA`（中间证书颁发机构），此时所有 https 页面都会警告。确认与修复：

```powershell
Get-ChildItem Cert:\CurrentUser -Recurse |
  Where-Object { $_.Subject -like '*dev-sidecar*' } |
  Select-Object PSPath, Subject, Thumbprint

certutil -user -f -addstore Root "$env:TEMP\dev-sidecar-root.cer"
```

注意：根证书指纹 `5C67353188D3BE998784935F1B92891C7043664E`（有效期至 2046-12-10），有效期很长的自签根证书，不要随意从不明来源导入。

修完后 curl 仍可能报 35，详细日志是 `CRYPT_E_NO_REVOCATION_CHECK`：本地自签 CA 没有 CRL/OCSP，Windows 链校验拒绝。使用 `--ssl-no-revoke`。不要用 `-k`——那会同时关闭真实证书校验。

## 下载通道的经验数据

| 通道 | 实测 | 备注 |
|---|---|---|
| 加速器 `:31181` | 609 KB/s（release）、473 KB/s（codeload）、505 KB/s（probe） | 唯一稳定 |
| 直连 | 0~350 KB/s | 时通时断，会突然全断 |
| WorkBuddy 注入代理 `:49401` | 0~452 KB/s | 会突然全断 |
| 8 线程分段并行 | 合计 57 KB/s | 线路对并发限速，别用 |
| 公共 gh-proxy 镜像 | 9~13 KB/s | 比直连慢一个数量级 |

## 已知内容瑕疵

首次测试素材来自读书笔记宣传片，片段本身带烧录字幕；新字幕叠在下面，出现两行字重叠。这不是工具 bug，换干净素材即可。判断字幕渲染是否正常时，看帧图下方新字幕那一行是否清晰、无方框。

## Ollama 路线（2026-12-11 已全部跑通，不用再下模型）

关键发现：这台机器**早就装过 Ollama 并下载了模型**。模型数据在 `D:/DeepSeekNative/llm_models`（默认 `OLLAMA_MODELS` 环境变量指向此处），里面有 `deepseek-r1:7b_m`（4.7GB，blobs 共 6.8GB）。重装 Ollama 后 `ollama list` 直接能看到它，无需 `ollama pull`，省下 1 小时以上。

安装过程踩坑：
- `OllamaSetup.exe` 0.40.21 版在**无交互桌面会话**里用 `/VERYSILENT /SP-` 等静默参数装不上（退出码 2，无 ollama.exe、无日志），向导窗口会卡住。必须由用户在真实桌面双击、手动点完安装。
- 装好后 `ollama.exe` 在 `%LOCALAPPDATA%/Programs/Ollama/ollama.exe`（41MB，v0.40.21），进程 `ollama app.exe` + `ollama.exe` 常驻，REST 端点 `http://localhost:11434/v1` 可用。
- 旧目录 `%LOCALAPPDATA%/Ollama/` 只有日志和 config，没有 exe；`app.log` 里 `executable file not found in %PATH%` 是「模型数据在但程序本体没装」的典型特征，不代表模型丢了。

MoneyPrinterTurbo 接入（原生支持 ollama，不需要 API key）：
```toml
llm_provider = "ollama"
ollama_base_url = ""                 # 留空自动用 http://localhost:11434/v1
ollama_model_name = "deepseek-r1:7b_m"  # 必须与 ollama list 里的 NAME 完全一致
```
源码依据：`app/models/llm_provider.py` 有 `LLMProviderSpec("ollama", requires_api_key=False, show_api_key=False)`；`app/services/llm.py:413` 对 ollama 强制 `api_key="ollama"` 并用 `get_default_ollama_base_url()`。验证端点：`curl http://localhost:11434/v1/models` 应返回模型列表。

完整生成命令（文案由本地模型写，注意用 `--video-subject` 而非 `--video-script`）：
```bash
./.venv/Scripts/python.exe cli.py \
  --video-subject "主题描述" --video-terms "关键词1,关键词2" \
  --video-source local --video-materials "storage/local_clean/clean0.mp4,..." \
  --video-language zh-CN --video-aspect 9:16 --video-clip-duration 3 \
  --video-concat-mode sequential
```
实测：deepseek-r1:7b 写文案 + edge-tts 配音 + 10 条字幕 + 干净渐变素材，1 分 24 秒出片，1080×1920 / 30fps / 2.3MB，字幕中文正常。

素材建议：用 ffmpeg `gradients` 滤镜生成无字幕纯色/渐变背景（1080×1920，8 秒），避免用带烧录字幕的现成视频当素材造成新旧字幕重叠：
```bash
ffmpeg -f lavfi -i "gradients=s=1080x1920:c0=0x1a2a6c:c1=0x2a5298:n=3:speed=0.02:d=8" \
  -an -c:v libx264 -preset veryfast -crf 26 -pix_fmt yuv420p clean0.mp4
```

deepseek-r1 特性：回答前会先输出一大段 `<think>` 思考过程，属正常现象，不影响最终文案。
