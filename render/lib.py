"""Modelling, material and studio helpers for the OVELLE picture set.

One Blender unit is 10 cm. Every product is modelled here in code, so the
whole range shares the same light and needs no stock photos.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise



def full_speed():
    """Ask Windows not to slow this process down while it is in the background."""
    if os.name != "nt":
        return
    import ctypes
    from ctypes import wintypes

    class State(ctypes.Structure):
        _fields_ = [("Version", wintypes.ULONG), ("ControlMask", wintypes.ULONG), ("StateMask", wintypes.ULONG)]

    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.GetCurrentProcess.restype = wintypes.HANDLE
    k.SetProcessInformation.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    st = State(1, 1, 0)
    k.SetProcessInformation(k.GetCurrentProcess(), 4, ctypes.byref(st), ctypes.sizeof(st))


full_speed()

# ---------------------------------------------------------------- scene


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(7)


def hex_lin(h, a=1.0):
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i : i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, a)


def setup_render(w, h, samples, exposure=0.0):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    device = "CPU"
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            hits = [d for d in prefs.devices if d.type == kind]
            if hits:
                for d in prefs.devices:
                    d.use = d.type == kind
                device = "GPU"
                break
        except Exception:
            continue
    s.cycles.device = device
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.015
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.max_bounces = 10
    s.cycles.transmission_bounces = 10
    s.cycles.transparent_max_bounces = 12
    s.cycles.caustics_reflective = False
    s.cycles.caustics_refractive = False
    s.cycles.sample_clamp_indirect = 6
    s.render.use_persistent_data = True
    s.render.resolution_x = w
    s.render.resolution_y = h
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Base Contrast"
    s.view_settings.exposure = exposure
    return s


def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def camera(loc, target, lens=70, fstop=None, focus=None):
    cam = bpy.data.cameras.new("cam")
    cam.lens = lens
    cam.clip_start = 0.05
    cam.clip_end = 500
    ob = link(bpy.data.objects.new("cam", cam))
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if fstop:
        cam.dof.use_dof = True
        cam.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length
        cam.dof.aperture_fstop = fstop
    bpy.context.scene.camera = ob
    return ob


def area(loc, target, size, power, color="#ffffff", size_y=None, spread=180):
    li = bpy.data.lights.new("area", "AREA")
    li.energy = power
    li.color = hex_lin(color)[:3]
    li.size = size
    if size_y:
        li.shape = "RECTANGLE"
        li.size_y = size_y
    li.spread = math.radians(spread)
    ob = link(bpy.data.objects.new("area", li))
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def world(color, strength):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    out = w.node_tree.nodes.get("World Output") or w.node_tree.nodes.new("ShaderNodeOutputWorld")
    w.node_tree.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[0].default_value = hex_lin(color)
    bg.inputs[1].default_value = strength
    return bg


# ---------------------------------------------------------------- materials


class Mat:
    """Small wrapper that keeps node wiring readable."""

    def __init__(self, name, color, rough=0.5, **sockets):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.nt = self.m.node_tree
        self.nt.nodes.clear()
        self.out = self.nt.nodes.new("ShaderNodeOutputMaterial")
        self.b = self.nt.nodes.new("ShaderNodeBsdfPrincipled")
        self.nt.links.new(self.b.outputs[0], self.out.inputs[0])
        self.b.inputs["Base Color"].default_value = hex_lin(color)
        self.b.inputs["Roughness"].default_value = rough
        for k, v in sockets.items():
            self.b.inputs[k.replace("_", " ")].default_value = v
        self.normal = None

    def n(self, kind, **props):
        node = self.nt.nodes.new(kind)
        for k, v in props.items():
            if hasattr(node, k):
                setattr(node, k, v)
            else:
                node.inputs[k.replace("_", " ")].default_value = v
        return node

    def l(self, a, b):
        self.nt.links.new(a, b)

    def coord(self, kind="Object"):
        return self.n("ShaderNodeTexCoord").outputs[kind]

    def noise(self, scale, detail=4, rough=0.55, vec=None, stretch=None):
        t = self.n("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = scale
        t.inputs["Detail"].default_value = detail
        t.inputs["Roughness"].default_value = rough
        src = vec or self.coord()
        if stretch:
            mp = self.n("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = stretch
            self.l(src, mp.inputs[0])
            src = mp.outputs[0]
        self.l(src, t.inputs["Vector"])
        return t.outputs[0]

    def ramp(self, fac, stops):
        r = self.n("ShaderNodeValToRGB")
        els = r.color_ramp.elements
        while len(els) < len(stops):
            els.new(0.5)
        for e, (pos, col) in zip(els, stops):
            e.position = pos
            e.color = hex_lin(col) if isinstance(col, str) else (col, col, col, 1)
        self.l(fac, r.inputs[0])
        return r.outputs[0]

    def bump(self, height, dist, strength=1.0):
        bp = self.n("ShaderNodeBump")
        bp.inputs["Strength"].default_value = strength
        bp.inputs["Distance"].default_value = dist
        self.l(height, bp.inputs["Height"])
        if self.normal:
            self.l(self.normal, bp.inputs["Normal"])
        self.normal = bp.outputs[0]
        self.l(self.normal, self.b.inputs["Normal"])
        return self

    def color(self, sock):
        self.l(sock, self.b.inputs["Base Color"])
        return self

    def math(self, op, a, b=None):
        m = self.n("ShaderNodeMath")
        m.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                m.inputs[i].default_value = v
            else:
                self.l(v, m.inputs[i])
        return m.outputs[0]

    def mix(self, fac, a, b):
        m = self.n("ShaderNodeMix")
        m.data_type = "RGBA"
        if isinstance(fac, (int, float)):
            m.inputs[0].default_value = fac
        else:
            self.l(fac, m.inputs[0])
        for sock, v in ((m.inputs[6], a), (m.inputs[7], b)):
            if isinstance(v, str):
                sock.default_value = hex_lin(v)
            else:
                self.l(v, sock)
        return m.outputs[2]


def shade(h, f):
    h = h.lstrip("#")
    return "#" + "".join(f"{max(0, min(255, int(int(h[i:i+2], 16) * f))):02x}" for i in (0, 2, 4))


def stoneware(color, speck="#3b2c22", rough=0.55, specks=True, coat=0.0):
    m = Mat("stoneware", color, rough)
    base = m.ramp(m.noise(1.1, 5), [(0.3, shade(color, 0.86)), (0.7, shade(color, 1.07))])
    if specks:
        dots = m.ramp(m.noise(38, 2, 0.4), [(0.67, 0.0), (0.72, 1.0)])
        base = m.mix(m.math("MULTIPLY", dots, 0.75), base, speck)
    m.color(base)
    m.b.inputs["Coat Weight"].default_value = coat
    m.b.inputs["Coat Roughness"].default_value = 0.12
    m.bump(m.noise(9, 6), 0.02, 0.5)
    m.bump(m.noise(1.6, 2, stretch=(0.3, 0.3, 9)), 0.02, 0.35)
    return m.m


def glaze(color, rough=0.16):
    m = Mat("glaze", color, rough)
    m.color(m.ramp(m.noise(0.9, 4), [(0.28, shade(color, 0.72)), (0.72, shade(color, 1.12))]))
    m.b.inputs["Coat Weight"].default_value = 0.6
    m.b.inputs["Coat Roughness"].default_value = 0.05
    m.bump(m.noise(2.2, 2), 0.02, 0.35)
    return m.m


def plaster(color, amount=1.0, scale=0.6):
    m = Mat("plaster", color, 0.92)
    m.color(m.ramp(m.noise(scale, 6), [(0.3, shade(color, 1 - 0.09 * amount)), (0.72, shade(color, 1 + 0.05 * amount))]))
    m.bump(m.noise(scale * 4, 8, 0.6), 0.05 * amount, 0.35)
    return m.m


def stone(color, vein, scale=1.0, rough=0.42):
    """Travertine: horizontal bands with small pits."""
    m = Mat("stone", color, rough)
    band = m.noise(0.9 * scale, 7, 0.62, stretch=(0.35, 0.35, 3.4))
    base = m.ramp(band, [(0.32, vein), (0.5, color), (0.72, shade(color, 1.08))])
    pits = m.ramp(m.noise(5.5 * scale, 5, 0.6, stretch=(0.6, 0.6, 3)), [(0.3, 1.0), (0.36, 0.0)])
    m.color(m.mix(m.math("MULTIPLY", pits, 0.6), base, shade(vein, 0.6)))
    m.bump(m.math("MULTIPLY", pits, -1.0), 0.04, 0.8)
    return m.m


def wood(color, dark, scale=1.0, axis="x", rough=0.5):
    m = Mat("wood", color, rough)
    st = {"x": (0.12, 2.2, 2.2), "y": (2.2, 0.12, 2.2), "z": (2.2, 2.2, 0.12)}[axis]
    g = m.noise(2.6 * scale, 8, 0.62, stretch=st)
    fine = m.noise(14 * scale, 4, 0.6, stretch=st)
    m.color(m.mix(m.math("MULTIPLY", fine, 0.35), m.ramp(g, [(0.34, dark), (0.62, color)]), dark))
    m.bump(fine, 0.015, 0.4)
    return m.m


def brass(color="#a9834c", rough=0.28):
    m = Mat("brass", color, rough, Metallic=1.0)
    m.color(m.ramp(m.noise(2.2, 5), [(0.3, shade(color, 0.72)), (0.7, color)]))
    m.bump(m.noise(30, 2), 0.004, 0.3)
    return m.m


def wax(color):
    m = Mat("wax", color, 0.42)
    m.b.inputs["Subsurface Weight"].default_value = 0.55
    m.b.inputs["Subsurface Radius"].default_value = (0.7, 0.42, 0.25)
    m.b.inputs["Subsurface Scale"].default_value = 0.35
    m.bump(m.noise(2.4, 3), 0.02, 0.3)
    return m.m


def glass(color="#ffffff", rough=0.02):
    m = Mat("glass", color, rough, IOR=1.46)
    m.b.inputs["Transmission Weight"].default_value = 1.0
    m.bump(m.noise(1.4, 2), 0.02, 0.25)
    # Let light through for shadows, which would be black without caustics.
    lp = m.n("ShaderNodeLightPath")
    tr = m.n("ShaderNodeBsdfTransparent")
    tr.inputs[0].default_value = hex_lin(color)
    mx = m.n("ShaderNodeMixShader")
    m.l(lp.outputs["Is Shadow Ray"], mx.inputs[0])
    m.l(m.b.outputs[0], mx.inputs[1])
    m.l(tr.outputs[0], mx.inputs[2])
    m.l(mx.outputs[0], m.out.inputs[0])
    return m.m


def liquid(color):
    return glass(color, 0.0)


def matte(color, rough=0.8, bump=0.0):
    m = Mat("matte", color, rough)
    if bump:
        m.bump(m.noise(18, 4), bump, 0.5)
    return m.m


def flame():
    m = Mat("flame", "#ffb45e", 1.0)
    sep = m.n("ShaderNodeSeparateXYZ")
    m.l(m.coord("Generated"), sep.inputs[0])
    m.l(m.ramp(sep.outputs[2], [(0.0, "#6b4a3a"), (0.22, "#ff8a1e"), (0.55, "#ffc04a"), (1.0, "#ff9a2a")]), m.b.inputs["Emission Color"])
    m.b.inputs["Emission Strength"].default_value = 4.2
    return m.m


def fabric(color, kind="linen", accent=None, repeat=60, stripes=None, soft=0.35, slub=0.35):
    """Woven cloth. Uses the UV map, where 1.0 is one full side of the cloth."""
    m = Mat("fabric", color, 0.95)
    uv = m.coord("UV")
    sep = m.n("ShaderNodeSeparateXYZ")
    m.l(uv, sep.inputs[0])
    u, v = sep.outputs[0], sep.outputs[1]
    accent = accent or shade(color, 0.7)

    def sine(sock, freq):
        return m.math("SINE", m.math("MULTIPLY", sock, freq * math.tau))

    tone = m.ramp(m.noise(3.2, 6), [(0.3, shade(color, 0.88 if slub > 0.2 else 0.965)), (0.7, shade(color, 1.06 if slub > 0.2 else 1.02))])
    if stripes:
        val = m.math("ADD", m.math("MULTIPLY", sine(v if stripes[0] == "v" else u, stripes[1]), 0.5), 0.5)
        tone = m.mix(m.ramp(val, [(stripes[2], 0.0), (stripes[2] + 0.03, 1.0)]), tone, accent)

    if kind == "linen":
        weave = m.math("MULTIPLY", sine(u, repeat), sine(v, repeat))
        slubs = m.math("ADD", m.noise(repeat * 0.5, 3, vec=uv, stretch=(0.06, 1.6, 1)), m.noise(repeat * 0.5, 3, vec=uv, stretch=(1.6, 0.06, 1)))
        m.color(m.mix(m.math("MULTIPLY", m.ramp(m.math("MULTIPLY", slubs, 0.5), [(0.42, 0.0), (0.66, 1.0)]), slub), tone, shade(color, 0.74)))
        m.bump(weave, 0.012, 0.7)
        m.bump(slubs, 0.02, 0.6)
    elif kind == "boucle":
        vo = m.n("ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value = repeat * 0.8
        m.l(uv, vo.inputs["Vector"])
        d = m.math("SUBTRACT", 1.0, vo.outputs[0])
        curl = m.math("ADD", d, m.noise(repeat * 1.1, 4, vec=uv))
        m.color(m.mix(m.ramp(d, [(0.3, 1.0), (0.8, 0.0)]), tone, shade(color, 0.86)))
        m.bump(curl, 0.09, 0.9)
    elif kind == "waffle":
        cell = m.math("MAXIMUM", m.math("ABSOLUTE", sine(u, repeat / 2)), m.math("ABSOLUTE", sine(v, repeat / 2)))
        m.color(m.mix(m.ramp(cell, [(0.45, 1.0), (0.95, 0.0)]), tone, shade(color, 0.72)))
        m.bump(cell, 0.09, 0.9)
    elif kind == "velvet":
        m.b.inputs["Sheen Weight"].default_value = 1.0
        m.b.inputs["Sheen Roughness"].default_value = 0.35
        m.b.inputs["Sheen Tint"].default_value = hex_lin(shade(color, 1.7))
        m.color(tone)
        m.bump(m.noise(repeat * 2, 3, vec=uv), 0.008, 0.6)
    elif kind == "knit":
        a = m.math("ABSOLUTE", sine(m.math("ADD", u, m.math("MULTIPLY", m.math("ABSOLUTE", sine(v, repeat * 0.6)), 0.35 / repeat)), repeat / 2))
        m.color(m.mix(m.ramp(a, [(0.0, 1.0), (0.5, 0.0)]), tone, shade(color, 0.66)))
        m.bump(a, 0.09, 0.9)
        m.bump(m.noise(repeat * 1.4, 3, vec=uv), 0.02, 0.5)
    elif kind == "wool":
        m.color(tone)
        m.bump(m.noise(repeat * 1.2, 6, 0.7, vec=uv), 0.05, 0.8)
    if kind != "velvet":
        m.b.inputs["Sheen Weight"].default_value = soft
        m.b.inputs["Sheen Roughness"].default_value = 0.5
    return m.m


# ---------------------------------------------------------------- geometry


def catmull(points, per=14):
    """Smooth curve through points; a third value of 1 keeps a hard corner."""
    pts = [(p[0], p[1], p[2] if len(p) > 2 else 0) for p in points]
    runs, cur = [], [pts[0]]
    for p in pts[1:]:
        cur.append(p)
        if p[2]:
            runs.append(cur)
            cur = [p]
    if len(cur) > 1:
        runs.append(cur)
    out = []
    for run in runs:
        q = [Vector((p[0], p[1])) for p in run]
        q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]
        for i in range(1, len(q) - 2):
            for k in range(per):
                t = k / per
                a, b, c, d = q[i - 1 : i + 3]
                out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
        out.append(Vector((run[-1][0], run[-1][1])))
    clean = [out[0]]
    for p in out[1:]:
        if (p - clean[-1]).length > 1e-4:
            clean.append(p)
    return [Vector((max(0, p.x), p.y)) for p in clean]


def mesh_obj(name, verts, faces, mat=None, uvs=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if uvs:
        layer = me.uv_layers.new(name="UVMap")
        for loop in me.loops:
            layer.data[loop.index].uv = uvs[loop.vertex_index]
    me.update()
    ob = link(bpy.data.objects.new(name, me))
    if mat:
        me.materials.append(mat)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return ob


def spin(name, curve, mat, seg=180, rib=None, wobble=0.0, loc=(0, 0, 0), seed=0.0):
    verts, faces = [], []
    n = len(curve)
    for j in range(seg):
        a = j / seg * math.tau
        for p in curve:
            r = p.x
            if rib and r > 0.02:
                fade = 1.0 if len(rib) < 4 else max(0.0, min(1.0, (p.y - rib[2]) / 0.3)) * max(0.0, min(1.0, (rib[3] - p.y) / 0.3))
                r *= 1 + rib[1] * fade * math.cos(rib[0] * a)
            v = Vector((r * math.cos(a), r * math.sin(a), p.y))
            if wobble:
                k = noise.noise(v * 0.55 + Vector((seed, seed * 2, 3)))
                v.x *= 1 + k * wobble
                v.y *= 1 + k * wobble
            verts.append(v)
    for j in range(seg):
        k = (j + 1) % seg
        for i in range(n - 1):
            faces.append((j * n + i, k * n + i, k * n + i + 1, j * n + i + 1))
    ob = mesh_obj(name, verts, faces, mat)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    ob.location = loc
    return ob


def vessel(name, outer, mat, t=0.06, floor=None, **kw):
    """Hollow turned form from an outside profile, with a rounded lip."""
    c = catmull(outer)
    floor = c[0].y + (floor or t * 1.6)
    inner = []
    for i, p in enumerate(c):
        a, b = c[max(0, i - 1)], c[min(len(c) - 1, i + 1)]
        d = (b - a).normalized()
        q = p + Vector((-d.y, d.x)) * t
        if q.y > floor and q.x > 0.01:
            inner.append(q)
    lip_o, lip_i = c[-1], inner[-1]
    mid, rad = (lip_o + lip_i) / 2, (lip_o - lip_i) / 2
    up = Vector((-rad.y, rad.x))
    lip = [mid + rad * math.cos(x) + up * math.sin(x) for x in (0.4, 0.9, 1.57, 2.2, 2.7)]
    prof = [Vector((0, c[0].y))] + c + lip + inner[::-1] + [Vector((0, inner[0].y))]
    return spin(name, prof, mat, **kw)


def solid(name, outer, mat, per=14, **kw):
    c = catmull(outer, per)
    prof = [Vector((0, c[0].y))] + c + [Vector((0, c[-1].y))]
    return spin(name, prof, mat, **kw)


def box(name, size, mat, loc=(0, 0, 0), bevel=0.04, seg=4, rot=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    me.materials.append(mat)
    ob.location = loc
    ob.rotation_euler.z = rot
    if bevel:
        b = ob.modifiers.new("b", "BEVEL")
        b.width = bevel
        b.segments = seg
        b.limit_method = "NONE"
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    w = ob.modifiers.new("w", "WEIGHTED_NORMAL")
    w.keep_sharp = False
    return ob


def tube(name, pts, radius, mat, taper=None, res=6, cyclic=False):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = res
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
        sp.points[i].radius = 1 if not taper else 1 + (taper - 1) * i / (len(pts) - 1)
    sp.use_endpoint_u = not cyclic
    sp.use_cyclic_u = cyclic
    sp.order_u = 3
    sp.resolution_u = 8
    ob = link(bpy.data.objects.new(name, cu))
    cu.materials.append(mat)
    return ob


def bake_mesh(ob, name=None):
    """Freeze modifiers and simulation into a plain mesh object."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    new = link(bpy.data.objects.new(name or ob.name + "_b", me))
    new.matrix_world = ob.matrix_world.copy()
    bpy.data.objects.remove(ob, do_unlink=True)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return new


