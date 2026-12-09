# github-access-assistant

A WorkBuddy skill for the part of GitHub work that keeps failing: **getting a connection, proving which identity you are, and publishing a folder without git.**

Three layers, used in that order. Skipping the diagnosis is what caused every failure this skill was written to fix.

## What it does

| Layer | Script | Answers |
|---|---|---|
| Diagnose | `scripts/gh_doctor.py` | Which proxy is injected? Each GitHub host through proxy vs direct? Whose token is it, with which scopes? Can that identity push to this repo? Any silent git config traps? |
| Log in | `scripts/device_login.py` | Prints an 8-digit code, waits for browser approval, stores the token at `~/.workbuddy/gh_token` with 0600. No token pasting. |
| Publish | `scripts/publish_tree.py` | Uploads a folder to any repo subdirectory in one commit via the Git Data API, then reads the remote tree back and compares every blob sha. |
| Clone/proxy | `scripts/git_proxy.py` | Sets a per-host proxy key (`http.https://github.com.proxy`), or bypasses the proxy for github.com only, then proves it with a real clone. |
| GUI (optional) | `assets/GitHubDirectAssistant.exe` | Existing Windows helper: proxy port scan, endpoint latency plus egress IP, release download with resume and SHA256. Unsigned; needs SmartScreen approval. |

## Why it is like this

On this machine `api.github.com` goes through the local proxy fine, but `github.com` intermittently answers `CONNECT tunnel failed, response 502` through the same proxy while a **direct** connection returns 200. Device-code login and web pages need `github.com`; REST publishing needs `api.github.com`. One blanket proxy setting therefore cannot work, which is why the doctor tests every host twice and why `device_login.py` tries direct first.

The WorkBuddy GitHub connector is a GitHub App installed on a *different* account (`xiaoyuer1974`). It can read but returns 403 on creating or writing repositories — that is a permission fact, not a broken token. Publishing therefore uses the device-flow token of the account that actually owns the repo (`xiaoyuerslq1974`).

## Install

Copy this folder to `~/.workbuddy/skills/github-access-assistant/`. Python 3.8+ standard library only; no packages, no `git` binary required for publishing.

## Quick start

```bash
python scripts/gh_doctor.py                       # 12 probes, ~10 s
python scripts/device_login.py                    # enter the code in a browser
python scripts/publish_tree.py --repo owner/name --dir ./my-skill \
    --prefix skills/my-skill --dry-run            # then drop --dry-run
```

## Files

```
SKILL.md                        what the agent reads first
scripts/gh_doctor.py            connectivity + identity + permission report, --json
scripts/device_login.py         device flow, token file, --status
scripts/publish_tree.py         one-commit folder publish with remote verification
scripts/git_proxy.py            per-host proxy for git, --check does a real clone
scripts/launch_github_assistant.ps1   starts the optional GUI
references/troubleshooting.md    symptom -> cause -> action, from real incidents
references/auth-and-publish.md   auth matrix, device flow, publish, rollback
references/usage.md             GUI walkthrough
CHANGELOG.md                    v1.0 -> v2.0
```

## Boundaries

No bundled proxy nodes, no guaranteed connectivity, no hosts edits, no hidden system-proxy changes, no third-party mirrors. `git_proxy.py` writes only per-host keys and is reversible with `--unset --apply`. Release downloads use GitHub HTTPS URLs only.

## License

MIT — see `LICENSE`.
