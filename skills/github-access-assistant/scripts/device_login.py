#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Log in to GitHub with a device code, no token typing and no client secret.

Runs the OAuth device flow against github.com (the same public client id `gh auth login`
uses). Every request tries direct first and falls back to the proxy, because on this
machine the injected proxy intermittently answers 502 for github.com CONNECT while a
direct TLS handshake sometimes times out. A single hiccup must not kill a login the user
is halfway through, so network errors inside the polling loop are counted and retried
instead of raised.

    python device_login.py                      # prints a code, waits, saves the token
    python device_login.py --scope repo,workflow
    python device_login.py --token-out ~/.workbuddy/gh_token
    python device_login.py --status             # just show who the stored token is

The saved token is written with 0600 permissions and never printed.
"""
import argparse
import json
import os
import stat
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

CLIENT_ID = "178c6fc778ccc68e1d6a"   # GitHub CLI public client id
CODE_URL = "https://github.com/login/device/code"
TOKEN_URL = "https://github.com/login/oauth/access_token"
DEFAULT_OUT = "~/.workbuddy/gh_token"


class NetError(Exception):
    """Both routes failed for one request."""


def openers():
    yield "direct", urllib.request.build_opener(urllib.request.ProxyHandler({}))
    yield "proxy", urllib.request.build_opener()


def post_form(url, fields, timeout=20):
    """POST a form, direct then proxy. Returns (parsed JSON body, route label)."""
    data = urllib.parse.urlencode(fields).encode()
    errors = []
    for label, op in openers():
        req = urllib.request.Request(url, data=data, headers={"Accept": "application/json"})
        try:
            with op.open(req, timeout=timeout) as r:
                return json.loads(r.read().decode()), label
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            try:
                return json.loads(body), label      # OAuth errors come back with a body
            except Exception:
                errors.append(f"{label}: HTTP {e.code}")
        except Exception as e:
            errors.append(f"{label}: {type(e).__name__}")
    raise NetError("; ".join(errors))


def api_user(token):
    for _, op in openers():
        req = urllib.request.Request("https://api.github.com/user")
        req.add_header("Authorization", f"Bearer {token}")
        req.add_header("Accept", "application/vnd.github+json")
        try:
            with op.open(req, timeout=20) as r:
                return json.loads(r.read().decode()), dict(r.headers)
        except Exception:
            continue
    return None, {}


def save_token(token, path):
    p = Path(os.path.expanduser(path))
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(token, encoding="utf-8")
    try:
        os.chmod(p, stat.S_IRUSR | stat.S_IWUSR)
    except Exception:
        pass
    return p


def request_code(scope):
    last = ""
    for attempt in range(1, 7):
        try:
            code, route = post_form(CODE_URL, {"client_id": CLIENT_ID, "scope": scope}, timeout=25)
            return code, route
        except NetError as e:
            last = str(e)
            print(f"  github.com not reachable ({attempt}/6): {last}", flush=True)
            time.sleep(4)
    raise SystemExit(
        "cannot request a device code.\n"
        f"  {last}\n"
        "  try: python scripts/gh_doctor.py      (see which route works right now)\n"
        "  or fall back to a classic PAT: python scripts/publish_tree.py --token <file> ...")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scope", default="repo", help="comma separated, default: repo")
    ap.add_argument("--token-out", default=DEFAULT_OUT)
    ap.add_argument("--status", action="store_true", help="only report the stored token")
    ap.add_argument("--timeout", type=int, default=900)
    args = ap.parse_args()

    if args.status:
        p = Path(os.path.expanduser(args.token_out))
        if not p.is_file():
            print(f"no token at {p}")
            return 1
        me, hdrs = api_user(p.read_text(encoding="utf-8").strip())
        if not me:
            print("stored token is not accepted by api.github.com")
            return 1
        print(f"login: {me.get('login')}  scopes: {hdrs.get('x-oauth-scopes', '(fine-grained)')}")
        return 0

    code, route = request_code(args.scope)
    print(f"code:      {code['user_code']}", flush=True)
    print(f"open:      {code['verification_uri']}", flush=True)
    print(f"expires:   {code.get('expires_in', 900)}s   (request went {route})", flush=True)
    print("enter the code, approve, and leave this running.\n", flush=True)

    interval = max(int(code.get("interval", 5)), 5)
    deadline = time.time() + min(args.timeout, int(code.get("expires_in", 900)))
    hiccups = 0
    while time.time() < deadline:
        time.sleep(interval)
        try:
            payload, _ = post_form(TOKEN_URL, {
                "client_id": CLIENT_ID,
                "device_code": code["device_code"],
                "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
            })
            hiccups = 0
        except NetError as e:
            hiccups += 1
            print(f"  network hiccup {hiccups}: {e}", flush=True)
            if hiccups >= 15:
                print("giving up after 15 consecutive network failures; the code stays valid for "
                      "the rest of its window, so a fresh run with a fresh code is the safe move.")
                return 1
            time.sleep(min(interval * hiccups, 30))
            continue

        err = payload.get("error")
        if err == "authorization_pending":
            continue
        if err == "slow_down":
            interval += 5
            continue
        if err in ("expired_token", "access_denied", "device_flow_disabled", "incorrect_client_credentials"):
            print(f"FAILED: {err}")
            return 1
        token = payload.get("access_token")
        if token:
            me, hdrs = api_user(token)
            path = save_token(token, args.token_out)
            who = me.get("login", "?") if me else "?"
            scopes = hdrs.get("x-oauth-scopes", payload.get("scope", ""))
            print(f"APPROVED as {who}  scopes: {scopes}")
            print(f"token saved to {path} (0600, not printed)")
            print("revoke later at https://github.com/settings/applications")
            return 0
        print(f"unexpected payload: {payload}")
    print("TIMED OUT waiting for approval")
    return 2


if __name__ == "__main__":
    sys.exit(main())
