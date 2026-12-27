"""The OVELLE range. Each function builds one product on the studio floor.

Usage: python products.py [--w 1000] [--samples 160] [--out DIR] [slug ...]
"""
import argparse
import math
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector

from lib import *

BACK = {
    "fragrance": "#b3a08c",
    "tableware": "#d3c9ba",
    "vases": "#c4b19d",
    "cushions": "#cdc3b4",
    "throws": "#bdb3a2",
    "gifts": "#aaa391",
}
P = {}


def product(slug, cat, elev=12, azim=0, margin=1.32, back=None, key=1.0):
    def wrap(fn):
        P[slug] = dict(fn=fn, cat=cat, elev=elev, azim=azim, margin=margin, back=back, key=key)
        return fn

    return wrap


def wick(x, y, z, h=0.16, lit=False):
    tube("wick", [(x, y, z - 0.05), (x + 0.01, y, z + h * 0.6), (x + 0.04, y, z + h)], 0.018, matte("#2a211b", 0.9), res=3)
    if lit:
        solid("flame", [(0.0, 0), (0.05, 0.05), (0.062, 0.13), (0.03, 0.27), (0.004, 0.4)], flame(), seg=24, loc=(x + 0.03, y, z + h * 0.7))


# ---------------------------------------------------------------- fragrance


@product("umber-candle", "fragrance", elev=16)
def umber_candle():
    vessel("cup", [(0.02, 0, 1), (0.34, 0, 0), (0.42, 0.06), (0.46, 0.4), (0.46, 0.98)], stoneware("#6f4f3a", "#2b1d14", 0.6), t=0.05, wobble=0.012)
    solid("wax", [(0.0, 0.2, 1), (0.408, 0.2, 1), (0.408, 0.78), (0.4, 0.765), (0.2, 0.75), (0.02, 0.75)], wax("#e6d6bd"))
    wick(0, 0, 0.75, lit=True)
    solid("lid", [(0.02, 0, 1), (0.44, 0, 0), (0.475, 0.03), (0.475, 0.07), (0.44, 0.1), (0.1, 0.1)], wood("#9a7450", "#5f4229"), loc=(0.72, -0.42, 0))


@product("fig-shade-candle", "fragrance", elev=20, margin=1.6)
def fig_candle():
    vessel("glass", [(0.02, 0, 1), (0.36, 0), (0.43, 0.05), (0.45, 0.4), (0.45, 1.12)], glass("#d9cfb8"), t=0.04, floor=0.1)
    solid("wax", [(0.0, 0.13, 1), (0.4, 0.13, 1), (0.4, 0.72), (0.2, 0.7), (0.02, 0.7)], wax("#d9c9a8"))
    wick(0, 0, 0.7, lit=True)


@product("cedar-bowl-candle", "fragrance", elev=24)
def cedar_bowl():
    vessel("bowl", [(0.02, 0, 1), (0.42, 0), (0.55, 0.05), (0.92, 0.3), (1.05, 0.62)], stoneware("#b7a48a", "#5a4634", 0.62), t=0.075, wobble=0.02, seed=4)
    solid("wax", [(0.0, 0.25, 1), (0.8, 0.28, 1), (0.945, 0.48), (0.9, 0.465), (0.3, 0.46), (0.02, 0.46)], wax("#e9dcc6"))
    for a in (0.4, 2.5, 4.6):
        wick(0.42 * math.cos(a), 0.42 * math.sin(a), 0.46, lit=True)


@product("pillar-trio", "fragrance", elev=12)
def pillars():
    for x, y, r, h, c in ((-0.55, 0.12, 0.33, 1.75, "#d8c4a4"), (0.2, 0.3, 0.33, 1.2, "#a98a6b"), (0.02, -0.52, 0.33, 0.72, "#8a6a4f")):
        solid("p", [(0.02, 0, 1), (r - 0.03, 0), (r, 0.03), (r, h / 2), (r, h - 0.04), (r - 0.05, h), (0.1, h - 0.03), (0.02, h - 0.035)], wax(c), loc=(x, y, 0), wobble=0.01, seed=x * 5)
        wick(x, y, h - 0.03)


