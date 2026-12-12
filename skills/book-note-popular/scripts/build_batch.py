# -*- coding: utf-8 -*-
"""读书笔记通俗版·文学名著适配版 批量生成器。

从 books_batchNN.json 读结构化内容，按十节模板生成 md，再转 html/pdf。
与旧 build_popular.py 的区别：金句由 JSON 里的 quotes[] 直接逐字提供
（因文学名著无 OCR 校订版笔记，金句需人工从原著逐字核对并带章节位置）。

用法:
    python build_batch.py books_batch31.json --src <原著txt目录> --out <笔记输出目录>
    python build_batch.py                          # 扫当前目录下的 books_batch*.json

三个目录：--src 原著目录（金句逐字校验用，缺省则不校验金句）、--out 输出目录（必填）、
--work 工作目录（放 build_report.json，缺省取首个 json 所在目录）。
也可用环境变量 BOOKNOTE_SRC / BOOKNOTE_OUT / BOOKNOTE_WORK / BOOKNOTE_EDGE 预置。
"""
import json, re, sys, subprocess, argparse, os
from pathlib import Path

HERE = Path(__file__).resolve().parent
HTML_TOOL = HERE / "md_to_html.py"
EDGE = os.environ.get("BOOKNOTE_EDGE", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
BAN = ["考试", "写作文", "作文素材", "素材本", "OCR", "校订", "助学改写版", "留档", "自检", "页序", "高频考点"]

# 目录：命令行 > 环境变量；未指定则留 None，在用到时给出明确报错
# 一律 resolve：PDF 打印要用 file:// URI，相对路径无法转 URI
SRC = Path(os.environ["BOOKNOTE_SRC"]).resolve() if os.environ.get("BOOKNOTE_SRC") else None
OUT = Path(os.environ["BOOKNOTE_OUT"]).resolve() if os.environ.get("BOOKNOTE_OUT") else None
WORK = Path(os.environ["BOOKNOTE_WORK"]).resolve() if os.environ.get("BOOKNOTE_WORK") else None


def norm(s: str) -> str:
    """去掉标点、空白与符号，只留汉字与数字。

    各译本标点混乱（半角逗号、繁体引号、行内断行），逐字核对按「文字」为准，
    标点由笔记统一为现代规范，故比对前先归一。
    """
    return re.sub(r"[^\u4e00-\u9fff0-9]", "", s or "")


def load_src(book: dict) -> str:
    """读原著文本，供金句逐字校验。未指定原文目录时返回空串，跳过该项校验。"""
    if SRC is None:
        return ""
    rel = book.get("src_file", "")
    for cand in [SRC / rel, SRC / (rel + ".txt")]:
        if cand.exists():
            raw = cand.read_bytes()
            for enc in ("utf-8-sig", "utf-8", "gb18030"):
                try:
                    return raw.decode(enc)
                except Exception:
                    pass
            # 兜底：个别文件结尾夹带坏字节，严格解码会整体失败；忽略坏字节仍可校验
            return raw.decode("gb18030", "ignore")
    return ""


def build_md(d: dict) -> tuple[str, list]:
    b, a = d["book"], d["author"]
    L = []
    A = L.append
    A(f"# 《{b}》读书笔记 · 通俗版\n")
    A(f"> {a} 著｜适合学生和普通读者阅读的导读\n")
    A("---\n")
    A("## 一、全书总结（先记住这一段）\n")
    A(d["s1"] + "\n")
    A("---\n")
    A("## 二、知人论世：这是一本怎样的书、出自怎样的人\n")
    A("读一本经典，先弄清三件事：谁写的、什么背景下写的、为什么今天还要读。\n")
    A(f"**写书的人**：{d['who']}\n")
    A(f"**写书的时代**：{d['time']}\n")
    A(f"**我们为什么今天还要读**：{d['why']}\n")
    A("先想两个问题，带着它们往下读：\n")
    for q in d["q"]:
        A(f"- {q}")
    A(f"\n如果这两个问题你也好奇过，那《{b}》就是写给你看的。\n")
    A("---\n")
    A("## 三、5 分钟速读：故事脉络\n")
    A(f"**一句话概括**：{d['one']}\n")
    A(d.get("chain_lead", "**主线脉络**（记住这条线，整本书就串起来了）：") + "\n")
    A(f"> {d['chain']}\n")
    A(f"**再多说一层**：{d.get('chain_note', '')}\n")
    A("---\n")
    A("## 四、" + d.get("sec4_title", "人物谱与核心主题（大白话 + 生活例子）") + "\n")
    A(d.get("sec4_lead", "读小说，先认清人、抓住主题，故事就读顺了。") + "\n")
    for i, (name, expl, eg) in enumerate(d["concepts"], 1):
        A(f"**{i}. {name}**\n")
        A(expl + "\n")
        A(f"> 生活例子：{eg}\n")
    A("---\n")
    A("## 五、" + d.get("sec5_title", "篇章地图：按原书顺序读") + "\n")
    A(d["map_intro"] + "\n")
    A("| 内容板块 | 一句话讲什么 | 阅读提示 |\n|---|---|---|")
    for row in d["map"]:
        A("| " + " | ".join(row) + " |")
    A("\n" + d["aesthetic"] + "\n")
    A("---\n")
    qs = d["quotes"]
    A(f"## 六、书里最该记住的 {len(qs)} 句话（原文逐字，可放心引用）\n")
    A(f"> 以下 {len(qs)} 句均逐字取自本书所用译本，括号里标明章节位置。这是这本书最精华的句子，值得反复读。\n")
    for i, item in enumerate(qs, 1):
        A(f"{i}. 【原文】「{item['text']}」（{item['pos']}）")
        A(f"   —— {item['note']}")
    A("---\n")
    A("## 七、这本书好在哪，哪些地方要打问号\n")
    A("**好在哪**：")
    for x in d["good"]:
        A(f"- {x}")
    A("\n**哪些地方要打问号**：")
    for x in d["doubt"]:
        A(f"- {x}")
    A(f"\n> 一句话记住：**{d.get('s7_line', '这是一副好眼镜，但不是世界的全部真相。')}**\n")
    A("---\n")
    A("## 八、当经典遇见今天：把书读活\n")
    A("道理如果只停在书上，就死了。试试拿它照一照今天的生活：\n")
    for x in d["now"]:
        A(f"- {x}")
    A(f"\n**拿文学来互证**：{d['lit']}\n")
    A(f"**想再往深里走**：{d['more']}\n")
    A("---\n")
    A("## 九、读完之后，想一想\n")
    A("不用写长答案，每题能说出一两句自己的看法就行。\n")
    for i, x in enumerate(d["think"], 1):
        A(f"{i}. {x}")
    A("\n---\n")
    A("## 十、怎么读这本书（给你的小建议）\n")
    for x in d["how"]:
        A(f"- {x}")
    A("\n合上书再想：笔记给的是骨架，书里那份味道，只有翻开原书才能体会到。\n")
    return "\n".join(L), qs


def check(md: str, d: dict, src: str) -> list:
    errs = []
    for i, t in enumerate("一二三四五六七八九十", 1):
        if f"## {t}、" not in md:
            errs.append(f"缺第{i}节")
    for w in BAN:
        if w in md:
            errs.append("禁词:" + w)
    # 英文夹杂检查（排除书名号内必要英文 tolerated none）
    eng = re.findall(r"[A-Za-z]{2,}", md)
    if eng:
        errs.append("英文残留:" + ",".join(eng[:5]))
    if md.count("【原文】") != len(d["quotes"]):
        errs.append("金句数不符")
    if "★" in md:
        errs.append("星级残留")
    # 金句逐字校验：文字必须精确出现在原著里（标点归一后比对）
    nsrc = norm(src)
    for item in d["quotes"]:
        q = item["text"]
        if nsrc and norm(q) not in nsrc:
            errs.append("金句非逐字:" + q[:16])
    return errs


def main():
    global SRC, OUT, WORK
    ap = argparse.ArgumentParser(description="批量生成通俗版三件套（md / html / pdf）")
    ap.add_argument("files", nargs="*", help="books_batchNN.json，可给多个；不给则扫 --work 目录")
    ap.add_argument("--src", help="原著 txt 目录，用于金句逐字校验")
    ap.add_argument("--out", help="笔记输出目录（必填）")
    ap.add_argument("--work", help="工作目录，存 build_report.json；缺省取首个 json 所在目录")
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
    OUT.mkdir(parents=True, exist_ok=True)
    if WORK is None:
        WORK = Path.cwd()
    WORK.mkdir(parents=True, exist_ok=True)

    files = a.files or [str(p) for p in sorted(WORK.glob("books_batch*.json"))]
    if not files:
        sys.exit(f"{WORK} 下没有 books_batch*.json")
    if SRC is None:
        print("[提示] 未指定 --src，跳过金句逐字校验（正式产出不建议跳过）")
    report = []
    for fp in files:
        data = json.loads(Path(fp).read_text(encoding="utf-8"))
        for d in data["books"]:
            b = d["book"]
            md, qs = build_md(d)
            src = load_src(d)
            errs = check(md, d, src)
            if errs:
                print(f"[跳过] {b}: {errs}")
                report.append({"book": b, "ok": False, "err": errs})
                continue
            mdp = OUT / f"{b}-读书笔记（通俗版）.md"
            hp = OUT / f"{b}-读书笔记（通俗版）.html"
            pp = OUT / f"{b}-读书笔记（通俗版）.pdf"
            mdp.write_text(md, encoding="utf-8")
            r = subprocess.run([sys.executable, str(HTML_TOOL), str(mdp), str(hp), "--title", f"{b}·通俗版"],
                               capture_output=True, text=True)
            if r.returncode != 0 or not hp.exists():
                print(f"[失败] {b} HTML: {r.stderr[:200]}")
                report.append({"book": b, "ok": False, "err": "html"})
                continue
            pdf_r = subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                                    f"--print-to-pdf={pp}", hp.as_uri()],
                                   capture_output=True, text=True, timeout=120)
            ok_pdf = pp.exists() and pp.stat().st_size > 10000
            print(f"[完成] {b}: {len(md)}字, PDF {'OK' if ok_pdf else 'FAIL'}")
            report.append({"book": b, "ok": ok_pdf, "chars": len(md), "quotes": len(qs),
                           "md": str(mdp), "html": str(hp), "pdf": str(pp) if ok_pdf else None})
    rp = WORK / "build_report.json"
    rp.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n生成 {sum(1 for r in report if r['ok'])}/{len(report)} 本，报告 -> {rp}")


if __name__ == "__main__":
    main()
