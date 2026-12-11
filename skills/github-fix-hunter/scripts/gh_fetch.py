#!/usr/bin/env python3
"""GitHub 方案下载器：通过 API contents 下载仓库单文件或整目录，绕过 raw 不通。

token 读取顺序：--token > 环境变量 GH_TOKEN > ~/.workbuddy/gh_token。

用法：
    # 下载单个文件
    python gh_fetch.py file owner/repo "path/in/repo.py" ./out.py [--ref main]

    # 递归下载目录（保留结构）
    python gh_fetch.py dir owner/repo "skill" ./local/skill [--ref main]

    # 下载整仓源码 zip（走 codeload，自动换道由 ghdl.sh 负责；这里给 URL）
    python gh_fetch.py zipurl owner/repo [--ref main]

    # 抓取某仓库仓库级信息
    python gh_fetch.py info owner/repo
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.github.com"
TOKEN_FILE = Path.home() / ".workbuddy" / "gh_token"


def ensure_utf8():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def get_token(explicit=None):
    tok = explicit or os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if tok:
        return tok.strip()
    try:
        if TOKEN_FILE.is_file():
            return TOKEN_FILE.read_text(encoding="utf-8").strip() or None
    except Exception:
        pass
    return None


def api_get(path, token, params=None):
    url = API + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    headers = {"User-Agent": "github-fix-hunter", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def download_file(repo, path, local, token, ref=None):
    params = {"ref": ref} if ref else None
    data = api_get(f"/repos/{repo}/contents/{urllib.parse.quote(path, safe='/')}", token, params)
    if isinstance(data, list):
        raise RuntimeError(f"{path} 是目录，请用 dir 子命令")
    content = data.get("content", "")
    if not content:
        raise RuntimeError(f"{path} 无 content 字段（可能是大文件，需用 download_url）")
    raw = base64.b64decode(content)
    local = Path(local)
    local.parent.mkdir(parents=True, exist_ok=True)
    local.write_bytes(raw)
    return len(raw)


def download_dir(repo, remote_dir, local_root, token, ref=None):
    params = {"ref": ref} if ref else None
    entries = api_get(f"/repos/{repo}/contents/{urllib.parse.quote(remote_dir.strip('/'), safe='/')}", token, params)
    if isinstance(entries, dict):
        entries = [entries]
    count = 0
    bytes_total = 0
    for e in entries:
        typ = e.get("type")
        name = e.get("name")
        if typ == "dir":
            sub_remote = f"{remote_dir.strip('/')}/{name}"
            c, b = download_dir(repo, sub_remote, Path(local_root) / name, token, ref)
            count += c
            bytes_total += b
        elif typ == "file":
            content = e.get("content", "")
            if content:
                raw = base64.b64decode(content)
            else:
                # 大文件走 download_url（raw 可能不通，这里是尽力而为）
                url = e.get("download_url")
                if not url:
                    print(f"[warn] 跳过无内容文件：{e.get('path')}", file=sys.stderr)
                    continue
                req = urllib.request.Request(url, headers={"User-Agent": "github-fix-hunter"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    raw = r.read()
            target = Path(local_root) / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
            count += 1
            bytes_total += len(raw)
    return count, bytes_total


def main():
    ensure_utf8()
    ap = argparse.ArgumentParser(description="GitHub 方案下载器")
    sub = ap.add_subparsers(dest="cmd", required=True)

    pf = sub.add_parser("file")
    pf.add_argument("repo"); pf.add_argument("path"); pf.add_argument("local")
    pf.add_argument("--ref"); pf.add_argument("--token")

    pd = sub.add_parser("dir")
    pd.add_argument("repo"); pd.add_argument("path"); pd.add_argument("local")
    pd.add_argument("--ref"); pd.add_argument("--token")

    pz = sub.add_parser("zipurl")
    pz.add_argument("repo"); pz.add_argument("--ref"); pz.add_argument("--token")

    pi = sub.add_parser("info")
    pi.add_argument("repo"); pi.add_argument("--token")

    args = ap.parse_args()
    token = get_token(args.token)
    repo = args.repo

    if args.cmd == "file":
        n = download_file(repo, args.path, args.local, token, args.ref)
        print(f"下载完成：{args.local} ({n} 字节)")
    elif args.cmd == "dir":
        c, b = download_dir(repo, args.path, args.local, token, args.ref)
        print(f"下载完成：{c} 个文件，{b} 字节 -> {args.local}")
    elif args.cmd == "zipurl":
        ref = args.ref or "main"
        print(f"https://codeload.github.com/{repo}/zip/refs/heads/{ref}")
        print("提示：用 github-access-assistant 的 ghdl.sh 下这个 URL，自动换道+断点续传")
    elif args.cmd == "info":
        d = api_get(f"/repos/{repo}", token)
        print(json.dumps({
            "full_name": d.get("full_name"), "default_branch": d.get("default_branch"),
            "archived": d.get("archived"), "license": (d.get("license") or {}).get("spdx_id"),
            "clone_url": d.get("clone_url"),
        }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