@product("amber-diffuser", "fragrance", elev=9)
def diffuser():
    vessel("bottle", [(0.02, 0, 1), (0.4, 0), (0.47, 0.06), (0.47, 0.5), (0.45, 0.78), (0.3, 0.92), (0.17, 0.98), (0.155, 1.05), (0.155, 1.2)], glass("#cf9a63"), t=0.045, floor=0.1)
    solid("oil", [(0.0, 0.11, 1), (0.41, 0.11, 1), (0.424, 0.5, 1), (0.02, 0.5, 1)], liquid("#c98b45"))
    vessel("collar", [(0.165, 1.03), (0.18, 1.04), (0.18, 1.18), (0.17, 1.2)], brass(), t=0.012, floor=0.001)
    rnd = random.Random(3)
    for k in range(7):
        a = k / 7 * math.tau + 0.3
        s = rnd.uniform(0.36, 0.52)
        tube("reed", [(-0.18 * math.cos(a), -0.18 * math.sin(a), 0.13), (0.03 * math.cos(a), 0.03 * math.sin(a), 1.2), (s * math.cos(a), s * math.sin(a), 2.45 + rnd.uniform(-0.1, 0.1))], 0.018, wood("#8a6a48", "#4d3825", axis="z"), res=3)


@product("taper-pair", "fragrance", elev=8)
def tapers():
    for x, y, h, c in ((-0.3, 0.1, 0.5, "#c9ab86"), (0.32, -0.12, 0.9, "#c9ab86")):
        solid("holder", [(0.02, 0, 1), (0.3, 0), (0.33, 0.03), (0.3, 0.07), (0.07, 0.12), (0.05, 0.2), (0.05, h - 0.12), (0.11, h - 0.05), (0.13, h + 0.04), (0.12, h + 0.09), (0.02, h + 0.09)], brass(), loc=(x, y, 0))
        solid("taper", [(0.02, 0, 1), (0.098, 0, 1), (0.092, 0.8), (0.075, 1.75), (0.045, 1.93), (0.01, 1.98)], wax(c), loc=(x, y, h + 0.05), seg=64)
        wick(x, y, h + 2.02, 0.1)


# ---------------------------------------------------------------- tableware


def plate(z, r, mat, h=0.16, seed=0):
    return vessel("plate", [(0.02, 0, 1), (r * 0.6, 0), (r * 0.66, 0.02), (r * 0.9, h * 0.45), (r, h)], mat, t=0.045, loc=(0, 0, z), wobble=0.008, seed=seed, seg=220)


@product("ridge-plates", "tableware", elev=26)
def plates():
    clay = stoneware("#a88b70", "#4a3526", 0.6)
    pale = stoneware("#d9ccb7", "#6b5240", 0.5, coat=0.15)
    for i in range(3):
        plate(i * 0.085, 1.38, clay, seed=i)
    for i in range(3):
        plate(0.3 + i * 0.075, 1.02, pale, 0.14, seed=5 + i)
    vessel("bowl", [(0.02, 0, 1), (0.28, 0), (0.33, 0.03), (0.6, 0.2), (0.72, 0.44)], stoneware("#5d4535", "#241812", 0.5, coat=0.2), t=0.045, loc=(0, 0, 0.53), wobble=0.012, seed=9)


@product("hollow-bowls", "tableware", elev=22)
def bowls():
    for x, y, z, r, c in ((-0.42, 0.25, 0, 0.92, "#6d5644"), (-0.4, 0.26, 0.17, 0.86, "#a58a6f"), (-0.41, 0.23, 0.34, 0.8, "#dccfba"), (0.98, -0.5, 0, 0.66, "#dccfba")):
        vessel("bowl", [(0.02, 0, 1), (r * 0.36, 0), (r * 0.42, 0.05), (r * 0.8, 0.24), (r, 0.62)], stoneware(c, "#3a281c", 0.52, coat=0.12), t=0.05, loc=(x, y, z), wobble=0.016, seed=r * 9)


