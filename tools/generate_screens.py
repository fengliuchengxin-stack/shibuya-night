#!/usr/bin/env python3
"""Generate every billboard/screen image in assets/screens/ from scratch.

All artwork here is original and procedural: gradients, geometric shapes and
fictional brand names drawn with Pillow. No photograph, advertisement image,
logo or third-party artwork is used, so the output can be redistributed with
the MIT-licensed code. Text is rendered with the system Noto Sans CJK font
(SIL Open Font License); only the rendered pixels are shipped.

Usage: python3 tools/generate_screens.py
Requires: Pillow (pip install pillow) and a Noto Sans CJK font. Set
SCREEN_FONT / SCREEN_FONT_BOLD to override the font paths.
"""
import math
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "screens"
SS = 2  # supersampling factor, downscaled before saving

FONT = os.environ.get("SCREEN_FONT", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
FONT_BOLD = os.environ.get("SCREEN_FONT_BOLD", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, int(size * SS))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(w, h, stops, diagonal=0.0):
    """stops: list of (position, (r, g, b))."""
    img = Image.new("RGB", (w * SS, h * SS))
    px = img.load()
    for y in range(h * SS):
        for x in range(0, w * SS, 4):
            t = (y / (h * SS)) * (1 - diagonal) + (x / (w * SS)) * diagonal
            for i in range(len(stops) - 1):
                p0, c0 = stops[i]
                p1, c1 = stops[i + 1]
                if p0 <= t <= p1:
                    c = lerp(c0, c1, (t - p0) / max(p1 - p0, 1e-6))
                    break
            else:
                c = stops[-1][1]
            for dx in range(4):
                if x + dx < w * SS:
                    px[x + dx, y] = c
    return img


def glow(img, cx, cy, r, color, alpha=160):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS],
              fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(r * SS * 0.55))
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))
    return img


def text(d, xy, s, size, color, bold=False, anchor="mm", spacing=0):
    x, y = xy[0] * SS, xy[1] * SS
    f = font(size, bold)
    if spacing:
        widths = [d.textlength(ch, font=f) for ch in s]
        total = sum(widths) + spacing * SS * (len(s) - 1)
        cx = x - total / 2 if "m" in anchor[0] else x
        for ch, wch in zip(s, widths):
            d.text((cx + wch / 2, y), ch, font=f, fill=color, anchor="mm")
            cx += wch + spacing * SS
    else:
        d.text((x, y), s, font=f, fill=color, anchor=anchor)


def vtext(d, x, y, s, size, color, bold=True, pitch=None):
    pitch = pitch or size * 1.18
    for i, ch in enumerate(s):
        text(d, (x, y + i * pitch), ch, size, color, bold)


def finish(img, name, w, h, seed=7):
    rng = random.Random(seed)
    d = ImageDraw.Draw(img, "RGBA")
    # film grain + vignette so flat gradients read as LED panels at night
    for _ in range(w * h // 90):
        x, y = rng.randrange(w * SS), rng.randrange(h * SS)
        v = rng.choice([(255, 255, 255, 14), (0, 0, 0, 18)])
        d.point((x, y), fill=v)
    img = img.resize((w, h), Image.LANCZOS)
    OUT.mkdir(parents=True, exist_ok=True)
    img.save(OUT / f"{name}.jpg", quality=88)
    print(name, img.size)


def skyline(d, w, h, base, color, seed=3, lit=(255, 214, 150)):
    rng = random.Random(seed)
    x = -10
    while x < w + 10:
        bw = rng.uniform(28, 74)
        bh = rng.uniform(h * 0.10, h * 0.30)
        d.rectangle([x * SS, (base - bh) * SS, (x + bw) * SS, base * SS], fill=color)
        for _ in range(int(bw * bh / 260)):
            wx, wy = x + rng.uniform(4, bw - 6), base - rng.uniform(6, bh - 4)
            d.rectangle([wx * SS, wy * SS, (wx + 3) * SS, (wy + 4) * SS],
                        fill=lit + (rng.randint(90, 220),))
        x += bw + rng.uniform(2, 10)


def stars(d, w, h, n=140, seed=5, ymax=0.7):
    rng = random.Random(seed)
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h * ymax)
        r = rng.choice([0.8, 1.1, 1.6])
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS],
                  fill=(255, 255, 240, rng.randint(70, 220)))


