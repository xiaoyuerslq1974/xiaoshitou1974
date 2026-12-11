#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""修复 GBK 文件"逐行丢失首字节"型编码错位。

症状：文件后段大量行无法用 gbk/gb18030 严格解码，但跳过开头 1~3 个字节后
      即可解出通顺中文（典型成因：流式传输/抓取时每行首字节被吞）。

算法：按行独立处理（错位不跨行传播）——
  1. 原样可严格解码且无替换符 -> 保留
  2. 依次尝试丢弃开头 1/2/3 字节后严格解码且无替换符 -> 采用
  3. 仍失败 -> 容错解码 + 去掉 PUA 私用区字符，标注为不可完全修复
处理前自动备份原件；处理后做关键词覆盖验证。

用法:
    python fix_gbk_shift.py <损坏文件> [-o 输出文件] [--keywords 冉阿让,马吕斯]
    python fix_gbk_shift.py <文件> --dry-run          # 只诊断不写入
    python fix_gbk_shift.py <文件> --inplace          # 备份后原地覆盖

注意：只适用于"丢首字节"型错位。若诊断显示 skip 命中率低（<50%），
      说明是别的损坏类型（如整段错码/截断），应改用其它补全策略。
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from datetime import datetime


def try_decode(line: bytes):
    """返回 (skip字节数, 文本)；都不行返回 (None, None)。"""
    for skip in range(0, 4):
        try:
            s = line[skip:].decode("gb18030")
            if "\ufffd" not in s:
                return skip, s
        except Exception:
            pass
    return None, None


def diagnose(raw: bytes):
    lines = raw.split(b"\n")
    stat = {"normal": 0, "skip1": 0, "skip2": 0, "skip3": 0, "unfixed": 0}
    for ln in lines:
        skip, _ = try_decode(ln)
        key = "normal" if skip == 0 else (f"skip{skip}" if skip else "unfixed")
        stat[key] += 1
    return lines, stat


def repair(raw: bytes):
    lines, stat = diagnose(raw)
    out: list[str] = []
    unfixed_preview: list[str] = []
    for ln in lines:
        skip, s = try_decode(ln)
        if s is not None:
            out.append(s)
        else:
            # 容错：忽略非法字节，再去 PUA
            s = ln.decode("gb18030", errors="ignore")
            s = re.sub(r"[\ue000-\uf8ff]", "", s)
            out.append(s)
            if len(unfixed_preview) < 5:
                unfixed_preview.append(s[:50])
    return "\n".join(out), stat, unfixed_preview


def main() -> int:
    ap = argparse.ArgumentParser(description="修复 GBK 逐行丢首字节错位")
    ap.add_argument("file", help="损坏的文件")
    ap.add_argument("-o", "--output", help="输出文件（默认 <原名>.fixed）")
    ap.add_argument("--inplace", action="store_true", help="备份后原地覆盖")
    ap.add_argument("--keywords", default="", help="验证关键词，逗号分隔（命中数打印出来）")
    ap.add_argument("--dry-run", action="store_true", help="只诊断不写入")
    args = ap.parse_args()

    path = args.file
    if not os.path.isfile(path):
        print(f"错误：文件不存在 {path}", file=sys.stderr)
        return 2
    raw = open(path, "rb").read()

    if args.dry_run:
        _lines, stat = diagnose(raw)
        total = sum(stat.values())
        recoverable = stat["normal"] + stat["skip1"] + stat["skip2"] + stat["skip3"]
        print(f"诊断：共 {total} 行")
        for k, v in stat.items():
            print(f"  {k:10s}: {v}")
        print(f"可自动修复: {recoverable}/{total} ({100 * recoverable / total:.1f}%)")
        if recoverable / total < 0.5:
            print("⚠ 可修复率偏低，非典型丢首字节错位，建议改用补全策略（见 references/workflow.md）")
        return 0

    fixed, stat, unfixed_preview = repair(raw)
    total = sum(stat.values())
    recoverable = stat["normal"] + stat["skip1"] + stat["skip2"] + stat["skip3"]

    # 备份原件
    if args.inplace:
        backup = path + ".原始损坏"
        if not os.path.exists(backup):
            shutil.copy2(path, backup)
            print(f"已备份原件 -> {backup}")
        output = path
    else:
        output = args.output or (path + ".fixed")
    if output != path and os.path.exists(output):
        print(f"⚠ 输出文件已存在，将覆盖: {output}")

    with open(output, "w", encoding="utf-8") as f:
        f.write(fixed)

    print(f"修复完成 -> {output}")
    print(f"  统计: {stat}")
    print(f"  可修复率: {100 * recoverable / total:.1f}%")
    print(f"  输出字符数: {len(fixed):,}")

    if args.keywords:
        print("关键词覆盖:")
        for kw in [k.strip() for k in args.keywords.split(",") if k.strip()]:
            print(f"  {kw}: {fixed.count(kw)}")

    if unfixed_preview:
        print("不可完全修复行示例（容错处理后）:")
        for s in unfixed_preview:
            print(f"  {s!r}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
