r"""Общее для юнитов Римлян (мод «Римляне»): палитра, тело в тунике, доспехи, шлемы, щит-скутум, оружие, позы.

Модели мода собираются в папку мода (AOT_MODEL_OUT=mods_src\romans): models/<юнит>/<юнит>.glb.
Палитра легиона: красная туника и щит, начищенное железо, бронзовые оковки, золото знаков, белый мрамор.
Тело — по ключевым точкам P (как у Китайцев): голые предплечья и голени, калиги (сандалии-сапоги).
"""
import math

import aot
from aot import V, Matrix

SKIN, SKIN_DARK, HAIR = "#e2b08a", "#c79470", "#2a1d14"
RED, RED_DARK, SHIELD_RED, CREST = "#a3241e", "#741814", "#9e2620", "#c0281f"
IRON, IRON_DARK, MAIL, BRONZE, GOLD = "#a9afb6", "#6a7077", "#7d838a", "#b8873a", "#d9a83a"
LEATHER, LEATHER_DARK, WOOD, WOOD_DARK = "#6a4428", "#4a2e1a", "#8a5a2e", "#5e3a1c"
WHITE, LINEN, WOLF, WOLF_DARK, PURPLE, BLACK = "#ece4d2", "#d8ccb0", "#7a6a58", "#54473a", "#5c2a5a", "#1e1a18"
LR = ("L", "R")


# ====================================================================== точки и скелет
def warrior_points():
    """Легионер: щит в левой руке перед собой, оружие в правой."""
    return dict(
        SH={"L": V((0.26, 0.0, 1.37)), "R": V((-0.26, 0.0, 1.37))},
        EL={"L": V((0.34, -0.14, 1.12)), "R": V((-0.37, -0.04, 1.13))},
        HA={"L": V((0.22, -0.34, 1.10)), "R": V((-0.33, -0.24, 1.18))},
        HIP={"L": V((0.11, 0.0, 0.84)), "R": V((-0.11, 0.0, 0.84))},
        KN={"L": V((0.15, -0.10, 0.48)), "R": V((-0.15, 0.06, 0.47))},
        AN={"L": V((0.16, -0.12, 0.12)), "R": V((-0.16, 0.10, 0.12))},
    )


def legs_stance():
    return dict(HIP={"L": V((0.11, 0.0, 0.84)), "R": V((-0.11, 0.0, 0.84))},
                KN={"L": V((0.15, -0.10, 0.48)), "R": V((-0.15, 0.06, 0.47))},
                AN={"L": V((0.16, -0.12, 0.12)), "R": V((-0.16, 0.10, 0.12))})


def two_hand_points(butt, tip, t_rear, t_front, el_rear, el_front):
    """Древковое оружие в двух руках: правая сзади (t_rear), левая спереди (t_front)."""
    line = lambda t: V(butt).lerp(V(tip), t)
    P = dict(SH={"L": V((0.25, 0.0, 1.37)), "R": V((-0.25, 0.0, 1.37))},
             EL={"L": V(el_front), "R": V(el_rear)},
             HA={"L": line(t_front), "R": line(t_rear)})
    P.update(legs_stance())
    return P


def rig(u, P, extra=None, **kw):
    bones = aot.humanoid_bones(P["SH"], P["EL"], P["HA"], P["HIP"], P["KN"], P["AN"], **kw)
    bones.update(extra or {})
    u.rig(bones)


def frame(origin, x, y, z):
    """Матрица из трёх осей (столбцы) и начала."""
    m = Matrix((V(x), V(y), V(z))).transposed().to_4x4()
    m.translation = V(origin)
    return m


