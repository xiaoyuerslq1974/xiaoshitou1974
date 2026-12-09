# 认证与发布全流程

## 1. 为什么需要两条路

本机有两套互不相干的 GitHub 身份：

| 身份 | 来源 | 能做什么 |
|---|---|---|
| `xiaoyuer1974` | WorkBuddy GitHub 连接器（GitHub App） | `/user`、读公开仓库、读已安装仓库内容；**建库 403、写库 403** |
| `xiaoyuerslq1974` | 浏览器里登录的账号，拥有 `xiaoshitou1974` 仓库 | 网页上能做任何事；CLI 需要它自己的 token |

所以"连接器连上了"不等于"能发布"。发布一定要拿到所有者账号的 token。

## 2. 设备码登录（首选）

```bash
python scripts/device_login.py                    # 默认 scope=repo，存 ~/.workbuddy/gh_token
python scripts/device_login.py --status           # 核对 login 与 scopes
```

流程：请求 `https://github.com/login/device/code` 拿到 8 位码 → 打印 → 用户浏览器打开 `https://github.com/login/device` 输入并授权 → 脚本轮询 `https://github.com/login/oauth/access_token` → 成功后写入 token 文件（0600）并打印 `login` 与 scope。

要点：

- 用的是 GitHub CLI 的公开 client id `178c6fc778ccc68e1d6a`，无 client secret。
- 请求**先直连再走代理**：本机代理对 `github.com` 的 CONNECT 会间歇 502，直连反而稳定。
- 码有效期 15 分钟，脚本按 `interval` 轮询，`slow_down` 会自动退避。
- 撤销：`https://github.com/settings/applications` → GitHub CLI → Revoke。

## 3. PAT（备选）

Classic PAT：`Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate new token`，勾 `repo`（要建私有库）或 `public_repo`（只发公开库），有效期尽量短。

- 长度必须 40 位、`ghp_` 开头、无空格。13 位的字符串必然是占位符，别浪费一次 401。
- 用文件传递，不要贴在聊天里：`device_login.py` 认 `~/.workbuddy/gh_token`，`publish_tree.py` 也自动读它。
- fine-grained token 需要显式授予目标仓库的 `Contents: Read and write`，且 `x-oauth-scopes` 头为空，别误判成"没有 scope"。

## 4. 发布一个技能目录

仓库约定：`xiaoyuerslq1974/xiaoshitou1974`，每个技能放 `skills/<技能名>/`。

```bash
python scripts/publish_tree.py \
  --repo xiaoyuerslq1974/xiaoshitou1974 \
  --dir ~/.workbuddy/skills/github-access-assistant \
  --prefix skills/github-access-assistant \
  --message "github-access-assistant v2.0: CLI doctor, device login, API publish" \
  --dry-run
```

去掉 `--dry-run` 即提交。脚本行为：

1. 收集文件，跳过 `__pycache__`、`.git`、`*.zip`，超过 5 MB 的默认跳过并打印；
2. 每个文件 `POST /git/blobs`（UTF-8 直接传，二进制自动 base64）；
3. `GET /git/refs/heads/main` → 有则取 head 与 base_tree，无则作为首个提交；
4. `POST /git/trees`（带 `base_tree`）→ `POST /git/commits` → 建 ref 或 `PATCH` 移动 ref（不 force）；
5. `GET /git/trees/{commit}?recursive=1` 回读，逐个比对 sha，全中才返回 0。

## 5. 提交后必查

```bash
python scripts/gh_doctor.py --repo xiaoyuerslq1974/xiaoshitou1974   # push=true
curl -s -H "Authorization: Bearer $(cat ~/.workbuddy/gh_token)" \
  "https://api.github.com/repos/xiaoyuerslq1974/xiaoshitou1974/commits?per_page=1"
```

三份副本保持字节一致：本地技能目录、`D:\WorkBuddy技能库\<name>.zip`、GitHub 的 `skills/<name>/`。注意远程按 LF 存储，Windows 本地是 CRLF 时字节数会略小，正文一致即可（用内容比对，不比字节数）。

## 6. 回滚

- 单个文件回滚：`PUT /repos/{o}/{r}/contents/{path}` 用旧 blob 的 sha 作为 `sha` 参数，或重新 `publish_tree.py` 提交旧版本目录。
- 整个提交回滚：`POST /repos/{o}/{r}/git/refs/heads/main` 指向旧 commit 的 sha（等价 `git reset --hard`，但保留历史更安全的是再提交一次反向改动）。
- ref 被强制移动过：`GET /repos/{o}/{r}/events` 或 `commits?per_page=100` 里找旧 sha。
