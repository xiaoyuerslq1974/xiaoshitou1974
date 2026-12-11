---
name: branded-promo-video
description: 从零逐帧精雕品牌宣传片/短视频——用 Pillow 画定制动画场景、edge-tts 配音、ffmpeg 合成，输出带字幕和品牌标识的竖屏/横屏 MP4。适合产品宣传、技能介绍、品牌故事、读书笔记/资料库推广等需要精致动画和统一视觉的场景。当用户要做宣传片、短视频、带品牌 logo 的视频、逐帧动画视频，或说"用逐帧方式做视频"时使用。与 moneyprinterturbo-video（素材拼接型）互补：本技能无需外部素材，画面完全定制。触发词：宣传片、品牌视频、逐帧视频、定制动画视频、logo 片头、短视频制作。
agent_created: true
---

# 逐帧精雕品牌宣传片

从零生成一条带定制动画、配音、字幕、品牌标识的短视频。**画面完全用代码逐帧绘制**，不依赖外部素材库——适合要统一品牌视觉、精致转场、逐字可控字幕的场景。

## 与另一个视频技能的定位

| | 本技能 branded-promo-video | moneyprinterturbo-video |
|---|---|---|
| 画面来源 | Pillow 逐帧绘制，完全定制 | 本地/在线素材片段拼接 |
| 适合 | 品牌片、技能介绍、片头片尾 | 批量口播、素材混剪、长内容 |
| 动画/转场 | 逐帧精细可控 | 依赖素材，动画少 |
| 速度 | 约 7× 时长（31 秒片约 3.5 分钟） | 更快，几分钟出片 |
| 外部素材 | 不需要 | 需要视频片段 |

一句话：**要精致品牌短片用这个，要快速素材拼接用那个。**

## 快速开始

依赖：`pip install edge-tts pillow imageio-ffmpeg`（imageio-ffmpeg 自带 ffmpeg，无需单独装）。

```bash
cd ~/.workbuddy/skills/branded-promo-video/scripts
cp config.example.py config.py      # 改成你的主题
python build.py                      # 全自动：配音+渲染+合成
python verify.py <成片.mp4>          # 校验时长/抽帧拼图
```

改了画面但没改文案时加 `--no-vo` 复用配音，省去重新生成的时间：

```bash
python build.py --no-vo
```

## 配置一个片子

所有内容都在 `config.py`，引擎 `build.py` 无需改动。要点：

- **输出**：`OUTPUT`（成片路径）、`WORKDIR`（帧/配音临时目录）、`W,H`（竖屏 1080×1920 / 横屏 1920×1080）、`FPS`
- **配色**：`COLORS` 字典（主色 blue、强调色 accent 等），`BG_TOP/BG_BOT` 背景渐变
- **品牌**：`STAMP_LINES`（印章字）、`STAMP_STONES`（三石配色）、`BRAND_NAME/EN/SLOGAN`、`LOGO_PATH`
- **配音**：`VOICE`（默认 zh-CN-XiaoxiaoNeural）、`RATE`（语速）、`GAP`（段间停顿，≥0.2）
- **场景**：`SCENES` 列表，每项 = 一段配音 + 一个画面，按 `type` 选布局

### 六种场景 type

| type | 画面 | 需要的字段 |
|---|---|---|
| `hook` | 痛点提问：小标题 + 大字 + 飘问号 | `kicker`, `lines`, `decor:"question"` |
| `statement` | 数字陈述：三石印章 + 大字 | `stamp:true`, `lines` |
| `list` | 招式列表：标题 + N 行（名称+代码）卡片 | `title`, `rows:[{name,code,color}]` |
| `cards` | 双卡入口：标题 + 两张大卡 | `title`, `cards:[{name,desc,color}]` |
| `stats` | 统计+标签：大字 + 底部标签胶囊 | `lines`, `chips:[{text,color}]` |
| `brand` | 品牌收尾：印章 + 品牌名 + slogan + logo | `stamp:true`, `lines`, `en` |

每个场景共通字段：`narration`（这一段配音文案）、`subtitle`（底部字幕）、可选 `glow`（光晕颜色名）。

`lines` 每项：`{text, size, color}`，size 取 `huge/title/mid/body/small`，color 取 `COLORS` 的键。

配置写完会自动 `validate()`，拼错 type 或颜色名会直接报出场景序号和非法值。

## 工作流（接到"做个宣传片"时的标准动作）

1. **先定文案**：按"痛点→定位→能力→入口→资料→品牌"写 5～6 段旁白，每段 15～30 字，总时长约 30 秒。
2. **配场景**：每段旁白选一个 type，填好字段。品牌色和 logo 从 `brand/BRAND.md` 取（若有工作室品牌）。
3. **生成配音**：`python build.py`，先看打印的分段时长和总长（目标 30 秒左右；超过 35 秒就精简文案或调高 `RATE`）。
4. **校验成片**：`python verify.py <成片>`，用看图工具检查拼图——重点看有无缺字、字幕重叠、卡片被截。
5. **微调重出**：只改画面加 `--no-vo` 重跑；改了文案就正常重跑。

## 关键事实

- 字号基于画面宽度 `W` 按比例计算，横竖屏切换无需改渲染代码。
- 每个场景开头有 0.35 秒交叉淡入；字幕延迟 0.7～0.9 秒出现，跟配音对齐。
- 进度条常驻底部，品牌印章是矢量绘制（蓝圆+三石+字），缩放不糊。
- 配音偶发 1006 断连由 6 次退避重试兜底。
- 逐帧 PNG 缓存在 `WORKDIR/frames`，成片后不需保留，可删。

详细排障、实测数据见 `references/troubleshooting.md`。
