"""Extra hand tools for the people pack: fused skins, pieces pressed onto a surface, real eyelids, mouth sets.
Everything here sits on top of art/clay.py and is used only by art/people*.py."""
from clay import *
import clay as K
from mathutils.bvhtree import BVHTree

PI = math.pi
V = Vector


# ---------------------------------------------------------------- fused skins
def _mod(o, kind, **kw):
    m = o.modifiers.new('m', kind)
    for k, v in kw.items(): setattr(m, k, v)
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='m')


def fuse(name, objs, mat=None, vox=.0013, smooth=6, lump=.0007, dents=5, dent=.0012, dr=.012, freq=38, seed=0):
    """press several pieces together and rub the joins away: one skin"""
    mat = mat or objs[0].data.materials[0]; o = K._join(objs, name)
    _mod(o, 'REMESH', mode='VOXEL', voxel_size=vox); _mod(o, 'SMOOTH', factor=.5, iterations=smooth)
    bm = bmesh.new(); bm.from_mesh(o.data); bpy.data.objects.remove(o)
    return K._finish(name, bm, mat, lump=lump, dents=dents, dent=dent, dr=dr, freq=freq, seed=seed)


def dabs(obj, spots, mat):
    """second colour worked into a skin: spots = [(point, radius)]"""
    obj.data.materials.append(mat); i = len(obj.data.materials) - 1
    for p in obj.data.polygons:
        c = V(p.center)
        for q, r in spots:
            if (c - V(q)).length < r * (1 + .25 * noise.noise(c * 160)): p.material_index = i
    return obj


def bite(obj, p, r, mat, rot=(0, 0, 0)):
    """knock a piece out of a rim; the raw clay of the break shows"""
    c = ell('cut', p, r, mat, rot=rot, sub=3, dents=0, lump=min(r) * .22 if not isinstance(r, (int, float)) else r * .22, freq=150)
    m = obj.modifiers.new('m', 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.material_mode = 'TRANSFER'
    for q in bpy.context.selected_objects: q.select_set(False)
    obj.select_set(True); bpy.context.view_layer.objects.active = obj; bpy.ops.object.modifier_apply(modifier='m'); bpy.data.objects.remove(c)
    mi = len(obj.data.materials) - 1; a = bmesh.new(); a.from_mesh(obj.data); b = a.copy()
    bmesh.ops.delete(a, geom=[f for f in a.faces if f.material_index == mi], context='FACES'); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index != mi], context='FACES')
    ce = sum((v.co for v in b.verts), V()) / max(1, len(b.verts))
    for v in b.verts: v.co = ce + (v.co - ce) * 1.05
    for f in b.faces: f.material_index = 0
    a.to_mesh(obj.data); a.free(); obj.data.materials.pop(index=mi)
    for f in obj.data.polygons: f.use_smooth = True; f.material_index = 0
    return [obj, fine(K._finish('break', b, mat, dents=0, lump=.0002), 2.5)]


def bend(objs, fn):
    """reshape finished pieces with fn(co) -> co"""
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
        for v in o.data.vertices: v.co = fn(v.co.copy())
        o.data.update()
    return objs


# ---------------------------------------------------------------- pressing things onto a surface
class Surf:
    def __init__(s, *objs):
        vs, fs = [], []
        for o in objs:
            b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [[b + i for i in p.vertices] for p in o.data.polygons]
        s.t = BVHTree.FromPolygons(vs, fs)

    def ray(s, o, d):
        p, n, _, _ = s.t.ray_cast(V(o), V(d).normalized())
        if p is None: p, n, _, _ = s.t.find_nearest(V(o))
        if n.dot(V(d)) > 0: n = -n
        return p, n

    def near(s, p):
        q, n, _, _ = s.t.find_nearest(V(p)); return q, n


class Face:
    """a flat sheet in front of a surface. at(x, y) finds the skin behind it. d points out of the skin."""

    def __init__(s, surf, c, d=(0, -1, 0), up=(0, 0, 1), roll=0.0):
        s.s, s.c, s.d = surf, V(c), V(d).normalized(); s.u = V(up).cross(s.d).normalized(); s.v = s.d.cross(s.u).normalized()
        if roll: q = Quaternion(s.d, roll); s.u = q @ s.u; s.v = q @ s.v
        s.p0, s.n0 = s.at(0, 0)

    def at(s, x, y, lift=0.0):
        p, n = s.s.ray(s.c + s.u * x + s.v * y + s.d * .12, -s.d); return p + n * lift, n

    def pt(s, x, y, lift=0.0): return s.at(x, y, lift)[0]


