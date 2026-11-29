r"""Здания Римлян (мод «Римляне»): травертин и мрамор, красная штукатурка, черепичные крыши, колоннады,
бронза и золото, красные вексиллумы. Набор и размеры — как у Скандинавов (основа фракции в моде).

Запуск:  $env:AOT_MODEL_OUT="D:\Age_of_Tree\mods_src\romans"; .\blender\run.ps1 blender\buildings\romans.py
Только некоторых: $env:AOT_ONLY = "house,tower"
Результат: <папка мода>/models/buildings/<здание>/<здание>.glb.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import math

import aot
import buildings as bd
from aot import V

TRAV, TRAV_DARK, MARBLE, PLASTER, PLASTER_DARK = "#e3d8bf", "#bfb398", "#f0ece2", "#b5523b", "#8e3a28"
OCHRE, TILE, TILE_DARK, BRICK = "#d8a860", "#b4553a", "#8a3e2a", "#a8604a"
STONE, STONE_DARK, WOOD, WOOD_DARK, PLANK = "#a49e92", "#7d776c", "#8a5a2e", "#4e3016", "#a5764a"
RED, GOLD, BRONZE, IRON, DARK, LEATHER = "#a3241e", "#d9a83a", "#b8873a", "#6a7076", "#2a1d14", "#8a6a48"
GREEN, GRAPE, HAY, AMPHORA = "#5f7f3a", "#5a2e5a", "#d6b86a", "#b8693a"
B, R = "building", "roof"


# ====================================================================== детали
def column(u, name, x, y, z0, z1, r=0.13, bone=B, color=MARBLE):
    """Колонна: квадратная плинта, база, ствол с утонением, капитель-абака."""
    u.rbox(f"{name}_plinth", (r * 2.8, r * 2.8, 0.08), (x, y, z0 + 0.04), color, bone, roundness=0.2)
    u.disc(f"{name}_base", (x, y, z0 + 0.12), (0, 0, 1), r * 1.3, 0.08, color, bone, sides=14)
    u.prism(f"{name}_shaft", r, z0 + 0.12, z1 - 0.12, 14, color, bone, aot.Matrix.Translation((x, y, 0)))
    u.disc(f"{name}_neck", (x, y, z1 - 0.2), (0, 0, 1), r * 1.08, 0.04, color, bone, sides=14)
    u.disc(f"{name}_echinus", (x, y, z1 - 0.12), (0, 0, 1), r * 1.25, 0.08, color, bone, sides=14)
    u.rbox(f"{name}_abacus", (r * 2.7, r * 2.7, 0.08), (x, y, z1 - 0.04), color, bone, roundness=0.2)


def tile_roof(u, name, center, w, l, h, bone, along="y", oh=0.25, color=TILE):
    """Двускатная черепичная крыша с коньком и рёбрами черепицы по скатам."""
    c = V(center)
    bd.gable(u, name, c, w, l, h, color, bone, oh=oh, along=along)
    run = (l if along == "y" else w) + 2 * oh
    half = (w if along == "y" else l) / 2 + oh
    u.rbox(f"{name}_ridge", (0.16, run + 0.05, 0.12) if along == "y" else (run + 0.05, 0.16, 0.12), c + V((0, 0, h + 0.03)),
           TILE_DARK, bone, roundness=0.5)
    n = max(3, int(run / 0.36))
    slope = math.hypot(half, h)
    for i in range(n):
        t = -run / 2 + (i + 0.5) * run / n
        for s in (1, -1):
            if along == "y":
                a, b = c + V((0, t, h + 0.02)), c + V((s * half, t, 0.0))
            else:
                a, b = c + V((t, 0, h + 0.02)), c + V((t, s * half, 0.0))
            off = V((s * h, 0, half)).normalized() * 0.03 if along == "y" else V((0, s * h, half)).normalized() * 0.03
            u.limb(f"{name}_rib{i}_{s}", a + off, b + off, 0.035, TILE_DARK, bone, overlap=0.0, u=6, v=4)
    return slope


def tile_hip(u, name, center, w, l, h, bone, oh=0.25):
    c = V(center)
    bd.hip(u, name, c, w, l, h, TILE, bone, oh=oh)
    x, y = w / 2 + oh, l / 2 + oh
    top = [c + V((0, 0, h))] if abs(w - l) < 1e-3 else (
        [c + V((0, -(l - w) / 2, h)), c + V((0, (l - w) / 2, h))] if l > w else [c + V((-(w - l) / 2, 0, h)), c + V(((w - l) / 2, 0, h))])
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):  # рёбра вальм
        t = min(top, key=lambda p: (p - (c + V((sx * x, sy * y, 0)))).length)
        u.limb(f"{name}_hiprib{i}", t + V((0, 0, 0.03)), c + V((sx * x, sy * y, 0.03)), 0.05, TILE_DARK, bone, overlap=0.0, u=6, v=4)


def vexillum(u, name, base, h, bone=B):
    """Римское знамя: древко с перекладиной, красное полотнище с золотой бахромой, наверху — венок."""
    b = V(base)
    u.limb(f"{name}_pole", b, b + V((0, 0, h)), 0.035, WOOD_DARK, bone, overlap=0.05, u=8, v=6)
    u.limb(f"{name}_bar", b + V((-0.32, 0, h - 0.15)), b + V((0.32, 0, h - 0.15)), 0.02, WOOD_DARK, bone, overlap=0.05, u=6, v=4)
    u.rbox(f"{name}_cloth", (0.60, 0.02, 0.70), b + V((0, -0.02, h - 0.53)), RED, bone, roundness=0.2, rough=0.9)
    u.rbox(f"{name}_stripe", (0.60, 0.025, 0.07), b + V((0, -0.025, h - 0.30)), GOLD, bone, roundness=0.3)
    u.rbox(f"{name}_fringe", (0.62, 0.025, 0.06), b + V((0, -0.025, h - 0.90)), GOLD, bone, roundness=0.3)
    u.ring(f"{name}_wreath", b + V((0, 0, h + 0.10)), 0.08, 0.02, GOLD, bone, segs=10)


def aquila(u, name, p, bone=B, s=1.0):
    """Золотой орёл с распахнутыми крыльями."""
    p = V(p)
    u.ellipsoid(f"{name}_body", (0.10 * s, 0.08 * s, 0.16 * s), p, GOLD, bone, rough=0.3)
    u.ellipsoid(f"{name}_head", (0.06 * s, 0.07 * s, 0.06 * s), p + V((0, -0.05, 0.18)) * s, GOLD, bone, rough=0.3)
    u.cone(f"{name}_beak", p + V((0, -0.10, 0.18)) * s, p + V((0, -0.17, 0.15)) * s, 0.025 * s, GOLD, bone, segs=5)
    for k, sx in enumerate((1, -1)):
        u.slab(f"{name}_wing{k}", [(0.0, 0.0), (sx * 0.38, 0.22), (sx * 0.34, 0.06), (sx * 0.20, -0.08)],
               0.03 * s, GOLD, bone, aot.Matrix.Translation(p + V((sx * 0.05, 0, 0.04)) * s) @ aot.rot_m((90, 0, 0)) @
               aot.Matrix.Scale(s, 4), rough=0.3)


def amphorae(u, name, pts, bone=B):
    for i, p in enumerate(pts):
        p = V(p)
        u.ellipsoid(f"{name}{i}", (0.14, 0.14, 0.22), p + V((0, 0, 0.24)), AMPHORA, bone)
        u.cone(f"{name}{i}_neck", p + V((0, 0, 0.40)), p + V((0, 0, 0.56)), 0.06, AMPHORA, bone, segs=8)
        u.cone(f"{name}{i}_toe", p + V((0, 0, 0.06)), p + V((0, 0, -0.02)), 0.05, AMPHORA, bone, segs=6)


def crenels(u, name, x0, x1, y, z, depth, n, bone=B, color=STONE):
    """Зубцы поверх стены вдоль X."""
    step = (x1 - x0) / n
    for i in range(n):
        if i % 2 == 0:
            u.rbox(f"{name}{i}", (step * 0.98, depth, 0.32), (x0 + step * (i + 0.5), y, z + 0.16), color, bone, roundness=0.15)


def ashlar(u, name, center, size, bone=B, color=STONE, joint=STONE_DARK, rows=None):
    """Стена из тёсаного камня: блок и тёмные горизонтальные швы на лицевой (-Y) и тыльной сторонах."""
    c, (sx, sy, sz) = V(center), size
    u.rbox(name, size, c, color, bone, roundness=0.08)
    rows = rows or max(2, int(sz / 0.4))
    for k in range(1, rows):
        z = c.z - sz / 2 + sz * k / rows
        for t in (1, -1):
            u.rbox(f"{name}_joint{k}_{t}", (sx * 0.98, 0.02, 0.03), (c.x, c.y + t * sy / 2, z), joint, bone, roundness=0.3)


def arch(u, name, center, span, thick, color, bone=B, voussoirs=9, depth=0.6):
    """Полуциркульная арка из клинчатых камней в плоскости XZ (центр — середина пролёта на уровне пят)."""
    c = V(center)
    r = span / 2
    for i in range(voussoirs):
        a = math.pi * (i + 0.5) / voussoirs
        p = c + V((math.cos(a) * (r + thick / 2), 0, math.sin(a) * (r + thick / 2)))
        u.rbox(f"{name}{i}", (thick, depth, math.pi * (r + thick / 2) / voussoirs * 0.96), p, color, bone,
               rot=(0, -math.degrees(a) + 90, 0), roundness=0.15)


# ====================================================================== здания
def great_hut():
    """Форум: подиум из травертина, храм-базилика с портиком из шести колонн, фронтон с золотым орлом."""
    b = bd.Building("great_hut", "romans", (8, 8), 6.6, fires=[(1.2, 0.5, 4.6), (-1.1, -0.4, 4.9), (0.0, 1.6, 5.3)],
                    roof=(0, 0.2, 3.9), rubble=(TRAV, TILE, MARBLE))
    u = b.u
    u.rbox("podium", (7.4, 7.4, 0.5), (0, 0, 0.25), TRAV, B, roundness=0.05)
    u.rbox("podium_top", (6.4, 6.6, 0.5), (0, 0.3, 0.75), TRAV, B, roundness=0.05)
    u.rbox("podium_cornice", (6.55, 6.75, 0.08), (0, 0.3, 1.02), TRAV_DARK, B, roundness=0.3)
    bd.stairs(u, "stair", (0, -3.7, 0.0), (0, 1, 0), 5, 3.0, 0.2, 0.18, MARBLE, B)
    u.rbox("cella", (4.6, 3.6, 2.6), (0, 1.1, 2.35), PLASTER, B, roundness=0.03)
    for i, x in enumerate((-2.3, 2.3)):  # пилястры по углам
        for k, y in enumerate((-0.7, 2.9)):
            u.rbox(f"pilaster{i}{k}", (0.3, 0.3, 2.6), (x, y, 2.35), MARBLE, B, roundness=0.1)
    u.rbox("doors", (1.2, 0.06, 1.9), (0, -0.72, 2.0), BRONZE, B, roundness=0.1, rough=0.4)
    for k in range(3):
        for j in range(2):
            u.ellipsoid(f"door_stud{k}{j}", (0.04, 0.02, 0.04), (-0.3 + 0.6 * j, -0.76, 1.5 + 0.5 * k), GOLD, B, u=6, v=4)
    for i, x in enumerate((-2.25, -1.35, -0.45, 0.45, 1.35, 2.25)):
        column(u, f"col_front{i}", x, -2.2, 1.06, 3.66, r=0.16)
    for i, y in enumerate((-1.3, -0.4)):
        for s in (1, -1):
            column(u, f"col_side{i}{s}", s * 2.25, y, 1.06, 3.66, r=0.16)
    u.rbox("architrave", (5.3, 3.2, 0.24), (0, -0.9, 3.78), MARBLE, B, roundness=0.05)
    u.rbox("frieze", (5.3, 5.5, 0.26), (0, 0.25, 4.03), MARBLE, B, roundness=0.05)
    u.rbox("frieze_band", (5.32, 0.03, 0.12), (0, -2.51, 4.03), RED, B, roundness=0.3)
    u.rbox("cornice", (5.6, 5.8, 0.1), (0, 0.25, 4.2), TRAV_DARK, R, roundness=0.3)
    tile_roof(u, "roof", (0, 0.25, 4.25), 5.6, 5.8, 1.35, R, along="y", oh=0.15)
    # фронтон: мраморный треугольник впереди, в тимпане — золотой венок
    u.slab("pediment", [(-2.85, 0.0), (2.85, 0.0), (0.0, 1.3)], 0.12, MARBLE, R,
           aot.Matrix.Translation((0, -2.55, 4.25)) @ aot.rot_m((90, 0, 0)))
    u.disc("tympanum_wreath", (0, -2.63, 4.65), (0, -1, 0), 0.30, 0.04, GOLD, R, sides=16, rough=0.3)
    u.disc("tympanum_inner", (0, -2.66, 4.65), (0, -1, 0), 0.20, 0.04, MARBLE, R, sides=16)
    aquila(u, "aquila", (0, -2.55, 5.75), bone=R, s=1.6)
    for s in (1, -1):  # акротерии и статуи у лестницы
        u.cone(f"acroterion{s}", V((s * 2.85, -2.55, 4.25)), V((s * 2.85, -2.55, 4.7)), 0.14, GOLD, R, segs=6)
        c = V((s * 2.4, -3.5, 0.0))
        u.rbox(f"statue_base{s}", (0.7, 0.7, 0.9), c + V((0, 0, 0.45)), MARBLE, B, roundness=0.1)
        u.cone(f"statue_body{s}", c + V((0, 0, 0.9)), c + V((0, 0, 1.95)), 0.24, MARBLE, B, segs=12)  # тога
        u.ellipsoid(f"statue_shoulders{s}", (0.2, 0.13, 0.1), c + V((0, 0, 1.72)), MARBLE, B)
        u.ellipsoid(f"statue_head{s}", (0.12, 0.12, 0.14), c + V((0, 0, 1.92)), MARBLE, B)
        u.limb(f"statue_arm{s}", c + V((s * 0.15, 0, 1.6)), c + V((s * 0.35, -0.2, 2.05)), 0.06, MARBLE, B, overlap=0.1)
        vexillum(u, f"vex{s}", (s * 3.3, -3.2, 0.0), 3.3)
    b.finish(closeup_center=(0, -1.5, 3.4), closeup_scale=4.4)


def house():
    """Инсула: первый этаж — лавка с аркой, второй — охристая штукатурка с окнами и деревянный балкон,
    черепичная вальмовая крыша."""
    b = bd.Building("house", "romans", (4, 4), 4.3, fires=[(0.4, 0.2, 3.6), (-0.5, -0.3, 3.4)], roof=(0, 0, 3.1),
                    rubble=(OCHRE, TILE, BRICK))
    u = b.u
    u.rbox("ground", (3.2, 3.0, 1.5), (0, 0, 0.75), BRICK, B, roundness=0.03)
    u.rbox("upper", (3.2, 3.0, 1.55), (0, 0, 2.3), OCHRE, B, roundness=0.03)
    u.rbox("floor_band", (3.26, 3.06, 0.1), (0, 0, 1.52), TRAV, B, roundness=0.2)
    u.rbox("shop_opening", (1.4, 0.06, 1.05), (-0.4, -1.51, 0.55), DARK, B, roundness=0.1)
    arch(u, "shop_arch", (-0.4, -1.52, 1.07), 1.4, 0.16, TRAV, voussoirs=7, depth=0.08)
    u.rbox("counter", (1.3, 0.3, 0.55), (-0.4, -1.62, 0.28), TRAV, B, roundness=0.1)
    amphorae(u, "shop_amph", [(-0.8, -1.65, 0.55), (-0.25, -1.65, 0.55)])
    u.rbox("door", (0.55, 0.06, 1.05), (1.0, -1.51, 0.55), WOOD_DARK, B, roundness=0.1)
    for i, x in enumerate((-1.0, 0.0, 1.0)):
        u.rbox(f"win{i}", (0.4, 0.06, 0.5), (x, -1.51, 2.45), DARK, B, roundness=0.15)
        u.rbox(f"shutter{i}", (0.2, 0.05, 0.5), (x + 0.32, -1.53, 2.45), GREEN, B, roundness=0.15)
    for s in (1, -1):
        u.rbox(f"side_win{s}", (0.06, 0.4, 0.5), (s * 1.61, 0.2, 2.45), DARK, B, roundness=0.15)
    u.rbox("balcony", (2.6, 0.5, 0.08), (0, -1.75, 1.65), PLANK, B, roundness=0.2)
    for i in range(9):
        u.limb(f"baluster{i}", V((-1.25 + i * 0.31, -1.97, 1.68)), V((-1.25 + i * 0.31, -1.97, 2.1)), 0.025, WOOD_DARK, B,
               overlap=0.05, u=6, v=4)
    u.rbox("balcony_rail", (2.6, 0.05, 0.05), (0, -1.97, 2.12), WOOD_DARK, B, roundness=0.3)
    for s in (1, -1):
        u.limb(f"balcony_strut{s}", V((s * 1.1, -1.5, 1.3)), V((s * 1.1, -1.9, 1.62)), 0.04, WOOD_DARK, B, overlap=0.05)
    u.rbox("eave", (3.4, 3.2, 0.1), (0, 0, 3.1), TRAV_DARK, R, roundness=0.3)
    tile_hip(u, "roof", (0, 0, 3.15), 3.2, 3.0, 1.0, R, oh=0.25)
    u.ellipsoid("plant_pot", (0.14, 0.14, 0.12), (0.9, -1.8, 1.8), AMPHORA, B)
    u.ellipsoid("plant", (0.2, 0.2, 0.2), (0.9, -1.8, 2.0), GREEN, B)
    b.finish()


def wood_iron_storehouse():
    """Склад дерева и железа: навес на каменных столбах с черепицей, штабеля брёвен и железные крицы."""
    b = bd.Building("wood_iron_storehouse", "romans", (4, 4), 3.0, fires=[(0.6, 0.0, 2.5), (-0.6, 0.2, 2.5)], roof=(0, 0, 2.0),
                    rubble=(STONE, TILE, WOOD_DARK))
    u = b.u
    u.rbox("floor", (3.3, 3.1, 0.14), (0, 0, 0.07), TRAV_DARK, B, roundness=0.1)
    ashlar(u, "back_wall", (0, 1.45, 1.05), (3.3, 0.2, 1.9))
    for s in (1, -1):
        for k, y in enumerate((-1.4, 0.0)):
            u.rbox(f"pier{s}{k}", (0.26, 0.26, 1.9), (s * 1.5, y, 1.05), STONE, B, roundness=0.1)
    u.rbox("beam_front", (3.3, 0.2, 0.18), (0, -1.4, 2.05), WOOD_DARK, B, roundness=0.2)
    tile_roof(u, "roof", (0, 0, 2.05), 3.3, 3.1, 0.85, R, along="x", oh=0.2)
    bd.log_pile(u, "logs", (-0.6, 0.3, 0.14), 1.6, rows=3, along="y", bone=B, r=0.13)
    for i in range(6):  # железные крицы — плоские бруски
        u.rbox(f"bloom{i}", (0.36, 0.16, 0.09), (0.75 + (i % 2) * 0.4, -0.3, 0.2 + (i // 2) * 0.1), IRON, B, roundness=0.3,
               rough=0.5)
    bd.crate(u, "crate0", (0.9, 0.7, 0.14), s=0.5)
    u.limb("axe_handle", V((1.35, -1.0, 0.14)), V((1.2, -1.15, 0.8)), 0.025, WOOD, B, overlap=0.05)
    u.rbox("axe_head", (0.16, 0.03, 0.10), (1.18, -1.17, 0.8), IRON, B, roundness=0.3)
    b.finish()


def stone_storehouse():
    """Каменный склад: двор с низкими стенами, тёсаные блоки, колонна-заготовка и подъёмный журавль."""
    b = bd.Building("stone_storehouse", "romans", (4, 4), 3.4, fires=[(0.4, 0.2, 1.6)], roof=(0, 0.9, 1.6),
                    rubble=(STONE, TRAV, WOOD_DARK))
    u = b.u
    u.rbox("yard", (3.4, 3.4, 0.1), (0, 0, 0.05), TRAV_DARK, B, roundness=0.1)
    ashlar(u, "wall_back", (0, 1.6, 0.6), (3.4, 0.22, 1.0), rows=2)
    for s in (1, -1):
        ashlar(u, f"wall_side{s}", (s * 1.6, 0.4, 0.6), (0.22, 2.6, 1.0), rows=2)
    for i, (x, y, z) in enumerate(((-0.8, 0.8, 0.1), (-0.15, 0.8, 0.1), (0.5, 0.8, 0.1), (-0.5, 0.8, 0.5), (0.15, 0.8, 0.5),
                                   (-0.9, -0.2, 0.1), (-0.3, -0.25, 0.1))):
        u.rbox(f"block{i}", (0.6, 0.55, 0.4), (x, y, z + 0.2), TRAV if i % 2 else MARBLE, B, roundness=0.08)
    u.limb("drum0", V((0.7, -0.5, 0.25)), V((1.3, -0.5, 0.25)), 0.22, MARBLE, B, overlap=0.0, u=14, v=4)
    u.limb("drum1", V((0.6, -1.1, 0.25)), V((1.2, -1.1, 0.25)), 0.22, MARBLE, B, overlap=0.0, u=14, v=4)
    # журавль: А-стойка, стрела, блок и подвешенный камень
    u.rbox("shed_roof_beam", (3.4, 0.16, 0.14), (0, 0.9, 1.55), WOOD_DARK, R, roundness=0.2)
    for s in (1, -1):
        u.limb(f"crane_leg{s}", V((s * 0.45, -0.8, 0.1)), V((0, -0.6, 3.2)), 0.06, WOOD_DARK, B, overlap=0.05)
    u.limb("crane_boom", V((0, -0.6, 3.2)), V((-1.1, -1.3, 2.6)), 0.05, WOOD, B, overlap=0.05)
    u.limb("crane_rope", V((-1.1, -1.3, 2.6)), V((-1.1, -1.3, 1.1)), 0.015, "#d8c8a0", B, overlap=0.0, u=6, v=4)
    u.rbox("hanging_block", (0.45, 0.4, 0.35), (-1.1, -1.3, 0.92), TRAV, B, roundness=0.08)
    u.disc("treadwheel", (0.55, -0.6, 1.0), (1, 0, 0), 0.75, 0.12, WOOD, B, sides=18)
    u.disc("treadwheel_hub", (0.62, -0.6, 1.0), (1, 0, 0), 0.12, 0.12, WOOD_DARK, B, sides=10)
    b.finish(closeup_center=(0, -0.4, 1.4))


def barn():
    """Хорреум: зернохранилище на каменных опорах, толстые стены с контрфорсами, амфоры и мешки у входа."""
    b = bd.Building("barn", "romans", (4, 4), 3.6, fires=[(0.3, 0.2, 3.1), (-0.5, 0.0, 2.8)], roof=(0, 0.2, 2.5),
                    rubble=(TRAV, TILE, BRICK))
    u = b.u
    for s in (1, -1):
        for k in range(3):
            u.rbox(f"pillar{s}{k}", (0.26, 0.26, 0.5), (s * 1.2, -0.8 + k * 1.0, 0.25), STONE, B, roundness=0.1)
    u.rbox("raised_floor", (2.9, 2.8, 0.14), (0, 0.2, 0.55), TRAV_DARK, B, roundness=0.1)
    u.rbox("walls", (2.7, 2.6, 1.9), (0, 0.2, 1.57), BRICK, B, roundness=0.03)
    for s in (1, -1):
        for k in range(3):
            u.rbox(f"buttress{s}{k}", (0.2, 0.22, 1.7), (s * 1.44, -0.7 + k * 0.9, 1.47), TRAV, B, roundness=0.1)
    u.rbox("door", (0.7, 0.06, 1.2), (0, -1.11, 1.22), WOOD_DARK, B, roundness=0.1)
    arch(u, "door_arch", (0, -1.12, 1.82), 0.7, 0.14, TRAV, voussoirs=5, depth=0.06)
    bd.stairs(u, "steps", (0, -1.9, 0.0), (0, 1, 0), 3, 1.0, 0.2, 0.25, TRAV, B)
    for i, x in enumerate((-0.9, 0.9)):
        u.rbox(f"vent{i}", (0.25, 0.06, 0.12), (x, -1.11, 2.25), DARK, B, roundness=0.2)
    tile_roof(u, "roof", (0, 0.2, 2.52), 2.7, 2.6, 0.9, R, along="x", oh=0.25)
    amphorae(u, "amph", [(-1.35, -1.6, 0.0), (-1.0, -1.75, 0.0), (1.25, -1.65, 0.0)])
    for k in range(3):
        bd.sack(u, f"grain{k}", (0.65 + 0.3 * k - 0.3, -1.95 + 0.05 * k, 0.0), color="#d8c48a")
    b.finish()


def longhouse():
    """Каструм: квадратный лагерь — каменные стены с зубцами, угловые башенки, арка ворот, внутри — палатки
    легионеров и орёл легиона."""
    b = bd.Building("longhouse", "romans", (6, 6), 4.0, fires=[(0.8, 0.8, 1.4), (-1.0, 0.6, 1.4), (1.9, -1.9, 3.1)],
                    roof=(0, 0, 1.6), rubble=(STONE, LEATHER, WOOD_DARK))
    u = b.u
    W, H = 5.4, 1.6
    u.rbox("ground", (W, W, 0.08), (0, 0, 0.04), "#9a8a68", B, roundness=0.1)
    for s in (1, -1):
        ashlar(u, f"wall_side{s}", (s * W / 2, 0, H / 2), (0.3, W, H), rows=3)
    ashlar(u, "wall_back", (0, W / 2, H / 2), (W, 0.3, H), rows=3)
    for s in (1, -1):  # передняя стена — по сторонам ворот
        ashlar(u, f"wall_front{s}", (s * 1.75, -W / 2, H / 2), (1.9, 0.3, H), rows=3)
        crenels(u, f"cren_front{s}", min(s * 0.8, s * 2.7), max(s * 0.8, s * 2.7), -W / 2, H, 0.32, 5)
    crenels(u, "cren_back", -2.7, 2.7, W / 2, H, 0.32, 13)
    for s in (1, -1):  # зубцы по бокам
        for i in range(6):
            if i % 2 == 0:
                u.rbox(f"cren_side{s}{i}", (0.32, 0.4, 0.32), (s * W / 2, -2.4 + i * 0.9 + 0.2, H + 0.16), STONE, B, roundness=0.15)
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):  # угловые башенки
        p = V((sx * W / 2, sy * W / 2, 0))
        ashlar(u, f"corner_tower{i}", p + V((0, 0, 1.15)), (0.8, 0.8, 2.3), rows=4)
        for k, (dx, dy) in enumerate(((-0.28, -0.28), (0.28, -0.28), (-0.28, 0.28), (0.28, 0.28))):
            u.rbox(f"ct_merlon{i}{k}", (0.22, 0.22, 0.3), p + V((dx, dy, 2.45)), STONE, B, roundness=0.15)
    # ворота: арка и надвратная галерея
    for s in (1, -1):
        u.rbox(f"gate_pier{s}", (0.4, 0.5, 2.2), (s * 0.85, -W / 2, 1.1), TRAV, B, roundness=0.08)
    arch(u, "gate_arch", (0, -W / 2, 1.5), 1.3, 0.22, TRAV, voussoirs=9, depth=0.5)
    u.rbox("gate_attic", (2.1, 0.5, 0.45), (0, -W / 2, 2.45), TRAV, B, roundness=0.08)
    u.rbox("gate_plaque", (1.1, 0.04, 0.26), (0, -W / 2 - 0.26, 2.45), MARBLE, B, roundness=0.2)
    for k in range(3):
        u.rbox(f"plaque_letters{k}", (0.22, 0.02, 0.08), (-0.32 + 0.32 * k, -W / 2 - 0.29, 2.45), RED, B, roundness=0.3)
    # палатки (контубернии): кожаные двускатные
    for i, (x, y) in enumerate(((-1.2, 1.2), (1.2, 1.2), (-1.2, -0.3), (1.2, -0.3))):
        bd.gable(u, f"tent{i}", (x, y, 0.08), 1.3, 1.0, 1.0, LEATHER, R, oh=0.05, along="y")
        u.rbox(f"tent_door{i}", (0.3, 0.02, 0.5), (x, y - 0.56, 0.35), "#5a4430", R, roundness=0.3)
    # орёл легиона в центре и вексиллумы
    u.limb("aquila_pole", V((0, 0.3, 0.08)), V((0, 0.3, 2.6)), 0.04, WOOD_DARK, B, overlap=0.05)
    aquila(u, "aquila", (0, 0.3, 2.75), s=1.2)
    for s in (1, -1):
        vexillum(u, f"vex{s}", (s * 0.75, -W / 2 - 0.4, 0.0), 3.4)
    b.finish(closeup_center=(0, -2.0, 1.6), closeup_scale=3.8)


def stable():
    """Конюшня: каменное здание с черепицей, открытые стойла с сеном, поилка и загон."""
    b = bd.Building("stable", "romans", (6, 6), 3.6, fires=[(0.5, 0.8, 2.9), (-1.2, 0.8, 2.9)], roof=(0, 0.9, 2.0),
                    rubble=(TRAV, TILE, WOOD_DARK))
    u = b.u
    u.rbox("floor", (5.2, 2.8, 0.12), (0, 0.9, 0.06), TRAV_DARK, B, roundness=0.1)
    ashlar(u, "back_wall", (0, 2.2, 1.05), (5.2, 0.25, 1.9))
    for s in (1, -1):
        ashlar(u, f"end_wall{s}", (s * 2.5, 0.9, 1.05), (0.25, 2.8, 1.9))
    for i, x in enumerate((-1.25, 0.0, 1.25)):  # перегородки стойл
        u.rbox(f"stall{i}", (0.1, 2.2, 1.1), (x, 1.0, 0.65), WOOD, B, roundness=0.2)
    for i, x in enumerate((-2.5, -1.25, 0.0, 1.25, 2.5)):
        column(u, f"col{i}", x, -0.45, 0.12, 1.98, r=0.12, color=TRAV)
    u.rbox("lintel", (5.4, 0.3, 0.2), (0, -0.45, 2.05), TRAV, B, roundness=0.1)
    tile_roof(u, "roof", (0, 0.9, 2.12), 5.3, 3.0, 1.0, R, along="x", oh=0.2)
    for i, x in enumerate((-1.9, -0.6, 0.6, 1.9)):  # сено в яслях
        u.ellipsoid(f"hay{i}", (0.4, 0.3, 0.22), (x, 1.75, 0.3), HAY, B, rough=0.95)
    u.rbox("trough", (1.6, 0.4, 0.35), (-1.2, -1.2, 0.18), TRAV, B, roundness=0.15)
    u.rbox("trough_water", (1.5, 0.3, 0.02), (-1.2, -1.2, 0.34), "#4a7f98", B, roundness=0.2)
    pts = [(-2.8, -1.0), (-2.8, -2.8), (2.8, -2.8), (2.8, -1.0)]
    bd.fence(u, "paddock", pts, 0.9, WOOD_DARK, B)
    for k in range(3):
        u.ellipsoid(f"hay_bale{k}", (0.3, 0.22, 0.2), (1.2 + 0.5 * (k % 2), -1.7 + 0.1 * k, 0.2 + 0.3 * (k // 2)), HAY, B, rough=0.95)
    vexillum(u, "vex", (2.4, -0.9, 0.0), 3.2)
    b.finish(closeup_center=(0, -0.5, 1.4), closeup_scale=3.6)


def siege_workshop():
    """Мастерская фабров: открытый навес на столбах, недостроенная рама онагра, колёса, брёвна, инструменты."""
    b = bd.Building("siege_workshop", "romans", (6, 6), 3.8, fires=[(0.4, -0.5, 3.0), (-0.6, 0.8, 3.0)], roof=(0, 0.2, 2.4),
                    rubble=(WOOD, TILE, STONE))
    u = b.u
    u.rbox("floor", (5.4, 5.0, 0.1), (0, 0.2, 0.05), "#9a8a68", B, roundness=0.1)
    ashlar(u, "back_wall", (0, 2.6, 1.2), (5.4, 0.25, 2.2))
    for s in (1, -1):
        for k, y in enumerate((-2.0, 0.3)):
            u.rbox(f"pier{s}{k}", (0.3, 0.3, 2.3), (s * 2.55, y, 1.2), STONE, B, roundness=0.1)
    u.rbox("beam_front", (5.4, 0.22, 0.2), (0, -2.0, 2.4), WOOD_DARK, B, roundness=0.2)
    tile_roof(u, "roof", (0, 0.2, 2.45), 5.4, 5.0, 1.2, R, along="x", oh=0.2)
    # рама онагра на козлах
    for s in (1, -1):
        u.rbox(f"frame_beam{s}", (0.18, 2.4, 0.22), (s * 0.5, 0.0, 0.55), WOOD, B, roundness=0.2)
        for k, y in enumerate((-0.9, 0.9)):
            u.limb(f"trestle{s}{k}", V((s * 0.5, y, 0.1)), V((s * 0.5, y, 0.44)), 0.06, WOOD_DARK, B, overlap=0.05)
    u.rbox("frame_cross", (1.2, 0.18, 0.18), (0, -0.7, 0.62), WOOD_DARK, B, roundness=0.2)
    u.prism("skein", 0.12, -0.55, 0.55, 12, "#c9b48a", B, aot.Matrix.Translation((0, -0.7, 0.85)) @ aot.rot_m((0, 90, 0)))
    u.limb("loose_arm", V((0.2, -0.6, 0.9)), V((0.4, 0.9, 1.3)), 0.07, WOOD, B, overlap=0.05)
    for i, (x, y) in enumerate(((-2.1, -0.9), (-2.1, -0.2))):  # прислонённые колёса
        u.disc(f"wheel{i}", (x, y, 0.42), (1, 0, 0.2), 0.4, 0.1, WOOD_DARK, B, sides=16)
        u.disc(f"wheel_rim{i}", (x - 0.01, y, 0.42), (1, 0, 0.2), 0.42, 0.06, IRON, B, sides=16, rough=0.5)
    bd.log_pile(u, "logs", (1.6, 1.2, 0.1), 1.8, rows=3, along="y", bone=B, r=0.13)
    u.rbox("workbench", (1.2, 0.5, 0.08), (-1.2, 1.8, 0.8), PLANK, B, roundness=0.2)
    for s in (1, -1):
        u.limb(f"bench_leg{s}", V((-1.2 + s * 0.5, 1.8, 0.1)), V((-1.2 + s * 0.5, 1.8, 0.78)), 0.04, WOOD_DARK, B, overlap=0.05)
    u.rbox("saw", (0.6, 0.02, 0.12), (-1.2, 1.7, 0.9), IRON, B, roundness=0.3)
    u.limb("mallet", V((-0.9, 1.9, 0.86)), V((-0.6, 1.9, 0.86)), 0.02, WOOD, B, overlap=0.05)
    u.rbox("mallet_head", (0.1, 0.14, 0.12), (-0.6, 1.9, 0.88), WOOD_DARK, B, roundness=0.3)
    vexillum(u, "vex", (2.6, -2.4, 0.0), 3.4)
    b.finish(closeup_center=(0, -0.5, 1.2), closeup_scale=3.6)


def wall():
    """Участок стены: тёсаный камень, зубцы, выступающий цоколь."""
    b = bd.Building("wall", "romans", (2, 1), 3.0, fires=[(0.0, 0.0, 2.3)], rubble=(STONE, STONE_DARK, TRAV))
    u = b.u
    u.rbox("plinth", (2.0, 1.0, 0.3), (0, 0, 0.15), STONE_DARK, B, roundness=0.1)
    ashlar(u, "body", (0, 0, 1.35), (2.0, 0.8, 2.1), rows=5)
    u.rbox("walkway", (2.02, 0.84, 0.08), (0, 0, 2.43), TRAV, B, roundness=0.2)
    for k, y in enumerate((-0.32, 0.32)):
        crenels(u, f"cren{k}", -1.0, 1.0, y, 2.47, 0.16, 5)
    b.finish()


def wall_post():
    """Столб стены (стык и угол участков): квадратный каменный пилон с карнизом и зубцами."""
    b = bd.Building("wall_post", "romans", (1.4, 1.4), 3.4, fires=[(0.0, 0.0, 2.9)], rubble=(STONE, STONE_DARK, TRAV))
    u = b.u
    u.rbox("plinth", (1.4, 1.4, 0.35), (0, 0, 0.175), STONE_DARK, B, roundness=0.1)
    ashlar(u, "body", (0, 0, 1.45), (1.15, 1.15, 2.3), rows=6)
    u.rbox("cornice", (1.3, 1.3, 0.12), (0, 0, 2.66), TRAV, B, roundness=0.2)
    for k, (dx, dy) in enumerate(((-0.4, -0.4), (0.4, -0.4), (-0.4, 0.4), (0.4, 0.4))):
        u.rbox(f"merlon{k}", (0.32, 0.32, 0.4), (dx, dy, 2.92), STONE, B, roundness=0.15)
    u.disc("shield", (0, -0.59, 1.8), (0, -1, 0), 0.28, 0.04, RED, B, sides=18)
    u.disc("shield_rim", (0, -0.585, 1.8), (0, -1, 0), 0.31, 0.03, GOLD, B, sides=18)
    b.finish()


def gate():
    """Ворота: каменная арка с пилонами, аттик с надписью, распахнутые внутрь створки с бронзовыми гвоздями."""
    b = bd.Building("gate", "romans", (2, 1), 4.0, fires=[(0.8, 0.0, 3.4)], rubble=(STONE, TRAV, WOOD_DARK))
    u = b.u
    for s in (1, -1):
        x = s * 0.82
        u.rbox(f"footing{s}", (0.56, 1.0, 0.3), (x, 0, 0.15), STONE_DARK, B, roundness=0.1)
        ashlar(u, f"pier{s}", (x, 0, 1.3), (0.44, 0.9, 2.0), rows=5, color=TRAV, joint=TRAV_DARK)
        hinge = V((s * 0.58, 0.2, 0))
        leaf = aot.Matrix.Translation(hinge) @ aot.rot_m((0, 0, s * 70)) @ aot.Matrix.Translation((-s * 0.29, 0, 0))
        u.rbox(f"leaf{s}", (0.58, 0.08, 2.1), (0, 0, 1.1), WOOD_DARK, B, roundness=0.2, matrix=leaf)
        for k, z in enumerate((0.4, 1.1, 1.8)):
            u.rbox(f"leaf_band{s}{k}", (0.6, 0.1, 0.06), (0, 0, z), BRONZE, B, roundness=0.4, matrix=leaf, rough=0.4)
    arch(u, "arch", (0, 0, 2.3), 1.2, 0.22, TRAV, voussoirs=9, depth=0.9)
    u.rbox("keystone", (0.2, 0.95, 0.3), (0, 0, 3.0), MARBLE, B, roundness=0.1)
    for s in (1, -1):
        u.rbox(f"spandrel{s}", (0.45, 0.9, 1.0), (s * 0.82, 0, 2.8), TRAV, B, roundness=0.08)
    u.rbox("attic", (2.1, 0.95, 0.55), (0, 0, 3.45), TRAV, B, roundness=0.08)
    u.rbox("attic_plaque", (1.2, 0.04, 0.3), (0, -0.49, 3.45), MARBLE, B, roundness=0.2)
    for k in range(4):
        u.rbox(f"letters{k}", (0.2, 0.02, 0.08), (-0.39 + 0.26 * k, -0.52, 3.45), RED, B, roundness=0.3)
    for k, y in enumerate((-0.38, 0.38)):
        crenels(u, f"cren{k}", -1.05, 1.05, y, 3.72, 0.16, 5)
    b.finish(closeup_center=(0, 0, 2.2), closeup_scale=3.2)


def tower():
    """Сторожевая башня: квадратная каменная, арочные окна, зубчатая площадка под черепичной шатровой крышей,
    красное знамя."""
    b = bd.Building("tower", "romans", (4, 4), 7.2, fires=[(0.4, 0.2, 6.0), (0.0, 0.0, 4.8)], roof=(0, 0, 5.2),
                    rubble=(STONE, TILE, TRAV))
    u = b.u
    u.rbox("plinth", (2.8, 2.8, 0.4), (0, 0, 0.2), STONE_DARK, B, roundness=0.1)
    ashlar(u, "shaft", (0, 0, 2.6), (2.4, 2.4, 4.4), rows=10)
    for k, z in enumerate((1.6, 3.4)):
        u.rbox(f"band{k}", (2.46, 2.46, 0.1), (0, 0, z + 0.9), TRAV, B, roundness=0.2)
    u.rbox("door", (0.7, 0.06, 1.2), (0, -1.21, 0.95), WOOD_DARK, B, roundness=0.1)
    arch(u, "door_arch", (0, -1.22, 1.55), 0.7, 0.14, TRAV, voussoirs=5, depth=0.06)
    for i, (n, p) in enumerate((((0, -1), (0, -1.21, 3.4)), ((1, 0), (1.21, 0, 3.4)), ((-1, 0), (-1.21, 0, 3.4)), ((0, 1), (0, 1.21, 3.4)))):
        sz = (0.36, 0.06, 0.6) if n[1] else (0.06, 0.36, 0.6)
        u.rbox(f"window{i}", sz, p, DARK, B, roundness=0.2)
    u.rbox("parapet_floor", (2.9, 2.9, 0.15), (0, 0, 4.85), TRAV, B, roundness=0.2)
    for i in range(7):
        if i % 2 == 0:
            for t in (1, -1):
                u.rbox(f"merlon_x{i}{t}", (0.36, 0.2, 0.5), (-1.3 + i * 0.433, t * 1.35, 5.17), STONE, B, roundness=0.15)
                u.rbox(f"merlon_y{i}{t}", (0.2, 0.36, 0.5), (t * 1.35, -1.3 + i * 0.433, 5.17), STONE, B, roundness=0.15)
    bd.posts(u, "roof_post", [(s * 1.1, t * 1.1) for s in (1, -1) for t in (1, -1)], 4.9, 5.75, 0.08, WOOD_DARK, R)
    tile_hip(u, "roof", (0, 0, 5.75), 2.4, 2.4, 1.2, R, oh=0.25)
    u.limb("flag_pole", V((0, 0, 6.9)), V((0, 0, 7.8)), 0.03, WOOD_DARK, R, overlap=0.05)
    u.slab("flag", [(0.0, 0.0), (0.7, 0.05), (0.62, 0.42), (0.0, 0.45)], 0.02, RED, R,
           aot.Matrix.Translation((0, 0, 7.3)) @ aot.rot_m((90, 0, 0)), rough=0.9)
    b.finish(closeup_center=(0, 0, 5.2), closeup_scale=3.6)


def port():
    """Порт: каменный мол с причальными тумбами, маяк-фарос, журавль, амфоры, пришвартованная лодка."""
    b = bd.Building("port", "romans", (6, 6), 4.6, fires=[(0.6, 2.0, 3.6), (1.0, -0.6, 0.9)], water=True,
                    rubble=(TRAV, STONE, TILE))
    u = b.u
    u.rbox("mole", (2.0, 5.8, 0.9), (0.6, 0, 0.05), TRAV, B, roundness=0.05)
    for k in range(1, 4):
        for t in (1, -1):
            u.rbox(f"mole_joint{k}{t}", (0.02, 5.7, 0.03), (0.6 + t * 1.0, 0, -0.3 + 0.2 * k), TRAV_DARK, B, roundness=0.3)
    for i, y in enumerate((-2.2, -0.8, 0.6)):
        u.limb(f"bollard{i}", V((-0.3, y, 0.5)), V((-0.3, y, 0.8)), 0.09, STONE_DARK, B, overlap=0.1)
        u.ellipsoid(f"bollard_cap{i}", (0.12, 0.12, 0.06), (-0.3, y, 0.8), STONE_DARK, B)
    # маяк-фарос на конце мола
    ashlar(u, "pharos_base", (0.6, 2.2, 1.3), (1.4, 1.4, 1.6), rows=4)
    ashlar(u, "pharos_mid", (0.6, 2.2, 2.65), (1.0, 1.0, 1.1), rows=3)
    u.limb("pharos_top", V((0.6, 2.2, 3.2)), V((0.6, 2.2, 3.7)), 0.38, TRAV, B, overlap=0.05, u=12, v=4)
    u.ellipsoid("pharos_fire", (0.28, 0.28, 0.2), (0.6, 2.2, 3.85), "#f0a030", B, rough=0.4)
    u.cone("pharos_cap", V((0.6, 2.2, 4.0)), V((0.6, 2.2, 4.55)), 0.42, TILE, B, segs=12)
    # журавль и груз
    u.limb("crane_post", V((1.3, -1.9, 0.5)), V((1.3, -1.9, 2.6)), 0.08, WOOD_DARK, B, overlap=0.05)
    u.limb("crane_boom", V((1.3, -1.9, 2.5)), V((2.1, -1.9, 2.7)), 0.06, WOOD_DARK, B, overlap=0.1)
    u.limb("crane_rope", V((2.1, -1.9, 2.7)), V((2.1, -1.9, 1.3)), 0.012, "#d8c8a0", B, overlap=0.0, u=6, v=4)
    bd.crate(u, "crane_load", (2.1, -1.9, 0.9), s=0.4)
    amphorae(u, "amph", [(1.1, 0.5, 0.5), (1.35, 0.85, 0.5), (0.85, 0.85, 0.5), (1.1, 1.2, 0.5)])
    for k in range(2):
        bd.sack(u, f"sack{k}", (0.2 + 0.35 * k, -0.9, 0.5), color="#d8c48a")
    u.hull("boat", 2.6, 0.8, 0.18, -0.2, "#3d5f86", B, inner_color=PLANK, sheer=0.25, strake_color="#e6dcc4", strakes=(0.3,),
           offset=(-1.0, -0.6, 0.0))
    b.finish()


def farm():
    """Латифундия: виноградник на шпалерах, полоса пшеницы, оливковое дерево и сарай под черепицей."""
    b = bd.Building("farm", "romans", (6, 6), 2.2, fires=[(-1.0, -1.0, 0.3), (1.2, 0.4, 0.3), (-2.2, 2.2, 1.5)],
                    rubble=("#6a5038", HAY, TILE))
    u = b.u
    u.rbox("soil", (5.4, 5.4, 0.12), (0, 0, 0.06), "#6a5038", B, roundness=0.1)
    for r_ in range(3):  # виноградник
        y = -2.1 + r_ * 0.9
        for k in range(5):
            x = -2.0 + k * 0.85
            u.limb(f"vine_post{r_}{k}", V((x, y, 0.1)), V((x, y, 1.1)), 0.035, WOOD_DARK, B, overlap=0.05, u=6, v=4)
        u.limb(f"vine_wire{r_}", V((-2.0, y, 1.0)), V((1.4, y, 1.0)), 0.01, WOOD_DARK, B, overlap=0.0, u=6, v=4)
        for k in range(8):
            x = -1.9 + k * 0.44
            u.ellipsoid(f"vine_leaf{r_}{k}", (0.24, 0.16, 0.2), (x, y, 0.92), GREEN, B, rough=0.9)
            if k % 2 == 0:
                u.ellipsoid(f"grape{r_}{k}", (0.06, 0.06, 0.09), (x + 0.1, y - 0.12, 0.74), GRAPE, B, u=8, v=6)
    for r_ in range(3):  # пшеница
        y = 0.7 + r_ * 0.5
        u.rbox(f"furrow{r_}", (3.6, 0.36, 0.08), (-0.6, y, 0.14), "#7a5a40", B, roundness=0.5)
        for k in range(7):
            x = -2.2 + k * 0.55
            u.cone(f"wheat{r_}_{k}", (x, y, 0.16), (x, y, 0.62), 0.1, HAY, B, segs=5)
    # олива
    u.limb("olive_trunk", V((2.1, -0.4, 0.1)), V((2.0, -0.3, 1.2)), 0.1, "#6a5a48", B, overlap=0.1)
    for k, (dx, dy, dz) in enumerate(((0, 0, 1.55), (0.3, 0.15, 1.35), (-0.3, -0.1, 1.4), (0.05, -0.3, 1.3))):
        u.ellipsoid(f"olive_leaves{k}", (0.42, 0.42, 0.3), (2.0 + dx, -0.3 + dy, dz), "#7f9466", B, rough=0.9)
    # сарай-вилла
    u.rbox("shed", (1.4, 1.1, 1.0), (1.9, 2.0, 0.5), OCHRE, B, roundness=0.05)
    u.rbox("shed_door", (0.4, 0.04, 0.7), (1.9, 1.43, 0.4), WOOD_DARK, B, roundness=0.2)
    tile_roof(u, "shed_roof", (1.9, 2.0, 1.0), 1.4, 1.1, 0.55, B, along="x", oh=0.15)
    amphorae(u, "amph", [(1.0, 2.4, 0.12), (1.0, 1.9, 0.12)])
    pts = [(-2.7, -2.7), (2.7, -2.7), (2.7, 1.3)]
    bd.fence(u, "fence", pts, 0.7, WOOD_DARK, B)
    b.finish(closeup_center=(0, 0, 0.7), closeup_scale=4.0)


BUILDINGS = {f.__name__: f for f in (great_hut, house, wood_iron_storehouse, stone_storehouse, barn, longhouse, stable,
                                    siege_workshop, wall, wall_post, gate, tower, port, farm)}
only = [s.strip() for s in os.environ.get("AOT_ONLY", "").split(",") if s.strip()]
for name, fn in BUILDINGS.items():
    if only and name not in only:
        continue
    fn()
    print("built:", name)
