# -*- coding: utf-8 -*-
"""成片校验：读时长/分辨率/编码，抽帧拼图供肉眼确认字幕与排版。

用法：
  python verify.py <成片.mp4> [--frames 6] [--out 拼图.png]
"""
import os, sys, subprocess, argparse
from PIL import Image, ImageDraw
import imageio_ffmpeg

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--frames", type=int, default=6)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    exe = imageio_ffmpeg.get_ffmpeg_exe()
    base = os.path.splitext(args.video)[0]
    work = base + "_verify"
    os.makedirs(work, exist_ok=True)

    # 读信息
    r = subprocess.run([exe, "-i", args.video], capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "Duration" in line or "Video:" in line or "Audio:" in line:
            print(line.strip())
    print("体积:", round(os.path.getsize(args.video)/1024/1024, 2), "MB")

    # 抽帧
    durs = 0.0
    for line in r.stderr.splitlines():
        if "Duration" in line:
            try:
                h, m, s = line.split("Duration:")[1].split(",")[0].strip().split(":")
                durs = int(h)*3600 + int(m)*60 + float(s)
            except Exception:
                pass
    if not durs:
        durs = 30.0
    shots = []
    for i in range(args.frames):
        t = durs * (i + 0.5) / args.frames
        out = os.path.join(work, f"s{i}.png")
        subprocess.run([exe, "-y", "-ss", f"{t:.2f}", "-i", args.video,
                        "-frames:v", "1", out], capture_output=True)
        shots.append(out)
        print(f"  抽帧 t={t:.1f}s -> {os.path.getsize(out)//1024}KB")

    # 拼图 3 列
    cols = 3; tw, th = 340, 600
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (tw*cols, th*rows), (15,20,30))
    for i, p in enumerate(shots):
        im = Image.open(p).convert("RGB"); im.thumbnail((tw, th))
        sheet.paste(im, ((i % cols)*tw, (i//cols)*th))
    out = args.out or os.path.join(work, "contact_sheet.png")
    sheet.save(out)
    print("拼图:", out, "（请用看图工具检查字幕是否有缺字/重叠）")

if __name__ == "__main__":
    main()
