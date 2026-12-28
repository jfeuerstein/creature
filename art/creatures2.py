"""Creatures 25 to 48 (pack c2).

    tools/blender.sh art/creatures2.py                 every creature into public/models/c2.glb
    tools/blender.sh art/creatures2.py chiton cowrie   only those, into the scratch pack c2_wip

The first half is a small kit on top of clay.py for animals: lofted bodies, crab shells, rayed fins, markings that are
pressed onto a body like flat pieces of clay, and blended clay colours. The second half is one function per animal.
L parts sit at x < 0, R parts at x > 0, as on the player.
"""
import sys
import clay as K
from clay import *
from mathutils.bvhtree import BVHTree

pi, sin, cos = math.pi, math.sin, math.cos
C = clay
V3 = Vector

# ================================================================ kit additions
WT, DECAL, KEEP, UV = {}, set(), set(), {}          # weight in the triangle budget, markings, pieces built lean on purpose, (t, angle) of each vertex
_area0, _color0, _ao0, _tris0 = K._area, K._color, K._ao, K._tris


def wt(o, w):
    for q in (o if isinstance(o, (list, tuple)) else [o]): WT[q.name] = w
    return o


def rgb(h, g=0.0): return np.array([*lin(h), g], np.float32)


def mixc(a, b, t):
    t = min(1, max(0, t)); return a * (1 - t) + b * t


