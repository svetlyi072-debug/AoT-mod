r"""Трирема (Римляне, Порт): боевая галера — лучники на палубе и бронзовый таран.

Запуск: $env:AOT_MODEL_OUT="D:\Age_of_Tree\mods_src\romans"; .\blender\run.ps1 blender\units\romans\trireme.py
Образ: длинный узкий корпус тёмного дерева с красной полосой и нарисованным глазом, бронзовый таран-ростр на
ватерлинии, корма загнута веером-аплюстрой, два ряда вёсел, боевая башенка на носу, белый парус с красными
полосами, по борту — щиты морской пехоты. Анимации и кости лучников как у Ладьи: idle, walk (гребля), attack
(лучники стреляют), death (тонет). Ватерлиния — z = 0, нос в -Y.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import math

import aot
import common as rm
from aot import V, HIDDEN

HULL, HULL_IN, STRIPE, DECK, OAR = "#4e3220", "#8a6440", "#a3241e", "#b0844e", "#c8a878"
SAIL_W, SAIL_R, ROPE = "#ece3cf", "#a3241e", "#d8c8a0"

L, BEAM, GUN, KEEL, SHEER = 5.6, 1.15, 0.36, -0.30, 0.50


def sec(t):
    return aot.hull_section(t, BEAM, GUN, KEEL, SHEER)


def arrow_model(u, prefix, start, end, bone, r=0.01):
    start, end = V(start), V(end)
    d = (end - start).normalized()
    u.limb(f"{prefix}_shaft", start, end - d * 0.05, r, "#b0844e", bone, overlap=0.1, u=6, v=4)
    u.cone(f"{prefix}_tip", end - d * 0.06, end, r * 2.2, rm.IRON, bone, segs=5)


u = aot.Unit("trireme", "romans")
u.view_center, u.view_scale = V((0, 0, 0.90)), 7.6
u.death_view = dict(center=(0, 0, 0.2), scale=8.0)

# ---------------------------------------------------------------- вёсла: два ряда по 6 с каждого борта
OAR_T = (-0.50, -0.30, -0.10, 0.10, 0.30, 0.50)
OARS = {}
for s, sx in (("L", 1), ("R", -1)):
    for i, t in enumerate(OAR_T):
        w, zg, _ = sec(t)
        y = t * L / 2
        OARS[f"{s}u{i}"] = (V((sx * w, y, zg - 0.06)), V((sx * (w + 1.55), y + 0.18, -0.05)))          # верхний ряд
        OARS[f"{s}l{i}"] = (V((sx * (w - 0.04), y + 0.22, zg - 0.24)), V((sx * (w + 1.25), y + 0.38, -0.05)))  # нижний
ARCHERS = [V((0.0, -1.65, 1.06)), V((-0.20, -0.70, 0.02))]  # первый — на башенке
MAST = V((0, -0.10, 0))

bones = {
    "root": ((0, 0, 0), (0, 0, 0.1), None),
    "ship": ((0, 0, 0), (0, -0.5, 0), "root"),
    "mast": (MAST, MAST + V((0, 0, 3.2)), "ship"),
    "sail": (MAST + V((0, 0, 2.95)), MAST + V((0, 0, 1.55)), "mast"),
}
for k, (pivot, blade) in OARS.items():
    bones[f"oar.{k}"] = (pivot, blade, "ship")
for n, b in enumerate(ARCHERS):
    bones[f"archer{n}_body"] = (b, b + V((0, 0, 1.0)), "ship")
    bones[f"archer{n}_bow"] = (b + V((0.17, 0, 1.20)), b + V((0.20, -0.45, 1.25)), f"archer{n}_body")
    bones[f"archer{n}_draw"] = (b + V((-0.17, 0, 1.20)), b + V((0.04, -0.12, 1.25)), f"archer{n}_body")
    bones[f"archer{n}_arrow"] = (b + V((0.06, -0.10, 1.25)), b + V((0.20, -0.70, 1.25)), f"archer{n}_draw")
u.rig(bones)

# ---------------------------------------------------------------- корпус, полоса, палуба
u.hull("hull", L, BEAM, GUN, KEEL, HULL, "ship", inner_color=HULL_IN, sheer=SHEER, stations=28,
       strake_color=STRIPE, strakes=(0.55,))
u.rbox("deck", (0.80, 4.4, 0.05), (0, -0.05, 0.00), DECK, "ship", roundness=0.4)
for s, sx in (("L", 1), ("R", -1)):  # выносной брус для вёсел (парэксирезия) вдоль борта
    pts = []
    for t in (-0.58, -0.3, 0.0, 0.3, 0.58):
        w, zg, _ = sec(t)
        pts.append(V((sx * (w + 0.05), t * L / 2, zg - 0.10)))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        u.limb(f"outrigger{i}.{s}", a, b, 0.05, HULL, "ship", overlap=0.3, u=8, v=6)
    # глаз на носу
    w, zg, _ = sec(-0.78)
    c = V((sx * (w + 0.015), -0.78 * L / 2, zg - 0.18))
    u.disc(f"eye_white.{s}", c, (sx, -0.35, 0), 0.10, 0.01, rm.WHITE, "ship", sides=16)
    u.disc(f"eye_pupil.{s}", c + V((sx * 0.006, -0.004, 0)), (sx, -0.35, 0), 0.045, 0.01, rm.BLACK, "ship", sides=12)
    # щиты морской пехоты по борту
    for i, t in enumerate((-0.40, -0.25, 0.25, 0.40)):
        w, zg, _ = sec(t)
        rm.scutum(u, f"rail_shield{i}.{s}", V((sx * (w + 0.03), t * L / 2, zg + 0.18)), V((sx, 0, 0.1)), "ship",
                  w=0.36, h=0.50, bulge=0.05)

# бронзовый таран-ростр на ватерлинии
bow_y = -L / 2
u.cone("ram", V((0, bow_y + 0.30, 0.10)), V((0, bow_y - 0.55, 0.07)), 0.15, rm.BRONZE, "ship", segs=8)
for k, dz in enumerate((-0.10, 0.0, 0.10)):
    u.rbox(f"ram_fin{k}", (0.22 - 0.05 * abs(k - 1), 0.30, 0.025), (0, bow_y - 0.30, 0.08 + dz * 0.7), rm.BRONZE, "ship",
           roundness=0.3, rough=0.35)
u.ellipsoid("proembolion", (0.08, 0.14, 0.08), (0, bow_y + 0.10, 0.55), rm.BRONZE, "ship", rough=0.35)  # малый таран
stem = [V((0, bow_y + 0.10, 0.30)), V((0, bow_y + 0.05, 0.75)), V((0, bow_y + 0.15, 1.10)), V((0, bow_y + 0.32, 1.25))]
for i, (a, b) in enumerate(zip(stem, stem[1:])):
    u.limb(f"stem{i}", a, b, 0.07 - 0.01 * i, HULL, "ship", overlap=0.4)
# аплюстра: корма загибается вверх и вперёд, на конце — веер досок
stern = [V((0, L / 2 - 0.10, 0.75)), V((0, L / 2 + 0.05, 1.15)), V((0, L / 2 + 0.05, 1.55)), V((0, L / 2 - 0.12, 1.85))]
for i, (a, b) in enumerate(zip(stern, stern[1:])):
    u.limb(f"stern{i}", a, b, 0.075 - 0.01 * i, HULL, "ship", overlap=0.4)
tip = stern[-1]
for k in range(5):
    a = math.radians(-50 + 25 * k)
    d = V((math.sin(a) * 0.25, -0.05, math.cos(a) * 0.35))
    u.limb(f"aplustre{k}", tip, tip + d, 0.025, HULL if k % 2 else rm.GOLD, "ship", overlap=0.2, u=8, v=6)
# рулевые вёсла и кормчий
for s, sx in (("L", 1), ("R", -1)):
    top, bot = V((sx * 0.50, L / 2 - 0.55, 0.85)), V((sx * 0.62, L / 2 - 0.20, -0.12))
    u.limb(f"steer.{s}", top, bot, 0.03, OAR, "ship", overlap=0.2)
    u.slab(f"steer_blade.{s}", [(-0.06, -0.36), (0.06, -0.36), (0.09, 0.0), (-0.06, 0.0)], 0.03, OAR, "ship",
           aot.tool_frame(bot, bot - top, (0, 1, 0)))
rm.figure(u, "helmsman", V((0, L / 2 - 0.75, 0.02)), "ship", tunic=rm.LINEN, helm=None)
# боевая башенка на носу
u.rbox("tower", (0.62, 0.62, 1.0), (0, -1.65, 0.50), "#6e4a2a", "ship", roundness=0.2)
u.rbox("tower_top", (0.70, 0.70, 0.06), (0, -1.65, 1.03), DECK, "ship", roundness=0.3)
for i in range(4):  # зубцы
    x, y = (0.28 if i % 2 else -0.28), (-1.93 if i < 2 else -1.37)
    u.rbox(f"merlon{i}", (0.12, 0.12, 0.14), (x, y, 1.13), "#6e4a2a", "ship", roundness=0.2)
# морпехи с щитами у мачты (неподвижные)
for k, (x, y) in enumerate(((0.22, 0.55), (-0.22, 1.05))):
    rm.figure(u, f"marine{k}", V((x, y, 0.02)), "ship", tunic=rm.RED, helm=rm.IRON, crest=True)
    rm.scutum(u, f"marine_shield{k}", V((x + (0.20 if x > 0 else -0.20), y - 0.12, 0.85)), V((1 if x > 0 else -1, -0.6, 0)),
              "ship", w=0.42, h=0.70, bulge=0.06)

# вёсла
for k, (pivot, blade) in OARS.items():
    d = (blade - pivot).normalized()
    u.limb(f"oar_shaft.{k}", pivot - d * 0.30, blade - d * 0.25, 0.02, OAR, f"oar.{k}", overlap=0.1, u=8, v=6)
    u.slab(f"oar_blade.{k}", [(-0.045, -0.30), (0.045, -0.30), (0.06, 0.02), (-0.06, 0.02)], 0.014, OAR,
           f"oar.{k}", aot.tool_frame(blade, d, (0, 0, 1)), rough=0.7)

# мачта, рей, парус
u.limb("mast", MAST + V((0, 0, -0.25)), MAST + V((0, 0, 3.25)), 0.06, rm.WOOD_DARK, "mast", overlap=0.05)
u.ellipsoid("mast_top", (0.06, 0.06, 0.05), MAST + V((0, 0, 3.25)), rm.GOLD, "mast", u=8, v=6, rough=0.35)
for i, end in enumerate((V((0, -L / 2 + 0.15, 0.95)), V((0, L / 2 - 0.20, 0.95)))):
    u.limb(f"stay{i}", MAST + V((0, 0, 3.15)), end, 0.01, ROPE, "mast", overlap=0.02, u=6, v=4)
u.limb("yard", V((-1.25, 0.06, 2.95)), V((1.25, 0.06, 2.95)), 0.04, rm.WOOD_DARK, "sail", overlap=0.05)
for i in range(5):
    u.rbox(f"sail{i}", (0.46, 0.025, 1.36), (-0.92 + 0.46 * i, 0.08, 2.26), SAIL_R if i in (1, 3) else SAIL_W,
           "sail", roundness=0.3, rough=0.9)
u.ellipsoid("sail_emblem", (0.24, 0.02, 0.24), (0, 0.05, 2.30), rm.GOLD, "sail", u=16, v=6)  # орёл-знак (золотой круг)
u.limb("sail_foot", V((-1.15, 0.10, 1.58)), V((1.15, 0.10, 1.58)), 0.015, ROPE, "sail", overlap=0.05, u=6, v=4)

# лучники на носу (кости как у Ладьи)
for n, b in enumerate(ARCHERS):
    body, bow, draw, arrow = (f"archer{n}_{p}" for p in ("body", "bow", "draw", "arrow"))
    for s, x in (("L", 0.08), ("R", -0.08)):
        u.limb(f"a{n}_leg.{s}", b + V((x, 0, 0.78)), b + V((x * 1.1, 0, 0.08)), 0.07, rm.SKIN, body)
        u.rbox(f"a{n}_boot.{s}", (0.10, 0.20, 0.09), b + V((x * 1.1, -0.04, 0.04)), rm.LEATHER, body, roundness=0.6)
    u.ellipsoid(f"a{n}_skirt", (0.17, 0.13, 0.12), b + V((0, 0, 0.80)), "#6b7a4a", body)
    u.ellipsoid(f"a{n}_torso", (0.17, 0.12, 0.23), b + V((0, 0, 1.02)), rm.MAIL, body, rough=0.55)
    u.ellipsoid(f"a{n}_head", (0.11, 0.105, 0.12), b + V((0, -0.01, 1.37)), rm.SKIN, body)
    u.cone(f"a{n}_helmet", b + V((0, -0.01, 1.41)), b + V((0, -0.01, 1.62)), 0.115, rm.IRON, body, segs=10)
    u.ellipsoid(f"a{n}_beard", (0.08, 0.05, 0.06), b + V((0, -0.09, 1.30)), rm.HAIR, body)
    sh, hand = b + V((0.17, 0, 1.20)), b + V((0.20, -0.45, 1.25))
    u.limb(f"a{n}_bowarm", sh, hand, 0.045, rm.MAIL, bow)
    u.ellipsoid(f"a{n}_bowfist", (0.045, 0.045, 0.045), hand, rm.SKIN, bow)
    arc = [b + V((0.20, -0.40, 1.62)), b + V((0.20, -0.50, 1.42)), hand + V((0, -0.04, 0)),
           b + V((0.20, -0.50, 1.08)), b + V((0.20, -0.40, 0.88))]
    for i, (p, q) in enumerate(zip(arc, arc[1:])):
        u.limb(f"a{n}_bow{i}", p, q, 0.018, rm.WOOD_DARK, bow, overlap=0.3, u=8, v=6)
    u.limb(f"a{n}_string", arc[0], arc[-1], 0.005, ROPE, bow, overlap=0.0, u=6, v=4)
    sh2, elbow, hand2 = b + V((-0.17, 0, 1.20)), b + V((-0.15, 0.05, 1.14)), b + V((0.04, -0.12, 1.25))
    u.limb(f"a{n}_drawarm_up", sh2, elbow, 0.045, rm.MAIL, draw)
    u.limb(f"a{n}_drawarm_lo", elbow, hand2, 0.042, rm.SKIN, draw)
    u.ellipsoid(f"a{n}_drawfist", (0.045, 0.045, 0.045), hand2, rm.SKIN, draw)
    arrow_model(u, f"a{n}_arrow", b + V((0.06, -0.10, 1.25)), b + V((0.20, -0.70, 1.25)), arrow)

u.stage(radius=10.0, water=True)
u.renders(closeup_center=(0, -2.2, 0.8), closeup_scale=2.2)
G = aot.merge


def bob(p, amp=1.0):
    return {"rot": {"ship": (0.8 * amp * math.sin(p), 1.4 * amp * math.cos(p), 0), "sail": (2 * amp * math.sin(2 * p), 0, 0)},
            "loc": {"ship": (0, 0, 0.03 * amp * math.sin(2 * p))}}


def oars(sweep, dip):
    rot = {}
    for k in OARS:
        rot[f"oar.{k}"] = (0, dip, sweep) if k[0] == "L" else (0, -dip, -sweep)
    return {"rot": rot}


def archers(bow_x, draw_z, arrow_visible=True):
    pose = {"rot": {}, "scale": {}}
    for n in range(len(ARCHERS)):
        pose["rot"][f"archer{n}_bow"] = (bow_x, 0, 0)
        pose["rot"][f"archer{n}_draw"] = (bow_x, 0, draw_z)
        if not arrow_visible:
            pose["scale"][f"archer{n}_arrow"] = HIDDEN
    return pose


u.clip("idle", [(i * 12, bob(2 * math.pi * i / 4)) for i in range(4)], loop=True)
u.clip("walk", [(i * 3, G(bob(2 * math.pi * i / 8, 0.7), oars(-20 * math.cos(2 * math.pi * i / 8), 9 * math.sin(2 * math.pi * i / 8))))
                for i in range(8)], loop=True)
u.clip("attack", [
    (0, {}),
    (5, G(bob(0.5, 0.4), archers(-18, -14))),
    (9, G(bob(1.0, 0.4), archers(-18, 6))),
    (10, G(bob(1.1, 0.4), archers(-18, 6, False))),
    (15, G(bob(1.6, 0.4), archers(-6, 0, False))),
], loop=True, end=20)
u.clip("death", [
    (0, {}),
    (4, {"rot": {"ship": (0, 10, 0), "mast": (0, 8, 0)}, "loc": {"ship": (0, 0, -0.08)}}),
    (9, {"rot": {"ship": (4, 20, 0), "mast": (0, 25, 0)}, "loc": {"ship": (0, 0, -0.35)}}),
    (14, {"rot": {"ship": (8, 28, 0), "mast": (0, 45, 0)}, "loc": {"ship": (0, 0, -0.85)}}),
    (20, {"rot": {"ship": (12, 34, 0), "mast": (0, 55, 0)}, "loc": {"ship": (0, 0, -1.60)}}),
    (26, {"rot": {"ship": (14, 36, 0), "mast": (0, 58, 0)}, "loc": {"ship": (0, 0, -2.80)}}),
], loop=False)
u.save_and_export()
