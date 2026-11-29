r"""Онагр (Римляне, Осадная мастерская): тяжёлый торсионный камнемёт — лучшая осада в игре.

Запуск: $env:AOT_MODEL_OUT="D:\Age_of_Tree\mods_src\romans"; .\blender\run.ps1 blender\units\romans\onager.py
Образ: низкая массивная рама на четырёх колёсах, толстый пучок жил поперёк рамы, один рычаг с пращой лежит
назад, впереди — стойки с обитым кожей упорным брусом, сзади — ворот. Кости как у Катапульты:
arm, sling, stone (камень пропадает на кадре 13), полный клип выстрела ~32 кадра.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import math

import aot
import common as rm
from aot import V, HIDDEN

WOOD, WOOD_DARK, ROPE, STONE, SINEW = "#7a4a26", "#4e2e16", "#d8c8a0", "#8f8a82", "#c9b48a"

u = aot.Unit("onager", "romans")
u.view_center, u.view_scale = V((0, 0.1, 0.80)), 4.2
u.death_view = dict(center=(0.1, 0.1, 0.5), scale=4.6)

PIVOT = V((0, -0.55, 0.62))
T_LONG = PIVOT + V((0, 1.55, 0.18))
POUCH = T_LONG + V((0, 0.40, -0.30))
WHEELS = {"FL": V((0.62, -0.75, 0.26)), "FR": V((-0.62, -0.75, 0.26)), "BL": V((0.62, 0.85, 0.26)), "BR": V((-0.62, 0.85, 0.26))}
bones = {"root": ((0, 0, 0), (0, 0, 0.1), None),
         "carriage": ((0, 0, 0.42), (0, -0.3, 0.42), "root"),
         "arm": (PIVOT, T_LONG, "carriage"),
         "sling": (T_LONG, POUCH, "arm"),
         "stone": (POUCH, POUCH + V((0, 0, 0.15)), "sling"),
         "winch": (V((0, 1.10, 0.62)), V((0.12, 1.10, 0.62)), "carriage")}
for k, p in WHEELS.items():
    bones[f"wheel.{k}"] = (p, p + V((0.1 if p.x > 0 else -0.1, 0, 0)), "carriage")
u.rig(bones)

# ---------------------------------------------------------------- рама
for s, x in (("L", 0.48), ("R", -0.48)):
    u.rbox(f"beam.{s}", (0.16, 2.1, 0.20), (x, 0.05, 0.48), WOOD, "carriage", roundness=0.3)
    for i, y in enumerate((-0.80, -0.20, 0.40, 0.95)):
        u.rbox(f"beam_band{i}.{s}", (0.17, 0.04, 0.21), (x, y, 0.48), rm.IRON_DARK, "carriage", roundness=0.3, rough=0.5)
for i, y in enumerate((-0.90, 0.35, 1.05)):
    u.rbox(f"cross{i}", (0.84, 0.14, 0.12), (0, y, 0.48), WOOD_DARK, "carriage", roundness=0.3)
for k, p in WHEELS.items():
    b, out = f"wheel.{k}", V((1 if p.x > 0 else -1, 0, 0))
    u.disc(f"wheel.{k}", p, out, 0.26, 0.10, WOOD_DARK, b, sides=16)  # сплошные колёса из досок
    u.disc(f"wheel_rim.{k}", p - out * 0.005, out, 0.27, 0.08, rm.IRON_DARK, b, sides=16, rough=0.5)
    for j, ang in enumerate((0, 90)):
        u.rbox(f"plank{j}.{k}", (0.02, 0.46, 0.05), p + out * 0.055, WOOD, b, rot=(ang, 0, 0), roundness=0.3)
    u.ellipsoid(f"hub.{k}", (0.06, 0.06, 0.06), p + out * 0.06, rm.IRON, b, rough=0.45)
    u.prism(f"axle.{k}", 0.035, 0.0, 0.16, 8, rm.IRON_DARK, "carriage",
            aot.Matrix.Translation(p) @ aot.rot_m((0, 90 if p.x < 0 else -90, 0)))
# пучок жил поперёк рамы с бронзовыми втулками
u.prism("skein", 0.09, -0.42, 0.42, 14, SINEW, "carriage", aot.Matrix.Translation(PIVOT) @ aot.rot_m((0, 90, 0)))
for s, x in (("L", 0.44), ("R", -0.44)):
    u.disc(f"washer.{s}", PIVOT + V((x, 0, 0)), (1, 0, 0), 0.14, 0.06, rm.BRONZE, "carriage", sides=16, rough=0.35)
    u.rbox(f"lever_bar.{s}", (0.05, 0.34, 0.05), PIVOT + V((x * 1.08, 0, 0)), rm.IRON, "carriage", roundness=0.4)
# стойки и упорный брус с кожаной подушкой
for s, x in (("L", 0.44), ("R", -0.44)):
    u.limb(f"upright.{s}", V((x, -0.85, 0.55)), V((x, -0.98, 1.75)), 0.06, WOOD, "carriage", overlap=0.1)
    u.limb(f"strut.{s}", V((x, -0.10, 0.55)), V((x, -0.93, 1.55)), 0.045, WOOD_DARK, "carriage", overlap=0.1)
u.rbox("buffer_beam", (1.0, 0.16, 0.16), (0, -0.98, 1.70), WOOD_DARK, "carriage", roundness=0.3)
u.rbox("buffer_pad", (0.36, 0.14, 0.20), (0, -0.88, 1.68), rm.LEATHER, "carriage", roundness=0.8)
# рычаг, праща и камень
u.limb("arm", PIVOT, T_LONG, 0.07, WOOD, "arm", overlap=0.05)
for i, t in enumerate((0.25, 0.55, 0.85)):
    u.limb(f"arm_band{i}", PIVOT.lerp(T_LONG, t), PIVOT.lerp(T_LONG, t + 0.04), 0.078, rm.IRON_DARK, "arm", overlap=0.0, u=12, v=4)
u.ellipsoid("arm_cap", (0.07, 0.07, 0.07), T_LONG, rm.IRON, "arm", rough=0.45)
for i, dx in enumerate((-0.05, 0.05)):
    u.limb(f"sling_cord{i}", T_LONG, POUCH + V((dx, 0, 0.04)), 0.01, ROPE, "sling", overlap=0.0, u=6, v=4)
u.ellipsoid("sling_pouch", (0.14, 0.10, 0.05), POUCH, rm.LEATHER, "sling")
u.ellipsoid("stone", (0.14, 0.14, 0.13), POUCH + V((0, 0, 0.08)), STONE, "stone", rough=0.9)
# ворот сзади, канат к рычагу
u.prism("winch_drum", 0.06, -0.36, 0.36, 12, WOOD_DARK, "winch", aot.Matrix.Translation((0, 1.10, 0.62)) @ aot.rot_m((0, 90, 0)))
for s, x in (("L", 0.40), ("R", -0.40)):
    for j, ang in enumerate((0, 90)):
        u.rbox(f"winch_spoke{j}.{s}", (0.03, 0.03, 0.40), (x, 1.10, 0.62), WOOD, "winch", rot=(ang, 0, 0), roundness=0.5)
u.limb("winch_rope", V((0, 1.08, 0.66)), PIVOT.lerp(T_LONG, 0.85), 0.014, ROPE, "carriage", overlap=0.02)
# штабель камней на раме
for i, (x, y) in enumerate(((0.18, 0.75), (0.30, 0.68), (0.24, 0.86))):
    u.ellipsoid(f"ammo{i}", (0.10, 0.10, 0.09), (x, y, 0.65 + (0.07 if i == 2 else 0)), STONE, "carriage", rough=0.9)

u.stage(radius=2.2)
u.renders(closeup_center=(0, 0.0, 0.9), closeup_scale=2.0)
G = aot.merge
GONE = {"scale": {"stone": HIDDEN}}


def wheels(angle):
    return {"rot": {f"wheel.{k}": (angle, 0, 0) for k in WHEELS}}


u.clip("idle", [(0, {}), (12, {"rot": {"carriage": (0.3, 0, 0)}, "loc": {"carriage": (0, 0, -0.004)}}),
                (24, {"rot": {"sling": (3, 0, 0)}}), (36, {"rot": {"carriage": (-0.2, 0, 0)}})], loop=True)
roll = []
for i in range(9):
    p = 2 * math.pi * i / 8
    roll.append((i * 3, G(wheels(-90 * i / 8), {"rot": {"carriage": (1.0 * math.sin(2 * p), 0.6 * math.sin(p), 0),
                                                         "sling": (4 * math.sin(p), 0, 0)},
                                                "loc": {"carriage": (0, 0, 0.01 * abs(math.sin(2 * p)))}})))
u.clip("walk", roll, loop=True, close=False)
u.clip("attack", [  # спуск: рычаг бьёт в упорный брус, праща хлещет, камень уходит; потом ворот опускает рычаг
    (0, {}),
    (4, {"rot": {"arm": (-3, 0, 0)}, "loc": {"carriage": (0, 0.01, 0)}}),
    (8, {"rot": {"arm": (45, 0, 0), "sling": (20, 0, 0)}}),
    (11, {"rot": {"arm": (88, 0, 0), "sling": (90, 0, 0), "carriage": (-1.5, 0, 0)}}),
    (13, G(GONE, {"rot": {"arm": (92, 0, 0), "sling": (130, 0, 0), "carriage": (-3.5, 0, 0)},
                  "loc": {"carriage": (0, 0, 0.04)}})),                                         # удар в брус, отдача
    (17, G(GONE, {"rot": {"arm": (86, 0, 0), "sling": (60, 0, 0), "carriage": (1.0, 0, 0)}})),
    (24, G(GONE, {"rot": {"arm": (45, 0, 0), "sling": (20, 0, 0), "winch": (-200, 0, 0)}})),
    (30, G(GONE, {"rot": {"arm": (3, 0, 0), "winch": (-360, 0, 0)}})),
], loop=True, end=32)
u.clip("death", [
    (0, {}),
    (4, {"rot": {"carriage": (0, 6, 0), "arm": (20, 0, 8), "wheel.FL": (0, 10, 10)}}),
    (9, G(GONE, {"rot": {"carriage": (0, 12, 0), "arm": (35, 0, 25), "wheel.FL": (0, 18, 20)},
                 "loc": {"carriage": (0, 0, -0.10)}})),
    (15, G(GONE, {"rot": {"carriage": (0, 18, 2), "arm": (10, 0, 40), "wheel.FL": (0, 22, 24)},
                  "loc": {"carriage": (0, 0, -0.18)}})),
    (22, G(GONE, {"rot": {"carriage": (0, 20, 3), "arm": (-5, 0, 45), "wheel.FL": (0, 22, 26)},
                  "loc": {"carriage": (0, 0, -0.22)}})),
], loop=False)
u.save_and_export()
