r"""Картинка фракции «Египтяне» для выбора фракции: закат на Ниле, пирамиды, пальмы и фелюги.

Рисуется без Blender, только Pillow. Результат: egyptians\ui\egyptians.png (512×512).
Запуск: python source\egyptians\make_preview.py
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = 1024
ROOT = Path(__file__).resolve().parents[2]
DST = ROOT / "egyptians" / "ui" / "egyptians.png"

img = Image.new("RGB", (S, S))
d = ImageDraw.Draw(img)


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


# --- небо: ночь сверху -> закат у горизонта ---
sky_stops = [
    (0.00, (14, 21, 48)),
    (0.28, (43, 36, 74)),
    (0.48, (128, 70, 66)),
    (0.60, (226, 146, 82)),
    (0.66, (250, 196, 118)),
]
horizon = 610
for y in range(0, horizon + 1):
    t = y / horizon
    for i in range(len(sky_stops) - 1):
        t0, c0 = sky_stops[i]
        t1, c1 = sky_stops[i + 1]
        if t0 <= t <= t1:
            img.paste(lerp(c0, c1, (t - t0) / (t1 - t0)), (0, y, S, y + 1))
            break

# звёзды
random.seed(7)
for _ in range(55):
    x = random.randint(30, S - 30)
    y = random.randint(15, 300)
    r = random.choice([1, 1, 1, 2])
    a = random.randint(110, 220) * (1 - y / 360)
    ov = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(ov).ellipse((x - r, y - r, x + r, y + r), fill=(255, 244, 214, int(a)))
    img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(img)

# --- солнце с сиянием ---
sun_x, sun_y, sun_r = 645, 475, 112
glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
for k in range(18, 0, -1):
    rr = sun_r + k * 15
    gd.ellipse((sun_x - rr, sun_y - rr, sun_x + rr, sun_y + rr), fill=(255, 178, 92, 6))
glow = glow.filter(ImageFilter.GaussianBlur(26))
img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
d = ImageDraw.Draw(img)
d.ellipse((sun_x - sun_r, sun_y - sun_r, sun_x + sun_r, sun_y + sun_r), fill=(255, 226, 156))
d.ellipse((sun_x - sun_r + 14, sun_y - sun_r + 12, sun_x + sun_r - 16, sun_y + sun_r - 12), fill=(255, 241, 198))

# --- песок до реки ---
sand_top = horizon
river_top = 700
for y in range(sand_top, river_top):
    t = (y - sand_top) / (river_top - sand_top)
    d.line([(0, y), (S, y)], fill=lerp((215, 155, 88), (168, 108, 58), t))

# дюны
d.ellipse((620, 615, 1180, 760), fill=(188, 126, 69))
d.ellipse((-160, 625, 430, 770), fill=(198, 137, 76))


# --- пирамиды (солнце справа: правая грань светлая) ---
def pyramid(apex, left, right, base_y, dark, light, outline=(96, 58, 37)):
    ax, ay = apex
    d.polygon([apex, (left, base_y), (ax, base_y)], fill=dark)
    d.polygon([apex, (ax, base_y), (right, base_y)], fill=light)
    d.line([apex, (left, base_y)], fill=outline, width=3)
    d.line([apex, (right, base_y)], fill=outline, width=3)
    d.line([(left, base_y), (right, base_y)], fill=outline, width=3)
    for k in range(1, 9):
        t = k / 10
        yy = int(ay + (base_y - ay) * t)
        xa = int(ax + (left - ax) * t)
        xb = int(ax + (right - ax) * t)
        d.line([(xa, yy), (ax, yy)], fill=lerp(dark, (60, 36, 25), 0.28), width=2)
        d.line([(ax, yy), (xb, yy)], fill=lerp(light, (255, 232, 170), 0.2), width=2)


pyramid((735, 385), 590, 900, 625, (112, 72, 52), (178, 121, 70))
pyramid((806, 452), 690, 940, 625, (106, 67, 50), (168, 112, 65))
pyramid((384, 236), 132, 706, 628, (91, 55, 40), (224, 160, 89))
# вход в большую пирамиду
d.rectangle((342, 575, 390, 628), fill=(54, 33, 24))
d.polygon([(338, 578), (366, 548), (394, 578)], fill=(66, 40, 28))


# --- пальмы ---
def palm(cx, base_y, top_y, lean, scale=1.0, col=(34, 22, 19)):
    pts = []
    for i in range(31):
        t = i / 30
        x = cx + lean * math.sin(t * math.pi * 0.75) + 18 * t * t
        y = base_y + (top_y - base_y) * t
        pts.append((x, y))
    for i in range(len(pts) - 1):
        w = max(3, int((14 - 8 * (i / len(pts))) * scale))
        d.line([pts[i], pts[i + 1]], fill=col, width=w)
    tx, ty = pts[-1]
    for ang in (-170, -145, -115, -75, -45, -15, 15, 160):
        a = math.radians(ang)
        L = (170 + (ang % 37) * 2) * scale
        ex = tx + math.cos(a) * L
        ey = ty + math.sin(a) * L * 0.62 + 42 * scale
        mx = tx + math.cos(a) * L * 0.55
        my = ty + math.sin(a) * L * 0.28 - 15 * scale
        d.line([(tx, ty), (mx, my), (ex, ey)], fill=col, width=max(4, int(9 * scale)))
        for f in (0.35, 0.55, 0.75, 0.92):
            px = tx + (ex - tx) * f
            py = ty + (ey - ty) * f - 16 * scale * math.sin(f * math.pi)
            d.line([(px, py), (px + 22 * scale * math.cos(a), py + 26 * scale)], fill=col, width=max(2, int(4 * scale)))
            d.line([(px, py), (px - 18 * scale * math.cos(a), py + 22 * scale)], fill=col, width=max(2, int(3 * scale)))


palm(108, 692, 400, 62, 1.05, (36, 24, 20))
palm(58, 712, 455, -30, 0.85, (30, 20, 18))
palm(942, 700, 430, -66, 0.95, (33, 22, 19))

# --- река Нил ---
for y in range(river_top, S):
    t = (y - river_top) / (S - river_top)
    col = lerp((32, 86, 104), (8, 29, 55), t ** 0.7)
    d.line([(0, y), (S, y)], fill=col)

# волнистый берег
for x in range(0, S, 2):
    yoff = int(10 * math.sin(x * 0.018) + 5 * math.sin(x * 0.047))
    d.line([(x, river_top + yoff), (x, river_top + yoff + 16)], fill=(168, 112, 61))
    d.line([(x, river_top + yoff + 16), (x, river_top + yoff + 27)], fill=(104, 72, 47))

# отражение солнца в воде
refl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
rd = ImageDraw.Draw(refl)
random.seed(12)
for _ in range(110):
    yy = random.randint(river_top + 25, S - 20)
    spread = 35 + (yy - river_top) * 0.28
    xx = sun_x + random.gauss(0, spread * 0.5)
    ww = random.randint(18, 90)
    hh = random.choice([2, 3, 4])
    a = random.randint(45, 150)
    rd.rounded_rectangle((xx - ww / 2, yy, xx + ww / 2, yy + hh), radius=2, fill=(255, 205, 124, a))
refl = refl.filter(ImageFilter.GaussianBlur(1.2))
img = Image.alpha_composite(img.convert("RGBA"), refl).convert("RGB")
d = ImageDraw.Draw(img)


# лодки-фелюги
def felucca(x, y, s=1.0):
    hull = [(x - 46 * s, y), (x - 30 * s, y + 12 * s), (x + 34 * s, y + 12 * s), (x + 52 * s, y - 2 * s),
            (x + 26 * s, y + 3 * s), (x - 28 * s, y + 3 * s)]
    d.polygon(hull, fill=(25, 20, 24))
    d.line([(x, y + 2 * s), (x + 4 * s, y - 68 * s)], fill=(32, 25, 24), width=max(2, int(3 * s)))
    d.polygon([(x + 4 * s, y - 70 * s), (x + 46 * s, y - 8 * s), (x + 4 * s, y - 12 * s)], fill=(244, 224, 178))
    d.polygon([(x + 4 * s, y - 70 * s), (x - 34 * s, y - 14 * s), (x + 4 * s, y - 12 * s)], fill=(214, 186, 143))


felucca(262, 728, 0.9)
felucca(742, 760, 1.1)

# тростник на переднем плане
random.seed(4)
for side in (0, 1):
    for _ in range(26):
        x = random.randint(0, 180) if side == 0 else random.randint(S - 180, S)
        base_y = S
        h = random.randint(90, 240)
        sway = random.randint(-22, 22)
        col = random.choice([(20, 32, 27), (24, 40, 31), (15, 25, 23)])
        d.line([(x, base_y), (x + sway, base_y - h)], fill=col, width=random.choice([3, 4, 5]))
        if random.random() < 0.55:
            d.ellipse((x + sway - 5, base_y - h - 17, x + sway + 6, base_y - h + 3), fill=col)

# рамка в египетском духе
frame = Image.new("RGBA", (S, S), (0, 0, 0, 0))
fd = ImageDraw.Draw(frame)
fd.rectangle((14, 14, S - 15, S - 15), outline=(231, 188, 104, 165), width=4)
for x0, y0, sx, sy in ((24, 24, 1, 1), (S - 25, 24, -1, 1), (24, S - 25, 1, -1), (S - 25, S - 25, -1, -1)):
    for k in range(6):
        fd.line([(x0 + sx * k * 11, y0), (x0 + sx * k * 11, y0 + sy * 11)], fill=(231, 188, 104, 140), width=2)
        fd.line([(x0, y0 + sy * k * 11), (x0 + sx * 11, y0 + sy * k * 11)], fill=(231, 188, 104, 140), width=2)
img = Image.alpha_composite(img.convert("RGBA"), frame).convert("RGB")

# лёгкая виньетка
vig = Image.new("L", (S, S), 0)
ImageDraw.Draw(vig).ellipse((-160, -160, S + 160, S + 160), fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(140))
dark = Image.new("RGB", (S, S), (8, 7, 14))
img = Image.composite(img, dark, vig)

DST.parent.mkdir(parents=True, exist_ok=True)
img.resize((512, 512), Image.LANCZOS).save(DST, optimize=True)
print(f"картинка: {DST} ({DST.stat().st_size} байт)")