def _grid(name, rows, mat, closed=False, lump=.0002):
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(R, R[1:]):
        n = len(a)
        for i in range(n if closed else n - 1): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); return bm


def _orient(bm, out):
    bm.normal_update(); s = sum(f.normal.dot(V(out)) * f.calc_area() for f in bm.faces)
    if s < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)


def pad(name, F, outline, mat, lift=.0014, sink=.0008, seg=28, rings=5, c=(0, 0), rot=0.0, lump=.0002, k=4):
    """flat pellet of clay pressed on. outline: (rx, ry), or f(angle) -> radius."""
    f = outline if callable(outline) else (lambda a, rx=outline[0], ry=outline[1]: 1 / math.sqrt((math.cos(a) / rx) ** 2 + (math.sin(a) / ry) ** 2))
    rows = [[F.at(*c, lift)[0]] * seg]
    for j in range(1, rings + 1):
        t = j / rings; row = []
        for i in range(seg):
            a = 2 * PI * i / seg; r = f(a) * (t if j < rings else 1.03); l = lift * (1 - t ** k) - (sink if j == rings else 0)
            row.append(F.at(c[0] + r * math.cos(a + rot), c[1] + r * math.sin(a + rot), l)[0])
        rows.append(row)
    bm = _grid(name, rows, mat, closed=True); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7); _orient(bm, F.d)
    return K._finish(name, bm, mat, lump=lump, dents=0)


def lens(name, F, top, bot, x0, x1, mat, lift=.001, sink=.0006, nx=14, ny=4, lump=.0001, k=6):
    """shape between two curves top(t) and bot(t), t from -1 to 1: mouths, teeth, bibs"""
    rows = []
    for j in range(ny + 1):
        u = j / ny; row = []
        for i in range(nx + 1):
            t = -1 + 2 * i / nx; x = x0 + (x1 - x0) * i / nx; y = bot(t) + (top(t) - bot(t)) * u
            e = max(abs(2 * u - 1), abs(t)); row.append(F.at(x, y, lift * (1 - e ** k) - (sink if e > .999 else 0))[0])
        rows.append(row)
    bm = _grid(name, rows, mat); _orient(bm, F.d); return K._finish(name, bm, mat, lump=lump, dents=0)


def ribbon(name, surf, pts, width, mat, lift=.0016, sink=.0008, per=6, closed=False, lump=.0003, across=5, jit=0.0, seed=1):
    """strap, band or stripe that hugs a surface. pts are near the surface. width: number or list."""
    P = [V(p) for p in pts]; n = len(P); W = width if isinstance(width, (list, tuple)) else [width] * n; path, wid = [], []; r = random.Random(name + str(seed))
    for i in range(n if closed else n - 1):
        g = (lambda j: j % n) if closed else (lambda j: max(0, min(n - 1, j)))
        for j in range(per): path.append(_crv([P[g(i + a)] for a in (-1, 0, 1, 2)], j / per)); wid.append(_crv([W[g(i + a)] for a in (-1, 0, 1, 2)], j / per))
    if not closed: path.append(P[-1]); wid.append(W[-1])
    m = len(path); rows = []; hit = [surf.near(p) for p in path]
    for i, (p, nn) in enumerate(hit):
        a = hit[(i - 1) % m if closed else max(0, i - 1)][0]; b = hit[(i + 1) % m if closed else min(m - 1, i + 1)][0]
        t = (b - a).normalized(); side = t.cross(nn).normalized(); row = []; w = wid[i] * (1 + jit * r.uniform(-1, 1))
        for s in range(across):
            e = -1 + 2 * s / (across - 1); q, n2 = surf.near(p + side * e * w * .5 + nn * .0005); end = (not closed) and i in (0, m - 1)
            row.append(q + n2 * (-sink if abs(e) > .99 or end else lift * (1 - abs(e) ** 5)))
        rows.append(row)
    if closed: rows.append(rows[0])
    bm = _grid(name, rows, mat); _orient_near(bm, surf); return K._finish(name, bm, mat, lump=lump, dents=0)


