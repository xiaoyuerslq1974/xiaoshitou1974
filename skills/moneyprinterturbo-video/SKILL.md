---
name: moneyprinterturbo-video
description: 用 MoneyPrinterTurbo 生成带配音和字幕的短视频/宣传片，覆盖环境搭建、依赖安装、无 key 跑通、本地 Ollama 大模型、Pexels/在线 key、本地素材切分、成片校验与网络加速。当用户要生成宣传片、短视频、批量出视频、配置 MoneyPrinterTurbo、排障"视频生成失败/字幕乱码/下载太慢"时使用。触发词：MoneyPrinterTurbo、生成视频、宣传片、短视频、配音字幕、Ollama、Pexels、本地素材、视频跑不通。
agent_created: true
---

# MoneyPrinterTurbo 短视频流水线

一条铁律：**先用无 key 模式跑通全链路，再接大模型和素材库。** 先接 key 会同时调试网络、凭据、素材和渲染四件事，出问题无从定位。

## 目录约定

- 项目根：`D:/利奇和小石头文学创作/视频工具/MoneyPrinterTurbo`
- 虚拟环境：项目根下的 `.venv`（**不要用系统 Python**，系统里已有 moviepy 2.1.2，和项目要求的 2.2.1 冲突）
- 本地素材：`storage/local_videos/`
- 成片：`storage/tasks/<task_id>/final-1.mp4`

## 一、环境搭建（本机已完成，换机器时照做）

```bash
cd "D:/利奇和小石头文学创作/视频工具/MoneyPrinterTurbo"
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt \
  -i https://mirrors.aliyun.com/pypi/simple --timeout 60 --retries 5
```

**不要用清华源**：本机实测它对 `moviepy==2.2.1` 返回 `from versions: none`，阿里云源正常。Python 3.13.14 可用；`audioop-lts` 会随 Python 版本自动安装。全过程 87 个包，本机耗时 1 小时 42 分（带宽受限）。

首次运行后项目会复制 `config.example.toml` → `config.toml`。本机已设置 `listen_host = "127.0.0.1"`、`video_source = "local"`，**不要把 key 写进任何会被上传的文件**。

## 二、无 key 跑通（先做这一步）

```bash
bash scripts/make_clips.py <源视频> <输出目录> 4 5     # 切 4 段、每段 5 秒
bash scripts/run_demo.sh "文案文本" "clip0.mp4,clip1.mp4,clip2.mp4,clip3.mp4"
bash scripts/check_output.py <任务目录>                # 校验成片并抽帧
```

原理：CLI 的 `--video-script` 会跳过大模型调用，`--video-source local` 跳过素材库，配音用免费的 edge-tts。这样能在没有任何凭据的情况下验证「配音 → 字幕 → 素材拼接 → 渲染」四个环节。本机实测 40 秒出片，1080×1920、17.67 秒、1.3MB，中文字体 `STHeitiMedium` 渲染正常。

## 三、接大模型

### 3.1 本地 Ollama（不联网、不花钱）

```bash
# 安装包 1.89GB：ollama.com/download 会重定向到 GitHub release，必须走加速器
bash scripts/ghdl.sh "https://github.com/ollama/ollama/releases/latest/download/OllamaSetup.exe" \
  "D:/网络加速工具/OllamaSetup.exe" 2027628024
# 双击安装（需管理员权限），然后：
ollama pull qwen2.5:1.5b        # 约 1GB，先跑通
# 效果不够再换：ollama pull qwen2.5:7b（约 4.7GB）
```

改 `config.toml`：`llm_provider = "ollama"`，并填 `ollama_base_url`（留空走本机默认）、`ollama_model_name = "qwen2.5:1.5b"`。

### 3.2 在线 key

`llm_provider` 支持 moonshot(Kimi)、deepseek、openai 等，见 `config.example.toml` 的 LLM Providers 段。OpenAI 兼容服务填 `openai_api_key` + `openai_base_url` + `openai_model_name`。key 只放进 `config.toml`，不要贴聊天、不要提交到仓库。

## 四、接视频素材库

```bash
# 免费：https://www.pexels.com/api/ 申请后填 pexels_api_keys = ["key"]
# 改 config.toml：video_source = "pexels"
# 或 CLI 覆盖：--video-source pexels --video-terms "书籍,阅读,笔记"
```

素材库 key 只影响画面来源，不影响文案和渲染。先用本地素材把流程和节奏调好，再换在线素材，比一上来就调素材高效得多。

## 五、网络与下载（本机关键事实）

`release` 资产实体在 `objects.githubusercontent.com`，经错误代理会返回 **0 字节且 http=000**，看起来像下载成功但拿到空文件；直连也时通时断。用 `scripts/ghdl.sh`：

```bash
bash scripts/ghdl.sh --probe          # 三条通道各测 10 秒真实吞吐
bash scripts/ghdl.sh <URL> <输出> [期望字节数]
```

通道顺序：本地加速器 `http://127.0.0.1:31181`（dev-sidecar）→ 直连 → 系统代理，失败自动换道并从断点续传。

**加速器证书的两个坑**（详见 `references/setup-notes.md`）：
1. 根证书常被装进「中间证书颁发机构」而不是「受信任的根证书颁发机构」，导致所有 https 报不安全；用 `certutil -user -f -addstore Root <ca.crt>` 修正。
2. 自签 CA 没有吊销列表，Windows 链校验报 `CRYPT_E_NO_REVOCATION_CHECK`（curl 35）；必须加 `--ssl-no-revoke`，**不要用 `-k`**（会把真证书校验也关掉）。脚本已内置该参数。

实测基线：加速器 505 KB/s，直连 0~350 KB/s，WorkBuddy 注入代理 0~452 KB/s 且会突然全断。8 线程分段并行反而只有合计 57 KB/s——线路对并发也限速，**不要迷信并发**。

## 六、常见坑

| 症状 | 原因 | 处置 |
|---|---|---|
| 字幕叠字、两行字撞在一起 | 素材片段本身带烧录字幕 | 换干净素材；不要用带字的宣传片反切 |
| 字幕方框/乱码 | 字体不含中文 | 用 `resource/fonts/STHeitiMedium.ttc`，或系统中文粗体 |
| `moviepy==2.2.1` 找不到 | 用了清华源 | 换阿里云源 |
| pip 长时间下载不动 | 大 wheel 走弱线路 | 不要并发多个大下载，串行 + 断点续传 |
| `No such file or directory` 指向中文路径 | Git Bash 偶发路径抖动 | 重跑一次即可，别急着改路径 |

## 边界

不承诺播放量或收益；生成时长、画质由素材和文案决定。不把 API key 写进技能目录、日志或聊天。不擅自修改系统代理全局设置；加速器用完即关，恢复原环境。

详细排障见 `references/setup-notes.md`。