def run_sim(frames):
    s = bpy.context.scene
    s.frame_start = 1
    s.frame_end = frames
    for f in range(1, frames + 1):
        s.frame_set(f)


def cushion(name, w, h, mat, puff=1.0, seed=0, flange=0.0):
    """Two sewn sheets blown up with cloth pressure, so creases are real."""
    n = 64
    nx, ny = n, max(12, int(n * h / w))
    verts, faces, uvs = [], [], []
    idx = {}
    for side in (0, 1):
        for j in range(ny + 1):
            for i in range(nx + 1):
                edge = i in (0, nx) or j in (0, ny)
                if side and edge:
                    idx[side, i, j] = idx[0, i, j]
                    continue
                idx[side, i, j] = len(verts)
                fu, fv = 2 * i / nx - 1, 2 * j / ny - 1
                bow = 0.052 * min(w, h)
                x = fu * (w / 2 + bow * (1 - fv * fv) ** 1.0 - bow * 0.45)
                y = fv * (h / 2 + bow * (1 - fu * fu) ** 1.0 - bow * 0.45)
                bulge = 0.12 * (1 - (2 * i / nx - 1) ** 4) * (1 - (2 * j / ny - 1) ** 4)
                k = noise.noise(Vector((x, y, seed * 3.1 + side * 9))) * 0.05
                verts.append(((x), (y), (bulge + k * (0 if edge else 1)) * (1 if side == 0 else -1)))
                uvs.append((i / nx, j / ny * h / w))
    for side in (0, 1):
        for j in range(ny):
            for i in range(nx):
                q = (idx[side, i, j], idx[side, i + 1, j], idx[side, i + 1, j + 1], idx[side, i, j + 1])
                faces.append(q if side == 0 else q[::-1])
    ob = mesh_obj(name, verts, faces, mat, uvs)
    cl = ob.modifiers.new("cloth", "CLOTH")
    st = cl.settings
    st.quality = 6
    st.mass = 0.3
    st.tension_stiffness = st.compression_stiffness = 20
    st.shear_stiffness = 8
    st.bending_stiffness = 1.2
    st.use_pressure = True
    st.uniform_pressure_force = 1.5 * puff
    st.shrink_min = -0.02
    st.effector_weights.gravity = 0
    cl.collision_settings.use_collision = False
    run_sim(46)
    ob = bake_mesh(ob, name)
    sub = ob.modifiers.new("s", "SUBSURF")
    sub.levels = sub.render_levels = 2
    return ob


