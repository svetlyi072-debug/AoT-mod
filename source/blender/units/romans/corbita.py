r"""Корбита (Римляне, Порт): пузатое грузовое судно — перевозит до 10 сухопутных юнитов. Не воюет.

Запуск: $env:AOT_MODEL_OUT="D:\Age_of_Tree\mods_src\romans"; .\blender\run.ps1 blender\units\romans\corbita.py
Образ: широкий высокий корпус, корма «лебединой шеей» с позолоченной головой, каюта на корме, большой
квадратный парус с треугольным топселем, наклонная мачта-артемон на носу, амфоры и тюки на палубе.
Анимации: idle и walk (покачивание, парус наполняется), death (тонет). Нос в -Y.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import math

import aot
import common as rm
from aot import V

HULL, HULL_IN, STRIPE, DECK, ROPE = "#6a4428", "#a5764a", "#e6dcc4", "#b0844e", "#d8c8a0"
SAIL, AMPHORA, BALE = "#e8dcc0", "#b8693a", "#a8906a"
L, BEAM, GUN, KEEL, SHEER = 4.6, 1.70, 0.50, -0.40, 0.35

u = aot.Unit("corbita", "romans")
u.view_center, u.view_scale = V((0, 0, 1.10)), 6.6
u.death_view = dict(center=(0, 0, 0.2), scale=7.0)
MAST = V((0, -0.35, 0.10))
bones = {
    "root": ((0, 0, 0), (0, 0, 0.1), None),
    "ship": ((0, 0, 0), (0, -0.5, 0), "root"),
    "mast": (MAST, MAST + V((0, 0, 3.0)), "ship"),
    "sail": (MAST + V((0, 0, 2.75)), MAST + V((0, 0, 1.20)), "mast"),
}
u.rig(bones)

u.hull("hull", L, BEAM, GUN, KEEL, HULL, "ship", inner_color=HULL_IN, sheer=SHEER, keel_rise=0.5, stations=24,
       strake_color=STRIPE, strakes=(0.6,))
u.rbox("deck", (1.30, 3.2, 0.05), (0, 0.0, 0.18), DECK, "ship", roundness=0.4)
for s, sx in (("L", 1), ("R", -1)):  # привальные брусья
    pts = []
    for t in (-0.75, -0.4, 0.0, 0.4, 0.75):
        w, zg, _ = aot.hull_section(t, BEAM, GUN, KEEL, SHEER, keel_rise=0.5)
        pts.append(V((sx * (w + 0.03), t * L / 2, zg - 0.20)))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        u.limb(f"wale{i}.{s}", a, b, 0.045, rm.WOOD_DARK, "ship", overlap=0.3, u=8, v=6)
# нос с наклонной мачтой-артемоном
stem = [V((0, -L / 2 + 0.05, 0.40)), V((0, -L / 2 - 0.10, 0.80)), V((0, -L / 2 - 0.05, 1.05))]
for i, (a, b) in enumerate(zip(stem, stem[1:])):
    u.limb(f"stem{i}", a, b, 0.07, rm.WOOD_DARK, "ship", overlap=0.4)
u.limb("artemon", V((0, -L / 2 + 0.40, 0.60)), V((0, -L / 2 - 0.55, 1.70)), 0.04, rm.WOOD_DARK, "ship", overlap=0.1)
u.limb("artemon_yard", V((-0.42, -L / 2 - 0.42, 1.60)), V((0.42, -L / 2 - 0.42, 1.60)), 0.025, rm.WOOD_DARK, "ship", overlap=0.05)
u.rbox("artemon_sail", (0.78, 0.02, 0.50), (0, -L / 2 - 0.40, 1.33), SAIL, "ship", rot=(-15, 0, 0), roundness=0.3, rough=0.9)
# корма: лебединая шея с золотой головой
neck = [V((0, L / 2 - 0.10, 0.80)), V((0, L / 2 + 0.12, 1.25)), V((0, L / 2 + 0.10, 1.70)), V((0, L / 2 - 0.12, 1.92))]
for i, (a, b) in enumerate(zip(neck, neck[1:])):
    u.limb(f"swan{i}", a, b, 0.09 - 0.015 * i, rm.WOOD_DARK, "ship", overlap=0.4)
u.ellipsoid("swan_head", (0.07, 0.12, 0.07), V((0, L / 2 - 0.22, 1.92)), rm.GOLD, "ship", rough=0.35)
u.cone("swan_beak", V((0, L / 2 - 0.32, 1.92)), V((0, L / 2 - 0.45, 1.88)), 0.035, rm.GOLD, "ship", segs=5)
# каюта на корме
u.rbox("cabin", (0.90, 0.80, 0.50), (0, 1.40, 0.45), "#8a5a2e", "ship", roundness=0.3)
u.rbox("cabin_roof", (1.00, 0.90, 0.07), (0, 1.40, 0.73), rm.RED, "ship", roundness=0.3)
u.rbox("cabin_door", (0.26, 0.02, 0.36), (0, 0.995, 0.40), rm.WOOD_DARK, "ship", roundness=0.3)
for s, sx in (("L", 1), ("R", -1)):  # рулевые вёсла
    top, bot = V((sx * 0.75, L / 2 - 0.55, 1.00)), V((sx * 0.88, L / 2 - 0.20, -0.15))
    u.limb(f"steer.{s}", top, bot, 0.035, DECK, "ship", overlap=0.2)
    u.slab(f"steer_blade.{s}", [(-0.07, -0.42), (0.07, -0.42), (0.10, 0.0), (-0.07, 0.0)], 0.03, DECK, "ship",
           aot.tool_frame(bot, bot - top, (0, 1, 0)))
# груз: амфоры в стойках и тюки
for i in range(6):
    x, y = (-0.35 + 0.35 * (i % 3)), (0.35 + 0.35 * (i // 3))
    u.ellipsoid(f"amph{i}", (0.11, 0.11, 0.17), (x, y, 0.37), AMPHORA, "ship")
    u.cone(f"amph_neck{i}", V((x, y, 0.50)), V((x, y, 0.62)), 0.045, AMPHORA, "ship", segs=8)
for i, (x, y) in enumerate(((0.35, -0.95), (-0.30, -1.05), (0.0, -0.80))):
    u.rbox(f"bale{i}", (0.36, 0.30, 0.26), (x, y, 0.33 + (0.10 if i == 2 else 0)), BALE, "ship", roundness=0.6, rough=0.95)
    u.limb(f"bale_rope{i}", V((x - 0.18, y, 0.46 + (0.10 if i == 2 else 0))), V((x + 0.18, y, 0.46 + (0.10 if i == 2 else 0))),
           0.01, ROPE, "ship", overlap=0.0, u=6, v=4)
rm.figure(u, "sailor", V((0.30, 1.0, 0.20)), "ship", tunic=rm.LINEN, helm=None)
# мачта, рей, парус, топсель
u.limb("mast", MAST, MAST + V((0, 0, 3.10)), 0.07, rm.WOOD_DARK, "mast", overlap=0.05)
u.limb("yard", V((-1.55, -0.30, 2.75)), V((1.55, -0.30, 2.75)), 0.045, rm.WOOD_DARK, "sail", overlap=0.05)
for i in range(6):
    u.rbox(f"sail{i}", (0.50, 0.03, 1.50), (-1.25 + 0.50 * i, -0.27, 1.98), SAIL, "sail", roundness=0.3, rough=0.9)
    u.limb(f"sail_seam{i}", V((-1.50 + 0.50 * i, -0.30, 1.25)), V((-1.50 + 0.50 * i, -0.30, 2.72)), 0.008, "#b8ab8c", "sail",
           overlap=0.0, u=6, v=4)
u.poly("topsail", [(-0.9, -0.29, 2.78), (0.9, -0.29, 2.78), (0, -0.29, 3.35)], [(0, 1, 2)], SAIL, "mast")
for i, end in enumerate((V((0, -L / 2 - 0.05, 1.05)), V((0, L / 2 - 0.30, 1.0)), V((0.80, 0.2, 0.55)), V((-0.80, 0.2, 0.55)))):
    u.limb(f"stay{i}", MAST + V((0, 0, 3.0)), end, 0.01, ROPE, "mast", overlap=0.02, u=6, v=4)

u.stage(radius=8.0, water=True)
u.renders(closeup_center=(0, 1.6, 1.0), closeup_scale=2.2)
G = aot.merge


def bob(p, amp=1.0, fill=0.0):
    return {"rot": {"ship": (0.9 * amp * math.sin(p), 2.2 * amp * math.cos(p), 0), "sail": (-6 * fill + 2 * math.sin(2 * p), 0, 0)},
            "loc": {"ship": (0, 0, 0.04 * amp * math.sin(2 * p))}}


u.clip("idle", [(i * 12, bob(2 * math.pi * i / 4)) for i in range(4)], loop=True)
u.clip("walk", [(i * 4, bob(2 * math.pi * i / 6, 0.8, 1.0)) for i in range(6)], loop=True)
u.clip("death", [
    (0, {}),
    (5, {"rot": {"ship": (0, 12, 0), "mast": (0, 8, 0)}, "loc": {"ship": (0, 0, -0.10)}}),
    (11, {"rot": {"ship": (6, 24, 0), "mast": (0, 28, 0)}, "loc": {"ship": (0, 0, -0.50)}}),
    (18, {"rot": {"ship": (10, 32, 0), "mast": (0, 48, 0)}, "loc": {"ship": (0, 0, -1.30)}}),
    (26, {"rot": {"ship": (12, 36, 0), "mast": (0, 55, 0)}, "loc": {"ship": (0, 0, -2.80)}}),
], loop=False)
u.save_and_export()
