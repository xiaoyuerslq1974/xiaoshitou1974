# -*- coding: utf-8 -*-
"""Structural, density and PDF checks over a finished batch of Plain Edition notes.

Usage:
    python verify_batch.py --dir "D:/.../读书笔记英文版" [--tier standard|deep|any] [--pdf]

Checks per book (.md + .html + .pdf sharing one stem):
  1. ten sections present (fuzzy heading match)
  2. golden-line count and locator format
  3. word count inside the tier band
  4. no test-prep framing, no workflow traces
  5. at least two tables; chapter map has no star ratings
  6. (with --pdf) PDF exists, page count in band, page 1 has a text layer

Exit code 0 = all pass.
"""
import argparse
import re
import sys
from pathlib import Path

SECTIONS = {
    "one paragraph": ("one paragraph",),
    "author/context": ("author and context", "author & context"),
    "five-minute read": ("five-minute read", "five minute read"),
    "concepts": ("core concepts", "concept dictionary"),
    "chapter map": ("chapter map", "chapter guide"),
    "golden lines": ("worth remembering", "lines worth", "quotes worth"),
    "gets right/push back": ("gets right",),
    "meets today": ("meets today", "today"),
    "after reading": ("after reading",),
    "how to read": ("how to read",),
}

BANDS = {"standard": (1700, 2400), "deep": (2600, 3900), "any": (1500, 4000)}
PAGE_BANDS = {"standard": (6, 11), "deep": (12, 18), "any": (5, 20)}

BANNED = [
    r"\bbook report\b", r"\bessay prompt\b", r"\bwill be on the (exam|test)\b",
    r"\bfinal exam\b", r"\bmultiple[- ]choice\b", r"\bhigh[- ]frequency topic\b",
    r"\bguaranteed full marks?\b", r"\bOCR\b", r"\bcollation\b",
    r"\bself-check\b", r"\barchive link\b", r"\bpage order\b",
]

TAGS = ("core chapter", "close read", "background")


def head_words(md):
    return [h.strip().lower() for h in re.findall(r"^##\s+(.+)$", md, re.M)]


def check_one(md_path, tier, want_pdf):
    errs, warns = [], []
    md = md_path.read_text(encoding="utf-8")
    heads = head_words(md)

    for name, keys in SECTIONS.items():
        if not any(any(k in h for k in keys) for h in heads):
            errs.append(f"missing section: {name}")

    quotes = re.findall(r'\[Original\]\s+"(.+?)"\s+\*?\((.+?)\)\*?', md)
    quotes_p = re.findall(r'\[Original\].*?\((p\.\s*\d+)\)', md)
    total_q = max(len(quotes), len(quotes_p))
    if total_q < 8:
        errs.append(f"only {total_q} golden lines")
    if any(not loc.strip() for _, loc in quotes):
        errs.append("golden line without locator")

    words = len(re.sub(r"[|#*>-]", " ", md).split())
    lo, hi = BANDS[tier]
    if not (lo <= words <= hi):
        warn = f"words {words} outside {lo}-{hi}"
        (errs if tier != "any" else warns).append(warn)

    for pat in BANNED:
        flags = 0 if pat in (r"\bOCR\b", r"\barchive link\b") else re.I
        m = re.search(pat, md, flags)
        if m:
            errs.append(f"banned phrase: {m.group(0)}")

    tables = md.count("\n|")
    if tables < 8:
        errs.append(f"table rows look thin ({tables})")
    if re.search(r"[★☆]|\b[1-5]\s*/\s*5\b", md):
        errs.append("star rating in chapter map")

    stem = md_path.with_suffix("")
    for ext in (".html", ".pdf"):
        if not Path(stem).with_suffix(ext).exists():
            (errs if ext == ".pdf" and want_pdf else warns).append(f"missing {ext}")

    pages = None
    pdfp = Path(stem).with_suffix(".pdf")
    if want_pdf and pdfp.exists():
        try:
            import pypdfium2 as P
            doc = P.PdfDocument(str(pdfp))
            pages = len(doc)
            txt = doc[0].get_textpage().get_text_range().strip()
            if len(txt) < 40:
                errs.append("PDF page 1 has no usable text layer")
            plo, phi = PAGE_BANDS[tier]
            if not (plo <= pages <= phi):
                warns.append(f"pdf {pages} pages outside {plo}-{phi}")
        except Exception as e:
            errs.append(f"pdf unreadable: {e}")

    return errs, warns, dict(words=words, quotes=total_q, pages=pages)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--tier", default="any", choices=list(BANDS))
    ap.add_argument("--pdf", action="store_true", help="also check PDFs (slower)")
    ap.add_argument("--glob", default="*-reading-notes-plain.md")
    args = ap.parse_args()

    files = sorted(Path(args.dir).glob(args.glob))
    if not files:
        sys.exit(f"no files matching {args.glob} in {args.dir}")

    bad = 0
    for f in files:
        errs, warns, info = check_one(f, args.tier, args.pdf)
        status = "FAIL" if errs else ("WARN" if warns else "PASS")
        pg = f"{info['pages']}p" if info["pages"] else "-"
        print(f"[{status}] {f.name[:56]:<56} {info['words']:>5}w {info['quotes']:>3}q {pg:>5}")
        for e in errs:
            print(f"       ! {e}")
        for w in warns:
            print(f"       ~ {w}")
        if errs:
            bad += 1
    print(f"\n{len(files) - bad}/{len(files)} pass")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
