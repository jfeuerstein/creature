"""Works, second half: things the player buys for the arches, the seats, the harbor wall, the jetty, the library and the lane.

  tools/blender.sh art/works2.py                     everything -> public/models/works2.glb
  tools/blender.sh art/works2.py roseArch bigLens    just those -> public/models/works2_wip.glb (scratch, delete after)

Built the way village.py is built: large round forms come from the kit (clay.py) and are thinned to fit the budget; small
pressed pieces are made here with few triangles and never thinned (Bag, slab, stick, turn, blob). Everything on an asset is
then bent by one warp, so it leans together. Bag sets its own normals: big faces stay flat and only the pressed edges turn.
"""
import clay as K
from clay import *

V = Vector
TAU = math.tau
C = clay
SAND, CREAM, RUST, BRICK, TEAL, NAVY, MOSS, MUSTARD, PINK, LILAC, ROCK, DROCK, WOOD, DWOOD, INK = '#E2BE8C', '#EBDCC0', '#B4532F', '#C65D3C', '#3E7E78', '#2F4858', '#7E8F4A', '#E3B34A', '#E58F86', '#9A86B0', '#7C7F86', '#565E68', '#8A6A4A', '#5A3520', '#2F2924'
ROPE, LEAF, MILK, COPPER, BRASS, RED, ROSE, SKY = '#CDAE78', '#6C8A3C', '#F6F1E6', '#C8743F', '#D9A441', '#D8483A', '#DE5F7C', '#8FB9C8'
DRIFT = ('#C9AE86', '#B9956A', '#D6C19A', '#A98458')
SLATES = ('#66788A', '#5A6B7C', '#74879A', '#6B7284', '#7F8C93')
STONES = ('#8E8B84', '#A29B8E', '#7C7F86', '#B0A896')
GREENS = ('#6C8A3C', '#7E9A48', '#56743A', '#88A650')
FX, FZ = V((1, 0, 0)), V((0, 0, 1))       # the default plane faces -Y: x right, z up


# ================================================================ small pressed pieces
STATS = {} if os.environ.get('STATS') else None


class Bag:
    """collects many small pieces into one mesh: each with its own clay, each vertex with its own tint"""

    def __init__(self, name): self.name, self.v, self.f, self.m, self.t, self.mats, self.key, self.n = name, [], [], [], [], [], [], 0

    def add(self, vs, fs, mat, tint=None, out=None, weld=False):
        """out: direction the piece faces (flips the winding if needed). weld: vertices in the same place are shaded as one"""
        vs = [V(p) for p in vs]
        if out is not None:
            a = 0
            for f in fs:
                for i in range(1, len(f) - 1): a += (vs[f[i]] - vs[f[0]]).cross(vs[f[i + 1]] - vs[f[0]]).dot(out)
            if a < 0: fs = [f[::-1] for f in fs]
        n = len(self.v); self.v += vs; self.n += 1
        if STATS is not None:
            q, up = sys._getframe(1), []
            while q and q.f_code.co_name not in ('<module>', self.name): up.append(q.f_code.co_name); q = q.f_back
            up = [u for u in up if u[0] != '<']; k = '<'.join(up[-2:] if len(up) > 1 else up); STATS[k] = STATS.get(k, 0) + sum(len(f) - 2 for f in fs)
        self.key += [(self.n, *(round(c * 2e4) for c in p)) for p in vs] if weld else [(n + i,) for i in range(len(vs))]
        if mat not in self.mats: self.mats.append(mat)
        self.f += [tuple(n + i for i in f) for f in fs]; self.m += [self.mats.index(mat)] * len(fs)
        if tint is None: tint = (1, 1, 1)
        self.t += list(tint) if isinstance(tint, list) else [tint] * len(vs)
        return self

    def tris(self): return sum(len(f) - 2 for f in self.f)

    def mark(self): return len(self.v), len(self.f)

    def place(self, at, M):
        """move everything added since mark()"""
        self.v[at[0]:] = [M @ p for p in self.v[at[0]:]]; return self

    def facing(self, at, N):
        """keep only the faces that look along N: a picture you can see from one side"""
        k = [i for i in range(at[1], len(self.f)) if (self.v[self.f[i][1]] - self.v[self.f[i][0]]).cross(self.v[self.f[i][2]] - self.v[self.f[i][0]]).dot(N) > 0]
        self.f[at[1]:] = [self.f[i] for i in k]; self.m[at[1]:] = [self.m[i] for i in k]; return self

    def obj(self):
        me = bpy.data.meshes.new(self.name); me.from_pydata([tuple(p) for p in self.v], [], self.f); acc = {}
        for f in self.f:
            a = V((0, 0, 0))
            for i in range(1, len(f) - 1): a += (self.v[f[i]] - self.v[f[0]]).cross(self.v[f[i + 1]] - self.v[f[0]])
            for i in f: k = self.key[i]; acc[k] = acc.get(k, V((0, 0, 0))) + a
        for m in self.mats: me.materials.append(m)
        for p, k in zip(me.polygons, self.m): p.material_index = k; p.use_smooth = True
        a = me.attributes.new('Tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [c for t in self.t for c in (*t, 1)])
        me.normals_split_custom_set_from_vertices([tuple(acc[k].normalized()) if k in acc and acc[k].length > 1e-14 else (0, 0, 1) for k in self.key])
        o = bpy.data.objects.new(self.name, me); bpy.context.collection.objects.link(o); o['keep'] = 1; return o


def jt(r, a=.12, warm=.04):
    k = 1 + r.uniform(-a, a); w = r.uniform(-warm, warm); return (k * (1 + w), k, k * (1 - w))


def paint(base, target):
    """the tint that turns clay of colour base into colour target at one vertex"""
    return tuple(b / max(a, .004) for a, b in zip(lin(base), lin(target)))


def axes(N, up=(0, 0, 1)):
    """two directions lying in the plane that faces N"""
    N = V(N).normalized(); up = V(up); X = up.cross(N)
    X = X.normalized() if X.length > .05 else V((1, 0, 0)); return X, N.cross(X).normalized(), N


def rect(w, h, c=None, cx=0, cy=0, full=False):
    c = min(w, h) * .22 if c is None else c; a, b = w / 2, h / 2
    if min(w, h) < .0145 and not full: return [(cx + a, cy + b), (cx - a, cy + b), (cx - a, cy - b), (cx + a, cy - b)]
    return [(cx + x, cy + y) for x, y in ((a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b), (a - c, -b), (a, -b + c))]


def circ(r, n=12, sy=1, ph=0): return [(r * math.cos(TAU * i / n + ph), r * sy * math.sin(TAU * i / n + ph)) for i in range(n)]


def grow(pts, d):
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts); y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    cx, cy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, max(1e-5, (x1 - x0) / 2), max(1e-5, (y1 - y0) / 2)
    return [(cx + (x - cx) * max(.1, 1 + d / a), cy + (y - cy) * max(.1, 1 + d / b)) for x, y in pts]


def slab(b, O, pts, t, mat, X=FX, Y=FZ, bev=None, base=0.0, tint=None, dome=None, r=None, jit=0.0, back=False):
    """a pressed flat piece standing t proud of the plane at O. back closes it behind"""
    X, Y, O = V(X).normalized(), V(Y).normalized(), V(O); N = X.cross(Y).normalized(); n = len(pts)
    if jit and r: pts = [(x + r.uniform(-jit, jit), y + r.uniform(-jit, jit)) for x, y in pts]
    w = max(p[0] for p in pts) - min(p[0] for p in pts); h = max(p[1] for p in pts) - min(p[1] for p in pts)
    bev = min(t * .55, .0022, .25 * min(w, h)) if bev is None else bev; top = grow(pts, -bev)
    P = lambda p, k: O + X * p[0] + Y * p[1] + N * k; vs = []; fs = []
    rows = ([(top, base)] if back else []) + [(pts, base + (bev if back else 0)), (pts, t - bev * .8), (top, t)]
    for q, k in rows: vs += [P(p, k) for p in q]
    for a in range(0, n * (len(rows) - 1), n): fs += [(a + i, a + (i + 1) % n, a + n + (i + 1) % n, a + n + i) for i in range(n)]
    k = len(vs) - n
    if back: fs.append(tuple(range(n - 1, -1, -1)))
    if dome is None: fs.append(tuple(range(k, k + n)))
    else:
        cx, cy = sum(p[0] for p in top) / n, sum(p[1] for p in top) / n; vs.append(P((cx, cy), t + dome)); fs += [(k + i, k + (i + 1) % n, k + n) for i in range(n)]
    return b.add(vs, fs, mat, tint, None if back else N)


def patch(b, O, pts, mat, X=FX, Y=FZ, tint=None, up=.0006):
    """paint: a flat outline just above a surface"""
    X, Y, O = V(X).normalized(), V(Y).normalized(), V(O); N = X.cross(Y).normalized()
    return b.add([O + X * p[0] + Y * p[1] + N * up for p in pts], [tuple(range(len(pts)))], mat, tint, N)


def frame(b, O, inner, w, t, mat, X=FX, Y=FZ, tint=None, base=0.0, deep=0.0):
    """a raised border round an outline. deep: how far its inner side goes down"""
    X, Y, O = V(X).normalized(), V(Y).normalized(), V(O); N = X.cross(Y).normalized(); n = len(inner)
    rings = [(grow(inner, w), base), (grow(inner, w * .82), t), (grow(inner, w * .16), t), (inner, base - deep)]
    vs = [O + X * p[0] + Y * p[1] + N * k for pts, k in rings for p in pts]
    return b.add(vs, [(a + i, a + (i + 1) % n, a + n + (i + 1) % n, a + n + i) for a in range(0, 3 * n, n) for i in range(n)], mat, tint, N)


def smooth(pts, per, vals=None, loop=False):
    """a smooth run through some points (and through numbers that go with them)"""
    m = len(pts); P, Q = [], []; ix = (lambda i: i % (m - 1)) if loop else (lambda i: max(0, min(m - 1, i)))
    for i in range(m - 1):
        for j in range(per):
            P.append(K._cr(*[pts[ix(i + k)] for k in (-1, 0, 1, 2)], j / per))
            if vals: Q.append(K._cr(*[vals[ix(i + k)] for k in (-1, 0, 1, 2)], j / per))
    P.append(pts[-1]); Q += [vals[-1]] if vals else []; return P, Q


def stick(b, pts, r, mat, n=None, per=1, flat=1.0, cap=.6, tint=None, twist=0.0, loop=False, rnd=None, jit=0.0, tip=None, ups=None):
    """a sausage: posts, rope, rails, branches. r: one number or one per point. tip: colour of the cut ends"""
    pts = [V(p) for p in pts]; R = [r] * len(pts) if isinstance(r, (int, float)) else list(r)
    if per > 1: pts, R = smooth(pts, per, R, loop)
    big = max(R); n = n or (4 if big < .0032 else 5 if big < .0055 else 6 if big < .009 else 8); k = len(pts)
    T0 = (pts[1] - pts[0]).normalized(); up = V(ups) if ups else V((0, 0, 1)) if abs(T0.z) < .9 else V((0, 1, 0)); U = (up - T0 * up.dot(T0)).normalized(); vs = []; tn = tint or (1, 1, 1); tt = []
    for i, p in enumerate(pts):
        T2 = (pts[1] - pts[k - 2] if loop and i in (0, k - 1) else pts[min(i + 1, k - 1)] - pts[max(i - 1, 0)]).normalized(); U = (T0.rotation_difference(T2) @ U).normalized(); T0 = T2; W = T0.cross(U); w = 1 if not rnd or not jit else 1 + rnd.uniform(-jit, jit)
        for s in range(n): a = TAU * (s + .5) / n + twist * i; q = R[i] * w * (1 + (rnd.uniform(-jit, jit) * .5 if rnd and jit else 0)); vs.append(p + (U * math.cos(a) * flat + W * math.sin(a)) * q)
        tt += tn[i * n:(i + 1) * n] if isinstance(tn, list) else [tuple(c * (1 + (rnd.uniform(-.09, .09) if rnd else 0)) for c in tn)] * n
    fs = [(a * n + s, a * n + n + s, a * n + n + (s + 1) % n, a * n + (s + 1) % n) for a in range(k - 1) for s in range(n)]
    b.add(vs, fs, mat, tt); m0 = len(b.v) - len(vs)
    f = fs[0]; nrm = (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]])
    if nrm.dot((vs[f[0]] + vs[f[3]]) / 2 - pts[0]) < 0: b.f[-len(fs):] = [q[::-1] for q in b.f[-len(fs):]]
    if not loop and cap is not None:
        for e, d in ((0, pts[0] - pts[1]), ((k - 1) * n, pts[-1] - pts[-2])):
            d = d.normalized(); c = pts[0] if e == 0 else pts[-1]; q = R[0] if e == 0 else R[-1]; rim = vs[e:e + n]; tc = tt[e] if not tip else (1, 1, 1); mt = C(tip) if tip else mat
            if big >= .0066 and cap > 0: b.add(rim + [c + (v - c) * .72 + d * q * cap * .7 for v in rim] + [c + d * q * cap], [(s, (s + 1) % n, n + (s + 1) % n, n + s) for s in range(n)] + [(n + s, n + (s + 1) % n, 2 * n) for s in range(n)], mt, tc, d)
            else: b.add(rim + [c + d * q * cap], [(s, (s + 1) % n, n) for s in range(n)], mt, tc, d)
    return b


def turn(b, prof, mat, loc=(0, 0, 0), n=10, rot=(0, 0, 0), ax=None, r=None, jit=0.0, tint=None, sq=(1, 1), ph=0.0, tints=None, lobes=None, cols=None):
    """a turned form from (radius, height) points, bottom to top; radius 0 closes it. ax: the way it points. lobes(s): radius factor per side. cols: tint per side"""
    R = V((0, 0, 1)).rotation_difference(V(ax).normalized()).to_matrix() if ax else Euler(rot).to_matrix(); loc = V(loc); vs, fs, rows, tt = [], [], [], []
    for i, (q, z) in enumerate(prof):
        t = tints[i] if tints else tint or (1, 1, 1)
        if q <= 0: rows.append([len(vs)]); vs.append(R @ V((0, 0, z)) + loc); tt.append(t)
        else:
            rows.append(list(range(len(vs), len(vs) + n)))
            for s in range(n): a = TAU * s / n + ph; k = q * (1 + (r.uniform(-jit, jit) if r else 0)) * (lobes(s) if lobes else 1); vs.append(R @ V((k * math.cos(a) * sq[0], k * math.sin(a) * sq[1], z)) + loc); tt.append(tuple(x * y for x, y in zip(t, cols[s % len(cols)])) if cols else t)
    for a, c in zip(rows, rows[1:]):
        for s in range(n):
            p, q = s, (s + 1) % n
            if len(a) == 1 and len(c) == 1: break
            fs.append((a[0], c[q], c[p]) if len(a) == 1 else (a[p], a[q], c[0]) if len(c) == 1 else (a[p], a[q], c[q], c[p]))
    return b.add(vs, fs, mat, tt)


_ICO = {}


def blob(b, loc, rad, mat, sub=1, r=None, jit=.10, rot=(0, 0, 0), tint=None, top=None, ax=None):
    """a pinch of clay: 8 (sub 0), 20 (1), 80 (2) triangles. top: a tint for the upper side"""
    if 0 not in _ICO: _ICO[0] = ([V(p) for p in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1.05), (0, 0, -1.05))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)])
    if sub not in _ICO:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); bm.verts.index_update(); _ICO[sub] = ([v.co.copy() for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]); bm.free()
    vs, fs = _ICO[sub]; rad = (rad,) * 3 if isinstance(rad, (int, float)) else rad; R = V((0, 0, 1)).rotation_difference(V(ax).normalized()).to_matrix() if ax else Euler(rot).to_matrix(); out = []; loc = V(loc)
    for v in vs: k = 1 + (r.uniform(-jit, jit) if r else 0); out.append(R @ V((v.x * rad[0] * k, v.y * rad[1] * k, v.z * rad[2] * k)) + loc)
    t = tint or (1, 1, 1)
    if top: t = [tuple(a + (c - a) * max(0, min(1, v.z * .5 + .5)) for a, c in zip(t, top)) for v in vs]
    return b.add(out, fs, mat, t)


def leaf(b, p, d, L, w, mat, tint=None, up=(0, 0, 1), droop=.3, fat=True, under=True):
    """a pinched leaf with a fold down the middle, 12 triangles (6 when not fat, a third less without its underside)"""
    p, d, up = V(p), V(d).normalized(), V(up); s = d.cross(up); s = s.normalized() if s.length > .01 else V((1, 0, 0)); n = s.cross(d).normalized(); q = lambda k, x, z: p + d * L * k - up * L * droop * k * k + s * w * x + n * w * z; t = tint or (1, 1, 1); dk = tuple(c * .72 for c in t)
    if not fat:
        vs = [p, q(.5, .5, .12), q(1, 0, 0), q(.5, -.5, .12), q(.5, 0, -.06)]; b.add(vs, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], mat, [dk, t, t, t, dk], n); return b.add([v - n * w * .10 for v in vs[:4]], [(0, 3, 2, 1)], mat, dk, -n)
    vs = [p, q(.32, .46, .14), q(.32, 0, -.05), q(.32, -.46, .14), q(.68, .42, .14), q(.68, 0, -.03), q(.68, -.42, .14), q(1, 0, 0)]
    b.add(vs, [(0, 1, 2), (0, 2, 3), (1, 4, 5, 2), (2, 5, 6, 3), (4, 7, 5), (5, 7, 6)], mat, [dk, t, dk, t, t, tuple(c * .85 for c in t), t, tuple(c * 1.1 for c in t)], n)
    if not under: return b
    return b.add([v - n * w * .10 for v in (vs[0], vs[1], vs[4], vs[7], vs[6], vs[3])], [(0, 5, 4, 1), (1, 4, 3, 2)], mat, dk, -n)


def cloth(b, S, nu, nv, col, th=.0016, back=None, gloss=0.0, tint=None, sides=(1, -1)):
    """a sheet of patches following S(u, v), seen from both sides. col(i, j) gives the colour of a patch, or None for a hole"""
    e = .01; vs = {}; cells = {}
    for sd in sides:
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv; X = S(min(1, u + e), v) - S(max(0, u - e), v); Y = S(u, min(1, v + e)) - S(u, max(0, v - e)); N = X.cross(Y).normalized(); edge = i in (0, nu) or j in (0, nv)
                vs[sd, i, j] = S(u, v) + N * sd * (th * .25 if edge else th)
        for j in range(nv):
            for i in range(nu):
                c = (back or col)(i, j) if sd < 0 else col(i, j)
                if c: cells.setdefault((sd, c), []).append((i, j))
    n0 = b.n + 1
    for (sd, c), L in cells.items():
        P, F = [], []
        for i, j in L: k = len(P); q = [vs[sd, i, j], vs[sd, i + 1, j], vs[sd, i + 1, j + 1], vs[sd, i, j + 1]]; P += q; F.append((k, k + 1, k + 2, k + 3) if sd > 0 else (k + 3, k + 2, k + 1, k))
        b.add(P, F, C(c, gloss), tint, None, True); b.key[-len(P):] = [(-n0, sd) + q[1:] for q in b.key[-len(P):]]
    return b


def pillow(b, O, X, Y, w, h, t, col, nu=4, nv=3, back=None, pinch=.10):
    """a stuffed patchwork cushion"""
    X, Y, O = V(X).normalized(), V(Y).normalized(), V(O); N = X.cross(Y).normalized(); vs = {}; cells = {}
    for sd in (1, -1):
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu * 2 - 1, j / nv * 2 - 1; bu, bv = 1 - abs(u) ** 2.6, 1 - abs(v) ** 2.6; q = max(0, bu * bv) ** .5
                vs[sd, i, j] = O + X * u * w / 2 * (1 - pinch * bv * abs(u)) + Y * v * h / 2 * (1 - pinch * bu * abs(v)) + N * sd * t / 2 * q
        for j in range(nv):
            for i in range(nu): cells.setdefault((sd, col(i, j) if sd > 0 else (back or col(0, 0))), []).append((i, j))
    n0 = b.n + 1
    for (sd, c), L in cells.items():
        P, F = [], []
        for i, j in L: k = len(P); P += [vs[sd, i, j], vs[sd, i + 1, j], vs[sd, i + 1, j + 1], vs[sd, i, j + 1]]; F.append((k, k + 1, k + 2, k + 3) if sd > 0 else (k + 3, k + 2, k + 1, k))
        b.add(P, F, C(c), None, None, True); b.key[-len(P):] = [(-n0,) + q[1:] for q in b.key[-len(P):]]
    return b


# ================================================================ warp, budget, soft shadow, export
def bent(kx=0.0, ky=0.0, tw=0.0, bend=0.0, wob=.003, f=8, seed=0):
    """one bend for everything on an asset: lean, twist and a slow wobble that spares the ground line"""
    off = V((seed * 7.31 + .5, seed * 3.17 + .2, seed * 5.77 + .9))
    def W(p):
        z = max(0, p.z); a = tw * z; c, s = math.cos(a), math.sin(a); q = V((p.x * c - p.y * s + kx * z + bend * z * z, p.x * s + p.y * c + ky * z, p.z)); n = noise.noise_vector(p * f + off) * wob * min(1, z / .05); return q + V((n.x, n.y, n.z * .7))
    return W


SKY = [V((math.cos(i * 2.39996) * math.sqrt(1 - z * z), math.sin(i * 2.39996) * math.sqrt(1 - z * z), z)) for i, z in ((i, 1 - 2 * (i + .5) / 90) for i in range(90))]


def cull(objs, ground):
    """throw away the faces of small pieces that are buried in other pieces or in the ground: nobody will ever see them"""
    from mathutils.bvhtree import BVHTree
    vs, fs = [], []
    for o in objs:
        if o.data.materials[0]['kind'] == 'clay': n = len(vs); vs += [v.co.copy() for v in o.data.vertices]; fs += [tuple(n + i for i in p.vertices) for p in o.data.polygons]
    if not fs: return
    T_ = BVHTree.FromPolygons(vs, fs); lost = 0
    for o in objs:
        if not o.get('keep'): continue
        me = o.data; dead = []
        for p in me.polygons:
            N, c = p.normal, p.center; pts = [c] + [c.lerp(me.vertices[i].co, .82) for i in p.vertices]; seen = False
            for q in pts:
                q = q + N * 1.5e-4
                if ground and q.z < 2e-4: continue
                for d in SKY:
                    if d.dot(N) < .08 or ground and d.z < -.02 and q.z + d.z * .25 < 0: continue
                    if T_.ray_cast(q, d)[0] is None: seen = True; break
                if seen: break
            if not seen: dead.append(p.index)
        if dead:
            bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); lost += sum(len(bm.faces[i].verts) - 2 for i in dead); NN = [tuple(q.vector) for q in me.corner_normals]; keep = [i for p in me.polygons if p.index not in set(dead) for i in p.loop_indices]
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in dead], context='FACES_ONLY'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); me.normals_split_custom_set([NN[i] for i in keep])
    return lost


def make(name, parts, tris, parents=None, ao=.045, ground=True, warp=None):
    """warp everything, thin the big pieces to what the budget leaves, tint, and join each part: then it is an Asset"""
    if isinstance(parts, list): parts = {'body': (None, parts)}
    P = {pn: (V(piv) if piv else None, [o.obj() if isinstance(o, Bag) else o for o in objs if not (isinstance(o, Bag) and not o.v)]) for pn, (piv, objs) in parts.items()}
    if warp:
        for pn, (piv, objs) in P.items():
            for o in objs:
                for v in o.data.vertices: v.co = warp(v.co)
            if piv: P[pn] = (warp(piv), objs)
    if ground:
        for _, objs in P.values():
            for o in objs:
                for v in o.data.vertices: v.co.z = max(0, v.co.z)
    lost = sum(cull(objs, ground and piv is None) or 0 for piv, objs in P.values()); flat = [o for _, os_ in P.values() for o in os_]; keep = sum(K._tris(o) for o in flat if o.get('keep')); big = [o for o in flat if not o.get('keep')]; w = [(math.sqrt(K._area(o)) + .004) * o.get('wt', 1.0) for o in big]; left = max(tris - keep, 90 * len(big)); tot = sum(w) or 1
    for o, wi in zip(big, w):
        t = K._tris(o); goal = max(40, left * wi / tot)
        if t > goal * 1.05:
            src = o.copy(); src.data = o.data.copy(); bpy.context.collection.objects.link(src); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = goal / t
            for q in bpy.context.selected_objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
            for p in o.data.polygons: p.use_smooth = True
            n = o.modifiers.new('n', 'DATA_TRANSFER'); n.object = src; n.use_loop_data = True; n.data_types_loops = {'CUSTOM_NORMAL'}; n.loop_mapping = 'POLYINTERP_NEAREST'; bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(src)
    out = {}
    for pn, (piv, objs) in P.items():
        for o in objs:
            if 'Tint' not in o.data.attributes: F = TINTS.get(o.name); a = o.data.attributes.new('Tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [c for v in o.data.vertices for c in (*(F(v.co) if F else (1, 1, 1)), 1)])
        kinds = {}
        for o in objs: kinds.setdefault(o.data.materials[0]['kind'], []).append(o)
        res = []
        for kind, gs in kinds.items(): j = K._join(gs, f'{name}_{pn}_{kind}'); j['gnd'] = 1 if ground else 0; res.append(j)
        out[pn] = (piv, res)
    if STATS: print('   ', '  '.join(f'{k.replace("<" + name, "")} {v}' for k, v in sorted(STATS.items(), key=lambda q: -q[1])[:16])); STATS.clear()
    print(f'  {name}: {keep} triangles in small pieces ({lost} buried ones thrown away), {left} for {len(big)} big forms')
    return Asset(name, out, tris=10 ** 9, ao=ao, parents=parents)


TINTS = {}


def tinted(o, F, wt=1.0):
    """a big form with a tint painted by position; wt: its share of the triangles"""
    TINTS[o.name] = F or (lambda p: (1, 1, 1)); o['wt'] = wt; return o


def shaped(o, F):
    for v in o.data.vertices: v.co = F(v.co)
    return o


_color0, _ao0 = K._color, K._ao


def _color(o):
    """the kit's colour, times the tint painted here"""
    _color0(o); me = o.data; t = me.attributes.get('Tint')
    if t:
        n = len(me.vertices); a, c = np.empty(n * 4, np.float32), np.empty(n * 4, np.float32); t.data.foreach_get('color', a); A = me.color_attributes['Col']; A.data.foreach_get('color', c); a = a.reshape(-1, 4); c = c.reshape(-1, 4)
        c[:, :3] = np.clip(c[:, :3] * a[:, :3], 0, 1); A.data.foreach_set('color', c.ravel()); me.attributes.remove(me.attributes['Tint'])
    return me.color_attributes['Col']


def _ao(objs, dist):
    """soft shadow for clay only: lamps and glass neither get it nor cast it. The ground darkens the feet"""
    kind = lambda o: o.data.materials[0]['kind']; solid = [o for o in objs if kind(o) == 'clay']; pl = None
    for o in objs: o.hide_render = kind(o) != 'clay'
    if objs[0].get('gnd'):
        me = bpy.data.meshes.new('gnd'); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); pl = bpy.data.objects.new('gnd', me); bpy.context.collection.objects.link(pl)
    if solid: _ao0(solid, dist)
    for o in objs: o.hide_render = False
    if pl: bpy.data.objects.remove(pl)