@product("morning-cups", "tableware", elev=14)
def cups():
    def cup(x, y, c, rot):
        mat = stoneware(c, "#3a281c", 0.55)
        a = vessel("cup", [(0.02, 0, 1), (0.28, 0), (0.36, 0.05), (0.41, 0.35), (0.4, 0.84)], mat, t=0.045, wobble=0.012, seed=x)
        b = tube("ear", [(0.37, 0, 0.66), (0.52, 0, 0.72), (0.66, 0, 0.6), (0.64, 0, 0.36), (0.5, 0, 0.22), (0.37, 0, 0.24)], 0.048, mat, res=8)
        coffee = solid("coffee", [(0, 0.6, 1), (0.362, 0.6, 1), (0.02, 0.605)], glaze("#2c1a10", 0.08))
        move([a, b, coffee], (x, y, 0), (0, 0, rot))

    cup(-0.42, 0.22, "#d6c8b2", 2.7)
    cup(0.46, -0.24, "#7d5f49", -0.5)


@product("smoke-carafe", "tableware", elev=9)
def carafe():
    vessel("carafe", [(0.02, 0, 1), (0.42, 0), (0.52, 0.07), (0.54, 0.4), (0.44, 0.95), (0.24, 1.42), (0.2, 1.75), (0.27, 2.12)], glass("#cfc5b6"), t=0.045, floor=0.11, loc=(-0.25, 0.1, 0))
    solid("water", [(0, 0.12, 1), (0.44, 0.12, 1), (0.487, 0.4), (0.455, 0.72, 1), (0.02, 0.72, 1)], liquid("#e9e4da"), loc=(-0.25, 0.1, 0))
    vessel("glass", [(0.02, 0, 1), (0.27, 0), (0.32, 0.04), (0.34, 0.4), (0.345, 0.78)], glass("#cfc5b6"), t=0.035, floor=0.1, loc=(0.68, -0.35, 0))


@product("dune-tumblers", "tableware", elev=13)
def tumblers():
    for x, y, c in ((-0.62, 0.2, "#d8b78e"), (0.1, 0.42, "#cfc5b6"), (0.36, -0.42, "#c2a78c")):
        vessel("t", [(0.02, 0, 1), (0.28, 0), (0.33, 0.04), (0.37, 0.4), (0.38, 0.92)], glass(c), t=0.04, floor=0.12, rib=(22, 0.022, 0.1, 0.8), loc=(x, y, 0), seg=264)


@product("poured-pitcher", "tableware", elev=10)
def pitcher():
    mat = stoneware("#d2c3ac", "#4c3626", 0.5, coat=0.1)
    body = vessel("jug", [(0.02, 0, 1), (0.42, 0), (0.52, 0.06), (0.62, 0.55), (0.52, 1.1), (0.38, 1.5), (0.4, 1.86)], mat, t=0.05, wobble=0.014)
    for v in body.data.vertices:  # pull the lip into a spout
        if v.co.z > 1.45:
            k = ((v.co.z - 1.45) / 0.41) ** 1.6
            a = math.atan2(v.co.y, v.co.x)
            w = max(0, math.cos(a - math.pi)) ** 6
            v.co.x -= 0.24 * k * w
            v.co.z += 0.07 * k * w
    tube("handle", [(0.36, 0, 1.68), (0.62, 0, 1.78), (0.86, 0, 1.5), (0.84, 0, 1.02), (0.64, 0, 0.72), (0.56, 0, 0.72)], 0.065, mat, res=10)


# ---------------------------------------------------------------- vases


@product("tall-reed-vase", "vases", elev=6, margin=1.18)
def tall_vase():
    vessel("v", [(0.02, 0, 1), (0.36, 0), (0.46, 0.06), (0.58, 0.7), (0.5, 1.45), (0.24, 1.95), (0.17, 2.3), (0.23, 2.62)], stoneware("#5f4a3b", "#1e140e", 0.62), t=0.05, wobble=0.016)
    stem, leaf = matte("#5a4531", 0.8), matte("#8d7a50", 0.7, 0.01)
    leaf_branch((0.02, 0, 1.6), 2.9, (0.95, 0.1), stem, leaf, seed=2, leaves=18, size=0.78)
    leaf_branch((-0.02, 0.02, 1.6), 2.3, (-0.75, 0.2), stem, leaf, seed=8, leaves=14, size=0.74)


