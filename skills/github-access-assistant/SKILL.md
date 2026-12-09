---
name: github-access-assistant
description: 当需要连接 GitHub、排查 GitHub 连不上/克隆失败/推送失败、配置代理、用设备码或 PAT 登录、把本地技能或项目发布到 GitHub 仓库、更新已有仓库子目录、下载 Release 资产时使用。覆盖连通性诊断（逐域名对比代理与直连）、身份与权限核对（401/403/404 的真实含义）、无需 git 的整目录单次提交、以及克隆与代理的定向配置。触发词：GitHub 连不上、克隆失败、push 失败、403、401、设备码、token、上架、发布技能、更新仓库、release 下载、github.com 打不开。
agent_created: true
---

# GitHub 直连与发布助手

三层能力，按顺序用：**先诊断，再登录，最后发布**。跳过诊断直接发布，是过去所有失败的原因。

## 一、诊断（每次先跑这个）

```bash
python scripts/gh_doctor.py                       # 六个端点 × 代理/直连，共 12 次探测
python scripts/gh_doctor.py --repo owner/name     # 附加：这个身份能不能往这个仓库写
python scripts/gh_doctor.py --json                # 机器可读
```

它回答五件事：shell 给工具塞了哪个代理；每个 GitHub 域名走代理和直连各自的结果；token 属于谁、带什么 scope；该身份对目标仓库有没有 `push` 权限；git 全局配置里有没有会静默生效的坑。

**关键结论（2026-12-09 本机实测，务必先看）**

| 域名 | 经代理 | 直连 | 用途 |
|---|---|---|---|
| `api.github.com` | 200 | 200 | 建库、提交、读仓库（发布走这里） |
| `github.com` | 时通时断（多次 `CONNECT 502`） | 200 | 设备码登录、网页、Release 下载 |
| `codeload.github.com` | 301 | 301 | tarball/zipball |
| `objects.githubusercontent.com` | 404（可达） | 404（可达） | Release 资产实体 |
| `raw.githubusercontent.com` | 000 | 000 | 两边都不通 |

代理对 `github.com` 的 CONNECT 会间歇返回 502（同一分钟里可能一次 502、一次 200），而直连稳定 200。所以：**登录类请求一律先直连**，API 类请求走代理即可。这张表是会变的历史快照，判断依据永远是 `gh_doctor.py` 的当场实测。

## 二、登录（不贴 token）

```bash
python scripts/device_login.py                 # 打印 8 位码，等待确认，token 存 0600
python scripts/device_login.py --scope repo,workflow
python scripts/device_login.py --status        # 查已存 token 的身份与 scope
```

设备码请求默认先直连、失败再走代理，因此不受上面那个 502 影响。用户只需在浏览器打开 `https://github.com/login/device` 输入码。

三条铁律：
1. **浏览器里登录的账号必须是仓库所有者**。本机浏览器是 `xiaoyuerslq1974`，而 WorkBuddy 的 GitHub 连接器授权在 `xiaoyuer1974`，两者不是一个人。
2. **不要把 token 贴进聊天**。用设备码；实在要 PAT，让用户存进文件再传路径。
3. 授权应用可在 `https://github.com/settings/applications` 撤销，token 文件在 `~/.workbuddy/gh_token`（0600）。

## 三、发布（不用 git 也能提交）

```bash
# 预览
python scripts/publish_tree.py --repo xiaoyuerslq1974/xiaoshitou1974 \
    --dir ~/.workbuddy/skills/my-skill --prefix skills/my-skill --dry-run

# 提交（token 自动取 ~/.workbuddy/gh_token）
python scripts/publish_tree.py --repo xiaoyuerslq1974/xiaoshitou1974 \
    --dir ~/.workbuddy/skills/my-skill --prefix skills/my-skill \
    --message "my-skill v1.0"
```

做的事：逐文件上传 blob（二进制自动 base64）→ 一个 tree → 一个 commit 接在现有 head 之后 → 移动 ref → **回读远程 tree 逐个比对 sha**，全部一致才返回 0。

- `--repo owner/name` 追加到已有仓库；只给名字则在当前身份名下新建仓库。
- `--prefix` 是子目录。技能发布约定：`xiaoyuerslq1974/xiaoshitou1974` 的 `skills/<技能名>/`。
- 超过 `--max-file-mb`（默认 5）的文件会被跳过并打印出来，避免把 10 MB 的 exe 塞进仓库；确实要传用 `--include-large`。

## 四、克隆与代理

```bash
python scripts/git_proxy.py --show              # 看 scoped 与全局代理键
python scripts/git_proxy.py --bypass --apply    # github.com 直连，其他域名照旧走代理
python scripts/git_proxy.py --check             # 真实 clone 一个公开库验证
python scripts/git_proxy.py --set http://127.0.0.1:7890 --apply
```

只写 `http.https://github.com.proxy` 这类**按域名**的键，不动全局 `http.proxy`，随时 `--unset --apply` 还原。默认只打印不落盘，必须显式 `--apply`。

## 五、GUI 助手（可选，仅 Windows）

`scripts/launch_github_assistant.ps1` 启动本地 EXE：自动探测代理端口、测四端点延迟与出口 IP、给 `git clone` 注入代理、下载 Release 资产（断点续传 + SHA256）。未签名（Authenticode=NotSigned），首次运行会触发 SmartScreen。它的能力已被上面的 CLI 覆盖，只在需要用图形界面看出口 IP 或断点续传大资产时才用。详见 `references/usage.md`。

## 权限矩阵（踩过的坑）

| 路径 | 能不能建库 | 能不能写仓库 | 说明 |
|---|---|---|---|
| WorkBuddy GitHub 连接器 | 否（403） | 否（403） | GitHub App 只有内容读权限，`xiaoyuer1974` 身份 |
| 设备码 / PAT（classic, `repo`） | 能 | 能 | 推荐，`publish_tree.py` 走这条 |
| 浏览器网页上传 | 能 | 能 | 只能逐文件点，十几个文件就很痛苦 |
| `git push` | 能 | 能 | 需要 `git_proxy.py --check` 先证明连通 |

403 `Resource not accessible by integration` 是连接器权限不足，不是 token 坏了；401 `Bad credentials` 才是凭据本身无效；404 在"仓库私有但无权限"时也会返回，别当成不存在。

## 边界

不内置代理节点，不保证连通，不改 hosts，不静默改系统代理；`git_proxy.py` 只写按域名的键且可还原。下载 Release 只走 GitHub 官方 HTTPS 地址，不用第三方镜像。设备码流程用的是 GitHub CLI 的公开 client id，授权可随时在设置页撤销。

细节见 `references/troubleshooting.md`（症状→原因→处置）与 `references/auth-and-publish.md`（认证与发布全流程）。
