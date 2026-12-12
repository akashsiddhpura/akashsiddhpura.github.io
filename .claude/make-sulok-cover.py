from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math

W, H = 1600, 1200
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'cover-assets')
SULOK = os.path.join(HERE, '..', 'public', 'img', 'portfolio', 'sulok') + os.sep
SF = '/System/Library/Fonts/SFNS.ttf'

def font(size, weight='Regular'):
    f = ImageFont.truetype(SF, size)
    f.set_variation_by_name(weight)
    return f

# ---------- background: plum -> magenta diagonal ----------
C0, C1 = (31, 7, 38), (186, 16, 123)
small = Image.new('RGB', (160, 120))
sp = small.load()
for y in range(120):
    for x in range(160):
        t = (x / 159 * 0.74 + y / 119 * 0.26)
        t = max(0.0, min(1.0, t)) ** 1.25          # hold the plum longer
        px_ = [C0[i] + (C1[i] - C0[i]) * t for i in range(3)]
        # seat the copy: gentle darkening over the left third
        v = 1.0 - 0.30 * max(0.0, 1.0 - (x / 159) / 0.42) ** 1.6
        sp[x, y] = tuple(int(c * v) for c in px_)
bg = small.resize((W, H), Image.BICUBIC)
canvas = bg.convert('RGBA')

# soft decorative circles
deco = Image.new('RGBA', (W, H), (0, 0, 0, 0))
dd = ImageDraw.Draw(deco)
for cx, cy, r, a in [(1180, 180, 430, 13), (250, 1080, 330, 11),
                     (1500, 980, 280, 10), (640, 120, 170, 9)]:
    dd.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, a * 7), width=2)
    dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, a))
canvas.alpha_composite(deco.filter(ImageFilter.GaussianBlur(1.2)))

# ---------- phone mockups ----------
def phone(src_path, screen_w):
    """Dark-framed phone with the screenshot inside and a Dynamic Island."""
    shot = Image.open(src_path).convert('RGB')
    ar = shot.height / shot.width
    sw = screen_w
    sh = int(round(sw * ar))
    bez = max(6, int(sw * 0.030))
    fw, fh = sw + bez * 2, sh + bez * 2
    S = 2                                        # supersample for clean edges

    frame = Image.new('RGBA', (fw * S, fh * S), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    outer_r = int(sw * 0.115) * S
    fd.rounded_rectangle([0, 0, fw * S - 1, fh * S - 1], radius=outer_r, fill=(14, 14, 18, 255))
    fd.rounded_rectangle([0, 0, fw * S - 1, fh * S - 1], radius=outer_r,
                         outline=(92, 92, 104, 255), width=max(1, S))
    frame = frame.resize((fw, fh), Image.LANCZOS)

    # screen, rounded
    screen = shot.resize((sw, sh), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', (sw * S, sh * S), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, sw * S - 1, sh * S - 1],
                                        radius=int(sw * 0.095) * S, fill=255)
    screen.putalpha(m.resize((sw, sh), Image.LANCZOS))
    frame.alpha_composite(screen, (bez, bez))

    # Dynamic Island, same proportions as the site's device frame
    iw = int(sw * 0.32)
    ih = int(round(iw / 3.375))
    isl = Image.new('RGBA', (iw * S, ih * S), (0, 0, 0, 0))
    ImageDraw.Draw(isl).rounded_rectangle([0, 0, iw * S - 1, ih * S - 1],
                                          radius=ih * S // 2, fill=(0, 0, 0, 255))
    isl = isl.resize((iw, ih), Image.LANCZOS)
    frame.alpha_composite(isl, (bez + (sw - iw) // 2, bez + int(sh * 0.033) - ih // 2))
    return frame

def place(base, img, center, angle):
    rot = img.rotate(angle, resample=Image.BICUBIC, expand=True)
    # drop shadow from the silhouette
    sh = Image.new('RGBA', rot.size, (0, 0, 0, 0))
    sh.putalpha(rot.getchannel('A'))
    sh = Image.new('RGBA', rot.size, (8, 2, 14, 255))
    sh.putalpha(rot.getchannel('A').point(lambda v: int(v * 0.55)))
    pad = 70
    canv = Image.new('RGBA', (rot.width + pad * 2, rot.height + pad * 2), (0, 0, 0, 0))
    canv.alpha_composite(sh, (pad + 10, pad + 26))
    canv = canv.filter(ImageFilter.GaussianBlur(26))
    canv.alpha_composite(rot, (pad, pad))
    base.alpha_composite(canv, (int(center[0] - canv.width / 2),
                                int(center[1] - canv.height / 2)))

# back to front
place(canvas, phone(SULOK + 'screen-4.webp', 365), (1545, 585), -10)
place(canvas, phone(SULOK + 'screen-3.webp', 395), (1283, 605), -10)
place(canvas, phone(SULOK + 'screen-1.webp', 432), (985, 648), -10)

# ---------- left column ----------
d = ImageDraw.Draw(canvas)
X = 96

# app icon tile
globe = Image.open(os.path.join(ASSETS, 'sulok-globe.png')).convert('RGB')
TILE, PAD, S = 118, 13, 4
tile = Image.new('RGB', (TILE, TILE), (255, 255, 255))
g = globe.resize((TILE - PAD * 2, TILE - PAD * 2), Image.LANCZOS)
tile.paste(g, (PAD, PAD))
tile = tile.convert('RGBA')
tm = Image.new('L', (TILE * S, TILE * S), 0)
ImageDraw.Draw(tm).rounded_rectangle([0, 0, TILE * S - 1, TILE * S - 1],
                                     radius=int(TILE * 0.235) * S, fill=255)
tile.putalpha(tm.resize((TILE, TILE), Image.LANCZOS))
canvas.alpha_composite(tile, (X, 104))

d.text((X, 258), 'SuLok', font=font(92, 'Bold'), fill=(255, 255, 255))
d.text((X, 372), 'Where communities come alive.',
       font=font(31, 'Medium'), fill=(255, 179, 222))

body = font(23, 'Regular')
desc = ['A community platform that brings social feeds, memberships,',
        'events, circles and payments together into one',
        'production-ready mobile product.']
y = 436
for ln in desc:
    d.text((X, y), ln, font=body, fill=(255, 255, 255, 222))
    y += 36

bullets = ['High-performance social feed architecture',
           'Memberships, events & in-app payments',
           'Community circles and real-time messaging',
           'Intelligent media caching for smooth scrolling']
bf = font(24, 'Medium')
y = 592
for t in bullets:
    d.ellipse([X + 2, y + 10, X + 13, y + 21], fill=(255, 46, 154))
    d.text((X + 30, y), t, font=bf, fill=(255, 255, 255, 240))
    y += 50

# store badges
bh = 54
for i, nm in enumerate(['badge-google-play.png', 'badge-app-store.png']):
    b = Image.open(os.path.join(ASSETS, nm)).convert('RGBA')
    b = b.resize((int(b.width * bh / b.height), bh), Image.LANCZOS)
    canvas.alpha_composite(b, (X + i * (b.width + 22), 940))

out = SULOK + 'cover.webp'
canvas.convert('RGB').save(out, 'WEBP', quality=92, method=6)
print('saved', out)
