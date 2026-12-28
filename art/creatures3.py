"""Creatures 49 to 72: the kelp edge, the old street, the quay and open water.  tools/blender.sh art/creatures3.py [ids...]
With ids it builds only those into the scratch pack c3_wip; without, the whole pack c3.

How these are made: a creature is a painted skin (Loft for fish and loaves, Fin for anything flat, Dome for bells) plus thin
pieces of coloured clay pressed on top (blob, stroke). Pressed pieces follow the lumpy skin exactly, so patterns stay crisp
at any size. Every helper returns finished low-poly pieces; done() scales the animal, sets it on the ground and centres it."""
import clay as K
from clay import *
from mathutils.geometry import delaunay_2d_cdt
from mathutils.kdtree import KDTree

V = Vector; C = clay; pi = math.pi
INK = '#2F2924'
_n = [0]; R = random.Random(1)


def nm(p='o'): _n[0] += 1; return f'{p}{_n[0]}'
def lerp(a, b, t): return a + (b - a) * t
def mix(a, b, t):
    """hex between two hexes"""
    A, B = ([int(x.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)] for x in (a, b)); return '#%02X%02X%02X' % tuple(round(lerp(i, j, t)) for i, j in zip(A, B))


# ---------------------------------------------------------------- soft shadow that ignores pressed-on pieces and glass
def _soft(objs, dist):
    base = [o for o in objs if not o.get('decal') and o.data.materials[0]['kind'] != 'glass']; dec = [o for o in objs if o.get('decal')]; gls = [o for o in objs if o.data.materials[0]['kind'] == 'glass']
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 40; s.cycles.use_denoising = False
    if not s.world: s.world = bpy.data.worlds.new('w')
    s.world.light_settings.distance = dist; s.render.bake.target = 'VERTEX_COLORS'
    for o in dec + gls: o.hide_render = True
    if not base: return
    for o in base: a = o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = a
    for q in bpy.context.selected_objects: q.select_set(False)
    for o in base: o.select_set(True)
    bpy.context.view_layer.objects.active = base[0]; bpy.ops.object.bake(type='AO'); warm = np.array([[1.0, .93, .88]]); pts, ks = [], []
    def shade(o, k):
        n = len(o.data.vertices); c = np.empty(n * 4, np.float32); A = o.data.color_attributes['Col']; A.data.foreach_get('color', c); c = c.reshape(-1, 4)
        k = k.reshape(-1, 1); c[:, :3] *= np.where(k < .98, k * (warm ** (1 - k)), k); A.data.foreach_set('color', c.ravel().astype(np.float32))
    for o in base:
        a = np.empty(len(o.data.vertices) * 4, np.float32); o.data.color_attributes['AO'].data.foreach_get('color', a); a = a.reshape(-1, 4)[:, 0]; j = list(o.get('joint', []))
        for i in range(0, len(j), 2): a[j[i]] = a[j[i + 1]]      # no dark crack where two sections meet
        k = .34 + .66 * np.clip(a, 0, 1) ** 1.15
        for v, kk in zip(o.data.vertices, k): pts.append(v.co.copy()); ks.append(kk)
        shade(o, k); o.data.color_attributes.remove(o.data.color_attributes['AO'])
    t = KDTree(len(pts))
    for i, p in enumerate(pts): t.insert(p, i)
    t.balance()
    def near(co): f = t.find_n(co, 4); return max(np.mean([ks[i] for _, i, _ in f]), .55) if f[0][2] < .0045 else 1.0
    for o in dec: shade(o, np.array([near(v.co) for v in o.data.vertices]))
    for o in dec + gls: o.hide_render = False


K._ao = _soft