K._color, K._ao = _color, _ao


# ================================================================ things found on every beach
def drift(b, pts, rad, r, col=None, per=2, n=None, stubs=(), jit=.10):
    """a piece of driftwood: knobbly, silvery, paler where it broke. stubs: (which point, direction, length)"""
    c = col or r.choice(DRIFT); pts = [V(p) for p in pts]; R = [rad] * len(pts) if isinstance(rad, (int, float)) else rad
    stick(b, pts, R, C(c), n=n, per=per, rnd=r, jit=jit, tint=jt(r, .07), tip='#E4D2AC')
    for i, d, L in stubs: d = V(d).normalized(); q = R[i] * .58; stick(b, [pts[i], pts[i] + d * L], [q, q * .72], C(c), n=5, tint=jt(r, .07), tip='#E4D2AC')


def lash(b, p, d, R, col=ROPE, turns=3, t=.0030, n=8, tint=None):
    """rope wound round a pole at p, pole running along d"""
    prof = [(R * .96, -turns * t)]
    for i in range(turns): z = (2 * i - turns + 1) * t; prof += [(R + t, z), (R + t * .15, z + t)]
    prof[-1] = (R * .96, turns * t); dark, lit = (.62, .58, .54), tint or (1, 1, 1)
    return turn(b, prof, C(col), p, n=n, ax=d, tints=[dark] + [lit, dark] * turns)


def stones(b, spots, r, cols=STONES, sub=1, flat=.62):
    for x, y, q in spots: blob(b, (x, y, q * .42), (q * r.uniform(.95, 1.2), q * r.uniform(.8, 1), q * flat), C(r.choice(cols)), sub=sub, r=r, jit=.08, rot=(0, 0, r.uniform(0, 3)), tint=(.82, .82, .82), top=(1.1, 1.08, 1.04))


def tuft(b, p, s, r, n=7, cols=GREENS, w=.0028, lean=0.0):
    """a few fat blades of grass"""
    for i in range(n): a = TAU * i / n + r.uniform(-.4, .4); L = s * r.uniform(.7, 1.1); d = V((math.cos(a) * L * .45 + lean * L, math.sin(a) * L * .45, 0)); stick(b, [V(p), V(p) + d * .4 + V((0, 0, L * .6)), V(p) + d * 1.1 + V((0, 0, L))], [w, w * .9, w * .2], C(r.choice(cols)), n=3, cap=.1, tint=[(.6, .65, .6)] * 3 + [(1, 1, 1)] * 3 + [(1.2, 1.2, 1.05)] * 3)


def pinks(b, p, s, r, n=4, cols=('#E58FA6', '#EFA0B4', '#D97C98')):
    """thrift: a cushion with pink bobbles"""
    blob(b, V(p) + V((0, 0, s * .10)), (s * .55, s * .5, s * .28), C('#5E7E4C'), r=r, tint=(.75, .8, .75), top=(1.1, 1.1, 1))
    for i in range(n): a = TAU * i / n + r.uniform(-.3, .3); q = V(p) + V((math.cos(a) * s * .38, math.sin(a) * s * .34, s * r.uniform(.6, .95))); stick(b, [V(p), q], s * .055, C('#8FA66E'), n=3); blob(b, q, (s * .23, s * .22, s * .18), C(r.choice(cols)), r=r, jit=.08, tint=(.85, .8, .85), top=(1.12, 1.15, 1.12))


def barnacles(b, spots, r, s=.006):
    for p, N in spots: q = s * r.uniform(.75, 1.25); turn(b, [(q, -q * .3), (q * .55, q * .75), (q * .25, q * .5), (0, q * .3)], C('#E9E0CC'), p, n=6, ax=N, r=r, jit=.10, tints=[(.9, .9, .9), (1.05, 1.05, 1.05), (.4, .38, .36), (.3, .28, .28)])


def bead(b, p, q, white=True, look=(0, -1, 0)):
    """an eye: a black glazed bead with a highlight, on a white ball when white"""
    p, d = V(p), V(look).normalized()
    if white: blob(b, p, q, C(MILK, .9), sub=2 if q > .0068 else 1); p = p + d * q * .55; q *= .66
    blob(b, p, q, C(BLACK, 1), sub=2 if q > .0052 else 1); blob(b, p + d * q * .72 + V((-q * .35, 0, q * .45)), q * .30, C('#FFFFFF', .95), sub=0)


def bobber(b, p, s, col, band=MILK, ax=(0, 0, 1), n=8):
    """a painted net float, fat in the middle, with a stub of dowel through it"""
    turn(b, [(0, -s), (s * .84, -s * .28)], C(col, .35), p, n=n, ax=ax); turn(b, [(s * .84, -s * .28), (s * .82, s * .28)], C(band, .35), p, n=n, ax=ax); return turn(b, [(s * .82, s * .28), (s * .22, s * .95), (0, s * 1.35)], C(col, .35), p, n=n, ax=ax, tints=[(1, 1, 1), (.95, .95, .95), (.6, .55, .5)])


def crab(b, p, s, ang=0.0, col='#E0603A', claws=(1.0, 1.0), legs=3, fine=False):
    """a crab about 2.6 s wide, facing -Y before turning"""
    at = b.mark(); c = C(col, .3); dk = (.86, .84, .82)
    blob(b, (0, 0, s * .52), (s * .82, s * .60, s * .44), c, sub=2 if fine else 1, tint=(.85, .78, .75), top=(1.12, 1.1, 1.05))
    for q in (-1, 1):
        for i in range(legs): y = (i - (legs - 1) / 2) * s * .34 + s * .10; stick(b, [(q * s * .55, y, s * .5), (q * s * 1.05, y * 1.5, s * .66), (q * s * 1.34, y * 1.9, 0)], [s * .15, s * .13, s * .05], c, n=3, tint=dk, cap=None)
        k = claws[q > 0]; e = V((q * s * 1.02, -s * .62, s * (.62 + .5 * (k - 1)))); stick(b, [(q * s * .6, -s * .3, s * .5), e], [s * .16, s * .14], c, n=4, tint=dk, cap=None)
        blob(b, e + V((q * s * .08, -s * .20, s * .22 * k)), (s * .32, s * .27, s * .38), c, sub=1, tint=(1.05, 1.02, 1)); stick(b, [e + V((-q * s * .04, -s * .26, s * .40 * k)), e + V((-q * s * .14, -s * .32, s * .80 * k))], [s * .15, s * .03], c, n=3, cap=None); stick(b, [e + V((q * s * .20, -s * .24, s * .40 * k)), e + V((q * s * .10, -s * .32, s * .88 * k))], [s * .18, s * .03], c, n=3, cap=None)
        z = s * 1.12; stick(b, [(q * s * .22, -s * .34, s * .7), (q * s * .25, -s * .42, z)], s * .10, c, n=3, cap=None); bead(b, (q * s * .25, -s * .46, z + s * .12), s * .24)
    return b.place(at, Matrix.Translation(p) @ Matrix.Rotation(ang, 4, 'Z'))


def whelk(b, p, s, d, col='#E8D2A8', mouth='#C98A6A', n=8, whorls=4, gloss=.3, stripe=None):
    """a spiral shell, s long, its point along d"""
    d = V(d).normalized(); prof = [(0, 0), (s * .20, s * .03)]; tt = [(.8, .8, .8)] * 2; z, q = s * .10, s * .36
    for i in range(whorls): h = s * .34 * .68 ** i; prof += [(q, z + h * .35), (q * .90, z + h * .75), (q * .70, z + h)]; tt += [(1.05, 1.05, 1.05), stripe or (1, 1, 1), (.70, .66, .62)]; z += h; q *= .66
    prof.append((0, z + s * .10)); tt.append((1.1, 1.05, 1)); return turn(b, prof, C(col, gloss), p, n=n, ax=d, tints=tt, lobes=lambda k: 1 + .10 * math.cos(TAU * k / n))


def scallop(b, p, s, N, up, col, n=9, gloss=.3, cup=.30):
    """a fan shell of radius s, bulging along N, its hinge opposite to up"""
    X, Y, N = axes(N, up); p = V(p); vs, tt = [p - Y * s * .92 + N * s * .06], [(.8, .76, .76)]; m = 2 * n + 1; f = []
    for k, (q, h) in enumerate(((.45, .26), (.80, .24), (1.0, .02))):
        for i in range(m): a = math.pi * (.5 + 1.22 * (i / (m - 1) - .5)); rib = i % 2; g = q * (1 + (.05 if rib and k == 2 else 0)); L = 1.9 * s; vs.append(p - Y * s * .92 + (X * math.cos(a) * -1.02 + Y * math.sin(a)) * L * g * (.92 + .08 * math.sin(a)) + N * s * (h * cup / .30 + (.05 if rib else -.02) * q)); tt.append((1.1, 1.08, 1.08) if rib else (.74, .66, .66))
    f += [(0, 1 + i, 2 + i) for i in range(m - 1)] + [(1 + k * m + i, 1 + k * m + m + i, 2 + k * m + m + i, 2 + k * m + i) for k in range(2) for i in range(m - 1)]
    b.add(vs, f, C(col, gloss), tt, N); e = 1 + 2 * m; b.add([vs[0]] + [vs[e + i] - N * s * .03 for i in range(0, m, 2)] + [p - N * s * .02], [(k + 1, k + 2, n + 2) for k in range(n)] + [(0, 1, n + 2), (n + 1, 0, n + 2)], C(col, gloss), (.85, .8, .8), -N)
    for q in (-1, 1): b.add([p - Y * s * .95 + N * s * .08, p - Y * s * .98 + X * q * s * .34 + N * s * .04, p - Y * s * .62 + X * q * s * .28 + N * s * .06], [(0, 1, 2)], C(col, gloss), (.9, .85, .85), N)
    return b


def star(b, p, N, R, col, up=(0, 0, 1), t=.42, gloss=.2, spin=0.0, bumps=True):
    """a fat starfish"""
    X, Y, N = axes(N, up); p = V(p); vs, tt = [p + N * R * t], [(1.12, 1.1, 1.05)]
    for q, h, k in ((.40, t * .72, 1.05), (1, .16, 1.0), (.98, -.02, .8)):
        for i in range(10): a = TAU * i / 10 + math.pi / 2 + spin; e = R * (q if i % 2 == 0 else q * (.62 if q < .5 else .44)); vs.append(p + (X * math.cos(a) + Y * math.sin(a)) * e + N * R * h); tt.append((k,) * 3)
    fs = [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)] + [(1 + k * 10 + i, 11 + k * 10 + i, 11 + k * 10 + (i + 1) % 10, 1 + k * 10 + (i + 1) % 10) for k in range(2) for i in range(10)] + [tuple(range(30, 20, -1))]; b.add(vs, fs, C(col, gloss), tt, None)
    f = b.f[-len(fs)]; 
    if (b.v[f[1]] - b.v[f[0]]).cross(b.v[f[2]] - b.v[f[0]]).dot(N) < 0: b.f[-len(fs):] = [q[::-1] for q in b.f[-len(fs):]]
    if bumps:
        for i in range(5): a = TAU * i / 5 + math.pi / 2 + spin; d = X * math.cos(a) + Y * math.sin(a); blob(b, p + d * R * .46 + N * R * t * .62, R * .075, C('#F8E3B8'), sub=0)
    return b


def snail(b, p, s, ang, col='#D9A05A', body='#C9B28A'):
    """a small snail going somewhere"""
    at = b.mark(); stick(b, [(0, s * .9, s * .10), (0, 0, s * .16), (0, -s * .8, s * .2), (0, -s * 1.1, s * .62)], [s * .10, s * .30, s * .26, s * .20], C(body, .3), n=6)
    turn(b, [(0, -s * .42), (s * .50, -s * .34), (s * .66, 0), (s * .50, s * .34), (0, s * .42)], C(col, .5), (0, s * .1, s * .78), n=9, ax=(1, 0, .15))
    for q in (-1, 1): stick(b, [V((q * s * .42, s * .1, s * .78)) + V((0, math.cos(a), math.sin(a))) * s * (.10 + .34 * a / 9) for a in [i * 9 / 7 for i in range(8)]], s * .075, C('#7A4A30', .4), n=3, cap=None)
    for q in (-1, 1): stick(b, [(q * s * .08, -s * 1.15, s * .7), (q * s * .22, -s * 1.3, s * 1.10)], s * .055, C(body, .3), n=3); blob(b, (q * s * .22, -s * 1.3, s * 1.14), s * .12, C(BLACK, 1), sub=0)
    return b.place(at, Matrix.Translation(p) @ Matrix.Rotation(ang, 4, 'Z'))


def rose(b, p, N, R, col, r, seg=10, turns=1.8):
    """the rose children make: a strip of clay rolled up, set in a collar of petals"""
    X, Y, N = axes(N, (.2, .1, 1)); p = V(p); a0 = r.uniform(0, TAU); mt = C(col); P = lambda a, q, h: p + (X * math.cos(a) + Y * math.sin(a)) * R * q + N * R * h
    m = 8; vs, tt = [], []; 
    for q, h, k in ((.55, -.30, .7), (1.0, .22, 1.06), (.52, .14, .62)):
        for i in range(m): e = 1.0 if i % 2 else .84; vs.append(P(a0 + TAU * i / m, q * (e if .7 < q else 1), h + (.05 if i % 2 else -.03))); tt.append((k, k * .97, k * .97))
    b.add(vs, [(k * m + i, k * m + (i + 1) % m, k * m + m + (i + 1) % m, k * m + m + i) for k in range(2) for i in range(m)], mt, tt)
    vs, tt = [], []
    for i in range(seg + 1):
        t = i / seg; a = a0 + TAU * turns * t; q = .07 + .60 * t; h = .80 - .30 * t
        for dq, dh, k in ((-.10, -.34, .66), (.03, 0, 1.22), (.11, -.46, .84)): vs.append(P(a, max(.01, q + dq), h + dh)); tt.append((k, k * (.86 + .1 * min(1, k)), k * (.84 + .12 * min(1, k))))
    b.add(vs, [(i * 3 + k, i * 3 + 3 + k, i * 3 + 4 + k, i * 3 + 1 + k) for i in range(seg) for k in range(2)], mt, tt)
    b.f[-2 * seg:] = [q[::-1] for q in b.f[-2 * seg:]]
    return b


def bud(b, p, N, R, col, r):
    """a rose not yet open"""
    N = V(N).normalized(); turn(b, [(R * .30, -R * .5), (R * .62, 0), (R * .46, R * .62), (R * .16, R * .50)], C(col), p, n=6, ax=N, r=r, jit=.08, tints=[(.7, .7, .7), (1, 1, 1), (1.15, 1.12, 1.12), (.6, .5, .5)]); turn(b, [(0, -R * .8), (R * .55, -R * .30), (R * .66, R * .10)], C('#6C8A3C'), p, n=5, ax=N, lobes=lambda s: 1)


def bee(b, p, s, ang=0.0, tilt=0.0):
    """a very fat bumblebee"""
    at = b.mark(); Y_, D = C('#F2B632'), C('#33261E')
    for prof, m in (([(0, -s), (s * .42, -s * .80), (s * .56, -s * .52)], D), ([(s * .56, -s * .52), (s * .66, -s * .18)], Y_), ([(s * .66, -s * .18), (s * .68, s * .14)], D), ([(s * .68, s * .14), (s * .56, s * .52)], Y_), ([(s * .56, s * .52), (s * .30, s * .84), (0, s * .95)], C(MILK))): turn(b, prof, m, (0, 0, s * .55), n=8, ax=(0, 1, 0))
    for q in (-1, 1): blob(b, (q * s * .55, s * .16, s * 1.18), (s * .50, s * .34, s * .07), C('#EAF2F0', .6), sub=0, rot=(0, -q * .45, q * .4)); blob(b, (q * s * .26, -s * .86, s * .66), s * .13, C(MILK, .9), sub=0)
    return b.place(at, Matrix.Translation(p) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X'))


def along(pts, t):
    """a place on a path, t from 0 to 1, and the way the path runs there"""
    k = max(0, min(.9999, t)) * (len(pts) - 1); i = int(k); return pts[i].lerp(pts[i + 1], k - i), (pts[i + 1] - pts[i]).normalized()


# ================================================================ the way up: arches
def roseArch():
    """two bowed driftwood ribs under more roses than they were built for, and one bee who has stopped counting"""
    r = random.Random(1); b = Bag('ra'); L = [V(p) for p in ((-.126, 0, 0), (-.119, 0, .075), (-.117, 0, .150), (-.106, 0, .207), (-.078, 0, .250), (-.040, 0, .276), (.004, 0, .286), (.044, 0, .286))]; Q = [V(p) for p in ((.128, 0, 0), (.120, 0, .080), (.118, 0, .158), (.105, 0, .214), (.076, 0, .254), (.038, 0, .276), (-.002, 0, .284), (-.036, 0, .296))]
    for y in (-.024, .024):
        for W, c in ((L, '#C9AE86'), (Q, '#AE8A60')) if y < 0 else ((L[:4], '#C9AE86'), (Q[:4], '#AE8A60'), ([V((.09, 0, .240)), V((.04, 0, .277)), V((-.04, 0, .277)), V((-.09, 0, .240))], '#AE8A60')): stick(b, [V((p.x, p.y + y, p.z)) + V((r.uniform(-.0025, .0025), r.uniform(-.003, .003), 0)) for p in W], [.0128, .0108, .0102, .0096, .0088, .0080, .0072, .0056][:len(W)] if W[0].z == 0 else .0085, C(c), n=6, rnd=r, jit=.10, tint=jt(r, .06), tip='#E4D2AC')
    for W, zs in ((L, (.050,)), (Q, (.050, .108, .166))):
        for z in zs: p = min(smooth(W, 6)[0], key=lambda q: abs(q.z - z)); s_ = r.uniform(-.006, .006); stick(b, [p + V((0, -.038, s_)), p + V((0, .036, -s_))], .0060, C(r.choice(DRIFT)), n=5, tip='#E4D2AC')
    stick(b, [(-.119, -.028, .085), (-.090, -.036, .098), (-.084, -.038, .112)], [.0060, .0046, .0032], C('#C9AE86'), n=5, tip='#E4D2AC')
    path = smooth(L[1:7] + Q[5:0:-1], 5)[0]; out = lambda p: V((p.x, 0, max(-.02, p.z - .150))).normalized()
    for y, m, q in ((-.015, 13, .0215), (.016, 5, .0310)):       # the green: thick on the left, thinning down the right
        for i in range(m): t = .02 + .84 * i / (m - 1); p, d = along(path, t); o = out(p); k = q * (.80 if t > .72 or t < .08 else 1) * r.uniform(.9, 1.12); blob(b, p + o * .007 + V((0, y + r.uniform(-.003, .003), 0)), (k, k * .92, k * .88), C(('#5F8438', '#6C8A3C', '#56743A')[(i * 2 + (y > 0)) % 3]), r=r, jit=.13, rot=(r.uniform(0, 3), r.uniform(0, 3), 0), tint=(.80, .86, .78))
    R_ = [(.02, -.75, .0205, ROSE), (.110, -.98, .0180, '#FFF4E0'), (.20, -.60, .0225, '#C73A52'), (.300, -1.0, .0185, '#FFF4E0'), (.390, -.45, .0235, '#EE8E9C'), (.49, -.92, .0205, '#FFF4E0'), (.575, -.50, .0245, ROSE), (.665, -.98, .0190, '#C73A52'), (.75, -.5, .0205, '#EE8E9C'), (.84, -.9, .0155, ROSE)]
    for t, y, q, c in R_: p, d = along(path, t); o = out(p); N = (V((0, y, 0)) + o * (1 - abs(y) * .55)).normalized(); rose(b, p + o * .012 + V((0, y * .030, 0)) + N * .007, N, q, c, r)
    for t, y, q, c in ((.16, .8, .019, ROSE), (.40, .8, .020, '#FFF4E0'), (.64, .8, .020, '#C73A52')): p, d = along(path, t); o = out(p); N = (V((0, y, 0)) + o * .5).normalized(); bud(b, p + o * .012 + V((0, y * .034, 0)), N, q, c, r)
    for i in range(34):
        t = (i + r.uniform(0, 1)) / 34 * .96 - .02; p, d = along(path, t); o = out(p); y = (-1, -.6, .15, -.85, .7, -.25)[i % 6]; D = (V((0, y, 0)) * .9 + o * r.uniform(.3, .9) + d * r.choice((-1, 1)) * r.uniform(.4, .9)).normalized(); leaf(b, p + o * (.012 + .012 * (1 - abs(y))) + V((0, y * .028, 0)), D, r.uniform(.027, .035), .0215, C(r.choice(('#6C8A3C', '#7E9A48', '#5F8438', '#94B058'))), jt(r, .12), up=(o + V((0, y * .8, .4))), droop=.25, under=False)
    for z, y, s_ in ((.030, -.032, 1), (.078, -.036, -1)): p = V((.121, y, z)); leaf(b, p, (.3 * s_, -.8, .5), .026, .017, C(GREENS[1]), up=(0, -.5, 1)); leaf(b, p, (-.5 * s_, -.7, .3), .023, .016, C(GREENS[0]), up=(0, -.5, 1))
    stick(b, [(.122, -.030, .0), (.113, -.036, .045), (.127, -.034, .095), (.115, -.034, .150)], .0038, C('#6B7A3C'), n=4, cap=None)
    rose(b, (.147, -.044, .0085), (.1, -.35, 1), .0175, '#EE8E9C', r); leaf(b, (.159, -.046, .004), (1, .3, .15), .022, .015, C(GREENS[1]), droop=.05)        # the one that fell
    stones(b, ((-.150, -.018, .017), (-.106, -.040, .012), (.150, .012, .016)), r)
    p, d = along(path, .575); bee(b, p + V((-.004, -.032, .036)), .0140, -.5, .55)
    return make('roseArch', [b], 2200, warp=bent(tw=.10, wob=.005, seed=11), ao=.05)


def jawArch():
    """a whale's two jawbones. Something has moved in at the top; the strings are how tall somebody was, each summer"""
    r = random.Random(2); b = Bag('ja'); bone = C('#EBDDBD'); big = []
    for s_, Z, X_, nm in ((-1, 1.0, 1.0, 'L'), (1, .965, .985, 'R')):
        pts = [(s_ * .121, 0, -.004), (s_ * .124, .001, .020), (s_ * .134, .002, .056), (s_ * .133, .003, .110), (s_ * .114, .001, .180), (s_ * .074, -.001, .242), (s_ * .020, -.003, .282), (-s_ * .012, -.004 - .006 * s_, .291)]; o = sweep('jaw' + nm, [(x * X_, y, z * Z) for x, y, z in pts], [.0330, .0290, .0205, .0190, .0195, .0172, .0130, .0095], bone, seg=16, per=5, flat=.74, dents=9, dent=.0026, dr=.020, lump=.0020, freq=26, seed=s_ + 3)
        big.append(tinted(o, lambda p: tuple(1 + (c - 1) * max(0, min(1, 1 - p.z / .07 + .6 * noise.noise(p * 30))) + .08 * noise.noise(p * 26) for c in (.78, .81, .66)), 1.35))
        for k, (x, z, q, h) in enumerate(((.106, .020, .0215, .0230), (.146, .013, .0190, .0170))): big.append(tinted(ell(f'knob{nm}{k}', (s_ * x, -.003 - .004 * k, z), (q, .0275, h), bone, sub=3, dents=3, dent=.0026, rot=(0, .35 * s_ * (1 - 2 * k), 0)), lambda p: tuple(1 + (c - 1) * max(0, min(1, 1.2 - p.z / .045)) for c in (.78, .81, .66)), .55))
    for t, z in ((-.012, .287), (.013, .285)): lash(b, (t, -.003, z), (1, 0, .12 * (-1 if t > 0 else 1)), .0165, turns=2, t=.0042, n=9)
    stick(b, [(.004, -.020, .284), (.010, -.024, .266), (.006, -.022, .250)], .0034, C(ROPE), n=4); stick(b, [(.012, -.020, .284), (.022, -.024, .270)], .0034, C(ROPE), n=4)
    T_ = V((.000, -.002, .302))       # the nest
    turn(b, [(.012, -.004), (.030, .002), (.037, .013), (.034, .019), (.026, .014), (.018, .006), (0, .004)], C('#7A5A3C'), T_, n=11, r=r, jit=.05, tints=[(.6, .6, .6), (.8, .8, .8), (1.1, 1.1, 1.05), (1.2, 1.15, 1.05), (.8, .75, .7), (.5, .45, .42), (.45, .4, .38)])
    for k, (q, z, c) in enumerate(((.0330, .004, '#A98458'), (.0375, .010, '#8A6A4A'), (.0375, .016, '#C9AE86'), (.0320, .021, '#A98458'))): stick(b, [T_ + V((q * r.uniform(.94, 1.06) * math.cos(TAU * i / 11 + k), q * r.uniform(.94, 1.06) * math.sin(TAU * i / 11 + k), z + r.uniform(-.002, .002))) for i in range(11)] + [T_ + V((q * math.cos(k), q * math.sin(k), z))], .0034, C(c), n=3, loop=True, rnd=r)
    for i in range(9): a = TAU * i / 9 + r.uniform(-.2, .2); p = T_ + V((math.cos(a) * .032, math.sin(a) * .032, .006 + .012 * (i % 2))); d = V((math.cos(a + r.choice((-1.1, 1.1))), math.sin(a + r.choice((-1.1, 1.1))), r.uniform(-.2, .5))); stick(b, [p - d * .010, p + d * .022], [.0026, .0016], C(r.choice(('#C9AE86', '#8A6A4A', '#D6C19A'))), n=3, cap=None)
    for x, y, z, a, s_ in ((-.0150, -.005, .027, -.40, 1.0), (.0135, -.009, .024, .36, .94), (.001, .011, .032, .05, 1.12)):       # three open mouths
        p = T_ + V((x, y, z)); q = .0118 * s_; f = C('#EBDCAC'); up = V((a * .5, -.42, 1)).normalized(); X, Y, _ = axes(up, (0, 1, .2)); blob(b, p - V((0, -.001, q * 1.0)), (q * .95, q * .9, q), f, sub=1, tint=(.8, .78, .74)); blob(b, p, q, f, sub=2, tint=(.86, .84, .8), top=(1.08, 1.08, 1.08)); m = p + up * q * .55
        P_ = lambda x_, y_, z_: m + (X * x_ + Y * y_ + up * z_) * q; rim = [P_(-.86, 0, .42), P_(0, -.88, 1.12), P_(.86, 0, .42), P_(0, .80, 1.45)]; low = [P_(-.66, 0, 0), P_(0, -.62, .05), P_(.66, 0, 0), P_(0, .6, .05)]; inn = [m + (v - m) * .80 for v in rim]
        b.add(low + rim + inn, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)], C('#F2A32E', .4), [(.85, .8, .75)] * 4 + [(1.1, 1.08, 1)] * 4 + [(1, .9, .8)] * 4); b.add(inn + [P_(0, 0, .1)], [(i, (i + 1) % 4, 4) for i in range(4)], C('#E2503E', .4), [(1.1, 1.05, 1)] * 4 + [(.5, .4, .4)])
        for e in (-1, 1): blob(b, p + V((e * q * .72, -q * .66, q * .10)), q * .25, C(BLACK, 1), sub=1)
        for e in (-.4, .5): stick(b, [p + V((e * q, q * .7, q * .5)), p + V((e * q * 1.6, q * 1.4, q * 1.2))], [q * .20, q * .05], f, n=3)
    for i, (z, c) in enumerate(((.066, '#D8483A'), (.081, '#E3B34A'), (.095, '#3E8E88'), (.117, '#DE5F7C'))): x = -.1355 + .002 * (z > .10); turn(b, [(.0200, -.0036), (.0232, 0), (.0200, .0036)], C(c), (x + .001, .002, z), n=9, sq=(1, .80), rot=(r.uniform(-.08, .08), r.uniform(-.1, .1), 0)); stick(b, [(x + .004, -.020, z), (x + .010, -.026, z - .006), (x + .009, -.027, z - .014)], .0026, C(c), n=3)
    barnacles(b, [((s_ * x, y, z), (s_ * n_, -1, .2)) for s_, x, y, z, n_ in ((1, .130, -.015, .056, .1), (1, .142, -.013, .066, .6), (1, .128, -.0145, .076, -.2), (-1, .110, -.029, .022, -.2))], r, .0095)
    stones(b, [(s_ * x, y, q) for s_, x, y, q in ((-1, .166, -.010, .016), (-1, .150, -.036, .014), (-1, .136, .036, .016), (1, .168, .010, .017), (1, .124, -.040, .013), (1, .124, .036, .015))], r); pinks(b, (.156, -.032, .004), .029, r, 4)
    W = bent(tw=.06, wob=.003, seed=12); return make('jawArch', [*big, b], 2150, warp=lambda p: W(V((p.x * 1.055, p.y, p.z))), ao=.05)


