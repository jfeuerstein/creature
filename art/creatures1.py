"""Creatures 1 to 24 of docs/ART_LISTS.md, pack c1.

  tools/blender.sh art/creatures1.py                     builds all 24 into public/models/c1.glb
  tools/blender.sh art/creatures1.py shoreCrab sandGoby  builds just those into the scratch pack c1_wip

The first half of the file is a small bench of helpers on top of clay.py: painted meshes, fins, shell coils,
overlapping armour plates, and dabs of clay pressed onto a surface. The second half is one function per animal.
"""
import sys
import clay as K
from clay import *
from mathutils.bvhtree import BVHTree

V3 = Vector; PI = math.pi


# ================================================================ bench: colour
def rgb(c): return lin(c) if isinstance(c, str) else list(c[:3])


def mix(a, b, t):
    a, b = rgb(a), rgb(b); t = max(0, min(1, t)); return [x + (y - x) * t for x, y in zip(a, b)]


def ss(a, b, x):
    t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)


def nz(p, f, seed=0): return noise.noise(V3(p) * f + V3((seed * 7.31, seed * 3.17, seed * 1.73)))


def setpaint(o, cols, gloss):
    """cols: one colour, or (colour, gloss), per vertex. Survives thinning; read by _color below."""
    me = o.data
    if 'Paint' in me.color_attributes: me.color_attributes.remove(me.color_attributes['Paint'])
    a = me.color_attributes.new('Paint', 'FLOAT_COLOR', 'POINT'); buf = []
    for c in cols:
        g = gloss
        if isinstance(c, tuple) and len(c) == 2: c, g = c
        buf += [*rgb(c), g]
    a.data.foreach_set('color', np.array(buf, np.float32)); return o


def paint(o, fn, gloss=None):
    """fn(position, normal) gives a colour"""
    g = o.data.materials[0]['gloss'] if gloss is None else gloss
    return setpaint(o, [fn(v.co, v.normal) for v in o.data.vertices], g)


def _color(o):
    me = o.data; n = len(me.vertices); m = me.materials[0]; out = np.empty((n, 4), np.float32)
    if 'Paint' in me.color_attributes:
        b = np.empty(n * 4, np.float32); me.color_attributes['Paint'].data.foreach_get('color', b); out[:] = b.reshape(-1, 4); me.color_attributes.remove(me.color_attributes['Paint'])
    else: out[:, :3] = lin(m['hex']); out[:, 3] = m['gloss']
    for i, v in enumerate(me.vertices):
        if out[i, 3] < .85: out[i, :3] = np.clip(out[i, :3] * (1 + .16 * noise.noise(v.co * 60) + .07 * noise.noise(v.co * 240)), 0, 1)
    A = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); A.data.foreach_set('color', out.ravel()); return A


K._color = _color


# ================================================================ bench: meshes
def mesh(name, V, F, mat, cols=None, sz=.01, ref=None, tri=None, **k):
    """any mesh from points and faces, finished by hand. Turns itself right side out (away from ref)."""
    V = [V3(v) for v in V]; ref = V3(ref) if ref is not None else sum(V, V3()) / len(V); s = 0
    for f in F:
        a, b, c = V[f[0]], V[f[1]], V[f[2]]; n = (b - a).cross(c - a)
        if len(f) > 3: n += (c - a).cross(V[f[3]] - a)
        s += n.dot(a - ref)
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in V]
    for f in F:
        q = [vs[i] for i in (f if s >= 0 else f[::-1])]
        try: bm.faces.new(q)
        except ValueError: pass
    k.setdefault('lump', min(.0011, sz * .05)); k.setdefault('dent', min(.0018, sz * .08)); k.setdefault('dr', max(.004, sz * .55)); k.setdefault('dents', 3 if sz > .008 else 0)
    o = K._finish(name, bm, mat, **k)
    if cols: setpaint(o, cols, mat['gloss'])
    if tri: o['tri'] = tri
    return o


def grid(name, rows, mat, cols=None, closed=True, cap=(True, True), **k):
    """skin over rows of points. cols: rows of colours."""
    n = len(rows[0]); V = [p for r in rows for p in r]; C = [c for r in cols for c in r] if cols else None; F = []
    for i in range(len(rows) - 1):
        for j in range(n if closed else n - 1): F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    for e, on in zip((0, len(rows) - 1), cap):
        if on and closed:
            V.append(sum((V3(p) for p in rows[e]), V3()) / n); c = len(V) - 1
            if C: C.append(C[e * n])
            for j in range(n):
                f = (e * n + (j + 1) % n, e * n + j, c); F.append(f if e == 0 else f[::-1])
    return mesh(name, V, F, mat, C, **k)


def cr(pts, u):
    """point at u (0..1) on the smooth curve through pts (numbers, tuples or vectors)"""
    n = len(pts); x = max(0, min(1, u)) * (n - 1); i = min(int(x), n - 2); q = [pts[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]
    if not isinstance(q[0], (int, float)): q = [V3(p) for p in q]
    return K._cr(*q, x - i)


def tube(name, pts, rads, mat, seg=8, per=4, flat=1.0, stripes=None, col=None, up=(0, 0, 1), root=False, **k):
    """thin sausage with few triangles. stripes=[(start 0..1, colour), ...] gives crisp bands; col(t) a smooth change.
    flat squashes it along up."""
    if isinstance(rads, (int, float)): rads = [rads] * len(pts)
    n = (len(pts) - 1) * per; ts = [i / n for i in range(n + 1)]
    if stripes:
        cut = [s[0] for s in stripes[1:]]; ts = [t for t in ts if all(abs(t - c) > .35 / n for c in cut)] + [c + e for c in cut for e in (-.006, .006)]; ts = sorted(t for t in ts if 0 <= t <= 1)
        def col(t):
            c = stripes[0][1]
            for s, h in stripes:
                if t >= s: c = h
            return c
    P = [cr([V3(p) for p in pts], t) for t in ts]; R = [max(1e-4, cr(list(rads), t)) for t in ts]
    t0 = (P[0] - P[1]).normalized(); t1 = (P[-1] - P[-2]).normalized()
    r1 = R[-1]; end = P[-1] + t1 * r1
    if r1 > .0013: P.append(P[-1] + t1 * r1 * .6); R.append(r1 * .68); ts.append(ts[-1])
    if root: P.insert(0, P[0] + t0 * R[0] * .6); R.insert(0, R[0] * .68); ts.insert(0, ts[0])
    T = (P[1] - P[0]).normalized(); up = V3(up)
    if abs(T.dot(up)) > .9: up = V3((0, 1, 0)) if abs(T.y) < .9 else V3((1, 0, 0))
    U = (up - T * up.dot(T)).normalized(); rows = []; cols = [] if col else None
    for i, p in enumerate(P):
        T2 = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); U = (T.rotation_difference(T2) @ U).normalized(); T = T2; W = T.cross(U)
        rows.append([p + (U * math.cos(2 * PI * j / seg) * flat + W * math.sin(2 * PI * j / seg)) * R[i] for j in range(seg)])
        if col: cols.append([col(ts[i])] * seg)
    o = grid(name, rows, mat, cols, sz=max(R), cap=(root, True), **k); o.data.vertices[-1].co = end; return o


def loft(name, st, mat, seg=20, per=4, e=1.0, col=None, **k):
    """body from cross sections along y. st: (y, centre z, half width, height above, depth below[, centre x]). e < 1 boxier.
    col(y, a, p) with a the angle round the body: pi/2 is the back, -pi/2 the belly."""
    st = [tuple(s) + (0,) * (6 - len(s)) for s in st]; n = (len(st) - 1) * per; rows = []; cols = [] if col else None
    for i in range(n + 1):
        y, cz, w, u, d, cx = [cr([s[q] for s in st], i / n) for q in range(6)]; w, u, d = max(w, 1e-4), max(u, 1e-4), max(d, 1e-4); row = []; cc = []
        for j in range(seg):
            a = 2 * PI * (j + .5 * (i % 2)) / seg; c, s = math.cos(a), math.sin(a); X = math.copysign(abs(c) ** e, c) * w; Z = math.copysign(abs(s) ** e, s) * (u if s > 0 else d)
            p = V3((cx + X, y, cz + Z)); row.append(p)
            if col: cc.append(col(y, math.atan2(s, c), p))
        rows.append(row)
        if col: cols.append(cc)
    return grid(name, rows, mat, cols, sz=max(s[2] for s in st), **k)


def fin(name, base, tip, mat, col=None, rays=7, nv=3, th=.0014, scallop=.06, bulge=(0, 0, 0), sub=2, **k):
    """a fan of clay between two curves, ribbed along its rays. col(u, v): u along the base, v from base to edge."""
    nu = rays * sub; rows = []; cols = [] if col else None; B = V3(bulge); base = [V3(p) for p in base]; tip = [V3(p) for p in tip]
    def S(u, v):
        q = cr(tip, u); b = cr(base, u); s = 1 + scallop * (abs(math.cos(PI * rays * u)) - .5) if 0 < u < 1 else 1 - scallop; return b + (q - b) * v * s + B * math.sin(PI * v) * math.sin(PI * min(.95, max(.05, u)))
    for i in range(nu + 1):
        u = i / nu; row = []; cc = []; rib = 1.15 if (i % sub == 0) else .62
        side = []
        for j in range(nv + 1):
            v = j / nv; du = .02; n = (S(min(1, u + du), v) - S(max(0, u - du), v)).cross(S(u, min(1, v + du)) - S(u, max(0, v - du)))
            n = n.normalized() if n.length > 1e-12 else V3((0, 0, 1)); side.append((S(u, v), n * th * rib * (1.15 - .55 * v), v))
        row = [p + d for p, d, v in side] + [p - d for p, d, v in reversed(side)]
        if col: cc = [col(u, v) for _, _, v in side] + [col(u, v) for _, _, v in reversed(side)]
        rows.append(row)
        if col: cols.append(cc)
    k.setdefault('lump', .0002); k.setdefault('dents', 0)
    return grid(name, rows, mat, cols, sz=th * 2, **k)


def plate(name, y0, y1, w, h, z, mat, col=None, na=12, amax=1.7, corner=.004, w0=None, h0=None, e=.85, lift=.05, lip=.0022, x=0, **k):
    """one overlapping plate of armour, arched across the back. Front edge tucks under the plate before it."""
    w0 = w if w0 is None else w0; h0 = h if h0 is None else h0; rows = []; cols = [] if col else None
    for v, s in ((0, .90), (.3, .985), (.75, 1 + lift * .6), (1, 1 + lift), (1.0, .93)):
        row = []; cc = []; ww = w0 + (w - w0) * v; hh = h0 + (h - h0) * v; inn = v == 1.0 and s < .95
        for i in range(na + 1):
            a = -amax + 2 * amax * i / na; sn, cs = math.sin(a), math.cos(a); q = abs(a / amax) ** 3
            X = math.copysign(abs(sn) ** e, sn) * ww * s; Z = math.copysign(abs(cs) ** e, cs) * hh * s; y = y0 + (y1 - y0) * v + corner * q * v - (lip * .5 if inn else 0)
            row.append(V3((x + X, y, z + Z)))
            if col: cc.append(col(a / amax, v, V3((X, y, z + Z))))
        rows.append(row)
        if col: cols.append(cc)
    k.setdefault('lump', .0003); k.setdefault('dents', 1); k.setdefault('dent', .0006)
    return grid(name, rows, mat, cols, closed=False, sz=h, ref=(x, (y0 + y1) / 2 - .002, z - h * .8), **k)


def cones(name, items, mat, sides=4, blunt=.6, at=.66, low=False, **k):
    """many small points in one piece: spines, hairs, teeth, tube feet. items: (base, tip, radius[, colour])"""
    V, F, C = [], [], []; r = random.Random(name)
    for it in items:
        b, t, rad = V3(it[0]), V3(it[1]), it[2]; c = it[3] if len(it) > 3 else mat['hex']; d = (t - b).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); o = len(V); ph = r.random() * 6
        for q, s in ((0, 1.0),) if low else ((0, 1.0), (at, blunt)):
            for j in range(sides): a = ph + 2 * PI * j / sides; V.append(b.lerp(t, q) + (u * math.cos(a) + w * math.sin(a)) * rad * s); C.append(c)
        V.append(t); C.append(c)
        for j in range(sides):
            
            jj = (j + 1) % sides
            if low: F.append((o + j, o + jj, o + sides))
            else: F.append((o + j, o + jj, o + sides + jj, o + sides + j)); F.append((o + sides + j, o + sides + jj, o + 2 * sides))
    k.setdefault('lump', 0); k.setdefault('dents', 0)
    return _raw(name, V, F, mat, C)


def _raw(name, V, F, mat, C):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(mat)
    for f in me.polygons: f.use_smooth = True
    me.update(); o['keep'] = 1; return setpaint(o, C, mat['gloss'])


def keep(o): o['keep'] = 1; return o


def tri(o, n): o['tri'] = n; return o


# ================================================================ bench: pressing clay onto clay
class Surf:
    """the surface of finished pieces, to press things onto"""
    def __init__(self, *objs):
        V, F = [], []
        for o in objs:
            b = len(V); V += [v.co.copy() for v in o.data.vertices]; F += [[b + i for i in p.vertices] for p in o.data.polygons]
        self.V, self.F, self.t = V, F, BVHTree.FromPolygons(V, F)
    def ray(self, p, d):
        l, n, i, q = self.t.ray_cast(V3(p), V3(d).normalized()); return (l, n) if l else self.near(p)
    def near(self, p): l, n, i, q = self.t.find_nearest(V3(p)); return l, n
    def drape(self, pts, off=0): return [l + n * off for l, n in (self.near(p) for p in pts)]
    def scatter(self, n, ok, gap, seed=0, tries=6000):
        r = random.Random(seed); A = [((self.V[f[1]] - self.V[f[0]]).cross(self.V[f[2]] - self.V[f[0]])).length + 1e-12 for f in self.F]; out = []
        for f in r.choices(self.F, A, k=tries):
            a, b = r.random(), r.random()
            if a + b > 1: a, b = 1 - a, 1 - b
            tr = f[:3] if len(f) == 3 or r.random() < .5 else [f[0], f[2], f[3]]; p = self.V[tr[0]] + (self.V[tr[1]] - self.V[tr[0]]) * a + (self.V[tr[2]] - self.V[tr[0]]) * b; l, m = self.near(p)
            if ok(p, m) and all((p - q).length > gap for q, _ in out):
                out.append((p, m))
                if len(out) >= n: break
        return out


def T(x, y, rx, ry=None, ang=0, c=None): return (V3((x, y, .3)), V3((0, 0, -1)), rx, ry or rx, ang, c)       # press down from above
def S(s, y, z, rx, ry=None, ang=0, c=None): return (V3((s * .3, y, z)), V3((-s, 0, 0)), rx, ry or rx, ang, c)  # press in from the side
def N(pn, rx, ry=None, ang=0, c=None): return (pn[0] + pn[1] * .01, -pn[1], rx, ry or rx, ang, c)             # press on where scatter chose


def dabs(name, surf, items, mat, th=.0006, seg=7, wob=.16, seed=0, small=.0015, one=False):
    """flattened bits of clay pressed on a surface, all in one piece: spots, freckles, blotches, bands"""
    r = random.Random(name + str(seed)); V, F, C = [], [], []
    for p, d, rx, ry, ang, c in items:
        d = V3(d).normalized(); ref = V3((0, 1, 0)) if abs(d.y) < .9 else V3((0, 0, 1)); v = (ref - d * ref.dot(d)).normalized(); u = v.cross(d); ca, sa = math.cos(ang), math.sin(ang); u, v = u * ca + v * sa, v * ca - u * sa; o = len(V); c = c or mat['hex']
        tiny = max(rx, ry) < small or one; sg = 5 if max(rx, ry) < small else seg; ph = r.random() * 6 * tiny
        l, n = surf.ray(p, d); V.append(l + n * th * (1.3 if tiny else 1)); C.append(c); w = [1 + r.uniform(-wob, wob) for _ in range(sg)]; nf = sg if tiny else 2 * sg
        for q, h in (((1.0, -.35),) if tiny else ((.68, .8), (1.0, -.5))):
            for j in range(sg):
                a = ph + 2 * PI * j / sg; k = (u * math.cos(a) * rx + v * math.sin(a) * ry) * q * w[j]; l, n = surf.ray(V3(p) + k, d)
                if (l - V[o] - k).length > 1.6 * max(rx, ry): l, n = surf.near(V[o] + k)
                V.append(l + n * th * h); C.append(c)
        for j in range(sg):
            jj = (j + 1) % sg; F.append((o, o + 1 + j, o + 1 + jj))
            if not tiny: F.append((o + 1 + j, o + 1 + sg + j, o + 1 + sg + jj, o + 1 + jj))
        a, b, e = V[F[-nf][0]], V[F[-nf][1]], V[F[-nf][2]]
        if (b - a).cross(e - a).dot(d) > 0: F[-nf:] = [f[::-1] for f in F[-nf:]]
    return _raw(name, V, F, mat, C)


# ================================================================ bench: posing
class Along:
    """bend a straight body (built along y, from y0) to follow a curve"""
    def __init__(self, pts, y0, n=160):
        P = [cr([V3(p) for p in pts], i / n) for i in range(n + 1)]; self.s = [0]; self.P = P; self.y0 = y0
        for a, b in zip(P, P[1:]): self.s.append(self.s[-1] + (b - a).length)
        X = V3((1, 0, 0)); Tn = [(P[min(i + 1, n)] - P[max(i - 1, 0)]).normalized() for i in range(n + 1)]; self.fr = []; t0 = V3((0, 1, 0))
        if Tn[0].dot(t0) < -.5: X = V3((-1, 0, 0)); t0 = V3((0, -1, 0))
        for t in Tn: X = t0.rotation_difference(t) @ X; X = (X - t * X.dot(t)).normalized(); t0 = t; self.fr.append((X.copy(), t, X.cross(t)))
        self.len = self.s[-1]
    def __call__(self, p):
        s = p[1] - self.y0; n = len(self.P)
        if s <= 0: i, f, ex = 0, 0, s
        elif s >= self.len: i, f, ex = n - 2, 1, s - self.len
        else:
            i = max(j for j in range(n - 1) if self.s[j] <= s); f = (s - self.s[i]) / max(1e-9, self.s[i + 1] - self.s[i]); ex = 0
        A, B = self.fr[i], self.fr[i + 1]; x, t, u = [(a.lerp(b, f)).normalized() for a, b in zip(A, B)]
        return self.P[i].lerp(self.P[i + 1], f) + t * ex + x * p[0] + u * p[2]


def deform(objs, fn):
    for o in objs:
        for v in o.data.vertices: v.co = fn(v.co)
        o.data.update()
    return objs


def aim(objs, loc, d, roll=0):
    """turn pieces built pointing along -y so they point along d, then put them at loc"""
    d = V3(d).normalized(); y = -d; x = y.cross(V3((0, 0, 1)))
    x = x.normalized() if x.length > 1e-3 else V3((1, 0, 0)); z = x.cross(y); M = Matrix((x, y, z)).transposed(); M = Matrix.Translation(V3(loc)) @ (M @ Matrix.Rotation(roll, 3, 'Y')).to_4x4()
    for o in objs: o.data.transform(M)
    return objs


def eyes2(tag, cs, r, looks, iris=None, lid='#888888', crease='#33221C', pr=.62, brow=0):
    """bead eyes, open and shut. cs, looks: a centre and a direction per eye. iris None gives a plain black bead."""
    op, sh = [], []
    for i, (c, d) in enumerate(zip(cs, looks)):
        c, d = V3(c), V3(d).normalized(); s = d.cross(V3((0, 0, 1))).normalized(); u = s.cross(d); sg = 1 if i % 2 else -1; R = r if isinstance(r, (int, float)) else r[i]
        op.append(tri(ell(f'{tag}o{i}', c, R, clay(iris, .9) if iris else eye_black(), sub=2, dents=0, lump=R * .01), 80))
        if iris:
            op.append(tri(ell(f'{tag}h{i}', c - d * R * .30 + u * R * brow, R * 1.12, clay(lid, .4), sub=2, dents=0, lump=R * .03), 56))
            p = ell(f'{tag}p{i}', (0, 0, 0), (R * pr, R * .4, R * pr * 1.08), eye_black(), sub=2, dents=0, lump=0); aim([p], c + d * R * .70, d); op.append(tri(p, 48))
        op.append(keep(ell(f'{tag}g{i}', c + (d * .74 + u * .56 - s * .22).normalized() * R * (1.0 if iris else .93), R * .23, eye_white(), sub=1, dents=0, lump=0)))
        sh.append(tri(ell(f'{tag}s{i}', c, R * 1.0, clay(lid), sub=2, dents=0, lump=R * .02), 50))
        q = [c + (d + s * t * .85 - u * (.30 - .34 * t * t)).normalized() * R * 1.0 for t in (-1, -.5, 0, .5, 1)]
        sh.append(keep(tube(f'{tag}c{i}', q, [R * .09, R * .15, R * .16, R * .15, R * .09], clay(crease), seg=4, per=1)))
    return op, sh