@product("moon-vase", "vases", elev=9)
def moon():
    vessel("v", [(0.02, 0, 1), (0.34, 0), (0.42, 0.04), (0.88, 0.5), (0.96, 0.98), (0.78, 1.5), (0.36, 1.82), (0.27, 1.9), (0.29, 2.02)], stoneware("#dccfb9", "#7a604a", 0.66), t=0.06, wobble=0.03, seed=2)


@product("fluted-vase", "vases", elev=8)
def fluted():
    vessel("v", [(0.02, 0, 1), (0.4, 0), (0.46, 0.05), (0.56, 0.7), (0.58, 1.3), (0.44, 1.8), (0.34, 2.0), (0.4, 2.2)], stoneware("#b1947c", "#4a2f1f", 0.7, specks=False), t=0.06, rib=(26, 0.045, 0.05, 2.05), seg=390)


@product("halo-vase", "vases", elev=6)
def halo():
    mat = stoneware("#c5ad8f", "#4f3a2a", 0.7)
    R, r = 0.72, 0.27
    verts, faces, A, B = [], [], 160, 64
    for i in range(A):
        a = i / A * math.tau
        for j in range(B):
            b = j / B * math.tau
            k = r * (1 + 0.03 * noise.noise(Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, b))))
            verts.append(((R + k * math.cos(b)) * math.cos(a), k * 0.9 * math.sin(b), (R + k * math.cos(b)) * math.sin(a)))
    for i in range(A):
        for j in range(B):
            faces.append((i * B + j, ((i + 1) % A) * B + j, ((i + 1) % A) * B + (j + 1) % B, i * B + (j + 1) % B))
    ring = mesh_obj("ring", verts, faces, mat)
    ring.location.z = 1.06
    vessel("neck", [(0.2, 0), (0.16, 0.12), (0.16, 0.3), (0.21, 0.44)], mat, t=0.045, floor=0.01, loc=(0, 0, 1.96))
    solid("foot", [(0.02, 0, 1), (0.36, 0), (0.37, 0.05), (0.3, 0.16), (0.1, 0.2)], mat)


@product("footed-bowl", "vases", elev=13)
def footed():
    vessel("b", [(0.02, 0, 1), (0.42, 0), (0.45, 0.05), (0.27, 0.22), (0.2, 0.42), (0.34, 0.6), (0.86, 0.78), (1.16, 1.12)], stoneware("#7b5c46", "#2a1b12", 0.6), t=0.07, floor=0.62, wobble=0.018, seed=6)


@product("balance-sculpture", "vases", elev=7)
def balance():
    def pebble(rx, rz, z, mat, x=0, tilt=0.0, seed=0):
        pts = [(0.01, 0)] + [(rx * math.sin(math.pi * i / 12) ** 0.8, rz * (1 - math.cos(math.pi * i / 12))) for i in range(1, 12)] + [(0.01, rz * 2)]
        o = solid("s", pts, mat, wobble=0.09, seed=seed, per=6)
        o.location = (x, 0, z)
        o.rotation_euler.y = tilt

    box("base", (1.5, 0.95, 0.24), stone("#cbb698", "#a58c6c", 1.2), (0, 0, 0.12), 0.03)
    pebble(0.62, 0.27, 0.23, stone("#8b6b50", "#5f4532", 1.3), -0.05, 0.03, 1)
    pebble(0.44, 0.33, 0.74, stone("#d9cbb4", "#b39c7d", 1.4), 0.07, -0.06, 4)
    pebble(0.33, 0.19, 1.37, stone("#5a463a", "#3a2b22", 1.4), 0.02, 0.07, 8)
    pebble(0.18, 0.19, 1.72, brass(), 0.05, 0, 3)


# ---------------------------------------------------------------- cushions


def stand_cushion(w, h, mat, puff=1.0, seed=0, turn=0.16, loc=(0, 0, 0), lean=1.36, roll=0.0):
    c = cushion("cushion", w, h, mat, puff, seed)
    c.rotation_mode = "ZYX"
    c.rotation_euler = (lean, roll, 0)
    m = Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(lean, 4, "X") @ Matrix.Rotation(roll, 4, "Z")
    c.matrix_world = Matrix.Translation((loc[0], loc[1], h / 2 + loc[2])) @ m
    return drop_to_floor(c, loc[2])


@product("washed-linen-cushion", "cushions", elev=6, margin=1.26)
def c_linen():
    stand_cushion(4.6, 4.6, fabric("#c9b595", "linen", repeat=95), 1.0, 1)