def paperlamp(b, g, p, R, H, col, kind=0, n=9):
    """a paper lantern hung at p. kind: 0 round, 1 tall, 2 squat like an onion"""
    p = V(p); shape = {0: lambda t: math.sin(math.pi * (.12 + .76 * t)) ** .7, 1: lambda t: .80 + .20 * math.sin(math.pi * t), 2: lambda t: math.sin(math.pi * (.10 + .74 * t ** .75)) ** .85}[kind]; prof, tt = [], []; m = 3; top = -.010; z = lambda t: top - H * (1 - t)
    stick(b, [p, p + V((0, 0, top))], .0022, C(DWOOD), n=3, cap=None)
    for i in range(m): t0, t1 = i / m, (i + 1) / m; tm = (t0 + t1) / 2; prof += [(R * shape(t0) * .92, z(t0)), (R * shape(tm) * 1.05, z(tm))]; k = .60 + .36 * math.sin(math.pi * t0); w = .76 + .32 * math.sin(math.pi * tm); tt += [(k, k * .78, k * .66), (w, w, w * .96)]
    prof.append((R * shape(1) * .92, top)); tt.append((.60, .48, .40)); turn(g, prof, glow(col, 1.3), p, n=n, tints=tt)
    q = R * shape(1); turn(b, [(q * 1.04, top - .001), (q * .90, top + .0045), (0, top + .0055)], C(DWOOD), p, n=7); q = R * shape(0); turn(b, [(0, z(0) - .0040), (q * 1.04, z(0) - .003), (q * .98, z(0) + .001)], C(DWOOD), p, n=7)
    stick(b, [p + V((0, 0, z(0) - .003)), p + V((0, 0, z(0) - .010)), p + V((.001, 0, z(0) - .021))], [.0022, .0052, .0036], C('#D8483A'), n=4)


def lanternArch():
    """two old masts leaning together to hold up the light. The one in the middle is a puffer fish and has only just realised"""
    r = random.Random(3); b, l, g = Bag('la'), Bag('lal'), Bag('lag'); H = .303
    for s_ in (-1, 1):
        P = [V(q) for q in ((s_ * .124, 0, .020), (s_ * .131, .001, .080), (s_ * .130, 0, .145), (s_ * .121, 0, .215), (s_ * .106, 0, .266), (s_ * .092, 0, H), (s_ * .060, 0, .338 if s_ < 0 else .330))]; stick(b, P, [.0125, .0114, .0106, .0096, .0088, .0080, .0056], C('#B9834E' if s_ < 0 else '#C4925C'), n=8, rnd=r, jit=.04, tip='#E3B34A'); fine = smooth(P, 8)[0]; x = lambda z: min(fine, key=lambda q: abs(q.z - z))
        for z0, z1, c in (((.058, .082, '#D8483A'), (.082, .100, MILK), (.100, .124, '#D8483A')) if s_ < 0 else ((.112, .136, '#3E8E88'), (.136, .154, MILK), (.154, .178, '#3E8E88'))): stick(b, [x(z0), x(z1)], [.0142 - .02 * z0, .0142 - .02 * z1], C(c, .2), n=8, cap=None)
        lash(b, (s_ * .0925, 0, H - .001), (-s_ * .42, 0, 1), .0086, turns=2, t=.0042, n=7); lash(b, (s_ * .124, 0, .034), (0, 0, 1), .0122, turns=2, t=.0036, n=7)
        # half a barrel each, packed with beach
        turn(b, [(.0300, 0), (.0340, .016), (.0335, .036), (.0285, .036), (.0280, .028), (0, .030)], C('#8A5A38'), (s_ * .126, 0, 0), n=11, tints=[(.7, .7, .7), (1.05, 1.05, 1.05), (1.15, 1.12, 1.1), (1, 1, 1), (.5, .5, .5), (.6, .6, .6)], cols=[(1, 1, 1), (.88, .86, .85), (1.08, 1.06, 1.04)]); turn(b, [(.0340, .0170), (.0370, .0225), (.0340, .0280)], C('#3E4E5A', .4), (s_ * .126, 0, 0), n=11)
        for i in range(5): a = TAU * i / 5 + r.uniform(-.2, .2); blob(b, (s_ * .126 + math.cos(a) * .020, math.sin(a) * .020, .034), (.0105, .0095, .0085), C(r.choice(STONES + ('#E8E0D0', '#D8C9B0'))), r=r, tint=(.85, .85, .85), top=(1.1, 1.1, 1.1))
    # the tail of the rope, made fast
    stick(b, [(-.0975, -.007, H - .008), (-.121, -.014, .235), (-.133, -.0145, .150)], .0032, C(ROPE), n=4, cap=None); stick(b, [(-.147, -.012, .146), (-.133, -.0165, .140), (-.119, -.012, .146)], [.0030, .0046, .0030], C('#3E4E5A', .4), n=5)
    for k in (0,): stick(b, [(-.133 + (.0095 - .002 * k) * math.sin(TAU * i / 8), -.0175 - .003 * k, .126 + .0165 * math.cos(TAU * i / 8)) for i in range(9)], .0032, C(ROPE), n=3, loop=True, tint=(1 - .1 * k,) * 3)
    line = lambda x: V((x, 0, H - .013 * (1 - (x / .092) ** 2))); stick(l, [line(-.092 + .184 * i / 10) for i in range(11)], .0040, C(ROPE), n=4, cap=None)
    for x, R, h, c, kd in ((-.073, .0175, .036, '#FFB054', 1), (-.039, .0170, .031, '#FF8A70', 0), (.041, .0190, .031, '#FFE08A', 2), (.075, .0165, .034, '#8FE0C4', 0)): paperlamp(l, g, line(x), R, h, c, kd)
    # the fish
    c = line(0) + V((0, 0, -.0285)); q = .0205; stick(l, [line(0), c + V((0, 0, q * .9))], .0022, C(DWOOD), n=3, cap=None); blob(g, c, (q * 1.04, q, q * .95), glow('#FFD070', 1.4), sub=2, tint=(1.0, .56, .34), top=(1, 1.02, 1.05)); og = C('#F0803C', .2)
    for e in (-1, 1):
        bead(l, c + V((e * q * .46, -q * .78, q * .28)), q * .31, look=(e * .35, -1, .1)); leaf(l, c + V((e * q * .92, 0, -q * .05)), (e, .1, .25), q * .95, q * .9, og, up=(0, -1, .2), droop=.1)
    turn(l, [(q * .10, .2 * q), (q * .24, .02 * q), (q * .10, -.10 * q), (0, .1 * q)], og, c + V((0, -q * .98, -q * .16)), n=7, ax=(0, 1, 0), tints=[(1, 1, 1), (1.1, 1.1, 1.1), (.8, .7, .7), (.4, .3, .3)]); leaf(l, c + V((0, q * .9, 0)), (0, 1, .3), q * .9, q * .9, og, up=(0, 0, 1), droop=.0)
    for d in ((-.55, -.35, .8), (.55, -.35, .8), (0, -.15, 1.1), (-.75, -.45, -.5), (.75, -.45, -.5), (0, -.5, -.95), (-.6, .6, .5), (.6, .6, .5), (0, .7, -.6)): d = V(d).normalized(); stick(l, [c + d * q * .90, c + d * q * 1.28], [q * .15, q * .02], og, n=3, cap=None)
    stones(b, ((.162, .020, .010), (-.164, -.022, .013)), r); star(b, (.128, -.0365, .018), (.05, -1, .15), .0165, '#E8863A', spin=.3, bumps=False)
    return make('lanternArch', {'body': (None, [b]), 'lights': ((0, 0, H), [l, g])}, 2200, warp=bent(wob=.0025, seed=13), ao=.04)


# ================================================================ where the cafe was: seats
def oar(b, foot, tip, col, r, R=.0054, blade=.054, w=.0145, wood='#C79A62', face=(0, -1, 0)):
    """an oar standing on its handle, the painted blade up"""
    f, t = V(foot), V(tip); d = (t - f).normalized(); m = t - d * blade; stick(b, [f, m, m + d * .012], [R * 1.05, R, R * .8], C(wood), n=6, tint=jt(r, .06), cap=None); X = d.cross(V(face)).normalized(); N = X.cross(d).normalized()
    slab(b, m - N * .0028, [(w * .34, 0), (w * .98, blade * .42), (-w * .98, blade * .42), (-w * .34, 0)], .0056, C(wood), X=X, Y=d, back=True, tint=jt(r, .05)); slab(b, m - N * .0032, [(w * .98, blade * .42), (w * 1.05, blade * .84), (w * .72, blade * 1.0), (-w * .72, blade * 1.0), (-w * 1.05, blade * .84), (-w * .98, blade * .42)], .0064, C(col, .2), X=X, Y=d, back=True)
    slab(b, m - N * .0036, [(w * 1.0, blade * .36), (w * 1.02, blade * .46), (-w * 1.02, blade * .46), (-w * 1.0, blade * .36)], .0072, C(MILK, .2), X=X, Y=d, back=True)


def swingSeat():
    """four oars and the back of a boat. The knitted octopus was here first"""
    r = random.Random(4); b, s = Bag('sw'), Bag('sws'); Z = .176
    for x, c0, c1 in ((-.083, '#D8483A', '#E3B34A'), (.083, '#3E8E88', '#D8483A')):
        k = x / abs(x); oar(b, (x * 1.06, -.056, 0), (x * .88, .018, .226), c0, r, face=(-k * .35, -1, .2)); oar(b, (x * 1.0, .056, 0), (x * 1.24, -.016, .218), c1, r, face=(k * .3, -1, 0)); lash(b, (x * 1.0, .001, Z - .003), (1, 0, 0), .0110, turns=2, t=.0050, n=8); stick(b, [(x * 1.05, -.050, .036), (x * 1.02, .050, .039)], .0046, C('#A98458'), n=5, tint=jt(r))
        stones(b, ((x * 1.06, -.062, .011), (x * 1.03, .063, .012)), r)
    drift(b, [(-.108, 0, Z + .003), (-.04, .001, Z), (.03, -.001, Z + .001), (.112, 0, Z + .005)], [.0072, .0080, .0076, .0066], r, '#B9956A', n=8, per=1)
    # the seat
    zs = .056
    for i, (y, c) in enumerate(((-.020, '#C9AE86'), (.004, '#B9956A'))): slab(s, (r.uniform(-.002, .002), y, zs), rect(.128 - .004 * i, .0235, .003, full=True), .0075, C(c), X=(1, 0, 0), Y=(0, 1, 0), tint=jt(r, .06), r=r, jit=.001, back=True)
    top = [(-.064, 0), (-.066, .028), (-.054, .043), (-.030, .053), (0, .057), (.030, .053), (.054, .043), (.066, .028), (.064, 0)][::-1]; Yb = V((0, .20, 1)).normalized(); Ob = V((0, .0165, zs + .002)); slab(s, Ob, top, .0070, C('#3F8E8C', .2), Y=Yb, back=True, base=-.0070 + .0035)      # a transom, still wearing its paint
    N = V((1, 0, 0)).cross(Yb); stick(s, [Ob + V((x, 0, 0)) + Yb * z for x, z in ((-.066, .026), (-.055, .043), (-.030, .0535), (0, .0575), (.030, .0535), (.055, .043), (.066, .026))], .0050, C(MILK, .2), n=6); patch(s, Ob + N * .0036, [(-.060, .030), (.060, .030), (.058, .036), (-.058, .036)][::1], C(MILK), Y=Yb)
    for x, y in ((0, 0), ): slab(s, Ob + N * .0030 + Yb * .046, circ(.0052, 8), .0030, C(BRASS, .5), Y=Yb)
    for e in (-1, 1):
        stick(s, [(e * .060, -.028, zs + .026), (e * .061, .000, zs + .030), (e * .060, .022, zs + .031)], [.0062, .0052, .0050], C('#C9AE86'), n=6); stick(s, [(e * .060, -.026, zs + .004), (e * .060, -.027, zs + .026)], .0046, C('#A98458'), n=5)
        for y0, z0 in ((-.027, zs + .032), (.022, zs + .034)): stick(s, [(e * .058, y0 * .22, Z - .001), (e * .060, y0, z0), (e * .0605, y0, zs + .001)], .0031, C('#E2C58E'), n=4, cap=None); blob(s, (e * .0605, y0, zs - .003), .0058, C('#E2C58E'), r=r)
        lash(s, (e * .058, 0, Z + .0005), (1, 0, 0), .0082, '#E2C58E', turns=2, t=.0033, n=7)
    pal = ('#E2607A', '#F3E3C6', '#E3B34A', '#5E9FA0', '#D8583A', '#9A86B0'); pick = lambda seed: (lambda i, j: pal[(i * 2 + j * 3 + seed + (i * j) % 2) % 6])
    pillow(s, (0, -.008, zs + .0125), (1, 0, 0), (0, 1, 0), .118, .046, .013, pick(0), 6, 3, pinch=.03)
    pillow(s, (-.036, .004, zs + .032), (1, .05, .12), (0, .35, 1), .036, .034, .017, pick(3), 3, 3); pillow(s, (.040, .005, zs + .030), (1, -.1, -.22), (0, .32, 1), .034, .031, .016, lambda i, j: '#F3E3C6' if (i + j) % 2 else '#D8483A', 3, 3)
    # the octopus, crocheted, one arm round the good cushion
    p = V((.006, -.008, zs + .034)); oc = C('#8E6FB0'); blob(s, p, (.0150, .0140, .0165), oc, sub=2, tint=(.86, .84, .9), top=(1.12, 1.1, 1.12)); turn(s, [(.0152, -.002), (.0162, .0004), (.0148, .0026)], C('#E9D2EA'), p + V((0, 0, -.006)), n=10, sq=(1, .94))
    for e in (-1, 1): bead(s, p + V((e * .0062, -.0118, .002)), .0036, white=False, look=(0, -1, .3)); blob(s, p + V((e * .0108, -.0098, -.0025)), (.0026, .0014, .0020), C('#E58F9C'), sub=0)
    for i, (dx, dy) in enumerate(((-.026, -.012), (-.017, -.022), (-.005, -.025), (.008, -.025), (.020, -.020), (.026, -.008))): q = p + V((dx * .45, dy * .45, -.012)); stick(s, [q, p + V((dx * .9, dy * .8, -.0165)), p + V((dx * 1.05, dy * 1.12, -.020 if i not in (2, 3) else -.024)), p + V((dx * 1.12, dy * 1.18 - .001, -.018 if i not in (2, 3) else -.038))], [.0052, .0044, .0036, .0022], oc, n=5)
    stick(s, [p + V((-.012, .000, -.006)), p + V((-.022, -.006, .000)), p + V((-.031, -.004, .002))], [.0050, .0042, .0026], oc, n=5)
    return make('swingSeat', {'body': (None, [b]), 'seat': ((0, 0, Z), [s])}, 2200, warp=bent(kx=.015, wob=.0025, seed=14))