# ---------------------------------------------------------------- tall posters
def magnet():
    w, h = 558, 1536
    img = gradient(w, h, [(0, (10, 8, 38)), (0.35, (46, 16, 84)),
                          (0.62, (150, 24, 96)), (0.85, (240, 110, 90)),
                          (1, (26, 10, 44))], diagonal=0.25)
    img = glow(img, 400, 360, 240, (255, 170, 200), 130)
    img = glow(img, 110, 1050, 200, (90, 200, 255), 110)
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, w, h, 220, seed=11, ymax=0.55)
    d.ellipse([(318) * SS, 210 * SS, 618 * SS, 510 * SS], fill=(255, 226, 190, 235))
    d.ellipse([(352) * SS, 244 * SS, 584 * SS, 476 * SS], fill=(255, 196, 168, 255))
    # diagonal fashion ribbons
    for i, c in enumerate([(255, 209, 102, 200), (255, 107, 157, 190), (110, 231, 255, 170)]):
        y0 = 640 + i * 120
        d.polygon([(-40 * SS, y0 * SS), (w * SS, (y0 - 260) * SS),
                   (w * SS, (y0 - 196) * SS), (-40 * SS, (y0 + 64) * SS)], fill=c)
    # abstract figure: head, torso triangle, skirt fan
    cx, cy = 262, 900
    d.ellipse([(cx - 46) * SS, (cy - 250) * SS, (cx + 46) * SS, (cy - 158) * SS],
              fill=(24, 14, 44, 255))
    d.polygon([(cx - 58) * SS, (cy - 150) * SS, (cx + 58) * SS, (cy - 150) * SS,
               (cx + 26) * SS, (cy + 30) * SS, (cx - 26) * SS, (cy + 30) * SS],
              fill=(18, 10, 38, 255))
    for i in range(9):
        a = math.radians(-70 + i * 17.5)
        d.polygon([(cx) * SS, (cy + 26) * SS,
                   (cx + 250 * math.sin(a)) * SS, (cy + 26 + 300 * math.cos(a)) * SS,
                   (cx + 250 * math.sin(a + 0.24)) * SS,
                   (cy + 26 + 300 * math.cos(a + 0.24)) * SS],
                  fill=[(255, 107, 157, 235), (255, 170, 90, 235), (140, 90, 230, 235)][i % 3])
    skyline(d, w, h, h, (8, 6, 26, 255), seed=21)
    d.rectangle([0, 1330 * SS, w * SS, h * SS], fill=(10, 8, 30, 215))
    vtext(d, 84, 150, "夜の装い", 64, (255, 244, 230))
    text(d, (84, 520), "NEW", 30, (255, 214, 170), True, spacing=6)
    text(d, (84, 562), "SEASON", 30, (255, 214, 170), True, spacing=6)
    text(d, (w / 2, 1408), "LUMINA", 92, (255, 250, 240), True, spacing=14)
    text(d, (w / 2, 1478), "SHIBUYA  ·  2026", 30, (255, 220, 200), spacing=6)
    finish(img, "magnet", w, h, seed=101)


