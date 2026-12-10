#!/usr/bin/env bash
# 无 key 跑通一次完整生成：现成文案 + 本地素材 + edge-tts
# 用法: bash run_demo.sh "<文案>" "clip0.mp4,clip1.mp4" [素材目录]
# 环境变量 MPT_DIR 可覆盖项目根目录
set -euo pipefail

MPT="${MPT_DIR:-D:/利奇和小石头文学创作/视频工具/MoneyPrinterTurbo}"
SCRIPT_TEXT="${1:?用法: run_demo.sh '<文案>' '<素材列表>' [素材目录]}"
MATERIALS="${2:?请给出逗号分隔的素材文件名}"
MAT_DIR="${3:-$MPT/storage/local_videos}"

cd "$MPT"
full=""
IFS=',' read -ra arr <<< "$MATERIALS"
for m in "${arr[@]}"; do
  m=$(echo "$m" | sed 's/^ *//;s/ *$//')
  case "$m" in
    /*|[A-Za-z]:/*) p="$m" ;;
    *) p="$MAT_DIR/$m" ;;
  esac
  [ -f "$p" ] || { echo "素材不存在: $p" >&2; exit 1; }
  [ -n "$full" ] && full="$full,"
  full="$full$p"
done

"$MPT/.venv/Scripts/python.exe" cli.py \
  --video-script "$SCRIPT_TEXT" \
  --video-terms "书籍,阅读,笔记" \
  --video-source local \
  --video-materials "$full" \
  --video-language zh-CN \
  --video-aspect 9:16 \
  --video-clip-duration 3 \
  --video-concat-mode sequential \
  --stop-at video
