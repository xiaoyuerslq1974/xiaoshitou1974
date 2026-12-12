# -*- coding: utf-8 -*-
"""通俗版三件套独立校验：十节齐全、禁词、英文、金句逐字命中原著、三件套、PDF 文字层。

与 build_batch.py 的预检相互独立：这里只看产出成品，不看输入 JSON。
用法:
    python verify_batch.py books_batch31.json --src <原著txt目录> --out <笔记输出目录>
也可用环境变量 BOOKNOTE_SRC / BOOKNOTE_OUT / BOOKNOTE_WORK。
"""
import json, re, sys, argparse, os
from pathlib import Path

BAN = ["考试", "写作文", "作文素材", "素材本", "OCR", "校订", "助学改写版", "留档", "自检", "页序", "高频考点"]

SRC = Path(os.environ["BOOKNOTE_SRC"]).resolve() if os.environ.get("BOOKNOTE_SRC") else None
OUT = Path(os.environ["BOOKNOTE_OUT"]).resolve() if os.environ.get("BOOKNOTE_OUT") else None
WORK = Path(os.environ["BOOKNOTE_WORK"]).resolve() if os.environ.get("BOOKNOTE_WORK") else None


def norm(s):
    """去掉标点、空白与符号，只留汉字与数字（各译本标点混乱，按文字核对）。"""
    return re.sub(r"[^\u4e00-\u9fff0-9]", "", s or "")


def src_text(d):
    if SRC is None:
        return ""
    rel = d.get("src_file", "")
    for c in [SRC / rel, SRC / (rel + ".txt")]:
        if c.exists():
            raw = c.read_bytes()
            for enc in ("utf-8-sig", "utf-8", "gb18030"):
                try:
                    return raw.decode(enc)
                except Exception:
                    pass
            return raw.decode("gb18030", "ignore")
    return ""


def main():
    global SRC, OUT, WORK
    ap = argparse.ArgumentParser(description="通俗版三件套独立校验")
    ap.add_argument("files", nargs="*", help="books_batchNN.json，可给多个；不给则扫 --work 目录")
    ap.add_argument("--src", help="原著 txt 目录，用于金句逐字复核")
    ap.add_argument("--out", help="笔记输出目录（必填）")
    ap.add_argument("--work", help="工作目录，存 verify_report.json；缺省取首个 json 所在目录")
    a = ap.parse_args()
    if a.src:
        SRC = Path(a.src).resolve()
    if a.out:
        OUT = Path(a.out).resolve()
    if a.work:
        WORK = Path(a.work).resolve()
    elif a.files:
        WORK = Path(a.files[0]).resolve().parent
    if OUT is None:
        sys.exit("缺少输出目录：用 --out 或环境变量 BOOKNOTE_OUT 指定")
    if WORK is None:
        WORK = Path.cwd()
    files = a.files or [str(p) for p in sorted(WORK.glob("books_batch*.json"))]
    if not files:
        sys.exit(f"{WORK} 下没有 books_batch*.json")
    if SRC is None:
        print("[提示] 未指定 --src，跳过金句逐字复核")
    rows = []
    for fp in files:
        for d in json.loads(Path(fp).read_text(encoding="utf-8"))["books"]:
            b = d["book"]
            md_f = OUT / f"{b}-读书笔记（通俗版）.md"
            html_f = OUT / f"{b}-读书笔记（通俗版）.html"
            pdf_f = OUT / f"{b}-读书笔记（通俗版）.pdf"
            errs = []
            md = md_f.read_text(encoding="utf-8") if md_f.exists() else ""
            for i, t in enumerate("一二三四五六七八九十", 1):
                if f"## {t}、" not in md:
                    errs.append(f"缺第{i}节")
            for w in BAN:
                if w in md:
                    errs.append("禁词:" + w)
            eng = re.findall(r"[A-Za-z]{2,}", md)
            if eng:
                errs.append("英文:" + ",".join(eng[:3]))
            mine = re.findall(r"【原文】「(.+?)」", md)
            if not mine:
                errs.append("无金句")
            src = src_text(d)
            nsrc = norm(src)
            for q in mine:
                if nsrc and norm(q) not in nsrc:
                    errs.append("金句非逐字:" + q[:14])
            if not html_f.exists():
                errs.append("无HTML")
            if html_f.exists():
                h = html_f.read_text(encoding="utf-8")
                if h.count("quote-item") - 2 != len(mine):
                    errs.append("金句卡数不符")
            pages = 0
            if pdf_f.exists():
                try:
                    import pypdfium2 as pdfium
                    pdf = pdfium.PdfDocument(str(pdf_f))
                    pages = len(pdf)
                    if pages == 0 or not pdf[0].get_textpage().get_text_range():
                        errs.append("PDF无文字层")
                except ImportError:
                    if pdf_f.stat().st_size < 10000:
                        errs.append("PDF过小")
            else:
                errs.append("无PDF")
            rows.append({"book": b, "ok": not errs, "errs": errs, "chars": len(md),
                         "quotes": len(mine), "pages": pages})

    rp = WORK / "verify_report.json"
    rp.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    ok = sum(1 for r in rows if r["ok"])
    print(f"校验 {ok}/{len(rows)} 本通过")
    print(f"总字数 {sum(r['chars'] for r in rows)}｜总页数 {sum(r['pages'] for r in rows)}｜金句 {sum(r['quotes'] for r in rows)} 条")
    for r in rows:
        if r["errs"]:
            print(f"  [!] {r['book']}: {r['errs']}")
    print(f"报告 -> {rp}")


if __name__ == "__main__":
    main()