def watch_poster(name, w, h, brand, model, bg, accent, vertical=False):
    img = gradient(w, h, bg, diagonal=0.35)
    img = glow(img, w * 0.72, h * 0.30, w * 0.55, accent, 120)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(7):  # pulse wave
        pts = [(x, h * 0.78 + 26 * math.sin(x / 46 + i * 0.55) * math.exp(-abs(x - w / 2) / (w * 0.42)))
               for x in range(0, w, 8)]
        d.line([(x * SS, (y + i * 7) * SS) for x, y in pts],
               fill=accent + (150 - i * 18,), width=3 * SS)
    cx, cy = w / 2, h * (0.44 if vertical else 0.42)
    sw, sh = w * 0.42, h * (0.34 if vertical else 0.40)
    d.rounded_rectangle([(cx - sw * 0.30) * SS, (cy - sh * 0.95) * SS,
                         (cx + sw * 0.30) * SS, (cy + sh * 0.95) * SS],
                        radius=26 * SS, fill=(16, 42, 52, 255))
    for i in range(9):
        y = cy - sh * 0.9 + i * sh * 0.225
        d.line([(cx - sw * 0.30) * SS, y * SS, (cx + sw * 0.30) * SS, y * SS],
               fill=(120, 255, 205, 130), width=3 * SS)
    d.rounded_rectangle([(cx - sw / 2) * SS, (cy - sh / 2) * SS,
                         (cx + sw / 2) * SS, (cy + sh / 2) * SS],
                        radius=44 * SS, fill=(10, 26, 40, 255), outline=(230, 255, 248, 255),
                        width=5 * SS)
    d.rounded_rectangle([(cx - sw / 2 + 14) * SS, (cy - sh / 2 + 14) * SS,
                         (cx + sw / 2 - 14) * SS, (cy + sh / 2 - 14) * SS],
                        radius=34 * SS, fill=(14, 90, 84, 255))
    text(d, (cx, cy - sh * 0.16), "10:08", sw * 0.34, (240, 255, 250), True)
    text(d, (cx, cy + sh * 0.10), "♥ 72", sw * 0.20, (160, 255, 215), True)
    text(d, (cx, cy + sh * 0.30), "PULSE", sw * 0.16, (210, 255, 240), spacing=4)
    text(d, (w / 2, h * 0.10), brand, w * 0.115, (255, 255, 255), True, spacing=8)
    text(d, (w / 2, h * 0.905), model, w * 0.082, (255, 255, 255), True, spacing=3)
    text(d, (w / 2, h * 0.955), "心拍も、眠りも、街のリズムで。", w * 0.045, (235, 255, 248))
    finish(img, name, w, h, seed=hash(name) % 997)


def tea():
    w, h = 438, 1080
    img = gradient(w, h, [(0, (24, 32, 92)), (0.5, (58, 90, 180)),
                          (0.8, (240, 150, 190)), (1, (255, 214, 170))], diagonal=0.2)
    img = glow(img, 330, 240, 170, (255, 220, 180), 140)
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, w, h, 160, seed=31, ymax=0.5)
    rng = random.Random(9)
    for _ in range(46):  # bubbles
        x, y, r = rng.uniform(30, w - 30), rng.uniform(h * 0.42, h * 0.9), rng.uniform(4, 17)
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS],
                  outline=(255, 255, 255, 150), width=2 * SS)
    cx, top, bot = w / 2, 430, 920
    d.polygon([(cx - 118) * SS, top * SS, (cx + 118) * SS, top * SS,
               (cx + 84) * SS, bot * SS, (cx - 84) * SS, bot * SS],
              fill=(255, 176, 102, 225))
    d.polygon([(cx - 118) * SS, top * SS, (cx + 118) * SS, top * SS,
               (cx + 104) * SS, (top + 190) * SS, (cx - 104) * SS, (top + 190) * SS],
              fill=(255, 226, 170, 235))
    for i in range(14):  # tapioca pearls
        x = cx - 66 + (i % 5) * 33 + rng.uniform(-5, 5)
        y = bot - 34 - (i // 5) * 36
        d.ellipse([(x - 14) * SS, (y - 14) * SS, (x + 14) * SS, (y + 14) * SS],
                  fill=(46, 26, 40, 255))
    d.line([(cx + 46) * SS, (top - 150) * SS, (cx + 10) * SS, (top + 130) * SS],
           fill=(255, 92, 140, 255), width=26 * SS)
    d.rounded_rectangle([(cx - 132) * SS, (top - 26) * SS, (cx + 132) * SS, (top + 6) * SS],
                        radius=14 * SS, fill=(255, 250, 240, 255))
    text(d, (cx, 150), "星空茶", 104, (255, 250, 238), True, spacing=10)
    text(d, (cx, 248), "HOSHIZORA TEA", 34, (255, 230, 205), True, spacing=5)
    text(d, (cx, 316), "夜に溶ける、甘い星屑。", 30, (240, 244, 255))
    text(d, (cx, 1006), "NEW  ·  星屑ミルクティー", 32, (255, 255, 255), True)
    finish(img, "tea", w, h, seed=103)


def tea_side():
    w, h = 336, 720
    img = gradient(w, h, [(0, (30, 40, 110)), (0.6, (96, 80, 180)),
                          (1, (240, 150, 170))], diagonal=0.3)
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, w, h, 120, seed=41, ymax=0.8)
    vtext(d, w / 2, 90, "星空茶", 76, (255, 250, 238), pitch=96)
    text(d, (w / 2, 470), "HOSHIZORA", 30, (255, 230, 205), True, spacing=4)
    text(d, (w / 2, 516), "TEA", 30, (255, 230, 205), True, spacing=10)
    d.ellipse([(w / 2 - 52) * SS, 560 * SS, (w / 2 + 52) * SS, 664 * SS],
              fill=(255, 226, 170, 255))
    text(d, (w / 2, 612), "星", 56, (120, 60, 90), True)
    finish(img, "tea-side", w, h, seed=104)


