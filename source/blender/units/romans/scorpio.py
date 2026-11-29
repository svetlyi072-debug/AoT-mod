r"""Скорпион (Римляне, Осадная мастерская): лёгкий стреломёт-карробаллиста — бьёт пехоту издалека и метко.

Запуск: $env:AOT_MODEL_OUT="D:\Age_of_Tree\mods_src\romans"; .\blender\run.ps1 blender\units\romans\scorpio.py
Образ: двухколёсная тележка, красный станок, железная торсионная рама с дугой-камарионом и бронзовыми
втулками, щиток с окошком для прицела, ворот сзади. Кости как у Баллисты (болт пропадает на кадре 7,
клип выстрела 23 кадра): root, carriage, turret, slider, bolt, winch, arm.L/R, wheel.*.
Отдельная модель болта: scorpio_bolt.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import math

import aot
import common as rm
from aot import V, HIDDEN

WOOD, WOOD_DARK, WOOD_LIGHT = "#8e2a20", "#5a1a14", "#b0844e"
SINEW, ROPE = "#c9b48a", "#d8c8a0"


def bolt_model(u, prefix, start, end, bone):
    start, end = V(start), V(end)
    d = (end - start).normalized()
    u.limb(f"{prefix}_shaft", start, end - d * 0.10, 0.018, WOOD_LIGHT, bone, overlap=0.1)
    u.cone(f"{prefix}_tip", end - d * 0.14, end, 0.03, rm.IRON, bone, segs=4)
    frame = aot.tool_frame(start, d, (0, 0, 1))
    for i, ang in enumerate((0, 120, 240)):
        u.slab(f"{prefix}_fletch{i}", [(0.0, 0.0), (0.05, 0.03), (0.05, 0.14), (0.0, 0.12)], 0.005, rm.LINEN, bone,
               frame @ aot.rot_m((0, 0, ang)), rough=0.8)


u = aot.Unit("scorpio", "romans")
u.view_center, u.view_scale = V((0, -0.10, 0.62)), 2.6
u.death_view = dict(center=(0.1, -0.2, 0.35), scale=2.9)

WHEELS = {"FL": V((0.48, 0.10, 0.30)), "FR": V((-0.48, 0.10, 0.30))}  # два больших колеса
PIVOT = {"L": V((0.19, -0.45, 0.86)), "R": V((-0.19, -0.45, 0.86))}
TIP = {"L": V((0.58, -0.24, 0.86)), "R": V((-0.58, -0.24, 0.86))}
NOCK = V((0, 0.20, 0.895))
bones = {
    "root": ((0, 0, 0), (0, 0, 0.1), None),
    "carriage": ((0, 0, 0.42), (0, -0.3, 0.42), "root"),
    "turret": ((0, 0, 0.62), (0, 0, 0.78), "carriage"),
    "slider": (NOCK, NOCK + V((0, -0.2, 0)), "turret"),
    "bolt": (V((0, 0.25, 0.93)), V((0, -0.90, 0.93)), "slider"),
    "winch": (V((0, 0.62, 0.80)), V((0.12, 0.62, 0.80)), "turret"),
}
for k, p in WHEELS.items():
    bones[f"wheel.{k}"] = (p, p + V((0.1 if p.x > 0 else -0.1, 0, 0)), "carriage")
for s in ("L", "R"):
    bones[f"arm.{s}"] = (PIVOT[s], TIP[s], "turret")
u.rig(bones)

# ---------------------------------------------------------------- тележка: дышло-упор спереди, два колеса
u.rbox("bed", (0.62, 0.90, 0.07), (0, 0.10, 0.45), WOOD, "carriage", roundness=0.3)
for s, x in (("L", 0.33), ("R", -0.33)):
    u.rbox(f"side.{s}", (0.07, 1.10, 0.12), (x, 0.05, 0.42), WOOD_DARK, "carriage", roundness=0.3)
u.limb("prop", V((0, -0.35, 0.42)), V((0, -0.62, 0.04)), 0.035, WOOD_DARK, "carriage", overlap=0.1)  # упор
u.rbox("prop_foot", (0.18, 0.08, 0.04), (0, -0.64, 0.03), rm.IRON_DARK, "carriage", roundness=0.4)
u.prism("axle", 0.03, -0.55, 0.55, 8, rm.IRON_DARK, "carriage", aot.Matrix.Translation((0, 0.10, 0.30)) @ aot.rot_m((0, 90, 0)))
for k, p in WHEELS.items():
    b, out = f"wheel.{k}", V((1 if p.x > 0 else -1, 0, 0))
    u.disc(f"wheel_rim.{k}", p, out, 0.31, 0.05, rm.IRON_DARK, b, sides=20, rough=0.5)
    u.disc(f"wheel.{k}", p + out * 0.004, out, 0.285, 0.06, rm.WOOD, b, sides=20)
    for j, ang in enumerate((0, 45, 90, 135)):
        u.rbox(f"spoke{j}.{k}", (0.025, 0.54, 0.035), p + out * 0.035, rm.WOOD_DARK, b, rot=(ang, 0, 0), roundness=0.4)
    u.ellipsoid(f"hub.{k}", (0.06, 0.06, 0.06), p + out * 0.045, rm.BRONZE, b, rough=0.4)

# ---------------------------------------------------------------- станок, ложе, железная рама
u.rbox("post", (0.16, 0.16, 0.20), (0, 0, 0.62), WOOD_DARK, "turret", roundness=0.3)
u.rbox("stock", (0.14, 1.30, 0.10), (0, -0.02, 0.83), WOOD, "turret", roundness=0.3)
u.rbox("trough", (0.05, 1.10, 0.02), (0, -0.05, 0.885), WOOD_DARK, "turret", roundness=0.3)
for i, y in enumerate((-0.25, 0.15, 0.48)):
    u.rbox(f"stock_band{i}", (0.16, 0.035, 0.12), (0, y, 0.83), rm.BRONZE, "turret", roundness=0.3, rough=0.4)
for s, x in (("L", 0.19), ("R", -0.19)):  # пучки жил в железных стойках с бронзовыми втулками
    p = PIVOT[s]
    u.limb(f"sinew.{s}", p - V((0, 0, 0.20)), p + V((0, 0, 0.20)), 0.055, SINEW, "turret", overlap=0.1)
    for k, dz in enumerate((-0.21, 0.21)):
        u.disc(f"washer{k}.{s}", p + V((0, 0, dz)), (0, 0, 1), 0.075, 0.03, rm.BRONZE, "turret", sides=14, rough=0.35)
    u.rbox(f"stile.{s}", (0.035, 0.10, 0.44), V((x * 1.45, -0.45, 0.86)), rm.IRON, "turret", roundness=0.4, rough=0.4)
u.rbox("frame_top", (0.50, 0.11, 0.04), (0, -0.45, 1.08), rm.IRON, "turret", roundness=0.4, rough=0.4)
u.rbox("frame_bot", (0.50, 0.11, 0.04), (0, -0.45, 0.64), rm.IRON, "turret", roundness=0.4, rough=0.4)
arch = [V((0.26, -0.45, 1.08)), V((0.18, -0.45, 1.20)), V((0.0, -0.45, 1.25)), V((-0.18, -0.45, 1.20)), V((-0.26, -0.45, 1.08))]
for i, (a, b) in enumerate(zip(arch, arch[1:])):  # дуга-камарион
    u.limb(f"arch{i}", a, b, 0.02, rm.IRON, "turret", overlap=0.3, u=8, v=6)
# щиток с окошком
u.rbox("shield_l", (0.11, 0.025, 0.40), (0.135, -0.53, 0.86), rm.BRONZE, "turret", roundness=0.3, rough=0.35)
u.rbox("shield_r", (0.11, 0.025, 0.40), (-0.135, -0.53, 0.86), rm.BRONZE, "turret", roundness=0.3, rough=0.35)
u.rbox("shield_top", (0.16, 0.025, 0.12), (0, -0.53, 1.00), rm.BRONZE, "turret", roundness=0.3, rough=0.35)
u.rbox("shield_bot", (0.16, 0.025, 0.12), (0, -0.53, 0.72), rm.BRONZE, "turret", roundness=0.3, rough=0.35)
for s, x in (("L", 0.135), ("R", -0.135)):
    u.ellipsoid(f"shield_eagle.{s}", (0.04, 0.01, 0.05), (x, -0.545, 0.92), rm.GOLD, "turret", u=8, v=6, rough=0.3)
# ворот сзади и верёвка к ползуну
u.prism("winch_drum", 0.04, -0.12, 0.12, 10, rm.WOOD, "winch", aot.Matrix.Translation((0, 0.62, 0.80)) @ aot.rot_m((0, 90, 0)))
for s, x in (("L", 0.14), ("R", -0.14)):
    for j, ang in enumerate((0, 90)):
        u.rbox(f"winch_handle{j}.{s}", (0.022, 0.022, 0.24), (x, 0.62, 0.80), WOOD_LIGHT, "winch", rot=(ang, 0, 0), roundness=0.5)
u.limb("winch_rope", V((0, 0.60, 0.84)), NOCK + V((0, 0.06, 0.0)), 0.01, ROPE, "slider", overlap=0.05)
# плечи и тетива
for s in ("L", "R"):
    u.limb(f"arm.{s}", PIVOT[s], TIP[s], 0.03, WOOD_DARK, f"arm.{s}", overlap=0.2)
    u.ellipsoid(f"arm_tip.{s}", (0.028, 0.028, 0.028), TIP[s], rm.BRONZE, f"arm.{s}", rough=0.4)
    u.limb(f"string.{s}", TIP[s], NOCK, 0.007, ROPE, f"arm.{s}", overlap=0.02)
u.rbox("slider", (0.09, 0.18, 0.045), NOCK + V((0, 0.02, 0.0)), WOOD_LIGHT, "slider", roundness=0.4)
u.rbox("trigger", (0.04, 0.05, 0.06), NOCK + V((0, 0.09, -0.04)), rm.BRONZE, "slider", roundness=0.5, rough=0.4)
bolt_model(u, "bolt", (0, 0.25, 0.93), (0, -0.92, 0.93), "bolt")

u.stage()
u.renders(closeup_center=(0, -0.45, 0.85))
G = aot.merge
GONE = {"scale": {"bolt": HIDDEN}}


def wheels(angle):
    return {"rot": {f"wheel.{k}": (angle, 0, 0) for k in WHEELS}}


def arms(a):
    return {"rot": {"arm.L": (0, 0, -a), "arm.R": (0, 0, a)}}


u.clip("idle", [(0, {}), (12, {"rot": {"carriage": (0.4, 0, 0)}, "loc": {"carriage": (0, 0, -0.004)}}),
                (24, G(arms(0.8), {"loc": {"carriage": (0, 0, -0.006)}})), (36, {"rot": {"carriage": (-0.3, 0, 0)}})], loop=True)
roll = []
for i in range(9):
    p = 2 * math.pi * i / 8
    roll.append((i * 3, G(wheels(-45 * i / 8), {"rot": {"carriage": (1.2 * math.sin(2 * p), 0.8 * math.sin(p), 0)},
                                                "loc": {"carriage": (0, 0, 0.012 * abs(math.sin(2 * p)))}})))
u.clip("walk", roll, loop=True, close=False)
u.clip("attack", [
    (0, {}),
    (4, G(arms(-3), {"loc": {"slider": (0, 0.02, 0)}})),
    (6, G(arms(30), {"loc": {"slider": (0, -0.50, 0)}})),
    (7, G(arms(30), GONE, {"loc": {"slider": (0, -0.50, 0)}})),
    (10, G(arms(26), GONE, {"rot": {"carriage": (-3, 0, 0)}, "loc": {"slider": (0, -0.48, 0), "carriage": (0, 0.06, 0)}})),
    (16, G(arms(14), GONE, {"rot": {"winch": (-120, 0, 0)}, "loc": {"slider": (0, -0.25, 0), "carriage": (0, 0.02, 0)}})),
    (22, G(GONE, {"rot": {"winch": (-240, 0, 0)}})),
], loop=True, end=23)
u.clip("death", [
    (0, {}),
    (4, {"rot": {"carriage": (0, 8, 0), "arm.L": (0, 0, -40)}}),
    (8, G(GONE, {"rot": {"carriage": (0, 15, 0), "turret": (8, 0, 10), "arm.L": (25, 0, -60), "arm.R": (0, 0, 30),
                         "wheel.FL": (0, 12, 12)}, "loc": {"carriage": (0, 0, -0.10), "wheel.FL": (0.07, 0, -0.02)}})),
    (14, G(GONE, {"rot": {"carriage": (0, 24, 4), "turret": (45, 0, 25), "arm.L": (50, 0, -75), "arm.R": (-30, 0, 55),
                          "wheel.FL": (0, 22, 25)}, "loc": {"carriage": (0, 0, -0.17), "turret": (0, 0, -0.08),
                                                       "wheel.FL": (0.08, 0, -0.05)}})),
    (22, G(GONE, {"rot": {"carriage": (0, 26, 4), "turret": (60, 0, 30), "arm.L": (55, 0, -78), "arm.R": (-35, 0, 60),
                          "wheel.FL": (0, 22, 26)}, "loc": {"carriage": (0, 0, -0.20), "turret": (0, 0, -0.18),
                                                       "wheel.FL": (0.08, 0, -0.05)}})),
], loop=False)
u.save_and_export()

p = aot.Unit("scorpio_bolt", "romans")
p.single_bone_rig()
bolt_model(p, "bolt", (0, 0.58, 0), (0, -0.59, 0), "root")
p.save_and_export()
