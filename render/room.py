"""The OVELLE room: one camera, seven moments of a day.

Each stage adds a part of the range and moves the sun, so the website can
fade from one picture to the next while the visitor scrolls.

Usage: python room.py [--shape wide|tall] [--w 1920] [--samples 200] [--stages 0,3,6]
"""
import argparse
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

import products as pr
from lib import *

STAGES = ["morning", "vases", "throws", "cushions", "tableware", "dusk", "night"]
SUN = [  # height, side, strength, colour, sky strength, sky colour, exposure
    (22, 60, 8.5, "#ffe2c0", 0.62, "#dfe3e6", 0.12),
    (25, 55, 9.0, "#ffe9d0", 0.66, "#e2e4e4", 0.14),
    (28, 50, 9.5, "#fff0de", 0.70, "#e4e4e2", 0.14),
    (26, 45, 9.0, "#ffe9ca", 0.66, "#e6e2dc", 0.14),
    (20, 41, 8.5, "#ffd49c", 0.54, "#e6dccf", 0.14),
    (11, 38, 6.0, "#ff9550", 0.34, "#c3b6b4", 0.25),
    (30, 50, 0.05, "#8ea6d0", 0.06, "#7f8fb0", 0.6),
]


def before():
    return set(bpy.context.scene.objects)


def group(fn, loc, scale=1.0, rot=0.0):
    """Run a builder at the origin, then place everything it made."""
    old = before()
    fn()
    bpy.context.view_layer.update()
    new = [o for o in bpy.context.scene.objects if o not in old]
    m = Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Scale(scale, 4)
    for o in new:
        o.matrix_world = m @ o.matrix_world
    bpy.context.view_layer.update()
    return new