# ---------------------------------------------------------------- LED plates
def plate(name, draw_fn, seed):
    w, h = 480, 400
    img, d = draw_fn(w, h)
    finish(img, name, w, h, seed=seed)


def east0(w, h):
    img = gradient(w, h, [(0, (8, 10, 54)), (0.6, (70, 20, 110)), (1, (200, 40, 110))],
                   diagonal=0.3)
    img = glow(img, 240, 150, 170, (255, 120, 200), 130)
    d = ImageDraw.Draw(img, "RGBA")
    for i, x in enumerate([60, 150, 330, 420]):  # stage beams
        d.polygon([(x) * SS, 0, (x + 26) * SS, 0, (240 + (i - 1.5) * 60) * SS, 330 * SS],
                  fill=(140, 220, 255, 66))
    for i in range(26):  # crowd hands
        x = 14 + i * 18
        d.line([x * SS, h * SS, (x + (8 if i % 2 else -8)) * SS, (h - 58 - (i * 37) % 44) * SS],
               fill=(10, 6, 26, 255), width=9 * SS)
        d.ellipse([(x - 9) * SS, (h - 34) * SS, (x + 9) * SS, (h - 2) * SS],
                  fill=(10, 6, 26, 255))
    text(d, (w / 2, 96), "CITY LIGHTS", 54, (255, 252, 255), True, spacing=3)
    text(d, (w / 2, 156), "夏の音楽会", 40, (255, 224, 240), True, spacing=8)
    text(d, (w / 2, 214), "SHIBUYA  /  SUMMER LIVE", 24, (190, 240, 255), spacing=3)
    text(d, (w / 2, 262), "08.27  OPEN 17:00", 26, (255, 214, 150), True)
    return img, d


def east1(w, h):
    img = gradient(w, h, [(0, (20, 110, 220)), (0.55, (110, 205, 250)),
                          (1, (255, 205, 190))], diagonal=0.2)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(6)
    for _ in range(16):
        x, y, r = rng.uniform(0, w), rng.uniform(40, h - 60), rng.uniform(26, 66)
        d.ellipse([(x - r) * SS, (y - r * 0.36) * SS, (x + r) * SS, (y + r * 0.36) * SS],
                  fill=(255, 255, 255, 190))
    # paper plane + dashed route
    for i in range(22):
        t = i / 21
        x, y = 40 + t * 360, 300 - 190 * math.sin(t * math.pi * 0.72)
        if i % 2 == 0:
            d.ellipse([(x - 4) * SS, (y - 4) * SS, (x + 4) * SS, (y + 4) * SS],
                      fill=(255, 255, 255, 235))
    d.polygon([(356) * SS, 96 * SS, (448) * SS, 62 * SS, (392) * SS, 148 * SS,
               (378) * SS, 116 * SS], fill=(255, 255, 255, 255))
    d.polygon([(378) * SS, 116 * SS, (392) * SS, 148 * SS, (366) * SS, 140 * SS],
              fill=(210, 230, 250, 255))
    text(d, (150, 84), "空の旅へ", 56, (255, 255, 255), True, spacing=6)
    text(d, (150, 140), "AOZORA TRAVEL", 26, (235, 248, 255), True, spacing=4)
    text(d, (w / 2, 356), "週末は、空の向こうへ。", 30, (20, 60, 120), True)
    return img, d


