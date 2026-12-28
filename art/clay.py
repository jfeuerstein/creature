"""Slackwater clay kit: sculpt hand-made looking shapes in Blender and export them for the game.

Run through tools/blender.sh. Units while sculpting are metres on a tabletop set: the explorer is 0.17 tall.
Export multiplies by 10, so the explorer is 1.7 units in the game. Models face -Y in Blender, +Z in the game.

A sculpt is a list of parts. Shape helpers return one object each:
  ell      ball or ellipsoid            block   rounded box (tx, ty < 1 pinch the top: roofs)
  sweep    sausage along a smooth path  lathe   turned form from (radius, height) points
Every helper takes a material from clay('#hex', gloss=0..1) or glow('#hex') or glass('#hex').
"""
import bpy, bmesh, math, random, os, sys
import numpy as np
from mathutils import Vector, noise, Matrix, Quaternion, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCALE = 10.0


def lin(h):
    h = h.lstrip('#')
    return [(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))]


# ---------------------------------------------------------------- materials
_M = {}


def _mat(kind, hexv, gloss=0.0, extra=0.0):
    k = (kind, hexv, round(gloss, 2), extra)
    if k in _M and _M[k].name in bpy.data.materials:
        return _M[k]
    m = bpy.data.materials.new(f'{kind}_{hexv.strip("#")}_{int(gloss*100)}')
    m.use_nodes = True
    m['kind'] = kind; m['hex'] = hexv; m['gloss'] = gloss; m['extra'] = extra
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*lin(hexv), 1)
    b.inputs['Roughness'].default_value = .72 - .55 * gloss
    if kind == 'glow':
        b.inputs['Emission Color'].default_value = (*lin(hexv), 1); b.inputs['Emission Strength'].default_value = 4 * (extra or 1)
    if kind == 'glass':
        b.inputs['Alpha'].default_value = .35
    _M[k] = m
    return m


def clay(hexv, gloss=0.0): return _mat('clay', hexv, gloss)          # gloss .3 damp, .6 glazed, 1 eyes and beads
def glow(hexv, power=1.0): return _mat('glow', hexv, 0, power)       # windows, lamps, lures
def glass(hexv='#DFF3EE'): return _mat('glass', hexv, .9)            # tanks, bubbles, jellyfish bells
WHITE = '#F6F1E6'; BLACK = '#120F10'
def eye_white(): return clay(WHITE, .9)
def eye_black(): return clay(BLACK, 1.0)


# ---------------------------------------------------------------- hand finish
def _finish(name, bm, mat, lump=.0012, freq=38, dents=4, dent=.002, dr=.014, seed=0):
    r = random.Random(name + str(seed)); bm.normal_update()
    off = Vector((r.random() * 50, r.random() * 50, r.random() * 50))
    vs = list(bm.verts); N = [v.normal.copy() for v in vs]; P = [v.co.copy() for v in vs]
    ds = [(P[r.randrange(len(P))].copy(), dr * r.uniform(.7, 1.4), dent * r.uniform(.5, 1.2)) for _ in range(dents)]
    for v, p, n in zip(vs, P, N):
        a = noise.noise(p * freq + off) * lump + noise.noise(p * freq * 2.7 + off) * lump * .45
        for c, rad, am in ds:
            q = (p - c).length / rad
            if q < 1: a -= am * (1 - q * q) ** 2
            elif q < 1.35: a += am * .28 * math.sin((q - 1) / .35 * math.pi)
        v.co = p + n * a
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(mat)
    return o


def _cr(a, b, c, d, t): return .5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)


def ell(name, loc, rad, mat, rot=(0, 0, 0), sub=4, power=1.0, **k):
    """ellipsoid. power < 1 makes it boxier (0.6 is a cushion)."""
    if isinstance(rad, (int, float)): rad = (rad,) * 3
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); R = Euler(rot).to_matrix()
    for v in bm.verts:
        c = v.co
        if power != 1: c = Vector([math.copysign(abs(x) ** power, x) for x in c])
        v.co = R @ Vector((c.x * rad[0], c.y * rad[1], c.z * rad[2])) + Vector(loc)
    m = min(rad)
    k.setdefault('lump', min(.0012, m * .05)); k.setdefault('dent', min(.002, m * .08)); k.setdefault('dr', max(.004, m * .55)); k.setdefault('dents', 4 if m > .008 else 0)
    return _finish(name, bm, mat, **k)


