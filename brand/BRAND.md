# 小石头 AI 工作室 · 品牌说明

## 品牌信息

- **名称**：小石头 AI 工作室
- **英文**：Xiaoshitou AI Studio
- **Slogan**：一点一点，把事情做扎实（Small steps, solid work.）
- **意象**：三石堆叠（积累、稳重）＋ 印章（品牌感）＋「石」字。取自长期称呼「小石头」，从合作中自然生长出来的名字。

## 品牌色

| 用途 | 色值 |
|---|---|
| 印章蓝（外圈 / 描边） | `#2563EB` |
| 底石 · 青 | `#0D9488` |
| 中石 · 琥珀 | `#E8850A` |
| 顶石 · 珊瑚 | `#EF5B3E` |

## 标识文件

- `logo-horizontal.svg` / `logo-horizontal-1200.png` / `logo-horizontal-600.png`：横版，用于文档页眉、GitHub banner、横幅。
- `logo-avatar.svg` / `logo-avatar-512.png` / `logo-avatar-256.png` / `logo-avatar-128.png`：方形头像，用于微信、GitHub 头像。
- PNG 为透明背景，SVG 为矢量源文件，可任意缩放。

## 线上落点

- GitHub 仓库 `xiaoyuerslq1974/xiaoshitou1974`：根 README 顶部 banner（图片在 `docs/logo.png`）。
- GitHub Pages（`<用户名>.github.io/xiaoshitou1974/`）：中文首页 `index.html`、英文版 `en.html`、制作手记 `article.html` 页脚署名。
- 土豆姐 pstack 速查手册 PDF：封面 logo + 页脚署名。
- pstack 查看页：`skills/pstack-cn/index.html`（完整版）与 `index-lite.html`（轻量版）页脚署名。

## 本地路径与维护

- 品牌文件：`C:\Users\xiaoy\WorkBuddy\Claw\brand\`
- D 盘备份：`D:\WorkBuddy技能库\xiaoshitou-ai-studio-brand.zip`
- 百度网盘：`我的应用数据/bdpan/xiaoshitou-ai-studio-brand.zip`（fsid `434463506832440`）

生成与同步脚本（均在 `C:\Users\xiaoy\WorkBuddy\Claw\output\pstack_cn\`）：

| 脚本 | 作用 |
|---|---|
| `build_brand.py` | 生成全套 SVG + 多尺寸 PNG；改配色或字样后重跑 |
| `brand_site.py` | 给 Pages 三页注入页脚署名（幂等） |
| `brand_views.py` | 给两个 pstack 查看页注入署名（幂等） |
| `build_quickref.py` | 生成带品牌的速查手册 PDF |

发布走 `~/.workbuddy/skills/github-access-assistant/scripts/publish_tree.py`（Git Data API，token 在 `~/.workbuddy/gh_token`）。

更新于 2026-12-11。