# ====================================================================== тело
def body(u, P, *, tunic=RED, torso_r=(0.22, 0.16, 0.26), skirt=True, belt=LEATHER, buckle=BRONZE, upper_arm=None,
         lower_arm=SKIN, legs_color=SKIN, boots=LEATHER, head=True, hair=True, beard=False, dz=0.0, dy=0.0, legs=True):
    """Тело: туника с подолом до середины бедра, военный пояс с бронзовыми бляхами, голые предплечья и голени,
    калиги (сандалии-сапоги с ремнями), голова с короткой стрижкой."""
    up = V((0, dy, dz))
    ua = upper_arm or tunic
    u.ellipsoid("pelvis", (0.17, 0.13, 0.11), V((0, 0, 0.86)) + up, tunic, "hips")
    u.ellipsoid("torso", torso_r, V((0, 0, 1.17)) + up, tunic, "spine")
    if skirt:  # подол туники
        u.ellipsoid("tunic_skirt", (0.235, 0.18, 0.15), V((0, 0, 0.82)) + up, tunic, "hips")
        u.ellipsoid("tunic_hem", (0.24, 0.185, 0.012), V((0, 0, 0.70)) + up, RED_DARK if tunic == RED else tunic, "hips",
                    u=24, v=4)
    u.ellipsoid("belt", (0.205, 0.155, 0.032), V((0, 0, 0.96)) + up, belt, "hips", u=18)
    for i in range(5):  # бляхи пояса спереди
        x = (i - 2) * 0.06
        u.ellipsoid(f"belt_plate{i}", (0.022, 0.01, 0.024), V((x, -0.152 + abs(x) * 0.25, 0.96)) + up, buckle, "hips",
                    u=8, v=6, rough=0.4)
    if head:
        u.ellipsoid("head", (0.15, 0.145, 0.165), V((0, -0.02, 1.58)) + up, SKIN, "head")
        u.ellipsoid("nose", (0.026, 0.034, 0.04), V((0, -0.163, 1.565)) + up, SKIN_DARK, "head", u=10, v=8)
        u.ellipsoid("chin", (0.07, 0.05, 0.05), V((0, -0.11, 1.46)) + up, SKIN, "head", u=10, v=8)
        for s, x in (("L", 0.055), ("R", -0.055)):
            u.ellipsoid(f"eye.{s}", (0.022, 0.01, 0.012), V((x, -0.15, 1.60)) + up, BLACK, "head", u=8, v=6)
            u.rbox(f"brow.{s}", (0.06, 0.016, 0.014), V((x, -0.155, 1.635)) + up, HAIR, "head",
                   rot=(0, -8 if x > 0 else 8, 0), roundness=0.6)
            u.ellipsoid(f"ear.{s}", (0.022, 0.035, 0.045), V((x * 2.7, 0.0, 1.57)) + up, SKIN, "head", u=10, v=8)
        if beard:
            u.ellipsoid("beard", (0.12, 0.08, 0.08), V((0, -0.10, 1.47)) + up, HAIR, "head")
    if hair:
        u.ellipsoid("hair_cap", (0.156, 0.151, 0.10), V((0, 0.01, 1.655)) + up, HAIR, "head")
    for s in LR:
        u.ellipsoid(f"deltoid.{s}", (0.08, 0.08, 0.08), P["SH"][s], ua, f"upperarm.{s}")
        u.limb(f"upperarm.{s}", P["SH"][s], P["EL"][s], 0.064, ua, f"upperarm.{s}", overlap=0.4)
        u.ellipsoid(f"elbow.{s}", (0.056, 0.056, 0.056), P["EL"][s], lower_arm, f"forearm.{s}")
        u.limb(f"forearm.{s}", P["EL"][s], P["HA"][s], 0.055, lower_arm, f"forearm.{s}", overlap=0.4)
        u.ellipsoid(f"fist.{s}", (0.052, 0.052, 0.052), P["HA"][s], SKIN, f"hand.{s}")
        if legs:
            u.limb(f"thigh.{s}", P["HIP"][s], P["KN"][s], 0.08, legs_color, f"thigh.{s}", overlap=0.4)
            u.ellipsoid(f"knee.{s}", (0.066, 0.066, 0.066), P["KN"][s], legs_color, f"shin.{s}")
            u.limb(f"shin.{s}", P["KN"][s], P["AN"][s], 0.064, legs_color, f"shin.{s}", overlap=0.4)
            # калиги: подошва, ремни до середины голени
            u.rbox(f"caliga.{s}", (0.11, 0.24, 0.09), P["AN"][s] + V((0, -0.05, -0.06)), boots, f"foot.{s}", roundness=0.6)
            for k, t in enumerate((0.70, 0.82, 0.93)):
                p = P["KN"][s].lerp(P["AN"][s], t)
                u.ellipsoid(f"strap{k}.{s}", (0.07, 0.07, 0.012), p, LEATHER_DARK, f"shin.{s}", u=12, v=4)


