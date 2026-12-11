<p align="center">
  <img src="docs/logo.png" alt="小石头 AI 工作室" width="560">
</p>

<p align="center">180 份经典导读，加三个可以复用的 WorkBuddy 技能。</p>

> 出品：**小石头 AI 工作室** ｜ 一点一点，把事情做扎实。

---

# 小石头笔记库

中国文史典籍 40 本、中文通俗导读 40 本、世界名著英文导读 100 本。每本都写成「读之前先知道这本书在讲什么」的样子，引用的原文逐字对照原书校过，不是凭印象写的。

- 📚 笔记成品（PDF，180 份）：百度网盘，见下方
- 🧰 生产工具（3 个技能）：就放在这个仓库里，clone 下来即可用
- 🌐 站点有英文版（English version）：[xiaoyuerslq1974.github.io/xiaoshitou1974/en.html](https://xiaoyuerslq1974.github.io/xiaoshitou1974/en.html)
- ✍️ [制作手记](https://xiaoyuerslq1974.github.io/xiaoshitou1974/article.html)：引文怎么逐字核、缩写本怎么揪出来、为什么最后只交 PDF

![索引页](docs/index.png)

---

## 笔记库有什么

| 库 | 数量 | 说明 |
|---|---|---|
| 大家小书 · 精读 | 40 本 | 北京出版社「大家小书」丛书。费孝通讲乡土中国、朱自清讲经典、顾颉刚讲史学入门、王力讲诗词格律。一本小册子就是一个学科的入口，逐章梳理，带原文引证和页码。 |
| 中文通俗版 | 40 本 | 同样的 40 本，换一种讲法：行话拆开、背景补齐，每节都落到「这句话到底什么意思」，最后回答「今天为什么还值得读、适合谁」。 |
| 英文通俗版 | 100 本 | 世界名著中英对照导读，分十个主题批次推进，每本标注 A / B / C 难度。小说、戏剧、诗歌、哲学都收，各按自己的体裁讲。 |

统一结构，十节：这本书在讲什么 · 谁在讲 · 故事/论证怎么走 · 关键人物或概念 · 语言风格 · 三个关键段落精读 · 它当时在回应什么 · 今天怎么读 · 常见误读 · 延伸。

**难度标注**：`A` 高中可读 · `B` 四级上下 · `C` 需要些耐心。

### 索引页

包内附一个 `00_总索引.html`，单文件、离线可用：

- 搜索书名 / 英文原名 / 作者
- 按库、按主题、按难度、按批次筛选，可多选叠加
- 点右上角圆圈标记已读，顶部进度条自动走，进度存在本机浏览器

![介绍页](docs/intro.png)

---

## 拿到笔记

**百度网盘**（180 份 PDF，约 36 MB，附总索引）

> 链接：https://pan.baidu.com/netdisk/share?surl=32Spj0htU8Caaoc_hv6Kyg
> 提取码：`sd77`  · 永久有效

下载解压后，双击 `00_总索引.html` 就能看到全部 180 份的分类导航。单本觉得有用，直接打开对应 PDF，手机上、电脑上、打印出来做批注都行。

---

## 三个技能

仓库里 `skills/` 下是产出这些笔记的完整工具链，都是纯 Python 标准库，不依赖第三方包。

| 技能 | 做什么 |
|---|---|
| [`book-note-popular-en`](skills/book-note-popular-en/) | 英文经典的通俗版导读。JSON 驱动批量生产，引文逐字校验，输出 PDF；配一套 10–100 本的书单流水线。 |
| [`book-note-popular`](skills/book-note-popular/) | 中文书的通俗版导读。同一套十节架构的中文版，含 OCR 校订流程。 |
| [`github-access-assistant`](skills/github-access-assistant/) | 在没有 PAT、`github.com` 又不通的网络环境下把内容发上 GitHub：设备码授权、按域名代理、Git Data API 提交、发布后回读校验。 |

### 怎么装

```bash
git clone https://github.com/xiaoyuerslq1974/xiaoshitou1974.git
cp -r xiaoshitou1974/skills/book-note-popular-en ~/.workbuddy/skills/
```

装好后在 WorkBuddy 里说「按标准版做下一批英文通俗版笔记」就会走这条流水线。

### 最硬的一条：金句必须逐字对得上

批量做书最容易出的错，是把记忆里的「名句」写进笔记，其实是另一本书、另一个译本，或者根本不存在的句子。这里的做法：

1. `audit_texts.py` 先审原文——字数、章节数、结局是否完整，专抓**缩写本**（这一条真救过简·爱、呼啸山庄、爱玛、安娜·卡列尼娜四本）
2. `locate_quotes.py` 把记忆中的名句还原成原文里的逐字句
3. `clean_quote_pool.py` 去重、去对白碎片、去页眉页脚
4. `check_quotes.py` 预检
5. `build_notes.py` 在生成时就比对原文，归一化后（去标记、破折号、弯引号、标点、大小写）必须完全一致，不一致就拒绝输出这本书

一批 30 本、300 条引文，一次过。

---

## 目录结构

```
skills/
  book-note-popular-en/     英文通俗版技能
    SKILL.md                主文档：架构、工作流、检查清单
    scripts/                6 个流水线脚本 + 索引生成器
    references/             类型写法手册、金句流水线、数据陷阱
    assets/                 笔记模板、示例数据
  book-note-popular/        中文通俗版技能
  github-access-assistant/  GitHub 发布技能
docs/                       README 用的截图
```

---

## 一些实话

- 笔记是给人读的，不是给机器评分的。判断标准只有一个：读完能不能自己讲出这本书在讲什么。
- 冷门译本、戏剧、诗歌、思想类，硬找「名句」效果差，改用原文佳句池，从文本里挑真正值得停一下的句子。
- 有争议的、过时的、让人不舒服的观点不删，放进「常见误读」那一节，说明它当时在回应什么。涂掉不等于读懂。

## 许可

技能代码 MIT。笔记内容基于 Project Gutenberg 等公版文本，可自由阅读与分享；引用时请保留出处说明。
