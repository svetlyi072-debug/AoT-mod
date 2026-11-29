r"""Велит (Римляне, Каструм): лёгкий застрельщик с дротиками.

Запуск: $env:AOT_MODEL_OUT="D:\Age_of_Tree\mods_src\romans"; .\blender\run.ps1 blender\units\romans\veles.py
Образ: волчья шкура на голове и плечах, простая туника без доспеха, круглый щит-парма, в правой руке занесён
дротик-гаста велитарис, ещё два в левой руке за щитом. Атака: замах и бросок (кость weapon пропадает на кадре 11,
как у Топоро-метателя — по ней игра выпускает снаряд). Отдельная модель летящего дротика: veles_javelin.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import math

import aot
import common as rm
from aot import V, HIDDEN

TUNIC = "#b2473a"
u = aot.Unit("veles", "romans")
P = rm.warrior_points()
P["EL"]["R"] = V((-0.42, 0.06, 1.42))
P["HA"]["R"] = V((-0.33, -0.04, 1.62))
JDIR = V((0.03, -1.0, 0.10)).normalized()
JBASE = P["HA"]["R"] - JDIR * 0.75
n = V((0.35, -1, 0)).normalized()
rm.rig(u, P, {"weapon": (P["HA"]["R"], P["HA"]["R"] + JDIR * 0.5, "hand.R"),
              "shield": (P["HA"]["L"], P["HA"]["L"] + n * 0.12, "forearm.L")})


def javelin(u, prefix, start, d, bone, length=1.45):
    """Дротик: тонкое древко с кожаной петлёй-амментумом, длинный узкий железный наконечник."""
    d = V(d).normalized()
    fr = aot.tool_frame(V(start), d, (0, 0, 1))
    u.prism(f"{prefix}_shaft", 0.013, 0.0, length - 0.22, 8, rm.WOOD, bone, fr)
    u.ellipsoid(f"{prefix}_thong", (0.022, 0.022, 0.03), fr @ V((0, 0, length * 0.48)), rm.LEATHER_DARK, bone, u=8, v=6)
    u.prism(f"{prefix}_shank", 0.007, length - 0.24, length - 0.07, 6, rm.IRON, bone, fr)
    u.cone(f"{prefix}_tip", fr @ V((0, 0, length - 0.08)), fr @ V((0, 0, length)), 0.016, rm.IRON, bone, segs=4)


rm.body(u, P, tunic=TUNIC, hair=False)
rm.wolf_hood(u)
u.limb("pelt_paw.L", V((0.20, -0.10, 1.36)), V((0.08, -0.17, 1.20)), 0.03, rm.WOLF, "spine", overlap=0.2)
u.limb("pelt_paw.R", V((-0.20, -0.10, 1.36)), V((-0.08, -0.17, 1.20)), 0.03, rm.WOLF, "spine", overlap=0.2)
# парма — круглый щит с бронзовой кромкой и умбоном
c = P["HA"]["L"] + n * 0.08
u.disc("parma_rim", c - n * 0.004, n, 0.315, 0.036, rm.BRONZE, "shield", sides=24, rough=0.4)
u.disc("parma", c + n * 0.004, n, 0.29, 0.04, rm.SHIELD_RED, "shield", sides=24)
u.ellipsoid("parma_boss", (0.07, 0.04, 0.07), c + n * 0.04, rm.BRONZE, "shield", rough=0.35)
for k in range(4):  # белый крест-орнамент
    a = math.radians(45 + 90 * k)
    side = V((0, 0, 1)).cross(n).normalized()
    up = n.cross(side)
    d = side * math.cos(a) + up * math.sin(a)
    u.limb(f"parma_mark{k}", c + n * 0.03 + d * 0.09, c + n * 0.03 + d * 0.24, 0.016, rm.WHITE, "shield", overlap=0.05,
           u=6, v=4)
# запасные дротики в левой руке за щитом
for k, dx in enumerate((0.03, -0.03)):
    javelin(u, f"spare{k}", P["HA"]["L"] + V((dx, 0.06, -0.45)), V((0.02 * (k * 2 - 1), 0.08, 1)), "hand.L", length=1.4)
javelin(u, "jav", JBASE, JDIR, "weapon")

u.stage()
u.renders(closeup_center=(0, -0.05, 1.40))
G = aot.merge
GONE = {"scale": {"weapon": HIDDEN}}
u.clip("idle", aot.idle_keys(), loop=True)
u.clip("walk", aot.walk_keys(stride=26, lean=7, upper=lambda p: {"upperarm.L": (-10 * math.cos(p), 0, 0)}), loop=True)
WIND = {"rot": {"upperarm.R": (40, 0, -15), "forearm.R": (10, 0, 0), "spine": (-8, 0, -28), "hips": (0, 0, -10),
                "upperarm.L": (-35, 0, 0), "thigh.R": (8, 0, 0)}, "loc": {"hips": (0, 0.06, 0)}}
THROW = G(aot.legs(-18, 14, 0), {"rot": {"upperarm.R": (-70, 0, 12), "forearm.R": (-10, 0, 0), "spine": (16, 0, 22),
                                         "hips": (0, 0, 10), "upperarm.L": (25, 0, 0)}, "loc": {"hips": (0, -0.12, -0.04)}})
FOLLOW = {"rot": {"upperarm.R": (-30, 0, 18), "forearm.R": (30, 0, 0), "spine": (12, 0, 12), "upperarm.L": (20, 0, 0)},
          "loc": {"hips": (0, -0.05, -0.02)}}
u.clip("attack", [
    (0, {}),
    (6, WIND),                 # замах: дротик отведён назад
    (10, THROW),               # бросок: дротик ещё в руке
    (11, G(THROW, GONE)),      # ...и уже летит
    (16, G(FOLLOW, GONE)),
    (21, G({}, GONE)),
], loop=True, end=22)          # кадр 22: новый дротик из левой руки
u.clip("death", aot.death_keys(), loop=False)
u.save_and_export()

# ---------------------------------------------------------------- отдельная модель: летящий дротик (остриём в -Y)
p = aot.Unit("veles_javelin", "romans")
p.single_bone_rig()
javelin(p, "jav", V((0, 0.45, 0)), V((0, -1, 0)), "root", length=0.9)  # игра увеличивает снаряд в 1.7 раза
p.save_and_export()