@product("boucle-cushion", "cushions", elev=6, margin=1.26)
def c_boucle():
    stand_cushion(4.6, 4.6, fabric("#ddd1bd", "boucle", repeat=88), 1.15, 2, turn=-0.18)


@product("ticking-stripe-cushion", "cushions", elev=6, margin=1.26)
def c_stripe():
    stand_cushion(4.6, 4.6, fabric("#d3c4aa", "linen", accent="#6b4e39", repeat=95, stripes=("u", 11, 0.8)), 1.0, 3, turn=0.2)


@product("clay-lumbar-cushion", "cushions", elev=7, margin=1.24)
def c_lumbar():
    stand_cushion(6.0, 3.4, fabric("#a07d66", "linen", repeat=110), 1.0, 4, turn=-0.14)


@product("moss-velvet-cushion", "cushions", elev=6, margin=1.26)
def c_velvet():
    stand_cushion(4.6, 4.6, fabric("#6f6b52", "velvet", repeat=90), 1.1, 5, turn=0.18)


@product("cocoa-knit-pair", "cushions", elev=8, margin=1.2)
def c_pair():
    stand_cushion(4.8, 4.8, fabric("#86705d", "knit", repeat=46), 1.0, 6, turn=0.14, loc=(-0.7, 0.7, 0))
    stand_cushion(4.2, 2.9, fabric("#d6cab6", "linen", repeat=90), 1.0, 7, turn=-0.12, loc=(1.0, -1.3, 0), lean=1.2)


# ---------------------------------------------------------------- throws


@product("fringe-wool-throw", "throws", elev=16, azim=24, margin=1.2)
def t_fringe():
    folded("t", 4.4, 3.0, 5, 0.3, fabric("#c2a987", "wool", repeat=70), fringe=0.55, seed=1)


@product("waffle-blanket", "throws", elev=17, azim=-26, margin=1.24)
def t_waffle():
    folded("t", 4.2, 3.2, 6, 0.27, fabric("#d8cab3", "waffle", repeat=52), seed=2)


@product("field-stripe-throw", "throws", elev=16, azim=28, margin=1.2)
def t_stripe():
    folded("t", 4.4, 3.0, 5, 0.28, fabric("#bfae92", "wool", accent="#5c4433", repeat=70, stripes=("v", 2.2, 0.72)), fringe=0.45, seed=3)


def rail(z=5.6, w=6.4):
    m = wood("#7c5a3e", "#4a3322")
    r = box("rail", (w, 0.3, 0.3), m, (0, 0, z), 0.12)
    for x in (-w / 2 + 0.2, w / 2 - 0.2):
        box("leg", (0.24, 0.24, z), wood("#7c5a3e", "#4a3322", axis="z"), (x, 0, z / 2), 0.08)
    return r


@product("draped-linen-throw", "throws", elev=5, azim=16, margin=1.14)
def t_drape():
    r = rail()
    cloth = grid_cloth("cloth", 4.3, 8.4, fabric("#b59674", "linen", repeat=90), (0, -0.4, 5.95), 0.13)
    drape(cloth, [r], 90, 0.05, 0.5, False)


@product("cocoa-knit-throw", "throws", elev=16, azim=-24, margin=1.22)
def t_knit():
    folded("t", 4.0, 3.0, 4, 0.42, fabric("#6e5140", "knit", repeat=40), seed=5)