def segmentata(u, shoulders=None, torso_r=(0.22, 0.16, 0.26), dz=0.0, dy=0.0, color=IRON, trim=BRONZE):
    """Лорика сегментата: горизонтальные железные полосы вокруг торса, бронзовые застёжки на груди,
    наплечники из трёх изогнутых пластин."""
    up = V((0, dy, dz))
    # тёмная железная основа под полосами — между ними не просвечивает туника
    u.ellipsoid("seg_base", (torso_r[0] + 0.008, torso_r[1] + 0.008, torso_r[2] * 0.62), V((0, 0, 1.14)) + up, IRON_DARK,
                "spine", rough=0.5)
    for i, z in enumerate((0.98, 1.045, 1.11, 1.175, 1.24, 1.30)):
        k = math.sqrt(max(0.0, 1 - ((z - 1.17) / torso_r[2]) ** 2))
        u.ellipsoid(f"seg{i}", (torso_r[0] * k + 0.016, torso_r[1] * k + 0.016, 0.04), V((0, 0, z)) + up, color, "spine",
                    u=24, v=6, rough=0.35)
    for s, x in (("L", 0.07), ("R", -0.07)):  # застёжки
        for k, z in enumerate((1.10, 1.24)):
            u.ellipsoid(f"seg_clasp{k}.{s}", (0.022, 0.012, 0.016), V((x, -0.175, z)) + up, trim, "spine", u=8, v=6, rough=0.4)
    for s, sh in (shoulders or {}).items():
        for k in range(3):
            u.ellipsoid(f"seg_shoulder{k}.{s}", (0.105 - k * 0.01, 0.10, 0.04), sh + V((0, 0, 0.06 - k * 0.045)), color,
                        f"upperarm.{s}", rough=0.35)


def hamata(u, shoulders=None, torso_r=(0.22, 0.16, 0.26), dz=0.0, dy=0.0, color=MAIL, pteruges=True):
    """Лорика хамата: кольчуга с короткими рукавами и бронзовой каймой, внизу — кожаные птеруги."""
    up = V((0, dy, dz))
    u.ellipsoid("mail", (torso_r[0] + 0.012, torso_r[1] + 0.012, torso_r[2] + 0.02), V((0, 0, 1.15)) + up, color, "spine",
                rough=0.6)
    u.ellipsoid("mail_hem", (torso_r[0] + 0.016, torso_r[1] + 0.016, 0.014), V((0, 0, 0.92)) + up, BRONZE, "spine",
                u=24, v=4, rough=0.4)
    for s, sh in (shoulders or {}).items():
        u.ellipsoid(f"mail_sleeve.{s}", (0.09, 0.09, 0.10), sh + V((0, 0, -0.04)), color, f"upperarm.{s}", rough=0.6)
    if pteruges:
        for i in range(12):
            a = 2 * math.pi * i / 12
            p = V((math.cos(a) * 0.20, math.sin(a) * 0.15, 0.80)) + up
            u.rbox(f"pteryx{i}", (0.05, 0.02, 0.17), p, LEATHER, "hips", rot=(0, 0, math.degrees(a) + 90), roundness=0.4)


