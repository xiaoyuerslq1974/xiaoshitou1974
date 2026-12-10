#!/usr/bin/env bash
# ghdl.sh —— GitHub 稳健下载器（Release 资产 / 源码包 / 大文件）
#
# 用法:
#   bash scripts/ghdl.sh <URL> <输出文件> [期望字节数]
#   bash scripts/ghdl.sh --probe            # 只探测各通道当前速度，不下载
#
# 设计: 按「本地加速器 → 直连 → 系统代理」顺序切换通道，
#       每次失败都 -C - 断点续传，绝不从头再来。
# 为什么需要: GitHub 的 release 资产走 objects.githubusercontent.com，
#       经错误的代理会返回 0 字节或 CONNECT 502，直连也时通时断。
set -u

ACCEL="${GHDL_ACCEL:-http://127.0.0.1:31181}"   # dev-sidecar 默认端口
PROBE_URL="https://github.com/docmirror/dev-sidecar/releases/download/v2.3.5/DevSidecar-2.3.5-windows-x86_64.exe"

fetch() {   # $1=通道(0加速器/1直连/2系统代理) $2=url $3=输出
  case "$1" in
    0) curl -sL --ssl-no-revoke --proxy "$ACCEL" --connect-timeout 15 --max-time 900 -C - -o "$3" "$2" ;;
    1) curl -sL --ssl-no-revoke --noproxy '*'    --connect-timeout 15 --max-time 900 -C - -o "$3" "$2" ;;
    2) curl -sL --ssl-no-revoke                   --connect-timeout 15 --max-time 900 -C - -o "$3" "$2" ;;
  esac
}

probe() {
  printf '%-14s %s\n' "通道" "10 秒实测"
  for ch in 0 1 2; do
    case "$ch" in 0) n="加速器:31181" ;; 1) n="直连" ;; 2) n="系统代理" ;; esac
    args=()
    [ "$ch" = 0 ] && args=(--proxy "$ACCEL")
    [ "$ch" = 1 ] && args=(--noproxy '*')
    sp=$(curl -sL --ssl-no-revoke "${args[@]}" --max-time 10 -o /dev/null \
              -w '%{speed_download}' "$PROBE_URL" 2>/dev/null)
    [ -z "$sp" ] && sp=0
    printf '%-14s %s KB/s\n' "$n" "$((sp / 1024))"
  done
}

if [ "${1:-}" = "--probe" ]; then probe; exit 0; fi
if [ $# -lt 2 ]; then
  echo "用法: bash $0 <URL> <输出文件> [期望字节数]"
  echo "      bash $0 --probe"
  exit 2
fi

URL="$1"; OUT="$2"; TOT="${3:-0}"
size() { if [ -f "$OUT" ]; then wc -c < "$OUT" | tr -d ' '; else echo 0; fi; }

for round in 1 2 3 4 5 6 7 8; do
  cur=$(size)
  if [ "$TOT" -gt 0 ] && [ "$cur" -ge "$TOT" ]; then break; fi
  ok=0
  for ch in 0 1 2; do
    fetch $ch "$URL" "$OUT" 2>/dev/null; rc=$?
    cur=$(size)
    if [ "$TOT" -gt 0 ] && [ "$cur" -ge "$TOT" ]; then ok=1; echo "通道${ch} 完成" >&2; break; fi
    if [ "$TOT" -eq 0 ] && [ "$rc" -eq 0 ] && [ "$cur" -gt 0 ]; then ok=1; echo "通道${ch} 完成" >&2; break; fi
    echo "第${round}轮 通道${ch} 失败 rc=${rc} 已下 ${cur} 字节，换道" >&2
  done
  [ "$ok" -eq 1 ] && break
  sleep 3
done

final=$(size)
printf '结果: %s 字节 / 期望 %s 字节\n' "$final" "$TOT"
if [ "$TOT" -gt 0 ] && [ "$final" -lt "$TOT" ]; then echo "未下完，重跑本命令即可续传" >&2; exit 1; fi