def east2(w, h):
    img = gradient(w, h, [(0, (42, 12, 20)), (0.6, (110, 26, 34)), (1, (196, 74, 40))],
                   diagonal=0.25)
    img = glow(img, 240, 230, 190, (255, 170, 90), 130)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(5):  # steam
        pts = [(170 + i * 36 + 16 * math.sin(y / 26 + i), y) for y in range(96, 196, 8)]
        d.line([(x * SS, y * SS) for x, y in pts], fill=(255, 240, 220, 170), width=6 * SS)
    d.pieslice([(90) * SS, 150 * SS, 390 * SS, 430 * SS], 0, 180, fill=(250, 244, 232, 255))
    d.ellipse([(90) * SS, 196 * SS, 390 * SS, 258 * SS], fill=(255, 196, 96, 255))
    for i in range(7):  # noodle swirls
        x, y = 140 + i * 34, 222 + (i % 2) * 12
        d.arc([(x - 22) * SS, (y - 12) * SS, (x + 22) * SS, (y + 12) * SS], 0, 300,
              fill=(255, 240, 200, 255), width=5 * SS)
    d.ellipse([(196) * SS, 196 * SS, 252 * SS, 238 * SS], fill=(255, 250, 240, 255))
    d.ellipse([(212) * SS, 206 * SS, 238 * SS, 230 * SS], fill=(255, 160, 60, 255))
    d.rectangle([(90) * SS, 330 * SS, 390 * SS, 344 * SS], fill=(60, 20, 26, 255))
    d.rectangle([0, 348 * SS, w * SS, h * SS], fill=(30, 8, 14, 235))
    text(d, (w / 2, 62), "夜のらーめん", 52, (255, 244, 224), True, spacing=6)
    text(d, (w / 2, 374), "深夜2時まで営業中", 28, (255, 226, 190), True)
    return img, d


def east3(w, h):
    img = gradient(w, h, [(0, (6, 8, 40)), (0.7, (24, 20, 90)), (1, (70, 30, 140))],
                   diagonal=0.3)
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, w, h, 200, seed=17, ymax=1.0)
    # rocket
    cx, cy = 330, 190
    d.polygon([(cx) * SS, (cy - 120) * SS, (cx + 52) * SS, (cy + 30) * SS,
               (cx - 52) * SS, (cy + 30) * SS], fill=(240, 244, 255, 255))
    d.ellipse([(cx - 24) * SS, (cy - 62) * SS, (cx + 24) * SS, (cy - 14) * SS],
              fill=(90, 200, 255, 255), outline=(30, 40, 90, 255), width=5 * SS)
    d.polygon([(cx - 52) * SS, (cy + 30) * SS, (cx - 96) * SS, (cy + 96) * SS,
               (cx - 30) * SS, (cy + 66) * SS], fill=(255, 92, 120, 255))
    d.polygon([(cx + 52) * SS, (cy + 30) * SS, (cx + 96) * SS, (cy + 96) * SS,
               (cx + 30) * SS, (cy + 66) * SS], fill=(255, 92, 120, 255))
    d.polygon([(cx - 26) * SS, (cy + 44) * SS, (cx + 26) * SS, (cy + 44) * SS,
               (cx) * SS, (cy + 140) * SS], fill=(255, 190, 80, 240))
    text(d, (150, 110), "STAR", 62, (255, 255, 255), True, spacing=4)
    text(d, (150, 176), "RUNNER", 62, (140, 230, 255), True, spacing=4)
    text(d, (150, 238), "新作ゲーム発売中", 28, (255, 224, 240), True)
    text(d, (w / 2, 366), "PRESS START  ▶", 26, (255, 230, 160), True, spacing=3)
    return img, d


