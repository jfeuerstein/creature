"""Washed-up finds and the sculpting bench they are made on (rooms.py borrows the bench).

    tools/blender.sh art/finds.py                    all 36, public/models/finds.glb
    tools/blender.sh art/finds.py hagStone jet       just those, public/models/finds_tmp.glb (scratch, delete it after)

The bench adds three things to the kit:
  Lump     a piece of clay worked as a distance field: add, cut and stain shapes that melt into each other, then mesh()
  dab      hand-painted colour on a finished piece: silt on top, green in the hollows, wood grain
  small low-poly things that keep their shape: domes (barnacles, rivets, berries), rope, strap (weed, ribbon)
Asset pieces are settled on the ground and centred by A().
"""
import clay as K
from clay import *
import openvdb as vdb
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree


# ================================================================ the bench
C = clay
Z = Vector((0, 0, 1))
def mixc(a, b, t): return a + (b - a) * t
def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def nz(p, f=60.0, seed=0):
    """smooth value noise, -1..1, on an (n,3) array. f may be a triple for stretched grain."""
    q = np.asarray(p, np.float64) * np.asarray(f, np.float64) + 37.7 + seed * 11.3; i = np.floor(q).astype(np.int64); t = q - i; t = t * t * (3 - 2 * t); o = 0
    def h(a): 
        n = (a[:, 0] * 374761393 + a[:, 1] * 668265263 + a[:, 2] * 2147483647 + seed * 974711) & 0xffffffff
        n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 32767.5 - 1
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                w = (t[:, 0] if x else 1 - t[:, 0]) * (t[:, 1] if y else 1 - t[:, 1]) * (t[:, 2] if z else 1 - t[:, 2]); o = o + w * h(i + np.array([x, y, z]))
    return o


# ---- colour carried on the mesh ('C0'), read by a patched kit colour step
def _setc(o, arr):
    me = o.data; a = me.color_attributes.get('C0') or me.color_attributes.new('C0', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.asarray(arr, np.float32).ravel()); return o


def _getc(o):
    me = o.data; n = len(me.vertices); a = me.color_attributes.get('C0')
    if a: b = np.empty(n * 4, np.float32); a.data.foreach_get('color', b); return b.reshape(-1, 4)
    m = me.materials[0]; return np.tile(np.array([*lin(m['hex']), m['gloss']], np.float32), (n, 1))


def _pn(o):
    me = o.data; n = len(me.vertices); p = np.empty(n * 3, np.float32); q = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', p); me.vertices.foreach_get('normal', q); return p.reshape(-1, 3), q.reshape(-1, 3)


def _color(o):
    c = _getc(o).copy(); p, n = _pn(o); me = o.data
    if me.color_attributes.get('C0'): me.color_attributes.remove(me.color_attributes['C0'])
    t = 1 + .13 * nz(p, 60, 5) + .06 * nz(p, 240, 6); t = np.where(c[:, 3] > .85, 1, t); c[:, :3] = np.clip(c[:, :3] * t[:, None], 0, 1)
    me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', c.astype(np.float32).ravel())


_ao0, _tris0, _area0 = K._ao, K._tris, K._area
def _ao(objs, dist):
    see = [o for o in objs if o.data.materials[0]['kind'] == 'clay']; rest = [o for o in objs if o not in see]
    for o in rest: o.hide_render = True
    if see: _ao0(see, dist)
    for o in rest: o.hide_render = False
def _tris(o): return 0 if o.get('lock') and not o.parent else _tris0(o)
def _area(o): return 0 if o.get('lock') else _area0(o) * o.get('w', 1.0) ** 2
K._color, K._ao, K._tris, K._area = _color, _ao, _tris, _area


def dab(objs, *layers):
    """paint layers in turn onto finished pieces"""
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
        c = _getc(o).copy(); p, n = _pn(o)
        for f in layers: c = f(p, n, c)
        _setc(o, c)
    return objs


def _lay(c, hexv, t, gloss=None):
    t = np.clip(t, 0, 1)[:, None]; c = c.copy(); c[:, :3] = mixc(c[:, :3], np.array(lin(hexv)), t)
    if gloss is not None: c[:, 3:] = mixc(c[:, 3:], gloss, t)
    return c
def silt(amt=.6, hexv='#D8BE94', lo=.35, z=None): return lambda p, n, c: _lay(c, hexv, sst(lo, .98, n[:, 2] + .25 * nz(p, 90, 3)) * amt * (1 if z is None else 1 - sst(z[0], z[1], p[:, 2])), .05)
def foot(hexv, z0, z1, amt=.7, gloss=None): return lambda p, n, c: _lay(c, hexv, (1 - sst(z0, z1, p[:, 2] + nz(p, 70, 8) * (z1 - z0) * .5)) * amt, gloss)
def mottle(hexv, f=60, lo=.05, hi=.35, amt=.8, seed=1, gloss=None): return lambda p, n, c: _lay(c, hexv, sst(lo, hi, nz(p, f, seed) + .35 * nz(p, np.multiply(f, 2.3), seed + 9)) * amt, gloss)
def grain(hexv='#5A3520', axis=0, f=170, amt=.55, seed=2):
    s = [f, f, f]; s[axis] = f * .07
    return lambda p, n, c: _lay(c, hexv, sst(-.1, .6, nz(p + .15 * np.stack([nz(p, 25, 4)] * 3, 1) * .02, s, seed)) * amt)
def where(f, hexv, amt=1.0, gloss=None): return lambda p, n, c: _lay(c, hexv, np.asarray(f(p[:, 0], p[:, 1], p[:, 2]), np.float64) * amt, gloss)


# ---- distance fields: every shape is f(x, y, z) -> distance
def _R(rot): return np.array(Euler(rot).to_matrix()).T
def at(f, loc=(0, 0, 0), rot=(0, 0, 0)):
    R = _R(rot)
    def g(x, y, z): x, y, z = x - loc[0], y - loc[1], z - loc[2]; return f(*(R[i, 0] * x + R[i, 1] * y + R[i, 2] * z for i in range(3)))
    return g
def Ball(c, r): return lambda x, y, z: np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) - r
def Ell(c, r, rot=(0, 0, 0)):
    def f(x, y, z): a = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2); b = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2); return a * (a - 1) / np.maximum(b, 1e-6)
    return at(f, c, rot)
def Box(c, h, r=.002, rot=(0, 0, 0)):
    def f(x, y, z): q = [np.abs(v) - s + r for v, s in zip((x, y, z), h)]; return np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r
    return at(f, c, rot)
def Tor(c, R, r, rot=(0, 0, 0)):
    a, b = (R, R) if isinstance(R, (int, float)) else R; m = (a + b) / 2
    return at(lambda x, y, z: np.sqrt((np.sqrt((x * m / a) ** 2 + (y * m / b) ** 2) - m) ** 2 + z ** 2) - r, c, rot)
def Cyl(c, r, h, e=.001, rot=(0, 0, 0)):
    """upright drum, half height h, edge round e"""
    def f(x, y, z): a, b = np.sqrt(x * x + y * y) - r + e, np.abs(z) - h + e; return np.minimum(np.maximum(a, b), 0) + np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) - e
    return at(f, c, rot)
def Tube(pts, rads, per=5, flat=None):
    """round sausage through points; flat=(axis, k) squashes it along one axis about the path"""
    pts = [Vector(p) for p in pts]; n = len(pts); rads = [rads] * n if isinstance(rads, (int, float)) else rads; P, W = [], []
    for i in range(n - 1):
        q = [pts[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]; w = [rads[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]
        for j in range(per): P.append(K._cr(*q, j / per)); W.append(max(1e-5, K._cr(*w, j / per)))
    P.append(pts[-1]); W.append(rads[-1]); s = [1, 1, 1]
    if flat: s[flat[0]] = 1 / flat[1]
    def f(x, y, z):
        o = np.full(np.broadcast(x, y, z).shape, 9.0, np.float32)
        for a, b, ra, rb in zip(P, P[1:], W, W[1:]):
            d = [(b[i] - a[i]) * s[i] for i in range(3)]; v = [(x - a[0]) * s[0], (y - a[1]) * s[1], (z - a[2]) * s[2]]; L = sum(k * k for k in d) + 1e-12
            t = np.clip(sum(i * j for i, j in zip(v, d)) / L, 0, 1); o = np.minimum(o, np.sqrt(sum((i - t * j) ** 2 for i, j in zip(v, d))) - (ra + (rb - ra) * t))
        return o
    return f
def _poly(px, py, loops):
    d = np.full(px.shape, 1e9); s = np.ones(px.shape)
    for V in loops:
        m = len(V)
        for i in range(m):
            a, b = V[i], V[i - 1]; ex, ey = b[0] - a[0], b[1] - a[1]; wx, wy = px - a[0], py - a[1]; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-15), 0, 1)
            d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2); c1, c2, c3 = py >= a[1], py < b[1], ex * wy > ey * wx; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)
def loop(pts, per=6):
    """closed smooth outline through 2D points"""
    n = len(pts); return [tuple(K._cr(*(Vector((*pts[(i + j) % n], 0)) for j in (-1, 0, 1, 2)), k / per)[:2]) for i in range(n) for k in range(per)]
def Plate(loops, h, e=.001, axis=1):
    """2D outline (first loop) with holes (other loops), extruded h either side along axis. axis 1: drawn in x,z. axis 2: in x,y"""
    loops = loops if isinstance(loops[0][0], (tuple, list)) else [loops]
    def f(x, y, z):
        u, v, w = (x, z, y) if axis == 1 else (x, y, z) if axis == 2 else (y, z, x); a = _poly(u, v, loops) + e; b = np.abs(w) - h + e
        return np.minimum(np.maximum(a, b), 0) + np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) - e
    return f
def Lathe(prof, loc=(0, 0, 0), rot=(0, 0, 0), e=0.0, per=4):
    """turned form from (radius, height), bottom centre outward and up, closing on the axis"""
    pr = []; n = len(prof)
    for i in range(n - 1):
        q = [Vector((*prof[max(0, min(n - 1, i + j))], 0)) for j in (-1, 0, 1, 2)]
        for j in range(per): v = K._cr(*q, j / per); pr.append((max(v.x, 0), v.y))
    pr.append(prof[-1]); return at(lambda x, y, z: _poly(np.sqrt(x * x + y * y), z, [pr]) - e, loc, rot)


class Lump:
    """clay worked in a box of tiny cells. box (x0, y0, z0, x1, y1, z1), v = cell size"""
    def __init__(s, box, v=.001, hexv='#cccccc', gloss=.15):
        s.o = np.array(box[:3], np.float32) - 3 * v; s.v = v; s.hex, s.gloss = hexv, gloss; n = [int(math.ceil((box[i + 3] - box[i]) / v)) + 7 for i in range(3)]
        s.X, s.Y, s.Z = np.meshgrid(*(s.o[i] + np.arange(n[i], dtype=np.float32) * v for i in range(3)), indexing='ij'); s.d = np.full(n, 1.0, np.float32); s.c = np.tile(np.array([*lin(hexv), gloss], np.float32), (*n, 1))
    def _c(s, h, hexv, gloss):
        if hexv is None: return
        s.c = mixc(s.c, np.array([*lin(hexv), s.gloss if gloss is None else gloss], np.float32), h[..., None].astype(np.float32))
    def add(s, f, hexv=None, k=.003, gloss=None, ck=None):
        d = f(s.X, s.Y, s.Z); q = ck or max(s.v * 1.2, k * .25); s._c(np.clip(.5 + .5 * (s.d - d) / q, 0, 1), hexv, gloss)
        h = np.clip(.5 + .5 * (d - s.d) / k, 0, 1); s.d = (d * (1 - h) + s.d * h - k * h * (1 - h)).astype(np.float32); return s
    def cut(s, f, hexv=None, k=.0015, gloss=None):
        d = -f(s.X, s.Y, s.Z); s._c(np.clip(.5 + .5 * (d - s.d) / (s.v * 1.5), 0, 1), hexv, gloss)
        h = np.clip(.5 - .5 * (s.d - d) / k, 0, 1); s.d = (s.d * (1 - h) + d * h + k * h * (1 - h)).astype(np.float32); return s
    def stain(s, f, hexv, amt=1.0, gloss=None, soft=None): q = soft or s.v; s._c(np.clip(.5 - .5 * f(s.X, s.Y, s.Z) / q, 0, 1) * amt, hexv, gloss); return s
    def push(s, g): s.d = s.d + g(s.X, s.Y, s.Z).astype(np.float32); return s          # add a small height field: ribs, ripples
    def smp(s, A, p):
        q = (np.asarray(p, np.float32) - s.o) / s.v; q = np.clip(q, 0, np.array(A.shape[:3]) - 1.001); i = q.astype(int); t = q - i; o = 0
        for x in (0, 1):
            for y in (0, 1):
                for z in (0, 1):
                    w = (t[:, 0] if x else 1 - t[:, 0]) * (t[:, 1] if y else 1 - t[:, 1]) * (t[:, 2] if z else 1 - t[:, 2]); a = A[i[:, 0] + x, i[:, 1] + y, i[:, 2] + z]; o = o + (w[:, None] if a.ndim > 1 else w) * a
        return o
    def snap(s, pts, off=0.0):
        """slide points onto the surface (for rope, dots, stitches)"""
        p = np.array([tuple(q) for q in pts], np.float32); h = s.v
        for _ in range(12):
            g = np.stack([s.smp(s.d, p + np.eye(3, dtype=np.float32)[i] * h) - s.smp(s.d, p - np.eye(3, dtype=np.float32)[i] * h) for i in range(3)], 1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; p = p - g * (s.smp(s.d, p) - off)[:, None]
        s.g = g; return [Vector([float(v) for v in q]) for q in p]
    def hit(s, pts, dr, off=0.0):
        """where rays from pts along dr first meet the clay: (point, normal). For eyes and anything that must sit where you look"""
        p = np.array([tuple(q) for q in pts], np.float32); dr = np.array(Vector(dr).normalized(), np.float32); on = np.ones(len(p), bool); lo, hi = s.o, s.o + s.v * (np.array(s.d.shape) - 1)
        for _ in range(400): ins = np.all((p > lo) & (p < hi), 1); on &= ~(ins & (s.smp(s.d, p) <= 0)); p[on] += dr * s.v * .5
        return s.spot(p, off)
    def spot(s, pts, off=0.0):
        """points on the surface with their normals"""
        p = s.snap(pts, off); return [(a, Vector([float(v) for v in b])) for a, b in zip(p, s.g)]
    def mesh(s, name, wear=None, lump=.0007, kind='clay', **k):
        """wear=(edge hex, hollow hex, depth, amount): rubbed bright on the edges, dirt left in the hollows"""
        g = vdb.FloatGrid(1.0); g.copyFromArray(s.d); P, Q = g.convertToQuads(isovalue=0.0); P = P.astype(np.float32) * s.v + s.o; bm = bmesh.new(); vs = [bm.verts.new([float(v) for v in p]) for p in P]
        for q in Q: bm.faces.new([vs[i] for i in q[::-1]])
        bm.normal_update(); N = np.array([tuple(v.normal) for v in vs], np.float32)
        if len(P) and np.mean(s.smp(s.d, P + N * s.v * 1.5)) < 0:
            for f in bm.faces: f.normal_flip()
            N = -N
        c = s.smp(s.c, P)
        if wear:
            e, h, dp, am = wear; cv = s.smp(s.d, P - N * dp) + dp; cc = dp - s.smp(s.d, P + N * dp)
            if h: c = _lay(c, h, sst(.08, .5, cc / dp) * am)
            if e: c = _lay(c, e, sst(.12, .55, cv / dp) * am)
        k.setdefault('dents', 3); k.setdefault('dent', .0006); k.setdefault('dr', .007); k.setdefault('freq', 70)
        o = K._finish(name, bm, K._mat(kind, s.hex, s.gloss), lump=lump, **k); return _setc(o, c)


# ---- small low-poly things that keep their triangles
def lock(o): o['lock'] = 1; return o
def weigh(o, w): o['w'] = float(w); return o
def _frame(n): return Vector((0, 0, 1)).rotation_difference(Vector(n).normalized()).to_matrix()


def raw(name, V, F, mat, C=None, kind=None):
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in V]
    for f in F: bm.faces.new([vs[i] for i in f])
    o = lock(K._finish(name, bm, mat, lump=0, dents=0))
    if C: _setc(o, [[*lin(h), g] for h, g in C])
    return o


def domes(name, items, mat, seg=6, crater=None, rings=1, seed=1, jit=.12, sink=.2):
    """little mounds on a surface, all in one piece. items: (point, normal, radius, height[, hex]). crater = hex of a sunken middle (barnacles)"""
    r = random.Random(seed); V, F, C = [], [], []; g = mat['gloss']
    for it in items:
        p, n, a, h = Vector(it[0]), it[1], it[2], it[3]; hx = it[4] if len(it) > 4 else mat['hex']; M = _frame(n); tw = r.random() * 6; s0 = len(V)
        prof = [(1.0, -sink), (.62, 1.0)] if crater else [(1.0, -sink), (.8, .62)] if rings == 1 else [(1.0, -sink), (.97, .35), (.66, .82)]
        for k, (q, z) in enumerate(prof):
            for s in range(seg): w = 1 + r.uniform(-jit, jit); t = tw + 2 * math.pi * s / seg; V.append(p + M @ Vector((a * q * w * math.cos(t), a * q * w * math.sin(t), h * z))); C.append((hx, g))
        V.append(p + M @ Vector((0, 0, h * (.35 if crater else 1.05)))); C.append((crater or hx, g)); top = len(V) - 1
        for k in range(len(prof) - 1):
            for s in range(seg): t = (s + 1) % seg; F.append((s0 + k * seg + s, s0 + k * seg + t, s0 + (k + 1) * seg + t, s0 + (k + 1) * seg + s))
        k = len(prof) - 1
        for s in range(seg): F.append((s0 + k * seg + s, s0 + k * seg + (s + 1) % seg, top))
    return raw(name, V, F, mat, C)


def spots(objs, n, seed=0, ok=None, gap=.005):
    """n places on finished pieces: (point, normal). ok(p, nrm) says where"""
    r = random.Random(seed); fs = [(p.center.copy(), p.normal.copy(), p.area) for o in (objs if isinstance(objs, (list, tuple)) else [objs]) for p in o.data.polygons]
    if ok: fs = [f for f in fs if ok(f[0], f[1])]
    out = []; tries = 0
    while fs and len(out) < n and tries < n * 60:
        tries += 1; c, nn, _ = r.choices(fs, [f[2] for f in fs])[0]
        if all((c - q[0]).length > gap for q in out): out.append((c, nn))
    return out