def _thin(o, goal):
    if K._tris(o) <= goal * 1.05: return
    src = o.copy(); src.data = o.data.copy(); bpy.context.collection.objects.link(src); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = goal / K._tris(o)
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
    for p in o.data.polygons: p.use_smooth = True
    n = o.modifiers.new('n', 'DATA_TRANSFER'); n.object = src; n.use_loop_data = True; n.data_types_loops = {'CUSTOM_NORMAL'}; n.loop_mapping = 'POLYINTERP_NEAREST'
    bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(src)


def make(name, parts, tris=3000, parents=None, ao=.03, size=None, seat=True):
    """seat on z = 0, centre, scale to size (longest side in metres), share out the triangles, hand to the kit"""
    objs = [o for _, ob in parts.values() for o in ob]; P = [v.co for o in objs for v in o.data.vertices]; lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]
    s = size / max(b - a for a, b in zip(lo, hi)) if size else 1; off = V3((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])) if seat else V3()
    M = Matrix.Scale(s, 4) @ Matrix.Translation(off)
    for o in objs: o.data.transform(M)
    parts = {k: (M @ V3(p or (0, 0, 0)) if k != 'body' else None, ob) for k, (p, ob) in parts.items()}
    fixed = 0; free = []
    for o in objs:
        if o.get('keep'): fixed += K._tris(o)
        elif o.get('tri'): _thin(o, o['tri']); fixed += K._tris(o)
        else: free.append(o)
    left = max(tris - fixed, 28 * len(free))
    for _ in range(3):      # pieces already lighter than their share give the rest away
        w = {o: math.sqrt(K._area(o)) + .004 for o in free}; tot = sum(w.values()) or 1; small = [o for o in free if K._tris(o) <= left * w[o] / tot]
        if not small: break
        left -= sum(K._tris(o) for o in small); free = [o for o in free if o not in small]
    w = {o: math.sqrt(K._area(o)) + .004 for o in free}; tot = sum(w.values()) or 1
    for o in free: _thin(o, max(28, left * w[o] / tot))
    if '--count' in sys.argv: print('ASSET', name, ' '.join(f"{o.name.split('.')[0]}:{K._tris(o)}" for o in objs))
    return Asset(name, parts, tris=10 ** 7, ao=ao, parents=parents)


def eyeparts(parts, op, sh, piv): parts['eyes_open'] = (piv, op); parts['eyes_shut'] = (piv, sh)


# ================================================================ crabs
def carapace(name, half, hu, hd, z, mat, col=None, rings=7, p=2.3, q=.62, relief=None, cy=None, bl=3.0, **k):
    """a crab's back from half an outline (front middle, round the right side, to back middle)"""
    r = random.Random(name); L = [(x, y) for x, y in half] + [(-x, y) for x, y in half[-2:0:-1]]; L = [(x + r.uniform(-1, 1) * .0004, y + r.uniform(-1, 1) * .0004) for x, y in L]
    cy = sum(y for _, y in L) / len(L) if cy is None else cy; rad = [math.hypot(x, y - cy) for x, y in L]; n = len(L)
    sm = [sum(rad[(i + j) % n] for j in range(-3, 4)) / 7 for i in range(n)]; rows, cols = [], [] if col else None
    for s, top in [(i / rings, 1) for i in range(1, rings)] + [(.965, 1), (1, 0), (.93, -1), (.6, -1)]:
        row, cc = [], []
        for i, (x, y) in enumerate(L):
            f = (sm[i] + (rad[i] - sm[i]) * s ** bl) / rad[i] * s; X, Y = x * f, cy + (y - cy) * f; Z = z + (hu * (1 - s ** p) ** q if top == 1 else -hd * (1 - s ** 2) ** .5 if top == -1 else 0)
            if relief and top == 1: Z += relief(X, Y) * (1 - s ** 6)
            P = V3((X, Y, Z)); row.append(P)
            if col: cc.append(col(X, Y, s, top))
        rows.append(row)
        if col: cols.append(cc)
    k.setdefault('lump', .0007); k.setdefault('dents', 4); k.setdefault('dent', .0012); k.setdefault('dr', .010)
    return grid(name, rows, mat, cols, sz=.02, **k)


def crableg(name, a, b, c, d, r, mat, cols, flat=.8, seg=6, per=1, band=True):
    """walking leg: hip a, knee b, ankle c, toe d. cols: (leg, joint, toe)"""
    a, b, c, d = map(V3, (a, b, c, d)); q = [a, a.lerp(b, .5) + V3((0, 0, r * .4)), b, b.lerp(c, .5) + V3((0, 0, r * .25)), c, c.lerp(d, .55) + V3((0, 0, r * .2)), d]
    return tube(name, q, [r * .85, r * 1.12, r * .86, r * 1.0, r * .72, r * .62, r * .2], mat, seg=seg, per=per, flat=flat, stripes=[(0, cols[0]), (.30, cols[1]), (.37, cols[0]), (.86, cols[2])] if band else [(0, cols[0]), (.84, cols[2])])


def claw(tag, L, R, mat, col, tipc, gape=.5, hook=1.0, thick=.72, teeth=True, inner=1, fl=.95):
    """a hand built along -y from the wrist at the origin: palm, fixed finger, thumb on the +x side when inner is 1"""
    fr = lambda y, a, p: mix(col, tipc, ss(-.55 * L, -1.0 * L, y) * .35)
    palm = loft(tag + 'palm', [(L * .10, 0, R * .34, R * .34, R * .34), (0, 0, R * .55, R * .55, R * .5), (-L * .22, 0, R * .86, R * .84 * thick, R * .8 * thick), (-L * .52, 0, R * 1.0, R * thick, R * thick), (-L * .82, 0, R * .92, R * .82 * thick, R * .8 * thick), (-L * 1.0, 0, R * .62, R * .55 * thick, R * .5 * thick)], mat, seg=9, per=1, col=fr)
    g = gape; f = L * fl; X = inner
    q1 = [(-X * R * .45, -L * .80, 0), (-X * R * (.62 + .1 * g), -L - f * .35, 0), (-X * R * (.50 + .1 * g), -L - f * .72, 0), (-X * R * (.12), -L - f * 1.0, 0)]
    q2 = [(X * R * .50, -L * .84, R * .06), (X * R * (.70 + .55 * g), -L - f * .30, R * .08), (X * R * (.62 + .75 * g) * hook, -L - f * .68, R * .06), (X * R * (.12 + .62 * g), -L - f * .98, 0)]
    c = lambda t: mix(col, tipc, ss(.35, .75, t))
    out = [keep(palm), tube(tag + 'fix', q1, [R * .50, R * .44, R * .33, R * .12], mat, seg=6, per=2, flat=.85, col=c), tube(tag + 'thumb', q2, [R * .42, R * .42, R * .31, R * .11], mat, seg=6, per=2, flat=.85, col=c)]
    for o in out: keep(o)
    if teeth:
        it = []
        for i, t in enumerate((.42, .60, .78)):
            a, b = cr([V3(p) for p in q1], t), cr([V3(p) for p in q2], t); r = R * (.34 - .22 * t); it.append((a + (b - a).normalized() * r, a + (b - a).normalized() * (r + R * .20), R * .12, '#F3E6C6'))
            it.append((b + (a - b).normalized() * r, b + (a - b).normalized() * (r + R * .17), R * .11, '#F3E6C6'))
        out.append(cones(tag + 'teeth', it, clay('#F3E6C6', .4), low=True))
    return out


def shoreCrab():
    G, D, M, Y, O = '#526B36', '#2C3F2A', '#84904A', '#E6D690', '#D3793C'
    sh = clay(G, .35); zc = .026
    half = [(0, -.0350), (.0035, -.0334), (.0068, -.0352), (.0098, -.0318), (.0138, -.0278), (.0178, -.0292), (.0205, -.0325), (.0222, -.0268), (.0272, -.0286), (.0283, -.0222), (.0338, -.0232), (.0340, -.0166), (.0398, -.0164), (.0392, -.0096), (.0452, -.0078), (.0418, .0002), (.0370, .0095), (.0310, .0182), (.0240, .0252), (.0165, .0295), (.0080, .0312), (0, .0316)]
    def relief(x, y):
        g = -.0016 * math.exp(-((y - .004 - abs(x) * .25) / .0022) ** 2) * ss(.030, .012, abs(x)) - .0013 * math.exp(-((abs(x) - .0095 - .15 * (y + .01)) / .0020) ** 2) * ss(.022, .010, abs(y - .004)); return g
    def col(x, y, s, top):
        if top == -1: return mix(O, '#EFC27E', .35)
        n = nz((x, y, 0), 95, 3); c = mix(G, D, ss(-.05, .32, n)); c = mix(c, M, ss(.10, .42, nz((x, y, 0), 120, 9))); c = mix(c, D, .55 * ss(.5, 1.6, -relief(x, y) * 1000)); return mix(c, '#A8A652', ss(.86, 1.0, s) * .75)
    car = keep(carapace('scCar', half, .0205, .011, zc, sh, col, rings=7, relief=relief)); sf = Surf(car); body = [car]
    r = random.Random(4); pale = []
    for s in (-1, 1): pale += [T(s * .0062, .0125, .0021, .0030, s * .5, Y), T(s * .0145, .0165, .0017, .0024, s * .3, Y), T(s * .0215, .0060, .0018, .0014, 0, Y), T(s * .0045, -.0155, .0015, .0021, 0, Y), T(s * .0180, -.0120, .0016, .0021, s * .7, Y), T(s * .0275, -.0060, .0014, .0018, 0, Y), T(s * .0085, .0230, .0013, .0013, 0, Y)]
    pale += [N(q, r.uniform(.0007, .0012)) for q in sf.scatter(20, lambda p, n: n.z > .45, .0062, 5)]
    body.append(dabs('scPale', sf, pale, clay(Y, .35), th=.0006, seg=7, one=True))
    body.append(tri(ell('scMouth', (0, -.0245, .0195), (.013, .0075, .0085), clay('#D9A35A', .3), sub=3), 60))
    body.append(keep(tube('scLip', [(-.0062, -.0318, .0172), (-.003, -.0326, .0160), (0, -.0328, .0166), (.003, -.0326, .0158), (.0064, -.0316, .0168)], .0009, clay('#6B2F1C'), seg=5, per=2)))
    for s in (-1, 1): body.append(keep(tube(f'scAn{s}', [(s * .0085, -.0325, .0245), (s * .0105, -.0385, .0275), (s * .0165, -.0440, .0290 + s * .001)], [.0014, .0012, .0009], clay('#B5573A'), seg=5, per=2)))
    parts = {'body': (None, body)}
    for s, nm in ((-1, 'legsL'), (1, 'legsR')):
        L = []
        for i, (an, kn, ln, ry) in enumerate(((-.42, .030, .062, -.0105), (-.05, .033, .069, -.0025), (.34, .032, .066, .0060), (.80, .027, .056, .0145))):
            an += r.uniform(-.07, .07); ln *= r.uniform(.95, 1.04); a = V3((s * (.0300 - i * .0022), ry, .0215)); d = V3((s * math.cos(an), math.sin(an), 0)); b = a + d * ln * .40 + V3((0, 0, .0125 + r.uniform(-.002, .002))); c = a + d * ln * .76 + V3((0, (.002 if i < 2 else .003), -.0045)); e = a + d * ln * .98; e.z = .0008
            L.append(keep(crableg(f'scl{s}{i}', a, b, c, e, .0062 - i * .0003, clay(G, .3), (G if i % 2 else '#5C733C', '#8E9450', '#C98A45'), seg=6, per=1, band=False)))
        parts[nm] = ((s * .030, .002, .0215), L)
    big = claw('scR', .0230, .0155, clay(G, .35), '#5F7A3C', '#F0CE96', gape=.55, inner=-1, fl=.80); aim(big, (.0585, -.0360, .0430), (-.42, -.62, .30), .62)
    parts['clawR'] = ((.024, -.022, .024), [keep(tube('scRa', [(.0225, -.021, .023), (.0400, -.0245, .0290), (.0560, -.0280, .0350), (.0590, -.0365, .0430)], [.0066, .0074, .0082, .0070], clay(G, .3), seg=7, per=2, stripes=[(0, G), (.60, '#8E9A4A'), (.68, G)]))] + big)
    sm = claw('scL', .0185, .0100, clay(G, .35), '#55793A', '#EFC98C', gape=.22, inner=1); aim(sm, (-.0470, -.0405, .0165), (.52, -.70, -.10), -.5)
    parts['clawL'] = ((-.024, -.022, .024), [keep(tube('scLa', [(-.0225, -.021, .022), (-.0375, -.0265, .0230), (-.0500, -.0325, .0205), (-.0475, -.0410, .0165)], [.0060, .0064, .0066, .0050], clay(G, .3), seg=7, per=2, stripes=[(0, G), (.60, '#8E9A4A'), (.68, G)]))] + sm)
    E = [(-.0140, -.0330, .0345), (.0142, -.0332, .0352)]
    for s, e in zip((-1, 1), E): body.append(keep(tube(f'scSt{s}', [(s * .0130, -.0265, .0265), (s * .0136, -.0310, .0300), e], [.0036, .0034, .0036], clay('#6F8F45', .3), seg=7, per=2)))
    op, su = eyes2('scE', E, .0050, [(-.35, -1, .25), (.35, -1, .25)], lid='#7F9A44'); eyeparts(parts, op, su, (0, -.029, .029))
    return make('shoreCrab', parts, 3500, size=.155)


# ================================================================ fish
def sandGoby():
    B, D, W, R = '#DDBE88', '#8C5A38', '#F3E7CB', '#B56A3C'
    st = [(-.0640, .0120, .0020, .0018, .0016), (-.0610, .0122, .0068, .0046, .0042), (-.0540, .0134, .0108, .0082, .0066), (-.0440, .0146, .0134, .0112, .0086), (-.0320, .0150, .0134, .0120, .0098), (-.0140, .0148, .0112, .0112, .0100), (.0060, .0144, .0086, .0094, .0088), (.0260, .0142, .0062, .0074, .0070), (.0400, .0142, .0044, .0064, .0060), (.0490, .0142, .0030, .0066, .0062)]
    def col(y, a, p):
        c = mix(W, B, ss(-.75, .10, math.sin(a))); n = nz(p, 130, 2); return mix(c, '#C49B62', ss(.05, .35, n) * ss(-.1, .5, math.sin(a)) * .8)
    m = clay(B, .4); bd = keep(loft('sgB', st, m, seg=16, per=3, col=col)); sf = Surf(bd); r = random.Random(3)
    it = []
    for i, y in enumerate((-.027, -.012, .002, .015, .027, .038)):          # saddles along the back and a row of bars on the side
        it.append(T(r.uniform(-.001, .001), y, .0052 - i * .0004, .0026, r.uniform(-.3, .3), R))
        for s in (-1, 1): it.append(S(s, y + r.uniform(.003, .006), .0140, .0017, .0046 - i * .0003, r.uniform(-.2, .2), D))
    fr = [N(q, r.uniform(.0006, .0011), None, 0, r.choice((D, R, R))) for q in sf.scatter(52, lambda p, n: n.z > -.1 and p.y > -.058, .0046, 7)]
    body = [bd, dabs('sgBars', sf, it, clay(D, .3), th=.0006, one=True), dabs('sgFr', sf, fr, clay(R, .3), th=.0004, seg=6)]
    for s in (-1, 1): body.append(tri(ell(f'sgCh{s}', (s * .0098, -.0420, .0120), (.0052, .0088, .0066), clay('#E8CB98', .4), sub=3), 90)); body.append(keep(tube(f'sgG{s}', sf.drape([(s * .0100, -.0320, .0235), (s * .0140, -.0290, .0150), (s * .0100, -.0310, .0070)], .0002), [.0007, .0011, .0007], clay('#A9774A'), seg=5, per=3)))
    body.append(keep(tube('sgLip', sf.drape([(-.0095, -.0530, .0110), (-.0062, -.0610, .0118), (0, -.0660, .0122), (.0062, -.0610, .0116), (.0095, -.0530, .0104)], .0003), [.0008, .0014, .0017, .0014, .0008], clay('#C98B5E', .4), seg=5, per=2)))
    base = lambda y0, y1, z0, z1: [(0, y0, z0), (0, (y0 + y1) / 2, (z0 + z1) / 2), (0, y1, z1)]
    f1 = lambda u, v: ('#2B5C9E' if u > .55 and .3 < v < .8 else '#F6EFDC' if u > .55 and v >= .8 else mix('#E9D3A2', '#C0793F', .5 + .5 * math.cos(v * 13)))
    d1 = keep(fin('sgD1', base(-.0240, -.0040, .0255, .0235), [(0, -.0215, .0395), (.0010, -.0125, .0430), (.0015, -.0010, .0385)], clay(B, .3), f1, rays=5, nv=4))
    f2 = lambda u, v: mix('#EFD9A8', '#C0793F', ss(.1, .9, .5 + .5 * math.cos(v * 12.5)))
    d2 = keep(fin('sgD2', base(.0030, .0310, .0225, .0195), [(0, .0060, .0365), (-.0012, .0190, .0360), (-.0010, .0350, .0290)], clay(B, .3), f2, rays=7, nv=3))
    an = keep(fin('sgAn', base(.0050, .0290, .0065, .0080), [(0, .0090, .0010), (0, .0200, .0005), (0, .0330, .0030)], clay(B, .3), lambda u, v: '#F0E0BC', rays=5, nv=1))
    tl = keep(fin('sgT', [(0, .0460, .0190), (0, .0480, .0142), (0, .0460, .0090)], [(.0030, .0600, .0250), (.0050, .0690, .0145), (.0030, .0600, .0030)], clay(B, .3), lambda u, v: mix('#EFD9A8', '#B56A3C', ss(.2, .9, .5 + .5 * math.cos(v * 15))) if v > .15 else B, rays=6, nv=5))
    parts = {'body': (None, body + [an]), 'finD': ((0, -.010, .024), [d1, d2]), 'tail': ((0, .040, .0142), [tl])}
    for s, nm in ((-1, 'finL'), (1, 'finR')):
        up = .004 if s > 0 else 0
        parts[nm] = ((s * .0120, -.0270, .0130), [keep(fin(f'sgP{s}', [(s * .0125, -.0275, .0175), (s * .0135, -.0265, .0130), (s * .0120, -.0265, .0085)], [(s * .0260, -.0150, .0230 + up), (s * .0330, -.0110, .0120 + up), (s * .0240, -.0110, .0030 + up)], clay(B, .3), lambda u, v: mix('#F2DFB4', '#D59A5C', ss(.35, 1, v)), rays=6, nv=2))])
        body.append(keep(fin(f'sgV{s}', [(s * .0060, -.0330, .0065), (s * .0030, -.0290, .0060)], [(s * .0120, -.0280, .0006), (s * .0060, -.0190, .0006)], clay(W, .3), lambda u, v: W, rays=3, nv=2)))
    E = [(-.0068, -.0500, .0232), (.0070, -.0500, .0236)]
    op, sh = eyes2('sgE', E, .0058, [(-.55, -.80, .30), (.55, -.80, .30)], iris='#D8B25C', lid='#CDA56A', crease='#6B4326', pr=.66, brow=.05); eyeparts(parts, op, sh, (0, -.046, .021))
    w = Along([(-.006, -.070, .0015), (-.002, -.045, .0005), (0, -.02, 0), (.001, .005, 0), (.006, .030, 0), (.018, .052, 0), (.034, .068, 0)], -.070)
    for k, (p, ob) in parts.items(): deform(ob, w); parts[k] = (w(p) if p else None, ob)
    return make('sandGoby', parts, 3200, size=.15)


# ================================================================ creatures with many legs
def mirror(p, s): return V3((p[0] * s, p[1], p[2]))