def driftTable():
    """one plank the sea took years over. Tea for four, one biscuit, and somebody who was not invited"""
    r = random.Random(5); b = Bag('dt'); big = []; zt = .0650
    def F(p):
        x = p.x; w = 1 + .16 * math.sin(x * 38 + 1) + .10 * math.sin(x * 71) - .30 * max(0, (abs(x + .006) - .060) / .03) ** 2; return V((x, p.y * w + .006 * math.sin(x * 26), p.z + .0030 * math.sin(x * 30 + 2) + .010 * max(0, (x - .045) / .04) ** 2))
    big.append(tinted(shaped(block('plank', (0, 0, zt - .0160), (.180, .072, .0160), C('#D2B98F'), cuts=12, round_=.55, dents=14, dent=.0022, dr=.012, lump=.0014, freq=40), F), lambda p: tuple(c * (1 + .16 * math.sin(p.y * 520 + 6 * noise.noise(V((p.x * 14, p.y * 60, 0))))) for c in (1.0, .985, .96)), 1.3))
    for y, x0, x1, w in ((-.017, -.070, .020, .0016), (.004, -.030, .072, .0015), (.019, -.062, -.004, .0014), (-.006, -.080, -.040, .0013)): z = lambda x: zt + .0030 * math.sin(x * 30 + 2) + .010 * max(0, (x - .045) / .04) ** 2; q = [V((x0 + (x1 - x0) * i / 4, y + .006 * math.sin((x0 + (x1 - x0) * i / 4) * 26) + .002 * math.sin(i * 2.2), 0)) for i in range(5)]; b.add([V((p.x, p.y + s_ * w * (0 if i in (0, 4) else 1), z(p.x) + .0009)) for i, p in enumerate(q) for s_ in (-1, 1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(4)], C('#8A6A4A'), None, V((0, 0, 1)))
    turn(b, [(.0085, zt + .0024), (.0062, zt + .0034), (.0048, zt + .0010), (0, zt + .0006)], C('#9A7650'), (.044, .014, 0), n=8, r=r, jit=.10, tints=[(1, 1, 1), (1.1, 1.1, 1.05), (.5, .45, .42), (.36, .3, .28)])
    for s_ in (-1, 1):
        for z, q, h, c in ((.013, .030, .0135, '#8E8B84'), (.036, .024, .0125, '#A8A092')): big.append(tinted(ell(f'st{s_}{int(z * 1000)}', (s_ * .050 + r.uniform(-.003, .003), r.uniform(-.004, .004), z), (q * r.uniform(.92, 1.05), q * .88, h), C(c), sub=3, power=.86, dents=5, dent=.0022, rot=(0, r.uniform(-.06, .06), r.uniform(0, 3))), lambda p: tuple(1 + (c - 1) * max(0, 1 - p.z / .02) for c in (.78, .84, .66)), .62))
    # four seats, no two alike
    turn(b, [(.0170, 0), (.0200, .003), (.0145, .033), (.0125, .0355), (0, .0350)], C('#4F9A96', .3), (-.056, -.062, 0), n=11, rot=(.03, -.05, 0), tints=[(.8, .8, .8), (1, 1, 1), (1, 1, 1), (1.12, 1.1, 1.1), (1.05, 1.05, 1.05)]); turn(b, [(.0186, .009), (.0186, .0135)], C(MILK, .3), (-.056, -.0622, 0), n=11, rot=(.03, -.05, 0))
    turn(b, [(.0205, 0), (.0178, .010), (.0176, .030), (.0182, .0345), (.0120, .0352), (0, .0352)], C('#9A7048'), (.032, -.067, 0), n=9, r=r, jit=.05, tints=[(.7, .7, .7), (.9, .9, .9), (1, 1, 1), (.9, .9, .9), (1.5, 1.4, 1.25), (1.2, 1.1, 1.0)]); turn(b, [(.0118, .0356), (.0085, .0358)], C('#7A5638'), (.032, -.067, 0), n=9)
    turn(b, [(0, 0), (.0140, .003), (.0205, .016), (.0170, .029), (.0120, .033)], C('#E0693A', .4), (-.030, .062, 0), n=10); turn(b, [(.0205, .013), (.0212, .017), (.0200, .021)], C(MILK, .4), (-.030, .062, 0), n=10); turn(b, [(.0125, .032), (.0165, .036), (.0120, .0395), (0, .0385)], C(ROSE), (-.030, .062, 0), n=9)
    q = V((.056, .058, 0)); [stick(b, [q + V((math.cos(a) * .017, math.sin(a) * .016, 0)), q + V((math.cos(a) * .009, math.sin(a) * .009, .032))], .0040, C('#8A5A38'), n=5) for a in (.4, 2.5, 4.6)]; turn(b, [(.0170, .029), (.0185, .032), (.0165, .0365), (0, .0360)], C('#E3B34A', .2), q, n=10)
    # the pot in its jumper
    t = V((-.012, .006, zt + .0010)); bl = C('#3F78A8', .6); turn(b, [(.0105, 0), (.0165, .004), (.0205, .012), (.0195, .020), (.0120, .0275)], bl, t, n=12); stick(b, [t + V((-.016, 0, .010)), t + V((-.027, -.001, .014)), t + V((-.033, -.001, .025))], [.0068, .0048, .0040], bl, n=7, per=2); stick(b, [t + V((.018, 0, .022)), t + V((.030, 0, .023)), t + V((.031, 0, .011)), t + V((.019, 0, .007))], .0036, bl, n=5, per=2)
    for i, c in enumerate(('#D8483A', '#F3E3C6', '#D8483A', '#F3E3C6', '#D8483A')): a, c_ = i / 5, (i + 1) / 5; prof = [(.0212 * math.cos(a * 1.36), .009 + .0215 * math.sin(a * 1.45)), (.0222 * math.cos((a + c_) / 2 * 1.36), .009 + .0218 * math.sin((a + c_) / 2 * 1.45)), (.0212 * math.cos(c_ * 1.36), .009 + .0215 * math.sin(c_ * 1.45))]; turn(b, prof, C(c), t, n=12)
    turn(b, [(.0050, .0295), (0, .0312)], C('#D8483A'), t, n=6); blob(b, t + V((0, 0, .0350)), .0066, C('#E3B34A'), sub=1, r=r, jit=.10)
    for x, y, c in ((-.056, -.012, MILK), (.034, -.018, '#E3B34A'), (.020, .024, '#7FB3A8')): p = V((x, y, zt + .003)); turn(b, [(.0056, 0), (.0090, .0095), (.0076, .0092), (.0060, .0062), (0, .0062)], C(c, .5), p, n=8, tints=[(.85, .85, .85), (1.05, 1.05, 1.05), (.9, .9, .9), (.60, .34, .20), (.66, .38, .22)]); stick(b, [p + V((.008, 0, .008)), p + V((.0125, 0, .006)), p + V((.0075, 0, .002))], .0018, C(c, .5), n=4)
    p = V((.064, -.012, zt + .0066)); turn(b, [(.0085, 0), (.0135, .0030), (.0090, .0022), (0, .0020)], C('#F1ECE0', .5), p, n=11, rot=(0, -.10, 0)); turn(b, [(.0070, .0020), (.0074, .0040), (.0064, .0056), (0, .0056)], C('#D59A52'), p, n=9)
    crab(b, (.0715, .012, zt + .0070), .0088, .55, claws=(1.0, 1.5))
    return make('driftTable', [*big, b], 2200, warp=bent(tw=.12, wob=.0025, seed=15))


def barrelChair(b, p, s, ang, cols, r, wood=('#A9784A', '#9A6C42', '#B98B58'), hoop='#3E4E5A', n=14):
    """a barrel with its front sawn away and a cushion in it. s: how tall the back is; it faces -Y before turning"""
    at = b.mark(); R = s * .42; bulge = lambda z: R * (.86 + .22 * math.sin(math.pi * min(1, z / s * .92 + .06)))
    def top(a):
        d = abs((a + math.pi / 2 + math.pi) % TAU - math.pi); t = max(0, min(1, (d - .72) / .30)); u = max(0, min(1, (d - 1.75) / .65)); return s * (.44 + .20 * t * t * (3 - 2 * t) + .36 * u * u * (3 - 2 * u))
    for i in range(n):
        a0, a1 = TAU * i / n, TAU * (i + 1) / n; tn = jt(r, .10); vs, tt = [], []; h = (top(a0 + .01), top(a1 - .01)); w = r.uniform(-.012, .012) * s
        for q, dr, k in ((0, 0, .75), (.33, 0, 1), (.66, 0, 1), (1, 0, 1.08), (1, -.085, 1.12), (.0, -.10, .62)):
            for a, hh, g in ((a0, h[0], -.006), (a1, h[1], -.006)): z = (hh + w) * q if dr == 0 or q == 1 else s * .36; e = bulge(z) + (dr + g) * s; vs.append((e * math.cos(a), e * math.sin(a), z)); tt.append(tuple(c * k for c in tn))
        b.add(vs, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(5)], C(wood[i % 3]), tt)
    turn(b, [(R * .9, s * .30), (0, s * .30)], C(DWOOD), n=9, tint=(.5, .5, .5))
    for z, full in ((.12, True), (.34, True), (.56, False)):
        q = bulge(z * s)
        if full: turn(b, [(q - .001, (z - .035) * s), (q + .020 * s, z * s), (q - .001, (z + .035) * s)], C(hoop, .4), n=n)
        else: stick(b, [(q * math.cos(a), q * math.sin(a), z * s) for a in [-math.pi / 2 + 1.06 + (TAU - 2.12) * i / 10 for i in range(9)]], [.006 * s] + [.034 * s] * 7 + [.006 * s], C(hoop, .4), n=4, cap=None)
    turn(b, [(R * .80, s * .40), (R * .88, s * .46), (R * .70, s * .53), (0, s * .55)], C(cols[0]), n=10, cols=[(1, 1, 1), (1.12, 1.12, 1.12)] if len(cols) == 1 else None, r=r, jit=.03)
    if len(cols) > 1: turn(b, [(R * .06, s * .555), (0, s * .57)], C(cols[1]), n=6); pillow(b, (0, R * .50, s * .72), (1, 0, 0), (0, .20, 1), R * 1.15, s * .36, s * .15, lambda i, j: cols[1] if (i + j) % 2 else cols[2 % len(cols)], 3, 3)
    return b.place(at, Matrix.Translation(p) @ Matrix.Rotation(ang, 4, 'Z'))


def barrelSeats():
    """two armchairs that used to be herring, and a very small one that used to be a bucket"""
    r = random.Random(6); b = Bag('bs'); barrelChair(b, (-.056, .010, 0), .088, .85, ('#D8483A', '#F3E3C6', '#E3B34A'), r); barrelChair(b, (.057, .014, 0), .085, -.80, ('#3F8E8C', '#E58F86', '#F3E3C6'), r, ('#8A5E3C', '#9A6C42', '#7A5236'))
    # the table: a lobster pot under a cloth
    W, R, T_ = .056, .024, V((0, -.026, 0)); wd = C('#C4A274'); arc = lambda x, t, k=1: T_ + V((x, -R * k * math.cos(math.pi * t), .005 + R * 1.32 * k * math.sin(math.pi * t) ** .8)); at = b.mark()
    turn(b, [(.88 * R, -W / 2 + .004), (.88 * R, W / 2 - .004)], C('#3E3228'), T_ + V((0, 0, .008)), n=10, ax=(1, 0, 0), sq=(1.0, 1)); 
    for i in range(3): slab(b, T_ + V((0, -.018 + .018 * i, 0)), rect(W, .012, .001), .005, wd, X=(1, 0, 0), Y=(0, 1, 0), tint=jt(r))
    for x in (-W / 2 + .002, 0, W / 2 - .002): stick(b, [arc(x, t / 4) for t in range(5)], .0038, C('#8A6A4A'), n=4, tint=jt(r), cap=None)
    for t in (.12,): p, q = arc(-W / 2, t), arc(W / 2, t); stick(b, [p, q], .0030, wd, n=4, tint=jt(r))
    for x0 in (-.022, -.008, .006, .020): stick(b, [arc(x0, .06), arc(x0 + .012, .30)], .0019, C('#4FA39A'), n=3, cap=None); stick(b, [arc(x0 + .012, .06), arc(x0, .30)], .0019, C('#4FA39A'), n=3, cap=None)
    zc = .0400; half = .0270
    def S(u, v):
        x, y = (u - .5) * .094, (v - .5) * .094; dx, dy = max(0, abs(x) - half), max(0, abs(y) - half); d = min(.020, math.hypot(dx, dy)); k = .28; return T_ + V((math.copysign(min(abs(x), half) + dx * k, x), math.copysign(min(abs(y), half) + dy * k, y), zc - d * .95 + .0012 * math.sin(x * 160) * (d > 0)))
    slab(b, T_ + V((0, 0, zc - .008)), rect(.052, .052, .004, full=True), .007, C('#A98458'), X=(1, 0, 0), Y=(0, 1, 0)); cloth(b, S, 8, 8, lambda i, j: '#D8483A' if (i + j) % 2 else '#F6EEDC', th=.0008, sides=(1,))
    p = T_ + V((-.018, -.012, zc + .001)); turn(b, [(.0072, 0), (.0082, .003), (.0080, .011), (.0056, .014), (.0062, .0160)], C('#8FC4C8', .85), p, n=8); [stick(b, [p + V((0, 0, .012)), p + V((x, y, .030 + z))], .0015, C('#6C8A3C'), n=3) for x, y, z in ((-.006, 0, 0), (.005, -.002, .004), (.001, .004, -.002))]; [turn(b, [(0, -.002), (.0066, .0004), (.0050, .0022), (0, .0026)], C(c), p + V((x, y, .031 + z)), n=7, ax=(x * 40, y * 40 - .5, 1), lobes=lambda s_: 1) for x, y, z, c in ((-.006, 0, 0, '#E3B34A'), (.005, -.002, .004, MILK), (.001, .004, -.002, '#DE5F7C'))]
    for x, y, c in ((-.012, .016, '#6E95C0'), (.017, -.004, '#E3B34A')): q = T_ + V((x, y, zc + .0012)); turn(b, [(.0056, 0), (.0062, .010), (.0048, .0100), (0, .0080)], C(c, .5), q, n=8, tints=[(.9, .9, .9), (1.08, 1.08, 1.08), (.8, .8, .8), (.45, .28, .18)]); stick(b, [q + V((.0056, 0, .0085)), q + V((.0100, 0, .0050)), q + V((.0054, 0, .0020))], .0017, C(c, .5), n=4)
    # the small chair and who it is for
    k = V((.002, .053, 0)); at = b.mark(); barrelChair(b, (0, 0, 0), .050, 0, ('#E3B34A',), r, ('#7FA9BE', '#8FB9C8', '#7FA9BE'), '#D9E4E6', n=11); h = V((0, -.001, .0255)); whelk(b, h + V((0, .0070, .0060)), .021, (.35, .35, 1), '#F0C9A0', n=8, whorls=3, stripe=(.85, .55, .45)); blob(b, h + V((0, -.004, .0060)), (.0062, .0060, .0056), C('#E8743C', .3), sub=1)
    for e in (-1, 1): stick(b, [h + V((e * .0026, -.007, .009)), h + V((e * .0036, -.009, .0150))], .0014, C('#E8743C', .3), n=3); bead(b, h + V((e * .0036, -.0092, .0158)), .0029); stick(b, [h + V((e * .005, -.005, .004)), h + V((e * .0105, -.009, .005))], .0019, C('#E8743C', .3), n=4); blob(b, h + V((e * .0125, -.0105, .0065)), (.0036, .0034, .0044), C('#E8743C', .3), sub=1); stick(b, [h + V((e * .0035, -.008, .0015)), h + V((e * .0045, -.0145, -.0015))], .0017, C('#E8743C', .3), n=3)
    b.place(at, Matrix.Translation(k) @ Matrix.Rotation(.12, 4, 'Z'))
    return make('barrelSeats', [b], 2200, warp=bent(wob=.002, seed=16))



# ================================================================ the harbor wall
def cells(rows, key): return lambda i, j: key[rows[len(rows) - 1 - j][i]]


def flagMast():
    """every flag means something. The bloomers mean it was a good drying day"""
    r = random.Random(7); b, f = Bag('fm'), Bag('fmf'); wood = '#C08A52'
    P = [V(q) for q in ((0, 0, .010), (.003, 0, .090), (-.002, 0, .180), (.003, 0, .262), (.001, 0, .330))]; stick(b, P, [.0118, .0108, .0096, .0078, .0062], C(wood), n=8, rnd=r, jit=.04); fine = smooth(P, 8)[0]; x = lambda z: min(fine, key=lambda q: abs(q.z - z))
    for z0, z1, c in ((.050, .068, MILK), (.068, .088, '#D8483A'), (.088, .106, MILK)): stick(b, [x(z0), x(z1)], .0132 - .015 * z0, C(c, .2), n=8, cap=None)
    turn(b, [(.0062, .326), (.0125, .330), (.0125, .3345), (0, .3365)], C('#D8483A', .3), n=9); blob(b, (.001, 0, .340), .0085, C(BRASS, .6), sub=2)
    # the foot: two timbers, wedges, beach
    slab(b, (0, 0, 0), rect(.105, .026, .004, full=True), .017, C('#8A5E3C'), X=(1, .12, 0), Y=(-.12, 1, 0), tint=jt(r)); slab(b, (0, 0, .001), rect(.026, .100, .004, full=True), .022, C('#A9784A'), X=(1, .12, 0), Y=(-.12, 1, 0), tint=jt(r)); lash(b, (.001, 0, .031), (0, 0, 1), .0118, turns=3, t=.0034, n=8)
    stones(b, ((-.036, -.032, .015), (.034, -.034, .013), (.038, .030, .015), (-.034, .034, .014)), r)
    # the yard and what hangs from it
    Zy = .236; drift(b, [(-.064, -.010, Zy - .004), (0, -.011, Zy), (.064, -.010, Zy + .006)], [.0050, .0066, .0050], r, '#A9784A', n=6, per=1); lash(b, (.001, -.009, Zy), (1, 0, .07), .0072, turns=2, t=.0040, n=7)
    LL = [V((-.058, -.012, Zy - .006)), V((-.052, -.016, .150)), V((-.030, -.022, .030))]; RR = [V((.058, -.012, Zy + .002)), V((.056, -.016, .150)), V((.034, -.022, .030))]
    for W in (LL, RR): stick(b, smooth(W, 3)[0], .0024, C(ROPE), n=4, cap=None)
    for s_ in (-1, 1): stick(b, [(s_ * .032 - .010, -.022, .027), (s_ * .032 + .010, -.022, .031)], .0036, C('#3E4E5A', .4), n=5); stick(b, [(s_ * .032, -.022, .028), (s_ * .030, -.018, .012)], .0040, C('#3E4E5A', .4), n=4)
    Rd, Wt, Bl, Yl, Tl = '#D8483A', '#F6EEDC', '#3F6FA0', '#EDB93C', '#3E8E88'
    def flag(W, t, rows, key, w=.041, h=.029, seed=0, dr=0.0):
        z = lambda v: along(smooth(W, 6)[0], t)[0].z + (v - .5) * h
        ln = lambda zz: min(smooth(W, 12)[0], key=lambda q: abs(q.z - zz)); a, c = ln(z(0)), ln(z(1))
        S = lambda u, v: a.lerp(c, v) + V((u * w * .96, -.0035 * math.sin(u * 5.5 + seed + v * .8) * (.3 + u), -.0035 * u * u + .0015 * math.sin(u * 6 + seed) - dr * u)); cloth(b, S, len(rows[0]), len(rows), cells(rows, key), th=.0011)
    flag(LL, .13, ('RWR', 'WWW', 'RWR'), {'R': Bl, 'W': Yl}, seed=0); flag(LL, .32, ('YBR', 'YBR'), {'Y': Yl, 'B': Bl, 'R': Rd}, seed=1.4); flag(LL, .51, ('RWR', 'WRW', 'RWR'), {'R': Rd, 'W': Wt}, seed=2.6)
    flag(RR, .13, ('WWW', 'WRW', 'WWW'), {'W': Tl, 'R': Wt}, seed=.8); flag(RR, .32, ('RRR', 'WWW', 'RRR'), {'R': Rd, 'W': Wt}, seed=2.2); flag(RR, .69, ('BBB', 'YYY', 'BBB'), {'Y': Bl, 'B': Yl}, seed=0)
    # the bloomers
    p = along(smooth(RR, 6)[0], .50)[0] + V((.004, -.002, .013)); pk = C('#F4B8C0'); X = V((1, -.10, -.06)).normalized(); Y = V((0, 0, 1)); at = lambda q: p + X * q[0] + Y * q[1]
    for e in (-1, 1): stick(b, [at((.018 + e * .0060, -.004)), at((.018 + e * .0095, -.017)) + V((0, -.002, 0)), at((.018 + e * .0120, -.029)), at((.018 + e * .0120, -.033))], [.0088, .0094, .0066, .0092], pk, n=6, flat=.55, ups=(0, 1, 0)); 
    stick(b, [at((.004, .000)), at((.018, -.0015)), at((.032, .000))], [.0036, .0052, .0036], pk, n=5, flat=.8); stick(b, [at((-.003, .002)), at((.004, .000))], .0020, C(ROPE), n=3)
    for e in (-1, 1):
        for q in ((.018 + e * .0085, -.012), (.018 + e * .0120, -.022)): blob(b, at(q) + V((0, -.0062, 0)), (.0026, .0010, .0026), C(Rd), sub=0)
    # the big one: a fish made of what was left over
    Zt, hh, ww = .3215, .066, .112; O = V((.004, 0, Zt - hh)); S = lambda u, v: O + V((u * ww * (.97 + .03 * v), .0085 * math.sin(u * 6.2 - .4 + v * .7) * min(1, u * 2.2 + .15), v * hh * (1 - .10 * u) + .004 * math.sin(u * 5) - .006 * u * u))
    cloth(f, S, 7, 4, lambda i, j: '#E3B34A' if (i, j) == (0, 3) else '#5FA8A2' if (i, j) in ((5, 0), (6, 0)) else '#2F6F78', th=.0014)
    def on(u, v, sd, up=.0024): e = .01; X = S(u + e, v) - S(u - e, v); Y = S(u, v + e) - S(u, v - e); return S(u, v) + X.cross(Y).normalized() * sd * up
    for sd in (1, -1):
        up = [(.20, .52), (.30, .72), (.44, .80), (.58, .73), (.70, .58), (.76, .54), (.90, .80)]; dn = [(.20, .46), (.30, .26), (.44, .18), (.58, .26), (.70, .42), (.76, .46), (.90, .20)]; mid = [(.20, .49), (.30, .49), (.44, .49), (.58, .49), (.70, .50), (.76, .50), (.84, .50)]
        for A, B_, cs in ((up, mid, ('#F3E3C6', '#F3E3C6', '#EE8E9C', '#F3E3C6', '#F3E3C6', '#F3E3C6')), (mid, dn, ('#F3E3C6', '#EE8E9C', '#F3E3C6', '#E3B34A', '#F3E3C6', '#F3E3C6'))):
            for i in range(6): f.add([on(*q, sd) for q in (A[i], A[i + 1], B_[i + 1], B_[i])], [(0, 1, 2, 3)], C(cs[i]), None, V((0, -sd, 0)))
        blob(f, on(.295, .56, sd, .0030), (.0036, .0014, .0036), C(BLACK, 1), sub=1)
    for v in (.06, .94): turn(f, [(.0082, -.0030), (.0104, 0), (.0082, .0030)], C(BRASS, .5), (.001, 0, O.z + v * hh), n=7)
    return make('flagMast', {'body': (None, [b]), 'flag': ((.001, 0, Zt - hh / 2), [f])}, 2200, warp=bent(kx=-.02, wob=.002, seed=17), ao=.03)


def figurehead():
    """she faced every sea there is. Now she faces the harbor, and somebody has knitted her a scarf"""
    r = random.Random(8); b = Bag('fh'); big = []; fur = C('#8FA0A8', .25); dress = C('#2F7F86', .3); gold = C('#E0AE45', .5)
    # the block, and a piece of the ship she came with
    turn(b, [(.0530, 0), (.0535, .0100), (.0505, .0260), (.0465, .0320), (0, .0330)], C('#9A968C'), (0, .004, 0), n=8, ph=TAU / 16, sq=(.98, .86), r=r, jit=.03, tints=[(.70, .78, .58), (.90, .93, .82), (1.02, 1.02, 1), (1.12, 1.1, 1.06), (.8, .8, .8)]); slab(b, (0, -.0395, .015), rect(.034, .013, .003, full=True), .0032, C(BRASS, .5), X=(1, .05, 0), Y=(0, .12, 1))
    stick(b, [(0, .034, .028), (0, .044, .070), (0, .038, .115), (0, .024, .150)], [.0165, .0150, .0130, .0090], C('#7A4E32'), n=7, rnd=r, jit=.04, flat=.8, tip='#9A6C42')
    # the dress, chest out
    big.append(tinted(sweep('dress', [(0, .012, .030), (0, .006, .055), (0, -.004, .088), (0, -.010, .116), (0, -.004, .140)], [.0310, .0345, .0350, .0315, .0190], dress, seg=22, per=6, dents=6, dent=.002, lump=.0016), None, 1.3))
    big.append(ell('head', (0, -.011, .169), (.0365, .0335, .0325), fur, sub=4, dents=3, dent=.0014)); o = big[-1]
    # gold scrolls where she joined the bow
    for s_ in (-1, 1): stick(b, [(0, -.0335, .0365), (s_ * .016, -.0310, .0360)] + [V((s_ * (.0330 + (.0150 - .0118 * i / 9) * math.cos(-1.57 + i * .86)), -.0225 - .0010 * i, .0515 + (.0150 - .0118 * i / 9) * math.sin(-1.57 + i * .86))) for i in range(10)], [.0050, .0050] + [.0050 - .0001 * i for i in range(9)] + [.0058], gold, n=5, cap=.6)
    star(b, (0, -.0385, .042), (0, -1, .15), .0125, '#E0AE45', gloss=.5, bumps=False)
    # bodice: collar, buttons
    for i, z in enumerate((.071, .085, .099)): blob(b, (0, -.0400 - .0012 * i, z), .0040, gold, sub=1)
    # flippers, one over the other, on her heart
    for s_, z in ((-1, .098), (1, .106)): stick(b, [(s_ * .024, -.006, .128), (s_ * .039, -.018, .114), (s_ * .024, -.042, z), (-s_ * .006, -.050, z + .004), (-s_ * .013, -.048, z + .006)], [.0110, .0125, .0110, .0092, .0050], fur, n=6, flat=.72, per=2, ups=(0, 0, 1))
    # muzzle, nose, whiskers, a very serious brow
    for s_ in (-1, 1):
        blob(b, (s_ * .0105, -.0410, .1590), (.0128, .0105, .0098), C('#C9D2D2', .25), sub=2, tint=(.92, .92, .92), top=(1.06, 1.06, 1.06)); bead(b, (s_ * .0185, -.0375, .1745), .0084, white=False, look=(s_ * .25, -1, .25)); blob(b, (s_ * .0265, -.0335, .1615), (.0060, .0034, .0046), C('#E58F86'), sub=1)
        stick(b, [(s_ * .0080, -.0395, .1855), (s_ * .0165, -.0385, .1890), (s_ * .0265, -.0320, .1885)], [.0030, .0040, .0024], C('#5E6C76'), n=5)
        for k in (0, 1): stick(b, [(s_ * .015, -.0480, .1600 - .004 * k), (s_ * .031, -.0470, .1610 - .0065 * k), (s_ * .041, -.042, .1580 - .0075 * k)], [.0014, .0014, .0010], C(MILK), n=3, cap=None)
    blob(b, (0, -.0490, .1660), (.0066, .0046, .0048), C(BLACK, 1), sub=1); stick(b, [(-.0065, -.0485, .1530), (0, -.0505, .1520), (.0065, -.0485, .1530)], .0018, C('#5A4A4A'), n=3)
    # hair in carved waves, a shell for a crown
    hr = C('#B8562E', .25)
    for s_ in (-1, 1):
        stick(b, [(0, -.026, .1965), (s_ * .022, -.018, .1960), (s_ * .036, -.002, .1800), (s_ * .034, .008, .1580), (s_ * .042, .006, .1380), (s_ * .036, .000, .1200), (s_ * .042, -.006, .1080), (s_ * .036, -.012, .1000)], [.0080, .0120, .0135, .0130, .0115, .0100, .0080, .0040], hr, n=6, per=1); stick(b, [(s_ * .006, -.012, .2005), (s_ * .020, .010, .1960), (s_ * .026, .026, .1720), (s_ * .020, .030, .1500), (s_ * .026, .028, .1300)], [.0090, .0140, .0150, .0130, .0060], C('#A54B28', .25), n=6)
    blob(b, (0, .014, .176), (.024, .026, .030), hr, sub=1); scallop(b, (0, -.018, .2125), .0190, (0, -1, .15), (0, 0, 1), '#F0C766', n=7, gloss=.5); blob(b, (0, -.0290, .2010), .0050, C(MILK, .95), sub=1)
    # the scarf
    for i, (z, c) in enumerate(((.1370, '#D8483A'), (.1430, '#F6EEDC'))): turn(b, [(.0225, -.0040), (.0290, 0), (.0225, .0040)], C(c), (0, -.008, z), n=12, sq=(1.05, .98), rot=(.16, 0, 0))
    q = [V((-.013, -.033, .139)), V((-.0165, -.0405, .126)), V((-.0195, -.0435, .110)), V((-.0205, -.0440, .090))]
    for i in range(3): a, c_ = q[i], q[i + 1]; m = a.lerp(c_, .5); stick(b, [a, m], [.0070, .0074], C('#D8483A'), n=6, flat=.55, ups=(0, 1, .2), cap=None); stick(b, [m, c_], [.0074, .0072], C('#F6EEDC'), n=6, flat=.55, ups=(0, 1, .2), cap=None if i < 2 else .1)
    for k in (-1, 0, 1): stick(b, [q[3] + V((k * .0045, 0, .001)), q[3] + V((k * .0058, -.001, -.009))], [.0024, .0018], C('#D8483A'), n=3)
    # paint that has let go of the wood
    for x, y, z, N, q in ((.021, -.0310, .066, (.6, -.8, .1), .0075), (-.026, -.0265, .083, (-.8, -.6, .1), .0085), (.030, -.0110, .092, (1, -.3, .1), .0070), (.012, -.0335, .056, (.3, -1, 0), .0050), (-.031, .004, .062, (-1, 0, 0), .0085), (.034, .010, .070, (1, .2, 0), .0080)): X, Y, N_ = axes(N); slab(b, V((x, y, z)) - N_ * .0012, [(math.cos(TAU * i / 5) * q * r.uniform(.6, 1.1), math.sin(TAU * i / 5) * q * r.uniform(.7, 1.3)) for i in range(5)], .0022, C('#B98F62'), X=X, Y=Y, bev=.0006)
    barnacles(b, [((-.040, -.030, .019), (-.7, -.8, .3)), ((-.034, -.0355, .009), (-.5, -1, .2))], r, .0070); tuft(b, (.044, -.036, 0), .022, r, 4)
    return make('figurehead', [*big, b], 2200, warp=bent(ky=-.05, wob=.0015, seed=18), ao=.03)


