# Changelog

## v1.0.0 — 2026-12-11

首次固化。把「土豆姐 pstack 30 秒宣传片」从一次性脚本抽象成可复用技能：

- `scripts/build.py`：通用逐帧渲染引擎，读配置自动生成配音、渲染场景、编码合成
  - 支持 6 种场景类型：hook（痛点钩子）/ statement（数字陈述）/ list（招式列表）/ cards（双卡入口）/ stats（统计+标签）/ brand（品牌收尾）
  - 三石印章矢量绘制、品牌色集中配置、段间停顿与场景交叉淡入
  - edge-tts 6 次退避重试，解决偶发 1006 断连
- `scripts/config.example.py`：以土豆姐宣传片为完整示例的配置模板，换主题只改配置不动引擎
- `scripts/verify.py`：成片信息读取 + 抽帧拼图，肉眼校验字幕排版
- `references/troubleshooting.md`：依赖、本机实测数据、常见问题
- 与 `moneyprinterturbo-video` 定位互补：本技能做「逐帧精雕品牌短片」，那个做「素材拼接批量视频」