def seaSlater():
    G, D, P = '#7D8763', '#3F4738', '#DCCB92'
    m = clay(G, .4); body = []; W = [.0172, .0204, .0230, .0246, .0250, .0242, .0222]
    def col(q, v, p):
        c = mix(G, D, .15 + .7 * ss(.05, .40, nz(p + V3((0, v, 0)), 170, 4))); c = mix(c, D, .85 * ss(.70, .92, v)); return mix(c, P, ss(.70, .92, abs(q)))
    for i, w in enumerate(W): y = -.0350 + i * .0083; body.append(keep(plate(f'ss{i}', y - .0025, y + .0092, w, .0118 + .0014 * math.sin(i / 6 * PI), .0075, m, col, corner=.0018 + .0009 * i, na=12)))
    for i, w in enumerate((.0176, .0160, .0142, .0124, .0104)): y = .0232 + i * .0042; body.append(keep(plate(f'sp{i}', y - .002, y + .0050, w, .0110 - i * .0008, .0072, m, col, corner=.0055, na=10)))
    body.append(tri(ell('ssTel', (0, .0455, .0100), (.0082, .0062, .0050), m, sub=3), 90))
    sf = Surf(*body[:12]); r = random.Random(2); it = []
    for i in range(7):
        for s in (-1, 1): it.append(T(s * (W[i] * .40 + r.uniform(-.0008, .0008)), -.0322 + i * .0083, .0031, .0017, s * .35 + r.uniform(-.2, .2), '#C7BE86'))
        it.append(T(r.uniform(-.0008, .0008), -.0318 + i * .0083, .0014, .0011, 0, '#C7BE86'))
    body.append(dabs('ssBl', sf, it, clay('#C7BE86', .4), th=.0006, seg=7, one=True))
    hd = ell('ssHead', (0, -.0388, .0118), (.0146, .0094, .0088), m, sub=3, power=.9); paint(hd, lambda p, n: mix(mix(G, D, .5 * ss(0, .4, nz(p, 170, 4))), P, ss(.2, -.5, n.z))); body.append(tri(hd, 170))
    body.append(tri(ell('ssBelly', (0, 0, .0062), (.0190, .0400, .0042), clay('#A79D74', .3), sub=3), 80))
    body.append(keep(tube('ssM', [(-.0050, -.0470, .0085), (0, -.0484, .0072), (.0050, -.0470, .0085)], [.0008, .0011, .0008], clay('#2F2924'), seg=5, per=2)))
    parts = {'body': (None, body)}; pale = clay('#CDBF8E', .35)
    for s, nm in ((-1, 'legsL'), (1, 'legsR')):
        L = []
        for i in range(7):
            y = -.0300 + i * .0082; w = W[i]; f = (i - 2.4) * .20 + r.uniform(-.06, .06); up = r.uniform(-.001, .002); a = mirror((w * .72, y, .0075), s); b = mirror((w + .0052, y + f * .010, .0118 + up), s); c = mirror((w + .0125, y + f * .021, .0056), s); d = mirror((w + .0190, y + f * .036, .0009), s)
            L.append(keep(tube(f'ssl{s}{i}', [a, b, c, d], [.0022, .0024, .0018, .0010], pale, seg=4, per=1, stripes=[(0, '#CDBF8E'), (.38, '#6C6A4B'), (.48, '#CDBF8E')])))
        parts[nm] = ((s * .018, 0, .0075), L)
    for s, nm, q in ((-1, 'feelL', [(-.0066, -.0460, .0120), (-.0160, -.0550, .0170), (-.0290, -.0600, .0225), (-.0425, -.0540, .0215), (-.0520, -.0390, .0160), (-.0545, -.0210, .0105)]), (1, 'feelR', [(.0066, -.0460, .0120), (.0140, -.0570, .0190), (.0240, -.0680, .0270), (.0370, -.0740, .0300), (.0500, -.0700, .0270), (.0580, -.0580, .0225)])):
        A = '#8D8660'; parts[nm] = (q[0], [keep(tube(nm + 'ss', q, [.0026, .0027, .0022, .0017, .0013, .0009], clay(A, .35), seg=6, per=2, stripes=[(0, A), (.17, P), (.21, A), (.37, P), (.41, A), (.60, '#C7BE86')]))])
    U = []
    for s in (-1, 1):
        k = r.uniform(.94, 1.06); b = mirror((.0082, .0535, .0082), s); U.append(keep(tube(f'ssU{s}', [mirror((.0048, .0455, .0090), s), b], [.0026, .0024], m, seg=6, per=2)))
        U.append(keep(tube(f'ssV{s}', [b, mirror((.0085, .0650, .0085), s), mirror((.0062, .0780 * k, .0066), s)], [.0018, .0017, .0009], clay('#8D8660', .35), seg=5, per=1, stripes=[(0, '#6C6A4B'), (.75, P)]))); U.append(keep(tube(f'ssW{s}', [b, mirror((.0155, .0635, .0080), s), mirror((.0215, .0730 * k, .0056), s)], [.0018, .0017, .0009], clay('#8D8660', .35), seg=5, per=1, stripes=[(0, '#6C6A4B'), (.75, P)])))
    parts['tail'] = ((0, .0450, .0090), U)
    op, sh = eyes2('ssE', [(-.0122, -.0420, .0148), (.0122, -.0420, .0148)], .0060, [(-.5, -.8, .35), (.5, -.8, .35)], lid=G); eyeparts(parts, op, sh, (0, -.0388, .0118))
    w = Along([(-.012, -.076, 0), (-.0075, -.045, 0), (0, -.012, 0), (.0025, .012, 0), (-.001, .038, 0), (-.012, .076, 0)], -.076)
    for k, (p, ob) in parts.items(): deform(ob, w); parts[k] = (w(p) if p else None, ob)
    return make('seaSlater', parts, 3200, size=.155)


def sandHopper():
    C, R, D = '#ECD8AC', '#C98A5C', '#5C4940'
    m = clay(C, .45); body, tl = [], []; w = Along([(0, -.0370, .0200), (0, -.0290, .0290), (0, -.0110, .0385), (0, .0100, .0370), (0, .0270, .0270), (0, .0330, .0140), (0, .0230, .0060)], -.050); r = random.Random(5)
    def cf(i):
        def col(q, v, p):
            c = mix(C, '#F6EACB', ss(.35, .8, abs(q))); c = mix(c, R, .85 * ss(.66, .95, v) * ss(.95, .6, abs(q))); return c
        return col
    y = -.0420
    for i in range(10):
        L = .0076 if i < 7 else .0088; h = .0124 + .0034 * math.sin(min(1, i / 8) * PI); wd = .0092 + .0012 * math.sin(i / 9 * PI)
        body.append(keep(plate(f'sh{i}', y - .0022, y + L * 1.1, wd, h, .0, m, cf(i), na=10, amax=2.15, corner=.0006 if i < 7 else .0050, e=.92, lift=.055))); y += L
    for i in range(3): tl.append(keep(plate(f'sht{i}', y - .002, y + .0050, .0082 - i * .0014, .0100 - i * .0018, 0, m, cf(3), na=8, amax=2.0, corner=.001))); y += .0044
    for s in (-1, 1):
        for j, (dx, L, z) in enumerate(((.0055, .0165, .002), (.0040, .0125, -.003), (.0022, .0085, -.006))): tl.append(keep(tube(f'shu{s}{j}', [(s * dx * .8, y - .004, z), (s * dx * 1.2, y + L * .45, z - .001), (s * dx * 1.35, y + L, z - .003)], [.0021, .0018, .0010], clay(R, .4), seg=5, per=1)))
    belly = loft('shB', [(-.044, -.004, .0060, .006, .0060), (-.02, -.004, .0078, .008, .0085), (.010, -.003, .0076, .008, .0080), (.035, -.002, .0066, .008, .0064), (.046, -.001, .004, .006, .004)], clay('#D9BE8C', .3), seg=9, per=2); body.append(keep(belly))
    hd = ell('shH', (0, -.0455, -.0010), (.0098, .0082, .0118), m, sub=3, power=.92); paint(hd, lambda p, n: mix(C, D, .85 * ss(.0026, .0012, abs(p.x)) * ss(.002, .006, p.z))); body.append(tri(hd, 150))
    body.append(tri(ell('shMo', (0, -.0500, -.0085), (.0055, .0045, .0048), clay('#D9A873', .4), sub=2), 60))
    sf = Surf(*body[:10]); it = []
    for i in range(10): y = -.0385 + i * .0078; it += [T(r.uniform(-.0005, .0005), y, .0052 - .0002 * i, .0017, r.uniform(-.12, .12), D if i % 3 else '#75594A')]
    body.append(dabs('shSad', sf, it, clay(D, .4), th=.0004, seg=8, wob=.22, small=.0016))
    deform(body, w); deform(tl, w); parts = {'body': (None, body), 'tail': (w((0, .036, 0)), tl)}; pale = '#E2C690'
    for s, nm in ((-1, 'legsL'), (1, 'legsR')):
        L = []; k = lambda *q: [mirror(p, s) for p in q]; lm = clay(pale, .4)
        def leg(i, q, rr): L.append(keep(tube(f'shl{s}{i}', k(*q), rr, lm, seg=5, per=1, stripes=[(0, pale), (.88, '#8A5A3C')])))
        leg(0, ((.0055, -.0290, .0150), (.0080, -.0370, .0100), (.0060, -.0400, .0050)), [.0024, .0024, .0014]); leg(1, ((.0065, -.0220, .0190), (.0100, -.0330, .0130), (.0090, -.0350, .0020)), [.0022, .0020, .0010])
        leg(2, ((.0072, -.0130, .0230), (.0135, -.0190, .0170), (.0170, -.0240, .0080), (.0200, -.0270, .0008)), [.0024, .0024, .0019, .0010]); leg(3, ((.0076, -.0050, .0250), (.0150, -.0060, .0190), (.0200, -.0090, .0090), (.0235, -.0100, .0008)), [.0024, .0024, .0019, .0010])
        for i, (y0, z0, q) in enumerate(((.0050, .0270, ((.0205, .0070, .0250), (.0265, .0080, .0110), (.0300, .0070, .0008))), (.0130, .0250, ((.0230, .0200, .0290), (.0320, .0270, .0130), (.0375, .0300, .0008))), (.0200, .0210, ((.0210, .0330, .0300), (.0300, .0450, .0150), (.0350, .0530 + s * .002, .0008))))):
            b = ell(f'shp{s}{i}', (s * .0100, y0, z0 - .002), (.0030, .0056, .0074), m, rot=(-.35 * i, 0, 0), sub=2, dents=0); paint(b, lambda p, n: C); L.append(b); leg(4 + i, ((.0100, y0, z0),) + q, [.0030, .0030, .0024, .0011])
        parts[nm] = ((s * .007, .002, .022), L)
    for s, nm, q in ((-1, 'feelL', [(-.0050, -.0430, .0225), (-.0098, -.0520, .0290), (-.0160, -.0610, .0350), (-.0240, -.0700, .0345), (-.0315, -.0750, .0280), (-.0350, -.0760, .0190)]), (1, 'feelR', [(.0050, -.0430, .0225), (.0085, -.0530, .0300), (.0130, -.0620, .0390), (.0190, -.0700, .0450), (.0275, -.0760, .0460), (.0360, -.0770, .0420)])):
        A = '#CF7F45'; parts[nm] = (q[0], [keep(tube(nm + 'sh', q, [.0030, .0031, .0025, .0019, .0015, .0010], clay(A, .4), seg=5, per=2, stripes=[(0, A), (.17, '#F1D3A0'), (.21, A), (.37, '#F1D3A0'), (.41, A), (.62, '#E3A56E')])), keep(tube(nm + 'sh2', [mirror((.0032, -.0415, .0290), s), mirror((.0055, -.0490, .0350), s), mirror((.0095, -.0540, .0370), s)], [.0016, .0014, .0009], clay('#E3A56E', .4), seg=5, per=2))])
    op, sh = eyes2('shE', [(-.0088, -.0385, .0275), (.0088, -.0385, .0275)], .0054, [(-.75, -.6, .3), (.75, -.6, .3)], lid=C); eyeparts(parts, op, sh, w((0, -.044, 0)))
    return make('sandHopper', parts, 3000, size=.145)


def bristletail():
    B, S_, G, D = '#94704E', '#DAD5C6', '#D2A650', '#4A372F'; r = random.Random(8); m = clay(B, .62); body = []; H = {}
    def cf(i):
        def col(q, v, p):
            k = round(abs(q) * 4); c = ((D, '#7A5940')[i % 2], (S_, B, B)[i % 3], (B, D, G)[i % 3], ('#A98357', '#8E6A48')[i % 2], '#EBDDBB')[k]
            return mix(c, D, .8 * ss(.72, .95, v)) if k < 4 else c
        return col
    y = -.0385; segs = [(.0116, .0118, .0075), (.0142, .0158, .0095), (.0140, .0160, .0085)] + [(.0128 - i * .00094, .0140 - i * .00104, .0070) for i in range(10)]
    for i, (w_, h, L) in enumerate(segs): body.append(keep(plate(f'bt{i}', y - .0022, y + L * 1.08, w_, h, .0070, m, cf(i), na=8, amax=1.75, corner=.0014, e=.9, lift=.05))); y += L * .93
    body.append(keep(loft('btB', [(-.042, .0062, .007, .004, .003), (-.02, .0066, .0118, .005, .0040), (.01, .0066, .0098, .004, .0036), (.045, .0072, .0030, .003, .0024)], clay('#C9AE84', .4), seg=8, per=2)))
    hd = ell('btH', (0, -.0425, .0112), (.0108, .0078, .0092), m, sub=3); paint(hd, lambda p, n: mix(B, G, ss(-.1, .4, nz(p, 260, 3)))); body.append(tri(hd, 130))
    parts = {'body': (None, body)}; L0 = y
    T1 = [(0, L0 - .004, .0085), (.001, L0 + .014, .0095), (.004, L0 + .028, .0135), (.008, L0 + .043, .0185)]; band = lambda n, a, b: [(i / n, a if i % 2 == 0 else b) for i in range(n)]
    tl = [keep(tube('btT', T1, [.0028, .0022, .0016, .0009], clay(B, .5), seg=5, per=2, stripes=band(9, '#6B4B36', '#DCC79C')))]
    for s, q in ((-1, (.0175, .030, .0125)), (1, (.0200, .026, .0110))): tl.append(keep(tube(f'btT{s}', [(s * .0026, L0 - .004, .0080), (s * .0095, L0 + q[1] * .5, .0085), (s * q[0], L0 + q[1], q[2])], [.0020, .0016, .0009], clay(B, .5), seg=5, per=2, stripes=band(6, '#6B4B36', '#DCC79C'))))
    parts['tail'] = ((0, L0 - .004, .0085), tl)
    for s, nm, q in ((-1, 'feelL', [(-.0040, -.0485, .0130), (-.0120, -.0620, .0230), (-.0240, -.0680, .0300), (-.0370, -.0600, .0300), (-.0450, -.0420, .0230), (-.0470, -.0200, .0150)]), (1, 'feelR', [(.0040, -.0485, .0130), (.0095, -.0650, .0260), (.0210, -.0750, .0370), (.0350, -.0760, .0420), (.0460, -.0660, .0400), (.0520, -.0500, .0340)])):
        parts[nm] = (q[0], [keep(tube(nm + 'bt', q, [.0020, .0018, .0016, .0014, .0012, .0009], clay('#7A5740', .45), seg=5, per=2, stripes=band(11, '#6B4B36', '#C9A877')))])
    for s, nm in ((-1, 'legsL'), (1, 'legsR')):
        L = []
        for i, (y0, dy) in enumerate(((-.0320, -.012), (-.0235, .002), (-.0150, .014))):
            j = r.uniform(-.0015, .0015); L.append(keep(tube(f'btl{s}{i}', [mirror((.0075, y0, .0070), s), mirror((.0185, y0 + dy * .45, .0125 + j), s), mirror((.0245, y0 + dy * .9, .0062), s), mirror((.0305, y0 + dy * 1.25, .0009), s)], [.0026, .0027, .0019, .0010], clay('#B98F5E', .4), seg=5, per=1, stripes=[(0, '#B98F5E'), (.36, D), (.46, '#B98F5E'), (.86, D)])))
        L.append(keep(tube(f'btp{s}', [mirror((.0045, -.0460, .0070), s), mirror((.0095, -.0560, .0110), s), mirror((.0120, -.0630, .0075), s), mirror((.0110, -.0660, .0010), s)], [.0017, .0018, .0015, .0011], clay('#D8B27A', .4), seg=5, per=1)))
        for i in range(6): L.append(keep(cones(f'bts{s}{i}', [(mirror((.0085 - i * .0006, -.004 + i * .0068, .0052), s), mirror((.0125 - i * .0006, .002 + i * .0068, .0010), s), .0011)], clay('#D8B27A', .4))))
        parts[nm] = ((s * .0075, -.022, .0070), L)
    op, sh = eyes2('btE', [(-.0052, -.0458, .0188), (.0052, -.0458, .0188)], .0062, [(-.35, -.75, .5), (.35, -.75, .5)], lid='#A98357'); eyeparts(parts, op, sh, (0, -.0425, .0105))
    w = Along([(.007, -.092, .001), (.003, -.062, .0005), (0, -.040, .0010), (-.001, -.020, .0024), (.0005, .004, .0004), (.006, .030, 0), (.016, .060, 0), (.030, .098, 0)], -.092)
    for k, (p, ob) in parts.items(): deform(ob, w); parts[k] = (w(p) if p else None, ob)
    return make('bristletail', parts, 3000, size=.155)


def shrimpfan(tag, y, z, L, mat, col, spread=.5, r=.0016):
    """tail fan: a middle point and two blades each side, lying flat"""
    o = []
    for i, (a, l, w) in enumerate(((-2, .92, .0052), (-1, 1.0, .0048), (1, 1.0, .0048), (2, .92, .0052), (0, .82, .0026))):
        an = a * spread * .62; d = V3((math.sin(an), math.cos(an), -.06 * abs(a))); s = V3((math.cos(an), -math.sin(an), 0)); p = V3((a * .0014, y, z + (.0008 if a == 0 else -.0003 * abs(a)))); q = p + d * L * l
        o.append(keep(fin(f'{tag}f{i}', [p - s * .0015, p, p + s * .0015], [q - s * w - d * L * .22, q, q + s * w - d * L * .22], mat, col, rays=2, nv=2, th=r * .62, scallop=0)))
    return o


def brownShrimp():
    B, D, P = '#BDA27A', '#5A4334', '#EADBB6'; m = clay(B, .4); r = random.Random(12)
    def base(p, q): return mix(mix(B, '#A38660', ss(0, .35, nz(p, 120, 5))), P, ss(.55, 1.0, q))
    st = [(-.0440, .0120, .0035, .0030, .0030), (-.0425, .0120, .0080, .0062, .0050), (-.0350, .0118, .0118, .0094, .0068), (-.0220, .0116, .0138, .0108, .0076), (-.0090, .0114, .0134, .0104, .0074), (-.0050, .0114, .0110, .0088, .0060)]
    car = keep(loft('bsC', st, m, seg=16, per=2, e=.92, col=lambda y, a, p: base(p, .5 - .5 * math.sin(a)))); body = [car]; ab = []; y = -.0060
    for i, (w_, h, L) in enumerate(((.0130, .0100, .0090), (.0122, .0098, .0088), (.0110, .0092, .0084), (.0094, .0084, .0078), (.0078, .0074, .0072), (.0060, .0062, .0086))):
        f = lambda q, v, p, i=i: mix(base(p + V3((0, i * .01, 0)), abs(q) ** 2), D, .55 * ss(.74, .95, v) * ss(1, .7, abs(q))); ab.append(keep(plate(f'bs{i}', y - .0024, y + L * 1.12, w_, h, .0108, m, f, na=10, amax=1.95, corner=.0012, lift=.04))); y += L * .94
    ab.append(keep(loft('bsAB', [(-.008, .0105, .0095, .004, .0060), (.012, .0105, .0086, .004, .0056), (.034, .0105, .0050, .004, .0040)], clay(P, .3), seg=8, per=2)))
    sc, sa = Surf(car), Surf(*ab[:6]); frk = lambda sf, n, sd, gap: [N(q, r.uniform(.0007, .0013), None, 0, r.choice((D, D, '#7A5638', P))) for q in sf.scatter(n, lambda p, k: k.z > .15, gap, sd)]
    body.append(dabs('bsF', sc, frk(sc, 38, 1, .0046) + [T(-.0075, -.0190, .0022, .0014, .4, D), T(.0078, -.0195, .0022, .0014, -.4, D), T(0, -.0120, .0016, .0022, 0, D)], clay(D, .3), th=.0004)); ab.append(dabs('bsG', sa, frk(sa, 40, 2, .0044), clay(D, .3), th=.0004))
    fan = shrimpfan('bs', y - .001, .0105, .0205, m, lambda u, v: D if .62 < v < .80 else mix(B, P, v), .52); piv = (0, -.006, .0115); parts = {'body': (None, body), 'tail': (piv, ab), 'fan': ((0, y - .002, .0110), fan)}
    for s in (-1, 1):
        body.append(keep(fin(f'bsS{s}', [(s * .0030, -.0415, .0115), (s * .0085, -.0400, .0110)], [(s * .0045, -.0590, .0105), (s * .0098, -.0585, .0095), (s * .0120, -.0530, .0095)], m, lambda u, v: mix(B, P, v), rays=3, nv=2, th=.0011, scallop=0)))
        body.append(keep(tube(f'bsa{s}', [(s * .0022, -.0425, .0140), (s * .0045, -.0560, .0180), (s * .0100, -.0660, .0190)], [.0014, .0011, .0008], clay('#C99B62', .4), seg=5, per=2)))
    body.append(keep(cones('bsR', [((0, -.0400, .0165), (0, -.0475, .0180), .0022, P)], clay(P, .4), sides=6)))
    for s, nm, q in ((-1, 'feelL', [(-.0062, -.0430, .0110), (-.0170, -.0620, .0150), (-.0330, -.0680, .0180), (-.0460, -.0540, .0150), (-.0510, -.0280, .0100), (-.0490, .0020, .0050)]), (1, 'feelR', [(.0062, -.0430, .0110), (.0130, -.0680, .0180), (.0280, -.0800, .0240), (.0460, -.0740, .0250), (.0580, -.0540, .0200), (.0620, -.0300, .0130)])):
        parts[nm] = (q[0], [keep(tube(nm + 'bs', q, [.0022, .0017, .0014, .0012, .0011, .0009], clay('#B9834E', .45), seg=5, per=3))])
    for s, nm in ((-1, 'legsL'), (1, 'legsR')):
        L = []
        for i, (y0, dy, ex) in enumerate(((-.0300, -.010, .017), (-.0230, -.001, .021), (-.0160, .008, .020), (-.0095, .015, .016))): L.append(keep(tube(f'bsl{s}{i}', [mirror((.0095, y0, .0080), s), mirror((.0095 + ex * .45, y0 + dy * .4, .0105 + r.uniform(-.001, .001)), s), mirror((.0095 + ex, y0 + dy, .0009), s)], [.0021, .0019, .0010], clay('#D3B988', .4), seg=5, per=1, stripes=[(0, '#D3B988'), (.45, '#8A6647'), (.55, '#D3B988')])))
        parts[nm] = ((s * .0095, -.020, .0080), L)
    for s, nm, o in ((-1, 'clawL', 0), (1, 'clawR', .004)):
        q = [mirror((.0085, -.0350, .0075), s), mirror((.0165, -.0400, .0085 + o * .5), s), mirror((.0195, -.0480, .0065 + o), s)]; h = ell(f'bsH{s}', mirror((.0170, -.0545, .0060 + o), s), (.0042, .0078, .0036), m, rot=(0, 0, s * .35), sub=3, dents=0); paint(h, lambda p, n: mix(B, P, ss(-.050, -.060, p.y)))
        parts[nm] = (q[0], [keep(tube(nm + 'bs', q, [.0028, .0032, .0030], m, seg=6, per=2)), tri(h, 90), keep(tube(nm + 'bsf', [mirror((.0165, -.0605, .0075 + o), s), mirror((.0118, -.0600, .0072 + o), s), mirror((.0108, -.0565, .0065 + o), s)], [.0017, .0015, .0009], clay('#7A5638', .4), seg=5, per=2))])
    op, sh = eyes2('bsE', [(-.0056, -.0390, .0208), (.0056, -.0390, .0208)], .0044, [(-.45, -.7, .55), (.45, -.7, .55)], lid=B); eyeparts(parts, op, sh, (0, -.036, .017))
    w = Along([(.004, -.085, 0), (.001, -.045, 0), (0, -.015, 0), (.003, .010, .001), (.012, .034, .0005), (.028, .056, -.0045), (.046, .074, -.0060)], -.085)
    for k, (p, ob) in parts.items(): deform(ob, w); parts[k] = (w(p) if p else None, ob)
    return make('brownShrimp', parts, 3300, size=.155, parents={'fan': 'tail'})