def barometer():
    """it has said Rain since the ship went down. The needle is a herring"""
    r = random.Random(9); b, n_ = Bag('bm'), Bag('bmn'); D = V((0, -.006, .094)); R = .0470; X, Z = FX, FZ; wood = C('#7A4630', .35); O = lambda x, z, out=0.0: D + V((x, -out, z))
    # feet and post
    drift(b, [(.003, .012, .0), (.001, .012, .045), (0, .012, .130)], [.0135, .0115, .0100], r, '#B08A5E', n=8, per=1)
    for a, L in ((-.75, .050), (.75, .050), (2.4, .044), (3.9, .044)): d = V((math.sin(a), -math.cos(a), 0)); stick(b, [V((0, .012, .050)) + d * .006, V((0, .012, .004)) + d * L], [.0062, .0070], C(r.choice(DRIFT)), n=6, tint=jt(r))
    lash(b, (.001, .012, .046), (0, 0, 1), .0118, turns=3, t=.0040, n=8); stones(b, ((-.034, -.026, .013), (.036, -.022, .012), (.010, -.036, .009)), r)
    # the case: turned wood, a brass rim you could eat off
    turn(b, [(0, -.0140), (R * .72, -.0130), (R * 1.02, -.0050), (R * 1.06, .0040), (R * 1.0, .0095)], wood, D, n=20, ax=(0, -1, 0), tints=[(.7, .7, .7), (.8, .8, .8), (1, 1, 1), (1.15, 1.12, 1.1), (1, 1, 1)]); turn(b, [(R * 1.02, .0080), (R * 1.02, .0125), (R * .94, .0155), (R * .86, .0125), (R * .85, .0085)], C(BRASS, .6), D, n=20, ax=(0, -1, 0), tints=[(.8, .8, .8), (1.05, 1.05, 1.05), (1.15, 1.15, 1.15), (.95, .95, .95), (.6, .55, .5)]); turn(b, [(R * .87, .0090), (R * .80, .0092), (R * .52, .0094), (0, .0096)], C('#F4EAD2', .1), D, n=20, ax=(0, -1, 0), tints=[(1.1, 1.08, 1.04), (1.25, 1.23, 1.18), (1.3, 1.28, 1.24), (1.5, 1.45, 1.4)])
    blob(b, O(0, R * 1.12, .002), (.0100, .0085, .0085), C(BRASS, .6), sub=1); stick(b, [O(0, -R * 1.02, .002), O(0, -R * 1.18, .002)], [.0090, .0050], C(BRASS, .6), n=7)
    for i in range(11):
        a = math.radians(-125 + 25 * i); q = R * .76; k = i % 5 == 0; d = V((math.sin(a), 0, math.cos(a))); c = '#D8583A' if i > 7 else '#3F6FA0' if i < 3 else '#5A4A3C'; slab(b, D + d * q + V((0, -.0092, 0)), rect(.0036 if not k else .0050, .0068 if not k else .0095), .0014, C(c), X=V((-math.cos(a), 0, math.sin(a))) * -1, Y=d)
    # rain on the left, a cloud making up its mind, sun on the right
    def cloud(x, z, s_, c): [blob(b, O(x + dx * s_, z + dz * s_, .0100), (q * s_, .0022, q * s_), C(c), sub=1) for dx, dz, q in ((-.0062, 0, .0050), (0, .0024, .0064), (.0064, 0, .0048))]
    cloud(-.0190, -.0040, 1.05, '#6F8CA8'); [stick(b, [O(-.0190 + x, -.0115, .0104), O(-.0205 + x, -.0165 - y, .0104)], .0014, C('#3F6FA0', .4), n=3) for x, y in ((-.006, 0), (0, .003), (.006, 0))]; cloud(0, .0215, .95, '#D5DEDC')
    s_ = O(.0195, -.0060, .0100); turn(b, [(.0068, 0), (.0056, .0022), (0, .0030)], C('#F0A92E'), s_, n=10, ax=(0, -1, 0)); [slab(b, s_ + V((math.sin(a), 0, math.cos(a))) * .0100, [(-.0020, -.0016), (.0020, -.0016), (0, .0042)][::1], .0014, C('#F0A92E'), X=V((math.cos(a), 0, -math.sin(a))), Y=V((math.sin(a), 0, math.cos(a)))) for a in [TAU * i / 7 for i in range(7)]]
    for e in (-1, 1): blob(b, s_ + V((e * .0024, -.0028, .0012)), .0011, C(BLACK, 1), sub=0)
    stick(b, [s_ + V((-.0024, -.0028, -.0018)), s_ + V((0, -.0034, -.0030)), s_ + V((.0024, -.0028, -.0018))], .0008, C('#7A4630'), n=3, cap=None)
    # the herring
    pv = O(0, 0, .0165); hr = C('#6E93A8', .6); at = n_.mark(); L = .029
    vs, tt = [], []; prof = ((-.62, .0012, .0012), (-.40, .0036, .0026), (.05, .0066, .0034), (.50, .0062, .0034), (.82, .0036, .0026)); m = 6
    for t, h, w in prof:
        for i in range(m): a = TAU * i / m + .52; vs.append(V((math.cos(a) * h, -math.sin(a) * w, t * L))); tt.append((1.35, 1.30, 1.18) if math.cos(a) < -.4 else (.85, .9, .95) if math.cos(a) > .6 else (1.1, 1.1, 1.1))
    n_.add(vs + [(0, 0, L * 1.02), (0, 0, -L * .66)], [(j * m + i, j * m + m + i, j * m + m + (i + 1) % m, j * m + (i + 1) % m) for j in range(4) for i in range(m)] + [(4 * m + i, 5 * m, 4 * m + (i + 1) % m) for i in range(m)] + [(i, (i + 1) % m, 5 * m + 1) for i in range(m)], hr, tt + [(1, 1, 1)] * 2)
    f = n_.f[-1]; 
    slab(n_, (0, .0012, -L * .56), [(0, .002), (-.0085, -.0100), (-.0030, -.0080), (0, -.0060), (.0030, -.0080), (.0085, -.0100)], .0026, hr, back=True); slab(n_, (0, .0012, 0), [(.0055, -.002), (.0100, -.006), (.0055, .006)], .0024, hr, back=True); blob(n_, (.0016, -.0034, L * .74), .0017, C(MILK, .9), sub=0); blob(n_, (.0016, -.0044, L * .74), .0011, C(BLACK, 1), sub=0)
    turn(n_, [(.0052, -.0030), (.0056, .0026), (.0034, .0052), (0, .0058)], C(BRASS, .6), (0, 0, 0), n=8, ax=(0, -1, 0)); n_.place(at, Matrix.Translation(pv) @ Matrix.Rotation(-.85, 4, 'Y'))
    # a roof of its own
    ez, rz = .1465, .1745; sl = lambda s_, u, v: V((s_ * (.066 - .066 * v), .034 - .066 * u, ez + (rz - ez) * v - .003 * math.sin(math.pi * v)))
    for s_ in (-1, 1):
        for k, v in ((.0, 0), (1.0, 0)): stick(b, [sl(s_, k, 0) + V((0, 0, -.003)), sl(s_, k, 1) + V((0, 0, -.003))], .0044, C('#8A5E3C'), n=4)
        stick(b, [(s_ * .004, .010, .118), (s_ * .036, .006, ez + .009)], .0048, C('#A9784A'), n=5); b.add([sl(s_, 0, 0) - FZ * .002, sl(s_, 1, 0) - FZ * .002, sl(s_, 1, 1) - FZ * .002, sl(s_, 0, 1) - FZ * .002], [(0, 1, 2, 3)], C(DWOOD), None, V((-s_ * .4, 0, -1)))
        for i in range(3):
            for j in range(3):
                u0, u1 = (j - .5 * (i % 2)) / 3, (j + 1 - .5 * (i % 2)) / 3; u0, u1 = max(-.02, u0), min(1.02, u1 if not (i % 2 and j == 2) else 1.02); A, B_, E = sl(s_, u0, i / 3 - .03), sl(s_, u1, i / 3 - .03), sl(s_, u0, min(1.0, i / 3 + .46)); Y = (E - A).normalized(); X_ = (B_ - A).normalized() * (1 if s_ > 0 else 1); w, h = (B_ - A).length * .95, (E - A).length; N = X_.cross(Y); flip = N.z < 0; Q = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]; c = (A + B_) / 2 + Y * r.uniform(-.002, .002)
                slab(b, c + V((0, 0, .003 - .001 * i)), [(-x, y) for x, y in Q][::1] if flip else Q, .0046, C(r.choice(SLATES)), X=-X_ if flip else X_, Y=(Y + V((s_ * -.0, 0, .10))).normalized(), tint=jt(r, .10), r=r, jit=.0010)
    stick(b, [(0, .036, rz + .003), (0, 0, rz + .0015), (0, -.036, rz + .004)], .0062, C('#C4603A'), n=6)
    # somebody hung an umbrella on it, just in case
    u = V((.0600, -.012, .1130)); nv = C('#2F5F8A', .2)
    stick(b, [u + V((-.0135, 0, .0175)), u + V((-.0120, 0, .0255)), u + V((-.0050, 0, .0285)), u + V((.0005, 0, .0230)), u + V((.0005, 0, -.002))], .0032, C('#C98A3A', .4), n=5)
    turn(b, [(.0036, -.0580), (.0050, -.0460), (.0088, -.0060), (.0068, -.0015), (0, .0020)], nv, u, n=8, lobes=lambda k: 1.16 if k % 2 else .82, cols=[(1.25, 1.2, 1.15), (.72, .72, .75)], rot=(0, -.07, 0)); turn(b, [(.0078, -.0200), (.0078, -.0155)], C('#F6EEDC'), u + V((.0013, 0, 0)), n=8, rot=(0, -.07, 0)); stick(b, [u + V((.0036, 0, -.056)), u + V((.0042, 0, -.069))], [.0026, .0014], C('#C98A3A', .4), n=4)
    return make('barometer', {'body': (None, [b]), 'needle': (pv, [n_])}, 2200, warp=bent(kx=.03, wob=.0015, seed=19), ao=.03)


# ================================================================ the jetty
def fishChair():
    """from a very good drawing room, by way of a shipwreck. The worm has questions"""
    r = random.Random(10); b, u = Bag('fc'), Bag('fcu'); big = []; cv = '#4E8F8A'; cl = C(cv); shade_ = lambda p: tuple([.92 + .16 * noise.noise(p * 45)] * 3)
    big.append(tinted(block('seat', (0, .002, .014), (.064, .056, .022), cl, round_=.5, dents=4, dent=.002, tx=.98), shade_, .8)); big.append(tinted(shaped(block('back', (0, .026, .020), (.066, .020, .070), cl, round_=.75, dents=5, dent=.0022, tx=.92), lambda p: V((p.x, p.y + .18 * (p.z - .02), p.z - 1.6 * p.x * p.x))), shade_, 1.1))
    for s_ in (-1, 1): big.append(tinted(sweep(f'arm{s_}', [(s_ * .034, .030, .050), (s_ * .035, .008, .053), (s_ * .036, -.020, .050), (s_ * .036, -.027, .040), (s_ * .035, -.027, .022)], [.0110, .0115, .0115, .0105, .0092], cl, seg=14, per=5, dents=3, dent=.0018), shade_, .7)); turn(b, [(.0100, 0), (.0070, .0034), (.0030, .0024), (0, .0034)], cl, (s_ * .036, -.0330, .0465), n=9, ax=(0, -1, 0), tints=[(.9, .9, .9), (1.1, 1.1, 1.1), (.65, .65, .65), (1, 1, 1)])
    # buttons and their dimples, a cushion with the shape of somebody in it
    for x, z in ((-.016, .070), (.016, .070), (0, .056), (-.017, .044), (.017, .044)): blob(b, (x, .0150 + .18 * (z - .02) + (0 if x else -.001), z), (.0034, .0024, .0034), C('#E3B34A'), sub=1)
    pillow(b, (0, -.008, .0400), (1, 0, .02), (0, 1, -.03), .052, .048, .017, lambda i, j: '#E3B34A' if (i, j) not in ((0, 0), (2, 2)) else '#D8583A', 3, 3, pinch=.03)
    slab(b, (-.018, -.0262, .026), rect(.017, .015, .002, full=True), .0024, C('#DE7F8C'), X=(1, 0, .15), Y=(-.15, 0, 1), r=r, jit=.001); [stick(b, [(-.018 + x, -.0282, .026 + z - .003), (-.018 + x, -.0282, .026 + z + .003)], .0009, C(MILK), n=3, cap=None) for x, z in ((-.006, .0072), (.001, .0078), (.007, .0085))]
    slab(b, (.0135, .0140, .060), rect(.015, .014, .002, full=True), .0050, C('#F3E3C6'), X=(1, 0, .2), Y=(-.2, .18, 1), r=r, jit=.001) if False else None
    for x, y, z, q in ((.0375, -.012, .0635, .0052), (.0410, -.009, .0620, .0042), (.0350, -.007, .0630, .0040)): blob(b, (x, y, z), q, C('#F6F1E6'), r=r, jit=.12)       # stuffing
    for x, y in ((-.027, -.024), (-.027, .028), (.027, .028)): turn(b, [(.0040, 0), (.0068, .007), (.0055, .017)], C('#7A4A30', .3), (x, y, 0), n=7)
    turn(b, [(.0092, 0), (.0092, .0150), (.0080, .0155), (0, .0150)], C('#C9D0D0', .5), (.027, -.024, 0), n=9); turn(b, [(.0095, .004), (.0095, .0115)], C('#D8483A', .3), (.027, -.024, 0), n=9)       # the fourth leg is soup
    # rod in its tube
    tb = V((.0545, -.004, .006)); turn(b, [(.0075, 0), (.0070, .040), (.0082, .042), (.0055, .042), (.0050, .030), (0, .030)], C('#8A5E3C'), tb, n=8, rot=(.10, .10, 0), tints=[(.9, .9, .9), (1, 1, 1), (1.2, 1.2, 1.2), (1, 1, 1), (.5, .5, .5), (.4, .4, .4)]); lash(b, tb + V((.002, -.002, .026)), (.10, -.10, 1), .0074, turns=2, t=.0032, n=7); stick(b, [(.0470, -.004, .030), (.036, -.002, .034)], .0040, C('#8A5E3C'), n=4)
    rod = smooth([V(q) for q in ((.0555, -.006, .036), (.0610, -.022, .090), (.0700, -.058, .140), (.0790, -.106, .152), (.0830, -.128, .142))], 2, [.0042, .0034, .0027, .0021, .0016]); stick(b, rod[0], rod[1], C('#C98A3A', .3), n=5); stick(b, [rod[0][0].lerp(rod[0][2], .1), rod[0][0].lerp(rod[0][2], .62)], .0058, C('#D8B98A'), n=6); turn(b, [(.0072, -.0036), (.0080, 0), (.0072, .0036), (0, .0040)], C(BRASS, .6), (.0500, -.015, .062), n=8, ax=(-1, 0, 0)); e = rod[0][-1]; stick(b, [e, e + V((.001, -.003, -.040))], .0012, C(MILK), n=3, cap=None); bobber(b, e + V((.001, -.003, -.050)), .0085, '#D8483A', n=8)
    # bait
    t = V((-.044, -.046, 0)); turn(b, [(.0120, 0), (.0120, .0130), (.0108, .0135), (.0104, .0095), (0, .0100)], C('#8FB0BE', .5), t, n=10, tints=[(.85, .85, .85), (1.05, 1.05, 1.05), (1.2, 1.2, 1.2), (.6, .6, .6), (.42, .3, .24)]); turn(b, [(.0123, .0035), (.0123, .0095)], C('#E3B34A', .3), t, n=10); w_ = C('#E88C94', .4); stick(b, [t + V((.003, .001, .008)), t + V((.004, .001, .016)), t + V((.001, -.001, .024)), t + V((-.003, -.003, .029))], [.0032, .0036, .0038, .0040], w_, n=6, tint=[(1, .95, .95)] * 6 + [(.82, .75, .75)] * 6 + [(1.05, 1, 1)] * 12); blob(b, t + V((-.0035, -.0035, .0305)), .0048, w_, sub=1)
    for e_ in (-1, 1): bead(b, t + V((-.0035 + e_ * .0026, -.0072, .0322)), .0024)
    stick(b, [t + V((-.004, .004, .010)), t + V((-.009, .006, .017)), t + V((-.014, .004, .012))], [.0028, .0030, .0020], w_, n=5)
    turn(b, [(.0058, 0), (.0066, .0110), (.0052, .0108), (0, .0085)], C('#D8583A', .5), (-.0365, .004, .0640), n=8, tints=[(.9, .9, .9), (1.08, 1.08, 1.08), (.8, .8, .8), (.45, .28, .18)]); stick(b, [(-.0425, .004, .0735), (-.0475, .004, .0700), (-.0425, .004, .0665)], .0018, C('#D8583A', .5), n=4)
    # the umbrella, clamped to the back
    pv = V((-.0305, .040, .058)); tp = V((-.043, .047, .148)); d = (tp - pv).normalized(); stick(u, [pv - d * .034, tp - d * .004], .0034, C('#8A5E3C', .3), n=6); lash(b, pv, tuple(d), .0036, turns=2, t=.0034, n=7); stick(b, [pv + V((0, -.001, 0)), pv + V((.007, -.010, -.002))], .0052, C(BRASS, .4), n=5)
    m = 8; Ru = .058; X, Y, N = axes(d, (0, 1, 0)); cols = ('#D8483A', '#F6EEDC'); q3 = lambda a, q, h: tp + (X * math.cos(a) + Y * math.sin(a)) * Ru * q + N * h * Ru
    for i in range(m):
        a0, a1 = TAU * i / m + .2, TAU * (i + 1) / m + .2; am = (a0 + a1) / 2; c = C(cols[i % 2]); torn = i == 6
        vs = [q3(0, 0, .10), q3(a0, .55, -.06), q3(am, .53, -.075), q3(a1, .55, -.06), q3(a0, 1.0, -.42), q3(am, .90 if not torn else .74, -.36 if not torn else -.22), q3(a1, 1.0, -.42)]; fs = [(0, 1, 2), (0, 2, 3), (1, 4, 5, 2), (2, 5, 6, 3)]; u.add(vs, fs, c, [(1.05, 1.05, 1.05)] * 4 + [(.96, .96, .96)] * 3, N, True); u.add([v - N * .0016 for v in vs], fs, c, (.66, .60, .60), -N, True); u.key[-14:] = [(-7, k[0] % 2) + k[1:] for k in u.key[-14:-7]] + [(-8, 0) + k[1:] for k in u.key[-7:]]
        stick(u, [q3(a0, .97, -.405), q3(a0, 1.05, -.47)], .0020, C(BRASS, .5), n=3)
    turn(u, [(.0050, .0040), (.0030, .0100), (0, .0150)], C(BRASS, .5), tp, n=6, ax=tuple(d))
    return make('fishChair', {'body': (None, [*big, b]), 'brolly': (pv, [u])}, 2200, warp=bent(wob=.0015, seed=20), ao=.03)


def lobster(b, p, s, col='#D8432F'):
    """the front half of a lobster looking out of a hole at p, facing -Y"""
    p = V(p); c = C(col, .35); blob(b, p, (s * .55, s * .70, s * .50), c, sub=1, tint=(.9, .85, .85), top=(1.1, 1.1, 1.1))
    for e in (-1, 1):
        stick(b, [p + V((e * s * .4, -s * .3, 0)), p + V((e * s * 1.05, -s * .85, -s * .05)), p + V((e * s * 1.15, -s * 1.15, s * .35))], [s * .20, s * .18, s * .16], c, n=4, cap=None); k = p + V((e * s * 1.18, -s * 1.25, s * .75)); z = 1.25 if e > 0 else 1.0
        blob(b, k, (s * .36, s * .26, s * .46 * z), c, sub=1); stick(b, [k + V((-e * s * .12, 0, s * .30 * z)), k + V((-e * s * .10, -s * .02, s * .95 * z))], [s * .22, s * .04], c, n=4, cap=None); stick(b, [k + V((e * s * .20, 0, s * .22 * z)), k + V((e * s * .30, -s * .02, s * .75 * z))], [s * .17, s * .04], c, n=4, cap=None)
        bead(b, p + V((e * s * .24, -s * .62, s * .42)), s * .21); stick(b, [p + V((e * s * .12, -s * .7, s * .2)), p + V((e * s * .55, -s * 1.5, s * .9)), p + V((e * s * 1.5, -s * 1.7, s * 1.7))], [s * .075, s * .065, s * .03], c, n=3, cap=None)


def potTree():
    """midwinter, as the lobstermen do it. One of the pots was not empty"""
    r = random.Random(11); b = Bag('pt'); net = '#3F8F86'; z = 0.0; tiers = ((.0530, .050, .000, .000, .00), (.0430, .046, .004, .002, .05), (.0325, .042, -.003, -.001, -.06), (.0215, .036, .002, .001, .07)); tops = []
    for k, (R, H, x, y, tl) in enumerate(tiers):
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(tl, 4, 'Y') @ Matrix.Rotation(k * .4, 4, 'Z'); at = b.mark(); m = 8 - k; pr = lambda t: R * (1.0 - .34 * t ** 1.6); w = 10 - k
        turn(b, [(R * .90, .003), (R * .84, H * .55), (R * .60, H * .93), (0, H * .97)], C('#3A342C'), n=m, ph=.2, tints=[(.8, .8, .8), (1, 1, 1), (1.25, 1.2, 1.1), (1.2, 1.15, 1.05)])
        for t, q, c in ((.04, .0060, '#B9905E'), (.52, .0044, '#C9A470'), (.97, .0054, '#B9905E')): stick(b, [(pr(t) * math.cos(TAU * i / w) * r.uniform(.98, 1.03), pr(t) * math.sin(TAU * i / w) * r.uniform(.98, 1.03), H * t + .002) for i in range(w + 1)], q * (1 - .10 * k), C(c), n=3 if t == .52 else 4, loop=True, rnd=r)
        for i in range(m):
            a = TAU * i / m; stick(b, [(pr(t) * math.cos(a), pr(t) * math.sin(a), H * t) for t in (0, 1)], .0040 * (1 - .1 * k), C('#A97F50'), n=3, cap=None, tint=jt(r)); a1 = a + TAU / m
            for s_ in ((a, a1), (a1, a)): stick(b, [(pr(.06) * .97 * math.cos(s_[0]), pr(.06) * .97 * math.sin(s_[0]), H * .06), (pr(.92) * .97 * math.cos(s_[1]), pr(.92) * .97 * math.sin(s_[1]), H * .92)], .0022, C(net), n=3, cap=None)
        b.place(at, M); tops.append((M, R, H, pr)); z += H * .93
    # floats for baubles
    cs = ('#D8483A', '#E3B34A', '#3F6FA0', '#F6EEDC', '#DE5F7C', '#3E8E88'); n = 0
    for k, (M, R, H, pr) in enumerate(tops):
        m = (5, 4, 3, 2)[k]
        for i in range(m):
            a = -math.pi / 2 + (i - (m - 1) / 2) * (.88 if k < 2 else 1.0) + (.12 if k % 2 else -.10); q = .0112 - .0010 * k; t = .60 if (i + k) % 2 else .78
            if k == 0 and i == 2: continue
            p = M @ V((math.cos(a - k * .4) * (pr(t) + q * .80), math.sin(a - k * .4) * (pr(t) + q * .80), H * t - q * .3)); bobber(b, p, q, cs[n % 6], MILK if cs[n % 6] != '#F6EEDC' else '#D8483A', n=6); n += 1
        if k < 3: a = math.pi / 2 + k; p = M @ V((math.cos(a) * (pr(.7) + .008), math.sin(a) * (pr(.7) + .008), H * .6)); bobber(b, p, .0108, cs[(n + 3) % 6], n=6)
    # a rope for tinsel
    pts = []
    for i in range(20): t = i / 19; a = -.75 + t * TAU * 2.05; zz = .040 + t * .128; R_ = .0550 * (1 - t) + .0225 * t; pts.append((R_ * math.cos(a) + .002, R_ * math.sin(a), zz + .003 * math.sin(i * 1.7)))
    stick(b, pts, .0040, C('#E7CC94'), n=3)
    lobster(b, (0, -.0520, .0240), .0155); turn(b, [(.0165, 0), (.0215, .0034), (.0165, .0068)], C('#C9A470'), (0, -.0480, .0225), n=10, ax=(0, -1, .1))
    M = tops[3][0]; p = M @ V((0, 0, .0385)); star(b, p + V((0, -.003, .0190)), (0, -1, .35), .0265, '#F08A34', t=.36); stick(b, [p + V((0, .002, -.004)), p + V((0, .003, .016))], .0060, C(ROPE), n=5)
    for e in (-1, 1): bead(b, p + V((e * .0040, -.0125, .0235)), .0022, white=False)
    stick(b, [p + V((-.0032, -.0130, .0190)), p + V((0, -.0138, .0172)), p + V((.0032, -.0130, .0190))], .0010, C('#7A3A1A'), n=3, cap=None)
    return make('potTree', [b], 2200, warp=bent(kx=.03, wob=.002, seed=21), ao=.03)