def sweep(name, pts, rads, mat, seg=20, per=9, flat=1.0, cap=True, **k):
    """sausage of clay along a smooth path. rads: one number or one per point. flat squashes it."""
    pts = [Vector(p) for p in pts]
    if isinstance(rads, (int, float)): rads = [rads] * len(pts)
    P, R = [], []; n = len(pts)
    for i in range(n - 1):
        q = [pts[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]; w = [rads[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]
        for j in range(per): P.append(_cr(*q, j / per)); R.append(max(1e-5, _cr(*w, j / per)))
    P.append(pts[-1]); R.append(rads[-1])
    if cap:
        t0 = (P[0] - P[1]).normalized(); t1 = (P[-1] - P[-2]).normalized(); r0, r1 = R[0], R[-1]; e = 5
        A = [math.pi / 2 * (1 - i / e) * .98 for i in range(e)]; B = [math.pi / 2 * (i / e) * .98 for i in range(1, e + 1)]
        P = [P[0] + t0 * r0 * math.sin(a) for a in A] + P + [P[-1] + t1 * r1 * math.sin(a) for a in B]
        R = [r0 * math.cos(a) for a in A] + R + [r1 * math.cos(a) for a in B]
    bm = bmesh.new(); rings = []; up = Vector((0, 0, 1)); T = (P[1] - P[0]).normalized()
    if abs(T.dot(up)) > .9: up = Vector((0, 1, 0))
    U = (up - T * up.dot(T)).normalized()
    for i, p in enumerate(P):
        T2 = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); U = (T.rotation_difference(T2) @ U).normalized(); T = T2; V = T.cross(U)
        rings.append([bm.verts.new(p + (U * math.cos(2 * math.pi * s / seg) * flat + V * math.sin(2 * math.pi * s / seg)) * R[i]) for s in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for s in range(seg): bm.faces.new((a[s], a[(s + 1) % seg], b[(s + 1) % seg], b[s]))
    if cap: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = max(rads); k.setdefault('lump', min(.0012, m * .06)); k.setdefault('dent', min(.0015, m * .1)); k.setdefault('dr', max(.004, m * .8)); k.setdefault('dents', 2 if m > .005 else 0)
    return _finish(name, bm, mat, **k)


def ring(name, center, r, thick, mat, rot=(0, 0, 0), n=20, wob=0.0, **k):
    """closed loop of clay: brims, bands, rims"""
    R = Euler(rot).to_matrix(); rx, ry = (r, r) if isinstance(r, (int, float)) else r
    pts = [R @ Vector((rx * math.cos(i * 2 * math.pi / n), ry * math.sin(i * 2 * math.pi / n), wob * math.sin(i * 3))) + Vector(center) for i in range(n + 1)]
    return sweep(name, pts, thick, mat, per=4, seg=12, cap=False, **k)


def lathe(name, prof, mat, loc=(0, 0, 0), rot=(0, 0, 0), seg=40, per=6, **k):
    """turned form. prof is [(radius, height), ...] from the bottom centre outward and up. Close it for solid forms."""
    pr = []; n = len(prof)
    for i in range(n - 1):
        q = [Vector(prof[max(0, min(n - 1, i + j))]) for j in (-1, 0, 1, 2)]
        for j in range(per): pr.append(_cr(*q, j / per))
    pr.append(Vector(prof[-1])); R = Euler(rot).to_matrix(); bm = bmesh.new(); rings = []
    for r, z in pr: rings.append([bm.verts.new(R @ Vector((max(r, 1e-5) * math.cos(2 * math.pi * s / seg), max(r, 1e-5) * math.sin(2 * math.pi * s / seg), z)) + Vector(loc)) for s in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for s in range(seg): bm.faces.new((a[s], a[(s + 1) % seg], b[(s + 1) % seg], b[s]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = max(p[0] for p in prof); k.setdefault('lump', min(.0016, m * .03)); k.setdefault('dent', min(.0024, m * .05)); k.setdefault('dr', max(.004, m * .3)); k.setdefault('dents', 5 if m > .01 else 0)
    return _finish(name, bm, mat, **k)


def block(name, loc, size, mat, tx=1.0, ty=1.0, rot=(0, 0, 0), round_=.22, cuts=7, **k):
    """rounded box standing on loc. tx, ty scale the top face (0.05 makes a ridge)."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=cuts, use_grid_fill=True)
    if isinstance(rot, (int, float)): rot = (0, 0, rot)
    R = Euler(rot).to_matrix(); s = Vector(size) * .5; rr = round_ * min(s)
    for v in bm.verts:
        c = v.co; h = (c.z + 1) / 2; q = Vector((c.x * s.x, c.y * s.y, c.z * s.z)); inn = Vector([max(-a + rr, min(a - rr, b)) for a, b in zip(s, q)]); d = q - inn
        if d.length > 0: q = inn + d.normalized() * rr
        q.x *= 1 + (tx - 1) * h; q.y *= 1 + (ty - 1) * h; q.z += s.z; v.co = R @ q + Vector(loc)
    m = min(size); k.setdefault('lump', min(.0016, m * .05)); k.setdefault('dent', min(.0024, m * .07)); k.setdefault('dr', max(.005, m * .4)); k.setdefault('dents', 4 if m > .015 else 0)
    return _finish(name, bm, mat, **k)


def move(objs, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """place finished parts as a group (bakes into the mesh)"""
    if not isinstance(objs, (list, tuple)): objs = [objs]
    M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*((s,) * 3 if isinstance(s, (int, float)) else s), 1))
    for o in objs: o.data.transform(M)
    return objs


def eyes(prefix, at, r, look=(0, -1, 0), gap=None, lid=None, pupil=.45, mat=None):
    """a pair of bead eyes. at = right-hand eye centre; the left one mirrors in x. lid = hex for a sleepy lid."""
    o = []; d = Vector(look).normalized()
    for s in (-1, 1):
        c = Vector((s * abs(at[0]), at[1], at[2])); dd = Vector((d.x + s * .0, d.y, d.z)).normalized()
        o.append(ell(f'{prefix}w{s}', c, r, mat or eye_white(), sub=3, dents=0, lump=r * .015))
        o.append(ell(f'{prefix}p{s}', c + dd * r * .74, (r * pupil, r * .36, r * pupil * 1.1), eye_black(), sub=3, dents=0, lump=0))
        if lid: o.append(ell(f'{prefix}l{s}', c + Vector((0, -r * .04, r * .26)), (r * 1.07, r * 1.06, r * .84), clay(lid), rot=(.12, 0, 0), sub=3, dents=0, lump=r * .02))
    return o


# ---------------------------------------------------------------- export
def _tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)


def _area(o): return sum(p.area for p in o.data.polygons)


def _color(o):
    """vertex colour = base colour with hand-mixed unevenness; alpha = gloss"""
    me = o.data; A = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); m = me.materials[0] if me.materials else clay('#cccccc')
    n = len(me.vertices); out = np.ones((n, 4), np.float32); kinds = {}
    vm = np.zeros(n, int)
    for p in me.polygons:
        for v in p.vertices: vm[v] = p.material_index
    for i, v in enumerate(me.vertices):
        mm = me.materials[vm[i]]; c = lin(mm['hex']); t = 1 + .16 * noise.noise(v.co * 60) + .07 * noise.noise(v.co * 240)
        if mm['gloss'] > .85: t = 1
        out[i, :3] = [min(1, x * t) for x in c]; out[i, 3] = mm['gloss']
    A.data.foreach_set('color', out.ravel()); return A


def _ao(objs, dist):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.use_denoising = False
    if not s.world: s.world = bpy.data.worlds.new('w')
    s.world.light_settings.distance = dist; s.render.bake.target = 'VERTEX_COLORS'
    for o in objs:
        a = o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = a
    for q in bpy.context.selected_objects: q.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.bake(type='AO')
    for o in objs:
        n = len(o.data.vertices); a = np.empty(n * 4, np.float32); c = np.empty(n * 4, np.float32)
        o.data.color_attributes['AO'].data.foreach_get('color', a); C = o.data.color_attributes['Col']; C.data.foreach_get('color', c)
        a = a.reshape(-1, 4)[:, :1]; c = c.reshape(-1, 4); k = .34 + .66 * np.clip(a, 0, 1) ** 1.15
        warm = np.array([[1.0, .93, .88]]); c[:, :3] *= np.where(k < .98, k * (warm ** (1 - k)), k); C.data.foreach_set('color', c.ravel().astype(np.float32))
        o.data.color_attributes.remove(o.data.color_attributes['AO'])


def _join(objs, name):
    for q in bpy.context.selected_objects: q.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name; return o


class Asset:
    """One exported thing. parts maps a node name to its pivot and pieces:
        Asset('pell', {'body': (None, [...]), 'head': ((0, -.04, .07), [...]), 'armR': ((.04, -.05, .04), [...])}, tris=6000)
    'body' is the root piece; everything else hangs from the root and turns about its pivot.
    A name like 'mouth_o' is a replacement part: the game shows one mouth_* at a time.
    parents={'handR': 'armR'} nests a node under another."""

    def __init__(self, name, parts, tris=3000, ao=.03, parents=None):
        if isinstance(parts, (list, tuple)): parts = {'body': (None, parts)}
        self.name, self.parts, self.tris, self.ao, self.parents = name, parts, tris, ao, parents or {}


def export(filename, assets, preview=True):
    """decimate, colour, bake soft shadow, build nodes, write public/models/<filename>.glb"""
    roots = []; report = []
    for A in assets:
        flat = [o for _, (_, objs) in A.parts.items() for o in objs]; w = [math.sqrt(_area(o)) + .004 for o in flat]; tot = sum(w)
        for o, wi in zip(flat, w):
            t = _tris(o); goal = max(28, A.tris * wi / tot)
            if t > goal * 1.05:
                src = o.copy(); src.data = o.data.copy(); bpy.context.collection.objects.link(src)
                d = o.modifiers.new('d', 'DECIMATE'); d.ratio = goal / t
                for q in bpy.context.selected_objects: q.select_set(False)
                o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
                for p in o.data.polygons: p.use_smooth = True
                n = o.modifiers.new('n', 'DATA_TRANSFER'); n.object = src; n.use_loop_data = True; n.data_types_loops = {'CUSTOM_NORMAL'}; n.loop_mapping = 'POLYINTERP_NEAREST'
                bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(src)
            _color(o)
        others = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o not in flat]
        for o in others: o.hide_render = True
        for o in flat: o.hide_render = False
        # replacement parts would shade each other: hide all but the first of each family
        fam = {}
        for pn, (_, objs) in A.parts.items():
            if '_' in pn: fam.setdefault(pn.split('_')[0], []).append(objs)
        alt = [o for v in fam.values() for objs in v[1:] for o in objs]
        for o in alt: o.hide_render = True
        _ao([o for o in flat if o not in alt], A.ao)
        for o in alt: o.hide_render = False
        root = bpy.data.objects.new(A.name, None); bpy.context.collection.objects.link(root); nodes = {}
        for pn, (piv, objs) in A.parts.items():
            groups = {}
            for o in objs: groups.setdefault(o.data.materials[0]['kind'], []).append(o)
            holder = bpy.data.objects.new(f'{A.name}.{pn}', None); bpy.context.collection.objects.link(holder); piv = Vector(piv or (0, 0, 0)); nodes[pn] = (holder, piv)
            for kind, gs in groups.items():
                e = max((g.data.materials[0]['extra'] or 1) for g in gs); j = _join(gs, f'{A.name}.{pn}.{kind}'); j.data.transform(Matrix.Translation(-piv)); j.data.transform(Matrix.Scale(SCALE, 4))
                mt = bpy.data.materials.get(f'{kind}') or bpy.data.materials.new(kind); j.data.materials.clear(); j.data.materials.append(mt)
                for p in j.data.polygons: p.material_index = 0
                j.parent = holder
                if kind == 'glow': j['power'] = e
        for pn, (h, piv) in nodes.items():
            par = A.parents.get(pn)
            if par: h.parent = nodes[par][0]; h.location = (piv - nodes[par][1]) * SCALE
            else: h.parent = root; h.location = piv * SCALE
        roots.append(root); allm = [c for h, _ in nodes.values() for c in h.children if c.type == 'MESH']
        bpy.context.view_layer.update(); bb = [c.matrix_world @ Vector(v) for c in allm for v in c.bound_box]
        report.append((A.name, sum(_tris(c) for c in allm), [round(max(b[i] for b in bb) - min(b[i] for b in bb), 2) for i in range(3)], round(min(b[2] for b in bb), 2), len(allm)))
    for q in bpy.context.selected_objects: q.select_set(False)
    def sel(o):
        o.hide_render = False; o.select_set(True)
        for c in o.children: sel(c)
    for r in roots: sel(r)
    out = os.path.join(ROOT, 'art', 'build', filename + '.glb'); os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_yup=True, export_vertex_color='NAME', export_vertex_color_name='Col', export_all_vertex_colors=False, export_extras=True, export_materials='EXPORT', export_texcoords=False, export_animations=False)
    for n, t, sz, z0, m in report: print(f'ASSET {n:24s} {t:6d} tris  size x{sz[0]} y{sz[1]} z{sz[2]}  base {z0}  meshes {m}')
    print('WROTE', out, os.path.getsize(out) // 1024, 'KB before packing')
