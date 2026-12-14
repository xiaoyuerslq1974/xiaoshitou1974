# SHIP：固化交付清单

来源：用户的长期约定（USER.md / 用户级 MEMORY.md）。每新建或修改一个技能，三处必须同步。

## 三处固化（缺一不可）

| # | 位置 | 作用 | 命令/路径 |
|---|---|---|---|
| ① | 本地 | 能用 | `~/.workbuddy/skills/<技能名>/` |
| ② | D 盘备份 | 备查 | `D:\WorkBuddy技能库\<技能名>.zip`，**根目录平铺，一个技能一个 zip，不额外套文件夹** |
| ③ | GitHub | 可分享 | `xiaoyuerslq1974/xiaoshitou1974` 的 `skills/<技能名>/` |

## 标准收尾流程

```bash
# 1) 四道门禁（改代码后才需要）
npx tsc --noEmit && npm test && npm run check:size && npm run build

# 2) 只提交自己改的文件
git -C <项目> add <自己的文件...> && git -C <项目> commit -m "fix: ..."
#   注意：工作区里别人/上一轮的未提交改动不要碰

# 3) 打包 D 盘备份（平铺）
cd ~/.workbuddy/skills && zip -r "D:/WorkBuddy技能库/<技能名>.zip" <技能名>/ \
    -x "*__pycache__*" "*.pyc" "*.zip" "*/node_modules/*"

# 4) 发布到 GitHub（先 dry-run 预览）
python ~/.workbuddy/skills/github-access-assistant/scripts/publish_tree.py \
    --repo xiaoyuerslq1974/xiaoshitou1974 \
    --dir ~/.workbuddy/skills/<技能名> \
    --prefix skills/<技能名> --dry-run

# 5) 正式发布（token 自动取 ~/.workbuddy/gh_token，脚本回读 sha 校验）
python ~/.workbuddy/skills/github-access-assistant/scripts/publish_tree.py \
    --repo xiaoyuerslq1974/xiaoshitou1974 \
    --dir ~/.workbuddy/skills/<技能名> \
    --prefix skills/<技能名> --message "<技能名> v1.0"

# 6) 工作日志（append-only）
#   追加到 Claw/.workbuddy/memory/YYYY-MM-DD.md
```

## GitHub 关键事实（2026-12-14 本机有效）

- **连接器写操作是 403**（GitHub App 只有读权限，身份 `xiaoyuer1974`）。建库、推送一律走 `publish_tree.py`，不要试图用连接器或 git push。
- **token**：设备码登录拿（`device_login.py`），存 `~/.workbuddy/gh_token`（0600），身份是 `xiaoyuerslq1974`，fine-grained。不要把 token 贴进聊天。
- **api.github.com 走代理正常**；github.com 网页时通时断；raw.githubusercontent.com 两条路都不通。`publish_tree.py` 自动代理→直连双路回退。
- `publish_tree.py` 会跳过 `__pycache__/.git/node_modules/*.pyc/*.zip/*.log`，单文件 >5MB 跳过（可用 `--include-large`）。
- `--prefix` 是更新已有仓库子目录的关键：不会重建仓库，只在现有 head 后接一个新 commit，并回读 tree 逐个比对 sha，全一致才返回 0。

## 自检清单（发布前过一遍）

- [ ] SKILL.md 的 frontmatter 有 `name` 和 `description`（description 带触发词）
- [ ] 脚本能在真实数据上跑通，不是伪代码
- [ ] references 里写的是真实案例，不是编的
- [ ] D 盘 zip 已平铺放好、不含临时文件/缓存/凭据
- [ ] dry-run 预览的文件列表无多余文件
- [ ] 工作日志已追加
- [ ] 有云端主版本的技能（如 wechat-file-organizer），记得替换资料库对应 zip 节点