def east4(w, h):
    img = gradient(w, h, [(0, (255, 214, 226)), (0.55, (255, 170, 200)),
                          (1, (196, 130, 220))], diagonal=0.4)
    img = glow(img, 360, 110, 150, (255, 255, 255), 150)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(23)
    for _ in range(30):
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(6, 30)
        d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS],
                  fill=(255, 255, 255, 70))
    # serum bottle
    cx = 348
    d.rounded_rectangle([(cx - 52) * SS, 150 * SS, (cx + 52) * SS, 340 * SS],
                        radius=22 * SS, fill=(255, 250, 246, 235),
                        outline=(200, 120, 160, 255), width=4 * SS)
    d.rectangle([(cx - 16) * SS, 104 * SS, (cx + 16) * SS, 150 * SS], fill=(120, 70, 110, 255))
    d.ellipse([(cx - 24) * SS, 78 * SS, (cx + 24) * SS, 112 * SS], fill=(70, 44, 84, 255))
    text(d, (cx, 226), "LUMI", 34, (170, 80, 130), True, spacing=3)
    text(d, (cx, 268), "SERUM", 22, (170, 80, 130), spacing=4)
    text(d, (148, 120), "LUMIÈRE", 48, (110, 44, 96), True, spacing=2)
    text(d, (148, 182), "肌に、星の光を。", 32, (140, 60, 116), True)
    text(d, (148, 238), "新発売", 30, (255, 255, 255), True)
    d.rounded_rectangle([(88) * SS, 214 * SS, 208 * SS, 262 * SS], radius=24 * SS,
                        outline=(255, 255, 255, 255), width=3 * SS)
    text(d, (148, 330), "SKIN CARE  ·  2026", 22, (130, 70, 120), spacing=3)
    return img, d


def dip(w, h):
    img = gradient(w, h, [(0, (0, 140, 230)), (0.6, (0, 90, 200)), (1, (10, 40, 130))],
                   diagonal=0.3)
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(12, h, 24):  # halftone
        for x in range(12 + (y // 24 % 2) * 12, w, 24):
            r = 2 + 5 * (x / w)
            d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS],
                      fill=(160, 225, 255, 90))
    d.ellipse([(250) * SS, 60 * SS, 470 * SS, 280 * SS], fill=(255, 80, 110, 200))
    text(d, (360, 170), "pop!", 96, (255, 255, 255), True)
    text(d, (140, 120), "音楽と、", 46, (255, 255, 255), True)
    text(d, (140, 178), "夏。", 46, (255, 255, 255), True)
    text(d, (w / 2, 330), "SUMMER LIVE  ·  08.27", 30, (255, 236, 180), True, spacing=3)
    return img, d


def west0(w, h):
    img = gradient(w, h, [(0, (30, 22, 40)), (0.6, (74, 44, 52)), (1, (140, 84, 60))],
                   diagonal=0.25)
    img = glow(img, 340, 130, 150, (255, 200, 140), 130)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(3):
        pts = [(300 + i * 40 + 14 * math.sin(y / 24 + i * 2), y) for y in range(70, 170, 8)]
        d.line([(x * SS, y * SS) for x, y in pts], fill=(255, 240, 220, 180), width=6 * SS)
    d.rounded_rectangle([(258) * SS, 176 * SS, 422 * SS, 300 * SS], radius=18 * SS,
                        fill=(250, 244, 234, 255))
    d.arc([(398) * SS, 196 * SS, 470 * SS, 282 * SS], -80, 80, fill=(250, 244, 234, 255),
          width=16 * SS)
    d.ellipse([(258) * SS, 162 * SS, 422 * SS, 196 * SS], fill=(120, 72, 44, 255))
    text(d, (340, 244), "SORA", 36, (110, 64, 44), True, spacing=4)
    text(d, (140, 110), "SORA", 58, (255, 244, 224), True, spacing=6)
    text(d, (140, 172), "COFFEE", 58, (255, 214, 170), True, spacing=6)
    text(d, (140, 240), "夜更けの一杯。", 30, (255, 236, 214), True)
    text(d, (w / 2, 362), "OPEN  ·  7:00 – 23:00", 24, (255, 226, 190), spacing=3)
    return img, d


