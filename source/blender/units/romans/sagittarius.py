r"""Сагиттарий (Римляне, Каструм): вспомогательный лучник (ауксилий с Востока).

Запуск: $env:AOT_MODEL_OUT="D:\Age_of_Tree\mods_src\romans"; .\blender\run.ps1 blender\units\romans\sagittarius.py
Образ: высокий конический железный шлем с бармицей, кольчуга до бёдер поверх зеленоватой туники, составной
изогнутый лук, колчан за спиной. Кости bow и arrow как у Тлауитольке: стрела пропадает на кадре 9.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import aot
import common as rm
from aot import V, HIDDEN

TUNIC, ROPE = "#6b7a4a", "#d8c8a0"
u = aot.Unit("sagittarius", "romans")
P = dict(
    SH={"L": V((0.24, 0.0, 1.37)), "R": V((-0.24, 0.0, 1.37))},
    EL={"L": V((0.27, -0.24, 1.32)), "R": V((-0.30, 0.10, 1.30))},
    HA={"L": V((0.22, -0.50, 1.32)), "R": V((-0.06, -0.10, 1.40))},
    HIP={"L": V((0.11, 0.0, 0.84)), "R": V((-0.11, 0.0, 0.84))},
    KN={"L": V((0.14, -0.08, 0.48)), "R": V((-0.14, 0.05, 0.47))},
    AN={"L": V((0.15, -0.10, 0.12)), "R": V((-0.15, 0.08, 0.12))},
)
BOW_TOP, BOW_MID, BOW_BOT = V((0.22, -0.44, 1.80)), V((0.22, -0.54, 1.32)), V((0.22, -0.44, 0.84))
rm.rig(u, P, {"bow": (P["HA"]["L"], P["HA"]["L"] + V((0, 0, 0.3)), "hand.L"),
              "arrow": (P["HA"]["R"], P["HA"]["R"] + V((0.3, -0.5, 0)), "hand.R")})


def arrow_model(u, prefix, start, end, bone, r=0.01):
    start, end = V(start), V(end)
    d = (end - start).normalized()
    u.limb(f"{prefix}_shaft", start, end - d * 0.05, r, "#b0844e", bone, overlap=0.1, u=6, v=4)
    u.cone(f"{prefix}_tip", end - d * 0.07, end, r * 2.4, rm.IRON, bone, segs=5)
    frame = aot.tool_frame(start, d, (0, 0, 1))
    for i, ang in enumerate((0, 120, 240)):
        u.slab(f"{prefix}_fletch{i}", [(0.0, 0.0), (0.03, 0.015), (0.03, 0.08), (0.0, 0.065)], 0.004,
               (rm.RED, rm.WHITE, rm.WHITE)[i], bone, frame @ aot.rot_m((0, 0, ang)), rough=0.8)


rm.body(u, P, tunic=TUNIC, beard=True, hair=False)
rm.hamata(u, shoulders={s: P["SH"][s] for s in rm.LR}, pteruges=False)
u.ellipsoid("mail_skirt", (0.235, 0.18, 0.13), (0, 0, 0.84), rm.MAIL, "hips", rough=0.6)
# конический шлем с бармицей
u.ellipsoid("helm_rim", (0.16, 0.155, 0.025), (0, -0.01, 1.66), rm.BRONZE, "head", u=20, v=4, rough=0.35)
u.cone("helm", V((0, -0.01, 1.655)), V((0, 0.0, 1.95)), 0.158, rm.IRON, "head", segs=14)
u.ellipsoid("helm_knob", (0.022, 0.022, 0.03), (0, 0.0, 1.95), rm.BRONZE, "head", u=8, v=6)
u.ellipsoid("aventail", (0.17, 0.16, 0.12), (0, 0.04, 1.54), rm.MAIL, "head", rough=0.6)
# колчан за спиной
q0, q1 = V((-0.10, 0.20, 0.95)), V((0.10, 0.22, 1.48))
u.limb("quiver", q0, q1, 0.06, rm.LEATHER, "spine", overlap=0.1)
u.ellipsoid("quiver_cap", (0.065, 0.065, 0.02), q1, rm.BRONZE, "spine", u=10, v=4)
u.limb("quiver_strap", V((0.20, -0.12, 1.36)), V((-0.18, -0.13, 1.00)), 0.02, rm.LEATHER, "spine", overlap=0.1, u=8, v=6)
for k in range(4):
    p = q1 + V((0.02 * (k - 1.5), 0.0, 0.0))
    u.limb(f"quiver_arrow{k}", p - V((0, 0, 0.1)), p + V((0.03, 0.02, 0.10)), 0.008, rm.WOOD, "spine", overlap=0.05, u=6, v=4)
    u.cone(f"quiver_fletch{k}", p + V((0.03, 0.02, 0.06)), p + V((0.04, 0.03, 0.16)), 0.02, (rm.RED, rm.WHITE)[k % 2],
           "spine", segs=4)
# составной лук с загнутыми концами, тетива натянута к правой руке
rm.bow(u, "bow", BOW_TOP, BOW_MID, BOW_BOT, "bow", color=rm.WOOD_DARK, string_to=P["HA"]["R"])
for i, tip in enumerate((BOW_TOP, BOW_BOT)):
    u.ellipsoid(f"bow_tip{i}", (0.02, 0.02, 0.03), tip + V((0, 0.05, 0)), "#e8dcc0", "bow", u=8, v=6)
arrow_model(u, "arrow", P["HA"]["R"] + V((0.02, 0.0, 0.0)), V((0.26, -0.74, 1.33)), "arrow")

u.stage()
u.renders(closeup_center=(0, -0.10, 1.40))
G = aot.merge
GONE = {"scale": {"arrow": HIDDEN}}
u.clip("idle", aot.idle_keys(), loop=True)
u.clip("walk", aot.walk_keys(stride=22, lean=5), loop=True)
u.clip("attack", [
    (0, {}),
    (5, {"rot": {"spine": (-4, 0, 0), "upperarm.L": (-6, 0, 0), "upperarm.R": (-6, 0, 8)}}),
    (8, {"rot": {"spine": (-4, 0, 0), "upperarm.L": (-6, 0, 0), "upperarm.R": (-2, 0, 22)}}),
    (9, G(GONE, {"rot": {"spine": (-4, 0, 0), "upperarm.L": (-6, 0, 0), "upperarm.R": (-2, 0, 22)}})),
    (14, G(GONE, {"rot": {"upperarm.R": (40, 0, 10), "forearm.R": (-20, 0, 0)}})),
], loop=True, end=19)
u.clip("death", aot.death_keys(), loop=False)
u.save_and_export()