# ---------------------------------------------------------------- small mesh tools
def mesh(name, vs, fs, mats, mi=None, normals=None, decal=False, shut=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.validate()
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    for i, p in enumerate(me.polygons):
        p.use_smooth = True
        if mi: p.material_index = mi[i]
    if shut:
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    if normals: me.normals_split_custom_set_from_vertices([tuple(n) for n in normals])
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if decal: o['decal'] = 1
    return o


def dec(o, n):
    """thin a kit shape to n triangles and keep its smooth look"""
    t = K._tris(o)
    if t <= n * 1.05: return o
    src = o.copy(); src.data = o.data.copy(); bpy.context.collection.objects.link(src); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = n / t
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
    for p in o.data.polygons: p.use_smooth = True
    m = o.modifiers.new('n', 'DATA_TRANSFER'); m.object = src; m.use_loop_data = True; m.data_types_loops = {'CUSTOM_NORMAL'}; m.loop_mapping = 'POLYINTERP_NEAREST'
    bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(src); return o


def E(loc, rad, mat, n=120, rot=(0, 0, 0), sub=4, **k): return dec(ell(nm('e'), loc, rad, mat, rot=rot, sub=sub, **k), n)
def aim(d, up=V((0, 0, 1))): return V(d).normalized().to_track_quat('Z', 'Y').to_euler()


def tube(pts, rads, mat, seg=6, per=3, decal=False, flat=1.0, up=None):
    """light sausage: rounded where the end radius is fat, pointed where it is thin"""
    pts = [V(p) for p in pts]; n = len(pts)
    if isinstance(rads, (int, float)): rads = [rads] * n
    P, W = [], []
    for i in range(n - 1):
        q = [pts[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]; w = [rads[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]
        for j in range(per): P.append(K._cr(*q, j / per)); W.append(max(2e-4, K._cr(*w, j / per)))
    P.append(pts[-1]); W.append(max(2e-4, rads[-1]))
    t0, t1 = (P[0] - P[1]).normalized(), (P[-1] - P[-2]).normalized(); a, b = P[0] + t0 * W[0], P[-1] + t1 * W[-1]
    P = [P[0] + t0 * W[0] * .62] + P + [P[-1] + t1 * W[-1] * .62]; W = [W[0] * .78] + W + [W[-1] * .78]
    vs = [a]; T = (P[1] - P[0]).normalized(); u = V(up or (0, 0, 1)); u = V((0, 1, 0)) if abs(T.dot(u)) > .92 else u; U = (u - T * u.dot(T)).normalized()
    for i, p in enumerate(P):
        T2 = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); U = (T.rotation_difference(T2) @ U).normalized(); T = T2; S = T.cross(U)
        vs += [p + (U * math.cos(2 * pi * s / seg) * flat + S * math.sin(2 * pi * s / seg)) * W[i] for s in range(seg)]
    vs.append(b); m = len(P); fs = [(0, 1 + (s + 1) % seg, 1 + s) for s in range(seg)]
    for i in range(m - 1):
        for s in range(seg): q, t = 1 + i * seg, 1 + (i + 1) * seg; fs.append((q + s, q + (s + 1) % seg, t + (s + 1) % seg, t + s))
    fs += [(len(vs) - 1, 1 + (m - 1) * seg + s, 1 + (m - 1) * seg + (s + 1) % seg) for s in range(seg)]
    return mesh(nm('t'), vs, fs, mat, decal=decal)


def cone(c, d, L, r, mat, seg=5, bend=(0, 0, 0)):
    """tooth, thorn or spine: root at c, tip at c + d * L"""
    c, d = V(c), V(d).normalized(); q = d.to_track_quat('Z', 'Y'); vs = [c - d * r * .4 + q @ V((r * math.cos(2 * pi * i / seg), r * math.sin(2 * pi * i / seg), 0)) for i in range(seg)]; m = [v + d * (L * .55 + r * .4) - (v - c) * .42 + V(bend) * .35 for v in vs]; n = seg
    return mesh(nm('c'), vs + m + [c + d * L + V(bend)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)], mat, shut=True)


def leaf(c, d, L, w, mat, up=(0, 0, 1), th=.0018, lobe=0.0):
    """a small flat tag of clay: skin flaps, frills"""
    c, d = V(c), V(d).normalized(); u = V(up); u = (u - d * u.dot(d)).normalized(); r = d.cross(u); t = u * th * .5
    vs = [c - d * L * .15 + r * w * .5, c - d * L * .15 - r * w * .5, c + d * L * .5 + r * w, c + d * L * .5 - r * w, c + d * L + r * w * lobe, c + d * L * (.8 if lobe else 1.0) - r * w * lobe * .9, c + d * L * .4 + t, c + d * L * .4 - t]
    f = []
    for m, sg in ((6, 1), (7, -1)):
        for a, b in ((0, 2), (2, 4), (4, 5), (5, 3), (3, 1), (1, 0)): f.append((a, b, m) if sg < 0 else (b, a, m))
    return mesh(nm('lf'), vs, f, mat, shut=True)


def hoop(c, axis, r, w, mat, n=12, seg=4, wob=0.0, decal=False, sq=1.0):
    """low-poly ring of clay round an axis"""
    c = V(c); q = V(axis).normalized().to_track_quat('Z', 'Y'); vs = []; ph = R.random() * 6
    for i in range(n):
        a = 2 * pi * i / n; k = 1 + wob * math.sin(3 * a + ph)
        for j in range(seg): b = 2 * pi * j / seg; rr = r * k + w * math.cos(b); vs.append(c + q @ V((rr * math.cos(a), rr * math.sin(a) * sq, w * math.sin(b))))
    return mesh(nm('h'), vs, [(i * seg + j, ((i + 1) % n) * seg + j, ((i + 1) % n) * seg + (j + 1) % seg, i * seg + (j + 1) % seg) for i in range(n) for j in range(seg)], mat, decal=decal)


def ribbon(pts, w, mat, edge=None, n=14, ruff=.35, turns=2.2, twist=1.2, th=.0016, side=(1, 0, 0)):
    """frilled strip of clay: jellyfish arms. The edges swing to and fro."""
    pts = [V(p) for p in pts]; m = len(pts); ph = R.random() * 6; vs = []; w = curve(w); fs, mi = [], []
    for i in range(n + 1):
        t = i / n * (m - 1); j = min(int(t), m - 2); u = t - j; k = lambda d: pts[max(0, min(m - 1, j + d))]; c = K._cr(k(-1), k(0), k(1), k(2), u); T = (k(1) - k(0)).normalized(); a = twist * i / n + ph * .15
        S = V(side); S = (S - T * S.dot(T)).normalized(); B = T.cross(S); X = S * math.cos(a) + B * math.sin(a); Y = T.cross(X); ww = w(i / n); s1, s2 = math.sin(i * turns + ph), math.sin(i * turns + ph + 2.1)
        for x, y in ((-1, s1 * ruff), (-.35, .16), (.35, .16), (1, s2 * ruff), (.35, -.16), (-.35, -.16)): vs.append(c + X * (x * ww * (1 + .16 * math.sin(i * 1.7 + x))) + Y * (y * ww if abs(x) == 1 else (y / .16) * th * .5))
    for i in range(n):
        for j in range(6): a, b = i * 6 + j, i * 6 + (j + 1) % 6; fs.append((a, b, b + 6, a + 6)); mi.append(0 if j in (1, 4) else 1)
    fs += [(0, 5, 4, 3, 2, 1), tuple(n * 6 + j for j in range(6))]; mi += [1, 1]; o = sorted(zip(fs, mi), key=lambda f: -f[1]); return [mesh(nm('rb'), vs, [f for f, _ in o], [mat, edge or mat], [m for _, m in o], shut=True)]


def pchip(xs, ys):
    """smooth curve through points that never overshoots"""
    x, y = np.array(xs, float), np.array(ys, float)
    if len(x) == 1: return lambda t: float(y[0])
    h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    X, Y, M, H = x.tolist(), y.tolist(), m.tolist(), h.tolist()
    def f(t):
        t = min(max(t, X[0]), X[-1]); i = 0
        while i < len(H) - 1 and t > X[i + 1]: i += 1
        u = (t - X[i]) / H[i]; return (2 * u ** 3 - 3 * u * u + 1) * Y[i] + (u ** 3 - 2 * u * u + u) * H[i] * M[i] + (3 * u * u - 2 * u ** 3) * Y[i + 1] + (u ** 3 - u * u) * H[i] * M[i + 1]
    return f


def curve(v):
    """number, function, or list spread over 0..1"""
    if callable(v): return v
    if isinstance(v, (int, float)): return lambda t: v
    return pchip(np.linspace(0, 1, len(v)), v)


# ---------------------------------------------------------------- surfaces
class Surf:
    """anything with P(p, q) -> point. N is the outward normal; metric() says how far one step of p or q goes."""
    e = (2e-4, 2e-3); lo = (-9, -9); hi = (9, 9)
    def P(s, p, q): raise NotImplementedError
    def _d(s, p, q):
        a, b = max(p - s.e[0], s.lo[0]), min(p + s.e[0], s.hi[0]); c, d = max(q - s.e[1], s.lo[1]), min(q + s.e[1], s.hi[1])
        return (s.P(b, q) - s.P(a, q)) / (b - a), (s.P(p, d) - s.P(p, c)) / (d - c)
    def N(s, p, q): a, b = s._d(p, q); return b.cross(a).normalized()
    def at(s, p, q, h=0.0): return s.P(p, q) + (s.N(p, q) * h if h else V((0, 0, 0)))
    def metric(s, p, q): a, b = s._d(p, q); return max(a.length, 1e-6), max(b.length, 1e-6)

    def blob(s, p, q, a, b=None, mat=None, th=.0007, rot=0.0, n=9, wob=.14, shape=None, grid=0, fan=False, r=None):
        """a flattened pellet pressed on at (p, q): a along p, b along q, in metres. shape(angle) scales the outline."""
        r = r or R; b = b or a; lp, lq = s.metric(p, q); c, sn = math.cos(rot), math.sin(rot); ph = r.random() * 9; out = []
        for i in range(n):
            t = 2 * pi * i / n; k = (shape(t) if shape else 1) * (1 + wob * r.uniform(-1, 1)); x, y = a * k * math.cos(t), b * k * math.sin(t); out.append((x * c - y * sn, x * sn + y * c))
        return s.patch([(p + x / lp, q + y / lq) for x, y in out], mat, th, center=(p, q), grid=grid, fan=fan)

    def patch(s, out, mat, th=.0007, center=None, grid=0, ins=None, fan=False):
        """press on a piece with this outline (p, q points)"""
        cp, cq = center or (sum(o[0] for o in out) / len(out), sum(o[1] for o in out) / len(out)); lp, lq = s.metric(cp, cq); xy = [((p - cp) * lp, (q - cq) * lq) for p, q in out]
        rm = sum(math.hypot(*o) for o in xy) / len(xy)
        if fan or (rm < .0023 and not grid):
            n = len(xy); vs = [s.at(p, q, -.0003) for p, q in out] + [s.at(cp, cq, th * 1.25)]; return s._press(vs, [(i, (i + 1) % n, n) for i in range(n)], mat, cp, cq)
        d = ins or min(.0011, rm * .34); k = 1 - d / max(rm, 1e-6); inn = [(x * k, y * k) for x, y in xy]; n = len(xy); pts = [V(p) for p in xy + inn]; ed = [(i, (i + 1) % n) for i in range(n)] + [(n + i, n + (i + 1) % n) for i in range(n)]
        if grid:
            g = np.arange(-.12, .12, grid)
            for x in g:
                for y in g:
                    t = math.atan2(y, x); q = (x + (.5 * grid if int(round(y / grid)) % 2 else 0), y)
                    if _inside(q, [(a * .86, b * .86) for a, b in inn]): pts.append(V(q))
        co, _, fs, ov, _, _ = delaunay_2d_cdt(pts, ed, [list(range(n))], 1, 1e-7, True); vs = []
        for v, o in zip(co, ov):
            i = min(o) if len(o) else 2 * n; h = -.0003 if i < n else th; p, q = cp + v[0] / lp, cq + v[1] / lq; vs.append(s.at(p, q, h))
        return s._press(vs, fs, mat, cp, cq)

    def _press(s, vs, fs, mat, p, q):
        a = V((0, 0, 0))
        for f in fs: a += (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]])
        if a.dot(s.N(p, q)) < 0: fs = [tuple(reversed(f)) for f in fs]
        return mesh(nm('d'), vs, fs, mat, decal=True)

    def stroke(s, path, w, mat, th=.0008, n=6, wide=False):
        """a rolled thread pressed on along a path of (p, q) points; w is the half width, one number or one per point"""
        m = len(path); w = [w] * m if isinstance(w, (int, float)) else w; pt = [V((p, q, 0)) for p, q in path]; pts, ws = [], []
        for i in range(n + 1):
            t = i / n * (m - 1); j = min(int(t), m - 2); u = t - j; k = lambda l, d: l[max(0, min(m - 1, j + d))]
            pts.append(K._cr(k(pt, -1), k(pt, 0), k(pt, 1), k(pt, 2), u) if m > 2 else pt[0].lerp(pt[1], u)); ws.append(max(1e-5, lerp(k(w, 0), k(w, 1), u)))
        lp, lq = s.metric(*pts[n // 2][:2]); vs, fs = [], []; cols = 4 if wide else 3
        for i in range(n + 1):
            d = pts[min(i + 1, n)] - pts[max(i - 1, 0)]; lp, lq = s.metric(pts[i].x, pts[i].y); dx, dy = d.x * lp, d.y * lq; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L / lp, dx / L / lq
            for f, h in (((-1, -.0003), (-.5, th), (.5, th), (1, -.0003)) if wide else ((-1, -.0003), (0, th), (1, -.0003))): vs.append(s.at(pts[i].x + nx * ws[i] * f, pts[i].y + ny * ws[i] * f, h))
        for i in range(n):
            for c in range(cols - 1): a = i * cols + c; fs.append((a, a + 1, a + cols + 1, a + cols))
        return s._press(vs, fs, mat, *pts[n // 2][:2])

    def cord(s, path, r, mat, lift=0.0, seg=6, per=3): return tube([s.at(p, q, lift) for p, q in path], r, mat, seg, per, decal=True)


def _inside(p, poly):
    c = False; n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[i - 1]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c


class Loft(Surf):
    """a body along Y. keys: (y, z, half width, height above z, depth below z). q runs 0 back, .5 flank, 1 belly, minus on the left.
    n0, n1: length of the rounded nose and tail end. sq < 1 is boxier, > 1 thinner edged. bx, bz bend the spine."""

    def __init__(s, keys, n0=.01, n1=.004, sq=1.0, bx=None, bz=None, lump=.0007, freq=42, seed=0):
        y = [k[0] for k in keys]; s.k = [pchip(y, [k[i] for k in keys]) for i in range(1, 5)]; s.y0, s.y1, s.n0, s.n1 = y[0], y[-1], n0, n1; s.sq = curve(sq); s.lump, s.freq = lump, freq; s.off = V((seed * 3.1, seed * 1.7, 5.5))
        z = lambda t: 0.0
        s.bx, s.bz = (pchip([b[0] for b in f], [b[1] for b in f]) if f else z for f in (bx, bz)); s.lo = (y[0], -9); s.hi = (y[-1], 9); s.memo = {}
    def cap(s, p):
        f = 1.0
        if s.n0 and p - s.y0 < s.n0: f *= math.sqrt(max(0, 1 - (1 - (p - s.y0) / s.n0) ** 2))
        if s.n1 and s.y1 - p < s.n1: f *= math.sqrt(max(0, 1 - (1 - (s.y1 - p) / s.n1) ** 2))
        return f
    def frame(s, p):
        if p in s.memo: return s.memo[p]
        z, w, u, d = (k(p) for k in s.k); e = 4e-4; T = V(((s.bx(p + e) - s.bx(p - e)) / 2 / e, 1, (s.bz(p + e) - s.bz(p - e)) / 2 / e)).normalized(); S = T.cross(V((0, 0, 1))).normalized(); U = S.cross(T)
        s.memo[p] = r = (V((s.bx(p), p, z + s.bz(p))), S, U, T, w, u, d); return r
    def c(s, p): return s.frame(p)[0]
    def P(s, p, q, k=1.0, sh=0.0):
        p = min(max(p, s.y0), s.y1); c, S, U, T, w, u, d = s.frame(p); f = s.cap(p) * k; sn, cs = math.sin(pi * q), math.cos(pi * q); e = s.sq((p - s.y0) / (s.y1 - s.y0))
        v = c + S * (w * f * math.copysign(abs(sn) ** e, sn)) + U * ((u if cs > 0 else d) * f * math.copysign(abs(cs) ** e, cs)) + T * sh
        return v + (S * sn + U * cs) * (noise.noise(v * s.freq + s.off) * s.lump * min(1, f * 1.5)) if s.lump else v

    def rows(s, a, b, n, dense=None):
        ps = np.linspace(a, b, 300); r = [max(s.frame(float(p))[4:7]) * s.cap(float(p)) for p in ps]; d = np.sqrt(np.diff(ps) ** 2 + np.diff(r) ** 2)
        if dense: d = d * np.array([dense(p) for p in ps[1:]])
        c = np.concatenate([[0], np.cumsum(d)]); return [float(np.interp(c[-1] * i / n, c, ps)) for i in range(n + 1)]

    def skin(s, zones, a=None, b=None, nr=16, ns=14, dome=(0, 0), eps=.02):
        """zones: [(mat, edge q), ...] from back to belly; edge may be a function of p, and a third value softens that edge.
        dome: 1 closes a cut end with a ball so the next section can turn on it."""
        a = s.y0 if a is None else a; b = s.y1 if b is None else b; zones = [(z if len(z) == 3 else (*z, eps)) for z in zones]; rows = [(p, 1.0, 0.0, 0) for p in s.rows(a, b, nr)]
        if dome[0]: w = s.frame(a)[4]; rows = [(a, math.cos(t), -math.sin(t) * w, -1) for t in (1.5, 1.0, .5)] + rows
        if dome[1]: w = s.frame(b)[4]; rows = rows + [(b, math.cos(t) * .97 * min(1, s.frame(min(s.y1, b + math.sin(t) * w))[4] / w), math.sin(t) * w, 1) for t in (.4, .9, 1.5)]
        half = max(4, ns // 2); ze = [z[1](0) if callable(z[1]) else z[1] for z in zones]; cnt = []; pr = 0
        for z in ze: cnt.append(max(1, round((z - pr) * half))); pr = z
        def qs(p):
            q, m, pr = [0.0], [], 0.0
            for i, (mt, ed, ep) in enumerate(zones):
                e1 = min(1, ed(p) if callable(ed) else ed); last = i == len(zones) - 1; top = 1.0 if last else e1 - ep
                for j in range(cnt[i]): q.append(lerp(pr, top, (j + 1) / cnt[i])); m.append((i, 0))
                if not last: q.append(e1 + ep); m.append((i, 1)); pr = e1 + ep
            return q, m
        vs, ns_, thin, fat, L = [], [], [], [], None
        for ri, (p, k, sh, cp) in enumerate(rows):
            q, m = qs(p); ring_ = q + [-x for x in q[-2:0:-1]]; L = len(ring_); ax = s.frame(p)[3]
            for x in ring_:
                v = s.P(p, x, k, sh); vs.append(v)
                if cp: n = (v - s.c(p)).normalized()
                elif s.cap(p) < .08: n = -ax if p < (s.y0 + s.y1) / 2 else ax
                else: n = s.N(p, x)
                ns_.append(n)
            if ri:
                mm = m + m[::-1]
                for j in range(L): A, B = (ri - 1) * L, ri * L; f = (A + j, B + j, B + (j + 1) % L, A + (j + 1) % L); (thin if mm[j][1] else fat).append((f, mm[j][0]))
        F = thin + fat; fs = [f for f, _ in F]; mi = [i for _, i in F]
        for e, i0 in ((0, 0), (len(rows) - 1, len(vs) - L)):      # close open ends
            f = tuple(range(i0, i0 + L)); fs.append(f[::-1] if not e else f); mi.append(len(zones) - 1 if not e else len(zones) - 1)
        c0 = fs[len(thin)]; n = (vs[c0[1]] - vs[c0[0]]).cross(vs[c0[3]] - vs[c0[0]])
        mid = fat[len(fat) // 2][0]; n = (vs[mid[1]] - vs[mid[0]]).cross(vs[mid[3]] - vs[mid[0]])
        if n.dot(ns_[mid[0]]) < 0: fs = [f[::-1] for f in fs]
        # the end caps are single n-gons whose colour would win, so put them first
        fs = fs[-2:] + fs[:-2]; mi = mi[-2:] + mi[:-2]
        o = mesh(nm('skin'), vs, fs, [z[0] for z in zones], mi, ns_); n = len(rows); j = []
        if dome[0]: j += [x for i in range(L) for r_ in (3, 2, 1) for x in (r_ * L + i, 4 * L + i)]
        if dome[1]: j += [x for i in range(L) for r_ in (n - 4, n - 3, n - 2) for x in (r_ * L + i, (n - 5) * L + i)]
        o['joint'] = j; return o


class _Side(Surf):
    e = (4e-3, 4e-3); lo = (0, 0); hi = (1, 1)
    def __init__(s, f, sg): s.f, s.sg = f, sg
    def P(s, a, b): return s.f.pt(a, b, s.sg)
    def N(s, a, b): d0, d1 = s._d(a, b); return (d0.cross(d1) * s.sg).normalized()


class Fin:
    """a flat piece rooted on a line. base: (A, B) or f(a). d0, d1: direction it grows at each end of the root (it fans between).
    h: length, or list along the root, or function. bend(a, metres out) pushes it sideways. Coordinates: a along the root, b outward 0..1."""

    def __init__(s, base, d0, d1=None, h=.02, sink=.003, bend=None, t0=.0032, t1=.0018, ease=.1, rnd=.2, soft=.55):
        s.base = base if callable(base) else (lambda a, A=V(base[0]), B=V(base[1]): A.lerp(B, a)); s.d0 = d0 if callable(d0) else V(d0).normalized(); s.d1 = None if callable(d0) else V(d1 or d0).normalized(); s.h0 = curve(h); s.rnd, s.soft = rnd, soft; s.sink, s.bend, s.t0, s.t1, s.ease = sink, bend, t0, t1, ease
        s.top, s.bot = _Side(s, 1), _Side(s, -1)
    def h(s, a):
        k = 1.0
        for u in (a, 1 - a):
            if u < s.rnd: k *= lerp(s.soft, 1, math.sqrt(max(0, 1 - (1 - u / s.rnd) ** 2)))
        return s.h0(a) * k
    def dir(s, a): return s.d0.lerp(s.d1, a).normalized() if not callable(s.d0) else s.d0(a)
    def nrm(s, a): t = s.base(min(1, a + .01)) - s.base(max(0, a - .01)); return t.cross(s.dir(a)).normalized()
    def pt(s, a, b, sg=0):
        a = min(max(a, 0), 1); b = min(max(b, 0), 1); h = s.h(a); n = s.nrm(a); v = s.base(a) + s.dir(a) * (b * (h + s.sink) - s.sink) + n * (s.bend(a, b * h) if s.bend else 0); v += n * noise.noise(v * 60) * .0005
        if sg:
            g = lambda u: 1 if u > s.ease else math.sqrt(max(0, 1 - (1 - u / s.ease) ** 2)); v += n * (sg * .5 * lerp(s.t0, s.t1, b ** .7) * g(a) * g(1 - a) * g(1 - b))
        return v
    def skin(s, mat, edge=None, na=8, nb=3, bands=None, under=None):
        """edge: colour of the very rim. bands: [(mat, b end), ...] across the fin. under: colour of the other face."""
        e0 = s.ease * .4; A = [0, e0] + [lerp(e0, 1 - e0, .5 - .5 * math.cos(pi * i / na) if s.rnd > .15 and na > 4 else i / na) for i in range(1, na)] + [1 - e0, 1]; mats = [mat]; B = [(0, 0)]
        if bands:
            mats = [m for m, _ in bands]; pr = 0
            for i, (m, e) in enumerate(bands):
                k = max(1, round((e - pr) * nb)); last = i == len(bands) - 1; hi = 1 - s.ease * .4 if last else e - .02
                B += [(lerp(pr, hi, (j + 1) / k), i) for j in range(k)]
                if not last: B.append((e + .02, i + 1)); pr = e + .02
        else: B += [((1 - s.ease * .4) * (j + 1) / nb, 0) for j in range(nb)]
        B.append((1, B[-1][1])); em = len(mats) if edge else None; mats = mats + ([edge] if edge else []); um = len(mats) if under else None; mats = mats + ([under] if under else [])
        idx, vs, fs, mi = {}, [], [], []; na_, nb_ = len(A), len(B)
        for sg in (1, -1):
            for i, a in enumerate(A):
                for j, (b, _) in enumerate(B):
                    rim = i in (0, na_ - 1) or j == nb_ - 1; k = (i, j, 0 if rim else sg)
                    if k not in idx: idx[k] = len(vs); vs.append(s.pt(a, b, 0 if rim else sg))
                    idx[(i, j, sg)] = idx[k]
        order = []; us = -1 if s.top.N(.5, .5).z > 0 else 1
        for sg in (1, -1):
            for i in range(na_ - 1):
                for j in range(nb_ - 1):
                    f = [idx[(i, j, sg)], idx[(i + 1, j, sg)], idx[(i + 1, j + 1, sg)], idx[(i, j + 1, sg)]]; f = f if sg > 0 else f[::-1]; rim = i in (0, na_ - 2) or j == nb_ - 2; m = um if (under and sg == us) else B[j + 1][1]
                    if len(set(f)) < 3: continue
                    f = [x for n, x in enumerate(f) if x not in f[:n]]
                    order.append((0 if rim else 1, f, em if (rim and edge) else m))
        order.sort(key=lambda o: o[0]); return mesh(nm('fin'), vs, [tuple(o[1]) for o in order], mats, [o[2] for o in order])
    def rays(s, mat, n=6, b0=.06, b1=.92, w=.0009, th=.0005, both=True, up=False, seg=2, a0=.1, a1=.9, jit=.012):
        o = []
        for i in range(n):
            a = lerp(a0, a1, i / max(1, n - 1)) + R.uniform(-jit, jit)
            for f in (((s.top if s.top.N(.5, .5).z > 0 else s.bot),) if up else (s.top, s.bot) if both else (s.top,)): o.append(f.stroke([(a, b0), (a, (b0 + b1) / 2), (a, b1)], [w, w * .9, w * .35], mat, th, n=seg))
        return o


class Dome(Surf):
    """a turned form with (x, y) as coordinates: the distance from the middle runs along the profile [(radius, z), ...] from the top out"""
    def __init__(s, prof, c=(0, 0, 0), lump=.0006, wave=None, tilt=(0, 0, 0), inset=0.0):
        s.c = V(c); d = [0.0]
        for a, b in zip(prof, prof[1:]): d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        s.L = d[-1]; s.r = pchip(d, [max(0, p[0] - inset) for p in prof]); s.z = pchip(d, [p[1] - inset for p in prof]); s.lump = lump; s.wave = wave; s.R = Euler(tilt).to_matrix(); s.e = (2e-4, 2e-4)
    def P(s, x, y):
        d = min(math.hypot(x, y), s.L); a = math.atan2(y, x); r, z = s.r(d), s.z(d)
        if s.wave: k = s.wave(a, d / s.L); r += k[0]; z += k[1]
        v = V((r * math.cos(a), r * math.sin(a), z)); v *= 1 + noise.noise(v * 45 + V((3, 1, 7))) * s.lump / max(.01, v.length); return s.R @ v + s.c
    def N(s, x, y): a, b = s._d(x, y); return a.cross(b).normalized()
    def pol(s, d, a): return (d * s.L * math.cos(a), d * s.L * math.sin(a))
    def skin(s, mat, nr=8, ns=20, d0=0.0, d1=1.0, bands=None):
        """bands: [(mat, d end), ...] coloured rings"""
        ds = [(lerp(d0, d1, i / nr), 0) for i in range(nr + 1)]; mats = [mat]
        if bands:
            mats = [b[0] for b in bands]; ds = []; pr = d0
            for i, (m, e) in enumerate(bands): k = max(1, round((e - pr) / (d1 - d0) * nr)); ds += [(lerp(pr, e, j / k) + (.008 if j == 0 and i else 0), i) for j in range(k)] + [(e - (.008 if i < len(bands) - 1 else 0), i)]; pr = e
        vs, nn, thin, fat = [], [], [], []
        for i, (d, m) in enumerate(ds):
            for k in range(ns): a = 2 * pi * k / ns; x, y = s.pol(max(d, 1e-4), a); vs.append(s.P(x, y)); nn.append(s.N(*s.pol(max(d, .02), a)))
            if i:
                for k in range(ns): A, B = (i - 1) * ns, i * ns; (fat if ds[i - 1][1] == m else thin).append(((A + k, B + k, B + (k + 1) % ns, A + (k + 1) % ns), m))
        F = thin + fat; return mesh(nm('dome'), vs, [f for f, _ in F], mats, [m for _, m in F], nn)


class Stalk(Surf):
    """a round form along any path: fingers, trunks. t runs 0..1 from the root, q goes once round in 0..2 (q=0 faces ref)"""
    e = (4e-3, 4e-3); lo = (0, -9); hi = (1, 9)
    def __init__(s, pts, rads, ref=(0, -1, 0), tip=.12, lump=.0010, freq=40, seed=0):
        t = np.linspace(0, 1, len(pts)); s.x = [pchip(t, [p[i] for p in pts]) for i in range(3)]; s.r = curve(rads); s.ref = V(ref); s.tip, s.lump, s.freq = tip, lump, freq; s.off = V((seed * 2.3, 1, seed))
    def c(s, t): return V([f(t) for f in s.x])
    def T(s, t): return (s.c(min(1, t + .01)) - s.c(max(0, t - .01))).normalized()
    def P(s, t, q):
        t = min(max(t, 0), 1); c, T = s.c(t), s.T(t); U = (s.ref - T * s.ref.dot(T)).normalized(); W = T.cross(U); k = 1.0
        if t > 1 - s.tip: k = math.sqrt(max(0, 1 - ((t - 1 + s.tip) / s.tip) ** 2))
        d = U * math.cos(pi * q) + W * math.sin(pi * q); v = c + d * (s.r(t) * k); return v + d * (noise.noise(v * s.freq + s.off) * s.lump * k)
    def N(s, t, q):
        if t > .985: return s.T(1)
        a, b = s._d(t, q); return b.cross(a).normalized()
    def skin(s, mat, nr=8, ns=12, tipmat=None, tipt=.9):
        ts = [i / nr * (1 - s.tip) for i in range(nr)] + [1 - s.tip * k for k in (1, .55, .2, .02)]; vs, nn, fs, mi = [], [], [], []
        for i, t in enumerate(ts):
            for j in range(ns): q = 2 * j / ns; vs.append(s.P(t, q)); nn.append(s.N(t, q))
            if i:
                for j in range(ns): A, B = (i - 1) * ns, i * ns; fs.append((A + j, A + (j + 1) % ns, B + (j + 1) % ns, B + j)); mi.append(1 if tipmat and t > tipt else 0)
        vs.append(s.P(1, 0)); nn.append(s.T(1)); n = len(vs) - 1; B = (len(ts) - 1) * ns; fs += [(B + j, B + (j + 1) % ns, n) for j in range(ns)]; mi += [1 if tipmat else 0] * ns
        return mesh(nm('skin'), vs, fs, [mat] + ([tipmat] if tipmat else []), mi, nn)


def rock(rx, ry, h, hexv='#6D7682', seed=0, sq=.72, crust=5):
    """small lump of rock to sit on, with pink crust and a few barnacles. Returns (surface, pieces)"""
    F = Loft([(-ry, 0, rx * .92, h * .8, .006), (-ry * .3, 0, rx, h, .006), (ry * .4, 0, rx * .96, h * .96, .006), (ry, 0, rx * .85, h * .8, .006)], n0=ry * .62, n1=ry * .62, sq=sq, lump=.0065, freq=24, seed=seed + 1); m = [F.skin([(C(hexv, .25), .52, .01), (C(mix(hexv, INK, .35), .2), 1)], None, None, 9, 14)]; seen = []
    for k in range(200):
        p, q = R.uniform(-.75, .75) * ry, R.uniform(.20, .46) * R.choice((-1, 1)); c = F.P(p, q); i = len(seen); r = R.uniform(.0060, .0100) if i < crust else .0038
        if any((c - u).length < r + v + .002 for u, v in seen): continue
        seen.append((c, r)); n = F.N(p, q)
        if i < crust: m.append(F.blob(p, q, r, r * .85, C('#C9808C' if i % 3 else '#A9A458', .25), n=11, wob=.22, th=.0007, grid=.006))
        else: m += [cone(c, n, .0060, .0036, C('#E9E0CC', .3), 7), egg(c + n * .0042, n, (.0012, .0012, .0016), 1.5, C('#4A4A50', .2), 5, 1)]
        if i > crust + 2: break
    return F, m


# ---------------------------------------------------------------- faces
def egg(c, d, rad, phi, mat, seg=12, n=3, rt=None, lip=0.0, back=0.0):
    """clean cap of an ellipsoid looking along d: eyeballs, pupils, lids. rad: (across, tall, deep); phi: how far it wraps; lip turns the edge in"""
    c, d = V(c), V(d).normalized(); up = V((0, 0, 1)); up = V((0, -1, 0)) if abs(d.z) > .95 else up; rt = up.cross(d).normalized() if rt is None else rt; up = d.cross(rt); rx, ry, rz = rad if isinstance(rad, (tuple, list)) else (rad,) * 3; vs, fs, nn = [c + d * rz], [], [d]
    th = [phi * (i + 1) / n for i in range(n)]
    for i, t in enumerate(th + ([phi] if lip else [])):
        k = 1 - lip if i == n else 1
        for j in range(seg):
            a = 2 * pi * (j + .5 * (i % 2)) / seg; x, y, z = math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t); vs.append(c + rt * (x * rx * k) + up * (y * ry * k) + d * (z * rz * k)); q = rt * (x / rx) + up * (y / ry) + d * (z / rz); nn.append(q.normalized() if i < n else (q.normalized() - d * .8).normalized())
    m = len(th) + (1 if lip else 0); fs = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for i in range(m - 1):
        for j in range(seg):
            A, B = 1 + i * seg, 1 + (i + 1) * seg; j2 = (j + 1) % seg
            fs += [(A + j, B + j, A + j2), (A + j2, B + j, B + j2)] if i % 2 == 0 else [(A + j, B + j, B + j2), (A + j, B + j2, A + j2)]
    return mesh(nm('egg'), vs, fs, mat, normals=nn)


def bead(c, look, r, iris='#E9D9A6', pup=.62, slit=None, lid=None, phi=1.15, axis=None, flat=.86, glint=1.0, skin=None, ringc=None, pupil=BLACK):
    """one eye. Returns (open pieces, shut pieces). lid: hex of a brow lid, axis: where it leans; slit: (wide, tall) pupil; skin: closed lid hex; ringc: soft rim"""
    c, d = V(c), V(look).normalized(); up = V((0, 0, 1)); rt = up.cross(d).normalized(); up = d.cross(rt); pw, ph = slit or (pup, pup * 1.06)
    op = [egg(c, d, (r, r, r * flat), 1.9, C(iris, .92), 12, 3), egg(c + d * r * flat * .78, d, (r * pw, r * ph, r * .30), 1.6, C(pupil, 1.0), 12, 2), egg(c + d * r * (flat * .78 + .24) + up * r * ph * .40 + rt * r * pw * .26, d, r * .19 * glint, 1.5, eye_white(), 7, 1)]
    if ringc: op.append(egg(c - d * r * .55, d, (r * 1.17, r * 1.15, r * 1.0), 1.7, C(ringc, .3), 12, 3))
    if lid: q = V(axis or up + d * .12).normalized(); op.append(egg(c, q, (r * 1.1, r * 1.1, r * 1.06), phi, C(lid, .3), 12, 3, lip=.16))
    sk = skin or lid or '#888888'; sh = [egg(c, d, (r * 1.08, r * 1.08, r * flat * 1.12), 1.9, C(sk, .3), 10, 2)]
    arc = [c + d * r * 1.1 * math.cos(t) * flat + rt * r * 1.1 * math.sin(t) - up * r * (.02 + .32 * math.cos(t)) for t in (-1.05, -.4, .4, 1.05)]; sh.append(tube(arc, [r * .07, r * .15, r * .15, r * .07], C(mix(sk, INK, .7)), 3, 1))
    return op, sh


def eyes_on(F, p, q, r, sink=.34, fwd=.45, up=.12, tilt=None, **k):
    """a pair of eyes on a Loft. fwd, up turn the gaze. tilt > 0 sulks, < 0 worries (needs lid=hex)"""
    op, sh = [], []
    for s in (-1, 1):
        n = F.N(p, q * s); c = F.P(p, q * s) - n * r * sink; look = n + V((0, -fwd, up)); kw = dict(k)
        if tilt is not None: kw['axis'] = V((0, 0, 1)) - n * .05 + V((0, -tilt, 0))
        a, b = bead(c, look, r, **kw); op += a; sh += b
    return op, sh


def mouth(F, path, r, mat, lift=.0002, seg=5, per=2):
    """a line round the snout: path from the corner forward, mirrored to the other side"""
    a = [F.at(p, q, lift) for p, q in path]; b = [F.at(p, -q, lift) for p, q in path[::-1]]; w = r if not isinstance(r, (int, float)) else [r * (.5 if i == 0 else 1) for i in range(len(path))]
    return tube(a + b, list(w) + list(w)[::-1], mat, seg, per, decal=True)


def both(f):
    """run f(side) for both sides, collect"""
    o = []
    for s in (-1, 1): r = f(s); o += r if isinstance(r, list) else [r]
    return o


# ---------------------------------------------------------------- finish
def done(name, parts, size=.145, parents=None, ao=.026, center=True):
    """scale the longest side to size, stand on z = 0, centre, wrap as an Asset"""
    objs = list({id(o): o for _, os_ in parts.values() for o in os_}.values()); show = [o for k, (_, os_) in parts.items() if not k.endswith('_shut') for o in os_]; co = [v.co for o in show for v in o.data.vertices]
    lo, hi = [min(c[i] for c in co) for i in range(3)], [max(c[i] for c in co) for i in range(3)]; k = size / max(b - a for a, b in zip(lo, hi)); off = V((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])) if center else V((0, 0, -lo[2])); M = Matrix.Scale(k, 4) @ Matrix.Translation(off)
    for o in objs: o.data.transform(M)
    out = {n: (tuple((V(p) + off) * k) if p is not None else None, o) for n, (p, o) in parts.items()}; cnt = {}
    for n, (_, os_) in parts.items():
        for o in os_: t = 'shut' if n.endswith('_shut') else o.name.rstrip('0123456789.'); cnt[t] = cnt.get(t, 0) + K._tris(o)
    print(f'BUILT {name} scale {k:.2f} visible {sum(cnt.values()) - cnt.get("shut", 0)}', cnt); return Asset(name, out, tris=10 ** 9, ao=ao, parents=parents)


ALL = {}
def creature(f): ALL[f.__name__] = f; return f


# ---------------------------------------------------------------- fish fittings
def tailfin(F, h, fan=.6, fan0=None, tall=.8, at=None, **k):
    """caudal fin at the end of the body; h runs from the lower lobe (0) to the upper (1)"""
    e = at or F.y1 - .003; c, S, U, T, w, u, d = F.frame(e); lo, hi = -d * tall, u * tall
    return Fin(lambda a: c + U * lerp(lo, hi, a), T - U * (fan0 or fan), T + U * fan, h, **{'sink': .006, 't0': .0042, 't1': .002, **k})
def backfin(F, a, b, h, lean=.45, q=0.0, **k):
    """fin along the back between two points of the body (q=1 for the belly)"""
    s = -1 if q else 1; return Fin(lambda t: F.P(lerp(a, b, t), q), (0, lean, s), None, h, **{'t0': .0036, 't1': .0018, **k})
def sidefin(F, s, p0, q0, p1, q1, d0, d1, h, **k):
    """paired fin rooted on the flank from (p0, q0) to (p1, q1); directions are given for the right side"""
    m = lambda d: (d[0] * s, d[1], d[2]); return Fin(lambda a: F.P(lerp(p0, p1, a), s * lerp(q0, q1, a)), m(d0), m(d1), h, **k)
def spiny(n, prof, dip=.22):
    """height function with a point at every spine"""
    f = curve(prof); return lambda a: f(a) * (1 - dip * abs(math.sin(pi * (n - 1) * a)) ** .8)
def wob(b, amp, f, ph=0.0): return lambda p: b + amp * math.sin(p * f + ph)


def fish_parts(body, tail, piv, fr, fl, pfr, eyes, epiv, **more):
    p = {'body': (None, body), 'tail': (piv, tail), 'finL': ((-pfr[0], pfr[1], pfr[2]), fl), 'finR': (tuple(pfr), fr), 'eyes_open': (epiv, eyes[0]), 'eyes_shut': (epiv, eyes[1])}; p.update(more); return p


# ================================================================ kelp edge and old street
@creature
def catshark():
    bx = [(-.080, -.014), (-.050, -.001), (-.015, .008), (.020, .001), (.048, -.011), (.082, .002)]
    F = Loft([(-.075, 0, .0125, .0075, .0062), (-.056, 0, .0178, .0122, .0085), (-.030, 0, .0170, .0142, .0090), (-.002, 0, .0132, .0125, .0085), (.030, 0, .0078, .0084, .0066), (.056, 0, .0044, .0054, .0044), (.078, 0, .0022, .0030, .0026)], n0=.015, sq=.92, bx=bx)
    back, side, belly = C('#B78B5A', .35), C('#D6B283', .35), C('#F5E8CF', .35); S = .010; Z = [(back, wob(.34, .02, 150), .04), (side, .62, .03), (belly, 1)]
    body = [F.skin(Z, None, S, 14, 14, (0, 1))]; tail = [F.skin(Z, S, None, 10, 14, (1, 0))]; dk = C('#4A2C20', .35); sad = C('#96693E', .35); fc = C('#C1986A', .3)
    for i, p in enumerate((-.045, -.028, -.012, .021, .037, .052)): (body if p < S else tail).append(F.blob(p, R.uniform(-.04, .04), .0040, .0085 if p < .03 else .0055, sad, n=11, wob=.25, th=.0004, grid=.004))     # faint saddles
    k = 0
    for i in range(300):    # leopard freckles, evenly scattered by keeping their distance
        p = R.uniform(-.068, .070); q = R.uniform(-.56, .56)
        if k == 0: pts = []
        v = F.P(p, q)
        if any((v - u).length < .0052 for u in pts) or abs(p - S) < .0022 or (p < -.049 and .22 < abs(q) < .46): continue
        pts.append(v); k += 1; r = R.uniform(.0010, .0018); (body if p < S else tail).append(F.blob(p, q, r, r * R.uniform(.8, 1.1), dk, n=6, th=.0007, wob=.2))
        if k > 84: break
    for s in (-1, 1):
        for i in range(5): p = -.0465 + i * .0030; body.append(F.stroke([(p, .40 * s), (p + .0008, .50 * s)], [.0005, .0006], C('#6B4430', .3), n=2))
        body.append(F.blob(-.0725, .70 * s, .0018, .0026, C('#8F5F38', .3), n=7, th=.0012))
    body.append(mouth(F, [(-.0600, .80), (-.0655, .76), (-.0705, .74), (-.0735, .74)], .0009, C('#5B3426')))
    d1, d2 = backfin(F, .0105, .0225, [.0095, .0120, .0085], .75, rnd=.3), backfin(F, .0375, .0475, [.0070, .0090, .0065], .75, rnd=.3); tail += [d1.skin(fc, na=5, nb=2), d2.skin(fc, na=5, nb=2)]
    cu = Fin(lambda a: F.P(lerp(.052, .0775, a), 0), (0, .7, 1), (0, 1, .55), [.0035, .0050, .0055, .0075], t0=.003, sink=.002); cl = Fin(lambda a: F.P(lerp(.050, .0775, a), 1), (0, .5, -1), (0, 1, -.75), [.0040, .0085, .0060, .0022, .0060], t0=.003, sink=.002); tail += [cu.skin(fc, na=6, nb=1), cl.skin(fc, na=8, nb=1)]
    for f, n in ((cu, 4), (d1, 3), (d2, 2)):
        for i in range(n): a = (i + .8) / (n + .6); tail += [f.top.blob(a, .5, .0013, .0011, dk, n=6, th=.0004), f.bot.blob(a, .5, .0013, .0011, dk, n=6, th=.0004)]
    body += [sidefin(F, s, -.006, .66, .003, .70, (.75, .5, -.12), (.5, .85, -.1), [.0105, .0110, .0080], t0=.003).skin(fc, na=4, nb=2) for s in (-1, 1)]
    fins = []
    for s in (1, -1):
        f = sidefin(F, s, -.0400, .60, -.0270, .64, (.92, .30, -.10), (.62, .78, -.08), [.0170, .0225, .0215, .0150], t0=.0048, t1=.0024, rnd=.3); o = [f.skin(fc, na=6, nb=2, under=belly)]
        g = f.top if (f.top.N(.5, .5).z > 0) else f.bot; o += [g.blob(a, b, .0014, .0014, dk, n=6, th=.0005) for a, b in ((.25, .35), (.5, .6), (.7, .35), (.38, .8), (.75, .7))]; fins.append(o)
    ey = eyes_on(F, -.0575, .345, .0058, sink=.30, fwd=.35, up=.25, iris='#C8C58A', slit=(.80, .44), skin='#B78B5A', lid='#A47A4C', phi=.80, tilt=-.15)
    return done('catshark', fish_parts(body, tail, F.c(S), fins[0], fins[1], F.P(-.0335, .62), ey, F.c(-.058)), .155)


@creature
def thornbackRay():
    top, pale, dk, cream, thorn = C('#8C6C4F', .35), C('#F2D9A2', .35), C('#45301F', .35), C('#F4EBDA', .35), C('#F8EFD9', .5)
    y0, y1 = -.057, .036; H = [.003, .011, .022, .036, .052, .066, .060, .040, .022, .012]
    bx = [(.02, 0), (.045, .003), (.065, .010), (.09, .006)]; F = Loft([(-.066, 0, .0040, .0028, .0030), (-.045, 0, .0110, .0062, .0045), (-.020, 0, .0150, .0098, .0055), (.010, 0, .0120, .0088, .0052), (.034, 0, .0062, .0062, .0044), (.060, 0, .0040, .0046, .0036), (.088, 0, .0024, .0030, .0026)], n0=.006, bx=bx)
    S = .034; Z = [(top, .52, .02), (cream, 1)]; body = [F.skin(Z, None, S, 12, 12, (0, 1))]; tail = [F.skin(Z, S, None, 9, 10, (1, 0))]; fins = {}
    for s in (1, -1):       # the wings: rooted under the body, waved like a cloth that has just settled
        g = (lambda a: 1 - a) if s > 0 else (lambda a: a); hh = pchip(np.linspace(0, 1, 10), H)
        w = Fin(lambda a, g=g, s=s: V((s * .003, lerp(y0, y1, g(a)), -.0005)), (s, .05, 0), None, lambda a, g=g: hh(g(a)), sink=.003, t0=.0125, t1=.0026, rnd=.03, ease=.07, bend=lambda a, m, g=g, s=s: .0045 * math.sin(m / .066 * 2.6) + .0050 * (m / .066) ** 2 * math.sin(g(a) * 9 + (1.2 if s > 0 else 2.0)) + .0070 * (m / .066) ** 4)
        o = [w.skin(top, edge=C('#C7A274', .3), na=12, nb=4, under=cream)]; at = lambda x, y, g=g, w=w: (lambda a: (a, (x - .003 + .003) / (w.h(a) + .003)))(g((y - y0) / (y1 - y0)))
        for x, y, r in ((.030, -.004, .0056), (.046, .006, .0042), (.022, .016, .0040), (.026, -.024, .0040)):
            x += R.uniform(-.002, .002); y += R.uniform(-.002, .002); o.append(w.top.blob(*at(x, y), r, r * .95, pale, n=10, th=.0005, grid=.004)); o.append(w.top.blob(*at(x, y), r * .36, r * .36, dk, n=7, th=.0009)); m = 7
            for i in range(m): t = 2 * pi * i / m + R.random(); o.append(w.top.blob(*at(x + r * 1.45 * math.cos(t), y + r * 1.45 * math.sin(t)), .0011, .0011, dk, n=5, th=.0006))
        for i in range(60):
            y = R.uniform(-.036, .026); x = R.uniform(.014, .060); a, b = at(x, y)
            if b < .9 and all(math.hypot(x - u, y - v) > r + .0042 for u, v, r in ((.030, -.004, .0060), (.046, .006, .0044), (.022, .016, .0042), (.026, -.024, .0042))) and len(o) < 58: r = R.uniform(.0009, .0017); o.append(w.top.blob(a, b, r, r, dk if R.random() < .7 else pale, n=5, th=.0006))
        fins[s] = o
    for i in range(11):     # bucklers: a thorn on every button down the spine
        p = -.012 + i * .0090; c = F.P(p, 0); r = .0021 if i < 6 else .0017; o = body if p < S else tail; o.append(F.blob(p, 0, r * 1.25, r * 1.25, pale, n=7, th=.0009)); o.append(cone(c, (R.uniform(-.1, .1), .45, 1), .0052, r * .8, thorn))
    for i, p in enumerate((.044, .054, .064, .074)): tail.append(F.stroke([(p, -.50), (p + .001, 0), (p, .50)], [.0012, .0018, .0012], dk, th=.0004, n=5, wide=True))
    for p in (.0675, .0785): tail.append(backfin(F, p, p + .008, [.0070, .0085, .0065], .5, rnd=.3).skin(C('#A5825C', .3), edge=pale, na=4, nb=2))
    for s in (-1, 1):
        body.append(F.blob(-.0235, .23 * s, .0022, .0028, C('#2B1D16', .4), n=8, th=.0004)); body += [F.blob(p, q * s, .0012, .0012, dk, n=5) for p, q in ((-.044, .16), (-.008, .24), (.006, .22), (.020, .2))]
        body += [F.stroke([(-.026 + i * .0036, .80 * s), (-.0255 + i * .0036, .88 * s)], [.0003, .0006], C('#B79A86', .3), n=2) for i in range(4)]
    body.append(F.stroke([(-.036, .84), (-.0385, .93), (-.0385, 1.07), (-.036, 1.16)], [.0004, .0009, .0009, .0004], C('#9A6A5C', .3), n=5))     # the smile underneath
    op, sh = [], []
    for s in (-1, 1):
        c = F.P(-.0310, .27 * s) + V((0, 0, .0010)); a, b = bead(c, (s * .75, -.55, .55), .0056, iris='#E2B94A', slit=(.70, .50), lid='#735539', skin='#8C6C4F', phi=1.0, axis=(-s * .45, .25, 1), ringc='#735539'); op += a; sh += b; d = V((s * .75, -.55, .55)).normalized(); u = V((0, 0, 1)); rt = u.cross(d).normalized(); u = d.cross(rt)
        for j in (-1, 0, 1): op.append(egg(c + d * .0056 * .97 + u * .0014 + rt * j * .0017, d, (.0009, .0016, .0009), 1.5, C('#C99A34', .6), 6, 1))      # the frilled curtain over the pupil
    return done('thornbackRay', {'body': (None, body), 'tail': (F.c(S), tail), 'finL': ((-.010, 0, 0), fins[-1]), 'finR': ((.010, 0, 0), fins[1]), 'eyes_open': (F.c(-.031), op), 'eyes_shut': (F.c(-.031), sh)}, .150)


@creature
def johnDory():
    F = Loft([(-.060, .004, .0060, .0090, .0080), (-.044, .003, .0112, .0235, .0220), (-.018, .001, .0135, .0360, .0350), (.010, 0, .0118, .0335, .0330), (.031, 0, .0066, .0165, .0165), (.0415, 0, .0040, .0062, .0060), (.050, 0, .0034, .0052, .0052)], n0=.010, sq=[1.0, 1.12, 1.15, 1.0], bx=[(-.06, .002), (-.02, 0), (.02, 0), (.05, .005)])
    back, gold, belly = C('#86763A', .4), C('#CDB25A', .45), C('#E9DFBC', .4); S = .026; Z = [(back, wob(.20, .02, 120), .05), (gold, .66, .06), (belly, 1)]; body = [F.skin(Z, None, S, 12, 16, (0, 1))]; tail = [F.skin(Z, S, None, 5, 16, (1, 0))]
    brown, blue, pale, blk = C('#6A5226', .4), C('#A9C8BC', .5), C('#F3E2A0', .5), C('#22252A', .55)
    for s in (-1, 1):
        for i, q in enumerate((.18, .27, .36, .60, .69, .79)):    # wavy lines the length of the flank
            a = -.034 + .010 * abs(q - .5) * 2; f = lambda t: q * s + .018 * s * math.sin(t * 190 + i * 1.3); P = [lerp(a, S, j / 4) for j in range(5)]; body.append(F.stroke([(p, f(p)) for p in P], [.0004, .0012, .0014, .0012, .0011], brown if i % 2 == 0 else blue, n=6, th=.0005)); tail.append(F.stroke([(S, f(S)), (.034, lerp(f(.034), .5 * s, .15)), (.041, lerp(f(.040), .5 * s, .3))], [.0011, .0009, .0002], brown if i % 2 == 0 else blue, n=3, th=.0005))
        body.append(F.blob(-.0085, .495 * s, .0112, .0112, pale, n=16, wob=.04, th=.0010)); body.append(F.blob(-.0085, .495 * s, .0086, .0088, blk, n=15, wob=.05, th=.0018, grid=.005))
        lp, lq = F.metric(-.0085, .495 * s)      # Saint Peter's thumbprint, whorl and all
        for r_ in (.0057, .0028): body.append(F.stroke([(-.0085 + r_ * math.cos(t) / lp, (.495 * s) + r_ * 1.05 * math.sin(t) / lq) for t in [2 * pi * j / 8 * (.93) + r_ * 400 for j in range(9)]], [.0004] * 9, C('#5C636B', .5), n=8, th=.0026))
        body.append(F.stroke([(-.0355, .30 * s), (-.0290, .45 * s), (-.0290, .62 * s), (-.0350, .80 * s)], [.0005, .0013, .0013, .0004], brown, n=6)); body += [F.stroke([(-.0405, .52 * s), (-.0345, (.50 + j * .09) * s)], [.0008, .0003], brown, n=2) for j in (-1, 0.2, 1.3)]
    lipc = C('#D8BE74', .45); jz = [(.0092, -.0415, -.0150), (.0082, -.0530, -.0085), (.0048, -.0625, .0010), (0, -.0660, .0040)]; bz_ = F.bx(-.055)
    ar = lambda pts, k: [V((bz_ + x, y, z)) for x, y, z in pts] + [V((bz_ - x, y, z)) for x, y, z in pts[-2::-1]]
    body.append(tube(ar([(x * .95, y + .0015, z + .0062) for x, y, z in jz], 1), [.0014, .0021, .0024, .0026, .0024, .0021, .0014], lipc, 6, 1)); mt = E((bz_, -.0530, -.0020), (.0070, .0100, .0060), C('#6B3A2C', .4), 40, rot=(-.75, 0, 0)); body.append(mt)
    jaw = [E((bz_, -.0510, -.0112), (.0078, .0135, .0085), gold, 90, rot=(-.80, 0, 0)), tube(ar(jz, 1), [.0015, .0022, .0025, .0027, .0025, .0022, .0015], C('#DCCB96', .45), 6, 1)]      # the drawbridge mouth, always disappointed
    h = [.017, .027, .032, .032, .028, .022, .014]; D = backfin(F, -.030, .004, spiny(9, h, .36), .55, rnd=.06, sink=.004); fcol = C('#9C8A4C', .35); fin = [D.skin(fcol, na=16, nb=1)] + D.rays(brown, 8, a0=.03, a1=.96, jit=.002, w=.0011)
    for i in range(8):
        a = i / 8 + .01; c = D.pt(a, .93); L = [.024, .034, .040, .040, .036, .030, .022, .014][i]; sw = R.uniform(-.004, .004); fin.append(tube([c, c + V((sw * .3, L * .35, L * .26)), c + V((sw, L * .75, L * .22)), c + V((sw * 1.6, L * 1.05, L * -.02))], [.0014, .0012, .0010, .0005], C('#7D6B36', .35), 3, 1))
    d2 = backfin(F, .0070, .0330, lambda a: .0085 * (1 + .10 * math.sin(a * 30)), .35, rnd=.15); a1 = backfin(F, -.012, .0010, spiny(4, [.010, .012, .009]), .55, q=1); a2 = backfin(F, .0040, .0330, lambda a: .0085 * (1 + .10 * math.sin(a * 28)), .35, q=1, rnd=.15); body += [f.skin(fcol, na=n, nb=1) for f, n in ((d2, 9), (a1, 7), (a2, 9))] + d2.rays(brown, 6, seg=1) + a2.rays(brown, 6, seg=1)
    for p in (.012, .019, .026):
        for q in (.03, .97): c = F.P(p, q); body.append(cone(c, (0, .5, 1 if q < .5 else -1), .0036, .0014, C('#E9DDB2', .5), 4))
    t = tailfin(F, [.0175, .0195, .0205, .0205, .0195, .0180], .42, tall=1.0); tail += [t.skin(C('#D8C68A', .35), edge=blk, na=7, nb=2)] + t.rays(brown, 6)
    for s in (-1, 1): f = sidefin(F, s, -.032, .93, -.024, .95, (.22, .45, -1), (.12, .80, -.75), [.0230, .0330, .0190], t0=.0032, rnd=.12); body += [f.skin(C('#3B352C', .4), na=5, nb=1)]
    Rr, L_, pv = pecs(F, -.0235, .55, .66, [.0120, .0135, .0110], C('#DCC98C', .35), brown, (.9, .55, .15), (.7, .8, -.2), rnd=.35)
    ey = eyes_on(F, -.0400, .215, .0078, sink=.30, fwd=.35, up=.05, iris='#EFC65A', pup=.56, skin='#A8924A', lid='#7F6D34', phi=1.02, tilt=-.40)
    p = fish_parts(body, tail, F.c(S), Rr, L_, pv, ey, F.c(-.04)); p['finD'] = (tuple(F.P(-.013, 0)), fin); p['jaw'] = ((bz_, -.0400, -.0130), jaw); return done('johnDory', p, .150)


@creature
def anglerfish():
    F = Loft([(-.052, .0010, .0320, .0065, .0080), (-.038, .0005, .0440, .0130, .0095), (-.014, 0, .0455, .0185, .0100), (.008, 0, .0320, .0175, .0095), (.028, 0, .0165, .0130, .0080), (.048, 0, .0088, .0090, .0066), (.064, 0, .0056, .0068, .0054)], n0=.012, sq=.95, bx=[(-.05, 0), (.02, 0), (.045, .005), (.065, .012)], lump=.0014, freq=34)
    base, dark, lite, belly = C('#8F5F3A', .35), C('#472E22', .35), C('#D9AE72', .35), C('#EFE0C4', .35); S = .022; Z = [(base, .56, .03), (belly, 1)]; body = [F.skin(Z, None, S, 10, 16, (0, 1))]; tail = [F.skin(Z, S, None, 6, 12, (1, 0))]; seen = []
    for i in range(400):    # camouflage: three sizes of blotch that never touch
        p, q = R.uniform(-.040, .055), R.uniform(-.48, .48); r = R.choice([.0068, .0050, .0032, .0021]); v = F.P(p, q)
        if abs(p - S) < r + .0006 or any((v - u).length < r + k + .0012 for u, k in seen) or (p < -.018 and abs(abs(q) - .23) < .10) or (p < -.03 and abs(q) < .08) or (p < -.026 and abs(q) > .30): continue
        if p > .030 and r > .004: continue
        seen.append((v, r)); m = lite if r > .006 or R.random() < .3 else dark; (body if p < S else tail).append(F.blob(p, q, r, r * R.uniform(.7, 1), m, n=10 if r > .004 else 7, wob=.2, th=.0007, grid=.0045 if r > .006 else 0, rot=R.random() * 3))
        if len(seen) > 34: break
    arc = lambda rx, y, dy, z, n=9, dz=0: [V((rx * math.sin(t), y - dy * math.cos(t), z + dz * math.cos(t))) for t in np.linspace(-1.45, 1.45, n)]; tooth = C('#FBF4E2', .7)
    body.append(E((0, -.0470, -.0008), (.0330, .0150, .0056), C('#5E2A28', .5), 70)); U = arc(.0385, -.0300, .0255, .0050); body.append(tube(U, [.0030, .0040, .0042, .0042, .0044, .0042, .0042, .0040, .0030], C('#A67549', .4), 6, 1))
    J = arc(.0420, -.0290, .0375, -.0030); jaw = [tube(J, [.0042, .0056, .0060, .0062, .0064, .0062, .0060, .0056, .0042], C('#A67549', .4), 7, 1), E((0, -.0450, -.0068), (.0370, .0190, .0042), belly, 60)]
    at = lambda P, t: P[int(t)].lerp(P[min(len(P) - 1, int(t) + 1)], t % 1)
    for i in range(13): t = .7 + i * (6.6 / 12) + R.uniform(-.12, .12); c = at(J, t); L = R.uniform(.0055, .0095) * (1.15 if i % 3 == 0 else .9); jaw.append(cone(c + V((0, .0010, .0040)), (0, 0, 1), L, .0015, tooth, 5, bend=(-c.x * .12, .0025, 0)))
    for i in range(9): t = 1.2 + i * .7 + R.uniform(-.1, .1); c = at(U, t); L = R.uniform(.0035, .0055); body.append(cone(c + V((0, -.0014, -.0026)), (0, .15, -1), L, .0012, tooth, 4))
    flap = lambda c, d, L, m: [leaf(c, d, L * 1.15, L * .30, m, (0, .3, 1), .0022, R.uniform(.5, 1.0))]
    for i in range(1, 8): jaw += flap(J[i] + V((0, -.004, -.0025)), (J[i].x * 26, -1.0, -.1), R.uniform(.0055, .0085), lite if i % 2 else base)        # ragged fringe
    for s in (-1, 1):
        for p in (-.026, -.012, .002, .015): c = F.P(p, .53 * s); body += flap(c, (s, .35, 0), R.uniform(.0060, .0090), R.choice([lite, base, dark]))
        for p in (.034, .046): c = F.P(p, .5 * s); tail += flap(c, (s, .7, 0), .0050, lite)
    r0 = F.P(-.0395, 0); lure = [E(r0, (.0030, .0032, .0020), dark, 40, sub=2), tube([r0, r0 + V((.0008, -.0030, .018)), r0 + V((-.0008, -.0140, .031)), r0 + V((.0010, -.0260, .0330))], [.0016, .0013, .0011, .0010], C('#A67C4E', .4), 5, 3)]; e = r0 + V((.0010, -.0275, .0315)); flesh = C('#F3C9A4', .6); lure.append(E(e, (.0030, .0028, .0030), flesh, 36, sub=2))
    for a, L in ((-.9, .0095), (.0, .0075), (.8, .0100)): lure.append(tube([e, e + V((math.sin(a) * L * .5, -.001, -L * .55)), e + V((math.sin(a) * L * .95, -.0025, -L * .9))], [.0018, .0026, .0006], flesh if a else C('#E58F6C', .6), 5, 1, flat=.4))
    for p, h in ((-.0240, .0165), (-.0100, .0110)): c = F.P(p, 0); body.append(tube([c, c + V((0, -.001, h * .6)), c + V((.001, .003, h))], [.0015, .0011, .0005], C('#A67C4E', .4), 5, 1))
    dfin = backfin(F, .0290, .0480, [.0085, .0110, .0105, .0060], .5); tail += [dfin.skin(base, edge=lite, na=7, nb=2)] + dfin.rays(dark, 4); t = tailfin(F, [.0150, .0175, .0185, .0185, .0175, .0155], .5, tall=1.0); tail += [t.skin(base, edge=lite, na=7, nb=2)] + t.rays(dark, 5)
    fins = []
    for s in (1, -1):       # pectorals like flat hands on short wrists
        f = sidefin(F, s, .0020, .52, .0120, .54, (.95, -.10, -.16), (.75, .70, -.16), [.0190, .0240, .0245, .0190], t0=.0062, t1=.0024, rnd=.25); g = f.top if f.top.N(.5, .5).z > 0 else f.bot; o = [f.skin(base, edge=lite, na=7, nb=2, under=belly)] + [g.stroke([(a, .35), (a, .92)], [.0013, .0007], dark, n=2) for a in (.18, .39, .61, .82)]; fins.append(o)
    ey = eyes_on(F, -.0290, .195, .0074, sink=-.10, fwd=1.05, up=.10, iris='#E8B048', pup=.54, skin='#8F5F3A', lid='#6B442C', ringc='#7A4F33', phi=.92, tilt=-.35)
    p = fish_parts(body, tail, F.c(S), fins[0], fins[1], F.P(.007, .52), ey, F.c(-.029)); p['jaw'] = ((0, -.0290, -.0030), jaw); p['lure'] = (tuple(r0), lure); return done('anglerfish', p, .155)


@creature
def redGurnard():
    F = Loft([(-.071, -.0065, .0085, .0060, .0070), (-.055, -.003, .0152, .0145, .0125), (-.036, 0, .0182, .0205, .0165), (-.012, 0, .0152, .0180, .0155), (.015, 0, .0098, .0120, .0108), (.038, 0, .0050, .0064, .0060), (.050, 0, .0036, .0048, .0046)], n0=.009, sq=[.80, .84, .95, 1, 1], bx=[(-.07, .003), (-.03, 0), (.01, 0), (.05, -.008)], bz=[(-.07, .002), (-.03, .001), (.05, .004)])
    red, rose, belly, dk = C('#D13A26', .5), C('#EE8468', .5), C('#FCE9DA', .5), C('#9E2419', .5); S = .014; Z = [(red, wob(.44, .015, 170)), (rose, .60, .03), (belly, 1)]; body = [F.skin(Z, None, S, 13, 14, (0, 1))]; tail = [F.skin(Z, S, None, 7, 14, (1, 0))]; sc = C('#F9C3AC', .6)
    for s in (-1, 1):
        for i in range(15):  # armour plates along the side
            p = -.030 + i * .0054
            if abs(p - S) > .0020 and p < .046: (body if p < S else tail).append(F.blob(p, (.36 + .10 * max(0, (p + .03) / .08)) * s, .0024 * (1 - i * .025), .0019, sc, n=4, wob=.05, th=.0010, rot=.0))
        for i in range(7): p = -.026 + i * .0095 + R.uniform(-.002, .002); (body if p < S - .003 else tail).append(F.blob(max(p, S + .003) if p > S - .003 else p, R.uniform(.12, .22) * s, .0036, .0022, dk, n=8, wob=.3, th=.0005))
        ck = [(-.0455, .50 * s)]; body.append(F.blob(-.0440, .52 * s, .0095, .0100, C('#E0533A', .5), n=11, th=.0012, grid=.005))        # bony cheek with its ridges
        body += [F.stroke([(-.0510, .50 * s), (-.0360 - .002 * abs(j), (.50 + j * .10) * s)], [.0009, .0003], sc, th=.0021, n=3) for j in (-1, 0, 1)]
        c = F.P(-.0335, .46 * s); body.append(cone(c, (s * .4, 1, .1), .0080, .0016, sc)); c = F.P(-.0700, .33 * s); body.append(cone(c, (s * .25, -1, .3), .0048, .0017, sc))
    body += [F.stroke([(-.0640, q), (-.0420, q * .8)], [.0004, .0009], dk, n=3) for q in (-.10, .10)]; body.append(mouth(F, [(-.0580, .74), (-.0640, .70), (-.0690, .68), (-.0708, .68)], .0010, C('#7A2018')))
    fc = C('#EC7458', .45); d1 = backfin(F, -.026, -.007, spiny(7, [.0140, .0205, .0180, .0120, .006], .34), .4); d2 = backfin(F, -.002, S - .0003, [.0100, .0105, .0095, .0085], .45); d3 = backfin(F, S + .0003, .036, [.0085, .0075, .0060, .0040], .45); a = backfin(F, -.004, S - .0003, .0075, .45, q=1); a3 = backfin(F, S + .0003, .036, [.0075, .0065, .0040], .45, q=1)
    body += [d1.skin(fc, edge=red, na=12, nb=2)] + d1.rays(dk, 6, a0=.06, a1=.94, jit=.003) + [d2.skin(fc, na=5, nb=1), a.skin(belly, na=4, nb=1)] + d2.rays(dk, 3, seg=1); tail += [d3.skin(fc, na=5, nb=1), a3.skin(belly, na=4, nb=1)] + d3.rays(dk, 3, seg=1)
    t = tailfin(F, [.0190, .0185, .0160, .0148, .0160, .0185, .0195], .6); tail += [t.skin(fc, edge=red, na=7, nb=2)] + t.rays(dk, 5); fins, legs = [], {}
    for s in (1, -1):
        f = sidefin(F, s, -.0320, .52, -.0270, .66, (.92, .22, .30), (.60, .85, -.12), [.0290, .0350, .0355, .0310, .0230], t0=.0034, t1=.0018, rnd=.22, bend=lambda a, m, s=s: .004 * math.sin(m * 70) * s); g = [f.skin(C('#F6A48C', .5), edge=red, na=9, nb=3)] + f.rays(C('#C2402C', .5), 7, a0=.07, a1=.93, w=.0010, seg=3, up=True); fins.append(g); L = []
        for i in range(3):   # three walking fingers a side
            c = F.P(-.0370 + i * .0032, .80 * s) - V((0, 0, -.001)); y = [-.017, -.007, .005][i]; L.append(tube([c, c + V((s * .0085, y * .35, .0005)), c + V((s * .0150, y * .85, -.0075)), c + V((s * .0165, y * 1.12, -.0125)), c + V((s * .0180, y * 1.12 - .0028, -.0130))], [.0023, .0022, .0019, .0017, .0013], C('#F08B70', .5), 5, 1))
        legs[s] = L
    ey = eyes_on(F, -.0500, .235, .0076, sink=.22, fwd=.45, up=.05, iris='#F4CE5C', pup=.58, skin='#D13A26', pupil='#15203A', lid='#B82F1E', phi=.9, tilt=-.25)
    p = fish_parts(body, tail, F.c(S), fins[0], fins[1], F.P(-.0295, .59), ey, F.c(-.05)); q = F.P(-.034, .80); p['legsR'] = (tuple(q), legs[1]); p['legsL'] = ((2 * F.bx(-.034) - q.x, q.y, q.z), legs[-1]); return done('redGurnard', p, .145)



# ================================================================ the quay
@creature
def mackerel():
    F = Loft([(-.072, .001, .0060, .0072, .0082), (-.055, .001, .0126, .0138, .0145), (-.030, 0, .0180, .0190, .0195), (-.004, 0, .0180, .0195, .0200), (.022, 0, .0125, .0130, .0135), (.040, 0, .0062, .0062, .0064), (.052, 0, .0040, .0038, .0038)], n0=.013, bx=[(-.07, .002), (-.02, -.001), (.02, .001), (.055, .006)])
    back, sea, silver, belly = C('#16838C', .55), C('#4FC0A8', .6), C('#C2D7DB', .7), C('#F6EDE2', .55); dark = C('#0F2F3E', .5); S = .020
    Z = [(back, wob(.27, .02, 210)), (sea, wob(.36, .02, 210)), (silver, .68, .04), (belly, 1)]
    body = [F.skin(Z, None, S, 13, 14, (0, 1))]; tail = [F.skin(Z, S, None, 7, 14, (1, 0))]
    # tiger stripes: wavy bars that never quite match left to right
    for s in (-1, 1):
        for i in range(15):
            p = -.046 + i * .0061 + R.uniform(-.0008, .0008); k = 1 if p < .012 else .8; e = R.uniform(.30, .37); w = .0016 * k; o = body if p < S else tail
            if p > .046: continue
            o.append(F.stroke([(p, .015 * s), (p + .0024, .11 * s), (p - .0010, .20 * s), (p + .0020, e * s)], [w * .6, w, w * 1.1, w * .15], dark, n=6))
    body.append(F.blob(-.0605, 0, .009, .0085, C('#13505E', .5), n=12, wob=.05, grid=.004))
    for s in (-1, 1):
        body.append(F.stroke([(-.0405, .22 * s), (-.0345, .40 * s), (-.0345, .62 * s), (-.0420, .86 * s)], [.0005, .0011, .0011, .0004], C('#6E98A0', .5), n=7)); body.append(F.blob(-.026, .52 * s, .0030, .0036, C('#1C4F5C', .5), n=8))
    body.append(mouth(F, [(-.0585, .625), (-.0640, .600), (-.0700, .56), (-.0716, .5)], .0008, C('#31444C')))
    fc = C('#2C7480', .4); ray = C('#174A58', .4)
    d1 = backfin(F, -.022, .002, spiny(6, [.0145, .0150, .0100, .0050, .002]), .35); body += [d1.skin(fc, na=10, nb=2)] + d1.rays(ray, 5, a1=.8)
    d2 = backfin(F, .0225, .0325, [.0085, .0055, .003], .7); a2 = backfin(F, .0225, .0325, [.0085, .0055, .003], .7, q=1); tail += [d2.skin(fc, na=4, nb=2), a2.skin(silver, na=4, nb=2)]
    for i in range(4):
        p = .0355 + i * .0040; h = .0040 - i * .0004
        for q in (0, 1): c = F.P(p, q); z = V((0, 0, 1 if q == 0 else -1)); tail.append(tube([c - z * .001, c + z * h * .6 + V((0, .002, 0)), c + z * h + V((0, .0045, 0))], [.0017, .0014, .0004], fc, 4, 1))
    t = tailfin(F, [.0255, .0235, .0145, .0085, .0075, .0085, .0145, .0240, .0265], .85); tail += [t.skin(fc, edge=ray, na=10, nb=2)] + t.rays(ray, 6, w=.0008)
    fins = [sidefin(F, s, -.0315, .46, -.0285, .60, (.75, .8, .05), (.55, .9, -.35), [.012, .0145, .011], t0=.0028) for s in (-1, 1)]; L, Rr = ([f.skin(fc, na=4, nb=2)] + f.rays(ray, 3) for f in fins)
    ey = eyes_on(F, -.0545, .37, .0068, iris='#EFE3A8', pup=.64, skin='#1B7680', ringc='#CFE0DD')
    pe = F.P(-.030, .52); return done('mackerel', fish_parts(body, tail, F.c(S), Rr, L, pe, ey, F.c(-.054)), .150)


def pels(F, p, h, mat, q=.86, **k):
    """little belly fins"""
    return [sidefin(F, s, p, q, p + .006, q + .02, (.35, .75, -.75), (.25, .9, -.5), h, **{'t0': .0028, **k}).skin(mat, na=4, nb=2) for s in (-1, 1)]
def pecs(F, p, q0, q1, h, mat, ray=None, d0=(.75, .8, .05), d1=(.55, .9, -.35), n=3, dp=.003, **k):
    """the pair of side fins: returns right, left, right pivot"""
    o = []
    for s in (1, -1): f = sidefin(F, s, p, q0, p + dp, q1, d0, d1, h, **{'t0': .0028, **k}); o.append([f.skin(mat, na=5, nb=2)] + (f.rays(ray, n, up=True) if ray else []))
    return o[0], o[1], F.P(p + dp / 2, (q0 + q1) / 2)
def gill(F, p, mat, q0=.30, q1=.86, bow=.006, w=.0011, n=7):
    return both(lambda s: F.stroke([(p - bow * .9, q0 * s), (p, lerp(q0, q1, .3) * s), (p, lerp(q0, q1, .65) * s), (p - bow * 1.2, q1 * s)], [w * .4, w, w, w * .4], mat, n=n))


@creature
def whiting():
    F = Loft([(-.074, .0030, .0070, .0072, .0070), (-.054, .0015, .0136, .0142, .0140), (-.032, 0, .0168, .0172, .0190), (-.006, 0, .0145, .0160, .0172), (.020, 0, .0098, .0114, .0118), (.040, 0, .0054, .0064, .0064), (.051, 0, .0038, .0050, .0050)], n0=.012, bx=[(-.07, -.004), (-.03, .001), (.01, -.001), (.05, -.008)])
    back, gold, silver, belly = C('#74857F', .5), C('#C6B585', .6), C('#D9DBD6', .7), C('#F7F0E4', .5); S = .013
    Z = [(back, wob(.27, .015, 160)), (gold, wob(.345, .012, 190), .03), (silver, .64, .04), (belly, 1)]; body = [F.skin(Z, None, S, 13, 14, (0, 1))]; tail = [F.skin(Z, S, None, 8, 14, (1, 0))]; ln = C('#8A6B35', .4); fc = C('#A9B0A2', .35); ry = C('#7C8A84', .3); wh = C('#F3EBDC', .4)
    for s in (-1, 1):       # the arched side line, and the black thumbprint at the fin
        body.append(F.stroke([(-.036, .24 * s), (-.022, .24 * s), (-.006, .33 * s), (S, .44 * s)], .0008, ln, n=6)); tail.append(F.stroke([(S, .44 * s), (.030, .49 * s), (.047, .5 * s)], [.0008, .0008, .0003], ln, n=4))
        body.append(F.blob(-.0325, .44 * s, .0034, .0042, C('#26282C', .5), n=9))
    body += gill(F, -.0370, C('#A5ACA6', .4)); body.append(mouth(F, [(-.0580, .82), (-.0630, .74), (-.0690, .69), (-.0730, .68)], .0008, C('#5C4640')))
    d = [backfin(F, -.029, -.012, [.0165, .0150, .0095, .004], .45), backfin(F, -.007, S - .001, [.0125, .0110, .0075, .003], .5), backfin(F, .0185, .034, [.0095, .0085, .0060, .003], .55)]
    a = [backfin(F, -.020, S - .001, [.0095, .0095, .0080, .0060, .003], .5, q=1), backfin(F, .0185, .034, [.0085, .0075, .0055, .003], .55, q=1)]
    for i, f in enumerate(d): (tail if i == 2 else body).extend([f.skin(fc, edge=wh, na=6, nb=2)] + f.rays(ry, 4))
    for i, f in enumerate(a): (tail if i else body).append(f.skin(wh, na=6, nb=2))
    t = tailfin(F, [.0190, .0185, .0165, .0155, .0165, .0190, .0200], .55); tail += [t.skin(fc, edge=wh, na=7, nb=2)] + t.rays(ry, 5)
    body += pels(F, -.036, [.012, .010], wh); Rr, L, pv = pecs(F, -.030, .44, .58, [.014, .0165, .012], fc, ry)
    ey = eyes_on(F, -.0545, .345, .0072, iris='#D9DCCB', pup=.64, skin='#8A9890', lid='#74857F', phi=.95, tilt=-.45)
    return done('whiting', fish_parts(body, tail, F.c(S), Rr, L, pv, ey, F.c(-.054)), .145)


@creature
def sandSmelt():
    F = Loft([(-.067, .003, .0052, .0052, .0062), (-.050, .002, .0104, .0108, .0116), (-.028, 0, .0125, .0128, .0140), (-.002, 0, .0112, .0120, .0128), (.022, 0, .0078, .0088, .0092), (.040, 0, .0044, .0052, .0052), (.050, 0, .0034, .0044, .0044)], n0=.008, bx=[(-.07, .003), (-.03, -.001), (.01, .001), (.05, .007)], bz=[(-.07, .002), (-.03, 0), (.05, .002)])
    back, line, silver, belly = C('#8DB183', .55), C('#2B6A78', .6), C('#F3FAFC', .8), C('#C3D9B6', .5); S = .010
    Z = [(back, .30), (line, .355), (silver, .56), (belly, 1)]; body = [F.skin(Z, None, S, 12, 16, (0, 1))]; tail = [F.skin(Z, S, None, 7, 16, (1, 0))]; dot = C('#4E7F5C', .5); fc = C('#C9DCC0', .4); ry = C('#8FB08C', .3)
    for i in range(14):     # net of dark scale edges down the back
        p = -.044 + i * .0062
        if p > .042 or abs(p - S) < .0018: continue
        for q in ((-.17, .17) if i % 2 else (-.07, .07)): (body if p < S else tail).append(F.stroke([(p - .0022, q * .8), (p, q + R.uniform(-.01, .01)), (p - .0022, q * 1.35)], [.0002, .0006, .0002], dot, th=.0004, n=2))
    body.append(F.blob(-.0565, 0, .0052, .0056, C('#5E936C', .5), n=9, th=.0005)); body += gill(F, -.0345, C('#BFD3CB', .5), .3, .85, .004, .0009, 5)
    body += both(lambda s: F.blob(-.0425, .56 * s, .0055, .0062, C('#F7F4E2', .8), n=9, th=.0008))
    body.append(mouth(F, [(-.0590, .60), (-.0620, .50), (-.0655, .42), (-.0668, .40)], .0007, C('#3F5F56')))
    d1 = backfin(F, -.014, -.002, spiny(5, [.0095, .0100, .0065, .003]), .4); d2 = backfin(F, .0145, .0265, [.0100, .0075, .0045, .003], .55); a = backfin(F, .0125, .0275, [.0095, .0075, .0045, .003], .55, q=1)
    body += [d1.skin(fc, na=7, nb=2)] + d1.rays(ry, 3); tail += [d2.skin(fc, na=5, nb=2), a.skin(fc, na=5, nb=2)] + d2.rays(ry, 3)
    t = tailfin(F, [.0190, .0175, .0110, .0075, .0110, .0175, .0190], .7); tail += [t.skin(fc, na=8, nb=2)] + t.rays(ry, 4); body += pels(F, -.020, [.007, .006], fc); Rr, L, pv = pecs(F, -.029, .36, .48, [.0125, .0135, .009], fc, ry, (.75, .7, .3), (.6, .9, -.1))
    ey = eyes_on(F, -.0520, .40, .0070, iris='#F3E9B4', pup=.60, skin='#9DBF98', ringc='#DCE8D4')
    return done('sandSmelt', fish_parts(body, tail, F.c(S), Rr, L, pv, ey, F.c(-.05)), .135)


@creature
def grayMullet():
    F = Loft([(-.072, .002, .0125, .0095, .0095), (-.056, .001, .0175, .0145, .0155), (-.032, 0, .0200, .0190, .0200), (-.004, 0, .0190, .0190, .0205), (.022, 0, .0130, .0140, .0150), (.042, 0, .0066, .0076, .0078), (.054, 0, .0044, .0058, .0058)], n0=.011, sq=[.86, .9, 1, 1], bx=[(-.07, .003), (-.03, 0), (.01, 0), (.055, .007)], bz=[(-.075, .0035), (-.04, 0), (.055, .001)])
    back, mid, silver, belly = C('#4F7083', .5), C('#8FA9B2', .55), C('#CFD8D6', .65), C('#F4EDDD', .5); S = .018; dk = C('#4A6474', .5)
    Z = [(back, .20, .03), (mid, .33, .03), (silver, .70, .04), (belly, 1)]; body = [F.skin(Z, None, S, 13, 16, (0, 1))]; tail = [F.skin(Z, S, None, 7, 16, (1, 0))]; fc = C('#7D96A0', .4); ry = C('#55707E', .3)
    for s in (-1, 1):
        for i, q in enumerate((.17, .26, .345, .43, .515, .60)):
            a = -.034 + R.uniform(0, .003); body.append(F.stroke([(a, q * s), (-.014, q * s * 1.01), (S, q * s)], [.0005, .0011, .0011], dk, n=4)); tail.append(F.stroke([(S, q * s), (.035, q * s), (.048 - .002 * (i % 2), (q * .9 + .05) * s)], [.0011, .0009, .0003], dk, n=3))
        body.append(F.blob(-.0475, .52 * s, .0082, .0100, C('#DCE2DC', .7), n=11, th=.0010, grid=.005)); body.append(F.blob(-.0295, .44 * s, .0026, .0038, C('#3B5364', .5), n=8))
    body += gill(F, -.0375, C('#8CA0A4', .4), .2, .9)
    lip = C('#DDB79F', .5); up = [F.at(p, q, .0004) for p, q in ((-.0625, .60), (-.0675, .55), (-.0708, .50))]; m = lambda v: V((2 * F.c(-.07).x - v.x, v.y, v.z))     # the famous lips
    fr = F.P(-.072, .5); L0 = up + [fr + V((0, -.0016, .0016))] + [m(v) for v in up[::-1]]; body.append(tube([v + V((0, 0, .0006)) for v in L0], [.0012, .0023, .0029, .0033, .0029, .0023, .0012], lip, 7, 2)); body.append(tube([v + V((0, .0012, -.0046)) for v in L0], [.0012, .0022, .0028, .0031, .0028, .0022, .0012], C('#CF9C86', .5), 7, 2))
    d1 = backfin(F, -.016, -.003, spiny(4, [.0150, .0145, .0095, .003], .3), .4); d2 = backfin(F, .0215, .034, [.0120, .0100, .0060, .003], .5); a = backfin(F, .0205, .035, [.0115, .0095, .0060, .003], .5, q=1)
    body += [d1.skin(fc, na=7, nb=2)] + d1.rays(ry, 4, a1=.75); tail += [d2.skin(fc, na=5, nb=2), a.skin(C('#C7CFCB', .4), na=5, nb=2)] + d2.rays(ry, 3)
    t = tailfin(F, [.0235, .0220, .0155, .0125, .0155, .0220, .0240], .7); tail += [t.skin(fc, edge=dk, na=8, nb=2)] + t.rays(ry, 5); body += pels(F, -.022, [.011, .009], C('#D8D8CC', .4)); Rr, L, pv = pecs(F, -.030, .33, .47, [.0150, .0165, .011], fc, ry, (.8, .7, .25), (.65, .85, -.15))
    ey = eyes_on(F, -.0560, .42, .0064, iris='#E8D79A', pup=.62, skin='#8FA9B2', ringc='#B9C8CA')
    return done('grayMullet', fish_parts(body, tail, F.c(S), Rr, L, pv, ey, F.c(-.055)), .150)


@creature
def seaBass():
    F = Loft([(-.076, -.001, .0062, .0070, .0098), (-.058, 0, .0132, .0150, .0165), (-.034, 0, .0182, .0215, .0205), (-.006, 0, .0170, .0205, .0200), (.020, 0, .0118, .0145, .0145), (.041, 0, .0060, .0076, .0076), (.054, 0, .0042, .0062, .0062)], n0=.011, bx=[(-.075, -.003), (-.03, 0), (.01, .001), (.055, -.006)])
    back, mid, silver, belly = C('#3F5A6B', .5), C('#93AEBB', .6), C('#DDE5E4', .7), C('#F8F2E6', .5); S = .016; dk = C('#2C4352', .5)
    Z = [(back, wob(.24, .012, 130), .025), (mid, .37, .04), (silver, .68, .04), (belly, 1)]; body = [F.skin(Z, None, S, 13, 14, (0, 1))]; tail = [F.skin(Z, S, None, 7, 14, (1, 0))]; fc = C('#6F8894', .4); ry = C('#43596A', .3)
    for s in (-1, 1):
        body.append(F.stroke([(-.038, .33 * s), (-.015, .38 * s), (S, .45 * s)], .0008, dk, n=5)); tail.append(F.stroke([(S, .45 * s), (.034, .49 * s), (.050, .5 * s)], [.0008, .0008, .0003], dk, n=4))
        for j, q in enumerate((.13, .25)):      # rows of scales on the back
            for i in range(9):
                p = -.036 + i * .0075 + (j % 2) * .0037
                if p < .040 and abs(p - S) > .003: (body if p < S else tail).append(F.blob(p, q * s, .0024, .0014, C('#5F7F92' if j < 2 else '#6F8FA0', .6), n=5, th=.0004, shape=lambda t: 1.25 if abs(math.sin(t)) < .5 else .9))
        body.append(F.blob(-.0455, .52 * s, .0085, .0115, C('#E9EDE8', .75), n=11, th=.0011, grid=.005)); body.append(F.blob(-.0375, .34 * s, .0030, .0036, C('#22323E', .5), n=8, th=.0014))
    body += gill(F, -.0365, C('#7F98A3', .4), .16, .9, .008, .0013); body.append(mouth(F, [(-.0555, .68), (-.0630, .60), (-.0705, .545), (-.0745, .52)], .0011, C('#3B3A42')))
    d1 = backfin(F, -.032, -.003, spiny(8, [.0120, .0180, .0190, .0165, .0120, .006], .34), .35); d2 = backfin(F, .0005, S - .001, [.0125, .0120, .0095, .005], .5); a = backfin(F, .019, .0335, [.0120, .0105, .0070, .003], .55, q=1)
    body += [d1.skin(fc, edge=dk, na=14, nb=2)] + d1.rays(ry, 7, a0=.07, a1=.93, jit=.003) + [d2.skin(fc, na=5, nb=2)] + d2.rays(ry, 3); tail.append(a.skin(C('#B7C3C2', .4), na=5, nb=2))
    t = tailfin(F, [.0240, .0225, .0165, .0135, .0165, .0225, .0245], .62); tail += [t.skin(fc, edge=dk, na=8, nb=2)] + t.rays(ry, 5); body += pels(F, -.030, [.014, .011], C('#E3E4DA', .4)); Rr, L, pv = pecs(F, -.0305, .46, .60, [.0135, .0160, .012], C('#A9B7B8', .4), ry)
    ey = eyes_on(F, -.0575, .36, .0070, iris='#F0DC94', pup=.58, skin='#5D7B8C', lid='#3F5A6B', phi=.86, tilt=.30)
    return done('seaBass', fish_parts(body, tail, F.c(S), Rr, L, pv, ey, F.c(-.058)), .155)


@creature
def garfish():
    bx = [(-.085, -.005), (-.045, .001), (-.015, .008), (.020, 0), (.045, -.008), (.075, -.004)]
    F = Loft([(-.046, 0, .0058, .0056, .0054), (-.034, 0, .0082, .0086, .0084), (-.012, 0, .0086, .0094, .0094), (.015, 0, .0082, .0090, .0092), (.040, 0, .0060, .0066, .0068), (.060, 0, .0030, .0034, .0034), (.066, 0, .0028, .0032, .0032)], n0=.003, bx=bx, lump=.0005)
    back, lime, silver, belly = C('#176B75', .55), C('#4FC3A1', .6), C('#DCE8E8', .75), C('#F8F2E6', .5); S = .022
    Z = [(back, wob(.30, .012, 200)), (lime, .39), (silver, .70, .04), (belly, 1)]; body = [F.skin(Z, None, S, 13, 14, (0, 1))]; tail = [F.skin(Z, S, None, 8, 14, (1, 0))]; fc = C('#3D8F8A', .4); ry = C('#1C5F68', .3); dk = C('#0F4650', .5)
    body += [F.stroke([(-.032, 0), (-.005, 0), (S, 0)], [.0008, .0014, .0014], dk, n=5)]; tail.append(F.stroke([(S, 0), (.040, 0)], [.0014, .0006], dk, n=3))
    b0 = F.c(-.0445); up = [b0 + V((-.0002, .003, .0014)), b0 + V((-.0008, -.014, .0014)), b0 + V((-.0024, -.034, .0010))]; lo = [b0 + V((-.0002, .003, -.0022)), b0 + V((-.0008, -.014, -.0048)), b0 + V((-.0026, -.038, -.0072))]    # needle beak, the lower half longer
    body.append(tube(up, [.0044, .0024, .0009], back, 7, 3)); jaw = [tube(lo, [.0042, .0024, .0009], C('#7FCDB2', .6), 7, 3)]
    for i in range(6):
        t = .28 + i * .115
        for s in (-1, 1):
            c = up[1].lerp(up[2], t) if i else up[1]; w = lerp(.0022, .0008, t); body.append(tube([c + V((s * w * .7, i * .0004, -.0006)), c + V((s * w * .8, 0, -.0024))], [.0007, .0002], eye_white(), 4, 1))
    body += gill(F, -.0275, C('#A8C4C6', .4), .36, .88, .004, .0009, 5); body += both(lambda s: F.blob(-.0325, .54 * s, .0040, .0048, C('#EFF4F0', .8), n=9, th=.0007))
    d = backfin(F, .0345, .0545, [.0120, .0095, .0050, .0036, .003], .5, rnd=.12); a = backfin(F, .0325, .0545, [.0125, .0095, .0050, .0036, .003], .5, q=1, rnd=.12); tail += [d.skin(fc, na=6, nb=2), a.skin(fc, na=6, nb=2)] + d.rays(ry, 3, a1=.5) + a.rays(ry, 3, a1=.5)
    t = tailfin(F, [.0205, .0185, .0110, .0070, .0100, .0150, .0165], .75, fan0=.85); tail += [t.skin(fc, edge=dk, na=8, nb=2)] + t.rays(ry, 4); body += pels(F, .008, [.007, .006], fc); Rr, L, pv = pecs(F, -.0245, .38, .54, [.0100, .0115, .008], fc, ry, (.8, .7, .25), (.65, .85, -.1))
    ey = eyes_on(F, -.0385, .40, .0060, iris='#EFE0A0', pup=.62, skin='#2A7F83', ringc='#6FB8A8')
    return done('garfish', fish_parts(body, tail, F.c(S), Rr, L, pv, ey, F.c(-.038), jaw=(tuple(b0 + V((0, .003, -.001))), jaw)), .160)


@creature
def sandEel():
    bx = [(-.075, .010), (-.055, .0125), (-.030, .003), (-.004, -.0105), (.022, -.002), (.045, .0095), (.066, .008)]
    F = Loft([(-.072, .0006, .0034, .0038, .0034), (-.060, .0002, .0066, .0066, .0070), (-.044, 0, .0080, .0086, .0088), (-.010, 0, .0082, .0092, .0092), (.022, 0, .0070, .0078, .0078), (.048, 0, .0042, .0050, .0050), (.060, 0, .0030, .0038, .0038)], n0=.006, bx=bx, lump=.0005)
    back, blue, silver, belly = C('#6D9F78', .55), C('#2F86AE', .65), C('#DFE9EA', .8), C('#F8F0DE', .5); S = .010
    Z = [(back, wob(.24, .01, 230)), (blue, .33), (silver, .74, .04), (belly, 1)]; body = [F.skin(Z, None, S, 15, 14, (0, 1))]; tail = [F.skin(Z, S, None, 10, 14, (1, 0))]; fc = C('#F0E2B4', .4); ry = C('#C2AE73', .3)
    for s in (-1, 1):
        for i in range(17):  # slanting pleats along the flank
            p = -.040 + i * .0053
            if p < .046 and abs(p + .001 - S) > .0034: (body if p < S else tail).append(F.stroke([(p, .39 * s), (p + .0030, .68 * s)], [.0002, .0006] if i % 2 else [.0006, .0002], C('#A3BCC2', .6), th=.0004, n=2))
    body.append(tube([F.c(-.0620) + V((0, 0, -.0034)), F.c(-.0690) + V((0, 0, -.0026)), F.c(-.0720) + V((.0004, -.0030, -.0014))], [.0040, .0032, .0012], C('#A9C9C4', .65), 7, 2))      # the chin leads
    body.append(mouth(F, [(-.0610, .66), (-.0660, .58), (-.0700, .55)], .0007, C('#46605F'))); body += gill(F, -.0465, C('#9DB8BB', .5), .3, .9, .004, .0009, 5); body.append(F.blob(-.0635, 0, .0050, .0040, C('#497A62', .5), n=9, th=.0005))
    d = backfin(F, -.036, S - .001, lambda a: .0062 * (1 + .12 * math.sin(a * 22)), .35, rnd=.08); d2 = backfin(F, S + .001, .050, lambda a: .0060 * (1 + .12 * math.sin(a * 17 + 2)) * (1 - .45 * a), .35, rnd=.08); a = backfin(F, .018, .050, lambda a: .0056 * (1 - .4 * a), .4, q=1, rnd=.1)
    body += [d.skin(fc, na=12, nb=1)] + d.rays(ry, 9, seg=1); tail += [d2.skin(fc, na=9, nb=1), a.skin(fc, na=6, nb=1)] + d2.rays(ry, 7, seg=1)
    t = tailfin(F, [.0140, .0130, .0080, .0055, .0080, .0130, .0140], .75); tail += [t.skin(fc, na=8, nb=2)] + t.rays(ry, 4); Rr, L, pv = pecs(F, -.0445, .55, .68, [.0080, .0090, .006], fc, ry, (.75, .8, 0), (.55, .9, -.3))
    ey = eyes_on(F, -.0580, .38, .0047, iris='#F1E7B8', pup=.62, skin='#6D9F78', ringc='#C5DACB')
    return done('sandEel', fish_parts(body, tail, F.c(S), Rr, L, pv, ey, F.c(-.058)), .145)


@creature
def seaTrout():
    F = Loft([(-.076, .001, .0066, .0076, .0086), (-.058, .001, .0134, .0148, .0155), (-.034, 0, .0180, .0200, .0205), (-.006, 0, .0175, .0205, .0205), (.020, 0, .0125, .0150, .0150), (.040, 0, .0068, .0088, .0088), (.053, 0, .0048, .0076, .0076)], n0=.012, bx=[(-.075, .006), (-.04, 0), (0, -.002), (.03, .002), (.055, .009)], bz=[(-.075, .003), (-.03, 0), (.055, .004)])
    back, mid, silver, belly = C('#4E6A5B', .55), C('#A9B08A', .6), C('#DFE1D8', .7), C('#F9F2E4', .5); S = .017
    Z = [(back, wob(.22, .015, 120), .025), (mid, .37, .05), (silver, .68, .04), (belly, 1)]; body = [F.skin(Z, None, S, 13, 14, (0, 1))]; tail = [F.skin(Z, S, None, 7, 14, (1, 0))]; fc = C('#8C9474', .4); ry = C('#5F6A54', .3); blk = C('#23282A', .5)
    for s in (-1, 1):
        for i in range(21):
            p = -.036 + i * .0039 + R.uniform(-.001, .001); q = [.10, .30, .20, .42, .14, .35, .25][i % 7] + R.uniform(-.02, .02); r = R.uniform(.0014, .0021)
            if p < .046 and abs(p - S) > .0024: (body if p < S else tail).append(F.blob(p, q * s, r, r * 1.15, blk, n=6, wob=.2, th=.0005))
        for p, q in ((-.012, .50), (.004, .46), (.026, .50), (.037, .47)): o = body if p < S else tail; o.append(F.blob(p, q * s, .0030, .0032, C('#EFE6CF', .6), n=8, th=.0005)); o.append(F.blob(p, q * s, .0017, .0018, C('#C9492F', .6), n=7, th=.0012))
        for p, q in ((-.0445, .36), (-.0405, .47), (-.0465, .52)): body.append(F.blob(p, q * s, .0015, .0017, blk, n=6, th=.0014))
    body += both(lambda s: F.blob(-.0445, .50 * s, .0080, .0105, C('#D3D2B4', .7), n=11, th=.0010, grid=.005)); body += gill(F, -.0360, C('#8E9474', .4), .18, .9, .008, .0012); body.append(mouth(F, [(-.0555, .625), (-.0610, .635), (-.0690, .585), (-.0755, .52)], .0009, C('#4A3A35')))
    d = backfin(F, -.012, .008, [.0175, .0165, .0120, .007], .4); ad = backfin(F, .0300, .0345, [.0060, .0065], 1.0, rnd=.35); a = backfin(F, .0205, .0325, [.0130, .0110, .0065], .5, q=1)
    body += [d.skin(fc, na=7, nb=2)] + d.rays(ry, 5); body += [f.blob(a_, b_, .0013, .0013, blk, n=6) for f in (d.top, d.bot) for a_, b_ in ((.22, .5), (.42, .68), (.60, .42), (.38, .25))]
    tail += [ad.skin(fc, edge=C('#D2603A', .5), na=4, nb=2), a.skin(C('#C9BFA0', .4), na=5, nb=2)]
    t = tailfin(F, [.0190, .0190, .0180, .0172, .0180, .0190, .0195], .5, tall=.95); tail += [t.skin(fc, edge=C('#6F7458', .4), na=7, nb=2)] + t.rays(ry, 6); body += pels(F, -.010, [.0115, .009], C('#D9CDAE', .4)); Rr, L, pv = pecs(F, -.0315, .60, .74, [.0145, .0160, .011], C('#B9B08C', .4), ry, (.8, .75, -.1), (.55, .9, -.4))
    ey = eyes_on(F, -.0575, .37, .0066, iris='#E8C978', pup=.60, skin='#7F9178', ringc='#A9B08A')
    return done('seaTrout', fish_parts(body, tail, F.c(S), Rr, L, pv, ey, F.c(-.058)), .155)



@creature
def commonSquid():
    F = Loft([(-.020, 0, .0152, .0148, .0150), (-.012, 0, .0166, .0160, .0160), (.010, 0, .0165, .0158, .0158), (.032, 0, .0128, .0124, .0124), (.052, 0, .0078, .0076, .0076), (.070, 0, .0036, .0036, .0036), (.078, 0, .0020, .0020, .0020)], n0=.003, bz=[(-.02, 0), (.03, .001), (.08, .005)], bx=[(-.02, 0), (.02, .001), (.08, -.006)])
    top, side, belly, red, rust = C('#D9705A', .55), C('#F2B7A0', .55), C('#FBE8DA', .55), C('#8E2C22', .5), C('#B8452F', .5); Z = [(top, wob(.24, .02, 140), .05), (side, .60, .06), (belly, 1)]; body = [F.skin(Z, None, None, 13, 14)]; seen = []
    for i in range(500):    # blushing spots, thick on the back and thin below
        p, q = R.uniform(-.016, .066), R.gauss(0, .30); r = R.uniform(.0009, .0019)
        if abs(q) > .8: continue
        v = F.P(p, q)
        if any((v - u).length < .0044 + abs(q) * .003 for u in seen): continue
        seen.append(v); body.append(F.blob(p, q, r, r * .85, red if abs(q) < .3 else rust, n=6, th=.0004))
        if len(seen) > 66: break
    for s in (-1, 1):       # flame streaks of the northern squid
        for i in range(4): p = -.012 + i * .013; body.append(F.stroke([(p, (.50 + .06 * (i % 2)) * s), (p + .006, (.47 + .06 * (i % 2)) * s), (p + .013, (.52 + .06 * (i % 2)) * s)], [.0003, .0013, .0002], rust, n=4, th=.0005))
    body.append(ring(nm('col'), F.c(-.0190), (.0150, .0148), .0016, side, rot=(pi / 2, 0, 0), n=12, dents=0)); dec(body[-1], 90); body.append(cone(F.P(-.019, 0) + V((0, .001, -.0004)), (0, -1, .1), .0055, .0030, top, 6))
    fins = []
    for s in (1, -1):
        f = Fin((lambda a, s=s: F.P(lerp(.066, .012, a), .40 * s)) if s > 0 else (lambda a, s=s: F.P(lerp(.012, .066, a), .40 * s)), (s, .16, .06), None, [.0030, .0110, .0205, .0225, .0150, .0050] if s > 0 else [.0050, .0150, .0225, .0205, .0110, .0030], sink=.004, t0=.0040, t1=.0018, rnd=.05, bend=lambda a, m, s=s: .0030 * math.sin(a * 6 + m * 110 + s)); o = [f.skin(C('#F0AD98', .5), edge=C('#FBE3D6', .5), na=9, nb=2)]
        o += [f.top.blob(a, b, .0013, .0013, rust, n=6, th=.0004) for a, b in ((.25, .3), (.4, .55), (.5, .25), (.62, .5), (.75, .3), (.52, .75), (.38, .22))]; fins.append(o)
    H = Loft([(-.044, 0, .0108, .0098, .0095), (-.036, 0, .0140, .0118, .0112), (-.026, 0, .0128, .0116, .0112), (-.014, 0, .0110, .0110, .0110)], n0=.006, lump=.0006); head = [H.skin([(top, .24, .05), (side, .60, .06), (belly, 1)], None, None, 8, 14)]
    head += [H.blob(p, q, .0014, .0013, red, n=6, th=.0004) for p, q in ((-.040, 0), (-.036, .13), (-.0365, -.14), (-.031, .05), (-.031, -.06), (-.041, .2), (-.041, -.2))]; head.append(tube([(0, -.018, -.0105), (0, -.030, -.0135), (0, -.036, -.0128)], [.0050, .0036, .0030], belly, 7, 2))
    arms = []; suck = C('#FFF4EA', .6)
    for i in range(8):      # eight arms held in a loose bunch, each with its own idea
        t = (i + .5) / 8 * 2 * pi; dx, dz = math.sin(t), math.cos(t); L = .030 + .005 * ((i * 3) % 4) / 3; b = V((dx * .0068, -.0425, dz * .0056)); w = V((-dz, 0, dx)) * R.uniform(-.004, .004); P = [b + V((0, .004, 0)), b + V((dx * .0050, -L * .38, dz * .0045)), b + V((dx * .0085, -L * .75, dz * .0062)) + w * .6, b + V((dx * .0070, -L, dz * .0095)) + w * 1.6]
        arms.append(tube(P, [.0037, .0032, .0023, .0008], [top, side, side, belly, belly, belly, side, side][i], 6, 1)); m = [P[1].lerp(P[2], k) for k in (.1, .7)]
        if i in (2, 3, 4, 5): arms += [egg(c - V((dx * .0020, 0, dz * .0020)), (-dx, 0, -dz), .0013, 1.5, suck, 6, 1) for c in m]
    ten = {}
    for s in (-1, 1): P = [V((s * .0072, -.041, -.0020)), V((s * .0150, -.058, -.0040)), V((s * .0125, -.078, -.0010)), V((s * .0180, -.090, .0030)), V((s * .0150, -.099, .0060))]; ten[s] = [tube(P, [.0024, .0018, .0016, .0034, .0008], side, 5, 2)] + [egg(P[3].lerp(P[4], k) + V((-s * .0024, 0, .0006)), (-s, 0, .2), .0012, 1.5, suck, 6, 1) for k in (-.25, .1, .4)]
    op, sh = eyes_on(H, -.0335, .47, .0078, sink=.18, fwd=.35, up=.12, iris='#BFD8C6', pup=.60, skin='#E08E76', ringc='#F6CDB8', lid='#D9705A', phi=.82, tilt=-.2)
    pv = (0, -.022, 0); hp = (0, -.0410, 0); parts = {'body': (None, body), 'finR': (tuple(F.P(.040, .40)), fins[0]), 'finL': (tuple(F.P(.040, -.40)), fins[1]), 'head': (pv, head), 'arms': (hp, arms), 'tentR': ((.0072, -.041, -.002), ten[1]), 'tentL': ((-.0072, -.041, -.002), ten[-1]), 'eyes_open': (pv, op), 'eyes_shut': (pv, sh)}
    return done('commonSquid', parts, .160, parents={'arms': 'head', 'tentR': 'head', 'tentL': 'head', 'eyes_open': 'head', 'eyes_shut': 'head'})



# ================================================================ open water
@creature
def harborPorpoise():
    F = Loft([(-.074, .000, .0125, .0125, .0120), (-.056, .001, .0200, .0200, .0190), (-.028, 0, .0245, .0255, .0245), (.002, 0, .0225, .0240, .0235), (.030, 0, .0135, .0160, .0155), (.052, 0, .0060, .0092, .0085), (.067, 0, .0038, .0056, .0054)], n0=.017, bz=[(-.075, -.0060), (-.045, -.0005), (-.012, .0035), (.025, .0015), (.070, -.0085)], bx=[(-.075, .003), (-.03, 0), (.02, -.001), (.07, .005)], lump=.0009, freq=34)
    back, mid, belly, dk = C('#3F4C5A', .55), C('#8E9CA6', .5), C('#F4EFE4', .5), C('#2C3540', .55); S = .026
    e1 = pchip([-.074, -.060, -.040, -.012, .012, .035, .067], [.50, .50, .52, .34, .44, .55, .66]); e2 = pchip([-.074, -.060, -.045, -.012, .012, .035, .067], [.56, .57, .62, .58, .60, .70, .84])
    Z = [(back, e1, .03), (mid, e2, .03), (belly, 1)]; body = [F.skin(Z, None, S, 13, 16, (0, 1))]; tail = [F.skin(Z, S, None, 7, 16, (1, 0))]
    for s in (-1, 1):
        body.append(F.stroke([(-.0500, .59 * s), (-.0430, .64 * s), (-.0350, .67 * s)], [.0006, .0017, .0012], back, n=4, th=.0005)); body += [F.blob(p, q * s, r, r * .7, C('#6C7B88', .5), n=9, wob=.3, th=.0003) for p, q, r in ((-.007, .27, .0036), (.004, .33, .0026), (-.019, .30, .0030), (-.013, .22, .0020))]
        body.append(F.blob(-.0525, .435 * s, .0070, .0062, dk, n=12, th=.0005))
    body.append(mouth(F, [(-.0510, .575), (-.0565, .635), (-.0640, .645), (-.0712, .640)], [.0007, .0009, .0009, .0009], C('#222932', .5)))
    body.append(F.stroke([(-.0476, -.055), (-.0458, 0), (-.0476, .055)], [.0005, .0013, .0005], C('#1C222A', .5), n=6, th=.0006))      # blowhole
    d = backfin(F, .0010, .0230, [.0030, .0100, .0170, .0200, .0150, .0050], .42, sink=.004, t0=.0072, t1=.0026, rnd=.02); body.append(d.skin(back, na=8, nb=2)); body += [cone(d.pt(.02, b), (0, -1, .4), .0016, .0011, dk, 4) for b in (.45, .65, .85)]
    fl = []
    for s in (-1, 1):       # flukes lie flat, unlike any fish
        f = Fin(lambda a, s=s: F.c(lerp(.0590, .0672, a)) + V((s * .0012, 0, 0)), (s, .10, -.10), (s * .55, .85, -.10), [.0245, .0285, .0190, .0100, .0060], sink=.003, t0=.0062, t1=.0024, rnd=.06, bend=lambda a, m, s=s: s * .0020 * math.sin(m * 90)); fl.append(f.skin(back, na=7, nb=2))
    tail += fl; fins = []
    for s in (1, -1): f = sidefin(F, s, -.0350, .70, -.0240, .72, (.72, .30, -.62), (.45, .80, -.55), [.0170, .0225, .0205, .0130], t0=.0062, t1=.0026, rnd=.3); fins.append([f.skin(back, na=6, nb=2)])
    ey = eyes_on(F, -.0530, .425, .0050, sink=.30, fwd=.40, up=.15, iris='#6E5644', pup=.74, skin='#3F4C5A', ringc='#6E7C88', glint=1.3)
    return done('harborPorpoise', fish_parts(body, tail, F.c(S), fins[0], fins[1], F.P(-.0295, .71), ey, F.c(-.054)), .150)


@creature
def baskingShark():
    F = Loft([(-.040, 0, .0185, .0185, .0185), (-.026, 0, .0188, .0200, .0195), (-.004, 0, .0172, .0195, .0185), (.022, 0, .0115, .0135, .0125), (.044, 0, .0062, .0072, .0066), (.058, 0, .0046, .0048, .0046), (.066, 0, .0034, .0040, .0038)], n0=0, bx=[(-.075, -.004), (-.03, 0), (.02, .001), (.045, -.002), (.068, -.009)], lump=.0010, freq=34)
    back, mid, belly, pink, dk, gum = C('#54677A', .4), C('#8796A0', .4), C('#D8CFC0', .4), C('#F3DDD0', .5), C('#2C3035', .4), C('#7E5551', .5); S = .018
    Z = [(back, wob(.36, .02, 120), .04), (mid, wob(.62, .02, 100), .04), (belly, 1)]; body = [F.skin(Z, None, S, 9, 14, (0, 1))]; tail = [F.skin(Z, S, None, 7, 14, (1, 0))]
    for i in range(20):     # clouded, streaky hide
        p, q = R.uniform(.001, .055), R.uniform(-.42, .42)
        if abs(p - S) > .006: (body if p < S else tail).append(F.stroke([(p, q), (p + .0045, q + .02), (p + .0095, q)], [.0003, .0012, .0003], C('#8FA3B0' if i % 2 else '#3B4A58', .4), n=3, th=.0004))
    for s in (-1, 1):
        for i in range(5): p = -.0378 + i * .0058; body.append(F.stroke([(p - .0012, .13 * s), (p + .0012, .34 * s), (p + .0014, .60 * s), (p - .0010, .86 * s)], [.0003, .0013, .0013, .0003], dk, n=6, th=.0004)); body.append(F.stroke([(p + .0006, .14 * s), (p + .0030, .34 * s), (p + .0032, .60 * s), (p + .0008, .85 * s)], [.0003, .0011, .0011, .0003], mid if i % 2 else back, n=5, th=.0009))      # gill slits right round the neck
    # the mouth: a roof and a hanging scoop, both hollow, hinged at the cheeks
    P0 = -.0385; base = lambda a0, a1: (lambda a: F.P(P0, lerp(a0, a1, a), .985)); cen = F.c(P0)
    def flare(a0, a1, out, dz):
        def f(a): q = lerp(a0, a1, a); return V((math.sin(pi * q) * out, -1, math.cos(pi * q) * out * .8 + dz)).normalized()
        return f
    rf = Fin(base(-.56, .56), flare(-.56, .56, .16, .04), None, [.0150, .0185, .0215, .0225, .0215, .0185, .0150], sink=.002, t0=.0034, t1=.0026, rnd=.02, ease=.06); jw = Fin(base(.50, 1.50), flare(.5, 1.5, .24, -.26), None, [.0130, .0205, .0260, .0280, .0260, .0205, .0130], sink=.002, t0=.0034, t1=.0026, rnd=.02, ease=.06)
    def shell(f, om, a0, a1):
        o = [f.skin(om, edge=pink, na=11, nb=2)]; ins = f.top if (f.top.P(.5, .5) - cen - V((0, -.012, 0))).length < (f.bot.P(.5, .5) - cen - V((0, -.012, 0))).length else f.bot
        return o, ins
    ro, ri = shell(rf, back, 0, 0); jo, ji = shell(jw, belly, 0, 0); body += ro; jaw = jo
    for ins, o in ((ri, body), (ji, jaw)):
        for j, b in enumerate((.20, .40, .60, .80)): o.append(ins.stroke([(a, b) for a in np.linspace(.05, .95, 9)], [.0012] + [.0020] * 7 + [.0012], pink if j % 2 else gum, n=8, th=.0006))
    body.append(E(cen + V((0, .0010, 0)), (.0176, .0040, .0176), C('#3A2529', .3), 90)); body += [tube([cen + V((x, -.0030, -.0125 + abs(x) * .25)), cen + V((x * 1.02, -.0036, 0)), cen + V((x, -.0030, .0130 - abs(x) * .25))], [.0008, .0012, .0008], pink, 4, 1) for x in (-.0105, -.0053, 0, .0053, .0105)]
    N_ = Loft([(-.092, .0120, .0042, .0040, .0036), (-.078, .0125, .0082, .0078, .0052), (-.062, .0125, .0128, .0112, .0045), (-.046, .0085, .0165, .0125, .0030), (-.034, .0040, .0172, .0145, .0030)], n0=.006, n1=.004, bx=[(-.095, -.0025), (-.06, -.0002), (-.03, .0002)], lump=.0008); body.append(N_.skin([(back, .47, .03), (mid, 1)], None, None, 8, 10))        # the cone nose
    for s in (-1, 1): body += [N_.blob(-.079, .46 * s, .0014, .0010, dk, n=6, th=.0004), N_.blob(-.070, .30 * s, .0022, .0012, C('#87929A', .4), n=6), N_.blob(-.061, .22 * s, .0030, .0014, C('#4A5257', .4), n=6)]
    d = backfin(F, -.0020, .0160, [.0140, .0245, .0265, .0195, .0090], .62, sink=.004, t0=.0068, t1=.0028, rnd=.14); body.append(d.skin(back, na=8, nb=2)); d2 = backfin(F, .0345, .0410, [.0050, .0060, .0035], .8, rnd=.2); a = backfin(F, .0365, .0425, [.0045, .0055, .0035], .8, q=1, rnd=.2); tail += [d2.skin(back, na=4, nb=1), a.skin(mid, na=4, nb=1)]
    t = tailfin(F, [.0250, .0215, .0135, .0105, .0140, .0245, .0315], .98, fan0=.80, sink=.006, t0=.0062, t1=.0026); tail.append(t.skin(back, na=10, nb=2)); tail += [E(F.P(.053, .5 * s), (.0024, .0090, .0014), mid, 36, sub=3) for s in (-1, 1)]
    fins = []
    for s in (1, -1): f = sidefin(F, s, -.0085, .66, .0040, .68, (.80, .28, -.50), (.45, .85, -.42), [.0215, .0290, .0255, .0140], t0=.0064, t1=.0026, rnd=.25); fins.append([f.skin(back, na=6, nb=2, under=mid)])
    body += [sidefin(F, s, .0235, .80, .0290, .82, (.55, .6, -.55), (.3, .9, -.4), [.0070, .0075, .0045]).skin(mid, na=4, nb=1) for s in (-1, 1)]; tail += [body.pop(), body.pop()]
    ey = eyes_on(N_, -.0590, .40, .0042, sink=.25, fwd=.30, up=.05, iris='#E6E0CC', pup=.72, skin='#54677A', ringc='#43535F', glint=1.3)
    p = fish_parts(body, tail, F.c(S), fins[0], fins[1], F.P(-.0023, .67), ey, N_.c(-.059)); p['jaw'] = (tuple(F.c(P0)), jaw); return done('baskingShark', p, .155)



# ================================================================ sitting things
@creature
def lightBulbSeaSquirt():
    F, base = rock(.050, .043, .020, '#66707E', 3, crust=3); gl = glass('#D6F2EE'); fil = glow('#FFF6CC', 1.8); warm = C('#F6B24E', .6); white = C('#FFF8E4', .7); parts = {'body': (None, base)}
    Pz = [(-.003, -.004, .078, .0180, -.05, .02), (.029, .002, .060, .0160, .24, .02), (-.031, .003, .064, .0165, -.26, .05), (.012, .025, .066, .0155, .12, -.16), (.016, -.027, .042, .0135, .14, .30), (-.021, -.025, .034, .0115, -.20, .34)]
    for i, (x, y, H, r, lx, ly) in enumerate(Pz):
        zs = [F.P(y, q) for q in np.linspace(-.5, .5, 41)]; b = min(zs, key=lambda v: abs(v.x - x)) - V((0, 0, .003)); ax = V((lx, -ly, 1)).normalized(); q = ax.to_track_quat('Z', 'Y'); q = V((0, 0, 1)).rotation_difference(ax); L = lambda px, py, pz: b + q @ V((px, py, pz)); eu = q.to_euler(); o = []
        D = Dome([(0, H), (r * .55, H * .985), (r * .96, H * .87), (r * 1.02, H * .70), (r * .84, H * .46), (r * .56, H * .22), (r * .50, H * .05), (r * .72, 0)], b, .0004, tilt=eu); o.append(D.skin(gl, 6, 11))
        for sx, sr, k in ((-.30, .34, 1.0), (.42, .26, .965)): c = L(sx * r, -.12 * r, H * k); o += [hoop(c + q @ V((0, 0, .0010)), ax + V((sx * .5, 0, 0)), r * sr, r * .115, white, 8, 3)]      # two spouts
        o.append(hoop(L(0, 0, H * .80), ax + V((.10, -.08, 0)), r * .74, .0017, fil, 12, 3))        # the filament
        fr = [(0, -r * .74, H * .80), (0, -r * .76, H * .62), (0, -r * .58, H * .42), (0, -r * .24, H * .27)]; o += [tube([L(px + dx, py, pz) for px, py, pz in fr], [.0011, .0012, .0011, .0008], fil, 3, 1) for dx in (-r * .13, r * .13)]
        for k in ((.66, .52) if i < 3 else (.60,)): o.append(hoop(L(0, 0, H * k), ax, r * lerp(.44, .74, (k - .4) / .4), .0009, C('#FBF0D2', .6), 8, 3))      # gill basket
        o.append(E(L(r * .06, 0, H * .235), (r * .36, r * .32, H * .085), warm, 40, rot=eu, sub=2)); o.append(tube([L(r * .10, 0, H * .28), L(r * .30, r * .1, H * .40), L(r * .22, r * .2, H * .54)], [.0021, .0017, .0010], C('#E08A44', .5), 4, 1)); parts[f'polyp{i + 1}'] = (tuple(b), o)
    for i in range(5):      # creeping root threads that join the colony
        a, b = Pz[i], Pz[i + 1]; base.append(F.stroke([(lerp(a[1], b[1], t) + .003 * math.sin(t * 3 + i), .5 * math.asin(max(-1, min(1, lerp(a[0], b[0], t) / .052))) * 2 / pi) for t in (0, .33, .66, 1)], .0014, C('#CFE3D6', .6), n=6, th=.0012))
    return done('lightBulbSeaSquirt', parts, .130)


@creature
def deadMansFingers():
    F, base = rock(.046, .036, .016, '#5F6873', 5); flesh, flesh2, white = C('#F0A878', .4), C('#F3B98F', .4), C('#FFFAEE', .5); parts = {'body': (None, base)}
    base.append(E((0, .001, .019), (.034, .021, .016), flesh, 150, dent=.0015))
    H = [[(-.026, .002, .018), (-.034, .001, .038), (-.041, -.003, .058), (-.043, -.008, .072)], [(-.011, .006, .022), (-.014, .007, .050), (-.013, .005, .078), (-.016, .000, .098)], [(.006, .005, .022), (.009, .007, .052), (.013, .006, .084), (.010, .001, .107)], [(.021, .003, .020), (.028, .003, .044), (.031, .000, .067), (.036, -.004, .083)], [(.016, -.008, .016), (.028, -.018, .026), (.040, -.024, .038), (.044, -.025, .051)], [(-.012, -.010, .016), (-.017, -.020, .025), (-.018, -.024, .038), (-.016, -.024, .047)]]
    W = [[.0118, .0098, .0122, .0100], [.0122, .0104, .0134, .0108], [.0126, .0106, .0138, .0112], [.0120, .0100, .0128, .0102], [.0108, .0098, .0116, .0098], [.0104, .0098, .0114, .0092]]
    for i, (pts, w) in enumerate(zip(H, W)):
        S = Stalk(pts, w, lump=.0034, freq=52, tip=.16, seed=i); o = [S.skin(flesh if i % 2 == 0 else flesh2, 6, 10)]; seen = []; n = [20, 28, 31, 24, 16, 12][i]
        for k in range(900):        # its white fur: eight-armed polyps, all wide awake
            t, q = R.uniform(.16, .985), R.uniform(-1, 1); v = S.P(t, q)
            if len(seen) >= n: break
            if (abs(q) > .62 and R.random() < .7) or (t < .55 and R.random() < .45) or any((v - u).length < .0064 for u in seen): continue
            seen.append(v); N = S.N(t, q); qt = N.to_track_quat('Z', 'Y'); r = R.uniform(.0029, .0039); ph = R.random(); vs = [v + N * .0002]
            for j in range(12): a = ph + pi * j / 6; k_ = 1 if j % 2 == 0 else .62; vs.append(v + qt @ V((r * k_ * math.cos(a), r * k_ * math.sin(a), .0019 if j % 2 == 0 else .0010)))
            o.append(mesh(nm('pol'), vs, [(0, 1 + j, 1 + (j + 1) % 12) for j in range(12)], white, decal=True))
        parts[f'polyp{i + 1}'] = (tuple(V(pts[0])), o)
    return done('deadMansFingers', parts, .135)


@creature
def cupCoral():
    F, base = rock(.052, .046, .020, '#737C86', 8, crust=4); z0 = .012; bone, rib = C('#F0DFC6', .3), C('#D9AE95', .3); H = .040; RR = .0335; n = 24
    cup = Dome([(RR * .93, z0 + H), (RR, z0 + H - .001), (RR * 1.01, z0 + H - .006), (RR * .90, z0 + H * .55), (RR * .84, z0 + H * .25), (RR * 1.0, z0), (RR * 1.15, z0 - .004)], (0, 0, 0), .0010, wave=lambda a, d: (.0014 * math.cos(a * n) * min(1, d * 6 + .3), 0)); base.append(cup.skin(rib, 4, 48, bands=[(bone, .30), (rib, 1)]))
    well = Dome([(0, z0 + H - .0165), (RR * .20, z0 + H - .0130), (RR * .30, z0 + H - .0115), (RR * .62, z0 + H - .0135), (RR * .88, z0 + H - .0040), (RR * .94, z0 + H + .0002)], lump=.0008); em, br, pk, zz = C('#2DB489', .7), C('#8F4527', .6), C('#F6C7B0', .6), C('#FFF4DE', .6)
    base.append(well.skin(br, 7, 18, bands=[(pk, .16), (em, .44), (br, 1)])); L = well.L; pz = [well.pol(.47 + .06 * (-1) ** j, 2 * pi * j / 24) for j in range(25)]; base.append(well.stroke(pz, .0012, zz, th=.0009, n=48)); base.append(well.stroke([(-.0045, 0), (0, .0006), (.0045, 0)], [.0003, .0013, .0003], C('#5A2318', .6), n=4, th=.0008))
    for i in range(n):      # the crown: upright blades, tall and short in turn
        a = 2 * pi * (i + R.uniform(-.1, .1)) / n; big = i % 2 == 0; h = (.0092 if big else .0050) + R.uniform(-.0008, .0010); r0, r1 = RR * (.66 if big else .76), RR * 1.03; d = V((math.cos(a), math.sin(a), 0)); w = V((-d.y, d.x, 0)) * .00125; zt = z0 + H; vs = []
        for sgn in (-1, 1): vs += [d * r0 + w * sgn + V((0, 0, zt - .010)), d * r1 + w * sgn + V((0, 0, zt - .004)), d * r1 * 1.0 + w * sgn * .7 + V((0, 0, zt + h * .55)), d * lerp(r0, r1, .62) + w * sgn * .6 + V((0, 0, zt + h)), d * r0 + w * sgn * .7 + V((0, 0, zt + h * .25 - .003))]
        base.append(mesh(nm('sep'), vs, [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9)], bone, shut=True))
    parts = {'body': (None, base)}; tc = [C('#E8874E', .6), C('#D9663E', .6)]; k = 0
    for g in range(5):      # tentacles with pale knobs, in five bunches
        o = []; ga = 2 * pi * g / 5 + .2; piv = V((math.cos(ga) * RR * .55, math.sin(ga) * RR * .55, z0 + H - .012))
        for j in range(4):
            a = ga + (j - 1.5) * .32 + R.uniform(-.05, .05); inn = j % 2; r = RR * (.50 if inn else .66); d = V((math.cos(a), math.sin(a), 0)); hh = (.025 if inn else .017) + R.uniform(-.003, .003); out = (.012 if inn else .025) + R.uniform(-.002, .002); c = d * r + V((0, 0, z0 + H - .0135)); sw = V((-d.y, d.x, 0)) * R.uniform(-.004, .004)
            P = [c, c + d * out * .25 + V((0, 0, hh * .5)), c + d * out * .65 + sw + V((0, 0, hh * .88)), c + d * out + sw * 1.6 + V((0, 0, hh))]; o.append(tube(P, [.0029, .0024, .0019, .0016], tc[inn], 4, 1)); o.append(egg(P[3], P[3] - P[2], .0032, 2.2, C('#FFF3E0', .7), 7, 2)); k += 1
            o += [egg(P[1].lerp(P[2], u) - V((0, .0014, -.0008)), (0, -1, .6), .0008, 1.5, zz, 5, 1) for u in (.2,)]
        parts[f'polyp{g + 1}'] = (tuple(piv), o)
    return done('cupCoral', parts, .130)


@creature
def cottonSpinner():
    F = Loft([(-.066, .0050, .0125, .0125, .0110), (-.048, .0010, .0185, .0180, .0150), (-.015, 0, .0215, .0205, .0150), (.022, 0, .0208, .0198, .0150), (.050, 0, .0170, .0165, .0140), (.066, 0, .0120, .0120, .0110)], n0=.011, n1=.012, sq=.92, bx=[(-.07, -.016), (-.045, -.006), (-.01, .005), (.03, .002), (.07, -.009)], bz=[(-.075, .0160), (-.052, .0070), (-.030, .0005), (0, 0), (.07, 0)], lump=.0020, freq=40)
    top, side, belly, tip = C('#3C2B35', .5), C('#6B4636', .45), C('#D9AE62', .4), C('#FFFDF2', .5); pt_ = C('#7B5344', .45); Z = [(top, wob(.34, .03, 130), .05), (side, .60, .04), (belly, 1)]; A, B = -.034, .034
    head = [F.skin(Z, None, A, 5, 12, (0, 1))]; mid = [F.skin(Z, A, B, 7, 12, (1, 1))]; rear = [F.skin(Z, B, None, 5, 12, (1, 0))]; seen = []; pick = lambda p: head if p < A else mid if p < B else rear
    for i in range(700):    # soft peaks with white points
        p, q = R.uniform(-.060, .060), R.uniform(-.56, .56); v = F.P(p, q)
        if min(abs(p - A), abs(p - B)) < .0026 or any((v - u).length < .0074 for u in seen): continue
        seen.append(v); N = F.N(p, q); L = R.uniform(.0042, .0072); r = R.uniform(.0021, .0028); qt = N.to_track_quat('Z', 'Y'); vs = [v - N * .0010 + qt @ V((r * math.cos(2 * pi * j / 6), r * math.sin(2 * pi * j / 6), 0)) for j in range(6)]; n6 = len(vs); vs += [v + N * L * .60 + (u - v) * .55 + V((0, .0006, 0)) for u in vs] + [v + N * L + V((0, .0012, 0))]
        pick(p).append(mesh(nm('pap'), vs, [(6 + j, 6 + (j + 1) % 6, 12) for j in range(6)] + [(j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j) for j in range(6)], [pt_, tip], [1] * 6 + [0] * 6))
        if len(seen) > 49: break
    for s in (-1, 1):       # a hundred feet, or near enough
        for i in range(11):
            p = -.050 + i * .0100
            if min(abs(p - A), abs(p - B)) > .0015: c = F.P(p, .74 * s); pick(p).append(egg(c + V((s * .0012, 0, -.0014)), (s * .8, 0, -.8), (.0021, .0021, .0040), 1.7, C('#F0D08E', .5), 6, 2))
    for i in range(14): p, q = R.uniform(-.050, .055), R.uniform(-.5, .5); pick(p).append(F.stroke([(p, q), (p + .003, q + .05), (p + .007, q + .02)], [.0003, .0014, .0003], side if abs(q) < .3 else top, n=3, th=.0004)) if min(abs(p - A), abs(p - B)) > .008 else None
    nose = F.P(-.066, 0); ax = (F.c(-.066) - F.c(-.058)).normalized(); qt = ax.to_track_quat('Z', 'Y'); feel = [egg(nose - ax * .0022, ax, (.0066, .0066, .0030), 1.6, C('#A8743F', .5), 10, 2)]; fc, fc2 = C('#C98F4E', .5), C('#EBC07A', .5)
    for i in range(12):     # little mops round the mouth
        a = 2 * pi * i / 12; L = .0125 + .003 * (i % 3); d = qt @ V((math.cos(a), math.sin(a), 0)); c = nose + d * .0050 - ax * .002; e = c + d * L * .62 + ax * L * .62; feel.append(tube([c, c + d * L * .22 + ax * L * .42, e], [.0020, .0018, .0014], fc, 4, 1))
        for k in range(3): b = 2 * pi * k / 3 + i; feel.append(cone(e, d * .6 + ax * .6 + (qt @ V((math.cos(b), math.sin(b), 0))) * .9,   .0046, .0018, fc2, 4))
    e = F.P(.066, 0); threads = []; T0 = [(-.022, .020, -.004), (-.010, .034, .002), (.004, .036, -.003), (.017, .024, .003), (.024, .010, -.004)]
    for i, (x, y, z) in enumerate(T0): c = e + V((x * .12, -.003, z * .3)); g = -e.z - .0115; w = R.uniform(-.006, .006); threads.append(tube([c, c + V((x * .30, y * .32, .0020)), c + V((x * .60 - w * .5, y * .60, g * .70)), c + V((x * .85 + w * .7, y * .85, g)), c + V((x * 1.15 + w * .2, y * 1.10, g))], [.0018, .0017, .0016, .0016, .0011], C('#FFFDF4', .6), 4, 2))       # the sticky cotton
    return done('cottonSpinner', {'body': (None, mid), 'seg1': (F.c(A), head), 'feel': (tuple(nose), feel), 'seg2': (F.c(B), rear), 'threads': (tuple(e), threads)}, .150, parents={'feel': 'seg1', 'threads': 'seg2'})


# ================================================================ jellies
@creature
def compassJellyfish():
    zc = .112; prof = [(0, .0345), (.016, .0330), (.032, .0260), (.0425, .0140), (.0470, .0020), (.0460, -.0055)]; D = Dome(prof, (0, 0, zc), .0008); I = Dome(prof, (0, 0, zc), .0008, inset=.0014); brown, cream, rust = C('#8C3B1C', .5), C('#F7E2B6', .5), C('#B65A2E', .5); bell = [D.skin(glass('#FFEFD2'), 7, 28)]
    for i in range(16):     # sixteen brown darts, points inward, like the rose on a chart
        a = 2 * pi * i / 16 + R.uniform(-.02, .02); w = .125 + R.uniform(-.008, .008); P = lambda d, da: D.pol(d, a + da)
        bell.append(I.patch([P(.36, 0), P(.55, -w * .52), P(.76, -w * .82), P(.95, -w * .92), P(.955, 0), P(.95, w * .92), P(.76, w * .82), P(.55, w * .52)], cream, .0004, center=P(.68, 0), ins=.0012)); 
        bell += [D.stroke([P(.33, 0), P(.55, sg * w * .72), P(.78, sg * w * 1.02), P(.95, sg * w * 1.10)], [.0007, .0014, .0017, .0020], brown, n=4, th=.0009) for sg in (-1, 1)]
    bell.append(D.blob(0, 0, .0072, .0072, brown, n=14, wob=.10, th=.0010)); bell += [D.blob(*D.pol(R.uniform(.17, .34), R.random() * 6.3), R.uniform(.0008, .0016), None, rust, n=6, th=.0007) for _ in range(20)]
    for i in range(28):     # scalloped hem
        a = 2 * pi * (i + .5) / 28; c = D.P(*D.pol(.965, a)); d = V((math.cos(a), math.sin(a), 0)); bell.append(leaf(c, V((0, 0, -1)) - d * .15, .0072 + .0010 * (i % 3), .0040, brown if i % 2 else rust, d, .0022, .55))
    bell.append(E((0, 0, zc + .010), (.0190, .0190, .0085), C('#F3CFA6', .5), 110)); arms = []
    for i in range(4):      # four long frilled lips
        a = pi / 2 * i + .5; d = V((math.cos(a), math.sin(a), 0)); L = [.100, .086, .106, .092][i]; sw = V((-d.y, d.x, 0)) * R.uniform(-.010, .010); c = d * .0070 + V((0, 0, zc + .006)); arms += ribbon([c, c + d * .004 - V((0, 0, L * .28)), c + d * .010 + sw - V((0, 0, L * .6)), c + d * .004 - sw * .6 - V((0, 0, L * .85)), c + d * .008 + sw * .5 - V((0, 0, L))], [.0050, .0086, .0088, .0066, .0022], C('#F9E3CB', .5), C('#E9A27E', .5), n=14, ruff=.50, turns=1.5, side=V((-d.y, d.x, 0)))
    for i in range(12):     # and the stinging threads
        a = 2 * pi * (i + .25) / 12; d = V((math.cos(a), math.sin(a), 0)); L = R.uniform(.050, .092); t = V((-d.y, d.x, 0)); w = lambda k: t * k * R.uniform(.5, 1) * (-1) ** i; c = d * .0445 + V((0, 0, zc - .003)); arms.append(tube([c, c + d * .004 + w(.003) - V((0, 0, L * .30)), c + d * .001 - w(.005) - V((0, 0, L * .62)), c - d * .004 + w(.005) - V((0, 0, L * .85)), c - d * .002 - V((0, 0, L))], [.0015, .0014, .0013, .0012, .0008], rust if i % 2 else brown, 3, 3))
    return done('compassJellyfish', {'bell': ((0, 0, zc + .004), bell), 'arms': ((0, 0, zc + .004), arms)}, .150, parents={'arms': 'bell'})


@creature
def byTheWindSailor():
    z = .016; prof = [(0, .0052), (.012, .0056), (.028, .0050), (.043, .0036), (.052, .0010), (.0545, -.0022), (.050, -.0046), (.034, -.0052)]; D = Dome(prof, (0, 0, z), .0008); deep, blue, sky, ice, ink = C('#1E3FA8', .7), C('#3F74D6', .7), C('#8FC4EC', .7), C('#DDF1F6', .75), C('#14287A', .6); sc = (.70, 1.0, 1.0)
    fl = [D.skin(blue, 11, 28, bands=[(ice, .16), (sky, .27), (ice, .36), (sky, .46), (blue, .60), (deep, .80), (ink, 1)])]; fl += [hoop(V((0, 0, z + D.z(d * D.L) + .0001)), (0, 0, 1), D.r(d * D.L), .0008, m, 24, 3, decal=True) for d, m in ((.27, C('#F4FBFC', .8)), (.46, C('#CFE8F2', .8)))]
    for i in range(18): a = 2 * pi * i / 18 + R.uniform(-.1, .1); fl.append(D.blob(*D.pol(R.uniform(.60, .70), a), .0014, .0014, C('#7FD0E6', .8), n=6, th=.0008))
    arms = []
    for ring_, (n, r, L) in enumerate(((20, .0480, .0165), (11, .0350, .0140))):     # fringe of blue fingers
        for i in range(n):
            a = 2 * pi * (i + .5 * ring_) / n + R.uniform(-.06, .06); d = V((math.cos(a), math.sin(a), 0)); l = L * R.uniform(.8, 1.15); t = V((-d.y, d.x, 0)) * R.uniform(-.004, .004); c = d * r + V((0, 0, z - .0030)); k = 1 if not ring_ else .4; arms.append(tube([c, c + d * l * .60 * k + V((0, 0, -l * .42)), c + d * l * .74 * k + t * 1.4 + V((0, 0, -l))], [.0023, .0022, .0014], [C('#2C55C4', .6), C('#5B49B5', .6), C('#3E8FD8', .6)][i % 3], 4, 1))
    arms.append(E((0, 0, z - .0065), (.0220, .0220, .0050), C('#6A4A86', .5), 70)); move(fl + arms, s=sc)
    A, B = V((-.0230, -.0400, z + .0035)), V((.0230, .0400, z + .0035)); nn = V((.0400, -.0230, 0)).normalized()      # the sail: set crooked across the raft, always one way
    S = Fin(lambda a: A.lerp(B, a) + nn * (.0062 * math.sin((a - .5) * 2 * pi)) + V((0, 0, .0016 * math.sin(a * pi))), (0, 0, 1), None, [.0030, .0190, .0320, .0400, .0425, .0395, .0310, .0180, .0030], sink=.002, t0=.0036, t1=.0020, rnd=.02, bend=lambda a, m: .0035 * math.sin(m * 60 + a * 2)); sail = [S.skin(glass('#D5F1F8'), na=13, nb=4)]; ln = C('#F3FBFA', .7); ln2 = C('#9CCBE8', .7)
    for sd in (S.top, S.bot): sail += [sd.stroke([(lerp(e, 1 - e, t), b) for t in np.linspace(0, 1, 8)], .0008, ln2 if j % 2 else ln, n=11, th=.0004) for j, (b, e) in enumerate(((.34, .10), (.60, .13), (.82, .16)))] + [sd.stroke([(a, .04), (a + .02 * (.5 - a), .92)], [.0013, .0006], ln, n=2, th=.0005) for a in (.36, .62)]
    sail.append(tube([S.pt(a, 1) for a in np.linspace(0, 1, 15)], [.0012] + [.0015] * 13 + [.0012], C('#8DBDF0', .7), 4, 1)); return done('byTheWindSailor', {'bell': (None, fl), 'arms': ((0, 0, z), arms), 'sail': ((0, 0, z + .004), sail)}, .130, parents={'arms': 'bell', 'sail': 'bell'})


@creature
def combJelly():
    zc = .098; ry, rz = .0310, .0400; prof = [(ry * math.sin(t) * (1 - .06 * math.cos(t)), rz * math.cos(t)) for t in np.linspace(0, 2.86, 11)]; D = Dome(prof, (0, 0, zc), .0006); bell = [D.skin(glass('#CDEFF6'), 10, 22)]; hues = ['#F25C54', '#F78C3B', '#F9C846', '#7BC85A', '#36B8A6', '#3C8FE0', '#7D63D6', '#D65BB0']
    for i in range(8):      # eight rows of beating combs; the rainbow runs down each one
        a = 2 * pi * i / 8 + pi / 8
        bell.append(D.stroke([D.pol(d, a) for d in (.13, .35, .58, .82)], [.0008, .0013, .0013, .0006], C('#F4FAF4', .7), n=7, th=.0004))
        for j in range(13): d = .15 + j * .051; w = .0040 * math.sin(pi * (j + 1.6) / 15) + .0008; c = D.pol(d, a); bell.append(D.blob(c[0], c[1], .0014, w * 1.1, C(hues[(j + i * 3) % 8], .8), n=8, th=.0009, wob=.05, rot=a, fan=True))
    inner = C('#F7CFC4', .6); bell += [E((0, 0, zc - .012), (.0058, .0085, .0210), inner, 90), E((0, 0, zc + .013), (.0080, .0050, .0070), C('#F3B48E', .6), 70), egg((0, 0, zc + .0370), (0, 0, 1), .0024, 2.0, C('#F6D36B', .8), 8, 2), hoop((0, 0, zc - rz + .0022), (0, 0, 1), .0068, .0016, inner, 12, 4)]
    bell += [tube([(sg * .0050, 0, zc + .012), (sg * .0130, 0, zc + .006), (sg * .0170, 0, zc + .012)], [.0014, .0036, .0024], C('#F29A4A', .6), 6, 2) for sg in (-1, 1)]; arms = []
    for sg in (-1, 1):      # two fishing lines with side threads
        P = [V(p) for p in ((sg * .0170, 0, zc + .013), (sg * .0330, -.002, zc + .020), (sg * .0480, -.004, zc + .004), (sg * .0430, .000, zc - .030), (sg * .0560, .006, zc - .058), (sg * .0420, .002, zc - .082), (sg * .0300, -.006, zc - .094))]
        if sg > 0: P[3:] = [p + V((.004, .004, .008)) for p in P[3:]]
        arms.append(tube(P, [.0018, .0018, .0017, .0016, .0015, .0013, .0008], C('#F7B9A6', .6), 5, 3))
        for k in range(18): t = 1.1 + k * .27; j = min(int(t), 5); c = K._cr(P[max(0, j - 1)], P[j], P[j + 1], P[min(6, j + 2)], t - j); l = .0125 * (1 - .035 * k) * R.uniform(.8, 1.2); arms.append(tube([c, c + V((sg * l * .5, R.uniform(-.003, .003), -l * .35)), c + V((sg * l * .62, R.uniform(-.004, .004), -l * .95))], [.0010, .0009, .0007], C('#FBDCCB', .6), 3, 1))
    return done('combJelly', {'bell': ((0, 0, zc), bell), 'arms': ((0, 0, zc + .013), arms)}, .145, parents={'arms': 'bell'})


@creature
def seaSparkle():
    wv = lambda a, d: (.0050 * math.sin(a * 3 + .6) * d + .0028 * math.sin(a * 5 + 2) * d, 0); prof = [(0, .0180), (.020, .0172), (.040, .0136), (.054, .0078), (.0605, .0022), (.0600, 0)]; B = Dome(prof, (0, 0, 0), .0010, wave=wv, inset=.0020); G = Dome([(r, z + .0022 * (1 - r / .062)) for r, z in prof], (0, 0, 0), .0006, wave=wv)
    night, deep = C('#0B1B33', .8), C('#123C66', .8); drop = [B.skin(night, 7, 24, bands=[(C('#1C6A94', .8), .20), (deep, .42), (night, .84), (deep, 1)]), G.skin(glass('#7FCDEB'), 5, 24)]; swirl = []; sky, mint, azure, white = glow('#4FDCFF', 1.7), glow('#A8FFF0', 2.0), glow('#2F8BFF', 1.4), glow('#F2FFFF', 2.3)
    for arm in range(4):    # stirred light, winding outward from the oar
        k = [1, .78, .95, .70][arm]; sp = lambda t, off=0.0: B.pol(lerp(.15, .93 * lerp(1, k, .35), t), arm * pi / 2 + off + 3.0 * t ** .8 * lerp(.85, 1.1, k)); T = lambda a, b, n: np.linspace(a, b, n)
        for off, a0, a1, w, m, th, n in ((0, 0, 1, .0044 * k, azure, .0008, 12), (.05, .03, .90, .0024 * k, sky, .0016, 11), (.075, .08, .70, .0011 * k, white, .0024, 8)): swirl.append(B.stroke([sp(t, off) for t in T(a0, a1, 9)], [w * x for x in (.25, .8, 1, .95, .8, .6, .45, .3, .06)], m, n=n, th=th))
        for i in range(15): t = R.random() ** .8; x, y = sp(t, .22 + abs(R.gauss(0, .30))); r = R.choice([.0009, .0012, .0012, .0017, .0023]); n = B.N(x, y); swirl.append(egg(B.P(x, y) + n * r * .5, n, r, 1.8, R.choice([sky, sky, mint, mint, white]), 5, 2))
    cells = []     # the swirl is part of the drop so it breathes with it; the cells ride on top as 'arms'
    for i, (d, a, r) in enumerate(((.0, 0, .0150), (.52, 2.2, .0098), (.60, 4.4, .0084), (.64, .45, .0070), (.40, 5.6, .0056))):       # the makers themselves: balloon cells, each with a dimple, a bright heart and one small tail
        x, y = B.pol(max(d, .001), a); c = B.P(x, y) + V((0, 0, r * .78)); f = V((math.cos(a * 1.7 - 1.4) * .8, math.sin(a * 1.7 - 1.4), .75)).normalized(); q = f.to_track_quat('Z', 'Y'); cell = Dome([(r * math.sin(t) * (1 - .10 * (t < .5)), r * (math.cos(t) - .26 * max(0, 1 - t / .7) ** 2)) for t in np.linspace(0, pi * .98, 9)], c, .0003, tilt=q.to_euler()); m = 8 if i == 0 else 6
        o = [cell.skin(glass('#BFF2FF'), 7 if i == 0 else 5, 16 if i == 0 else 10)]; k = c + f * r * .22; o.append(egg(k, f, r * .27, 2.6, white, 8, 3))
        for j in range(m): b = 2 * pi * j / m + i; dr = (q @ V((math.cos(b), math.sin(b), -.30 + .25 * (j % 2)))).normalized(); o.append(cone(k + dr * r * .16, dr, r * .60, r * .085, mint if j % 2 else sky, 3)); o += [egg(k + dr * r * .78, dr, r * .065, 2.6, white, 4, 2)] if i == 0 else []
        u = q @ V((1, 0, 0)); o.append(tube([c + f * r * .70, c + f * r * 1.05 + u * r * .10, c + f * r * 1.35 + u * r * .40, c + f * r * 1.50 + u * r * .80, c + f * r * 1.72 + u * r * 1.00], [r * .10 + .0003, r * .09 + .0003, r * .08 + .0003, r * .06 + .0003, .0006], C('#C9F4F6', .7), 4, 2)); cells += o
    return done('seaSparkle', {'bell': (None, drop + swirl), 'arms': ((0, 0, .012), cells)}, .130, parents={'arms': 'bell'})


# ================================================================ build
if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; out = []
    for n in (want or list(ALL)):
        R.seed(n); _n[0] = 0; out.append(ALL[n]())
    export('c3_wip' if want else 'c3', out)
