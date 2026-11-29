r"""Триарий (Римляне, Каструм): ветеран третьей линии с длинным копьём — стена против конницы.

Запуск: $env:AOT_MODEL_OUT="D:\Age_of_Tree\mods_src\romans"; .\blender\run.ps1 blender\units\romans\triarius.py
Образ: седая борода, кольчуга с бронзовым нагрудником-пекторалем, галея с тремя перьями, бронзовая поножа на
левой ноге, тёмно-красный плащ, скутум и хаста (копьё) остриём вперёд.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import math

import aot
import common as rm
from aot import V

GREY = "#9a948a"
u = aot.Unit("triarius", "romans")
P = rm.warrior_points()
P["EL"]["R"] = V((-0.36, 0.04, 1.08))
P["HA"]["R"] = V((-0.30, -0.18, 1.05))
SDIR = V((0.04, -1.0, 0.30)).normalized()       # копьё: острие вперёд и чуть вверх
BUTT = P["HA"]["R"] - SDIR * 0.9
n = V((0.25, -1, 0)).normalized()
rm.rig(u, P, {"weapon": (BUTT, BUTT + SDIR * 2.5, "hand.R"),
              "shield": (P["HA"]["L"], P["HA"]["L"] + n * 0.12, "forearm.L")})

rm.body(u, P, tunic=rm.RED_DARK, beard=True)
u.ellipsoid("beard_grey", (0.122, 0.082, 0.082), (0, -0.10, 1.47), GREY, "head")
rm.hamata(u, shoulders={s: P["SH"][s] for s in rm.LR})
u.rbox("pectoral", (0.20, 0.03, 0.16), (0, -0.19, 1.23), rm.BRONZE, "spine", roundness=0.5, rough=0.35)
u.ellipsoid("pectoral_boss", (0.04, 0.015, 0.04), (0, -0.21, 1.23), rm.GOLD, "spine", u=10, v=6, rough=0.3)
u.rbox("greave", (0.12, 0.07, 0.30), P["KN"]["L"].lerp(P["AN"]["L"], 0.45) + V((0, -0.035, 0)), rm.BRONZE, "shin.L",
       roundness=0.7, rough=0.35)
rm.cloak(u, color=rm.RED_DARK, long=True)
rm.galea(u, crest="feathers", color=rm.BRONZE, trim=rm.GOLD)
rm.hasta(u, "hasta", aot.tool_frame(BUTT, SDIR, (0, 0, 1)), "weapon", length=2.3)
rm.scutum(u, "scutum", P["HA"]["L"] + n * 0.10 + V((0, 0, -0.08)), n, "shield")

u.stage()
u.renders(closeup_center=(0, -0.05, 1.32))
G = aot.merge
u.clip("idle", aot.idle_keys(), loop=True)
u.clip("walk", aot.walk_keys(stride=20, lean=4, upper=lambda p: {"upperarm.R": (4 * math.cos(p), 0, 0)}), loop=True)
u.clip("attack", [  # укол копьём из-за щита: отвести, выпад, возврат
    (0, {}),
    (5, {"rot": {"upperarm.R": (25, 0, 0), "forearm.R": (-15, 0, 0), "spine": (-6, 0, -10)}, "loc": {"hips": (0, 0.06, 0)}}),
    (9, G(aot.legs(-20, 18, 0), {"rot": {"upperarm.R": (-35, 0, 6), "forearm.R": (15, 0, 0), "spine": (14, 0, 10),
                                         "upperarm.L": (-15, 0, 0)}, "loc": {"hips": (0, -0.16, -0.04)}})),
    (14, {"rot": {"upperarm.R": (-5, 0, 0), "spine": (4, 0, 2)}, "loc": {"hips": (0, -0.03, 0)}}),
], loop=True)
u.clip("death", aot.death_keys(), loop=False)
u.save_and_export()
