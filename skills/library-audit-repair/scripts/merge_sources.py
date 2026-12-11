#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把多个来源的文本清洗、按段落去重、按时间线合并成"最全网络版"。

适用于：全网无完整电子版、只有多段公开连载/节选，需要拼成连贯版本的场景。

处理步骤：
  1. 读取每个来源，剥离 UI 噪音行（可自定义噪音词）
  2. 段落级清洗：合并软换行、去多余空白
  3. 按段落前 N 字符做 key 去重（保序，避免重复段落）
  4. 可选：按 --order 指定来源顺序（默认按文件参数顺序）
  5. 加书名头 + 整理说明 + "全文完"，写出 UTF-8

用法:
    python merge_sources.py -o 输出.txt --title 书名 --author 作者 \
        --note "整理说明..." 来源1.txt 来源2.txt 来源3.txt
    python merge_sources.py -o out.txt --noise-file noise.txt --dedup-len 60 a.txt b.txt

注意：合并版篇幅可能小于纸质原书，务必在 --note 里如实说明来源与局限。
"""
from __future__ import annotations

import argparse
import os
import sys

DEFAULT_NOISE = [
    "加好友", "发纸条", "写留言", "加关注", "赠金笔", "新浪BLOG", "Copyright",
    "新浪公司", "About Sina", "阅读(", "评论(", "分享到", "上一篇", "下一篇",
    "返回", "新浪简介", "3G小说网", "电子书交流群", "北极星书库", "ebook007",
    "本篇阅读内容摘自", "登录", "注册", "广告",
]


def clean_source(path: str, noise: list[str]) -> list[str]:
    raw = open(path, "rb").read()
    text = None
    for enc in ("utf-8-sig", "utf-8", "gb18030", "big5"):
        try:
            text = raw.decode(enc)
            break
        except Exception:
            pass
    if text is None:
        text = raw.decode("utf-8", errors="replace")

    paras: list[str] = []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        if any(k in line for k in noise):
            continue
        paras.append(line)
    return paras


def dedup(paras: list[str], key_len: int) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for p in paras:
        key = p[:key_len]
        if key in seen:
            continue
        seen.add(key)
        out.append(p)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="多来源文本去重合并成最全网络版")
    ap.add_argument("sources", nargs="+", help="来源文本文件（按顺序合并）")
    ap.add_argument("-o", "--output", required=True, help="输出文件")
    ap.add_argument("--title", default="", help="书名（写入文件头）")
    ap.add_argument("--author", default="", help="作者/译者（写入文件头）")
    ap.add_argument("--note", default="", help="整理说明（如实标注来源与局限）")
    ap.add_argument("--noise", default="", help="额外噪音词，逗号分隔")
    ap.add_argument("--noise-file", help="噪音词文件（每行一个）")
    ap.add_argument("--dedup-len", type=int, default=60, help="去重 key 长度（段落前 N 字符）")
    ap.add_argument("--no-header", action="store_true", help="不写书名头/说明/全文完")
    args = ap.parse_args()

    noise = list(DEFAULT_NOISE)
    if args.noise:
        noise += [x.strip() for x in args.noise.split(",") if x.strip()]
    if args.noise_file and os.path.isfile(args.noise_file):
        noise += [l.strip() for l in open(args.noise_file, encoding="utf-8") if l.strip()]

    all_paras: list[str] = []
    for src in args.sources:
        if not os.path.isfile(src):
            print(f"⚠ 来源不存在，跳过: {src}", file=sys.stderr)
            continue
        paras = clean_source(src, noise)
        print(f"  来源 {os.path.basename(src)}: {len(paras)} 段, {sum(len(p) for p in paras):,} 字")
        all_paras.extend(paras)

    merged = dedup(all_paras, args.dedup_len)
    body = "\n\n".join(merged)

    if args.no_header:
        final = body + "\n"
    else:
        header = ""
        if args.title:
            header += args.title + "\n"
        if args.author:
            header += args.author + "\n"
        if header:
            header += "\n"
        header += "─" * 24 + "\n"
        header += (args.note or "整理说明：本版本由多个公开来源按故事时间线去重合并，仅供个人阅读收藏。") + "\n"
        header += f"共约 {len(body)} 字，{len(merged)} 段。\n"
        header += "─" * 24 + "\n\n"
        final = header + body + "\n\n【全文完】\n"

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(final)

    print(f"\n合并完成 -> {args.output}")
    print(f"  去重后 {len(merged)} 段, {len(final):,} 字")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