def lampPerch():
    """the post was straight before the gull"""
    r = random.Random(12); b, g, a_ = Bag('lp'), Bag('lpg'), Bag('lpa'); iron = C('#3E4E5A', .4); br = C('#CF8F3C', .6)
    P = [V(q) for q in ((-.014, 0, 0), (-.010, 0, .050), (-.002, 0, .098), (.012, 0, .142), (.020, 0, .162))]; stick(b, P, [.0150, .0134, .0122, .0112, .0106], C('#B08A5E'), n=8, rnd=r, jit=.05, cap=None); fine = smooth(P, 8)[0]; x = lambda z: min(fine, key=lambda q: abs(q.z - z))
    for z0, z1, c in ((.024, .038, '#D8483A'), (.038, .050, MILK), (.050, .064, '#D8483A')): stick(b, [x(z0), x(z1)], .0158 - .02 * z0, C(c, .2), n=8, cap=None)
    stones(b, ((-.040, -.012, .017), (-.020, -.034, .015), (.018, -.028, .014), (.022, .018, .017), (-.026, .028, .015)), r); tuft(b, (.030, -.012, 0), .026, r, 5); stick(b, [(.040, .006, 0), (.004, .002, .070)], [.0070, .0056], C('#8A5E3C'), n=6)       # a prop, too late
    # the arm and a lamp off a much bigger boat
    h = V((-.052, -.004, .164)); stick(b, [x(.122) + V((-.004, 0, 0)), (-.018, -.002, .160), (-.036, -.004, .178), (-.050, -.004, .176), (-.0525, -.004, .166)], [.0050, .0054, .0052, .0046, .0036], iron, n=6, per=2); stick(b, [x(.149) + V((-.004, 0, 0)), (-.022, -.002, .166)], .0040, iron, n=5); lash(b, x(.132), (.28, 0, 1), .0116, turns=3, t=.0034, n=8)
    stick(b, [h + V((.0070 * math.cos(t), 0, -.004 + .0070 * math.sin(t))) for t in [TAU * i / 8 for i in range(9)]], .0024, br, n=4, loop=True)
    L = h + V((0, 0, -.078)); q = .0235       # the lamp stands on L
    turn(b, [(q * 1.02, .052), (q * 1.12, .0545), (q * .86, .061), (q * .52, .064), (q * .56, .068), (q * .30, .0725), (0, .0735)], br, L, n=12, tints=[(.75, .75, .75), (1.05, 1.05, 1.05), (1, 1, 1), (.7, .7, .7), (1.1, 1.1, 1.1), (1, 1, 1), (1.1, 1.1, 1.1)]); turn(b, [(0, .0), (q * .85, .001), (q * 1.12, .005), (q * 1.08, .011), (q * .9, .013)], br, L, n=12, tints=[(.7, .7, .7), (.8, .8, .8), (1.05, 1.05, 1.05), (1.1, 1.1, 1.1), (.7, .7, .7)])
    prof, tt = [], []
    for i in range(5): z0 = .0125 + .0082 * i; k = .72 + .28 * math.sin(math.pi * (i + .5) / 5); prof += [(q * .84, z0), (q * .98, z0 + .0042)]; tt += [(k, k * .70, k * .40), (min(1.1, k * 1.12), k * 1.05, k * .88)]
    prof.append((q * .84, .0535)); tt.append((.8, .55, .32)); turn(g, prof, glow('#FFDF98', 2), L, n=12, tints=tt)
    for i in range(4): a = TAU * i / 4 + .55; stick(b, [L + V((math.cos(a) * q * 1.08, math.sin(a) * q * 1.08, .008)), L + V((math.cos(a) * q * 1.12, math.sin(a) * q * 1.12, .032)), L + V((math.cos(a) * q * 1.08, math.sin(a) * q * 1.08, .056))], .0026, br, n=4, cap=None)
    turn(b, [(q * 1.10, .0300), (q * 1.17, .0325), (q * 1.10, .0350)], br, L, n=12)
    # the perch, and the reason for the lean
    F = V((.0285, -.002, .1675)); slab(b, F + V((.002, 0, -.0060)), rect(.064, .028, .004, full=True), .0060, C('#C9AE86'), X=(1, 0, -.14), Y=(0, 1, 0), tint=jt(r), r=r, jit=.001, back=True)
    w = C('#FBF6EA'); c = F + V((.002, .005, .0325)); s_ = .0320; ob = ell('gullb', c, (s_ * 1.0, s_ * 1.10, s_ * .92), w, sub=3, dents=2, dent=.0012, rot=(-.22, 0, 0)); hd = c + V((0, -.0215, .0305)); oh = ell('gullh', hd, (.0172, .0170, .0160), w, sub=3, dents=0)
    for e in (-1, 1):
        at = a_.mark()       # a folded wing: a fat leaf of clay laid on the body, two layers of feathers
        for k, (L_, h_, out, c_) in enumerate(((1.0, 1.0, .0, '#8FA3B2'), (.66, .74, .0032, '#A9BAC5'))):
            pts = [(.026, .002), (.018, .012), (.002, .0145), (-.018, .010), (-.040, -.001), (-.022, -.009), (.002, -.0125), (.020, -.008)]; vs = [V((out + .0052, .001, .002))]
            for q, o_ in ((.62, .0036), (1, -.0030)): vs += [V((out + o_ - 6.5 * (y * q * h_) ** 2 - 4.5 * (x * q * L_) ** 2 * (1 if x > 0 else .35), -x * q * L_ + .004 * k, y * q * h_)) for x, y in pts]
            a_.add([V((v.x * e, v.y, v.z)) for v in vs], [(0, 1 + i, 1 + (i + 1) % 8) for i in range(8)] + [(1 + i, 9 + i, 9 + (i + 1) % 8, 1 + (i + 1) % 8) for i in range(8)], C(c_), [(1.08, 1.08, 1.08)] + [(1, 1, 1)] * 8 + [(.80, .82, .86)] * 8, V((e, 0, 0)))
        a_.place(at, Matrix.Translation(c + V((e * s_ * .955, .008, .003))) @ Matrix.Rotation(-.16, 4, 'X') @ Matrix.Rotation(e * .10, 4, 'Z'))
        stick(a_, [c + V((e * .010, .030, .000)), c + V((e * .007, .056, .003 - .002 * e))], [.0070, .0030], C('#3A3F48'), n=5, flat=.5); stick(a_, [F + V((e * .009, 0, .008)), F + V((e * .010, -.002, .0008))], .0032, C('#E8963C', .3), n=4, cap=None)
        for k in (-1, 0, 1): stick(a_, [F + V((e * .010, -.002, .0014)), F + V((e * .010 + k * .0052, -.0125, .0012 - .14 * e * .009))], [.0028, .0024], C('#E8963C', .3), n=3)
        ey = hd + V((e * .0095, -.0128, .0028)); bead(a_, ey, .0042, white=False, look=(e * .5, -1, .1)); stick(a_, [ey + V((-e * .0050, -.0022, .0040)), ey + V((0, -.0024, .0042)), ey + V((e * .0052, .0016, .0018))], [.0022, .0028, .0020], C('#C3BFB2'), n=4)       # unimpressed
    turn(a_, [(.0072, 0), (.0060, .0100), (.0048, .0170), (0, .0220)], C('#F0A52E', .35), hd + V((0, -.0130, -.0035)), n=6, ax=(0, -1, -.32), sq=(.8, 1)); blob(a_, hd + V((0, -.0295, -.0120)), (.0026, .0026, .0022), C('#D8483A', .4), sub=0)
    # the tail of somebody's breakfast
    t0 = hd + V((.0010, -.0240, -.0095)); stick(a_, [t0 + V((-.010, 0, .001)), t0 + V((.007, 0, 0)), t0 + V((.014, -.001, -.003))], [.0040, .0042, .0020], C('#6E93A8', .6), n=5, flat=.6); slab(a_, t0 + V((.0125, .001, -.0025)), [(0, 0), (.0085, .0068), (.0065, 0), (.0085, -.0068)][::-1], .0026, C('#6E93A8', .6), X=(1, 0, -.2), Y=(.2, 0, 1), back=True)
    turned = Matrix.Translation(F) @ Matrix.Rotation(.62, 4, 'Z') @ Matrix.Translation(-F); [o.data.transform(turned) for o in (ob, oh)]; a_.place((0, 0), turned)       # he looks past you, not at you
    return make('lampPerch', {'body': (None, [b, g]), 'gull': (F, [ob, oh, a_])}, 2200, warp=bent(wob=.0015, seed=22), ao=.03)


# ================================================================ by the library
def turtle(b, p, s, ang=0.0, cols=('#8E9C94', '#A7B3A6', '#7C8B86'), big=None, look=.0):
    """a stone turtle, s from the middle to the edge of the shell, facing -Y before turning. big: a list that gets the shell as a kit form"""
    at = b.mark(); st = C(cols[0]); H = s * .60; full = big is not None
    if not full: blob(b, (0, 0, s * .22), (s * .95, s * 1.04, H * .80), st, sub=2, tint=(.85, .85, .85), top=(1.1, 1.1, 1.1))
    else:
        big.append(tinted(ell('shell', (0, 0, s * .20), (s * .95, s * 1.04, H * .80), st, sub=4, dents=5, dent=.002), lambda q: tuple(1 + (c - 1) * max(0, min(1, 1 - q.z / .03 + .7 * noise.noise(q * 34))) for c in (.76, .88, .62)))); stick(b, [(math.cos(TAU * i / 13) * s * .97, math.sin(TAU * i / 13) * s * 1.06, s * .20) for i in range(14)], s * .12, C(cols[2]), n=4, loop=True)
    for i, (a, e, q) in enumerate([(0, 1.57, .36)] + [(TAU * k / 6 + .52, .78, .33) for k in range(6)]):
        d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); c = V((d.x * s * .95, d.y * s * 1.04, s * .20 + d.z * H * .80)); N = V((d.x / .95, d.y / 1.04, d.z / .5)); prof = [(s * q * 1.04, -s * .03), (s * q * .86, s * .075), (0, s * .10)]; turn(b, prof if full else prof[::2], C(cols[1 + i % 2]), c, n=6, ax=N, tints=([(.66, .68, .66), (1, 1, 1), (1.12, 1.12, 1.1)])[::1 if full else 2], ph=a)
    h = V((0, -s * 1.40, s * (.66 + look))); stick(b, [(0, -s * .80, s * .24), (0, -s * 1.12, s * .38), h + V((0, s * .10, -s * .08))], [s * .24, s * .20, s * .22], st, n=6, cap=None); blob(b, h, (s * .34, s * .35, s * .30), C(cols[1]), sub=2, tint=(.88, .88, .88), top=(1.08, 1.08, 1.08))
    for e in (-1, 1):
        bead(b, h + V((e * s * .235, -s * .21, s * .07)), s * .095, white=False, look=(e * .6, -1, .5)); stick(b, [h + V((e * s * .22, -s * .28, -s * .045)), h + V((e * s * .10, -s * .34, -s * .11)), h + V((0, -s * .35, -s * .12))], s * .026, C('#3F4744'), n=3, cap=None)
        blob(b, (e * s * .88, -s * .66, s * .13), (s * .38, s * .25, s * .15), st, sub=1, rot=(0, 0, e * -.7), tint=(.85, .86, .82), top=(1.1, 1.1, 1.08)); blob(b, (e * s * .80, s * .76, s * .11), (s * .28, s * .21, s * .13), st, sub=1 if full else 0, rot=(0, 0, e * .7), tint=(.85, .86, .82), top=(1.1, 1.1, 1.08))
    return b.place(at, Matrix.Translation(p) @ Matrix.Rotation(ang, 4, 'Z'))


def armillary():
    """the turtle has carried the sky for years and is quite happy. Her daughter is practising"""
    r = random.Random(23); b, r1, r2 = Bag('ar'), Bag('ar1'), Bag('ar2'); big = []; cu = C(COPPER, .6); Z = V((0, 0, .121)); green = paint(COPPER, '#6FB3A2')
    turtle(b, (0, .012, 0), .0520, big=big); blob(b, (-.026, .038, .038), (.016, .014, .007), C(MOSS), r=r, rot=(-.4, -.4, 0), top=(1.2, 1.2, 1.1)); blob(b, (.034, .030, .030), (.011, .012, .006), C('#93A556'), r=r, rot=(-.3, .7, 0), top=(1.2, 1.2, 1.1)); pinks(b, (-.032, .034, .039), .020, r, 2)
    # the stand and the ring that stays still
    turn(b, [(.0190, .040), (.0180, .0465), (.0085, .0500), (.0075, .0560), (.0120, .0600), (.0070, .0650), (0, .0655)], cu, (0, 0, 0), n=10, tints=[(.7, .7, .7), (1, 1, 1), green, (1, 1, 1), (1.15, 1.12, 1.1), (1, 1, 1), (1, 1, 1)])
    Rh = .0600
    for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6): stick(b, [Z + V((math.cos(a) * math.cos(t), math.sin(a) * math.cos(t), math.sin(t))) * Rh for t in [-1.50 + 1.50 * i / 5 for i in range(6)]], [.0042, .0040, .0038, .0036, .0038, .0044], cu, n=4, cap=None)
    n = 22; pat = [green if noise.noise(V((math.cos(TAU * i / n) * 2.3, math.sin(TAU * i / n) * 2.3, 1.7))) > .08 else (1, 1, 1) for i in range(n)]; turn(b, [(.0578, -.0032), (.0650, -.0032), (.0650, .0032), (.0578, .0032), (.0578, -.0032)], cu, Z, n=n, cols=pat, tints=[(.75, .75, .75), (.85, .85, .85), (1.08, 1.06, 1.05), (1.12, 1.1, 1.08), (.7, .7, .7)])
    for i in range(8): a = TAU * i / 8 + .2; blob(b, Z + V((math.cos(a) * .0614, math.sin(a) * .0614, .0036)), .0026, C(('#F6F1E6', '#2F8FA0')[i % 2], .7), sub=0)
    # the glazed ball: sea and a few islands
    prof, m = [], 6
    for i in range(m + 1): t = math.pi * i / m; prof.append((.0215 * math.sin(t) if 0 < i < m else 0, -.0215 * math.cos(t)))
    n = 12; at = b.mark(); turn(b, prof, C('#2F7FA8', .85), Z, n=n)
    for i in range(at[0], len(b.v)): k = noise.noise((b.v[i] - Z) * 62 + V((3.1, .4, 7.7))); b.t[i] = paint('#2F7FA8', '#E7D9A6') if k > .22 else paint('#2F7FA8', '#6FAF7A') if k > .06 else (1.15, 1.15, 1.1) if k > -.12 else (.8, .85, .95)
    # two rings that turn
    stick(r1, [Z + V((math.cos(t), 0, math.sin(t))) * .0530 for t in [TAU * i / 20 for i in range(21)]], .0042, cu, n=4, loop=True); stick(r1, [Z - FZ * .052, Z + FZ * .064], .0026, C(BRASS, .6), n=5, cap=None); blob(r1, Z + FZ * .0550, .0052, C(BRASS, .6), sub=1); star(r1, Z + FZ * .0690, (0, -1, .2), .0120, '#E0AE45', gloss=.6, bumps=False)
    for t in (.0, math.pi): turn(r1, [(.0052, -.0040), (.0060, 0), (.0052, .0040)], C(BRASS, .6), Z + V((math.cos(t), 0, math.sin(t))) * .0530, n=7)
    X = V((1, 0, 0)); Y = V((0, math.cos(.55), math.sin(.55))); q = lambda t, R: Z + (X * math.cos(t) + Y * math.sin(t)) * R; stick(r2, [q(TAU * i / 18, .0395) for i in range(19)], .0046, C(BRASS, .6), n=4, loop=True, flat=.6, ups=X.cross(Y)); blob(r2, q(-1.25, .0400), .0078, C('#F3EEE0', .7), sub=2, tint=(.9, .9, .92), top=(1.05, 1.05, 1.05)); blob(r2, q(1.75, .0400), .0060, C('#E2603A', .7), sub=1)
    turtle(b, (.064, -.056, 0), .0165, ang=-1.05, look=.22, cols=('#A3AFA4', '#8E9C94', '#7C8B86')); k = V((.064, -.056, .0245)); stick(b, [k + V((math.cos(t) * .8, math.cos(t) * .5, math.sin(t))) * .0115 for t in [TAU * i / 10 for i in range(11)]], .0024, cu, n=4, loop=True); blob(b, k, .0056, C('#E3B34A', .8), sub=1)
    stones(b, ((-.066, -.034, .011), (-.060, .050, .013)), r)
    return make('armillary', {'body': (None, [*big, b]), 'ring1': (Z, [r1]), 'ring2': (Z, [r2])}, 2200, ao=.03)


def urchin(b, p, R, N, r, cols=('#9A7FB6', '#EADCEB'), n=12, flat=.72):
    """a sea urchin's shell: stripes of bobbles, a hole at the top"""
    turn(b, [(R * .35, -R * flat), (R * .86, -R * flat * .55), (R, 0), (R * .80, R * flat * .62), (R * .34, R * flat * .95), (R * .18, R * flat * .85), (0, R * flat * .72)], C(cols[0], .3), p, n=n, ax=N, cols=[(1, 1, 1), paint(cols[0], cols[1])], lobes=lambda k: 1.05 if k % 2 else .97, tints=[(.8, .8, .8), (.95, .95, .95), (1, 1, 1), (1.05, 1.05, 1.05), (.95, .95, .95), (.4, .4, .4), (.3, .3, .3)])


def limpet(b, p, R, N, col='#D9B27A', n=10, h=.75):
    turn(b, [(R, 0), (R * .55, R * h * .62), (0, R * h)], C(col, .2), p, n=n, ax=N, cols=[(1.08, 1.05, 1), (.66, .60, .56)], lobes=lambda k: 1.06 if k % 2 == 0 else .96, tints=[(1, 1, 1), (.98, .98, .98), (1.15, 1.1, 1.05)])


def shellCairn():
    """three children, one afternoon, no arguments until the top. The three pebbles in front are portraits"""
    r = random.Random(24); b = Bag('sc'); big = []
    for i, (x, y, q, c) in enumerate(((-.034, -.014, .0215, '#8E8B84'), (.004, -.032, .0220, '#B8AE9C'), (.036, -.008, .0225, '#7C848C'), (.020, .030, .0215, '#A29B8E'), (-.022, .028, .0220, '#6E7680'))): big.append(tinted(ell(f'bs{i}', (x, y, .0135), (q * 1.05, q * .92, .0145), C(c), sub=3, dents=3, dent=.002, rot=(0, r.uniform(-.1, .1), r.uniform(0, 3))), lambda p: tuple(1 + (c - 1) * max(0, 1 - p.z / .016) for c in (.76, .84, .64)), .55))
    slab(b, (.001, .000, .0240), [(math.cos(TAU * i / 9) * .0350 * r.uniform(.92, 1.06), math.sin(TAU * i / 9) * .0320 * r.uniform(.92, 1.06)) for i in range(9)], .0080, C('#7F93A6'), X=(1, .1, .05), Y=(-.1, 1, .02), back=True)
    big.append(tinted(ell('p1', (-.002, .001, .0420), (.0290, .0260, .0125), C('#D8C3A0', .1), sub=3, dents=2, dent=.0014, rot=(.03, -.05, .3)), lambda p: paint('#D8C3A0', '#F4EEE0') if abs(p.z - .0425 - .16 * p.x + .05 * p.y) < .0032 else (.95, .95, .95), .8))
    scallop(b, (.003, -.001, .0530), .0200, (.04, -.10, 1), (.15, -1, 0), '#E8836E', n=8, cup=.42)
    urchin(b, (.000, .001, .0745), .0200, (-.08, .02, 1), r); slab(b, (-.001, .001, .0850), [(math.cos(TAU * i / 7) * .0200 * r.uniform(.8, 1.1), math.sin(TAU * i / 7) * .0180 * r.uniform(.85, 1.1)) for i in range(7)], .0055, C('#7F8C93'), X=(1, 0, -.06), Y=(0, 1, .05), back=True)
    limpet(b, (.002, .000, .0905), .0175, (.05, 0, 1), '#E2C48E', h=.70); blob(b, (.0025, .000, .1075), (.0125, .0115, .0070), C('#5E9FA0', .6), sub=2, tint=(.85, .85, .85), top=(1.12, 1.12, 1.12), rot=(.05, .1, 0))
    whelk(b, (.0030, -.0005, .1120), .0330, (.16, -.05, 1), '#F1DDB6', n=8, whorls=4, stripe=(.90, .66, .50))
    # what they could not fit, all round the bottom
    scallop(b, (-.0500, -.0300, .0150), .0125, (-.55, -1, .62), (-.15, .3, 1), '#F6DFC6', n=7); whelk(b, (.046, -.030, .0085), .0260, (.75, .45, .12), '#C98A5E', n=7, whorls=3, stripe=(1.15, 1.1, .95)); blob(b, (.064, .012, .0065), (.0170, .0085, .0070), C('#2F3F5A', .7), sub=1, rot=(.2, .1, .8), top=(1.5, 1.5, 1.4)); star(b, (-.0290, -.0170, .0330), (-.6, -.75, 1), .0165, '#E8863A', up=(0, .3, 1)); limpet(b, (.0300, -.0270, .0205), .0095, (.5, -.8, .6), '#B8C0B0', n=8)
    # the children
    for x, y, q, c, h_ in ((-.026, -.066, .0150, '#7FB3C8', '#7A4A30'), (.001, -.070, .0128, '#F2C14E', '#C8542E'), (.0245, -.067, .0102, '#E58F9C', '#3A2E28')):
        o = V((x, y, q * .92)); blob(b, o, (q * .94, q * .62, q), C(c, .3), sub=2, tint=(.88, .88, .88), top=(1.08, 1.08, 1.08))
        turn(b, [(q * .74, q * .50), (q * .60, q * .80), (0, q * 1.06)], C(h_), o, n=8, sq=(1.04, .72), r=r, jit=.06, rot=(-.12, 0, 0))
        for e in (-1, 1): blob(b, o + V((e * q * .33, -q * .56, q * .12)), (q * .13, q * .08, q * .16), C(BLACK, 1), sub=1)
        stick(b, [o + V((-q * .34, -q * .55, -q * .20)), o + V((0, -q * .62, -q * .40)), o + V((q * .34, -q * .55, -q * .20))], q * .075, C('#7A2E2A'), n=3, cap=None)
    # spade, and a gull's feather for a flag
    sp = V((.066, -.040, 0)); d = V((.10, .18, 1)).normalized(); stick(b, [sp + d * .012, sp + d * .056], .0032, C('#C79A62'), n=5, cap=None); stick(b, [sp + d * .057 + V((-.008, 0, 0)), sp + d * .058, sp + d * .057 + V((.008, 0, 0))], .0036, C('#D8483A', .3), n=5); X, Y, N = axes((-.1, -1, .2), d); slab(b, sp + d * .010 - N * .0016, [(-.0085, .010), (-.0095, -.004), (-.005, -.012), (0, -.015), (.005, -.012), (.0095, -.004), (.0085, .010)], .0032, C('#D8483A', .3), X=X, Y=Y, back=True)
    f = V((-.0150, .004, .0900)); g = V((-.034, .006, .1240)); stick(b, [f, f.lerp(g, .5) + V((.002, 0, .002)), g], [.0018, .0014, .0008], C('#C9C2B4'), n=3, cap=None)
    for sd in (-1, 1): D = (g - f).normalized(); W = V((D.z, 0, -D.x)); b.add([f.lerp(g, .22), f.lerp(g, .36) + W * .0065, f.lerp(g, .74) + W * .0060, g + D * .004, f.lerp(g, .72) - W * .0050, f.lerp(g, .34) - W * .0052, f.lerp(g, .55) + V((0, sd * .0016, 0))], [(i, (i + 1) % 6, 6) for i in range(6)], C('#F8F4EA'), [(1, 1, 1)] * 2 + [(.55, .58, .64)] * 2 + [(1, 1, 1)] * 3, V((0, sd, 0)))
    return make('shellCairn', [*big, b], 2200, warp=bent(kx=.05, wob=.0025, seed=24), ao=.03)


