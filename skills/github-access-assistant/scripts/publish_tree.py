#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publish a folder into a GitHub repo in one commit, using api.github.com only.

Why not `git push`: a repo nested inside another repo, a 10 MB binary in the tree, or a
network that only allows api.github.com all break the normal route. The Git Data API
handles all three: upload blobs (base64 for binaries), build one tree, one commit, move
the ref. No working copy, no .git directory, nothing to clean up afterwards.

    # preview
    python publish_tree.py --repo xiaoyuerslq1974/xiaoshitou1974 \
        --dir ~/.workbuddy/skills/github-access-assistant \
        --prefix skills/github-access-assistant --dry-run

    # publish (token from ~/.workbuddy/gh_token by default)
    python publish_tree.py --repo owner/name --dir ./skill --prefix skills/skill \
        --message "skill v2.0"

Exit code 0 only when the remote tree verifies (every file present, same sha).
"""
import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.github.com"
SKIP_DIRS = {"__pycache__", ".git", ".idea", ".vscode", "node_modules", ".pytest_cache"}
SKIP_SUFFIX = {".pyc", ".pyo", ".zip", ".log", ".tmp"}
TOKEN_FILES = ["~/.workbuddy/gh_token", "~/.config/gh_token", "~/.gh_token"]


def call(method, path, token, payload=None, ok=(200, 201, 204), timeout=90):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(API + path, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "workbuddy-publish-tree")
    if data:
        req.add_header("Content-Type", "application/json")
    # api.github.com works through the proxy; keep that, fall back to direct
    for op in (urllib.request.build_opener(), urllib.request.build_opener(urllib.request.ProxyHandler({}))):
        try:
            with op.open(req, timeout=timeout) as r:
                body = r.read().decode("utf-8")
                return r.status, (json.loads(body) if body else {})
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:400]
            if e.code in ok:
                return e.code, {}
            raise SystemExit(f"{method} {path} -> {e.code}\n{detail}")
        except Exception:
            continue
    raise SystemExit(f"{method} {path} -> no route to api.github.com")


def resolve_token(args):
    if args.token:
        return args.token
    for k in ("GH_TOKEN", "GITHUB_TOKEN"):
        if os.environ.get(k):
            return os.environ[k].strip()
    for p in TOKEN_FILES:
        f = Path(os.path.expanduser(p))
        if f.is_file():
            t = f.read_text(encoding="utf-8", errors="replace").strip()
            if t:
                return t
    raise SystemExit("no token: pass --token, set GH_TOKEN, or run scripts/device_login.py")


def collect(root, max_mb, include_large):
    files, skipped = [], []
    for r, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for n in sorted(names):
            p = Path(r) / n
            if p.suffix.lower() in SKIP_SUFFIX:
                continue
            size = p.stat().st_size
            if size > max_mb * 1024 * 1024 and not include_large:
                skipped.append((p, size))
                continue
            files.append(p)
    return files, skipped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="owner/name, or just name to create under the token owner")
    ap.add_argument("--dir", required=True)
    ap.add_argument("--prefix", default="", help="subdirectory inside the repo, e.g. skills/my-skill")
    ap.add_argument("--branch", default="main")
    ap.add_argument("--message", default="")
    ap.add_argument("--desc", default="", help="used only when the repo gets created")
    ap.add_argument("--private", action="store_true", help="used only when the repo gets created")
    ap.add_argument("--token", default="")
    ap.add_argument("--max-file-mb", type=float, default=5.0)
    ap.add_argument("--include-large", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-verify", action="store_true")
    args = ap.parse_args()

    root = Path(os.path.expanduser(args.dir)).resolve()
    if not root.is_dir():
        raise SystemExit(f"not a directory: {root}")
    files, skipped = collect(root, args.max_file_mb, args.include_large)
    if not files:
        raise SystemExit("nothing to publish")
    total = sum(f.stat().st_size for f in files)
    print(f"{len(files)} files, {total / 1024:.1f} KB from {root}")
    for f in files:
        print(f"   {f.relative_to(root).as_posix():<52}{f.stat().st_size:>9}")
    for f, size in skipped:
        print(f"   SKIP (>{args.max_file_mb:g} MB) {f.relative_to(root).as_posix()} {size / 1048576:.1f} MB")
    if args.dry_run:
        print("\ndry run: nothing sent")
        return 0

    token = resolve_token(args)
    _, me = call("GET", "/user", token)
    login = me.get("login", "")
    print(f"\nauthenticated as {login}")

    if "/" in args.repo:
        full = args.repo
        status, _ = call("GET", f"/repos/{full}", token, ok=(200, 404))
        if status == 404:
            raise SystemExit(f"repo {full} not found, or this token cannot see it")
    else:
        status, repo = call("POST", "/user/repos", token, {
            "name": args.repo, "description": args.desc,
            "private": bool(args.private), "auto_init": False}, ok=(201, 422))
        if status == 422:
            _, repo = call("GET", f"/repos/{login}/{args.repo}", token)
            print("repo already exists, reusing")
        full = repo.get("full_name", f"{login}/{args.repo}")
    print("repo:", full)

    prefix = args.prefix.strip("/")
    tree = []
    for f in files:
        raw = f.read_bytes()
        try:
            content, enc = raw.decode("utf-8"), "utf-8"
            if "\x00" in content:
                raise UnicodeDecodeError("utf-8", b"", 0, 1, "nul")
        except UnicodeDecodeError:
            content, enc = base64.b64encode(raw).decode("ascii"), "base64"
        _, blob = call("POST", f"/repos/{full}/git/blobs", token, {"content": content, "encoding": enc})
        rel = f.relative_to(root).as_posix()
        if prefix:
            rel = f"{prefix}/{rel}"
        tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
        print(f"   blob {rel} {blob['sha'][:8]} {enc}")

    ref = f"/repos/{full}/git/refs/heads/{args.branch}"
    st, refobj = call("GET", ref, token, ok=(200, 404))
    parents, base_tree = [], None
    if st == 200:
        head = refobj["object"]["sha"]
        _, commit = call("GET", f"/repos/{full}/git/commits/{head}", token)
        parents, base_tree = [head], commit["tree"]["sha"]
        print(f"on top of {head[:8]}")

    payload = {"tree": tree}
    if base_tree:
        payload["base_tree"] = base_tree
    _, t = call("POST", f"/repos/{full}/git/trees", token, payload)
    msg = args.message or f"Update {prefix or '/'} from local folder"
    _, c = call("POST", f"/repos/{full}/git/commits", token, {
        "message": msg, "tree": t["sha"], "parents": parents})

    if parents:
        call("PATCH", ref, token, {"sha": c["sha"], "force": False})
    else:
        call("POST", f"/repos/{full}/git/refs", token,
             {"ref": f"refs/heads/{args.branch}", "sha": c["sha"]}, ok=(201,))

    url = f"https://github.com/{full}"
    print(f"\ncommit {c['sha'][:8]} on {args.branch}")
    print(f"path   {url}/tree/{args.branch}/{prefix}" if prefix else f"path   {url}")

    if args.no_verify:
        return 0

    _, remote = call("GET", f"/repos/{full}/git/trees/{c['sha']}?recursive=1", token)
    remote_map = {e["path"]: e.get("sha", "") for e in remote.get("tree", []) if e["type"] == "blob"}
    bad = [(e["path"], e["sha"]) for e in tree if remote_map.get(e["path"]) != e["sha"]]
    extra = [p for p in remote_map if prefix and p.startswith(prefix + "/") and p not in {e["path"] for e in tree}]
    if bad:
        print("VERIFY FAILED, missing or different:", *[p for p, _ in bad], sep="\n   ")
        return 1
    print(f"verified {len(tree)}/{len(tree)} files at commit {c['sha'][:8]}")
    if extra:
        print("note: files in that folder that are not in the source folder:", *extra, sep="\n   ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
