r"""Эквес (Римляне, Конюшня): всадник ала — дорогой и нечастый.

Запуск: $env:AOT_MODEL_OUT="D:\Age_of_Tree\mods_src\romans"; .\blender\run.ps1 blender\units\romans\eques.py
Образ: всадник в кольчуге и галее с красным гребнем, красный плащ, овальный щит, длинный меч-спата;
светло-серый конь с красной попоной в золотой кайме и бронзовым налобником.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import aot
import common as rm
import horse
from aot import V

u = aot.Unit("eques", "romans")
horse.setup_view(u)
UP = horse.UP
P = horse.rider_points(SH={"L": V((0.26, 0.0, 1.37)) + UP, "R": V((-0.26, 0.0, 1.37)) + UP},
                       EL={"L": V((0.38, -0.07, 1.14)) + UP, "R": V((-0.40, 0.02, 1.18)) + UP},
                       HA={"L": V((0.30, -0.27, 1.13)) + UP, "R": V((-0.36, -0.18, 1.30)) + UP})
WDIR = V((-0.05, -0.35, 0.94)).normalized()
n = V((0.7, -0.7, 0)).normalized()
u.rig(horse.bones(P, {"weapon": (P["HA"]["R"], P["HA"]["R"] + WDIR * 0.8, "hand.R"),
                      "shield": (P["HA"]["L"], P["HA"]["L"] + n * 0.12, "forearm.L")}))

horse.build(u, coat="#bdb6aa", dark="#8e877c", mane="#e8e2d6", muzzle="#7c756c", feather="#ece6da",
            cloth=rm.RED, cloth_border=rm.GOLD, saddle=rm.LEATHER_DARK, leather=rm.LEATHER_DARK, stud=rm.BRONZE,
            face_guard=rm.BRONZE)
rm.body(u, P, dz=UP.z, dy=UP.y)
rm.hamata(u, shoulders={s: P["SH"][s] for s in rm.LR}, dz=UP.z, dy=UP.y, pteruges=False)
rm.cloak(u, dz=UP.z, dy=UP.y, long=True)
rm.galea(u, crest="long", dz=UP.z, dy=UP.y)
rm.gladius(u, "spatha", aot.tool_frame(P["HA"]["R"], WDIR, (-1, 0, 0)), "weapon", length=0.85)
rm.scutum(u, "shield", P["HA"]["L"] + n * 0.08, n, "shield", w=0.50, h=0.80, bulge=0.08, oval=True)

u.stage()
u.renders(closeup_center=(0, -0.05, 2.12))
G = aot.merge
u.clip("idle", horse.idle_keys(), loop=True)
u.clip("walk", horse.gallop_keys(rider=lambda p: {"spine": (10, 0, 0)}), loop=True)
u.clip("attack", [  # конь привстаёт, всадник рубит спатой сверху вниз
    (0, {}),
    (6, G(horse.legs(-25, 50, 6, 5), {"rot": {"horse": (-6, 0, 0), "spine": (-8, 0, -14), "upperarm.R": (60, 0, -20),
                                              "forearm.R": (-30, 0, 0)}})),
    (10, G(horse.legs(20, 15, -12, 10), {"rot": {"horse": (5, 0, 0), "spine": (18, 0, 12), "upperarm.R": (-60, 0, 10),
                                                 "forearm.R": (10, 0, 0)}, "loc": {"horse": (0, -0.10, -0.03)}})),
    (15, G(horse.legs(5, 10, 0, 5), {"rot": {"horse": (2, 0, 0), "spine": (6, 0, 0), "upperarm.R": (-10, 0, 0)}})),
], loop=True)
u.clip("death", horse.death_keys(), loop=False)
u.save_and_export()