def galea(u, crest=None, color=IRON, trim=BRONZE, crest_color=CREST, dz=0.0, dy=0.0):
    """Шлем-галея: купол, надбровная полоса, широкий назатыльник, нащёчники. crest: None, "long" (продольный
    гребень из конского волоса), "cross" (поперечный, центурион), "feathers" (три пера триария), "knob" (шишак)."""
    up = V((0, dy, dz))
    u.ellipsoid("helm_bowl", (0.165, 0.16, 0.12), V((0, 0.0, 1.66)) + up, color, "head", rough=0.35)
    u.ellipsoid("helm_brow", (0.17, 0.165, 0.02), V((0, -0.005, 1.62)) + up, trim, "head", u=20, v=4, rough=0.35)
    u.ellipsoid("helm_peak", (0.11, 0.05, 0.015), V((0, -0.15, 1.625)) + up, color, "head", u=14, v=4, rough=0.35)
    u.ellipsoid("neck_guard", (0.17, 0.11, 0.035), V((0, 0.11, 1.55)) + up, color, "head", rot=(18, 0, 0), rough=0.4)
    for s, x in (("L", 1), ("R", -1)):
        u.rbox(f"cheek.{s}", (0.02, 0.10, 0.15), V((x * 0.15, -0.06, 1.50)) + up, color, "head", rot=(0, x * 6, 0),
               roundness=0.5, rough=0.4)
        u.ellipsoid(f"cheek_rivet.{s}", (0.012, 0.012, 0.012), V((x * 0.162, -0.07, 1.52)) + up, trim, "head", u=6, v=4)
    if crest == "long":
        u.ellipsoid("crest_holder", (0.025, 0.06, 0.03), V((0, 0.0, 1.79)) + up, trim, "head", u=10, v=6)
        u.ellipsoid("crest", (0.04, 0.19, 0.08), V((0, 0.02, 1.86)) + up, crest_color, "head", rough=0.95)
    elif crest == "cross":
        u.ellipsoid("crest_holder", (0.06, 0.025, 0.03), V((0, 0.0, 1.79)) + up, trim, "head", u=10, v=6)
        u.ellipsoid("crest", (0.21, 0.045, 0.08), V((0, 0.0, 1.86)) + up, crest_color, "head", rough=0.95)
    elif crest == "feathers":
        for i, x in enumerate((-0.05, 0.0, 0.05)):
            u.cone(f"feather{i}", V((x, 0.0, 1.76)) + up, V((x * 2.2, 0.03, 2.05)) + up, 0.025, (BLACK, crest_color, BLACK)[i],
                   "head", segs=6)
    elif crest == "knob":
        u.ellipsoid("helm_knob", (0.03, 0.03, 0.04), V((0, 0.0, 1.79)) + up, trim, "head", u=8, v=6)


def wolf_hood(u, dz=0.0, dy=0.0):
    """Волчья шкура велита: голова зверя на макушке, уши, шкура на плечах и спине."""
    up = V((0, dy, dz))
    u.ellipsoid("wolf_head", (0.16, 0.20, 0.10), V((0, 0.0, 1.70)) + up, WOLF, "head", rough=0.95)
    u.ellipsoid("wolf_snout", (0.07, 0.11, 0.05), V((0, -0.18, 1.69)) + up, WOLF_DARK, "head", rough=0.95)
    u.ellipsoid("wolf_nose", (0.022, 0.02, 0.018), V((0, -0.285, 1.70)) + up, BLACK, "head", u=8, v=6)
    for s, x in (("L", 0.09), ("R", -0.09)):
        u.cone(f"wolf_ear.{s}", V((x, 0.02, 1.76)) + up, V((x * 1.2, 0.04, 1.86)) + up, 0.035, WOLF_DARK, "head", segs=5)
        u.ellipsoid(f"wolf_eye.{s}", (0.012, 0.01, 0.01), V((x * 0.5, -0.17, 1.74)) + up, "#d8b040", "head", u=6, v=4)
    u.ellipsoid("wolf_pelt", (0.24, 0.20, 0.12), V((0, 0.05, 1.36)) + up, WOLF, "spine", rough=0.95)
    u.ellipsoid("wolf_back", (0.18, 0.08, 0.26), V((0, 0.16, 1.12)) + up, WOLF, "spine", rough=0.95)


