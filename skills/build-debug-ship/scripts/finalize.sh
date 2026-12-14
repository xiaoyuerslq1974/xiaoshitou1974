#!/usr/bin/env bash
# 固化交付收尾脚本：D 盘打包 + GitHub 发布（--prefix 更新子目录）。
# 用法：bash finalize.sh <技能名> [版本号消息]
#   bash finalize.sh build-debug-ship "build-debug-ship v1.0"
set -euo pipefail

SKILL="${1:?用法: finalize.sh <技能名> [提交消息]}"
MSG="${2:-$SKILL v1.0}"
SKILL_DIR="$HOME/.workbuddy/skills/$SKILL"
DBACKUP="D:/WorkBuddy技能库"
REPO="xiaoyuerslq1974/xiaoshitou1974"
PUBLISH="$HOME/.workbuddy/skills/github-access-assistant/scripts/publish_tree.py"

[ -d "$SKILL_DIR" ] || { echo "找不到本地技能: $SKILL_DIR" >&2; exit 1; }
mkdir -p "$DBACKUP"

echo "== 1/3 清理缓存 =="
find "$SKILL_DIR" -type d -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true
find "$SKILL_DIR" -type f \( -name '*.pyc' -o -name '*.zip' -o -name '*.log' \) -delete 2>/dev/null || true

echo "== 2/3 打包 D 盘备份（平铺，用 Python zipfile） =="
python - "$SKILL" "$SKILL_DIR" "$DBACKUP/$SKILL.zip" <<'PY'
import sys, zipfile, pathlib
skill, src, dst = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
dst.parent.mkdir(parents=True, exist_ok=True)
skip_dirs = {"__pycache__", "node_modules", ".git"}
skip_ext = {".pyc", ".zip", ".log", ".tmp"}
n = 0
with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(src.rglob("*")):
        if p.is_dir() or any(d in skip_dirs for d in p.parts) or p.suffix.lower() in skip_ext:
            continue
        z.write(p, p.relative_to(src.parent).as_posix())
        n += 1
print(f"   已生成: {dst} ({n} 文件)")
PY

echo "== 3/3 发布到 GitHub =="
python "$PUBLISH" --repo "$REPO" --dir "$SKILL_DIR" --prefix "skills/$SKILL" --dry-run
python "$PUBLISH" --repo "$REPO" --dir "$SKILL_DIR" --prefix "skills/$SKILL" --message "$MSG"

echo "完成。三处固化：本地 $SKILL_DIR / D盘 $DBACKUP/$SKILL.zip / GitHub $REPO/skills/$SKILL"
echo "记得追加工作日志：Claw/.workbuddy/memory/YYYY-MM-DD.md"