def marks(name, items, mat, seg=4, h=.0003, jit=.1, seed=1):
    """flat dabs of colour on a surface: pinpricks, petals, stitches. items: (point, normal, radius[, hex])"""
    r = random.Random(seed); V, F, C = [], [], []
    for it in items:
        M = _frame(it[1]); t0 = r.random() * 6; b = len(V)
        for s in range(seg): t = t0 + 2 * math.pi * s / seg; V.append(Vector(it[0]) + M @ Vector((it[2] * math.cos(t) * r.uniform(1 - jit, 1 + jit), it[2] * math.sin(t) * r.uniform(1 - jit, 1 + jit), h))); C.append((it[3] if len(it) > 3 else mat['hex'], mat['gloss']))
        F.append(tuple(range(b, b + seg)))
    return raw(name, V, F, mat, C)


BARN = '#E4DCC8'
def barnacles(name, objs, n, r=(.0022, .0042), seed=0, ok=None, hexv=BARN, gap=None, seg=6):
    q = random.Random(seed + 7); it = []
    for p, nn in spots(objs, n, seed, ok, gap or r[1] * 1.5): a = q.uniform(*r); it.append((p, nn, a, a * q.uniform(.75, 1.15), q.choice((hexv, '#F1EADA', '#CFC3AE'))))
    return domes(name, it, clay(hexv, .1), crater='#4A4038', seg=seg, seed=seed)


def _path(pts, step, closed=False):
    pts = [Vector(p) for p in pts]; n = len(pts); D = []
    if closed: D = [K._cr(*(pts[(i + j) % n] for j in (-1, 0, 1, 2)), k / 12) for i in range(n) for k in range(12)] + [pts[0]]
    else: D = [K._cr(*(pts[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)), k / 12) for i in range(n - 1) for k in range(12)] + [pts[-1]]
    L = [0]
    for a, b in zip(D, D[1:]): L.append(L[-1] + (b - a).length)
    m = max(2, round(L[-1] / step)); out = []; j = 0
    for i in range(m + (0 if closed else 1)):
        t = L[-1] * i / m
        while j < len(L) - 2 and L[j + 1] < t: j += 1
        out.append(D[j].lerp(D[j + 1], (t - L[j]) / max(1e-9, L[j + 1] - L[j])))
    return out


def rope(name, pts, r, hexv='#C9A878', dark='#8A6A44', closed=False, step=1.5, lobes=3, gloss=.05, frayed=False):
    """laid rope: a twisted three-lobed cord"""
    P = _path(pts, r * step, closed); n = len(P); V, F, C = [], [], []; m = lobes * 2; T = (P[1] - P[0]).normalized(); up = Vector((0, 0, 1)) if abs(T.z) < .9 else Vector((0, 1, 0)); U = (up - T * up.dot(T)).normalized()
    for i, p in enumerate(P):
        T2 = (P[(i + 1) % n] - P[i - 1] if closed else P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); U = (T.rotation_difference(T2) @ U).normalized(); T = T2; W = T.cross(U)
        for s in range(m): a = 2 * math.pi * s / m + i * math.pi / lobes * .8; k = 1.12 if s % 2 == 0 else .74; V.append(p + (U * math.cos(a) + W * math.sin(a)) * r * k * (.55 if frayed and i in (0, n - 1) else 1)); C.append((hexv if s % 2 == 0 else dark, gloss))
    for i in range(n if closed else n - 1):
        for s in range(m): a, b = i * m, ((i + 1) % n) * m; t = (s + 1) % m; F.append((a + s, a + t, b + t, b + s))
    if not closed: F.append(tuple(range(m))[::-1]); F.append(tuple((n - 1) * m + s for s in range(m)))
    return raw(name, V, F, clay(hexv, gloss), C)


def strap(name, pts, w, mat, up=(0, 0, 1), thick=.0011, step=None, wave=0.0, seed=1, tip=.25, hex2=None):
    """flat ribbon: weed, lace, tape. w: one width or one per point (half width). up: which way the flat side looks"""
    r = random.Random(seed); n0 = len(pts); ws = [w] * n0 if isinstance(w, (int, float)) else list(w); P = _path(pts, step or max(ws) * 1.6); n = len(P); V, F, C = [], [], []; up = Vector(up)
    for i, p in enumerate(P):
        T = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); S = T.cross(up).normalized(); N = S.cross(T); f = i / (n - 1) * (n0 - 1); j = min(int(f), n0 - 2); a = mixc(ws[j], ws[j + 1], f - j) * (tip if i == n - 1 else 1); q = wave * math.sin(i * 2.1 + seed); c = (hex2 if hex2 and i % 2 else mat['hex'], mat['gloss'])
        V += [p + S * a + N * q * a, p + N * thick, p - S * a - N * q * a * .8, p - N * thick * .6]; C += [c] * 4
    for i in range(n - 1):
        for s in range(4): t = (s + 1) % 4; F.append((i * 4 + s, i * 4 + t, i * 4 + 4 + t, i * 4 + 4 + s))
    F.append((3, 2, 1, 0)); e = (n - 1) * 4; F.append((e, e + 1, e + 2, e + 3)); return outward(raw(name, V, F, mat, C))


def wrack(name, at_, n, L, seed=0, hexv='#5E5A2C', spread=6.3, a0=0.0, w=.0022, rise=.3):
    """a small tuft of bladder wrack lying about a point"""
    r = random.Random(seed); o = []; c = Vector(at_); b = []
    for i in range(n):
        a = a0 + spread * i / n + r.uniform(-.3, .3); l = L * r.uniform(.65, 1.1); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)) * r.uniform(-.35, .35) * l
        p = [c, c + d * l * .4 + Vector((0, 0, l * rise)), c + d * l * .75 + s + Vector((0, 0, l * rise * .5)), c + d * l + s * 1.4 + Vector((0, 0, .001))]; o.append(strap(f'{name}{i}', p, [w * .7, w, w * 1.15, w * .8], clay(r.choice((hexv, '#6F6A30', '#4C4A2A')), .35), wave=.35, seed=seed + i, step=L * .24)); b.append((p[2] + Vector((0, 0, w * .3)), (0, 0, 1), w * .75, w * .9, '#8A8440'))
    return o + [domes(name + 'b', b, clay('#8A8440', .5), seg=5)]


def rock(name, c, rad, mat, seed=0, rough=.18, sub=4, flat=None):
    """a sea-rounded stone, base cut flat at height flat"""
    rad = (rad,) * 3 if isinstance(rad, (int, float)) else rad; o = ell(name, (0, 0, 0), rad, mat, sub=sub, power=.88, lump=min(rad) * rough, freq=.55 / min(rad), dents=5, dent=min(rad) * .1, dr=min(rad) * .7, seed=seed); move(o, c)
    if flat is not None:
        for v in o.data.vertices: v.co.z = max(v.co.z, flat)
    return o


def soft(o):
    """one smooth normal wherever corners share a place, so a colour seam does not show as a crease"""
    me = o.data; N = {}; k = [tuple(round(c * 2e5) for c in v.co) for v in me.vertices]
    for f in me.polygons:
        for i in f.vertices: N[k[i]] = N.get(k[i], Vector()) + f.normal * f.area
    me.normals_split_custom_set_from_vertices([tuple(N.get(q, Z).normalized()) for q in k]); return o


def turn(name, prof, mat, seg=14, loc=(0, 0, 0), rot=(0, 0, 0), oval=.02, jit=.006, seed=0, lean=(0, 0), cap=True):
    """low-poly turned form that keeps its rings: prof [(radius, height[, hex[, gloss]]), ...] bottom outward and up. A ring with a colour starts that colour (crisp band)."""
    r = random.Random(name + str(seed)); hx, g = mat['hex'], mat['gloss']; R = []; seam = set(); ph = r.random() * 6
    for q in prof:
        if len(q) > 2 and q[2] and (q[2], q[3] if len(q) > 3 else g) != (hx, g):
            if R and q[0] > 1e-4: R.append((q[0], q[1], hx, g)); seam.add(len(R))
            hx = q[2]; g = q[3] if len(q) > 3 else g
        R.append((q[0], q[1], hx, g))
    M = Euler(rot).to_matrix(); V, F, C, idx = [], [], [], []; z1 = max(abs(q[1]) for q in prof) + 1e-6
    for j, (a, z, h, gl) in enumerate(R):
        c = Vector((lean[0] * z / z1, lean[1] * z / z1, z))
        if a < 1e-4: idx.append([len(V)]); V.append(Vector(loc) + M @ c); C.append((h, gl)); continue
        idx.append(list(range(len(V), len(V) + seg)))
        if j in seam: V += V[-seg:]; C += [(h, gl)] * seg; continue
        for s in range(seg): t = 2 * math.pi * s / seg; k = a * (1 + oval * math.cos(2 * t + ph) + r.uniform(-jit, jit)); V.append(Vector(loc) + M @ (c + Vector((k * math.cos(t), k * math.sin(t), r.uniform(-jit, jit) * a * .5)))); C.append((h, gl))
    for j, (a, b) in enumerate(zip(idx, idx[1:])):
        for s in range(seg):
            t = (s + 1) % seg
            if j + 1 in seam: break
            if len(a) == 1 and len(b) == 1: break
            if len(a) == 1: F.append((a[0], b[t], b[s]))
            elif len(b) == 1: F.append((a[s], a[t], b[0]))
            else: F.append((a[s], a[t], b[t], b[s]))
    if cap and len(idx[0]) > 1: F.append(tuple(idx[0][::-1]))
    return soft(raw(name, V, F, mat, C))


def facets(name, V, F, mat, hexes=None):
    """flat cut faces, each with its own corners (cut glass, coal, crystals). hexes: one (hex, gloss) per face"""
    v2, f2, c2 = [], [], []
    for i, f in enumerate(F): b = len(v2); v2 += [V[j] for j in f]; f2.append(tuple(range(b, b + len(f)))); c2 += [hexes[i % len(hexes)] if hexes else (mat['hex'], mat['gloss'])] * len(f)
    return raw(name, v2, f2, mat, c2)


def hull(name, pts, mat, bev=.002, seg=2, hexes=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """broken-stone shape: convex hull with softened edges, a colour and gloss per face"""
    bm = bmesh.new(); [bm.verts.new(p) for p in pts]; bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=.22, verts=bm.verts, edges=bm.edges); bm.faces.ensure_lookup_table(); lay = bm.faces.layers.int.new('fi')
    for i, f in enumerate(bm.faces): f[lay] = i
    bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=bev, segments=seg, profile=.6, affect='EDGES', clamp_overlap=True)
    M = Euler(rot).to_matrix(); hexes = hexes or [(mat['hex'], mat['gloss'])]; bm.verts.index_update(); bm.normal_update(); own = {}
    for f in sorted(bm.faces, key=lambda f: -f.calc_area()):
        for v in f.verts: own.setdefault(v.index, hexes[f[lay] % len(hexes)])
    bm.verts.ensure_lookup_table(); C = [own[v.index] for v in bm.verts]; V = [Vector(loc) + M @ v.co for v in bm.verts]; F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return raw(name, V, F, mat, C)


def coil(name, turns, r1, thick, mat, ribs=12, seg=6, step=2, grow=2.05, rib=.12, flat=.85, a0=0.0, cen=(0, 0, 0), col=None):
    """a flat spiral shell in the x,z plane, ribs in step with the rings. col(i, n, onrib) -> (hex, gloss)"""
    b = math.log(grow) / (2 * math.pi); n = int(turns * ribs * step); V, F, C = [], [], []
    for i in range(n + 1):
        t = i * 2 * math.pi / (ribs * step); R = r1 * math.exp(b * (t - turns * 2 * math.pi)); a = a0 + t; on = i % step == 0; k = thick * R * (1 + (rib if on else -rib)); d = Vector((math.cos(a), 0, math.sin(a)))
        for s in range(seg): q = 2 * math.pi * (s + .5) / seg; V.append(Vector(cen) + d * (R + k * math.cos(q)) + Vector((0, math.sin(q) * k * flat, 0))); C.append(col(i, n, on) if col else (mat['hex'], mat['gloss']))
    for i in range(n):
        for s in range(seg): a, b_ = i * seg, i * seg + seg; t = (s + 1) % seg; F.append((a + s, b_ + s, b_ + t, a + t))
    F.append(tuple(range(seg))); e = n * seg; F.append(tuple(e + s for s in range(seg))[::-1]); return outward(raw(name, V, F, mat, C))


