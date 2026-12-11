#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从压缩包/电子书格式中提取可补全的正文文本。

支持：
  - zip  : Python zipfile；自动处理 GBK 文件名（cp437->gbk 还原）
  - rar  : 调用系统 bsdtar（Windows 自带 C:/Windows/System32/tar.exe，支持 RAR5）
  - mobi : 调用 mobi 库（pip install mobi）转成 epub 后提取 HTML 正文
  - epub : zipfile 读 OEBPS 下的 html/xhtml，剥标签取正文

用法:
    # 列出包内文件（找目标书/分章）
    python extract_text.py list 世界名著.rar
    python extract_text.py list 世界名著.zip --grep 悲惨世界

    # 提取包内指定条目到目录
    python extract_text.py archive 世界名著.rar --out _extract --include "瓦尔登湖"

    # mobi/epub -> txt
    python extract_text.py ebook 世界是平的.mobi -o 世界是平的.txt

环境提示：
  - rar 解压不依赖 WinRAR：Windows 10+ 自带 bsdtar，路径见 BSdtar 常量
  - 中文 zip 文件名常为 GBK：脚本自动 cp437->gbk 还原
  - 提取后务必用 audit_library.py 复核正文完整性
"""
from __future__ import annotations

import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import zipfile

BSDTAR_WIN = r"C:/Windows/System32/tar.exe"


def find_bsdtar() -> str:
    if os.path.isfile(BSDTAR_WIN):
        return BSDTAR_WIN
    for name in ("tar", "bsdtar"):
        p = shutil.which(name)
        if p:
            return p
    raise RuntimeError("未找到 bsdtar/tar；Windows 10+ 应在 System32 下")


def zip_fixname(name: str, flag_bits: int) -> str:
    if flag_bits & 0x800:
        return name
    for enc in ("gbk", "utf-8"):
        try:
            return name.encode("cp437").decode(enc)
        except Exception:
            pass
    return name


def cmd_list(args):
    path = args.file
    low = path.lower()
    entries: list[str] = []
    if low.endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            entries = [zip_fixname(i.filename, i.flag_bits) for i in z.infolist()]
    elif low.endswith(".rar"):
        r = subprocess.run([find_bsdtar(), "-tf", path], capture_output=True)
        out = (r.stdout + r.stderr).decode("utf-8", errors="replace")
        entries = [l for l in out.splitlines() if l.strip()]
    else:
        print("list 仅支持 zip/rar", file=sys.stderr)
        return 2
    if args.grep:
        entries = [e for e in entries if args.grep in e]
    print(f"条目数: {len(entries)}")
    for e in entries[: args.limit]:
        print("  ", e)
    if len(entries) > args.limit:
        print(f"  ... 还有 {len(entries) - args.limit} 条")
    return 0


def cmd_archive(args):
    path = args.file
    out = args.out
    os.makedirs(out, exist_ok=True)
    low = path.lower()
    if low.endswith(".zip"):
        n = 0
        with zipfile.ZipFile(path) as z:
            for info in z.infolist():
                real = zip_fixname(info.filename, info.flag_bits).replace("\\", "/").strip("/")
                if args.include and args.include not in real:
                    continue
                if info.is_dir():
                    continue
                target = os.path.join(out, real)
                os.makedirs(os.path.dirname(target) or out, exist_ok=True)
                # 先读后写，避免自覆盖
                data = z.read(info.filename)
                with open(target, "wb") as f:
                    f.write(data)
                n += 1
        print(f"zip 提取 {n} 个文件 -> {out}")
    elif low.endswith(".rar"):
        # bsdtar 支持按路径模式提取多个条目
        tar = find_bsdtar()
        patterns = [args.include] if args.include else []
        cmd = [tar, "-xf", path, "-C", out] + patterns
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            print("bsdtar 报错:", (r.stderr or "")[:300], file=sys.stderr)
            return 1
        cnt = sum(1 for _dp, _dn, fn in os.walk(out) for _ in fn)
        print(f"rar 提取完成，{cnt} 个文件 -> {out}")
    else:
        print("archive 仅支持 zip/rar", file=sys.stderr)
        return 2
    return 0


def strip_html(raw: str) -> str:
    t = re.sub(r"<script.*?</script>", "", raw, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", "", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", "\n", t)
    t = html.unescape(t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t.strip()


def cmd_ebook(args):
    path = args.file
    low = path.lower()
    epub = None
    tmpdir = None
    if low.endswith(".mobi"):
        try:
            import mobi
        except ImportError:
            print("需要 mobi 库：python -m pip install mobi", file=sys.stderr)
            return 2
        tmpdir, epub = mobi.extract(path)
        print(f"mobi -> epub: {epub}")
    elif low.endswith(".epub"):
        epub = path
    else:
        print("ebook 仅支持 mobi/epub", file=sys.stderr)
        return 2

    texts: list[str] = []
    with zipfile.ZipFile(epub) as z:
        names = [n for n in z.namelist() if n.lower().endswith((".html", ".xhtml", ".htm"))]
        # 按文件名排序，保证章节顺序
        for n in sorted(names):
            raw = z.read(n).decode("utf-8", errors="ignore")
            t = strip_html(raw)
            if len(t) > 200:
                texts.append(t)
    full = "\n".join(texts)
    out = args.output or (os.path.splitext(path)[0] + ".txt")
    with open(out, "w", encoding="utf-8") as f:
        f.write(full)
    print(f"提取正文 {len(full):,} 字 -> {out}")
    print("结尾:", repr(full[-120:]))
    # 清理 mobi 临时目录
    if tmpdir and os.path.isdir(tmpdir) and not args.keep_tmp:
        shutil.rmtree(tmpdir, ignore_errors=True)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="从压缩包/电子书提取正文")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="列出包内条目")
    p_list.add_argument("file")
    p_list.add_argument("--grep", default="", help="只显示含此串的条目")
    p_list.add_argument("--limit", type=int, default=40)
    p_list.set_defaults(func=cmd_list)

    p_arc = sub.add_parser("archive", help="从 zip/rar 提取条目到目录")
    p_arc.add_argument("file")
    p_arc.add_argument("--out", required=True)
    p_arc.add_argument("--include", default="", help="只提取路径含此串的条目")
    p_arc.set_defaults(func=cmd_archive)

    p_eb = sub.add_parser("ebook", help="mobi/epub 转 txt")
    p_eb.add_argument("file")
    p_eb.add_argument("-o", "--output")
    p_eb.add_argument("--keep-tmp", action="store_true")
    p_eb.set_defaults(func=cmd_ebook)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
