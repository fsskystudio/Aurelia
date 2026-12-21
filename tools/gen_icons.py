#!/usr/bin/env python3
"""Generate Aurelia Android launcher icons and splash screens with Pillow.

Outputs (repo-relative):
  res/mipmap-{mdpi,hdpi,xhdpi,xxhdpi,xxxhdpi}/ic_launcher.png
  res/mipmap-{...}/ic_launcher_round.png
  res/mipmap-{...}/ic_launcher_foreground.png   (adaptive icon foreground, 108dp canvas)
  res/drawable/splash.png
  res/drawable-port-{...}/splash.png
  res/drawable-land-{...}/splash.png

Usage: python3 tools/gen_icons.py
Source avatar: www/assets/embed/avatar.webp (falls back to tools/avatar.jpg)
"""
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / 'res'

SRC_CANDIDATES = [
    ROOT / 'www' / 'assets' / 'embed' / 'avatar.webp',
    ROOT / 'tools' / 'avatar.jpg',
]
SRC = next((p for p in SRC_CANDIDATES if p.is_file()), None)
if SRC is None:
    sys.exit('avatar source not found: ' + ', '.join(str(p) for p in SRC_CANDIDATES))

FONT_BOLD_CANDIDATES = [
    '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
]
FONT_CJK_CANDIDATES = [
    '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
    '/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc',
    '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf',
    '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
]


def font(paths, size):
    for p in paths:
        if pathlib.Path(p).is_file():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def gradient(size, c1, c2):
    """Diagonal gradient image (RGB) from c1 (top-left) to c2 (bottom-right)."""
    w, h = size
    base = Image.new('RGB', (w, h), c1)
    px = base.load()
    for y in range(h):
        for x in range(w):
            t = (x / max(1, w - 1) + y / max(1, h - 1)) / 2.0
            px[x, y] = (
                int(c1[0] + (c2[0] - c1[0]) * t),
                int(c1[1] + (c2[1] - c1[1]) * t),
                int(c1[2] + (c2[2] - c1[2]) * t),
            )
    return base


def avatar_circle(size, diameter, shift_y=0.0):
    """Circular avatar image (RGBA) of the given diameter."""
    av = Image.open(SRC).convert('RGB')
    w, h = av.size
    side = min(w, h)
    left = (w - side) // 2
    top = max(0, min(h - side, int((h - side) / 2 - shift_y * side)))
    av = av.crop((left, top, left + side, top + side)).resize((diameter, diameter), Image.LANCZOS)
    mask = Image.new('L', (diameter, diameter), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, diameter - 1, diameter - 1), fill=255)
    out = Image.new('RGBA', (diameter, diameter), (0, 0, 0, 0))
    out.paste(av, (0, 0), mask)
    return out


def draw_shadow(canvas, center, radius, blur):
    """Soft purple shadow disc onto RGBA canvas."""
    w, h = canvas.size
    layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = center
    d.ellipse((cx - radius, cy - radius + radius * 0.08, cx + radius, cy + radius + radius * 0.08),
              fill=(60, 35, 130, 95))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(layer)