def outward(o):
    """turn faces to look out of a closed piece"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for f in o.data.polygons: f.use_smooth = True
    return o


def petal(name, p, d, n, l, w, mat, cup=.35, thick=.0012, tip=.5, hex2=None):
    """a small cupped leaf or petal: from p along d, facing n"""
    d = Vector(d).normalized(); n = Vector(n); n = (n - d * n.dot(d)).normalized(); s = d.cross(n); g = mat['gloss']; V = [Vector(p)]; C = [(hex2 or mat['hex'], g)]
    for f, k in ((.45, 1), (.85, tip + .15)):
        for q in (-1, 0, 1): V.append(Vector(p) + d * l * f + s * w * k * q * .5 + n * cup * w * (abs(q) * .55 + f * f * .5)); C.append((mat['hex'], g))
    V.append(Vector(p) + d * l + n * cup * w * .75); C.append((mat['hex'], g)); F = [(0, 2, 1), (0, 3, 2), (1, 2, 5, 4), (2, 3, 6, 5), (4, 5, 7), (5, 6, 7)]; m = len(V); V += [v - n * thick for v in V]; C += [(hex2 or c[0], c[1]) for c in C]
    F += [tuple(i + m for i in f[::-1]) for f in F]; F += [(a, b, b + m, a + m) for a, b in ((0, 1), (1, 4), (4, 7), (7, 6), (6, 3), (3, 0))]; return outward(raw(name, V, F, mat, C))


def whelk(name, p, r, hexv, n=(0, 0, 1), dark=None, seg=7, gloss=.4, tw=.55):
    """a little spired shell sitting mouth-down on a point: stepped whorls"""
    dark = dark or hexv; M = _frame(n); V, F, C = [], [], []; prof = ((.55, -.05), (1.0, .42), (.86, .80), (.60, .92), (.66, 1.12), (.40, 1.38), (.42, 1.52), (0, 1.95)); m = len(prof) - 1
    for i, (a, z) in enumerate(prof[:-1]):
        for s in range(seg): t = 2 * math.pi * s / seg + i * tw; k = 1 + .10 * math.cos(t); V.append(Vector(p) + M @ Vector((a * r * k * math.cos(t), a * r * k * math.sin(t), r * (z + .07 * math.sin(t))))); C.append((dark if i in (3, 5) else hexv, gloss))
    V.append(Vector(p) + M @ Vector((0, 0, r * prof[-1][1]))); C.append((dark, gloss))
    for i in range(m - 1):
        for s in range(seg): t = (s + 1) % seg; F.append((i * seg + s, i * seg + t, i * seg + seg + t, i * seg + seg + s))
    for s in range(seg): F.append(((m - 1) * seg + s, (m - 1) * seg + (s + 1) % seg, m * seg))
    F.append(tuple(range(seg))[::-1]); return raw(name, V, F, clay(hexv, gloss), C)


def slab(name, c, size, mat, rot=(0, 0, 0), bev=None, jit=.03, seed=0, taper=(1, 1), seg=1, hexes=None):
    """hand-cut board or block about its centre: 8 nudged corners, soft edges. taper scales the top face"""
    r = random.Random(name + str(seed)); h = [q / 2 for q in size]; m = min(size); P = [(x * h[0] * (taper[0] if z > 0 else 1) + r.uniform(-jit, jit) * size[0] * .5, y * h[1] * (taper[1] if z > 0 else 1) + r.uniform(-jit, jit) * m, z * h[2] + r.uniform(-jit, jit) * m) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    return hull(name, P, mat, bev or m * .18, seg, hexes, c, rot)


def decal(name, pts, M, mat, h=.0006, inset=.0):
    """a flat cut-out laid on a plane: pts in (u, v), M maps (u, v, out) to the world"""
    n = len(pts); ar = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); pts = pts if ar > 0 else pts[::-1]; V = [M @ Vector((u, v, h)) for u, v in pts] + [M @ Vector((u, v, -h)) for u, v in pts]
    return raw(name, V, [tuple(range(n))] + [(i + n, (i + 1) % n + n, (i + 1) % n, i) for i in range(n)], mat)


def sheet(name, loops, M, h, mat, back=None):
    """cut sheet metal or card: first loop the outline, the rest holes. Crisp edges. back = hex of the far side"""
    P = [q for l in loops for q in l]; T = [t for t in tessellate_polygon([[Vector((*q, 0)) for q in l] for l in loops])]; n = len(P); V = [M @ Vector((*q, h)) for q in P] + [M @ Vector((*q, -h)) for q in P]; F = []; g = mat['gloss']
    for a, b, c in T: up = (P[b][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[b][1] - P[a][1]) * (P[c][0] - P[a][0]) > 0; t = (a, b, c) if up else (a, c, b); F += [t, tuple(i + n for i in t[::-1])]
    C = [(mat['hex'], g)] * n + [(back or mat['hex'], g)] * n; b0 = 0
    for l in loops:
        m = len(l); k = len(V); V += [M @ Vector((*q, z)) for z in (h, -h) for q in l]; C += [(mat['hex'], g)] * (2 * m); ar = sum(l[i][0] * l[(i + 1) % m][1] - l[(i + 1) % m][0] * l[i][1] for i in range(m)) * (1 if l is loops[0] else -1)
        for i in range(m): j = (i + 1) % m; f = (k + i, k + m + i, k + m + j, k + j); F.append(f if ar > 0 else f[::-1])
    return raw(name, V, F, mat, C)


def disc2(r, n=10, c=(0, 0), a0=0.0, k=1.0): return [(c[0] + r * math.cos(a0 + 2 * math.pi * i / n), c[1] + r * k * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]
def star2(r0, r1, n=5, c=(0, 0), a0=math.pi / 2): return [(c[0] + (r0 if i % 2 == 0 else r1) * math.cos(a0 + math.pi * i / n), c[1] + (r0 if i % 2 == 0 else r1) * math.sin(a0 + math.pi * i / n)) for i in range(2 * n)]
def line2(P, w):
    """a drawn stroke as a polygon"""
    P = [Vector((*q, 0)) for q in P]; L, R = [], []
    for i, q in enumerate(P): t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); s = Vector((-t.y, t.x, 0)) * w; L.append(tuple((q + s).xy)); R.append(tuple((q - s).xy))
    return R + L[::-1]
def plane(loc, rot=(0, 0, 0)): return Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # u = x, v = z, out = -y


def tube(name, pts, r, mat, seg=6, step=None, closed=False, hexes=None, cap=True, flat=1.0):
    """plain low-poly pipe or wire that keeps its rings. r: one or one per point"""
    n0 = len(pts); rs = [r] * n0 if isinstance(r, (int, float)) else list(r); P = _path(pts, step or max(rs) * 2.2, closed); n = len(P); V, F, C = [], [], []; T = (P[1] - P[0]).normalized(); up = Vector((0, 0, 1)) if abs(T.z) < .9 else Vector((0, 1, 0)); U = (up - T * up.dot(T)).normalized()
    for i, p in enumerate(P):
        T2 = (P[(i + 1) % n] - P[i - 1] if closed else P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); U = (T.rotation_difference(T2) @ U).normalized(); T = T2; W = T.cross(U); f = i / max(1, n - 1) * (n0 - 1); j = min(int(f), n0 - 2); a = r if closed else mixc(rs[j], rs[j + 1], f - j); h = hexes[i % len(hexes)] if hexes else mat['hex']
        for s in range(seg): t = 2 * math.pi * s / seg; V.append(p + (U * math.cos(t) * flat + W * math.sin(t)) * a); C.append((h, mat['gloss']))
    for i in range(n if closed else n - 1):
        for s in range(seg): a, b = i * seg, ((i + 1) % n) * seg; t = (s + 1) % seg; F.append((a + s, a + t, b + t, b + s))
    if cap and not closed: F.append(tuple(range(seg))[::-1]); F.append(tuple((n - 1) * seg + s for s in range(seg)))
    return raw(name, V, F, mat, C)


def ringt(name, c, R, r, mat, rot=(0, 0, 0), n=14, seg=6, hexes=None):
    """low-poly hoop"""
    a, b = (R, R) if isinstance(R, (int, float)) else R; M = Euler(rot).to_matrix(); return tube(name, [Vector(c) + M @ Vector((a * math.cos(2 * math.pi * i / n), b * math.sin(2 * math.pi * i / n), 0)) for i in range(n)], r, mat, seg, step=2 * math.pi * (a + b) / 2 / n, closed=True, hexes=hexes)


def cloth(name, f, nu, nv, mat, thick=.0014, col=None):
    """a sheet from f(u, v) -> point, u and v 0..1, with a little body to it. col(i, j) -> hex"""
    V = [Vector(f(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]; w = nu + 1; Fq = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(nv) for i in range(nu)]; N = [Vector() for _ in V]
    for q in Fq:
        n = (V[q[2]] - V[q[0]]).cross(V[q[3]] - V[q[1]])
        for k in q: N[k] += n
    N = [n.normalized() if n.length else Z for n in N]; m = len(V); C = [(col(i, j) if col else mat['hex'], mat['gloss']) for j in range(nv + 1) for i in range(nu + 1)]; E = [i for i in range(w)] + [j * w + nu for j in range(1, nv + 1)] + [nv * w + i for i in range(nu - 1, -1, -1)] + [j * w for j in range(nv - 1, 0, -1)]
    F = Fq + [tuple(k + m for k in q[::-1]) for q in Fq] + [(E[(i + 1) % len(E)], E[i], E[i] + m, E[(i + 1) % len(E)] + m) for i in range(len(E))]; return raw(name, V + [v - n * thick for v, n in zip(V, N)], F, mat, C * 2)


def rest(objs, z=0.0):
    """set a finished group down on height z"""
    objs = objs if isinstance(objs, list) else [objs]; return move(objs, (0, 0, z - float(_bb(objs)[0][2])))


def _bb(objs): p = np.concatenate([_pn(o)[0] for o in objs]); return p.min(0), p.max(0)


def A(name, parts, tris=700, ao=.03, parents=None, centre=True, sink=0.0, fit=.092):
    """settle on the ground, centre, pay for the locked pieces out of the budget. fit: longest side at most this"""
    if isinstance(parts, (list, tuple)): parts = {'body': (None, list(parts))}
    flat = [o for _, (_, os_) in parts.items() for o in os_]; lo, hi = _bb(flat); q = min(1, fit / float(max(hi - lo))) if fit else 1; move(flat, s=q); lo, hi = lo * q, hi * q; d = Vector((-(lo[0] + hi[0]) / 2 if centre else 0, -(lo[1] + hi[1]) / 2 if centre else 0, -float(lo[2]) - sink)); move(flat, d)
    parts = {k: (tuple(Vector(p) * q + d) if p else None, v) for k, (p, v) in parts.items()}; L = sum(_tris0(o) for o in flat if o.get('lock')); nl = sum(1 for o in flat if o.get('lock')); W = sum(math.sqrt(_area(o)) + .004 for o in flat if not o.get('lock'))
    free = max(120, tris - L)
    for i, o in enumerate(flat): o.name = f'_{name}{i}'                        # keep the asset's own name free
    t = free * (W + nl * .004) / W if W else tris; return Asset(name, parts, tris=t, ao=ao, parents=parents)


def run(pack, table):
    """table: id -> maker. ids after -- build only those into <pack>_tmp"""
    ids = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; bad = [i for i in ids if i not in table]; assert not bad, bad
    export(pack + '_tmp' if ids else pack, [table[i]() for i in (ids or table)])


# ================================================================ made by the sea
SAND, CREAM, RUST, BRICK, TEAL, NAVY, MOSS, MUST, PINK, LILAC, ROCK, DROCK, WOOD, DWOOD, INK = '#E2BE8C', '#EBDCC0', '#B4532F', '#C65D3C', '#3E7E78', '#2F4858', '#7E8F4A', '#E3B34A', '#E58F86', '#9A86B0', '#7C7F86', '#565E68', '#8A6A4A', '#5A3520', '#2F2924'
BRASS, VERD = '#D09A3C', '#5FA08C'


def hagStone():
    L = Lump((-.045, -.03, 0, .045, .03, .085), .001, '#6F7884', .25)
    L.add(Ell((-.004, 0, .034), (.040, .023, .034), (0, .3, 0)), k=.01).add(Ell((.013, .002, .055), (.027, .020, .025)), k=.016).add(Ell((-.02, -.002, .024), (.022, .021, .021)), k=.012)
    L.cut(Tube([(.001, -.05, .046), (.007, .05, .043)], .0112), '#4B535E', k=.009).cut(Ell((-.022, -.024, .026), (.0085, .011, .0075)), '#4B535E', k=.004)
    o = L.mesh('hag', lump=.0010, dents=6, dent=.0014); dab(o, mottle('#EDE2CB', 30, .18, .3, .95, 6), where(lambda x, y, z: sst(.0026, .0014, np.abs(z - .020 - x * .45 + .003 * np.sin(x * 160))), '#F6EFE0', .95), where(lambda x, y, z: sst(.0016, .0008, np.abs(z - .0262 - x * .45 + .003 * np.sin(x * 160))), '#F6EFE0', .8))
    red = ('#D8492F', '#8E2A1E'); path = L.snap([(.008, -.03, .058), (.012, -.03, .066), (.018, -.03, .075), (.022, -.01, .085), (.022, .012, .085), (.017, .03, .072), (.011, .03, .060)], .0014) + [Vector((.008, .012, .0525)), Vector((.0055, 0, .0545)), Vector((.0055, -.012, .0535))]
    k = L.snap([(.0125, -.03, .067)], .0024)[0]; t1 = L.snap([(.0185, -.03, .060), (.023, -.03, .050), (.0215, -.03, .041)], .0018); t2 = L.snap([(.0165, -.03, .058), (.0175, -.03, .048), (.0150, -.03, .036)], .0018)
    return A('hagStone', [weigh(o, 1.6), rope('cord', path, .0021, *red, closed=True, step=1.9), ell('knot', k, (.0046, .0040, .0040), C(red[0]), sub=2), rope('t1', [k] + t1, .0018, *red, step=2, frayed=True), rope('t2', [k] + t2, .0018, *red, step=2, frayed=True), whelk('win', (-.021, -.0165, .0262), .0052, '#EDB02F', (-.1, -1, .35), '#B8701E')], 900)


def seaBean():
    L = Lump((-.045, -.03, -.045, .045, .03, .045), .001, '#5E2413', .8)
    for s in (-1, 1): L.add(Ell((s * .0165, 0, .011), (.0225, .0165, .026), (0, s * .55, 0)), k=.008)
    L.add(Ell((0, 0, -.014), (.018, .0150, .023)), k=.013).cut(Ell((.001, 0, .040), (.0055, .02, .012)), k=.008); L.push(lambda x, y, z: .0009 * np.exp(-(y / .0013) ** 2))
    L.stain(lambda x, y, z: np.abs(y) - .0012, '#B06A3A', .8, .4).stain(Ell((0, 0, .026), (.006, .008, .0045)), '#E9CFA0', 1, .2)
    o = L.mesh('bean', lump=.0006, dents=2); dab(o, mottle('#3E120C', 45, .1, .5, .7, 3), where(lambda x, y, z: sst(.012, .0, np.hypot(x + .018, z - .016)) * (y < 0), '#B5562E', .6))
    g = C('#8FB04A', .35); st = [(0, 0, .022), (.002, -.003, .032), (-.002, -.004, .042), (-.001, -.007, .049)]
    leaf = lambda n, s: ell(n, (s * .0095 - .001, -.0085, .0515), (.0105, .0062, .0022), C('#9CC253', .4) if s > 0 else g, rot=(.5, -s * .45, s * .25), sub=3)
    P = [weigh(o, 1.3), sweep('stem', st, [.0026, .0024, .0020, .0018], g, seg=7, per=3), leaf('l1', 1), leaf('l2', -1)]; move(P, (0, 0, .034), (-.42, .10, .12))
    H = Lump((-.045, -.035, -.03, .045, .035, .02), .0011, DWOOD, .1); H.add(Ell((0, 0, 0), (.040, .030, .027))).cut(Ell((0, 0, .002), (.0355, .0255, .0235)), '#C08A58').cut(Box((0, 0, .032), (.09, .09, .03), rot=(.10, .06, 0)), '#D9B07C')
    h = H.mesh('pod'); dab(h, grain('#3A2015', 0, 200, .5)); move(h, (0, .004, .022)); return A('seaBean', P + [h], 880)


def ammonite():
    def col(i, n, on):
        t = i / n
        return ('#F0C04E' if on else '#C98A2C', .7) if t < .42 else (('#D79A5C', .4) if on else ('#8A4F2A', .3)) if t < .82 else (('#EBC9B4', .75) if on else ('#A9B9A0', .75) if i % 4 == 1 else ('#C79AA0', .75))
    a = coil('coil', 2.5, .0262, .40, C('#9A6236', .35), ribs=13, seg=6, step=2, a0=-.35, cen=(0, 0, .044), col=col, rib=.13, flat=.95); hub = ell('hub', (0, 0, .044), (.0052, .0050, .0052), C('#F0C04E', .75), sub=2)
    m = rock('mat', (-.004, .004, .012), (.037, .024, .017), C('#56606E', .1), 3, .32, flat=0.0); dab(m, mottle('#8D949B', 50, .1, .5, .7), silt(.35)); return A('ammonite', [a, hub, m, barnacles('bn', m, 5, (.0024, .0040), 5, lambda p, n: p.y < 0 and p.z > .004)], 900)


def belemnite():
    def bul(name, l, r, seg=12):
        return turn(name, [(0, .0030, '#5A2E14', .5), (r * .30, .0014, '#F3D39A', .5), (r * .62, .0006, '#CF8F4A', .5), (r * .92, 0, '#8A4A1C', .45), (r, l * .03, '#A05A26', .6), (r * 1.03, l * .35, '#B5702C', .6), (r * .98, l * .60, '#BF7C34', .6), (r * .80, l * .77, '#CF9043', .65), (r * .50, l * .90, '#E2AC60', .65), (r * .18, l * .98, '#F2CC8C', .7), (0, l)], C('#B5702C', .6), seg=seg, oval=.03, jit=.008, cap=False)
    def rays(r, M, p):
        V, F = [], []
        for i in range(8): a = i * 2 * math.pi / 8 + .2; b = len(V); u = Vector((math.cos(a), math.sin(a), 0)); v = Vector((-u.y, u.x, 0)); V += [Vector(p) + M @ (u * r * .30 + Z * -.0004), Vector(p) + M @ (u * r * .9 + v * r * .10 + Z * -.0012), Vector(p) + M @ (u * r * .9 - v * r * .10 + Z * -.0012)]; F.append((b, b + 2, b + 1))
        return raw('ray', V, F, C('#6E3A18', .4))
    b1 = [bul('b1', .082, .0120)]; move(b1, (.022, .006, .010), (.10, -.95, 0)); R = (math.pi / 2, 0, math.pi - .62); b2 = [bul('b2', .056, .0105), rays(.0105, Matrix.Identity(3), (0, 0, 0))]; move(b2, (0, 0, 0), R); rest(b2); move(b2, (.002, -.034, 0))
    m = hull('shale', ((-.040, -.006, 0), (-.034, .022, 0), (.010, .029, 0), (.040, .014, 0), (.034, -.016, 0), (-.010, -.018, 0), (-.036, -.003, .013), (-.027, .018, .018), (.010, .024, .022), (.034, .012, .017), (.028, -.010, .013), (-.008, -.012, .012)), C('#4E5763', .2), .0024, 2, [('#4E5763', .15), ('#66727F', .2), ('#434B56', .3)]); return A('belemnite', b1 + b2 + [m, barnacles('bn', m, 6, (.0024, .0040), 4, lambda p, n: n.z > .5 and p.x < -.004)], 900)


def amber():
    G = Lump((-.045, -.03, 0, .045, .03, .075), .0011, '#F2A02C', .9); I = Lump((-.045, -.03, 0, .045, .03, .075), .0011, '#E58A1C', .9)
    for L, k in ((G, 0), (I, .0030)): L.add(Ell((0, 0, .032), (.036 - k, .022 - k, .030 - k), (0, .25, 0)), k=.01).add(Ell((.014, 0, .049), (.022 - k, .018 - k, .021 - k)), k=.014).add(Ell((-.018, .001, .022), (.020 - k, .019 - k, .020 - k)), k=.012).add(Ell((0, .002, .008), (.024 - k, .015 - k, .008 - k * .5)), k=.01)
    I.cut(Box((0, -.022, .038), (.06, .0185, .06), .003), k=.006); I.stain(lambda x, y, z: z - .024, '#B8560F', .9, .9, .016).stain(lambda x, y, z: .050 - z, '#FFD069', .95, .9, .014)
    g = G.mesh('skin', kind='glass', lump=.0014, dents=5, dent=.0014, dr=.012); i = I.mesh('core', lump=.0006); crust = rock('crust', (-.026, .007, .015), (.014, .014, .014), C('#8A5A34', .1), 4, .3); dab(crust, mottle('#C9A070', 80, 0, .4, .7)); k = C('#2A1710', .5); y = -.0085
    bug = [lock(ell('ab', (-.0045, y, .0305), (.0044, .0034, .0082), k, rot=(0, -.55, 0), sub=2)), lock(ell('th', (.0025, y, .0405), (.0038, .0034, .0042), k, sub=1)), lock(ell('hd', (.0070, y - .0005, .0465), (.0030, .0028, .0030), k, sub=1))]
    for s, p, d in ((0, (.001, y - .002, .041), (-1.0, 0, .45)), (1, (.004, y - .002, .040), (.55, 0, -1.0))): bug.append(petal(f'w{s}', p, d, (0, -1, 0), .0205, .0092, C('#FFF0C4', .8), cup=.05, thick=.0008))
    for j, (a, b, c, d) in enumerate(((.000, .038, -.012, .0365), (-.003, .034, -.016, .0245), (.004, .038, .015, .0265), (.005, .043, .018, .041), (.008, .048, .016, .055), (.006, .048, .006, .058))): bug.append(lock(sweep(f'lg{j}', [(a, y, b), ((a + c) / 2, y - .001, (b + d) / 2 + .003), (c, y, d)], .0010, k, seg=4, per=1, cap=False)))
    bub = domes('bub', [((.022, -.006, .054), (0, -1, 0), .0024, .0020), ((-.019, -.006, .047), (0, -1, 0), .0018, .0015), ((.020, -.007, .022), (0, -1, 0), .0020, .0016)], C('#FFE6A8', .9), seg=5); return A('amber', [weigh(g, 1.3), i, crust, bub] + bug, 900)


def jet():
    m = hull('rough', ((-.038, -.008, 0), (-.030, .020, 0), (.012, .024, 0), (.034, .012, 0), (.030, -.014, 0), (-.012, -.021, 0), (-.036, .002, .026), (-.022, .018, .046), (.010, .022, .050), (.031, .012, .034), (.026, -.010, .022), (-.022, -.015, .024), (-.020, .004, .056), (-.004, .012, .058)), C('#2A2931', .4), .0024, 2, [('#26252E', .75), ('#38373F', .2), ('#302F3A', .55), ('#4A4148', .1), ('#23222A', .85)]); c = Vector((.006, -.013, .040)); R = Euler((1.0, 0, .05)); M = R.to_matrix(); n = M @ Z; P = [m, turn('disc', [(.022, -.010), (.0245, -.004), (.0240, .001), (.018, .0045), (0, .0055)], C('#1F1E26', .85), seg=12, loc=c, rot=R)]; r = random.Random(3)
    for g, k, rad, up, l, w, h in ((0, 6, .0065, .30, .0185, .0185, '#3E3D4C'), (1, 5, .0040, .95, .0135, .0150, '#4C4B5C'), (2, 3, .0018, 2.0, .0090, .0105, '#5C5B6E')):
        for i in range(k): a = i * 2 * math.pi / k + g * .6 + r.uniform(-.1, .1); u = Vector((math.cos(a), math.sin(a), 0)); P.append(petal(f'p{g}{i}', c + M @ (u * rad + Z * (.0045 + g * .0016)), M @ (u + Z * up), M @ (Z - u * up), l, w, C(h, .8), cup=.42, thick=.0014, tip=.75, hex2='#17161C'))
    P.append(ell('bud', c + n * .0125, (.0038, .0038, .0050), C('#494858', .85), rot=R, sub=2)); return A('jet', P + [barnacles('bn', m, 5, (.0024, .0042), 6, lambda p, n: p.x < -.014 and p.z < .035 and n.y < .3)], 900)


def seaCoal():
    o = hull('coal', ((-.030, -.017, 0), (-.034, .014, 0), (.004, .022, 0), (.034, .012, 0), (.029, -.018, 0), (-.038, -.012, .024), (-.034, .017, .034), (.008, .025, .040), (.038, .010, .030), (.034, -.016, .028), (-.026, -.010, .056), (-.018, .012, .063), (.012, .014, .066), (.027, .004, .054), (.021, -.009, .055)), C('#26262B', .3), .0022, 2, [('#1D1D24', .85), ('#36363F', .2), ('#2A2A32', .6), ('#41424E', .4), ('#24242B', .8)])
    bv = BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
    def P(u, v, e=.0004): h = bv.ray_cast(Vector((u, -.1, v)), Vector((0, 1, 0))); return h[0] + h[1] * e
    gold = C('#E2B97C', .15); st = [(-.013, .006), (-.008, .022), (.001, .037), (.012, .050)]; S = [K._cr(*(Vector((*st[max(0, min(3, int(t) + j))], 0)) for j in (-1, 0, 1, 2)), t - int(t)) for t in [i * .25 for i in range(12)]] + [Vector((*st[3], 0))]; V, F = [], []
    for i in range(1, len(S) - 1):
        q = S[i]; tg = (S[i] - S[i - 1]).normalized(); sd = Vector((-tg.y, tg.x, 0)); l = .0165 * max(.25, 1 - ((i - 4.0) / 10) ** 2 * 1.7)
        for s in (-1, 1):
            d = (tg * .8 + sd * s).normalized(); w = Vector((-d.y, d.x, 0)) * l * .19; b = len(V); V += [P(*q.xy), P(*(q + d * l * .5 + w).xy), P(*(q + d * l).xy), P(*(q + d * l * .5 - w).xy), P(*(q + d * l * .45).xy, .0016)]; F += [(b + 1, b, b + 4), (b + 2, b + 1, b + 4), (b + 3, b + 2, b + 4), (b, b + 3, b + 4)]
    fr = raw('fern', V, F, gold)
    if _pn(fr)[1][:, 1].mean() > 0: fr.data.flip_normals()
    return A('seaCoal', [o, fr, lock(sweep('stem', [P(*q, .0002) for q in st], [.0016, .0014, .0012, .0008], gold, seg=5, per=3, cap=False)), barnacles('bn', o, 5, (.0024, .0040), 9, lambda p, n: abs(p.x) > .018 and p.y < 0)], 850)


def heartUrchin():
    L = Lump((-.045, -.045, -.03, .045, .045, .035), .001, '#EBDCC4', .12); L.add(Ell((0, .006, 0), (.030, .034, .023)), k=.01)
    for s in (-1, 1): L.add(Ell((s * .016, -.014, 0), (.0215, .023, .021), (0, 0, s * .3)), k=.010)
    L.cut(Tube([(0, -.06, -.006), (0, -.036, .010), (0, -.016, .026)], [.0095, .0075, .003]), '#D3B296', k=.007).cut(Box((0, 0, -.037), (.1, .1, .02), .002), k=.006); L.cut(Ell((.030, .010, .010), (.0085, .010, .009), (0, .6, .3)), '#5B3B34', k=.001)
    o = L.mesh('test', lump=.0008); dab(o, where(lambda x, y, z: sst(-.004, -.018, z), '#B99C7C', .8), mottle('#DCC5A6', 70, .1, .5, .5)); V, F, dots = [], [], []
    for a, l in ((-math.pi / 2, .019), (-.42, .025), (math.pi + .42, .025), (1.0, .023), (math.pi - 1.0, .023)):
        d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); c = Vector((0, .003, .034)); b = len(V); Q = []
        for t, w in ((.10, .0008), (.35, .0042), (.65, .0050), (1.0, .0004)): Q += [c + d * l * t + s * w, c + d * l * t - s * w]
        V += [p + Z * .0010 + g * .0008 for p, g in L.hit(Q, (0, 0, -1))]; F += [(b + 2 * i + 1, b + 2 * i, b + 2 * i + 2, b + 2 * i + 3) for i in range(3)]; dots += [c + d * l * t + s * q * w for t, w in ((.30, .0050), (.52, .0060), (.74, .0056)) for q in (-1, 1)]
    st = raw('petals', V, F, C('#8E6C92', .2))
    if _pn(st)[1][:, 2].mean() < 0: st.data.flip_normals()
    P = [weigh(o, 1.5), st, domes('pores', [(p + n * .0010, n, .0013, .0014) for p, n in L.hit(dots, (0, 0, -1))], C('#5E3F62', .2), seg=4, sink=.4), whelk('ten', (.0275, .010, .009), .0058, '#E5776C', (.8, -.2, .6), '#B8453F')]; move(P, (0, 0, 0), (0, 0, math.pi)); move(P, (0, 0, .036), (1.12, .10, 0)); base = rock('rest', (.004, .020, .013), (.026, .017, .018), C('#7F8189', .1), 6, .3, flat=0.0); dab(base, silt(.6)); return A('heartUrchin', P + [base], 900)


def eggBall():
    r = random.Random(4); c = Vector((0, 0, .037)); it = []; n = 40; ga = math.pi * (3 - 5 ** .5); op = []; R = lambda d: .0275 * (1 + .08 * math.sin(d.x * 3 + 1) + .05 * math.sin(d.y * 4)); D = []
    for i in range(n): z = 1 - 2 * (i + .5) / n; q = math.sqrt(1 - z * z); D.append((Vector((q * math.cos(i * ga), q * math.sin(i * ga), z)) + Vector((r.uniform(-.1, .1), r.uniform(-.1, .1), r.uniform(-.1, .1)))).normalized())
    for i, d in enumerate(D): a = r.uniform(.0082, .0100); p = c + Vector((d.x * 1.12, d.y, d.z)) * R(d); (op if d.y < -.4 and i % 4 == 1 else it).append((p, d, a, a * r.uniform(.8, 1.0), r.choice(('#F0DFB6', '#E3C992', '#F7EBCD', '#D9BA80'))))
    core = lock(ell('core', c, (.0305, .0275, .0275), C('#B08A54', .1), sub=2)); o = domes('eggs', it, C('#EAD6A8', .4), seg=6, seed=2); o2 = domes('open', [(p, d, a * 1.05, h * .9, '#F5E8C8') for p, d, a, h, x in op], C('#EAD6A8', .3), crater='#7A5530', seg=7)
    w = [whelk(f'bw{i}', p + d * h * .35, a * .42, ('#C7603C', '#8F6B9A', '#E3B34A')[i % 3], d, seg=5) for i, (p, d, a, h, x) in enumerate(op)]; return A('eggBall', [core, o, o2, whelk('esc', (.036, -.024, .0040), .0066, '#D06A40', (.75, -.45, .35), '#8E3A22')] + w, 1000)


def goosePlank():
    L = Lump((-.045, -.022, 0, .045, .022, .03), .001, '#A89682', .1); L.add(Box((0, 0, .010), (.040, .0165, .0085), .003)).cut(Ell((.042, .006, .012), (.007, .009, .02), (0, .3, .5)), '#7B6550', k=.003).cut(Ell((-.043, -.010, .010), (.007, .007, .02)), '#7B6550', k=.003)
    o = L.mesh('plank'); dab(o, grain('#6E5946', 0, 190, .7), mottle('#3F9797', 40, .05, .2, .95, 7)); move(o, (0, .006, .002), (.0, .14, .06)); P = [o]; r = random.Random(8)
    for i, (x, y, l, lean, back, s) in enumerate(((-.026, 0, .022, -.85, -.35, .95), (-.013, .004, .034, -.32, .05, 1.2), (.001, -.005, .024, .08, -.70, 1.05), (.010, .006, .040, .20, .15, 1.3), (.023, 0, .027, .70, -.25, 1.1))):
        b = Vector((x, y + .004, .016 - x * .14)); d = Vector((math.sin(lean), math.sin(back) * .8, math.cos(lean))).normalized(); e = b + d * l + Vector((0, 0, -.003)); m = b.lerp(e, .5) + Vector((r.uniform(-.004, .004), -.002, 0)); P.append(lock(sweep(f'st{i}', [b, m, e + d * .002], [.0042 * s, .0034 * s, .0050 * s], C('#5B3426', .45), seg=6, per=2, dents=0, cap=False)))
        f = Vector((0, -1, .15)); f = (f - d * f.dot(d)).normalized(); w = d.cross(f) * (1 if lean >= 0 else -1); B = Matrix((w, -f, d)).transposed()               # local: x to the gape, -y at us, z up the shell
        def sh(nm, pr, hx, g=.45):
            V, F = [], []; k = len(pr); cx, cz = sum(p[0] for p in pr) / k, sum(p[1] for p in pr) / k
            for sg in (-1, 1): b0 = len(V); V += [e + B @ (Vector((p[0], sg * p[2], p[1])) * s) for p in pr] + [e + B @ (Vector((cx, sg * (.0040 if g < .4 else .0066), cz)) * s)]; F += [(b0 + q, b0 + (q + 1) % k, b0 + k) for q in range(k)]
            F += [(q, (q + 1) % k, k + 1 + (q + 1) % k, k + 1 + q) for q in range(k)]; return outward(raw(nm, V, F, C(hx, g)))
        P.append(sh(f'sk{i}', [(px * 1.10, pz * 1.04 - .0004, .0026) for px, pz in ((-.0058, .001), (-.0078, .010), (-.0040, .0205), (.0012, .0245), (.0062, .0165), (.0080, .0070), (.0050, .0005))], '#D9822B', .3)); wh = '#E4ECEE'
        P.append(sh(f'pa{i}', [(-.0050, .0015, .0040), (-.0068, .0100, .0042), (-.0056, .0112, .0045), (.0066, .0088, .0044), (.0072, .0068, .0040), (.0042, .0012, .0036)], wh)); P.append(sh(f'pb{i}', [(-.0058, .0124, .0044), (-.0034, .0196, .0038), (.0012, .0232, .0030), (.0056, .0158, .0036), (.0068, .0104, .0044)], '#CBD9DF'))
        if i == 3: P += [lock(sweep(f'ft{j}', [e + B @ Vector((.006, 0, .022)), e + B @ Vector((.013 + j * .001, -.001, .0265 + j * .0025)), e + B @ Vector((.018 + j * .001, -.002, .0215 + j * .004))], [.0013, .0011, .0008], C('#5A2C40', .3), seg=4, per=2, cap=False)) for j in range(4)]
    return A('goosePlank', P, 950)


def driftHorse():
    L = Lump((-.048, -.02, 0, .048, .02, .09), .001, '#B39A7A', .08); T = Tube
    L.add(T([(.022, 0, .044), (.004, .001, .041), (-.016, 0, .046)], [.0128, .0125, .0140]), k=.004).add(T([(-.014, 0, .048), (-.024, 0, .062), (-.028, -.001, .074)], [.0125, .0092, .0072]), k=.008).add(T([(-.026, 0, .075), (-.036, -.001, .069), (-.0445, -.001, .0605)], [.0082, .0066, .0050]), k=.005)
    L.add(T([(-.026, -.004, .079), (-.0245, -.0055, .0885)], [.0034, .0018]), k=.003).add(T([(-.024, .004, .079), (-.0205, .0055, .0875)], [.0034, .0018]), k=.003)
    for p in ([(-.018, -.006, .040), (-.024, -.0085, .024), (-.0205, -.0085, .012), (-.026, -.009, .002)], [(-.013, .006, .040), (-.008, .0085, .022), (-.012, .009, .012), (-.008, .009, .002)], [(.024, -.006, .040), (.029, -.0085, .026), (.024, -.0085, .013), (.030, -.009, .002)], [(.026, .006, .040), (.020, .0085, .024), (.022, .009, .012), (.016, .009, .002)]): L.add(T(p, [.0082, .0062, .0044, .0050]), k=.005)
    L.add(T([(.006, -.006, .050), (.012, -.012, .062)], [.0045, .0026]), k=.003)
    o = L.mesh('horse', lump=.0008); dab(o, grain('#6E5338', 0, 170, .6), mottle('#DCCDB2', 50, .2, .5, .7, 3), foot('#8C6E4E', .004, .03, .6)); w = C('#6A6428', .35); P = [weigh(o, 1.2)]
    P += [strap(f'm{i}', [(x, 0, z), (x + .006, -.005, z + .001), (x + .010, -.0115, z - .006), (x + .0085, -.013, z - .014)], [.0024, .0032, .0032, .0018], w, up=(.4, -.7, .6), wave=.3, seed=i, step=.007) for i, (x, z) in enumerate(((-.0265, .083), (-.0205, .077), (-.0165, .069)))]; eye = [L.hit([(-.0325, y, .0745)], (0, -y, 0))[0] for y in (-.019, .019)]
    P += [strap(f't{i}', [(.033, 0, .048), (.041 + i * .001, -.002 + i * .002, .046), (.045, -.003 + i * .003, .032), (.041 + i * .004, -.004 + i * .004, .014 + i * .004)], [.0024, .0034, .0034, .0020], w, up=(1, -.3 + .5 * i, .3), wave=.3, seed=i + 5, step=.009) for i in range(2)]; P.append(domes('bl', [((-.0125, -.0110, .0665), (-.3, -1, .3), .0024, .0024), ((.0455, -.0045, .029), (1, -.5, 0), .0026, .0026)], C('#A09A44', .5), seg=5)); P.append(domes('eye', [(p, n, .0026, .0014) for p, n in eye], C('#5A4028', .2), crater='#1C120C', seg=7))
    return A('driftHorse', P + [barnacles('bn', o, 4, (.0024, .0034), 3, lambda p, n: p.x > .01 and n.z > .1 and p.z > .03 and p.y < .004)], 950)


def stopper():
    V, F = [], []; rows = ((.0095, .0455), (.0185, .0535), (.0215, .0640), (.0180, .0755), (.0085, .0835)); m = 8
    for k, (a, z) in enumerate(rows):
        for s in range(m): t = 2 * math.pi * (s + .5 * (k % 2)) / m; V.append(Vector((a * math.cos(t), a * math.sin(t), z)))
    for k in range(len(rows) - 1):
        for s in range(m): t = (s + 1) % m; a, b = k * m, (k + 1) * m; F += ([(a + s, a + t, b + s), (a + t, b + t, b + s)] if k % 2 == 0 else [(a + s, a + t, b + t), (a + s, b + t, b + s)])
    F.append(tuple((len(rows) - 1) * m + s for s in range(m))); pal = [('#8FD3C0', .55), ('#A9E2D0', .4), ('#72BFB0', .6), ('#9BDACA', .45), ('#C4EFE0', .35)]; r = random.Random(4); ball = facets('ball', V, F, C('#8FD0BE', .5), [r.choice(pal) for _ in F])
    ring_ = turn('ring', [(0, .036), (.0095, .036), (.0100, .0400, '#7CC6B5'), (.0150, .0405), (.0158, .0430), (.0145, .0455, '#A9E2D0'), (.0090, .0462), (0, .0465)], C('#7CC6B5', .5), seg=14); seg = 16; r = random.Random(8); V, F, Cc = [], [], []
    prof = [(.031, 0, '#8FCB9C'), (.0315, .009, '#3F8A52'), (.0270, .0165, '#3F8A52'), (.0185, .0235, '#357A48'), (.0165, .030, '#357A48'), (.0168, .0335, '#357A48'), (.0212, .0345, '#57A468'), (.0212, .0395, '#7CC08A'), (.0165, .0402, '#357A48'), (.0120, .038, '#1F4A2C')]; jag = [r.uniform(0, .010) + .006 * max(0, math.sin(s * .8)) for s in range(seg)]
    for k, (a, z, h) in enumerate(prof):
        for s in range(seg): t = 2 * math.pi * s / seg; V.append(Vector((a * math.cos(t), a * math.sin(t), max(z, jag[s] + k * .0012) if k < 3 else z))); Cc.append((h, .6))
    n = len(prof); V += [Vector((p.x * .82, p.y * .82, p.z)) for p in V[:seg]]; Cc += [('#1F4A2C', .4)] * seg; F = [(k * seg + s, k * seg + (s + 1) % seg, (k + 1) * seg + (s + 1) % seg, (k + 1) * seg + s) for k in range(n - 1) for s in range(seg)] + [((s + 1) % seg, s, n * seg + s, n * seg + (s + 1) % seg) for s in range(seg)]
    neck = raw('neck', V, F, C('#3F8A52', .6), Cc); P = [ball, ring_, neck, domes('air', [((-.004, -.0205, .0665), (-.2, -1, .3), .0030, .0012), ((.0045, -.0205, .0605), (.2, -1, -.1), .0017, .0009)], C('#F2FFFA', .95), seg=6)]; move(P, (0, 0, 0), (-.05, .07, 0)); return A('stopper', P + [barnacles('bn', neck, 6, (.0024, .0040), 5, lambda p, n: p.y < 0 and .006 < p.z < .022 and n.z > 0)], 850)


# ================================================================ lost by the old street
def pipeStem():
    cl, dk = '#F0E7D3', '#5E4234'; L = Lump((-.036, -.032, -.002, .036, .034, .058), .0009, cl, .3); L.add(Lathe([(0, .004), (.0100, .006), (.0155, .018), (.0170, .034), (.0155, .046), (0, .049)]), k=.002).add(Tube([(0, .002, .010), (0, .016, .0095), (0, .031, .0105)], [.0072, .0060, .0052]), k=.005).add(Tube([(0, .001, .006), (0, -.001, .0015)], [.0048, .0036]), k=.003)
    f = lambda z: -float(np.interp(z, (.006, .018, .034, .046), (.0100, .0155, .0170, .0155))); L.add(Ell((0, f(.028) - .0014, .0265), (.0040, .0050, .0060), (.3, 0, 0)), k=.0012)
    for q in (-1, 1): L.add(Ell((q * .0072, f(.036) + .0012, .0372), (.0056, .0030, .0020), (0, q * .30, q * .4)), k=.001).cut(Ell((q * .0070, f(.031) + .0006, .0318), (.0026, .0030, .0018)), dk, k=.0006).add(Tube([(q * .0012, f(.021) - .0014, .0205), (q * .0070, f(.020) - .0002, .0195), (q * .0110, f(.022) + .0030, .0225)], [.0026, .0026, .0010]), '#D9C39C', k=.0006)
    L.add(Ell((0, -.0125, .0115), (.0100, .0060, .0085)), '#D9C39C', k=.001).cut(Ell((0, f(.0175) - .0008, .0165), (.0040, .0024, .0011)), dk, k=.0005)
    for x in (-.0052, 0, .0052): L.cut(Tube([(x, -.0180, .0130), (x * .7, -.0165, .0045)], .0009), '#B79C74', k=.0008)
    L.cut(Lathe([(0, .018), (.0118, .022), (.0128, .052), (0, .056)]), '#3A2C26', k=.001).stain(lambda x, y, z: .0455 - z + .002 * np.sin(x * 500), '#7A5A46', .75)
    bowl = L.mesh('bowl', lump=.0002, dents=1, dent=.0003); st = turn('stem', [(.0054, 0), (.0050, .016), (.0046, .034), (.0044, .044, '#FAF5E8'), (.0036, .0455), (.0018, .0452, '#4A3A30'), (0, .042)], C('#EBE0C8', .3), seg=8, loc=(0, .027, .0104), rot=(-math.pi / 2 - .06, 0, 0), jit=.02); P = [weigh(bowl, 2.4), st]; move(P, (0, 0, 0), (0, 0, -.98)); move(P, (-.03, 0, 0))
    ch = turn('bit', [(.0044, 0, '#FAF5E8'), (.0043, .015, '#EBE0C8'), (.0038, .016, '#FAF5E8')], C('#EBE0C8', .3), seg=8, rot=(math.pi / 2, 0, 1.15), loc=(.012, -.018, .0043)); return A('pipeStem', P + [ch, barnacles('bn', st, 4, (.0022, .0032), 3, lambda p, n: n.z > .2)], 900)


def chinaArm():
    skin = '#F6E6DA'; L = Lump((-.026, -.022, 0, .026, .022, .088), .0009, skin, .85)
    L.add(Tube([(-.001, .002, .006), (-.002, .002, .022), (.001, 0, .038), (.0015, 0, .050)], [.0118, .0110, .0088, .0068]), k=.003).add(Ell((.0015, -.0005, .060), (.0100, .0058, .0098)), k=.005)
    for x, l, sp, r, c in ((-.0062, .0130, -.0022, .0026, .000), (-.0018, .0165, -.0004, .0028, -.0012), (.0028, .0160, .0010, .0028, -.0026), (.0070, .0120, .0030, .0025, -.0052)): L.add(Tube([(x + .001, 0, .064), (x + .001 + sp * .6, -.0010 + c * .4, .064 + l * .6), (x + .001 + sp, -.0022 + c * 1.6, .066 + l)], [r * 1.05, r, r * .82]), k=.0012)
    L.add(Tube([(-.0060, -.002, .054), (-.0125, -.0050, .0600), (-.0145, -.0075, .0675)], [.0040, .0034, .0026]), k=.003); L.add(Cyl((-.001, .002, .004), .0135, .0035, .0016), k=.002).cut(Tor((-.0012, .002, .0108), .0126, .0017), '#D9BFAE', k=.001)
    L.stain(lambda x, y, z: .073 - z, '#EFA79A', .55, .85, .008).stain(Ball((.001, -.008, .057), .006), '#F0B2A4', .5, .85, .004).stain(Ball((-.004, -.009, .024), .006), '#F2BDAF', .45, .85, .006); o = L.mesh('arm', lump=.0003, dents=1, dent=.0005); dab(o, foot('#D2B79C', .001, .010, .5))
    M = lambda q: L.snap(q, .0004); crack = tube('crack', M([(.004, -.02, .046), (.0015, -.02, .040), (.0045, -.02, .034), (.0020, -.02, .029), (.0055, -.02, .023), (.010, -.015, .020)]), .0006, C('#8A6A5A', .2), seg=3, step=.006); bl = C('#4F7FA6', .3); w = .0505; P = [weigh(o, 1.5), crack, ringt('rib', (.0014, 0, w), (.0084, .0082), .0021, bl, n=12, seg=5), ell('kn', (.0040, -.0090, w), .0026, bl, sub=2)]
    for q, l in ((-1, .0125), (1, .0120)): P.append(petal(f'bow{q}', (.0040, -.0090, w), (q, -.15, .45), (0, -1, .1), l, .0095, bl, cup=.3, thick=.0014, tip=.8, hex2='#38617F'))
    P += [strap('rt1', [(.0040, -.0098, w), (.0065, -.0125, w - .008), (.0060, -.0128, w - .017)], .0022, bl, up=(0, -1, 0)), strap('rt2', [(.0040, -.0098, w), (.0015, -.0120, w - .007), (.0020, -.0135, w - .013)], .0022, bl, up=(0, -1, 0)), barnacles('bn', o, 4, (.0020, .0032), 5, lambda p, n: p.z < .020 and n.z > -.3)]; return A('chinaArm', P, 900)


def brassKey():
    L = Lump((-.020, -.008, -.005, .016, .008, .090), .0008, BRASS, .6)
    for x, z in ((-.0085, .0665), (.0085, .0665), (0, .0800)): L.add(Tor((x, 0, z), .0066, .0025, (math.pi / 2, 0, 0)), k=.0015)
    L.add(Tube([(0, 0, .060), (0, 0, .005)], .0036), k=.0015).add(Ell((0, 0, .0575), (.0062, .0058, .0030)), k=.001).add(Ell((0, 0, .0505), (.0050, .0048, .0018)), k=.001).add(Ell((0, 0, .0005), (.0040, .0040, .0030)), k=.001)
    L.add(Plate([[(0, .004), (-.0170, .003), (-.0178, .0105), (-.0122, .0110), (-.0122, .0140), (-.0178, .0145), (-.0174, .0245), (0, .0240)]], .0024, .0006), k=.0008).cut(Box((-.0066, 0, .0140), (.0013, .01, .0040), .0005), k=.0006)
    o = L.mesh('key', wear=('#F4C968', '#4F9A86', .0022, .9), lump=.0003, dents=1, dent=.0004); dab(o, mottle('#4F9A86', 75, .15, .4, .95, 3, .1)); P = [weigh(o, 1.4)]; bl = C('#E0675C', .1)
    P += [ringt('rl', (.0105, 0, .0620), (.0046, .0052), .0018, bl, rot=(0, .8, 0), n=8, seg=4), strap('r1', [(.0098, -.003, .0640), (.0150, -.007, .0600), (.0230, -.007, .0640), (.0330, -.006, .0600)], [.0026, .0032, .0034, .0036], bl, up=(0, -1, .2), wave=.3), strap('r2', [(.0098, -.003, .0640), (.0150, -.0080, .0540), (.0240, -.0085, .0530)], [.0024, .0030, .0032], bl, up=(.2, -1, 0), wave=.3)]
    move(P, (-.030, -.006, .0100), (-.16, .98, 0)); m = rock('lump', (.014, .008, .012), (.025, .018, .017), C('#7A7468', .1), 4, .4, flat=0.0); dab(m, mottle('#A8623A', 60, .05, .4, .75, 2), silt(.45)); return A('brassKey', P + [m, barnacles('bn', m, 7, (.0026, .0044), 5, lambda p, n: p.y < .006 and n.z > -.1), barnacles('bk', o, 2, (.0020, .0026), 8, lambda p, n: n.y < -.5 and p.x < .0)], 900)


def slate():
    w, h = .034, .030; wd = C('#B08354', .1); S = slab('sl', (0, 0, h + .004), (2 * w, .0044, 2 * h), C('#48525E', .25), bev=.0008, jit=.004); F = [slab('f0', (.001, 0, .0055), (.080, .0085, .0090), wd, bev=.0018, seed=1), slab('f1', (-w - .0005, .0002, .035), (.0090, .0080, .0630), wd, bev=.0018, seed=2), slab('f2', (w + .001, 0, .027), (.0088, .0082, .0455), wd, bev=.0018, seed=3), slab('f3', (-.011, 0, .0650), (.0590, .0082, .0088), wd, (0, .02, 0), bev=.0018, seed=4)]
    dab(F, grain('#6B4A2C', 0, 160, .5), foot('#6F7A4A', 0, .02, .5)); ck = C('#F3F0E6', .0); M = plane((0, -.0024, 0)); D = lambda n, p: decal(n, p, M, ck, .0007); P = [S] + F
    for i, (x, s) in enumerate(((-.0165, 1.08), (-.0005, .92), (.0135, .80))):
        z0 = .0150; P += [D(f'bd{i}', [(x - .0048 * s, z0), (x + .0048 * s, z0), (x + .0008, z0 + .0125 * s), (x - .0008, z0 + .0125 * s)]), D(f'hd{i}', disc2(.0040 * s, 7, (x, z0 + .0160 * s), .2)), D(f'la{i}', line2([(x - .0022 * s, z0 + .001), (x - .0026 * s, z0 - .0050)], .0008)), D(f'lb{i}', line2([(x + .0022 * s, z0 + .001), (x + .0026 * s, z0 - .0050)], .0008))]
    P += [D('h1', line2([(-.0150, .0245), (-.0085, .0215), (-.0018, .0240)], .0008)), D('h2', line2([(.0010, .0240), (.0065, .0212), (.0125, .0232)], .0008)), D('h0', line2([(-.0180, .0245), (-.0245, .0290)], .0008)), D('h3', line2([(.0150, .0230), (.0205, .0265)], .0008)), D('sun', disc2(.0050, 9, (.0165, .0500)))] + [D(f'ry{i}', line2([(.0165 + .0066 * math.cos(a), .0500 + .0066 * math.sin(a)), (.0165 + .0098 * math.cos(a), .0500 + .0098 * math.sin(a))], .0007)) for i, a in enumerate([k * 6.283 / 7 + .3 for k in range(7)])]
    P += [D('gr', line2([(-.027, .0092), (-.010, .0100), (.008, .0092), (.026, .0098)], .0007))]; bn = barnacles('bn', F, 6, (.0022, .0038), 7, lambda p, n: n.y < -.5 or n.z > .7); P.append(bn); move(P, (0, 0, 0), (-.30, 0, .03)); b = rock('pb', (-.004, .026, .015), (.026, .013, .018), C(ROCK, .1), 5, .3, flat=0.0); pen = lock(sweep('pen', [(.012, -.020, .0030), (.040, -.013, .0032)], [.0030, .0026], C('#6A7480', .2), seg=6, per=1)); cord = tube('cord', [(.038, -.008, .010), (.044, -.012, .003), (.046, -.016, .0025), (.039, -.0145, .0060), (.036, -.013, .0035)], .0010, C('#D9C9A6'), seg=4, step=.004); return A('slate', P + [b, pen, cord], 900)


def thimble():
    m = C('#AEB2B4', .7); prof = [(.0215, .010, '#4A4640', .3), (.0250, .001, '#C9CCCC', .7), (.0278, .0010), (.0284, .0040), (.0262, .0058, '#A9A69E'), (.0256, .0070, '#3E6FA0', .7), (.0246, .0170, '#A9A69E', .6), (.0250, .0185, '#CDD0D0', .7), (.0242, .0205, '#A6ABAE', .65), (.0226, .0340), (.0204, .0455), (.0170, .0530), (.0100, .0580), (0, .0595)]
    b = turn('body', prof, m, seg=16, jit=.004, oval=.03, cap=False); it = []; fl = []
    def on(a, z): k = [(q[0], q[1]) for q in prof[8:]]; i = next(j for j in range(len(k) - 1) if k[j][1] <= z <= k[j + 1][1]); t = (z - k[i][1]) / (k[i + 1][1] - k[i][1]); r = mixc(k[i][0], k[i + 1][0], t); sl = (k[i][0] - k[i + 1][0]) / (k[i + 1][1] - k[i][1]); n = Vector((math.cos(a), math.sin(a), sl)).normalized(); return Vector((r * math.cos(a), r * math.sin(a), z)), n
    for j, (z, n) in enumerate(((.0265, 12), (.0335, 12), (.0405, 11), (.0470, 9), (.0530, 7))):
        for i in range(n): p, nn = on(2 * math.pi * (i + .5 * (j % 2)) / n + .1, z); it.append((p, nn, .0023 - j * .0001))
    P = [b, marks('dim', it, C('#5E6266', .3), 5, .0004)]
    for i in range(9): a = 2 * math.pi * i / 9 + .3; c = Vector((.0252 * math.cos(a), .0252 * math.sin(a), .0120 + .0010 * math.sin(i * 2))); n = Vector((math.cos(a), math.sin(a), .06)); fl.append((c, n, .0036, '#F5EBD8' if i % 3 else '#F0A79C')); fl.append((c + n * .0005, n, .0014, '#E9B63E'))
    P.append(marks('fl', fl, C('#F5EBD8', .6), 5, .0006, .15)); red = C('#C8413A', .15); th = [(.0262 * math.cos(a), .0262 * math.sin(a), .0225 + .0007 * i) for i, a in enumerate([-2.6 + .6 * k for k in range(8)])]; P += [tube('th', th + [(.031, .016, .012), (.036, .004, .0015), (.041, -.010, .0012), (.034, -.020, .0012)], .0011, red, seg=3, step=.008), lock(sweep('nd', [(.038, -.027, .0016), (.012, -.037, .0016)], [.0014, .0007], C('#A5512E', .4), seg=5, per=1))]
    return A('thimble', P + [barnacles('bn', b, 4, (.0028, .0044), 4, lambda p, n: p.z < .02 and p.x < -.006 and p.y < 0 and n.z > -.2)], 900)


def spectacles():
    br = C(BRASS, .6); hx = [BRASS, '#E2B357', '#5FA08C', '#C48F38']; z = .0215; P = [ringt(f'rim{s}', (s * .0232, 0, z), (.0185, .0190), .0025, br, (math.pi / 2, 0, s * .06), n=16, seg=6, hexes=hx) for s in (-1, 1)]
    P += [tube('nose', [(-.0062, -.0005, z + .006), (0, -.0022, z + .0115), (.0062, -.0005, z + .006)], .0024, br, seg=6, step=.004)]
    for s in (-1, 1): P += [tube(f'arm{s}', [(s * .0415, .0005, z + .003), (s * .0425, .012, z + .004), (s * .0400, .034, z + .001), (s * .0385, .047, z - .010), (s * .0380, .050, z - .0205)], [.0024, .0022, .0021, .0024, .0028], br, seg=5, step=.008, hexes=hx), ell(f'hin{s}', (s * .0418, 0, z + .003), (.0034, .0032, .0036), br, sub=1)]
    V = [Vector((.0232 + .0170 * math.cos(a), .0004, z + .0175 * math.sin(a))) for a in [i * math.pi / 8 for i in range(16)]]; g = raw('lens', V + [v + Vector((0, .0014, 0)) for v in V] + [Vector((.0232, -.0022, z)), Vector((.0232, .0034, z))], [((i + 1) % 16, i, 32) for i in range(16)] + [(i + 16, (i + 1) % 16 + 16, 33) for i in range(16)], glass('#A9DDD6')); M = plane((.0232, -.0022, z)); P.append(g); ck = C('#EAF6F2', .6)
    P += [decal(f'ck{i}', line2(q, .0006), M, ck, .0005) for i, q in enumerate((((-.005, .003), (.004, .009), (.009, .014)), ((-.005, .003), (-.012, .006), (-.0155, .005)), ((-.005, .003), (-.004, -.007), (.001, -.016)), ((-.004, -.007), (-.010, -.012))))]
    c = Vector((-.0245, -.0035, .0165)); arms = []; st = Lump((-.05, -.016, -.002, -.002, .012, .045), .0009, '#E8813A', .2); st.add(Ell(tuple(c), (.0075, .0045, .0075)), k=.002)
    for i, (dx, dz, l, by) in enumerate(((-.35, 1, .0215, .003), (.80, .62, .0190, .003), (.90, -.55, .0185, -.003), (-.05, -1, .0150, -.006), (-.98, .02, .0170, .003))): d = Vector((dx, 0, dz)).normalized(); st.add(Tube([c, c + d * l * .55 + Vector((0, -.0014, 0)), c + d * l + Vector((0, by, 0))], [.0056, .0044, .0018]), k=.003)
    so = st.mesh('star', lump=.0004); bp = [c + Vector((dx, 0, dz)).normalized() * q + Vector((0, -.012, 0)) for dx, dz in ((-.35, 1), (.80, .62), (.90, -.55), (-.05, -1), (-.98, .02)) for q in (.005, .010, .0145)]; P += [weigh(so, 1.2), domes('bmp', [(p, n, .0010, .0010) for p, n in st.spot(bp, .0003)], C('#FBD9A4', .2), seg=4)]
    P.append(barnacles('bn', P[1], 3, (.0022, .0034), 3, lambda p, n: p.z > .030)); return A('spectacles', P, 900)


def cup():
    bl, cr = '#3F6FA6', '#F3EAD8'; prof = [(.0175, 0, '#CDBB9A', .2), (.0190, .0030, cr, .75), (.0170, .0055, bl, .75), (.0178, .0068, cr, .75), (.0255, .0140), (.0312, .0260), (.0335, .0400), (.0345, .0470, bl, .75), (.0352, .0515, cr, .75), (.0342, .0530), (.0322, .0515, bl, .7), (.0314, .0480, cr, .7), (.0295, .0360)]
    b = turn('cup', prof, C(cr, .75), seg=16, jit=.004, oval=.02, cap=True); a0 = -1.05
    for v in b.data.vertices:
        d = abs((math.atan2(v.co.y, v.co.x) - a0 + math.pi) % (2 * math.pi) - math.pi)
        if v.co.z > .040 and d < .42: v.co.z -= (.0125 if d < .2 else .006) * sst(.040, .050, float(v.co.z))
    w = turn('pool', [(.0300, .0362), (.020, .0366, '#3E9A93', .95), (0, .0368, '#2F7F80', .95)], C('#6FC0B0', .95), seg=14, cap=False); P = [b, w]; c = Vector((-.004, .002, .036)); red = '#C23A34'; P.append(turn('an', [(.0070, 0, red, .6), (.0062, .0035), (.0040, .0045, '#7E1E22'), (0, .0040)], C(red, .6), seg=8, loc=c)); r = random.Random(2)
    for i in range(8): a = i * .785; l = r.uniform(.0085, .0110); u = Vector((math.cos(a), math.sin(a), 0)); P.append(tube(f'te{i}', [c + u * .0045 + Z * .0035, c + u * l * .8 + Z * .0085, c + u * (l + .001) + Z * .0110], [.0021, .0016, .0012], C('#E8776A' if i % 2 else '#D9584E', .5), seg=4, step=.009))
    for k, a in enumerate((-2.55, -1.62, -.62, .5, 1.6, 2.6)):                                                         # a ring of painted fish
        def at_(u, v): z = .0270 + v; q = a + u / .031; rr = float(np.interp(z, [.0140, .0260, .0400], [.0255, .0312, .0335])) * 1.012 + .0005; return Vector((rr * math.cos(q), rr * math.sin(q), z))
        O = [(-.0090, .0045), (-.0055, .0004), (-.0015, .0036), (.0035, .0036), (.0080, 0), (.0035, -.0036), (-.0015, -.0036), (-.0055, -.0004), (-.0090, -.0045)]; V = [at_(*q) for q in O]; P.append(raw(f'fi{k}', V, [(0, 1, 8), (1, 7, 8), (1, 2, 6, 7), (2, 3, 5, 6), (3, 4, 5)], C(bl, .75)))
        if _pn(P[-1])[1][:, :2].mean(0) @ np.array([math.cos(a), math.sin(a)]) < 0: P[-1].data.flip_normals()
    for z in (.0400, .0170): rr = float(np.interp(z, [.0140, .0260, .0400], [.0255, .0312, .0335])); P.append(hull(f'stub{z}', [(rr - .003, -.0045, z - .004), (rr - .003, .0045, z - .004), (rr - .003, -.0045, z + .004), (rr - .003, .0045, z + .004), (rr + .0062, -.0030, z - .002), (rr + .0050, .0030, z - .0025), (rr + .0040, -.0028, z + .0028), (rr + .0066, .0026, z + .0022)], C('#E3D3B4', .1), .001, 1))
    move(P, (0, 0, 0), (0, 0, -.55)); return A('cup', P + [barnacles('bn', b, 4, (.0026, .0042), 6, lambda p, n: p.z < .018 and p.y < .01 and p.z > .005)], 950)


def shopWeight():
    ir = '#4A4A50'; prof = [(.0285, 0, '#6B4030', .1), (.0312, .0030, ir, .35), (.0312, .0085), (.0288, .0105, '#8A4A30', .15), (.0268, .0115, ir, .35), (.0262, .0330), (.0270, .0345, BRASS, .6), (.0268, .0385, ir, .35), (.0235, .0430), (.0130, .0465), (.0085, .0490, '#B4823A', .6), (.0078, .0525), (.0120, .0555, '#E9BE5E', .8), (.0142, .0610), (.0125, .0665), (.0070, .0695), (0, .0702)]
    b = turn('wt', prof, C(ir, .35), seg=13, jit=.006); dab(b, mottle('#8E4A2C', 70, .15, .4, .75, 3, .05), lambda p, n, c: np.where((p[:, 2] > .0485)[:, None], _getc(b), c), where(lambda x, y, z: sst(.4, .9, np.sin(x * 260) * np.cos(y * 230)) * ((z > .0465) & (z < .0545)), '#4F9A86', .9, .1))
    M = plane((0, -.0262, 0)); P = [b] + [domes('pips', [((x, -math.sqrt(.0265 ** 2 - x * x), .0225), (x * 30, -1, 0), .0038, .0016) for x in (-.0105, 0, .0105)], C('#E2B357', .65), seg=7, jit=.03)]
    P.append(barnacles('bn', b, 8, (.0028, .0052), 8, lambda p, n: p.x > .002 and p.z < .036 and p.y < .02 and n.z > -.3)); pup = turn('pup', [(.0090, 0, '#6B4030', .1), (.0098, .0015, ir, .35), (.0085, .0040), (.0082, .0110), (.0040, .0135), (.0028, .0150, '#E9BE5E', .8), (.0046, .0175), (.0024, .0200), (0, .0203)], C(ir, .35), seg=8, loc=(-.036, -.014, 0)); return A('shopWeight', P + [pup], 800)


def shoeSole():
    O = [(-.0125, .0040), (-.0060, -.0006), (.0065, -.0004), (.0125, .0050), (.0122, .0180), (.0105, .0300), (.0150, .0450), (.0170, .0600), (.0130, .0760), (.0030, .0845), (-.0080, .0810), (-.0145, .0680), (-.0150, .0520), (-.0105, .0360), (-.0110, .0180)]; O = [(x * 1.18, z) for x, z in O]; ol = loop(O, 4); hole = loop([(.0010 + .0062 * math.cos(a) * (1 + .2 * math.sin(a * 3)), .0600 + .0078 * math.sin(a)) for a in [i * 6.283 / 7 for i in range(7)]], 3)
    L = Lump((-.024, -.008, -.003, .024, .008, .087), .0009, '#6B4228', .25); L.add(Plate([ol, hole], .0028, .0010), k=.001); heel = [(x * .97, z * .97 + .0004) for x, z in ol if z < .0235]; L.add(at(Plate(heel, .0028, .001), (0, -.0045, 0)), '#54321E', k=.0008); L.push(lambda x, y, z: .0004 * np.sin(z * 900 + x * 80))
    o = L.mesh('sole', wear=('#A8754A', '#3A2216', .003, .7), lump=.0006); dab(o, mottle('#8D5C38', 50, .1, .4, .6, 5), where(lambda x, y, z: sst(.013, .006, np.hypot(x, z - .06)), '#B98A5C', .7))
    C2 = lambda t: Vector((*K._cr(*(Vector((*O[(int(t) + j) % 15], 0)) for j in (-1, 0, 1, 2)), t % 1)[:2], 0)); nl = []; 
    for i in range(26): q = C2(i * 15 / 26 + .1); c = Vector((.001, .042, 0)); m = q + (Vector((q.x * .4, c.y, 0)) - q).normalized() * .0036; nl.append(((m.x, -.0078 if m.y < .0235 else -.0026, m.y), (0, -1, 0), .0015, .0016, ('#E2B357', '#5FA08C', '#C08A3C')[i % 3]))
    nl += [((x, -.0076, z), (0, -1, 0), .0016, .0016, '#C08A3C') for x, z in ((-.004, .010), (.005, .009), (.0005, .016))]; ht = [(0, .0495), (.0062, .0560), (.0092, .0620), (.0072, .0672), (.0030, .0682), (0, .0650), (-.0032, .0688), (-.0078, .0668), (-.0090, .0610), (-.0058, .0552)]; ht = [(x * 1.12 + .001, (z - .06) * 1.12 + .060) for x, z in ht]
    P = [weigh(o, 1.3), domes('nl', nl, C('#C08A3C', .6), seg=5), decal('heart', ht, plane((0, -.0032, 0)), C('#D0493F', .05), .0012)]; stc = [((x * .86 + .0002, -.0044, (z - .06) * .86 + .06), (0, -1, 0), .0011, .0010) for x, z in ht]; P.append(domes('stc', stc, C('#F3E6C8'), seg=4))
    for q in P:                                                                                                       # the toe curls up
        for v in q.data.vertices: t = max(0, v.co.z - .030); v.co.y += -t * t * 5.2 + v.co.x ** 2 * 6
    move(P, (0, 0, .004), (-.42, .10, 0)); m = rock('pb', (-.003, .026, .014), (.021, .014, .018), C('#7C7F86', .1), 9, .3, flat=0.0); wd = wrack('wr', (.012, -.004, .002), 4, .030, 3, a0=-2.4, spread=2.6); return A('shoeSole', P + [m, barnacles('bn', o, 4, (.0022, .0038), 5, lambda p, n: n.y < -.4 and p.z > .055)] + wd, 950)


def spoon():
    sv = '#A3A8AD'; L = Lump((-.046, -.022, 0, .040, .022, .082), .0009, sv, .7); c = (-.026, -.002, .0125); R = (.34, .22, .15)
    L.add(at(Ell((0, 0, 0), (.0205, .0150, .0085)), c, R)).cut(at(Ell((0, 0, .0034), (.0182, .0128, .0088)), c, R), '#9A9C9E', k=.001).cut(at(Box((0, 0, .013), (.03, .03, .0108), .0005), c, R), k=.001)
    P0 = [(-.0085, .000, .0092), (.004, .001, .0075), (.018, .001, .016), (.0275, .0005, .034), (.0245, 0, .053), (.0100, -.001, .0620), (-.0020, -.002, .0530), (.0010, -.0035, .0430), (.0095, -.004, .0425)]; L.add(Tube(P0, [.0032, .0027, .0026, .0027, .0028, .0030, .0032, .0034, .0040], flat=(1, 1.35)), k=.003).add(Ell((.0130, -.0045, .0450), (.0068, .0042, .0062), (0, .6, 0)), k=.002)
    o = L.mesh('spoon', wear=('#D9DCDC', '#4A4844', .0025, .8), lump=.0003, dents=1, dent=.0004); dab(o, mottle('#6B6A66', 65, .1, .4, .75, 4)); sp = L.spot([(.0130 + .0052 * math.cos(a), -.03, .0450 + .0048 * math.sin(a)) for a in (.1, .7, 1.3, 1.9)]); P = [weigh(o, 1.5)]
    P += [ell('sand', (-.0262, -.0018, .0088), (.0130, .0090, .0050), C('#E0C492'), sub=2, rot=R), lock(ell('prl', (-.0290, -.0030, .0165), .0052, C('#F6EEE6', .95), sub=2)), lock(ell('pr2', (-.0210, .0015, .0150), .0028, C('#F2D9D0', .95), sub=1)), domes('sc', [(p, n, .0013, .0011) for p, n in sp], C('#8D8C88', .5), seg=4)]
    P += wrack('wr', (.026, .002, .012), 3, .026, 5, a0=-1.8, spread=2.2) + [barnacles('bn', o, 5, (.0020, .0034), 3, lambda p, n: p.x > .008 and p.z > .010 and p.z < .06)]; return A('spoon', P, 850)


def inkwell():
    b, d = '#2F55A0', '#1E3570'; V = [(x * q, y * q, z) for z, q in ((0, .0275), (.0030, .0290), (.0250, .0285), (.0335, .0170)) for x, y in ((-1, -.42), (-.42, -1), (.42, -1), (1, -.42), (1, .42), (.42, 1), (-.42, 1), (-1, .42))]; o = hull('well', V, C(b, .85), .0020, 1, [(b, .85), ('#3C68B8', .8), ('#28488C', .9), ('#4676C4', .75), (d, .85)])
    nk = turn('neck', [(.0150, .031, b, .85), (.0128, .0365), (.0126, .0410), (.0170, .0425, '#5C8CD4', .8), (.0176, .0460), (.0150, .0480), (.0100, .0470, '#15121E', .95), (.0092, .0430), (0, .0425)], C(b, .85), seg=14, cap=False); P = [o, nk]; ink = C('#1B1530', .95)
    P += [tube('run', [(.0085, -.0130, .0475), (.0115, -.0165, .0440), (.0120, -.0185, .0350), (.0135, -.0275, .0250), (.0140, -.0292, .0140)], [.0030, .0024, .0022, .0026, .0036], ink, seg=6, step=.006), turn('pud', [(.0070, 0), (.0062, .0012), (0, .0018)], ink, seg=8, loc=(.0175, -.0360, 0), oval=.2), tube('quill', [(-.002, .001, .040), (.006, .003, .062), (.017, .004, .083)], [.0016, .0015, .0010], C('#F1E3C4', .4), seg=5, step=.010)]
    f = lambda t: Vector((.0045 + .0275 * t ** 1.05, .003 + .003 * t, .058 + .043 * t)); wh, gy = '#F4EFE4', '#9BA3AB'
    for q in (-1, 1):
        V, F, Cc = [], [], []; n = 7
        for i in range(n + 1): t = i / n; c = f(t); dr = (f(min(1, t + .01)) - f(max(0, t - .01))).normalized(); s = Vector((-dr.z, 0, dr.x)) * q; w = (.0078 if q > 0 else .0052) * math.sin(math.pi * min(1, .12 + t * .80)) ** .7 * (.55 if i in (3, 5) and q > 0 else 1); V += [c + Vector((0, -.0009, 0)), c + s * w - dr * w * .55 + Vector((0, .0016 * q, 0)), c + Vector((0, .0010, 0))]; h = gy if t > .62 else wh; Cc += [(h, .1), (h, .1), (h, .1)]
        for i in range(n): a = i * 3; F += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
        F += [(0, 2, 1), (n * 3, n * 3 + 1, n * 3 + 2), *[(i * 3 + 2, i * 3, i * 3 + 3, i * 3 + 5) for i in range(n)]]; P.append(outward(raw(f'vn{q}', V, F, C(wh, .1), Cc)))
    return A('inkwell', P + [barnacles('bn', o, 6, (.0028, .0048), 6, lambda p, n: p.z < .024 and p.x < 0 and p.y < .01 and n.z > -.2)], 850)


def clapper():
    ir = '#6A4636'; prof = [(0, -.012, '#8A5238', .1), (.0060, -.0115), (.0076, -.0080, ir, .25), (.0068, -.0020), (.0100, .0020), (.0168, .0080, '#8A5238', .1), (.0192, .0140, '#C9A878', .75), (.0192, .0200, '#8A5238', .1), (.0165, .0270, ir, .25), (.0095, .0330), (.0062, .0380), (.0052, .0560), (.0048, .0720, '#7A4A34', .2), (.0060, .0755), (.0040, .0790)]
    b = turn('rod', prof, C(ir, .25), seg=12, jit=.012, oval=.03); dab(b, mottle('#4F9A86', 60, .28, .5, .85, 5), lambda p, n, c: _lay(c, '#B4602F', sst(.05, .5, nz(p, 90, 7)) * .6 * (c[:, 3] < .7))); eye = ringt('eye', (0, 0, .0865), (.0092, .0092), .0036, C('#7A4A34', .2), (math.pi / 2, 0, 0), n=12, seg=6, hexes=['#7A4A34', '#94583A', '#6A4636']);
    P = [b, eye]; Q = Euler((0, 0, 1.18)).to_matrix() @ Euler((-.18, 0, 0)).to_matrix(); d = (Q @ Vector((0, -1, 0))).normalized()
    move(P, (0, 0, 0), (math.pi / 2, 0, 0)); move(P, (0, 0, 0), Q.to_euler()); rest(P); q = Vector([float(v) for v in _pn(eye)[0].mean(0)]) - d * .0225
    rg = C('#EBC052', .05); side = d.cross(Z).normalized(); P.append(ringt('tie', q, (.0074, .0074), .0032, rg, Vector((0, 0, 1)).rotation_difference(d).to_euler(), n=9, seg=5, hexes=['#EBC052', '#D2A43C'])); k = q + side * .006 + Z * .004; P.append(ell('knot', k, (.0056, .0050, .0048), rg, sub=2))
    def rag(a0, l, w): 
        g = Vector((k.x, k.y, 0)); u = (side * math.cos(a0) + d * math.sin(a0)).normalized(); v = Vector((-u.y, u.x, 0)); zz = k.z
        def f(s, t): r_ = .002 + l * t; x = (s - .5) * w * (.35 + .9 * t); return g + u * r_ + v * x + Z * max(.0016, zz * (1 - t * 1.5) + .0032 * math.sin(s * 9 + t * 4) * (.4 + t) + .002)
        return cloth(f'rg{a0}', f, 4, 4, rg, .0018, lambda i, j: '#C08E2E' if j == 4 or i in (0, 4) else '#7FA878' if (i, j) == (2, 2) else '#F0CC66')
    P += [rag(-.55, .034, .026), rag(.45, .027, .022)]; return A('clapper', P + [barnacles('bn', b, 5, (.0024, .0040), 11, lambda p, n: n.z > -.1)], 900)


# ================================================================ from somewhere else
def messageBottle():
    gl = glass('#5FB58A'); prof = [(0, .003), (.0150, .0005), (.0185, .0030), (.0190, .0080), (.0188, .0490), (.0160, .0565), (.0095, .0640), (.0078, .0710), (.0078, .0810)]
    b = turn('bot', prof, gl, seg=12, jit=.004, oval=.01, cap=False); ck = turn('cork', [(.0066, .074, '#B98652'), (.0068, .0855), (.0082, .0875, '#D2A36C'), (.0080, .0935), (.0050, .0948), (0, .0950)], C('#C4935C', .05), seg=9, jit=.03); lip = turn('lip', [(.0090, .0780), (.0116, .0790, '#3E9A72', .8), (.0122, .0845, '#7CCBA4', .8), (.0100, .0862), (.0070, .0862)], C('#3E9A72', .8), seg=12, jit=.004, oval=.01, cap=False); bt = turn('base', [(0, .0010), (.0148, .0002), (.0186, .0028), (.0186, .0050, '#3E9A72', .8), (.0120, .0055), (0, .0055)], C('#3E9A72', .8), seg=12, jit=.004)
    pp = turn('scroll', [(0, .0135, '#C9AE7E'), (.0035, .0125), (.0045, .0125, '#F4E8CB'), (.0070, .0125, '#C9AE7E'), (.0082, .0125, '#F4E8CB'), (.0084, .0330), (.0080, .0560), (.0062, .0565, '#C9AE7E'), (0, .0555)], C('#F4E8CB', .05), seg=10, loc=(.002, 0, 0), rot=(0, .05, 0), jit=.02, oval=.05, cap=False); red = C('#CF3F35', .2)
    P = [b, ck, lip, bt, pp, ringt('rib', (.0036, 0, .034), .0090, .0020, red, (0, .05, 0), n=9, seg=4)]; move(P, (0, 0, 0), (0, math.pi / 2, 0)); bow = Vector((.0340, -.0010, .0062))
    P += [petal(f'bw{q}', bow, (q, -.5, .30), (0, -.6, 1), .0105, .0080, red, cup=.3, thick=.0012, tip=.8) for q in (-1, 1)]; rm = [ell('sand', (.026, 0, -.0138), (.0215, .0105, .0036), C('#E6CB9A'), sub=2), whelk('sh', (.043, -.003, -.0118), .0026, '#E98A76', (.3, -.4, 1), '#B85544', seg=6)]; P += rm
    bn = barnacles('bn', b, 4, (.0028, .0046), 12, lambda p, n: p.x < .05 and p.y < .004 and n.z < .75 and n.z > -.6 and (p.x < .018 or p.z < -.006)); P.append(bn); move(P, (0, 0, .020), (0, -.10, .30)); P += wrack('wr', (.034, .004, .002), 3, .030, 4, a0=-1.0, spread=2.6); return A('messageBottle', P, 1000)


def glassFloat():
    R = .0330; c = Vector((0, 0, R + .003)); g = turn('gl', [(0, -R)] + [(R * math.cos(a), R * math.sin(a)) for a in [(-3 + i) * .42 for i in range(7)]] + [(0, R)], glass('#4FB6A8'), seg=14, loc=c, jit=0, oval=.01, cap=False); w = Lump((-.035, -.035, -.035, .035, .035, .01), .0014, '#2E8F92', .95); w.add(Ball((0, 0, 0), .0290), k=.001).cut(at(Box((0, 0, .030), (.06, .06, .0375), .0005), (0, 0, 0), (.10, -.14, 0)), '#6CC7BC', k=.001, gloss=.95); wt = w.mesh('sea', lump=.0002, dents=0); move(wt, c); rp = '#C99B5E'; P = [g, weigh(wt, .7)]; q = R + .0016; r = random.Random(6)
    n = 5; lev = [(-.98, 0), (-.50, .5), (.10, 0), (.66, .5), (.97, 0)]                                       # diamond net, knotted
    def nd(k, i): z, o = lev[k]; a = 2 * math.pi * (i + o) / n + .25 + math.sin(i * 2 + k) * .05; s = math.sqrt(1 - z * z); return Vector((s * math.cos(a), s * math.sin(a), z))
    for k in range(4):
        for i in range(n):
            for j in ((0, 1) if lev[k + 1][1] < .25 else (0, -1)): a, b = nd(k, i), nd(k + 1, i + j); m = (a + b).normalized(); P.append(tube('nt', [c + a * q, c + m * q * 1.004, c + b * q], .0017, C(rp, .05), seg=3, step=.022, cap=False, hexes=[rp, '#A87C45', '#DDB67C']))
    P.append(domes('kn', [(c + nd(k, i) * R, nd(k, i), .0040, .0044) for k in (1, 2, 3) for i in range(n)], C('#D9AE72', .05), seg=4)); P += [ringt('top', c + Z * (q + .0015), .0062, .0024, C(rp, .05), n=8, seg=5, hexes=[rp, '#A87C45']), tube('tail', [c + Vector((.005, 0, q + .002)), c + Vector((.018, -.012, q + .001)), c + Vector((.030, -.024, .012)), c + Vector((.036, -.030, -.018)), c + Vector((.040, -.034, -R - .001))], .0022, C(rp, .05), seg=4, step=.011, hexes=[rp, '#A87C45'])]
    return A('glassFloat', P + [ringt('seat', (0, 0, .0030), .0140, .0030, C(rp, .05), n=10, seg=4, hexes=['#8A6236', rp])], 950)


def cargoTag():
    wd = '#B08C64'; bl = [hull('b1', ((-.034, -.006, 0), (.001, -.006, 0), (.001, .006, 0), (-.034, .006, 0), (-.034, -.006, .046), (-.030, .006, .058), (-.022, -.006, .063), (-.012, .006, .058), (-.002, -.006, .066), (.001, .006, .060)), C(wd, .05), .0014, 1), hull('b2', ((.003, -.005, 0), (.035, -.005, 0), (.035, .007, 0), (.003, .007, 0), (.003, -.005, .053), (.010, .007, .057), (.020, -.005, .047), (.030, .007, .056), (.035, -.005, .040)), C('#9C7852', .05), .0014, 1), slab('b3', (0, .0105, .020), (.066, .0070, .014), C('#8A6A4A', .05), (0, .06, 0), bev=.0012)]
    dab(bl, grain('#6A4A30', 2, 230, .75), foot('#6F6A3E', 0, .02, .5)); T = [(-.0185, .0040), (.0185, .0030), (.0190, .0440), (.0105, .0545), (-.0105, .0550), (-.0192, .0445)]; te = '#2F8C86'
    G = Lump((-.022, -.004, 0, .022, .004, .058), .0009, te, .45); G.add(Plate([T, disc2(.0034, 10, (0, .0465))], .0019, .0008), k=.001).stain(lambda x, y, z: -_poly(x, z, [[(x_ * .86, .029 + (z_ - .029) * .88) for x_, z_ in T]]), '#F0DDB0', 1, .3); tag = G.mesh('tag', wear=('#C9A45C', None, .002, .6), lump=.0003, dents=1, dent=.0005); D = plane((0, -.0019, 0)); Y = C('#EDB230', .4); gr = C('#4E9A4C', .35)
    bod = ell('pine', (0, -.0022, .0165), (.0078, .0036, .0098), Y, sub=3); P = [tag, bod]
    for i, (x, z, a, l) in enumerate(((0, .0250, 0, .0125), (-.0026, .0245, .55, .0110), (.0026, .0245, -.55, .0110), (-.0044, .0235, 1.05, .0085), (.0044, .0235, -1.05, .0085))): P.append(petal(f'lf{i}', (x, -.0026, z), (-math.sin(a), -.15, math.cos(a)), (0, -1, .1), l, .0052, gr, cup=.15, thick=.0010, tip=.4, hex2='#2F6E3A'))
    P.append(marks('pip', [((x + (.0018 if j % 2 else 0), -.0022 - .0036 * math.sqrt(max(0, 1 - ((x + (.0018 if j % 2 else 0)) / .0078) ** 2 - ((z - .0165) / .0098) ** 2)), z), ((x + .001) * 70, -1, (z - .0165) * 50), .0013) for j, z in enumerate((.0105, .0140, .0175, .0210)) for x in ((-.0036, 0, .0036) if j % 2 == 0 else (-.0050, -.0014, .0022))], C('#A8641E', .3), 4, .0004)); P.append(ringt('eye', (0, -.0018, .0465), .0044, .0014, C('#E9BE5E', .8), (math.pi / 2, 0, 0), n=10, seg=5))
    move(P, (0, -.0125, .001), (-.13, .06, 0)); tw = rope('tw', [(-.002, -.0150, .0475), (-.0015, -.0205, .0520), (-.0060, -.0170, .0640), (-.0100, -.0020, .0655), (-.0100, .0100, .0600), (-.0040, .0135, .0520)], .0016, '#D8C49A', '#94764A', step=2.8); tw2 = rope('tw2', [(-.0002, -.0150, .0475), (.0030, -.0205, .0530), (.0020, -.0160, .0640), (-.0060, -.0030, .0665), (-.0075, .0100, .0610), (-.0040, .0135, .0520)], .0016, '#D8C49A', '#94764A', step=2.8)
    nl = turn('nail', [(.0016, 0), (.0016, .0050), (.0042, .0056), (.0036, .0074), (0, .0080)], C('#A5512E', .3), seg=6, loc=(.0215, -.0055, .038), rot=(1.4, 0, 0)); return A('cargoTag', bl + P + [tw, tw2, nl, barnacles('bn', bl, 5, (.0026, .0046), 5, lambda p, n: abs(p.x) > .022 and p.y < .004)], 1000)


def rubberDuck():
    ye = '#F2BE2E'; L = Lump((-.034, -.046, 0, .034, .044, .082), .001, ye, .5); L.add(Ell((0, .006, .022), (.0285, .0335, .0215)), k=.01).add(Ell((0, .034, .032), (.0125, .0140, .0095), (.7, 0, 0)), k=.012).add(Ell((0, -.0125, .0530), (.0205, .0205, .0195)), k=.007).cut(Box((0, 0, -.010), (.1, .1, .0112), .001), k=.003)
    for q in (-1, 1): L.add(Ell((q * .0260, .010, .0265), (.0060, .0180, .0105), (.28, 0, q * -.12)), k=.002).add(Ell((q * .0265, .0250, .0320), (.0040, .0075, .0050), (.6, 0, q * -.12)), k=.003)
    L.stain(lambda x, y, z: .040 - z - .25 * x + .004 * np.sin(y * 200), '#F8DE8C', .75, .25, .010).stain(lambda x, y, z: z - .0085 - .0015 * np.sin(x * 240 + y * 160), '#8E9A46', .85, .15, .0025); o = L.mesh('duck', lump=.0005, dents=2, dent=.0008); og = C('#E4712A', .45); P = [weigh(o, 2.0), ell('up', (0, -.0335, .0520), (.0108, .0085, .0030), og, rot=(-.16, 0, 0), sub=3), ell('lo', (0, -.0318, .0478), (.0085, .0070, .0024), C('#C9581E', .45), rot=(.16, 0, 0), sub=2)]
    ey = L.hit([(q * .0118, -.045, .0585) for q in (-1, 1)], (0, 1, 0)); P += [lock(ell(f'ey{i}', p, (.0036, .0026, .0046), eye_black(), rot=(0, 0, (.45, -.45)[1 - i] * -1), sub=2)) for i, (p, n) in enumerate(ey)] + [lock(ell(f'eg{i}', p + n * .0024 + Vector((.0010, 0, .0018)), .0011, eye_white(), sub=1)) for i, (p, n) in enumerate(ey)]
    h = Vector((.0035, -.0115, .0705)); n = 12; V, F, Cc = [], [], []                                                      # a limpet for a hat
    for k, (a, z, hx) in enumerate(((.0140, -.0010, '#6E6250'), (.0148, .0004, '#CDBB98'), (.0090, .0066, '#A8906C'), (.0035, .0118, '#E6DABF'))):
        for i in range(n): t = 2 * math.pi * i / n; w = 1 + (.10 if i % 2 == 0 else -.05); V.append(Vector((a * w * math.cos(t), a * w * math.sin(t) * 1.1, z))); Cc.append((hx if i % 2 == 0 else {'#CDBB98': '#8E7A5E', '#A8906C': '#7D6A50'}.get(hx, hx), .2))
    V += [Vector((0, .0004, .0128))]; Cc += [('#F2EAD6', .3)]; F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)] + [(3 * n + i, 3 * n + (i + 1) % n, 4 * n) for i in range(n)] + [tuple(range(n))[::-1]]; hat = raw('hat', V, F, C('#CDBB98', .2), Cc); move(hat, h, (.10, .20, 0)); P.append(hat)
    P.append(barnacles('bn', o, 9, (.0026, .0044), 14, lambda p, n: p.z < .017 and n.z < .3 and (p.y > -.03))); move(P, (0, 0, 0), (0, 0, .35)); return A('rubberDuck', P, 950)


def porthole():
    H = [BRASS, '#D9A548', '#5FA08C', '#C48F38', '#E2B357', '#4F9A86']; z = .0405; R = (math.pi / 2, 0, 0); ri = turn('ring', [(.0262, -.0050, '#A8772C', .5), (.0385, -.0050), (.0394, -.0030), (.0392, .0030, BRASS, .6), (.0372, .0060), (.0320, .0072, '#E9BE5E', .75), (.0286, .0066), (.0268, .0040, '#A8772C', .5), (.0262, -.0050)], C(BRASS, .6), seg=18, loc=(0, 0, z), rot=R, jit=.003, oval=.01, cap=False); dab(ri, mottle('#4F9A86', 55, .22, .45, .85, 4, .1)); P = [ri]
    P.append(domes('bolt', [((.0336 * math.cos(a), -.0062, z + .0336 * math.sin(a)), (0, -1, 0), .0036, .0030, ('#F0CB70', '#5FA08C', '#D9A548')[i % 3]) for i, a in enumerate([k * math.pi / 4 + .39 for k in range(8)])], C('#E2B357', .7), seg=6))
    sea = turn('sea', [(.0275, 0, '#2C6F86', .9), (.0190, .0002, '#3E97A0', .9), (.0095, .0003, '#7CCBBE', .9), (0, .0004, '#C4ECD8', .9)], C('#3E97A0', .9), seg=16, loc=(0, .0040, z), rot=R, cap=False); P.append(sea); P.append(lock(ell('fb', (.0035, -.0010, z + .0010), (.0092, .0028, .0056), C('#EE8A36', .6), rot=(0, .12, 0), sub=2))); M = plane((0, -.0010, z)); P += [petal('ft', (-.0040, -.0010, z + .0016), (-1, 0, .1), (0, -1, 0), .0082, .0100, C('#F6B45A', .5), cup=.1, tip=1.0), petal('fd', (.0030, -.0012, z + .0052), (-.4, 0, 1), (0, -1, 0), .0050, .0064, C('#F6B45A', .5), cup=.05), domes('fe', [((.0082, -.0034, z + .0010), (.3, -1, .1), .0014, .0010)], eye_black(), seg=6), strap('w1', [(-.0120, -.0008, z - .0235), (-.0150, -.0014, z - .012), (-.0110, -.0012, z - .002), (-.0140, -.0010, z + .009)], [.0020, .0030, .0028, .0010], C('#7E9A3E', .4), up=(0, -1, 0), wave=.4), strap('w2', [(-.0050, -.0008, z - .0250), (-.0065, -.0014, z - .016), (-.0030, -.0012, z - .009)], [.0020, .0026, .0010], C('#A9503F', .4), up=(0, -1, 0), wave=.4)]
    P.append(turn('pane', [(.0268, .0030), (.0170, .0044), (0, .0050)], glass('#BFE6E0'), seg=16, loc=(0, 0, z), rot=R, cap=False)); lug = C('#B07C30', .5); P += [slab('hg', (-.0420, .0006, z), (.0095, .0090, .0170), lug, bev=.0016), turn('pin', [(0, -.0125), (.0030, -.0120), (.0030, .0120), (.0042, .0126), (.0036, .0150), (0, .0156)], C('#E2B357', .7), seg=7, loc=(-.0455, .0006, z)), slab('dg', (.0415, .0006, z + .002), (.0085, .0080, .0110), lug, bev=.0014), turn('nut', [(.0050, 0), (.0054, .0060), (0, .0075)], C('#E2B357', .7), seg=6, loc=(.0452, -.0010, z + .002), rot=(0, 1.35, 0))]
    b = rock('seat', (.002, .006, .004), (.028, .013, .0085), C('#6E7480', .1), 2, .35, flat=0.0); dab(b, silt(.6)); return A('porthole', P + [b, barnacles('bn', [ri], 4, (.0026, .0044), 9, lambda p, n: p.z < .022 and n.y < -.3)], 1000)


def foreignCoin():
    z = .0375; R = (math.pi / 2, 0, 0); si = '#B98A4A'; n = 22; dk = '#5E7F68'; V, F, Cc = [], [], []; pr = [(0, -.0030, si), (.0330, -.0030, si), (.0350, -.0010, si), (.0350, .0014, '#E6BE74'), (.0322, .0032, '#F0CE8A'), (.0296, .0028, '#C9984F'), (.0284, .0012, dk), (.0150, .0008, '#7E8F66'), (0, .0006, '#94935E')]
    for k, (a, y, h) in enumerate(pr):
        for i in range(n): t = 2 * math.pi * i / n; w = 1 + (.028 if i % 2 == 0 else -.028) * (.0315 < a); V.append(Vector((a * w * math.cos(t), -y, z + a * w * math.sin(t)))); Cc.append((h, .55))
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(pr) - 1) for i in range(n)]; bm = bmesh.new(); vs = [bm.verts.new(v) for v in V]; [bm.faces.new([vs[i] for i in f]) for f in F]; bm.free(); coin = outward(raw('coin', V, F, C(si, .55), Cc)); P = [coin]
    E = Lump((-.026, -.007, .012, .026, .004, .062), .0009, '#E3B768', .65); T = Tube; E.add(Ell((.0045, 0, .0410), (.0145, .0042, .0105)), k=.002).add(Ell((-.0115, -.0006, .0450), (.0080, .0042, .0078)), k=.003).add(T([(-.0170, -.001, .0440), (-.0215, -.001, .0370), (-.0205, -.001, .0290), (-.0165, -.001, .0275)], [.0040, .0030, .0024, .0020]), k=.002)
    for x, x2 in ((-.0050, -.0062), (.0010, .0020), (.0110, .0100), (.0160, .0172)): E.add(T([(x, 0, .0380), (x2, 0, .0255)], [.0044, .0036]), k=.0015)
    E.add(T([(.0185, 0, .0440), (.0220, -.0004, .0370), (.0212, -.0002, .0315)], [.0018, .0012, .0017]), k=.001).add(Ell((-.0070, -.0036, .0450), (.0056, .0020, .0070), (0, .25, 0)), '#F2CF8C', k=.0006).add(T([(-.0160, -.0030, .0400), (-.0190, -.0036, .0375)], [.0014, .0008]), '#F7EBCB', k=.0004); el_ = E.mesh('eleph', wear=('#F7DC9C', '#6E8A64', .0018, .8), lump=.0002, dents=0); P += [weigh(el_, 1.6), domes('ee', [((-.0140, -.0046, .0470), (0, -1, 0), .0010, .0008)], C('#3A2C1E', .6), seg=5)]
    st = [(.0225 * math.cos(a), .0225 * math.sin(a) + z) for a in (.75, 1.12, 1.5, 1.88, 2.25)]; P.append(marks('st', [((x, -.0016, q), (0, -1, 0), .0024) for x, q in st], C('#F0CE8A', .6), 4, .0005)); move(P, (0, 0, -.0025), (-.22, .10, .05)); b = rock('seat', (.004, .013, .008), (.031, .015, .012), C('#77736C', .1), 7, .4, flat=0.0); dab(b, mottle('#4F9A86', 60, .1, .4, .6, 2), silt(.5)); return A('foreignCoin', P + [b, barnacles('bn', b, 6, (.0026, .0044), 5, lambda p, n: abs(p.x) > .014 and p.y < .012), barnacles('bc', coin, 2, (.0024, .0032), 2, lambda p, n: p.x > .02 and p.z > .045 and n.y < -.4)], 1000)


def marble():
    r = .0265; c = Vector((.001, .001, .0355)); g = turn('gl', [(0, -r)] + [(r * math.cos(a), r * math.sin(a)) for a in [(-3 + i) * .42 for i in range(7)]] + [(0, r)], glass('#A9DCEB'), seg=16, loc=c, jit=0, oval=.0, cap=False); P = [g]; tl = Euler((.45, .5, 0)).to_matrix()
    for q, (hx, h2) in enumerate((('#E2473A', '#F08A3C'), ('#FBF3E2', '#F6D77A'), ('#2F6FB4', '#58C0C8'), ('#F6B23C', '#FBE08A'))): P.append(tube(f'vane{q}', [c + tl @ (Vector((math.cos(q * 1.571 + t * 1.15), math.sin(q * 1.571 + t * 1.15), 0)) * .0088 * math.sqrt(max(0, 1 - t * t * .9)) + Z * t * r * .80) for t in (-1, -.66, -.33, 0, .33, .66, 1)], [.0014, .0046, .0060, .0064, .0060, .0046, .0014], C(hx, .85), seg=5, step=.0065, hexes=[hx, hx, h2]))
    P.append(domes('bub', [(c + Vector((.008, -.012, .010)), (0, -1, 0), .0014, .0014), (c + Vector((-.010, -.010, -.006)), (0, -1, 0), .0010, .0010)], C('#FFFFFF', .95), seg=5)); n = 22; V, F, Cc = [], [], []                   # the scallop it came to rest in
    for k, f in enumerate((.08, .35, .68, 1.0)):
        for i in range(n + 1):
            a = math.pi * (1.5 + (i / n - .5) * .98); w = 1 + (.045 if i % 2 == 0 else -.045) * f; p = Vector((math.cos(a) * .070 * f * w * (1 - .34 * f * f * abs(math.cos(a)) ** 1.5) * .86, .034 + math.sin(a) * .070 * f * w, 0)); d = math.hypot(p.x / .036, (p.y + .001) / .036); V.append(Vector((p.x, p.y, .0035 + .0105 * min(1.25, d) ** 2.2 + (.0016 if i % 2 == 0 else -.0016) * f))); Cc.append((('#E58F86', '#F3C4AE', '#EDA08E', '#FBE3CF')[k] if i % 2 == 0 else ('#C96E62', '#DD8F7C', '#CF7A68', '#E8AF98')[k], .4))
    m = len(V); w = n + 1; V += [v - Z * .0022 for v in V]; Cc += [('#C9826E', .2)] * m; F = [(k * w + i, k * w + i + 1, (k + 1) * w + i + 1, (k + 1) * w + i) for k in range(3) for i in range(n)]; F += [tuple(j + m for j in f[::-1]) for f in F]; E = [3 * w + i for i in range(w)]; F += [(E[i], E[i + 1], E[i + 1] + m, E[i] + m) for i in range(n)]; S = [k * w for k in range(4)]; F += [(S[i], S[i + 1], S[i + 1] + m, S[i] + m) for i in range(3)] + [(s2 + n, s1 + n, s1 + n + m, s2 + n + m) for s1, s2 in zip(S, S[1:])]
    sc = outward(raw('scal', V, F, C('#EDA08E', .4), Cc)); ear = slab('ear', (0, .0345, .0055), (.030, .0085, .0036), C('#E0917E', .3), bev=.0010); return A('marble', P + [sc, ear, barnacles('bn', sc, 3, (.0024, .0036), 3, lambda p, n: n.z > .5 and p.x > .024)], 1000)


def compassLid():
    z = .0400; R = (math.pi / 2, 0, 0); br = C(BRASS, .65); lid = turn('lid', [(.0300, -.0050, '#A8772C', .5), (.0345, -.0050, BRASS, .65), (.0355, .0010, '#E9BE5E', .75), (.0338, .0040), (.0310, .0036, '#8E6424', .5), (.0292, .0024, '#F1E6CC', .45), (.0170, .0040), (0, .0046)], br, seg=18, loc=(0, 0, z), rot=R, jit=.003, oval=.006, cap=False); back = turn('back', [(.0300, -.0050), (.0285, -.0010, '#7A5626', .3), (0, -.0002)], C('#A8772C', .5), seg=16, loc=(0, 0, z), rot=R, cap=False); back = outward(back); P = [lid, back]
    dome = lambda x, y: -.0046 + .0022 * (math.hypot(x, y) / .0292) ** 2; V, F, Cc = [], [], []
    for lay, (r0, r1, n, off, cs) in enumerate(((.0165, .0058, 4, math.pi / 4, ('#5FA39C', '#8CC4BA')), (.0262, .0062, 4, 0, ('#2F4858', '#4E6E84')))):
        for i in range(n):
            a = off + i * math.pi / 2 + math.pi / 2; tip = (r0 * math.cos(a), r0 * math.sin(a)); cc = ('#C8402F', '#E46A50') if lay and i == 0 else cs; h = .0008 + lay * .0010
            for q in (-1, 1): b = a + q * math.pi / 4; k = len(V); s = (r1 * math.cos(b), r1 * math.sin(b)); P3 = [(0, 0, .0022 + lay * .0010), (*tip, h), (*s, h)]; V += [Vector((x, dome(x, y) - e, z + y)) for x, y, e in P3]; F.append((k, k + 1, k + 2) if q > 0 else (k, k + 2, k + 1)); Cc += [(cc[0] if q > 0 else cc[1], .5)] * 3
    ro = raw('rose', V, F, C('#2F4858', .5), Cc)
    if _pn(ro)[1][:, 1].mean() > 0: ro.data.flip_normals()
    P += [ro, domes('hub', [((0, -.0070, z), (0, -1, 0), .0030, .0024)], C('#F0CB70', .8), seg=7), marks('tk', [((.0272 * math.cos(a), dome(.0272, 0) - .0006, z + .0272 * math.sin(a)), (0, -1, 0), .0012) for a in [k * math.pi / 8 + math.pi / 16 for k in range(16)]], C('#6A4A2A', .3), 4, .0004)]
    P += [ringt('bail', (0, .001, z + .0425), .0070, .0021, C('#E2B357', .7), (math.pi / 2, 0, 0), n=11, seg=5), turn('stem', [(.0044, 0), (.0036, .0030), (.0040, .0048), (0, .0060)], br, seg=7, loc=(0, .001, z + .0335)), turn('hinge', [(0, -.0145), (.0036, -.0140), (.0036, .0140), (0, .0145)], C('#B07C30', .5), seg=7, loc=(0, .002, z - .0375), rot=(0, math.pi / 2, 0)), slab('leaf', (0, .0045, z - .0400), (.020, .0030, .0090), C('#5FA08C', .3), (.7, 0, 0), bev=.0008)]
    dab([lid], mottle('#4F9A86', 60, .22, .45, .9, 7, .1)); move(P, (0, 0, 0), (-.30, 0, 0)); b = rock('seat', (.004, .024, .012), (.022, .014, .016), C('#6E7480', .1), 5, .35, flat=0.0); dab(b, silt(.5)); ch = [ringt(f'ch{i}', p, (.0050, .0034), .0013, C('#D9A548', .6), q, n=8, seg=4) for i, (p, q) in enumerate((((.0275, -.0060, .0016), (0, 0, .3)), ((.0345, -.0080, .0030), (1.2, 0, -.5)), ((.0415, -.0110, .0016), (0, 0, -.4))))]
    return A('compassLid', P + [b, *ch, barnacles('bn', [lid], 4, (.0026, .0040), 4, lambda p, n: p.z < .032 and p.x < -.008 and math.hypot(p.x, p.z - .038) > .028 and n.y < -.1)], 1000)


def playingPiece():
    bo = '#F0E3C8'; b = turn('base', [(.0222, 0, '#4C7A4A', .05), (.0226, .0022, '#B23A30', .6), (.0232, .0060), (.0205, .0098), (.0185, .0110, '#E9BE5E', .7), (.0190, .0135, '#B23A30', .6), (.0150, .0175), (.0118, .0215), (.0138, .0240, bo, .5), (.0136, .0265), (.0090, .0290), (0, .0290)], C('#B23A30', .6), seg=16, jit=.006); dab(b, mottle(bo, 70, .30, .5, .7, 3)); L = Lump((-.034, -.016, .024, .026, .016, .094), .0009, bo, .45); T = Tube
    L.add(T([(.002, 0, .026), (.0065, 0, .038), (.0050, 0, .050), (-.0010, 0, .060), (-.0040, 0, .0690)], [.0100, .0112, .0105, .0085, .0080]), k=.004).add(Ell((-.0055, 0, .0730), (.0095, .0078, .0088)), k=.004).add(T([(-.0110, 0, .0715), (-.0205, 0, .0665), (-.0275, 0, .0640)], [.0052, .0036, .0044]), k=.003).cut(T([(-.0330, 0, .0625), (-.0290, 0, .0635)], .0020), '#6B4A38', k=.001)
    for x, z, dx, dz in ((-.0060, .0800, -.002, .0085), (-.0005, .0790, .0025, .0085), (.0040, .0745, .006, .0060), (.0060, .0680, .0065, .0030)): L.add(T([(x, 0, z), (x + dx, 0, z + dz)], [.0032, .0016]), k=.002)
    L.push(lambda x, y, z: -.0009 * np.maximum(0, np.sin((z + x * .35) * 1150)) * (z < .063)).add(Ell((.0165, 0, .0470), (.0070, .0018, .0085), (0, .3, 0)), '#D9B98C', k=.002); L.stain(lambda x, y, z: z - .030 - .002 * np.sin(x * 300), '#C9A878', .7, None, .004)
    o = L.mesh('horse', lump=.0002, dents=1, dent=.0004); dab(o, where(lambda x, y, z: sst(.1, .8, -np.sin((z + x * .35) * 1150)) * (z < .0625) * (z > .030), '#C08E5C', .85), where(lambda x, y, z: sst(.074, .083, z), '#DDB27C', .7)); ey = [L.hit([(-.0085, q * .0155, .0745)], (0, -q, 0))[0] for q in (-1, 1)]; P = [b, weigh(o, 2), domes('eye', [(p, n, .0029, .0022) for p, n in ey], eye_black(), seg=8, rings=2), domes('gl', [(p + n * .0020 + Vector((-.0006, 0, .0010)), n, .0009, .0007) for p, n in ey], eye_white(), seg=5)]; move(P, (0, 0, 0), (0, 0, .25)); return A('playingPiece', P + [barnacles('bn', b, 6, (.0024, .0040), 7, lambda p, n: p.z < .016 and p.x > -.004 and p.y < .006 and n.z > -.2)], 950)


def stencil():
    O = loop([(-.036, .0010), (0, .0004), (.036, .0010), (.0375, .0060), (.0370, .0300), (.0375, .0540), (.0350, .0560), (.0100, .0568), (-.0200, .0560), (-.0355, .0565), (-.0375, .0540), (-.0370, .0280)], 2); fish = loop([(-.0275, .0420), (-.0235, .0365), (-.0275, .0300), (-.0205, .0335), (-.0120, .0285), (-.0020, .0310), (.0035, .0362), (-.0020, .0412), (-.0120, .0435), (-.0205, .0395)], 2); arr = [(.0195, .0500), (.0110, .0390), (.0162, .0390), (.0162, .0280), (.0228, .0280), (.0228, .0390), (.0280, .0390)]
    wav = [loop([(x - .0085, .0140 + q), (x - .0042, .0178 + q), (x, .0146 + q), (x + .0042, .0178 + q), (x + .0085, .0140 + q), (x + .0042, .0125 + q), (x, .0098 + q), (x - .0042, .0125 + q)], 1) for x, q in ((-.0190, 0), (.0020, .0005), (.0225, 0))]
    def grow(l, d, r): n = len(l); ar = sum(l[i][0] * l[(i + 1) % n][1] - l[(i + 1) % n][0] * l[i][1] for i in range(n)); return [(lambda t: (l[i][0] + t[1] * d * r.uniform(.6, 1.3) * (1 if ar > 0 else -1), l[i][1] - t[0] * d * r.uniform(.6, 1.3) * (1 if ar > 0 else -1)))((Vector(l[(i + 1) % n]) - Vector(l[i - 1])).normalized()) for i in range(n)]
    r = random.Random(5); mt = C('#CF9566', .55); M = plane((0, 0, 0)); fr = M @ Matrix.Translation((0, 0, .0016)); ar2 = [tuple(Vector(arr[i]).lerp(Vector(arr[(i + 1) % 7]), t)) for i in range(7) for t in (0,)]; o = [sheet('sten', [O, fish, arr, *wav], M, .0013, mt, '#A8703F'), sheet('sp1', [grow(fish, .0052, r), fish], fr, .0002, C('#D8402F', .15)), sheet('sp2', [grow(ar2, .0042, r), ar2], fr, .0002, C('#2F6F8E', .15))] + [sheet('sp3', [grow(q, .0028, r), q], fr, .0002, C('#2F6F8E', .15)) for q in wav]
    dab(o[:1], mottle('#4F9A86', 70, .25, .5, .8, 9, .1))
    for q_ in o:
        for v in q_.data.vertices: x, z_ = v.co.x, v.co.z; v.co.y += 9 * max(0, x - .018) ** 2 - 16 * max(0, -.022 - x) ** 2; q = max(0, (x + z_) - .080); v.co.y -= q * 1.1; v.co.x -= q * .35; v.co.z -= q * .35
    move(o, (0, 0, .002), (-.30, 0, .04)); r1 = rock('pb', (.008, .021, .014), (.022, .013, .017), C('#7C7F86', .1), 3, .3, flat=0.0); br = [tube('bh', [(-.034, -.016, .0042), (-.012, -.024, .0046)], [.0046, .0040], C('#A8794A', .2), seg=7), turn('fer', [(.0050, 0), (.0056, .0040), (.0056, .0100), (0, .0101)], C('#C3C5C4', .6), seg=8, loc=(-.013, -.0236, .0056), rot=(0, math.pi / 2, -.35)), turn('bri', [(.0050, 0, '#4A3426', .1), (.0058, .0080, '#D8402F', .4), (.0050, .0135), (0, .0140)], C('#4A3426', .1), seg=8, loc=(-.0040, -.0268, .0056), rot=(0, math.pi / 2, -.35), jit=.05)]
    return A('stencil', [*o, r1, *br, barnacles('bn', o[:1], 3, (.0024, .0040), 4, lambda p, n: n.y < -.5 and p.z < .012 or (n.y < -.5 and p.x < -.031))], 1050)


def sailorButton():
    M = Euler((.92, 0, .12)).to_matrix(); c = Vector((0, -.004, .0300)); R = M.to_euler(); b = turn('btn', [(.0240, -.0040, '#8E6424', .5), (.0300, -.0020, BRASS, .7), (.0318, .0020, '#E9BE5E', .8), (.0300, .0052), (.0270, .0046, '#7E5A24', .5), (.0245, .0044, BRASS, .7), (.0160, .0072), (0, .0088)], C(BRASS, .7), seg=16, loc=c, rot=R, jit=.003, oval=.01); dab(b, mottle('#4F9A86', 60, .30, .5, .85, 5, .1)); up = lambda x, y: .0088 - .0044 * (math.hypot(x, y) / .0245) ** 2; W = lambda x, y, h=.0: c + M @ Vector((x, y, up(x, y) + h)); hi = C('#FFDf8A'.upper(), .85); P = [b]
    P += [tube('sh', [W(0, .0125, .0004), W(0, 0, .0006), W(0, -.0135, .0006)], [.0021, .0024, .0026], hi, seg=6), tube('fl', [W(-.0125, -.0040, .0004), W(-.0085, -.0112, .0006), W(0, -.0145, .0006), W(.0085, -.0112, .0006), W(.0125, -.0040, .0004)], [.0016, .0024, .0027, .0024, .0016], hi, seg=6, step=.005), tube('st', [W(-.0070, .0085, .0004), W(.0070, .0085, .0004)], [.0019, .0019], hi, seg=6, step=.007), tube('ey', [W(.0034 * math.cos(a), .0150 + .0034 * math.sin(a), .0006) for a in [k * math.pi / 4 for k in range(8)]], .0015, hi, seg=5, step=.0027, closed=True)]
    for q in (-1, 1): a = W(q * .0125, -.0035, .0004); P.append(petal(f'fk{q}', W(q * .0105, -.0085, .0010), a + M @ Vector((q * .0012, .0030, 0)) - W(q * .0105, -.0085, .0010), M @ Z, .0095, .0066, hi, cup=.05, thick=.0012, tip=.2))
    P.append(ringt('rope', c + M @ Vector((0, 0, .0040)), .0290, .0036, C('#E2B357', .75), R, n=26, seg=4, hexes=['#F6D584', '#B07C2C'])); nv = C('#2C4A6E', .05); r = random.Random(3)
    def f(u, v):
        x, y = (u - .5) * .082, (v - .5) * .070; d = math.hypot(x / .034, (y - .004) / .030); h = .0215 * math.exp(-d * d * 1.1) * (1 if y > -.012 else .8); return Vector((x + .003 * math.sin(v * 9), y + .003 * math.sin(u * 8), .0016 + h + .0028 * (1 + math.sin(u * 11 + v * 5)) * min(1, d * .7)))
    cl = cloth('cl', f, 6, 6, nv, .0020, lambda i, j: '#2C4A6E' if 0 < i < 6 and 0 < j < 6 else '#5E7FA0'); th = [tube('t1', [W(.0290, .0080, -.006), c + Vector((.036, -.012, -.014)), c + Vector((.040, -.022, -.0265)), c + Vector((.030, -.032, -.0285))], .0011, C('#F0E4CC'), seg=4, step=.007)]
    return A('sailorButton', P + [cl] + th, 1050)


def postcardTin():
    rd, cr, go = '#C5432F', '#F0DFB8', '#E2B357'; w, d, h = .034, .019, .034; bx = slab('box', (0, 0, h / 2), (2 * w, 2 * d, h), C(rd, .5), bev=.0045, seg=2, jit=.008); dab(bx, where(lambda x, y, z: ((z > .0105) & (z < .0225)), cr, 1, .4)); P = [bx]; M = plane((0, -d - .0003, 0)); st = C(rd, .4)
    P += [decal('sun', disc2(.0058, 12, (0, .0165)), M, C(go, .6), .0010)] + [decal(f'wv{x}', line2([(x - .0065, .0140), (x - .0032, .0175), (x, .0150), (x + .0032, .0175), (x + .0065, .0140)], .0012), M, C('#2F6F8E', .4), .0008) for x in (-.0205, .0205)]; P.append(tube('rim', [(x, y, h) for x, y in ((-w + .004, -d + .0005), (w - .004, -d + .0005), (w - .0005, -d + .004), (w - .0005, d - .004), (w - .004, d - .0005), (-w + .004, d - .0005), (-w + .0005, d - .004), (-w + .0005, -d + .004))], .0017, C(go, .7), seg=4, step=.012, closed=True))
    def card(i, x, y, lean, tilt, hgt, sky, sea, extra):
        MM = Matrix.Translation((x, y, .012)) @ Euler((lean, tilt, 0)).to_matrix().to_4x4(); G = [slab(f'cd{i}', (0, 0, hgt / 2), (.050, .0020, hgt), C('#F7EFDC', .1), bev=.0005, jit=.004)]; L = plane((0, -.0010, 0)); hz = hgt - .0150; G += [decal(f'sk{i}', [(-.0225, hz), (.0225, hz), (.0225, hgt - .0025), (-.0225, hgt - .0025)], L, C(sky, .2), .0005), decal(f'se{i}', [(-.0225, hz - .02), (.0225, hz - .02), (.0225, hz), (-.0225, hz)], L, C(sea, .3), .0005)] + extra(L, hz, hgt); return [move(q, MM.to_translation(), MM.to_euler())[0] for q in G]
    front = lambda L, hz, H: [decal('is', [(-.0200, hz), (.0020, hz), (-.0040, hz + .0030), (-.0130, hz + .0032)], L, C('#F2D08A', .1), .0012), decal('tr', line2([(-.0100, hz + .0020), (-.0085, hz + .0062), (-.0060, hz + .0092)], .0008), L, C('#7A4E2C', .1), .0014), decal('su', disc2(.0032, 9, (.0130, hz + .0072)), L, C('#F6E3A0', .3), .0012)] + [decal(f'pl{i}', [(-.0060, hz + .0090), (-.0060 + a * .55, hz + .0090 + b * .55 + .0012), (-.0060 + a, hz + .0090 + b), (-.0060 + a * .5, hz + .0090 + b * .5 - .0008)], L, C('#3F8A4E', .3), .0016) for i, (a, b) in enumerate(((.0062, .0012), (.0056, -.0030), (-.0062, .0010), (-.0054, -.0032), (.0004, .0036)))]
    mount = lambda L, hz, H: [decal('mt', [(-.0200, hz), (.0080, hz), (-.0060, hz + .0105)], L, C('#7C7FA6', .2), .0012), decal('sn', [(-.0085, hz + .0082), (-.0030, hz + .0082), (-.0060, hz + .0105)], L, C('#FBF6EC', .2), .0016)]
    P += card(0, .002, -.0060, -.10, .05, .046, '#F08F6A', '#2F8C96', front) + card(1, -.004, .0020, -.20, -.10, .053, '#A9D3DE', '#5E9A6A', mount) + [slab('cd2', (.004, .0125, .036), (.046, .0020, .046), C('#E9D3AC', .1), (-.30, .09, 0), bev=.0005, jit=.004)]
    lid = [slab('lid', (0, 0, 0), (2 * w + .005, 2 * d + .005, .0100), C(rd, .5), bev=.0030, seg=1, jit=.008), slab('lst', (0, 0, .0045), (2 * w - .010, 2 * d - .008, .0036), C(cr, .4), bev=.0012), decal('lsn', disc2(.0078, 12), Matrix.Translation((0, 0, .0066)), C(go, .6), .0010)]; dab(lid[:1], mottle('#8A4A2C', 60, .15, .4, .8, 5, .05)); move(lid, (0, 0, 0), (-1.22, 0, .10)); move(lid, (.006, .036, .024)); dab(bx, mottle('#8A4A2C', 60, .30, .5, .8, 3, .05)); P += lid
    return A('postcardTin', P + [barnacles('bn', bx, 6, (.0026, .0044), 5, lambda p, n: p.z < .012 and p.y < 0 and n.z > -.3)], 1050)


SEA = dict(hagStone=hagStone, seaBean=seaBean, ammonite=ammonite, belemnite=belemnite, amber=amber, jet=jet, seaCoal=seaCoal, heartUrchin=heartUrchin, eggBall=eggBall, goosePlank=goosePlank, driftHorse=driftHorse, stopper=stopper)
STREET = dict(pipeStem=pipeStem, chinaArm=chinaArm, brassKey=brassKey, slate=slate, thimble=thimble, spectacles=spectacles, cup=cup, shopWeight=shopWeight, shoeSole=shoeSole, spoon=spoon, inkwell=inkwell, clapper=clapper)
FAR = dict(messageBottle=messageBottle, glassFloat=glassFloat, cargoTag=cargoTag, rubberDuck=rubberDuck, porthole=porthole, foreignCoin=foreignCoin, marble=marble, compassLid=compassLid, playingPiece=playingPiece, stencil=stencil, sailorButton=sailorButton, postcardTin=postcardTin)
FINDS = {**SEA, **STREET, **FAR}
if __name__ == '__main__': run('finds', FINDS)