# ====================================================================== щит и оружие
def scutum(u, prefix, center, normal, bone, w=0.62, h=1.0, bulge=0.16, color=SHIELD_RED, trim=GOLD, oval=False):
    """Скутум: щит, изогнутый по горизонтали (полосы по дуге), золотая кайма, вертикальное ребро-спина,
    бронзовый умбон, «крылья» и молнии. oval=True — овальный щит конницы."""
    n = V(normal).normalized()
    zv = V((0, 0, 1))
    x = zv.cross(n).normalized()
    c = V(center)
    strips = 11 if oval else 7
    r = (w / 2) ** 2 / (2 * bulge) + bulge / 2  # радиус дуги по ширине и прогибу
    axis = c - n * r
    half = math.asin(min(0.99, (w / 2) / r))
    for i in range(strips):
        a = -half + (i + 0.5) * 2 * half / strips
        out = n * math.cos(a) + x * math.sin(a)
        side = zv.cross(out).normalized()
        hh = h * (math.sqrt(max(0.12, 1 - (math.sin(a) / math.sin(half)) ** 2)) if oval else 1.0)
        p = axis + out * r
        m = frame(p, side, out, zv)
        u.rbox(f"{prefix}_s{i}", (2 * r * math.sin(half / strips) * 1.04, 0.03, hh), (0, 0, 0), color, bone, matrix=m,
               roundness=0.25, rough=0.6)
        for k, zz in enumerate((hh / 2 - 0.02, -hh / 2 + 0.02)):  # кайма сверху и снизу
            u.rbox(f"{prefix}_rim{i}_{k}", (2 * r * math.sin(half / strips) * 1.05, 0.04, 0.035), (0, 0.004, zz), trim, bone,
                   matrix=m, roundness=0.4, rough=0.4)
    for k, a in enumerate((-half, half)):  # боковая кайма
        out = n * math.cos(a) + x * math.sin(a)
        p = axis + out * r
        if not oval:
            u.limb(f"{prefix}_edge{k}", p - zv * h * 0.5, p + zv * h * 0.5, 0.02, trim, bone, overlap=0.05, u=8, v=6)
    front = c + n * 0.025
    u.limb(f"{prefix}_spina", front - zv * h * 0.42, front + zv * h * 0.42, 0.02, trim, bone, overlap=0.05, u=8, v=6)
    u.ellipsoid(f"{prefix}_boss", (0.09, 0.05, 0.09), c + n * 0.04, BRONZE, bone, rough=0.35)
    if not oval:
        for s in (-1, 1):  # «крылья» и молнии
            for k, (dz0, dz1) in enumerate(((0.12, 0.30), (-0.12, -0.30))):
                a = s * half * 0.55
                out = n * math.cos(a) + x * math.sin(a)
                p0 = axis + out * (r + 0.03) + zv * dz0
                p1 = axis + (n * math.cos(a * 1.6) + x * math.sin(a * 1.6)) * (r + 0.03) + zv * dz1
                u.limb(f"{prefix}_bolt{k}_{s}", p0, p1, 0.016, trim, bone, overlap=0.05, u=6, v=4)


