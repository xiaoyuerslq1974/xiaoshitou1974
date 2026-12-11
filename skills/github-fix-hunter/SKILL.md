---
name: github-fix-hunter
description: 当遇到本地手段解决不了的软件问题（工具报错、接口故障、缺少功能、下载受阻、环境/依赖问题、某个能力找不到现成实现），需要到 GitHub 上搜插件/工具/脚本方案并下载、安装、执行、验证时使用。提供"问题诊断→多策略搜索→可信度评估→稳健下载→落地安装→执行验证→复盘固化"的闭环工作流，内置评分排序的搜索脚本、API 下载脚本、评估清单与实战案例库。触发词：GitHub 上找找、有没有插件、找工具解决、这个报错怎么解决、网上有没有现成的、errno 报错、下载失败找方案、GitHub 方案猎手。
agent_created: true
---

# GitHub 方案猎手

把"本地搞不定 → 去 GitHub 找一个现成工具/脚本 → 落地 → 验证 → 沉淀"这件事标准化。**核心纪律：先评估再执行，先复用登录态再谈授权，先验证再回报成功。**

## 何时使用

- 某个工具/接口报错，本地排查无果（如 `errno=-7`、`403`、连不上、下载失败）
- 缺一个功能，想知道有没有现成开源实现
- 用户明确说"从 GitHub 找找有没有插件/工具解决这个问题"
- 需要把一次性解决方案固化成可复用技能

**不使用**：纯知识问答、能用内置能力直接解决、问题与软件工具无关。

## 工作流（严格按顺序）

### 第 1 步：诊断问题，提取搜索信号

先明确三件事，避免盲目搜：
1. **现象**：具体报错码/错误信息/缺失能力（如 `bdpan download errno=-7`）
2. **环境**：OS、相关工具版本、是否已有登录态/token
3. **约束**：是否需要凭据、是否能改系统配置、用户能否接受命令行/插件形态

从现象里抽出：错误码（`errno=-7`）、关键名词（网盘下载）、期望能力（不限速/直连）。

### 第 2 步：多策略搜索候选

```bash
# 智能搜索：自动中英双语扩展 + 错误码单独搜，按可信度评分排序
python scripts/gh_find.py search "<问题描述>" --json

# 控制规模与语言
python scripts/gh_find.py search "<关键词>" --lang en --top 15 --json
```

脚本做的事：`build_queries()` 生成多组 query（中文原词 / 中文+工具 / 英译 / 错误码 fix），逐组搜 `/search/repositories`，按 `score_repo()` 去重合并排序。评分综合星数（对数）、活跃度、License、是否归档/fork、issue 数。

- MCP 也可用 `mcp__github__search_repositories` 做补充搜索（连接器的 GitHub 工具）。
- **搜不到**就换词：用库名/协议名/错误码原文，或放宽到"category tool"。

### 第 3 步：评估候选（过三关）

**必读** `references/evaluation.md`。三关摘要：

1. **硬红线**：归档>淘汰；3 年未更新>淘汰；可疑脚本（不明 `curl|bash`、`-k` 关证书、索取无关密码）>淘汰；无 License 商用>淘汰。
2. **可信度**：星数 / 活跃度 / 原创优先 / issue 有回应 / README 清晰。注意活跃 fork 可能优于停滞原版。
3. **可执行性**：依赖、权限、凭据（**优先复用本机已有登录态**）、副作用、回滚。

向用户给出简报（先结论 + 理由 + 风险 + 备选 + 是否执行）。用户说"自动化执行"时，简报压成 1 段，但**删除/改系统配置/付费/不可逆操作前必须停下确认**。

```bash
# 深挖某个候选：README 摘要 + 安装线索 + Topics
python scripts/gh_find.py inspect owner/repo --json
```

### 第 4 步：稳健下载

**raw.githubusercontent.com 本机不通，不要走。** 用 API：

