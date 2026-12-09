# GitHub 直连助手使用参考

> v2.0 之后，本文件只描述**可选的 GUI**（`assets/GitHubDirectAssistant.exe`，未签名）。
> 连通性诊断、登录、发布、代理配置都有对应的 CLI（`troubleshooting.md` 与 `auth-and-publish.md`），
> 优先用 CLI：输出可核对、可自动化、不需要点按钮。

## 身份与范围

- 程序名：GitHubDirectAssistant
- 版本：1.0.0
- 平台：Windows x64
- 定位：使用本机已有 HTTP/SOCKS5 代理的 GitHub 工作流助手
- 不提供：内置代理节点、系统级代理切换、hosts 修改、第三方镜像自动改写

## 已安装路径

- EXE：`%LOCALAPPDATA%\GitHubDirectAssistant\GitHubDirectAssistant.exe`
- 桌面启动器：`Desktop\GitHubDirectAssistant.cmd`
- 开始菜单启动器：`%AppData%\Microsoft\Windows\Start Menu\Programs\GitHubDirectAssistant.cmd`
- 配置与日志：`%APPDATA%\GitHubDirectAssistant\`
- 默认下载目录：`%USERPROFILE%\Downloads\GitHubDirectAssistant\`

## 校验值

SHA256：`5af2f401cc8458b97fdfac1111e4253d91f06841e1da04655910979d8478e161`

## 推荐操作流程

1. 启动程序。
2. 点击“自动探测”。
   - 常见端口包括 7890、7897、10809、10808、8080、7891、1080。
   - 未探测到时，手动填写代理地址，例如 `http://127.0.0.1:7890` 或 `socks5://127.0.0.1:1080`。
3. 点击“测试连接”。
   - 检查四个 GitHub 端点的状态、延迟和出口 IP。
   - 若失败，根据日志中的分类提示检查代理协议、端口、认证或超时。
4. 克隆仓库：
   - 输入 HTTPS 仓库地址，例如 `https://github.com/owner/repo.git`。
   - 点击“开始克隆”，或用“复制命令”在终端中手动执行。
   - SSH 地址不受 HTTP/SOCKS5 代理配置影响。
5. 下载 Release：
   - 输入 `owner/repo` 或 GitHub 仓库 URL。
   - 获取最新 Release Assets 后选择文件下载。
   - 文件保存为 `.part` 后校验，校验通过再改为正式文件名。

## 注意事项

- 配置文件可能包含代理密码，日志会自动脱敏，但配置文件本身为明文；不要共享配置文件。
- 若 GitHub 未提供 `digest`，程序无法进行 SHA256 校验；损坏的 `.part` 文件需要手动删除。
- 未签名 EXE 可能触发 SmartScreen；请核对 SHA256 后再放行。
- 如果工具无法访问 GitHub，先确认本机代理软件已开启并允许局域网/本地连接。