def _orient_near(bm, surf):
    bm.normal_update(); s = 0
    for f in bm.faces: s += f.normal.dot(surf.near(f.calc_center_median())[1]) * f.calc_area()
    if s < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)


def _crv(q, t): return K._cr(*q, t)


def roll(name, pts, r, mat, seg=6, per=2, flat=1.0, end=.7, **k):
    """a light sausage with pointed ends, for lips, lashes, whiskers and wires"""
    P = [V(p) for p in pts]; n = len(P); R = list(r) if isinstance(r, (list, tuple)) else [r] * n
    a = P[0] + (P[0] - P[1]).normalized() * R[0] * end; b = P[-1] + (P[-1] - P[-2]).normalized() * R[-1] * end; k.setdefault('dents', 0); k.setdefault('lump', 0)
    return keep(sweep(name, [a] + P + [b], [R[0] * .12] + R + [R[-1] * .12], mat, seg=seg, per=per, flat=flat, cap=False, **k))


def hoop(name, c, r, th, mat, rot=(0, 0, 0), n=18, seg=6, **k):
    """light closed ring: spectacles, buttonholes, small rims"""
    M = Euler(rot).to_matrix(); rx, ry = (r, r) if isinstance(r, (int, float)) else r; k.setdefault('dents', 0); k.setdefault('lump', 0)
    return keep(sweep(name, [V(c) + M @ V((rx * math.cos(2 * PI * i / n), ry * math.sin(2 * PI * i / n), 0)) for i in range(n + 1)], th, mat, per=1, seg=seg, cap=False, **k))


def wire(name, surf, pts, r, mat, per=5, lift=.0002, **k):
    """thin roll or scratch that follows the surface"""
    P = [V(p) for p in pts]; n = len(P); Q = [_crv([P[max(0, min(n - 1, i + a))] for a in (-1, 0, 1, 2)], j / per) for i in range(n - 1) for j in range(per)] + [P[-1]]
    m = len(Q); rr = r if isinstance(r, (list, tuple)) else [r * (.5 + .55 * math.sin(PI * (i + .4) / m)) for i in range(m)]; H = [surf.near(q) for q in Q]
    k.setdefault('dents', 0); k.setdefault('lump', 0); k.setdefault('seg', 6); return sweep(name, [p + n * lift for p, n in H], rr, mat, per=1, **k)


def stud(name, surf, p, r, mat, d=None, flat=.55, sub=2, out=.2, **k):
    """button, badge or freckle sitting on the surface nearest p"""
    q, n = surf.near(p) if d is None else surf.ray(p, d); r = (r, r) if isinstance(r, (int, float)) else r; rot = V((0, 0, 1)).rotation_difference(n).to_euler()
    k.setdefault('dents', 0); return ell(name, q + n * r[0] * out * flat, (r[0], r[1], r[0] * flat), mat, rot=rot, sub=sub, **k)


def tiles(name, rows, colour, thick=0.0, lump=.0002):
    """a sheet of small coloured squares with crisp edges, smooth across: gingham, stripes, checks. colour(i, j) -> material"""
    A = _grid(name + 's', rows, clay('#ffffff')); mats = []; ny, nx = len(rows) - 1, len(rows[0]) - 1; src = K._finish('tile', A, clay('#ffffff'), lump=lump, dents=0)
    B = bmesh.new()
    for i in range(ny):
        for j in range(nx):
            m = colour(i, j)
            if m is None: continue
            if m not in mats: mats.append(m)
            f = B.faces.new([B.verts.new(rows[a][b]) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]); f.material_index = mats.index(m)
    me = bpy.data.meshes.new(name); B.to_mesh(me); B.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); [me.materials.append(m) for m in mats]
    for f in me.polygons: f.use_smooth = True
    return o, src


def tile_done(o, src, out=None, surf=None):
    """turn a tile sheet outward and give it the smooth normals of the plain sheet"""
    def flip(q):
        s = sum(p.normal.dot(V(out) if out else surf.near(p.center)[1]) * p.area for p in q.data.polygons)
        if s < 0: q.data.flip_normals()
    flip(o); flip(src); m = o.modifiers.new('n', 'DATA_TRANSFER'); m.object = src; m.use_loop_data = True; m.data_types_loops = {'CUSTOM_NORMAL'}; m.loop_mapping = 'POLYINTERP_NEAREST'
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(src); return keep(o)