def glassPrawn():
    GL, AM, NV, YE, BL = '#8FD0C8', '#D98A45', '#4B4C78', '#F0C24B', '#4C8FBF'; r = random.Random(21); g = glass(GL)
    w = Along([(0, -.0800, .0290), (0, -.0420, .0260), (0, -.0100, .0290), (0, .0080, .0335), (0, .0260, .0300), (0, .0400, .0210), (0, .0560, .0170), (0, .0760, .0180)], -.080)
    st = [(-.0420, 0, .0040, .0040, .0050), (-.0390, 0, .0072, .0068, .0080), (-.0290, 0, .0092, .0096, .0112), (-.0140, 0, .0100, .0106, .0118), (-.0040, 0, .0094, .0100, .0106)]
    ca = keep(loft('gpC', st, g, seg=12, per=2)); st2 = [(-.0050, 0, .0088, .0096, .0100), (.0060, 0, .0086, .0098, .0100), (.0180, 0, .0076, .0088, .0088), (.0300, 0, .0060, .0072, .0070), (.0420, 0, .0044, .0054, .0050), (.0520, 0, .0032, .0038, .0034)]; ab = keep(loft('gpA', st2, g, seg=11, per=2)); sc, sa = Surf(ca), Surf(ab)
    def band(tag, sf, y, lean, ryz, c, rr=.0009, wrap=1.55):
        q = []
        for i in range(5): a = -wrap + 2 * wrap * i / 4; d = V3((math.sin(a), 0, math.cos(a))); l, n = sf.ray(V3((0, y + lean * abs(a), 0)) + d * .04, -d); q.append(l + n * .0002)
        return keep(tube(tag, q, [rr * .7, rr * 1.6, rr * 1.9, rr * 1.6, rr * .7], clay(c, .5), seg=4, per=1, flat=.4))
    body = [ca] + [band(f'gpb{i}', sc, y, l, 0, c, rr) for i, (y, l, c, rr) in enumerate(((-.0330, .005, NV, .0010), (-.0250, .006, AM, .0009), (-.0170, .006, NV, .0011), (-.0090, .005, AM, .0009)))]
    tl = [ab] + [band(f'gpt{i}', sa, y, -.0012, 0, c, rr) for i, (y, c, rr) in enumerate(((.0000, NV, .0011), (.0085, AM, .0009), (.0165, NV, .0011), (.0245, AM, .0009), (.0325, NV, .0010), (.0415, AM, .0008)))]
    body.append(tri(ell('gpSt', (0, -.0290, .0010), (.0050, .0085, .0056), clay('#C9743A', .5), sub=3), 52)); body.append(tri(ell('gpHe', (0, -.0150, .0000), (.0052, .0080, .0056), clay('#8E9B4C', .5), sub=3), 64))
    tl.append(keep(tube('gpGut', [(0, -.012, .0035), (0, .006, .0050), (0, .022, .0040), (0, .040, .0020), (0, .050, .0008)], [.0019, .0017, .0015, .0012, .0010], clay('#6B3F2C', .4), seg=5, per=2)))
    # rostrum: a toothed blade that turns up at the tip
    ro = keep(fin('gpR', [(0, -.0240, .0098), (0, -.0330, .0092), (0, -.0410, .0045)], [(0, -.0330, .0125), (0, -.0500, .0108), (0, -.0640, .0118)], clay('#E9D7A8', .5), lambda u, v: mix('#EBDDB4', AM, v), rays=4, nv=2, th=.0012, scallop=0)); te = [((0, y, .0105 + (y + .026) * -.03), (0, y - .0035, .0142 + (y + .026) * -.03), .0012, NV) for y in (-.0270, -.0325, -.0380, -.0440, -.0500, -.0555)] + [((0, y, .0090), (0, y - .003, .0065), .0011, NV) for y in (-.0470, -.0530)]; body += [ro, cones('gpTe', te, clay(NV, .5))]
    fan = shrimpfan('gp', .0510, 0, .0200, clay('#CFE3D2', .5), lambda u, v: YE if .50 < v < .75 else BL if v >= .75 else '#CFE3D2', .55)
    deform(body, w); deform(tl, w); deform(fan, w); parts = {'body': (None, body), 'tail': (w((0, -.004, 0)), tl), 'fan': (w((0, .050, 0)), fan)}
    bands = lambda: [(0, '#BFE0E6'), (.30, YE), (.40, BL), (.56, '#BFE0E6'), (.70, YE), (.80, BL)]
    for s, nm in ((-1, 'legsL'), (1, 'legsR')):
        L = []
        for i, (y0, dy, ex) in enumerate(((-.0230, -.012, .018), (-.0165, .001, .023), (-.0100, .014, .021))): j = r.uniform(-.002, .002); L.append(keep(tube(f'gpl{s}{i}', [mirror((.0050, y0, .0180), s), mirror((.0050 + ex * .60, y0 + dy * .35, .0215 + j), s), mirror((.0050 + ex * .92, y0 + dy * .75, .0110), s), mirror((.0050 + ex * 1.05, y0 + dy, .0009), s)], [.0017, .0017, .0014, .0010], clay(BL, .5), seg=4, per=1, stripes=bands())))
        for i in range(3): L.append(keep(tube(f'gpw{s}{i}', [mirror((.0045, .000 + i * .0085, .0230 - i * .0008 * i), s), mirror((.0085, .003 + i * .0085, .0165 - i * .0010 * i), s), mirror((.0075, .0085 + i * .0085, .0115 - i * .0008 * i), s)], [.0018, .0022, .0009], clay('#E3EAD0', .5), seg=5, per=1, flat=.6)))
        parts[nm] = ((s * .005, -.014, .0180), L)
    for s, nm, q in ((-1, 'clawL', [(-.0050, -.0300, .0190), (-.0165, -.0360, .0225), (-.0200, -.0510, .0190), (-.0165, -.0630, .0140)]), (1, 'clawR', [(.0050, -.0300, .0190), (.0180, -.0380, .0230), (.0225, -.0530, .0235), (.0180, -.0650, .0240)])):
        e = V3(q[-1]); d = (e - V3(q[-2])).normalized(); sd = V3((1, 0, .1)); C = [keep(tube(nm + 'gp', q, [.0018, .0019, .0018, .0021], clay(BL, .5), seg=5, per=1, stripes=[(0, '#BFE0E6'), (.28, YE), (.36, BL), (.50, '#BFE0E6'), (.62, YE), (.70, BL), (.84, '#BFE0E6')]))]
        for k in (-1, 1): C.append(keep(tube(f'{nm}gp{k}', [e + sd * k * .0008, e + d * .0050 + sd * k * .0026, e + d * .0100 + sd * k * .0008], [.0014, .0013, .0008], clay('#E9853B', .5), seg=5, per=1)))
        parts[nm] = (q[0], C)
    for s, nm, q in ((-1, 'feelL', [(-.0040, -.0420, .0240), (-.0130, -.0590, .0290), (-.0290, -.0620, .0330), (-.0420, -.0450, .0330), (-.0480, -.0180, .0270), (-.0470, .0120, .0200)]), (1, 'feelR', [(.0040, -.0420, .0240), (.0110, -.0650, .0310), (.0260, -.0770, .0400), (.0430, -.0700, .0450), (.0540, -.0480, .0420), (.0580, -.0200, .0360)])):
        parts[nm] = (q[0], [keep(tube(nm + 'gp', q, [.0018, .0014, .0012, .0011, .0010, .0009], clay('#C95F3A', .5), seg=4, per=3)), keep(tube(nm + 'gq', [mirror((.0030, -.0430, .0300), s), mirror((.0065, -.0600, .0400), s), mirror((.0120, -.0720, .0520), s), mirror((.0210, -.0790, .0600 + s * .003), s)], [.0014, .0012, .0010, .0008], clay('#C95F3A', .5), seg=4, per=2))])
    E = [(-.0098, -.0420, .0345), (.0098, -.0420, .0345)]
    for s, e in zip((-1, 1), E): body.append(keep(tube(f'gpS{s}', [(s * .0030, -.0375, .0305), e], [.0021, .0030], clay('#E9D7A8', .5), seg=6, per=2, stripes=[(0, '#E9D7A8'), (.35, AM), (.6, '#E9D7A8')])))
    op, sh = eyes2('gpE', E, .0052, [(-.65, -.75, .25), (.65, -.75, .25)], lid='#D9C08A'); eyeparts(parts, op, sh, (0, -.038, .031))
    return make('glassPrawn', parts, 3400, size=.150, parents={'fan': 'tail'})


def seaSpider():
    B, D, P = '#DDB266', '#9C6134', '#F4E0AC'; m = clay(B, .25); r = random.Random(6); body = []
    def pc(p, n): return mix(mix(B, D, ss(.05, .40, nz(p, 150, 2)) * .7), P, ss(.55, .95, n.z) * .55)
    zc = .0205
    for i, (y, w_, h) in enumerate(((-.0150, .0128, .0104), (-.0030, .0124, .0098), (.0085, .0110, .0088), (.0185, .0088, .0074))):
        o = ell(f'pyT{i}', (0, y, zc - i * .0008), (w_, .0082, h), m, sub=3, seed=i); paint(o, pc); body.append(tri(o, 110))
    o = keep(tube('pyPr', [(0, -.0200, zc), (0, -.0300, zc - .0010), (0, -.0400, zc - .0030), (0, -.0440, zc - .0040)], [.0056, .0068, .0050, .0030], m, seg=9, per=2, col=lambda t: mix(B, D, ss(.55, 1, t)))); parts = {'snout': ((0, -.019, zc), [o, keep(ell('pyMo', (0, -.0462, zc - .0045), (.0020, .0012, .0020), clay('#5A2E1C'), sub=1))])}
    body.append(keep(tube('pyAb', [(0, .0230, zc - .002), (0, .0300, zc + .002), (0, .0350, zc + .007)], [.0036, .0034, .0024], m, seg=7, per=2, col=lambda t: mix(B, D, t * .6))))
    body.append(keep(tube('pyTu', [(0, -.0165, zc + .006), (0, -.0168, zc + .0130), (0, -.0165, zc + .0165)], [.0058, .0050, .0040], m, seg=8, per=2, col=lambda t: mix(B, P, t))))
    for i, y in enumerate((-.0030, .0085, .0185)): body.append(keep(cones(f'pyK{i}', [((0, y, zc + .0065 - i * .0014), (0, y + .0015, zc + .0150 - i * .0020), .0034, P)], m, sides=7, blunt=.72)))
    eg = []
    for i in range(10): a = i * 2.4; q = .0068 * math.sqrt((i + .5) / 10); eg.append(keep(ell(f'pyE{i}', (q * math.cos(a) * 1.7, -.0250 + q * math.sin(a) * .7, zc - .0085 - .0030 * (1 - i / 13)), .0031 * r.uniform(.9, 1.1), clay(r.choice(('#F6E3D0', '#F2C7B2', '#F7EBDD')), .7), sub=1, dents=0, lump=0)))
    parts = {'body': (None, body), **parts, 'eggs': ((0, -.017, zc - .008), eg)}; LL = {-1: [], 1: []}
    for s in (-1, 1):
        for i, (y, an, rch) in enumerate(((-.0150, -.92, .060), (-.0030, -.30, .062), (.0085, .32, .062), (.0185, .95, .058))):
            an += r.uniform(-.08, .08); d = V3((s * math.cos(an), math.sin(an), 0)); a = V3((s * .0070, y, zc)); lift = .017 if (s == 1 and i == 0) else 0; kn = zc + .0058 + r.uniform(-.0015, .0025) + lift * .8
            q = [a, a + d * .0105 + V3((0, 0, .0005 + lift * .1)), a + d * .0185 + V3((0, 0, .0040 + lift * .3)), a + d * rch * .52 + V3((0, 0, kn - zc)), a + d * rch * .78 + V3((0, 0, (kn - zc) - .0085)), a + d * rch * .97 + V3((0, 0, -zc + .0095 + lift)), a + d * rch * 1.05 + V3((0, 0, -zc + .0012 + lift))]
            if lift: q[5] = a + d * rch * .98 + V3((0, 0, .0060)); q[6] = a + d * rch * 1.14 + V3((0, 0, .0030)); q[4] = a + d * rch * .80 + V3((0, 0, .0150))
            LL[s].append(keep(tube(f'pyL{s}{i}', q, [.0066, .0054, .0062, .0060, .0053, .0040, .0015], m, seg=6, per=1, stripes=[(0, B), (.29, D), (.35, B), (.46, D), (.54, B), (.64, D), (.70, B), (.90, D)])))
            LL[s].append(keep(cones(f'pyS{s}{i}', [(q[3] + V3((0, 0, .003)), q[3] + d * .002 + V3((0, 0, .0095)), .0021, P), (q[2].lerp(q[3], .5) + V3((0, 0, .003)), q[2].lerp(q[3], .5) + V3((0, 0, .0085)), .0018, P)], m, sides=5)))
    parts['legsL'] = ((-.007, .002, zc), LL[-1]); parts['legsR'] = ((.007, .002, zc), LL[1])
    op, sh = eyes2('pyEy', [(-.0036, -.0190, zc + .0170), (.0036, -.0190, zc + .0170)], .0041, [(-.4, -.9, .3), (.4, -.9, .3)], lid=B); eyeparts(parts, op, sh, (0, -.0165, zc + .010))
    return make('seaSpider', parts, 3300, size=.150)


def maskedCrab():
    B, P, D = '#D9976B', '#F3DDB4', '#8C4A33'; sh = clay(B, .4)
    half = [(0, -.0320), (.0032, -.0338), (.0062, -.0312), (.0105, -.0330), (.0145, -.0262), (.0178, -.0270), (.0192, -.0190), (.0226, -.0165), (.0222, -.0070), (.0238, .0010), (.0222, .0100), (.0195, .0190), (.0155, .0265), (.0100, .0318), (.0045, .0340), (0, .0344)]
    # a sleeping face: two closed eyes, a nose and a mouth, pressed in as grooves. Its forehead is at the back.
    G = [([(-.0145, .0085), (-.0100, .0055), (-.0050, .0080)], .0015), ([(.0050, .0080), (.0100, .0055), (.0145, .0085)], .0015), ([(-.0145, .0165), (-.0095, .0190), (-.0045, .0160)], .0012), ([(.0045, .0160), (.0095, .0190), (.0145, .0165)], .0012), ([(-.0026, .0060), (-.0036, -.0040), (0, -.0062), (.0036, -.0040), (.0026, .0060)], .0012), ([(-.0085, -.0128), (-.0040, -.0152), (0, -.0142), (.0040, -.0152), (.0085, -.0128)], .0014)]
    SM = [([cr([V3((*q, 0)) for q in g], i / 16) for i in range(17)], w) for g, w in G]
    def gr(x, y): return max(math.exp(-(min((V3((x, y, 0)) - q).length for q in g) / w) ** 2) for g, w in SM)
    def relief(x, y): return -.0009 * gr(x, y) + .0016 * math.exp(-((x / .0034) ** 2 + ((y - .001) / .006) ** 2)) + .0010 * math.exp(-(((abs(x) - .0110) / .004) ** 2 + ((y + .006) / .005) ** 2))
    def col(x, y, s, top):
        if top == -1: return P
        c = mix(B, '#C4774F', ss(0, .35, nz((x, y, 0), 90, 4))); return mix(c, P, ss(.84, 1, s) * .8)
    car = keep(carapace('mcC', half, .0185, .012, .024, sh, col, rings=7, p=2.6, q=.55, relief=relief, dents=1)); sf = Surf(car); body = [car]
    for i, (g, w) in enumerate(SM): q = [g[j] for j in (0, 4, 8, 12, 16)]; body.append(keep(tube(f'mcG{i}', sf_drop(sf, q, .0001), [w * .35, w * .8, w * .9, w * .8, w * .35], clay(D, .2), seg=4, per=1, flat=.5)))
    ck = [T(s * .0135, -.0020, .0034, .0024, 0, '#E9805C') for s in (-1, 1)]; body.append(dabs('mcCh', sf, ck, clay('#E9805C', .35), th=.0004, seg=8))
    body.append(tri(ell('mcMo', (0, -.0265, .0170), (.0095, .0060, .0080), clay(P, .3), sub=3), 90)); parts = {'body': (None, body)}; r = random.Random(3)
    for s, nm in ((-1, 'legsL'), (1, 'legsR')):
        L = []
        for i, (an, ln, ry) in enumerate(((-.30, .046, -.0100), (.08, .048, -.0010), (.50, .046, .0080), (.95, .042, .0165))):
            an += r.uniform(-.06, .06); a = V3((s * (.0200 - i * .0012), ry, .0195)); d = V3((s * math.cos(an), math.sin(an), 0)); L.append(keep(crableg(f'mcl{s}{i}', a, a + d * ln * .42 + V3((0, 0, .0085 + r.uniform(-.0015, .0015))), a + d * ln * .78 + V3((0, 0, -.0065)), V3((a.x + d.x * ln, a.y + d.y * ln, .0008)), .0040, clay(P, .3), ('#E5B486', P, '#C4774F'), band=False)))
        parts[nm] = ((s * .020, .003, .0195), L)
    for s, nm, el, wr, d, rl, gp in ((1, 'clawR', (.0520, -.0330, .0300), (.0400, -.0600, .0330), (-.50, -.85, .12), .25, .5), (-1, 'clawL', (-.0500, -.0360, .0180), (-.0440, -.0620, .0120), (.38, -.92, -.05), -.2, .3)):
        h = claw('mc' + nm, .0190, .0058, clay('#E0A074', .4), '#E0A074', '#FBEBCB', gape=gp, inner=-s, teeth=False, fl=.62, thick=.8); aim(h, wr, d, rl); a = V3((s * .0165, -.0225, .0205)); el, wr = V3(el), V3(wr)
        parts[nm] = (a, [keep(tube('mca' + nm, [a, a.lerp(el, .5) + V3((0, -.001, .001)), el, el.lerp(wr, .45), wr], [.0038, .0046, .0050, .0044, .0040], clay('#D98F62', .4), seg=7, per=2, stripes=[(0, '#D98F62'), (.45, P), (.52, '#D98F62')]))] + h)
    F = []; hair = []                                                            # two feelers zipped into one snorkel
    for s in (-1, 1): q = [(s * .0042, -.0320, .0250), (s * .0030, -.0410, .0330), (s * .0014, -.0530, .0470), (s * .0016, -.0620, .0620), (s * .0028, -.0660, .0740)]; F.append(keep(tube(f'mcF{s}', q, [.0026, .0021, .0018, .0016, .0011], clay('#C4693F', .4), seg=6, per=2, stripes=[(0, '#C4693F'), (.12, P), (.2, '#C4693F')])))
    for i in range(11):
        t = .30 + i * .062; p = cr([V3((0, -.0320, .0250)), V3((0, -.0410, .0330)), V3((0, -.0530, .0470)), V3((0, -.0620, .0620)), V3((0, -.0660, .0740))], t)
        for s in (-1, 1): hair.append((p + V3((s * .0024, 0, 0)), p + V3((s * r.uniform(.0066, .0082), -.0005, .0028)), .0011, '#F0CF9C'))
    F.append(cones('mcHa', hair, clay('#F0CF9C', .3), sides=3, low=True)); parts['feel'] = ((0, -.0320, .0250), F)
    E = [(-.0098, -.0345, .0300), (.0098, -.0345, .0300)]
    for s, e in zip((-1, 1), E): body.append(keep(tube(f'mcS{s}', [(s * .0088, -.0275, .0260), e], [.0028, .0030], clay(P, .4), seg=6, per=2)))
    op, su = eyes2('mcE', E, .0046, [(-.4, -.95, .2), (.4, -.95, .2)], lid=B); eyeparts(parts, op, su, (0, -.029, .026))
    return make('maskedCrab', parts, 3500, size=.150)


