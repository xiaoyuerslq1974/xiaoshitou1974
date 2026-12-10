# -*- coding: utf-8 -*-
"""Build Plain Edition English reading notes: per-book JSON -> md -> html -> pdf.

Quote gating: every [Original] line is checked, after normalization, against the
source text. A book with any failing quote is reported and skipped; other books
still build.

Usage:
    python build_notes.py books_a.json [books_b.json ...] \
        --src "D:/.../世界名著英文版" --out "D:/.../读书笔记英文版" \
        [--dry-run] [--no-pdf] [--browser "C:/.../msedge.exe"]

Notes:
- --dry-run  : check quotes + word count only, write nothing.
- --no-pdf   : skip the headless-browser PDF step (fast text pass).
- Paths can also come from env vars BOOK_SRC / BOOK_OUT.
"""
import argparse
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_HTML = HERE / "md_to_html.py"
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/usr/bin/google-chrome",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


# ---------------------------------------------------------------- text helpers

def load_text(path, trim=True):
    """Read a Gutenberg-style plain text, trimming the license boilerplate."""
    t = io.open(path, encoding="utf-8", errors="replace").read()
    if not trim:
        return t
    s = t.find("*** START OF")
    e = t.find("*** END OF")
    return t[s:e] if s > 0 and e > 0 else t


def norm(s):
    """Normalization used for verbatim comparison (quote side and source side).

    Handles the differences Gutenberg / typographic editions throw up:
    italics markup, em/en dashes, curly quotes, punctuation, line wrapping, case.
    It never repairs wording — word order must still match.
    """
    s = s.replace("_", "").replace("*", "")
    s = s.replace("\u2014", "--").replace("\u2013", "--")
    s = re.sub(r"\s*--\s*", "-", s)
    s = re.sub(r"[\"'`\u2018\u2019\u201a\u201b\u201c\u201d\u201e]", "", s)
    s = re.sub(r"[,.!?;:]", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip().lower()


def count_words(md):
    return len(re.sub(r"[|#*>-]", " ", md).split())


# ---------------------------------------------------------------- md renderer

def build_md(d):
    L = []
    A = L.append
    A(f"# {d['title']}")
    A("")
    A(f"**{d['cn']} · Plain Edition Reading Notes**")
    A("")
    A(f"> Author: {d['author']}  ")
    A(f"> First published: {d['year']}  ")
    A(f"> Reading level: {d['difficulty']}  ")
    A(f"> Text used: {d['text_used']}")
    A("")
    A("## The Book in One Paragraph")
    A("")
    for p in d["one_para"]:
        A(p); A("")
    A("## Author and Context")
    A("")
    for p in d["author_ctx"]:
        A(p); A("")
    A("## Five-Minute Read")
    A("")
    for i, (head, text) in enumerate(d["chain"], 1):
        A(f"{i}. **{head}** {text}")
    A("")
    A("## Core Concepts Dictionary")
    A("")
    A("| Term | What it means in plain English |")
    A("|---|---|")
    for term, mean in d["concepts"]:
        A(f"| **{term}** | {mean} |")
    A("")
    A("## Chapter Map")
    A("")
    A("| Ch. | What happens | Tag | Why it matters |")
    A("|---|---|---|---|")
    for row in d["chapters"]:
        A("| " + " | ".join(row) + " |")
    A("")
    A(f"## {d['quote_head']}")
    A("")
    for i, (q, loc, comment) in enumerate(d["quotes"], 1):
        A(f'{i}. [Original] "{q}" *({loc})* \u2014 {comment}')
    A("")
    A("## What the Book Gets Right / Where to Push Back")
    A("")
    A("**What it gets right**")
    A("")
    for x in d["right"]:
        A(f"- {x}")
    A("")
    A("**Where to push back**")
    A("")
    for x in d["push"]:
        A(f"- {x}")
    A("")
    A("## When a Classic Meets Today")
    A("")
    for p in d["today"]:
        A(p); A("")
    A("## After Reading")
    A("")
    for i, q in enumerate(d["questions"], 1):
        A(f"{i}. {q}")
    A("")
    A("## How to Read This Book")
    A("")
    for x in d["howto"]:
        A(f"- {x}")
    A("")
    return "\n".join(L)


def check_quotes(md, body):
    nb = norm(body)
    return [(q, loc) for q, loc in
            re.findall(r'\[Original\]\s+"(.+?)"\s+\*?\((.+?)\)\*?', md)
            if norm(q) not in nb]


# ---------------------------------------------------------------- output steps

def pick_browser(explicit=None):
    if explicit:
        return explicit
    for b in BROWSERS:
        if os.path.exists(b):
            return b
    return None


def to_html(md_path, html_path, title):
    subprocess.run([sys.executable, str(DEFAULT_HTML), str(md_path), str(html_path),
                    "--title", title], check=True)


def to_pdf(browser, html_path, pdf_path):
    subprocess.run([browser, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf_path}", Path(html_path).resolve().as_uri()],
                   capture_output=True, timeout=300)
    try:
        import pypdfium2 as P
        return len(P.PdfDocument(str(pdf_path)))
    except Exception:
        return 0


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("books", nargs="+", help="one or more books*.json files")
    ap.add_argument("--src", default=os.environ.get("BOOK_SRC", ""), help="folder holding the source .txt files")
    ap.add_argument("--out", default=os.environ.get("BOOK_OUT", ""), help="output folder for md/html/pdf")
    ap.add_argument("--dry-run", action="store_true", help="check only, write nothing")
    ap.add_argument("--no-pdf", action="store_true", help="skip PDF generation")
    ap.add_argument("--browser", default=None, help="path to a Chrome/Edge binary")
    args = ap.parse_args()

    src = Path(args.src) if args.src else None
    out = Path(args.out) if args.out else None
    if not args.dry_run and not out:
        sys.exit("--out (or BOOK_OUT) is required unless --dry-run is used")
    if out and not args.dry_run:
        out.mkdir(parents=True, exist_ok=True)

    books = []
    for fp in args.books:
        books += json.loads(Path(fp).read_text(encoding="utf-8"))["books"]

    browser = None if args.no_pdf or args.dry_run else pick_browser(args.browser)
    if not args.dry_run and not args.no_pdf and not browser:
        sys.exit("no Chrome/Edge binary found; pass --browser or use --no-pdf")

    ok = True
    for d in books:
        md = build_md(d)
        if src:
            body = load_text(src / d["file"])
            bad = check_quotes(md, body)
        else:
            bad = []
        wc = count_words(md)
        if bad:
            ok = False
            print(f"[QUOTE FAIL] {d['title']} ({len(bad)})")
            for q, loc in bad:
                print(f"   {loc} :: {q[:100]}")
            continue
        if args.dry_run:
            print(f"[DRY OK] {d['title']:<42} {wc:>5} words | {len(d['quotes'])} quotes")
            continue

        stem = d["stem"]
        mdp = out / f"{stem}.md"
        mdp.write_text(md, encoding="utf-8")
        htmlp = out / f"{stem}.html"
        to_html(mdp, htmlp, f"{d['title']} \u00b7 Plain Edition")
        if args.no_pdf:
            print(f"[OK] {d['title']:<42} {wc:>5} words | md+html")
        else:
            pages = to_pdf(browser, htmlp, out / f"{stem}.pdf")
            print(f"[OK] {d['title']:<42} {wc:>5} words | md {len(md):>6} chars | pdf {pages} pages")

    print("\nALL PASS" if ok else "\nHAS FAILURES")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