def sheet(name, rows, mat, thick=.0024, lump=.0004, closed=False):
    """a flap with two sides and a soft edge: capes, frills, wings, shawls. rows of points, thick can be f(i, j) from 0 to 1"""
    ny, nx = len(rows), len(rows[0]); R = [[V(p) for p in r] for r in rows]; N = []
    for i in range(ny):
        N.append([])
        for j in range(nx):
            a = R[i][(j + 1) % nx if closed else min(nx - 1, j + 1)] - R[i][(j - 1) % nx if closed else max(0, j - 1)]; b = R[min(ny - 1, i + 1)][j] - R[max(0, i - 1)][j]; n = a.cross(b); N[-1].append(n.normalized() if n.length > 1e-12 else V((0, 0, 1)))
    bm = bmesh.new(); t = lambda i, j: (thick(i / (ny - 1), j / (nx - 1)) if callable(thick) else thick) * .5
    A = [[bm.verts.new(R[i][j] + N[i][j] * t(i, j)) for j in range(nx)] for i in range(ny)]; B = [[bm.verts.new(R[i][j] - N[i][j] * t(i, j)) for j in range(nx)] for i in range(ny)]; J = nx if closed else nx - 1
    for i in range(ny - 1):
        for j in range(J): k = (j + 1) % nx; bm.faces.new((A[i][j], A[i][k], A[i + 1][k], A[i + 1][j])); bm.faces.new((B[i][j], B[i + 1][j], B[i + 1][k], B[i][k]))
    for j in range(J): k = (j + 1) % nx; bm.faces.new((A[0][j], B[0][j], B[0][k], A[0][k])); bm.faces.new((A[-1][j], A[-1][k], B[-1][k], B[-1][j]))
    if not closed:
        for i in range(ny - 1): bm.faces.new((A[i][0], A[i + 1][0], B[i + 1][0], B[i][0])); bm.faces.new((A[i][-1], B[i][-1], B[i + 1][-1], A[i + 1][-1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return K._finish(name, bm, mat, lump=lump, dents=0)


def spike(name, b, d, L, w, m1, m2=None, seg=5, split=.62, tip=.60):
    """blunt spine in as few triangles as will read: base colour, then a second colour towards the tip"""
    b, d = V(b), V(d).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); ph = random.Random(name).uniform(0, 6); bm = bmesh.new(); R = []
    for t, k in ((-.08, 1.0), (split, .90), (.95, tip)): R.append([bm.verts.new(b + d * L * t + (u * math.cos(ph + 2 * PI * i / seg) + v * math.sin(ph + 2 * PI * i / seg)) * w * k) for i in range(seg)])
    top = bm.verts.new(b + d * (L * .95 + w * tip * .55))
    for j in range(2):
        for i in range(seg): f = bm.faces.new((R[j][i], R[j][(i + 1) % seg], R[j + 1][(i + 1) % seg], R[j + 1][i])); f.material_index = 1 if j and m2 else 0
    for i in range(seg): f = bm.faces.new((R[2][i], R[2][(i + 1) % seg], top)); f.material_index = 1 if m2 else 0
    ix = [f.material_index for f in bm.faces]; o = K._finish(name, bm, m1, lump=0, dents=0)
    if m2: o.data.materials.append(m2)
    for f, i in zip(o.data.polygons, ix): f.material_index = i
    return keep(o)


def strand(name, pts, r, mat, seg=4, per=1):
    """open-ended thread for nets and lashings; the ends must be hidden in something"""
    return keep(sweep(name, pts, r, mat, seg=seg, per=per, cap=False, dents=0, lump=0))


def grow(P, k):
    """scale a finished set of parts about the ground"""
    for n, (piv, objs) in P.items():
        for o in objs: o.data.transform(Matrix.Scale(k, 4)); o.data.update()
        P[n] = (tuple(c * k for c in piv) if piv else piv, objs)
    return P


def gem(name, surf, p, outline, mat, lift=.0014, seg=14, rings=2, up=(0, 0, 1), rot=0.0, sink=.0006, k=3):
    """small flat shape of clay pressed on near p: diamonds, spots, patches"""
    q, n = surf.near(p); return keep(pad(name, Face(surf, q, d=n, up=up), outline, mat, lift=lift, seg=seg, rings=rings, rot=rot, sink=sink, k=k))


diamond = lambda rx, ry: (lambda a: 1 / (abs(math.cos(a)) / rx + abs(math.sin(a)) / ry) * 1.04)


def on_ball(n, c, r, look, pts, th, mat, sq=(1, 1, 1), lift=1.03, seg=6, per=2):
    """a line drawn on an eyeball. pts are (sideways, up) angles"""
    c = V(c); L = V(look).normalized(); side = V((0, 0, 1)).cross(L).normalized(); up = L.cross(side); P = []
    for a, b in pts: q = (L + side * math.tan(a) + up * math.tan(b)).normalized() * r * lift; P.append(c + V((q.x * sq[0], q.y * sq[1], q.z * sq[2])))
    return roll(n, P, th, mat, seg=seg, per=per)


def mitt(n, pts, r, mat, hand=1.35, thumb=(1, 0, .6), curl=(0, -.4, .5), vox=.0012, **k):
    """soft arm with a mitten hand and a thumb, one skin"""
    P = [V(p) for p in pts]; R = list(r) if isinstance(r, (list, tuple)) else [r] * len(P); d = (P[-1] - P[-2]).normalized(); e = P[-1]; h = R[-1] * hand; t = V(thumb).normalized(); c = V(curl)
    o = [sweep(n + 'a', P, R, mat), ell(n + 'h', e + d * h * .55, h * .98, mat, dents=0), ell(n + 'f', e + (d + c * .55).normalized() * h * 1.45, h * .74, mat, dents=0), sweep(n + 't', [e + d * h * .2 + t * h * .4, e + d * h * .7 + t * h * 1.05, e + d * h * 1.15 + t * h * 1.2], [h * .46, h * .44, h * .34], mat)]
    k.setdefault('smooth', 5); k.setdefault('dents', 3); return fuse(n, o, vox=vox, **k)


def harlequin(name, fn, surf, around, along, pick, closed=True):
    """patchwork of clay diamonds covering a surface edge to edge. fn(u, v) -> point near it, u round (0..1), v along (0..1). pick(i, j) -> material"""
    vs, fs, ms, mats = [], [], [], []
    def P(a, b): q, n = surf.near(fn(a / around, max(0, min(1, b / along)))); return q + n * .0010, n
    nr = []
    for b in range(0, along + 1):
        for j in range(around):
            a = j + .5 * (b % 2); m = pick(b, j); c = {(x, y): (a + (x - y) * .25, b + (x + y) * .5 - 1) for x in range(3) for y in range(3)}; k = len(vs)      # a square turned on its corner
            for y in range(3):
                for x in range(3): p, n = P(*c[(x, y)]); vs.append(p); nr.append(n)
            if m not in mats: mats.append(m)
            for y in range(2):
                for x in range(2):
                    q = (k + y * 3 + x, k + y * 3 + x + 1, k + y * 3 + x + 4, k + y * 3 + x + 3); d = (vs[q[1]] - vs[q[0]]).cross(vs[q[3]] - vs[q[0]]) + (vs[q[3]] - vs[q[2]]).cross(vs[q[1]] - vs[q[2]])
                    if d.length < 1e-9: continue
                    fs.append(q if d.dot(nr[q[0]]) > 0 else q[::-1]); ms.append(mats.index(m))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); [me.materials.append(m) for m in mats]
    for f, m in zip(me.polygons, ms): f.use_smooth = True; f.material_index = m
    me.normals_split_custom_set_from_vertices([n for n in nr]); return keep(o)


def barnacle(n, surf, p, r, d=None, col='#CDBFA4', tilt=.2):
    """ragged little volcano of shell with a slit"""
    q, nn = surf.near(p) if d is None else surf.ray(p, d); e = (V((0, 0, 1)).rotation_difference((nn + V((tilt * .5, tilt, tilt))).normalized())).to_euler()
    a = lathe(f'{n}a', [(r * 1.1, -r * .35), (r * .95, r * .20), (r * .52, r * .80), (r * .34, r * .84), (r * .16, r * .55)], clay(col), loc=q, rot=e, seg=9, per=1, lump=r * .22, freq=260, dents=0)
    b = ell(f'{n}b', q + nn * r * .50, (r * .13, r * .32, r * .3), clay('#8E7D66'), rot=e, sub=1, dents=0); return keep([a, b])


# ---------------------------------------------------------------- balls with lids
def cap(name, c, R, d, ang, mat, inner=.93, seg=18, rings=4, shape=None, up=(0, 0, 1), roll=True, sq=(1, 1, 1), lump=0.0):
    """part of a ball around direction d, out to angle ang (radians). Eyelids, irises, pupils. sq squashes the ball."""
    d = V(d).normalized(); u = V(up) - d * V(up).dot(d); u = V((1, 0, 0)) if u.length < 1e-3 else u.normalized(); w = d.cross(u); rows = []; f = shape or (lambda th: 1)
    def at(a, th, r):
        q = (d * math.cos(a) + (u * math.sin(th) + w * math.cos(th)) * math.sin(a)) * r; return V(c) + V((q.x * sq[0], q.y * sq[1], q.z * sq[2]))
    for j in range(rings + 1): rows.append([at(f(2 * PI * i / seg) * ang * j / rings, 2 * PI * i / seg, R) for i in range(seg)])
    if roll: rows += [[at(f(2 * PI * i / seg) * ang * k, 2 * PI * i / seg, R * rr) for i in range(seg)] for k, rr in ((1.045, .97), (1.04, inner))]
    bm = _grid(name, rows, mat, closed=True); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7); bm.normal_update()
    if sum(x.normal.dot(x.calc_center_median() - V(c)) for x in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return K._finish(name, bm, mat, lump=lump, dents=0)


def ball_eye(n, c, r, look=(0, -1, 0), pupil=.52, iris=None, irisr=.8, lid=None, lidup=(0, -.05, 1), lida=1.05, low=None, lowa=.75, white=WHITE, spark=(-.35, .42), shape=None, sq=(1, 1, 1), sparkr=.17, face=(0, -1, 0), whole=False):
    """big ball eye. lida: how far the upper lid comes down (1.05 awake, 1.4 half shut). whole=True for eyes seen from behind."""
    c = V(c); L = V(look).normalized(); wm = clay(white, .9)
    o = [ell(f'{n}w', c, (r * sq[0], r * sq[1], r * sq[2]), wm, sub=3, dents=0, lump=r * .012) if whole else cap(f'{n}w', c, r, face, 1.75, wm, roll=False, sq=sq, rings=5, seg=16)]
    if iris: o.append(cap(f'{n}i', c, r * 1.035, L, irisr, clay(iris, .9), inner=.9, sq=sq, rings=3, seg=16))
    o.append(cap(f'{n}p', c, r * (1.065 if iris else 1.03), L, pupil, eye_black(), inner=.9, shape=shape, sq=sq, rings=2, seg=18 if not shape else 36))
    side = V((0, 0, 1)).cross(L).normalized(); up = L.cross(side).normalized(); q = (L + side * spark[0] + up * spark[1]).normalized() * r * 1.03
    o.append(ell(f'{n}g', c + V((q.x * sq[0], q.y * sq[1], q.z * sq[2])), r * sparkr, clay('#FFFFFF', .9), sub=2 if r > .0104 else 1, dents=0, lump=0))
    if lid: o.append(cap(f'{n}l', c, r * 1.13, lidup, lida, clay(lid), sq=sq, lump=r * .02, rings=3, seg=18))
    if low: o.append(cap(f'{n}k', c, r * 1.10, (L.x * .3, .25, -1), lowa, clay(low), sq=sq, lump=r * .02, rings=2, seg=16))
    return keep(o)


def shut_eye(n, c, r, skin, line='#4A1F1A', look=(0, -1, 0), sag=.35, half=.95, lash=0, sq=(1, 1, 1), th=.0012, tilt=0.0, up=False, face=(0, -1, 0), whole=False):
    """the same ball with the lid right down and a crease. up=True makes a happy arch."""
    c = V(c); L = V(look).normalized(); side = V((0, 0, 1)).cross(L).normalized(); upv = L.cross(side).normalized()
    o = [ell(f'{n}b', c, (r * 1.10 * sq[0], r * 1.10 * sq[1], r * 1.10 * sq[2]), clay(skin), sub=3, dents=0, lump=r * .025) if whole else cap(f'{n}b', c, r * 1.10, face, 1.75, clay(skin), roll=False, sq=sq, rings=5, seg=16, lump=r * .02)]
    def at(a, b, rr):
        q = (L + side * math.tan(a) + upv * math.tan(b)).normalized() * r * rr; return c + V((q.x * sq[0], q.y * sq[1], q.z * sq[2]))
    f = 1 if up else -1; pts = [at(half * t, f * sag * (1 - t * t) - .12 + tilt * t, 1.10) for t in (-1, -.6, -.2, .2, .6, 1)]
    o.append(roll(f'{n}c', pts, [th * .7, th, th * 1.15, th * 1.15, th, th * .7], clay(line), seg=7))
    for i in range(lash):
        t = .35 + .3 * i if lash > 1 else .8; s = 1 if c.x > 0 else -1; a = at(half * t * s, f * sag * (1 - t * t) - .12, 1.1); b = at(half * t * s * 1.18, f * sag * (1 - t * t) - .42, 1.28); o.append(roll(f'{n}h{i}', [a, b], [th, th * .6], clay(line), seg=5))
    return keep(o)


def bead(n, c, r, d=(0, -1, 0), spark=(-.3, .4), tall=1.25, rot=(0, 0, 0)):
    """glazed black bead with a light in it"""
    c = V(c); o = [ell(f'{n}b', c, (r, r * .7, r * tall), eye_black(), sub=3, dents=0, lump=0, rot=rot)]
    D = V(d).normalized(); side = V((0, 0, 1)).cross(D).normalized(); up = D.cross(side); q = D * .72 + side * spark[0] + up * spark[1] * tall
    o.append(ell(f'{n}g', c + q * r, r * .26, clay('#FFFFFF', .9), sub=2, dents=0, lump=0)); return o


# ---------------------------------------------------------------- mouths
def line(n, F, pts, r, mat, lift=.0002, **k):
    m = len(pts); rad = [r * (.55 + .5 * math.sin(PI * (i + .35) / (m - .3))) for i in range(m)] if isinstance(r, (int, float)) else r
    return roll(n, [F.pt(x, y, lift) for x, y in pts], rad, mat, seg=7, **k)


def mouths(F, w, h=None, dark='#5B1A1C', lip=None, tongue='#E0776C', teeth=WHITE, th=.0015, curl=.34, skew=.0, flat=.75, wob=.03, grin=1.0, lift=.0009):
    """four replacement mouths on Face F, centred at its middle. w half width, h open height, curl how much it smiles, skew lifts one corner."""
    h = h or w * .85; D = clay(dark, .25); o = {}; X = [-1, -.65, -.25, .25, .65, 1]
    s = [line('ms', F, [(w * t, w * curl * (t * t - .42) + skew * w * t) for t in X], th, D)]
    for q in (-1, 1): x = q * w * 1.03; y = w * curl * .6 + skew * w * q; s.append(line(f'mc{q}', F, [(x - q * w * .10, y + w * .12), (x + q * w * .03, y + w * .02), (x - q * w * .05, y - w * .13)], th * .72, clay(lip or dark)))
    o['mouth_smile'] = s
    o['mouth_flat'] = [line('mf', F, [(w * flat * t, w * wob * math.sin(t * 4 + 1) + skew * w * t * .6) for t in X], th, D)]
    # round
    rx, ry = w * .40, h * .52; m = [pad('mo', F, (rx, ry), D, lift=lift * .4, sink=.0002, seg=18, rings=3)]
    m.append(pad('mot', F, (rx * .66, ry * .36), clay(tongue, .4), lift=lift * 1.3, c=(0, -ry * .52), seg=12, rings=2))
    m.append(sweep('mol', [F.pt(rx * 1.04 * math.cos(a), ry * 1.04 * math.sin(a), 0) for a in [2 * PI * i / 18 for i in range(19)]], th * .85, clay(lip or dark), per=1, seg=6, cap=False, dents=0, lump=0)); o['mouth_o'] = m
    # open grin: teeth above, tongue below
    W = w * grin; tp = lambda t: W * .20 * t * t + skew * W * t + h * .16; bt = lambda t: tp(t) - h * 1.0 * max(0, 1 - abs(t) ** 2.4) ** .62 - .0001
    g = [lens('mg', F, tp, bt, -W, W, D, lift=lift * .4, sink=.0002)]
    if teeth: g.append(lens('mgt', F, lambda t: tp(t * .86) - h * .02, lambda t: tp(t * .86) - h * (.25 - .05 * t * t), -W * .86, W * .86, clay(teeth, .6), lift=lift * 1.6, nx=10, ny=3))
    g.append(lens('mgg', F, lambda t: bt(t * .55) + h * (.10 + .30 * max(0, 1 - t * t) ** .5), lambda t: bt(t * .55) + h * .07, -W * .55, W * .55, clay(tongue, .4), lift=lift * 1.7, nx=8, ny=3))
    L = [(W * t, tp(t)) for t in [-1 + i / 4 for i in range(9)]] + [(W * t, bt(t)) for t in [1 - i / 6 for i in range(1, 12)]]
    L.append(L[0]); g.append(sweep('mgl', [F.pt(x, y, 0) for x, y in L], th * .80, clay(lip or dark), per=1, seg=6, cap=False, dents=0, lump=0)); o['mouth_grin'] = g
    return o


def brow(n, pts, r, mat, flat=.8, **k):
    m = len(pts); k.setdefault('dents', 1); return sweep(n, pts, [r * (.62 + .42 * math.sin(PI * (i + .5) / m)) for i in range(m)], mat, seg=12, per=5, flat=flat, **k)


# ---------------------------------------------------------------- shading order: hidden props do not shade the actor, covered clothes are lit as if uncovered
def tag(objs, t):
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]): o[t] = 1
    return objs


