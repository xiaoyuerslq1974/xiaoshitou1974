#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GitHub doctor: one command that answers "why is GitHub not working here".

Checks, in order:
  1. which proxy the shell is handing to every tool (env vars, local ports)
  2. every GitHub host twice -- once through the proxy, once direct -- because on this
     machine the proxy answers 502 for github.com CONNECT while a direct connection works
  3. who the token belongs to (env, token file, --token) and what scopes it carries
  4. whether that identity can actually push to a given repository
  5. git config that silently breaks clone/push (missing identity, stale proxy keys)

Stdlib only. Output is ASCII so it survives a GBK console.

    python gh_doctor.py
    python gh_doctor.py --repo owner/name
    python gh_doctor.py --repo owner/name --token-file ~/.workbuddy/gh_token --json
"""
import argparse
import json
import os
import socket
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HOSTS = [
    # host, path, what it is needed for
    ("api.github.com", "/", "REST API: create repo, push files, read repo"),
    ("github.com", "/", "device-code login, web pages, release downloads"),
    ("codeload.github.com", "/", "tarball / zipball download"),
    ("objects.githubusercontent.com", "/", "release asset bodies"),
    ("raw.githubusercontent.com", "/", "raw file view"),
    ("api.github.com", "/rate_limit", "anonymous quota (no auth needed)"),
]

PROXY_PORTS = [7890, 7891, 7897, 10808, 10809, 1080, 8080, 8889, 33210, 65156, 51646]
TOKEN_FILES = [
    "~/.workbuddy/gh_token",
    "~/.config/gh_token",
    "~/.gh_token",
]


def opener(use_proxy):
    if use_proxy:
        return urllib.request.build_opener()
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def probe(host, path, use_proxy, timeout=12):
    url = f"https://{host}{path}"
    req = urllib.request.Request(url, method="GET")
    req.add_header("User-Agent", "workbuddy-gh-doctor")
    t0 = time.time()
    try:
        with opener(use_proxy).open(req, timeout=timeout) as r:
            r.read(256)
            return {"status": r.status, "ms": int((time.time() - t0) * 1000), "err": ""}
    except urllib.error.HTTPError as e:
        e.read(256)
        return {"status": e.code, "ms": int((time.time() - t0) * 1000), "err": ""}
    except Exception as e:
        msg = str(e)
        for k, short in (
            ("CONNECT tunnel failed, response 502", "tunnel-502"),
            ("UNEXPECTED_EOF", "tls-eof"),
            ("10054", "reset"),
            ("Connection refused", "refused"),
            ("timed out", "timeout"),
            ("Name or service not known", "dns"),
            ("certificate", "tls"),
        ):
            if k.lower() in msg.lower():
                msg = short
                break
        else:
            msg = "error"
        return {"status": 0, "ms": int((time.time() - t0) * 1000), "err": msg}


def proxy_env():
    out = {}
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "NO_PROXY", "no_proxy"):
        v = os.environ.get(k)
        if v:
            if "@" in v:  # never print credentials
                head, _, tail = v.partition("@")
                v = head.split("//")[0] + "//***@" + tail
            out[k] = v
    return out


def open_ports(ports):
    live = []
    for p in ports:
        s = socket.socket()
        s.settimeout(0.15)
        try:
            if s.connect_ex(("127.0.0.1", p)) == 0:
                live.append(p)
        finally:
            s.close()
    return live


def find_token(explicit):
    if explicit:
        return explicit, "--token"
    for k in ("GH_TOKEN", "GITHUB_TOKEN"):
        if os.environ.get(k):
            return os.environ[k].strip(), f"env {k}"
    for p in TOKEN_FILES:
        f = Path(os.path.expanduser(p))
        if f.is_file():
            t = f.read_text(encoding="utf-8", errors="replace").strip()
            if t:
                return t, str(f)
    return "", ""


def api(token, path):
    url = "https://api.github.com" + path
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "workbuddy-gh-doctor")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with opener(True).open(req, timeout=25) as r:
            return r.status, json.loads(r.read().decode() or "{}"), dict(r.headers)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        try:
            body = json.loads(body)
        except Exception:
            body = {"message": body[:200]}
        return e.code, body, dict(e.headers)
    except Exception as e:
        return 0, {"message": str(e)[:120]}, {}


def git(*args):
    import subprocess
    try:
        r = subprocess.run(["git", *args], capture_output=True, text=True, timeout=15)
        return r.stdout.strip()
    except Exception:
        return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", help="owner/name to check write access on")
    ap.add_argument("--token", help="token to verify (else env or token file)")
    ap.add_argument("--token-file", help="path to a file holding a token")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--timeout", type=int, default=12)
    args = ap.parse_args()

    if args.token_file:
        args.token = Path(os.path.expanduser(args.token_file)).read_text(encoding="utf-8").strip()

    report = {"proxy_env": proxy_env(), "live_ports": open_ports(PROXY_PORTS), "probes": [], "token": {}, "repo": {}, "git": {}}

    for host, path, why in HOSTS:
        via = probe(host, path, True, args.timeout)
        direct = probe(host, path, False, args.timeout)
        route = "either"
        if via["status"] == 0 and direct["status"] != 0:
            route = "direct only"
        elif via["status"] != 0 and direct["status"] == 0:
            route = "proxy only"
        elif via["status"] == 0 and direct["status"] == 0:
            route = "BLOCKED"
        report["probes"].append({"host": host, "path": path, "why": why,
                                 "proxy": via, "direct": direct, "route": route})

    token, src = find_token(args.token)
    if token:
        st, me, hdrs = api(token, "/user")
        report["token"] = {"source": src, "status": st,
                           "login": me.get("login", ""),
                           "scopes": hdrs.get("x-oauth-scopes", ""),
                           "error": "" if st == 200 else me.get("message", "")}
    else:
        report["token"] = {"source": "", "status": 0, "login": "", "scopes": "",
                           "error": "no token found"}

    if args.repo and "/" in args.repo and report["token"]["status"] == 200:
        st, repo, _ = api(token, f"/repos/{args.repo}")
        if st == 200:
            perms = repo.get("permissions", {})
            report["repo"] = {"full_name": repo.get("full_name", args.repo),
                              "default_branch": repo.get("default_branch", ""),
                              "private": repo.get("private"),
                              "can_push": bool(perms.get("push")),
                              "can_admin": bool(perms.get("admin"))}
        else:
            report["repo"] = {"error": f"{st} {repo.get('message', '')}"}

    report["git"] = {
        "version": git("--version"),
        "user.name": git("config", "--global", "user.name"),
        "user.email": git("config", "--global", "user.email"),
        "credential.helper": git("config", "--global", "credential.helper"),
        "proxy_for_github": git("config", "--global", "--get", "http.https://github.com.proxy"),
        "global_proxy": git("config", "--global", "--get", "http.proxy"),
    }

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if any(p["host"] == "api.github.com" and p["route"] != "BLOCKED" for p in report["probes"]) else 1

    # ---- human report ----
    print("GitHub doctor")
    print("=" * 78)
    print("[1] proxy handed to tools by the shell")
    if report["proxy_env"]:
        for k, v in report["proxy_env"].items():
            print(f"    {k:<12} {v}")
    else:
        print("    none")
    print(f"    local ports listening: {', '.join(map(str, report['live_ports'])) or 'none'}")

    print("\n[2] endpoints (status/latency ms, 0 = could not connect)")
    print(f"    {'host':<30}{'via proxy':<16}{'direct':<16}route")
    for p in report["probes"]:
        def fmt(x):
            return f"{x['status']}/{x['ms']}" + (f" {x['err']}" if x["err"] else "")
        label = p["host"] + ("" if p["path"] == "/" else p["path"])
        print(f"    {label:<30}{fmt(p['proxy']):<16}{fmt(p['direct']):<16}{p['route']}")

    print("\n[3] identity")
    t = report["token"]
    if t["status"] == 200:
        print(f"    token from {t['source']}: {t['login']}")
        scopes = t["scopes"]
        print(f"    scopes: {scopes}" if scopes else
              "    scopes: not reported in headers (device-flow and fine-grained tokens often omit it; "
              "trust the repo permission check below)")
    elif t["source"]:
        print(f"    token from {t['source']} rejected: {t['error']}")
    else:
        print("    no token found (env GH_TOKEN / GITHUB_TOKEN, ~/.workbuddy/gh_token, --token)")

    if report["repo"]:
        r = report["repo"]
        if "error" in r:
            print(f"\n[4] repo {args.repo}: {r['error']}")
        else:
            print(f"\n[4] repo {r['full_name']} (branch {r['default_branch']}, "
                  f"{'private' if r['private'] else 'public'}): push={r['can_push']} admin={r['can_admin']}")

    print("\n[5] git config")
    for k, v in report["git"].items():
        print(f"    {k:<18} {v or '(unset)'}")

    print("\n[6] verdict")
    blocked = [p["host"] for p in report["probes"] if p["route"] == "BLOCKED"]
    direct_only = [p["host"] for p in report["probes"] if p["route"] == "direct only"]
    proxy_only = [p["host"] for p in report["probes"] if p["route"] == "proxy only"]
    if blocked:
        print(f"    unreachable on both routes: {', '.join(sorted(set(blocked)))} -> nothing you can configure fixes this")
    if direct_only:
        print(f"    proxy is broken for: {', '.join(sorted(set(direct_only)))} -> connect without proxy")
        print("       git:  git config --global http.https://github.com.proxy \"\"")
        print("       python: urllib.request.build_opener(urllib.request.ProxyHandler({}))")
        print("       shell: set NO_PROXY=github.com and retry")
    if proxy_only:
        print(f"    proxy required for: {', '.join(sorted(set(proxy_only)))} -> keep the proxy for these")
    if not blocked and not direct_only and not proxy_only:
        print("    all endpoints reachable both ways")
    if t["status"] != 200:
        print("    no usable token -> device login (scripts/device_login.py) or a classic PAT with repo scope")
    elif report["repo"] and not report["repo"].get("can_push", True):
        print("    token can read that repo but not push -> wrong account or wrong scope")
    return 0


if __name__ == "__main__":
    sys.exit(main())