@product("rolled-quilts", "throws", elev=13, azim=30, margin=1.2)
def t_rolls():
    def roll(x, z, r, col, seed, kind="linen", rep=90):
        turns, vs, fs, uv = 5.5, [], [], []
        n, L = 260, 4.0
        for i in range(n + 1):
            t = i / n
            a = t * turns * math.tau
            rr = 0.1 + (r - 0.1) * t
            for k in (0, 1):
                for j in range(17):
                    y = (j / 16 - 0.5) * L
                    q = rr + (0.0 if k == 0 else (r - 0.1) / turns * 0.8)
                    q += noise.noise(Vector((a * 0.4, y * 0.8, seed))) * 0.03
                    vs.append((x + q * math.cos(a), y + noise.noise(Vector((a * 0.3, k, seed))) * 0.06, z + q * math.sin(a)))
                    uv.append((j / 16, t * 4))
        W = 34
        for i in range(n):
            for j in range(16):
                a = i * W + j
                fs.append((a, a + 1, a + W + 1, a + W))
                fs.append((a + 17, a + W + 17, a + W + 18, a + 18))
            for j in (0, 16):
                a = i * W + j
                fs.append((a, a + W, a + W + 17, a + 17))
        fs += [(n * W + j, n * W + j + 1, n * W + j + 18, n * W + j + 17) for j in range(16)]
        mesh_obj("roll", vs, fs, fabric(col, kind, repeat=rep), uv)

    R = 0.92
    g = R + 0.13
    roll(-g, g, R, "#d2c3aa", 1)
    roll(g, g, R, "#8f6c50", 2)
    roll(0, g + g * 1.7, R, "#726a4c", 3)


# ---------------------------------------------------------------- gifts


@product("travertine-tray", "gifts", elev=24, azim=14, margin=1.24)
def tray():
    m = stone("#d6c5aa", "#ab9372", 1.1)
    box("base", (3.6, 1.9, 0.16), m, (0, 0, 0.08), 0.05)
    for s, l, p in (((3.6, 0.14, 0.3), 0, (0, 0.88, 0.15)), ((3.6, 0.14, 0.3), 0, (0, -0.88, 0.15)), ((0.14, 1.9, 0.3), 0, (1.73, 0, 0.15)), ((0.14, 1.9, 0.3), 0, (-1.73, 0, 0.15))):
        box("e", s, m, p, 0.045)
    vessel("cup", [(0.02, 0, 1), (0.3, 0), (0.36, 0.05), (0.38, 0.66)], stoneware("#6f4f3a", "#2b1d14", 0.6), t=0.045, loc=(-0.95, 0.12, 0.16))
    solid("wax", [(0.0, 0.1, 1), (0.33, 0.1, 1), (0.33, 0.5), (0.02, 0.48)], wax("#e6d6bd"), loc=(-0.95, 0.12, 0.16))
    wick(-0.95, 0.12, 0.64)
    vessel("dish", [(0.02, 0, 1), (0.2, 0), (0.4, 0.08), (0.46, 0.18)], brass(), t=0.03, loc=(0.75, -0.15, 0.16))


@product("oak-keepsake-box", "gifts", elev=20, azim=24, margin=1.26)
def keepsake():
    m, d = wood("#a57d56", "#6b4a2f"), wood("#8b6543", "#553a25")
    box("b", (2.5, 1.7, 0.85), m, (0, 0, 0.425), 0.05)
    lid = box("l", (2.54, 1.74, 0.24), d, (0.16, 0.12, 0.985), 0.05, rot=0.1)
    solid("knob", [(0.02, 0, 1), (0.1, 0), (0.07, 0.07), (0.13, 0.15), (0.11, 0.24), (0.02, 0.27)], brass(), loc=(0.16, 0.12, 1.1))


