#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Point git at (or away from) a proxy for github.com only.

Global `http.proxy` is a blunt instrument: it sends every host through the proxy, and on
this machine the proxy answers 502 for github.com CONNECT while api.github.com goes
through fine. The scoped key `http.https://github.com.proxy` overrides the global one for
one host only, so git can go direct to github.com while other hosts keep the proxy.

    python git_proxy.py --show
    python git_proxy.py --bypass            # print the commands (safe default)
    python git_proxy.py --bypass --apply
    python git_proxy.py --check             # real clone test after the change
    python git_proxy.py --unset --apply     # back to inherited behaviour
"""
import argparse
import os
import subprocess
import sys
import tempfile

HOST = "https://github.com"
KEYS = [f"http.{HOST}.proxy", f"https.{HOST}.proxy"]
TEST_REPO = "https://github.com/octocat/Hello-World.git"


def git(*args, cwd=None):
    r = subprocess.run(["git", *args], capture_output=True, text=True, cwd=cwd, timeout=120)
    return r.returncode, (r.stdout + r.stderr).strip()


def show():
    for k in KEYS:
        code, out = git("config", "--global", "--get", k)
        print(f"{k:<44} {out if code == 0 and out else '(unset)'}")
    for k in ("http.proxy", "https.proxy"):
        code, out = git("config", "--global", "--get", k)
        print(f"{k:<44} {out if code == 0 and out else '(unset)'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--set", metavar="URL", help="e.g. http://127.0.0.1:7890")
    ap.add_argument("--bypass", action="store_true", help="empty value: go direct for github.com")
    ap.add_argument("--unset", action="store_true")
    ap.add_argument("--apply", action="store_true", help="actually run git config (default: print only)")
    ap.add_argument("--check", action="store_true", help="clone a public repo to /tmp to prove it works")
    args = ap.parse_args()

    if args.show or not (args.set or args.bypass or args.unset or args.check):
        show()
        return 0

    cmds = []
    if args.set:
        cmds = [("config", "--global", k, args.set) for k in KEYS]
    elif args.bypass:
        cmds = [("config", "--global", k, "") for k in KEYS]
    elif args.unset:
        cmds = [("config", "--global", "--unset-all", k) for k in KEYS]

    for c in cmds:
        printable = " ".join(f'"{x}"' if x == "" else x for x in c)
        if args.apply:
            code, out = git(*c)
            print(("ok   " if code in (0, 5) else "fail ") + printable + (f"  [{out}]" if out else ""))
        else:
            print("git " + printable)

    if not args.apply and cmds:
        print("\n(add --apply to write these)")

    if args.check:
        tmp = tempfile.mkdtemp(prefix="ghcheck-")
        print(f"\nclone test into {tmp}")
        code, out = git("clone", "--depth", "1", TEST_REPO, os.path.join(tmp, "hw"))
        print(("PASS  " if code == 0 else "FAIL  ") + (out.splitlines()[-1] if out else ""))
        if code != 0:
            print("  -> try: python git_proxy.py --bypass --apply   (or --set http://127.0.0.1:<port>)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