def bigLens():
    """from the lighthouse. The crab comes every day to feel important"""
    r = random.Random(25); b, l, g = Bag('bl'), Bag('bll'), Bag('blg'); br = C(BRASS, .6); C0 = V((0, .006, .116)); N = V((0, -.70, .71)).normalized(); X = V((1, 0, 0)); Y = N.cross(X).normalized(); R = .0530; wd = '#A9784A'
    # the cradle: two sleds, two cheeks, a rest for the handle
    for e in (-1, 1):
        stick(b, [(e * .0600, -.074, .012), (e * .0610, -.066, .0065), (e * .0610, .050, .0065), (e * .0600, .060, .012)], [.0070, .0082, .0082, .0066], C('#8A5E3C'), n=6, tint=jt(r), tip='#C79A62')
        out = [(-.026, 0), (.024, 0), (.013, .050), (.0125, .092), (.0145, .110), (.0040, .1165), (.0010, .108), (-.0045, .108), (-.0080, .1160), (-.0160, .110), (-.0140, .080), (-.0175, .040)]; slab(b, (e * .0655 + (.0045 if e < 0 else -.0045), .006, .010), out if e > 0 else [(-x, z) for x, z in out][::-1], .0090, C(wd), X=(0, e, 0), Y=(0, 0, 1), back=True, tint=jt(r, .06), r=r, jit=.0008)
        stick(b, [(e * .060, .044, .010), (e * .0640, .016, .056)], .0056, C('#C79A62'), n=5); turn(b, [(.0135, 0), (.0150, .003), (.0100, .0060), (0, .0070)], br, C0 + V((e * .0700, 0, 0)), n=9, ax=(e, 0, 0))
    for y, c in ((.040, '#B98B58'), (.012, '#C9AE86'), (-.016, '#B98B58')): slab(b, (r.uniform(-.002, .002), y, .0115), rect(.132, .0250, .003, full=True), .0070, C(c), X=(1, r.uniform(-.02, .02), 0), Y=(0, 1, 0), tint=jt(r, .06), r=r, jit=.001)
    stick(b, [(-.062, -.062, .012), (.062, -.062, .012)], .0070, C('#C79A62'), n=6); f = V((0, -.0640, .014)); [stick(b, [f + V((e * .003, 0, 0)), f + V((e * .010, -.001, .012)), f + V((e * .0125, -.002, .024))], [.0052, .0050, .0040], C('#8A5E3C'), n=5) for e in (-1, 1)]
    # the rim, its lugs and the handle
    P = lambda x, y, z=0.0: C0 + X * x + Y * y + N * z
    turn(l, [(R * .93, -.0070), (R * 1.09, -.0080), (R * 1.16, 0), (R * 1.09, .0080), (R * .97, .0095), (R * .91, .0040), (R * .93, -.0070)], br, C0, n=26, ax=tuple(N), tints=[(.7, .7, .7), (.9, .9, .9), (1, 1, 1), (1.12, 1.12, 1.1), (1.15, 1.15, 1.12), (.75, .72, .68), (.7, .7, .7)])
    for e in (-1, 1): stick(l, [P(e * R * 1.10, 0), P(e * R * 1.38, 0)], .0060, br, n=7, cap=None)
    for i in range(8): a = TAU * (i + .5) / 8; blob(l, P(math.cos(a) * R * 1.03, math.sin(a) * R * 1.03, .0092), .0028, C('#F0CC78', .7), sub=0)
    D = -Y; h0 = C0 + D * R * 1.10; X2, Y2, _ = axes(D, (1, 0, 0)); turn(l, [(.0110, 0), (.0118, .0035), (.0090, .0075), (.0080, .0130)], br, h0, n=9, ax=tuple(D)); turn(l, [(.0080, .0120), (.0112, .0200), (.0105, .0330), (.0085, .0420), (.0118, .0500), (.0100, .0560), (0, .0590)], C('#7A3F2A', .4), h0, n=9, ax=tuple(D), tints=[(.8, .8, .8), (1.05, 1.05, 1.05), (1, 1, 1), (.85, .85, .85), (1.1, 1.1, 1.1), (1, 1, 1), (1, 1, 1)])
    # what you see through it: a picture that faces only the front, so from behind there is just a small crab
    m = 20; vs = [P(0, 0, -.0040)]; tt = [(1.12, 1.1, 1.06)]
    for q, k in ((.60, 1.06), (.92, .84)): vs += [P(math.cos(TAU * i / m) * R * q, math.sin(TAU * i / m) * R * q, -.0040) for i in range(m)]; tt += [(k, k * .99, k * .98)] * m
    l.add(vs, [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)] + [(1 + i, 1 + m + i, 1 + m + (i + 1) % m, 1 + (i + 1) % m) for i in range(m)], C('#DCCFA6'), tt, N)
    for y in (-.020, .012): l.add([P(-R * .84, y - .0012, -.0036), P(R * .84, y - .0012, -.0036), P(R * .84, y + .0012, -.0036), P(-R * .84, y + .0012, -.0036)], [(0, 1, 2, 3)], C('#A98E66'), None, N)
    at = l.mark(); crab(l, (0, 0, 0), .0262, 0, '#E4532F', claws=(1.05, 1.15), fine=True); stick(l, [(-.0062, -.0170, .0125), (0, -.0180, .0108), (.0062, -.0170, .0125)], .0013, C('#6A1F14'), n=4, cap=None)
    M = Matrix(((X.x, -N.x * .30, Y.x, 0), (X.y, -N.y * .30, Y.y, 0), (X.z, -N.z * .30, Y.z, 0), (0, 0, 0, 1))); M = Matrix.Translation(P(0, -.0215, .0010)) @ M; l.place(at, M); l.facing(at, N)
    turn(g, [(R * .93, .0035), (R * .62, .0098), (R * .30, .0122), (0, .0130)], glass('#CFF0F4'), C0, n=20, ax=tuple(N)); turn(g, [(0, -.0110), (R * .55, -.0090), (R * .93, -.0050)], glass('#CFF0F4'), C0, n=16, ax=tuple(N))
    # the crab, actual size, on its box
    slab(b, (.002, .020, .0180), rect(.028, .020, .002, full=True), .0110, C('#D8483A'), X=(1, .1, 0), Y=(-.1, 1, 0)); slab(b, (.002, .020, .0288), rect(.020, .013, .002, full=True), .0014, C('#F6EEDC'), X=(1, .1, 0), Y=(-.1, 1, 0)); crab(b, (.002, .019, .0295), .0066, 0, '#E4532F', claws=(1.05, 1.15))
    tuft(b, (.080, -.030, 0), .022, r, 4); stones(b, ((-.078, -.026, .011), (.076, .040, .012)), r)
    return make('bigLens', {'body': (None, [b]), 'lens': (C0, [l, g])}, 2200, warp=None, ao=.03)


# ================================================================ the lane
def book(b, p, w, h, d, col, r, X=(1, 0, 0), Y=(0, 0, 1), band=None):
    """a book standing with its spine to us: p is the middle of its foot at the back"""
    X, Y = V(X).normalized(), V(Y).normalized(); N = X.cross(Y); p = V(p); slab(b, p + Y * h / 2, rect(w, h, 0), d, C(col, .1), X=X, Y=Y, bev=min(.0012, w * .2), tint=jt(r, .06)); q = p + Y * (h + .0002); b.add([q + X * x * w * .33 + N * y for x, y in ((-1, .002), (1, .002), (1, d - .0022), (-1, d - .0022))], [(0, 1, 2, 3)], C('#F3E8CC'), None, Y)
    if band: patch(b, p + Y * h * .74 + N * d, rect(w * .80, h * .10, 0), C(band), X, Y, up=.0004); patch(b, p + Y * h * .24 + N * d, rect(w * .80, h * .06, 0), C(band), X, Y, up=.0004)


def slates(b, S, rows, n, r, cols=SLATES, t=.0050, over=1.45):
    """pressed slates on a slope. S(u, v): u along the eave, v up to the ridge, seen from outside"""
    for i in range(rows):
        cuts = [0] + [(k + (.5 if i % 2 else 0) + r.uniform(-.10, .10)) / n for k in range(1 - i % 2, n)] + [1]
        for ua, ub in zip(cuts, cuts[1:]):
            A, B_, E, F_ = S(ua, i / rows - .02), S(ub, i / rows - .02), S(ua, min(1, (i + over) / rows)), S(ub, min(1, (i + over) / rows)); X = (B_ - A).normalized(); c = (A + B_) / 2; Y = ((E + F_) / 2 - c); h = Y.length; N = X.cross(Y).normalized(); Y = N.cross(X); w = (B_ - A).length * .95; Y = (Y - N * .55 * t / h * 2).normalized(); a = r.uniform(-.045, .045); X, Y = X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a)
            slab(b, c + N * (t * .9) + Y * r.uniform(-.002, .002), [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], t * r.uniform(.85, 1.15), C(r.choice(cols)), X=X, Y=Y, tint=jt(r, .10), r=r, jit=.0010, base=-.0006)


def bookBox():
    """take one, leave one. Two very dull ones are holding up the corner"""
    r = random.Random(26); b, d, g, g2 = Bag('bb'), Bag('bbd'), Bag('bbg'), Bag('bbh'); W, Dp, H, z0 = .116, .056, .078, .0540; pt = C('#DDA13A', .2); tr = C('#F3E8CE', .2); y0 = -Dp / 2
    # legs off three different tables
    for x, y, k in ((-.046, -.018, 1), (.046, -.018, 0), (-.046, .020, 1), (.046, .020, 1)):
        zb = 0 if k else .0165; turn(b, [(.0052, zb), (.0072, zb + .006), (.0048, zb + .012), (.0080, zb + .026), (.0060, .046), (.0092, z0 + .001)], C('#8A5A38' if (x < 0) == (y < 0) else '#A9784A', .2), (x, y, 0), n=8, tint=jt(r, .06))
    slab(b, (.047, -.017, 0), rect(.036, .026, .001, full=True), .0085, C('#5E7FA0'), X=(1, .25, 0), Y=(-.25, 1, 0)); slab(b, (.046, -.018, .0085), rect(.030, .022, .001, full=True), .0085, C('#B4532F'), X=(1, -.2, 0), Y=(.2, 1, 0))
    for p, w, a, c in (((.047, -.017, .0042), .030, .25, 0), ((.046, -.018, .0128), .025, -.2, 0)): X = V((1, a, 0)).normalized(); N = V((a, -1, 0)).normalized(); patch(b, V(p) + N * (.0131 if w > .028 else .0111), rect(w, .0046, 0), C('#F3E8CC'), X, FZ)
    # the cupboard
    slab(b, (0, 0, z0), rect(W + .010, Dp + .010, .004, full=True), .0070, C('#8A5E3C'), X=(1, 0, 0), Y=(0, 1, 0)); slab(b, (0, Dp / 2 - .004, z0 + H / 2), rect(W, H, .002, full=True), .0030, C('#4A3426'))
    for e in (-1, 1): slab(b, (e * (W / 2 - .0060), 0, z0 + H / 2 + .002), rect(Dp, H, .003, full=True), .0060, pt, X=(0, e, 0), Y=(0, 0, 1), back=True); slab(b, (e * (W / 2 - .0045), y0 + .002, z0 + H / 2 + .003), rect(.0105, H - .002, .002), .0050, tr)
    slab(b, (0, Dp / 2 - .001, z0 + H / 2), rect(W - .004, H, .002, full=True), .0030, pt, X=(-1, 0, 0)); slab(b, (0, y0 + .002, z0 + H - .001), rect(W, .0120, .002), .0054, tr); zs = z0 + .0400; slab(b, (0, .002, zs), rect(W - .010, Dp - .014, .001), .0036, C('#A9784A'), X=(1, 0, 0), Y=(0, 1, 0))
    cs = ['#D8483A', '#3F6FA0', '#F3E3C6', '#3E8E88', '#8E6FB0', '#E58F86', '#5E7E4C', '#E3B34A', '#C8542E', '#6FA3B8']; ci = 0
    for zb, row in ((z0 + .0072, ((.0125, .0290, 0), (.0095, .0255, 0), (.0140, .0280, 0), (.0085, .0240, 0), (.0115, .0295, 0), (.0100, .0265, .16), (.0120, .0270, .20))), (zs + .0038, ((.0110, .0235, 0), (.0140, .0255, 0), (.0085, .0215, -.22), None, (.0130, .0245, 0), (.0095, .0225, 0), (.0110, .0250, 0)))):
        x = -W / 2 + .0125
        for q in row:
            if q is None:       # three lying down
                for k in range(3): c = cs[(ci * 3 + k * 4 + 1) % 10]; slab(b, (x + .012 + r.uniform(-.001, .001), .007, zb + .0035 + .0066 * k), rect(.0225 - .002 * k, .0062, 0), .030, C(c), bev=.001, tint=jt(r)); 
                x += .0250; continue
            w, h, a = q; c = cs[(ci * 3) % 10]; ci += 1; x += w * .5 + abs(a) * h * .5; book(b, (x + (-a * h * .5), .007, zb + abs(a) * w * .5), w, h, .030 + r.uniform(-.003, .003), c, r, X=(1, 0, -a), Y=(a, 0, 1), band='#F3E3C6' if c not in ('#F3E3C6', '#E3B34A') else '#B4532F'); x += w * .5 + abs(a) * h * .5 + .0004
    # two doors, never shut: the left one is the one that swings
    hz = V((-W / 2 + .004, y0 - .0035, z0 + H / 2 + .002)); w, h = W / 2 - .005, H - .010; fw = .0085; dc = C('#2F7F86', .3)
    for e, dd, gg in ((1, d, g), (-1, b, g2)):
        at, ag = dd.mark(), gg.mark(); Dm = Matrix.Translation((hz.x * e, hz.y, hz.z)) @ Matrix.Rotation(-1.92 * e, 4, 'Z')
        for x in (fw / 2, w - fw / 2): slab(dd, (e * x, 0, 0), rect(fw, h, .002), .0060, dc, back=True)
        for z in (-h / 2 + fw / 2, 0, h / 2 - fw / 2): slab(dd, (e * w / 2, -.0002, z), rect(w - fw * 1.6, fw if z else .0055, .002), .0058, dc, back=True)
        for y in (-.0085, .0025): blob(dd, (e * (w - fw / 2), y, -.002), .0042, C(BRASS, .6), sub=1)
        for z in (-h * .32, h * .32): stick(dd, [(0, -.003, z - .006), (0, -.003, z + .006)], .0032, C(BRASS, .5), n=5)
        q = rect(w - fw * 1.6, h - fw * 1.6, 0); gg.add([(e * w / 2 + x, -.0030, z) for x, z in q], [(0, 1, 2, 3)], glass('#D8F0F0'), None, V((0, 1, 0))); dd.place(at, Dm); gg.place(ag, Dm)
    # a roof of slates, a snail on her way to return something
    ez, rz = z0 + H + .001, z0 + H + .0400; ov = .067; oy = .0340
    for e in (-1, 1):
        b.add([(-W / 2, 0, rz - .004), (W / 2, 0, rz - .004), (W / 2, e * Dp / 2, ez), (-W / 2, e * Dp / 2, ez)], [(0, 1, 2, 3)], C(DWOOD), None, V((0, e * .5, 1)))
        S = lambda u, v: V(((u - .5) * 2 * ov * (1 if e < 0 else -1), e * (oy * (1 - v)), ez - .003 + (rz - ez + .003) * v - .0030 * math.sin(math.pi * v) - .0025 * math.sin(math.pi * u))); slates(b, S, 3, 5, r) if e < 0 else slates(b, S, 2, 4, r)
        slab(b, (e * (W / 2 - .001), 0, ez), [(-Dp / 2, 0), (Dp / 2, 0), (0, rz - ez - .004)], .0040, pt, X=(0, e, 0), Y=(0, 0, 1))
        stick(b, [(e * (ov - .002), -oy, ez - .003), (e * (ov - .002), 0, rz + .0005), (e * (ov - .002), oy, ez - .003)], .0042, tr, n=4)
    stick(b, [(-ov - .002, 0, rz + .004), (0, 0, rz + .0020), (ov + .002, 0, rz + .0045)], .0066, C('#C4603A'), n=6); slab(b, (W / 2 + .0030, 0, ez + .010), circ(.0070, 8), .0030, tr, X=(0, 1, 0), Y=(0, 0, 1))
    at = b.mark(); snail(b, (0, 0, 0), .0095, .9); b.place(at, Matrix.Translation((.026, -.0190, ez + .0255)) @ Matrix.Rotation(.88, 4, 'X')); pinks(b, (-.040, -.040, 0), .026, r, 2); stones(b, ((-.030, .034, .012), (.066, .012, .011)), r)
    return make('bookBox', {'body': (None, [b, g2]), 'door': (hz, [d, g])}, 2200, warp=bent(kx=.035, wob=.0015, seed=26), ao=.03)


def hermit(b, p, s, ang=0.0, col='#E8743C', shell='#F1DDB6'):
    """a hermit crab in a hurry"""
    at = b.mark(); c = C(col, .3); whelk(b, (0, s * .28, s * .55), s * 2.0, (.25, .55, .9), shell, n=7, whorls=3, stripe=(.88, .62, .48)); blob(b, (0, -s * .30, s * .55), (s * .52, s * .50, s * .42), c, sub=1)
    for e in (-1, 1):
        for y, a in ((-.05, .5), (-.40, -.2)): stick(b, [(e * s * .35, s * y, s * .5), (e * s * .95, s * (y - .10), s * .62), (e * s * 1.25, s * (y - .10 + a * .5), 0)], [s * .15, s * .13, s * .05], c, n=3, cap=None)
        stick(b, [(e * s * .3, -s * .6, s * .5), (e * s * .70, -s * 1.05, s * .55)], s * .16, c, n=4, cap=None); blob(b, (e * s * .80, -s * 1.25, s * .62), (s * .28, s * .34, s * .30), c, sub=1); stick(b, [(e * s * .18, -s * .62, s * .75), (e * s * .24, -s * .75, s * 1.25)], s * .09, c, n=3, cap=None); bead(b, (e * s * .24, -s * .78, s * 1.32), s * .22)
    return b.place(at, Matrix.Translation(p) @ Matrix.Rotation(ang, 4, 'Z'))


def chessTable():
    """white is winning. White is also leaving"""
    r = random.Random(27); b = Bag('ch'); T_ = .0720; sq = .0148; n = 6; wd = '#8A5E3C'
    # an old capstan for a leg
    turn(b, [(.0320, 0), (.0330, .008), (.0220, .0130), (.0125, .0240), (.0120, .0400), (.0200, .0520), (.0310, .0580), (.0310, .0610)], C('#7A4E32', .2), n=10, tints=[(.7, .7, .7), (1, 1, 1), (1.05, 1.05, 1.05), (.95, .95, .95), (1, 1, 1), (1.05, 1.05, 1.05), (1, 1, 1), (.8, .8, .8)], cols=[(1, 1, 1), (.90, .88, .86)]); lash(b, (0, 0, .032), (0, 0, 1), .0122, turns=2, t=.0040, n=8)
    slab(b, (0, 0, T_ - .0125), rect(.1080, .1040, .010, full=True), .0125, C(wd, .2), X=(1, .03, 0), Y=(-.03, 1, 0), back=True, bev=.0030, tint=jt(r, .04))
    for i in range(n):
        for j in range(n): c = '#F1E3C4' if (i + j) % 2 else '#4F7280'; x, y = (i - 2.5) * sq, (j - 2.5) * sq; patch(b, (x - .03 * y, y + .03 * x, T_), [(sx * sq * .475 + r.uniform(-.0004, .0004), sy * sq * .475 + r.uniform(-.0004, .0004)) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))], C(c, .3), X=(1, .03, 0), Y=(-.03, 1, 0), tint=jt(r, .06), up=.0006)
    at = lambda i, j, dz=.0006: V(((i - 2.5) * sq + r.uniform(-.0012, .0012), (j - 2.5) * sq + r.uniform(-.0012, .0012), T_ + dz))
    def spire(p, s, d=(0, 0, 1), c='#F6E7C8', stripe=(.92, .70, .56)): turn(b, [(s * .16, 0), (s * .37, s * .12), (s * .30, s * .36), (s * .27, s * .42), (s * .17, s * .68), (s * .15, s * .72), (0, s * 1.05)], C(c, .3), p, n=7, ax=d, tints=[(.8, .8, .8), (1.05, 1.05, 1.05), (.72, .66, .6), (1.05, 1.05, 1.05), (.72, .66, .6), stripe, (1.1, 1.05, 1)])
    def mussel(p, s): turn(b, [(s * .16, 0), (s * .34, s * .30), (s * .27, s * .68), (0, s * 1.05)], C('#2B3A5C', .7), p, n=6, sq=(1, .62), rot=(0, 0, r.uniform(.8, 2.2)), tints=[(1.5, 1.4, 1.3), (1, 1, 1), (1.3, 1.3, 1.25), (2.0, 1.9, 1.6)])
    # white: shells
    spire(at(0, 3), .0265); spire(at(0, 1), .0195, c='#F2D2B0'); spire(at(0, 5), .0195, c='#F2D2B0'); star(b, at(0, 2, .0095), (.25, -.5, 1), .0100, '#F0A04A', bumps=False)
    for i, j in ((1, 5), (2, 3), (1, 1), (1, 2)): limpet(b, at(i, j), .0070, (r.uniform(-.1, .1), r.uniform(-.1, .1), 1), '#F0D9A8', n=8, h=1.15)
    # black: mussels, pebbles, an urchin for a queen
    p = at(5, 2); blob(b, p + FZ * .0058, (.0070, .0066, .0060), C('#4A5058', .4), sub=1, top=(1.3, 1.3, 1.3)); blob(b, p + FZ * .0150, (.0052, .0050, .0045), C('#5E6872', .4), sub=1, top=(1.3, 1.3, 1.3)); blob(b, p + FZ * .0212, .0034, C('#D8483A', .5), sub=1); urchin(b, at(5, 3, .0062), .0082, (0, 0, 1), r, ('#6E4F8E', '#A98CC4'), n=10, flat=.85)
    for i, j in ((5, 0), (5, 5), (5, 4)): mussel(at(i, j), .0195)
    for i, j in ((4, 3), (4, 1), (3, 4), (4, 5)): q = at(i, j); barnacles(b, [(q, (0, 0, 1))], r, .0066) if (i + j) % 2 else blob(b, q + FZ * .0044, (.0056, .0053, .0048), C('#3E464E', .5), sub=1, top=(1.4, 1.4, 1.4))
    q = at(3, 1); mussel_ = V((1, .5, .05)); turn(b, [(.0032, 0), (.0066, .006), (.0053, .0135), (0, .0205)], C('#2B3A5C', .7), q + V((-.008, -.004, .0040)), n=6, ax=mussel_, sq=(.62, 1), tints=[(1.5, 1.4, 1.3), (1, 1, 1), (1.3, 1.3, 1.25), (2.0, 1.9, 1.6)])      # knocked flat on the way out
    hermit(b, (.0180, -.0465, T_ - .0002), .0085, .30)
    # two seats
    s1 = V((-.0660, -.012, 0)); turn(b, [(.0200, 0), (.0228, .004), (.0170, .038), (.0140, .0415), (0, .0410)], C('#D8483A', .3), s1, n=11, rot=(0, .05, 0), tints=[(.8, .8, .8), (1, 1, 1), (1, 1, 1), (1.1, 1.1, 1.1), (1.05, 1.05, 1.05)]); turn(b, [(.0214, .0105), (.0208, .0165)], C(MILK, .3), s1, n=11, rot=(0, .05, 0)); pillow(b, s1 + V((.002, 0, .0445)), (1, .2, 0), (-.2, 1, 0), .034, .032, .015, lambda i, j: '#5E9FA0' if (i + j) % 2 else '#F3E3C6', 3, 3, pinch=.05)
    s2 = V((.0650, .018, 0)); barrel_ = [(.0165, 0), (.0215, .014), (.0215, .026), (.0170, .040), (0, .0405)]; turn(b, barrel_, C('#B98B58'), s2, n=11, cols=[(1, 1, 1), (.86, .84, .82), (1.08, 1.06, 1.04)], tints=[(.75, .75, .75), (1, 1, 1), (1, 1, 1), (1.05, 1.05, 1.05), (.9, .9, .9)]); [turn(b, [(q_, z - .0028), (q_ + .0022, z), (q_, z + .0028)], C('#3E4E5A', .4), s2, n=11) for z, q_ in ((.0085, .0198), (.0315, .0202))]; turn(b, [(.0150, .0405), (.0185, .0445), (.0140, .0480), (0, .0475)], C('#E3B34A'), s2, n=10, r=r, jit=.03)
    return make('chessTable', [b], 2200, warp=bent(wob=.0012, seed=27), ao=.025)


def bloom(b, p, R, N, col, r, eye='#F2B632', n=12, petals=.62, cup=.18):
    """a daisy sort of flower: one pressed disc with its edge cut"""
    turn(b, [(0, -R * .16), (R, R * cup), (R * .34, R * .10)], C(col), p, n=n, ax=N, lobes=lambda k: 1 if k % 2 == 0 else petals, tints=[(.75, .75, .75), (1.05, 1.05, 1.05), (.85, .85, .85)]); N = V(N).normalized(); blob(b, V(p) + N * R * .14, (R * .36, R * .36, R * .26), C(eye), sub=0, ax=tuple(N), top=(1.1, 1.1, 1.1))