def gladius(u, prefix, fr, bone, length=0.62, blade="#d0d5da"):
    """Гладиус: круглое навершие, рукоять, гарда, прямой короткий клинок с треугольным острием (вдоль локальной Z)."""
    u.ellipsoid(f"{prefix}_pommel", (0.035, 0.035, 0.03), fr @ V((0, 0, -0.13)), BRONZE, bone, u=10, v=8, rough=0.35)
    u.prism(f"{prefix}_grip", 0.02, -0.11, 0.0, 8, "#e8dcc0", bone, fr)
    u.rbox(f"{prefix}_guard", (0.09, 0.04, 0.035), (0, 0, 0.01), BRONZE, bone, matrix=fr, roundness=0.5, rough=0.35)
    u.slab(f"{prefix}_blade", [(-0.028, 0.03), (0.028, 0.03), (0.026, length * 0.8), (0.0, length), (-0.026, length * 0.8)],
           0.012, blade, bone, fr, rough=0.25)


def pilum(u, prefix, fr, bone, length=1.9, shank=0.6):
    """Пилум: деревянное древко, свинцовый грузик, длинный тонкий железный стержень с маленьким наконечником."""
    wood = length - shank
    u.prism(f"{prefix}_shaft", 0.018, 0.0, wood, 8, WOOD, bone, fr)
    u.ellipsoid(f"{prefix}_weight", (0.032, 0.032, 0.05), fr @ V((0, 0, wood - 0.05)), IRON_DARK, bone, u=10, v=6)
    u.prism(f"{prefix}_shank", 0.008, wood - 0.02, length - 0.06, 6, IRON, bone, fr)
    u.cone(f"{prefix}_tip", fr @ V((0, 0, length - 0.07)), fr @ V((0, 0, length)), 0.018, IRON, bone, segs=4)
    u.cone(f"{prefix}_butt", fr @ V((0, 0, 0.02)), fr @ V((0, 0, -0.06)), 0.02, IRON_DARK, bone, segs=6)


def hasta(u, prefix, fr, bone, length=2.4, head=0.26):
    """Хаста — длинное копьё триария: древко, листовидный наконечник, железный подток."""
    u.prism(f"{prefix}_shaft", 0.021, 0.0, length, 8, WOOD, bone, fr)
    u.slab(f"{prefix}_head", [(-0.04, 0.0), (0.04, 0.0), (0.045, head * 0.4), (0.0, head), (-0.045, head * 0.4)], 0.014,
           "#d0d5da", bone, fr @ Matrix.Translation((0, 0, length)), rough=0.3)
    u.ellipsoid(f"{prefix}_socket", (0.028, 0.028, 0.04), fr @ V((0, 0, length - 0.01)), IRON_DARK, bone, u=8, v=6)
    u.cone(f"{prefix}_butt", fr @ V((0, 0, 0.02)), fr @ V((0, 0, -0.09)), 0.023, IRON_DARK, bone, segs=6)


def bow(u, prefix, top, grip, bottom, bone, color=WOOD_DARK, string_to=None, string="#d8c8a0", width=0.02):
    """Составной лук: две дуги с загнутыми концами, тетива к руке (натянута) или между концами."""
    top, grip, bottom = V(top), V(grip), V(bottom)
    mid_t, mid_b = grip.lerp(top, 0.5), grip.lerp(bottom, 0.5)
    fwd = (grip - (top + bottom) / 2) * 0.6
    pts = [top + fwd * -0.5, mid_t + fwd, grip, mid_b + fwd, bottom + fwd * -0.5]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        u.limb(f"{prefix}{i}", a, b, width, color, bone, overlap=0.3, u=8, v=6)
    u.ellipsoid(f"{prefix}_grip_wrap", (width * 1.6, width * 1.6, 0.06), grip, LEATHER, bone, u=8, v=6)
    if string_to is None:
        u.limb(f"{prefix}_string", pts[0], pts[-1], 0.005, string, bone, overlap=0.0, u=6, v=4)
    else:
        for i, end in enumerate((pts[0], pts[-1])):
            u.limb(f"{prefix}_string{i}", end, V(string_to), 0.005, string, bone, overlap=0.0, u=6, v=4)


