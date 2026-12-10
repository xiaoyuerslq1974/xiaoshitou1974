# Changelog

## v1.1.0 — 2026-12-11

本地 Ollama 全链路跑通，从「待办」变为「已验证」：

- 发现本机已有 `deepseek-r1:7b_m`（4.7GB，在 `D:/DeepSeekNative/llm_models`），无需再拉 qwen2.5:1.5b，省 1 小时以上
- 记录 0.40.21 安装器在无头会话静默安装必失败、必须真实桌面手动安装的坑
- `config.toml` 接入方式：`llm_provider="ollama"` + `ollama_model_name` 与 `ollama list` 名字一致 + base_url 留空
- 用 `--video-subject` 让本地模型写文案，1 分 24 秒出片，字幕渲染正常
- 补充 ffmpeg `gradients` 生成无字幕干净素材的做法，解决新旧字幕重叠

## v1.0.0 — 2026-12-10

首次固化。把本机从零到出片的完整路径收进技能：

- `scripts/ghdl.sh`：三通道自动换道 + 断点续传下载器，内置 `--ssl-no-revoke`
- `scripts/make_clips.py`：从已有视频切本地素材片段
- `scripts/run_demo.sh`：无 key 跑通完整生成（现成文案 + 本地素材 + edge-tts）
- `scripts/check_output.py`：校验成片并抽帧检查字幕渲染
- `SKILL.md`：环境搭建、无 key 跑通、Ollama / 在线 key、素材库、网络与排障
- `references/setup-notes.md`：本机实测数据、证书解法、Ollama 待办

记录的关键事实：清华 pip 源不可用（换阿里云）；`--video-script` 可跳过大模型；本机 40 秒出片；加速器证书装在中间机构会导致 https 全站警告；自签 CA 需 `--ssl-no-revoke`；8 线程并行比单线程慢。