def pom(b, p, R, col, r, sub=1):
    """a round head of tiny flowers"""
    if R < .009: return blob(b, p, (R, R, R * .88), C(col), sub=1, r=r, jit=.10, tint=(.78, .74, .78), top=(1.14, 1.14, 1.14))
    return turn(b, [(0, -R * .80), (R * .86, -R * .42), (R * 1.02, R * .18), (R * .66, R * .72), (0, R * .92)], C(col), p, n=9, r=r, jit=.07, ph=r.uniform(0, 1), tints=[(.66, .62, .66), (.86, .84, .86), (1, 1, 1), (1.12, 1.12, 1.12), (1.2, 1.2, 1.2)], cols=[(1.06, 1.06, 1.06), (.92, .92, .92), (1, 1, 1)])


def tulip(b, p, R, N, col): turn(b, [(0, -R * .9), (R * .82, -R * .40), (R * .84, R * .30), (R * .62, R * .95), (R * .30, R * .30)], C(col), p, n=6, ax=N, lobes=lambda k: 1.08 if k % 2 == 0 else .88, tints=[(.8, .85, .7), (.95, .95, .95), (1.05, 1.05, 1.05), (1.15, 1.12, 1.08), (.5, .42, .42)])


def tooth(w, h, c): a, b = w / 2, h / 2; return [(a, b), (-a, b), (-a, -b + c), (-a + c, -b), (a - c, -b), (a, -b + c)]


def pianoPlanter():
    """it came ashore with most of its teeth. Nobody can get the flowers to stop"""
    r = random.Random(28); b, l, g = Bag('pp'), Bag('ppl'), Bag('ppg'); big = []; wd = '#7A3F33'; w = C(wd, .3); dk = C('#5E2E28', .3); hi = C('#96543F', .3); W, yb, yf, H = .146, .036, -.008, .112
    big.append(tinted(block('case', (0, (yb + yf) / 2, .006), (W - .006, yb - yf, H - .008), w, round_=.16, dents=9, dent=.0022, dr=.016, tx=.985, cuts=9), lambda p: tuple([.94 + .14 * noise.noise(V((p.x * 12, p.y * 40, p.z * 40)))] * 3), 1.0))
    slab(b, (0, .012, 0), rect(W + .004, .056, .004, full=True), .0110, dk, X=(1, 0, 0), Y=(0, 1, 0)); frame(b, (0, (yb + yf) / 2, H - .004), rect(W - .022, .028, .003, full=True), .0110, .0100, hi, X=(1, 0, 0), Y=(0, 1, 0)); slab(b, (0, (yb + yf) / 2, H - .004), rect(W - .020, .030, .003, full=True), .0055, C('#4A3226'), X=(1, 0, 0), Y=(0, 1, 0))
    # shelf, cheeks, legs
    slab(b, (0, -.024, .0500), rect(W, .040, .004, full=True), .0110, w, X=(1, 0, 0), Y=(0, 1, 0))
    for e in (-1, 1):
        slab(b, (e * (W / 2 - .0012) - (.0100 if e > 0 else -.0100), 0, .058), [(q * e, z) for q, z in ((-.045, 0), (-.008, 0), (-.008, .030), (-.016, .020), (-.030, .0165), (-.042, .0150))][::e], .0110, hi, X=(0, e, 0), Y=(0, 0, 1), back=True)
        turn(b, [(.0060, 0), (.0088, .006), (.0055, .012), (.0095, .028), (.0060, .043), (.0098, .0505)], hi, (e * .0605, -.0350, 0), n=8, tint=jt(r, .04))
        # panels and the brass plates that hold the candles: two round eyes
        frame(b, (e * .0330, yf + .0008, .0310), rect(.044, .026, .003, full=True), .0050, .0034, hi); c = V((e * .0330, yf - .0015, .0955)); turn(b, [(.0126, 0), (.0132, .0030), (.0095, .0050), (.0058, .0034), (0, .0058)], C(BRASS, .6), c, n=12, ax=(0, -1, 0), tints=[(.8, .8, .8), (1.1, 1.1, 1.1), (1, 1, 1), (.62, .56, .5), (1.15, 1.15, 1.15)])
        stick(b, [c + V((0, -.004, -.002)), c + V((e * .004, -.015, -.006)), c + V((e * .005, -.018, .001))], .0032, C(BRASS, .6), n=5, cap=None); q = c + V((e * .005, -.018, .001)); turn(b, [(.0026, 0), (.0082, .0030), (.0070, .0034), (0, .0030)], C(BRASS, .6), q, n=8); stick(b, [q + FZ * .003, q + V((e * .001, 0, .0190 + .004 * (e > 0)))], .0040, C('#F8F0DC', .3), n=6, cap=.3); t_ = q + V((e * .001, 0, .0215 + .004 * (e > 0))); turn(g, [(0, -.0010), (.0030, .0024), (0, .0100)], glow('#FFD27A', 2), t_, n=6, tints=[(1, .6, .3), (1, .9, .6), (1, 1, 1)]); blob(b, q + V((.0036, -.002, .009)), (.0016, .0016, .0045), C('#F8F0DC', .3), sub=0)
    # the teeth
    n = 9; kw = .1130 / n; zk = .0605
    for i in range(n):
        x = (i - (n - 1) / 2) * kw
        if i == 6: slab(b, (x, -.0245, zk), rect(kw, .032, 0), .0012, C('#3A2420'), X=(1, 0, 0), Y=(0, 1, 0)); continue
        dn = -.0030 if i == 2 else r.uniform(-.0008, .0012); a = r.uniform(-.05, .05); slab(b, (x, -.0255 + r.uniform(-.0016, .0012), zk + dn), tooth(kw * .90, .0350, .0034), .0085, C('#F8EED6' if i != 4 else '#EBD9A8', .5), X=(1, a, r.uniform(-.05, .05)), Y=(-a, 1, 0), bev=.0022, tint=jt(r, .03))
    for i in (0, 1, 3, 4, 6, 7):
        if i in (6,): continue
        x = (i + 1 - n / 2) * kw; slab(b, (x + r.uniform(-.0006, .0006), -.0165, zk + .0060), rect(kw * .56, .0190, .0012), .0078, C('#2B2422', .5), X=(1, r.uniform(-.06, .06), 0), Y=(0, 1, 0), bev=.0014)
    x = (6 - 4) * kw; stick(b, [(x, -.026, zk), (x + .001, -.030, zk + .012), (x - .001, -.034, zk + .020)], .0018, C('#6C8A3C'), n=4, cap=None); bloom(b, (x - .001, -.0350, zk + .0210), .0090, (0, -.75, 1), MILK, r); leaf(b, (x, -.028, zk + .006), (1, -.4, .5), .012, .008, C(LEAF))
    # the lid over the keys, on its hinge
    hz = V((0, -.0070, .0700)); Y = V((0, -.20, 1)).normalized(); O = hz + V((0, -.0020, 0)); slab(l, O + Y * .0075 + V((0, .0025, 0)), rect(.1170, .0160, .004, full=True), .0050, hi, Y=Y, back=True, tint=(1.05, 1.05, 1.05)); N = V((1, 0, 0)).cross(Y); patch(l, O + Y * .0080 + V((0, .0025, 0)) + N * .0050, rect(.098, .0060, .002, full=True), C('#D8A44A', .5), Y=Y); stick(l, [hz + V((-.056, 0, 0)), hz + V((.056, 0, 0))], .0030, C(BRASS, .6), n=5)
    for x in (-.012, .010): stick(b, [(x, .000, .0060), (x, -.018, .0070), (x, -.028, .0055)], [.0030, .0044, .0060], C(BRASS, .6), n=5, flat=.6)
    # the garden
    tp = H + .006
    for x, y, q in ((-.056, .012, .0170), (-.030, .018, .0190), (-.004, .010, .0185), (.022, .018, .0200), (.050, .012, .0185), (.064, .022, .0130)): blob(b, (x, y, tp), (q, q * .92, q * .80), C(r.choice(('#5F8438', '#6C8A3C', '#56743A'))), r=r, jit=.14, tint=(.72, .78, .70), top=(1.1, 1.12, 1))
    FL = ((-.058, .004, .020, 'pom', '#8E7FC4', .0140), (-.036, .002, .026, 'bloom', '#FFF6E4', .0140), (-.044, .022, .036, 'tulip', '#E2503E', .0115), (-.016, .012, .036, 'pom', '#E8748E', .0150), (-.012, -.006, .018, 'bloom', '#F2B632', .0110), (.008, .002, .028, 'bloom', '#FFF6E4', .0135), (.010, .022, .046, 'tulip', '#F2A33A', .0120), (.030, .002, .022, 'pom', '#5E8FD0', .0145), (.036, .022, .040, 'pom', '#E8748E', .0125), (.052, .000, .026, 'bloom', '#EE8E9C', .0135), (.062, .016, .034, 'tulip', '#E2503E', .0115))
    for x, y, z, kd, c, q in FL:
        p = V((x, y, tp + z)); f = V((x * .85, y * .5 + .008, tp)); stick(b, [f, p], .0022, C('#6C8A3C'), n=3, cap=None)
        if kd == 'pom': pom(b, p, q, c, r)
        elif kd == 'tulip': tulip(b, p, q, tuple(p - f + V((0, -.004, .01))), c)
        else: bloom(b, p, q, (x * 3, -.75, 1), c, r, n=10, eye='#F2B632' if c != '#F2B632' else '#8A4A2A')
    for i in range(13): x = -.066 + .132 * (i + r.uniform(.2, .8)) / 13; y = (-.004, .028)[i % 3 == 2]; leaf(b, (x, y * .8 + .004, tp + r.uniform(.002, .012)), (r.uniform(-.6, .6), -1 if y < 0 else .8, r.uniform(-.1, .7)), r.uniform(.016, .022), .0125, C(r.choice(GREENS)), jt(r), under=False)
    # and down the sides
    for pts in ([(-.064, -.006, tp), (-.0745, -.012, .100), (-.0770, -.010, .070), (-.0755, -.014, .040), (-.0790, -.012, .018)], [(.066, -.004, tp), (.0765, -.010, .098), (.0745, -.012, .072), (.0785, -.010, .050)]):
        pts = [V(q) for q in pts]; stick(b, pts, [.0030, .0030, .0026, .0024, .0016], C('#5F7A36'), n=3, per=1, cap=None) if len(pts) == 5 else stick(b, pts, .0028, C('#5F7A36'), n=3, cap=None); s_ = -1 if pts[0].x < 0 else 1; m = 7 if s_ < 0 else 5
        for i in range(m): p, d = along(pts, (i + .5) / m); leaf(b, p, (s_ * r.uniform(-.1, .7), -.6 if i % 2 else .5, r.uniform(-.7, .2)), .0165, .0125, C(r.choice(GREENS)), jt(r), up=(s_ * .8, -.5, .4), under=False)
        p, d = along(pts, .55); bloom(b, p + V((s_ * .004, -.006, 0)), .0085, (s_ * .6, -1, .4), '#EE8E9C' if s_ < 0 else '#FFF6E4', r, n=10)
    return make('pianoPlanter', {'body': (None, [*big, b, g]), 'lid': (hz, [l])}, 2200, warp=bent(kx=.03, wob=.0018, seed=28), ao=.03)


# ================================================================ for the top of a pot
def crocus(b, p, R, N, col, n=10):
    """a cup of five petals, points up"""
    X, Y, N = axes(N, (.1, 1, 0)); p = V(p); vs, tt = [p - N * R * .8], [(.8, .85, .8)]; mt = C(col)
    for q, h, k in ((.66, -.30, .88), (.84, .42, 1.0), (.80, 1.06, 1.2), (.40, .30, .52)):
        for i in range(n): a = TAU * i / n; e = i % 2; vs.append(p + (X * math.cos(a) + Y * math.sin(a)) * R * q * (.90 if e else 1.06) + N * R * (h - (.34 if e and h > 1 else 0))); tt.append((k,) * 3)
    return b.add(vs, [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [(1 + k * n + i, 1 + k * n + (i + 1) % n, 1 + k * n + n + (i + 1) % n, 1 + k * n + n + i) for k in range(3) for i in range(n)] + [tuple(1 + 3 * n + i for i in range(n))], mt, tt)


def sprigSpring():
    """thrift and crocus"""
    r = random.Random(31); b = Bag('s1')
    for x, y, q in ((-.012, -.004, .0165), (.012, .002, .0170), (.000, .012, .0165), (.002, -.013, .0150)): blob(b, (x, y, .005), (q, q * .95, .0110), C(r.choice(('#5E7E4C', '#6C8A3C', '#6F8F58'))), r=r, jit=.12, tint=(.7, .75, .7), top=(1.12, 1.12, 1))
    tuft(b, (0, 0, .004), .036, r, 7, cols=('#7FA050', '#94B058', '#6C8A3C'), w=.0034)
    for x, y, h, c, q in ((-.0125, -.010, .045, '#7F5FB4', .0125), (.0040, .004, .058, '#F2B632', .0125), (.0150, -.0085, .040, '#A88AD4', .0115), (-.0080, .013, .046, '#F6EEDC', .0110)):
        t = V((x, y, h)); stick(b, [(x * .5, y * .5, .004), t], .0026, C('#CFE0A8'), n=4, cap=None); d = (x * 14, y * 14 - .15, 1); crocus(b, t, q, d, c); D = V(d).normalized(); stick(b, [t, t + D * q * .95], q * .20, C('#F08A2E'), n=4)
    for x, y, h, c in ((-.024, .002, .029, '#E8839E'), (-.003, -.022, .029, '#F0A0B6'), (.0245, .008, .031, '#E8839E'), (-.019, -.017, .022, '#DE6F90')): stick(b, [(x * .5, y * .5, .004), (x, y, h)], .0020, C('#8FA66E'), n=3, cap=None); pom(b, (x, y, h + .003), .0075, c, r)
    return make('sprigSpring', [b], 700, ao=.02)


def sprigSummer():
    """sea holly and daisies"""
    r = random.Random(32); b = Bag('s2')
    for x, y, q in ((-.011, .000, .0165), (.012, -.004, .0165), (.002, .012, .0160)): blob(b, (x, y, .005), (q, q * .95, .0110), C(r.choice(('#6F8F78', '#6C8A3C', '#7E9A68'))), r=r, jit=.12, tint=(.7, .75, .7), top=(1.12, 1.12, 1.05))
    for x, y, h, q in ((-.0110, .0030, .058, .0165), (.0130, .0070, .048, .0150), (-.0020, -.0140, .036, .0135)):
        t = V((x, y, h)); stick(b, [(x * .4, y * .4, .004), t], [.0028, .0022], C('#7FA6B0'), n=4, cap=None); d = (x * 16, y * 16 - .25, 1); turn(b, [(0, -q * .20), (q, q * .16), (q * .42, q * .10)], C('#7FB0CC'), t, n=12, ax=d, lobes=lambda k: 1.0 if k % 2 == 0 else .50, tints=[(.75, .8, .85), (1.15, 1.12, 1.08), (.85, .9, .95)]); D = V(d).normalized(); blob(b, t + D * q * .36, (q * .40, q * .40, q * .52), C('#3F66B0'), sub=1, ax=d, r=r, jit=.06, tint=(.85, .85, .95), top=(1.35, 1.3, 1.25))
    for x, y, h, q, d in ((-.0215, -.0095, .032, .0120, (-.6, -.7, 1)), (.0190, -.0125, .032, .0125, (.4, -.8, 1)), (.0040, .0210, .044, .0115, (.1, .3, 1)), (-.0170, .0165, .036, .0110, (-.6, .5, 1)), (.0070, -.0230, .021, .0100, (.1, -1, .8))): stick(b, [(x * .4, y * .4, .004), (x, y, h)], .0020, C('#7E9A48'), n=3, cap=None); bloom(b, (x, y, h), q, d, '#FFF8EA', r)
    for i in range(7): a = TAU * i / 7 + .3; leaf(b, (math.cos(a) * .010, math.sin(a) * .010, .006), (math.cos(a), math.sin(a), .55), .024, .012, C(('#8FB0A0', '#7E9A48')[i % 2]), jt(r), under=i % 2 == 0)
    return make('sprigSummer', [b], 700, ao=.02)


def sprigAutumn():
    """berries, dry seed heads and leaves the colour of old anchors"""
    r = random.Random(33); b = Bag('s3')
    for x, y, q in ((-.010, .000, .0150), (.011, -.003, .0155), (.002, .011, .0150)): blob(b, (x, y, .005), (q, q * .95, .0100), C(r.choice(('#8A5A34', '#7E7A3C', '#9A5A34'))), r=r, jit=.12, tint=(.7, .7, .7), top=(1.1, 1.08, 1))
    for x, y, h, q in ((-.0060, .0060, .060, .0088), (.0120, .0100, .050, .0078), (-.0180, -.0020, .044, .0070)):        # poppy heads
        t = V((x, y, h)); stick(b, [(x * .3, y * .3, .004), t], .0020, C('#B89A62'), n=4, cap=None); turn(b, [(0, -q * 1.0), (q * .84, -q * .40), (q * .90, q * .30), (q * .46, q * .86), (q * .78, q * 1.10), (0, q * 1.16)], C('#CDB07A'), t, n=8, ax=(x * 8, y * 8 - .1, 1), cols=[(1.08, 1.08, 1.08), (.76, .73, .70)], tints=[(.8, .8, .8), (1, 1, 1), (1.05, 1.05, 1.05), (.62, .58, .54), (1.15, 1.12, 1.08), (.85, .8, .75)])
    for pts, bs in (([(.004, -.004, .004), (.016, -.012, .036), (.028, -.018, .040)], ((.45, 0), (.62, 1), (.78, 0), (.92, 1), (1, 0))), ([(-.004, -.006, .004), (-.012, -.016, .030), (-.022, -.025, .032)], ((.5, 1), (.7, 0), (.86, 1), (1, 0))), ([(.004, .006, .004), (.020, .010, .042), (.027, .014, .056)], ((.6, 0), (.8, 1), (1, 0)))):
        pts = [V(q) for q in pts]; stick(b, pts, [.0026, .0022, .0014], C('#6A4630'), n=4, cap=None)
        for t, k in bs: p, d = along(pts, t); blob(b, p + V((.003 if k else -.003, -.0035, .0030)), .0055, C(('#E2502E', '#F0802E')[k], .6), sub=1, tint=(.85, .8, .8), top=(1.15, 1.12, 1.1))
    for i in range(12): a = TAU * i / 12 + r.uniform(-.2, .2); q = r.uniform(.006, .012); leaf(b, (math.cos(a) * q, math.sin(a) * q, r.uniform(.006, .016)), (math.cos(a), math.sin(a), r.uniform(.3, 1.2)), r.uniform(.020, .026), .0140, C(('#B4532F', '#D8842E', '#8E3F2C', '#C9A040')[i % 4]), jt(r), under=i % 3 == 0)
    return make('sprigAutumn', [b], 700, ao=.02)


def sprigWinter():
    """a fir no taller than a boot, and berries to keep it company"""
    r = random.Random(34); b = Bag('s4'); stick(b, [(0, .002, 0), (.001, .002, .016)], .0050, C('#7A5238'), n=6, cap=None); n = 12
    for i, (z, q, h, x) in enumerate(((.0080, .0270, .0230, 0), (.0210, .0225, .0215, .0010), (.0345, .0170, .0200, .0024), (.0475, .0110, .0225, .0045))):
        ph = r.uniform(0, 1); sn = (2.3, 2.0, 2.2); turn(b, [(q * .30, z + .004), (q, z), (q * .52, z + h * .42), (q * .10 if i < 3 else 0, z + h)], C(('#3E6B4A', '#467652', '#4F8058', '#5A8C60')[i]), (x, .002, 0), n=n, ph=ph, r=r, jit=.04, lobes=lambda k: 1.10 if k % 2 == 0 else .72, tints=[(.5, .55, .5), (1.15, 1.15, 1.1), (.95, .95, .95), (1.1, 1.1, 1.05)], rot=(0, .03 * i, 0))
        for k in range(0, n, 2):
            if (k // 2 + i) % 2 == 0: a = TAU * k / n + ph; blob(b, (x + math.cos(a) * q * .88, .002 + math.sin(a) * q * .88, z + .0026), (.0050 - .0007 * i, .0050 - .0007 * i, .0024), C('#F4F6F2'), sub=0, rot=(0, 0, a))       # snow that stayed
    for x, y in ((-.0205, -.0150), (.0200, -.0165), (-.002, -.0240), (.0240, .010)):
        leaf(b, (x * .7, y * .7, .003), (x, y, .012), .020, .0125, C('#2F5F42', .3), under=False); leaf(b, (x * .7, y * .7, .003), (x + y * .8, y - x * .8, .010), .018, .0115, C('#3A6E4A', .3), under=False)
        for k in range(2): blob(b, (x * 1.0 + (.0045 if k else -.003), y * 1.0 + (.001 if k else -.002), .0085 + .003 * k), .0056, C('#D8322A', .7), sub=1, top=(1.2, 1.2, 1.2))
    return make('sprigWinter', [b], 700, ao=.02)


def potStand():
    """two millstones and a pulley the size of a cheese; flat on top, whatever you do to it"""
    r = random.Random(35); b = Bag('ps'); st = '#A09A8E'
    turn(b, [(.0380, 0), (.0405, .0040), (.0405, .0190), (.0370, .0235), (.0200, .0240)], C(st), (-.001, .001, 0), n=15, r=r, jit=.018, tints=[(.66, .72, .58), (.88, .90, .82), (1.02, 1.02, 1), (1.1, 1.08, 1.05), (.8, .8, .8)])
    for i in range(7): a = TAU * i / 7 + .2; d = V((math.cos(a), math.sin(a), 0)); b.add([V((-.001, .001, .0243)) + d * .0310 + V((-d.y, d.x, 0)) * .0016, V((-.001, .001, .0243)) + d * .0310 - V((-d.y, d.x, 0)) * .0016, V((-.001, .001, .0220)) + d * .0392 - V((-d.y, d.x, 0)) * .0022, V((-.001, .001, .0220)) + d * .0392 + V((-d.y, d.x, 0)) * .0022], [(0, 1, 2, 3)], C('#6E6A62'), None, V((0, 0, 1)))
    c = (.0022, -.0008, 0); turn(b, [(.0290, .0230), (.0335, .0255), (.0335, .0315), (.0265, .0345)], C('#94653C', .2), c, n=13, tints=[(.7, .7, .7), (1, 1, 1), (1.1, 1.1, 1.1), (.7, .7, .7)]); turn(b, [(.0265, .0410), (.0335, .0440), (.0335, .0500), (.0290, .0530)], C('#94653C', .2), c, n=13, tints=[(.7, .7, .7), (1.05, 1.05, 1.05), (1.1, 1.1, 1.1), (.8, .8, .8)])
    lash(b, (.0022, -.0008, .0378), (0, 0, 1), .0275, '#D9BC86', turns=2, t=.0030, n=13); stick(b, [(.026, -.014, .0370), (.0350, -.0215, .0300), (.0395, -.0245, .0140), (.0400, -.0265, .0040), (.0300, -.0370, .0036)], .0034, C('#D9BC86'), n=3)
    turn(b, [(.0320, .0520), (.0365, .0550), (.0365, .0710), (.0335, .0750), (0, .0750)], C('#B3AC9E'), (-.0008, 0, 0), n=15, tints=[(.7, .7, .7), (.92, .92, .90), (1.04, 1.04, 1.02), (1.12, 1.1, 1.06), (1.0, 1.0, .98)], cols=[jt(r, .05) for _ in range(15)])
    limpet(b, (-.0290, -.0245, .0125), .0085, (-.75, -.66, .1), '#D9C08E', n=8); limpet(b, (-.0225, -.0300, .0660), .0066, (-.6, -.8, .1), '#C9B48E', n=8); star(b, (.0130, -.0372, .0125), (.33, -.95, .1), .0115, '#E8863A', bumps=False); blob(b, (-.032, .010, .0238), (.0080, .0100, .0034), C(MOSS), r=r, top=(1.2, 1.2, 1.1)); blob(b, (.0320, .0120, .0238), (.0065, .0080, .0032), C('#93A556'), r=r, top=(1.2, 1.2, 1.1))
    bloom(b, (-.0385, -.0220, .0190), .0070, (-.4, -.8, 1), '#FFF6E4', r, n=10); stick(b, [(-.0360, -.0190, 0), (-.0385, -.0215, .0185)], .0016, C(LEAF), n=3, cap=None)
    return make('potStand', [b], 700, ao=.03)


BUILD = [roseArch, jawArch, lanternArch, swingSeat, driftTable, barrelSeats, flagMast, figurehead, barometer, fishChair, potTree, lampPerch, armillary, shellCairn, bigLens, bookBox, chessTable, pianoPlanter, sprigSpring, sprigSummer, sprigAutumn, sprigWinter, potStand]

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; table = {f.__name__: f for f in BUILD}
    export('works2_wip' if args else 'works2', [table[n]() for n in args or table])
