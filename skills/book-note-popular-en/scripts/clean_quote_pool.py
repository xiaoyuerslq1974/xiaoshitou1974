# -*- coding: utf-8 -*-
"""Deduplicate a quote pool and cap each book at N lines.

The batch-quote pipeline (see references/batch-quote-pipeline.md) can over-collect:
the same famous sentence appears twice, or a shorter line is a prefix of a longer one.
This cleaner removes exact duplicates and near-duplicate prefixes, keeping the first
occurrence, then caps each book at --keep lines.

Usage:
    python clean_quote_pool.py quotes_pool_i.json [quotes_pool_j.json ...] \
        --out-suffix final --keep 10

Writes quotes_final_i.json from quotes_pool_i.json. Warns about books that are short
of --keep after cleaning, so you know which ones need more candidates.
"""
import argparse
import io
import json
import os
import re


def norm(s):
    return re.sub(r"\s+", " ", s.lower()).strip()


def main():
    ap = argparse.ArgumentParser(description="Deduplicate and cap per-book quote pools.")
    ap.add_argument("pools", nargs="+", help="pool JSON files, {filename: [quotes]}")
    ap.add_argument("--from-token", default="pool", help="substring to replace in output name")
    ap.add_argument("--out-suffix", default="final", help="replacement token for output name")
    ap.add_argument("--keep", type=int, default=10, help="max quotes to keep per book")
    args = ap.parse_args()

    for pf in args.pools:
        d = json.load(io.open(pf, encoding="utf-8"))
        out = {}
        for fn, qs in d.items():
            seen, keep = set(), []
            for q in qs:
                n = norm(q)
                if n in seen:
                    continue
                if any(n[:50] in norm(k) or norm(k)[:50] in n for k in keep):
                    continue
                seen.add(n)
                keep.append(q)
            out[fn] = keep[:args.keep]
        base = os.path.basename(pf)
        of = base.replace(args.from_token, args.out_suffix)
        of = os.path.join(os.path.dirname(pf), of)
        json.dump(out, io.open(of, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        short = [(fn, len(v)) for fn, v in out.items() if len(v) < args.keep]
        total = sum(len(v) for v in out.values())
        print(f"{base} -> {of}: {total} quotes; short: {short}")


if __name__ == "__main__":
    main()