def rounded_mask(size, radius):
    mask = Image.new('L', (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    return mask


def circle_mask(size):
    mask = Image.new('L', (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    return mask


def make_launcher(size, round_icon=False):
    S = size * 4  # supersample
    bg = gradient((S, S), (201, 180, 255), (124, 77, 255)).convert('RGBA')
    canvas = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    cx = cy = S // 2
    ring_r = int(S * 0.425)
    av_r = int(S * 0.385)
    draw_shadow(canvas, (cx, cy), ring_r, int(S * 0.045))
    d = ImageDraw.Draw(canvas)
    d.ellipse((cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r), fill=(255, 255, 255, 245))
    av = avatar_circle(S, av_r * 2, shift_y=0.02)
    canvas.alpha_composite(av, (cx - av_r, cy - av_r))
    out = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    out.paste(bg, (0, 0), circle_mask(S) if round_icon else rounded_mask(S, int(S * 0.22)))
    out.alpha_composite(canvas)
    # clip to final shape again (avatar ring is inside, shadow needs clipping to shape)
    shape = circle_mask(S) if round_icon else rounded_mask(S, int(S * 0.22))
    final = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    final.paste(out, (0, 0), shape)
    return final.resize((size, size), Image.LANCZOS)


def make_foreground(size):
    """Adaptive icon foreground: 108dp canvas, artwork within the 66dp safe zone."""
    S = size * 4
    canvas = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    cx = cy = S // 2
    ring_r = int(S * 0.295)   # 59% diameter, inside 66/108 = 61% safe zone
    av_r = int(S * 0.262)
    draw_shadow(canvas, (cx, cy), ring_r, int(S * 0.035))
    d = ImageDraw.Draw(canvas)
    d.ellipse((cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r), fill=(255, 255, 255, 248))
    av = avatar_circle(S, av_r * 2, shift_y=0.02)
    canvas.alpha_composite(av, (cx - av_r, cy - av_r))
    return canvas.resize((size, size), Image.LANCZOS)


def make_splash(w, h):
    S = max(w, h)
    # soft aurora gradient matching the in-app light theme
    bg = gradient((w, h), (238, 240, 251), (222, 210, 255)).convert('RGBA')
    # subtle radial glow (top-right accent)
    glow = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((int(w * 0.45), int(-h * 0.22), int(w * 1.25), int(h * 0.5)), fill=(155, 114, 255, 90))
    gd.ellipse((int(-w * 0.3), int(h * 0.62), int(w * 0.42), int(h * 1.25)), fill=(201, 180, 255, 105))
    glow = glow.filter(ImageFilter.GaussianBlur(int(min(w, h) * 0.16)))
    bg.alpha_composite(glow)

    short = min(w, h)
    ring_r = int(short * 0.145)
    av_r = int(short * 0.131)
    cx = w // 2
    cy = int(h * 0.44)
    draw_shadow(bg, (cx, cy), ring_r, int(short * 0.02))
    d = ImageDraw.Draw(bg)
    d.ellipse((cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r), fill=(255, 255, 255, 250))
    av = avatar_circle(short, av_r * 2, shift_y=0.02)
    bg.alpha_composite(av, (cx - av_r, cy - av_r))

    # wordmark
    f_title = font(FONT_BOLD_CANDIDATES, int(short * 0.082))
    title = 'Aurelia'
    tw = d.textlength(title, font=f_title)
    d.text((cx - tw / 2, cy + ring_r + int(short * 0.055)), title, font=f_title, fill=(58, 42, 118, 255))
    # subtitle
    f_sub = font(FONT_CJK_CANDIDATES, int(short * 0.036))
    sub = '你的口袋 AI 小窝'
    sw = d.textlength(sub, font=f_sub)
    d.text((cx - sw / 2, cy + ring_r + int(short * 0.155)), sub, font=f_sub, fill=(112, 104, 160, 255))
    return bg.convert('RGB')


def main():
    dens = [('mdpi', 48, 108), ('hdpi', 72, 162), ('xhdpi', 96, 216), ('xxhdpi', 144, 324), ('xxxhdpi', 192, 432)]
    for name, legacy, fg in dens:
        d = RES / ('mipmap-' + name)
        d.mkdir(parents=True, exist_ok=True)
        make_launcher(legacy, False).save(d / 'ic_launcher.png', optimize=True)
        make_launcher(legacy, True).save(d / 'ic_launcher_round.png', optimize=True)
        make_foreground(fg).save(d / 'ic_launcher_foreground.png', optimize=True)
        print('mipmap-%s: %d/%d/%d' % (name, legacy, legacy, fg))

    splashes = [
        ('drawable', 480, 320),
        ('drawable-port-mdpi', 320, 480), ('drawable-port-hdpi', 480, 800),
        ('drawable-port-xhdpi', 720, 1280), ('drawable-port-xxhdpi', 960, 1600),
        ('drawable-port-xxxhdpi', 1280, 1920),
        ('drawable-land-mdpi', 480, 320), ('drawable-land-hdpi', 800, 480),
        ('drawable-land-xhdpi', 1280, 720), ('drawable-land-xxhdpi', 1600, 960),
        ('drawable-land-xxxhdpi', 1920, 1280),
    ]
    for name, w, h in splashes:
        d = RES / name
        d.mkdir(parents=True, exist_ok=True)
        make_splash(w, h).save(d / 'splash.png', optimize=True)
        print('%s: %dx%d' % (name, w, h))
    print('done')


if __name__ == '__main__':
    main()