def step(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


def nz(p, f=60, s=0): return noise.noise(V3(p) * f + V3((s * 7.1, s * 3.3, s * 5.7)))


def paint(o, fn):
    """blend clay colours over one piece. fn(point, t, angle) gives rgb(...)"""
    me = o.data; uv = UV.get(o.name); A = me.color_attributes.new('Pnt', 'FLOAT_COLOR', 'POINT')
    A.data.foreach_set('color', np.array([fn(v.co, *(uv[i] if uv else (0, 0))) for i, v in enumerate(me.vertices)], np.float32).ravel()); return o


def _color(o):
    _color0(o); me = o.data; P = me.color_attributes.get('Pnt')
    if P is None: return
    n = len(me.vertices); a = np.empty(n * 4, np.float32); P.data.foreach_get('color', a); a = a.reshape(-1, 4)
    for i, v in enumerate(me.vertices):
        if a[i, 3] < .85: a[i, :3] *= 1 + .13 * noise.noise(v.co * 60) + .06 * noise.noise(v.co * 240)
    me.color_attributes['Col'].data.foreach_set('color', np.clip(a, 0, 1).ravel()); me.color_attributes.remove(me.color_attributes['Pnt'])


def _ao(objs, dist):
    """markings lie flat on the body: they must not throw a dark halo on it"""
    base = [o for o in objs if o.name not in DECAL]; dec = [o for o in objs if o.name in DECAL]
    for o in dec: o.hide_render = True
    _ao0(base, dist)
    for o in dec: o.hide_render = False
    if dec: _ao0(dec, dist)


K._area = lambda o: _area0(o) * WT.get(o.name, 1) ** 2
K._color, K._ao = _color, _ao
K._tris = lambda o: 0 if o.name in KEEP else _tris0(o)


def keep(o): KEEP.add(o.name); return o


def _merge(objs):
    """melt the many small lean pieces of a part into a few meshes, colours kept: Blender crawls with thousands of objects"""
    out, sets = [], {}; _BVH.clear()
    for o in objs:
        if o.name in KEEP: sets.setdefault((o.data.materials[0]['kind'], o.name in DECAL), []).append(o)
        else: out.append(o)
    for (kind, dec), L in sets.items():
        V, F, A = [], [], []
        for o in L:
            me = o.data; n0 = len(V); V += [tuple(v.co) for v in me.vertices]; F += [[n0 + i for i in f.vertices] for f in me.polygons]; P = me.color_attributes.get('Pnt'); n = len(me.vertices); a = np.empty(n * 4, np.float32)
            if P: P.data.foreach_get('color', a)
            else: a = np.tile(rgb(me.materials[0]['hex'], me.materials[0]['gloss']), n)
            A.append(a)
        me = bpy.data.meshes.new(L[0].name + 'M'); me.from_pydata(V, [], F); me.materials.append(L[0].data.materials[0]); me.color_attributes.new('Pnt', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate(A))
        for f in me.polygons: f.use_smooth = True
        q = bpy.data.objects.new(L[0].name + 'M', me); bpy.context.collection.objects.link(q); KEEP.add(q.name); out.append(q)
        if dec: DECAL.add(q.name)
        for o in L: KEEP.discard(o.name); DECAL.discard(o.name); m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    return out


def animal(name, parts, target=3300, size=1.5, **k):
    """an Asset with its longest side at size units, standing on z = 0 and centred, whose real triangle count lands on target"""
    P = np.concatenate([[tuple(v.co) for v in o.data.vertices] for n, (_, objs) in parts.items() if not n.endswith('_shut') for o in objs]); a, b = P.min(0), P.max(0); f = size / SCALE / max(b - a)
    M = Matrix.Scale(f, 4) @ Matrix.Translation((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, -a[2])); parts = {n: (M @ V3(piv or (0, 0, 0)), objs) for n, (piv, objs) in parts.items()}; parts['body'] = (None, parts['body'][1])
    for _, objs in parts.values():
        for o in objs: o.data.transform(M)
    parts = {n: (piv, _merge(objs)) for n, (piv, objs) in parts.items()}
    flat = [o for _, (_, objs) in parts.items() for o in objs]; w = [math.sqrt(K._area(o)) + .004 for o in flat]; tot = sum(w); t = [K._tris(o) for o in flat]
    lean = sum(_tris0(o) for o in flat if o.name in KEEP); target -= lean
    if target < 900: print(f'NOTE {name}: small pieces take {lean} triangles')
    lo, hi = 100, 60000
    for _ in range(30):
        m = (lo + hi) / 2; n = sum(ti if ti <= 1.05 * max(28, m * wi / tot) else max(28, m * wi / tot) for ti, wi in zip(t, w))
        if n > target: hi = m
        else: lo = m
    return Asset(name, parts, tris=lo, **k)


def curve(pts, m):
    """m points along a smooth line through pts (points of any dimension, also plain numbers)"""
    P = [np.atleast_1d(np.array(p, float)) for p in pts]; n = len(P); out = []
    for i in range(m):
        u = i / (m - 1) * (n - 1); j = min(int(u), n - 2); f = u - j
        out.append(K._cr(P[max(0, j - 1)], P[j], P[j + 1], P[min(n - 1, j + 2)], f))
    return out


def loft(name, spine, secs, mat, seg=24, m=40, up=(0, 0, 1), rng=(0, 1), cap=(1, 1), rel=None, **k):
    """body along a spine. secs: (half width, height above, height below[, squareness < 1]) per spine point.
    rng cuts a length out of the same body, so a tail can be its own part. rel(t, a) scales the radius."""
    S = [V3(p) for p in curve(spine, m)]; Q = curve([(*s, 1.0) if len(s) == 3 else s for s in secs], m)
    if up == 'yz': up = [(0, d.z, -d.y) for d in ((S[min(i + 1, m - 1)] - S[max(i - 1, 0)]).normalized() for i in range(m))]
    ups = [V3(u) for u in curve(up, m)] if isinstance(up[0], (tuple, list, Vector)) else [V3(up)] * m
    i0, i1 = round(rng[0] * (m - 1)), round(rng[1] * (m - 1)); st = []
    for i in range(i0, i1 + 1):
        T = (S[min(i + 1, m - 1)] - S[max(i - 1, 0)]).normalized(); X = T.cross(ups[i]).normalized(); Z = X.cross(T); st.append((S[i], T, X, Z, Q[i], 1.0, i / (m - 1)))
    e = 5; a, b = st[0], st[-1]; ra, rb = [max(min(q[4][0], (q[4][1] + q[4][2]) / 2), 1e-4) for q in (a, b)]
    head = [(a[0] - a[1] * ra * cap[0] * sin(g), a[1], a[2], a[3], a[4], cos(g), a[6]) for g in [pi / 2 * (1 - i / e) * .98 for i in range(e)]]
    tail = [(b[0] + b[1] * rb * cap[1] * sin(g), b[1], b[2], b[3], b[4], cos(g), b[6]) for g in [pi / 2 * (i / e) * .98 for i in range(1, e + 1)]]
    bm = bmesh.new(); rings = []; uv = []
    for p, T, X, Z, q, s, t in head + st + tail:
        r = []
        for j in range(seg):
            g = 2 * pi * j / seg; c, d = cos(g), sin(g); pw = q[3]
            c = math.copysign(abs(c) ** pw, c); d = math.copysign(abs(d) ** pw, d); f = s * (1 + (rel(t, g) if rel else 0))
            r.append(bm.verts.new(p + X * c * max(q[0], 1e-5) * f + Z * d * max(q[1] if d > 0 else q[2], 1e-5) * f)); uv.append((t, g))
        rings.append(r)
    for r, s in zip(rings, rings[1:]):
        for j in range(seg): bm.faces.new((r[j], r[(j + 1) % seg], s[(j + 1) % seg], s[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    r = max(min(q[0], q[1]) for q in secs); k.setdefault('lump', min(.0010, r * .05)); k.setdefault('dent', min(.0014, r * .07)); k.setdefault('dr', max(.004, r * .6)); k.setdefault('dents', 4 if r > .006 else 0)
    o = K._finish(name, bm, mat, **k); UV[o.name] = uv; return o


def puck(name, outline, top, bot, mat, z=0.0, seg=72, nr=14, pt=2.3, pb=2.2, relief=None, sym=True, **k):
    """crab shells, limpets, slugs: a plan outline (right half from the front round to the back) domed above and below.
    relief(x, y, s, angle) lifts the top. vertex params are (s, angle); s > 1 is the underside."""
    P = [tuple(p) for p in outline]
    if sym: P = P + [(-x, y) for x, y in P[::-1] if abs(x) > 1e-6]
    n = len(P); O = []
    for i in range(seg):
        u = i / seg * n; j = int(u); f = u - j; O.append(K._cr(*[np.array(P[(j + d) % n], float) for d in (-1, 0, 1, 2)], f))
    c = np.mean(O, 0); bm = bmesh.new(); rings = []; uv = []
    for i in range(1, 2 * nr):
        s = i / nr; q = s if s <= 1 else 2 - s; q = sin(q * pi / 2) ** .9 if q < 1 else 1; r = []
        for x, y in O:
            X, Y = c[0] + (x - c[0]) * q, c[1] + (y - c[1]) * q; a = math.atan2(Y - c[1], X - c[0])
            h = top * max(0, 1 - q ** pt) ** (1 / 1.6) if s <= 1 else -bot * max(0, 1 - q ** pb) ** (1 / 1.6)
            if relief and s <= 1: h += relief(X, Y, q, a)
            r.append(bm.verts.new((X, Y, z + h))); uv.append((s, a))
        rings.append(r)
    for r, s in zip(rings, rings[1:]):
        for j in range(seg): bm.faces.new((r[j], r[(j + 1) % seg], s[(j + 1) % seg], s[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    k.setdefault('lump', .0010); k.setdefault('dent', .0010); k.setdefault('dr', .010); k.setdefault('dents', 5)
    o = K._finish(name, bm, mat, **k); UV[o.name] = uv; return o


def fin(name, base, tip, mat, th=.0013, rays=6, rows=2, scal=.10, bow=0.0, col=None, **k):
    """a rayed fin between a base line and a tip line. bow curves it sideways. params are (along, out).
    col (root, edge, ray): blended colours with the rays picked out."""
    n = rays * 2 + 1; B = [V3(p) for p in curve(base, n)]; E = [V3(p) for p in curve(tip, n)]; bm = bmesh.new(); F, G, uv = [], [], []
    N = sum((((B[min(i + 1, n - 1)] - B[max(i - 1, 0)])).cross(E[i] - B[i]) for i in range(n)), V3()).normalized()
    for side, G0 in ((1, F), (-1, G)):
        for j in range(rows + 1):
            v = j / rows; row = []
            for i in range(n):
                ray = 1 - i % 2; p = B[i].lerp(E[i], v * (1 - scal * (1 - ray) * v)) + N * bow * sin(v * pi * .55)
                row.append(bm.verts.new(p + N * side * th * (.42 + .58 * ray) * (1 - .55 * v))); uv.append((i / (n - 1), v))
            G0.append(row)
    for G0, fl in ((F, 1), (G, 0)):
        for a, b in zip(G0, G0[1:]):
            for i in range(n - 1): f = (a[i], a[i + 1], b[i + 1], b[i]); bm.faces.new(f if fl else f[::-1])
    ra = F[0] + [r[-1] for r in F[1:-1]] + F[-1][::-1] + [r[0] for r in F[1:-1]][::-1]; rb = G[0] + [r[-1] for r in G[1:-1]] + G[-1][::-1] + [r[0] for r in G[1:-1]][::-1]
    for i in range(len(ra)): j = (i + 1) % len(ra); bm.faces.new((ra[i], rb[i], rb[j], ra[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = keep(K._finish(name, bm, mat, lump=.0003, dents=0)); UV[o.name] = uv; DECAL.add(o.name)
    if col:
        c0, c1, c2 = [rgb(c, .35) if isinstance(c, str) else c for c in col]; paint(o, lambda p, u, v: mixc(mixc(c0, c1, v), c2, .75 * (1 - round(u * (n - 1)) % 2)))
    return o


def horn(name, pts, r, mat, seg=5, m=4, flat=1.0, r1=.12, belly=0.0):
    """cheap tapered thing: spines, hairs, feelers, slug fingers. r at the root, r*r1 at the tip."""
    P = [V3(p) for p in curve(pts, m)]; bm = bmesh.new(); rings = []; T = (P[1] - P[0]).normalized(); U = V3((0, 0, 1)) if abs(T.z) < .9 else V3((0, 1, 0)); U = (U - T * U.dot(T)).normalized(); uv = []
    for i in range(m - 1):
        T2 = (P[i + 1] - P[max(i - 1, 0)]).normalized(); U = (T.rotation_difference(T2) @ U).normalized(); T = T2; W = T.cross(U); t = i / (m - 1); q = r * ((1 - t) + r1 * t + belly * sin(t * pi)); rings.append([bm.verts.new(P[i] + (U * flat * cos(2 * pi * j / seg) + W * sin(2 * pi * j / seg)) * q) for j in range(seg)]); uv += [(t, 0)] * seg
    e = bm.verts.new(P[-1]); uv.append((1, 0))
    for a, b in zip(rings, rings[1:]):
        for j in range(seg): bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    for j in range(seg): bm.faces.new((rings[-1][j], rings[-1][(j + 1) % seg], e))
    bm.faces.new(rings[0][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = keep(K._finish(name, bm, mat, lump=r * .1, dents=0)); UV[o.name] = uv; return o


# ---------------------------------------------------------------- markings pressed onto a body
_BVH = {}


def _bvh(o):
    if o.name not in _BVH:
        bm = bmesh.new(); bm.from_mesh(o.data); _BVH[o.name] = BVHTree.FromBMesh(bm); bm.free()
    return _BVH[o.name]


def onto(o, p, d=None):
    """the spot on o nearest to p, or straight along d from outside: (point, normal)"""
    if d is not None:
        d = V3(d).normalized(); h = _bvh(o).ray_cast(V3(p) - d * .15, d)
        if h[0] is not None: return h[0], h[1]
    h = _bvh(o).find_nearest(V3(p)); return h[0], h[1]


def seat(o, p, r, d, sunk=.42):
    """centre for an eye of radius r let into the surface of o"""
    q, N = onto(o, p, d); return q - N * r * sunk


def patch(name, o, at, r, mat, rot=0.0, dome=.0008, n=10, d=None, jag=.08, lift=.0005, fine=None):
    """a flat blob of clay pressed on. r: one radius or (across, along). dome high makes a wart. Small ones are one fan."""
    R = random.Random(name); rx, ry = (r, r) if isinstance(r, (int, float)) else r; c, N = onto(o, at, d); fine = max(rx, ry) > .0036 or dome > .0015 if fine is None else fine
    ref = V3((0, 1, 0)) if abs(N.y) < .9 else V3((0, 0, 1)); Y = (ref - N * ref.dot(N)).normalized(); X = Y.cross(N); X, Y = X * cos(rot) + Y * sin(rot), Y * cos(rot) - X * sin(rot)
    bm = bmesh.new(); mid = bm.verts.new(c + N * (lift + dome)); A, B = [], []; ph = R.random() * 6
    for i in range(n):
        g = 2 * pi * i / n + ph; j = 1 + R.uniform(-jag, jag)
        for L, s, h in ((A, .68, lift + dome * .75), (B, 1.0, lift * .3)):
            q = c + (X * cos(g) * rx + Y * sin(g) * ry) * s * j; p, Nn = onto(o, q + N * .004, -N) if d is None else onto(o, q, d)
            if (p - q).length > max(rx, ry) * 1.4: p, Nn = onto(o, q)
            if L is B or fine: L.append(bm.verts.new(p + Nn * h))
    for i in range(n):
        j = (i + 1) % n
        if fine: bm.faces.new((mid, A[i], A[j])); bm.faces.new((A[i], B[i], B[j], A[j]))
        else: bm.faces.new((mid, B[i], B[j]))
    bm.normal_update()
    if sum((f.normal for f in bm.faces), V3()).dot(N) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    q = keep(K._finish(name, bm, mat, lump=0, dents=0)); DECAL.add(q.name); return q


def strip(name, o, pts, w, mat, m=8, dome=.0008, d=None, lift=.0004, jag=.0):
    """a flat ribbon of clay laid along a line on a body. w: one half width or one per point."""
    R = random.Random(name); P = [V3(p) for p in curve(pts, m)]; W = [w] * m if isinstance(w, (int, float)) else [max(float(x[0]), 1e-4) for x in curve(w, m)]
    H = [onto(o, p, d) for p in P]; bm = bmesh.new(); rows = []
    for i, (p, N) in enumerate(H):
        T = (H[min(i + 1, m - 1)][0] - H[max(i - 1, 0)][0]).normalized(); S = N.cross(T).normalized(); row = []; ww = W[i] * (1 + R.uniform(-jag, jag))
        for s in (-1, 0, 1):
            q, Nn = onto(o, p + S * s * ww, d) if s else (p, N); row.append(bm.verts.new(q + Nn * (lift + dome if s == 0 else lift * .35)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in (0, 1): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bm.normal_update()
    if sum((f.normal * f.calc_area() for f in bm.faces), V3()).dot(sum((h[1] for h in H), V3())) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    q = keep(K._finish(name, bm, mat, lump=0, dents=0)); DECAL.add(q.name); return q


# ---------------------------------------------------------------- faces
def _cap(name, c, d, r, w, h, mat, n=14, rise=1.04):
    """a round or flat pupil lying on an eyeball"""
    d = V3(d).normalized(); X = d.cross(V3((0, 0, 1))).normalized() if abs(d.z) < .98 else V3((1, 0, 0)); Z = X.cross(d); bm = bmesh.new(); m = bm.verts.new(c + d * r * (rise + .04)); A, B = [], []
    for i in range(n):
        g = 2 * pi * i / n
        for L, s in ((A, .62), (B, 1.0)):
            x, z = cos(g) * w * s, sin(g) * h * s; y = math.sqrt(max(0, 1 - x * x - z * z)); L.append(bm.verts.new(c + (X * x + Z * z + d * y) * r * (rise + (.03 if s < 1 else -.045))))
    for i in range(n): j = (i + 1) % n; bm.faces.new((m, A[i], A[j])); bm.faces.new((A[i], B[i], B[j], A[j]))
    bm.normal_update()
    if bm.faces[:][0].normal.dot(d) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    o = keep(K._finish(name, bm, mat, lump=0, dents=0)); DECAL.add(o.name); return o


def bead(name, c, r, mat, sub=2): return keep(ell(name, c, r, mat, sub=sub, dents=0, lump=0))


def look(prefix, spots, r, iris=WHITE, pupil=.62, lid='#8A6A4A', crease='#3A221A', slit=None, shine=(-.35, .55), ring=None):
    """open and shut eyes. spots: [(centre, direction it looks), ...]. slit (w, h) makes a flat pupil. ring: a rim round the pupil"""
    op, sh = [], []
    for i, (c, d) in enumerate(spots):
        c, d = V3(c), V3(d).normalized(); X = d.cross(V3((0, 0, 1))).normalized() if abs(d.z) < .98 else V3((1, 0, 0)); Z = X.cross(d)
        op.append(bead(f'{prefix}i{i}', c, r, clay(iris, .9) if iris else eye_black()))
        if ring: op.append(_cap(f'{prefix}r{i}', c, d, r, *(q * 1.28 for q in (slit or (pupil, pupil))), clay(ring, .9), rise=1.01))
        if iris: op.append(_cap(f'{prefix}p{i}', c, d, r, *(slit or (pupil, pupil)), eye_black(), rise=1.05))
        q = (d + X * shine[0] + Z * shine[1]).normalized(); op.append(bead(f'{prefix}s{i}', c + q * r * (1.02 if iris else .93), r * .21, eye_white(), 1))
        sh.append(bead(f'{prefix}l{i}', c, r * 1.03, C(lid, .2)))
        sh.append(horn(f'{prefix}c{i}', [c + (d * .80 - X * .78 - Z * .02).normalized() * r * 1.06, c + (d - Z * .30).normalized() * r * 1.10, c + (d * .80 + X * .78 - Z * .02).normalized() * r * 1.06], r * .15, C(crease), seg=4, m=6, r1=.6))
    return op, sh


# ---------------------------------------------------------------- crab parts
def leg(name, p, r, mat, tip, flat=.75, knee=None):
    """hip, knee, ankle, toe"""
    a, b, c, d = [V3(q) for q in p]; mid = a.lerp(b, .5) + V3((0, 0, r * .25)); o = [sweep(name + 'a', [a, mid, b], [r * .8, r * 1.02, r * .82], mat, seg=10, per=4, flat=flat, dents=1)]
    o.append(sweep(name + 'b', [b + (b - a).normalized() * -r * .1, b.lerp(c, .45), c], [r * .80, r * .86, r * .60], knee or mat, seg=10, per=4, flat=flat, dents=1))
    o.append(horn(name + 'c', [c - (d - c) * .08, c.lerp(d, .5) + V3((0, 0, r * .3)), d], r * .60, tip, seg=6, m=4, r1=.25)); return o


def chela(name, L, W, H, mat, gape=.25, out=1, tip=None, tipat=.55, fat=1.0, teeth=None, col=None):
    """a claw along -Y from the wrist at the origin, lying flat. out: side of the fixed finger."""
    palm = loft(name + 'palm', [(0, .02 * L, 0), (0, -.10 * L, 0), (out * .03 * L, -.32 * L, 0), (out * .02 * L, -.60 * L, 0)], [(W * .22, H * .34, H * .30), (W * .40, H * .48, H * .42), (W * .52, H * .54, H * .46), (W * .42, H * .42, H * .38)], mat, seg=20, m=24)
    fx = loft(name + 'fix', [(out * .22 * W, -.48 * L, 0), (out * .34 * W, -.70 * L, 0), (out * .22 * W, -.90 * L, 0), (out * .02 * W, -1.0 * L, 0)], [(W * .22 * fat, H * .36, H * .32), (W * .16 * fat, H * .27, H * .25), (W * .10 * fat, H * .18, H * .17), (W * .04, H * .08, H * .08)], mat, seg=12, m=20)
    dy = loft(name + 'dac', [(-out * .20 * W, -.52 * L, H * .04), (-out * .36 * W, -.72 * L, H * .06), (-out * .24 * W, -.92 * L, H * .04), (-out * .02 * W, -1.03 * L, 0)], [(W * .19 * fat, H * .34, H * .30), (W * .16 * fat, H * .27, H * .25), (W * .10 * fat, H * .18, H * .17), (W * .04, H * .08, H * .08)], mat, seg=12, m=20)
    o = [palm, fx, dy]
    if tip:
        a, b = col if col is not None else rgb(mat['hex'], mat['gloss']), rgb(*tip)
        for q in (fx, dy): paint(q, lambda p, t, g: mixc(a, b, step(tipat - .06, tipat + .06, t)))
    if teeth:
        for i, u in enumerate((.66, .76, .86)): o.append(ell(f'{name}t{i}', (out * W * .17, -u * L, H * .05), (W * .07, W * .06, W * .06), teeth, sub=1, dents=0))
    M = Matrix.Translation((-out * .22 * W, -.54 * L, 0)) @ Matrix.Rotation(out * -gape, 4, 'Z') @ Matrix.Translation((out * .22 * W, .54 * L, 0)); dy.data.transform(M)
    return o


def rnd(name): return random.Random('c2' + name)


# ================================================================ the animals
def fishpaint(back, side, belly, mott=None, k=.35, f=70, lo=-.75, hi=.55, s=0):
    """dark back, bright side, pale belly, with hand-mixed marbling"""
    def fn(p, t, a):
        z = sin(a) + .28 * nz(p, 45, s); c = mixc(mixc(belly, side, step(lo, lo + .55, z)), back, step(hi - .45, hi + .15, z))
        return mixc(c, mott, k * step(.05, .35, nz(p, f, s + 1))) if mott is not None else c
    return fn


def porcelain_crab():
    R = rnd('porc'); sh, rust, tan = '#8A6048', '#A8543A', '#E6CC98'; hair = C('#E3C68E'); a, b, c = rgb(sh, .15), rgb(rust, .15), rgb('#C99A6C', .15)
    out = [(0, -.0290), (.0075, -.0285), (.0130, -.0245), (.0220, -.0165), (.0280, -.0020), (.0270, .0140), (.0185, .0260), (.0085, .0300), (0, .0305)]
    body = puck('pshell', out, .0118, .0090, C(sh), z=.0165, relief=lambda x, y, s, g: -.0020 * math.exp(-((abs(x) - .011) / .003) ** 2) * step(-.02, 0, y) * step(.024, .012, y) - .0016 * math.exp(-((y + .004 - 9 * x * x) / .0025) ** 2))
    paint(body, lambda p, t, g: mixc(mixc(mixc(a, b, step(-.1, .35, nz(p, 55))), c, step(.1, .5, nz(p, 80, 3))), rgb('#EBD2A6', .1), step(1.15, 1.4, t)))
    parts = [body]
    for i in range(9): x, y = R.uniform(-.021, .021), R.uniform(-.018, .024); parts.append(patch(f'pm{i}', body, (x, y, .03), R.uniform(.0018, .0036), C(tan if i % 3 else '#6B3E30'), d=(0, 0, -1), dome=.0005))
    for s in (-1, 1): parts.append(horn(f'brow{s}', [(s * .004, -.026, .022), (s * .003, -.033, .0225)], .0028, C(rust), flat=.7))
    feel = [horn(f'ant{s}', [(s * .012, -.026, .020), (s * .026, -.040, .040), (s * .050, -.030, .058), (s * .066, .004, .060 + s * .004)], .0019, C('#C65D3C', .3), m=13, r1=.45) for s in (-1, 1)]
    P = {'body': (None, parts), 'feel': ((0, -.026, .020), feel)}
    for s, n in ((-1, 'legsL'), (1, 'legsR')):
        o = []
        for i, (y0, ax, ay, ln) in enumerate(((-.010, .97, -.22, 1.0), (.003, 1.0, .20, 1.0), (.015, .84, .58, .92))):
            h = V3((s * .022, y0, .0165)); d = V3((s * ax, ay, 0)); d2 = V3((s * ax, ay - .30, 0)); z = R.uniform(-.001, .001)
            k, w, e = h + d * .026 * ln + V3((0, 0, .0085 + z)), h + d * .026 * ln + d2 * .017 * ln + V3((0, 0, -.004)), h + d * .026 * ln + d2 * .025 * ln
            e.z = .0006; o += leg(f'pl{s}{i}', (h, k, w, e), .0062, C(sh if i != 1 else rust, .1), C('#D9A06A', .2), flat=.7, knee=C('#B4704E', .1))
            for j in range(5): q = h.lerp(k, .35 + j * .16) + V3((0, 0, .003)); o.append(horn(f'ph{s}{i}{j}', [q, q + V3((s * .003, -.004 - .002 * R.random(), .0035))], .0011, hair, seg=4, m=2))
        P[n] = ((s * .018, .002, .016), o)
    for s, n, L, W in ((-1, 'clawL', .066, .036), (1, 'clawR', .056, .029)):
        cl = chela(f'pc{s}', L, W, .017, C(rust, .15), gape=.16 if s > 0 else .30, out=s, fat=1.15, tip=('#F0D6A8', .3), tipat=.72)
        pa, pb = rgb('#9C5540', .15), rgb('#C4835A', .15); paint(cl[0], lambda p, t, g: mixc(pa, pb, step(-.15, .3, nz(p, 60, 5))))
        for j in range(12):                                   # the hairy edge
            t = j / 11; y = -.02 * L - t * .86 * L; x = s * W * (.36 + .22 * sin(min(1, t * 1.25) * pi) - .12 * step(.7, 1, t)); g = R.uniform(-.25, .25)
            cl.append(horn(f'pf{s}{j}', [(x * .85, y, .001), (x + s * .0062 * cos(g), y - .0045 + .004 * sin(g), .0022 + R.uniform(-.001, .002)), (x + s * (.0095 + R.uniform(0, .003)) * cos(g), y - .010 + .006 * sin(g), .0005)], .0024, hair, seg=4, m=3, r1=.3))
        for j in range(5): cl.append(patch(f'pp{s}{j}', cl[0], (R.uniform(-.3, .3) * W, -R.uniform(.12, .55) * L, .02), R.uniform(.0016, .0030), C(tan if j % 2 else '#7A4033'), d=(0, 0, -1), dome=.0006))
        W0 = V3((s * .036, -.026, .0165)); move(cl, loc=W0, rot=(.10, s * -.10, s * (-.42 if s < 0 else -.62)))
        arm = [sweep(f'arm{s}', [(s * .013, -.018, .0165), (s * .026, -.024, .018), W0 + V3((0, -.002, .001))], [.0075, .0090, .0085], C(sh, .1), seg=12, flat=.8)]
        P[n] = ((s * .015, -.018, .0165), arm + cl)
    E = [((s * .0092, -.0290, .0235), (s * .35, -1, .55)) for s in (-1, 1)]; op, st = look('pe', E, .0043, iris=None, lid=rust)
    P['eyes_open'], P['eyes_shut'] = ((0, -.026, .021), op), ((0, -.026, .021), st)
    return animal('porcelainCrab', P)


def butterfish():
    R = rnd('butter'); spine = [(.020, -.070, .0165), (.010, -.054, .0160), (-.008, -.038, .0150), (-.024, -.020, .0140), (-.022, .003, .0135), (.000, .014, .0130), (.022, .024, .0120), (.032, .042, .0115), (.020, .060, .0110), (.002, .068, .0105)]
    secs = [(.0062, .0062, .0070), (.0090, .0112, .0112), (.0094, .0134, .0130), (.0092, .0142, .0135), (.0090, .0140, .0132), (.0085, .0134, .0125), (.0078, .0124, .0115), (.0066, .0110, .0105), (.0050, .0088, .0085), (.0032, .0064, .0062)]
    M = C('#D9973A', .55); gold, back, belly, bar = rgb('#D08A34', .55), rgb('#7E4A24', .55), rgb('#F3CF86', .55), rgb('#8E5326', .55); base = fishpaint(back, gold, belly, bar, .55, 70, hi=.9)
    pt = lambda p, t, a: mixc(base(p, t, a), bar, .55 * step(.35, .9, sin(t * 2 * pi / .068 + 2.2 + 1.2 * nz(p, 90, 4))) * step(-.6, -.1, sin(a)))
    body = paint(loft('bfront', spine, secs, M, m=61, rng=(0, .70)), pt); tail = paint(loft('btail', spine, secs, M, m=61, rng=(.70, 1)), pt)
    S = [V3(p) for p in curve(spine, 101)]; Q = curve(secs, 101); top = lambda t: S[round(t * 100)] + V3((0, 0, Q[round(t * 100)][1])); f, tl = [body], [tail]
    for i in range(12):                                         # black spots with a pale ring, along the back
        t = .185 + i * .068; o, L = (body, f) if t < .69 else (tail, tl); r = .0068 * (1 - .38 * t) * R.uniform(.92, 1.08); a = S[round(t * 100) + 1] - S[round(t * 100) - 1]; g = math.atan2(-a.x, a.y); q = top(t) + V3((R.uniform(-.0008, .0008), 0, .001))
        L += [patch(f'bw{i}', o, q, (r * .90, r * 1.02), C('#FFF0CC', .5), rot=g, dome=.0006, lift=.0010, n=12, jag=.05, fine=True), patch(f'bs{i}', o, q, (r * .60, r * .66), C('#1D1512', .7), rot=g, dome=.0009, lift=.0021, n=11, jag=.05, fine=True)]
    tl.append(fin('bcaud', [(.0045, .0670, .0050), (.0045, .0670, .0165)], [(-.004, .0715, .0015), (-.0125, .0740, .0050), (-.0155, .0745, .0110), (-.0125, .0735, .0170), (-.004, .0710, .0205)], M, th=.0016, rays=5, col=('#B9702C', '#F7D690', '#8E5326')))
    # face: a dark bar through the eye, an upturned sulky mouth
    h = lambda x, y, z: V3((.020, -.070, .0165)) + V3((.848, .530, 0)) * x + V3((-.530, .848, 0)) * y + V3((0, 0, z))        # head space: x right, y back
    for s in (-1, 1): f.append(strip(f'bbar{s}', body, [h(s * .0012, .0095, .0098), h(s * .0085, .0085, .005), h(s * .009, .0070, -.001), h(s * .0060, .0050, -.007)], [.0020, .0030, .0024, .0010], C('#2A1A14', .5), m=7))
    f.append(sweep('blip', [h(-.0070, .0035, -.0030), h(-.0050, -.0035, -.0008), h(0, -.0065, .0006), h(.0050, -.0035, -.0008), h(.0070, .0035, -.0030)], [.0009, .0015, .0018, .0015, .0009], C('#A65E30', .5), seg=8, per=4, dents=0))
    P = {'body': (None, f), 'tail': (tuple(S[70]), tl)}
    for s, n in ((-1, 'finL'), (1, 'finR')):
        b = h(s * .0088, .0235, -.0035); g = lambda x, y, z: b + h(x, y, z) - h(0, 0, 0); P[n] = (tuple(b), [fin(f'bp{s}', [g(0, -.001, .0035), g(0, .001, -.0035)], [g(s * .004, .006, .0065), g(s * .0085, .0115, .0045), g(s * .0095, .0140, -.0005), g(s * .0070, .0115, -.0055), g(s * .003, .006, -.007)], M, th=.0014, rays=4, col=('#D98E2E', '#FBE0A4', '#C9782A'))])
    E = [(h(s * .0058, .0075, .0056), V3((.848, .530, 0)) * s * .95 + V3((.530, -.848, 0)) * .42 + V3((0, 0, .42))) for s in (-1, 1)]; op, st = look('be', E, .0043, iris='#E9B75C', pupil=.68, lid='#A8652C')
    c = tuple(h(0, .008, .005)); P['eyes_open'], P['eyes_shut'] = (c, op), (c, st)
    return animal('butterfish', P)


def lumpsucker():
    R = rnd('lump'); spine = [(0, -.056, .046), (0, -.044, .046), (0, -.022, .047), (0, .004, .047), (0, .028, .046), (0, .046, .044), (.003, .060, .043), (.007, .070, .043)]
    secs = [(.018, .012, .016), (.030, .024, .033), (.040, .036, .044), (.041, .041, .046), (.032, .034, .039), (.018, .020, .024), (.0085, .012, .013), (.0065, .011, .011)]
    back, side, belly = rgb('#3F6F86', .35), rgb('#5C9AA6', .35), rgb('#EE7A3C', .35); M = C('#5C9AA6', .35); mot = rgb('#2F5468', .35)
    def pt(p, t, a):
        z = sin(a) + .22 * nz(p, 40); c = mixc(mixc(belly, side, step(-.40, .12, z)), back, step(.25, .95, z)); return mixc(c, mot, .6 * step(.05, .4, nz(p, 60, 2)) * step(-.2, .2, z))
    crest = lambda t, a: .16 * math.exp(-((a - pi / 2) / .30) ** 2) * step(.18, .42, t) * step(.80, .55, t)
    body = paint(loft('lb', spine, secs, M, seg=32, m=57, rng=(0, .80), rel=crest, dents=6), pt); tail = paint(loft('lt', spine, secs, M, m=57, rng=(.80, 1)), pt); f, tl = [body], [tail]
    # rows of bony studs: along the crest and three down each side
    wart = [C('#8FC4C4', .5), C('#2F5468', .5), C('#A9D4CC', .5)]
    for i in range(8): y = -.028 + i * .0092; f.append(patch(f'lc{i}', body, (0, y, .12), .0050 - .0002 * i, wart[i % 2 * 2], d=(0, 0, -1), dome=.0040, n=7))
    for s in (-1, 1):
        for r, (g, n, y0, y1) in enumerate(((.92, 7, -.026, .038), (.30, 8, -.022, .042), (-.36, 7, -.016, .034))):
            for i in range(n):
                y = y0 + (y1 - y0) * i / (n - 1) + R.uniform(-.0015, .0015); h = g + .12 * sin(i * 1.3 + r); f.append(patch(f'lw{s}{r}{i}', body, (s * .08 * cos(h), y, .047 + .08 * sin(h)), R.uniform(.0034, .0048) * (1 - .3 * i / n), wart[(i + r) % 3] if r < 2 else C('#F7A766', .5), d=(-s * cos(h), 0, -sin(h)), dome=.0032, n=6))
    # sulky wide mouth with full lips, blush, nostril tubes
    f.append(sweep('lip1', [(-.0205, -.0520, .0345), (-.011, -.0630, .0392), (0, -.0665, .0405), (.011, -.0630, .0392), (.0205, -.0520, .0345)], [.0026, .0042, .0047, .0042, .0026], C('#F29A72', .5), seg=12, per=6, dents=0))
    f.append(sweep('lip2', [(-.0185, -.0525, .0320), (-.010, -.0610, .0335), (0, -.0640, .0340), (.010, -.0610, .0335), (.0185, -.0525, .0320)], [.0022, .0036, .0040, .0036, .0022], C('#D9683C', .5), seg=12, per=6, dents=0))
    for s in (-1, 1): f.append(horn(f'lnos{s}', [(s * .0085, -.0590, .0510), (s * .0100, -.0645, .0545)], .0026, C('#8FC4C4', .4), m=3, r1=.75))
    f.append(lathe('lsuck', [(0, 0), (.017, 0), (.0185, .003), (.014, .009), (0, .010)], C('#F7A766', .5), loc=(0, -.016, 0), seg=20, per=3))
    P = {'body': (None, f), 'tail': (tuple(curve(spine, 57)[45]), tl)}
    tl.append(fin('lcf', [(.0068, .066, .035), (.0068, .066, .051)], [(.012, .080, .021), (.018, .089, .030), (.021, .092, .043), (.018, .089, .056), (.012, .080, .065)], M, th=.0021, rays=6, col=('#5C9AA6', '#F2A46A', '#E8743A')))
    P['finD'] = ((0, .040, .076), [fin('ldf', [(0, .029, .078), (.0005, .050, .062)], [(0, .034, .088), (.001, .045, .096), (.003, .058, .090), (.004, .062, .076)], M, th=.0019, rays=5, col=('#4B8296', '#F2A46A', '#E8743A'))])
    f.append(fin('laf', [(0, .033, .011), (.0005, .050, .022)], [(.001, .040, .003), (.002, .052, .002), (.004, .062, .012)], M, th=.0019, rays=4, col=('#EE7A3C', '#F7B27A', '#E8743A')))
    for s, n in ((-1, 'finL'), (1, 'finR')):
        b = V3((s * .036, -.022, .032)); P[n] = (tuple(b), [fin(f'lpf{s}', [b + V3((0, -.004, .011)), b + V3((-s * .001, .001, -.013))], [b + V3((s * .009, .006, .017)), b + V3((s * .018, .015, .012)), b + V3((s * .021, .019, .000)), b + V3((s * .016, .016, -.012)), b + V3((s * .006, .008, -.019))], M, th=.0020, rays=6, bow=.002, col=('#E06A34', '#F9BE84', '#E8743A'))])
    E = [((s * .0235, -.0425, .0585), (s * .75, -1, .25)) for s in (-1, 1)]; op, st = look('le', E, .0078, iris='#F4D9A0', pupil=.60, lid='#4F8796')
    br = [sweep(f'lbr{s}', [(s * .0145, -.0495, .0655), (s * .0235, -.0475, .0690), (s * .0315, -.0375, .0655)], [.0024, .0034, .0024], C('#3F6F86', .35), seg=8, per=4) for s in (-1, 1)]; f += br
    P['eyes_open'], P['eyes_shut'] = ((0, -.042, .058), op), ((0, -.042, .058), st)
    return animal('lumpsucker', P)


def tile(name, c, N, T, rx, ry, h, mat, n=10, th=.0012, jag=.05):
    """one loose scale or petal: a thin dome with a lip, long side along T"""
    R = random.Random(name); c, N = V3(c), V3(N).normalized(); T = V3(T); T = (T - N * T.dot(N)).normalized(); X = T.cross(N); bm = bmesh.new(); m = bm.verts.new(c + N * h); L = [[], [], []]; uv = [(0, 0)]
    for i in range(n):
        g = 2 * pi * i / n; j = 1 + R.uniform(-jag, jag)
        for k, (s, z) in enumerate(((.62, h * .74), (1.0, 0), (.95, -th))): L[k].append((c + (X * cos(g) * rx + T * sin(g) * ry) * s * j + N * z, (s, g)))
    V = []
    for k in L: V.append([bm.verts.new(p) for p, _ in k]); uv += [u for _, u in k]
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((m, V[0][i], V[0][j]))
        for a, b in zip(V, V[1:]): bm.faces.new((a[i], b[i], b[j], a[j]))
    bm.normal_update()
    if sum((f.normal * f.calc_area() for f in bm.faces), V3()).dot(N) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    o = keep(K._finish(name, bm, mat, lump=.0003, dents=0)); UV[o.name] = uv; return o


def warp(objs, fn):
    """bend finished pieces: fn(point) gives the new point"""
    for o in objs:
        for v in o.data.vertices: v.co = fn(v.co.copy())
        o.data.update()
    return objs


def scale_worm():
    R = rnd('worm'); spine = [(.020, -.071, .0125), (.014, -.052, .0110), (-.006, -.034, .0105), (-.020, -.012, .0105), (-.012, .012, .0105), (.012, .026, .0105), (.026, .044, .0100), (.016, .064, .0090)]
    secs = [(.0075, .0050, .0060), (.0110, .0065, .0085), (.0135, .0075, .0095), (.0145, .0080, .0100), (.0140, .0080, .0100), (.0125, .0072, .0095), (.0100, .0060, .0085), (.0055, .0040, .0055)]
    flesh, dark = rgb('#D9805F', .4), rgb('#A5503E', .4); M = C('#D9805F', .4); cut = [0, .20, .40, .60, .80, 1.0]; names = ['body', 'seg1', 'seg2', 'seg3', 'seg4']; S = [V3(p) for p in curve(spine, 201)]; Q = curve(secs, 201); P = {}
    for i, n in enumerate(names):
        o = paint(wt(loft(f'w{n}', spine, secs, M, m=61, rng=(cut[i], cut[i + 1]), dents=0), .6), lambda p, t, a: mixc(flesh, dark, step(.2, .9, sin(t * 2 * pi * 13)))); P[n] = (None if i == 0 else tuple(S[round(cut[i] * 200)]), [o])
    olive, moss, cream, dk = rgb('#8C8A3E', .5), rgb('#4F6A4C', .5), rgb('#F2DC9C', .5), rgb('#3E3A2A', .5); hair = C('#F0C766', .5); n = 13
    for i in range(n):
        t = .075 + .90 * i / (n - 1); k = round(t * 200); c, q = S[k], Q[k]; T = (S[min(k + 1, 200)] - S[k - 1]).normalized(); X = T.cross(V3((0, 0, 1))).normalized(); part = P[names[min(4, int(t / .2))]][1]; f = (.62 + .38 * sin(min(1, t * 2.6) * pi / 2)) * (1 - .42 * step(.72, 1, t)); tone = R.uniform(-.25, .25)
        for s in (-1, 1):
            N = V3((0, 0, 1)) - T * .34 + X * s * .40; r = R.uniform(.94, 1.07); g0 = R.uniform(-.2, .2)
            o = tile(f'tile{i}{s}', c + X * s * q[0] * .62 + V3((0, 0, q[1] * .86 + .0012 + (s > 0) * .0006)), N, T + X * s * g0, .0108 * f * r, .0105 * f * r, .0030 * f, C('#8C8A3E', .5), n=9)
            paint(o, lambda p, u, a: mixc(mixc(mixc(olive, moss, step(-.2, .25, nz(p, 90, 2) + tone)), dk, .8 * step(.75, .3, u) * step(-.35, .1, nz(p, 120, 5) + .1)), cream, step(.70, .98, u) * .9 if u > .01 else .0)); part.append(o)
            part.append(patch(f'tdot{i}{s}', o, c + X * s * q[0] * .66 + V3((0, 0, .03)), .0021 * f, C('#FBEFC4', .5), n=7, dome=.0004, d=-N))
            for j in range(3): a = -.50 + j * .55 + R.uniform(-.1, .1); b = c + X * s * q[0] * .85 + T * (j - 1) * .0018 - V3((0, 0, .001)); L = .0125 * f * R.uniform(.85, 1.15) + .003; part.append(horn(f'ch{i}{s}{j}', [b, b + (X * s * cos(a) + T * sin(a)) * L * .6 + V3((0, 0, .0022 - j * .0008)), b + (X * s * cos(a) + T * sin(a)) * L - V3((0, 0, .0010 + .0012 * j))], .0012, hair, seg=3, m=3, r1=.5))
    # head: four eyes, stout palps, feelers; two threads at the tail
    T = (S[3] - S[0]).normalized(); X = T.cross(V3((0, 0, 1))).normalized(); c = S[0]; h = lambda x, y, z: c + X * x + T * y + V3((0, 0, z)); P['body'][1].append(ell('whead', h(0, -.003, .0015), (.0092, .0085, .0070), C('#D9785A', .5), rot=(0, 0, math.atan2(-T.x, T.y)), sub=3))
    P['feel'] = (tuple(c), [horn(f'wp{s}', [h(s * .0045, -.006, -.001), h(s * .0075, -.0150, .001), h(s * .0110, -.0215, -.0035)], .0032, C('#E8A07A', .4), seg=6, m=5, r1=.3) for s in (-1, 1)] + [horn(f'wa{i}', [h(x, -.007, .003), h(x * 1.7, -.016, .011 + z), h(x * 2.6, -.0235, .009 + z)], .0016, C('#7A4032', .4), m=5, r1=.45) for i, (x, z) in enumerate(((-.0030, 0), (0, .004), (.0030, 0)))])
    e = S[200]; T2 = (S[200] - S[195]).normalized(); X2 = T2.cross(V3((0, 0, 1))); P['seg4'][1].extend(horn(f'wt{s}', [e + X2 * s * .002, e + X2 * s * .006 + T2 * .010 + V3((0, 0, .003)), e + X2 * s * .009 + T2 * .021 - V3((0, 0, .004))], .0018, C('#7A4032', .4), m=5, r1=.4) for s in (-1, 1))
    look_d = lambda s: X * s * .55 - T * .75 + V3((0, 0, .5)); op, st = look('wo', [(h(s * .0054, -.0060, .0070), look_d(s)) for s in (-1, 1)], .0036, iris=None, lid='#C9674C'); op2, st2 = look('wq', [(h(s * .0060, .0008, .0076), look_d(s)) for s in (-1, 1)], .0021, iris=None, lid='#C9674C')
    cc = tuple(h(0, -.003, .005)); P['eyes_open'], P['eyes_shut'] = (cc, op + op2), (cc, st + st2)
    return animal('scaleWorm', P, parents={'seg2': 'seg1', 'seg3': 'seg2', 'seg4': 'seg3'})


def bow(p, y0, k, axis='x', sgn=1):
    """bend everything in front of y0 round a circle (k radians per metre): axis x lifts it, axis z turns it sideways"""
    d = y0 - p.y
    if d <= 0: return p
    a = d * k
    if axis == 'x': h = p.z; return V3((p.x, y0 - (1 / k - h) * sin(a), 1 / k - (1 / k - h) * cos(a)))
    h = p.x * sgn; q = 1 / k - (1 / k - h) * cos(a); return V3((q * sgn, y0 - (1 / k - h) * sin(a), p.z))


def loops(name, outline, rows, mat, seg=66, col=None, wob=0.0, closed=False, mod=None, **k):
    """rings that follow one plan outline: rows are (scale, z). col(i, row) gives the colour, crisp per column. mod(i, row) adds to both."""
    P = [tuple(p) for p in outline]; P = P + [(-x, y) for x, y in P[::-1] if abs(x) > 1e-6]; n = len(P); O = []
    for i in range(seg): u = i / seg * n; j = int(u); O.append(K._cr(*[np.array(P[(j + d) % n], float) for d in (-1, 0, 1, 2)], u - j))
    bm = bmesh.new(); R = []; uv = []
    for r, (q, z) in enumerate(rows): D = [mod(i, r) if mod else (0, 0) for i in range(seg)]; R.append([bm.verts.new((x * (q + D[i][0]), y * (q + D[i][0]), z + D[i][1] + wob * sin(i * 2.4) * (q > .9))) for i, (x, y) in enumerate(O)]); uv += [(r, i) for i in range(seg)]
    for a, b in zip(R, R[1:] + (R[:1] if closed else [])):
        for j in range(seg): bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    bm.normal_update()
    if sum(f.normal.z for f in bm.faces if f.calc_center_median().z > rows[-1][1] + .001) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    o = keep(K._finish(name, bm, mat, lump=.0004, dents=0)); UV[o.name] = uv
    if col: paint(o, lambda p, r, i: col(int(i), int(r)))
    return o


def chiton():
    R = rnd('chi'); L = .066; W = .042; out = [(W * sin(a) * (1 + .06 * cos(a)), -L * cos(a)) for a in [pi * i / 12 for i in range(13)]]; out[0] = (0, -L); out[-1] = (0, L)
    lt, dk = rgb('#EBCB86', .25), rgb('#5F5136', .25); tone = [R.uniform(-.12, .12) for _ in range(90)]
    gird = loops('gird', out, [(.70, .0150), (.86, .0125), (.97, .0070), (1.0, .0036), (.97, .0010), (.80, .0012)], C('#A9853F', .25), seg=78, wob=.0005, col=lambda i, r: mixc(dk, lt, (.92 if i % 6 in (0, 1, 2) else .10) + tone[i]) if r < 4 else dk)
    teal, slate, cream, rust = rgb('#5FA093', .5), rgb('#2F5358', .5), rgb('#F6E2B0', .5), rgb('#C8502F', .5); plates = []; Y = .86 * L; iw = lambda y: W * .80 * math.sqrt(max(0, 1 - (y / Y) ** 2)) ** .85
    edge = [-Y + 2 * Y * i / 8 for i in range(9)]; edge[1] += .003; edge[7] -= .004; fl = [R.random() < .5 for _ in range(8)]
    for i in range(8):
        y0, y1 = edge[i] - (.0040 if i else 0), edge[i + 1] + (.0004 if i < 7 else 0); nu, nv = 14, 4; bm = bmesh.new(); rows, uv = [], []
        for v in range(nv + 2):                                 # each plate laps over the next one, with a small beak
            t = min(1, v / nv); r = []
            for u in range(nu + 1):
                x = u / nu * 2 - 1; bk = ((1 - abs(x)) ** 1.6 * .0050 - .0022) * (i < 7); y = y0 + (y1 - y0) * t + bk * t; w = max(iw(min(max(y - bk * t * .8, -Y * .995), Y * .995)), .0012)
                z = .0100 + .0140 * (1 - abs(x) ** 1.8) * min(1, w / (W * .60)) ** .8 + .0034 * t - (.0030 if v > nv else 0); r.append(bm.verts.new((x * w, y - (.0006 if v > nv else 0), z))); uv.append((t, x))
            rows.append(r)
        for a, b in zip(rows, rows[1:]):
            for u in range(nu): bm.faces.new((a[u], a[u + 1], b[u + 1], b[u]))
        bm.normal_update(); o = keep(K._finish(f'pl{i}', bm, C('#5E8E86', .5), lump=.0005, dents=0)); UV[o.name] = uv; sd = R.random() * 9
        def pp(p, t, x):                                        # a pale flame down the ridge, rust and slate to the sides
            c = mixc(teal, slate, step(-.05, .3, nz(p, 90, sd)) * .8); c = mixc(c, rust, step(.05, .22, nz((p.x * .6, p.y * 1.4, 0), 70, sd + 2))); c = mixc(c, cream, step(.05, -.05, abs(x) - .10 - .20 * t) * (.95 if fl[i] else .35))
            if i in (2, 5): c = mixc(c, cream, step(.40, .52, abs(x)) * step(.95, .8, abs(x)))
            return mixc(c, slate * .8, .85 * step(.80, 1.0, t))
        plates.append(paint(o, pp))
    foot = puck('cfoot', [(x * .74, y * .84) for x, y in out], .004, .0052, C('#EFA37C', .5), z=.0052, pb=6, seg=40, nr=6); head = ell('chead', (0, -L * .74, .0035), (.012, .009, .0042), C('#E08B68', .5), sub=3)
    warp([gird, foot, head] + plates, lambda p: bow(bow(p, .012, 6.5), .05, 5.0, 'z'))
    return animal('chiton', {'body': (None, [gird]), 'shell': ((0, .02, .012), plates), 'foot': ((0, .02, .006), [foot, head])}, target=2600, size=1.4)


def sea_hare():
    R = rnd('hare'); spine = [(.004, -.066, .043), (.003, -.056, .041), (.001, -.040, .031), (0, -.020, .026), (0, .006, .026), (0, .030, .021), (.004, .052, .012), (.012, .071, .006)]
    secs = [(.0125, .0105, .0135), (.0150, .0130, .0165), (.0150, .0130, .0200), (.0205, .0170, .0250), (.0265, .0230, .0255), (.0230, .0200, .0205), (.0130, .0110, .0115), (.0045, .0045, .0050)]
    wine, plum, rose, sole = rgb('#8E3F48', .5), rgb('#4E2A40', .5), rgb('#C96A62', .5), rgb('#E9A08A', .5); M = C('#8E3F48', .5)
    def pt(p, t, a): c = mixc(wine, plum, step(-.1, .35, nz(p, 45)) * .85); c = mixc(c, rose, step(-.2, -.75, sin(a)) * .8); return mixc(c, rose, .55 * step(.06, .0, t))
    body = paint(loft('hb', spine, secs, M, seg=28, m=60, dents=6), pt); f = [body]; pale = [C('#F2B9AE', .5), C('#E8D3C0', .5), C('#D9A3C0', .5)]
    foot = puck('hfoot', [(0, -.040), (.012, -.036), (.021, -.018), (.026, .008), (.021, .034), (.010, .056), (.003, .072), (0, .074)], .006, .003, C('#E08A72', .5), z=.0032, relief=lambda x, y, s, a: .0010 * sin(a * 22) * step(.7, 1, s)); f.append(foot)
    def spots(o, n, box, tag, rr=(.0013, .0032), dd=(0, 0, -1)):
        q = []
        for i in range(n): q.append(patch(f'{tag}{i}', o, V3([R.uniform(*b) for b in box]), R.uniform(*rr), pale[i % 3], n=8, dome=.0005))
        return q
    f += spots(body, 20, ((-.020, .020), (-.070, -.026), (.028, .055)), 'hsa') + spots(body, 16, ((-.028, .028), (-.026, .055), (.006, .024)), 'hsb')
    f.append(strip('hmouth', body, [(-.0060, -.0760, .0405), (-.002, -.0790, .0372), (.004, -.0800, .0362), (.010, -.0790, .0372), (.0140, -.0760, .0405)], [.0004, .0011, .0013, .0011, .0004], C('#3E1F2E', .4), m=8))
    P = {'body': (None, f)}; pw = lambda u: sin(max(0, min(1, u)) * pi) ** .55
    for s, n in ((-1, 'wingL'), (1, 'wingR')):                  # the two great flaps, ruffled, folding over the back
        N = 21; B = [V3((s * (.0095 + .0095 * sin(u * pi)), -.028 + .078 * u, .024 - .012 * u + .006 * sin(u * pi))) for u in [i / (N - 1) for i in range(N)]]; E = []
        for i, b in enumerate(B): u = i / (N - 1); r = sin(u * 21 + s) * .0038 * pw(u); h = .040 * pw(u) * (1 - .12 * u); E.append(b + V3((s * (.0105 * pw(u) + r), -.003 + .007 * u + .001 * sin(u * 17), h + .0018 * sin(u * 13 + s))))
        w = fin(f'hw{s}', B, E, M, th=.0026, rays=11, rows=4, scal=0, bow=s * -.0 + .0); a0 = rgb('#6E3244', .5); paint(w, lambda p, u, v: mixc(mixc(a0, wine, step(.1, .6, v + .5 * nz(p, 50))), rgb('#F0A79A', .5), step(.72, 1, v)))
        P[n] = (tuple((B[0] + B[-1]) / 2), [w] + [patch(f'hwp{s}{i}', w, B[int(u * 20)].lerp(E[int(u * 20)], v) + V3((s * .012, 0, 0)), R.uniform(.0016, .0036), pale[i % 3], n=8, dome=.0006, d=(-s, 0, -.25)) for i, (u, v) in enumerate([(R.uniform(.12, .9), R.uniform(.15, .75)) for _ in range(12)])])
    P['gill'] = ((0, .012, .046), [ell('hsh', (0, .010, .0455), (.0105, .0165, .0055), C('#D98C94', .6), sub=3), *[horn(f'hg{i}', [(-.001 + .002 * (i % 2), .018 + i * .0022, .050), ((i - 2.5) * .0028, .026 + i * .0016, .058), ((i - 2.5) * .0042, .031, .060)], .0022, C('#F2C4B8', .4), m=4) for i in range(6)]])
    ears = []
    for s in (-1, 1):                                           # hare ears, and broad lip feelers
        ears.append(horn(f'hr{s}', [(.003 + s * .0070, -.053, .050), (.003 + s * .0095, -.052, .063), (.003 + s * .0150, -.047 - s * .001, .077 + s * .002)], .0042, C('#B5545A', .5), seg=8, m=7, r1=.35, belly=.28)); ears.append(horn(f'hri{s}', [(.003 + s * .0076, -.0565, .057), (.003 + s * .0104, -.0555, .066), (.003 + s * .0142, -.0515, .0745 + s * .002)], .0019, C('#F2B9AE', .5), seg=6, m=5, r1=.3, belly=.4))
        ears.append(horn(f'ho{s}', [(.003 + s * .0070, -.0690, .042), (.004 + s * .0165, -.0790, .0445), (.004 + s * .0250, -.0800, .0390)], .0056, C('#A84A52', .5), seg=8, m=6, r1=.40, flat=.62, belly=.25))
    P['feel'] = ((.003, -.056, .048), ears)
    E = [((.0035 + s * .0112, -.0625, .0490), (s * .75, -1, .45)) for s in (-1, 1)]; op, st = look('he', E, .0036, iris=None, lid='#7A3644'); f += [ell(f'hen{s}', (.0035 + s * .0105, -.0615, .0485), .0045, C('#D98A80', .5), sub=2, dents=0) for s in (-1, 1)]
    P['eyes_open'], P['eyes_shut'] = ((.003, -.06, .049), op), ((.003, -.06, .049), st)
    return animal('seaHare', P)


def stickleback():
    R = rnd('stick'); spine = [(-.012, -.082, .027), (-.008, -.066, .0245), (-.001, -.046, .0210), (.006, -.022, .0175), (.007, .004, .0150), (.000, .030, .0140), (-.013, .054, .0160), (-.029, .072, .0200)]
    secs = [(.0024, .0026, .0030), (.0048, .0056, .0062), (.0078, .0100, .0100), (.0090, .0118, .0125), (.0082, .0110, .0122), (.0058, .0076, .0082), (.0032, .0034, .0036), (.0028, .0028, .0030)]
    M = C('#8C8A34', .6); back, gold, silver, band = rgb('#5C6B2C', .6), rgb('#D9A93C', .6), rgb('#CFE3DC', .75), rgb('#4A3A20', .6)
    def pt(p, t, a):
        z = sin(a) + .15 * nz(p, 60); c = mixc(mixc(silver, gold, step(-.55, -.15, z)), back, step(.30, .75, z)); c = mixc(c, band, .85 * step(.34, .14, abs(z - .22 + .10 * sin(t * 40))) * step(-.1, .25, nz(p, 80, 3) + .15))
        return mixc(c, back, .6 * step(.62, .74, t) * step(-.6, 0, z))
    body = paint(loft('sb', spine, secs, M, m=61, rng=(0, .62), dents=2), pt); tail = paint(loft('st', spine, secs, M, m=61, rng=(.62, 1), dents=1), pt); S = [V3(p) for p in curve(spine, 101)]; Q = curve(secs, 101); f, tl = [body], [tail]
    at = lambda t, dz=0.0: S[round(t * 100)] + V3((0, 0, Q[round(t * 100)][1] + dz)); sp = []
    for i in range(15):                                         # fifteen little spines, leaning back
        t = .245 + i * .0215; T = (S[round(t * 100) + 2] - S[round(t * 100) - 2]).normalized(); q = at(t, -.001); L = .0088 - .0002 * i + R.uniform(-.001, .001); L *= 1.12; sp.append(horn(f'sp{i}', [q, q + T * L * .12 + V3((0, 0, L * .62)), q + T * L * .52 + V3((0, 0, L))], .0015, C('#FBE9B4', .5), seg=4, m=3, r1=.5))
    U = lambda t, h, dn=1: S[round(t * 100)] + V3((0, 0, dn * h))
    fn = lambda n, dn: fin(n, [U(.575, .0095, dn), U(.70, .0045, dn)], [U(.600, .0185, dn), U(.635, .0190, dn), U(.690, .0120, dn), U(.725, .0060, dn)], M, th=.0013, rays=5, col=('#C9A040', '#F6E3A6', '#8C7A2C'))
    P = {'finD': (tuple(at(.25)), sp + [fn('sdf', 1)])}; f.append(fn('saf', -1))
    e, T = S[100], (S[100] - S[94]).normalized(); tl.append(fin('scf', [e + V3((0, 0, .0026)), e - V3((0, 0, .0026))], [e + T * .006 + V3((0, 0, .0070)), e + T * .015 + V3((0, 0, .0095)), e + T * .0185, e + T * .015 - V3((0, 0, .0095)), e + T * .006 - V3((0, 0, .0070))], M, th=.0014, rays=6, col=('#8C8A34', '#F6E3A6', '#B8862C')))
    P = {'body': (None, f), 'tail': (tuple(S[62]), tl), **P}; T = (S[8] - S[0]).normalized(); X = T.cross(V3((0, 0, 1))).normalized(); Z = X.cross(T); h = lambda x, y, z: S[0] + X * x + T * y + Z * z
    for s in (-1, 1):                                           # gill cover crease, mouth
        f.append(strip(f'sg{s}', body, [h(s * .006, .0345, .0085), h(s * .010, .0370, .002), h(s * .007, .0350, -.0065)], [.0004, .0009, .0004], C('#4A3A20', .5), m=6)); f.append(strip(f'sm{s}', body, [h(s * .0008, -.0024, -.0002), h(s * .0030, .0020, -.0006), h(s * .0040, .0070, -.0022)], [.0005, .0007, .0004], C('#4A2A1A', .5), m=5))
        n = 'finL' if s < 0 else 'finR'; b = h(s * .0088, .0420, -.0020); g = lambda x, y, z: b + X * x + T * y + Z * z
        P[n] = (tuple(b), [fin(f'spf{s}', [g(0, -.001, .0048), g(0, .001, -.0048)], [g(s * .005, .006, .0085), g(s * .011, .012, .0055), g(s * .0125, .0145, -.0010), g(s * .009, .011, -.0075), g(s * .004, .005, -.0085)], M, th=.0013, rays=5, col=('#D9A93C', '#FBEDBE', '#B8862C'))])
    E = [(seat(body, h(s * .02, .0205, .0026), .0043, -X * s, .45), X * s - T * .35 + Z * .25) for s in (-1, 1)]; op, st = look('se', E, .0043, iris='#E3B34A', pupil=.62, lid='#8C8A34'); c = tuple(h(0, .02, .003)); P['eyes_open'], P['eyes_shut'] = (c, op), (c, st)
    return animal('seaStickleback', P, size=1.6)


def velvet_crab():
    R = rnd('velvet'); out = [(0, -.0320), (.0085, -.0315), (.0150, -.0295), (.0270, -.0245), (.0350, -.0150), (.0385, -.0040), (.0335, .0120), (.0225, .0245), (.0100, .0290), (0, .0295)]; blue, brown, dk, red = '#3E6FB8', '#7A4E3C', '#3A2F3A', '#C23A2A'
    groove = lambda x, y, s, g: -.0022 * math.exp(-((abs(x) - .0115 - .15 * abs(y)) / .0028) ** 2) * step(-.018, -.006, y) * step(.020, .010, y) - .0014 * math.exp(-((y - .001 - 6 * x * x) / .0024) ** 2) * step(.024, .012, abs(x))
    body = puck('vs', out, .0150, .0110, C(brown, .1), z=.0265, relief=groove); a, b, c, d = rgb('#7E5240', .08), rgb('#4A4652', .08), rgb('#3F66A0', .2), rgb('#D8C4AE', .2)
    paint(body, lambda p, t, g: mixc(mixc(mixc(a, b, step(-.20, .20, nz(p, 48))), c, max(.95 * step(.70, .95, t) * (t <= 1.05), .75 * step(.10, .34, nz(p, 66, 7)))), d, step(1.12, 1.4, t))); f = [body]
    for s in (-1, 1):                                           # five saw teeth each side, small ones between the eyes
        for i, (x, y, dx, dy) in enumerate(((.0190, -.0285, .30, -1), (.0258, -.0258, .55, -1), (.0315, -.0208, .85, -.9), (.0355, -.0145, 1, -.6), (.0385, -.0060, 1, -.25))): q = V3((s * x * .95, y * .95, .0265)); f.append(horn(f'vt{s}{i}', [q, q + V3((s * dx, dy, .1)).normalized() * .0095], .0046, C('#4F6FA4', .3), flat=.6, m=3))
        for i, x in enumerate((.0020, .0058)): f.append(horn(f'vf{s}{i}', [(s * x, -.0300, .0275), (s * x * 1.1, -.0365, .0282)], .0022, C(blue, .3), flat=.7, m=3))
        f.append(horn(f'va{s}', [(s * .0075, -.0310, .0265), (s * .0140, -.0460, .0330), (s * .0260, -.0560, .0290)], .0014, C(red, .3), m=6, r1=.4))
        f.append(ell(f'vm{s}', (s * .0055, -.0300, .0195), (.0048, .0040, .0062), C('#8A5A48', .2), sub=2, dents=0))
    P = {'body': (None, f)}; tan = C('#A86A4A', .15)
    for s, n in ((-1, 'legsL'), (1, 'legsR')):
        o = []
        for i, (y0, ax, ay, ln) in enumerate(((-.012, .92, -.40, .96), (-.002, 1.0, .02, 1.05), (.009, .93, .40, 1.0))):
            h = V3((s * .029, y0, .0245)); d = V3((s * ax, ay, 0)); k = h + d * .026 * ln + V3((0, 0, .0120 + R.uniform(-.001, .001))); w = k + d * .019 * ln - V3((0, 0, .0140)); e = k + d * .0275 * ln; e.z = .0005
            L = leg(f'vl{s}{i}', (h, k, w, e), .0056, C(brown, .15), C('#D8573A', .4), flat=.85, knee=tan); o += L
            o += [strip(f'vb{s}{i}a', L[0], [h.lerp(k, .25) + V3((0, 0, .006)), k + V3((0, 0, .006))], [.0010, .0017, .0010], C(blue, .4), m=5, d=(0, 0, -1)), strip(f'vb{s}{i}b', L[1], [k.lerp(w, .15) + V3((0, 0, .006)), w + V3((0, 0, .006))], [.0008, .0015, .0008], C(blue, .4), m=5, d=(0, 0, -1))]
        # the paddle
        h = V3((s * .022, .018, .0245)); k = V3((s * .037, .036, .0350)); w = V3((s * .047, .047, .0290)); o += [sweep(f'vpa{s}', [h, h.lerp(k, .5) + V3((0, 0, .003)), k], [.0044, .0054, .0044], C(brown, .15), seg=10, per=4), sweep(f'vpb{s}', [k, w], [.0044, .0050], tan, seg=10, per=4)]
        pd = ell(f'vpp{s}', (s * .0565, .0590, .0265), (.0085, .0145, .0026), C(blue, .4), rot=(-.12, s * .25, s * -.62), sub=3, dents=1); o += [pd, strip(f'vps{s}', pd, [(s * .0505, .0510, .06), (s * .0625, .0675, .06)], [.0008, .0022, .0006], C('#A8C4E8', .4), d=(0, 0, -1), m=6)]
        P[n] = ((s * .024, .004, .024), o)
    for s, n, L, W in ((-1, 'clawL', .062, .027), (1, 'clawR', .054, .0225)):
        cl = chela(f'vc{s}', L, W, .0205, C(brown, .2), gape=.42 if s < 0 else .30, out=s, tip=('#2E2A40', .5), tipat=.62, teeth=C('#F0DCC8', .5), col=rgb('#A84A34', .3)); pa, pb, pc = rgb('#8A4A38', .2), rgb('#5A4048', .2), rgb('#4A7AC4', .35)
        paint(cl[0], lambda p, t, g: mixc(mixc(pa, pb, step(-.1, .3, nz(p, 55, 4))), pc, .9 * step(.45, .85, sin(g) * (abs(cos(g * 2)) ** .5)) * step(.2, .35, t)))
        for j in range(3): cl.append(horn(f'vcs{s}{j}', [(-s * W * (.18 + .10 * j), -L * (.02 + .09 * j), .008), (-s * W * (.34 + .12 * j), -L * (.07 + .10 * j), .013)], .0021, C(blue, .4), m=2))
        W0 = V3((s * .053, -.036, .0330)); move(cl, loc=W0, rot=(-.40, s * .12, s * (.12 if s < 0 else -.10)))
        arm = [sweep(f'var{s}', [(s * .024, -.018, .025), (s * .039, -.026, .0275), (s * .050, -.030, .0290)], [.0072, .0088, .0080], C(brown, .15), seg=12, dents=1), ell(f'vel{s}', (s * .0525, -.0325, .0305), (.0085, .0085, .0082), C('#8A4A38', .2), sub=3, dents=1), horn(f'vsp{s}', [(s * .046, -.034, .034), (s * .044, -.046, .0385)], .0026, C(blue, .4), m=3)]; arm.append(strip(f'vas{s}', arm[0], [(s * .028, -.020, .05), (s * .048, -.030, .05)], [.0008, .0020, .0010], C(blue, .4), m=5, d=(0, 0, -1)))
        P[n] = ((s * .026, -.018, .025), arm + cl)
    E = [((s * .0118, -.0325, .0345), (s * .35, -1, .30)) for s in (-1, 1)]; op, st = look('ve', E, .0054, iris='#E8301E', pupil=.40, lid='#7A4E3C', shine=(-.45, .6)); f += [sweep(f'vst{s}', [(s * .0105, -.0270, .0290), (s * .0116, -.0318, .0335)], [.0038, .0042], C('#4F6FA4', .3), seg=8, per=3) for s in (-1, 1)]
    P['eyes_open'], P['eyes_shut'] = ((0, -.03, .031), op), ((0, -.03, .031), st)
    return animal('velvetSwimmingCrab', P, target=3500, size=1.6)


def squat_lobster():
    R = rnd('squat'); olive, chest, coral, gold = '#6E6A34', '#8A4A2C', '#D0502E', '#E0B060'; a, b, c = rgb('#77692F', .25), rgb('#8E4526', .25), rgb('#4A4A2C', .25)
    spine = [(0, -.034, .0215), (0, -.026, .0220), (0, -.012, .0225), (0, .006, .0225), (0, .014, .0215)]; secs = [(.0100, .0050, .0070), (.0150, .0085, .0100), (.0185, .0110, .0115), (.0190, .0112, .0115), (.0165, .0100, .0100)]
    car = paint(loft('qc', spine, secs, C(olive, .25), m=40, cap=(.5, .4), rel=lambda t, g: .020 * sin(t * 2 * pi * 7) * step(-.2, .2, sin(g))), lambda p, t, g: mixc(mixc(mixc(a, b, step(-.1, .3, nz(p, 50))), c, .7 * step(-.2, -1, sin(t * 2 * pi * 7))), rgb('#D9A06A', .25), step(-.3, -.7, sin(g)))); f = [car]
    for i, y in enumerate((-.0225, -.0145, -.0065, .0015, .0090)): w = [.0125, .0160, .0175, .0175, .0165][i]; f.append(strip(f'qb{i}', car, [(-w, y - .003, .05), (-w * .5, y + .0012, .05), (0, y, .05), (w * .5, y + .0012, .05), (w, y - .003, .05)], [.0004, .0009, .0011, .0009, .0004], C(gold, .4), m=9, d=(0, 0, -1)))   # fringes across the shell
    f.append(horn('qr', [(0, -.031, .0255), (0, -.043, .0285), (0, -.0565, .0290)], .0062, C(coral, .35), seg=6, m=4, flat=.55, r1=.1))   # beak
    for s in (-1, 1):
        for i, (y, l) in enumerate(((-.036, .011), (-.0425, .009), (-.048, .007))): f.append(horn(f'qrs{s}{i}', [(s * .003, y + .003, .0285), (s * (.0065 - i * .0008), y - l * .6, .0310)], .0019, C(coral, .35), m=2))
        for i, y in enumerate((-.022, -.012, -.001, .009)): f.append(horn(f'qe{s}{i}', [(s * .0165, y, .0225), (s * .0225, y - .0055, .0240)], .0020, C(gold, .35), m=2))
    feel = [horn(f'qa{s}', [(s * .0125, -.034, .022), (s * .030, -.050, .038), (s * .054, -.036, .050), (s * .066, .006, .044), (s * .062, .046, .026)], .0019, C(coral, .4), m=11, r1=.4) for s in (-1, 1)]
    P = {'body': (None, f), 'feel': ((0, -.034, .022), feel)}
    # the tail curls under: bands, then a fan
    tl = []
    for i in range(5):
        u = i / 4; g = u * 1.25; y, z = .0165 + .030 * sin(g) * .95, .0215 - .0150 * (1 - cos(g)) * 1.2; w = .0165 - .0035 * u; o = loft(f'qt{i}', [(0, y - .0045 * cos(g), z + .0045 * sin(g)), (0, y + .0045 * cos(g), z - .0045 * sin(g))], [(w, .0105 - .003 * u, .0065), (w * 1.05, .0112 - .003 * u, .0065)], C(chest if i % 2 else olive, .25), seg=18, m=8, cap=(.4, .4), dents=1); tl.append(o)
        tl.append(strip(f'qtb{i}', o, [(-w * .95, y + .003, .05), (0, y + .0045 * cos(g) * .7, .05), (w * .95, y + .003, .05)], [.0004, .0010, .0004], C(gold, .4), m=7, d=(0, 0, -1)))
    for j, (g, L) in enumerate(((-1.05, .020), (-.52, .023), (0, .0215), (.52, .023), (1.05, .020))): o = ell(f'qf{j}', (sin(g) * .0150, .0455 + cos(g) * .0120, .0062 - .0010 * abs(j - 2)), (.0068, L * .55, .0022), C(coral if j % 2 else '#A8542E', .35), rot=(-.16, 0, -g), sub=3, dents=0); tl += [o, strip(f'qfs{j}', o, [(sin(g) * .008, .0455 + cos(g) * .004, .05), (sin(g) * .023, .0455 + cos(g) * .021, .05)], [.0006, .0011, .0005], C(gold, .4), m=5, d=(0, 0, -1))]
    P['tail'] = ((0, .014, .021), tl)
    for s, n in ((-1, 'legsL'), (1, 'legsR')):
        o = []
        for i, (y0, ax, ay, ln) in enumerate(((-.014, .95, -.32, 1.0), (-.004, 1.0, .12, 1.02), (.006, .86, .52, .95))):
            h = V3((s * .0155, y0, .0195)); d = V3((s * ax, ay, 0)); k = h + d * .024 * ln + V3((0, 0, .0125 + R.uniform(-.0015, .0015))); w = k + d * .016 * ln - V3((0, 0, .0120)); e = k + d * .0265 * ln; e.z = .0005; L = leg(f'ql{s}{i}', (h, k, w, e), .0040, C(chest if i % 2 else olive, .25), C(coral, .4), flat=.85, knee=C('#A8622E', .25)); o += L
            for j in range(3): q = h.lerp(k, .35 + .25 * j) + V3((0, 0, .003)); o.append(horn(f'qh{s}{i}{j}', [q, q + V3((s * .002, -.0045, .0035))], .0013, C(gold, .35), seg=4, m=2))
        P[n] = ((s * .013, -.004, .0195), o)
    for s, n, L, W, rz in ((-1, 'clawL', .066, .0185, .10), (1, 'clawR', .058, .0150, -.32)):
        cl = chela(f'qk{s}', L, W, .0120, C(chest, .3), gape=.34 if s < 0 else .16, out=s, tip=(coral, .45), tipat=.42, fat=1.1, teeth=C('#F3DDB4', .5), col=rgb(chest, .3)); paint(cl[0], lambda p, t, g: mixc(mixc(b, a, step(-.15, .25, nz(p, 60, 6))), rgb(coral, .3), .6 * step(.7, 1, t)))
        for j in range(6): t = .08 + j * .095; cl.append(horn(f'qks{s}{j}', [(-s * W * .40, -L * t, .001), (-s * W * .78, -L * (t + .06), .0035)], .0021, C(gold, .4), m=2)); cl.append(horn(f'qkh{s}{j}', [(s * W * .42, -L * t, .001), (s * W * .72, -L * (t + .075), .0015)], .0017, C(gold, .4), m=2))
        W0 = V3((s * .0385, -.0495, .0215)); move(cl, loc=W0, rot=(.04, s * -.12, rz)); arm = [sweep(f'qm{s}', [(s * .0120, -.024, .0205), (s * .024, -.034, .0235), (s * .0355, -.0445, .0225)], [.0050, .0066, .0068], C(olive, .25), seg=12, dents=1), ell(f'qw{s}', W0 + V3((-s * .001, .002, 0)), (.0072, .0080, .0066), C(chest, .3), sub=3, dents=1)]
        for j in range(3): q = V3((s * (.019 + .007 * j), -.033 - .006 * j, .027)); arm.append(horn(f'qms{s}{j}', [q, q + V3((-s * .003, -.006, .003))], .0019, C(coral, .4), m=2))
        P[n] = ((s * .012, -.024, .0205), arm + cl)
    E = [((s * .0098, -.0375, .0290), (s * .45, -1, .45)) for s in (-1, 1)]; op, st = look('qy', E, .0046, iris=None, lid=chest); f += [sweep(f'qst{s}', [(s * .0080, -.0310, .0260), (s * .0095, -.0365, .0282)], [.0034, .0038], C(coral, .3), seg=8, per=3) for s in (-1, 1)]
    P['eyes_open'], P['eyes_shut'] = ((0, -.034, .027), op), ((0, -.034, .027), st)
    return animal('squatLobster', P, target=3500, size=1.6)


def sea_scorpion():
    R = rnd('scorp'); spine = [(-.004, -.066, .0330), (-.003, -.052, .0325), (0, -.034, .0300), (.002, -.012, .0265), (.001, .010, .0230), (-.004, .032, .0200), (-.014, .052, .0190), (-.026, .067, .0200)]
    secs = [(.0170, .0070, .0050), (.0255, .0135, .0085), (.0330, .0210, .0230), (.0290, .0215, .0240), (.0205, .0170, .0190), (.0130, .0120, .0130), (.0072, .0078, .0080), (.0050, .0072, .0072)]
    M = C('#B04A30', .35); brick, cream, choc, belly, rose = rgb('#B8472C', .35), rgb('#EFC98E', .35), rgb('#4E2820', .35), rgb('#F2D9A8', .4), rgb('#D9785C', .35)
    def pt(p, t, a):
        z = sin(a); n = nz(p, 45); c = mixc(brick, rose, step(-.2, .2, nz(p, 70, 3))); sad = sin(t * 2 * pi * 3.1 + 1.0 + n * 1.6); c = mixc(c, choc, .9 * step(.25, .6, sad) * step(-.5, 0, z)); c = mixc(c, cream, .95 * step(.35, .7, -sad) * step(-.1, .22, n))
        return mixc(c, belly, step(-.30, -.70, z + .2 * n))
    body = paint(loft('xb', spine, secs, M, seg=30, m=57, rng=(0, .72), dents=6), pt); tail = paint(loft('xt', spine, secs, M, m=57, rng=(.72, 1)), pt); f, tl = [body], [tail]; S = [V3(p) for p in curve(spine, 101)]; Q = curve(secs, 101)
    f.append(ell('xmouth', (-.003, -.046, .0215), (.0235, .0200, .0095), C('#8E2A34', .7), sub=3, dents=0)); f.append(ell('xtong', (-.003, -.050, .0175), (.0110, .0130, .0045), C('#E58F86', .7), sub=3, dents=0))
    jaw = [paint(loft('xj', [(-.001, -.026, .0125), (-.002, -.044, .0100), (-.003, -.060, .0095), (-.004, -.071, .0105)], [(.0270, .0050, .0085), (.0275, .0045, .0080), (.0220, .0040, .0065), (.0110, .0030, .0040)], M, seg=24, m=24, cap=(.3, .7)), lambda p, t, a: mixc(mixc(brick, belly, step(-.1, -.7, sin(a))), choc, .9 * step(.15, .5, sin(p.x * 420 + 1)) * step(-.75, -.2, sin(a)) * step(.5, .1, sin(a))))]
    lipc = C('#F0A87C', .5); jaw.append(sweep('xl1', [(-.0275, -.034, .0150), (-.0225, -.058, .0140), (-.004, -.0755, .0140), (.0150, -.058, .0140), (.0245, -.034, .0150)], [.0024, .0030, .0032, .0030, .0024], lipc, seg=10, per=7, dents=0)); f.append(sweep('xl2', [(-.0270, -.036, .0265), (-.0225, -.058, .0285), (-.004, -.0730, .0300), (.0150, -.058, .0285), (.0240, -.036, .0265)], [.0024, .0034, .0036, .0034, .0024], C('#D9785C', .5), seg=10, per=7, dents=0))
    bone = C('#F6E3B8', .5)
    for s in (-1, 1):                                           # the long cheek spine, a short one below, horns on the brow and nape
        f.append(horn(f'xs{s}', [(s * .029, -.036, .034), (s * .042, -.026, .0385), (s * .0545, -.010, .0400)], .0044, bone, seg=6, m=5, r1=.12)); f.append(horn(f'xs2{s}', [(s * .029, -.036, .024), (s * .0400, -.028, .0230)], .0034, bone, m=3)); f.append(horn(f'xn{s}', [(s * .009, -.014, .046), (s * .0110, -.006, .0535)], .0030, C('#C9563A', .4), m=3)); f.append(horn(f'xh{s}', [(s * .0050 - .003, -.0610, .0400), (s * .0065 - .003, -.0650, .0455)], .0022, bone, m=3))
        for i in range(8): t = .40 + i * .062; q, w = S[round(t * 100)], Q[round(t * 100)][0]; o, L = (body, f) if t < .71 else (tail, tl); L.append(patch(f'xk{s}{i}', o, q + V3((s * w * .9, 0, w * .42)), .0021, C('#F6E3B8', .5), n=7, dome=.0016, fine=False))
        for i, (x, y) in enumerate(((.012, -.030), (.020, -.040), (.006, -.022))): f.append(patch(f'xq{s}{i}', body, (s * x + R.uniform(-.002, .002), y + R.uniform(-.002, .002), .08), R.uniform(.0022, .0034), C('#F6E3B8' if i % 2 else '#5E2F26', .4), d=(0, 0, -1), dome=.0010))
        jaw.append(horn(f'xb{s}', [(s * .0265 - .001, -.036, .0145), (s * .0325, -.040, .0085), (s * .0335, -.0425, .0035)], .0021, C('#F6F1E6', .5), m=4, r1=.4))
        f.append(horn(f'xf{s}', [(s * .0135 - .002, -.0450, .0475), (s * .0170 - .002, -.0415, .0560)], .0024, C('#D9785C', .4), m=3, flat=.5))
    band = lambda c0, c1, c2: (lambda p, u, v: mixc(mixc(rgb(c0, .35), rgb(c1, .35), step(-.2, .5, sin(v * 13 - .6))), rgb(c2, .35), .35 * (round(u * 30) % 2)))
    top = lambda t: S[round(t * 100)] + V3((0, 0, Q[round(t * 100)][1])); P = {'body': (None, f), 'tail': (tuple(S[72]), tl), 'jaw': ((0, -.030, .018), jaw)}
    d1 = fin('xd1', [top(t) - V3((0, 0, .002)) for t in (.37, .44, .52)], [top(.36) + V3((0, 0, .012)), top(.42) + V3((0, 0, .0205)), top(.49) + V3((0, 0, .0165)), top(.55) + V3((0, 0, .004))], M, th=.0018, rays=6, rows=3, scal=.42); d2 = fin('xd2', [top(t) - V3((0, 0, .002)) for t in (.56, .64, .71)], [top(.57) + V3((0, 0, .013)), top(.63) + V3((0, 0, .019)), top(.70) + V3((0, 0, .015)), top(.755) + V3((0, 0, .005))], M, th=.0017, rays=6, rows=3, scal=.22)
    P['finD'] = (tuple(top(.4)), [paint(d1, band('#5E2A20', '#F0B878', '#C9563A')), paint(d2, band('#5E2A20', '#F0B878', '#C9563A'))]); f.append(paint(fin('xaf', [S[58] - V3((0, 0, .014)), S[71] - V3((0, 0, .010))], [S[60] - V3((0, 0, .0215)), S[67] - V3((0, 0, .0215)), S[75] - V3((0, 0, .015))], M, th=.0016, rays=5, scal=.2), band('#B8472C', '#F6DDA8', '#C9563A')))
    e, T = S[100], (S[100] - S[94]).normalized(); tl.append(paint(fin('xc', [e + V3((0, 0, .0070)), e - V3((0, 0, .0070))], [e + T * .010 + V3((0, 0, .0125)), e + T * .020 + V3((0, 0, .0120)), e + T * .0245, e + T * .020 - V3((0, 0, .0120)), e + T * .010 - V3((0, 0, .0125))], M, th=.0019, rays=6, rows=3), band('#5E2A20', '#F0B878', '#C9563A')))
    for s, n in ((-1, 'finL'), (1, 'finR')):                    # broad banded fans it props itself up on
        b = V3((s * .0275, -.0140, .0180)); P[n] = (tuple(b), [paint(fin(f'xp{s}', [b + V3((-s * .002, -.0050, .0085)), b + V3((-s * .003, .0010, -.0110))], [b + V3((s * .0100, .0020, .0170)), b + V3((s * .0230, .0100, .0130)), b + V3((s * .0300, .0140, .0010)), b + V3((s * .0265, .0090, -.0115)), b + V3((s * .0130, .0000, -.0175)), b + V3((s * .0030, -.0030, -.0175))], M, th=.0021, rays=8, rows=3, scal=.16, bow=.002), band('#5E2A20', '#F6C98C', '#C9563A'))])
    E = [((s * .0155 - .002, -.0465, .0445), (s * .62, -.85, .45)) for s in (-1, 1)]; op, st = look('xe', E, .0074, iris='#EFA43A', pupil=.58, lid='#A8432A'); f += [sweep(f'xbr{s}', [(s * .0080 - .002, -.0510, .0505), (s * .0150 - .002, -.0495, .0530), (s * .0225 - .002, -.0420, .0490)], [.0020, .0030, .0022], C('#7E3524', .35), seg=8, per=4) for s in (-1, 1)]
    P['eyes_open'], P['eyes_shut'] = ((0, -.046, .044), op), ((0, -.046, .044), st)
    return animal('longSpinedSeaScorpion', P, target=3500)


def sea_lemon():
    R = rnd('lemon'); out = []
    for i in range(17): a = pi * i / 16; out.append((.047 * sin(a) * (1 + .05 * cos(a) + (.035 * sin(a * 7 + 1) if 0 < i < 16 else 0)), -.066 * cos(a) * (1 + .02 * sin(a * 6))))
    out[0] = (0, out[0][1]); out[-1] = (0, out[-1][1]); lem, deep, mauve, cream, moss = rgb('#F0C532', .5), rgb('#E09A22', .5), rgb('#B8707C', .5), rgb('#FBE9A4', .5), rgb('#8C8A42', .5)
    man = puck('lm', out, .0310, .0035, C('#F0C532', .5), z=.0095, seg=84, nr=14, pt=2.6, dents=8, relief=lambda x, y, s, a: .0016 * sin(a * 9 + 1) * step(.75, 1, s) + .0010 * nz((x, y, 0), 130))
    def mp(p, s, a):
        c = mixc(lem, deep, step(-.1, .35, nz(p, 45))); c = mixc(c, mauve, .85 * step(.16, .34, nz(p, 38, 4))); c = mixc(c, moss, .7 * step(.22, .36, nz(p, 42, 7))); c = mixc(c, cream, step(.86, 1.0, s)); return mixc(c, deep, step(1.05, 1.2, s))
    paint(man, mp); f = [man]; foot = [puck('lf', [(x * .74, y * (.95 if y < 0 else .90)) for x, y in out], .004, .0052, C('#F0A23C', .5), z=.0052, pb=6, seg=40, nr=6)]
    col = [C('#FBE07A', .55), C('#F0C532', .55), C('#F6EBC0', .55), C('#C98A8E', .5), C('#E8A83A', .55)]
    pts = []                                                    # warts of every size, crowded
    while len(pts) < 84:
        a, q = R.uniform(0, 2 * pi), math.sqrt(R.random()) * .97; x, y = .045 * q * cos(a), .063 * q * sin(a); r = R.uniform(.0014, .0042) * (1.05 - .35 * q)
        if all((x - u) ** 2 + (y - v) ** 2 > (r + w) ** 2 * .80 for u, v, w in pts) and (abs(abs(x) - .011) > .0065 or abs(y + .048) > .010) and (x * x + (y - .042) ** 2 > .013 ** 2): pts.append((x, y, r))
    for i, (x, y, r) in enumerate(pts): f.append(patch(f'lw{i}', man, (x, y, .08), r, col[3 if nz((x, y, .03), 38, 4) > .16 else R.choice((0, 0, 1, 2, 4))], d=(0, 0, -1), dome=r * .62, n=7, fine=r > .0024))
    P = {'body': (None, f), 'foot': ((0, 0, .006), foot)}
    feel = []
    for s in (-1, 1):                                           # leafy horns in little collars
        b, N = onto(man, (s * .0130, -.0440, .08), (0, 0, -1)); feel.append(ring(f'lrc{s}', b + V3((0, 0, .0008)), .0042, .0014, C('#F6EBC0', .5), n=8)); feel.append(loft(f'lr{s}', [b - V3((0, 0, .003)), b + V3((s * .0010, -.0010, .005)), b + V3((s * .0025, -.0020, .0115)), b + V3((s * .0040, -.0020, .0170))], [(.0026, .0026, .0026), (.0034, .0034, .0034), (.0032, .0032, .0032), (.0014, .0014, .0014)], C('#D98A3A', .5), seg=10, m=20, up=(0, 1, 0), rel=lambda t, a: .16 * sin(t * 2 * pi * 5) * step(.25, .4, t), dents=0))
    P['feel'] = ((0, -.044, .032), feel); g = []; c, N = onto(man, (0, .0420, .08), (0, 0, -1)); g.append(ring('lgc', c + V3((0, 0, .0006)), .0085, .0019, C('#F6EBC0', .5), n=12, wob=.0006))
    for i in range(8):                                          # the feathery flower of gills at the back
        a = 2 * pi * i / 8 + R.uniform(-.1, .1); d = V3((cos(a), sin(a), 0)); t = V3((-sin(a), cos(a), 0)); b = c + d * .0045 - V3((0, 0, .001)); L = R.uniform(.0140, .0170); Z = V3((0, 0, 1))
        g.append(fin(f'lg{i}', [b - t * .0012, b + t * .0012], [b - t * .0066 + d * L * .35 + Z * L * .45, b - t * .0056 + d * L * .75 + Z * L * .90, b + d * L * .95 + Z * L * 1.05, b + t * .0056 + d * L * .75 + Z * L * .90, b + t * .0066 + d * L * .35 + Z * L * .45], C('#F6D9A8', .5), th=.0014, rays=4, rows=2, scal=.30, bow=-.0016, col=('#D98A5E', '#FFF6DC', '#EBAA84')))
    P['gill'] = (tuple(c), g); E = [((s * .0085, -.0555, .0248), (s * .4, -1, .7)) for s in (-1, 1)]; E = [(onto(man, (c0[0], c0[1], .08), (0, 0, -1))[0] + V3((0, 0, .0004)), d) for c0, d in E]; op, st = look('ly', E, .0026, iris=None, lid='#D99A2A')
    P['eyes_open'], P['eyes_shut'] = ((0, -.055, .025), op), ((0, -.055, .025), st)
    warp([o for _, os_ in P.values() for o in os_], lambda p: bow(bow(p, -.005, 6.0), .06, 3.2, 'z', -1))
    P = {n: (tuple(bow(bow(V3(v), -.005, 6.0), .06, 3.2, 'z', -1)) if v else None, o) for n, (v, o) in P.items()}
    return animal('seaLemon', P, size=1.45)


def gray_slug():
    R = rnd('gray'); spine = [(-.012, -.070, .0165), (-.010, -.058, .0160), (-.004, -.038, .0140), (.003, -.012, .0135), (.004, .016, .0125), (-.003, .042, .0095), (-.016, .064, .0055), (-.026, .076, .0035)]
    secs = [(.0085, .0070, .0085), (.0115, .0095, .0120), (.0145, .0125, .0130), (.0185, .0145, .0130), (.0170, .0135, .0120), (.0115, .0095, .0090), (.0055, .0048, .0052), (.0022, .0022, .0028)]
    pale, mush, plum = rgb('#EBD6C6', .5), rgb('#B79C97', .5), rgb('#8A6E78', .5); M = C('#D9C0B4', .5)
    body = paint(loft('gb', spine, secs, M, seg=22, m=50), lambda p, t, a: mixc(mixc(mush, plum, .8 * step(.0, .35, nz(p, 90))), pale, max(step(.17, .10, t) * step(.35, .8, sin(a)), step(-.2, -.7, sin(a)), step(-.05, -.35, nz(p, 80, 2)) * .7))); f = [body]
    f.append(puck('gf', [(0, -.076), (.009, -.072), (.013, -.050), (.018, -.012), (.016, .018), (.010, .044), (.003, .066), (0, .072)], .003, .0030, C('#F2D9CC', .5), z=.0032, seg=40, nr=6)); S = [V3(p) for p in curve(spine, 101)]; Q = curve(secs, 101); warp([f[1]], lambda p: V3((p.x + S[max(0, min(100, round((p.y + .070) / .146 * 100)))].x, p.y, p.z)))
    P = {'body': (None, f)}; cer = []; tones = [(rgb('#A08480', .5), rgb('#FBF1E6', .5)), (rgb('#86687A', .5), rgb('#F2CFC8', .5)), (rgb('#B8988A', .5), rgb('#FFF8EC', .5)), (rgb('#94809A', .5), rgb('#F6DCE2', .5))]
    rows = 15                                                   # the shaggy coat, bare in the middle, swept back
    for i in range(rows):
        t = .20 + .70 * i / (rows - 1); k = round(t * 100); c, q = S[k], Q[k]; T = (S[min(100, k + 1)] - S[k - 1]).normalized(); X = T.cross(V3((0, 0, 1))).normalized(); gap = .02 if t < .5 else -.10
        for s in (-1, 1):
            for j in range(3 if t > .25 else 2):
                g = pi / 2 - s * (gap + .42 + j * .50 + (i % 2) * .20 + R.uniform(-.08, .08)); d = X * cos(g) + V3((0, 0, 1)) * sin(g); b = c + X * cos(g) * q[0] * .92 + V3((0, 0, sin(g) * (q[1] if sin(g) > 0 else q[2]) * .92)); L = R.uniform(.0185, .0245) * (1 - .12 * j) * (.72 + .38 * sin(min(1, max(0, (t - .10) / .8)) * pi)); w = R.uniform(-.0020, .0020)
                o = horn(f'gc{i}{s}{j}', [b, b + d * L * .50 + T * L * .16 + V3((0, 0, .001)), b + d * L * .74 + T * L * .62 + X * w - V3((0, 0, .0012 * j))], .0036, C('#A8908C', .5), seg=5, m=4, flat=.62, belly=.36, r1=.30); ca, cb = tones[R.randrange(4)]
                cer.append(paint(o, lambda p, u, a: mixc(ca, cb, step(.45, .95, u))))
    P['cerata'] = (tuple(S[50] + V3((0, 0, .008))), cer); T = (S[8] - S[0]).normalized(); X = T.cross(V3((0, 0, 1))).normalized(); h = lambda x, y, z: S[0] + X * x + T * y + V3((0, 0, z)); feel = []
    for s in (-1, 1):
        feel.append(paint(horn(f'go{s}', [h(s * .0045, -.0055, .001), h(s * .0110, -.0150, .0050), h(s * .0210, -.0190, .0010 + s * .002)], .0032, M, seg=6, m=6, r1=.4), lambda p, u, a: mixc(mush, pale, u))); feel.append(paint(horn(f'gr{s}', [h(s * .0045, .0085, .0070), h(s * .0065, .0070, .0170), h(s * .0110, .0095, .0255 + s * .001)], .0030, M, seg=6, m=6, r1=.4), lambda p, u, a: mixc(plum, pale, step(.4, 1, u))))
    P['feel'] = (tuple(h(0, .002, .006)), feel); f.append(strip('gm', body, [h(-.0050, -.0065, .0005), h(0, -.0095, -.0015), h(.0050, -.0065, .0005)], [.0004, .0011, .0004], C('#6A4650', .5), m=6))
    E = [(h(s * .0072, .0025, .0052), X * s * .7 - T + V3((0, 0, .45))) for s in (-1, 1)]; op, st = look('gy', E, .0032, iris=None, lid='#A8908C'); c = tuple(h(0, .003, .005)); P['eyes_open'], P['eyes_shut'] = (c, op), (c, st)
    return animal('graySeaSlug', P, target=3500)


def cowrie():
    R = rnd('cow'); W, L, H = .0400, .0520, .0440; out = [(W * sin(a) * (1 - .07 * cos(a)), .010 - L * cos(a)) for a in [pi * i / 12 for i in range(13)]]; out[0] = (0, .010 - L); out[-1] = (0, .010 + L)
    pink, rose, cream = rgb('#E9A093', .7), rgb('#C9706A', .7), rgb('#F6DCC8', .7)
    sh = puck('cs', out, H, .0060, C('#E9A093', .7), z=.0150, seg=64, nr=16, pt=2.0, pb=3, dents=3, dent=.0006); paint(sh, lambda p, s, a: mixc(mixc(pink, rose, .7 * step(-.1, .4, nz(p, 35)) + .3 * step(.7, .2, s)), cream, step(.72, .98, s))); S = [sh]
    for i, (y, r) in enumerate(((-.014, .0078), (.010, .0090), (.034, .0072))): S.append(patch(f'csp{i}', sh, (R.uniform(-.002, .002), y, .1), (r, r * .86), C('#6B2E34', .7), d=(0, 0, -1), dome=.0004, n=12, lift=.0006, fine=True))   # the three spots of a spotted cowrie
    n = 15
    for i in range(n):                                          # fine ribs wrapping round from lip to lip
        y = .010 + L * .90 * (2 * i / (n - 1) - 1); w = W * math.sqrt(max(.02, 1 - ((y - .010) / L) ** 2)); hh = H * math.sqrt(max(.02, 1 - ((y - .010) / L) ** 2)); bend = (i - n // 2) * .0011
        S.append(strip(f'cr{i}', sh, [(1.12 * w * cos(g), y + bend * (1 - sin(g)) * -1.2 + .0008 * sin(g * 5 + i), .015 + 1.12 * hh * sin(g)) for g in [pi * (.03 + .94 * j / 8) for j in range(9)]], [.0008] + [.00125] * 7 + [.0008], C('#FBE6D2', .7), m=13, dome=.0010))
    P = {'shell': ((0, .040, .015), S)}; org, yel, scar = rgb('#EE8A2E', .5), rgb('#F9C64A', .5), rgb('#D9542E', .5)
    man = puck('cm', [(x * 1.10, .010 + (y - .010) * 1.07) for x, y in out], .0145, .0060, C('#EE8A2E', .5), z=.0085, seg=72, nr=8, pt=5, relief=lambda x, y, s, a: .0038 * sin(a * 11 + 1.5 * sin(a * 3)) * step(.70, .95, s) * step(1.01, .97, s)); paint(man, lambda p, s, a: mixc(mixc(org, scar, .8 * step(0, .35, nz(p, 60))), yel, step(-.15, -.4, nz(p, 70, 3))))
    foot = puck('cf', [(0, -.066), (.012, -.063), (.020, -.050), (.026, -.010), (.026, .030), (.018, .060), (.008, .080), (0, .085)], .0062, .0040, C('#F6B04E', .5), z=.0042, seg=48, nr=8); F = [man, foot]
    head = loft('ch', [(0, -.034, .0120), (0, -.050, .0135), (0, -.062, .0145), (0, -.069, .0140)], [(.0130, .0080, .0080), (.0125, .0085, .0085), (.0115, .0085, .0085), (.0085, .0065, .0065)], C('#F2A040', .5), seg=18, m=20); F.append(head)
    for i in range(20): a = R.uniform(-.2, pi + .2) if i % 2 else R.uniform(pi, 2 * pi); x, y = 1.03 * W * 1.06 * cos(a), .010 + 1.03 * L * 1.04 * sin(a); F.append(patch(f'cd{i}', man, (x, y, .020), R.uniform(.0018, .0034), C(R.choice(('#FBE08A', '#8E2F28', '#FBE08A', '#F6F1E6')), .5), n=8, dome=.0012, fine=False))
    sip = loft('csi', [(.004, -.030, .024), (.006, -.044, .034), (.010, -.054, .046), (.013, -.058, .053)], [(.0062, .0062, .0062), (.0058, .0058, .0058), (.0056, .0056, .0056), (.0068, .0068, .0068)], C('#EE8A2E', .5), seg=12, m=16, cap=(1, .15)); F += [sip, ell('csh', (.0134, -.0585, .0541), (.0048, .0048, .0012), C('#7A2E20', .5), sub=2, dents=0, rot=(.35, .3, 0))]; paint(sip, lambda p, t, a: mixc(org, yel, step(.6, 1, t)))
    F.append(strip('cmo', head, [(-.0055, -.0730, .0125), (0, -.0765, .0105), (.0055, -.0730, .0125)], [.0004, .0011, .0004], C('#7A2E20', .5), m=6))
    P['foot'] = ((0, .02, .008), F); P['feel'] = ((0, -.060, .018), [paint(horn(f'cfe{s}', [(s * .0085, -.0670, .0150), (s * .0170, -.0760, .0210), (s * .0265, -.0830, .0230 + s * .002)], .0036, C('#EE8A2E', .5), seg=7, m=7, r1=.4), lambda p, t, a: mixc(org, yel, step(.3, 1, t))) for s in (-1, 1)])
    P = {'body': (None, [foot]), **P}; F.remove(foot); E = [((s * .0078, -.0610, .0215), (s * .5, -1, .5)) for s in (-1, 1)]; op, st = look('cy', E, .0040, iris=None, lid='#D9742A'); P['eyes_open'], P['eyes_shut'] = ((0, -.062, .019), op), ((0, -.062, .019), st)
    return animal('cowrie', P, parents={'feel': 'foot', 'eyes_open': 'foot', 'eyes_shut': 'foot'})


def star_squirt():
    R = rnd('star'); rock = ell('kr', (0, 0, .018), (.067, .057, .0245), C('#7C7F86'), sub=5, dents=9, dent=.0030, dr=.022, lump=.0040, freq=24, power=.92); ra, rb = rgb('#A89C90'), rgb('#6A6A70'); paint(rock, lambda p, t, a: mixc(ra, rb, step(-.1, .4, nz(p, 40))))
    for v in rock.data.vertices: v.co.z = max(v.co.z, .0004)
    out = [(.0635 * cos(a) * (1 + .07 * sin(3 * a + 1) + .05 * sin(5 * a)), .0535 * sin(a) * (1 + .07 * sin(3 * a + 1) + .05 * sin(5 * a)) - .003) for a in [2 * pi * i / 24 for i in range(24)]]
    jelly = puck('kj', out, .0330, .0100, C('#3A2F63', .8), z=.0185, sym=False, seg=60, nr=12, pt=2.2, dents=5, dent=.0012, lump=.0022, freq=34); ja, jb, jc = rgb('#3A2C6E', .8), rgb('#6A4296', .8), rgb('#22336A', .8); paint(jelly, lambda p, s, a: mixc(mixc(mixc(ja, jb, step(-.05, .35, nz(p, 45))), jc, step(.05, .35, nz(p, 38, 6))), jb, step(.8, 1, s)))
    f = [rock, jelly]; P = {'body': (None, f)}; spots = [(0, -.013), (-.028, -.021), (.029, -.021), (-.012, .014), (.018, .012), (-.041, .004), (.044, .004), (.002, -.040), (.004, .037)]
    hues = [('#FBEFC4', '#F2B93C'), ('#FFF6E0', '#E8823C'), ('#F6D978', '#E8683C'), ('#FBEFC4', '#D9608A'), ('#FFF6E0', '#F2B93C')]
    for k, (x, y) in enumerate(spots):                         # each flower is a ring of little animals round one shared mouth
        c, N = onto(jelly, (x, y, .1), (0, 0, -1)); X = V3((1, 0, 0)); X = (X - N * X.dot(N)).normalized(); Y = N.cross(X); n = R.choice((7, 8, 8, 9)) if k else 9; big = (1.34 if k == 0 else R.uniform(1.0, 1.20)); a0 = R.random() * 6; pale, warm = hues[k % 5] if k else hues[1]; ca, cb = rgb(pale, .6), rgb(warm, .6); o = []; asp = R.uniform(.9, 1.12)
        for i in range(n):
            a = a0 + 2 * pi * i / n + R.uniform(-.08, .08); d = X * cos(a) * asp + Y * sin(a) / asp; L = R.uniform(.0052, .0064) * big; q, Nq = onto(jelly, c + d * (.0032 * big + L) + N * .01, -N); T = (q - c).normalized(); ref = V3((0, 1, 0)); Yr = (ref - Nq * ref.dot(Nq)).normalized(); Xr = Yr.cross(Nq)
            t = patch(f'kp{k}{i}', jelly, q, (.0033 * big * (8 / n) ** .7, L), C(pale, .6), rot=math.atan2(-T.dot(Xr), T.dot(Yr)), n=8, dome=.0022, jag=.03, lift=.0012, fine=True); paint(t, lambda p, u, g: mixc(cb, ca, step(.0040 * big, .0085 * big, (p - c).length))); o.append(t); o.append(patch(f'kd{k}{i}', t, q + T * L * .46 + Nq * .003, .0011 * big, C('#5A2A4A', .6), n=5, d=-Nq, dome=.0002, lift=.0005, fine=False))
        m = patch(f'km{k}', jelly, c, .0040 * big, C(warm, .7), n=9, dome=.0026, lift=.0014, jag=.02, fine=True); o += [m, patch(f'kh{k}', m, c + N * .004, .0020 * big, C('#2A1C3E', .8), d=-N, n=8, dome=.0002, lift=.0004, fine=False)]; P[f'polyp{k + 1}'] = (tuple(c), o)
    for i in range(30):                                         # the jelly's own blood vessels end in tiny knobs round the edge
        a = 2 * pi * i / 30 + R.uniform(-.08, .08); x, y = out[int(a / (2 * pi) * 24) % 24]; f.append(patch(f'kv{i}', jelly, (x * .93, y * .93, .1), R.uniform(.0018, .0028), C('#D9A8E6', .7), n=6, dome=.0016, d=(0, 0, -1), fine=False))
    return animal('starSeaSquirt', P, target=3500, size=1.4)


def stalked_jelly():
    R = rnd('stalk'); weed, wd2 = rgb('#A8283A', .5), rgb('#5E1A2C', .5); f = []; W = C('#A8283A', .5)
    for i, (a, L, w, z) in enumerate(((.3, .058, .011, .012), (1.5, .052, .010, .009), (2.75, .060, .011, .014), (3.9, .050, .010, .010), (5.15, .056, .011, .008))):   # a tuft of red weed to hold on to
        d = V3((cos(a), sin(a), 0)); t = V3((-sin(a), cos(a), 0)); g = R.uniform(-.25, .25); Z = V3((0, 0, 1)); fr = fin(f'jw{i}', [d * .002 - t * .005 + Z * .004, d * .002 + t * .005 + Z * .004], [d * L * .45 - t * w * 1.25 + Z * z * 1.1, d * L * .85 - t * (w * 1.15 - L * g * .2) + Z * z * .5, d * L * 1.0 + t * L * g * .4 + Z * .002, d * L * .85 + t * (w * 1.15 + L * g * .2) + Z * z * .5, d * L * .45 + t * w * 1.25 + Z * z * 1.1], W, th=.0018, rays=4, rows=2, scal=.18, bow=.003)
        f.append(paint(fr, lambda p, u, v: mixc(mixc(weed, wd2, step(.4, 0, v)), rgb('#D9506A', .5), .5 * (round(u * 8) % 2 == 0) * v)))
    f.append(ell('jhold', (0, 0, .006), (.0135, .0125, .0065), C('#7A2036', .5), sub=3, dents=2)); f.append(ell('jfoot', (0, 0, .0115), (.0095, .0090, .0045), C('#8FB89A', .7), sub=3, dents=0))
    # goblet: built upright round z, then tipped toward you
    aqua, rosy, sea = rgb('#7FD0B4', .7), rgb('#C9708A', .7), rgb('#3E9A92', .7); lob = lambda a: .5 + .5 * cos(4 * (a - pi / 4) * 1.0) ; lob8 = lambda a: .5 + .5 * cos(8 * a)
    prof = [(0, .0), (.0060, .0005), (.0066, .008), (.0060, .016), (.0080, .023), (.0180, .031), (.0310, .043), (.0405, .056), (.0445, .063), (.0400, .0610), (.0290, .0475), (.0160, .0375), (.0060, .0350), (0, .0345)]
    def goblet(nm, mat, r0=0.0, seg=64): 
        o = lathe(nm, [(max(0, r + (r0 if r > .02 else 0)), z) for r, z in prof], mat, seg=seg, per=4, dents=0, lump=.0004)
        for v in o.data.vertices:
            r = math.hypot(v.co.x, v.co.y); a = math.atan2(v.co.y, v.co.x); k = step(.020, .044, r); m = 1 + k * (.13 * lob8(a) - .07); v.co.x *= m; v.co.y *= m; v.co.z += k * .0045 * lob8(a)
        return o
    cup = goblet('jcup', glass('#4FD0AE'), seg=48); WT[cup.name] = .8; up = lambda p: math.hypot(p.x, p.y)
    heart = lathe('jheart', [(0, .0), (.0064, .0005), (.0070, .008), (.0063, .016), (.0082, .023), (.0165, .031), (.0205, .0355), (.0175, .0375), (.0060, .0360), (0, .0355)], C('#5FC0A4', .7), seg=32, per=4, dents=0, lump=.0004); paint(heart, lambda p, t, a: mixc(sea, aqua, step(.006, .024, up(p)))); B = [heart]
    inn = lambda r, a: onto(cup, (r * cos(a), r * sin(a), .10), (0, 0, -1))
    for i in range(8):
        a = i * pi / 4; pts = [inn(r, a)[0] + V3((0, 0, .0006)) for r in (.010, .018, .027, .037, .046)]; g = horn(f'jg{i}', pts, .0024, C('#C2486A', .7), seg=5, m=6, r1=.55, belly=.75, flat=.7); B.append(paint(g, lambda p, t, a: mixc(rosy, rgb('#8E2A4E', .7), step(0, .6, sin(t * pi)))))   # the dark gonads run out along each arm
        for j in range(3): B.append(bead(f'jt{i}{j}', inn(.021 + .0090 * j, a + pi / 8 + R.uniform(-.09, .09))[0], R.uniform(.0014, .0019), C('#1FB6CC', .85), 1))   # bright turquoise studs
    m = [keep(ell('jm', (0, 0, .0375), (.0052, .0052, .0050), C('#F6E9C8', .7), sub=2, dents=0))] + [horn(f'jml{i}', [(.003 * cos(a), .003 * sin(a), .039), (.0065 * cos(a), .0065 * sin(a), .0455), (.0092 * cos(a), .0092 * sin(a), .0440)], .0026, C('#F6E9C8', .7), m=4, r1=.5) for i, a in enumerate([pi / 4 + i * pi / 2 for i in range(4)])]; B += m
    A = []                                                      # eight arms, each with a pompom of knobbed tentacles
    for i in range(8):
        a = i * pi / 4; d = V3((cos(a), sin(a), 0)); t = V3((-sin(a), cos(a), 0)); b = d * .0462 + V3((0, 0, .0672)); A.append(keep(ell(f'jab{i}', b, (.0044, .0044, .0040), C('#EAF6DC', .7), sub=2, dents=0)))
        for j in range(5):
            g = -1.15 + 1.15 * j if j < 3 else -.65 + 1.3 * (j - 3); e = .30 if j < 3 else 1.05; v = (d * cos(g) * cos(e) + t * sin(g) * cos(e) + V3((0, 0, sin(e)))).normalized(); L = R.uniform(.0080, .0105); A.append(horn(f'jst{i}{j}', [b, b + v * L], .0013, C('#BFE6CC', .7), seg=3, m=2, r1=.8)); A.append(bead(f'jkn{i}{j}', b + v * L, .0026, C('#F29AA8' if (i + j) % 3 else '#FBEFC4', .8), 1))
    allp = B + A + [cup]; move(allp, rot=(.34, -.10, .2)); move(allp, loc=(0, .004, .0125)); rt = Euler((.34, -.10, .2)).to_matrix(); piv = lambda z: tuple(rt @ V3((0, 0, z)) + V3((0, .004, .0125)))
    return animal('stalkedJellyfish', {'body': (None, f), 'bell': (piv(0), B + [cup]), 'arms': (piv(.05), A)}, target=3500, size=1.4, parents={'arms': 'bell'})


def limpet():
    R = rnd('limp'); L, W = .058, .045; out = [(W * sin(a) * (1 - .10 * cos(a)), .004 - L * cos(a)) for a in [pi * i / 12 for i in range(13)]]; out[0] = (0, .004 - L); out[-1] = (0, .004 + L); H = .0400
    honey, amber, dark, lip = rgb('#D98E34', .8), rgb('#A85A20', .8), rgb('#6E3416', .8), rgb('#F2C878', .8)
    sh = puck('ps', out, H, .0010, C('#D98E34', .8), z=.0085, seg=72, nr=16, pt=1.75, pb=3, dents=3, dent=.0008, relief=lambda x, y, s, a: .0004 * sin(a * 24) * step(.3, .8, s))
    def lean(p): k = max(0, (p.z - .0085) / H); return V3((p.x + .002 * k, p.y - .0170 * k * k, p.z))                     # the peak sits forward
    paint(sh, lambda p, s, a: mixc(mixc(mixc(amber, honey, step(.15, .75, s)), dark, .55 * step(.35, .9, sin(a * 17 + 2 * nz(p, 30)))), lip, step(.86, .99, s) if s <= 1 else 1)); warp([sh], lean); S = [sh]
    glo = [glow('#1FA2FF', 1.0), glow('#38C6FF', 1.0)]; surf = lambda s, a: V3((W * s * cos(a), .004 + L * s * sin(a), .1)); apex = V3((.002, -.013, .1))
    for i, (g, n0, n1) in enumerate(((-.62, .20, .80), (-.05, .14, .92), (.42, .16, .86), (.86, .12, .95), (1.30, .16, .90), (1.76, .12, .96), (2.20, .16, .88), (2.66, .14, .94), (3.18, .16, .90), (3.76, .20, .78), (4.24, .26, .72), (5.22, .24, .74), (4.72, .30, .60))):   # broken lines of kingfisher blue
        e = V3((W * cos(g), .004 + L * sin(g), .1)); u = n0
        while u < n1:
            l = R.uniform(.075, .125); a, b = [apex.lerp(e, q) for q in (u, min(n1, u + l))]; w = .0011 + .0010 * u; S.append(strip(f'pb{i}{int(u * 1000)}', sh, [a, a.lerp(b, .5), b], [w * .55, w, w * .55], glo[i % 2], m=4, d=(0, 0, -1), dome=.0008, lift=.0007)); u += l + R.uniform(.018, .032)
    S.append(patch('pap', sh, apex, (.0050, .0062), C('#F2C878', .8), d=(0, 0, -1), dome=.0010, n=12))
    rim = loops('prim', out, [(.93, .0100), (1.0, .0096), (1.012, .0078), (.985, .0066), (.86, .0085)], C('#F6D898', .7), seg=54, wob=.0004); S.append(rim)
    foot = puck('pf', [(x * .80, y * .86) for x, y in out], .0040, .0062, C('#F2B9A0', .5), z=.0062, pb=5, seg=40, nr=6); fr = []
    for i in range(22): a = 2 * pi * i / 22 + .1; b = V3((W * .90 * cos(a), .004 + L * .90 * sin(a), .0075)); d = V3((cos(a), sin(a), 0)); fr.append(horn(f'pfr{i}', [b, b + d * .0065 - V3((0, 0, .0020)), b + d * R.uniform(.0095, .0125) - V3((0, 0, .0046))], .0014, C('#FBDCC8', .5), seg=4, m=3, r1=.5))
    lift = lambda p: bow(p, .035, 4.6); warp(S + [foot] + fr, lift); q = lift(V3((0, -L * .80, .004)))
    head = loft('ph', [q + V3((0, .012, .004)), q + V3((0, -.004, .002)), q + V3((0, -.0130, -.0005)), q + V3((0, -.0180, -.0025))], [(.0110, .0075, .0080), (.0115, .0085, .0085), (.0100, .0075, .0080), (.0062, .0045, .0050)], C('#F2A88E', .5), seg=18, m=18); mo = strip('pmo', head, [q + V3((-.0055, -.0200, -.0030)), q + V3((0, -.0250, -.0050)), q + V3((.0055, -.0200, -.0030))], [.0004, .0011, .0004], C('#8E3A34', .5), m=6)
    feel = [horn(f'pt{s}', [q + V3((s * .0085, -.0095, .0020)), q + V3((s * .0180, -.0200, .0080)), q + V3((s * .0280, -.0230, .0060 + s * .0015))], .0032, C('#F6C4AC', .5), seg=7, m=7, r1=.4) for s in (-1, 1)]
    E = [(q + V3((s * .0070, -.0095, .0080)), (s * .5, -1, .55)) for s in (-1, 1)]; op, st = look('py', E, .0038, iris=None, lid='#D98A74'); c = tuple(q + V3((0, 0, .004)))
    return animal('blueRayedLimpet', {'body': (None, [foot]), 'shell': (tuple(lift(V3((0, .045, .009)))), S), 'foot': (c, [head, mo] + fr), 'feel': (c, feel), 'eyes_open': (c, op), 'eyes_shut': (c, st)}, size=1.4, parents={'feel': 'foot', 'eyes_open': 'foot', 'eyes_shut': 'foot'})


def edible_crab():
    R = rnd('pie'); out = [(0, -.0370), (.0130, -.0375), (.0300, -.0350), (.0460, -.0265), (.0550, -.0120), (.0545, .0040), (.0430, .0200), (.0270, .0300), (.0120, .0335), (0, .0340)]; pie, brown, pale, crust = rgb('#C8683C', .2), rgb('#9A4128', .2), rgb('#EBC79A', .25), rgb('#E08C54', .2)
    gr = lambda x, y, s, g: -.0020 * math.exp(-((abs(x) - .0135 - .002 * sin(y * 200)) / .0036) ** 2) * step(-.020, -.008, y) * step(.022, .012, y) - .0014 * math.exp(-((y - .003 - 4 * x * x) / .0030) ** 2) * step(.034, .018, abs(x)) + .0007 * nz((x, y, 0), 110)
    body = puck('es', [(x * .965, y * .965) for x, y in out], .0200, .0120, C('#C8683C', .2), z=.0240, relief=gr, dents=7); paint(body, lambda p, t, g: mixc(mixc(mixc(pie, brown, step(-.05, .32, nz(p, 42)) * .9), crust, step(.62, .92, t)), pale, step(1.05, 1.3, t))); f = [body]
    seg = 92; per = 4                                           # the crimped pie edge, front and sides
    def crimp(i, r):
        u = i / seg * 18; front = min(u, 18 - u); k = step(.7, 1.3, front) * step(6.6, 5.8, front); b = abs(sin(pi * (i % seg) / per)); return ((.080 * b - .022) * k * (r in (1, 2, 3)), .0026 * b * k * (r in (1, 2)))
    f.append(loops('ec', out, [(.90, .0335), (.985, .0305), (1.015, .0250), (.985, .0195), (.86, .0180)], C('#E08C54', .25), seg=seg, mod=crimp, col=lambda i, r: mixc(rgb('#9A4128', .25), rgb('#EDA468', .25), .15 + .85 * abs(sin(pi * i / per))) if r in (1, 2) else (crust if r == 0 else pale)))
    for i in range(16): x, y = R.uniform(-.038, .038), R.uniform(-.026, .026); f.append(patch(f'em{i}', body, (x, y, .1), R.uniform(.0014, .0030), C('#F0C48E' if i % 3 else '#7E3422', .3), d=(0, 0, -1), dome=.0005, fine=False))
    for s in (-1, 1): f.append(ell(f'emx{s}', (s * .0062, -.0355, .0165), (.0058, .0046, .0082), C('#EBC79A', .3), rot=(.1, 0, 0), sub=3, dents=0)); f.append(horn(f'eat{s}', [(s * .0085, -.0365, .0260), (s * .0130, -.0450, .0330), (s * .0205, -.0490, .0310)], .0017, C('#9A4128', .3), m=5, r1=.45))
    P = {'body': (None, f)}; hair = C('#6E3420', .1)
    for s, n in ((-1, 'legsL'), (1, 'legsR')):
        o = []
        for i, (y0, ax, ay, ln) in enumerate(((-.012, .98, -.20, .92), (-.001, 1.0, .10, 1.0), (.010, .92, .42, .96), (.019, .72, .72, .84))):
            h = V3((s * (.043 - .004 * i), y0, .0200)); d = V3((s * ax, ay, 0)).normalized(); k = h + d * .0225 * ln + V3((0, 0, .0105 + R.uniform(-.001, .001))); w = k + d * .0165 * ln - V3((0, 0, .0130)); e = k + d * .0245 * ln; e.z = .0005; o += leg(f'el{s}{i}', (h, k, w, e), .0066, C('#B4532F', .2), C('#2E2020', .5), flat=.85, knee=C('#C8683C', .2))
            for j in range(3): q = k.lerp(w, .15 + .33 * j) + V3((0, 0, .0045)); o.append(horn(f'eh{s}{i}{j}', [q, q + d * .005 + V3((0, 0, .0030))], .0015, hair, seg=3, m=2))
        P[n] = ((s * .038, .004, .020), o)
    for s, n, L, W, rz, W0 in ((-1, 'clawL', .064, .037, .86, (-.0560, -.0460, .0220)), (1, 'clawR', .058, .032, -.72, (.0560, -.0440, .0220))):
        cl = chela(f'ek{s}', L, W, .0290, C('#C8683C', .25), gape=.26 if s < 0 else .14, out=s, tip=('#1E1718', .6), tipat=.40, fat=1.25, teeth=C('#3A2A28', .5), col=rgb('#B8583A', .25)); paint(cl[0], lambda p, t, g: mixc(mixc(pie, brown, .8 * step(-.1, .3, nz(p, 48, 4))), pale, .9 * step(-.35, -.9, sin(g))))
        for j in range(7): cl.append(patch(f'ekp{s}{j}', cl[0], (R.uniform(-.34, .34) * W, -R.uniform(.10, .52) * L, .05), R.uniform(.0014, .0026), C('#F0C48E' if j % 3 else '#7E3422', .3), d=(0, 0, -1), dome=.0006, fine=False))
        move(cl, loc=W0, rot=(-.06, s * -.16, rz)); P[n] = ((s * .036, -.022, .020), [sweep(f'ea{s}', [(s * .034, -.020, .0200), (s * .048, -.028, .0225), (s * .0565, -.0385, .0225)], [.0095, .0120, .0118], C('#B4532F', .2), seg=12, dents=1), ell(f'eb{s}', V3(W0) + V3((s * -.001, .003, 0)), (.0125, .0125, .0115), C('#C8683C', .25), sub=3, dents=1)] + cl)
    E = [((s * .0098, -.0395, .0325), (s * .25, -1, .40)) for s in (-1, 1)]; op, st = look('ey', E, .0044, iris=None, lid='#C8683C'); f += [sweep(f'est{s}', [(s * .0092, -.0340, .0290), (s * .0098, -.0385, .0318)], [.0036, .0040], C('#C8683C', .25), seg=8, per=3) for s in (-1, 1)]
    P['eyes_open'], P['eyes_shut'] = ((0, -.036, .030), op), ((0, -.036, .030), st)
    return animal('edibleCrab', P, target=3500, size=1.6)


def spider_crab():
    R = rnd('spid'); out = [(0, -.0370), (.0080, -.0350), (.0160, -.0260), (.0265, -.0080), (.0310, .0100), (.0265, .0265), (.0140, .0355), (0, .0375)]; org, brk, pink, pale = rgb('#D9623A', .2), rgb('#A83E2C', .2), rgb('#EE9A72', .2), rgb('#F2CFA2', .2); Z = .0440
    body = puck('ms', out, .0210, .0130, C('#D9623A', .2), z=Z, seg=60, nr=12, dents=6, relief=lambda x, y, s, g: -.0018 * math.exp(-((abs(x) - .010) / .0028) ** 2) * step(-.012, 0, y)); paint(body, lambda p, t, g: mixc(mixc(mixc(org, brk, step(-.08, .3, nz(p, 48))), pink, step(.1, .35, nz(p, 60, 4))), pale, step(1.1, 1.4, t))); f = [body]; bone = C('#F6D9A8', .4)
    for s in (-1, 1):
        f.append(horn(f'mr{s}', [(s * .0036, -.0320, Z + .003), (s * .0052, -.0430, Z + .0045), (s * .0095, -.0545, Z + .0065)], .0042, bone, seg=6, m=5, r1=.15)); f.append(horn(f'mo{s}', [(s * .0120, -.0300, Z + .004), (s * .0185, -.0370, Z + .008)], .0030, bone, m=3))
        for i, (x, y) in enumerate(((.0195, -.0210), (.0245, -.0110), (.0285, .0000), (.0305, .0110), (.0280, .0220), (.0200, .0310))): d = V3((x, y * .8, .010)).normalized(); f.append(horn(f'me{s}{i}', [(s * x * .94, y, Z + .001), (s * (x + d.x * .0105), y + d.y * .0105 - .002, Z + .0055)], .0034, bone, m=3))
        for i, (x, y) in enumerate(((.0075, -.0190), (.0145, -.0060), (.0165, .0100), (.0125, .0235))): q, N = onto(body, (s * x, y + R.uniform(-.002, .002), .2), (0, 0, -1)); f.append(horn(f'md{s}{i}', [q - N * .001, q + N * R.uniform(.0050, .0075)], .0030, bone, m=2))
        f.append(horn(f'mat{s}', [(s * .0095, -.0335, Z + .001), (s * .0160, -.0470, Z + .002), (s * .0260, -.0530, Z + .006)], .0016, C('#A83E2C', .3), m=5, r1=.45)); f.append(ell(f'mm{s}', (s * .0045, -.0335, Z - .0060), (.0044, .0036, .0070), C('#F2CFA2', .3), sub=2, dents=0))
    for i, y in enumerate((-.022, -.008, .008, .024)): q, N = onto(body, (R.uniform(-.001, .001), y, .2), (0, 0, -1)); f.append(horn(f'mc{i}', [q - N * .001, q + N * (.0085 - .0008 * i)], .0036, bone, m=2))
    for i in range(18): q = (R.uniform(-.025, .025), R.uniform(-.026, .030), .2); f.append(patch(f'mw{i}', body, q, R.uniform(.0014, .0026), C(R.choice(('#F6D9A8', '#F0A27A', '#8E3226')), .3), n=7, d=(0, 0, -1), dome=.0012, fine=False))
    # the garden on its back: green ribbons, red weed, a sponge, a barnacle
    gd = []; at = lambda x, y: onto(body, (x, y, .2), (0, 0, -1)); G = C('#6E9A3C', .4)
    for i, (x, y, a, L, w) in enumerate(((-.016, .008, 2.8, .036, .0062), (.013, .020, .7, .040, .0066), (.003, .006, 1.6, .034, .0056), (-.010, .027, 2.0, .038, .0062), (.019, .004, -.1, .032, .0054), (-.004, -.006, 3.9, .026, .0046))):
        q, N = at(x, y); d = V3((cos(a), sin(a), 0)); t = V3((-sin(a), cos(a), 0)); u = V3((0, 0, 1)); gd.append(fin(f'mg{i}', [q - t * w * .4 - u * .001, q + t * w * .4 - u * .001], [q - t * w + d * L * .45 + u * L * .55, q + d * L * 1.0 + u * L * (.35 + .1 * (i % 3)), q + t * w + d * L * .45 + u * L * .55], G, th=.0013, rays=3, rows=3, scal=.12, bow=.004, col=('#4E7A34', '#A8C25A', '#7E9E44')))
    for i, (x, y, a) in enumerate(((.006, -.012, -.7), (-.006, .014, 2.9), (.016, .012, .3), (-.016, -.004, 3.6))):
        q, N = at(x, y); d = V3((cos(a), sin(a), 0))
        for j in range(3): e = (d * (.35 + .35 * j) + V3((-sin(a), cos(a), 0)) * (.5 * (j - 1)) + V3((0, 0, 1.0 - .2 * j))).normalized(); L = R.uniform(.019, .026); gd.append(horn(f'mrw{i}{j}', [q, q + e * L * .55 + V3((0, 0, .001)), q + e * L + d * .003], .0026, C('#A8283E' if i % 2 else '#D9506A', .4), seg=4, m=4, r1=.6))
    q, N = at(-.0125, -.0130); gd.append(ell('mspo', q + N * .003, (.0072, .0062, .0052), C('#F0B93C', .2), sub=3, dents=0)); q, N = at(.0105, -.0020); gd.append(lathe('mbar', [(.0052, -.001), (.0046, .0030), (.0028, .0052), (.0018, .0050), (0, .0032)], C('#EFE6D2', .2), loc=q, seg=12, per=3))
    for i in range(3): q, N = at(-.0125 + .004 * (i - 1), -.0130 + .003 * (i % 2)); gd.append(patch(f'msh{i}', gd[-1 - i - 1], q + V3((0, 0, .02)), .0011, C('#8E5A1E', .2), n=6, d=(0, 0, -1), fine=False, dome=.0001))
    P = {'body': (None, f), 'weed': ((0, .004, Z + .018), gd)}; fuzz = C('#8C9A44', .2)
    for s, n in ((-1, 'legsL'), (1, 'legsR')):
        o = []
        for i, (y0, ax, ay, ln, up) in enumerate(((-.014, .90, -.50, 1.0, .016), (-.002, 1.0, -.10, 1.05, .020), (.010, .97, .30, 1.0, .017), (.021, .76, .70, .90, .013))):
            h = V3((s * .0245, y0, Z - .003)); d = V3((s * ax, ay, 0)).normalized(); k = h + d * .031 * ln + V3((0, 0, up + R.uniform(-.002, .002))); w = k + d * .0175 * ln; w.z = .0220 + R.uniform(-.002, .002); e = k + d * .0265 * ln; e.z = .0005; L = leg(f'ml{s}{i}', (h, k, w, e), .0047, C('#D9623A' if i % 2 else '#C24E30', .2), C('#F2CFA2', .4), flat=.9, knee=C('#E8845A', .2)); o += L
            for j, u in enumerate((.35, .62)): c = h.lerp(k, u); o.append(patch(f'mlb{s}{i}{j}', L[0], c + V3((0, 0, .008)), .0024, C('#F6D9A8', .3), n=8, dome=.0008, fine=False))
            for j in range(3): c = h.lerp(k, .30 + .26 * j) + V3((0, 0, .0035)); o.append(horn(f'mlh{s}{i}{j}', [c, c + V3((R.uniform(-.003, .003), -.002, .0065))], .0018, fuzz if (i + j) % 2 else bone, seg=4, m=2))
        P[n] = ((s * .020, .003, Z - .002), o)
    for s, n, L, W, W0, ro in ((-1, 'clawL', .050, .0145, (-.0300, -.0560, .0330), (-.42, .1, .42)), (1, 'clawR', .046, .0130, (.0330, -.0540, .0300), (.20, -.1, -.30))):
        cl = chela(f'mk{s}', L, W, .0125, C('#D9623A', .3), gape=.30 if s < 0 else .14, out=s, tip=('#F6E3C0', .5), tipat=.55, col=rgb('#C24E30', .3)); paint(cl[0], lambda p, t, g: mixc(org, pink, step(0, .3, nz(p, 70, 5)))); move(cl, loc=W0, rot=ro)
        P[n] = ((s * .015, -.024, Z - .003), [sweep(f'mar{s}', [(s * .0150, -.0235, Z - .003), (s * .0240, -.0370, Z + .001), (s * .0290, -.0500, W0[2] + .003)], [.0052, .0062, .0060], C('#C24E30', .2), seg=10, dents=1), ell(f'mwr{s}', W0, (.0068, .0068, .0066), C('#E8845A', .2), sub=3, dents=0)] + cl)
    E = [((s * .0128, -.0345, Z + .0085), (s * .45, -1, .35)) for s in (-1, 1)]; op, st = look('my', E, .0048, iris=None, lid='#C24E30'); P['eyes_open'], P['eyes_shut'] = ((0, -.034, Z + .006), op), ((0, -.034, Z + .006), st)
    return animal('spiderCrab', P, target=3500, size=1.6)


def curled_octopus():
    R = rnd('octo'); red, rust, cream, peach = rgb('#D95A34', .5), rgb('#9E3826', .5), rgb('#F8E4CC', .5), rgb('#EE9468', .5); M = C('#D95A34', .5)
    def skin(p, t, a): return mixc(mixc(red, rust, step(-.02, .32, nz(p, 55))), peach, .8 * step(.12, .36, nz(p, 70, 4)))
    man = loft('om', [(0, -.020, .040), (0, -.010, .050), (.001, .008, .057), (.003, .030, .058), (.005, .048, .050)], [(.0195, .0150, .0165), (.0205, .0155, .0190), (.0245, .0190, .0230), (.0270, .0215, .0240), (.0150, .0130, .0130)], M, seg=30, m=40, dents=6, lump=.0014); paint(man, skin)
    web = puck('ow', [(.040 * cos(a) * (1 + .13 * cos(8 * a)), .036 * sin(a) * (1 + .13 * cos(8 * a)) - .012) for a in [2 * pi * i / 40 for i in range(40)]], .0270, .0060, M, z=.0085, sym=False, seg=64, nr=10, pt=1.15); paint(web, lambda p, s, a: mixc(skin(p, 0, 0), cream, step(1.0, 1.15, s))); f = [man, web]
    for i in range(26):                                         # warty skin
        a, y = R.uniform(-1.2, 1.2), R.uniform(-.006, .046); f.append(patch(f'oz{i}', man, (.05 * sin(a), y, .055 + .05 * cos(a)), R.uniform(.0014, .0026), C('#F0A27A' if i % 3 else '#8E3226', .5), n=6, d=(-sin(a), 0, -cos(a)), dome=.0015, fine=False))
    for s in (-1, 1): f.append(ell(f'oe{s}', (s * .0140, -.0235, .0530), (.0092, .0088, .0088), C('#C64C2E', .5), sub=3, dents=0)); f.append(horn(f'ob{s}', [(s * .0135, -.0215, .0600), (s * .0155, -.0205, .0685)], .0026, C('#EE9468', .5), m=3))
    f.append(loft('osi', [(-.0165, -.004, .0370), (-.0250, -.006, .0390), (-.0320, -.0100, .0430)], [(.0062, .0062, .0062), (.0052, .0052, .0052), (.0058, .0058, .0058)], C('#EE9468', .5), seg=10, m=12, cap=(1, .2))); f.append(ell('osh', (-.0326, -.0104, .0434), (.0040, .0040, .0040), C('#5E1E1A', .5), sub=2, dents=0))
    P = {'body': (None, f)}
    def path(k, a, L, kind, turn, up=0.0):                      # walk outward from the web; the tip winds into a spiral
        d = V3((cos(a), sin(a), 0)); t = V3((-sin(a), cos(a), 0)); p = d * .022 + V3((0, -.012, .0160)); n = 36; o = [p.copy()]; h = 0.0; v = -.42 + up
        for i in range(n):
            u = i / n; ds = L / n * (1.12 - .55 * u); c = 0 if u < .45 else (u - .45) / .55; g = turn * (.10 + .55 * c ** 1.3)
            if kind == 'h': h += turn * .02 + (g if c > 0 else 0) * .62; v = min(0, v + .06) if p.z > .0085 else 0
            else: v += (.075 if u < .30 else .055 + .42 * c ** 1.4)
            q = (d * cos(h) + t * sin(h)) * cos(v) + V3((0, 0, sin(v))); p = p + q * ds; rr = .0078 * (1 - u) + .0014
            p.z = max(p.z, rr * .92) if kind == 'h' else max(p.z, rr * .9); o.append(p.copy())
        return o
    plan = [(-2.05, .098, 'v', 1, .25), (-1.12, .100, 'h', 1, 0), (-.42, .094, 'v', 1, 0), (.32, .100, 'h', -1, 0), (1.05, .088, 'h', 1, 0), (2.05, .090, 'v', 1, 0), (2.85, .100, 'h', 1, 0), (3.68, .098, 'h', -1, 0)]
    for k, (a, L, kind, turn, up) in enumerate(plan):
        pts = path(k, a, L, kind, turn, up); o = loft(f'oa{k}', pts, [(.0092 * (1 - i / 36) ** .8 + .0016,) * 3 for i in range(37)], M, seg=12, m=52, dents=0, up=[(-sin(a), cos(a), 0)] * 2 if kind == 'v' else (0, 0, 1), cap=(.5, 1))
        S = [V3(q) for q in curve(pts, 60)]; q = []; fl = []
        for i in range(60): T = (S[min(59, i + 1)] - S[max(0, i - 1)]).normalized(); fl.append(T)
        def inner(i):                                           # direction toward the inside of the curl
            if kind == 'v': T = fl[i]; d = V3((cos(a), sin(a), 0)); h = T.dot(d); return (V3((0, 0, 1)) * h - d * T.z).normalized()
            return (V3((0, 0, 1)).cross(fl[i]) * turn * .92 + V3((0, 0, -.35 if i < 26 else .38))).normalized()
        def col(p, t, g): i = min(59, max(0, round(t * 59))); return mixc(skin(p, t, g), cream, step(.10, .45, (p - S[i]).normalized().dot(inner(i))))
        paint(o, col); q.append(o)
        for j in range(10): i = 14 + round(j * 4.1); r = .0046 * (1 - i / 66) + .0007; c = S[i] + inner(i) * .012; q.append(patch(f'os{k}{j}', o, c, r * .62, C('#FFF6E6', .6), n=7, d=-inner(i), dome=.0011, fine=False))
        P[f'arm{k + 1}'] = (tuple(S[2]), q)
    E = [((s * .0165, -.0290, .0555), (s * .62, -1, .28)) for s in (-1, 1)]; op, st = look('oy', E, .0068, iris='#F3C04E', slit=(.66, .36), lid='#B8442A'); P['eyes_open'], P['eyes_shut'] = ((0, -.026, .054), op), ((0, -.026, .054), st)
    return animal('curledOctopus', P, target=3500)


def wrasse():
    R = rnd('wra'); spine = [(-.007, -.072, .0370), (-.006, -.062, .0390), (-.002, -.042, .0420), (.002, -.014, .0430), (.002, .014, .0425), (-.002, .036, .0420), (-.010, .054, .0420), (-.019, .066, .0425)]
    secs = [(.0085, .0065, .0080), (.0120, .0130, .0140), (.0165, .0225, .0225), (.0185, .0275, .0285), (.0160, .0235, .0245), (.0105, .0155, .0160), (.0062, .0110, .0110), (.0048, .0110, .0110)]
    M = C('#4E8F5A', .5); green, teal, orange, brick = rgb('#4E9A5C', .5), rgb('#23665C', .5), rgb('#F0924A', .5), rgb('#C4552E', .5)
    def pt(p, t, a): z = sin(a) + .22 * nz(p, 42); c = mixc(mixc(orange, green, step(-.45, .02, z)), teal, step(.40, .95, z)); return mixc(c, brick, .75 * step(.02, .34, nz(p, 65, 3)) * step(.5, -.4, z))
    body = paint(loft('ub', spine, secs, M, seg=28, m=61, rng=(0, .74), dents=5), pt); tail = paint(loft('ut', spine, secs, M, seg=24, m=61, rng=(.74, 1), dents=1), pt); f, tl = [body], [tail]; S = [V3(p) for p in curve(spine, 101)]; Q = curve(secs, 101); at = lambda t: (S[round(t * 100)], Q[round(t * 100)])
    for s in (-1, 1):                                           # one pale dot to a scale, in staggered rows
        for r, g in enumerate((1.05, .66, .28, -.10, -.48, -.86)):
            for i in range(10 - (r in (0, 5)) * 2):
                t = .335 + i * .057 + (r % 2) * .028 + (r in (0, 5)) * .03
                if t > .90: continue
                c, q = at(t); o, L = (body, f) if t < .735 else (tail, tl); w = .0023 * (1 - .45 * step(.5, .95, t)) * R.uniform(.85, 1.15); L.append(patch(f'ud{s}{r}{i}', o, c + V3((s * q[0] * cos(g) * 1.05, 0, sin(g) * (q[1] if g > 0 else q[2]) * 1.05)), w, C('#D9F2C4' if r < 3 else '#FFE9BE', .6), n=7, dome=.0005, fine=False))
    H = lambda x, y, z: S[0] + V3((x, y, z)); face = C('#F6A85A', .5)
    for s in (-1, 1):                                           # orange lines on the face, the gill cover
        f.append(strip(f'uf{s}a', body, [H(s * .012, .010, .010), H(s * .018, .022, .006), H(s * .022, .032, .0085)], [.0005, .0013, .0005], face, m=6)); f.append(strip(f'uf{s}b', body, [H(s * .012, .010, -.003), H(s * .018, .021, -.004), H(s * .022, .031, -.001)], [.0005, .0013, .0005], face, m=6)); f.append(strip(f'uf{s}c', body, [H(s * .010, .012, -.012), H(s * .018, .022, -.012), H(s * .022, .030, -.010)], [.0005, .0013, .0005], face, m=6))
        f.append(strip(f'ug{s}', body, [H(s * .012, .033, .0225), H(s * .026, .0395, .010), H(s * .026, .0400, -.005), H(s * .014, .032, -.0205)], [.0005, .0014, .0014, .0005], C('#1F544C', .5), m=8))
    lips = C('#F7B78E', .6); f += [sweep('ulu', [H(-.0092, .0070, -.0012), H(-.0060, -.0030, .0012), H(0, -.0058, .0020), H(.0060, -.0030, .0012), H(.0096, .0070, -.0012)], [.0018, .0030, .0036, .0030, .0018], lips, seg=10, per=5, dents=0), sweep('uld', [H(-.0086, .0068, -.0046), H(-.0054, -.0024, -.0050), H(0, -.0048, -.0050), H(.0054, -.0024, -.0050), H(.0090, .0068, -.0046)], [.0017, .0027, .0032, .0027, .0017], C('#EE9A70', .6), seg=10, per=5, dents=0)]   # famous thick lips
    f.append(sweep('utee', [H(-.0040, -.0038, -.0018), H(0, -.0060, -.0016), H(.0040, -.0038, -.0018)], .0014, C('#F6F1E6', .7), seg=6, per=3, dents=0))
    top = lambda t, k=1: at(t)[0] + V3((0, 0, k * at(t)[1][1 if k > 0 else 2])); rnge = lambda a, b, n: [a + (b - a) * i / (n - 1) for i in range(n)]
    def spot(c0, c1, c2): return lambda p, u, v: mixc(mixc(rgb(c0, .5), rgb(c1, .5), v), rgb(c2, .5), .85 * step(.55, .8, sin(u * 40 + v * 5) * .5 + .5) * step(.1, .4, v))
    d = fin('udf', [top(t) - V3((0, 0, .002)) for t in rnge(.30, .73, 6)], [top(.30) + V3((0, .002, .009)), top(.42) + V3((0, .003, .0115)), top(.54) + V3((0, .004, .0110)), top(.64) + V3((0, .007, .0165)), top(.71) + V3((0, .011, .0160)), top(.745) + V3((0, .008, .005))], M, th=.0019, rays=13, rows=2, scal=.26); P = {'body': (None, f), 'tail': (tuple(S[74]), tl), 'finD': (tuple(top(.4)), [paint(d, spot('#23665C', '#F0924A', '#BFEBD0'))])}
    f.append(paint(fin('uaf', [top(t, -1) + V3((0, 0, .002)) for t in rnge(.56, .74, 4)], [top(.57, -1) - V3((0, -.003, .0085)), top(.65, -1) - V3((0, -.008, .0135)), top(.72, -1) - V3((0, -.012, .0125)), top(.75, -1) - V3((0, -.008, .004))], M, th=.0018, rays=7, rows=2, scal=.18), spot('#D9652E', '#F6B45A', '#BFEBD0')))
    for s in (-1, 1): b = top(.36, -1) + V3((s * .006, 0, .0035)); f.append(fin(f'uvf{s}', [b + V3((0, -.004, 0)), b + V3((0, .004, .0005))], [b + V3((s * .003, .002, -.0145)), b + V3((s * .0045, .010, -.0140)), b + V3((s * .003, .0135, -.0075))], M, th=.0017, rays=4, scal=.16, col=('#D9652E', '#F9C46A', '#C4552E')))
    e, T = S[100], (S[100] - S[95]).normalized(); tl.append(paint(fin('uc', [e + V3((0, 0, .0105)), e - V3((0, 0, .0105))], [e + T * .010 + V3((0, 0, .0170)), e + T * .022 + V3((0, 0, .0150)), e + T * .0265 + V3((0, 0, .004)), e + T * .0265 - V3((0, 0, .004)), e + T * .022 - V3((0, 0, .0150)), e + T * .010 - V3((0, 0, .0170))], M, th=.0021, rays=8, rows=2, scal=.10), spot('#2F7A62', '#F0924A', '#BFEBD0')))
    for s, n in ((-1, 'finL'), (1, 'finR')): b = seat(body, at(.33)[0] + V3((s * .04, 0, -.0065)), .001, (-s, 0, 0)) + V3((s * .0022, 0, 0)); P[n] = (tuple(b), [fin(f'up{s}', [b + V3((-s * .003, -.002, .0060)), b + V3((-s * .003, .001, -.0060))], [b + V3((s * .006, .010, .0125)), b + V3((s * .013, .0195, .0085)), b + V3((s * .0145, .0225, -.001)), b + V3((s * .011, .0180, -.0095)), b + V3((s * .004, .009, -.0120))], M, th=.0018, rays=6, scal=.10, bow=.002, col=('#E8763A', '#FBCB7A', '#D9602E'))])
    E = [(seat(body, at(.155)[0] + V3((s * .02, 0, .0075)), .0062, (-s, 0, 0), .50), (s * 1, -.42, .22)) for s in (-1, 1)]; op, st = look('uy', E, .0062, iris='#F28C3A', pupil=.56, lid='#4E9A5C'); P['eyes_open'], P['eyes_shut'] = ((-.006, -.053, .047), op), ((-.006, -.053, .047), st)
    return animal('ballanWrasse', P, target=3500, size=1.55)


def conger():
    R = rnd('con'); spine = [(.000, -.070, .0560), (.001, -.056, .0560), (.003, -.040, .0520), (.010, -.021, .0390), (.025, -.003, .0245), (.045, .017, .0175), (.049, .043, .0165), (.027, .061, .0155), (-.006, .062, .0145), (-.034, .047, .0130), (-.042, .020, .0115), (-.032, -.006, .0095), (-.018, -.026, .0075), (-.014, -.045, .0060)]
    secs = [(.0085, .0060, .0030), (.0125, .0115, .0060), (.0148, .0150, .0125), (.0158, .0165, .0165), (.0165, .0170, .0170), (.0165, .0168, .0168), (.0160, .0162, .0162), (.0150, .0155, .0152), (.0136, .0144, .0142), (.0118, .0130, .0127), (.0098, .0114, .0112), (.0074, .0092, .0092), (.0050, .0068, .0070), (.0022, .0034, .0036)]
    M = C('#5C7488', .6); slate, ink, pale, blue = rgb('#5F7F96', .6), rgb('#34465A', .6), rgb('#E6DFD2', .6), rgb('#8FB2C4', .6)
    def pt(p, t, a): z = sin(a) + .16 * nz(p, 45); c = mixc(mixc(pale, blue, step(-.70, -.35, z)), slate, step(-.35, .10, z)); c = mixc(c, ink, step(.35, .95, z)); return mixc(c, ink, .35 * step(.05, .4, nz(p, 50, 3)) * step(-.3, .1, z))
    body = paint(loft('nb', spine, secs, M, seg=24, m=99, rng=(0, .72), dents=9, lump=.0009), pt); tail = paint(loft('nt', spine, secs, M, seg=20, m=99, rng=(.72, 1), dents=2), pt); f, tl = [body], [tail]; S = [V3(p) for p in curve(spine, 201)]; Q = curve(secs, 201)
    def frame(k): T = (S[min(200, k + 1)] - S[max(0, k - 1)]).normalized(); X = T.cross(V3((0, 0, 1))).normalized(); return S[k], T, X, X.cross(T), Q[k]
    def crest(nm, k0, k1, rays):                               # one long fin with a black hem
        n = rays * 2 + 1; ks = [round(k0 + (k1 - k0) * i / (n - 1)) for i in range(n)]; B, E = [], []
        for i, k in enumerate(ks): c, T, X, Z, q = frame(k); h = .0105 * min(1, (k - 50) / 14 + .12) * (1 - .45 * k / 200); B.append(c + Z * (q[1] - .002)); E.append(c + Z * (q[1] + h) + X * .0016 * sin(i * .9))
        return paint(fin(nm, B, E, M, th=.0017, rays=rays, rows=2, scal=.06), lambda p, u, v: mixc(mixc(rgb('#6F8EA0', .5), rgb('#A8C0C8', .5), v * 1.6), rgb('#161A22', .5), step(.74, .92, v)))
    f.append(crest('nd1', 52, 144, 15)); tl.append(crest('nd2', 144, 199, 8))
    for i in range(22):                                         # white pores along the side line
        k = 26 + i * 6; c, T, X, Z, q = frame(k); o, L = (body, f) if k < 143 else (tail, tl)
        for s in (-1, 1): L.append(patch(f'np{s}{i}', o, c + X * s * q[0] * 1.02 + Z * .0030, .0016, C('#F2F4EE', .6), n=6, dome=.0005, fine=False))
    H = lambda x, y, z: V3((x, -.070 + y, .0560 + z))
    f.append(ell('nmo', H(.001, .013, -.0045), (.0098, .0165, .0052), C('#A83A48', .7), sub=3, dents=0))
    jaw = [paint(loft('nj', [H(.002, .034, -.0095), H(.001, .020, -.0105), H(.0005, .008, -.0118), H(0, -.0035, -.0122)], [(.0120, .0040, .0060), (.0122, .0035, .0060), (.0102, .0030, .0050), (.0062, .0024, .0034)], M, seg=20, m=22, cap=(.3, .8)), lambda p, t, a: mixc(pale, blue, step(-.2, .4, sin(a)))), sweep('nl1', [H(-.0118, .026, -.0068), H(-.0100, .009, -.0092), H(0, -.0085, -.0100), H(.0106, .009, -.0092), H(.0128, .026, -.0068)], [.0016, .0022, .0026, .0022, .0016], C('#C9D3D2', .6), seg=8, per=5, dents=0)]
    f.append(sweep('nl2', [H(-.0132, .027, -.0040), H(-.0108, .009, -.0022), H(0, -.0082, -.0008), H(.0112, .009, -.0022), H(.0142, .027, -.0040)], [.0016, .0025, .0030, .0025, .0016], C('#B4C4CA', .6), seg=8, per=5, dents=0))
    for i in range(7): x = (i - 3) * .0026; f.append(horn(f'nte{i}', [H(x, -.0065 + abs(x) * .75, -.0022), H(x * .95, -.0060 + abs(x) * .75, -.0052)], .0011, C('#F6F1E6', .7), seg=4, m=2))
    for s in (-1, 1): f.append(horn(f'nn{s}', [H(s * .0050, -.0025, .0042), H(s * .0062, -.0095, .0068)], .0021, C('#8FB2C4', .6), seg=6, m=3, r1=.8)); f.append(strip(f'ngs{s}', body, [H(.004 + s * .013, .042, .000), H(.005 + s * .0155, .0445, -.008), H(.005 + s * .011, .0420, -.0160)], [.0006, .0019, .0006], C('#26323F', .5), m=7))
    P = {'body': (None, f), 'tail': (tuple(S[144]), tl), 'jaw': (tuple(H(.002, .030, -.006)), jaw)}
    for s, n in ((-1, 'finL'), (1, 'finR')): b = H(.0075 + s * .0140, .0490, -.0090); P[n] = (tuple(b), [paint(fin(f'npf{s}', [b + V3((-s * .002, -.0015, .0050)), b + V3((-s * .002, .0020, -.0045))], [b + V3((s * .009, .0075, .0090)), b + V3((s * .0170, .0160, .0045)), b + V3((s * .0165, .0185, -.0030)), b + V3((s * .008, .0120, -.0095))], M, th=.0017, rays=5, scal=.10, bow=.002), lambda p, u, v: mixc(rgb('#6F8EA0', .5), rgb('#1E242E', .5), step(.45, 1, v)))])
    E = [(seat(body, H(.0010 + s * .0140, .0150, .0085), .0060, (-s * .8, .3, -.5), .50), (s * .82, -.72, .38)) for s in (-1, 1)]; op, st = look('ny', E, .0060, iris='#A9CBD8', pupil=.60, lid='#5F7F96', ring='#3E86AA'); P['eyes_open'], P['eyes_shut'] = ((.001, -.056, .062), op), ((.001, -.056, .062), st)
    return animal('congerEel', P, target=3500, parents={'eyes_open': 'body', 'eyes_shut': 'body'})


def seahorse():
    R = rnd('horse'); spine = [(0, .0010, .1290), (0, .0050, .1200), (0, .0040, .1080), (0, -.0030, .0940), (0, -.0080, .0790), (0, -.0060, .0630), (0, .0030, .0480), (0, .0110, .0350), (0, .0130, .0220), (0, .0050, .0115), (0, -.0080, .0085), (0, -.0185, .0150), (0, -.0180, .0265), (0, -.0085, .0305), (0, -.0020, .0245), (0, -.0055, .0185)]
    secs = [(.0075, .0070, .0065), (.0092, .0090, .0085), (.0090, .0095, .0085), (.0115, .0125, .0095), (.0145, .0165, .0110), (.0145, .0185, .0110), (.0105, .0135, .0090), (.0078, .0085, .0075), (.0068, .0070, .0066), (.0060, .0060, .0058), (.0052, .0052, .0050), (.0044, .0044, .0042), (.0037, .0037, .0036), (.0031, .0031, .0030), (.0026, .0026, .0025), (.0018, .0018, .0018)]
    M = C('#E3A23C', .4); gold, brn, sun, cream = rgb('#E09A38', .4), rgb('#9A5528', .4), rgb('#F6CB66', .4), rgb('#FBE6B4', .4); m = 89; nr = 44                       # hoops of bone: every other row stands proud
    ridge = lambda t, a: (.075 if round(t * (m - 1)) % 2 == 0 else -.045) * step(.10, .16, t)
    def pt(p, t, a):
        hoop = round(t * (m - 1)) % 2 == 0; c = mixc(gold, brn, .85 * step(.05, .55, sin(t * 2 * pi * 7 + .6 + nz(p, 40)))); c = mixc(c, sun, .45 if hoop else 0); belly = step(.2, .9, sin(a)) * step(.62, .45, t); return mixc(c, cream, .85 * belly * (1 if hoop else .55))
    o = keep(loft('hb', spine, [(*q, .82) for q in secs], M, seg=8, m=m, up='yz', rel=ridge, cap=(1, 1), dents=0, lump=.0002)); paint(o, pt); f = [o]; S = [V3(p) for p in curve(spine, 201)]; Q = curve(secs, 201)
    def ang(k): T = (S[min(200, k + 1)] - S[max(0, k - 1)]).normalized(); return S[k], T, V3((0, T.z, -T.y)), Q[k]
    for i in range(11):                                         # knobs where the ridges cross the hoops
        c, T, U, q = ang(28 + i * 13)
        for s in (-1, 1):
            for z in (1, -1):
                if i > 6 and z > 0: continue
                b = c + V3((s * q[0] * .80, 0, 0)) + U * z * (q[1] if z > 0 else q[2]) * .72; f.append(horn(f'hk{i}{s}{z}', [b, b + (V3((s, 0, 0)) * .8 + U * z * .8).normalized() * (.0052 * (1 - i * .05))], .0024 * (1 - i * .05), C('#FBE6B4', .4), seg=4, m=2))
    # the head, tucked chin and short snout
    hd = loft('hh', [(0, .0085, .1215), (0, .0020, .1245), (0, -.0070, .1240), (0, -.0150, .1203), (0, -.0215, .1172), (0, -.0265, .1148), (0, -.0300, .1132)], [(.0080, .0070, .0080), (.0115, .0100, .0110), (.0122, .0105, .0118), (.0090, .0078, .0085), (.0062, .0058, .0060), (.0054, .0051, .0052), (.0064, .0060, .0060)], M, seg=20, m=40, cap=(1, .35), dents=1); paint(hd, lambda p, t, a: mixc(mixc(gold, brn, .8 * step(.55, .95, sin(t * 26)) * step(.45, .6, t)), sun, step(-.1, .35, nz(p, 80, 2)) * .7)); H = [hd]
    H.append(ell('hmo', (0, -.0320, .1124), (.0040, .0016, .0036), C('#6E3420', .5), rot=(.45, 0, 0), sub=2, dents=0))
    for i, (x, y, l) in enumerate(((0, .003, .0125), (-.0045, .006, .0095), (.0045, .006, .0095), (-.003, -.001, .0085), (.003, -.001, .0085))): b = V3((x, y, .1320)); H.append(horn(f'hc{i}', [b - V3((0, 0, .002)), b + V3((x * .9, .0020 + (i == 0) * .002, l))], .0036, C('#C97A34' if i % 2 else '#9A5528', .4), m=3, r1=.45))   # coronet
    for s in (-1, 1): H.append(horn(f'hbr{s}', [(s * .0065, -.0095, .1320), (s * .0085, -.0110, .1390)], .0024, C('#FBE6B4', .4), m=2)); H.append(horn(f'hch{s}', [(s * .0095, .0015, .1190), (s * .0150, .0025, .1170)], .0024, C('#FBE6B4', .4), m=2))
    for i in range(16): c, N = onto(hd, (R.uniform(-.011, .011), R.uniform(-.018, .008), .15), (0, 0, -1)); H.append(patch(f'hsp{i}', hd, c, .0011, C('#FFF4D6', .4), n=5, dome=.0003, fine=False))
    P = {'body': (None, f), 'head': ((0, .0050, .1180), H)}
    P['finD'] = ((0, .012, .072), [paint(fin('hdf', [(0, .0010, .0840), (0, .0050, .0560)], [(0, .0130, .0900), (0, .0230, .0850), (0, .0275, .0730), (0, .0250, .0600), (0, .0155, .0520)], M, th=.0017, rays=8, rows=3, scal=.12), lambda p, u, v: mixc(mixc(rgb('#D9893A', .4), rgb('#FFF0C0', .4), v), rgb('#7A3E22', .4), step(.55, .70, v) * step(.95, .80, v)))])
    for s, n in ((-1, 'finL'), (1, 'finR')): b = V3((s * .0098, .0020, .1100)); P[n] = (tuple(b), [fin(f'hpf{s}', [b + V3((-s * .002, 0, .0045)), b + V3((-s * .002, .001, -.0045))], [b + V3((s * .0070, .0055, .0080)), b + V3((s * .0120, .0095, .0010)), b + V3((s * .0080, .0070, -.0070))], M, th=.0014, rays=4, scal=.14, col=('#E09A38', '#FFF0C0', '#C9782E'))])
    gr, gl = rgb('#5E8A3A', .4), rgb('#A9C45C', .4)             # the stem it holds on to
    stem = paint(sweep('hst', [(-.0420, -.0120, .0030), (-.0240, -.0125, .0150), (0, -.0112, .0205), (.0240, -.0100, .0165), (.0430, -.0050, .0030)], [.0040, .0042, .0040, .0040, .0036], C('#5E8A3A', .4), seg=10, per=7, dents=0), lambda p, t, a: mixc(gr, gl, step(-.1, .3, nz(p, 60)))); W = [stem]
    for i, (b, e, w) in enumerate((((-.0250, -.0125, .0150), (-.0400, .0060, .0480), .0052), ((-.0300, -.0120, .0110), (-.0560, -.0220, .0240), .0046), ((.0250, -.0100, .0160), (.0420, .0060, .0400), .0050), ((.0310, -.0090, .0120), (.0560, -.0200, .0180), .0044))): b, e = V3(b), V3(e); d = (e - b); t = d.cross(V3((0, 1, 0))).normalized(); W.append(fin(f'hwl{i}', [b - t * w * .3, b + t * w * .3], [b + d * .5 - t * w, b + d * .85 - t * w * .8, e, b + d * .85 + t * w * .8, b + d * .5 + t * w], C('#7EA044', .4), th=.0014, rays=2, rows=3, scal=.02, bow=.004, col=('#4E7A34', '#A9C45C', '#7EA044')))
    P['weed'] = ((0, -.011, .003), W); E = [((s * .0092, -.0078, .1262), (s * .92, -.50, .22)) for s in (-1, 1)]; op, st = look('hy', E, .0054, iris='#F9DC8A', pupil=.54, lid='#C97A34', ring='#9A5528'); P['eyes_open'], P['eyes_shut'] = ((0, -.007, .126), op), ((0, -.007, .126), st)
    return animal('seahorse', P, target=3500, size=1.55, parents={'eyes_open': 'head', 'eyes_shut': 'head'})


def sunstar():
    R = rnd('sun'); crim, plum, cream = rgb('#C01F36', .4), rgb('#7E1C48', .4), rgb('#FFF0D8', .4); n = 11; D = .0290; Z = .0100
    def hue(r, p): return mixc(crim, plum, max(step(.012, .004, r), .45 * step(.0, .35, nz(p, 70))))
    f = []; disc = puck('yd', [((D + .0030 * cos(n * a)) * cos(a), (D + .0030 * cos(n * a)) * sin(a)) for a in [2 * pi * i / 88 for i in range(88)]], .0115, .0085, C('#C8323C', .4), z=Z, sym=False, seg=88, nr=10, pt=2.2, dents=4); paint(disc, lambda p, s, a: hue(math.hypot(p.x, p.y), p) if s <= 1 else cream); f.append(disc); P = {'body': (None, f)}
    studs = [C('#FFF6E6', .5), C('#F49AA0', .5), C('#FFF6E6', .5)]; red = C('#E0566A', .5)
    for i in range(34): r = D * math.sqrt((i + .6) / 34) * .98; a = i * 2.39996; f.append(patch(f'ys{i}', disc, (r * cos(a), r * sin(a), .1), .0019 + .0006 * R.random(), studs[i % 3] if not .0140 < r < .0215 else red, n=6, d=(0, 0, -1), dome=.0030, fine=False, jag=.02))
    CR = C('#FFF0D8', .4); f.append(strip('yring', disc, [(.0178 * (1 + .05 * cos(5 * a)) * cos(a), .0178 * (1 + .05 * cos(5 * a)) * sin(a), .1) for a in [2 * pi * i / 27 for i in range(28)]], .0036, CR, m=28, d=(0, 0, -1), dome=.0006, lift=.0014)); f.append(patch('ymad', disc, (.0085, .0070, .1), .0036, C('#FBE3C0', .5), n=9, d=(0, 0, -1), dome=.0016))
    for k in range(n):
        a = -pi / 2 + 2 * pi * k / n + R.uniform(-.05, .05); L = .0720 * R.uniform(.93, 1.05); d = V3((cos(a), sin(a), 0)); t = V3((-sin(a), cos(a), 0)); up = {0: .020, 3: .012, 7: .026}.get(k, R.uniform(-.001, .004)); sw = R.uniform(-.007, .007); base = d * .0235 + V3((0, 0, Z + .0005))
        pts = [d * .0200 + V3((0, 0, Z)), d * .0340 + t * sw * .15 + V3((0, 0, Z + .0002)), d * .0480 + t * sw * .45 + V3((0, 0, Z - .0018 + up * .22)), d * .0610 + t * sw * .8 + V3((0, 0, Z - .0040 + up * .60)), d * (L - up * .3) + t * sw * 1.2 + V3((0, 0, Z - .0055 + up * 1.15))]
        o = loft(f'ya{k}', pts, [(.0080, .0082, .0070), (.0094, .0082, .0068), (.0086, .0070, .0056), (.0064, .0054, .0044), (.0032, .0030, .0028)], C('#C8323C', .4), seg=16, m=34, dents=1); ln = lambda p: (p - V3((0, 0, p.z))).length; paint(o, lambda p, u, g: mixc(hue(.0200 + u * (L - .0200) * (.0720 / L), p), cream, step(-.25, -.6, sin(g)))); q = [o]; S = [V3(p) for p in curve(pts, 31)]; W = curve([(.0080,), (.0094,), (.0086,), (.0064,), (.0032,)], 31)
        q.append(strip(f'yb{k}', o, [S[12] + V3((0, 0, .01)), S[15] + V3((0, 0, .01)), S[18] + V3((0, 0, .01))], [W[12][0] * .90, W[15][0] * 1.12, W[18][0] * .90], CR, m=6, dome=.0008, lift=.0017))
        for j in range(6):                                      # brushes of spines: a row down the middle, and fringes
            i = 7 + j * 4; pale = 12 <= i <= 17; w = W[i][0]; q.append(patch(f'yp{k}{j}', o, S[i] + V3((0, 0, .012)), .0021 * (1 - .06 * j), studs[0] if pale else studs[(j + k) % 3], n=6, dome=.0034, fine=False, jag=.02))
            for s in (-1, 1):
                q.append(horn(f'yf{k}{j}{s}', [S[i] + t * s * w * .85 - V3((0, 0, .001)), S[i] + t * s * (w + .0052) + d * .0022 + V3((0, 0, .0004))], .0014, C('#FBE3C0', .5), seg=3, m=2, r1=.5))
                if j < 4: q.append(patch(f'yq{k}{j}{s}', o, S[i + 2] + t * s * w * .55 + V3((0, 0, .010)), .0017, studs[0] if 12 <= i + 2 <= 19 else studs[(j + s) % 3], n=5, dome=.0026, fine=False, jag=.02))
        P[f'arm{k + 1}'] = (tuple(base), q)
    return animal('commonSunstar', P, target=3500)


def scallop():
    R = rnd('scal'); hot, pinkc, plum, cream, org = rgb('#E8573E', .55), rgb('#F08A7E', .55), rgb('#8E3A5C', .55), rgb('#FFEFD2', .55), rgb('#F2A04A', .55); D, HI = .1000, (0, .050, 0); nu, nv = 34, 6; span = 1.13
    rim = lambda g: D * max(.05, cos(g)) ** .72                 # a round disc drawn as a fan from the hinge
    def valve(nm, dome, sgn, tint):                            # angle 0 points to the front; the hinge is at the back
        bm = bmesh.new(); rows, uv = [], []; gs = [-span + 2 * span * u / nu for u in range(nu + 1)]
        def pos(g, r, inner=0):
            rr = rim(g) * r; rib = .0016 * (1 if round((g + span) / (2 * span) * nu) % 2 else -1) * step(.05, .4, r); edge = 1 - .55 * (abs(g) / span) ** 4; h = dome * (sin(min(1, r ** .70) * pi * .93)) ** .80 * edge
            return V3((rr * sin(g), HI[1] - rr * cos(g) - .5 * rib * (r > .98), sgn * (h + (rib if not inner else -.0020) + .0012)))
        for v in range(nv + 1): r = .03 + .97 * (v / nv) ** .85; rows.append([bm.verts.new(pos(g, r)) for g in gs]); uv += [(r, g) for g in gs]
        for r, k in ((.985, 1.1), (.55, 1.5)): rows.append([bm.verts.new(pos(g, r, 1)) for g in gs]); uv += [(k, g) for g in gs]
        for a, b in zip(rows, rows[1:]):
            for u in range(nu): bm.faces.new((a[u], a[u + 1], b[u + 1], b[u]))
        bm.normal_update()
        if sum(fc.normal.z * fc.calc_area() for fc in list(bm.faces)[:nu * nv]) * sgn < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        o = keep(K._finish(nm, bm, C('#E8573E', .55), lump=.0006, dents=0)); UV[o.name] = uv; sd = 2 if sgn > 0 else 5
        def col(p, r, g):
            if r > 1.02: return mixc(cream, pinkc, .5 * step(1.3, 1.1, r))
            rib = round((g + span) / (2 * span) * nu) % 2; c = mixc(tint[0], tint[1], step(-.1, .3, nz((p.x, p.y, 0), 34, sd))); c = mixc(c, plum, .8 * step(.08, .30, nz((p.x * 1.3, p.y * .8, 0), 55, sd + 1))); zig = sin(r * 19 + 1.5 * abs(((g * 3.0) % 2) - 1) * 2 + sd); c = mixc(c, cream, .95 * step(.60, .86, zig) * step(.2, .35, r)); return c if rib else mixc(c, plum, .42)
        paint(o, col); L = [o]
        for s in (-1, 1):                                       # the ears beside the hinge, one longer
            w = .0300 if s > 0 else .0245; B = [V3((s * D * r * sin(span) * .5, HI[1] - D * r * cos(span) * .5 + .0005, sgn * (.0012 + .0050 * (r > .1)))) for r in (.03, .32, .62)]; E = [V3((s * w, HI[1] + .0035, sgn * .0012)), V3((s * w * .96, HI[1] - .0050, sgn * .0016)), V3((s * w * 1.0, HI[1] - .0125, sgn * .0030))]
            e = fin(f'{nm}e{s}', B, E, C('#F08A7E', .55), th=.0022, rays=3, rows=1, scal=.05, col=('#D94A40', '#FFDDBE', '#B8435A')); DECAL.discard(e.name); L.append(e)
        L.append(ell(f'{nm}u', (0, HI[1] - .003, sgn * .0032), (.0070, .0062, .0046), C('#E8573E' if sgn > 0 else '#F0A090', .55), sub=2, dents=0)); return L
    GAPE = .30; top = valve('zt', .0200, 1, (hot, pinkc)); bot = valve('zb', .0150, -1, (cream, pinkc)); hinge = Matrix.Translation(HI); up = hinge @ Matrix.Rotation(-GAPE, 4, 'X') @ hinge.inverted()
    for o in top: o.data.transform(up)
    # soft body: a frilled curtain with a row of bright blue eyes, and a fringe of feelers
    ring_ = lambda g, r, z: V3((rim(g) * r * sin(g), HI[1] - rim(g) * r * cos(g), z)); lift = lambda q, k: (hinge @ Matrix.Rotation(-GAPE * k, 4, 'X') @ hinge.inverted()) @ q
    gs = [-1.02 + 2.04 * i / 20 for i in range(21)]; fl = []
    for nm, k0, k1, z0, z1 in (('zmt', 1.0, .66, .0004, .0010), ('zmb', .0, .34, -.0004, -.0010)): fl.append(paint(fin(nm, [lift(ring_(g, .955, z0), k0) for g in gs], [lift(ring_(g, .975 - .02 * abs(sin(i * 1.3)), z1), k1) for i, g in enumerate(gs)], C('#F2A04A', .6), th=.0022, rays=10, rows=2, scal=.10), lambda p, u, v: mixc(mixc(org, cream, step(.2, .8, v)), plum, .8 * (round(u * 20) % 3 == 0) * step(.2, .7, v))))
    fl.append(ell('zgut', (0, .006, .0090), (.0300, .0330, .0090), C('#F6C9A0', .6), rot=(-GAPE * .5, 0, 0), sub=3, dents=0)); fl.append(ell('zroe', (.004, -.022, .0110), (.0170, .0105, .0060), C('#EE6A3C', .7), rot=(-GAPE * .5, 0, .4), sub=3, dents=0)); fe = []
    for i in range(26):
        g = -1.04 + 2.08 * i / 25 + R.uniform(-.02, .02); k = .92 if i % 2 else .08; b = lift(ring_(g, .955, 0), k); d = V3((sin(g), -cos(g), 0)); L = R.uniform(.0120, .0190); sg = 1 if i % 2 else -1; fe.append(paint(horn(f'zf{i}', [b, b + d * L * .55 + V3((0, 0, sg * -.0010 + .0030)), b + d * L + V3((R.uniform(-.003, .003), 0, sg * .0030 + .0010))], .0020, C('#FFEFD2', .5), seg=3, m=4, r1=.45), lambda p, u, a: mixc(org, cream, step(.1, .6, u))))
    E = []; op, sh = [], []
    for i in range(12): g = -.90 + 1.80 * i / 11 + R.uniform(-.02, .02); hi = i % 2 == 0; E.append((lift(ring_(g, .985, 0), .72 if hi else .28), (sin(g), -cos(g), .35)))
    for i, (c, d) in enumerate(E):
        r = .0034 if 3 <= i <= 8 else .0029; d = V3(d).normalized(); op += [bead(f'zi{i}', c, r, C('#4FB4E8', .95), 1), _cap(f'zp{i}', c, d, r, .58, .58, eye_black(), n=7, rise=1.04), horn(f'zg{i}', [c + d * r * 1.02 + V3((-r * .35, 0, r * .45)), c + d * r * 1.12 + V3((-r * .35, 0, r * .45))], r * .24, eye_white(), seg=4, m=2)]; sh.append(bead(f'zl{i}', c, r * 1.02, C('#F2A04A', .5), 1))
    P = {'body': (None, fl), 'valveT': (HI, top), 'valveB': (HI, bot), 'feel': ((0, .010, .008), fe), 'eyes_open': ((0, .010, .008), op), 'eyes_shut': ((0, .010, .008), sh)}
    allp = [o for _, L in P.values() for o in L]; tip = Matrix.Rotation(.30, 4, 'Z') @ Matrix.Rotation(.24, 4, 'X') @ Matrix.Rotation(-.07, 4, 'Y')          # mid clap: up on the rim of the lower valve
    for o in allp: o.data.transform(tip)
    return animal('queenScallop', {n: (tuple(tip @ V3(v)) if v else None, L) for n, (v, L) in P.items()}, target=3500, size=1.45)


MAKE = {'porcelainCrab': porcelain_crab, 'scaleWorm': scale_worm, 'butterfish': butterfish, 'chiton': chiton, 'seaHare': sea_hare, 'seaStickleback': stickleback, 'velvetSwimmingCrab': velvet_crab, 'squatLobster': squat_lobster,
        'longSpinedSeaScorpion': sea_scorpion, 'lumpsucker': lumpsucker, 'seaLemon': sea_lemon, 'graySeaSlug': gray_slug, 'cowrie': cowrie, 'starSeaSquirt': star_squirt,
        'stalkedJellyfish': stalked_jelly, 'blueRayedLimpet': limpet, 'edibleCrab': edible_crab, 'spiderCrab': spider_crab, 'curledOctopus': curled_octopus,
        'ballanWrasse': wrasse, 'congerEel': conger, 'seahorse': seahorse, 'commonSunstar': sunstar, 'queenScallop': scallop}

if __name__ == '__main__':
    want = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])]
    export('c2_wip' if want else 'c2', [MAKE[n]() for n in (want or MAKE)])
