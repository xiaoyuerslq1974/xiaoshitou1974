# Publishing This Skill to GitHub

The skill lives in the user's own GitHub repository, next to other skills:

```
xiaoyuerslq1974/xiaoshitou1974
└── skills/
    ├── book-note-popular/          # Chinese edition
    └── book-note-popular-en/       # this skill
```

Publishing means **updating that subdirectory**, not creating a repository.

## Auth: what works and what does not

| Route | Can read | Can create repo | Can write here | Verdict |
|---|---|---|---|---|
| WorkBuddy GitHub connector | yes | no (403) | no (403) | read-only for this repo |
| `git push` over HTTPS | — | — | needs a credential | github.com is intermittent on this machine |
| Personal access token (classic) | yes | yes | yes | works, but the user must copy a 40-char secret by hand — typos are the usual failure |
| **Device flow + REST** | yes | yes | yes | **preferred**: no secret typing, ~10 s of user time |

Two facts worth remembering:

- The connector is installed under a *different* GitHub account than the repo owner
  (`xiaoyuer1974` vs `xiaoyuerslq1974`). Every write returns
  `403 Resource not accessible by integration`, and `create_repository` does too.
  Reading public repos works fine.
- `api.github.com` is reachable through the machine's HTTP proxy; `github.com` web
  pages come and go (502 / blank). Always do the heavy lifting over the API, not the
  web UI.

## Procedure (device flow)

1. **Request a code** (GitHub CLI's public OAuth client id; the same flow `gh auth login`
   runs, no client secret involved):

   ```bash
   curl -sS -X POST https://github.com/login/device/code \
     -H "Accept: application/json" \
     -d "client_id=178c6fc778ccc68e1d6a&scope=repo"
   ```

   Returns `user_code` (e.g. `25C4-EB24`), `device_code`, `expires_in` (900 s).

2. **Ask the user to approve** at `https://github.com/login/device`, entering that code.
   They must be signed in as the **repo owner** — approving with another account yields
   a valid token that still cannot write to the repo.

3. **Poll** (script: `device_login.py`): POST the `device_code` to
   `https://github.com/login/oauth/access_token` with
   `grant_type=urn:ietf:params:oauth:grant-type:device_code`; handle
   `authorization_pending` / `slow_down`; save the token to a file, never to the chat log.
   Delete the file after use.

4. **Publish** with `gh_publish.py`:

   ```bash
   python gh_publish.py --token "$T" \
     --dir "<skill folder>" \
     --repo xiaoshitou1974 \
     --prefix skills/book-note-popular-en \
     --message "book-note-popular-en vX.Y: <what changed>"
   ```

   The script creates the repo if missing, then uploads each file as a blob, builds a
   tree on top of the branch's current tree (`base_tree`), commits with the existing
   head as parent, and fast-forwards the ref. History stays linear; nothing is rewritten.

5. **Verify** — three cheap checks:
   - `GET /repos/{owner}/{repo}/commits?per_page=2` → new commit on top of the old head;
   - `GET .../contents/skills/<skill>` → expected files and sizes;
   - fetch `SKILL.md` and diff against the local copy (remote bytes may be slightly
     smaller: CRLF → LF on upload).

## Traps

| Symptom | Cause | Fix |
|---|---|---|
| `403 Resource not accessible by integration` | connector app, not the repo owner | use device flow |
| `401 Bad credentials` | token mistyped / revoked / placeholder | re-issue, copy all 40 chars |
| `422` on create | repo already exists | expected; the script falls back to reuse |
| Web page blank / 502 | `github.com` flaky through the proxy | work over `api.github.com` |
| Size mismatch after upload | CRLF in the working copy | harmless |
| Pushed to the wrong account | approved the device code while signed in as someone else | check `GET /user` before publishing |

## Hygiene

- Never paste a token into the conversation; if one leaks, revoke it immediately.
- After publishing, the user can revoke the OAuth authorization at
  Settings → Applications → GitHub CLI. Revoking does not affect the repository.
- Rollback, if ever needed: `PATCH /repos/{owner}/{repo}/git/refs/heads/main` with the
  previous commit SHA and `force: true` — only with explicit user confirmation.
- Keep the local skill folder, the `D:\WorkBuddy技能库\` zip and the GitHub copy in sync;
  all three are meant to hold byte-identical content.
