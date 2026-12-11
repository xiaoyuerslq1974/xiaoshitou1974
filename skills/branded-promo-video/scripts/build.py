# -*- coding: utf-8 -*-
"""逐帧精雕宣传片引擎：读 config.py -> 配音 -> 逐帧渲染 -> 编码合成。

用法：
  python build.py                       # 用同目录 config.py（先复制 config.example.py）
  python build.py --config 路径/config.py
  python build.py --no-vo               # 复用已有配音（改了画面没改文案时省时间）

依赖：pip install edge-tts pillow imageio-ffmpeg
"""
import os, sys, subprocess, argparse, asyncio, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import imageio_ffmpeg

# ---------- 载入配置 ----------
def load_config(path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("promo_config", path)
    cfg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cfg)
    cfg.validate()
    return cfg

# ---------- 字体 ----------
def make_font(size, bold=False):
    cands = ([r"C:/Windows/Fonts/msyhbd.ttc"] if bold else []) + [
        r"C:/Windows/Fonts/msyh.ttc", r"C:/Windows/Fonts/simhei.ttf",
        r"C:/Windows/Fonts/simsun.ttc"]
    for p in cands:
        if os.path.isfile(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()

# ---------- 配音 ----------
async def _tts_one(text, voice, rate, out):
    last = None
    for attempt in range(6):
        try:
            import edge_tts
            await edge_tts.Communicate(text, voice, rate=rate).save(out)
            if os.path.getsize(out) > 2000:
                return True
        except Exception as e:
            last = e
        await asyncio.sleep(1.5 * (attempt + 1))
    print(f"  [警告] 配音生成失败: {last}")
    return False

def gen_vo(cfg, vo_dir):
    os.makedirs(vo_dir, exist_ok=True)
    async def run():
        ok = True
        for i, s in enumerate(cfg.SCENES):
            out = os.path.join(vo_dir, f"v{i}.mp3")
            if os.path.exists(out) and os.path.getsize(out) > 2000:
                continue
            if not await _tts_one(s["narration"], cfg.VOICE, cfg.RATE, out):
                ok = False
        return ok
    if not asyncio.run(run()):
        print("有配音段生成失败，请检查网络后重试。")
        return False
    return True

def adur(exe, p):
    r = subprocess.run([exe, "-i", p], capture_output=True, text=True)
    for l in r.stderr.splitlines():
        if "Duration" in l:
            h, m, s = l.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0

# ---------- 绘图工具 ----------
class Canvas:
    def __init__(self, cfg):
        self.cfg = cfg
        self.W, self.H = cfg.W, cfg.H
        self.F = {
            "huge":  make_font(int(self.W * 0.096), True),
            "title": make_font(int(self.W * 0.074), True),
            "mid":   make_font(int(self.W * 0.052), True),
            "body":  make_font(int(self.W * 0.039)),
            "small": make_font(int(self.W * 0.031)),
            "sub":   make_font(int(self.W * 0.037), True),
            "tiny":  make_font(int(self.W * 0.026)),
            "code":  make_font(int(self.W * 0.043), True),
        }
        self.base = self._gradient()

    def _gradient(self):
        img = Image.new("RGB", (1, self.H)); d = ImageDraw.Draw(img)
        for y in range(self.H):
            k = y / (self.H - 1)
            d.point((0, y), tuple(int(self.cfg.BG_TOP[i] + (self.cfg.BG_BOT[i] - self.cfg.BG_TOP[i]) * k) for i in range(3)))
        return img.resize((self.W, self.H))

    def c(self, key):
        return self.cfg.COLORS.get(key, self.cfg.COLORS["white"])

    def glow(self, img, cx, cy, r, color, alpha=60):
        lay = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([cx-r, cy-r, cx+r, cy+r], fill=tuple(color)+(alpha,))
        lay = lay.filter(ImageFilter.GaussianBlur(r // 3))
        img.alpha_composite(lay)

    def wrap(self, draw, text, fnt, maxw):
        lines, cur = [], ""
        for ch in text:
            if ch == "\n":
                lines.append(cur); cur = ""; continue
            if draw.textlength(cur + ch, font=fnt) > maxw:
                lines.append(cur); cur = ch
            else:
                cur += ch
        if cur: lines.append(cur)
        return lines

    @staticmethod
    def ease(x):
        return 1 - (1 - x) ** 3

    def center_block(self, img, lines, cy, appear):
        d = ImageDraw.Draw(img); y = cy
        for i, item in enumerate(lines):
            fnt = self.F[item.get("size", "mid")]
            color = self.c(item.get("color", "white"))
            ls = self.wrap(d, item["text"], fnt, int(self.W * 0.84))
            h = sum(fnt.size * 1.42 for _ in ls)
            p = max(0.0, min(1.0, (appear - i * 0.16) / 0.55))
            gap = 24 if i < len(lines) - 1 else 0
            if p <= 0:
                y += h + gap; continue
            e = self.ease(p); dy = int((1 - e) * 34)
            col = tuple(int(cn * e + b * (1-e)) for cn, b in zip(color, self.cfg.BG_BOT))
            for ln in ls:
                tw = d.textlength(ln, font=fnt)
                d.text(((self.W - tw)/2, y + dy), ln, font=fnt, fill=col)
                y += fnt.size * 1.42
            y += gap
        return y

    def stamp(self, img, cx, cy, scale=1.0, alpha=255):
        lay = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        blue = self.c("blue"); s = scale; r = self.W * 0.14 * s
        d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=blue+(alpha,), width=int(9*s))
        d.ellipse([cx-r+14*s, cy-r+14*s, cx+r-14*s, cy+r-14*s],
                  outline=blue+(int(alpha*0.5),), width=int(3*s))
        stones = [(-88, 26, 88, 92), (-70, -30, 70, 34), (-50, -82, 50, -24)]
        for key, (x1, y1, x2, y2) in zip(self.cfg.STAMP_STONES, stones):
            col = self.c(key)
            d.rounded_rectangle([cx+x1*s, cy+y1*s, cx+x2*s, cy+y2*s], radius=int(16*s),
                                fill=col+(alpha,), outline=(255,255,255,int(alpha*0.85)), width=int(3*s))
        txt = "".join(self.cfg.STAMP_LINES)
        f = make_font(int(52*s), True); tw = d.textlength(txt, font=f)
        d.text((cx - tw/2, cy - 78*s), txt, font=f, fill=(255,255,255,alpha))
        img.alpha_composite(lay)

    def subtitle(self, img, text, t_in, dur=0.4):
        p = max(0.0, min(1.0, t_in / dur))
        if p <= 0: return
        cap = Image.new("RGBA", (self.W, self.H), (0,0,0,0)); dc = ImageDraw.Draw(cap)
        fnt = self.F["sub"]; tw = dc.textlength(text, font=fnt)
        x0 = (self.W - tw)/2 - 30; y0 = self.H - int(self.H*0.13)
        a = int(200 * self.ease(p))
        dc.rounded_rectangle([x0, y0-18, x0+tw+60, y0+74], radius=14, fill=(0,0,0,a))
        dc.text(((self.W-tw)/2, y0), text, font=fnt, fill=(255,255,255,int(255*self.ease(p))))
        img.alpha_composite(cap)

    def progress(self, img, frac):
        d = ImageDraw.Draw(img); y = self.H - int(self.H*0.048)
        d.rectangle([0, y, self.W, y+5], fill=(255,255,255,26))
        d.rectangle([0, y, int(self.W*frac), y+5], fill=self.c("blue"))

    def logo_corner(self, img, alpha=200):
        p = getattr(self.cfg, "LOGO_PATH", "")
        if not p or not os.path.exists(p): return
        lg = Image.open(p).convert("RGBA"); lg.thumbnail((int(self.W*0.28), int(self.W*0.11)))
        a = lg.copy()
        if alpha < 255:
            a.putalpha(a.getchannel("A").point(lambda x: int(x*alpha/255)))
        lay = Image.new("RGBA", (self.W, self.H), (0,0,0,0))
        lay.alpha_composite(a, (self.W - lg.width - 70, self.H - 210))
        img.alpha_composite(lay)

# ---------- 场景渲染 ----------
def render_scene(cv, img, scene, local):
    t = scene["type"]; W, H = cv.W, cv.H; d = ImageDraw.Draw(img)

    if t == "hook":
        cv.glow(img, W//2, int(H*0.375), int(W*0.44), cv.c(scene.get("glow","accent")), 40)
        p = min(1.0, local/0.5)
        if p > 0 and scene.get("kicker"):
            tw = d.textlength(scene["kicker"], font=cv.F["tiny"])
            d.text(((W-tw)/2, int(H*0.245)), scene["kicker"], font=cv.F["tiny"],
                   fill=tuple(int(c*p) for c in cv.c("dim")))
        cv.center_block(img, scene["lines"], int(H*0.33), local-0.12)
        if scene.get("decor") == "question":
            pp = max(0.0, min(1.0, (local-0.6)/0.6)); e = cv.ease(pp)
            fq = make_font(int(W*0.14), True)
            for x, y, a in [(int(W*0.14), int(H*0.51), int(70*e)), (int(W*0.78), int(H*0.58), int(55*e))]:
                d.text((x, y), "?", font=fq, fill=(239,91,62,a))
        cv.subtitle(img, scene["subtitle"], local-0.7)

    elif t == "statement":
        cv.glow(img, W//2, int(H*0.33), int(W*0.44), cv.c(scene.get("glow","blue")), 46)
        if scene.get("stamp"):
            cv.stamp(img, W//2, int(H*0.245), scale=0.9, alpha=int(255*min(1.0, local/0.5)))
        cv.center_block(img, scene["lines"], int(H*0.375), local-0.2)
        cv.subtitle(img, scene["subtitle"], local-0.9)

    elif t == "list":
        cv.glow(img, int(W*0.24), int(H*0.31), int(W*0.33), cv.c("teal"), 34)
        cv.glow(img, int(W*0.78), int(H*0.68), int(W*0.33), cv.c("amber"), 30)
        p = min(1.0, local/0.5)
        if p > 0:
            tw = d.textlength(scene["title"], font=cv.F["mid"])
            d.text(((W-tw)/2, int(H*0.19)), scene["title"], font=cv.F["mid"],
                   fill=tuple(int(c*cv.ease(p)) for c in cv.c("white")))
        for i, row in enumerate(scene["rows"]):
            pp = max(0.0, min(1.0, (local-0.3-i*0.28)/0.5))
            if pp <= 0: continue
            e = cv.ease(pp); y = int(H*0.26) + i*int(H*0.122); dx = int((1-e)*-40)
            col = cv.c(row["color"]); box = Image.new("RGBA", (W,H), (0,0,0,0)); db = ImageDraw.Draw(box)
            a = int(255*e); x1, x2 = int(W*0.083), W - int(W*0.083); bh = int(H*0.10)
            db.rounded_rectangle([x1+dx, y, x2+dx, y+bh], radius=18,
                                 fill=(255,255,255,int(14*e)), outline=col+(int(100*e),), width=2)
            db.rectangle([x1+dx, y, x1+6+dx, y+bh], fill=col+(a,))
            db.text((int(W*0.13)+dx, y+int(bh*0.15)), row["name"], font=cv.F["mid"], fill=(255,255,255,a))
            db.text((int(W*0.13)+dx, y+int(bh*0.57)), row["code"], font=cv.F["small"], fill=col+(a,))
            img.alpha_composite(box)
        cv.subtitle(img, scene["subtitle"], local-0.9)

    elif t == "cards":
        cv.glow(img, W//2, int(H*0.365), int(W*0.46), cv.c("blue"), 42)
        p = min(1.0, local/0.5)
        if p > 0:
            tw = d.textlength(scene["title"], font=cv.F["title"])
            d.text(((W-tw)/2, int(H*0.21)), scene["title"], font=cv.F["title"],
                   fill=tuple(int(c*cv.ease(p)) for c in cv.c("white")))
        for i, card in enumerate(scene["cards"]):
            pp = max(0.0, min(1.0, (local-0.4-i*0.5)/0.55))
            if pp <= 0: continue
            e = cv.ease(pp); y = int(H*0.32) + i*int(H*0.198)
            col = cv.c(card["color"]); box = Image.new("RGBA", (W,H), (0,0,0,0)); db = ImageDraw.Draw(box)
            a = int(255*e); x1, x2 = int(W*0.083), W - int(W*0.083); bh = int(H*0.167)
            db.rounded_rectangle([x1, y, x2, y+bh], radius=22,
                                 fill=col+(int(30*e),), outline=col+(a,), width=3)
            tw = db.textlength(card["name"], font=cv.F["code"])
            db.text(((W-tw)/2, y+int(bh*0.17)), card["name"], font=cv.F["code"], fill=(255,255,255,a))
            tw2 = db.textlength(card["desc"], font=cv.F["small"])
            db.text(((W-tw2)/2, y+int(bh*0.47)), card["desc"], font=cv.F["small"], fill=(230,238,250,a))
            img.alpha_composite(box)
        cv.subtitle(img, scene["subtitle"], local-0.9)

    elif t == "stats":
        cv.glow(img, W//2, int(H*0.41), int(W*0.48), cv.c(scene.get("glow","teal")), 34)
        cv.center_block(img, scene["lines"], int(H*0.31), local-0.15)
        pp = max(0.0, min(1.0, (local-1.6)/0.5))
        if pp > 0:
            e = cv.ease(pp); x = int(W*0.10); y = int(H*0.698)
            for chip in scene.get("chips", []):
                col = cv.c(chip["color"]); tw = d.textlength(chip["text"], font=cv.F["small"])
                lay = Image.new("RGBA", (W,H), (0,0,0,0)); dl = ImageDraw.Draw(lay)
                dl.rounded_rectangle([x, y, x+tw+48, y+64], radius=14,
                                     fill=col+(int(40*e),), outline=col+(int(160*e),), width=2)
                dl.text((x+24, y+10), chip["text"], font=cv.F["small"], fill=(255,255,255,int(255*e)))
                img.alpha_composite(lay); x += tw + 70
        cv.subtitle(img, scene["subtitle"], local-0.9)

    elif t == "brand":
        cv.glow(img, W//2, int(H*0.43), int(W*0.52), cv.c(scene.get("glow","blue")), 52)
        if scene.get("stamp"):
            cv.stamp(img, W//2, int(H*0.27), scale=1.15, alpha=int(255*min(1.0, local/0.6)))
        cv.center_block(img, scene["lines"], int(H*0.52), local-0.35)
        pp = max(0.0, min(1.0, (local-1.3)/0.5))
        if pp > 0 and scene.get("en"):
            e = cv.ease(pp); tw = d.textlength(scene["en"], font=cv.F["tiny"])
            d.text(((W-tw)/2, int(H*0.646)), scene["en"], font=cv.F["tiny"],
                   fill=tuple(int(c*e) for c in cv.c("dim")))
        cv.logo_corner(img)
        cv.subtitle(img, scene["subtitle"], local-0.7)

# ---------- 主流程 ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=os.path.join(os.path.dirname(__file__), "config.py"))
    ap.add_argument("--no-vo", action="store_true", help="复用已有配音，跳过生成")
    args = ap.parse_args()
    cfg = load_config(args.config)

    exe = imageio_ffmpeg.get_ffmpeg_exe()
    vo_dir = os.path.join(cfg.WORKDIR, "vo")
    frames = os.path.join(cfg.WORKDIR, "frames")
    os.makedirs(frames, exist_ok=True)

    if not args.no_vo:
        print("生成配音...")
        if not gen_vo(cfg, vo_dir):
            sys.exit(1)

    vo_files = [os.path.join(vo_dir, f"v{i}.mp3") for i in range(len(cfg.SCENES))]
    durs = [adur(exe, p) for p in vo_files]
    print("分段时长:", [round(x,2) for x in durs])
    bounds = []; t = 0.0
    for d in durs:
        bounds.append((t, t+d)); t += d + cfg.GAP
    TOTAL = t + 0.5
    print("总长:", round(TOTAL,2), "秒 |", "总帧:", int(TOTAL*cfg.FPS))

    cv = Canvas(cfg)
    def scene_at(t):
        for i, (a, b) in enumerate(bounds):
            if t < b or i == len(bounds)-1:
                return i, a, b-a
        return 0, 0, 1

    total_frames = int(TOTAL*cfg.FPS)
    for f in range(total_frames):
        t = f/cfg.FPS
        img = cv.base.copy().convert("RGBA")
        idx, start, dur = scene_at(t); local = t-start
        render_scene(cv, img, cfg.SCENES[idx], local)
        if idx > 0 and local < 0.35:
            prev = cv.base.copy().convert("RGBA")
            pidx, pa, pd = scene_at(max(0, start-0.01))
            render_scene(cv, prev, cfg.SCENES[pidx], start-pa)
            img = Image.blend(prev, img, cv.ease(local/0.35))
        cv.progress(img, min(1.0, t/TOTAL))
        img.convert("RGB").save(os.path.join(frames, f"f{f:04d}.png"), quality=92)
        if f % 120 == 0: print("  帧", f, "/", total_frames, flush=True)
    print("帧渲染完成")

    # 音轨
    sil = os.path.join(cfg.WORKDIR, "sil.m4a")
    subprocess.run([exe, "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                    "-t", str(cfg.GAP), sil], capture_output=True)
    cl = os.path.join(cfg.WORKDIR, "audio.txt")
    with open(cl, "w", encoding="utf-8") as fh:
        for i, p in enumerate(vo_files):
            fh.write(f"file '{p.replace(os.sep,'/')}'\n")
            if i < len(vo_files)-1: fh.write(f"file '{sil.replace(os.sep,'/')}'\n")
    voice = os.path.join(cfg.WORKDIR, "voice.m4a")
    r = subprocess.run([exe, "-y", "-f", "concat", "-safe", "0", "-i", cl,
                        "-c:a", "aac", "-b:a", "160k", voice], capture_output=True, text=True)
    print("配音轨:", r.returncode)

    # 编码合成
    vo_only = os.path.join(cfg.WORKDIR, "video_only.mp4")
    r = subprocess.run([exe, "-y", "-framerate", str(cfg.FPS), "-i", os.path.join(frames, "f%04d.png"),
                        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                        "-pix_fmt", "yuv420p", vo_only], capture_output=True, text=True)
    print("视频编码:", r.returncode)
    if r.returncode: print(r.stderr[-600:]); sys.exit(1)

    os.makedirs(os.path.dirname(cfg.OUTPUT), exist_ok=True)
    r = subprocess.run([exe, "-y", "-i", vo_only, "-i", voice,
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                        "-shortest", "-movflags", "+faststart", cfg.OUTPUT],
                       capture_output=True, text=True)
    if r.returncode: print(r.stderr[-600:]); sys.exit(1)
    print("成片:", cfg.OUTPUT)
    print("体积:", round(os.path.getsize(cfg.OUTPUT)/1024/1024, 2), "MB")

if __name__ == "__main__":
    main()
