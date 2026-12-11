---
name: baidu-netdisk-mcp
description: 百度网盘直连下载/上传工具（本地脚本方案）。基于百度开放平台官方 xpan API，使用明文 access_token 直接流式下载，绕过 bdpan CLI 的 errno=-7 第三方接口故障。当用户需要从百度网盘下载文件到本地、递归下载目录、下载分享链接，或上传本地文件/目录到网盘时触发。与内置的 baidu-netdisk MCP connector 互补：MCP 负责列目录/搜索/复制/管理，本 skill 负责把文件真正落盘。
---

# 百度网盘 Skill（MCP 优先 + 脚本回落）

百度网盘文件操作总入口。**先用内置 MCP 工具，MCP 做不到的下载/上传才用本 skill 的脚本**。

来源：https://github.com/sthsmall/baidu-netdisk （MIT）

---

## 一、分流规则

| 用户意图 | 走哪条路 |
|---|---|
| 列文件 / 搜索 / 详情 / 建目录 / 复制 / 移动 / 重命名 / 删除 / 分享 / 容量 | 内置 `mcp__baidu-netdisk__*` 工具 |
| **下载文件/目录到本地** | 本 skill 脚本 `baidu_netdisk_download.py`（已安装，主力能力） |
| **下载分享链接** | 同上脚本（转存后下载） |
| 上传本地文件/目录 | 上游仓库的 `upload.py`，依赖 `netdisk-mcp-server-stdio/` 可选模块；本地包未含，如需上传请从上游仓库补齐后再用 |

内置 MCP 的 `file_download` 只生成 prompt、依赖坏掉的 bdpan CLI，遇到 errno=-7 时直接用本 skill 脚本。

> 坑位提示：WorkBuddy 工具层会把 Bash 命令里的 `/apps/...` 误改写为本机路径，导致命令行传 `python scripts/... "/apps/xxx"` 时路径被篡改（报 errno=-7）。解决方式：用 `python -c "..."` 内联调用，把网盘路径写在代码字符串里，不从命令行传参。正常终端下无此问题。

---

## 二、token 解析

脚本按序回退（见 `scripts/baidu_netdisk_common.py`）：
1. 环境变量 `BAIDU_NETDISK_ACCESS_TOKEN`
2. 凭证文件 `~/.config/bdpan/access_token`（本机已写入明文 token）

> 本机 token 由 bdpan CLI 的加密凭证用 `.token_key` 解密得到，有效期跟随 CLI 登录态（至 2027-01）。失效时重新用 `bdpan login` 登录并重新解密写入。
> **不要打印或回显 token。**

---

## 三、用法

```bash
python <SKILL_DIR>/scripts/baidu_netdisk_download.py <网盘路径|分享链接> [本地路径] [-p 提取码] [--overwrite]
```

示例：
```bash
python scripts/baidu_netdisk_download.py "/apps/世界名著.zip" "D:/文学素材库/世界名著.zip"
python scripts/baidu_netdisk_download.py "/apps/photos" "./photos"
python scripts/baidu_netdisk_download.py "https://pan.baidu.com/s/1abcd?pwd=1234" "./out"
```

- 网盘路径以 `/` 开头；目录会递归下载并保持结构。
- 本地已存在默认跳过，`--overwrite` 覆盖。
- 大文件用后台执行 + 轮询，避免超时。
- 回复只汇总结果（文件名、大小、本地路径、成功/失败数），不贴进度条。

---

## 四、常见错误

| 现象 | 原因与处理 |
|---|---|
| errno=-6 / 111 | token 过期，重新登录并刷新凭证文件 |
| errno=-7 / 未找到路径 | 路径不存在，先用 MCP `file_list` 核对 |
| errno=31034 | 平台限流，稍后重试 |
| 下载中断 | 脚本自动续传（.part + Range），重跑同一命令即可 |
