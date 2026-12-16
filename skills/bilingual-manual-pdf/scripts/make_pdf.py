# -*- coding: utf-8 -*-
"""把中文/双语品牌化 HTML 操作说明打印成 PDF（Windows：Edge/Chrome 无头模式），并做基本校验。

用法：
  python make_pdf.py <a.html> [b.html ...]

要点（踩过的坑）：
  - 新 headless 用 --no-pdf-header-footer 才能去掉浏览器打的日期/标题/URL/页码；
    旧的 --print-to-pdf-no-header 在 --headless=new 下不生效。
  - 每次用独立临时 --user-data-dir，避免和正在运行的浏览器会话冲突。
  - HTML 的 @page / @media print 里控制 A4、页边距、颜色打印、英文部分另起一页。
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BROWSER_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
]


def find_browser() -> str:
    for p in BROWSER_CANDIDATES:
        if p and Path(p).exists():
            return p
    sys.exit("找不到 Edge/Chrome 可执行文件，请在本脚本 BROWSER_CANDIDATES 里补上路径")


def print_pdf(browser: str, html_path: Path, pdf_path: Path) -> None:
    profile = Path(tempfile.gettempdir()) / "edge-pdf-manual"
    shutil.rmtree(profile, ignore_errors=True)
    cmd = [
        browser, "--headless=new", "--disable-gpu", "--no-first-run",
        f"--user-data-dir={profile}",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.resolve().as_uri(),
    ]
    r = subprocess.run(cmd, capture_output=True, timeout=180)
    if r.returncode != 0 or not pdf_path.exists():
        sys.exit(f"打印失败 {html_path.name}: exit={r.returncode}\n{r.stderr.decode('utf-8', 'replace')[:500]}")


def verify(pdf_path: Path) -> None:
    """有 pymupdf 就做文本/页数/中文可读性检查；没有就只查文件头和大小。"""
    raw = pdf_path.read_bytes()
    if not raw.startswith(b"%PDF") or len(raw) < 20_000:
        sys.exit(f"PDF 异常：{pdf_path.name} size={len(raw)}")
    try:
        import pymupdf  # pip install pymupdf
    except ImportError:
        print(f"  {pdf_path.name}: {len(raw)//1024} KB（未安装 pymupdf，跳过文本校验）")
        return
    doc = pymupdf.open(pdf_path)
    text = "".join(p.get_text() for p in doc)
    zh = sum(1 for c in text if "\u4e00" <= c <= "\u9fff")
    print(f"  {pdf_path.name}: {doc.page_count} 页, {len(raw)//1024} KB, 提取字符 {len(text)}, 中文 {zh}")
    if len(text) < 500 or zh == 0:
        sys.exit(f"PDF 文本提取异常（{pdf_path.name}）：可能中文没渲染出来，检查字体/HTML")


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    browser = find_browser()
    print("browser:", browser)
    for a in sys.argv[1:]:
        html_path = Path(a).resolve()
        pdf_path = html_path.with_suffix(".pdf")
        print_pdf(browser, html_path, pdf_path)
        verify(pdf_path)


if __name__ == "__main__":
    main()
