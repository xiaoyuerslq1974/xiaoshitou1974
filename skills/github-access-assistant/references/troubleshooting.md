# 症状 → 原因 → 处置

先用 `python scripts/gh_doctor.py` 拿到事实，再对表。下面每一条都来自 2026-12-08/09 的真实故障记录。

## 一、连接层

| 症状 | 真正原因 | 处置 |
|---|---|---|
| `CONNECT tunnel failed, response 502` | 本机代理（`127.0.0.1:51646` 是 WorkBuddy 给工具注入的那个）对 `github.com` 的 CONNECT 时通时断；同一时刻 `api.github.com` 正常 | 直连该域名：`git_proxy.py --bypass --apply`；Python 用 `ProxyHandler({})`；shell 里 `NO_PROXY=github.com` |
| `curl` 返回 `000` | 连接没建立（TLS EOF、被 reset、超时），不是 HTTP 错误 | 看 `gh_doctor.py` 的 err 列：`tls-eof` / `reset` / `timeout` 分别对应干扰、重置、超时 |
| 打开 github.com 白屏 | 浏览器走了失效代理链路，而 CLI 走另一条 | 浏览器与管理网络分开验证，别用浏览器结果推断 CLI 结果 |
| `raw.githubusercontent.com` 两边都不通 | 这个域名在本网络被整段阻断 | 用 `api.github.com/repos/{o}/{r}/contents/{path}` 取文件内容，或 `publish_tree.py` 回读 tree 校验 |
| 全局 `http.proxy` 存在 | 所有域名被一起塞进代理 | 删全局键，改用按域名的 `http.https://github.com.proxy` |

## 二、身份层

| 症状 | 真正原因 | 处置 |
|---|---|---|
| 401 `Bad credentials` | 凭据本身无效：字符不全、含空格、已过期或已吊销 | 重新生成；**不要**在聊天里贴 token，用 `device_login.py` |
| 403 `Resource not accessible by integration` | 用的是 GitHub App（连接器），它没有建库/写库权限；跟 token 无关 | 换设备码/PAT 路径；连接器只用来读 |
| 403 `You do not have permission` | token 的有效性没问题，是这个账号对该仓库没有写权限 | `gh_doctor.py --repo owner/name`，看 `push=false` |
| 404 但仓库明明存在 | 私有仓库对当前身份不可见时 GitHub 返回 404 而不是 403 | 先确认登录账号；`/user` 返回的 `login` 必须和仓库所有者一致 |
| 设备码输入后仍失败 | 浏览器登录的是另一个账号（本机常见：浏览器 `xiaoyuerslq1974` vs 连接器 `xiaoyuer1974`） | 换账号重新授权；`device_login.py --status` 可核对 |
| 授权了但没有 `repo` scope | 换 token 类型或 scope 勾选不全 | classic PAT 勾 `repo`（私有）或 `public_repo`（公开） |

## 三、发布层

| 症状 | 真正原因 | 处置 |
|---|---|---|
| `git push` 卡住或超时 | 走代理 + 大文件 | 先 `git_proxy.py --check`，或用 `publish_tree.py` 走 API |
| 想把一个技能目录变成仓库子目录 | 该目录多半在别的 git 仓库里，普通 clone/push 很难搞 | `publish_tree.py --prefix skills/<name>`，不需要工作副本，也不留 `.git` |
| 提交后远程少文件 | 被 `--max-file-mb` 跳过（例如 10 MB 的 exe） | 看 dry-run 输出里的 SKIP 行；确实要传加 `--include-large` |
| 提交成功但内容没变 | 用了 `--no-verify`，或 ref 指向了别的分支 | 去掉 `--no-verify`，脚本会回读 tree 逐个比对 sha |
| 422 on create repo | 同名仓库已存在 | 脚本会自动复用（先 404 探测再 create） |

## 三·五、认证时段的抖动

| 症状 | 真正原因 | 处置 |
|---|---|---|
| 登录跑到一半报 `cannot reach .../access_token` | 轮询期间一次请求失败（直连 TLS 超时 + 代理也卡住） | v2.0.1 起自动重试并退避；连续 15 次才放弃 |
| `api.github.com` 200 但 `github.com` 000 | 两个端点会独立抽风：发布只需 api，拿 token 只需 github.com | 发布照做（有 token 时）；登录等窗口 |
| 等了几分钟仍是 000/000 | 网络整体中断，不是配置问题 | 不要改配置，等；或换网络 |

## 四、不要做的事

- 不要为了"让 git 能连"去改 hosts 或装证书；先证明哪条路通。
- 不要把 token 写进命令历史或聊天记录；写文件（0600）比写命令好。
- 不要用 `--force` 推 ref 掩盖冲突；脚本默认 `force: false`。
- 不要在没读尾部和章数的情况下认定一份文本完整（这条同样适用于文本类素材的发布前检查）。