def sf_drop(sf, pts, off=0): return [l + n * off for l, n in (sf.ray(V3((p[0], p[1], .3)), (0, 0, -1)) for p in pts)]


def peaCrab():
    C, O, R, P = '#F6E3AC', '#F0A348', '#E2703F', '#FFF4D6'; m = clay(C, .72); zc = .035
    def pc(p, n):
        c = mix(P, C, ss(-.9, .2, n.z)); c = mix(c, '#F3C877', ss(.05, .45, nz(p, 45, 6)) * .6)
        for x, y, rx, ry, an, h, k in OR:                                        # what it had for lunch shows through
            dx, dy = p.x - x, p.y - y; u, v = dx * math.cos(an) + dy * math.sin(an), dy * math.cos(an) - dx * math.sin(an); c = mix(c, h, k * ss(1.12, .86, math.hypot(u / rx, v / ry)) * ss(.1, .4, n.z))
        return c
    OR = [q for s in (-1, 1) for q in ((s * .0135, -.0050, .0112, .0072, -s * .55, O, .95), (s * .0120, .0125, .0066, .0100, s * .5, O, .9), (s * .0250, -.0080, .0044, .0074, s * .4, '#F6C470', .85), (s * .0130, -.0045, .0058, .0034, -s * .55, R, .9))] + [(0, .0010, .0040, .0130, 0, R, .95)]
    b = ell('pcB', (0, 0, zc), (.0405, .0365, .0275), m, sub=4, dents=3, dent=.0014, dr=.016, lump=.0012); paint(b, pc); tri(b, 860); sf = Surf(b); body = [b]
    lobes = [T(s * .0135, -.0050, .0100, .0060, -s * .55, O) for s in (-1, 1)] + [T(s * .0120, .0125, .0054, .0086, s * .5, O) for s in (-1, 1)] + [T(s * .0250, -.0075, .0034, .0060, s * .4, '#F6C470') for s in (-1, 1)]
    body.append(dabs('pcO', sf, lobes, clay(O, .72), th=.0006, seg=10, wob=.10)); body.append(dabs('pcR', sf, [T(0, .0010, .0030, .0115, 0, R)] + [T(s * .0130, -.0048, .0046, .0024, -s * .55, R) for s in (-1, 1)], clay(R, .72), th=.0011, seg=9, wob=.12))
    body.append(dabs('pcO2', sf, [N(q, .0012, None, 0, '#FFF9E8') for q in sf.scatter(16, lambda p, n: n.z > .4, .011, 4)], clay(R, .72), th=.0008))
    body.append(keep(tube('pcMo', sf.drape([(-.0060, -.0400, .0300), (-.0030, -.0420, .0282), (0, -.0420, .0290), (.0030, -.0420, .0280), (.0062, -.0400, .0296)], .0003), [.0007, .0012, .0012, .0012, .0007], clay('#8A4A2C'), seg=5, per=2)))
    body.append(dabs('pcCk', sf, [(V3((s * .0165, -.2, .0320)), V3((0, 1, 0)), .0042, .0030, 0, '#F2A07C') for s in (-1, 1)], clay('#F2A07C', .6), th=.0005, seg=8)); parts = {'body': (None, body)}; r = random.Random(9)
    for s, nm in ((-1, 'legsL'), (1, 'legsR')):
        L = []
        for i, (an, y) in enumerate(((-.40, -.0120), (0, -.0010), (.40, .0100), (.85, .0200))):
            an += r.uniform(-.09, .09); d = V3((s * math.cos(an), math.sin(an), 0)); a = V3((s * (.0330 - .0035 * i), y, .0260)); L.append(keep(crableg(f'pcl{s}{i}', a, a + d * .0165 + V3((0, 0, .0070 + r.uniform(-.002, .002))), a + d * .0270 + V3((0, 0, -.0110)), V3((a.x + d.x * .0310, a.y + d.y * .0310, .0010)), .0043, clay(P, .6), (P, '#F4C77A', '#EFA45C'))))
        parts[nm] = ((s * .032, .003, .026), L)
    for s, nm, wr, d, rl, g in ((-1, 'clawL', (-.0265, -.0455, .0200), (.62, -.70, .10), -.3, .3), (1, 'clawR', (.0330, -.0420, .0330), (.10, -.80, .55), .35, .75)):
        h = claw('pc' + nm, .0128, .0074, clay(P, .65), P, '#F2B06A', gape=g, inner=-s, teeth=False, thick=.86); aim(h, wr, d, rl); a = V3((s * .0220, -.0270, .0250)); wr = V3(wr); parts[nm] = (a, [keep(tube('pca' + nm, [a, a.lerp(wr, .5) + V3((s * .0065, 0, .001)), wr], [.0046, .0052, .0044], clay(P, .6), seg=7, per=2))] + h)
    E = [(-.0105, -.0355, .0385), (.0108, -.0355, .0390)]
    op, su = eyes2('pcE', E, .0052, [(-.25, -1, .2), (.25, -1, .2)], lid='#F3C877'); eyeparts(parts, op, su, (0, -.031, .038))
    return make('peaCrab', parts, 3000, size=.135)


# ================================================================ more fish
def fishfins(tag, m, spec):
    """spec: name -> (base, tip, colour(u, v), rays, nv)"""
    return {n: keep(fin(tag + n, b, t, m, c, rays=r, nv=v)) for n, (b, t, c, r, v) in spec.items()}


def bendall(parts, w):
    for k, (p, ob) in parts.items(): deform(ob, w); parts[k] = (w(p) if p else None, ob)
    return parts


def lesserWeever():
    B, D, W, K_ = '#CBA262', '#8A5C34', '#F6EDD6', '#1E1A1E'; m = clay(B, .45); r = random.Random(14)
    st = [(-.0610, .0215, .0030, .0028, .0050), (-.0575, .0200, .0078, .0072, .0095), (-.0480, .0180, .0116, .0110, .0132), (-.0340, .0172, .0134, .0126, .0148), (-.0140, .0172, .0120, .0120, .0136), (.0080, .0176, .0092, .0102, .0108), (.0280, .0180, .0062, .0080, .0078), (.0440, .0184, .0040, .0060, .0058), (.0520, .0184, .0030, .0062, .0060)]
    def col(y, a, p):
        z = math.sin(a); c = mix(W, '#EBCF8E', ss(-.55, -.05, z)); c = mix(c, B, ss(.10, .45, z)); c = mix(c, D, ss(.05, .35, nz(p, 140, 3)) * ss(.2, .8, z) * .8); return mix(c, '#A9B7B8', .55 * math.exp(-((z + .02) / .13) ** 2) * ss(-.045, -.03, y))
    bd = keep(loft('lwB', st, m, seg=16, per=3, col=col)); sf = Surf(bd); body = [bd]; it = []
    for s in (-1, 1):                                                            # slanting pencil lines along the flank
        for i in range(9): y = -.0270 + i * .0082; it.append(S(s, y, .0190 + .0003 * i, .0007, .0066 - i * .0004, s * .62 + r.uniform(-.08, .08), '#A8733F'))
    body.append(dabs('lwL', sf, it, clay(D, .4), th=.0006, seg=6, small=0, one=True)); body.append(dabs('lwF', sf, [N(q, r.uniform(.0007, .0013), None, 0, r.choice((D, '#6E4627'))) for q in sf.scatter(44, lambda p, n: n.z > .45 and p.y > -.050, .0044, 7)], clay(D, .4), th=.0004))
    for s in (-1, 1): body.append(keep(tube(f'lwG{s}', sf.drape([(s * .0100, -.0365, .0280), (s * .0150, -.0320, .0190), (s * .0120, -.0360, .0070)], .0002), [.0007, .0012, .0008], clay('#A87B45'), seg=5, per=2))); body.append(keep(cones(f'lwSp{s}', [((s * .0128, -.0345, .0225), (s * .0166, -.0270, .0250), .0014, K_)], clay(K_, .4), sides=5)))
    # sulky mouth, turned up like a letterbox
    body.append(keep(tube('lwM', sf.drape([(-.0110, -.0490, .0165), (-.0085, -.0580, .0205), (0, -.0650, .0240), (.0085, -.0580, .0205), (.0110, -.0490, .0165)], .0004), [.0008, .0014, .0016, .0014, .0008], clay('#6B3B28'), seg=5, per=2)))
    jw = keep(tube('lwJ', [(0, -.0440, .0100), (0, -.0545, .0118), (0, -.0610, .0165), (0, -.0632, .0218)], [.0080, .0084, .0070, .0036], m, seg=9, per=2, flat=.62, col=lambda t: mix(W, '#E2BE7C', ss(.35, .9, t))))
    F = fishfins('lw', clay(B, .3), {
        'D1': ([(0, -.0370, .0285), (0, -.0290, .0290), (0, -.0190, .0285)], [(0, -.0400, .0470), (.0008, -.0300, .0530), (.0010, -.0120, .0400)], lambda u, v: '#5A4A44' if v < .15 else K_, 5, 3),
        'D2': ([(0, -.0130, .0285), (0, .0150, .0270), (0, .0420, .0240)], [(0, -.0110, .0375), (.0010, .0180, .0360), (0, .0470, .0315)], lambda u, v: '#EED9A4' if v < .6 else '#B98A4C', 10, 2),
        'An': ([(0, -.0120, .0045), (0, .0150, .0085), (0, .0420, .0130)], [(0, -.0080, .0000), (0, .0180, .0015), (0, .0470, .0060)], lambda u, v: '#F3E6C6', 8, 2),
        'T': ([(0, .0490, .0235), (0, .0510, .0184), (0, .0490, .0130)], [(.0020, .0660, .0300), (.0035, .0680, .0184), (.0020, .0660, .0070)], lambda u, v: '#EED9A4' if v < .62 else K_, 6, 4)})
    F['D1b'] = cones('lwDs', [((0, -.0385 + i * .0052, .0430 + .0050 * math.sin(.6 + i * .75)), (0, -.0400 + i * .0064, .0500 + .0060 * math.sin(.6 + i * .72)), .0013, K_) for i in range(5)], clay(K_, .3), sides=4)
    parts = {'body': (None, body + [F['D2'], F['An']]), 'jaw': ((0, -.0440, .0110), [jw]), 'finD': ((0, -.0280, .0285), [F['D1'], F['D1b']]), 'tail': ((0, .0430, .0184), [F['T']])}
    for s, nm in ((-1, 'finL'), (1, 'finR')):
        up = .003 * (s > 0); parts[nm] = ((s * .0125, -.0290, .0150), [keep(fin(f'lwP{s}', [(s * .0128, -.0300, .0205), (s * .0138, -.0285, .0150), (s * .0120, -.0290, .0090)], [(s * .0250, -.0120, .0245 + up), (s * .0325, -.0080, .0125 + up), (s * .0240, -.0110, .0030 + up)], clay(B, .3), lambda u, v: mix('#F3DFA9', '#C98F4C', ss(.3, 1, v)), rays=6, nv=2))])
        body.append(keep(fin(f'lwV{s}', [(s * .0055, -.0440, .0050), (s * .0030, -.0380, .0040)], [(s * .0110, -.0400, .0004), (s * .0065, -.0290, .0004)], clay(W, .3), lambda u, v: W, rays=3, nv=1)))
    E = [(-.0076, -.0510, .0272), (.0076, -.0510, .0272)]
    op, sh = eyes2('lwE', E, .0055, [(-.70, -.70, .18), (.70, -.70, .18)], iris='#C9BE62', lid='#B98D50', crease='#5A3520', pr=.64, brow=.16); eyeparts(parts, op, sh, (0, -.047, .025))
    bendall(parts, Along([(.004, -.075, .0040), (.001, -.045, .0018), (0, -.018, .0004), (-.001, .010, 0), (-.008, .034, .0004), (-.022, .056, .0020), (-.036, .068, .0030)], -.075))
    return make('lesserWeever', parts, 3300, size=.15)


def rockGoby():
    B, D, L, O = '#6B5244', '#2E2629', '#C09A6E', '#F2A93C'; m = clay(B, .5); r = random.Random(15)
    st = [(-.0650, .0150, .0040, .0034, .0032), (-.0610, .0154, .0110, .0078, .0070), (-.0520, .0168, .0158, .0122, .0106), (-.0400, .0178, .0180, .0150, .0130), (-.0240, .0178, .0164, .0150, .0134), (-.0040, .0174, .0128, .0132, .0122), (.0170, .0170, .0096, .0112, .0106), (.0340, .0170, .0068, .0092, .0090), (.0460, .0170, .0048, .0084, .0082)]
    def col(y, a, p):
        z = math.sin(a); c = mix('#C7A27A', B, ss(-.8, -.1, z)); c = mix(c, D, ss(-.10, .30, nz(p, 85, 4)) * ss(-.5, .1, z) * .85); return mix(c, '#7B5A6B', ss(.1, .45, nz(p, 60, 8)) * .45)
    bd = keep(loft('rgB', st, m, seg=16, per=3, col=col)); sf = Surf(bd); body = [bd]; it = []
    for s in (-1, 1):
        for i in range(7): it.append(S(s, -.0220 + i * .0100, .0165 + r.uniform(-.001, .001), .0030, .0024, r.uniform(-.5, .5), L)); it.append(S(s, -.0175 + i * .0100, .0245 - i * .0006, .0019, .0014, r.uniform(-.5, .5), '#A98260'))
    for i in range(5): it.append(T(r.uniform(-.001, .001), -.0280 + i * .0150, .0050 - i * .0005, .0022, r.uniform(-.3, .3), '#A98260'))
    body.append(dabs('rgS', sf, it, clay(L, .5), th=.0007, seg=7, one=True)); body.append(dabs('rgF', sf, [N(q, r.uniform(.0007, .0012), None, 0, r.choice((L, '#E0C08E'))) for q in sf.scatter(32, lambda p, n: n.z > -.2, .0060, 3)], clay(L, .5), th=.0004))
    for s in (-1, 1):
        c = ell(f'rgC{s}', (s * .0120, -.0440, .0135), (.0085, .0130, .0095), m, sub=3, dents=1); paint(c, lambda p, n: mix(mix('#B98E68', B, ss(-.6, .3, n.z)), D, ss(0, .4, nz(p, 90, 4)) * .6)); body.append(tri(c, 100))
        body.append(keep(tube(f'rgG{s}', [(s * .0130, -.0310, .0285), (s * .0190, -.0290, .0180), (s * .0140, -.0310, .0070)], [.0008, .0014, .0010], clay(D), seg=5, per=2)))
    lip = lambda dz, rr, c, y=0: keep(tube(f'rgL{dz}', [(-.0125, -.0530 + y, .0125 + dz), (-.0090, -.0620 + y, .0140 + dz), (0, -.0668 + y, .0150 + dz), (.0090, -.0620 + y, .0140 + dz), (.0125, -.0530 + y, .0125 + dz)], [rr * .7, rr, rr * 1.1, rr, rr * .7], clay(c, .5), seg=6, per=2))
    body.append(lip(.0016, .0027, '#8F6E58')); jaw = [lip(-.0026, .0030, '#A98468', .0012), tri(ell('rgCh', (0, -.0540, .0092), (.0110, .0110, .0056), clay('#B98E68', .5), sub=3), 70)]
    fc = lambda e: (lambda u, v: O if v > e else mix('#5A443C', '#8F6E58', .5 + .5 * math.cos(v * 14)))
    F = fishfins('rg', clay(B, .35), {
        'D1': ([(0, -.0230, .0320), (0, -.0130, .0315), (0, -.0030, .0300)], [(0, -.0215, .0480), (.0012, -.0110, .0520), (.0020, .0010, .0450)], fc(.70), 5, 4),
        'D2': ([(0, .0030, .0295), (0, .0190, .0275), (0, .0340, .0255)], [(0, .0060, .0450), (-.0014, .0230, .0440), (-.0010, .0410, .0370)], lambda u, v: mix('#5A443C', '#A98468', .5 + .5 * math.cos(v * 13)), 7, 3),
        'An': ([(0, .0050, .0060), (0, .0190, .0070), (0, .0330, .0085)], [(0, .0090, -.0010), (0, .0230, -.0010), (0, .0390, .0010)], lambda u, v: mix('#8F6E58', D, v), 6, 1),
        'T': ([(0, .0430, .0245), (0, .0450, .0170), (0, .0430, .0095)], [(.0030, .0590, .0310), (.0055, .0690, .0175), (.0030, .0590, .0040)], lambda u, v: mix('#5A443C', '#B08B6B', .5 + .5 * math.cos(v * 15)), 6, 4)})
    parts = {'body': (None, body + [F['An']]), 'jaw': ((0, -.0440, .0110), jaw), 'finD': ((0, -.0120, .0310), [F['D1'], F['D2']]), 'tail': ((0, .0400, .0170), [F['T']])}
    for s, nm in ((-1, 'finL'), (1, 'finR')):
        parts[nm] = ((s * .0165, -.0270, .0150), [keep(fin(f'rgP{s}', [(s * .0165, -.0280, .0220), (s * .0178, -.0265, .0150), (s * .0150, -.0275, .0080)], [(s * .0320, -.0230, .0240), (s * .0390, -.0180, .0090), (s * .0290, -.0200, .0000)], clay(B, .35), lambda u, v: mix(mix('#7B5E4E', '#C7A27A', .5 + .5 * math.cos(v * 12)), O, ss(.85, 1, v) * .5), rays=6, nv=2))])
        body.append(keep(fin(f'rgV{s}', [(s * .0080, -.0330, .0060), (s * .0030, -.0280, .0050)], [(s * .0140, -.0300, -.0004), (s * .0060, -.0170, -.0004)], clay('#C7A27A', .35), lambda u, v: '#C7A27A', rays=4, nv=1)))
    E = [(-.0088, -.0500, .0282), (.0088, -.0500, .0286)]
    op, sh = eyes2('rgE', E, .0066, [(-.55, -.80, .28), (.55, -.80, .28)], iris='#E0A544', lid='#54413A', crease='#1E1A1C', pr=.64, brow=.08); eyeparts(parts, op, sh, (0, -.046, .025))
    # it sits up on its chest fins, tail round to one side
    bendall(parts, Along([(-.006, -.074, .0200), (-.003, -.050, .0110), (0, -.022, .0030), (.001, .006, 0), (.008, .030, 0), (.024, .050, 0), (.044, .060, .0010)], -.080))
    return make('rockGoby', parts, 3400, size=.15)