def arch_wall(x, w, z0, spring, depth, mat):
    """Back wall with a round-topped niche cut into it."""
    r = w / 2
    n = 48
    arc = [(x + r * math.cos(math.pi * i / n), spring + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    hole = [(x + r, z0)] + arc + [(x - r, z0)]
    L, R, T, Y = -60, 60, 60, 10
    v, f = [], []

    def add(pts):
        i = len(v)
        v.extend(pts)
        f.append(tuple(range(i, i + len(pts))))

    add([(L, Y, 0), (x - r, Y, 0), (x - r, Y, T), (L, Y, T)])
    add([(x + r, Y, 0), (R, Y, 0), (R, Y, T), (x + r, Y, T)])
    add([(x - r, Y, 0), (x + r, Y, 0), (x + r, Y, z0), (x - r, Y, z0)])
    for a, b in zip(arc, arc[1:]):
        add([(a[0], Y, a[1]), (a[0], Y, T), (b[0], Y, T), (b[0], Y, b[1])])
    for a, b in zip(hole, hole[1:] + hole[:1]):
        add([(a[0], Y, a[1]), (b[0], Y, b[1]), (b[0], Y + depth, b[1]), (a[0], Y + depth, a[1])])
    add([(p[0], Y + depth, p[1]) for p in hole])
    return mesh_obj("cyc_wall", v, f, mat, smooth=False)


def floor_mat():
    m = Mat("floor", "#a98f73", 0.42)
    mp = m.n("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, math.pi / 2)
    m.l(m.coord(), mp.inputs[0])
    br = m.n("ShaderNodeTexBrick")
    br.offset = 0.37
    for k, val in {"Scale": 1.0, "Mortar Size": 0.012, "Mortar Smooth": 0.2, "Brick Width": 22.0, "Row Height": 2.1, "Bias": 0.0}.items():
        br.inputs[k].default_value = val
    br.inputs["Color1"].default_value = hex_lin("#b89d80")
    br.inputs["Color2"].default_value = hex_lin("#a4886b")
    br.inputs["Mortar"].default_value = hex_lin("#5d4937")
    m.l(mp.outputs[0], br.inputs["Vector"])
    grain = m.noise(1.6, 8, 0.65, stretch=(2.4, 0.1, 1))
    m.color(m.mix(m.math("MULTIPLY", m.ramp(grain, [(0.4, 0.0), (0.72, 1.0)]), 0.4), br.outputs[0], "#7f654c"))
    m.bump(grain, 0.02, 0.35)
    return m.m


def shell():
    arch_wall(-15.5, 7.6, 6.2, 17.2, 3.4, plaster("#d3c8b8", 1.0, 0.16))
    mesh_obj("cyc_floor", [(-60, -70, 0), (60, -70, 0), (60, 10, 0), (-60, 10, 0)], [(0, 1, 2, 3)], floor_mat())
    box("cyc_skirt", (120, 0.25, 1.0), plaster("#d3c8b8", 0.5), (0, 9.9, 0.5), 0.06)
    # Left wall with two tall windows; the sun draws them across the room.
    w = plaster("#cdc1b0", 0.8, 0.16)
    x, z0, z1 = -27, 3, 29
    ys = [(-70, -21), (-13, -10), (-2, 10.2)]
    for a, b in ys:
        box("cyc_l", (1.2, b - a, 60), w, (x, (a + b) / 2, 30), 0)
    for a, b in ((-21, -13), (-10, -2)):
        box("cyc_l", (1.2, b - a, z0), w, (x, (a + b) / 2, z0 / 2), 0)
        box("cyc_l", (1.2, b - a, 60 - z1), w, (x, (a + b) / 2, z1 + (60 - z1) / 2), 0)
        bar = matte("#8a7763", 0.6)
        box("cyc_b", (0.4, 0.35, z1 - z0), bar, (x, (a + b) / 2, (z0 + z1) / 2), 0)
        for z in (z0 + 8.6, z0 + 17.2):
            box("cyc_b", (0.4, b - a, 0.35), bar, (x, (a + b) / 2, z), 0)
    box("cyc_r", (1, 90, 60), w, (34, -30, 30), 0)
    box("cyc_c", (70, 90, 1), plaster("#d8cfc2", 0.5), (3, -30, 45), 0)


SX = 6.2  # sofa centre


def soft_box(name, size, mat, loc, bevel, puff=0.0, seed=0):
    ob = box(name, size, mat, loc, bevel, 6)
    bpy.context.view_layer.update()
    ob = bake_mesh(ob, name)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.8], cuts=14, use_grid_fill=True)
    sx, sy, sz = (s / 2 for s in size)
    for v in bm.verts:
        c = v.co
        k = noise.noise(Vector((c.x * 0.32, c.y * 0.32, c.z * 0.5 + seed)))
        c.z += k * 0.09 + (puff * (1 - (c.x / sx) ** 2) * (1 - (c.y / sy) ** 2) if c.z > 0 else 0)
        c.y += k * 0.07
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        for l in f.loops:
            c = l.vert.co
            p = (c.x, c.y) if abs(n.z) > 0.6 else ((c.x, c.z) if abs(n.y) > abs(n.x) else (c.y, c.z))
            l[uv].uv = (p[0] / 10, p[1] / 10)
        f.smooth = True
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def sofa():
    m = fabric("#d6ccbc", "linen", repeat=170, slub=0.12)
    out = {}
    soft_box("base", (24, 9.4, 2.1), m, (SX, 4.2, 1.75), 0.35)
    for i, x in enumerate((SX - 4.95, SX + 4.95)):
        out[f"seat{i}"] = soft_box("seat", (9.85, 8.2, 1.7), m, (x, 3.3, 3.62), 0.55, 0.26, i * 7)
        b = soft_box("back", (9.75, 2.5, 5.0), m, (x, 7.0, 6.6), 0.95, 0.12, 20 + i * 5)
        b.rotation_euler.x = -0.16
    soft_box("rear", (24, 1.4, 6.6), m, (SX, 8.7, 4.0), 0.5)
    for i, x in enumerate((SX - 11.1, SX + 11.1)):
        out[f"arm{i}"] = soft_box("arm", (2.4, 9.4, 5.6), m, (x, 4.2, 3.5), 0.7, 0.05, 40 + i)
    leg = wood("#6d4f38", "#3f2c1e", axis="z")
    for x in (-10.8, 10.8):
        box("leg", (0.7, 0.7, 0.8), leg, (SX + x, 0.3, 0.4), 0.06)
    return out


TX, TY, TZ = -0.6, -12.5, 3.5


def table():
    m = stone("#d5c6ae", "#b09a7c", 0.55, 0.38)
    solid("top", [(0.02, 0, 1), (6.0, 0, 0), (6.15, 0.1), (6.15, 0.75), (6.0, 0.85), (0.02, 0.85)], m, loc=(TX, TY, TZ - 0.85), seg=220)
    for x in (-2.6, 2.6):
        solid("drum", [(0.02, 0, 1), (1.95, 0, 0), (2.0, 0.05), (2.0, TZ - 0.8)], m, loc=(TX + x, TY + 0.3 * x, 0), seg=120)


def rug():
    r = box("cyc_rug", (36, 21, 0.22), fabric("#c4b7a2", "wool", repeat=160), (2, -10.5, 0.11), 0.08)
    bpy.context.view_layer.update()
    r = bake_mesh(r, "cyc_rug")
    uv = r.data.uv_layers.new(name="UVMap")
    for l in r.data.loops:
        c = r.data.vertices[l.vertex_index].co
        uv.data[l.index].uv = (c.x / 20, c.y / 20)


def candle(x, y, z, scale, fn, lit):
    flames = [o for o in group(fn, (x, y, z), scale) if o.name.startswith("flame")]
    for f in flames:
        if not lit:
            f.hide_render = True
        else:
            c = f.matrix_world.translation
            li = bpy.data.lights.new("fl", "POINT")
            li.energy = 420
            li.color = hex_lin("#ff9b47")[:3]
            li.shadow_soft_size = 0.25
            o = link(bpy.data.objects.new("fl", li))
            o.location = c + Vector((0, 0, 0.75 * scale))


def build(stage):
    hot = {}
    shell()
    rug()
    parts = sofa()
    table()

    if stage >= 1:
        group(pr.tall_vase, (-9.4, 3.4, 0), 2.7, 0.5)
        hot["tall-reed-vase"] = (-9.4, 3.4, 4.2)
        group(pr.moon, (-15.9, 11.6, 6.2), 2.3)
        hot["moon-vase"] = (-15.9, 11.4, 8.6)
    if stage >= 2:
        cloth = grid_cloth("throw", 10.5, 5.6, fabric("#8c6a4e", "wool", repeat=90), (SX + 10.4, 2.4, 7.2), 0.17, 0.09)
        drape(cloth, [parts["arm1"], parts["seat1"]], 75, 0.1, 0.8, False)
        hot["fringe-wool-throw"] = (SX + 11.2, 0.6, 6.0)
    if stage >= 3:
        def cu(w, h, mat, puff, seed, turn, loc, roll=0.0):
            pr.stand_cushion(w, h, mat, puff, seed, turn=turn, loc=loc, lean=1.24, roll=roll)

        cu(5.0, 5.0, fabric("#8d6f59", "linen", repeat=95), 1.0, 1, 0.22, (SX - 7.9, 3.9, 4.55))
        cu(4.6, 4.6, fabric("#d3c4aa", "linen", accent="#6b4e39", repeat=95, stripes=("u", 11, 0.8)), 1.0, 3, -0.06, (SX - 4.6, 3.0, 4.55), 0.05)
        cu(4.8, 4.8, fabric("#6f6b52", "velvet", repeat=90), 1.1, 5, -0.2, (SX + 5.6, 3.8, 4.55))
        cu(5.4, 3.0, fabric("#ddd3c2", "boucle", repeat=100), 1.0, 2, 0.06, (SX + 2.6, 1.9, 4.6))
        hot["ticking-stripe-cushion"] = (SX - 4.6, 2.4, 6.8)
        hot["moss-velvet-cushion"] = (SX + 6.2, 3.2, 7.4)
    if stage >= 4:
        group(pr.plates, (TX + 2.7, TY - 0.6, TZ), 1.25)
        hot["ridge-plates"] = (TX + 2.7, TY - 0.6, TZ + 0.8)
        group(pr.carafe, (TX - 0.1, TY + 2.4, TZ), 1.3, 0.2)
        hot["smoke-carafe"] = (TX - 0.4, TY + 2.4, TZ + 1.8)
    if stage >= 5:
        lit = stage == 6
        candle(TX - 2.5, TY - 0.9, TZ, 1.45, pr.cedar_bowl, lit)
        hot["cedar-bowl-candle"] = (TX - 2.5, TY - 0.9, TZ + 0.6)
        candle(-13.6, 11.1, 6.2, 1.7, pr.umber_candle, lit)
        hot["umber-candle"] = (-13.4, 11.1, 7.2)
        for x, y, s in ((-7.0, -3.4, 2.5),):
            candle(x, y, 0.2, s, pr.fig_candle, lit)

    el, az, power, col, sky, skycol, exposure = SUN[stage]
    world(skycol, sky * 0.55)
    if power:
        sun = bpy.data.lights.new("sun", "SUN")
        sun.energy = power
        sun.color = hex_lin(col)[:3]
        sun.angle = math.radians(1.1)
        so = link(bpy.data.objects.new("sun", sun))
        e, a = math.radians(el), math.radians(az)
        d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), -math.sin(e)))
        so.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    for y in (-17, -6):
        area((-26, y, 16), (0, 0, 8), 7.5, 9000 * sky, skycol, size_y=25)
    area((4, -58, 30), (0, 0, 8), 34, 13000 * sky, skycol)
    return hot, exposure


