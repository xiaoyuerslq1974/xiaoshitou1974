#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量体检文本资料库，输出可疑文件清单。

检测维度：编码、正文长度、结尾完结标记、断尾虚词、乱码比例、逐行解码失败。
只读脚本，绝不修改被体检的文件。

用法:
    python audit_library.py <目录> [--min-kb 60] [--json 报告.json] [--md 报告.md]
    python audit_library.py <目录> --ext txt --quiet

退出码: 0 正常完成；2 参数/目录错误。
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from datetime import datetime

# 结尾"看着像完结"的标记
END_MARKS = ["全文完", "（全文完）", "(全文完)", "完结", "全书完",
             "（完）", "(完)", "——完", "全文结束", "THE END", "end"]
# 结尾"未完待续"标记
CONT_MARKS = ["未完待续", "未完", "待续", "to be continued", "（未完）", "(未完)", "下接"]
# 悬空的断尾虚词（结尾落在这种词上，多半被截断）—— 只能是结尾单字/词
DANGLING = set("的了是在和与有我他她它不就也都而被把从对向到说一个着过吗呢将使让给为以及或但却又再还只才已很更最这那其之则若如于以")
# 合法句末标点
SENT_END = set("。！？!?…\"'”’』」）)】》〉…~～")

# UI/水印噪音关键词（用于判断正文是否被污染）
NOISE = ["3G小说网", "电子书交流群", "北极星书库", "ebook007", "本书来自", "更多更新"]


def decode_raw(raw: bytes):
    """返回 (文本, 编码名, 是否容错)。依次严格解码，最后容错兜底。"""
    for enc in ("utf-8-sig", "utf-8", "gb18030", "big5", "utf-16"):
        try:
            return raw.decode(enc), enc, False
        except Exception:
            pass
    return raw.decode("gb18030", errors="replace"), "gb18030+replace", True


def check_file(path: str, min_bytes: int) -> dict:
    size = os.path.getsize(path)
    raw = open(path, "rb").read()
    text, enc, replaced = decode_raw(raw)
    body = text.strip()
    n = len(body)

    reasons: list[str] = []
    if n == 0:
        reasons.append("空文件")

    nrep = text.count("\ufffd")
    pua = sum(1 for c in text if "\ue000" <= c <= "\uf8ff")
    if nrep > 50:
        reasons.append(f"乱码替换符{nrep}处")
    if pua > 50:
        reasons.append(f"PUA私用区字符{pua}个")

    if 0 < n < min_bytes:
        if n < 15000:
            reasons.append(f"很短({n // 1000}K字)")
        else:
            reasons.append(f"偏短({n // 1000}K字)")

    tail = ""
    if body:
        tail = body[-300:]
        clean_tail = re.sub(r"(本书来自|更多更新|3G小说网|电子书交流群).*", "", tail, flags=re.S).strip()
        clean_tail = clean_tail.replace("\ufffd", "").strip()
        last = clean_tail[-1:] if clean_tail else ""

        if any(m in tail for m in CONT_MARKS):
            reasons.append("未完待续")
        has_end = any(m in tail for m in END_MARKS)
        if not has_end:
            if last and last in DANGLING:
                reasons.append(f"断尾虚词[{last}]")
            elif last and last.isalnum() and last.isascii():
                reasons.append(f"断尾孤字符[{last}]")

    # 逐行严格解码失败数（GBK 错位特征：大量行需 skip 才能解）
    line_fail = 0
    line_total = 0
    if enc.startswith("gb") or replaced:
        for ln in raw.split(b"\n"):
            if not ln.strip():
                continue
            line_total += 1
            try:
                ln.decode("gb18030")
            except Exception:
                line_fail += 1
        if line_total and line_fail / line_total > 0.05:
            reasons.append(f"行级解码失败{line_fail}/{line_total}(疑编码错位)")

    noise_hits = [k for k in NOISE if k in text]

    status = "OK" if not reasons else "SUSPECT"
    return {
        "path": path,
        "name": os.path.basename(path),
        "size": size,
        "chars": n,
        "encoding": enc,
        "replaced": replaced,
        "end_mark": any(m in tail for m in END_MARKS),
        "cont_mark": any(m in tail for m in CONT_MARKS),
        "noise": noise_hits,
        "reasons": reasons,
        "status": status,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="批量体检文本资料库")
    ap.add_argument("directory", help="待体检目录")
    ap.add_argument("--ext", default="txt", help="文件扩展名，逗号分隔（默认 txt）")
    ap.add_argument("--min-kb", type=int, default=60, help="偏短阈值(K字)，默认60")
    ap.add_argument("--json", dest="json_out", help="写出 JSON 报告")
    ap.add_argument("--md", dest="md_out", help="写出 Markdown 报告")
    ap.add_argument("--quiet", action="store_true", help="不在终端打印逐条明细")
    args = ap.parse_args()

    root = args.directory
    if not os.path.isdir(root):
        print(f"错误：目录不存在 {root}", file=sys.stderr)
        return 2

    exts = {e.strip().lower().lstrip(".") for e in args.ext.split(",")}
    files: list[str] = []
    for dp, _dn, fn in os.walk(root):
        for f in fn:
            if os.path.splitext(f)[1].lower().lstrip(".") in exts:
                files.append(os.path.join(dp, f))
    files.sort()

    min_bytes = args.min_kb * 1000
    results = [check_file(p, min_bytes) for p in files]
    suspects = [r for r in results if r["status"] == "SUSPECT"]

    if not args.quiet:
        print(f"体检 {len(results)} 个文件，可疑 {len(suspects)} 个\n")
        for r in suspects:
            print(f"  [{r['chars']:>9,}] {r['name']}  <-- {'; '.join(r['reasons'])}")

    enc_stat: dict[str, int] = {}
    for r in results:
        enc_stat[r["encoding"]] = enc_stat.get(r["encoding"], 0) + 1

    summary = {
        "checked_at": datetime.now().isoformat(timespec="seconds"),
        "directory": os.path.abspath(root),
        "total": len(results),
        "suspect": len(suspects),
        "encoding_distribution": enc_stat,
        "suspects": suspects,
    }

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        print(f"JSON 报告 -> {args.json_out}")
    if args.md_out:
        lines = [
            f"# 资料库体检报告",
            "",
            f"- 时间：{summary['checked_at']}",
            f"- 目录：`{summary['directory']}`",
            f"- 文件总数：**{len(results)}**，可疑：**{len(suspects)}**",
            f"- 编码分布：{', '.join(f'{k} {v}' for k, v in enc_stat.items())}",
            "",
            "| 文件 | 字数 | 编码 | 问题 |",
            "|---|---:|---|---|",
        ]
        for r in suspects:
            lines.append(f"| {r['name']} | {r['chars']:,} | {r['encoding']} | {'; '.join(r['reasons'])} |")
        with open(args.md_out, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"Markdown 报告 -> {args.md_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
