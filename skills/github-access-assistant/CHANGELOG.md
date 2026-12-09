# Changelog

## v2.0.2 — 2026-12-09

- `gh_doctor.py` no longer prints "(fine-grained token, no classic scopes)" for a device-flow
  token that simply omits the `x-oauth-scopes` header: it now says the header was not reported
  and points at the repo permission check, which is the fact that matters.

## v2.0.1 — 2026-12-09

Bug found by using it, ten minutes after v2.0 shipped.

### Fixed
- `device_login.py` died on a single transient network error during polling. One aborted
  request raised `NetError`, which surfaced as `cannot reach .../access_token` and killed a
  login the user was halfway through (observed: direct handshake timed out while the proxy
  route also stalled, 6m48s into a 15-minute window). Now: the code request retries 6 times,
  the polling loop counts consecutive failures and backs off (5s…30s) up to 15 in a row
  before giving up, and every message flushes so a background run shows the code at once.
- `device_login.py` printed nothing when piped/backgrounded (block-buffered stdout).

### Note on the network, for whoever reads this next
`api.github.com` and `github.com` fail independently. Measured tonight: `api` 200 on both
routes while `github.com` returned 000 on both routes for minutes at a time. Publishing only
needs `api`; getting a token needs `github.com`. So "can I publish" and "can I log in" are
two different questions, which is why `gh_doctor.py` prints them separately.

## v2.0 — 2026-12-09

Rebuilt around what actually failed on 2026-12-08/09, not around what the GUI could do.
The old skill answered "is GitHub reachable"; every real failure was either "which identity
am I" or "how do I write to the repo". Those are now first-class.

### Added
- `scripts/gh_doctor.py` — probes six endpoints **twice** (through the injected proxy and
  direct), reports latency and a short error class (`tunnel-502`, `tls-eof`, `reset`,
  `timeout`), then checks token identity and scopes, `push` permission on a target repo,
  and the git config keys that silently break clone/push. `--json` for automation.
- `scripts/device_login.py` — full OAuth device flow in one command: request code, print
  it, poll with `interval`/`slow_down` backoff, verify identity, write token with 0600,
  `--status` to inspect the stored token. Requests go direct first, proxy second.
- `scripts/publish_tree.py` — folder → one commit in any repo subdirectory via the Git Data
  API. Binary-safe (base64), `--prefix`, `--dry-run`, per-file size guard (5 MB default,
  `--include-large` to override), and a mandatory read-back that compares every blob sha.
- `scripts/git_proxy.py` — per-host proxy keys for `github.com` only, `--bypass`, `--unset`,
  print-only by default, `--check` runs a real `git clone` to prove the change.
- `references/troubleshooting.md` — 20 symptom/cause/action rows taken from real incidents.
- `references/auth-and-publish.md` — the two-identity matrix, device flow internals, publish
  sequence, post-publish checks, rollback.
- `README.md`, `LICENSE` (MIT), `.gitignore`.

### Changed
- `SKILL.md` rewritten: diagnose → log in → publish, with a measured endpoint table and a
  permission matrix. The GUI is demoted to an optional section.
- Recorded the root cause found today: the injected proxy intermittently answers
  `CONNECT tunnel failed, response 502` for `github.com` while a direct connection gets 200,
  and `api.github.com` works through the same proxy. One global proxy setting cannot serve
  both, which is why the old advice ("just set http.proxy") kept failing.

### Known limits
- `raw.githubusercontent.com` is unreachable on both routes in this network; use the
  contents API instead.
- `publish_tree.py` does not delete files that were removed locally; it only adds/updates.
- Quote/secret safety: never paste a token into chat; `device_login.py` exists so you don't
  have to.

## v1.0 — 2026-12-08

Initial release. Windows GUI helper (`GitHubDirectAssistant.exe`, unsigned, 10.3 MB,
SHA256 `5af2f401...e161`) for proxy port scanning, four-endpoint latency and egress IP,
`git clone` proxy injection, and release asset download with resume and SHA256.
