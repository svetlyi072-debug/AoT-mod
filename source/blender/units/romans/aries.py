r"""Ариес (Римляне, Осадная мастерская): таран под навесом-«черепахой» — бьёт только здания и вплотную.

Запуск: $env:AOT_MODEL_OUT="D:\Age_of_Tree\mods_src\romans"; .\blender\run.ps1 blender\units\romans\aries.py
Образ: четыре сплошных колеса, деревянный каркас, двускатная крыша, обтянутая сырыми шкурами, по бокам —
красные щиты; внутри на канатах висит толстое бревно с бронзовой бараньей головой. Атака: бревно отводят назад
и бьют вперёд (кость ram). Кости: root, carriage, ram, wheel.*.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import math

import aot
import common as rm
from aot import V

WOOD, WOOD_DARK, HIDE, HIDE_DARK, ROPE = "#7a4a26", "#4e2e16", "#9a7a56", "#6e5236", "#d8c8a0"

u = aot.Unit("aries", "romans")
u.view_center, u.view_scale = V((0, -0.1, 0.95)), 4.6
u.death_view = dict(center=(0.1, 0, 0.5), scale=5.0)

LEN, W, ROOF = 2.6, 1.30, 1.75
HANG = V((0, 0.0, 1.10))  # точка подвеса бревна
WHEELS = {"FL": V((0.70, -0.85, 0.28)), "FR": V((-0.70, -0.85, 0.28)), "BL": V((0.70, 0.85, 0.28)), "BR": V((-0.70, 0.85, 0.28))}
bones = {"root": ((0, 0, 0), (0, 0, 0.1), None),
         "carriage": ((0, 0, 0.42), (0, -0.3, 0.42), "root"),
         "ram": (HANG, HANG + V((0, 0, -0.45)), "carriage")}
for k, p in WHEELS.items():
    bones[f"wheel.{k}"] = (p, p + V((0.1 if p.x > 0 else -0.1, 0, 0)), "carriage")
u.rig(bones)

# ---------------------------------------------------------------- колёса и основание
for k, p in WHEELS.items():
    b, out = f"wheel.{k}", V((1 if p.x > 0 else -1, 0, 0))
    u.disc(f"wheel_rim.{k}", p - out * 0.005, out, 0.29, 0.08, rm.IRON_DARK, b, sides=16, rough=0.5)
    u.disc(f"wheel.{k}", p, out, 0.275, 0.10, WOOD_DARK, b, sides=16)
    for j, ang in enumerate((0, 90)):
        u.rbox(f"plank{j}.{k}", (0.02, 0.50, 0.05), p + out * 0.055, WOOD, b, rot=(ang, 0, 0), roundness=0.3)
    u.ellipsoid(f"hub.{k}", (0.06, 0.06, 0.06), p + out * 0.06, rm.IRON, b, rough=0.45)
for s, x in (("L", 0.58), ("R", -0.58)):
    u.rbox(f"sill.{s}", (0.14, LEN, 0.16), (x, 0, 0.40), WOOD, "carriage", roundness=0.3)
for i, y in enumerate((-1.2, 0.0, 1.2)):
    u.rbox(f"floor_cross{i}", (1.20, 0.12, 0.10), (0, y, 0.40), WOOD_DARK, "carriage", roundness=0.3)
# стойки и стропила
for s, x in (("L", 0.58), ("R", -0.58)):
    for i, y in enumerate((-1.2, -0.4, 0.4, 1.2)):
        u.limb(f"post{i}.{s}", V((x, y, 0.46)), V((x, y, 1.18)), 0.05, WOOD_DARK, "carriage", overlap=0.1)
    u.rbox(f"plate.{s}", (0.10, LEN, 0.10), (x, 0, 1.20), WOOD, "carriage", roundness=0.3)
u.rbox("ridge", (0.10, LEN + 0.1, 0.10), (0, 0, ROOF), WOOD, "carriage", roundness=0.3)
for s, sx in (("L", 1), ("R", -1)):  # скаты крыши, обтянутые шкурами
    a = math.degrees(math.atan2(ROOF - 1.20, 0.66))
    c = V((sx * 0.34, 0, (ROOF + 1.20) / 2 + 0.03))
    u.rbox(f"roof.{s}", (0.86, LEN + 0.2, 0.06), c, HIDE, "carriage", rot=(0, sx * a, 0), roundness=0.4, rough=0.95)
    for i, y in enumerate((-1.0, -0.33, 0.33, 1.0)):
        u.rbox(f"roof_seam{i}.{s}", (0.87, 0.04, 0.07), c + V((0, y, 0.0)), HIDE_DARK, "carriage", rot=(0, sx * a, 0),
               roundness=0.4, rough=0.95)
    # щиты по борту
    for i, y in enumerate((-0.8, 0.0, 0.8)):
        n = V((sx, 0, 0))
        rm.scutum(u, f"side_shield{i}.{s}", V((sx * 0.66, y, 0.84)), n, "carriage", w=0.46, h=0.66, bulge=0.06)
# фронтон спереди открыт, сзади — щит из досок
u.rbox("back_wall", (1.16, 0.06, 0.70), (0, 1.28, 0.84), WOOD_DARK, "carriage", roundness=0.3)
# бревно-таран на канатах с бронзовой бараньей головой
RAM_A, RAM_B = V((0, 1.30, 0.80)), V((0, -1.55, 0.80))
u.limb("ram_log", RAM_A, RAM_B, 0.12, WOOD, "ram", overlap=0.05, u=14, v=8)
for i, t in enumerate((0.12, 0.45, 0.80)):
    u.limb(f"ram_band{i}", RAM_A.lerp(RAM_B, t), RAM_A.lerp(RAM_B, t + 0.025), 0.128, rm.IRON_DARK, "ram", overlap=0.0, u=14, v=4)
for i, y in enumerate((-0.55, 0.55)):
    u.limb(f"ram_rope{i}", V((0, y, 0.86)), V((0, y, ROOF - 0.05)), 0.018, ROPE, "ram", overlap=0.0, u=6, v=4)
head = RAM_B + V((0, -0.12, 0.02))
u.ellipsoid("ram_head", (0.17, 0.26, 0.17), head, rm.BRONZE, "ram", rough=0.35)
u.ellipsoid("ram_snout", (0.11, 0.12, 0.10), head + V((0, -0.22, -0.03)), rm.BRONZE, "ram", rough=0.35)
for s, x in (("L", 1), ("R", -1)):  # закрученные рога
    pts = [head + V((x * 0.12, 0.02, 0.10)), head + V((x * 0.24, 0.10, 0.06)), head + V((x * 0.26, 0.02, -0.10)),
           head + V((x * 0.17, -0.08, -0.12))]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        u.limb(f"ram_horn{i}.{s}", a, b, 0.05 - 0.008 * i, rm.GOLD, "ram", overlap=0.3, u=10, v=6)
    u.ellipsoid(f"ram_eye.{s}", (0.02, 0.02, 0.02), head + V((x * 0.12, -0.14, 0.06)), rm.BLACK, "ram", u=8, v=6)

u.stage(radius=2.4)
u.renders(closeup_center=(0, -1.2, 0.85), closeup_scale=1.8)
G = aot.merge


def wheels(angle):
    return {"rot": {f"wheel.{k}": (angle, 0, 0) for k in WHEELS}}


u.clip("idle", [(0, {}), (12, {"rot": {"ram": (1.0, 0, 0)}}), (24, {"rot": {"ram": (-1.0, 0, 0)}}), (36, {})], loop=True)
roll = []
for i in range(9):
    p = 2 * math.pi * i / 8
    roll.append((i * 3, G(wheels(-90 * i / 8), {"rot": {"carriage": (0.8 * math.sin(2 * p), 0.6 * math.sin(p), 0),
                                                         "ram": (3 * math.sin(p), 0, 0)},
                                                "loc": {"carriage": (0, 0, 0.01 * abs(math.sin(2 * p)))}})))
u.clip("walk", roll, loop=True, close=False)
u.clip("attack", [  # раскачать назад и ударить вперёд
    (0, {}),
    (7, {"rot": {"ram": (-14, 0, 0)}, "loc": {"ram": (0, 0.30, 0.02)}}),
    (12, {"rot": {"ram": (8, 0, 0)}, "loc": {"ram": (0, -0.35, 0.0)}}),             # удар
    (14, {"rot": {"ram": (5, 0, 0), "carriage": (-1.2, 0, 0)}, "loc": {"ram": (0, -0.30, 0.0)}}),
    (20, {"rot": {"ram": (-3, 0, 0)}, "loc": {"ram": (0, 0.05, 0.0)}}),
], loop=True, end=23)
u.clip("death", [  # колесо отваливается, крыша проседает, навес заваливается набок
    (0, {}),
    (5, {"rot": {"carriage": (0, 6, 0), "wheel.FL": (0, 10, 12)}, "loc": {"wheel.FL": (0.06, 0, 0)}}),
    (11, {"rot": {"carriage": (2, 12, 0), "ram": (6, 0, 4), "wheel.FL": (0, 20, 22)}, "loc": {"carriage": (0, 0, -0.10),
                                                                                         "wheel.FL": (0.10, 0, -0.04)}}),
    (18, {"rot": {"carriage": (3, 18, 2), "ram": (12, 0, 8), "wheel.FL": (0, 24, 26)}, "loc": {"carriage": (0, 0, -0.18),
                                                                                          "wheel.FL": (0.12, 0, -0.06)}}),
    (24, {"rot": {"carriage": (3, 20, 3), "ram": (14, 0, 9), "wheel.FL": (0, 25, 28)}, "loc": {"carriage": (0, 0, -0.22),
                                                                                          "wheel.FL": (0.12, 0, -0.06)}}),
], loop=False)
u.save_and_export()