def grid_cloth(name, w, h, mat, loc, res=0.12, rot=0.0):
    nx, ny = int(w / res), int(h / res)
    verts, uvs, faces = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            verts.append(((i / nx - 0.5) * w, (j / ny - 0.5) * h, noise.noise(Vector((i * 0.09, j * 0.09, 1))) * 0.06))
            uvs.append((i / nx, j / ny * h / w))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    ob = mesh_obj(name, verts, faces, mat, uvs)
    ob.location = loc
    ob.rotation_euler.z = rot
    return ob


def drape(ob, colliders, frames=70, thick=0.05, stiff=0.6, self_collide=True):
    for c in colliders:
        md = c.modifiers.new("col", "COLLISION")
        c.collision.thickness_outer = 0.03
        c.collision.cloth_friction = 40
    cl = ob.modifiers.new("cloth", "CLOTH")
    st = cl.settings
    st.quality = 8
    st.mass = 0.4
    st.air_damping = 2
    st.tension_stiffness = st.compression_stiffness = 15
    st.shear_stiffness = 5
    st.bending_stiffness = stiff
    cs = cl.collision_settings
    cs.distance_min = 0.04
    cs.collision_quality = 4
    cs.use_self_collision = self_collide
    cs.self_distance_min = 0.04
    run_sim(frames)
    out = bake_mesh(ob, ob.name)
    so = out.modifiers.new("t", "SOLIDIFY")
    so.thickness = thick
    so.offset = 1
    sm = out.modifiers.new("s", "SUBSURF")
    sm.levels = sm.render_levels = 2
    return out