_ao0 = K._ao


def _ao(objs, dist):
    held = [o for o in objs if o.get('held')]; under = [o for o in objs if o.get('under')]; over = [o for o in objs if o.get('over')]; rest = [o for o in objs if o not in held and o not in under]
    for o in held: o.hide_render = True
    _ao0(rest, dist)
    if under:
        for o in over: o.hide_render = True
        _ao0(under, dist)
        for o in over: o.hide_render = False
    for o in held: o.hide_render = False
    if held: _ao0(held, dist)


K._ao = _ao
_area0 = K._area
K._area = lambda o: (o['w'] - .004) ** 2 if 'w' in o else _area0(o) * o.get('imp', 1.0) ** 2


def keep(objs):
    """pieces modelled at their final count: never thinned out"""
    return tag(objs, 'keep')


def _budget(parts, show):
    """show = triangles on screen at once (one mouth, one pair of eyes, empty hands). Kept pieces get exactly what they have,
    the rest share what is left by area and importance (imp). Returns the total with every swap and prop."""
    seen, fam = set(), set()
    for k in parts:
        f = k.split('_')[0]
        if '_' not in k or (f != 'held' and f not in fam): seen.add(k)
        fam.add(f)
    P = [(k in seen, o) for k, (_, os_) in parts.items() for o in os_]; wt = lambda o: math.sqrt(K._area(o)) + .004
    Tk = sum(K._tris(o) for _, o in P if o.get('keep')); Kv = sum(K._tris(o) for v, o in P if v and o.get('keep')); Wf = sum(wt(o) for _, o in P if not o.get('keep')); Wv = sum(wt(o) for v, o in P if v and not o.get('keep'))
    if Kv > show * .55: print('  heavy kept pieces', Kv, 'of', show, {k: sum(K._tris(o) for o in v[1] if o.get('keep')) for k, v in parts.items() if any(o.get('keep') for o in v[1])})
    tris = Tk * 1.03 + (show - Kv) * Wf / Wv; tot = Wf / max(.05, 1 - Tk * 1.03 / tris)
    for _, o in P:
        if o.get('keep'): o['w'] = K._tris(o) * 1.03 * tot / tris
    return tris


def fine(objs, w=2.0):
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]): o['imp'] = w
    return objs


def person(name, parts, tris=8000, parents=None, face='head', props=None, ao=.03):
    """fills in the usual nesting: faces ride on the head, held things in the right hand"""
    par = {}
    for k in parts:
        if k.startswith(('eyes_', 'mouth_')): keep([o for o in parts[k][1] if K._tris(o) < 330]); fine([o for o in parts[k][1] if not o.get('keep') and 'imp' not in o], 2)
        if k.startswith(('eyes_', 'mouth_', 'brow')) and face in parts and face != 'body': par[k] = face
        if k.startswith('held_'): par[k] = 'armR'; tag(parts[k][1], 'held')
    tris = _budget(parts, tris); par.update(parents or {}); return Asset(name, parts, tris=tris, parents={k: v for k, v in par.items() if v}, ao=ao)