```bash
# 单文件 / 整目录（保留结构，走 API contents，base64 解码）
python scripts/gh_fetch.py file  owner/repo "path/to/file.py" ./out/file.py --ref main
python scripts/gh_fetch.py dir   owner/repo "skill"            ./local/skill   --ref main

# 整包源码 zip：给 codeload URL，交给 github-access-assistant 的 ghdl.sh 换道下载
python scripts/gh_fetch.py zipurl owner/repo --ref main
bash ~/.workbuddy/skills/github-access-assistant/scripts/ghdl.sh "<codeload URL>" ./repo.zip
```

大文件/Rlease 资产走 `github-access-assistant`（`ghdl.sh` 三通道换道 + 断点续传；`gh_doctor.py` 探连通）。

**文件名编码**：老中文压缩包 `ZipFile.namelist()` 是 cp437 乱码，用 `name.encode('cp437').decode('gbk')` 还原；**先读全部条目到内存再写盘**，防止边读边写覆盖源包。

**参数坑**：WorkBuddy 的 Bash 会把手写命令里的 `/apps/...` 误改写为本机路径。若下载/操作涉及这类路径，用 `python -c "..."` 内联调用，把路径写死在代码里，不从命令行传。

### 第 5 步：落地安装

- 依赖：按 README 装（Python 用 venv 隔离，避免污染全局）。
- **凭据优先复用**：本机 CLI 的加密 token 可用密钥解密复用（见案例 1），别急着让用户重新授权。
- **Skill 类方案**：落到 `~/.workbuddy/skills/<独立名>/`，避免和内置 connector 重名；只落地实际需要的脚本，可选重依赖在 SKILL.md 里标注清楚。
- 安装前先备份将被覆盖的文件。

### 第 6 步：执行并验证（最关键）

**不要只看退出码就报成功**——很多工具失败时也返回 0。按三层验证：

1. **接口层**：直连官方 API 返回 `errno=0` / HTTP 200 / 能看到目标对象。
2. **数据层**：文件大小、MD5/SHA256 与源一致；条数正确。
3. **内容层**：抽样可读、编码正确、无 0 字节/截断损坏文件。

示例：下载后 `md5sum` 比对、`testzip()` 或 `z.open()` 全量读一遍、中文抽检 UTF-8/GBK 解码。

任何一层失败，如实回报并停止，不把"命令执行了"当成"问题解决了"。

### 第 7 步：复盘固化

1. **清理**：删除网盘/临时目录里的中间副本（删除前按工具要求取得用户确认）。
2. **沉淀**：把新方案按 `references/cases.md` 的模板追加案例（问题→搜索→评估→落地→坑→结果）。
3. **技能化**（当这套打法可复用时）：用 `skill-creator` 建技能 → `package_skill.py` 校验打包 → 备份 `D:\WorkBuddy技能库\<名>.zip` → 按约定发布到 `xiaoyuerslq1974/xiaoshitou1974` 的 `skills/<名>/`（用 `github-access-assistant` 的 `publish_tree.py`）。

## 资源索引

- `scripts/gh_find.py`：多策略搜索 + 评分排序 + 候选详情（`search` / `diagnose` / `inspect`）。
- `scripts/gh_fetch.py`：API 下载单文件/整目录 + 整包 zipurl（`file` / `dir` / `zipurl` / `info`）。
- `references/evaluation.md`：候选三关评估清单 + 本机下载源优先级 + 决策输出模板。
- `references/cases.md`：实战案例库（案例 1 为百度网盘 errno=-7 完整范例，含 token 解密、路径改写、GBK 解压等坑）。

## 边界

- 不执行来路不明的可疑脚本（硬红线命中即停）。
- 不回显任何 token/密码/Cookie。
- 涉及删除、改系统代理/hosts、付费、不可逆操作前必须停下确认。
- 下载只走 GitHub 官方 HTTPS 域名与 API，不用第三方镜像。
- 不保证第三方方案一定解决问题——验证不通过就如实说明，继续找下一个候选。
