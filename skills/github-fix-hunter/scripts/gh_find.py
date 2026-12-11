#!/usr/bin/env python3
"""GitHub 方案猎手：多策略搜索 + 评分排序 + 候选详情抓取。

无 token 也能跑（匿名限流 60 次/小时）；有 token 限流 5000 次/小时。
token 读取顺序：--token > 环境变量 GH_TOKEN > ~/.workbuddy/gh_token。

用法：
    # 关键词搜索（自动中英双语 + 多种 query 变体，去重合并按评分排序）
    python gh_find.py search "百度网盘 下载 errno -7"
    python gh_find.py search "video download accel" --lang en --top 15 --json

    # 按现象/错误码智能构造 query（内置常见映射 + 双语扩展）
    python gh_find.py diagnose "bdpan download errno=-7" --json

    # 抓候选详情（README 摘要 + 活跃度 + license + 安装线索）
    python gh_find.py inspect owner/repo --json

输出默认人类可读表格；--json 输出结构化，便于 Agent 直接消费。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = "https://api.github.com"
TOKEN_FILE = Path.home() / ".workbuddy" / "gh_token"


def ensure_utf8():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def get_token(explicit: str | None) -> str | None:
    tok = explicit or os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if tok:
        return tok.strip()
    try:
        if TOKEN_FILE.is_file():
            t = TOKEN_FILE.read_text(encoding="utf-8").strip()
            if t and not t.startswith("ghp_"):  # 容错：按需可放开
                return t
            if t:
                return t
    except Exception:
        pass
    return None


def api_get(path: str, token: str | None, params: dict | None = None) -> dict:
    url = API + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    headers = {
        "User-Agent": "github-fix-hunter",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    last = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=12) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            last = e
            code = getattr(e, "code", None)
            if code == 403:  # 限流，退避
                time.sleep(2 * (attempt + 1))
                continue
            if attempt == 2:
                break
            time.sleep(1)
    raise RuntimeError(f"GitHub API 请求失败：{path} — {last}")


def freshness(updated_at: str) -> tuple[int, str]:
    """返回 (距今天数, 人类描述)。"""
    try:
        dt = datetime.fromisoformat(updated_at.replace("Z", "+00:00"))
        days = (datetime.now(timezone.utc) - dt).days
    except Exception:
        return 9999, "未知"
    if days < 30:
        label = "活跃"
    elif days < 180:
        label = "近半年"
    elif days < 365:
        label = "近一年"
    elif days < 365 * 3:
        label = "陈旧"
    else:
        label = "很久未更新"
    return days, label


def score_repo(item: dict) -> tuple[float, dict]:
    """综合评分：活跃度 + 热度 + 可信度信号。返回 (分数, 评分明细)。"""
    stars = int(item.get("stargazers_count") or 0)
    days, fresh = freshness(item.get("updated_at") or "")
    archived = bool(item.get("archived"))
    fork = bool(item.get("fork"))
    has_desc = bool((item.get("description") or "").strip())
    lic = (item.get("license") or {}).get("spdx_id") if isinstance(item.get("license"), dict) else None
    open_issues = int(item.get("open_issues_count") or 0)

    s = 0.0
    # 热度：对数刻度，100 星起算，1 万星封顶贡献 30
    import math
    s += min(30.0, math.log10(max(stars, 1)) * 10) if stars >= 10 else min(6.0, stars * 0.6)
    # 活跃度：30 天内 +30，逐年衰减
    if days < 30:
        s += 30
    elif days < 180:
        s += 20
    elif days < 365:
        s += 12
    elif days < 365 * 3:
        s += 5
    else:
        s += 0
    # 可信度信号
    if has_desc:
        s += 5
    if lic and lic not in ("NOASSERTION", "NONE"):
        s += 5
    if not fork:
        s += 5
    if not archived:
        s += 8
    else:
        s -= 40  # 归档项目几乎不推荐
    # issue 数量作轻微负惩罚（过多可能无人维护或问题多），封顶 -5
    s -= min(5.0, open_issues / 100)

    detail = {
        "stars": stars,
        "updated_days_ago": days,
        "freshness": fresh,
        "archived": archived,
        "fork": fork,
        "license": lic,
        "open_issues": open_issues,
    }
    return round(s, 1), detail


def build_queries(problem: str, lang: str) -> list[str]:
    """从问题描述构造多策略搜索 query。

    关键：错误码（含负号如 -7）会被 GitHub 当成否定操作符，严重污染结果，
    因此主 query 一律用「去掉错误码后的干净问题」，错误码只单独放到英文 query 里兜底。
    """
    p = problem.strip()
    # 抽出错误码，并从主问题里剔除（连带的 errno/error/code/数字词都去掉）
    codes = re.findall(r"(?:errno|error|code|http)\s*=?\s*-?\d+|[A-Z]{2,}[_-]?\d{3,}", p, re.I)
    clean = re.sub(r"(?:errno|error|code|http)\s*=?\s*-?\d+|[A-Z]{2,}[_-]?\d{3,}", " ", p, flags=re.I)
    clean = re.sub(r"\s+", " ", clean).strip()

    queries = []
    base = clean or p
    if lang in ("auto", "zh"):
        queries.append(base)
        if not base.endswith("工具"):
            queries.append(f"{base} 工具")
    if lang in ("auto", "en"):
        en_map = {
            "百度": "baidu", "网盘": "netdisk cloud drive", "云盘": "cloud drive",
            "下载": "download", "下载器": "downloader", "限速": "unlimited speed",
            "加速": "accelerator speedup", "插件": "plugin tool", "解决": "fix",
            "失败": "failed error", "报错": "error", "代理": "proxy", "视频": "video",
            "剪辑": "editor", "转码": "transcode", "字幕": "subtitle", "识别": "recognition",
            "备份": "backup", "同步": "sync", "解压": "unzip extract", "压缩": "compress",
            "转换": "convert",
        }
        en = base
        for k, v in en_map.items():
            en = re.sub(re.escape(k.strip()), v, en)
        queries.append(en)
        # 错误码兜底：去负号，且只单列，不与主词混排
        for c in codes[:2]:
            safe = c.replace("-", "").replace("=", " ")
            queries.append(f"{safe} fix tool")

    # 去重保序
    seen = set()
    out = []
    for q in queries:
        q = q.strip()
        if q and q.lower() not in seen:
            seen.add(q.lower())
            out.append(q)
    return out[:8]


STOPWORDS = {
    "fix", "tool", "error", "解决", "工具", "下载", "download", "the", "a", "an",
    "for", "with", "and", "of", "in", "on", "errno", "code", "http", "插件", "plugin",
}


def extract_terms(query: str) -> set[str]:
    """从问题提取有区分度的关键词（中英双语），用于过滤搜索污染。"""
    terms = set()
    zh_map = {
        "百度": "baidu", "网盘": "netdisk", "云盘": "cloud", "下载": "download",
        "下载器": "downloader", "限速": "speed", "加速": "accel", "插件": "plugin",
        "视频": "video", "字幕": "subtitle", "转码": "transcode", "识别": "recognition",
        "解压": "unzip", "压缩": "compress", "转换": "convert", "备份": "backup",
        "同步": "sync", "代理": "proxy", "报错": "error", "失败": "fail",
    }
    # 中文词：整体 + 拆成单概念 + 对应英文
    for w in re.findall(r"[\u4e00-\u9fff]{2,}", query):
        if w in STOPWORDS:
            continue
        terms.add(w)
        for zh, en in zh_map.items():
            if zh in w:
                terms.add(en)
    # 英文/协议/库名 token
    for w in re.findall(r"[a-zA-Z][a-zA-Z0-9_+.]{2,}", query):
        lw = w.lower()
        if lw not in STOPWORDS and len(lw) > 2:
            terms.add(lw)
    return terms


# GitHub 搜索里长期存在一批刷 star 的垃圾仓库（堆砌热门词、政治/博彩内容），
# 它们靠关键词命中混进结果。用负面特征识别并剔除。
JUNK_MARKERS = (
    "dictator", "政治宣传", "反中共", "窃国", "修宪", "武统", "爱护",
    "赌博", "博彩", "casino", "porn", "成人", "av", "福利视频",
    "刷星", "star 互换", "follow for follow", "f4f",
)


def is_relevant(item: dict, terms: set[str]) -> bool:
    """领域词命中 + 垃圾仓库特征过滤，避免搜索污染。"""
    name = (item.get("name") or "")
    desc = (item.get("description") or "")
    text = (name + " " + desc).lower()
    # 垃圾特征：名称含 dictator 或描述含明显无关的政治/博彩词
    if any(m.lower() in text for m in JUNK_MARKERS):
        return False
    # 名称是纯 owner 噪声（如 .github 配置仓库）
    if name.lower() in (".github", "readme", "profile"):
        return False
    if not terms:
        return True
    return any((t.lower() in text) for t in terms)


def do_search(query: str, token: str | None, top: int, sort: str, lang: str) -> dict:
    queries = build_queries(query, lang)
    terms = extract_terms(query)
    merged: dict[str, dict] = {}
    for q in queries:
        try:
            data = api_get("/search/repositories", token, {
                "q": q, "sort": sort, "order": "desc", "per_page": 15,
            })
        except RuntimeError as e:
            print(f"[warn] 搜索 '{q}' 失败：{e}", file=sys.stderr)
            continue
        for it in data.get("items", []):
            if not is_relevant(it, terms):
                continue
            full = it["full_name"]
            if full not in merged or score_repo(it)[0] > score_repo(merged[full])[0]:
                merged[full] = it
        time.sleep(0.4)  # 温和请求
    ranked = []
    for it in merged.values():
        sc, detail = score_repo(it)
        ranked.append({
            "full_name": it["full_name"],
            "score": sc,
            "stars": detail["stars"],
            "freshness": detail["freshness"],
            "updated_days_ago": detail["updated_days_ago"],
            "archived": detail["archived"],
            "fork": detail["fork"],
            "license": detail["license"],
            "open_issues": detail["open_issues"],
            "language": it.get("language"),
            "description": (it.get("description") or "")[:200],
            "html_url": it["html_url"],
        })
    ranked.sort(key=lambda x: (-x["score"], -x["stars"]))
    return {"problem": query, "queries_used": queries, "results": ranked[:top], "total_found": len(merged)}


def do_inspect(repo: str, token: str | None) -> dict:
    meta = api_get(f"/repos/{repo}", token)
    sc, detail = score_repo(meta)
    readme = ""
    try:
        raw = api_get(f"/repos/{repo}/readme", token)
        import base64
        content = raw.get("content", "")
        readme = base64.b64decode(content).decode("utf-8", "replace") if content else ""
    except Exception:
        pass
    # 从 README 抽取安装线索
    install_hints = []
    for line in readme.splitlines():
        if re.search(r"(pip install|npm install|npx |brew install|apt install|go install|uv |curl .*\|.*sh|git clone|下载|安装)", line, re.I):
            s = line.strip().strip("`#>* ")
            if 4 < len(s) < 200:
                install_hints.append(s)
        if len(install_hints) >= 8:
            break
    return {
        "full_name": meta["full_name"],
        "score": sc,
        "description": meta.get("description"),
        "stars": detail["stars"],
        "freshness": detail["freshness"],
        "license": detail["license"],
        "archived": detail["archived"],
        "default_branch": meta.get("default_branch"),
        "html_url": meta["html_url"],
        "clone_url": meta.get("clone_url"),
        "topics": meta.get("topics", []),
        "install_hints": install_hints,
        "readme_head": readme[:1500],
    }


def print_table(res: dict):
    print(f"问题：{res['problem']}")
    print(f"搜索策略：{' | '.join(res['queries_used'])}")
    print(f"候选数：{res['total_found']}  展示前 {len(res['results'])}\n")
    print(f"{'评分':>5}  {'星数':>7}  {'新鲜度':<10}  {'归档':<4}  仓库 / 描述")
    print("-" * 100)
    for r in res["results"]:
        arch = "是" if r["archived"] else ""
        print(f"{r['score']:>5}  {r['stars']:>7}  {r['freshness']:<10}  {arch:<4}  {r['full_name']}")
        if r["description"]:
            print(f"           {r['description'][:88]}")
        print(f"           {r['html_url']}")


def print_inspect(d: dict):
    print(f"仓库：{d['full_name']}  评分 {d['score']}")
    print(f"星数 {d['stars']}  新鲜度 {d['freshness']}  License {d['license']}  归档 {d['archived']}")
    print(f"描述：{d.get('description')}")
    print(f"Topics：{', '.join(d.get('topics', []))}")
    print(f"地址：{d['html_url']}")
    print(f"克隆：{d['clone_url']}")
    if d["install_hints"]:
        print("\n安装线索：")
        for h in d["install_hints"]:
            print(f"  - {h}")
    if d["readme_head"]:
        print("\nREADME 摘要：")
        print("  " + d["readme_head"][:900].replace("\n", "\n  "))


def main():
    ensure_utf8()
    ap = argparse.ArgumentParser(description="GitHub 方案猎手")
    sub = ap.add_subparsers(dest="cmd", required=True)

    ps = sub.add_parser("search", help="多策略搜索候选方案")
    ps.add_argument("problem", help="问题描述或关键词")
    ps.add_argument("--lang", choices=["auto", "zh", "en"], default="auto", help="搜索语言策略")
    ps.add_argument("--top", type=int, default=12, help="展示前 N 个")
    ps.add_argument("--sort", choices=["stars", "updated", "best-match"], default="stars")
    ps.add_argument("--token", help="显式指定 token")
    ps.add_argument("--json", action="store_true")

    pd = sub.add_parser("diagnose", help="从错误码/现象智能构造 query 并搜索（同 search，别名）")
    pd.add_argument("problem")
    pd.add_argument("--lang", choices=["auto", "zh", "en"], default="auto")
    pd.add_argument("--top", type=int, default=12)
    pd.add_argument("--token")
    pd.add_argument("--json", action="store_true")

    pi = sub.add_parser("inspect", help="抓取单个候选详情")
    pi.add_argument("repo", help="owner/repo")
    pi.add_argument("--token")
    pi.add_argument("--json", action="store_true")

    args = ap.parse_args()
    token = get_token(getattr(args, "token", None))

    try:
        if args.cmd in ("search", "diagnose"):
            res = do_search(args.problem, token, args.top,
                            getattr(args, "sort", "stars"), args.lang)
            if args.json:
                print(json.dumps(res, ensure_ascii=False, indent=2))
            else:
                print_table(res)
        elif args.cmd == "inspect":
            d = do_inspect(args.repo, token)
            if args.json:
                print(json.dumps(d, ensure_ascii=False, indent=2))
            else:
                print_inspect(d)
    except Exception as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