def youngFlounder():
    B, D, O, W = '#93794A', '#5F5232', '#E6782C', '#E9DDB4'; m = clay(B, .4); r = random.Random(16)
    half = [(0, -.0560), (.0060, -.0545), (.0120, -.0500), (.0185, -.0430), (.0250, -.0330), (.0300, -.0200), (.0318, -.0060), (.0300, .0080), (.0250, .0200), (.0180, .0300), (.0110, .0370), (.0070, .0430), (.0062, .0480), (0, .0490)]
    def col(x, y, s, top):
        if top == -1: return W
        c = mix(B, D, ss(-.02, .32, nz((x, y, 0), 75, 5)) * .85); return mix(c, '#B99A62', ss(.12, .42, nz((x, y, 0), 95, 9)) * .8)
    bd = keep(carapace('yfB', half, .0128, .0035, .0050, m, col, rings=7, p=2.0, q=.75, bl=1.2, cy=-.006, dents=2)); sf = Surf(bd); body = [bd]
    spots = [(-.0140, -.0230), (.0130, -.0180), (-.0205, -.0060), (.0200, -.0040), (.0040, -.0090), (-.0095, .0050), (.0110, .0100), (-.0160, .0165), (.0010, .0210), (.0160, .0215), (-.0070, .0300), (.0065, .0330), (.0235, .0080), (-.0230, -.0190)]
    body.append(dabs('yfO', sf, [T(x + r.uniform(-.001, .001), y, r.uniform(.0021, .0031), r.uniform(.0021, .0029), r.random() * 3, O) for x, y in spots], clay(O, .45), th=.0006, seg=8)); body.append(dabs('yfW', sf, [N(q, r.uniform(.0007, .0013), None, 0, r.choice((W, W, D))) for q in sf.scatter(56, lambda p, n: n.z > .6 and p.y > -.040, .0050, 3)], clay(W, .4), th=.0004))
    body.append(keep(tube('yfLL', sf_drop(sf, [(.0015, -.0245), (.0055, -.0150), (.0010, -.0040), (0, .0150), (0, .0420)], .0002), [.0006, .0009, .0009, .0008, .0006], clay('#6E5F3B', .4), seg=4, per=3)))
    body.append(keep(tube('yfG', sf_drop(sf, [(.0150, -.0330), (.0110, -.0240), (.0010, -.0210), (-.0110, -.0240), (-.0170, -.0330)], .0002), [.0007, .0013, .0014, .0012, .0007], clay(D, .3), seg=5, per=2)))
    body.append(keep(tube('yfM', sf.drape([(-.0135, -.0455, .0080), (-.0095, -.0520, .0095), (-.0030, -.0560, .0085), (.0030, -.0560, .0060)], .0003), [.0008, .0015, .0016, .0009], clay('#6B3B28'), seg=5, per=2)))
    body.append(keep(tube('yfLp', [(-.0145, -.0470, .0050), (-.0098, -.0550, .0062), (-.0030, -.0592, .0060), (.0030, -.0580, .0050)], [.0016, .0024, .0024, .0016], clay('#B39460', .4), seg=6, per=2)))
    rim = [(x, y) for x, y in half if -.045 < y < .040]; parts = {'body': (None, body)}
    for s, nm in ((-1, 'finL'), (1, 'finR')):                                     # one long frill on each edge, rippling
        ba = [(s * (x - .0012), y, .0050) for x, y in rim]; tp = []
        for i, (x, y) in enumerate(rim): n = V3((x, (y + .006) * .75, 0)).normalized(); k = .0045 + .0100 * math.sin(PI * min(1, (i + .6) / len(rim))) ** .7; tp.append((s * (x + n.x * k), y + n.y * k + .0035, .0030 + .0032 * math.sin(i * 1.75 + (s > 0) * 1.4)))
        parts[nm] = ((s * .024, -.004, .0050), [keep(fin(f'yfF{s}', ba, tp, clay(B, .35), lambda u, v: mix(B, D, .75 * (.5 + .5 * math.sin(u * 52))) if v < .9 else '#C9AE74', rays=17, nv=2, scallop=.10, th=.0013))])
    parts['tail'] = ((0, .0440, .0055), [keep(fin('yfT', [(-.0062, .0455, .0055), (0, .0470, .0060), (.0062, .0455, .0055)], [(-.0150, .0650, .0070), (.0010, .0720, .0110), (.0160, .0640, .0130)], clay(B, .35), lambda u, v: mix(mix(B, D, .5 + .5 * math.cos(v * 13)), '#C9AE74', ss(.8, 1, v)), rays=7, nv=4))])
    parts['finP'] = ((-.0020, -.0190, .0170), [keep(fin('yfP', [(-.0045, -.0195, .0165), (.0005, -.0185, .0168)], [(-.0090, -.0040, .0215), (-.0020, -.0010, .0235), (.0040, -.0045, .0205)], clay(B, .35), lambda u, v: mix('#C9AE74', D, .5 + .5 * math.cos(v * 9)), rays=5, nv=2))])
    # both eyes on one side: the second arrived late and never quite settled
    E = [(-.0010, -.0400, .0195), (.0118, -.0345, .0208)]; R = [.0060, .0068]
    for i, e in enumerate(E): h = ell(f'yfH{i}', V3(e) + V3((0, .0012, -.0022)), (R[i] * 1.22, R[i] * 1.22, R[i] * 1.0), m, sub=3, dents=0); paint(h, lambda p, n: mix(B, D, ss(-.1, .35, nz(p, 110)))); body.append(tri(h, 80))
    op, sh = eyes2('yfE', E, R, [(-.45, -.72, .55), (.30, -.80, .50)], iris='#E2B548', lid='#83693F', crease='#3A2F1E', pr=.62, brow=.06); eyeparts(parts, op, sh, (.005, -.037, .0170))
    bendall(parts, Along([(-.003, -.066, .0050), (-.001, -.040, .0022), (0, -.012, .0002), (0, .016, 0), (.003, .040, .0012), (.010, .072, .0050)], -.066))
    return make('youngFlounder', parts, 3300, size=.145)