def west1(w, h):
    img = gradient(w, h, [(0, (16, 24, 64)), (0.65, (40, 52, 120)), (1, (90, 70, 150))],
                   diagonal=0.2)
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, w, h, 120, seed=29, ymax=0.6)
    rng = random.Random(4)
    x = 36
    while x < w - 50:  # book spines
        bw = rng.uniform(26, 44)
        bh = rng.uniform(110, 170)
        c = rng.choice([(220, 90, 110), (90, 180, 220), (250, 200, 110),
                        (140, 220, 170), (200, 150, 240)])
        d.rounded_rectangle([x * SS, (h - 46 - bh) * SS, (x + bw) * SS, (h - 46) * SS],
                            radius=5 * SS, fill=c + (255,))
        d.line([(x + 6) * SS, (h - 46 - bh + 22) * SS, (x + bw - 6) * SS,
                (h - 46 - bh + 22) * SS], fill=(255, 255, 255, 200), width=3 * SS)
        x += bw + 7
    d.rectangle([0, (h - 46) * SS, w * SS, (h - 34) * SS], fill=(24, 18, 44, 255))
    text(d, (w / 2, 78), "星の劇場", 60, (255, 248, 230), True, spacing=10)
    text(d, (w / 2, 140), "BOOKS  &  STAGE", 26, (200, 220, 255), spacing=5)
    return img, d


def west2(w, h):
    img = gradient(w, h, [(0, (240, 248, 255)), (1, (196, 226, 248))], diagonal=0.3)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(8)
    for i in range(9):  # map streets
        y = 30 + i * 44
        d.line([(0, y * SS), (w * SS, (y + rng.uniform(-40, 40)) * SS)],
               fill=(255, 255, 255, 255), width=13 * SS)
        x = 26 + i * 56
        d.line([(x * SS, 0), ((x + rng.uniform(-50, 50)) * SS, h * SS)],
               fill=(255, 255, 255, 255), width=13 * SS)
    d.line([(30) * SS, 340 * SS, (170) * SS, 250 * SS, (300) * SS, 270 * SS,
            (392) * SS, 150 * SS], fill=(255, 92, 120, 255), width=9 * SS, joint="curve")
    d.ellipse([(366) * SS, 92 * SS, 420 * SS, 146 * SS], fill=(255, 92, 120, 255))
    d.polygon([(380) * SS, 138 * SS, (406) * SS, 138 * SS, (393) * SS, 176 * SS],
              fill=(255, 92, 120, 255))
    d.ellipse([(382) * SS, 108 * SS, 404 * SS, 130 * SS], fill=(255, 255, 255, 255))
    d.rounded_rectangle([(28) * SS, 28 * SS, 300 * SS, 128 * SS], radius=18 * SS,
                        fill=(16, 42, 92, 255))
    text(d, (164, 66), "渋谷ガイド", 44, (255, 255, 255), True, spacing=4)
    text(d, (164, 108), "SHIBUYA GUIDE", 22, (170, 220, 255), spacing=4)
    text(d, (150, 362), "迷ったら、ここから。", 28, (24, 64, 120), True)
    return img, d


def west3(w, h):
    img = gradient(w, h, [(0, (14, 10, 44)), (0.6, (52, 20, 70)), (1, (120, 36, 70))],
                   diagonal=0.2)
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, w, h, 90, seed=37, ymax=0.5)
    rng = random.Random(12)
    for row, (y0, scale) in enumerate([(70, 0.8), (150, 1.0)]):
        d.line([(0, (y0 - 34) * SS), (w * SS, (y0 - 6) * SS)], fill=(20, 14, 36, 255),
               width=4 * SS)
        for i in range(6):
            x = 44 + i * 80 + (20 if row else 0)
            y = y0 + 14 * math.sin(i * 1.3 + row)
            c = [(255, 120, 90), (255, 190, 90), (255, 110, 160), (140, 220, 255)][(i + row) % 4]
            d.line([x * SS, (y - 40 * scale) * SS, x * SS, (y - 18 * scale) * SS],
                   fill=(20, 14, 36, 255), width=3 * SS)
            d.ellipse([(x - 27 * scale) * SS, (y - 20 * scale) * SS,
                       (x + 27 * scale) * SS, (y + 34 * scale) * SS], fill=c + (255,))
            for k in range(-2, 3):
                d.arc([(x - 27 * scale + abs(k) * 7 * scale) * SS, (y - 20 * scale) * SS,
                       (x + 27 * scale - abs(k) * 7 * scale) * SS, (y + 34 * scale) * SS],
                      90, 270, fill=(0, 0, 0, 70), width=2 * SS)
            text(d, (x, y + 7 * scale), "祭", 26 * scale, (90, 30, 40), True)
    skyline(d, w, h, h, (10, 8, 30, 255), seed=43)
    d.rectangle([0, 258 * SS, w * SS, h * SS], fill=(12, 8, 34, 225))
    text(d, (w / 2, 300), "夜市", 64, (255, 244, 224), True, spacing=18)
    text(d, (w / 2, 356), "NIGHT MARKET  ·  毎週金曜", 24, (255, 220, 190), spacing=3)
    return img, d


