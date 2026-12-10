# -*- coding: utf-8 -*-
"""Pre-flight check of a book JSON's quotes against the source texts.

`build_notes.py` already gates quotes at build time, but it builds one book at a time
and does not tell you *what* to change. This checker runs over one or more book JSON
files without writing anything, and for each failing quote prints the closest real
sentence so you can fix the quote in place. Use it when drafting a batch, before the
build, to avoid a long build-then-fail loop.

Usage:
    python check_quotes.py books_i.json [books_j.json ...] --src "D:/.../世界名著英文版"

Exit 0 when every quote matches; exit 1 if any is missing (prints the count).
"""
import argparse
import difflib
import io
import json
import os
import re
import sys


def norm(s):
    s = s.replace("_", "").replace("*", "")
    s = s.replace("\u2014", "--").replace("\u2013", "--")
    s = re.sub(r"\s*--\s*", "-", s)
    s = re.sub(r"[\"'`\u2018\u2019\u201a\u201b\u201c\u201d\u201e]", "", s)
    s = re.sub(r"[,.!?;:]", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip().lower()


def load(path):
    t = io.open(path, encoding="utf-8", errors="replace").read()
    s, e = t.find("*** START OF"), t.find("*** END OF")
    return t[s:e] if s > 0 and e > 0 else t


def sentences(text):
    text = re.sub(r"\s+", " ", text)
    parts = re.split(r"(?<=[.!?])\s+(?=[\"'A-Z])", text)
    return [p.strip() for p in parts if 40 <= len(p.strip()) <= 300]


def main():
    ap = argparse.ArgumentParser(description="Check a book JSON's quotes against source texts.")
    ap.add_argument("jsons", nargs="+", help="book JSON files")
    ap.add_argument("--src", required=True, help="folder containing the source .txt files")
    ap.add_argument("--quiet", action="store_true", help="only print failing books")
    args = ap.parse_args()

    books = []
    for jf in args.jsons:
        books.extend(json.load(io.open(jf, encoding="utf-8"))["books"])

    bad = 0
    cache = {}
    for b in books:
        path = os.path.join(args.src, b["file"])
        if path not in cache:
            text = load(path)
            cache[path] = (norm(text), sentences(text))
        body, sents = cache[path]
        nsents = [norm(s) for s in sents]
        title = b["title"]
        fails = []
        for i, (q, loc, _note) in enumerate(b["quotes"], 1):
            if norm(q) in body:
                continue
            best, score = "", 0.0
            nq = norm(q)
            for s, ns in zip(sents, nsents):
                r = difflib.SequenceMatcher(None, nq, ns).ratio()
                if r > score:
                    score, best = r, s
            fails.append((i, loc, q, score, best))
            bad += 1
        if fails:
            print(f"### {title}  ({len(fails)} fail)")
            for i, loc, q, score, best in fails:
                print(f"  {i:>2} MISS {loc}: {q[:70]}")
                print(f"       closest ({score:.2f}): {best[:150]}")
        elif not args.quiet:
            print(f"### {title}  ok ({len(b['quotes'])} quotes)")

    print(f"\nmissing: {bad}")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