def wormPipefish():
    B, D, P, A = '#7A6A38', '#453B22', '#E6D9A0', '#EDA83A'; m = clay(B, .5); r = random.Random(17)
    P1 = [(-.0230, -.0530, .0290), (-.0190, -.0440, .0225), (-.0090, -.0330, .0130), (.0080, -.0270, .0078), (.0270, -.0240, .0066), (.0430, -.0140, .0064), (.0480, .0030, .0064), (.0380, .0170, .0062), (.0200, .0200, .0062)]
    P2 = [(.0240, .0199, .0062), (.0020, .0170, .0060), (-.0170, .0140, .0056), (-.0360, .0170, .0052), (-.0480, .0290, .0048), (-.0440, .0440, .0042), (-.0290, .0510, .0036), (-.0140, .0470, .0034), (-.0100, .0370, .0040), (-.0180, .0320, .0060)]
    def cc(a, b): return lambda t: mix(mix(B, D, .55 * ss(-.2, .5, math.sin((a + (b - a) * t) * 95))), '#8C8442', ss(0, .4, nz((t * (b - a) + a, 0, 0), 9, 2)))
    f1 = keep(tube('wpA', P1, [.0056, .0060, .0062, .0066, .0070, .0070, .0068, .0066, .0064], m, seg=9, per=3, col=cc(0, .5))); f2 = keep(tube('wpB', P2, [.0061, .0060, .0055, .0049, .0043, .0037, .0031, .0026, .0021, .0013], m, seg=8, per=3, col=cc(.5, 1)))
    s1, s2 = Surf(f1), Surf(f2); body = [f1]
    # head: a short snout that turns up, and pale bars under the chin
    d = V3((-.38, -.86, .16)).normalized(); h0 = V3(P1[0]) + V3((-.0010, -.0010, .0012)); hd = loft('wpH', [(.0080, 0, .0050, .0050, .0050), (.0020, 0, .0066, .0066, .0064), (-.0050, .0002, .0066, .0066, .0062), (-.0110, .0006, .0046, .0040, .0044), (-.0165, .0022, .0034, .0030, .0034), (-.0215, .0046, .0034, .0032, .0034), (-.0235, .0056, .0022, .0020, .0022)], m, seg=10, per=2, col=lambda y, a, p: mix('#D8CC90', B, ss(-.55, .0, math.sin(a)))); aim([hd], h0, d); body.append(keep(hd)); sh_ = Surf(hd)
    body.append(keep(tube('wpMo', [h0 + d * .0232 + V3((-.0024, .0010, .0052)), h0 + d * .0242 + V3((0, -.0002, .0046)), h0 + d * .0232 + V3((.0024, -.0010, .0052))], [.0006, .0009, .0006], clay('#4A2A1C'), seg=4, per=1)))
    bars = []
    for i in range(6):
        t = i * .036; c = cr([V3(p) for p in P1], t); q = cr([V3(p) for p in P1], t + .01); tg = (q - c).normalized(); sd = tg.cross(V3((0, 0, 1))).normalized(); dn = sd.cross(tg)
        dn = dn if dn.z < 0 else -dn; l = [s1.ray(c + (sd * math.sin(a) + dn * math.cos(a)) * .03, -(sd * math.sin(a) + dn * math.cos(a))) for a in (-1.35, -.7, 0, .7, 1.35)]; bars.append(keep(tube(f'wpb{i}', [p + n * .0002 for p, n in l], [.0006, .0011, .0012, .0011, .0006], clay(P, .5), seg=4, per=1, flat=.6)))
    body += bars; fl = lambda sf, n, sd, g: [N(q, r.uniform(.0007, .0013), None, 0, r.choice((P, P, '#B9AE66', D))) for q in sf.scatter(n, lambda p, k: k.z > -.1, g, sd)]
    body.append(dabs('wpF1', s1, fl(s1, 70, 1, .0040), clay(P, .5), th=.0005)); tl = [f2, dabs('wpF2', s2, fl(s2, 60, 2, .0040), clay(P, .5), th=.0005)]
    # a father: honey-coloured eggs glued along his belly
    eg = []
    for i in range(22):
        t = .33 + (i // 2) * .046; c = cr([V3(p) for p in P1], t); q = cr([V3(p) for p in P1], t + .01); sd = (q - c).normalized().cross(V3((0, 0, 1))).normalized(); a = c + sd * (.0062 if i % 2 else .0074) + V3((0, 0, -.0010 if i % 2 else -.0040)) + (q - c).normalized() * (.0022 if i % 2 else 0); eg.append(keep(ell(f'wpE{i}', a, .0024 * r.uniform(.9, 1.12), clay(r.choice((A, '#F4C25E', '#E8963A')), .8), sub=1, dents=0, lump=0)))
    top = [cr([V3(p) for p in P2], t) for t in (.02, .09, .16, .23)]; fn_ = keep(fin('wpD', [p + V3((0, 0, .0052)) for p in top], [p + V3((.002, .0015, .0135 - .002 * abs(i - 1.2))) for i, p in enumerate(top)], clay('#B9AE66', .4), lambda u, v: mix('#8C8442', P, v), rays=8, nv=2))
    parts = {'body': (None, body), 'eggs': (P1[4], eg), 'tail': (P1[-1], tl), 'finD': (tuple(top[1] + V3((0, 0, .005))), [fn_])}
    sd = d.cross(V3((0, 0, 1))).normalized(); up = sd.cross(d); E = [h0 + d * .0045 + sd * k * .0056 + up * .0030 for k in (-1, 1)]
    op, sh = eyes2('wpE', E, .0043, [sd * k * .8 + d * .55 + up * .25 for k in (-1, 1)], iris='#E9C257', lid='#6E6234', crease='#2A2616', pr=.64); eyeparts(parts, op, sh, tuple(h0))
    return make('wormPipefish', parts, 3300, size=.140, parents={'finD': 'tail'})


# ================================================================ shells
def coil(name, prof, W, turns, end, mat, colfn, rib=.0, nt=20, S=1.0, inner=.55):
    """spiral shell, apex at the origin, growing down and turning right (dextral). prof: (radius, z) from the seam above,
    round the outside, to the navel. end: angle of the mouth. colfn(turn, k, frac) with k the ridge number. Gives (piece, lip points)."""
    P = [V3((r, 0, z)) for r, z in prof]; m = len(P); th1 = turns * 2 * PI; rows, cols = [], []; t = 0; ts = []
    while t < th1: ts.append(t); t += 2 * PI / nt * (1 + inner * (1 - t / th1))
    if th1 - ts[-1] < PI / nt: ts.pop()
    ts.append(th1)
    for t in ts:
        s = W ** ((t - th1) / (2 * PI)) * S; a = end - (t - th1); row, cc = [], []; g = 1 + .008 * math.sin(t * 9)
        for k, p in enumerate(P): r = p.x * g * (1 + rib * (1 if k % 2 else -1) * (0 < k < m - 2)); row.append(V3((r * s * math.cos(a), r * s * math.sin(a), p.z * s))); cc.append(colfn(t / (2 * PI), k, t / th1))
        rows.append(row); cols.append(cc)
    o = grid(name, rows, mat, cols, closed=False, sz=S * .6, ref=(0, 0, prof[-1][1] * S * .55), dents=3, lump=.0006, dent=.0009)
    return keep(o), rows[-1]


def snail(tag, m, st, col, ctrl, y0, head, feel, eye, sole='#EBDCC0', fr=(.0024, .0012), bands=None, eyecol='#C9B48A', flecks=None):
    """soft body: foot (loft along ctrl), snout, two feelers with an eye at the root of each"""
    w = Along(ctrl, y0); ft = keep(loft(tag + 'Ft', [(y, z, w_ * .80, u, d) for y, z, w_, u, d in st], m, seg=12, per=2, e=.9, col=col))
    so = keep(loft(tag + 'So', [(st[0][0] - .0030, .0022, st[0][2] * .9, .0016, .0018)] + [(y, .0024, w_ * (1.06 + .05 * (i % 2)), .0024, .0022) for i, (y, z, w_, u, d) in enumerate(st)] + [(st[-1][0] + .0040, .0022, .0020, .0014, .0018)], m, seg=9, per=1, e=.9, col=lambda y, a, p: sole)); so2 = []
    if flecks: r_ = random.Random(tag); so2 = [dabs(tag + 'Fk', Surf(ft), [N(q, r_.uniform(.0022, .0040), .0008, r_.uniform(-.3, .3), flecks) for q in Surf(ft).scatter(26, lambda p, n: n.z > .05 and p.y < .036, .0052, 3)], clay(flecks, .5), th=.0006, one=True, seg=6)]
    deform([ft, so] + so2, w); hd, r = head; h = w(hd)
    sn = ell(tag + 'Hd', hd, (r, r * 1.15, r * .85), m, sub=3, dents=0); paint(sn, lambda p, n: col(p.y, math.atan2(n.z, n.x), p)); nose = ell(tag + 'No', (hd[0], hd[1] - r * .95, hd[2] - r * .25), (r * .62, r * .60, r * .50), m, sub=2, dents=0); paint(nose, lambda p, n: col(p.y, math.atan2(n.z, n.x), p)); deform([sn, nose], w)
    mo = keep(tube(tag + 'Mo', [w((hd[0] + x, hd[1] - r * 1.50 + abs(x) * .3, hd[2] - r * .32 - .0010 * (1 - (x / (r * .4)) ** 2))) for x in (-r * .4, 0, r * .4)], [.0006, .0010, .0006], clay('#5A3A2C'), seg=5, per=2)); parts = {'foot': (h * .5, [ft, so, tri(sn, 110), nose, mo] + so2)}; F = []; E = []; L = []
    for s, q in zip((-1, 1), feel):
        q = [w(V3(hd) + V3(p)) for p in q]; F.append(keep(tube(f'{tag}Fe{s}', q, [fr[0], fr[0] * .9, fr[0] * .7, fr[1]], m, seg=5, per=2, stripes=bands) if bands else keep(tube(f'{tag}Fe{s}', q, [fr[0], fr[0] * .9, fr[0] * .7, fr[1]], m, seg=6, per=2)))); e = q[0].lerp(q[1], .22) + V3((s * fr[0] * .7, -eye * .25, eye * .55)); E.append(e); L.append(V3((s * .45, -.85, .35)))
    parts['feel'] = (h, F); op, sh = eyes2(tag + 'E', E, eye, L, lid=eyecol); eyeparts(parts, op, sh, h); return parts


def lipring(name, row, end, mat, r, dark='#6B4A38'):
    """thick lip round the mouth of a shell, and the shade inside"""
    c = sum(row, V3()) / len(row); q = row[::max(1, len(row) // 7)] + [row[-1]]; t = V3((math.sin(end), -math.cos(end), 0)); R = [p.lerp(c, .04) - t * r * .6 for p in row]
    return [keep(tube(name, q, [r * .6] + [r] * (len(q) - 2) + [r * .6], mat, seg=6, per=2)), keep(mesh(name + 'In', R + [c - t * r * .6], [(i, (i + 1) % len(R), len(R)) for i in range(len(R))], clay(dark, .2), ref=c - t * .02, lump=0, dents=0))]


def apex(S, W, turns, z, h=.8):
    r = S * W ** -turns; return (0, 0, -r * z), (r, r, r * h)


def seatshell(out, rot, front, z, x=0):
    """turn a finished shell and rest it on the foot: front is where its leading edge comes to, z its lowest point"""
    M = Euler(rot).to_matrix().to_4x4(); P = [M @ v.co for v in out[0].data.vertices]; M = Matrix.Translation((x - (min(p.x for p in P) + max(p.x for p in P)) / 2, front - min(p.y for p in P), z - min(p.z for p in P))) @ M
    for o in out: o.data.transform(M)
    return M


def roughPeriwinkle():
    A, D, P, C = '#E2AC46', '#7A4A2A', '#F2D48A', '#D8C6A4'; m = clay(A, .35); r = random.Random(31)
    pr = [(.50, -.66), (.62, -.655), (.74, -.70), (.845, -.785), (.925, -.89), (.975, -1.01), (.99, -1.14), (.965, -1.27), (.90, -1.39), (.79, -1.49), (.64, -1.56), (.46, -1.59), (.28, -1.55), (.10, -1.44)]
    def col(t, k, f):
        if f < .22: return mix('#C98F4A', A, f * 4)
        c = P if k % 2 else mix(A, D, .55); d = nz((t * 9.5 + (k // 2) * .35, k * .9, 0), 1.0, 4); return mix(c, D, (.95 if k % 2 else .35) * ss(.04, .16, d))       # broken dashes along the ridges
    sh, row = coil('rpS', pr, 1.95, 3.6, 1.15, m, col, rib=.028, nt=21, S=.0480); out = [sh] + lipring('rpL', row, 1.15, clay('#EBC57C', .4), .0032)
    out.append(keep(ell('rpAp', *apex(.0480, 1.95, 3.6, .90, .85), clay('#C98F4A', .35), sub=2, dents=0)))
    seatshell(out, (-.34, .26, 0), -.0430, .0020, -.0010)
    st = [(-.0560, .0030, .0070, .0030, .0030), (-.0500, .0045, .0180, .0055, .0045), (-.0360, .0060, .0250, .0110, .0060), (-.0120, .0070, .0290, .0190, .0070), (.0140, .0060, .0260, .0180, .0060), (.0360, .0040, .0170, .0070, .0040), (.0500, .0024, .0060, .0024, .0024)]
    col2 = lambda y, a, p: mix(mix('#EBDCB8', C, ss(-.6, .1, math.sin(a))), '#8C7356', ss(.05, .35, nz(p, 170, 3)) * ss(-.1, .4, math.sin(a)) * .8)
    parts = snail('rp', clay(C, .55), st, col2, [(-.010, -.056, 0), (-.004, -.030, 0), (0, -.006, 0), (0, .020, 0), (.006, .052, 0)], -.056, ((0, -.0500, .0150), .0098), ([(-.0050, -.0030, .0030), (-.0120, -.0090, .0085), (-.0185, -.0150, .0085), (-.0240, -.0200, .0040)], [(.0050, -.0030, .0030), (.0095, -.0095, .0110), (.0140, -.0150, .0180), (.0215, -.0190, .0205)]), .0036, bands=[(0, C), (.30, '#7A5E44'), (.40, C), (.55, '#7A5E44'), (.65, C), (.80, '#7A5E44'), (.88, C)], sole='#F0E3C4', flecks='#7A5E44')
    return make('roughPeriwinkle', {'shell': ((0, .006, .016), out), **parts}, 3000, size=.128, parents={'feel': 'foot', 'eyes_open': 'foot', 'eyes_shut': 'foot'})


def flatTopshell():
    G, R, P, F = '#CBCB9C', '#8C3B4A', '#F1E9D0', '#A9AE7E'; m = clay(G, .5)
    pr = [(.52, -.560), (.66, -.620), (.80, -.710), (.92, -.820), (1.00, -.945), (.99, -1.045), (.90, -1.120), (.62, -1.155), (.26, -1.060)]
    ed = []
    def col(t, k, f):
        if f < .16: return '#F4F1E6'                                          # the tip wears down to silver
        x = (t * 9.0 + k * .20 + .16 * math.sin(k * 1.3 + t * 5)) % 1; b = R if x < .52 else (G if k % 2 else '#D8D2A8'); return mix(b, '#F4F1E6', ss(.30, .16, f)) if k < 7 else mix(b, P, .45)
    sh, row = coil('ftS', pr, 1.80, 3.3, .95, m, col, rib=.004, nt=38, S=.0520, inner=.8); out = [sh] + lipring('ftL', row, .95, clay('#E9E6D2', .7), .0026); out.append(keep(ell('ftAp', *apex(.0520, 1.80, 3.3, .72, .50), clay('#F7F4EC', .75), sub=2, dents=0)))
    seatshell(out, (-.20, .15, 0), -.0430, .0045, 0)
    st = [(-.0560, .0030, .0060, .0030, .0030), (-.0490, .0045, .0150, .0055, .0045), (-.0320, .0060, .0230, .0120, .0060), (-.0080, .0070, .0290, .0200, .0070), (.0180, .0060, .0270, .0190, .0060), (.0420, .0040, .0120, .0060, .0040), (.0560, .0024, .0030, .0020, .0024)]
    col2 = lambda y, a, p: mix(mix('#E9E3BE', F, ss(-.6, .1, math.sin(a))), '#5E6844', ss(.0, .25, math.sin(p.y * 900 + 3 * nz(p, 90))) * ss(-.2, .3, math.sin(a)) * .55)
    parts = snail('ft', clay(F, .55), st, col2, [(.012, -.060, 0), (.006, -.034, 0), (0, -.008, 0), (0, .020, 0), (-.008, .056, 0)], -.056, ((0, -.0480, .0150), .0090), ([(-.0050, -.0030, .0030), (-.0130, -.0090, .0115), (-.0190, -.0150, .0190), (-.0280, -.0190, .0230)], [(.0050, -.0030, .0030), (.0125, -.0085, .0080), (.0210, -.0130, .0080), (.0290, -.0170, .0030)]), .0038, bands=[(0, F), (.25, '#5E6844'), (.33, F), (.50, '#5E6844'), (.58, F), (.75, '#5E6844'), (.83, F)], eyecol='#8F9464', sole='#D3D3A2', flecks='#5E6844')
    sk = []
    for s in (-1, 1):                                                            # little side feelers, a topshell thing
        for i, y in enumerate((-.0180, .0060, .0290)): x = (.0260, .0300, .0230)[i]; sk.append(keep(tube(f'ftK{s}{i}', [(s * x * .85, y, .0085), (s * (x + .0110), y + .002, .0110 + i * .001), (s * (x + .0230), y + .0065, .0060)], [.0017, .0015, .0010], clay('#C5C795', .5), seg=5, per=1)))
    parts['foot'][1].extend(sk)
    return make('flatTopshell', {'shell': ((0, .006, .016), out), **parts}, 3200, size=.140, parents={'feel': 'foot', 'eyes_open': 'foot', 'eyes_shut': 'foot'})


def dogWhelk():
    C, B, D, F = '#F3E7CC', '#A65A34', '#7A3E26', '#F1E4CE'; m = clay(C, .4)
    pr = [(.58, -.86), (.70, -.865), (.83, -.925), (.93, -1.03), (.99, -1.15), (1.0, -1.28), (.97, -1.43), (.90, -1.60), (.79, -1.79), (.65, -1.99), (.50, -2.20), (.37, -2.42), (.26, -2.62), (.14, -2.70)]
    def col(t, k, f):
        if f < .14: return '#D9A878'
        on = k in (2, 3, 6, 7, 8, 11) if f > .66 else k in (3, 4); c = mix(B, D, .35 + .5 * nz((t * 5, k, 0), 1.0, 2)) if on else C; return mix(c, '#D9C39A', .35 if k % 2 == 0 and not on else 0)
    sh, row = coil('dwS', pr, 1.56, 4.6, .80, m, col, rib=.018, nt=19, S=.0390, inner=.6); lip = lipring('dwL', row, .80, clay('#FBF3DF', .6), .0042); out = [sh] + lip
    out.append(keep(ell('dwAp', *apex(.0390, 1.56, 4.6, 1.0), clay('#D9A878', .4), sub=2, dents=0))); te = []
    for i in range(3, 10): p, q = row[i], row[i + 1]; c = V3((sum(v.x for v in row) / len(row), sum(v.y for v in row) / len(row), p.z)); mid = p.lerp(q, .5); te.append((mid, mid + (c - mid).normalized() * .0070, .0022, '#FBF3DF'))
    out.append(cones('dwTe', te, clay('#FBF3DF', .6), sides=5))
    M = seatshell(out, (-1.20, .12, .10), -.0420, .0070, .0010); si0 = M @ row[-2]
    st = [(-.0580, .0030, .0070, .0030, .0030), (-.0520, .0045, .0160, .0050, .0045), (-.0360, .0060, .0200, .0090, .0060), (-.0120, .0070, .0215, .0150, .0070), (.0120, .0060, .0190, .0140, .0060), (.0330, .0040, .0115, .0055, .0040), (.0460, .0024, .0030, .0020, .0024)]
    col2 = lambda y, a, p: mix('#FAF1DE', mix(F, '#D9BE98', ss(.0, .35, nz(p, 150, 3))), ss(-.6, .1, math.sin(a)))
    parts = snail('dw', clay(F, .55), st, col2, [(-.014, -.058, 0), (-.007, -.034, 0), (0, -.008, 0), (0, .020, 0), (.004, .054, 0)], -.056, ((0, -.0500, .0120), .0082), ([(-.0045, -.0040, .0030), (-.0110, -.0110, .0065), (-.0170, -.0180, .0060), (-.0215, -.0240, .0020)], [(.0045, -.0040, .0030), (.0090, -.0120, .0085), (.0120, -.0190, .0140), (.0180, -.0240, .0165)]), .0036, eyecol='#D9BE98', sole='#FBF4E4')
    # breathing tube held up like a periscope
    si = [keep(tube('dwSi', [si0 + V3((0, .0120, .0010)), si0 + V3((-.0005, -.0040, .0015)), si0 + V3((-.0030, -.0170, .0110)), si0 + V3((-.0055, -.0215, .0230))], [.0052, .0054, .0048, .0044], clay(F, .55), seg=8, per=2, col=lambda t: mix(F, '#D99C74', ss(.75, 1, t)))), keep(ell('dwSh', si0 + V3((-.0058, -.0220, .0268)), (.0030, .0030, .0012), clay('#7A3E26', .2), sub=1, dents=0))]
    return make('dogWhelk', {'shell': ((0, .010, .016), out), **parts, 'siphon': (tuple(si0), si)}, 3000, size=.140, parents={'feel': 'foot', 'eyes_open': 'foot', 'eyes_shut': 'foot', 'siphon': 'shell'})


# ================================================================ two-part shells
def commonCockle():
    C, T_, R, P, O = '#F1E2BE', '#D6A867', '#A8623A', '#F7EDD2', '#EC7A48'; m = clay(C, .4); U = V3((0, .0040, .0715)); N_ = 26; r = random.Random(41)
    G = [0, .12, .28, .46, .63, .78, .91, 1.0]; ringc = [R, '#B9794A', T_, C, '#BF7E48', C, '#C98A50', P]
    def valve(s):
        rows, cols = [[] for _ in G], [[] for _ in G]
        for i in range(2 * N_ + 1):
            a = -PI + 2 * PI * i / (2 * N_); rd = i % 2 == 1; ry = .0440 if a > 0 else .0410; O_ = V3((0, .0010 + ry * math.copysign(abs(math.sin(a)) ** .92, math.sin(a)), .0390 - .0385 * math.cos(a)))
            for j, g in enumerate(G):
                gg = g * (1 + (.012 if rd else -.012) * ss(.3, 1, g)); p = U + (O_ - U) * gg; x = .0320 * (1 - g ** 2.3) ** .60 * (.60 + .40 * ss(0, .45, g) * (.5 + .5 * math.cos(a))) * (1.045 if rd else .955) + .0006
                rows[j].append(V3((s * x, p.y, p.z))); c = mix(ringc[j], C, .25 + .3 * nz((i * .4, j, 0), .9, 3)); cols[j].append(mix(c, '#FBF4E0', .28) if rd else mix(c, R, .42))
        o = grid(f'ccV{s}', rows, m, cols, closed=False, sz=.03, ref=(0, 0, .04), lump=.0006, dents=3, dent=.0010); return keep(o)
    vl, vr = valve(-1), valve(1); hinge = Matrix.Translation(U)
    for o, s in ((vl, -1), (vr, 1)): o.data.transform(hinge @ Matrix.Rotation(-s * .085, 4, 'Y') @ hinge.inverted())
    man = ell('ccMa', (0, .0010, .0410), (.0085, .0385, .0350), clay('#F0C9A4', .6), sub=3, dents=0); body = [tri(man, 170), keep(ell('ccHi', (0, .0150, .0755), (.0032, .0105, .0036), clay('#5A3520', .5), sub=2, dents=0))]
    fr = []
    for i in range(18): a = -1.15 + i * .135; p = V3((0, .0010 + .0415 * math.sin(a), .0400 - .0370 * math.cos(a))); q = (p - V3((0, 0, .04))).normalized(); s = 1 if i % 2 else -1; fr.append((p + V3((s * .0040, 0, 0)), p + q * .0052 + V3((s * .0052, 0, 0)), .0013, '#FBE3C4'))
    body.append(cones('ccFr', fr, clay('#FBE3C4', .5)))
    foot = [keep(tube('ccFo', [(0, -.0220, .0250), (.0004, -.0400, .0300), (.0015, -.0530, .0240), (.0030, -.0585, .0120), (.0030, -.0660, .0058), (.0005, -.0770, .0046), (-.0030, -.0860, .0068)], [.0088, .0100, .0098, .0086, .0074, .0062, .0030], clay(O, .7), seg=10, per=3, flat=.86, col=lambda t: mix('#F6A777', O, ss(.15, .6, t))))]
    si = []
    for k, (y, z, rr) in enumerate(((.0395, .0560, .0062), (.0425, .0420, .0068))):
        d = V3((0, .9, .42 - k * .35)).normalized(); b = V3((0, y, z)); si.append(keep(tube(f'ccSi{k}', [b - d * .010, b, b + d * .0085], [rr * .9, rr, rr * .92], clay('#F3D9B4', .55), seg=9, per=2, stripes=[(0, '#F3D9B4'), (.62, '#B9794A'), (.74, '#F3D9B4')]))); t = b + d * .0112; si.append(keep(ell(f'ccSo{k}', t + d * .0012, (rr * .48, rr * .30, rr * .48), clay('#6B3A2A', .3), sub=1, dents=0, rot=(math.atan2(d.z, d.y), 0, 0)))); u = V3((1, 0, 0)); v = d.cross(u)
        si.append(cones(f'ccSf{k}', [(t + (u * math.cos(a) + v * math.sin(a)) * rr * .72, t + (u * math.cos(a) + v * math.sin(a)) * rr * 1.35 + d * .0042, .0011, '#FBF0D8') for a in [j * PI / 5 for j in range(10)]], clay('#FBF0D8', .5)))
    parts = {'body': (None, body), 'valveL': (tuple(U), [vl]), 'valveR': (tuple(U), [vr]), 'foot': ((0, -.0240, .0200), foot), 'siphon': ((0, .0340, .0500), si)}
    M = Matrix.Translation((0, 0, .036)) @ Euler((-.10, .72, .0)).to_matrix().to_4x4() @ Matrix.Translation((0, 0, -.036))
    for k, (p_, ob) in parts.items():
        if k != 'foot':
            for o in ob: o.data.transform(M)
            parts[k] = (M @ V3(p_) if p_ else None, ob)
    return make('commonCockle', parts, 3400, size=.140)


def razorClam():
    C, T_, R, V_, Y = '#F1E4BE', '#D3A463', '#A2583E', '#8A5168', '#77713A'; m = clay(C, .62); L = .118; H = .0125
    seq = [(0, '#DDB98E'), (.13, '#E8D3A2'), (.29, '#DDBF8E'), (.33, '#EAD6A4'), (.47, '#DFC48C'), (.60, '#A9694E'), (.64, '#EAD6A4'), (.76, '#D0A864'), (.85, '#9C8440'), (.94, Y), (1.01, Y)]
    us = sorted({0, 1.0} | {round(q + e, 4) for q, _ in seq[1:-1] for e in (-.006, .006)} | {i / 12 for i in range(13)}); vs = sorted({0, .06, .97, 1.0} | {round((q + e) / 1.02, 4) for q, _ in seq[1:-1] for e in (-.006, .006)} | {.2, .4, .5, .72})
    def dc(d):
        for (a, c), (b, _) in zip(seq, seq[1:]):
            if a <= d < b: return c
        return Y
    def valve(s, VS, U_):
        rows, cols = [], []
        for u in U_:
            row, cc = [], []; e = .90 + .10 * ss(0, .06, u) * ss(1, .94, u)
            for v in VS:
                a = PI * v; h = -H * math.cos(a) * e; x = .0088 * max(0, math.sin(a)) ** .75 * e + .0004; d = max(u, v * 1.02) if v < .97 else .95; x *= 1 + .02 * math.sin(d * 70)
                y = -L / 2 + L * u; row.append(V3((h + .0085 * (1 - (2 * u - 1) ** 2), y, s * x))); cc.append(dc(d))
            rows.append(row); cols.append(cc)
        return keep(grid(f'rzV{s}', rows, m, cols, closed=False, sz=.012, ref=(.0045, 0, -s * .02), lump=.0004, dents=3, dent=.0007, dr=.012))
    top, bot = valve(1, vs, us), valve(-1, [0, .25, .5, .75, 1], [i / 10 for i in range(11)]); hg = V3((-H + .004, 0, 0)); M = Matrix.Translation(hg) @ Matrix.Rotation(-.10, 4, 'Y') @ Matrix.Translation(-hg); top.data.transform(M)
    pl = ell('rzP', (.0035, 0, 0), (H * .90, L * .492, .0072), clay('#F2D3AE', .6), sub=3, dents=0)
    for v in pl.data.vertices: v.co.x += .0070 * (1 - (2 * v.co.y / L) ** 2) - .0050; v.co.y = math.copysign(min(abs(v.co.y) * 1.25, L * .488), v.co.y)
    body = [tri(pl, 130), keep(tube('rzHi', [(-H + .0035, -L * .40, .0004), (-H + .0065, -L * .28, .0004), (-H + .0082, -L * .14, .0004)], [.0011, .0018, .0010], clay('#4A2E20', .5), seg=5, per=2))]
    f = [keep(tube('rzF', [(.0010, -L * .44, 0), (.0006, -L * .53, .0010), (.0030, -L * .63, .0035), (.0075, -L * .715, .0110), (.0070, -L * .755, .0220), (.0005, -L * .745, .0300)], [.0074, .0080, .0090, .0098, .0078, .0030], clay('#F0A98A', .7), seg=10, per=3, flat=.78, col=lambda t: mix('#F8D9BC', '#EE8E72', ss(.10, .75, t))))]
    si = []
    for k, x in enumerate((-.0036, .0046)):
        rr = .0050; b = V3((x, L * .48, .0002)); d = V3((-.10 + k * .2, 1, .22)).normalized(); si.append(keep(tube(f'rzS{k}', [b - d * .008, b + d * .004, b + d * (.0115 - k * .002)], [rr, rr, rr * .9], clay('#F4E3C6', .6), seg=9, per=2, stripes=[(0, '#F4E3C6'), (.45, '#9C6A4C'), (.53, '#F4E3C6'), (.72, '#9C6A4C'), (.80, '#F4E3C6')]))); t = b + d * (.0140 - k * .002); si.append(keep(ell(f'rzO{k}', t + d * .0006, (rr * .5, rr * .3, rr * .5), clay('#5E3226', .3), sub=1, dents=0))); u = d.cross(V3((0, 0, 1))).normalized(); v = u.cross(d)
        si.append(cones(f'rzC{k}', [(t + (u * math.cos(a) + v * math.sin(a)) * rr * .7, t + (u * math.cos(a) + v * math.sin(a)) * rr * 1.2 + d * .0040, .0010, '#FBF0D8') for a in [j * PI / 4 for j in range(8)]], clay('#FBF0D8', .5)))
    parts = {'body': (None, body), 'valveL': (tuple(hg), [bot]), 'valveR': (tuple(hg), [top]), 'foot': ((0, -L * .44, 0), f), 'siphon': ((0, L * .46, 0), si)}
    M = Euler((.045, .34, .42)).to_matrix().to_4x4()
    for k, (p_, ob) in parts.items():
        for o in ob: o.data.transform(M)
        parts[k] = (M @ V3(p_) if p_ else None, ob)
    return make('razorClam', parts, 3000, size=.150)


def acornBarnacle():
    W, S_, D, F, K_ = '#F6F0E0', '#CDBFA6', '#8F806C', '#C98A66', '#5E3A34'; r = random.Random(51); rk = clay('#6B7079', .2)
    rock = ell('abR', (0, 0, .0180), (.0600, .0520, .0200), rk, sub=4, power=.86, dents=9, dent=.0040, dr=.022, lump=.0036, freq=30); rp = [(V3((.034, -.028, .03)), .015), (V3((-.044, .012, .028)), .017), (V3((.018, .040, .03)), .013), (V3((-.020, -.044, .02)), .012)]
    def rc(p, n):
        c = mix('#6B7079', '#4C525C', ss(.0, .4, nz(p, 45, 2))); c = mix(c, '#8E8B82', ss(.1, .45, nz(p, 80, 6)) * .6)
        for q, w_ in rp: c = mix(c, '#D98A9C', ss(1.1, .75, (p - q).length / w_ + .35 * nz(p, 110, 3)))
        return c
    paint(rock, rc); tri(rock, 530); sf = Surf(rock); body = [rock]
    def barn(tag, c, up, R, H, hero=False, yaw=0.0):
        n = 30 if hero else 12; pl = 6; rows, cols = [], []; q = V3((0, 0, 1)).rotation_difference(V3(up)); ph = r.random(); tall = [r.uniform(.90, 1.08) for _ in range(pl)]; lv = ((1.0, -.12), (.90, .20), (.74, .58), (.60, 1.0), (.51, .97), (.42, .60)) if hero else ((1.0, -.12), (.84, .42), (.62, 1.0), (.50, .97), (.40, .62))
        for li, (rr, h) in enumerate(lv):
            row, cc = [], []; out = li < len(lv) - 2
            for j in range(n):
                a = 2 * PI * j / n; f = (j / n * pl) % 1; k = int(j / n * pl) % pl; seam = j % (n // pl) == 0; ridge = (j % 2) * (1 if hero else 0); w_ = 1 - (.13 if seam else 0) * (.5 + .5 * h) + (.045 * (1 - h) * ridge if out else 0); tl = tall[k] if not seam else .74; z = H * h * (tl if h > .4 else 1); ex = 1 - .22 * h * (1 if hero else .5)
                x, y = R * rr * w_ * math.cos(a + yaw) * ex, R * rr * w_ * math.sin(a + yaw); row.append(V3(c) + q @ V3((x, y, z))); cc.append(D if li == len(lv) - 1 else mix(S_, D, .85) if seam and out else mix(mix(S_, W, ss(-.1, .7, h)), S_, .0 if ridge or not hero else .45))
            rows.append(row); cols.append(cc)
        o = keep(grid(tag, rows, clay(W, .3), cols, cap=(False, not hero), sz=R * .4, lump=R * .025, dents=0)); return o, q
    hc = V3((0, .0020, .0345)); hero, q = barn('abH', hc, (0, -.10, 1), .0345, .0300, True); body.append(hero)
    # lids, parted like a beak
    lids = []
    for s in (-1, 1):
        for e, l in ((-1, .0110), (1, .0085)): b = hc + V3((s * .0075, e * .0055, .0205)); lids.append(tri(ell(f'abL{s}{e}', b, (.0030, l * .72, .0085), clay('#E6D9BE', .4), rot=(e * -.42, s * .42, 0), sub=3, dents=0), 60))
    body += lids + [keep(ell('abIn', hc + V3((0, 0, .0150)), (.0140, .0155, .0030), clay(K_, .3), sub=1, dents=0))]
    small = [((-.0350, -.0120), .0135, .0140), ((-.0290, .0220), .0120, .0150), ((.0340, .0100), .0140, .0150), ((.0290, -.0230), .0105, .0110), ((-.0120, -.0360), .0110, .0105), ((.0120, .0400), .0095, .0100), ((.0480, -.0070), .0085, .0085), ((-.0100, .0400), .0075, .0080)]
    for i, ((x, y), R, H) in enumerate(small):
        l, n_ = sf.ray((x, y, .3), (0, 0, -1)); n_ = (n_ + V3((0, 0, .5))).normalized(); o, qq = barn(f'abS{i}', l, n_, R, H, yaw=r.random() * 3); body.append(o); t = l + n_ * H * .66
        for s in (-1, 1): body.append(keep(ell(f'abs{i}{s}', t + qq @ V3((s * R * .15, 0, R * .10)), (R * .17, R * .34, R * .22), clay('#D9C9AA', .4), rot=(0, s * .5, 0), sub=1, dents=0)))
    # the feet: a feathery hand that combs the water
    ft = []; ba = []
    for i in range(11):
        k = (i - 5) / 5; L = .058 - .020 * abs(k) ** 1.5 + r.uniform(-.0015, .0015); b = hc + V3((k * .0065, .0030 - .004 * k * k, .0200)); an = k * .95; o = V3((math.sin(an), 0, math.cos(an)))
        qv = [b, b + o * L * .42 + V3((0, .0045, 0)), b + o * L * .80 + V3((0, .0010, 0)), b + o * L * 1.0 + V3((-k * .003, -.0110, -.001)), b + o * L * .96 + V3((-k * .007, -.0215, -.005))]
        ft.append(keep(tube(f'abF{i}', qv, [.0024, .0022, .0019, .0015, .0009], clay(F, .5), seg=4, per=2, col=lambda t: mix(mix('#EDC6A2', F, ss(0, .5, t)), K_, ss(.62, 1, t) * .75))))
        for j in range(7):
            t = .30 + j * .105; p = cr([V3(v) for v in qv], t); sd = o.cross(V3((0, 1, 0)))
            for s in (-1, 1): ba.append((p, p + sd * s * (.0066 - .0030 * t) + V3((0, -.0034, 0)) + o * .0030, .0013, '#F4D9B8'))
    ft.append(cones('abFb', ba, clay('#F4D9B8', .4), sides=3, low=True)); return make('acornBarnacle', {'body': (None, body), 'feet': (tuple(hc + V3((0, 0, .019))), ft)}, 3500, size=.135)


# ================================================================ stars
def rotz(objs, a):
    for o in objs: o.data.transform(Matrix.Rotation(a, 4, 'Z'))
    return objs


def cushionStar():
    G, O, Y, P = '#7F8A47', '#E57C3C', '#F6C46C', '#F3D9B0'; m = clay(G, .3); r = random.Random(61); parts = {}; A = 2 * PI / 5
    def Rr(t, k): c = abs(t) / (A / 2); return (.0670 * k) * (1 - .345 * c ** 1.15)
    zf = lambda s: .0270 * (1 - s ** 1.9) ** .72
    lifts = [.0, .024, .0, .006, .010]; ks = [1.0, .97, 1.03, .96, 1.0]; dirs = [0, 1, 2, 3, 4]
    def place_(p, i):                                                            # curl the tip of an arm up
        d = p.y; k = max(0, (d - .030) / .036); return V3((p.x, p.y - lifts[i] * .35 * k ** 2, p.z + lifts[i] * k ** 1.7 + .0012 * math.sin(p.x * 160 + i)))
    ca = lambda s, c, p: mix(mix(G, '#5E6B38', ss(0, .35, nz(p, 95, 3)) * .8), O, ss(.45, .95, s) * ss(1.1, .3, c) * .95)
    for i in range(5):
        rows, cols = [], []; nt = 8
        for s, top in ((.16, 1), (.34, 1), (.52, 1), (.68, 1), (.82, 1), (.92, 1), (.985, 1), (1.0, 0), (.95, -1), (.45, -1)):
            row, cc = [], []
            for j in range(nt + 1):
                t = (-.52 + 1.04 * j / nt) * A; R = Rr(t, 1 + (ks[i] - 1) * math.cos(t * 5 / 2 * .98)) * s; c = abs(t) / (A / 2); z = .0035 + zf(s) if top == 1 else .0030 if top == 0 else .0004; p = V3((R * math.sin(t), R * math.cos(t), z)); row.append(place_(p, i)); cc.append(ca(s, c, p) if top == 1 else mix(P, O, .25 if top == 0 else 0))
            rows.append(row); cols.append(cc)
        arm = keep(grid(f'csA{i}', rows, m, cols, closed=False, sz=.02, ref=(0, .03, .002), lump=.0007, dents=2, dent=.0010)); sf = Surf(arm); L = [arm]
        # orange tufts in rows that run to the middle
        tf = []
        for a_, n_ in ((0, 9), (.20, 8), (-.20, 8), (.42, 7), (-.42, 7), (.66, 6), (-.66, 6), (.90, 4), (-.90, 4)):   # rows fan out evenly from the middle
            for j in range(n_):
                s = .27 + .67 * (j + .5 * (abs(a_) in (.20, .66))) / max(1, n_ - .5) * (1 if n_ > 4 else .9); t = a_ * A * .5 * (.55 + .45 * (1 - s)) ** .5; p = V3((Rr(t, 1) * s * math.sin(t), Rr(t, 1) * s * math.cos(t), 0))
                if s > .95: continue
                p = place_(p, i); l, n = sf.near((p.x, p.y, .0035 + zf(s) + p.z)); big = 1.0 - .30 * s; tf.append((l - n * .0006, l + n * (.0036 * big) + V3((r.uniform(-.0006, .0006), r.uniform(-.0006, .0006), 0)), .0024 * big * r.uniform(.9, 1.15), Y if (j % 3 == 0) else mix(O, Y, .35)))
        L.append(cones(f'csT{i}', tf, clay(O, .35), sides=5, low=True))
        tip = place_(V3((0, .0655 * ks[i], .0075)), i); L.append(keep(ell(f'csE{i}', tip, .0017, clay('#C22F2A', .9), sub=1, dents=0)))
        if lifts[i] > .02: L.append(cones(f'csF{i}', [(place_(V3((x, .0540 - q * .0052, .0004)), i), place_(V3((x * 1.5, .0550 - q * .0052, -.0060)), i), .0013, '#FBEBD0') for q in range(4) for x in (-.0032, .0032)], clay('#FBEBD0', .6), sides=5, blunt=.95, at=.8))
        rotz(L, PI + i * A + r.uniform(-.03, .03)); d = Matrix.Rotation(PI + i * A, 3, 'Z') @ V3((0, .014, .006)); parts[f'arm{i + 1}'] = (tuple(d), L)
    cap = ell('csC', (0, 0, .0225), (.0165, .0165, .0098), m, sub=3, dents=1); paint(cap, lambda p, n: mix(G, '#5E6B38', ss(0, .35, nz(p, 95, 3)) * .8)); sf = Surf(cap); body = [tri(cap, 120), cones('csCt', [(l - n * .0006, l + n * .0032, .0021 * r.uniform(.85, 1.1), Y if r.random() < .4 else mix(O, Y, .35)) for l, n in sf.scatter(30, lambda p, n: n.z > .45, .0042, 3)], clay(O, .35), sides=5, low=True)]
    l, n = sf.ray((.0055, .0045, .3), (0, 0, -1)); body.append(keep(ell('csM', l + n * .0006, (.0026, .0026, .0014), clay('#FBF0D8', .6), sub=1, dents=0)))
    body.append(keep(ell('csB', (0, 0, .0060), (.0300, .0300, .0052), clay(P, .3), sub=2, dents=0)))
    return make('cushionStar', {'body': (None, body), **parts}, 3400, size=.135)


def commonStarfish():
    O, D, Y, W = '#EC7F2E', '#C4501F', '#F6A84A', '#FBEBD2'; m = clay(O, .35); r = random.Random(71); parts = {}
    #       length, sideways bend, lift of the tip, lift of the middle
    arms = [(.0730, .010, .000, .004), (.0700, -.012, .030, .001), (.0760, .012, .000, .006), (.0480, -.004, .000, .003), (.0740, -.010, .006, .007)]
    for i, (L_, bend, tip, mid) in enumerate(arms):
        k = L_ / .072; st = [(.0040, .0080, .0150, .0100, .0060), (.0140, .0080, .0160, .0100, .0065), (.0270 * k, .0074, .0148, .0092, .0062), (.0430 * k, .0064, .0112, .0072, .0052), (.0580 * k, .0052, .0074, .0052, .0040), (.0680 * k, .0044, .0046, .0036, .0032), (.0720 * k, .0040, .0022, .0020, .0020)]
        def col(y, a, p):
            z = math.sin(a); c = mix('#F7C98E', O, ss(-.5, -.05, z)); c = mix(c, D, ss(.0, .38, nz(p, 95, 3 + i)) * ss(-.1, .4, z) * .8); return mix(c, Y, ss(.045, .072, y / k) * .6)
        a = keep(loft(f'coA{i}', st, m, seg=10, per=2, e=.94, col=col)); sf = Surf(a); L = [a]; mi = []; m2 = []
        for j in range(int(11 * k)): y = .0110 + j * .0056; l, n = sf.ray((r.uniform(-.0012, .0012), y, .3), (0, 0, -1)); s = 1 - .5 * y / (.072 * k); mi.append((l - n * .0006, l + n * .0044 * s + V3((r.uniform(-.0007, .0007), 0, 0)), .0021 * s, W))
        for l, n in sf.scatter(int(32 * k), lambda p, n: n.z > .02 and abs(p.x) > .0032 and p.y > .012, .0042, 9 + i): s = 1 - .45 * l.y / .072; m2.append((l - n * .0005, l + n * .0032 * s, .0019 * s, '#F9DDB4'))
        L.append(cones(f'coS{i}', mi, clay(W, .4), sides=5, blunt=.72, at=.60)); L.append(cones(f'coZ{i}', m2, clay(W, .4), sides=5, low=True))
        if tip > .02: L.append(cones(f'coF{i}', [(V3((x * (1 - j * .05), .0660 * k - j * .0042, .0016)), V3((x * 1.7, .0670 * k - j * .0042 + r.uniform(-.001, .001), -.0072)), .0013, '#FCE7BF') for j in range(7) for x in (-.0022, .0022)], clay('#FCE7BF', .6), sides=3, blunt=.9, at=.8))
        L.append(keep(ell(f'coE{i}', (0, .0722 * k, .0050), .0016, clay('#B3262A', .9), sub=1, dents=0)))
        w = Along([(0, .0, 0), (bend * .10, .020, mid * .8), (bend * .55, .042 * k, mid), (bend * 1.2, .060 * k, tip * .45), (bend * 1.7, .071 * k, tip)], 0); deform(L, w); an = PI + i * 2 * PI / 5 + (.05, -.06, .04, .10, -.04)[i]; rotz(L, an); d = Matrix.Rotation(an, 3, 'Z') @ V3((0, .0150, .0080)); parts[f'arm{i + 1}'] = (tuple(d), L)
    disc = ell('coD', (0, 0, .0110), (.0200, .0200, .0110), m, sub=3, dents=2); paint(disc, lambda p, n: mix(mix('#F7C98E', O, ss(-.5, 0, n.z)), D, ss(.0, .38, nz(p, 95, 3)) * .7)); sf = Surf(disc); body = [tri(disc, 150), cones('coDs', [(l - n * .0005, l + n * .0036, .0020, W) for l, n in sf.scatter(16, lambda p, n: n.z > .5, .0060, 2)], clay(W, .4), sides=5, blunt=.72, at=.60)]
    l, n = sf.ray((-.0065, .0050, .3), (0, 0, -1)); body.append(keep(ell('coM', l + n * .0010, (.0036, .0036, .0020), clay('#FFF3DC', .7), sub=2, dents=0)))
    return make('commonStarfish', {'body': (None, body), **parts}, 3500, size=.150)


def brittleStar():
    V_, C, R, Y = '#7E4F9E', '#F6E4CC', '#E0568A', '#F2B04E'; r = random.Random(81); parts = {}; A = 2 * PI / 5
    shapes = [[(0, .012, .0075), (.004, .026, .0075), (.012, .038, .0060), (.010, .052, .0050), (.000, .062, .0046), (-.004, .072, .0050), (.004, .080, .0060)],
              [(0, .012, .0080), (-.004, .024, .0130), (-.010, .034, .0230), (-.008, .044, .0340), (.002, .050, .0430), (.012, .048, .0500), (.016, .040, .0530)],
              [(0, .012, .0075), (-.005, .026, .0075), (-.012, .038, .0060), (-.008, .052, .0050), (.004, .060, .0046), (.014, .068, .0046), (.014, .080, .0046)],
              [(0, .012, .0075), (.005, .024, .0085), (.014, .034, .0065), (.026, .038, .0050), (.034, .048, .0046), (.030, .060, .0046), (.020, .066, .0050)],
              [(0, .012, .0075), (-.003, .026, .0080), (.002, .040, .0065), (.012, .050, .0050), (.014, .062, .0046), (.004, .070, .0046), (-.006, .078, .0046)]]
    for i, q in enumerate(shapes):
        q = [V3(p) for p in q]; n = 9; cs = [(j / n * .98, [V_, C, R, C][j % 4]) for j in range(n)]; a = keep(tube(f'brA{i}', q, [.0056, .0054, .0049, .0042, .0035, .0027, .0015], clay(V_, .4), seg=6, per=2, flat=.8, stripes=cs)); it = []
        for j in range(13):
            t = .08 + j * .068; p = cr(q, t); g = (cr(q, min(1, t + .02)) - cr(q, t - .02)).normalized(); s0 = g.cross(V3((0, 0, 1))).normalized(); rad = cr([.0050, .0048, .0043, .0037, .0031, .0024, .0014], t); L = .0076 * (1 - .45 * t)
            for s in (-1, 1): d = (s0 * s + g * .35 + V3((0, 0, r.uniform(.12, .5)))).normalized(); it.append((p + s0 * s * rad * .7, p + s0 * s * rad * .7 + d * (L + rad * .3), .0014, C if j % 2 else '#F2C6D8'))
        L = [a, cones(f'brS{i}', it, clay(C, .4), sides=3, blunt=.85, at=.7)]; an = PI + i * A + r.uniform(-.06, .06); rotz(L, an); d = Matrix.Rotation(an, 3, 'Z') @ V3((0, .0125, .0078)); parts[f'arm{i + 1}'] = (tuple(d), L)
    def dc(p, n):
        a = math.atan2(p.x, -p.y); c = math.cos(a * 5); rr = math.hypot(p.x, p.y) / .017; k = mix(V_, '#5B3780', ss(0, .4, nz(p, 140, 3))); return mix(k, R, ss(.15, .75, c + .1) * ss(.15, .35, rr)) if n.z > -.2 else C
    disc = ell('brD', (0, 0, .0090), (.0170, .0170, .0082), clay(V_, .4), sub=4, dents=1)
    for v in disc.data.vertices: a = math.atan2(v.co.x, -v.co.y); f = 1 - .07 * math.cos(a * 5); v.co.x *= f; v.co.y *= f
    paint(disc, dc); tri(disc, 330); sf = Surf(disc); body = [disc]; sh = []
    for i in range(5):                                                           # paired plates at the root of each arm
        for s in (-1, 1): a = i * A + s * .20; sh.append((V3((math.sin(a) * .0118, -math.cos(a) * .0118, .3)), V3((0, 0, -1)), .0021, .0040, PI + a + s * .15, C))
    body.append(dabs('brP', sf, sh, clay(C, .4), th=.0009, seg=7)); body.append(cones('brDs', [(l - n * .0004, l + n * .0052 + V3((r.uniform(-.001, .001), r.uniform(-.001, .001), 0)), .0012, r.choice((C, Y, '#F2C6D8'))) for l, n in sf.scatter(20, lambda p, n: n.z > .45, .0040, 4)] + [(l - n * .0004, l + n * .0044, .0014, Y) for l, n in [sf.ray((0, 0, .3), (0, 0, -1))]], clay(C, .4), sides=4, blunt=.85, at=.7))
    return make('brittleStar', {'body': (None, body), **parts}, 3500, size=.155)


# ================================================================ sea mouse
def seaMouse():
    F, L_, D = '#9A8464', '#CDB890', '#5E4B38'; m = clay(F, .1); r = random.Random(91)
    st = [(-.0580, .0120, .0080, .0060, .0080), (-.0540, .0130, .0160, .0110, .0110), (-.0400, .0140, .0255, .0190, .0130), (-.0180, .0145, .0310, .0245, .0140), (.0080, .0145, .0310, .0245, .0140), (.0320, .0135, .0245, .0185, .0130), (.0500, .0115, .0150, .0110, .0110), (.0620, .0095, .0065, .0055, .0070)]
    def col(y, a, p): z = math.sin(a); c = mix(F, L_, ss(-.05, .4, nz(V3((p.x * 3, p.y * .7, p.z)), 60, 3))); return mix(mix('#B79A72', D, .35), c, ss(-.1, .35, z))
    bd = keep(loft('smB', st, m, seg=16, per=2, col=col, dents=5, dent=.0022)); sf = Surf(bd); body = [bd]; fe = []
    for l, n in sf.scatter(108, lambda p, n: n.z > .30, .0052, 5):               # felt on the back, combed towards the tail
        d = (V3((l.x * 5 + r.uniform(-.18, .18), 1, 0)) - n * V3((l.x * 5, 1, 0)).dot(n)).normalized(); fe.append((l - n * .0012 - d * .003, l + d * r.uniform(.0100, .0145) + n * r.uniform(.0008, .0026), r.uniform(.0021, .0030), r.choice((F, L_, '#B39C76', '#83705A', D, '#C2AA80'))))
    body.append(cones('smF', fe, m, sides=3, blunt=.72, at=.6)); parts = {'body': (None, body)}
    IR = ['#2FB57A', '#1FA3A0', '#E7B93C', '#3FBF5F', '#3D7FC9', '#D9682F', '#7FCB45', '#A04FA8', '#26A98C', '#F0C94A']
    for s, nm in ((-1, 'bristL'), (1, 'bristR')):
        br, sp = [], []
        for i in range(17):
            y = -.0500 + i * .0064; q = [cr([x[k] for x in st], (i + .5) / 17.5) for k in (0, 2)]; w_ = max(.008, float(np.interp(y, [x[0] for x in st], [x[2] for x in st])))
            for j, (z, up, ln) in enumerate(((.0050, -.0035, .0200), (.0095, .0010, .0235), (.0145, .0060, .0215), (.0185, .0110, .0170))):
                b = V3((s * w_ * (.86, .92, .90, .80)[j], y + r.uniform(-.0015, .0015), z)); d = V3((s * r.uniform(.8, 1.0), .55 + .5 * (i / 17) + r.uniform(-.15, .15) - (.5 if i < 3 else 0), up / .02 + r.uniform(-.08, .10))).normalized(); l = ln * r.uniform(.85, 1.15) * (.75 + .25 * math.sin(PI * (i + 1) / 18)); t = b + d * l; t.z = max(.0012, t.z); br.append((b, t, .0017, IR[(i * 3 + j * 5 + r.randrange(3)) % 10] if j != 3 else r.choice(('#C99B4A', '#7FCB45', '#E7B93C', '#2FB57A'))))
            if i % 2 == 0: b = V3((s * w_ * .84, y, .0165)); sp.append((b, b + V3((s * .0165, .0130, .0095 + r.uniform(-.002, .003))), .0016, D))
        parts[nm] = ((s * .022, 0, .010), [cones(nm + 'sm', br, clay('#2FB57A', .84), sides=3, blunt=.8, at=.55), cones(nm + 'sp', sp, clay(D, .5), sides=4, blunt=.7)])
    hd = ell('smH', (0, -.0590, .0105), (.0092, .0070, .0070), clay('#D9A98C', .5), sub=3, dents=0); body.append(tri(hd, 90)); body.append(keep(tube('smMo', [(-.0034, -.0652, .0085), (0, -.0662, .0074), (.0034, -.0652, .0085)], [.0006, .0010, .0006], clay('#5A3228'), seg=5, per=1)))
    fl = [keep(tube(f'smP{s}', [(s * .0050, -.0620, .0075), (s * .0100, -.0720, .0080), (s * .0135, -.0800, .0045 + (s > 0) * .0050)], [.0021, .0018, .0010], clay('#E3B898', .5), seg=5, per=2)) for s in (-1, 1)]; parts['feel'] = ((0, -.061, .008), fl)
    op, sh = eyes2('smE', [(-.0062, -.0625, .0150), (.0062, -.0625, .0150)], .0043, [(-.3, -.9, .35), (.3, -.9, .35)], lid='#D9A98C'); eyeparts(parts, op, sh, (0, -.058, .012))
    bendall(parts, Along([(-.010, -.080, .0010), (-.005, -.050, .0004), (0, -.018, 0), (.001, .012, 0), (-.003, .036, 0), (-.012, .068, 0)], -.082))
    return make('seaMouse', parts, 3400, size=.145)


ALL = [seaSlater, roughPeriwinkle, sandHopper, bristletail, acornBarnacle, razorClam, commonCockle, brownShrimp, maskedCrab, lesserWeever, sandGoby, youngFlounder,
       seaMouse, glassPrawn, flatTopshell, dogWhelk, seaSpider, cushionStar, shoreCrab, rockGoby, wormPipefish, peaCrab, commonStarfish, brittleStar]
if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    want = [w for w in want if w != '--count']
    todo = [f for f in ALL if not want or f.__name__ in want]
    export('c1_wip' if want else 'c1', [f() for f in todo])