@product("arch-bookends", "gifts", elev=11, azim=22, margin=1.24)
def bookends():
    def arch(x, mat, flip=1):
        n, vs, fs = 40, [], []
        W, H, T, r = 0.72, 1.0, 0.62, 0.34
        out = [(-W, 0)] + [(-W * math.cos(math.pi * i / n), H + W * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(W, 0)]
        inn = [(-r, 0)] + [(-r * math.cos(math.pi * i / n), H + r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(r, 0)]
        k = len(out)
        for yy in (-T / 2, T / 2):
            vs += [(p[0], yy, p[1]) for p in out] + [(p[0], yy, p[1]) for p in inn]
        for i in range(k - 1):
            a, b, c, e = i, i + 1, k + i + 1, k + i
            o = 2 * k
            fs += [(a, b, c, e), (a + o, e + o, c + o, b + o), (a, a + o, b + o, b), (e, c, c + o, e + o)]
        for i in (0, k - 1):
            fs.append((i, k + i, 3 * k + i, 2 * k + i))
        ob = mesh_obj("arch", vs, fs, mat, smooth=False)
        b = ob.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = 0.025, 3, "ANGLE", math.radians(40)
        ob.location.x = x
        ob.rotation_euler.z = math.pi / 2

    arch(-1.2, stone("#a98467", "#7c5b43", 1.2))
    arch(1.2, stone("#a98467", "#7c5b43", 1.2))
    x = -0.82
    for w, h, c in ((0.3, 1.75, "#d3c5ad"), (0.22, 1.6, "#5b4636"), (0.36, 1.85, "#8d7d5a"), (0.25, 1.68, "#c2a783"), (0.34, 1.78, "#6f5340")):
        box("cover", (w, 1.3, h), matte(c, 0.85, 0.01), (x + w / 2, 0, h / 2), 0.025)
        box("pages", (w - 0.07, 1.27, h - 0.08), matte("#e6dac4", 0.9), (x + w / 2, 0.04, h / 2 + 0.05), 0.005)
        x += w + 0.015


@product("evening-gift-set", "gifts", elev=20, azim=22, margin=1.24)
def gift():
    paper, deep = matte("#cbb797", 0.85, 0.004), matte("#5c4535", 0.8, 0.004)
    rib = fabric("#7d5f49", "linen", repeat=30)
    box("big", (2.5, 1.9, 1.0), paper, (0, 0, 0.5), 0.025)
    box("lid", (2.56, 1.96, 0.36), paper, (0, 0, 0.86), 0.025)
    box("r1", (0.26, 1.99, 1.06), rib, (-0.5, 0, 0.525), 0.012)
    box("r2", (2.59, 0.26, 1.06), rib, (0, 0.1, 0.525), 0.012)
    for s in (-1, 1):
        lo = [(-0.5, 0.1, 1.07), (-0.5 + s * 0.3, 0.02, 1.38), (-0.5 + s * 0.66, 0.0, 1.36), (-0.5 + s * 0.62, 0.14, 1.14), (-0.5, 0.12, 1.08)]
        o = tube("bow", lo, 0.1, rib, res=4)
        o.scale.y = 1.5
        o.location.y = -0.05
    solid("knot", [(0.02, 0, 1), (0.1, 0.0), (0.14, 0.08), (0.1, 0.16), (0.02, 0.18)], rib, loc=(-0.5, 0.1, 1.05))
    box("small", (1.1, 1.0, 0.62), deep, (0.95, -1.75, 0.31), 0.02, rot=0.35)
    box("slid", (1.14, 1.04, 0.2), deep, (0.95, -1.75, 0.54), 0.02, rot=0.35)


@product("brass-snuffer-set", "gifts", elev=26, azim=12, margin=1.2)
def snuffer():
    vessel("dish", [(0.02, 0, 1), (0.7, 0), (0.95, 0.05), (1.06, 0.17)], stoneware("#cdbda3", "#5a4634", 0.6), t=0.05, loc=(0.1, 0.1, 0), wobble=0.012)
    m = brass()
    bell = vessel("bell", [(0.24, 0), (0.22, 0.1), (0.15, 0.27), (0.03, 0.36)], m, t=0.018, floor=0.0001)
    bell.location = (-0.42, -0.1, 0.12)
    tube("rod", [(-0.42, -0.1, 0.47), (-0.38, -0.09, 0.58), (-0.2, -0.05, 0.6), (0.6, 0.14, 0.42), (1.75, 0.42, 0.24)], 0.028, m, res=6)
    solid("tip", [(0.01, 0), (0.05, 0.03), (0.055, 0.07), (0.01, 0.11)], m, loc=(1.77, 0.425, 0.18), seg=32)
    solid("match", [(0.02, 0, 1), (0.24, 0), (0.25, 0.02), (0.25, 0.66), (0.24, 0.7), (0.02, 0.7)], glass("#d9cfb8"), loc=(-1.15, 0.62, 0))
    rnd = random.Random(4)
    for k in range(16):
        a, q = rnd.random() * math.tau, rnd.random() ** 0.5 * 0.17
        x, y = -1.15 + q * math.cos(a), 0.62 + q * math.sin(a)
        h = 0.92 + rnd.uniform(-0.03, 0.03)
        tube("m", [(x, y, 0.05), (x * 1.0 + 0.01, y, 0.5), (x + 0.02 * math.cos(a), y + 0.02 * math.sin(a), h)], 0.016, wood("#d0b48c", "#a98a62", axis="z"), res=2)
        solid("h", [(0.002, 0), (0.028, 0.03), (0.026, 0.09), (0.002, 0.12)], matte("#4b2e22", 0.8), loc=(x + 0.02 * math.cos(a), y + 0.02 * math.sin(a), h - 0.03), seg=12)


@product("round-stone-mirror", "gifts", elev=6, azim=16, margin=1.2)
def mirror():
    m = stone("#bda383", "#8f7557", 1.1)
    box("foot", (1.7, 0.8, 0.42), m, (0, 0, 0.21), 0.05)
    prof = [(0.02, 0, 1), (1.22, 0, 0), (1.27, 0.03), (1.27, 0.09), (1.22, 0.12), (0.02, 0.12)]
    rim = solid("rim", prof, brass(), seg=200)
    face = solid("face", [(0.02, 0, 1), (1.21, 0, 1), (1.21, 0.004, 1), (0.02, 0.004)], (lambda q: (q.b.inputs["Metallic"].__setattr__("default_value", 1.0), q.m)[1])(Mat("mirror", "#e8e0d4", 0.03)), seg=200)
    for o, dy in ((rim, 0.06), (face, -0.066)):
        o.rotation_euler.x = math.pi / 2 - 0.09
        o.location = (0, dy, 1.52)


# ---------------------------------------------------------------- render


def frame(spec, ratio, close=False):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in bpy.context.scene.objects:
        if o.name.startswith("cyc") or o.type not in ("MESH", "CURVE"):
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        step = max(1, len(me.vertices) // 1500)
        pts += [ev.matrix_world @ v.co for v in list(me.vertices)[::step]]
        ev.to_mesh_clear()
    lens = 85
    e, a = math.radians(spec["elev"]), math.radians(spec["azim"])
    fwd = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), -math.sin(e)))
    right = Vector((math.cos(a), -math.sin(a), 0))
    up = right.cross(fwd)
    xs, ys = [p.dot(right) for p in pts], [p.dot(up) for p in pts]
    mid = right * (min(xs) + max(xs)) / 2 + up * (min(ys) + max(ys)) / 2
    hw, hh = (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2
    tan_v = 18 / lens  # portrait: the long side is the 36 mm sensor side
    dist = max(hh / tan_v, hw / (tan_v * ratio)) * spec["margin"]
    depth = sum(p.dot(fwd) for p in pts) / len(pts)
    tgt = mid + fwd * depth + up * hh * 0.08
    if not close:
        return camera(tgt - fwd * dist, tgt, lens)
    turn = Matrix.Rotation(math.radians(-24), 3, "Z")
    f2 = (turn @ fwd + Vector((0, 0, -0.12))).normalized()
    tgt = mid + fwd * depth + up * hh * 0.3 + right * hw * 0.22
    near = tgt - f2 * min(hw, hh) * 0.5
    camera(tgt - f2 * dist * 0.5, tgt, lens, fstop=0.9, focus=near)


def render(slug, w, samples, out):
    spec = P[slug]
    reset()
    h = int(w * 1.25)
    s = setup_render(w, h, samples)
    studio(spec["back"] or BACK[spec["cat"]], spec["key"])
    spec["fn"]()
    frame(spec, w / h)
    t = time.time()
    s.render.filepath = os.path.join(out, slug + ".png")
    bpy.ops.render.render(write_still=True)
    frame(spec, w / h, close=True)
    s.render.filepath = os.path.join(out, slug + "-2.png")
    bpy.ops.render.render(write_still=True)
    print(f"DONE {slug} {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("slugs", nargs="*")
    ap.add_argument("--w", type=int, default=1000)
    ap.add_argument("--samples", type=int, default=160)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))
    ap.add_argument("--skip", action="store_true", help="leave pictures that already exist")
    a = ap.parse_args()
    a.out = os.path.abspath(a.out)
    os.makedirs(a.out, exist_ok=True)
    for slug in a.slugs or list(P):
        if a.skip and os.path.exists(os.path.join(a.out, slug + "-2.png")):
            continue
        try:
            render(slug, a.w, a.samples, a.out)
        except Exception as err:
            import traceback

            traceback.print_exc()
            print(f"FAIL {slug}: {err}", flush=True)
