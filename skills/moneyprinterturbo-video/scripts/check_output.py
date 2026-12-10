#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验成片：时长、分辨率、音轨、字幕文件，并抽一帧看字幕渲染。

用法: python check_output.py <任务目录> [抽帧秒数=5]
"""
import os
import re
import subprocess
import sys

import imageio_ffmpeg

task_dir = sys.argv[1]
at = sys.argv[2] if len(sys.argv) > 2 else "5"
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
video = os.path.join(task_dir, "final-1.mp4")
if not os.path.isfile(video):
    sys.exit("找不到成片: " + video)

info = subprocess.run([ffmpeg, "-i", video], capture_output=True, text=True).stderr
duration = re.search(r"Duration: ([\d:.]+)", info)
streams = re.findall(r"Stream #\d+:\d+[^\n]*", info)
print("成片: %s  %.1f MB" % (video, os.path.getsize(video) / 1048576))
print("时长: %s" % (duration.group(1) if duration else "未知"))
for s in streams[:2]:
    print("轨道: %s" % s.strip())

srt = os.path.join(task_dir, "subtitle.srt")
if os.path.isfile(srt):
    lines = [l for l in open(srt, encoding="utf-8") if l.strip() and not l.strip().isdigit()
             and "-->" not in l]
    print("字幕: %d 条，首条=%s" % (len(lines), lines[0].strip() if lines else "空"))
else:
    print("字幕: 无")

frame = os.path.join(task_dir, "check_frame.png")
subprocess.run([ffmpeg, "-y", "-v", "error", "-ss", at, "-i", video,
                "-frames:v", "1", frame], check=True)
print("抽帧: %s" % frame)
