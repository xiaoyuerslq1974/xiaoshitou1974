# -*- coding: utf-8 -*-
"""Turn a remembered "famous line" into the real sentence, verbatim, from the source.

The batch-builder's most expensive mistake is writing a quote from memory. It reads
right, it is famous, and it fails the verbatim gate because the translation or edition
wording differs. This tool closes that gap: feed it the lines you *think* are in the
book, and it prints either the exact match or the closest real sentence in the file.
Copy the printed REAL sentence into your book data — never the remembered one.

Usage:
    python locate_quotes.py candidates.json --src "D:/.../世界名著英文版"

candidates.json format:
    { "Book Title(中文).txt": ["remembered line 1", "remembered line 2", ...] }

For each line it prints:
    EXACT : <line>            the line is in the source after normalization
    TRY(0.87) : <line>
      REAL: <closest real sentence>   <-- use this one
Exit 0 always; this is a lookup, not a gate.
"""
import argparse
import difflib
import io
import json
import os
import re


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
    ap = argparse.ArgumentParser(description="Locate the real sentence behind a remembered quote.")
    ap.add_argument("candidates", help="JSON: {filename: [remembered lines]}")
    ap.add_argument("--src", required=True, help="folder containing the source .txt files")
    args = ap.parse_args()

    data = json.load(io.open(args.candidates, encoding="utf-8"))
    for fn, lines in data.items():
        path = os.path.join(args.src, fn)
        if not os.path.exists(path):
            print(f"\n===== {fn} ===== MISSING FILE")
            continue
        text = load(path)
        ntext = norm(text)
        sents = sentences(text)
        nsents = [norm(s) for s in sents]
        print(f"\n===== {fn} =====")
        for line in lines:
            nl = norm(line)
            if nl in ntext:
                print(f"  EXACT : {line}")
                continue
            best, score = "", 0.0
            for s, ns in zip(sents, nsents):
                r = difflib.SequenceMatcher(None, nl, ns).ratio()
                if r > score:
                    score, best = r, s
            print(f"  TRY({score:.2f}) : {line}")
            print(f"    REAL: {best}")


if __name__ == "__main__":
    main()
