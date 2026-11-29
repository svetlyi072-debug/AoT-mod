r"""Колон (Римляне, Форум): добытчик.

Запуск: $env:AOT_MODEL_OUT="D:\Age_of_Tree\mods_src\romans"; .\blender\run.ps1 blender\units\romans\colonus.py
Образ: небелёная льняная туника с поясом-верёвкой, соломенная широкополая шляпа-петас, кожаная сумка через
плечо, калиги. Инструменты в правой руке (как у Гнома): tool_axe — топор, tool_knife — серп, tool_pick — кирка.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import math

import aot
import common as rm
from aot import V, HIDDEN

TUNIC, TUNIC_DARK, STRAW, STRAW_DARK, ROPE = "#b9a37c", "#8f7a58", "#d6b86a", "#a88a44", "#cdb98a"

u = aot.Unit("colonus", "romans")
P = dict(
    SH={"L": V((0.24, 0.0, 1.36)), "R": V((-0.24, 0.0, 1.36))},
    EL={"L": V((0.29, 0.02, 1.10)), "R": V((-0.29, 0.0, 1.10))},
    HA={"L": V((0.28, -0.04, 0.88)), "R": V((-0.28, -0.14, 0.92))},
    HIP={"L": V((0.10, 0.0, 0.84)), "R": V((-0.10, 0.0, 0.84))},
    KN={"L": V((0.11, -0.02, 0.47)), "R": V((-0.11, -0.02, 0.47))},
    AN={"L": V((0.11, 0.0, 0.12)), "R": V((-0.11, 0.0, 0.12))},
)
TOOL_DIR = V((0, -0.25, 1)).normalized()
HR = P["HA"]["R"]
rm.rig(u, P, {t: (HR, HR + TOOL_DIR * 0.3, "hand.R") for t in ("tool_axe", "tool_knife", "tool_pick")})
u.default_pose = {"scale": {"tool_knife": HIDDEN, "tool_pick": HIDDEN}}

rm.body(u, P, tunic=TUNIC, torso_r=(0.21, 0.155, 0.25), belt=ROPE, buckle=TUNIC_DARK, beard=True)
u.ellipsoid("tunic_hem", (0.245, 0.19, 0.012), (0, 0, 0.70), TUNIC_DARK, "hips", u=24, v=4)
# петас: широкие поля и низкая тулья, завязка под подбородком
u.ellipsoid("hat_brim", (0.32, 0.31, 0.025), (0, -0.01, 1.70), STRAW, "head", u=28, v=6)
u.ellipsoid("hat_crown", (0.15, 0.145, 0.10), (0, -0.01, 1.74), STRAW, "head")
u.ellipsoid("hat_band", (0.152, 0.148, 0.02), (0, -0.01, 1.725), STRAW_DARK, "head", u=20, v=4)
for s, x in (("L", 0.13), ("R", -0.13)):
    u.limb(f"hat_tie.{s}", V((x, -0.02, 1.68)), V((x * 0.4, -0.10, 1.45)), 0.006, rm.LEATHER_DARK, "head",
           overlap=0.0, u=6, v=4)
# сумка через левое плечо
u.limb("bag_strap", V((0.17, -0.12, 1.36)), V((-0.20, -0.08, 0.98)), 0.018, rm.LEATHER, "spine", overlap=0.05, u=8, v=6)
u.limb("bag_strap_back", V((0.17, 0.12, 1.36)), V((-0.20, 0.06, 0.98)), 0.018, rm.LEATHER, "spine", overlap=0.05, u=8, v=6)
u.rbox("bag", (0.07, 0.20, 0.16), (-0.24, -0.02, 0.92), rm.LEATHER, "spine", roundness=0.5)
u.rbox("bag_flap", (0.075, 0.20, 0.06), (-0.245, -0.02, 0.98), rm.LEATHER_DARK, "spine", roundness=0.5)

TOOL = aot.tool_frame(HR, TOOL_DIR, (0, -1, 0))
u.prism("axe_handle", 0.016, -0.06, 0.40, 8, rm.WOOD, "tool_axe", TOOL)
u.slab("axe_head", [(0.0, 0.03), (0.09, 0.045), (0.14, 0.06), (0.15, -0.05), (0.08, -0.04), (0.0, -0.03)], 0.025, rm.IRON,
       "tool_axe", TOOL @ aot.Matrix.Translation((0, 0, 0.33)), rough=0.4)
u.rbox("knife_handle", (0.028, 0.028, 0.10), (0, 0, 0.0), rm.WOOD, "tool_knife", matrix=TOOL, roundness=0.6)
u.slab("knife_blade", [(-0.012, 0.05), (0.014, 0.05), (0.07, 0.14), (0.09, 0.22), (0.05, 0.25), (0.05, 0.18), (0.0, 0.11)],
       0.01, "#c9cfd6", "tool_knife", TOOL, rough=0.3)  # серп
u.prism("pick_handle", 0.016, -0.06, 0.55, 8, rm.WOOD, "tool_pick", TOOL)
u.rbox("pick_collar", (0.045, 0.045, 0.05), (0, 0, 0.50), rm.IRON, "tool_pick", matrix=TOOL, roundness=0.4)
u.cone("pick_point", TOOL @ V((0.0, 0, 0.50)), TOOL @ V((0.22, 0, 0.44)), 0.025, rm.IRON, "tool_pick", segs=6)
u.cone("pick_point2", TOOL @ V((0.0, 0, 0.50)), TOOL @ V((-0.20, 0, 0.45)), 0.022, rm.IRON, "tool_pick", segs=6)

u.stage()
u.renders(closeup_center=(0, 0.0, 1.32))
SHOW = lambda tool: {"scale": {"tool_axe": HIDDEN, "tool_knife": HIDDEN, "tool_pick": HIDDEN, tool: 1.0}}
u.clip("idle", aot.idle_keys(), loop=True)
u.clip("walk", aot.walk_keys(stride=20, lean=6, upper=lambda p: {"upperarm.L": (-10 * math.cos(p), 0, 0),
                                                                 "upperarm.R": (8 * math.cos(p), 0, 0)}), loop=True)
u.clip("attack", [
    (0, {}),
    (5, {"rot": {"upperarm.R": (-80, 0, 0), "forearm.R": (-10, 0, 0), "spine": (-4, 0, -10)}}),
    (9, {"rot": {"upperarm.R": (-20, 0, 0), "forearm.R": (50, 0, 0), "spine": (12, 0, 10)}, "loc": {"hips": (0, 0, -0.03)}}),
    (14, {"rot": {"upperarm.R": (-5, 0, 0), "forearm.R": (12, 0, 0), "spine": (4, 0, 2)}}),
], loop=True)
u.clip("death", aot.death_keys(), loop=False)
u.clip("gather_wood", aot.gather_keys("wood", SHOW("tool_axe")), loop=True)
u.clip("gather_mine", aot.gather_keys("mine", SHOW("tool_pick")), loop=True)
u.clip("gather_food", aot.gather_keys("food", SHOW("tool_knife"), drop=0.28), loop=True)
u.save_and_export()