# ---------------------------------------------------------------- dusk panorama
def dusk():
    W, H = 512, 1536
    img = gradient(W, H, [(0, (16, 60, 160)), (0.30, (70, 150, 230)),
                          (0.52, (250, 180, 150)), (0.66, (255, 140, 140)),
                          (0.82, (90, 70, 160)), (1, (20, 24, 70))])
    img = glow(img, 256, 900, 300, (255, 200, 150), 150)
    d = ImageDraw.Draw(img, "RGBA")
    stars(d, W, H, 160, seed=53, ymax=0.34)
    d.ellipse([(196) * SS, 800 * SS, 316 * SS, 920 * SS], fill=(255, 226, 180, 255))
    rng = random.Random(15)
    for _ in range(22):  # clouds
        x, y, r = rng.uniform(0, W), rng.uniform(500, 980), rng.uniform(50, 130)
        d.ellipse([(x - r) * SS, (y - r * 0.22) * SS, (x + r) * SS, (y + r * 0.22) * SS],
                  fill=(255, 220, 215, 90))
    # snow-capped cone mountain (generic landscape, drawn from shapes)
    d.polygon([(256) * SS, 1010 * SS, (492) * SS, 1330 * SS, (20) * SS, 1330 * SS],
              fill=(38, 52, 120, 255))
    d.polygon([(256) * SS, 1010 * SS, (330) * SS, 1112 * SS, (292) * SS, 1096 * SS,
               (256) * SS, 1124 * SS, (220) * SS, 1096 * SS, (182) * SS, 1112 * SS],
              fill=(248, 250, 255, 255))
    for i in range(5):  # foothill ridges
        pts = [(x, 1300 + i * 48 + 26 * math.sin(x / 60 + i * 2.1)) for x in range(0, W + 16, 16)]
        d.polygon([(x * SS, y * SS) for x, y in pts] + [(W * SS, H * SS), (0, H * SS)],
                  fill=[(30, 44, 104), (24, 36, 88), (18, 28, 72), (13, 20, 56), (9, 14, 42)][i] + (255,))
    skyline(d, W, H, H, (6, 8, 26, 255), seed=59)
    # pieces are placed on the panorama sheet by src/art.js duskArtwork():
    # top at (0,92) sized 512x579, bottom at (72,740) sized 329x710.
    top = img.crop((0, 92 * SS, W * SS, 671 * SS)).resize((424, 594), Image.LANCZOS)
    top.save(OUT / "dusk-top.jpg", quality=88)
    print("dusk-top", top.size)
    bottom = img.crop((72 * SS, 740 * SS, 401 * SS, 1450 * SS)).resize((336, 720), Image.LANCZOS)
    bottom.save(OUT / "dusk-bottom.jpg", quality=88)
    print("dusk-bottom", bottom.size)


def main():
    magnet()
    watch_poster("mint", 591, 876, "AURORA", "PULSE FIT 4",
                 [(0, (10, 200, 140)), (0.5, (190, 250, 220)), (1, (10, 160, 190))],
                 (120, 255, 205))
    tea()
    tea_side()
    for name, fn, seed in [("east0", east0, 201), ("east1", east1, 202),
                           ("east2", east2, 203), ("east3", east3, 204),
                           ("east4", east4, 205), ("dip", dip, 206),
                           ("west0", west0, 207), ("west1", west1, 208),
                           ("west2", west2, 209), ("west3", west3, 210)]:
        plate(name, fn, seed)
    dusk()


if __name__ == "__main__":
    main()