def cloak(u, color=RED, dz=0.0, dy=0.0, long=False):
    """Плащ-сагум: на плечах и по спине, бронзовая фибула на правом плече."""
    up = V((0, dy, dz))
    u.ellipsoid("cloak_shoulders", (0.25, 0.19, 0.08), V((0, 0.03, 1.38)) + up, color, "spine")
    u.ellipsoid("cloak_back", (0.22, 0.07, 0.34 if long else 0.26), V((0, 0.17, 1.10 if long else 1.16)) + up, color, "spine")
    u.ellipsoid("cloak_fibula", (0.025, 0.012, 0.025), V((-0.16, -0.12, 1.36)) + up, BRONZE, "spine", u=8, v=6, rough=0.35)


# ====================================================================== позы
def stab_keys():
    """Удар гладиусом из-за щита: щит вперёд, короткий колющий выпад, возврат."""
    G = aot.merge
    return [
        (0, {}),
        (4, {"rot": {"upperarm.R": (20, 0, -10), "forearm.R": (-30, 0, 0), "spine": (-4, 0, -12), "upperarm.L": (-10, 0, 0)},
             "loc": {"hips": (0, 0.05, 0)}}),
        (8, G(aot.legs(-20, 18, 0), {"rot": {"upperarm.R": (-70, 0, 12), "forearm.R": (10, 0, 0), "spine": (14, 0, 14),
                                             "upperarm.L": (-25, 0, 0)}, "loc": {"hips": (0, -0.14, -0.04)}})),
        (13, {"rot": {"upperarm.R": (-15, 0, 0), "forearm.R": (-5, 0, 0), "spine": (4, 0, 2)}, "loc": {"hips": (0, -0.03, 0)}}),
    ]


def thrust_keys():
    """Укол копьём двумя руками: отвести назад, выпад, возврат."""
    G = aot.merge
    return [
        (0, {}),
        (5, G(aot.arms_x(12), {"rot": {"spine": (-8, 0, -6)}, "loc": {"hips": (0, 0.08, 0)}})),
        (9, G(aot.arms_x(-14), {"rot": {"spine": (18, 0, 4), "thigh.L": (-22, 0, 0), "shin.L": (18, 0, 0)},
                                "loc": {"hips": (0, -0.16, -0.05)}})),
        (14, G(aot.arms_x(-4), {"rot": {"spine": (6, 0, 0)}, "loc": {"hips": (0, -0.04, -0.01)}})),
    ]


def figure(u, prefix, base, bone, tunic=RED, helm=BRONZE, height=1.0, crest=False):
    """Маленькая фигура моряка или легионера на корабле (одна кость): ноги, туника, голова, шлем."""
    b = V(base)
    for s, x in (("L", 0.08), ("R", -0.08)):
        u.limb(f"{prefix}_leg.{s}", b + V((x, 0, 0.78)) * height, b + V((x * 1.1, 0, 0.08)) * height, 0.07 * height, SKIN, bone)
    u.ellipsoid(f"{prefix}_skirt", (0.17 * height, 0.13 * height, 0.12 * height), b + V((0, 0, 0.80)) * height, tunic, bone)
    u.ellipsoid(f"{prefix}_torso", (0.17 * height, 0.12 * height, 0.23 * height), b + V((0, 0, 1.02)) * height, tunic, bone)
    u.ellipsoid(f"{prefix}_head", (0.11 * height, 0.105 * height, 0.12 * height), b + V((0, -0.01, 1.37)) * height, SKIN, bone)
    if helm:
        u.ellipsoid(f"{prefix}_helm", (0.118 * height, 0.113 * height, 0.08 * height), b + V((0, -0.01, 1.43)) * height, helm,
                    bone, rough=0.4)
        if crest:
            u.ellipsoid(f"{prefix}_crest", (0.025 * height, 0.12 * height, 0.05 * height), b + V((0, 0.0, 1.52)) * height,
                        CREST, bone)
    else:
        u.ellipsoid(f"{prefix}_hair", (0.112, 0.108, 0.07), b + V((0, 0.0, 1.43)) * height, HAIR, bone)
