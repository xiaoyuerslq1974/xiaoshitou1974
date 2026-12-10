#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从已有视频切出本地素材片段（无 key 模式用）。

用法: python make_clips.py <源视频> <输出目录> [段数=4] [每段秒数=5]
"""
import os
import subprocess
import sys

import imageio_ffmpeg

src, out_dir = sys.argv[1], sys.argv[2]
count = int(sys.argv[3]) if len(sys.argv) > 3 else 4
duration = int(sys.argv[4]) if len(sys.argv) > 4 else 5
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
os.makedirs(out_dir, exist_ok=True)

for i in range(count):
    dst = os.path.join(out_dir, "clip%d.mp4" % i)
    cmd = [ffmpeg, "-y", "-v", "error", "-ss", str(i * duration),
           "-t", str(duration), "-i", src, "-an",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", dst]
    subprocess.run(cmd, check=True)
    print("%s  %.0f KB" % (dst, os.path.getsize(dst) / 1024))