def folded(name, w, d, layers, th, mat, fringe=None, seed=0):
    """A blanket folded back and forth; the soft folds face the camera."""
    path = []
    step = th * 1.12
    for k in range(layers):
        z = k * step + th / 2
        s = 1 if k % 2 == 0 else -1
        half = d / 2 - 0.03 * k
        for i in range(27):
            t = i / 26
            path.append((s * (-half + 2 * half * t), z))
        if k < layers - 1:
            for i in range(1, 8):
                a = math.pi * i / 8
                path.append((s * (half + step / 2 * math.sin(a)), z + step / 2 - step / 2 * math.cos(a)))
    length = [0.0]
    for a, b in zip(path, path[1:]):
        length.append(length[-1] + math.dist(a, b))
    nx = 60
    verts, uvs, faces = [], [], []
    for j, (y, z) in enumerate(path):
        for i in range(nx + 1):
            x = (i / nx - 0.5) * w
            k = noise.noise(Vector((x * 0.6, y * 0.6, z * 1.5 + seed)))
            edge = noise.noise(Vector((z * 3, y * 0.4, seed + 5))) * 0.12
            sag = -0.03 * (2 * abs(i / nx - 0.5)) ** 3 * z
            verts.append((x + edge * (2 * i / nx - 1), y + k * 0.05, z + k * 0.05 * min(1, z / th) + sag))
            uvs.append((i / nx, length[j] / w))
    for j in range(len(path) - 1):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    ob = mesh_obj(name, verts, faces, mat, uvs)
    so = ob.modifiers.new("t", "SOLIDIFY")
    so.thickness = th * 0.86
    so.offset = 0
    so.use_even_offset = True
    bv = ob.modifiers.new("b", "BEVEL")
    bv.width = th * 0.3
    bv.segments = 3
    bv.limit_method = "ANGLE"
    bv.angle_limit = math.radians(60)
    parts = [ob]
    if fringe:
        rnd = random.Random(seed)
        for side in (0, nx):
            for j in range(0, len(path) - 1, 2):
                base = Vector(verts[j * (nx + 1) + side])
                sx = -1 if side == 0 else 1
                ln = fringe * rnd.uniform(0.8, 1.15)
                pts = [base, base + Vector((sx * ln * 0.45, rnd.uniform(-0.04, 0.04), -0.03)), base + Vector((sx * ln * 0.85, rnd.uniform(-0.08, 0.08), -0.06 - rnd.random() * 0.1))]
                pts = [Vector((p.x, p.y, max(0.03, p.z))) for p in pts]
                parts.append(tube("fr", pts, 0.028, mat, taper=0.6, res=2))
    return parts