def shoot(shape, w):
    if shape == "wide":
        h = int(w * 9 / 16)
        camera((0.6, -52, 13.5), (0.4, 0, 9.4), 36)
    else:
        h = int(w * 16 / 9)
        camera((0.6, -58, 14.5), (1.2, 0, 10.6), 43)
    return w, h


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--shape", default="wide")
    ap.add_argument("--w", type=int, default=1920)
    ap.add_argument("--samples", type=int, default=200)
    ap.add_argument("--stages", default="0,1,2,3,4,5,6")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out-room"))
    a = ap.parse_args()
    a.out = os.path.abspath(a.out)
    os.makedirs(a.out, exist_ok=True)
    for st in map(int, a.stages.split(",")):
        t = time.time()
        reset()
        hot, exposure = build(st)
        w, h = shoot(a.shape, a.w)
        s = setup_render(w, h, a.samples, exposure)
        s.cycles.sample_clamp_indirect = 4
        s.view_settings.look = "AgX - Medium High Contrast" if st < 6 else "AgX - Base Contrast"
        bpy.context.view_layer.update()
        pts = {k: [round(c, 4) for c in (lambda q: (q.x, 1 - q.y))(world_to_camera_view(s, s.camera, Vector(v)))] for k, v in hot.items()}
        with open(os.path.join(a.out, f"{a.shape}-hotspots.json"), "w") as f:
            json.dump(pts, f, indent=1)
        s.render.filepath = os.path.join(a.out, f"{a.shape}-{st}.png")
        bpy.ops.render.render(write_still=True)
        print(f"DONE {a.shape} {st} {STAGES[st]} {time.time() - t:.0f}s", flush=True)
