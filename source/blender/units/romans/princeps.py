r"""Принцип (Римляне, Каструм): опытный легионер второй линии.

Запуск: $env:AOT_MODEL_OUT="D:\Age_of_Tree\mods_src\romans"; .\blender\run.ps1 blender\units\romans\princeps.py
Образ: кольчуга-хамата с бронзовой каймой и кожаными птеругами, галея с продольным красным гребнем, борода,
бронзовые фалеры-награды на груди, красный плащ, скутум и гладиус.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import math

import aot
import common as rm
from aot import V

u = aot.Unit("princeps", "romans")
P = rm.warrior_points()
WDIR = V((-0.05, -0.55, 0.85)).normalized()
n = V((0.25, -1, 0)).normalized()
rm.rig(u, P, {"weapon": (P["HA"]["R"], P["HA"]["R"] + WDIR * 0.6, "hand.R"),
              "shield": (P["HA"]["L"], P["HA"]["L"] + n * 0.12, "forearm.L")})

rm.body(u, P, beard=True)
rm.hamata(u, shoulders={s: P["SH"][s] for s in rm.LR})
# фалеры: ремни крест-накрест и три бронзовых диска
for s, x in (("L", 1), ("R", -1)):
    u.limb(f"phalera_strap.{s}", V((x * 0.15, -0.14, 1.36)), V((-x * 0.10, -0.20, 1.08)), 0.012, rm.LEATHER_DARK, "spine",
           overlap=0.05, u=6, v=4)
for i, (x, z) in enumerate(((0.0, 1.22), (0.08, 1.14), (-0.08, 1.14))):
    u.ellipsoid(f"phalera{i}", (0.032, 0.012, 0.032), V((x, -0.192, z)), rm.GOLD, "spine", u=10, v=6, rough=0.3)
rm.cloak(u)
rm.galea(u, crest="long")
rm.gladius(u, "gladius", aot.tool_frame(P["HA"]["R"], WDIR, (-1, 0, 0)), "weapon")
rm.scutum(u, "scutum", P["HA"]["L"] + n * 0.10 + V((0, 0, -0.08)), n, "shield")

u.stage()
u.renders(closeup_center=(0, -0.05, 1.32))
u.clip("idle", aot.idle_keys(), loop=True)
u.clip("walk", aot.walk_keys(stride=22, lean=5, upper=lambda p: {"upperarm.R": (6 * math.cos(p), 0, 0)}), loop=True)
u.clip("attack", rm.stab_keys(), loop=True)
u.clip("death", aot.death_keys(), loop=False)
u.save_and_export()