def leaf_branch(base, height, lean, mat_stem, mat_leaf, seed=0, leaves=16, size=0.42):
    """A dry branch with folded oval leaves."""
    rnd = random.Random(seed)
    base = Vector(base)
    pts = []
    for i in range(8):
        t = i / 7
        pts.append(base + Vector((lean[0] * t**1.6 + rnd.uniform(-0.05, 0.05) * t, lean[1] * t**1.6 + rnd.uniform(-0.05, 0.05) * t, height * t)))
    tube("stem", pts, 0.035, mat_stem, taper=0.35, res=3)
    for k in range(leaves):
        t = 0.32 + 0.68 * k / leaves
        f = t * 7
        i = min(6, int(f))
        p = pts[i].lerp(pts[i + 1], f - i)
        ang = k * 2.4 + rnd.uniform(-0.4, 0.4)
        d = Vector((math.cos(ang), math.sin(ang), rnd.uniform(0.25, 0.8))).normalized()
        side = d.cross(Vector((0, 0, 1))).normalized()
        up = side.cross(d)
        L = size * rnd.uniform(0.7, 1.25) * (1.15 - 0.4 * t)
        vs, fs = [], []
        m = 8
        for a in range(m + 1):
            s = a / m
            wd = L * 0.24 * math.sin(math.pi * s**0.8)
            c = p + d * L * s - up * (L * 0.35 * s * s) + d * 0.03
            vs += [c - side * wd + up * wd * 0.35, c, c + side * wd + up * wd * 0.35]
        for a in range(m):
            b = a * 3
            fs += [(b, b + 1, b + 4, b + 3), (b + 1, b + 2, b + 5, b + 4)]
        mesh_obj("leaf", vs, fs, mat_leaf)


