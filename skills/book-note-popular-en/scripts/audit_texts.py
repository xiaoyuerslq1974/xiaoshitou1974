# -*- coding: utf-8 -*-
"""Audit source texts for completeness before writing notes.

Reports, per file: word count, chapter-ish heading count, whether Gutenberg
markers are present, and the last 25 words (to spot a corrupt or truncated tail).
Designed to catch the two classic batch-killers: an abridged "reader's edition"
sold as the full book, and an omnibus volume that hides a chapter-count mismatch.

Usage:
    python audit_texts.py --src "D:/.../世界名著英文版" Book1.txt Book2.txt [...]
    python audit_texts.py --src "D:/.../世界名著英文版" --list files.tsv

--list expects one filename per line (blank lines and # comments ignored).
Exit 0 always; this is a report, not a gate. Read it before you write.
"""
import argparse
import io
import os
import re


def body_of(text):
    s, e = text.find("*** START OF"), text.find("*** END OF")
    return text[s:e] if s > 0 and e > 0 else text


def audit(path):
    text = io.open(path, encoding="utf-8", errors="replace").read()
    b = body_of(text)
    wc = len(b.split())
    ch_arabic = len(re.findall(r"(?mi)^\s*chapter\s+([ivxlcdm0-9]+)\b", b))
    ch_roman = len(re.findall(r"(?mi)^\s*(?:chapter\s+)?(?:book\s+)?[ivxlcdm]{1,6}\s*\.?\s*$", b))
    ch_digit = len(re.findall(r"(?mi)^\s*(?:chapter\s+)?\d{1,3}\s*\.?\s*$", b))
    chapters = max(ch_arabic, ch_roman, ch_digit)
    gutenberg = "G" if "gutenberg" in text.lower() else "-"
    tail = " ".join(b.split()[-25:])[-160:]
    return {
        "file": os.path.basename(path),
        "words": wc,
        "chapters": chapters,
        "gutenberg": gutenberg,
        "tail": tail,
    }


def main():
    ap = argparse.ArgumentParser(description="Audit English source texts for completeness.")
    ap.add_argument("--src", required=True, help="folder containing the source .txt files")
    ap.add_argument("files", nargs="*", help="filenames (relative to --src)")
    ap.add_argument("--list", help="TSV/txt file, one filename per line")
    args = ap.parse_args()

    names = list(args.files)
    if args.list:
        for line in io.open(args.list, encoding="utf-8-sig"):
            line = line.strip()
            if line and not line.startswith("#"):
                names.append(line)
    if not names:
        ap.error("give filenames or --list")

    print(f"{'file':<40}{'words':>9}{'ch':>5}  G  tail")
    print("-" * 100)
    for name in names:
        p = os.path.join(args.src, name)
        if not os.path.exists(p):
            print(f"{name[:40]:<40}  MISSING")
            continue
        r = audit(p)
        print(f"{r['file'][:40]:<40}{r['words']:>{9}}{r['chapters']:>5}  {r['gutenberg']}  {r['tail']}")
    print("\nRead the tail column. A tail that is a table of contents, an ad, or a")
    print("mid-sentence break usually means the file is truncated or mis-assembled.")
    print("A word count far below the title's known length means an abridged edition.")


if __name__ == "__main__":
    main()
