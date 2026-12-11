# -*- coding: utf-8 -*-
"""宣传片配置模板（以「土豆姐 pstack」30 秒竖屏宣传片为完整示例）。

换主题时：复制本文件为 config.py，改标题/品牌/配色/场景即可，不要改 build.py。
场景 type 支持：hook / statement / list / cards / stats / brand（见 SKILL.md）。
"""
import os

# ---------- 输出 ----------
TITLE = "土豆姐pstack提示词-宣传片"
OUTPUT = r"C:/Users/xiaoy/WorkBuddy/Claw/土豆姐pstack提示词-宣传片-30s.mp4"
WORKDIR = r"C:/Users/xiaoy/WorkBuddy/Claw/output/_promo_work"  # 帧/配音/临时文件

# ---------- 画面 ----------
W, H = 1080, 1920       # 竖屏 9:16；横屏改 (1920, 1080)
FPS = 30
BG_TOP = (9, 13, 22)    # 背景渐变上
BG_BOT = (16, 23, 38)   # 背景渐变下

# ---------- 品牌配色（改这里即可换主题色） ----------
COLORS = {
    "white":  (255, 255, 255),
    "dim":    (150, 162, 178),
    "blue":   (37, 99, 235),     # 主色 / 印章蓝
    "soft":   (120, 165, 255),   # 主色浅
    "teal":   (13, 148, 136),
    "amber":  (232, 133, 10),
    "coral":  (239, 91, 62),
    "accent": (239, 91, 62),     # 强调色（钩子/收尾用）
}

# ---------- 品牌印章 / logo ----------
STAMP_LINES = ("石",)            # 印章上要显示的字（如 ("小","石") 两行）
STAMP_STONES = ["teal", "amber", "coral"]  # 三石颜色，从底到顶
BRAND_NAME = "小石头 AI 工作室"           # 品牌收尾主标题
BRAND_EN = "XIAOSHITOU AI STUDIO"         # 品牌收尾英文
BRAND_SLOGAN = "一点一点，把事情做扎实"   # 品牌收尾 slogan
LOGO_PATH = r"C:/Users/xiaoy/WorkBuddy/Claw/brand/logo-horizontal-600.png"  # 可空

# ---------- 配音 ----------
VOICE = "zh-CN-XiaoxiaoNeural"
RATE = "+12%"
GAP = 0.26                       # 段间停顿（秒）

# ---------- 场景 ----------
# 每个场景 = 一段配音 + 一个画面。type 决定画面布局。
SCENES = [
    {
        "type": "hook",
        "narration": "写代码时，AI 滔滔不绝，可你心里没底？",
        "kicker": "一 个 真 实 的 烦 恼",
        "lines": [
            {"text": "AI 滔滔不绝", "size": "huge", "color": "white"},
            {"text": "可你心里没底？", "size": "title", "color": "accent"},
        ],
        "decor": "question",       # 飘问号
        "glow": "accent",
        "subtitle": "写代码时 AI 滔滔不绝，可你心里没底？",
    },
    {
        "type": "statement",
        "narration": "土豆姐 pstack，六十个技能，把 AI 调教成严谨的工程搭档。",
        "stamp": True,
        "lines": [
            {"text": "土豆姐 pstack", "size": "title", "color": "white"},
            {"text": "六十个技能", "size": "huge", "color": "soft"},
            {"text": "把 AI 调教成严谨的工程搭档", "size": "mid", "color": "white"},
        ],
        "glow": "blue",
        "subtitle": "土豆姐 pstack，六十个技能，严谨的工程搭档",
    },
    {
        "type": "list",
        "narration": "排查 bug、测试驱动、重构代码、追问动机，每一步都有对应招式。",
        "title": "每一步，都有对应招式",
        "rows": [
            {"name": "排查 bug", "code": "figure-it-out", "color": "teal"},
            {"name": "测试驱动", "code": "tdd", "color": "blue"},
            {"name": "重构代码", "code": "refactor", "color": "amber"},
            {"name": "追问动机", "code": "why", "color": "coral"},
        ],
        "subtitle": "排查、测试驱动、重构、追问动机，招式齐全",
    },
    {
        "type": "cards",
        "narration": "正经活儿喊 poteto-mode，不知道用哪个，就问 poteto-help。",
        "title": "两个入口，就够了",
        "cards": [
            {"name": "poteto-mode", "desc": "正经活儿，交给它统一调度", "color": "blue"},
            {"name": "poteto-help", "desc": "不知道用哪个，就问它", "color": "teal"},
        ],
        "subtitle": "正经活喊 poteto-mode，不知用哪个问 poteto-help",
    },
    {
        "type": "stats",
        "narration": "六十个技能、五十四篇文档，全部译成中文，还配一本速查手册。",
        "lines": [
            {"text": "60 技能 + 54 文档", "size": "title", "color": "white"},
            {"text": "全部译成中文", "size": "huge", "color": "soft"},
            {"text": "还配一本速查手册", "size": "mid", "color": "white"},
        ],
        "chips": [
            {"text": "可搜索", "color": "blue"},
            {"text": "能筛选", "color": "teal"},
            {"text": "随手查", "color": "amber"},
        ],
        "glow": "teal",
        "subtitle": "全中文，附速查手册，可搜可筛随手查",
    },
    {
        "type": "brand",
        "narration": "小石头 AI 工作室，一点一点，把事情做扎实。",
        "stamp": True,
        "lines": [
            {"text": BRAND_NAME, "size": "title", "color": "white"},
            {"text": BRAND_SLOGAN, "size": "mid", "color": "soft"},
        ],
        "en": BRAND_EN,
        "glow": "blue",
        "subtitle": "小石头 AI 工作室，一点一点把事情做扎实",
    },
]

# 启动时校验（避免拼错 type/color）
def validate():
    valid_types = {"hook", "statement", "list", "cards", "stats", "brand"}
    for i, s in enumerate(SCENES):
        assert s.get("type") in valid_types, f"场景{i} type 非法: {s.get('type')}"
        assert s.get("narration"), f"场景{i} 缺 narration"
        for key in ("lines", "rows", "cards", "chips"):
            for it in s.get(key, []):
                c = it.get("color")
                if c and c not in COLORS:
                    raise AssertionError(f"场景{i} {key} 颜色未定义: {c}")
    return True