def cyclorama(color, texture=0.5):
    """Seamless curved backdrop."""
    prof = [(-60, 0)]
    r, back = 6.0, 9.0
    for i in range(25):
        a = math.pi / 2 * i / 24
        prof.append((back + r * math.sin(a), r - r * math.cos(a)))
    prof.append((back + r, 80))
    verts, faces = [], []
    for y, z in prof:
        verts += [(-90, y, z), (90, y, z)]
    for i in range(len(prof) - 1):
        a = i * 2
        faces.append((a, a + 1, a + 3, a + 2))
    return mesh_obj("cyc", verts, faces, plaster(color, texture, 0.25))


def studio(backdrop, key=1.0, warm="#fff1e0"):
    """The one light every product is shot in: low sun from the left."""
    cyclorama(backdrop)
    world("#ece6dd", 0.62)
    area((-15, -9, 13), (0, 0, 1.2), 3.2, 6600 * key, warm)
    area((13, -12, 9), (0, 0, 1.5), 12, 900 * key, "#f1ebe2")


def move(obs, loc=(0, 0, 0), rot=(0, 0, 0)):
    m = Matrix.Translation(loc) @ Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")
    for o in obs if isinstance(obs, (list, tuple)) else [obs]:
        o.matrix_world = m @ o.matrix_basis
    return obs


def drop_to_floor(ob, z=0.0):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    low = min((ob.matrix_world @ v.co).z for v in me.vertices)
    ev.to_mesh_clear()
    ob.location.z += z - low
    return ob
