"""The village: every building, boat, prop, tree, hill and cloud of the skyline.

  tools/blender.sh art/village.py                       everything -> public/models/village.glb
  tools/blender.sh art/village.py cafe lampPost         just those -> public/models/village_wip.glb (scratch, delete after)
  tools/blender.sh art/village.py tideHouse:025         the Tide House wearing only up2 and up5 (tideHouse:0 = none)

How it is put together. Big forms come from the kit (clay.py) and are thinned to fit the budget. Small pressed pieces
(slates, planks, frames, leaves) are built here directly with very few triangles and are never thinned: Bag, slab, stick,
turn, blob. A whole building is then bent by one warp, so walls, windows and roof lean together and nothing comes loose.
"""
import clay as K
from clay import *

V = Vector
TAU = math.tau
C = clay
SAND, CREAM, RUST, BRICK, TEAL, NAVY, MOSS, MUSTARD, PINK, LILAC, ROCK, DROCK, WOOD, DWOOD, INK = '#E2BE8C', '#EBDCC0', '#B4532F', '#C65D3C', '#3E7E78', '#2F4858', '#7E8F4A', '#E3B34A', '#E58F86', '#9A86B0', '#7C7F86', '#565E68', '#8A6A4A', '#5A3520', '#2F2924'
LIT, BLUE, ROPE, LEAF, WHITEWASH = '#FFDD98', '#2E6C9E', '#CDAE78', '#6C8A3C', '#F3EBDA'
SLATES = ['#66788A', '#5A6B7C', '#74879A', '#6B7284', '#7F8C93']
PLUMS = ['#7A5578', '#6B4A6C', '#8A6488', '#725070']
TERRAS = ['#C4603A', '#B4532F', '#D4744A', '#BC5A40']
DARKS = ['#4F5B68', '#465260', '#5C6874', '#54586A']


# ================================================================ small pressed pieces
STATS = {} if os.environ.get('STATS') else None


class Bag:
    """collects many small pieces into one mesh: each with its own clay, each vertex with its own tint"""

    def __init__(self, name): self.name, self.v, self.f, self.m, self.t, self.mats = name, [], [], [], [], []

    def add(self, vs, fs, mat, tint=None, out=None):
        """out: direction the piece faces (flips the winding if needed)"""
        vs = [V(p) for p in vs]
        if out is not None:
            a = 0
            for f in fs:
                for i in range(1, len(f) - 1): a += (vs[f[i]] - vs[f[0]]).cross(vs[f[i + 1]] - vs[f[0]]).dot(out)
            if a < 0: fs = [f[::-1] for f in fs]
        n = len(self.v); self.v += vs
        if STATS is not None:
            q = sys._getframe(1); up = []
            while q and len(up) < 3 and q.f_code.co_name != 'make': up.append(q.f_code.co_name); q = q.f_back
            k = self.name + ': ' + '<'.join(up[:2]); STATS['== ' + self.name] = STATS.get('== ' + self.name, 0) + sum(len(f) - 2 for f in fs); STATS[k] = STATS.get(k, 0) + sum(len(f) - 2 for f in fs)
        if mat not in self.mats: self.mats.append(mat)
        k = self.mats.index(mat)
        self.f += [tuple(n + i for i in f) for f in fs]; self.m += [k] * len(fs)
        if tint is None: tint = (1, 1, 1)
        self.t += list(tint) if isinstance(tint, list) else [tint] * len(vs)
        return self

    def obj(self):
        me = bpy.data.meshes.new(self.name); me.from_pydata([tuple(p) for p in self.v], [], self.f)
        for m in self.mats: me.materials.append(m)
        for p, k in zip(me.polygons, self.m): p.material_index = k; p.use_smooth = True
        a = me.attributes.new('Tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [c for t in self.t for c in (*t, 1)])
        o = bpy.data.objects.new(self.name, me); bpy.context.collection.objects.link(o); o['keep'] = 1; return o


def jt(r, a=.12, warm=.04):
    k = 1 + r.uniform(-a, a); w = r.uniform(-warm, warm); return (k * (1 + w), k, k * (1 - w))


def rect(w, h, c=None, cx=0, cy=0, full=False):
    """a rectangle, centred. Pressed corners (eight points) when it is big enough to see them, four points when it is not"""
    c = min(w, h) * .22 if c is None else c; a, b = w / 2, h / 2
    if min(w, h) < .0145 and not full: return [(cx + a, cy + b), (cx - a, cy + b), (cx - a, cy - b), (cx + a, cy - b)]
    return [(cx + x, cy + y) for x, y in ((a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b), (a - c, -b), (a, -b + c))]


def arch(w, h, n=6, rise=None):
    """flat foot at y=0, round head"""
    a = w / 2; q = rise or a
    return [(a, 0)] + [(a * math.cos(math.pi * i / n), h - q + q * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(-a, 0)]


def circ(r, n=12, sy=1): return [(r * math.cos(TAU * i / n), r * sy * math.sin(TAU * i / n)) for i in range(n)]


def grow(pts, d):
    """offset an outline outward by d (inward if negative)"""
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts); y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    cx, cy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, max(1e-5, (x1 - x0) / 2), max(1e-5, (y1 - y0) / 2)
    return [(cx + (x - cx) * max(.1, 1 + d / a), cy + (y - cy) * max(.1, 1 + d / b)) for x, y in pts]


FX, FZ = V((1, 0, 0)), V((0, 0, 1))       # the default plane faces -Y: x right, z up


def slab(bag, O, pts, t, mat, X=FX, Y=FZ, bev=None, base=0.0, mid=False, open_=(), tint=None, dome=None, r=None, jit=0.0, ends=None):
    """a pressed flat piece standing t proud of the plane at O. about 2n + 2n triangles. ends=(lift at y0, lift at y1) tilts it"""
    X, Y, O = V(X).normalized(), V(Y).normalized(), V(O); N = X.cross(Y).normalized(); n = len(pts)
    if jit and r: pts = [(x + r.uniform(-jit, jit), y + r.uniform(-jit, jit)) for x, y in pts]
    w = max(p[0] for p in pts) - min(p[0] for p in pts); y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts); h = y1 - y0
    bev = min(t * .8, .28 * min(w, h)) if bev is None else bev; top = grow(pts, -bev)
    def P(p, k): return O + X * p[0] + Y * p[1] + N * (k + (0 if not ends else ends[0] + (ends[1] - ends[0]) * (p[1] - y0) / h))
    vs = [P(p, base) for p in pts] + ([P(p, t * .55) for p in pts] if mid else []) + [P(p, t) for p in top]; k = len(vs) - n; fs = []
    for a in range(0, k, n):
        for i in range(n):
            if i in open_: continue
            j = (i + 1) % n; fs.append((a + i, a + j, a + n + j, a + n + i))
    if dome is None or n <= 4 and not dome: fs.append(tuple(range(k, k + n)))
    else:
        cx, cy = sum(p[0] for p in top) / n, sum(p[1] for p in top) / n; vs.append(P((cx, cy), t + dome)); fs += [(k + i, k + (i + 1) % n, k + n) for i in range(n)]
    return bag.add(vs, fs, mat, tint, N)


def frame(bag, O, inner, w, t, mat, X=FX, Y=FZ, tint=None, open_=(), base=0.0, floor=None):
    """a raised border round an outline: window frames, door cases, port rims"""
    X, Y, O = V(X).normalized(), V(Y).normalized(), V(O); N = X.cross(Y).normalized(); n = len(inner)
    rings = [(grow(inner, w), base), (grow(inner, w * .8), t), (grow(inner, w * .1), t), (inner, base)]
    vs = [O + X * p[0] + Y * (p[1] if floor is None else max(floor, p[1])) + N * k for pts, k in rings for p in pts]; fs = []
    for a in range(0, 3 * n, n):
        for i in range(n):
            if i in open_: continue
            j = (i + 1) % n; fs.append((a + i, a + j, a + n + j, a + n + i))
    return bag.add(vs, fs, mat, tint, N)


def pane(bag, O, pts, mat, X=FX, Y=FZ, hot=1.0, edge=(1, .52, .20), up=0.0):
    """a lit pane, brighter in the middle"""
    X, Y, O = V(X).normalized(), V(Y).normalized(), V(O); N = X.cross(Y).normalized(); n = len(pts); cx, cy = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n; h = max(p[1] for p in pts) - cy
    vs = [O + X * p[0] + Y * p[1] + N * up for p in pts] + [O + X * cx + Y * (cy - h * .25) + N * up]
    return bag.add(vs, [(i, (i + 1) % n, n) for i in range(n)], mat, [edge] * n + [(hot, hot * 1.03, hot * 1.1)], N)


def _tube(P, R, n, flat, twist=0.0):
    T0 = (P[1] - P[0]).normalized(); up = V((0, 0, 1)) if abs(T0.z) < .9 else V((0, 1, 0)); Uv = (up - T0 * up.dot(T0)).normalized(); vs = []
    for i, p in enumerate(P):
        T2 = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); Uv = (T0.rotation_difference(T2) @ Uv).normalized(); T0 = T2; W = T0.cross(Uv)
        for s in range(n): a = TAU * (s + .5) / n + twist * i; vs.append(p + (Uv * math.cos(a) * flat + W * math.sin(a)) * R[i])
    return vs


def stick(bag, pts, r, mat, n=6, per=1, flat=1.0, cap=.5, tint=None, twist=0.0, loop=False):
    """a cheap sausage: posts, rope, rails, branches. r one number or one per point"""
    pts = [V(p) for p in pts]; R = [r] * len(pts) if isinstance(r, (int, float)) else list(r); P, Q = [], []; m = len(pts); n = min(n, 3 if max(R) < .0028 else 4 if max(R) < .0045 else 5 if max(R) < .009 else n)
    if per > 1:
        for i in range(m - 1):
            q = [pts[(i + j) % (m - 1)] if loop else pts[max(0, min(m - 1, i + j))] for j in (-1, 0, 1, 2)]; w = [R[max(0, min(m - 1, i + j))] for j in (-1, 0, 1, 2)]
            for j in range(per): P.append(K._cr(*q, j / per)); Q.append(K._cr(*w, j / per))
        P.append(pts[-1]); Q.append(R[-1])
    else: P, Q = pts, R
    vs = _tube(P, Q, n, flat, twist); k = len(P); fs = [(a * n + s, a * n + (s + 1) % n, a * n + n + (s + 1) % n, a * n + n + s) for a in range(k - 1) for s in range(n)]
    if not loop:
        a, b = len(vs), len(vs) + 1; vs += [P[0] + (P[0] - P[1]).normalized() * Q[0] * cap, P[-1] + (P[-1] - P[-2]).normalized() * Q[-1] * cap]
        fs += [(s, (s + 1) % n, a) for s in range(n)][::1]; fs = fs[:-n] + [f[::-1] for f in fs[-n:]]; e = (k - 1) * n; fs += [(e + s, e + (s + 1) % n, b) for s in range(n)]
    # winding: test the first side quad against the outward direction
    f = fs[0]; nrm = (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]])
    if nrm.dot((vs[f[0]] + vs[f[1]]) / 2 - P[0]) < 0: fs = [f[::-1] for f in fs]
    return bag.add(vs, fs, mat, tint)


def turn(bag, prof, mat, loc=(0, 0, 0), n=10, rot=(0, 0, 0), r=None, jit=0.0, tint=None, sq=(1, 1), ph=0.0, tints=None):
    """a cheap turned form from (radius, height) points, bottom to top; radius 0 closes it"""
    R = Euler(rot).to_matrix(); loc = V(loc); vs, fs, rows, tt = [], [], [], []
    for i, (q, z) in enumerate(prof):
        if q <= 0: rows.append([len(vs)]); vs.append(R @ V((0, 0, z)) + loc); tt.append(tints[i] if tints else tint or (1, 1, 1))
        else:
            rows.append(list(range(len(vs), len(vs) + n)))
            for s in range(n):
                a = TAU * s / n + ph; k = q * (1 + (r.uniform(-jit, jit) if r else 0)); vs.append(R @ V((k * math.cos(a) * sq[0], k * math.sin(a) * sq[1], z)) + loc); tt.append(tints[i] if tints else tint or (1, 1, 1))
    for a, b in zip(rows, rows[1:]):
        for s in range(n):
            p, q = (s, (s + 1) % n)
            if len(a) == 1 and len(b) == 1: break
            if len(a) == 1: fs.append((a[0], b[q], b[p]))
            elif len(b) == 1: fs.append((a[p], a[q], b[0]))
            else: fs.append((a[p], a[q], b[q], b[p]))
    return bag.add(vs, fs, mat, tt)


_ICO = {}


def blob(bag, loc, rad, mat, sub=1, r=None, jit=.10, rot=(0, 0, 0), tint=None, top=None):
    """a pinch of clay: 20 (sub 1), 80 (sub 2) or 320 (sub 3) triangles. top: a tint for the upper side"""
    if sub == 1 and max(rad if isinstance(rad, (tuple, list)) else (rad,)) < .0056: sub = 0
    if 0 not in _ICO: _ICO[0] = ([V(p) for p in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1.05), (0, 0, -1.05))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)])
    if sub not in _ICO:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); bm.verts.index_update(); _ICO[sub] = ([v.co.copy() for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]); bm.free()
    vs, fs = _ICO[sub]; rad = (rad,) * 3 if isinstance(rad, (int, float)) else rad; R = Euler(rot).to_matrix(); out = []; loc = V(loc)
    for v in vs: k = 1 + (r.uniform(-jit, jit) if r else 0); out.append(R @ V((v.x * rad[0] * k, v.y * rad[1] * k, v.z * rad[2] * k)) + loc)
    t = tint or (1, 1, 1)
    if top: t = [tuple(a + (b - a) * max(0, min(1, v.z * .5 + .5)) for a, b in zip(t, top)) for v in vs]
    return bag.add(out, fs, mat, t)


def leaf(bag, p, d, L, w, mat, tint=None, up=V((0, 0, 1)), droop=.3):
    """a folded leaf, six triangles, seen from both sides"""
    p, d = V(p), V(d).normalized(); s = d.cross(up)
    s = s.normalized() if s.length > .01 else V((1, 0, 0)); n = s.cross(d).normalized()
    m = p + d * L * .5 + n * w * .1; e = p + d * L - up * L * droop; vs = [p, m + s * w / 2 - n * w * .15, e, m - s * w / 2 - n * w * .15, m + n * w * .12]
    fs = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]; bag.add(vs, fs, mat, tint, n)
    return bag.add([v - n * w * .1 for v in vs[:4]], [(0, 3, 2, 1)], mat, tint, -n)


# ================================================================ roofs
def slope(a, b, c, d, sag=0.0, flare=0.0):
    """a roof side as a surface S(u, v): a eave left, b eave right, c ridge left, d ridge right, seen from outside"""
    a, b, c, d = V(a), V(b), V(c), V(d)
    def S(u, v):
        p = (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v
        p.z -= sag * 4 * u * (1 - u) * (.35 + .65 * v) + flare * 4 * v * (1 - v); return p
    return S


def cone(cx, cy, prof, ph=0.0):
    """a round roof as a surface. prof: (radius, height) from the eave up"""
    def S(u, v):
        k = max(0, min(.9999, v)) * (len(prof) - 1); i = int(k); f = k - i; q = [prof[max(0, min(len(prof) - 1, i + j))] for j in (-1, 0, 1, 2)]
        r = max(.0004, K._cr(*[p[0] for p in q], f)); z = K._cr(*[p[1] for p in q], f); a = TAU * u + ph - math.pi / 2; return V((cx + r * math.cos(a), cy + r * math.sin(a), z))
    return S


SHAPES = {
    'slate': ([(.5, 1), (-.5, 1), (-.5, .11), (-.36, 0), (.36, 0), (.5, .11)], (0,)),
    'chipL': ([(.5, 1), (-.5, 1), (-.5, .16), (-.30, 0), (.5, .02)], (0,)),
    'chipR': ([(.5, 1), (-.5, 1), (-.5, .02), (.30, 0), (.5, .16)], (0,)),
    'plain': ([(.5, 1), (-.5, 1), (-.5, .0), (.5, .0)], (0,)),
    'scale': ([(.5, 1), (-.5, 1), (-.5, .27), (-.31, .05), (0, 0), (.31, .05), (.5, .27)], (0,)),
    'point': ([(.5, 1), (-.5, 1), (-.5, .30), (-.12, 0), (.12, 0), (.5, .30)], (0,)),
    'stone': ([(.5, .76), (.34, 1), (-.34, 1), (-.5, .76), (-.5, .24), (-.34, 0), (.34, 0), (.5, .24)], ()),
}


def tiles(bag, S, rows, tw, cols, t=.0042, over=1.42, seed=0, shape='slate', slip=.06, miss=.0, closed=False, skip=None, gap=.06, moss=0.0, v0=0.0, v1=1.0, patch=None, bow=.0, gloss=0.0, light=.10, lift=.9):
    """rows of slightly different pressed tiles on a surface. cols: list of hex colours"""
    r = random.Random(seed * 7919 + 13); mats = [C(c, gloss) for c in cols]
    for i in range(rows):
        a = v0 + (v1 - v0) * i / rows; b = min(v1 if shape == 'stone' else v1 + .02, v0 + (v1 - v0) * (i + over) / rows)
        L = sum((S((k + 1) / 12, a) - S(k / 12, a)).length for k in range(12)); n = max(3 if closed else 1, round(L / tw)); off = (i % 2) * .5 / n + (r.uniform(0, 1) if closed else 0)
        cuts = [off + (k + (r.uniform(-.14, .14) if closed or 0 < k < n else 0)) / n for k in range(n + 1)]
        if closed: cuts[-1] = cuts[0] + 1
        elif i % 2: cuts = [0] + [c for c in cuts if c < 1 - .2 / n] + [1]
        for ua, ub in zip(cuts, cuts[1:]):
            um = (ua + ub) / 2
            if skip and skip(S(um, (a + b) / 2)): continue
            if r.random() < miss: continue
            A, B, D, E = S(ua, a), S(ub, a), S(ub, b), S(ua, b); O = (A + B) / 2; X = B - A; w = X.length * (1 - gap); wt = (D - E).length * (1 - gap); X.normalize(); Yv = (D + E) / 2 - O; h = Yv.length; N = X.cross(Yv).normalized(); Y = N.cross(X)
            pts, open_ = SHAPES[r.choice(('slate', 'slate', 'chipL', 'chipR', 'plain')) if shape in ('slate', 'pan') else shape]
            if w < tw * .3: continue
            edge = not closed and (ua < .001 or ub > .999); sl = r.random() < slip and not edge; ro = r.uniform(-.05, .05) * (.2 if edge else 1) + (r.choice((-1, 1)) * r.uniform(.12, .22) if sl else 0); O = O - Y * (r.uniform(-.05, .05) * h + (.16 * h if sl else 0)); Y2 = (Y * math.cos(ro) + X * math.sin(ro)); X2 = (X * math.cos(ro) - Y * math.sin(ro)); th = t * r.uniform(.8, 1.25)
            q = []
            for px, py in pts:
                f = .5 + px * (1 - gap); e = ((A * (1 - f) + B * f) * (1 - py) + (E * (1 - f) + D * f) * py) - (A + B) / 2; q.append((e.dot(X) + r.uniform(-.03, .03) * w, e.dot(Y) + (r.uniform(-.045, .045) * h if py < .5 else 0)))
            m = r.choice(mats); tn = jt(r, light)
            if r.random() < moss * (1.6 - a): m = C('#8C9468')
            if patch and r.random() < patch[0]: m = C(patch[1])
            if shape == 'pan':
                k = 5; vs = []
                for y, hh in ((0, th * lift + th), (h, 0)):
                    for s in range(k): f = s / (k - 1); vs.append(O + X2 * ((f - .5) * (w if y == 0 else wt) * 1.04) + Y2 * y + N * (hh + math.sin(f * math.pi) * w * .34))
                vs += [O + X2 * ((s / (k - 1) - .5) * w * .98) + Y2 * .001 + N * (th * lift - th * .6 + math.sin(s / (k - 1) * math.pi) * w * .16) for s in range(k)]
                bag.add(vs, [(s, s + 1, s + 6, s + 5) for s in range(4)] + [(10 + s, 11 + s, s + 1, s) for s in range(4)], m, [tn] * 10 + [tuple(c * .6 for c in tn)] * 5, N - Y * .3); continue
            slab(bag, O, q, th, m, X2, Y2, bev=min(th * .9, w * .2), base=-th * .3, open_=open_, tint=tn, dome=None if shape != 'stone' else th * .35, ends=(th * lift, 0) if shape != 'stone' else None)


def board(bag, S, nu, nv, mat, off=-.002, th=.007, tint=None, u0=0.0, u1=1.0, under=False):
    """the boards under the tiles: a thick sheet following the same surface"""
    vs = []; e = .004
    for k in (off, off - th):
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = u0 + (u1 - u0) * i / nu, j / nv; X = S(min(1, u + e), v) - S(max(0, u - e), v); Y = S(u, min(1, v + e)) - S(u, max(0, v - e)); N = X.cross(Y); N = N.normalized() if N.length > 1e-12 else V((0, 0, 1)); vs.append(S(u, v) + N * k)
    W = nu + 1; T_ = W * (nv + 1); fs = []
    for j in range(nv):
        for i in range(nu): a = j * W + i; fs += [(a, a + 1, a + W + 1, a + W)] + ([(T_ + a, T_ + a + W, T_ + a + W + 1, T_ + a + 1)] if under else [])
    for i in range(nu): fs.append((i, T_ + i, T_ + i + 1, i + 1)); a = nv * W + i; fs.append((a, a + 1, T_ + a + 1, T_ + a))
    for j in range(nv): a = j * W; fs.append((a, a + W, T_ + a + W, T_ + a)); b = a + nu; fs.append((b, T_ + b, T_ + b + W, b + W))
    return bag.add(vs, fs, mat, tint)


def ridge(bag, S, n, r_, mat, seed=0, u0=0.0, u1=1.0, v=1.0, up=.002):
    """a row of pressed half-round pieces along the top"""
    r = random.Random(seed + 5)
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n - .008, u0 + (u1 - u0) * (i + 1) / n + .012; p, q = S(a, v), S(b, v); p.z += up + r.uniform(-.001, .001); q.z += up + .002
        stick(bag, [p, q], [r_ * r.uniform(1.0, 1.15), r_ * r.uniform(.84, .95)], mat, n=5, cap=.25, tint=jt(r))


def verge(bag, S, u, r_, mat, n=3, v1=1.0, tint=None):
    """a trim board up the sloping edge of a roof"""
    stick(bag, [S(u, v1 * i / n) for i in range(n + 1)], r_, mat, n=4, cap=.3, tint=tint)


def gable(bag, w, d, z, rise, oe=.016, og=.018, ax='x', at=(0, 0), sag=.010, flare=.008, rows=5, tw=.042, cols=SLATES, back=None, skip=None, seed=0, shape='slate', cap=RUST, capr=.0085, caps=6, under=DWOOD, trim=None, **k):
    """a two-sided roof on a w x d box whose walls end at z. ax: the way the ridge runs. Returns its two surfaces"""
    cx, cy = at; half = (d if ax == 'x' else w) / 2; g = rise / half; ze = z - oe * g; zr = z + rise
    if ax == 'x':
        hx, hy = w / 2 + og, d / 2 + oe
        A = slope((cx - hx, cy - hy, ze), (cx + hx, cy - hy, ze), (cx - hx, cy, zr), (cx + hx, cy, zr), sag, flare); B = slope((cx + hx, cy + hy, ze), (cx - hx, cy + hy, ze), (cx + hx, cy, zr), (cx - hx, cy, zr), sag, flare)
    else:
        hx, hy = w / 2 + oe, d / 2 + og
        A = slope((cx - hx, cy + hy, ze), (cx - hx, cy - hy, ze), (cx, cy + hy, zr), (cx, cy - hy, zr), sag, flare); B = slope((cx + hx, cy - hy, ze), (cx + hx, cy + hy, ze), (cx, cy - hy, zr), (cx, cy + hy, zr), sag, flare)
    br, bt = back or (rows, tw)
    for i, (S, rr, tt) in enumerate(((A, rows, tw), (B, br, bt))): board(bag, S, 3, 2, C(under)); tiles(bag, S, rr, tt, cols, seed=seed + i, shape=shape, skip=skip, **k)
    if cap: ridge(bag, A, caps, capr, C(cap), seed)
    if trim:
        for S in (A, B):       # ridge along y: only the front edges show
            for e in ((0.0 if S is B else 1.0,) if ax == 'y' else (0.0, 1.0)): verge(bag, S, e, .0065, C(trim))
    return A, B


# ================================================================ walls, openings, fittings
def wall(name, w, d, h, mat, loc=(0, 0, 0), tx=.95, ty=.95, gab=0.0, ax='x', belly=.02, cuts=11, round_=.10, rot=0.0, seed=0, wt=1.0, **k):
    """a pressed wall block. gab adds a gable for a roof of that rise (kept just under it); ax is the way the ridge runs"""
    if gab: h -= .012; gab -= .010
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=cuts, use_grid_fill=True); H = h + gab; s = V((w, d, H)) / 2; rr = round_ * min(w, d) * .5; ca, sa = math.cos(rot), math.sin(rot)
    for v in bm.verts:
        q = V((v.co.x * s.x, v.co.y * s.y, v.co.z * s.z)); inn = V((max(-s.x + rr, min(s.x - rr, q.x)), max(-s.y + rr, min(s.y - rr, q.y)), max(-s.z + rr * .3, min(s.z - rr * .3, q.z)))); e = q - inn
        if e.x or e.y:
            f = V((e.x, e.y, 0)); g = f.length
            if g > rr: f *= rr / g
            q = V((inn.x + f.x, inn.y + f.y, q.z))
        z = q.z + s.z; f = min(1, z / h); b = 1 + belly * math.sin(math.pi * min(1, z / h)); q.x *= (1 + (tx - 1) * f) * b; q.y *= (1 + (ty - 1) * f) * b
        if gab and z > h:
            m = max(.03, 1 - (z - h) / gab)
            if ax == 'x': q.y *= m
            else: q.x *= m
        v.co = V((q.x * ca - q.y * sa, q.x * sa + q.y * ca, z)) + V(loc)
    k.setdefault('lump', .0016); k.setdefault('freq', 26); k.setdefault('dents', 16); k.setdefault('dent', .0034); k.setdefault('dr', .022)
    o = K._finish(name, bm, mat, seed=seed, **k); o['wt'] = wt; o['wall'] = 1; return o


def put(bag, x, y, z, ang=0.0, tilt=0.0):
    """returns O, X, Y for a plane on a wall facing ang (0 = -Y, + turns left as seen from above, i.e. toward +X)"""
    R = Euler((tilt, 0, ang)).to_matrix(); return V((x, y, z)), R @ FX, R @ FZ


class At:
    """a little drawing plane fixed to a wall: at(x, z, out) gives world points; bits drawn on it use its axes"""

    def __init__(self, x, y, z, ang=0.0, tilt=0.0):
        R = Euler((tilt, 0, ang)).to_matrix(); self.O, self.X, self.Y, self.N = V((x, y, z)), R @ FX, R @ FZ, R @ V((0, -1, 0)); self.k = dict(X=self.X, Y=self.Y)

    def __call__(self, x=0.0, z=0.0, out=0.0): return self.O + self.X * x + self.Y * z + self.N * out


def window(b, g, a, w, h, fr=CREAM, kind='rect', bars=(1, 1), sill=None, lit=LIT, r=None, thick=.006, fw=.007, box=None, shut=None, flowers=(PINK, MUSTARD, '#F6F1E6')):
    """a lit window on plane a (centre). b collects clay, g collects glow. box: flower box, shut: shutter colour"""
    r = r or random.Random(int(w * 9000 + h * 7000 + a.O.x * 5000))
    pts = rect(w, h, .003, full=True) if kind == 'rect' and w > .06 else [(w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2), (w / 2, -h / 2)] if kind == 'rect' else circ(w / 2, 12, h / w) if kind == 'round' else [(x, y - h / 2) for x, y in arch(w, h, 6)]
    pane(g, a(0, 0, .0016), grow(pts, .001), glow(lit), **a.k); frame(b, a(), pts, fw, thick, C(fr), **a.k, tint=jt(r, .05))
    for i in range(bars[0]): x = w * ((i + 1) / (bars[0] + 1) - .5); slab(b, a(x, 0, .001), rect(.0046, h * (1.02 if kind != 'arch' else .98), .001), thick * .62, C(fr), **a.k, tint=jt(r, .06))
    for i in range(bars[1]): z = h * ((i + 1) / (bars[1] + 1) - .5) + r.uniform(-.001, .001); slab(b, a(0, z, .001), rect(w * 1.02, .0046, .001), thick * .68, C(fr), **a.k, tint=jt(r, .06))
    if sill: slab(b, a(0, -h / 2 - fw * .9, 0), rect(w + fw * 3.2, .0075, .002), thick * 2.2, C(sill), **a.k, mid=True, tint=jt(r, .06))
    if shut:
        for s in (-1, 1):
            q = a(s * (w * .5 + fw + w * .25), 0, .001); slab(b, q, rect(w * .46, h * 1.12, .003), .0045, C(shut), **a.k, tint=jt(r, .08), r=r, jit=.0008)
            for k in (-.25, .05, .33): slab(b, q + a.Y * h * k + a.N * .003, rect(w * .34, h * .10, .001), .0035, C(shut), **a.k, tint=tuple(c * .82 for c in jt(r, .05)))
    if box: flowerbox(b, a(0, -h / 2 - fw - .006, .009), w + .016, a, box, r, flowers)


def flowerbox(b, p, w, a, col, r, flowers, n=None):
    slab(b, p - a.N * .010 - a.Y * .004, rect(w, .016, .003), .020, C(col), **a.k, mid=True, tint=jt(r, .06)); n = n or max(4, int(w / .012))
    for i in range(n):
        x = (i + .5) / n * w - w / 2; blob(b, p + a.X * x + a.Y * (.006 + r.uniform(0, .003)) + a.N * r.uniform(-.003, .006), (.0082, .0075, .0072), C(r.choice((LEAF, '#7E9A48', '#5A7838'))), r=r, jit=.12, tint=(.8, .8, .8), top=(1.15, 1.15, 1))
        if i % 3 != 2: blob(b, p + a.X * (x + r.uniform(-.003, .003)) + a.Y * (.0135 + r.uniform(0, .005)) + a.N * r.uniform(0, .010), .0048, C(flowers[i % len(flowers)]), r=r)


def door(b, g, a, w, h, col, head='arch', port=None, knob=MUSTARD, planks=3, r=None, straps=True, t=.006, case=None, step=None, dark=True, gap=.0):
    """a planked door, foot at a. port: colour of a lit pane in it"""
    r = r or random.Random(int(w * 9000 + h * 777)); pts = arch(w, h, 6, rise=w * .42 if head == 'arch' else .004)
    if case: frame(b, a(), pts, .009, .0085, C(case), **a.k, open_=(len(pts) - 1,), tint=jt(r, .05), floor=0)
    slab(b, a(0, 0, .0004), pts, t * .55, C(col), **a.k, tint=(.62, .62, .62), bev=.0008)
    for i in range(planks):
        pw = w / planks; x = -w / 2 + pw * (i + .5); e = h - (w * .42 * (1 - math.sqrt(max(0, 1 - (abs(x) + pw * .28) ** 2 / (w / 2) ** 2))) if head == 'arch' else 0) - .001
        slab(b, a(x, e / 2, t * .3), rect(pw * .93, e * .99, .0022), t * .7, C(col), **a.k, tint=jt(r, .10), r=r, jit=.0006)
    if straps:
        for z in (.2, .72): slab(b, a(-w * .08, h * z, t * .9), rect(w * .78, .0062, .002), .0026, C(INK, .3), **a.k)
    if port:
        frame(b, a(0, h * .70, t), circ(w * .17, 8), .0045, .0036, C(MUSTARD, .4), **a.k); pane(g, a(0, h * .70, t + .0016), circ(w * .18, 8), glow(port), **a.k)
    if knob: blob(b, a(w * .33, h * .44, t + .004), .0042, C(knob, .7))
    if step: slab(b, a(0, 0, 0), rect(w * 1.55, .017, .004, 0, .004), .026, C(step), **a.k, mid=True, tint=jt(r, .05))


def chimney(bits, b, loc, w, h, col, pots=1, r=None, tilt=(0, 0), d=None, bricks=5, potc=RUST, capc=None, lit=False):
    r = r or random.Random(int(loc[0] * 9999 + h * 888)); d = d or w; x, y, z = loc; ux = V((tilt[0], tilt[1], 1)).normalized()
    c = block('chim', (0, 0, 0), (w, d, h), C(col), tx=.88, ty=.88, dents=6, dent=.002, dr=.010, lump=.0016, round_=.25, cuts=6); M = V((0, 0, 1)).rotation_difference(ux).to_matrix().to_4x4(); c.data.transform(Matrix.Translation(loc) @ M); c['wt'] = 1.15; bits.append(c)
    top = V(loc) + ux * h; slab(b, top - ux * .004, rect(w * 1.16, d * 1.16, .004), .010, C(capc or col), X=(1, 0, -tilt[0]), Y=(0, 1, -tilt[1]), mid=True, tint=(1.12, 1.08, 1.04))
    for i in range(bricks):
        s = r.choice((-1, 0, 0)); k = r.uniform(.12, .88); p = V(loc) + ux * h * k; ww = w * (1 - .12 * k)
        if s == 0: slab(b, p + V((r.uniform(-.25, .25) * ww, -ww * d / w * .485, 0)), rect(ww * .42, .0095, .002), .003, C(col), tint=(r.choice((.74, 1.25)),) * 3, r=r, jit=.0006)
        else: slab(b, p + V((-ww * .485, r.uniform(-.2, .2) * d, 0)), rect(d * .42, .0095, .002), .003, C(col), X=(0, -1, 0), Y=(0, 0, 1), tint=(r.choice((.74, 1.25)),) * 3)
    for i in range(pots):
        q = top + V(((i - (pots - 1) / 2) * w * .46, 0, .005)); pr = min(w, d) * (.30 if pots == 1 else .21); hh = pr * r.uniform(1.7, 2.6)
        turn(b, [(pr * .95, 0), (pr * .82, hh * .7), (pr * 1.05, hh * .82), (pr, hh), (pr * .66, hh), (pr * .5, hh * .72), (0, hh * .7)], C(potc), q, n=8, rot=(r.uniform(-.1, .1), r.uniform(-.12, .12), 0), tints=[(1, 1, 1)] * 4 + [(.6, .5, .5), (.25, .2, .2), (.2, .16, .16)])
    return top


def rope(b, pts, r_=.0026, col=ROPE, n=5, per=3, **k): stick(b, pts, r_, C(col), n=n, per=per, **k)


def coil(b, p, rad, X=FX, Y=FZ, turns=2, r_=.0032, col=ROPE, seed=0):
    """a hank of rope hung on a wall"""
    r = random.Random(seed); X, Y = V(X), V(Y); N = X.cross(Y)
    for k in range(turns): q = rad * (1 - .13 * k); stick(b, [V(p) + X * math.cos(i * TAU / 9) * q * .82 + Y * math.sin(i * TAU / 9) * q * r.uniform(.97, 1.06) + N * (.002 + .003 * k) for i in range(10)], r_, C(col), n=5, loop=True, tint=jt(r))


def float_(b, p, s, col, band=CREAM, r=None, tilt=(0, 0, 0), sub=2):
    """a painted lobster float"""
    R = Euler(tilt).to_matrix(); turn(b, [(0, -s), (s * .58, -s * .75), (s * .72, -s * .1), (s * .52, s * .65), (0, s * .9)], C(col, .3), p, n=7, rot=tilt)
    turn(b, [(s * .68, -s * .30), (s * .77, -s * .10), (s * .66, s * .14)], C(band, .3), p, n=7, rot=tilt); stick(b, [V(p) + R @ V((0, 0, s * .8)), V(p) + R @ V((0, 0, s * 1.35))], s * .16, C(DWOOD), n=5)


def stones(b, path, size, cols, r, t=.007, up=None):
    """irregular foundation stones along (x, y, ang) stops"""
    for x, y, ang in path:
        a = At(x, y, 0, ang); w = size * r.uniform(.8, 1.35); h = size * r.uniform(.55, .85); slab(b, a(0, h / 2 - .002, -.003), [(w * x, h * y) for x, y in ((.5, .32), (.2, .5), (-.42, .46), (-.5, -.4), (.46, -.5))], t * r.uniform(1, 1.6), C(r.choice(cols)), **a.k, tint=jt(r, .12), r=r, jit=.0015)


def plant(b, p, s, r, cols=(LEAF, '#7E9A48', '#56743A'), flowers=None, n=5):
    for i in range(n): q = V(p) + V((r.uniform(-.5, .5) * s, r.uniform(-.5, .5) * s, r.uniform(.2, .9) * s)); blob(b, q, s * r.uniform(.34, .5), C(r.choice(cols)), r=r, jit=.13, tint=(.75, .78, .7), top=(1.15, 1.12, .95))
    if flowers:
        for i in range(n): blob(b, V(p) + V((r.uniform(-.6, .6) * s, -r.uniform(0, .6) * s, r.uniform(.6, 1.3) * s)), s * .17, C(r.choice(flowers)), r=r)


def pot(b, p, s, col, r=None, plantc=None, flowers=None, gloss=.3, n=9):
    turn(b, [(s * .62, 0), (s * .95, s * .8), (s * 1.12, s * .92), (s * 1.02, s * 1.15), (0, s * .98)], C(col, gloss), p, n=n, tints=[(1, 1, 1)] * 4 + [(.4, .32, .28)])
    if plantc: plant(b, V(p) + V((0, 0, s * .95)), s * 1.25, r or random.Random(3), plantc, flowers)


def crate(b, loc, w, d, h, col=WOOD, rot=0.0, r=None, slats=3, lid=False, fill=None):
    """a slatted box, open at the top"""
    r = r or random.Random(int(loc[0] * 9e3 + loc[1] * 7e3 + h * 3e3)); x, y, z = loc; ca, sa = math.cos(rot), math.sin(rot)
    for ang, hw, off in ((0, w, d), (math.pi / 2, d, w), (math.pi, w, d), (-math.pi / 2, d, w)):
        a = At(x + math.sin(ang + rot) * off / 2, y - math.cos(ang + rot) * off / 2, z, ang + rot)
        for i in range(slats): sh = h / slats; slab(b, a(0, sh * (i + .5), -.002), rect(hw, sh * .86, .0016), .005, C(col), **a.k, tint=jt(r, .14), r=r, jit=.0006)
        for s in (-1, 1): slab(b, a(s * hw * .42, h / 2, .001), rect(hw * .12 + .002, h * 1.03, .001), .005, C(col), **a.k, tint=tuple(q * .8 for q in jt(r, .08)))
    q = .0055; vs = [V((x + (px * ca - py * sa), y + (px * sa + py * ca), z + e)) for e in (.001, h * .97) for px, py in ((-w / 2 + q, -d / 2 + q), (w / 2 - q, -d / 2 + q), (w / 2 - q, d / 2 - q), (-w / 2 + q, d / 2 - q))]; b.add(vs, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [((i + 1) % 4, i, 4 + i, 4 + (i + 1) % 4) for i in range(4)], C(DWOOD), (.55, .5, .46))
    top = h * (.99 if lid else .72); vs = [V((x + (px * ca - py * sa), y + (px * sa + py * ca), z + top)) for px, py in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
    if lid:
        for i in range(3): slab(b, V((x, y, z + top - .001)) + V((-sa, ca, 0)) * d * ((i + .5) / 3 - .5), rect(w * 1.03, d / 3 * .92, .0016), .004, C(col), X=(ca, sa, 0), Y=(-sa, ca, 0), tint=jt(r, .12))
    else: b.add(vs, [(0, 1, 2, 3)], C(DWOOD), (.6, .55, .5), V((0, 0, 1)))
    if fill: fill(V((x, y, z + top)), w, d, rot)


def parcel(b, loc, s, col, string=RUST, rot=0.0, r=None):
    """wrapped and tied"""
    x, y, z = loc; w, d, h = s; r = r or random.Random(int(x * 9e3 + z * 7e3)); X, Y = V((math.cos(rot), math.sin(rot), 0)), V((-math.sin(rot), math.cos(rot), 0)); O = V(loc)
    slab(b, O, rect(w, d, .003), h, C(col), X=X, Y=Y, bev=.003, mid=True, tint=jt(r, .06), r=r, jit=.0008)
    for A_, B_, m, n in ((X, Y, w, d), (Y, X, d, w)):
        q = .0028; vs = []
        for s_ in (-1, 1): vs += [O + B_ * s_ * q - A_ * (m / 2 + .001) + V((0, 0, .001)), O + B_ * s_ * q - A_ * (m / 2 - .001) + V((0, 0, h + .0014)), O + B_ * s_ * q + A_ * (m / 2 - .001) + V((0, 0, h + .0014)), O + B_ * s_ * q + A_ * (m / 2 + .001) + V((0, 0, .001))]
        for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)): p = [vs[i] for i in f]; c = sum(p, V()) / 4 - O - V((0, 0, h * .5)); b.add(p, [(0, 1, 2, 3)], C(string), None, c)
    blob(b, O + V((0, 0, h + .003)), (.006, .005, .003), C(string), r=r)


# ================================================================ warp, budget, soft shadow, export
def bent(kx=0.0, ky=0.0, tw=0.0, bend=0.0, wob=.0035, f=8, seed=0):
    """one bend for a whole building: lean, twist and a slow wobble that spares the ground line"""
    off = V((seed * 7.31 + .5, seed * 3.17 + .2, seed * 5.77 + .9))
    def W(p):
        z = max(0, p.z); a = tw * z; c, s = math.cos(a), math.sin(a); q = V((p.x * c - p.y * s + kx * z + bend * z * z, p.x * s + p.y * c + ky * z, p.z)); n = noise.noise_vector(p * f + off) * wob * min(1, z / .05); return q + V((n.x, n.y, n.z * .7))
    return W


def scaled(sx, sz, f): return lambda p: f(V((p[0] * sx, p[1] * sx, p[2] * sz)))


def grime(zt=.05, col=(.72, .74, .62), top=None):
    """damp and moss creeping up from the ground, uneven"""
    def F(p):
        k = max(0, min(1, 1 - (p.z + noise.noise(p * 22) * .025) / zt)); s = 1 + .07 * noise.noise(p * 11 + V((4, 7, 1))); return tuple((1 + (c - 1) * k) * s for c in col)
    return F


GROUPS = {}


def make(name, parts, tris, parents=None, ao=.045, ground=True, warp=None, dirt=None):
    """warp everything, thin the big pieces to what the budget leaves, tint, and join each part: then it is an Asset"""
    if isinstance(parts, list): parts = {'body': (None, parts)}
    P = {}
    for pn, (piv, objs) in parts.items(): P[pn] = (V(piv) if piv else None, [o.obj() if isinstance(o, Bag) else o for o in objs if not (isinstance(o, Bag) and not o.v)])
    if warp:
        for pn, (piv, objs) in P.items():
            for o in objs:
                for v in o.data.vertices: v.co = warp(v.co)
            if piv: P[pn] = (warp(piv), objs)
    if ground:
        for _, objs in P.values():
            for o in objs:
                for v in o.data.vertices: v.co.z = max(0, v.co.z)
    flat = [o for _, os_ in P.values() for o in os_]; keep = sum(K._tris(o) for o in flat if o.get('keep')); big = [o for o in flat if not o.get('keep')]; w = [(math.sqrt(K._area(o)) + .004) * o.get('wt', 1.0) for o in big]; left = max(tris - keep, 57 * len(big)); tot = sum(w) or 1
    for o, wi in zip(big, w):
        t = K._tris(o); goal = max(36, left * wi / tot)
        if t > goal * 1.05:
            src = o.copy(); src.data = o.data.copy(); bpy.context.collection.objects.link(src); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = goal / t
            for q in bpy.context.selected_objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
            for p in o.data.polygons: p.use_smooth = True
            n = o.modifiers.new('n', 'DATA_TRANSFER'); n.object = src; n.use_loop_data = True; n.data_types_loops = {'CUSTOM_NORMAL'}; n.loop_mapping = 'POLYINTERP_NEAREST'; bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(src)
    out = {}
    for pn, (piv, objs) in P.items():
        for o in objs:
            if 'Tint' not in o.data.attributes:
                a = o.data.attributes.new('Tint', 'FLOAT_COLOR', 'POINT'); F = dirt if o.get('wall') and dirt else None; a.data.foreach_set('color', [c for v in o.data.vertices for c in (*(F(v.co) if F else (1, 1, 1)), 1)])
        kinds = {}
        for o in objs: kinds.setdefault(o.data.materials[0]['kind'], []).append(o)
        res = []
        for kind, gs in kinds.items(): j = K._join(gs, f'{name}_{pn}_{kind}'); j['grp'] = pn; j['gnd'] = 1 if ground else 0; res.append(j)
        out[pn] = (piv, res)
    if STATS: print('\n'.join(f'     {v:5d} {k}' for k, v in sorted(STATS.items(), key=lambda q: -q[1])[:44])); STATS.clear()
    print(f'  {name}: {keep} triangles in small pieces, {left} for {len(big)} big forms')
    return Asset(name, out, tris=10 ** 9, ao=ao, parents=parents)


_color0, _ao0 = K._color, K._ao


def _color(o):
    """the kit's colour, times the tint painted here"""
    A = _color0(o); me = o.data; t = me.attributes.get('Tint')
    if t:
        n = len(me.vertices); a, c = np.empty(n * 4, np.float32), np.empty(n * 4, np.float32); t.data.foreach_get('color', a); A = me.color_attributes['Col']; A.data.foreach_get('color', c); a = a.reshape(-1, 4); c = c.reshape(-1, 4)
        c[:, :3] = np.clip(c[:, :3] * a[:, :3], 0, 1); A.data.foreach_set('color', c.ravel()); me.attributes.remove(me.attributes['Tint'])
    return me.color_attributes['Col']


def _ao(objs, dist):
    """soft shadow for clay only. Lamps and glass neither get it nor cast it; an upgrade never stains the house it is not yet on"""
    kind = lambda o: o.data.materials[0]['kind']; solid = [o for o in objs if kind(o) == 'clay']; pl = None
    for o in objs:
        if kind(o) != 'clay': o.hide_render = True
    if objs[0].get('gnd'):
        me = bpy.data.meshes.new('gnd'); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); pl = bpy.data.objects.new('gnd', me); bpy.context.collection.objects.link(pl)
    ups = sorted({o['grp'] for o in solid if o['grp'].startswith('up')}); base = [o for o in solid if o['grp'] not in ups]
    for o in solid: o.hide_render = o['grp'] in ups
    if base: _ao0(base, dist)
    for u in ups:
        for o in solid: o.hide_render = o['grp'] in ups and o['grp'] != u
        _ao0([o for o in solid if o['grp'] == u], dist)
    for o in objs: o.hide_render = False
    if pl: bpy.data.objects.remove(pl)


K._color, K._ao = _color, _ao


# ================================================================ boats
def hull(b, L, B, H, cols, inner=WOOD, M=None, n=9, strakes=4, gun=DWOOD, th=.005, floor=.35, stern=.70, r=None, open_=True, bow=1.0, gr=.0055, gloss=.2):
    """a clinker boat, bow at -Y, keel on z = 0. cols: strake colours from the keel up"""
    r = r or random.Random(int(L * 1e4)); i0 = len(b.v); half = B / 2
    def f(s): return (1 - (1 - min(1, s / .55)) ** 2.3) ** .85 if s < .55 else 1 - (1 - stern) * ((s - .55) / .45) ** 2
    def sheer(s): return H * (1 + .42 * bow * (1 - s) ** 2.4 + .14 * s ** 3)
    def keel(s): return H * .95 * max(0, 1 - s / .20) ** 2.2
    def P(s, t, o=0.0):
        q = t * math.pi / 2; x = max(.0012, half * f(s)) * math.sin(q) ** .8 + o; z = keel(s) + (sheer(s) - keel(s)) * (1 - math.cos(q)) ** 1.05; return x, -L / 2 + L * s - H * .22 * bow * t * (1 - s) ** 6, z
    ss = [0, .05, .13, .24, .37, .52, .68, .84, 1.0] if n == 9 else [i / (n - 1) for i in range(n)]; n = len(ss)
    for sd in (-1, 1):
        for k in range(strakes):
            t0, t1 = k / strakes, (k + 1) / strakes; vs = []
            for t, o in ((t0 if k == 0 else t0 - .03, .0042 if k else 0), (t1, .0005)):
                for s in ss: x, y, z = P(s, t, o); vs.append((sd * x, y, z - (.001 if o > .001 else 0)))
            tn = jt(r, .06); b.add(vs, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], C(cols[k % len(cols)], gloss), [tuple(c * .86 for c in tn)] * n + [tn] * n, V((sd, 0, -.2)))
        if open_:
            vs = []
            for t in (floor, .7, 1.0):
                for s in ss: x, y, z = P(max(.03, min(.985, s)), t); vs.append((sd * max(0, x - th), y, z))
            b.add(vs, [(k * n + i, k * n + i + 1, k * n + n + i + 1, k * n + n + i) for k in range(2) for i in range(n - 1)], C(inner), [(.6, .58, .55)] * n + [(.85, .83, .8)] * n + [(1, 1, 1)] * n, V((-sd, 0, .3)))
        if gun: stick(b, [(sd * P(s, 1)[0], P(s, 1)[1], P(s, 1)[2]) for s in (ss if L > .2 else ss[::2])], gr, C(gun, gloss), n=5 if L > .2 else 4, tint=jt(r, .05))
    x1 = [P(1, t) for t in (.12, .35, .6, .8, 1)]; pts = [(x, z) for x, y, z in x1]; pts = pts + [(-x, z) for x, z in pts[::-1]]
    slab(b, (0, L / 2 - .001, 0), [(x, z) for x, z in pts], .005, C(cols[-1], gloss), X=(-1, 0, 0), Y=(0, 0, 1), mid=True)
    slab(b, (0, L / 2 - .001, 0), [(x * .95, z) for x, z in pts], .003, C(inner), X=(1, 0, 0), Y=(0, 0, 1))
    if open_:
        vs = [(sd * max(0, P(s, floor)[0] - th * .5), P(s, floor)[1], P(s, floor)[2] + .001) for sd in (-1, 1) for s in ss[2:]]; m = len(ss) - 2
        b.add(vs, [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], C(inner), (.72, .7, .66), V((0, 0, 1)))
    stick(b, [(0, P(s, 0)[1] - .002, P(s, 0)[2] - .001) for s in (0, .08, .2, 1)], [.004, .005, .005, .0044], C(gun or DWOOD), n=4)
    if M is not None: b.v[i0:] = [M @ p for p in b.v[i0:]]
    return P


def fish(b, p, L, col, X=FX, Y=FZ, belly=None, r=None, eye=True):
    """a small fish swimming along X"""
    X, Y = V(X), V(Y); N = X.cross(Y); p = V(p); R = Matrix((X, -N, Y)).transposed().to_euler()
    m = Matrix((-Y, N, X)).transposed().to_euler(); turn(b, [(0, -L * .42), (L * .13, -L * .22), (L * .215, L * .06), (L * .15, L * .28), (0, L * .42)], C(col, .3), p, n=5, rot=m, sq=(1.1, .72), ph=TAU / 10, tints=[(.85, .85, .85), (.95, .95, .95), (1, 1, 1), (1.05, 1.05, 1.05), (1, 1, 1)]); q = p - X * L * .34
    b.add([q + N * L * .03, q - X * L * .26 + Y * L * .22 + N * L * .04, q - X * L * .16 + N * L * .04, q - X * L * .26 - Y * L * .22 + N * L * .04], [(0, 1, 2), (0, 2, 3)], C(col, .3), (.85, .85, .85), N)
    if eye: blob(b, p + X * L * .24 + Y * L * .04 + N * L * .14, L * .055, C(BLACK, .9))


# ================================================================ the Tide House
def tideHouse(ups='123456'):
    """home. Everything the year adds is there to see: dormer, tank room, second kiln, roof garden, lantern room, slip"""
    r = random.Random(4); b, g, gl = Bag('th'), Bag('thg'), Bag('thglass'); W = bent(kx=.03, tw=-.12, bend=-.05, wob=.0055, seed=3); parts = {}
    cxL, apex, gL = -.0675, .345, 1.71; zR = .285; gR = 1.1
    big = [wall('L', .175, .25, .195, C(WHITEWASH), (cxL, -.01, 0), gab=.15, ax='y', dents=26, seed=1, wt=1.2), wall('R', .165, .20, .175, C(WHITEWASH), (.075, 0, 0), gab=.11, ax='x', dents=20, seed=2)]
    over = lambda p: p.z < apex - gL * abs(p.x - cxL) - .005 and -.16 < p.y < .13
    under = lambda p: p.x > cxL + .03 and p.z < zR - gR * abs(p.y) - .008
    gable(b, .175, .25, .195, .15, ax='y', at=(cxL, -.01), rows=5, tw=.049, seed=1, skip=under, caps=4, trim='#E9DDC4', og=.014, sag=.012, slip=.08, moss=.03)
    gable(b, .165, .20, .175, .11, ax='x', at=(.075, 0), rows=4, tw=.047, back=(2, .070), seed=2, skip=over, caps=3, sag=.010, slip=.08, moss=.04)
    # foundation stones and a place where the whitewash has come away
    stones(b, [(-.146 + .030 * i, -.137, 0) for i in range(5)] + [(.020 + .024 * i, -.102, 0) for i in (0, 5)] + [(-.157, -.10 + .05 * i, -math.pi / 2) for i in range(3)], .025, (ROCK, '#8E8B84', '#A39B8C'), r)
    F = At(cxL, -.1345, 0, 0, -.03); f = At(.0625, -.1005, 0, 0, -.03)
    for x, z, w, h in ((-.070, .168, .024, .012), (-.047, .176, .019, .011), (-.060, .154, .020, .012), (-.076, .182, .014, .010)): slab(b, F(x, z, -.001), rect(w, h, .004), .004, C('#A59A88'), **F.k, tint=jt(r), r=r, jit=.001)
    # the round tank window
    w = At(-.0725, -.1355, .096, 0, -.03); R = .045; pane(g, w(0, 0, .002), circ(R, 14), glow('#8FE3D2'), **w.k, edge=(.30, .62, .66)); frame(b, w(), circ(R, 14), .012, .012, C('#B98A3E', .45), **w.k)
    for i in range(6): a = TAU * (i + .5) / 6; blob(b, w(math.cos(a) * (R + .0065), math.sin(a) * (R + .0065), .012), .0032, C('#7A5424', .5))
    slab(b, w(0, -.034, .003), [(.034, .004), (.018, .009), (-.006, .006), (-.034, .003), (-.026, -.004), (-.012, -.009), (.012, -.009), (.026, -.004)], .006, C(SAND), **w.k)
    for x, h, s in ((-.024, .040, 1), (-.017, .028, -1), (.027, .032, 1)): stick(b, [w(x, -.032, .006), w(x + .004 * s, -.032 + h * .5, .008), w(x - .003 * s, -.032 + h, .007)], [.0034, .0042, .0012], C('#4E7A3C'), n=3)
    fish(b, w(.004, .011, .008), .034, '#E8743A', w.X, w.Y); fish(b, w(-.012, -.010, .007), .020, '#E3B34A', -w.X, w.Y, eye=False)
    turn(gl, [(R * .99, 0), (R * .75, .012), (0, .017)], glass('#CFF3EA'), w(0, 0, .006), n=10, rot=(math.pi / 2 - .03, 0, 0))
    # loft window under the gable, hoist beam and hook
    lw = At(cxL, -.1295, .236, 0, -.03); window(b, g, lw, .038, .044, fr='#E9DDC4', kind='arch', bars=(1, 1), sill=WOOD, r=r)
    stick(b, [(cxL, -.12, .300), (cxL + .002, -.178, .303)], [.0065, .0058], C(DWOOD), n=5); stick(b, [(cxL + .002, -.170, .300), (cxL + .002, -.171, .280)], .0022, C(ROPE), n=4); blob(b, (cxL + .003, -.171, .268), (.0095, .0095, .0125), C('#D8543A', .3), r=r, jit=.03, top=(1.6, 2.6, 2.6))
    # tide gauge board
    t = At(.003, -.139, 0, 0, -.02); slab(b, t(0, .088, 0), rect(.024, .172, .003), .007, C('#F4EFE2'), **t.k, mid=True)
    for i in range(9): z = .016 + i * .0178; s = -1 if i % 2 else 1; slab(b, t(s * .0050, z, .0065), rect(.0125, .0082, .0012), .0022, C(NAVY if i != 6 else RUST), **t.k, tint=jt(r, .08))
    blob(b, t(-.001, .118, .016), (.0085, .0075, .0085), C('#D8442E', .5), sub=1); stick(b, [t(-.001, .012, .013), t(-.001, .172, .013)], .0014, C(INK), n=4)
    # door and what stands by it
    d = At(.081, -.1005, 0, 0, -.02); pane(g, d(0, 0, .0004), arch(.060, .132, 6, .026), glow('#FFC98A'), **d.k); frame(b, d(), arch(.064, .134, 6, .027), .010, .009, C('#E9DDC4'), **d.k, open_=(8,), floor=0); slab(b, d(0, 0, 0), rect(.100, .020, .005, 0, .006), .034, C('#9A948A'), **d.k, mid=True)
    db, dg = Bag('door'), Bag('doorg'); door(db, dg, At(.081, -.1025, 0, 0, -.02), .063, .132, BLUE, port=LIT, planks=4, r=r); parts['door'] = ((.081 - .031, -.103, 0), [db, dg])
    for x, y in ((.118, -.117), (.131, -.119)): stick(b, [(x, y + .004, .024), (x, y + .003, .008), (x + .001, y - .006, .006)], [.0068, .0074, .0062], C('#D9A62E', .4), n=5)
    window(b, g, At(.133, -.1005, .098, 0, -.02), .028, .034, fr='#E9DDC4', bars=(1, 1), r=r, sill=WOOD)
    # a lamp in the corner
    stick(b, [(.032, -.100, .118), (.032, -.122, .124), (.032, -.128, .116)], .0026, C(INK), n=4, per=2); turn(b, [(.0085, .002), (.0095, .004), (.003, .012), (0, .013)], C(INK, .3), (.032, -.128, .106), n=7); turn(g, [(0, 0), (.006, .001), (.0075, .009), (.006, .016), (0, .017)], glow(LIT), (.032, -.128, .092), n=7)
    # bottle kiln at the side, pots drying on its shelf
    def kiln(b, g, big, x, y, s, h, col, seed, n):
        k = lathe('kiln', [(0, 0), (.053 * s, 0), (.058 * s, h * .09), (.059 * s, h * .20), (.050 * s, h * .36), (.032 * s, h * .53), (.0225 * s, h * .70), (.0208 * s, h * .97), (0, h * .97)], C(col), loc=(x, y, 0), dents=6, dent=.002, seg=28, seed=seed); k['wt'] = 1.2; big.append(k); at_ = lambda z: max(math.hypot(v.co.x - x, v.co.y - y) for v in k.data.vertices if abs(v.co.z - z) < .008); rr = random.Random(seed)
        prof = [(.056 * s, 0), (.0592 * s, h * .16), (.0535 * s, h * .32), (.0375 * s, h * .48), (.026 * s, h * .64), (.0215 * s, h * .80), (.0215 * s, h * .90)]; S = cone(x, y, prof)
        for i in range(n):
            u, v = rr.uniform(-.24, .24), rr.uniform(.05, .95); p, q = S(u, v), S(u, min(.99, v + .02)); X = (S(u + .01, v) - S(u - .01, v)).normalized(); slab(b, p - (p - V((x, y, p.z))).normalized() * .0015, rect(.017 * s, .0085, .002), .0032, C(col), X, (q - p), tint=(rr.choice((.72, 1.22, 1.35)),) * 3, r=rr, jit=.0006)
        for v in (.27, .63): z = h * v; q = at_(z); turn(b, [(q * 1.02 + .0008, -.005), (q * 1.02 + .0030, -.001), (q * 1.02 - .0024, .0048)], C(INK, .3), (x, y, z), n=11)
        a = At(x, y - .0555 * s, 0); pane(g, a(0, .004, .004), arch(.026 * s, .036 * s, 5), glow('#FFB060'), **a.k, edge=(1, .45, .2)); frame(b, a(0, .004, 0), arch(.026 * s, .036 * s, 5), .007, .009, C('#8C4630'), **a.k, open_=(7,), floor=0)
        for i in (-1, 0, 1): stick(b, [a(i * .007 * s, .002, .006), a(i * .007 * s, .034 * s, .006)], .0013, C(INK), n=4)
        turn(b, [(.0215 * s, -.030), (.0275 * s, -.022), (.0272 * s, -.004), (.021 * s, .001), (.015 * s, -.001), (0, -.010)], C(col), (x, y, h), n=8, r=rr, jit=.05, tints=[(1.1, 1.05, 1)] * 4 + [(.3, .25, .25), (.12, .1, .1)])
    kiln(b, g, big, .204, .020, 1.0, .425, '#BD6242', 5, 8)
    slab(b, (.166, -.080, .052), rect(.052, .018, .002), .005, C(WOOD), X=(1, 0, 0), Y=(0, 1, 0), mid=True)
    for x, c, s in ((.148, '#C9D6CF', .0095), (.167, '#6E95A6', .011)): pot(b, (x, -.081, .057), s, c, r=r, n=7)
    for x in (.146, .186): stick(b, [(x, -.084, 0), (x, -.080, .053)], .0035, C(DWOOD), n=4)
    parts = {'body': (None, big + [b, g, gl]), **parts}
    # up1: loft dormer
    if '1' in ups:
        u, ug, m = Bag('u1'), Bag('u1g'), []; m.append(wall('u1w', .070, .095, .052, C(WHITEWASH), (.083, -.052, .165), gab=.034, ax='y', dents=5, seed=11, cuts=6)); m[0]['wall'] = 0
        gable(u, .070, .095, .217, .036, ax='y', at=(.083, -.052), rows=2, tw=.036, seed=11, caps=2, oe=.010, og=.012, trim='#E9DDC4', sag=.004, flare=.003, cols=SLATES, capr=.007, back=None)
        window(u, ug, At(.083, -.0995, .200, 0, -.02), .036, .036, fr=BLUE, kind='rect', bars=(1, 1), r=r, box='#B4532F'); parts['up1'] = ((.083, -.052, .19), m + [u, ug])
    # up2: tank room
    if '2' in ups:
        u, ug, ul, m = Bag('u2'), Bag('u2g'), Bag('u2l'), []; x0, y0 = -.205, -.030; m.append(wall('u2w', .102, .150, .050, C(TEAL), (x0, y0, 0), dents=6, seed=12, cuts=7)); m[0]['wall'] = 0
        gable(u, .102, .150, .118, .058, ax='x', at=(x0, y0), rows=3, tw=.036, seed=12, caps=3, oe=.010, og=.008, cols=('#5E9A93', '#4F8A84', '#6CA69C'), cap=RUST, sag=.005, flare=.004, back=(1, .06), skip=lambda p: p.y < y0 - .02 and p.z < .152)
        for ang, x, y, hw in ((0, x0, y0 - .073, .094), (-math.pi / 2, x0 - .050, y0, .142)):
            a = At(x, y, .083, ang); pane(ug, a(0, 0, -.002), rect(hw, .066, .003), glow('#7FDCCB'), **a.k, edge=(.30, .66, .70)); n = 3 if ang == 0 else 3
            for i in range(n + 1): slab(u, a(hw * (i / n - .5), 0, -.001), rect(.0075 if i in (0, n) else .005, .070, .001), .007, C('#E9DDC4'), **a.k)
            for z in (-.034, .034): slab(u, a(0, z, -.001), rect(hw + .008, .008, .001), .008, C('#E9DDC4'), **a.k)
        a = At(x0, y0 - .074, .083)
        fish(u, a(-.020, .008, .003), .030, '#D8543A', a.X, a.Y); fish(u, a(.022, -.006, .003), .034, '#2F6E9E', -a.X, a.Y);
        for x, h in ((-.038, .036), (-.030, .050), (.004, .030), (.040, .022)): stick(u, [a(x, -.032, .002), a(x + .005, -.032 + h * .5, .004), a(x, -.032 + h, .003)], [.0032, .0040, .001], C('#4E7A3C'), n=3)
        S = slope((x0 - .052, y0 - .084, .112), (x0 + .050, y0 - .084, .112), (x0 - .052, y0 - .034, .152), (x0 + .050, y0 - .034, .152))
        for i in range(3):
            q = [S((i + .06) / 3, .05), S((i + .94) / 3, .05), S((i + .94) / 3, .95), S((i + .06) / 3, .95)]; ug.add([p + V((0, -.002, .0035)) for p in q], [(0, 1, 2, 3)], glow('#7FDCCB'), [(.5, .8, .8)] * 2 + [(.9, 1, 1)] * 2, V((0, -1, 1)))
        for i in range(4): stick(u, [S(i / 3, 0) + V((0, -.002, .004)), S(i / 3, 1.05) + V((0, -.002, .004))], .0036, C('#E9DDC4'), n=4)
        stick(u, [S(0, 0) + V((0, 0, .003)), S(1, 0) + V((0, 0, .003))], .0045, C('#E9DDC4'), n=5); ul.add([S(0, 0) + V((0, -.006, .008)), S(1, 0) + V((0, -.006, .008)), S(1, 1) + V((0, -.006, .008)), S(0, 1) + V((0, -.006, .008))], [(0, 1, 2, 3)], glass('#DFF7F0'), None, V((0, -1, 1)))
        parts['up2'] = ((x0 + .05, y0, .08), m + [u, ug, ul])
    # up3: the second kiln
    if '3' in ups:
        u, ug, m = Bag('u3'), Bag('u3g'), []; kiln(u, ug, m, .216, -.112, .78, .270, '#D08A4E', 9, 7); stick(u, [(.186, -.122, .128), (.216, -.132, .134), (.246, -.118, .127)], .0019, C(ROPE), n=4, per=3)
        for i, (x, c) in enumerate(((.203, '#6E95A6'), (.229, '#F4EFE2'))): turn(u, [(.0055, 0), (.0062, -.010), (.004, -.012), (0, -.011)], C(c, .5), (x, -.131, .131), n=7)
        parts['up3'] = ((.216, -.112, 0), m + [u, ug])
    # up4: roof garden
    if '4' in ups:
        u, m = Bag('u4'), []; x0, y0, z0, w_, d_ = .082, .012, .296, .128, .098
        for i in range(4): q = w_ * r.uniform(.98, 1.04) / 2; slab(u, (x0, y0 - d_ / 2 + d_ * (i + .5) / 4, z0 - .006), [(q, .0115), (-q, .0115), (-q, -.0115), (q, -.0115)], .008, C(WOOD), X=(1, 0, 0), Y=(0, 1, 0), tint=jt(r, .14), r=r, jit=.001, mid=i == 0)
        for x in (-1, 1): stick(u, [(x0 + x * .052, y0 - .044, z0 - .062), (x0 + x * .056, y0 - .046, z0 + .030)], .0042, C(DWOOD), n=5); stick(u, [(x0 + x * .058, y0 + .044, z0 - .01), (x0 + x * .058, y0 + .044, z0 + .032)], .0042, C(DWOOD), n=4)
        rope(u, [(x0 - .056, y0 - .046, z0 + .026), (x0, y0 - .049, z0 + .018), (x0 + .056, y0 - .046, z0 + .026)], .0024, n=4)
        soil = '#6B4A34'
        for x, y, w, d in ((-.026, -.030, .066, .024), (.044, -.020, .026, .044)):
            for q in ((x, y - d / 2, w, 0), (x - w / 2, y, d, -math.pi / 2)): a = At(x0 + q[0], y0 + q[1], z0 + .009, q[3]); slab(u, a(), rect(q[2], .018, .002), .004, C('#A4633C'), **a.k, tint=jt(r, .1))
            slab(u, (x0 + x, y0 + y, z0 + .010), rect(w * .96, d * .96, .003), .006, C(soil), X=(1, 0, 0), Y=(0, 1, 0))
        for i in range(5): x = -.052 + .0135 * i; blob(u, (x0 + x, y0 - .030 + r.uniform(-.004, .004), z0 + .022), (.0098, .008, .0095), C(('#7E9A48', LEAF)[i % 2]), r=r, jit=.22, tint=(.8, .8, .75), top=(1.15, 1.15, 1)); blob(u, (x0 + x + .002, y0 - .036, z0 + .032 + r.uniform(-.003, .003)), .0055, C((PINK, MUSTARD, '#C94F6D', '#F6F1E6', LILAC, MUSTARD)[i]), r=r)
        for i in range(2): blob(u, (x0 + .044, y0 - .032 + .021 * i, z0 + .021), (.0105, .0115, .009), C('#8FB04E'), r=r, jit=.2, top=(1.2, 1.2, 1.1), tint=(.8, .85, .7))
        for i, (x, l) in enumerate(((-.050, .034), (-.030, .024), (.040, .030))): stick(u, [(x0 + x, y0 - .044, z0 + .014), (x0 + x + .002, y0 - .057, z0 + .001), (x0 + x - .002, y0 - .054, z0 - l)], [.0048, .0048, .0016], C(LEAF), n=3)
        # skep and apple tree
        turn(u, [(.019, 0), (.0205, .008), (.0165, .010), (.0175, .018), (.0125, .0205), (.0115, .027), (0, .032)], C('#DDB057'), (x0 + .034, y0 + .026, z0 + .002), n=8); blob(u, (x0 + .034, y0 + .0065, z0 + .009), (.0045, .003, .004), C(INK))
        turn(u, [(.013, 0), (.0165, .010), (.0145, .021), (0, .019)], C(DWOOD), (x0 - .034, y0 + .024, z0 + .002), n=7); stick(u, [(x0 - .034, y0 + .024, z0 + .02), (x0 - .031, y0 + .023, z0 + .044), (x0 - .036, y0 + .024, z0 + .060)], [.0048, .0036, .003], C(DWOOD), n=5)
        for x, y, z, q, sb in ((-.033, .022, .078, .023, 2), (-.049, .014, .066, .0145, 1), (-.017, .016, .067, .015, 1)): blob(u, (x0 + x, y0 + y, z0 + z), (q, q, q * .85), C('#6F9440'), sub=sb, r=r, jit=.10, tint=(.72, .78, .66), top=(1.2, 1.15, 1))
        for x, y, z in ((-.050, .001, .068), (-.030, .000, .078), (-.041, .006, .092), (-.013, .003, .066)): blob(u, (x0 + x, y0 + y, z0 + z), .0052, C('#D23F2E', .5))
        parts['up4'] = ((x0, y0, z0), m + [u])
    # up5: lantern room
    if '5' in ups:
        u, ug, ul = Bag('u5'), Bag('u5g'), Bag('u5l'); x0, y0, z0 = cxL, -.035, .300
        turn(u, [(.049, .0), (.043, .052), (.047, .060), (.045, .067), (0, .068)], C('#E9DDC4'), (x0, y0, z0), n=8, ph=TAU / 16, tints=[(.3, .32, .36)] * 2 + [(1, 1, 1)] * 3); S = cone(x0, y0, [(.056, z0 + .004), (.050, z0 + .030), (.044, z0 + .056)]); tiles(u, S, 2, .045, SLATES, closed=True, seed=15, t=.0035, over=1.3)
        for i in range(8): a = TAU * (i + .5) / 8; q = V((math.cos(a) * .040, math.sin(a) * .040, 0)); stick(u, [V((x0, y0, z0 + .064)) + q, V((x0, y0, z0 + .128)) + q * .94], .0036, C(TEAL), n=3)
        turn(ul, [(.038, 0), (.0365, .062)], glass('#D8E8F8'), (x0, y0, z0 + .066), n=8, ph=TAU / 16)
        turn(u, [(.036, .126), (.050, .124), (.050, .131), (.032, .147), (.017, .165), (0, .176)], C('#5FA08C', .3), (x0, y0, z0), n=8, ph=TAU / 16)
        stick(u, [(x0, y0, z0 + .170), (x0, y0, z0 + .196)], .0022, C(INK), n=4); fish(u, (x0 + .002, y0, z0 + .204), .036, '#C98A3A', eye=False)
        # a jelly turning slowly in the dark tank
        turn(ug, [(.004, .030), (.017, .028), (.0185, .034), (.013, .046), (0, .050)], glow('#F0B8E8'), (x0, y0 - .004, z0 + .062), n=9, tints=[(.6, .5, .9), (.7, .5, .9), (.95, .8, 1), (1, 1, 1), (1, 1, 1)])
        for i in range(4): a = TAU * i / 4 + .4; stick(ug, [(x0 + math.cos(a) * .009, y0 - .004 + math.sin(a) * .009, z0 + .093), (x0 + math.cos(a) * .013, y0 - .004 + math.sin(a) * .013, z0 + .081), (x0 + math.cos(a) * .008, y0 - .004 + math.sin(a) * .008, z0 + .070)], [.0026, .0024, .001], glow('#D9A8F0'), n=3, tint=(.75, .6, 1))
        parts['up5'] = ((x0, y0, z0), [u, ug, ul])
    # up6: slipway and boat
    if '6' in ups:
        u = Bag('u6'); x0 = -.112; z = lambda y: .004 + max(0, (y + .310) * .17)
        for s in (-1, 1): stick(u, [(x0 + s * .021, -.142, z(-.142)), (x0 + s * .021, -.316, z(-.316))], .0055, C(DWOOD), n=5, tint=jt(r))
        for i in range(6): y = -.150 - .031 * i; slab(u, (x0 + r.uniform(-.002, .002), y, z(y) + .002), rect(.074 * r.uniform(.92, 1.08), .0125, .002), .006, C('#9A7650'), X=(1, 0, 0), Y=(0, 1, .17), tint=jt(r, .16), r=r, jit=.001)
        hull(u, .142, .062, .032, ['#2F6E9E', '#F4EFE2', '#E3B34A'], M=Matrix.Translation((x0, -.232, z(-.232) + .012)) @ Euler((.17, .05, .10)).to_matrix().to_4x4(), strakes=3, gun='#B4532F', r=r)
        for y, q in ((-.205, .026), (-.255, .022)): slab(u, (x0, y, z(y) + .037), rect(q * 2, .011, .002), .004, C(WOOD), X=(1, 0, .05), Y=(-.1, 1, .17))
        for s in (-1, 1): stick(u, [(x0 + s * .012, -.170, z(-.17) + .043), (x0 + s * .017, -.285, z(-.285) + .048)], .0024, C('#C79A62'), n=4); slab(u, (x0 + s * .0175, -.292, z(-.292) + .048), rect(.010, .022, .003), .003, C('#D8543A'), X=(1, 0, 0), Y=(0, 1, .1))
        for s in (-1, 1): stick(u, [(x0 + s * .034, -.150, 0), (x0 + s * .033, -.150, .040)], .0045, C(DWOOD), n=5)
        stick(u, [(x0 - .037, -.150, .032), (x0 + .037, -.150, .032)], .0075, C(ROPE), n=6); stick(u, [(x0 + .040, -.150, .032), (x0 + .043, -.150, .046)], .002, C(INK), n=4); stick(u, [(x0, -.156, .034), (x0, -.168, z(-.168) + .030)], .0018, C(ROPE), n=4)
        parts['up6'] = ((x0, -.23, 0), [u])
    return make('tideHouse', parts, 7000, warp=W, dirt=grime(.05))


# ================================================================ more shared bits
def hip(bag, w, d, z, rise, oe=.018, at=(0, 0), rows=5, tw=.042, cols=TERRAS, seed=0, sag=.004, flare=.012, top=.004, cap=RUST, capr=.0075, under=DWOOD, shape='slate', drop=.5, back=None, skip=None, **k):
    """a four-sided roof rising to a point (or a short ridge: top=(half x, half y))"""
    cx, cy = at; hx, hy = w / 2 + oe, d / 2 + oe; ze = z - oe * rise / (min(w, d) / 2) * drop; tx, ty = top if isinstance(top, tuple) else (top, top); zr = z + rise
    P = [V((cx - hx, cy - hy, ze)), V((cx + hx, cy - hy, ze)), V((cx + hx, cy + hy, ze)), V((cx - hx, cy + hy, ze))]; T_ = [V((cx - tx, cy - ty, zr)), V((cx + tx, cy - ty, zr)), V((cx + tx, cy + ty, zr)), V((cx - tx, cy + ty, zr))]; out = []
    for i in range(4):
        S = slope(P[i], P[(i + 1) % 4], T_[i], T_[(i + 1) % 4], sag, flare); out.append(S); board(bag, S, 3, 3, C(under)); rr, tt = back if back and i == 2 else (rows, tw); tiles(bag, S, rr, tt, cols, seed=seed * 5 + i, shape=shape, skip=skip, **k)
    if cap:
        r = random.Random(seed)
        for i, S in enumerate(out):
            if i == 3 and back: pass
            for j in range(3): a, b = S(0, j / 3), S(0, (j + 1) / 3 + .02); o = V((a.x - cx, a.y - cy, 0)).normalized() * .001 + V((0, 0, .002)); stick(bag, [a + o, b + o], [capr * 1.12, capr * .86], C(cap), n=5, cap=.3, tint=jt(r))
    return out


def awning(b, S, n, cols, drop=.012, r=None, gloss=0.0):
    """striped cloth: puffed stripes with a scalloped hem. S(u, 0) is the hem edge, S(u, 1) the wall"""
    r = r or random.Random(3)
    for i in range(n):
        a, c = i / n, (i + 1) / n; m = (a + c) / 2; X = (S(c, 0) - S(a, 0)); up = V((0, 0, 1)); vs = []
        for v in (1, .5, 0): vs += [S(a, v), S(m, v) + up * .0022, S(c, v)]
        out = (S(m, 0) - S(m, .5)).normalized(); dn = V((0, 0, -drop * r.uniform(.9, 1.15))) + out * drop * .12
        vs += [S(a, 0) + dn * .55, S(m, 0) + dn * 1.15 + out * .001, S(c, 0) + dn * .55]; fs = [(q * 3 + j, q * 3 + j + 3, q * 3 + j + 4, q * 3 + j + 1) for q in range(3) for j in range(2)]
        N = X.cross(S(m, 1) - S(m, 0)); b.add(vs, fs, C(cols[i % len(cols)], gloss), [jt(r, .05)] * 9 + [(.86, .84, .84)] * 3, N)


def gull(b, p, s, ang=0.0, r=None):
    """a herring gull at rest, about 70 triangles"""
    M = Matrix.Translation(p) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Scale(s, 4); i0 = len(b.v); w, g = C('#F6F1E6'), C('#8FA0AC')
    turn(b, [(0, -.62), (.17, -.38), (.31, 0), (.25, .30), (0, .50)], w, (0, 0, .42), n=6, rot=(math.pi / 2 + .25, 0, 0)); blob(b, (0, -.42, .80), .21, w, sub=1)
    for q in (-1, 1): b.add([(q * .20, -.28, .56), (q * .33, .05, .60), (q * .10, .85, .50), (q * .30, .05, .32), (q * .06, .1, .74)], [(0, 1, 4), (1, 2, 4), (0, 3, 1), (3, 2, 1)], g, [(1, 1, 1)] * 2 + [(.3, .3, .34)] + [(1, 1, 1)] * 2, V((q, 0, .5))); stick(b, [(q * .1, 0, .16), (q * .11, 0, 0)], .035, C('#E8963C'), n=3); blob(b, (q * .13, -.56, .86), .045, C(BLACK, .9))
    turn(b, [(.075, 0), (.06, .14), (0, .25)], C('#EFA63A', .3), (0, -.58, .77), n=4, rot=(math.pi / 2 - .15, 0, 0)); b.v[i0:] = [M @ q for q in b.v[i0:]]


def barnacles(b, spots, r, s=.006):
    for p, N in spots:
        q = s * r.uniform(.7, 1.3); R = V((0, 0, 1)).rotation_difference(V(N).normalized()).to_euler(); turn(b, [(q, -q * .2), (q * .5, q * .8), (q * .22, q * .5), (0, q * .3)], C('#E9E0CC'), p, n=5, rot=R, r=r, jit=.12, tints=[(1, 1, 1), (1, 1, 1), (.4, .38, .36), (.3, .28, .28)])


def spots(o, n, r, ok=lambda p, N: True):
    """n random places on a finished big form, with the way they face"""
    vs = [(v.co.copy(), v.normal.copy()) for v in o.data.vertices if ok(v.co, v.normal)]; return [r.choice(vs) for _ in range(n)] if vs else []


def lantern(b, g, p, s=1.0, hook=True, lit=LIT, col=INK):
    """a small hanging lamp; p is the hook"""
    p = V(p)
    if hook: stick(b, [p, p + V((0, 0, -.008 * s))], .0014 * s ** .5, C(col), n=3)
    turn(b, [(.0092 * s, -.012 * s), (.0100 * s, -.0095 * s), (0, -.004 * s)], C(col, .3), p, n=6); turn(g, [(.0066 * s, -.0235 * s), (.0074 * s, -.018 * s), (.0062 * s, -.0115 * s)], glow(lit), p, n=6, tints=[(1, .7, .4), (1, 1, 1), (1, .8, .5)]); turn(b, [(.0082 * s, -.0265 * s), (.0082 * s, -.0225 * s), (0, -.022 * s)], C(col, .3), p, n=6)


def barrel(b, p, s, col=WOOD, hoop=INK, n=9, rot=(0, 0, 0), water=False, r=None):
    turn(b, [(s * .40, 0), (s * .50, s * .30), (s * .52, s * .55), (s * .49, s * .80), (s * .41, s * 1.08), (s * .34, s * 1.07), (s * .33, s * .98), (0, s * .98)], C(col), p, n=n, rot=rot, r=r or random.Random(int(s * 9999)), jit=.02, tints=[(.75, .75, .75), (.95, .95, .95), (1, 1, 1), (1, 1, 1), (1.05, 1.05, 1.05), (1, 1, 1), (.5, .5, .5), (.7, 1.3, 1.6) if water else (.8, .78, .75)])
    R = Euler(rot).to_matrix()
    for z, q in ((.22, .475), (.82, .485)): turn(b, [(s * q + .001, -s * .045), (s * (q + .025), 0), (s * q - .001, s * .05)], C(hoop, .3), V(p) + R @ V((0, 0, s * z)), n=n, rot=rot)


# ================================================================ the four cottages
def houseA():
    """pink, tall front gable, dark slates, a cat in the round window, lobster floats by the door"""
    r = random.Random(21); b, g = Bag('a'), Bag('ag'); big = []; w, d, h = .205, .19, .200; y = -d / 2
    big.append(wall('w', w, d, h, C('#E08C86'), gab=.122, ax='y', dents=30, seed=21, wt=1.5)); big.append(wall('plinth', w * 1.03, d * 1.03, .020, C('#A8746E'), cuts=5, tx=1, ty=1, seed=5, wt=.5))
    gable(b, w, d, h, .135, ax='y', rows=6, tw=.040, cols=DARKS, seed=21, oe=.020, og=.022, trim=CREAM, cap='#6A4A52', caps=6, sag=.012, flare=.012, slip=.10, patch=(.05, '#8E7B9A'), moss=.04)
    chimney(big, b, (.052, .035, .24), .040, .125, '#A85A44', pots=2, r=r, tilt=(.10, .02), bricks=7)
    f = lambda x, z: At(x, y * (1 - .05 * min(1, z / h)) - .0006, z, 0, -.03)
    door(b, g, f(-.050, 0), .050, .105, '#2F5E5A', port=LIT, r=r, case=CREAM, step='#9C948A', planks=3)
    window(b, g, f(.042, .070), .054, .052, sill='#8A5A4A', r=r, box=TEAL, shut=None); window(b, g, f(-.048, .163), .036, .042, sill=CREAM, r=r, shut='#8C4A52'); window(b, g, f(.046, .163), .036, .042, sill=CREAM, r=r, shut='#8C4A52')
    q = f(0, .250); window(b, g, q, .046, .046, kind='round', bars=(0, 0), r=r, fw=.008)
    blob(b, q(.002, -.012, .004), (.0085, .003, .0095), C(INK), r=r); blob(b, q(-.001, .001, .004), (.0066, .003, .006), C(INK)); [b.add([q(x - .003, .004, .005), q(x + .003, .004, .005), q(x + e, .011, .005)], [(0, 1, 2)], C(INK), None, q.N) for x, e in ((-.005, -.001), (.003, .001))]; stick(b, [q(.008, -.018, .004), q(.016, -.014, .005), q(.015, -.004, .005)], .0018, C(INK), n=3)
    for i, (c, z) in enumerate((('#D8543A', .128), ('#E3B34A', .108), ('#3E7E9E', .086))): float_(b, (-.100 + .003 * i, y - .010, z), .0105, c, r=r, tilt=(.1, .15 * (i - 1), 0))
    stick(b, [(-.097, y - .004, .150), (-.097, y - .012, .070)], .002, C(ROPE), n=3); hood = slope((-.086, y - .034, .112), (-.014, y - .034, .112), (-.084, y + .002, .136), (-.016, y + .002, .136)); board(b, hood, 2, 1, C(DWOOD)); tiles(b, hood, 2, .026, DARKS, seed=4, t=.0036)
    for x in (-.080, -.020): stick(b, [(x, y - .001, .092), (x, y - .026, .112)], .0036, C(CREAM), n=4)
    barrel(b, (.086, y - .022, 0), .040, '#7E6248', water=True, r=r); stick(b, [(.108, y - .012, .185), (.110, y - .012, .10), (.095, y - .018, .048)], .0042, C('#7A8A86'), n=5)
    pot(b, (-.090, y - .020, 0), .013, '#C6703E', r=r, plantc=(LEAF, '#8FA04E'), flowers=(MUSTARD, '#F6F1E6'))
    return make('houseA', [*big, b, g], 4600, warp=bent(kx=-.045, tw=.12, bend=.06, wob=.006, seed=21), dirt=grime(.06))


def houseB():
    """mustard and plum, long and low, two chimneys that disagree, a side shed, fish drying under the eave"""
    r = random.Random(22); b, g = Bag('b'), Bag('bg'); big = []; w, d, h = .225, .19, .150; y = -d / 2; X0 = -.028
    big.append(wall('w', w, d, h - .004, C('#DDA83E'), (X0, 0, 0), gab=.115, ax='x', dents=30, seed=22, wt=1.5)); big.append(wall('s', .078, .15, .088, C('#B9854A'), (.112, .010, 0), dents=8, seed=23, tx=.98, cuts=8, wt=.8))
    gable(b, w, d, h, .125, ax='x', at=(X0, 0), rows=5, tw=.043, back=(3, .06), cols=PLUMS, seed=22, oe=.018, og=.012, cap='#4E3A50', caps=5, sag=.016, flare=.010, slip=.09, patch=(.05, '#B0708A'), moss=.03)
    S = slope((.066, -.082, .090), (.164, -.082, .090), (.066, .090, .150), (.164, .090, .150), .004, .004); board(b, S, 3, 2, C(DWOOD)); tiles(b, S, 4, .034, ('#8A7A6A', '#7A6C5E', '#9A8A76', '#6E6458'), seed=8, slip=.12)
    chimney(big, b, (-.108, .018, .215), .042, .105, '#A85A44', pots=2, r=r, tilt=(-.08, 0), bricks=6); chimney(big, b, (.058, .012, .225), .034, .085, '#B4694E', pots=1, r=r, tilt=(.14, .03), bricks=5, potc='#D8B06A')
    f = lambda x, z: At(X0 + x, y * (1 - .05 * min(1, z / h)) - .0006, z, 0, -.03)
    door(b, g, f(.004, 0), .048, .102, '#7A3B4E', port=LIT, r=r, case='#F1E4C6', step='#9C948A', planks=3)
    for x, bx in ((-.070, '#3E7E78'), (.074, None)): window(b, g, f(x, .072), .044, .046, fr='#F1E4C6', sill='#7A5A3A', r=r, shut='#3E7E78' if x < 0 else None, box='#7A3B4E' if x > 0 else None)
    for i, (x, c) in enumerate(((-.092, '#8FA9B4'), (-.072, '#C9B08A'), (-.052, '#7F98A6'), (.034, '#C08A6A'), (.052, '#8FA9B4'))): p = f(x, .112 + r.uniform(-.002, .002)); fish(b, p(0, 0, .012), .024 + r.uniform(-.003, .003), c, X=(.1, 0, 1), Y=(1, 0, -.1), eye=False)
    rope(b, [f(-.104, .130)(0, 0, .010), f(-.05, .126)(0, 0, .013), f(.02, .128)(0, 0, .013), f(.066, .126)(0, 0, .012)], .0018, per=1)
    # eyebrow dormer
    big.append(wall('dm', .050, .06, .040, C('#DDA83E'), (X0 + .050, -.050, .165), gab=.024, ax='y', dents=2, cuts=5, seed=3, wt=.5)); gable(b, .050, .06, .205, .026, ax='y', at=(X0 + .050, -.052), rows=2, tw=.034, seed=33, cols=PLUMS, caps=2, oe=.010, og=.010, trim='#F1E4C6', cap='#4E3A50', capr=.006, sag=.002, flare=.002); window(b, g, At(X0 + .050, -.0815, .188), .026, .028, fr='#F1E4C6', r=r)
    # side shed: stable door, crab pots stacked, broom
    a = At(.116, -.0665, 0); slab(b, a(0, .036, 0), rect(.046, .070, .004), .005, C('#4F7D80'), **a.k, tint=(.8, .8, .8)); [slab(b, a(-.0165 + .011 * i, .036, .003), rect(.0095, .066, .001), .004, C('#4F7D80'), **a.k, tint=jt(r)) for i in range(4)]; slab(b, a(0, .036, .006), rect(.042, .006, .001), .003, C(INK), **a.k)
    crate(b, (.146, -.098, 0), .034, .028, .024, r=r); crate(b, (.143, -.096, .025), .030, .026, .020, col='#A98458', rot=.25, r=r); stick(b, [(.082, -.080, 0), (.088, -.072, .088)], .0026, C(WOOD), n=4); turn(b, [(.009, 0), (.008, .012), (.003, .022), (0, .023)], C('#D9B25A'), (.0815, -.0805, 0), n=6)
    return make('houseB', [*big, b, g], 4800, warp=bent(kx=.03, tw=-.10, bend=-.03, wob=.007, seed=22), dirt=grime(.055))


def houseC():
    """pale blue, tall and thin, a witch's hat of terracotta, a balcony with a towel over it"""
    r = random.Random(23); b, g = Bag('c'), Bag('cg'); big = []; w, d, h = .172, .165, .245; y = -d / 2
    big.append(wall('w', w, d, h - .022, C('#8FB4C4'), dents=34, seed=24, wt=1.6, tx=.90, ty=.90, belly=.03)); big.append(wall('plinth', w * 1.05, d * 1.05, .024, C('#7D8A92'), cuts=5, tx=1, ty=1, seed=5, wt=.5))
    hip(b, w * .92, d * .92, h, .125, oe=.026, rows=6, tw=.036, cols=TERRAS, seed=23, flare=.026, sag=.004, cap='#8E3E28', shape='scale', back=(4, .05), patch=(.05, '#D99A6A'), t=.0044, slip=.05, light=.14)
    stick(b, [(0, 0, h + .118), (0, 0, h + .132)], [.010, .006], C('#8E3E28'), n=6); blob(b, (0, 0, h + .140), .0085, C(MUSTARD, .5), sub=1)
    c = block('stack', (.094, .015, 0), (.040, .048, .30), C('#B4694E'), tx=.72, ty=.72, dents=10, dent=.003, cuts=9); c['wt'] = 1.0; big.append(c); chimney(big, b, (.092, .015, .285), .030, .075, '#B4694E', pots=1, r=r, tilt=(.08, 0), bricks=3)
    for i in range(7): z = .03 + .036 * i; k = 1 - .28 * z / .30; slab(b, (.094 + r.uniform(-.008, .008) * k, .015 - .0243 * k, z), rect(.014, .009, .002), .003, C('#B4694E'), tint=(r.choice((.74, 1.25)),) * 3, r=r, jit=.0008)
    f = lambda x, z: At(x, y * (1 - .10 * min(1, z / h)) * (1 + .03 * math.sin(math.pi * min(1, z / h))) - .0006, z, 0, -.034)
    door(b, g, f(-.036, 0), .046, .100, '#C65D3C', port=LIT, r=r, case='#F1E8D4', step='#8F9296', planks=3); window(b, g, f(.038, .066), .042, .046, fr='#F1E8D4', sill='#5F7F8E', r=r, shut='#3F6E86')
    # balcony with a door-window behind
    window(b, g, f(-.004, .158), .046, .056, fr='#F1E8D4', kind='arch', r=r, bars=(1, 1)); yb = y - .012
    slab(b, (-.004, yb, .122), rect(.100, .040, .003), .007, C(WOOD), X=(1, 0, 0), Y=(0, 1, 0), mid=True)
    for x in (-.048, -.026, -.004, .018, .040): stick(b, [(x, yb - .017, .124), (x + r.uniform(-.002, .002), yb - .017, .152)], .0028, C('#F1E8D4'), n=4)
    stick(b, [(-.054, yb - .017, .152), (-.004, yb - .018, .1505), (.046, yb - .017, .153)], .0036, C('#F1E8D4'), n=4)
    for x in (-.044, .036): stick(b, [(x, y + .002, .096), (x, yb - .012, .120)], .0042, C(WOOD), n=4)
    for i in range(3): c_ = ('#E3B34A', '#F6F1E6', '#E3B34A')[i]; b.add([(.006 + .009 * i, yb - .0175, .1575), (.0145 + .009 * i, yb - .0175, .1575), (.0145 + .009 * i, yb - .0235, .150), (.006 + .009 * i, yb - .0235, .150), (.0145 + .009 * i, yb - .0225, .122 + .002 * i), (.006 + .009 * i, yb - .0225, .121 + .002 * i)], [(0, 3, 2, 1), (3, 5, 4, 2)], C(c_), None, V((0, -1, .3)))
    a = At(-w / 2 * .95, 0, .15, -math.pi / 2, -.05); window(b, g, a, .034, .042, fr='#F1E8D4', r=r, sill='#5F7F8E')
    coil(b, f(.074, .100)(0, 0, .002), .014, turns=2, seed=2); gull(b, (.092, .015, .378), .030, .5, r)
    for x, s_, c in ((.052, .012, '#C6703E'), (.074, .0095, '#E9DDC4')): pot(b, (x, y - .016, 0), s_, c, r=r, plantc=(LEAF, '#7E9A48'), flowers=(PINK, '#C94F6D'))
    return make('houseC', [*big, b, g], 4900, warp=bent(kx=.055, tw=.16, bend=-.10, wob=.006, seed=23), dirt=grime(.06))


def houseD():
    """cream and beams under a thick thatch, low as a loaf, hollyhocks up the front"""
    r = random.Random(24); b, g = Bag('d'), Bag('dg'); big = []; w, d, h = .240, .190, .150; y = -d / 2; straw = ('#CDB071', '#B99A5C', '#DCC48A', '#A88A52', '#C4A868')
    big.append(wall('w', w, d, h, C('#EFE0BE'), gab=.125, ax='x', dents=30, seed=26, wt=1.4))
    k = w / 2 + .026; hy = d / 2 + .026; zr = h + .150; ze = h - .020
    A = slope((-k, -hy, ze), (k, -hy, ze), (-k * .86, 0, zr), (k * .86, 0, zr), .012, -.012); B = slope((k, hy, ze), (-k, hy, ze), (k * .86, 0, zr), (-k * .86, 0, zr), .012, -.012)
    for i, S in enumerate((A, B)): board(b, S, 5, 3, C('#9A7C46'), off=-.001, th=.022, under=True); tiles(b, S, 4 if i == 0 else 2, .0165 if i == 0 else .040, straw, seed=40 + i, t=.0062, over=1.5, slip=.0, light=.17, gap=.0, shape='slate', skip=(lambda p: abs(p.x + .045) < .036 and p.z < .188 and p.y < 0) if i == 0 else None)
    ridge(b, A, 7, .0125, C('#B08E52'), 9)
    for i in range(7): u0, u1 = i / 7 + .01, (i + 1) / 7 - .01; stick(b, [A(u0, .90 - .09 * (i % 2)) + V((0, -.006, .007)), A(u1, .81 + .09 * (i % 2)) + V((0, -.006, .007))], .0024, C('#7A5A2C'), n=3)
    # eyebrow window lifting the thatch
    c = ell('brow', (-.045, -.070, .176), (.052, .056, .039), C('#C8AC6E'), dents=7, dent=.003, dr=.012, lump=.003, rot=(-.30, 0, 0)); c['wt'] = .9; big.append(c); window(b, g, At(-.045, -.130, .166, 0, -.10), .046, .032, fr=CREAM, bars=(2, 0), r=r, kind='rect', fw=.006)
    chimney(big, b, (.084, .022, .225), .044, .110, '#8E8B84', pots=1, r=r, tilt=(.06, 0), bricks=8, potc='#C4603A', capc='#A39B8C')
    f = lambda x, z: At(x, y * (1 - .05 * min(1, z / h)) - .0006, z, 0, -.03); bm = '#6B4A34'
    for x0, z0, x1, z1 in ((-.115, .004, -.114, .13), (-.040, .004, -.042, .13), (.018, .004, .020, .13), (.114, .004, .113, .13), (-.116, .112, .116, .114), (.022, .050, .112, .052)):
        p, q = f(x0, z0)(0, 0, .001), f(x1, z1)(0, 0, .001); D = q - p; slab(b, (p + q) / 2, rect(.0095, D.length, .001), .0055, C(bm), X=D.cross(V((0, -1, 0))) * -1, Y=D, tint=jt(r, .12), r=r, jit=.0012)
    door(b, g, f(-.010, 0), .046, .100, '#3F76A0', head='arch', port=None, r=r, case='#6B4A34', step='#9C948A', planks=3); slab(b, f(-.010, .070)(0, 0, .007), [(0, -.005), (.006, .001), (.0045, .006), (0, .003), (-.0045, .006), (-.006, .001)], .003, C('#C94F6D', .3), **f(0, 0).k)
    window(b, g, f(.066, .082), .056, .042, fr=CREAM, bars=(2, 1), sill=bm, r=r, box='#8A5A3A'); window(b, g, f(-.078, .070), .040, .042, fr=CREAM, sill=bm, r=r)
    for i, (x, hh) in enumerate(((.034, .075), (.046, .060), (-.034, .066))):       # hollyhocks
        stick(b, [(x, y - .008, 0), (x + .002, y - .010, hh)], .0022, C('#5F7F3C'), n=3); [blob(b, (x + r.uniform(-.003, .003), y - .013, hh * k_), .0062 - .0035 * (k_ - .45), C(('#E58F86', '#C94F6D', '#F1D9D2')[(i + j) % 3]), r=r) for j, k_ in enumerate((.45, .62, .78, .93, 1.05))]; blob(b, (x, y - .010, .012), (.011, .009, .010), C(LEAF), r=r, jit=.14)
    stick(b, [(.098, y - .014, .0), (.104, y - .010, .012)], .0055, C('#C9A15A'), n=5); fence = -.150
    for i in range(3): stick(b, [(-.125 + .002 * i, y - .012 - .020 * i, 0), (-.126 + .002 * i, y - .012 - .020 * i, .034 + r.uniform(-.004, .004))], .0042, C('#A98458'), n=4)
    for z in (.013, .026): stick(b, [(-.124, y - .008, z), (-.121, y - .058, z + .001)], .003, C('#B99468'), n=4)
    plant(b, (.112, y - .022, 0), .024, r, flowers=(LILAC, '#F6F1E6'), n=5)
    return make('houseD', [*big, b, g], 4900, warp=bent(kx=-.02, tw=.10, bend=0, wob=.007, seed=24), dirt=grime(.055))


# ================================================================ where the neighbors live
def lighthouse():
    """Wick's. White and rust, leaning, a hut at its foot with his saucepan lid by the door and a bell rope that rings nothing"""
    r = random.Random(31); b, g, gl = Bag('l'), Bag('lg'), Bag('lgl'); big = []; X0, Y0 = -.050, .012
    prof = [(0, 0), (.094, 0), (.0935, .025), (.082, .10), (.0705, .25), (.0615, .42), (.0545, .58), (.0495, .72), (.0485, .770), (0, .770)]
    big.append(lathe('tower', prof, C('#F1E8D6'), loc=(X0, Y0, 0), seg=44, per=8, dents=40, dent=.0036, dr=.022, lump=.0024, freq=22)); big[0]['wall'] = 1; big[0]['wt'] = 1.5; T_ = cone(X0, Y0, prof[1:-1])
    def rad(z):
        for (r0, z0), (r1, z1) in zip(prof[1:-1], prof[2:-1]):
            if z0 <= z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return prof[-2][0]
    for k, (z0, z1) in enumerate(((.105, .205), (.330, .425), (.545, .630))):       # painted by hand, not by ruler
        n = 22; vs, tt = [], []; tn = jt(r, .05)
        for zz, o, s_ in ((z0, -.0005, -1), (z0 + .004, .0032, -1), ((z0 + z1) / 2, .0040, 0), (z1 - .004, .0032, 1), (z1, -.0005, 1)):
            for i in range(n):
                a = TAU * i / n; w = noise.noise(V((math.cos(a) * 1.6, math.sin(a) * 1.6, k * 4 + s_ * 2))) * .016 + (r.uniform(-.004, .002) if s_ < 0 else 0); z = zz + w * abs(s_); q = rad(z) + o; vs.append((X0 + math.cos(a) * q, Y0 + math.sin(a) * q, z)); tt.append(jt(r, .06))
        b.add(vs, [(j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i) for j in range(4) for i in range(n)], C(RUST), tt)
    on = lambda ang, z: At(X0 + rad(z) * math.sin(ang), Y0 - rad(z) * math.cos(ang), z, ang, -.05)
    for ang, z in ((-.35, .270), (.42, .478), (-.25, .690)): window(b, g, on(ang, z), .030, .044, fr='#8A9298', kind='arch', bars=(1, 1), sill='#8A9298', r=r, fw=.007)
    # balcony
    turn(b, [(.050, .742), (.0560, .748), (.072, .770), (.081, .773), (.082, .785), (.050, .787)], C(DROCK), (X0, Y0, 0), n=16, r=r, jit=.015)
    for i in range(10): a = TAU * i / 10 + .16; c, s_ = math.cos(a), math.sin(a); stick(b, [(X0 + c * .076, Y0 + s_ * .076, .782), (X0 + c * .078, Y0 + s_ * .078, .834)], .0030, C(NAVY), n=4, tint=jt(r))
    for z, q, rr in ((.834, .078, .0036), (.808, .077, .0024)): stick(b, [(X0 + math.cos(TAU * i / 14) * q, Y0 + math.sin(TAU * i / 14) * q, z + r.uniform(-.0015, .0015)) for i in range(15)], rr, C(NAVY), n=4, loop=True)
    float_(b, (X0 - .052, Y0 - .066, .806), .0105, '#E3B34A', r=r); coil(b, (X0 + .036, Y0 - .076, .810), .013, seed=5)
    # lantern house
    turn(b, [(.043, .785), (.041, .812), (.044, .816), (.044, .822), (0, .822)], C('#F1E8D6'), (X0, Y0, 0), n=12); turn(gl, [(.0385, .820), (.0385, .900)], glass('#FFF3D8'), (X0, Y0, 0), n=12)
    for i in range(6): a = TAU * (i + .5) / 6; stick(b, [(X0 + math.cos(a) * .0390, Y0 + math.sin(a) * .0390, .818), (X0 + math.cos(a) * .0390, Y0 + math.sin(a) * .0390, .902)], .0030, C(NAVY), n=4)
    big.append(lathe('cap', [(0, .898), (.048, .898), (.053, .902), (.050, .910), (.034, .932), (.017, .954), (.009, .966), (0, .968)], C(RUST), loc=(X0, Y0, 0), dents=9, dent=.0024, dr=.013, seg=28)); big[-1]['wt'] = 1.1
    blob(b, (X0, Y0, .975), .0105, C(MUSTARD, .5), sub=1); stick(b, [(X0, Y0, .98), (X0, Y0, 1.062)], .0028, C(INK), n=4)
    # weather vane: a lobster claw
    for q, sg in (([(-.030, 0, 1.040), (-.008, 0, 1.042), (.008, 0, 1.046)], (.0035, .0045, .0075)), ([(.006, 0, 1.046), (.020, 0, 1.058), (.036, 0, 1.054)], (.0085, .0095, .0022)), ([(.006, 0, 1.044), (.020, 0, 1.032), (.034, 0, 1.040)], (.0070, .0062, .0018))): stick(b, [(X0 + x * 1.15, Y0, z + .027) for x, _, z in q], sg, C('#D8442E', .3), n=5)
    # the lamp: it turns, one bright eye each way and a brass back
    lb, lg = Bag('lamp'), Bag('lampg'); P = (X0, Y0, .860); turn(lg, [(0, -.026), (.0135, -.025), (.0165, -.012), (.0165, .012), (.0135, .025), (0, .026)], glow('#FFE9B8', 2), P, n=10)
    for s_ in (-1, 1):
        a = At(X0, Y0 + s_ * .0165, .860, 0 if s_ < 0 else math.pi); frame(lb, a(), circ(.0165, 10), .005, .007, C('#C99A3E', .6), **a.k); turn(lg, [(.0165, 0), (.011, .006), (0, .0085)], glow('#FFF6DC', 2), a(0, 0, .001), n=10, rot=(math.pi / 2, 0, 0 if s_ < 0 else math.pi))
        stick(lb, [(X0 + s_ * .0185, Y0, .834), (X0 + s_ * .0195, Y0, .886)], .0042, C('#C99A3E', .6), n=4)
    turn(lb, [(.020, -.036), (.020, -.029), (0, -.027)], C('#C99A3E', .6), P, n=8); turn(lb, [(.0165, .027), (.012, .033), (0, .034)], C('#C99A3E', .6), P, n=8)
    # keeper's hut
    hx, hw, hd, hh = .100, .112, .118, .098; y = -.012 - hd / 2; big.append(wall('hut', hw, hd, hh, C('#EFE4CE'), (hx, -.012, 0), gab=.062, ax='x', dents=12, seed=32, cuts=9, wt=.9))
    A, B = gable(b, hw, hd, hh, .062, ax='x', at=(hx, -.012), rows=4, tw=.034, back=(2, .05), cols=DARKS, seed=31, oe=.014, og=.010, caps=4, sag=.007, flare=.005, cap='#8E3E28', slip=.10, moss=.08, skip=lambda p: math.hypot(p.x - X0, p.y - Y0) < rad(p.z) - .006)
    chimney(big, b, (.128, .010, .128), .032, .066, '#9A8F84', pots=1, r=r, tilt=(.10, 0), bricks=4); f = lambda x, z: At(x, y, z, 0, -.02)
    door(b, g, f(.118, 0), .042, .084, '#C8412C', port=LIT, r=r, case='#8A9298', step='#8A8F94', planks=3); window(b, g, f(.070, .054), .030, .032, fr='#F1E8D6', sill='#8A5A4A', r=r)
    a = f(.1555, .055); a = At(.1565, -.045, .052, math.pi / 2 - .5)      # saucepan lid and spoon, ready for the turn of the tide
    a = f(.0945, .066); turn(b, [(.0135, 0), (.0140, .0022), (.008, .0050), (0, .0058)], C('#B9C4C8', .6), a(0, 0, .002), n=9, rot=(math.pi / 2, 0, 0)); blob(b, a(0, 0, .0095), .0036, C(INK, .5)); stick(b, [a(.0, .018, .003), a(0, .012, .003)], .0016, C(ROPE), n=3)
    stick(b, [(.088, y - .006, .040), (.098, y - .005, .014)], .0020, C('#A98458'), n=4)
    # the bell rope: down from the balcony, over a pulley, tied off at a cleat with nothing on the end
    pts = [(X0 + .078, Y0 - .020, .800), (X0 + .083, Y0 - .040, .60), (X0 + .086, Y0 - .054, .36), (X0 + .089, Y0 - .066, .19), (.052, y - .004, .088), (.050, y - .006, .046), (.052, y - .008, .022)]; stick(b, pts, .0022, C(ROPE), n=4); blob(b, (.052, y - .008, .018), (.0042, .0042, .0062), C('#E3CB98'), r=r, jit=.3)
    stick(b, [(.044, y - .004, .070), (.057, y - .005, .074)], .0028, C(INK), n=4)
    # rocks round the foot
    for x, yy, s_ in ((-.150, -.018, .026), (-.126, -.074, .030), (-.080, -.098, .022), (-.030, -.104, .019), (-.146, .050, .030), (.168, -.036, .016), (-.108, -.098, .016)): blob(b, (x, yy, s_ * .35), (s_, s_ * .85, s_ * .72), C(r.choice((ROCK, '#8E8B84', DROCK))), sub=1 if s_ < .02 else 2, r=r, jit=.10, tint=(.72, .74, .72), top=(1.12, 1.1, 1.06))
    barnacles(b, [((-.128, -.098, .020), (-.2, -1, .4)), ((-.136, -.092, .022), (-.5, -1, .5)), ((-.082, -.117, .010), (0, -1, .3)), ((-.118, -.101, .026), (.1, -1, .8))], r, .0055); plant(b, (-.062, -.108, 0), .014, r, cols=('#6A7A3A', '#7E8F4A'), n=3)
    return make('lighthouse', {'body': (None, [*big, b, g, gl]), 'lamp': (P, [lb, lg])}, 5600, warp=bent(kx=.050, ky=.006, tw=0, bend=-.012, wob=.006, f=5, seed=31), dirt=grime(.11, (.74, .78, .62)))


def cafe():
    """Ines's. A round kiosk with a crown of tentacles, on its own barnacled rock, on rollers nobody mentions"""
    r = random.Random(32); b, g, gl = Bag('k'), Bag('kg'), Bag('kgl'); big = []; Z = .064; KY = .036
    o = wall('rock', .400, .270, .054, C('#7D7A78'), (0, 0, .016), tx=1.0, ty=1.0, belly=.07, cuts=13, round_=.75, lump=.013, freq=15, dents=34, dent=.007, dr=.026, seed=41, wt=2.2); big.append(o)
    # the rollers, and the lever
    for y, z, x0, x1, q in ((-.100, .0125, -.222, .214, .0125), (.004, .012, -.216, .226, .012), (.098, .013, -.224, .212, .013), (-.196, .0115, -.105, .150, .0115)):
        stick(b, [(x0, y + r.uniform(-.008, .008), z), ((x0 + x1) / 2, y + r.uniform(-.004, .004), z + .001), (x1, y + r.uniform(-.008, .008), z)], [q * .92, q, q * .88], C('#B7A183'), n=7, cap=.12, tint=jt(r, .08))
        for x in (x0, x1): slab(b, (x + (-.0016 if x < 0 else .0016), y, z), circ(q * .55, 6), .0008, C('#D9C7A4'), X=(0, -1 if x < 0 else 1, 0), Y=(0, 0, 1))
    stick(b, [(.236, -.060, .002), (.196, .030, .052), (.182, .062, .070)], [.0062, .0058, .005], C(WOOD), n=5)
    # steps cut in the front
    for i, (yy, zz, ww) in enumerate(((-.166, .016, .092), (-.151, .034, .080), (-.137, .051, .068))): slab(b, (.004, yy, zz - .016), rect(ww, .030, .006, full=True), .017, C('#97928C'), X=(1, 0, 0), Y=(0, 1, 0), mid=True, r=r, jit=.002, tint=jt(r, .05))
    # kiosk
    k = lathe('kiosk', [(0, 0), (.078, 0), (.082, .010), (.078, .05), (.079, .118), (.074, .126), (0, .126)], C('#DE8078'), loc=(0, KY, Z - .004), seg=32, dents=14, dent=.0026, dr=.016); k['wt'] = 1.2; big.append(k)
    n = 8; A0 = 1.02; R = .0815; vs, tt = [], []
    for z in (.046, .100):
        for i in range(n + 1): a = -math.pi / 2 - A0 + 2 * A0 * i / n; vs.append((R * math.cos(a), KY + R * math.sin(a), Z + z)); tt.append((1, .56, .24) if i in (0, n) else (1, .85 if z < .08 else .66, .62 if z < .08 else .40))
    g.add(vs, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], glow(LIT), tt, V((0, -1, 0)))
    for i in (0, 2.7, 5.3, 8): a = -math.pi / 2 - A0 + 2 * A0 * i / n; stick(b, [(.083 * math.cos(a), KY + .083 * math.sin(a), Z + .040), (.083 * math.cos(a), KY + .083 * math.sin(a), Z + .108)], .0044, C(CREAM), n=4)
    vs = []; m = 9          # counter
    for q, z in ((.080, .046), (.104, .046), (.106, .042), (.103, .034), (.080, .034)):
        for i in range(m + 1): a = -math.pi / 2 - 1.12 + 2.24 * i / m; vs.append((q * math.cos(a), KY + q * math.sin(a), Z + z))
    b.add(vs, [(j * (m + 1) + i, (j + 1) * (m + 1) + i, (j + 1) * (m + 1) + i + 1, j * (m + 1) + i + 1) for j in range(4) for i in range(m)], C('#A9784A'), [jt(r, .08) for _ in vs])
    on = lambda a, q, z: V((q * math.sin(a), KY - q * math.cos(a), Z + z))
    for a, c, s_ in ((-.55, '#F6F1E6', .0072), (-.32, '#6E95A6', .0068), (.62, '#E3B34A', .0072)): p = on(a, .096, .046); turn(b, [(s_ * .6, 0), (s_, s_ * 1.1), (s_ * .8, s_ * 1.05), (0, s_ * .5)], C(c, .5), p, n=7, tints=[(1, 1, 1)] * 3 + [(.45, .3, .2)])
    p = on(.12, .094, .046); turn(b, [(.013, 0), (.014, .003), (0, .003)], C('#F6F1E6', .5), p, n=8); turn(b, [(.0105, .003), (.0105, .012), (0, .013)], C('#8A4A34'), p, n=8); blob(b, p + V((0, 0, .015)), .0038, C('#D23F2E', .5))
    # stools at the counter
    for a in (-.62, .15, .70): p = on(a, .124, 0); turn(b, [(.0055, -.004), (.0035, .012), (.0036, .022), (.0115, .024), (.0120, .029), (0, .031)], C(('#3E7E78', '#E3B34A', '#3E7E78')[int(a * 2) % 3]), p, n=7)
    S = lambda u, v: V(((.120 - .036 * v) * math.sin(-1.45 + 2.9 * u), KY - (.120 - .036 * v) * math.cos(-1.45 + 2.9 * u), Z + .096 + .034 * v)); awning(b, S, 13, ('#D9534A', '#F6EDDC'), drop=.015, r=r)
    # roof and crown
    T_ = cone(0, KY, [(.090, Z + .122), (.074, Z + .143), (.050, Z + .160), (.030, Z + .170)]); tiles(b, T_, 4, .031, ('#4F8F88', '#3E7E78', '#64A39A', '#4A8680'), closed=True, seed=41, shape='scale', t=.0036, slip=.03); turn(b, [(.087, .118), (.090, .124), (.05, .156), (0, .165)], C('#2E5F5A'), (0, KY, Z), n=14)
    turn(b, [(.031, .166), (.027, .178), (.034, .192), (.024, .198), (0, .194)], C('#C96A72'), (0, KY, Z), n=12)
    for i in range(15):
        a = TAU * i / 15 + r.uniform(-.1, .1); q0 = .025 if i % 2 else .015; L = r.uniform(.85, 1.15); c, s_ = math.cos(a), math.sin(a); e = (.052 if i % 2 else .030) * L
        stick(b, [(q0 * c, KY + q0 * s_, Z + .192), (e * .80 * c, KY + e * .80 * s_, Z + .192 + .030 * L), (e * 1.12 * c, KY + e * 1.12 * s_, Z + .192 + .046 * L - (.010 if i % 2 else -.008))], [.0066, .0056, .0040], C('#EFA39B'), n=5, tint=[(1, 1, 1)] * 10 + [(1.1, 1.5, 1.5)] * 5 + [(1, 1, 1), (1.1, 1.6, 1.6)])
    # two tables
    for x, y, c in ((-.142, -.064, '#F1E8D4'), (.142, -.058, '#E3B34A')):
        turn(b, [(.013, -.004), (.004, .006), (.0036, .036), (.028, .037), (.0295, .041), (.026, .0435), (0, .0435)], C(c), (x, y, Z), n=11, r=r, jit=.02)
        for q, an in ((.044, 2.5), (.043, -.35)): p = V((x + q * math.cos(an), y + q * math.sin(an), Z)); turn(b, [(.0085, -.004), (.0062, .018), (.0115, .020), (.0112, .025), (0, .026)], C('#D9534A' if an > 0 else '#3E7E78'), p, n=7)
        turn(b, [(.0045, 0), (.0066, .008), (.005, .0075), (0, .004)], C('#F6F1E6', .5), (x - .010, y - .006, Z + .0435), n=6, tints=[(1, 1, 1)] * 3 + [(.45, .3, .2)]); turn(b, [(.0034, 0), (.0040, .008), (.0018, .010), (0, .010)], C('#6E95A6', .5), (x + .008, y + .006, Z + .0435), n=5); blob(b, (x + .008, y + .006, Z + .058), .0055, C(('#E58F86', '#C94F6D')[x > 0]), r=r); blob(g, (x - .002, y + .012, Z + .049), (.0052, .0052, .0062), glow('#FFC36A'), sub=0)
    # the urn, steaming on its own barrel
    p = V((-.112, .046, Z - .004)); barrel(b, p, .034, '#8A6A4A', r=r, n=8); q = p + V((0, 0, .037)); turn(b, [(.010, 0), (.008, .004), (.018, .012), (.0205, .026), (.017, .041), (.0195, .043), (.012, .052), (.004, .057), (0, .058)], C('#C77A43', .55), q, n=10); blob(b, q + V((0, 0, .061)), .0046, C(INK, .5)); stick(b, [q + V((.004, -.017, .016)), q + V((.006, -.028, .017)), q + V((.006, -.029, .010))], .0028, C('#C99A3E', .6), n=4)
    for s_ in (-1, 1): stick(b, [q + V((s_ * .018, 0, .034)), q + V((s_ * .029, 0, .032)), q + V((s_ * .020, 0, .020))], .0024, C('#C99A3E', .6), n=3)
    for x, z, q_ in ((.004, .074, .0085), (-.003, .088, .0110), (.007, .104, .0135)): blob(b, q + V((x, 0, z)), (q_, q_, q_ * .8), C('#FBF6EA'), sub=1, r=r, jit=.05)
    # lights strung from the crown to two leaning poles
    for s_, x, y in ((-1, -.186, -.040), (1, .190, -.034)):
        stick(b, [(x, y, Z - .012), (x + s_ * .006, y - .003, Z + .070), (x + s_ * .005, y - .004, Z + .128)], [.0052, .0046, .0038], C('#B7A183'), n=5); P0, P1 = V((x + s_ * .005, y - .004, Z + .124)), V((s_ * .030, KY - .012, Z + .180)); pts = [P0.lerp(P1, t) + V((0, 0, -.030 * 4 * t * (1 - t))) for t in (0, .25, .5, .75, 1)]; stick(b, pts, .0017, C(INK), n=3)
        for i in range(5): t = P0.lerp(P1, .12 + .18 * i) + V((0, 0, -.030 * 4 * (.12 + .18 * i) * (.88 - .18 * i))); blob(g, t + V((0, 0, -.0085)), (.0078, .0078, .0086), glow(('#FFD27A', '#FF9E7A', '#FFE9A8', '#9FE0CC', '#FFC36A')[i]), sub=1, r=r, jit=.03); blob(b, t + V((0, 0, .0002)), .0032, C(INK))
    a = At(.094, -.092, Z + .018, .25, -.22); slab(b, a(), rect(.034, .042, .003, full=True), .004, C(WOOD), **a.k); slab(b, a(0, .001, .003), rect(.027, .034, .002, full=True), .002, C('#34423F'), **a.k)      # menu
    barnacles(b, spots(o, 26, r, lambda p, N: p.y < .02 and .014 < p.z < .066 and N.z < .93 and N.z > -.3 and abs(p.x) > .05), r, .0085); barnacles(b, spots(o, 7, r, lambda p, N: p.y < -.07 and N.z > .9), r, .006)
    for x, y in ((-.176, -.078), (.120, -.128), (-.060, -.137), (.196, .020)):
        for j in range(3): stick(b, [(x + j * .010, y, .050), (x + j * .011 + .003, y - .014, .034), (x + j * .010, y - .012, .008 + .006 * j)], [.0040, .0062, .0018], C(('#6E7E36', '#5E6E2E', '#86924A')[j]), n=3, flat=.6)
    return make('cafe', {'body': (None, [*big, b, g])}, 6200, warp=bent(kx=.035, tw=.05, bend=0, wob=.005, seed=32), dirt=lambda p: tuple(a + (c - a) * max(0, min(1, (p.z - .026 + noise.noise(p * 16) * .02) / .03)) for a, c in zip((.52, .62, .46), (1.12, 1.10, 1.06))))


def postOffice():
    """Pell's. Teal walls, red door, everything in its pigeonhole; the chimney pot is a chipped cup"""
    r = random.Random(33); b, g = Bag('p'), Bag('pg'); big = []; w, d, h = .190, .165, .165; y = -d / 2; red = '#CF3F30'; X0 = .006
    big.append(wall('w', w, d, h - .014, C('#4F8E8C'), (X0, 0, 0), dents=26, seed=51, wt=1.5, belly=.035)); big.append(wall('plinth', w * 1.05, d * 1.05, .018, C('#8E8B84'), (X0, 0, 0), cuts=5, tx=1, ty=1, seed=5, wt=.5))
    hip(b, w * .95, d * .95, h, .110, oe=.024, at=(X0, 0), rows=5, tw=.038, cols=('#3F5468', '#4A6076', '#36495C', '#54697C'), seed=33, flare=.018, cap='#CF3F30', back=(3, .055), slip=.07, patch=(.04, '#8FA9B4'), capr=.007)
    big.append(ell('knob', (X0, 0, h + .124), (.0155, .0155, .0145), C('#2E6CA8', .7), sub=3, dents=2, dent=.001)); turn(b, [(.017, -.008), (.013, .002), (.010, .010)], C('#F6F1E6', .6), (X0, 0, h + .106), n=9)      # the knob of a teapot lid
    # cup for a chimney pot
    chimney(big, b, (.062, .030, .190), .034, .058, '#A85A44', pots=0, r=r, tilt=(.10, 0), bricks=5); q = V((.068, .030, .252)); turn(b, [(.010, 0), (.018, .008), (.0205, .024), (.0215, .026), (.0185, .025), (.015, .010), (0, .008)], C('#F6F1E6', .6), q, n=11, rot=(.05, .10, 0), tints=[(1, 1, 1)] * 5 + [(.35, .3, .3)] * 2); turn(b, [(.0200, .013), (.0212, .015), (.0213, .018), (.0208, .020)], C('#2E6CA8', .6), q, n=11, rot=(.05, .10, 0)); stick(b, [q + V((.019, -.002, .020)), q + V((.031, -.003, .018)), q + V((.020, -.002, .008))], .003, C('#F6F1E6', .6), n=4, per=2)
    f = lambda x, z: At(X0 + x, y * (1 - .05 * min(1, z / h)) * (1 + .035 * math.sin(math.pi * min(1, z / h))) - .0008, z, 0, -.03)
    door(b, g, f(.052, 0), .050, .108, red, port=LIT, r=r, case='#F1E8D4', step='#9C948A', planks=3); slab(b, f(.052, .046)(-.004, 0, .006), rect(.022, .0065, .001), .003, C(MUSTARD, .6), **f(0, 0).k); slab(b, f(.052, .046)(-.004, 0, .0085), rect(.015, .002, .0005), .001, C(INK), **f(0, 0).k)
    # the counter window: pigeonholes with the morning's letters
    a = f(-.036, .100); W_, H_ = .086, .066; pane(g, a(0, 0, .001), rect(W_, H_, .001), glow(LIT), **a.k); frame(b, a(), rect(W_, H_, .003, full=True), .009, .011, C('#F1E8D4'), **a.k)
    for i in range(1, 4): slab(b, a(-W_ / 2 + W_ * i / 4, 0, .0015), rect(.0042, H_, .001), .005, C('#A9784A'), **a.k)
    for i in range(1, 3): slab(b, a(0, -H_ / 2 + H_ * i / 3, .0015), rect(W_, .0042, .001), .0055, C('#A9784A'), **a.k)
    for i in range(4):
        for j in range(3):
            if r.random() < .28: continue
            x = -W_ / 2 + W_ * (i + .5) / 4 + r.uniform(-.002, .002); z = -H_ / 2 + H_ * j / 3 + .0088
            for e in range(r.choice((1, 2))): slab(b, a(x + e * .004 - .001, z + e * .001, .0016 + e * .0012), rect(.0125, .0105 + e * .003, .001), .0016, C(r.choice(('#F6F1E6', '#E9D9B4', '#E58F86', '#8FB4C4', '#F6F1E6'))), **a.k, tint=jt(r, .06))
    slab(b, a(0, -H_ / 2 - .010, .012), rect(W_ + .030, .030, .003), .007, C('#A9784A'), X=(1, 0, 0), Y=(0, 1, 0), mid=True)
    for x in (-.036, .036): stick(b, [a(x, -H_ / 2 - .036, .001), a(x, -H_ / 2 - .010, .018)], .0036, C('#F1E8D4'), n=4)
    c = a(.028, -H_ / 2 - .003, .018); turn(b, [(.0095, 0), (.0095, .002), (.0085, .0025), (.0078, .0075), (.004, .0105), (0, .0112)], C('#E0AE3C', .8), c, n=8); blob(b, c + V((0, 0, .013)), .0022, C('#E0AE3C', .8))      # the bell
    for i in range(3): slab(b, a(-.026 + .001 * i, -H_ / 2 - .003 + .0022 * i, .017), rect(.020, .0135, .001), .0020, C(('#F6F1E6', '#E9D9B4', '#F6F1E6')[i]), X=(1, .1 * i, 0), Y=(-.1 * i, 1, 0))
    blob(b, a(-.024, -H_ / 2 + .0046, .017), (.0028, .0028, .0014), C(red))
    # little pent roof over the counter
    S = slope(a(-.055, .042, .036), a(.055, .042, .036), a(-.052, .056, -.004), a(.052, .056, -.004)); awning(b, S, 9, (red, '#F6EDDC'), drop=.009, r=r)
    # hanging sign: an envelope
    q = At(-.112, y - .004, .170, -.18); stick(b, [(-.088, y + .006, .138), (-.146, y - .024, .146)], .0032, C(INK), n=4)
    for x, yy in ((-.137, -.020), (-.111, -.017)): stick(b, [(x, y + yy, .144), (x, y + yy, .134)], .0016, C(INK), n=3)
    e = At(-.124, y - .022, .122, -.12); slab(b, e(), rect(.040, .027, .002, full=True), .005, C('#F6F1E6'), **e.k, mid=True); slab(b, e(0, 0, .001), rect(.038, .026, .002, full=True), .004, C('#F6F1E6'), X=-e.X, Y=e.Y); 
    for s_ in (-1, 1): stick(b, [e(s_ * .018, .012, .0052), e(0, -.002, .0056)], .0013, C('#B7A68A'), n=3)
    blob(b, e(0, -.002, .0062), (.0040, .0022, .0040), C(red, .4))
    # letterbox on a post, a perch for the oystercatcher
    x = .114; big.append(block('lbox', (x, y - .026, .040), (.030, .026, .040), C(red, .3), dents=3, dent=.001, round_=.35, cuts=5)); big[-1]['wt'] = .8; stick(b, [(x, y - .026, 0), (x, y - .026, .042)], .0056, C(DWOOD), n=5); L = At(x, y - .0392, .064); slab(b, L(0, .004, 0), rect(.020, .0042, .001), .0016, C(INK), **L.k); slab(b, L(0, .0085, 0), rect(.024, .0036, .001), .0042, C(red, .3), **L.k, tint=(1.15, 1.1, 1.1)); slab(b, L(0, -.010, 0), rect(.014, .010, .001), .0016, C('#F6F1E6'), **L.k); turn(b, [(.018, -.002), (.019, .001), (.012, .008), (0, .010)], C(red, .3), (x, y - .026, .080), n=8, sq=(1, .85))
    stick(b, [(-.132, -.020, 0), (-.130, -.022, .118), (-.131, -.022, .186)], [.0056, .0050, .0044], C(WOOD), n=5); stick(b, [(-.132, -.050, .182), (-.130, .010, .186)], .0046, C('#A98458'), n=5); blob(b, (-.132, .002, .1905), (.0045, .006, .0018), C('#F6F1E6')); turn(b, [(.006, 0), (.009, .004), (.0075, .0038), (0, .002)], C('#6E95A6', .4), (-.131, -.022, .188), n=7); stick(b, [(-.131, -.022, .12), (-.118, -.040, .112)], .003, C(WOOD), n=4)
    for p_, s_, c, st, ro in (((-.086, y - .026, 0), (.046, .036, .026), '#B98B58', red, .10), ((-.083, y - .025, .026), (.034, .028, .020), '#D8C7A2', '#2E6CA8', -.18), ((-.090, y - .026, .046), (.020, .018, .013), '#8FB4C4', '#F6F1E6', .3), ((-.044, y - .030, 0), (.026, .024, .018), '#C99A6A', '#2F5E5A', .4)): parcel(b, p_, s_, c, st, ro, r)
    stick(b, [(-.058, y - .044, .018), (-.030, y - .018, .021)], .0052, C('#E9DDC4'), n=6)
    window(b, g, At(X0 + w / 2 * .97, -.012, .090, math.pi / 2, -.03), .046, .046, fr='#F1E8D4', sill='#A9784A', r=r)
    return make('postOffice', [*big, b, g], 4900, warp=bent(kx=-.03, tw=-.12, bend=.05, wob=.006, seed=33), dirt=grime(.05))


def tailor():
    """Mr. Sepple's. Tall, narrow and overdressed: button window, bay with a loud coat, a cotton reel for a chimney"""
    r = random.Random(34); b, g, gl = Bag('t'), Bag('tg'), Bag('tgl'); big = []; h0, h = .132, .270; w, d = .172, .160; y = -d / 2; lil = '#A48CC0'
    big.append(wall('w0', .150, .140, h0 + .01, C('#E8DCC8'), (0, .006, 0), dents=14, seed=61, tx=.98, ty=.98, wt=1.1)); big.append(wall('w1', w, d, h - h0, C(lil), (0, 0, h0), gab=.128, ax='y', dents=24, seed=62, wt=1.4, tx=.97, ty=.97))
    gable(b, w, d, h, .128, ax='y', rows=6, tw=.034, cols=('#6B4A6C', '#7A5578', '#5E3F62', '#7A5578', '#8A6488'), patch=(.16, '#C98A5A'), seed=34, oe=.018, og=.020, trim='#E3B34A', cap='#C94F6D', caps=6, sag=.008, flare=.010, shape='scale', slip=.04, light=.16)
    for x, c in ((-.045, .0), (.05, .0)): pass
    stick(b, [(-w / 2 - .004, y - .002, h0 + .002), (w / 2 + .004, y - .002, h0 + .004)], .0062, C('#5E3F62'), n=4)
    for x in (-.074, -.02, .034, .078): stick(b, [(x, y + .014, h0 - .020), (x, y - .004, h0 + .002)], .0048, C('#5E3F62'), n=4)
    f1 = lambda x, z: At(x, y * (1 - .03 * (z - h0) / (h - h0)) * 1.015 - .0006, z, 0, -.02)
    # the button window, four lit holes
    q = f1(0, .292); slab(b, q(0, 0, -.001), circ(.036, 14), .0065, C('#E3B34A', .3), **q.k, mid=True); frame(b, q(0, 0, .003), circ(.0285, 14), .0055, .0062, C('#EFC45E', .3), **q.k)
    for sx in (-1, 1):
        for sz in (-1, 1): pane(g, q(sx * .0098, sz * .0098, .0068), circ(.0070, 8), glow(LIT), **q.k)
    for s_ in (-1, 1): stick(b, [q(-.0085 * s_, -.0085, .0082), q(.0085 * s_, .0085, .0082)], .0019, C('#C94F6D'), n=3)
    window(b, g, f1(-.001, .198), .082, .056, fr='#F1E8D4', sill='#5E3F62', bars=(2, 1), r=r)
    for s_ in (-1, 1): a = f1(0, .198); b.add([a(s_ * .040, .027, .0035), a(s_ * .013, .027, .0045), a(s_ * .022, .004, .0055), a(s_ * .036, -.026, .0040), a(s_ * .040, -.026, .0035)], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], C('#C94F6D'), [(1, 1, 1), (1.1, 1.1, 1.1), (.8, .8, .8), (.7, .7, .7), (1, 1, 1)], a.N)
    # tape measure swagged between the floors
    P0 = [(-.090, .158), (-.052, .142), (-.004, .1385), (.046, .143), (.088, .160)]; vs = []; 
    for x, z in P0: p = f1(x, z)(0, 0, .0052 if abs(x) < .08 else .002); vs += [p + V((0, 0, .0052)), p - V((0, 0, .0052))]
    b.add(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], C('#F2CC4E', .2), None, V((0, -1, 0)))
    for i in range(11):
        t = (i + .5) / 11 * 4; k = int(t); u = t - k; p = vs[2 * k].lerp(vs[2 * k + 2], u); e = vs[2 * k + 1].lerp(vs[2 * k + 3], u); L = .75 if i % 3 == 1 else .42; slab(b, p.lerp(e, L / 2) + V((0, -.0004, 0)), rect(.0022, .0104 * L, .0003), .0008, C(INK))
    # bay window with the dress form
    bx, by, bw, bd, z0, z1 = -.026, -.064, .088, .034, .026, .112; F_ = [(-.5, 0), (-.30, 1), (.30, 1), (.5, 0)]; pt = lambda i, z, o=0: V((bx + F_[i][0] * (bw + o * 2), by - F_[i][1] * (bd + o), z))
    for za, zb, o, c in ((0, z0, 0, '#5E3F62'), (z1, z1 + .008, .007, '#E3B34A')):
        vs = [pt(i, z, q) for z, q in ((za, o), (zb, o)) for i in range(4)]; b.add(vs + [pt(i, zb + (.016 if za else 0), o - (.02 if za else 0)) for i in range(4)], [(i, i + 1, i + 5, i + 4) for i in range(3)] + [(4 + i, 5 + i, 9 + i, 8 + i) for i in range(3)] + [(8, 9, 10, 11)], C(c), jt(r, .05), None)
    pane(g, (bx, by - .002, (z0 + z1) / 2), rect(bw * .94, z1 - z0, .001), glow('#FFE3A8')); b.add([pt(i, z0 + .001) for i in range(4)], [(0, 1, 2, 3)], C('#A9784A'), None, V((0, 0, 1)))
    for i in range(3): gl.add([pt(i, z0), pt(i + 1, z0), pt(i + 1, z1), pt(i, z1)], [(0, 1, 2, 3)], glass('#EAF4F0'), None, (pt(i, 0) + pt(i + 1, 0)) / 2 - V((bx, by, 0)))
    for i in range(4): stick(b, [pt(i, z0 - .004), pt(i, z1 + .004)], .0040, C('#F1E8D4'), n=4)
    stick(b, [pt(1, z0), pt(2, z0)], .0040, C('#F1E8D4'), n=4); slab(b, (bx, by - bd - .001, .075), rect(.052, .0042, .001), .003, C('#F1E8D4'))
    m = V((bx - .003, by - .017, z0)); turn(b, [(.0095, 0), (.004, .004), (.0024, .010), (.0024, .020)], C(DWOOD), m, n=6); turn(b, [(.0150, .018), (.0112, .034), (.0142, .050), (.0125, .058), (.0045, .062), (.0042, .068), (0, .070)], C('#D8543A'), m, n=9, sq=(1, .75), tints=[(1, 1, 1)] * 4 + [(1.1, 2.4, 2.4)] * 3)
    for z, rr in ((.026, .0145), (.042, .0140)): turn(b, [(rr - .001, z - .003), (rr + .0012, z), (rr - .0005, z + .003)], C('#E3B34A'), m, n=9, sq=(1, .78))
    for i in range(3): blob(b, m + V((0, -.0118, .030 + .009 * i)), .0021, C('#3E7E78', .5))
    b.add([pt(3, z1) + V((-.004, .003, 0)), pt(2, z1) + V((-.002, .003, 0)), pt(2, z0 + .03) + V((.005, .004, 0)), pt(3, z0) + V((-.004, .003, 0))], [(0, 1, 2), (0, 2, 3)], C('#7A5578'), [(1, 1, 1), (1.2, 1.2, 1.2), (.8, .8, .8), (.9, .9, .9)], V((.4, -1, 0)))
    # door
    f0 = lambda x, z: At(x, -.0645, z, 0, -.01); door(b, g, f0(.050, 0), .042, .100, '#3E7E78', port=LIT, r=r, case='#5E3F62', step='#9C948A', planks=3)
    # scissors on a bracket
    X = .088; stick(b, [(X - .004, y + .010, .226), (X + .062, y + .004, .230)], .0036, C(INK), n=4); stick(b, [(X, y + .010, .196), (X + .034, y + .006, .226)], .0024, C(INK), n=3)
    c = At(X + .044, y + .002, .190, 0); 
    for x in (-.006, .006): stick(b, [c(x, .038), c(x, .020, .002)], .0014, C(INK), n=3)
    for s_ in (-1, 1):
        stick(b, [c(math.cos(k * TAU / 7) * .0088 + s_ * .0105, math.sin(k * TAU / 7) * .0098 + .012, .002) for k in range(8)], .0034, C('#D8543A', .4), n=4, loop=True); D = V((-s_ * .24, -1)); L = .044; p = c(s_ * .0055, .002, .002 + s_ * .001); e = c(-s_ * .0085, -.040, .002 + s_ * .001); sd = c.X * .0042
        b.add([p - sd, p + sd, p.lerp(e, .55) + sd * 1.1, e, p.lerp(e, .55) - sd * 1.1, p.lerp(e, .5) + c.N * .0034], [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5)], C('#C4CED2', .7), None, c.N); b.add([p - sd, p + sd, p.lerp(e, .55) + sd, e, p.lerp(e, .55) - sd], [(4, 3, 2, 1, 0)], C('#C4CED2', .7), None, -c.N)
    blob(b, c(0, -.006, .006), .0034, C('#E3B34A', .6))
    # cotton-reel chimney
    top = chimney(big, b, (.050, .036, .300), .036, .072, '#A85A44', pots=0, r=r, tilt=(.06, 0), bricks=4); q = top + V((0, 0, .004)); turn(b, [(.0155, 0), (.0165, .004), (.0145, .006), (.0112, .008), (.0135, .012), (.0128, .017), (.0140, .021), (.0118, .027), (.0145, .029), (.0165, .031), (.0155, .035), (.006, .035), (0, .030)], C('#D9B98A'), q, n=10, tints=[(1, 1, 1)] * 3 + [(1.0, .30, .42), (1.0, .34, .46), (.8, .24, .36), (1.0, .34, .46), (.85, .26, .4)] + [(1, 1, 1)] * 3 + [(.4, .35, .3)] * 2)
    stick(b, [q + V((.0125, -.004, .012)), q + V((.024, -.012, -.006)), q + V((.022, -.020, -.034))], .0017, C('#D8445E'), n=3)
    # by the door: a bolt of cloth in a basket, a fancy bush
    p = V((.092, y - .010, 0)); turn(b, [(.013, 0), (.017, .020), (.0185, .022), (.015, .021), (0, .016)], C('#B98B58'), p, n=8)
    for i, (dx, c_, hh) in enumerate(((-.006, '#E3B34A', .050), (.005, '#3E7E9E', .058), (.000, '#C94F6D', .044))): stick(b, [p + V((dx, .003 - .004 * i, .010)), p + V((dx * 2.0, .002 - .005 * i, hh))], .0056, C(c_), n=6, cap=.1, tint=jt(r))
    pot(b, (-.088, y - .004, 0), .013, '#5E3F62', r=r); blob(b, (-.088, y - .004, .030), .0145, C(LEAF), sub=2, r=r, jit=.06, tint=(.75, .8, .7), top=(1.15, 1.1, 1)); blob(b, (-.088, y - .004, .053), .0100, C(LEAF), sub=1, r=r, jit=.06, tint=(.8, .85, .75), top=(1.2, 1.15, 1))
    window(b, g, At(-w / 2 * 1.006, .010, .205, -math.pi / 2, -.02), .040, .046, fr='#F1E8D4', sill='#5E3F62', r=r)
    return make('tailor', [*big, b, g, gl], 5200, warp=scaled(1.05, 1.07, bent(kx=.06, tw=.10, bend=-.10, wob=.006, seed=34)), dirt=grime(.05))


def workshop():
    """Hobb's. An open shed a few steps from the mark: bench, half a chair, planks, and the round place worn in the threshold"""
    r = random.Random(35); b, g = Bag('w'), Bag('wg'); big = []; wd = ('#A98458', '#9A7650', '#B9956A', '#8A6A4A', '#8F8474')
    # floor boards and the stone threshold with the ring
    for i in range(7): x = -.129 + .043 * i; slab(b, (x, .010, .004), rect(.041, .220, .003, full=True), .010, C(wd[i % 4]), X=(1, 0, 0), Y=(0, 1, 0), mid=True, tint=tuple(q * .85 for q in jt(r, .10)), r=r, jit=.001)
    big.append(block('sill', (.004, -.128, 0), (.150, .062, .016), C('#A8A298'), dents=8, dent=.002, round_=.6, cuts=6)); q = V((.004, -.128, .0158))
    slab(b, q, circ(.021, 12, .92), .0016, C('#D9D2C2'), X=(1, 0, 0), Y=(0, 1, 0)); stick(b, [q + V((math.cos(TAU * i / 12) * .0245, math.sin(TAU * i / 12) * .0225, .0004)) for i in range(13)], .0036, C('#77716A'), n=4, loop=True)
    # walls of odd planks
    for i in range(9): x = -.140 + .035 * i; hh = .160 + r.uniform(-.004, .006); slab(b, (x, .114, hh / 2 + .006), rect(.033, hh, .002, full=True), .008, C(wd[r.randrange(5)]), tint=tuple(c * .80 for c in jt(r, .12)), r=r, jit=.0014)
    for i in range(9): x = .140 - .035 * i; slab(b, (x, .118, .086), [(.0165, .08), (-.0165, .08), (-.0165, -.08), (.0165, -.08)], .006, C(wd[r.randrange(5)]), X=(-1, 0, 0), tint=jt(r, .12))
    for s_ in (-1, 1):
        for i in range(6):
            yy = .100 - .036 * i; hh = .168 + .070 * min(1, (.112 - yy) / .17) - (0 if i < 4 else .012 * (i - 3))
            for f in (-1, 1): slab(b, (s_ * .150 + f * .003, yy, hh / 2 + .004), rect(.034, hh, .002), .005, C(wd[r.randrange(5)]), X=(0, f, 0), tint=tuple(c * (.78 if f * s_ < 0 else 1) for c in jt(r, .12)), r=r, jit=.0012)
    for x in (-.150, .150): stick(b, [(x, -.108, 0), (x * .995, -.110, .206)], [.0085, .0072], C(DWOOD), n=6, tint=jt(r))
    stick(b, [(-.162, -.112, .202), (0, -.113, .198), (.162, -.112, .204)], .0075, C(DWOOD), n=5)
    for s_ in (-1, 1): stick(b, [(s_ * .148, -.112, .164), (s_ * .118, -.113, .198)], .0052, C(DWOOD), n=4)
    # saltbox roof of grey shingles, one tin patch
    zr = .262; A = slope((-.172, -.138, .200), (.172, -.138, .200), (-.170, -.040, zr), (.170, -.040, zr), .010, .004); B = slope((.172, .138, .158), (-.172, .138, .158), (.170, -.040, zr), (-.170, -.040, zr), .010, .006); sh = ('#9A9184', '#8A8274', '#A89C88', '#7E7568')
    for S in (A, B): board(b, S, 4, 2, C(DWOOD), under=S is A)
    tiles(b, A, 4, .030, sh, seed=35, t=.0040, slip=.14, moss=.10, light=.14); tiles(b, B, 3, .044, sh, seed=36, t=.0042, slip=.08, moss=.08); ridge(b, A, 6, .0075, C('#6E6458'), 35)
    p = A(.27, .42); N = V((0, -.54, .84)); slab(b, p + N * .006, rect(.052, .040, .003, full=True), .003, C('#8FA9B4', .4), X=(1, .06, 0), Y=(0, .84, .54)); [blob(b, p + N * .0092 + V((sx * .021, sy * .013, sy * .0085)), .0022, C(INK)) for sx in (-1, 1) for sy in (-1, 1)]
    # a limpet for a roof vent
    c = V((.082, -.028, .258)); n = 18; vs, tt = [], []
    for k, (q_, z) in enumerate(((.033, -.006), (.027, .010), (.017, .025), (.006, .036))):
        for i in range(n): a = TAU * i / n; e = q_ * (1 + (.10 if i % 2 else -.05)); vs.append(c + V((e * math.cos(a) - k * .001, e * math.sin(a) * .92, z))); tt.append(tuple(v * (1.05 if i % 2 else .74) for v in ((.80, .82, .80), (1, .98, .92), (.86, .84, .80), (1.1, 1.08, 1))[k]))
    vs.append(c + V((-.004, 0, .040))); tt.append((1.15, 1.1, 1)); b.add(vs, [(k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i) for k in range(3) for i in range(n)] + [(3 * n + i, 3 * n + (i + 1) % n, 4 * n) for i in range(n)], C('#C9B48E'), tt)
    # stovepipe
    stick(b, [(-.112, .030, .19), (-.112, .030, .272), (-.108, .024, .290)], .0095, C('#5B6670', .4), n=7); turn(b, [(.0165, .290), (.0150, .296), (0, .304)], C('#5B6670', .4), (-.107, .023, 0), n=8)
    # inside: the bench with a vice, a plane and curls of shaving
    for x in (-.132, -.030): stick(b, [(x, -.034, .012), (x, -.034, .066)], .0065, C(DWOOD), n=4); stick(b, [(x, .016, .012), (x, .016, .066)], .0065, C(DWOOD), n=4)
    for i in range(2): slab(b, (-.081, -.026 + .034 * i, .066), rect(.124, .032, .003, full=True), .009, C('#B9956A'), X=(1, 0, 0), Y=(0, 1, 0), mid=True, tint=jt(r, .08))
    parcel_ = V((-.106, -.028, .076)); big.append(block('vice', parcel_ + V((0, -.020, -.006)), (.024, .018, .018), C('#4A6078', .4), dents=0, cuts=3)); big[-1]['wt'] = .6; stick(b, [parcel_ + V((-.012, -.034, .002)), parcel_ + V((.012, -.034, .006))], .002, C('#C4CED2', .6), n=4)
    slab(b, (-.058, -.020, .075), rect(.036, .013, .002), .008, C('#A85A34'), X=(1, .3, 0), Y=(-.3, 1, 0)); stick(b, [(-.066, -.022, .082), (-.068, -.022, .090)], .0036, C(DWOOD), n=5)
    for x, yy, z in ((-.036, -.024, .078), (-.085, -.002, .077), (-.02, -.050, .017), (.046, -.090, .017), (-.056, -.076, .017)): stick(b, [(x + math.cos(t) * .0052 * (1 - t * .06), yy + t * .0012, z + .004 + math.sin(t) * .0052 * (1 - t * .06)) for t in (0, 1.2, 2.4, 3.6, 4.8, 6)], .0020, C('#EBCF9A'), n=3, flat=1.6)
    # half a chair, waiting for its legs
    c = V((.074, -.030, .014)); slab(b, c + V((0, 0, .040)), rect(.046, .042, .004, full=True), .007, C('#D9B47E'), X=(1, .25, 0), Y=(-.25, 1, 0), mid=True)
    for sx, sy, hh in ((-.018, -.020, 0), (.022, -.012, 0), (-.022, .016, .055), (.016, .024, .055)):
        if (sx, sy) != (.022, -.012): stick(b, [c + V((sx, sy, 0)), c + V((sx, sy, .042 + hh))], .0040, C('#D9B47E'), n=4, tint=jt(r))
    slab(b, c + V((-.004, .021, .088)), rect(.044, .012, .002), .005, C('#D9B47E'), X=(1, .22, 0), Y=(0, 0, 1)); stick(b, [c + V((.034, -.016, .002)), c + V((.058, -.040, .003))], .0040, C('#D9B47E'), n=4)
    # tools on the side wall and the lamp
    lantern(b, g, (.030, -.124, .200), 1.55); a = At(.070, .1055, .118); pane(g, a(0, 0, .001), rect(.050, .038, .001), glow(LIT), **a.k); frame(b, a(), [(.025, .019), (-.025, .019), (-.025, -.019), (.025, -.019)], .007, .006, C('#6E95A6'), **a.k); slab(b, a(0, 0, .001), rect(.004, .038, .001), .004, C('#6E95A6'), **a.k)
    a = At(-.020, .1055, .120); slab(b, a(-.012, 0, .002), [(-.026, -.008), (.020, -.011), (.022, .009), (-.026, .000)], .0020, C('#C4CED2', .6), **a.k); stick(b, [a(.012, -.008, .004), a(.018, .008, .004)], .0045, C('#C65D3C'), n=4)
    # sawhorse outside with a plank half sawn
    for x in (-.150, -.098):
        for s_ in (-1, 1): stick(b, [(x + r.uniform(-.004, .004), -.158 + s_ * .020, 0), (x + .002, -.158 - s_ * .003, .046)], .0044, C('#A98458'), n=4, tint=jt(r))
    stick(b, [(-.160, -.158, .046), (-.088, -.157, .047)], .0062, C('#A98458'), n=4); slab(b, (-.112, -.157, .052), rect(.128, .022, .002, full=True), .007, C('#D9B47E'), X=(1, -.10, .02), Y=(.10, 1, 0), mid=True, tint=jt(r, .04))
    sw = V((-.082, -.160, .062)); b.add([sw + V((-.002, .024, .018)), sw + V((-.002, -.024, .012)), sw + V((-.002, -.026, -.006)), sw + V((-.002, .022, -.014))], [(0, 1, 2, 3)], C('#C4CED2', .6), None, V((-1, 0, 0))); b.add([sw + V((.001, .024, .018)), sw + V((.001, -.024, .012)), sw + V((.001, -.026, -.006)), sw + V((.001, .022, -.014))], [(3, 2, 1, 0)], C('#C4CED2', .6), None, V((1, 0, 0))); stick(b, [sw + V((0, -.026, -.006)), sw + V((0, -.036, .004)), sw + V((0, -.028, .016))], .0040, C('#C65D3C'), n=5)
    # planks leaning at the other end, a paint pot, a string of floats
    for i in range(5): x = .166 + .0045 * i; slab(b, (x + .006, -.090 + .022 * i, .088 - .006 * (i % 3)), rect(.020, .176 - .012 * (i % 3), .002), .006, C(wd[(i * 2) % 5] if i != 2 else '#6FA3A0'), X=(0, 1, 0), Y=(-.12, .03, 1), tint=jt(r, .10), r=r, jit=.001, mid=i == 0)
    turn(b, [(.0105, 0), (.0115, .016), (.0100, .017), (0, .013)], C('#8C979C', .5), (.128, -.152, 0), n=8, tints=[(1, 1, 1)] * 3 + [(.42, .95, .9)]); stick(b, [(.130, -.150, .014), (.142, -.144, .026)], .0024, C(DWOOD), n=4)
    for i, c_ in enumerate(('#D8543A', '#F1E8D4', '#E3B34A')): blob(b, (-.158, -.121, .150 - .020 * i), (.0088, .0088, .0105), C(c_, .3), r=r, jit=.03)
    stick(b, [(-.158, -.118, .176), (-.158, -.121, .100)], .0017, C(ROPE), n=3); coil(b, (.1585, -.121, .150), .015, turns=2, seed=8)
    return make('workshop', [*big, b, g], 4900, warp=scaled(.95, .99, bent(kx=.05, ky=.015, tw=.10, bend=0, wob=.007, seed=35)))


def study():
    """Dr. Quill's. A stack of borrowed shells with a brass telescope out of the top one, and the things she has picked up stuck all over it"""
    r = random.Random(36); b, g, gl = Bag('q'), Bag('qg'), Bag('qgl'); big = []
    def shell(prof, n, amp, col, cx=0, cy=0, tints=None, spiral=0.0, whorl=0.0, rows=None, lip=0.0, sharp=1):
        """ribbed shell from (radius, height) points. spiral turns the ribs as they climb"""
        m = n * 2; vs, tt = [], []; H0, H1 = prof[0][1], prof[-1][1]; R_ = []
        for j in range(len(prof) - 1):
            for t in ((0, .5) if rows else (0,)): q = [prof[max(0, min(len(prof) - 1, j + e))] for e in (-1, 0, 1, 2)]; R_.append((K._cr(*[p[0] for p in q], t), K._cr(*[p[1] for p in q], t)))
        R_.append(prof[-1])
        for j, (q, z) in enumerate(R_):
            k = (z - H0) / (H1 - H0); tn = tints[min(len(tints) - 1, int(k * len(tints)))] if tints else (1, 1, 1)
            for i in range(m): a = TAU * i / m + spiral * k; e = q * (1 + (amp if i % 2 else -amp) * (1 - .3 * k)) + (lip * math.sin(a * 5) if j == 0 else 0); vs.append((cx + e * math.cos(a), cy + e * math.sin(a), z)); u = (1.10 if i % 2 else .70); tt.append(tuple(c * u for c in tn))
        L = len(R_); return b.add(vs, [(j * m + i, j * m + (i + 1) % m, j * m + m + (i + 1) % m, j * m + m + i) for j in range(L - 1) for i in range(m)], C(col, .15), tt)
    # cockle, scallop-pink whelk, striped top shell, and a turret for a roof
    shell([(.110, 0), (.1135, .012), (.111, .050), (.100, .095), (.084, .125), (.070, .134)], 20, .042, '#EFE0C2', tints=[(1, .98, .95), (1, .70, .50), (1.05, 1.05, 1.05), (.98, .62, .42), (1.05, 1.05, 1.05), (1, .8, .64)], lip=.002)
    shell([(.074, .118), (.0965, .122), (.0985, .134), (.094, .172), (.080, .212), (.064, .236)], 17, .044, '#E79A8C', cx=.004, tints=[(1.0, 1.5, 1.4), (1, .9, .9), (1.04, 1.6, 1.5), (.94, .74, .74), (1.04, 1.6, 1.5)], spiral=.55, lip=.003)
    shell([(.058, .222), (.0790, .226), (.0805, .238), (.076, .268), (.064, .300), (.050, .318)], 15, .042, '#E3B96A', cx=-.003, tints=[(1, 1, 1), (.72, .50, .40), (1.05, 1.05, 1.05), (.78, .56, .44), (1.05, 1.08, 1.1)], spiral=-.4, lip=.002)
    m = 20; vs, tt = [], []; T0 = V((-.002, 0, .306))      # the turret: one long whorl
    turns_ = 5.0; J = 26
    for j in range(J + 1):
        k = j / J; base = .068 * (1 - k) ** .92 + .003; z = .158 * k
        for i in range(m): a = TAU * i / m; ph = (k * turns_ + i / m) % 1; e = base * (1 + .15 * abs(math.sin(ph * math.pi)) - .09); vs.append(T0 + V((e * math.cos(a) + .022 * k * k, e * math.sin(a), z))); u = .70 + .42 * abs(math.sin(ph * math.pi)); tt.append((u, u * (.92 if ph < .5 else 1.05), u))
    o = Bag('turret'); o.add(vs, [(j * m + i, j * m + (i + 1) % m, j * m + m + (i + 1) % m, j * m + m + i) for j in range(J) for i in range(m)] + [tuple(J * m + i for i in range(m))], C('#B7829A', .2), tt); o = o.obj(); del o['keep']; o['wt'] = 2.6; big.append(o)
    turn(b, [(.055, .300), (.0745, .305), (.0725, .314), (.05, .318)], C('#8A5A6E', .2), (-.002, 0, 0), n=16)
    # urchin finial
    c = T0 + V((.022, 0, .164)); blob(b, c, .0105, C('#5A4A78'), sub=1)
    for i in range(13): a = i * 2.4; e = math.acos(1 - 1.5 * (i + .5) / 13); D = V((math.sin(e) * math.cos(a), math.sin(e) * math.sin(a), math.cos(e))); stick(b, [c + D * .008, c + D * .0235], [.0022, .0008], C('#7A66A0'), n=3)
    # door, with a ring of spines round it
    a = At(-.022, -.1105, 0, -.20, -.04); door(b, g, a, .048, .092, '#3E7E78', port=LIT, r=r, case='#6B4A6C', step='#9C948A', planks=3)
    for i in range(7): t = math.pi * (i + .5) / 7; p = a(.031 * math.cos(t), .064 + .034 * math.sin(t), .006); stick(b, [p, p + a.X * math.cos(t) * .014 + a.Y * math.sin(t) * .014 + a.N * .004], [.0034, .0012], C('#7A66A0'), n=4)
    # the book window
    a = At(.014, -.0975, .172, .14, -.18); pts = [(x, y - .028) for x, y in arch(.058, .058, 6)]; pane(g, a(0, 0, -.001), pts, glow(LIT), **a.k); frame(b, a(0, 0, -.004), pts, .009, .012, C('#F1E8D4'), **a.k); x = -.026
    for i, (bw, bh, c_, ti) in enumerate(((.0070, .034, '#B4532F', 0), (.0060, .029, '#3E7E78', 0), (.0085, .037, '#2F4858', 0), (.0060, .031, '#E3B34A', .0), (.0075, .033, '#7A5578', .22), (.0065, .027, '#C65D3C', .28))): slab(b, a(x + bw / 2 + ti * .02, -.028 + bh / 2, .0005), rect(bw, bh, .001), .006, C(c_), X=a.X * math.cos(ti) + a.Y * math.sin(ti), Y=a.Y * math.cos(ti) - a.X * math.sin(ti), tint=jt(r, .08)); x += bw + .0008 + ti * .006
    slab(b, a(0, -.033, -.004), rect(.078, .009, .002), .018, C(WOOD), **a.k, mid=True); turn(b, [(.0055, 0), (.0062, .008), (.004, .011)], C('#8FC0B8', .7), a(-.030, -.028, .010), n=6); turn(b, [(.0062, 0), (.0068, .007), (0, .008)], C('#C6703E'), a(.029, -.028, .010), n=6)
    window(b, g, At(-.034, -.0665, .268, -.48, -.22), .032, .032, kind='round', fr='#8A5A6E', bars=(1, 1), r=r); window(b, g, At(.082, -.060, .062, .94, -.05), .034, .034, kind='round', fr='#F1E8D4', bars=(1, 1), r=r); window(b, g, At(-.083, -.048, .172, -1.05, -.18), .030, .034, kind='arch', fr='#F1E8D4', bars=(1, 1), r=r)
    # telescope on its shelf
    p = V((.056, -.050, .244)); slab(b, p + V((.006, -.004, -.010)), circ(.034, 9), .008, C(WOOD), X=(1, 0, 0), Y=(0, 1, 0), mid=True); D = V((.62, -.52, .60)).normalized(); q = p + V((-.002, .004, .034))
    for L0, L1, rr, c_ in ((-.022, .022, .0108, '#C98F34'), (.018, .050, .0132, '#D9A648'), (.047, .054, .0155, '#B97F2C')): stick(b, [q + D * L0, q + D * L1], rr, C(c_, .7), n=9, cap=.02)
    stick(b, [q - D * .020, q - D * .032], .0068, C(INK, .4), n=7, cap=.1); slab(b, q + D * .0545, circ(.0118, 9), .0012, C('#A9DCE6', .95), X=D.cross(V((0, 0, 1))), Y=D.cross(V((0, 0, 1))).normalized().cross(D))
    for t in (.3, 2.5, 4.5): stick(b, [p + V((math.cos(t) * .015 + .002, math.sin(t) * .015, -.004)), q + D * .004 - V((0, 0, .004))], .0028, C(DWOOD), n=4)
    # what she has picked up and never put down
    on = lambda ang, rad, z, lean=-.15: At(rad * math.sin(ang), -rad * math.cos(ang), z, ang, lean)
    a = on(.62, .109, .096); turn(b, [(.0100, 0), (.0100, .003), (.0078, .0046), (0, .0046)], C('#D8443A', .5), a(), n=10, rot=(math.pi / 2, 0, .62))          # bottle top
    a = on(-.62, .110, .084); slab(b, a(), [(.009, -.004), (.004, .008), (-.008, .006), (-.007, -.007)], .005, C('#6FB7A8', .9), **a.k)                              # sea glass
    a = on(.42, .1125, .046); slab(b, a(0, 0, -.002), circ(.0100, 9), .004, C('#F1E8D4', .4), **a.k); [blob(b, a(sx * .003, sz * .003, .0026), .0015, C(INK)) for sx in (-1, 1) for sz in (-1, 1)]       # button
    a = on(-.95, .112, .060, -.1); slab(b, a(0, .010, -.001), circ(.0062, 8, 1.35), .0035, C('#C4CED2', .8), **a.k); stick(b, [a(0, .003, .001), a(.002, -.018, .001)], .0022, C('#C4CED2', .8), n=4)       # spoon
    a = on(.66, .098, .188, -.3); stick(b, [a(-.002, -.024, 0), a(.009, .026, .006)], .0018, C('#F6F1E6'), n=3); slab(b, a(.006, .010, .002), [(.003, -.026), (.0115, .004), (.005, .028), (-.0060, .006)], .0026, C('#6FA3C4'), **a.k)       # feather
    a = on(-.42, .099, .206, -.35); blob(b, a(), (.0075, .0055, .0065), C('#8E8B84'), sub=1, r=r, jit=.06)
    for i, (dx, dy) in enumerate(((0, 0), (.0085, .002), (.004, .008))): blob(b, (.086 + dx, -.078 + dy, .004), (.0075, .006, .0055), C(('#C94F6D', '#E3B34A', '#F1E8D4')[i]), r=r)
    for i, (bw, bd, bh, c_) in enumerate(((.038, .028, .009, '#7A5578'), (.034, .026, .008, '#3E7E78'), (.030, .024, .010, '#B4532F'), (.026, .020, .006, '#E3B34A'))): z = (0, .009, .017, .027)[i]; an = r.uniform(-.3, .3); X_, Y_ = V((math.cos(an), math.sin(an), 0)), V((-math.sin(an), math.cos(an), 0)); slab(b, V((.052, -.122, z)), rect(bw, bd, .002), bh, C(c_), X=X_, Y=Y_, bev=.001, mid=True, tint=jt(r, .05)); slab(b, V((.052, -.122, z + bh * .5)) - Y_ * bd * .5, rect(bw * .94, bh * .62, .001), .0008, C('#F6F1E6'), X=X_, Y=(0, 0, 1))
    turn(gl, [(.0085, 0), (.0095, .012), (.0060, .018)], glass('#D8F0EA'), (.050, -.123, .034), n=8); blob(b, (.050, -.123, .040), .0045, C('#C94F6D'))
    barnacles(b, [((-.108, -.026, .010), (-1, -.2, .2)), ((-.104, -.040, .018), (-1, -.4, .2)), ((.105, -.034, .012), (1, -.3, .2)), ((-.098, -.054, .008), (-1, -.5, .1))], r, .0065); plant(b, (-.088, -.080, 0), .020, r, flowers=(PINK, LILAC), n=4)
    return make('study', [*big, b, g, gl], 5400, warp=scaled(1.07, .94, bent(kx=-.05, tw=.2, bend=.05, wob=.006, seed=36)))


def quarryHut():
    """Otto's. A stone igloo at the edge of the beach, a coil of cast on top, two carvings he has not finished, June's lamp by the door"""
    r = random.Random(37); b, g = Bag('o'), Bag('og'); big = []; R = .098; st = ('#9A968E', '#8A8680', '#A8A295', '#7C7F86', '#B3A894')
    c = ell('core', (0, .012, 0), (R * .97, R * .97, .118), C('#5A5650'), sub=4, dents=6); [setattr(v.co, 'z', max(0, v.co.z)) for v in c.data.vertices]; c['wt'] = .7; big.append(c)
    S = cone(0, .012, [(R * 1.03, 0), (R * 1.04, .026), (R * .98, .052), (R * .85, .076), (R * .64, .097), (R * .36, .112), (R * .12, .119)]); door_ = lambda p: abs(p.x) < .042 and p.y < -.05 and p.z < .062
    tiles(b, S, 6, .044, st, seed=37, t=.0095, over=.97, shape='stone', closed=True, slip=.0, gap=.03, skip=door_, light=.13)
    # porch
    y0, y1 = -.128, -.078; n = 7
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; m = (a0 + a1) / 2; wv = .046; X = V((-math.sin(m), 0, math.cos(m))); O = V((math.cos(m) * .040, (y0 + y1) / 2, .018 + math.sin(m) * .044)); ln = (a1 - a0) * .046
        slab(b, O, rect(ln * .96, .056, .004), .011, C(st[(i * 3) % 5]), X=-X, Y=(0, 1, 0), mid=True, tint=jt(r, .12), r=r, jit=.0012, base=-.004); F = At(math.cos(m) * .0415, y0 - .001, .018 + math.sin(m) * .0455, 0); slab(b, F(0, 0, 0), rect(ln * .92, .018, .003), .006, C(st[(i * 3) % 5]), X=-X, Y=V((math.cos(m), 0, math.sin(m))), tint=jt(r, .12))
    for s_ in (-1, 1): slab(b, (s_ * .0425, y0 + .001, .010), rect(.019, .022, .004, full=True), .008, C(st[2]), tint=jt(r), mid=True); slab(b, (s_ * .049, (y0 + y1) / 2, .010), rect(.054, .022, .003, full=True), .006, C(st[0]), X=(0, s_, 0), tint=jt(r))
    pane(g, (0, y0 + .016, .002), arch(.068, .056, 7, .034), glow('#FFB45E'), hot=.85, edge=(.40, .22, .10)); slab(b, (0, y0 - .004, 0), rect(.082, .030, .005, full=True), .006, C('#A8A295'), X=(1, 0, 0), Y=(0, 1, 0), mid=True)
    for i, x in enumerate((-.026, -.013, .001, .014, .027)): stick(b, [(x, y0 + .003, .052 - abs(x) * .55), (x + r.uniform(-.003, .003), y0 + .001, .036 - (i % 2) * .008)], [.0040, .0018], C(('#6E7E36', '#5E6E2E')[i % 2]), n=3, flat=.6)       # weed curtain
    # worm cast for a chimney
    pts, rr = [], []; turns_ = 4.2; k = 30
    for i in range(k + 1): t = i / k; a = t * turns_ * TAU; q = .026 * (1 - t) ** .75 + .003; pts.append((q * math.cos(a), .012 + q * math.sin(a), .121 + .044 * t)); rr.append(.0092 - .0034 * t)
    stick(b, pts, rr, C('#C9AE84'), n=6, tint=jt(r, .02)); stick(b, [pts[-1], (.006, .010, .172), (.012, .006, .169)], [.0058, .0052, .003], C('#C9AE84'), n=6)
    # half-carved stones: a jelly for someone he has never met, and a spiral
    big.append(block('s1', (-.110, -.082, 0), (.062, .048, .050), C('#A8A295'), tx=.92, ty=.90, dents=8, dent=.003, round_=.18, cuts=8, rot=.18)); a = At(-.114, -.1050, .044, .18, -.05); J = '#E4DDCD'
    turn(b, [(.0250, .000), (.0290, -.0015), (.0300, .003), (.0275, .0135), (.0195, .0225), (.0090, .0265), (0, .0275)], C(J), (-.110, -.0835, .050), n=16, r=r, jit=.02, sq=(1, .86), tints=[(.62, .60, .58), (.82, .80, .78), (1, 1, 1), (1.02, 1.02, 1.02), (1.05, 1.05, 1.05), (1.08, 1.08, 1.08), (1.1, 1.1, 1.1)])
    for i in range(9): t = math.pi * (i + .5) / 9; blob(b, (-.110 - .0285 * math.cos(t), -.0835 - .0250 * math.sin(t), .0495), .0052, C(J), r=r, tint=(.95, .93, .9))
    for i, (x, L) in enumerate(((-.019, .026), (-.0065, .037), (.006, .031), (.018, .022))): w_ = .0032 * (-1) ** i; stick(b, [a(x, .004, .003), a(x + w_, -L * .35, .0035), a(x - w_, -L * .70, .0030), a(x + w_ * .5, -L, .0012)], [.0038, .0036, .0030, .0012], C(J), n=4)
    big.append(block('s2', (.114, -.066, 0), (.046, .042, .042), C('#A39F98'), tx=.92, ty=.9, dents=7, dent=.0025, round_=.2, cuts=7, rot=-.35)); a = At(.108, -.0885, .023, -.35, -.04); stick(b, [a(math.cos(t) * (.0145 - .00175 * t), math.sin(t) * (.0145 - .00175 * t), .001) for t in [i * .72 for i in range(11)]], .0026, C('#DAD4C6'), n=4)
    stick(b, [(.106, -.060, .046), (.128, -.072, .048)], [.0034, .0022], C('#6E7A84', .6), n=5); stick(b, [(.112, -.050, .046), (.132, -.044, .049)], .0032, C(WOOD), n=4); stick(b, [(.127, -.058, .053), (.137, -.032, .053)], .0082, C('#9A7650'), n=6, cap=.15)
    for x, y, s_ in ((-.086, -.120, .0085), (-.070, -.112, .0055), (-.128, -.116, .0062), (.092, -.104, .0066), (.108, -.110, .0050)): blob(b, (x, y, s_ * .4), (s_, s_ * .8, s_ * .6), C('#C9C2B2'), sub=1, r=r, jit=.2)
    # June's lamp on a driftwood crook, and a note under a pebble
    stick(b, [(.064, -.122, 0), (.067, -.124, .060), (.062, -.128, .086), (.050, -.132, .086)], [.0046, .0040, .0034, .0024], C('#B7A183'), n=5); q = V((.049, -.132, .070)); turn(b, [(.0050, .010), (.0062, .012), (.004, .0155), (0, .016)], C(INK, .4), q, n=6); turn(g, [(0, -.010), (.0068, -.008), (.0088, .000), (.0062, .009), (0, .010)], glow('#D8C2F8'), q, n=8, tints=[(.7, .6, 1), (.8, .7, 1), (1, 1, 1), (.9, .85, 1), (.8, .7, 1)])
    slab(b, (.034, -.133, .0066), rect(.017, .013, .001), .0014, C('#F6F1E6'), X=(1, .4, 0), Y=(-.4, 1, 0)); blob(b, (.032, -.132, .0098), (.0042, .0036, .0028), C('#5C6470'), r=r)
    plant(b, (-.060, -.092, .0), .016, r, cols=('#6E7E36', '#86924A'), n=3); barnacles(b, [((.094, -.030, .012), (1, -.3, .2)), ((.088, -.044, .022), (1, -.5, .3)), ((-.094, -.034, .016), (-1, -.4, .3)), ((-.098, -.016, .010), (-1, -.1, .2))], r, .0066)
    for x, y, z, s_ in ((-.040, -.052, .098, .013), (.052, -.036, .098, .011), (.030, -.066, .087, .010), (-.070, .010, .084, .012)): blob(b, (x, y, z), (s_ * 1.3, s_, s_ * .42), C(MOSS), sub=1, r=r, jit=.14, rot=(.5, x * 6, 0))
    return make('quarryHut', [*big, b, g], 4300, warp=bent(kx=.03, wob=.006, f=9, seed=37))


def smallsBoat():
    """Dot, Tuck and Fen's. An upturned boat with a front door, three of everything on the line and in the hall"""
    r = random.Random(38); b, g = Bag('s'), Bag('sg'); big = []; X0 = -.026; ZK = .166; L, B, H = .292, .156, .104
    M = Matrix.Translation((X0, .010, ZK)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi, 4, 'Y')
    P = hull(b, L, B, H, ['#C8503A', '#D9634A', '#F1E4C8', '#3E7E78', '#4A8E88'], M=M, n=9, strakes=5, gun='#EBDCC0', open_=False, stern=.78, r=r, gr=.0062, gloss=.1, bow=.8)
    on = lambda s_, t, side=-1: M @ V((side * P(s_, t, .003)[0], P(s_, t)[1], P(s_, t)[2]))
    # keel band, and low walls of stone and driftwood under the gunwale
    stick(b, [M @ V((0, y, z - .004)) for y, z in ((-.128, .030), (-.10, .006), (0, -.001), (.146, -.001))], [.0058, .0078, .0080, .0074], C('#EBDCC0'), n=5)
    big.append(wall('base', .230, .118, .064, C('#8E8478'), (X0 + .020, .010, 0), tx=1.0, ty=1.05, dents=10, seed=71, cuts=8, wt=.8)); st = ('#9A968E', '#8A8680', '#A8A295', '#B3A894')
    for row, (z, n) in enumerate(((.011, 9), (.031, 8), (.049, 9))):
        for i in range(n):
            x = X0 + .020 - .112 + .224 * (i + .5) / n
            if abs(x - .022) < .030: continue
            slab(b, (x, -.0500, z), rect(.224 / n * .93, .0185, .004, full=False), .009, C(st[r.randrange(4)]), tint=jt(r, .13), r=r, jit=.0016)
    for i in range(4): slab(b, (X0 + .137, -.036 + .032 * i, .026), rect(.030, .046, .003, full=True), .008, C(st[i]), X=(0, 1, 0), tint=jt(r, .12), r=r, jit=.002)
    # the front door in its own little porch
    dx = .022; y = -.086; big.append(wall('porch', .062, .060, .100, C('#E9DDC4'), (dx, y + .031, 0), gab=.030, ax='y', dents=3, cuts=6, seed=72, wt=.6)); door(b, g, At(dx, y, 0), .042, .084, '#E9B53C', port=LIT, r=r, case='#3E7E78', step='#9C948A', knob='#D8543A', planks=3); gable(b, .062, .060, .100, .030, ax='y', at=(dx, y + .030), rows=2, tw=.030, seed=38, cols=('#C8503A', '#D9634A', '#B4452F'), cap='#EBDCC0', caps=3, oe=.010, og=.010, sag=.002, flare=.002, trim='#EBDCC0', capr=.006)
    # portholes
    for s_, t in ((.30, .66), (.83, .66)):
        p, q, e = on(s_, t), on(s_, t - .06), on(s_ + .02, t); Yv = (q - p).normalized(); Xv = (e - p).normalized(); Xv = Xv if Xv.x > 0 else -Xv; pane(g, p + Xv.cross(Yv) * .004, circ(.0155, 10), glow(LIT), Xv, Yv); frame(b, p + Xv.cross(Yv) * .001, circ(.0155, 10), .0062, .0085, C('#D9A648', .6), Xv, Yv)
        for i in range(4): a = TAU * (i + .5) / 4; blob(b, p + Xv.cross(Yv) * .009 + Xv * math.cos(a) * .0186 + Yv * math.sin(a) * .0186, .0024, C('#8A5A24', .5))
    # patches: three hands, three colours
    for s_, t, w_, h_, c, an in ((.56, .40, .034, .024, '#8FB4C4', .12), (.42, .20, .026, .020, '#E3B34A', -.2), (.74, .26, .030, .018, '#B98B58', .06)):
        p, q, e = on(s_, t), on(s_, t - .06), on(s_ + .02, t); Yv = (q - p).normalized(); Xv = (e - p).normalized(); Xv = Xv if Xv.x > 0 else -Xv; N = Xv.cross(Yv); X2 = Xv * math.cos(an) + Yv * math.sin(an); Y2 = Yv * math.cos(an) - Xv * math.sin(an); slab(b, p + N * .003, rect(w_, h_, .003, full=True), .0032, C(c), X2, Y2, tint=jt(r, .06)); [blob(b, p + N * .0068 + X2 * sx * w_ * .38 + Y2 * sy * h_ * .32, .0020, C(INK)) for sx in (-1, 1) for sy in (-1, 1)]
    # stovepipe with a cowl
    q = V((.066, .030, .130)); stick(b, [q, q + V((.002, 0, .050)), q + V((.008, -.004, .066))], .0088, C('#5B6670', .4), n=7); turn(b, [(.0150, .066), (.0140, .072), (.006, .080), (0, .081)], C('#5B6670', .4), q + V((.009, -.004, 0)), n=8); turn(b, [(.0125, -.004), (.0105, .006)], C('#D9A648', .5), q + V((0, 0, .004)), n=8)
    # washing line: Dot's red jumper, Tuck's sensible trousers, Fen's one sock
    P1 = V((.170, -.098, 0)); stick(b, [P1, P1 + V((.004, 0, .070)), P1 + V((.001, 0, .142))], [.0056, .0048, .0040], C('#B7A183'), n=5); stick(b, [P1 + V((-.010, -.006, .128)), P1 + V((.012, .006, .131))], .0030, C('#B7A183'), n=4); A0, A1 = P1 + V((-.002, 0, .134)), V((.026, -.096, .134)); ln = lambda t: A0.lerp(A1, t) + V((0, 0, -.020 * 4 * t * (1 - t))); stick(b, [ln(t) for t in (0, .25, .5, .75, 1)], .0015, C(ROPE), n=3)
    def cloth(t, pts, c, tint=None):
        o = ln(t); X_ = (A0 - A1); X_.z = 0; X_.normalize(); n = len(pts); f = [o + X_ * x + V((0, 0, z)) + V((0, -1, 0)) * (.0030 + r.uniform(-.001, .001)) for x, z in pts]; k = [o + X_ * x + V((0, 0, z)) + V((0, 1, 0)) * .0025 for x, z in pts]; cc = [sum(q, V()) / n for q in (f, k)]; cc[0] += V((0, -.003, 0)); cc[1] += V((0, .003, 0)); b.add(f + [cc[0]], [(i, (i + 1) % n, n) for i in range(n)], C(c), tint, V((0, -1, 0))); b.add(k + [cc[1]], [((i + 1) % n, i, n) for i in range(n)], C(c), tint, V((0, 1, 0))); b.add(f + k, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], C(c), (.85, .85, .85), None)
    cloth(.19, [(-.010, .001), (.010, .001), (.021, -.012), (.0165, -.018), (.0100, -.011), (.0100, -.034), (-.0100, -.034), (-.0100, -.011), (-.0165, -.018), (-.021, -.012)], '#D8443A'); cloth(.47, [(-.0095, .001), (.0095, .001), (.0115, -.036), (.0025, -.036), (0, -.014), (-.0025, -.036), (-.0115, -.036)], '#3E6E9E'); cloth(.70, [(-.0040, .001), (.0045, .001), (.0045, -.014), (.0120, -.018), (.0115, -.024), (-.0030, -.023)], '#E9B53C')
    # the bucket swing on a crooked gallows
    G = V((-.158, -.092, 0)); stick(b, [G, G + V((-.006, 0, .075)), G + V((.004, -.002, .128)), G + V((.040, -.010, .140)), G + V((.056, -.012, .134))], [.0070, .0062, .0056, .0046, .0036], C('#B7A183'), n=6); stick(b, [G + V((.000, 0, .098)), G + V((.024, -.006, .134))], .0036, C('#B7A183'), n=4); T_ = G + V((.044, -.010, .134)); q = T_ + V((.006, 0, -.094)); [stick(b, [T_ + V((0, 0, .002)), q + V((s_ * .0165, 0, .018))], .0017, C(ROPE), n=3) for s_ in (-1, 1)]; turn(b, [(0, -.008), (.0115, -.008), (.0165, .016), (.0180, .018), (.0150, .017), (0, .004)], C('#6FA3B8', .4), q, n=10, rot=(0, .10, 0), tints=[(1, 1, 1)] * 5 + [(.5, .5, .5)]); turn(b, [(.0148, .007), (.0158, .010), (.0160, .013)], C('#F1E4C8', .4), q, n=10, rot=(0, .10, 0))
    # three pairs of boots, a toy boat, a bucket and spade's worth of shells
    for i, (c, s_) in enumerate((('#D8443A', 1.0), ('#3E6E9E', .84), ('#E9B53C', .70))):
        for k in (0, 1): x = .060 + .024 * i + .0095 * k * s_; stick(b, [(x, y - .004, .018 * s_), (x, y - .005, .006 * s_), (x + .001, y - .013 * s_ - .004, .005 * s_)], [.0050 * s_, .0056 * s_, .0048 * s_], C(c, .4), n=5)
    hull(b, .040, .018, .010, ['#D8443A', '#F1E4C8'], M=Matrix.Translation((-.030, -.116, .001)) @ Euler((0, .15, .9)).to_matrix().to_4x4(), n=5, strakes=2, gun=None, r=r); stick(b, [(-.030, -.116, .004), (-.029, -.117, .034)], .0016, C(WOOD), n=3); b.add([(-.0285, -.117, .033), (-.028, -.119, .012), (-.012, -.127, .013)], [(0, 1, 2), (2, 1, 0)], C('#F6F1E6'))
    for x, yy, c in ((-.056, -.082, '#E58F86'), (-.066, -.090, '#F1E4C8'), (-.048, -.092, '#E3B34A'), (-.074, -.080, '#9A86B0')): blob(b, (x, yy, .003), (.0062, .005, .0042), C(c, .3), r=r)
    plant(b, (.114, -.062, 0), .018, r, flowers=(PINK, '#F6F1E6'), n=4)
    return make('smallsBoat', [*big, b, g], 4900, warp=bent(kx=-.03, tw=.05, wob=.006, f=8, seed=38))


# ================================================================ boats at the quay (bow toward -Y)
def marketBoat():
    """Marguerite's. Broad and green under a striped canopy, brass scales, eyes on the bow, a rail to dry her wings on"""
    r = random.Random(41); b, g = Bag('m'), Bag('mg'); L, B, H = .455, .200, .082; gn = '#4F8A4E'
    P = hull(b, L, B, H, ['#2F5E45', gn, '#5E9A58', '#F1E4C8', gn], inner='#A9784A', n=9, strakes=5, gun='#D8543A', r=r, stern=.80, gr=.0070, floor=.45, bow=.9)
    top = lambda s_, sd=1: V((sd * P(s_, 1)[0], P(s_, 1)[1], P(s_, 1)[2]))
    stick(b, [(0, -L / 2 - .010, .030), (0, -L / 2 - .024, .092), (0, -L / 2 - .024, .142)], [.0062, .0075, .0060], C('#D8543A', .2), n=6); blob(b, (0, -L / 2 - .024, .150), .0105, C(MUSTARD, .5), sub=1)
    for sd in (-1, 1):       # the painted eyes
        p, q, e = P(.115, .80), P(.115, .90), P(.15, .80); Yv = V((sd * q[0], q[1], q[2])) - V((sd * p[0], p[1], p[2])); Xv = V((sd * e[0], e[1], e[2])) - V((sd * p[0], p[1], p[2])); Xv = Xv if sd < 0 else Xv; Yv.normalize(); Xv.normalize(); Xv = -Xv if Xv.cross(Yv).x * sd < 0 else Xv; N = Xv.cross(Yv).normalized(); O = V((sd * p[0], p[1], p[2])) + N * .003
        slab(b, O, circ(.0165, 9, .72), .0030, C('#F6F1E6', .3), Xv, Yv); slab(b, O + N * .0025, circ(.0085, 8), .0022, C('#2E6CA8', .5), Xv, Yv); slab(b, O + N * .0042, circ(.0042, 6), .0018, C(BLACK, .9), Xv, Yv); stick(b, [O + Xv * -.018 + Yv * .010 + N * .002, O + Yv * .0165 + N * .002, O + Xv * .018 + Yv * .010 + N * .002], .0024, C(INK), n=3)
    # canopy on four posts
    y0, y1, w, zt = -.075, .135, .088, .206
    for sx in (-1, 1):
        for yy in (y0 + .012, y1 - .012): stick(b, [(sx * w * .93, yy, .055), (sx * w * .95, yy + r.uniform(-.003, .003), zt - .004)], [.0052, .0046], C('#8A6A4A'), n=5)
    n = 11; m = 6; vs, fs, tt = [], [], []; cm = (C('#F6EDDC'), C(gn), C('#F6EDDC'), C('#D8543A'))
    for i in range(n):
        ya, yb = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n; vs = []
        for yy, lift in ((ya, 0), ((ya + yb) / 2, .0024), (yb, 0)):
            sag = -.010 * math.sin(math.pi * (yy - y0) / (y1 - y0))
            for k in range(m + 1): t = -1 + 2 * k / m; vs.append((t * w * 1.12, yy, zt + .040 * (1 - t * t) ** .9 + sag + lift - .002))
        fs = [(q * (m + 1) + k, q * (m + 1) + k + 1, (q + 1) * (m + 1) + k + 1, (q + 1) * (m + 1) + k) for q in (0, 1) for k in range(m)]; b.add(vs, fs, cm[i % 4], jt(r, .05), V((0, 0, 1)))
        for sx, k in ((-1, 0), (1, m)):
            a_, b_, c_ = [V(vs[q * (m + 1) + k]) for q in range(3)]; dz = V((sx * .003, 0, -.016 * r.uniform(.85, 1.15))); b.add([a_, b_, c_, a_ + dz * .55, b_ + dz * 1.1, c_ + dz * .55], [(0, 1, 4, 3), (1, 2, 5, 4)], cm[i % 4], (.88, .86, .86), V((sx, 0, 0)))
    vs = [(t * w * 1.12, y0 - .001, zt + .040 * (1 - t * t) ** .9 - .002) for t in [-1 + 2 * k / 6 for k in range(7)]]; vs += [(x, y - .004, z - (.018 if k % 2 else .011)) for k, (x, y, z) in enumerate(vs)]; b.add(vs, [(k, k + 1, k + 8, k + 7) for k in range(6)], C('#D8543A'), jt(r), V((0, -1, 0)))
    # crates of things that shine
    def fruit(cols, q_, k):
        def F(p, w_, d_, rot):
            for i in range(k):
                for j in range(2): blob(b, p + V((w_ * ((i + .5) / k - .5) * .86, d_ * (j - .5) * .44, q_ * .25 + r.uniform(0, .003))), q_ * r.uniform(.9, 1.1), C(r.choice(cols), .3), sub=1, r=r, jit=.05)
        return F
    zf = .038
    for x, yy, w_, d_, h_, ro, cs, q_, k in ((-.046, -.088, .058, .044, .030, .06, ('#EE8A2E', '#F0A23A'), .0098, 3), (.044, -.092, .054, .042, .028, -.08, ('#D23F2E', '#C94F3D'), .0088, 3), (-.052, -.030, .054, .046, .036, 0, ('#E9D24A', '#DFC53A'), .0092, 3), (.054, -.026, .052, .048, .034, .05, ('#7A5A9A', '#8E6BB0'), .0088, 3)): crate(b, (x, yy, zf), w_, d_, h_, col=r.choice((WOOD, '#A98458')), rot=ro, r=r, slats=2, fill=fruit(cs, q_, k))
    # counter plank across, with the scales
    slab(b, (0, .034, .092), rect(.176, .036, .003, full=True), .008, C('#B9956A'), X=(1, 0, 0), Y=(0, 1, 0), mid=True)
    for x, c, s_ in ((-.070, '#3E7E9E', .0110), (-.048, '#C6703E', .0090), (.074, '#E9DDC4', .0105)): pot(b, (x, .034, .100), s_, c, r=r, n=8, gloss=.6)
    T_ = V((.004, y0 - .012, .212)); br = C('#D9A03A', .7); stick(b, [(-w * .96, y0 + .008, .204), (0, y0 + .006, .214), (w * .96, y0 + .008, .204)], .0040, C('#8A6A4A'), n=4); stick(b, [T_ + V((0, .020, .001)), T_], .0026, C(INK), n=3); stick(b, [T_, T_ + V((0, 0, -.022))], .0018, C(INK), n=3); stick(b, [T_ + V((-.034, 0, -.028)), T_ + V((0, 0, -.021)), T_ + V((.034, 0, -.017))], .0030, br, n=4); blob(b, T_ + V((0, 0, -.021)), .0055, br)
    for sx, z in ((-1, -.028), (1, -.017)):
        e = T_ + V((sx * .034, 0, z)); [stick(b, [e, e + V((math.cos(a) * .015, math.sin(a) * .015, -.036))], .0013, C(INK), n=3) for a in (.5, 2.6, 4.7)]; turn(b, [(0, -.043), (.0120, -.042), (.0180, -.035), (.0150, -.0365), (0, -.040)], br, e, n=10)
    blob(b, T_ + V((-.034, 0, -.060)), .0075, C('#D23F2E', .4), sub=1); blob(b, T_ + V((-.027, .004, -.062)), .0060, C('#E9D24A', .4), sub=1)
    # lanterns, a barrel, sacks, nets of floats, a rug over the side
    for x, yy in ((-w * .98, y0 + .004), (w * .98, y0 + .004), (w * .98, y1 - .004)): lantern(b, g, (x, yy, zt - .010), 1.7, lit='#FFD27A')
    barrel(b, (-.050, .110, zf), .046, '#8A6A4A', r=r); barrel(b, (.048, .118, zf), .040, '#A9784A', r=r); parcel(b, (0, .130, zf), (.040, .034, .030), '#C99A6A', '#3E7E78', .2, r); blob(b, (-.050, .110, .093), (.017, .017, .008), C('#6F9440'), sub=1, r=r, jit=.12)
    stick(b, [(0, .188, .050), (.002, .192, .128)], .0058, C('#8A6A4A'), n=5); stick(b, [(-.046, .190, .124), (.048, .193, .128)], .0050, C('#A98458'), n=5); b.add([(-.034, .186, .131), (.004, .186, .133), (.004, .182, .090), (-.012, .182, .084), (-.034, .182, .092)], [(4, 3, 2, 1, 0)], C('#2E6CA8'), None, V((0, -1, .2))); b.add([(-.034, .194, .131), (.004, .194, .133), (.004, .198, .094), (-.034, .198, .088)], [(0, 1, 2, 3)], C('#2E6CA8'), None, V((0, 1, .2)))       # her drying rail
    for sd in (-1, 1):
        for i, s_ in enumerate((.34, .52, .70, .86)): p = top(s_, sd); blob(b, p + V((sd * .008, 0, -.022)), (.0098, .0098, .0150), C(('#F1E4C8', '#D8543A', '#E3B34A', '#F1E4C8')[i], .2), sub=1, r=r, jit=.04); stick(b, [p + V((0, 0, .003)), p + V((sd * .008, 0, -.010))], .0019, C(ROPE), n=3)
    p = top(.62); q = top(.62, -1)
    for i in range(4): c_ = ('#C94F6D', '#E3B34A', '#3E7E78', '#C94F6D')[i]; yy = p.y - .020 + .0125 * i; e = top(.60)[0]; b.add([(-e + .012, yy, p.z + .006), (-e - .004, yy, p.z + .0085), (-e - .012, yy, p.z - .032), (-e - .012, yy + .0122, p.z - .034), (-e - .004, yy + .0122, p.z + .0085), (-e + .012, yy + .0122, p.z + .006)], [(0, 1, 4, 5), (1, 2, 3, 4)], C(c_), jt(r, .05), V((-1, 0, .8)))
    coil(b, (0, -.160, .062), .020, (1, 0, 0), (0, 1, 0), turns=3, r_=.0040, seed=3); stick(b, [(-.020, -.142, .056), (.020, -.142, .056)], .006, C('#8A6A4A'), n=5)
    return make('marketBoat', [b, g], 5200, warp=bent(kx=.02, wob=.003, seed=41))


def postBoat():
    """The mail: small, blue, brisk. Red pennant, sacks, a lit wheelhouse the size of a cupboard"""
    r = random.Random(42); b, g = Bag('p'), Bag('pg'); big = []; L, B, H = .305, .132, .060; bl = '#3F7FB4'
    P = hull(b, L, B, H, ['#B4432F', bl, '#F4EFE2', bl, '#4A8CC0'], inner='#C4A274', n=9, strakes=5, gun='#2F4858', r=r, stern=.78, gr=.0060, floor=.5, bow=1.0)
    stick(b, [(0, -L / 2 - .008, .020), (0, -L / 2 - .018, .070), (0, -L / 2 - .016, .096)], [.0045, .0056, .0046], C('#2F4858'), n=5)
    # wheelhouse
    yc = .070; big.append(wall('wh', .074, .066, .092, C('#F1E8D4'), (0, yc, .024), tx=.92, ty=.92, dents=6, cuts=7, seed=81, belly=.0)); y = yc - .0325
    window(b, g, At(0, y, .090, 0, -.03), .050, .026, fr=bl, bars=(1, 0), r=r, fw=.005); window(b, g, At(-.0355, yc, .090, -math.pi / 2, -.03), .038, .026, fr=bl, bars=(0, 0), r=r, fw=.005); window(b, g, At(.0355, yc, .090, math.pi / 2, -.03), .038, .026, fr=bl, bars=(0, 0), r=r, fw=.005)
    S = slope((-.045, yc - .046, .114), (.045, yc - .046, .114), (-.043, yc + .044, .128), (.043, yc + .044, .128), -.006, -.004); board(b, S, 4, 2, C('#CF3F30'), off=.004, th=.010, under=True); [stick(b, [S(u, 0) + V((0, 0, .006)), S(u, .5) + V((0, 0, .006)), S(u, 1) + V((0, 0, .006))], .0024, C('#A8322A'), n=3) for u in (.02, .34, .66, .98)]
    e = At(0, y - .001, .060, 0, -.02); slab(b, e(), rect(.036, .024, .002, full=True), .003, C('#F6F1E6'), **e.k); [stick(b, [e(s_ * .017, .011, .0032), e(0, -.002, .0036)], .0014, C('#CF3F30'), n=3) for s_ in (-1, 1)]; blob(b, e(0, -.002, .004), (.0035, .002, .0035), C('#CF3F30', .4))      # an envelope for a badge
    turn(b, [(.0070, 0), (.0062, .022), (.0085, .024), (.0085, .029), (0, .028)], C('#2F4858', .4), (.024, yc + .022, .124), n=7)
    # mast and pennant
    M0 = V((-.022, yc + .030, .118)); stick(b, [M0, M0 + V((.002, .002, .085))], [.0040, .0030], C('#8A6A4A'), n=5); blob(b, M0 + V((.002, .002, .088)), .0050, C(MUSTARD, .5)); p = M0 + V((.002, .002, .080)); fl = [p, p + V((.004, .026, .003)), p + V((-.003, .050, -.004)), p + V((.003, .072, -.013)), p + V((-.002, .048, -.017)), p + V((.004, .025, -.024)), p + V((0, 0, -.030))]
    for s_ in (-1, 1): b.add([q + V((s_ * .0011, 0, 0)) for q in fl], [(0, 1, 5, 6), (1, 2, 4, 5), (2, 3, 4)], C('#D8342A'), [(1, 1, 1), (.85, .85, .85), (1.1, 1.1, 1.1), (1, 1, 1), (1.1, 1.1, 1.1), (.85, .85, .85), (1, 1, 1)], V((s_, 0, 0)))
    # sacks, parcels, a crate of letters, a lamp on the bow
    for x, yy, z, q, c, t in ((-.022, -.004, .028, .0235, '#E2D2AC', .2), (.024, -.012, .027, .0215, '#D6C296', -.25), (.002, -.034, .026, .0195, '#EBDCC0', .1), (.002, -.010, .054, .0190, '#D6C296', .35)):
        big.append(ell(f'sack{x}{z}', (x, yy, z + q * .72), (q, q * .92, q * .98), C(c), power=.86, sub=3, dents=6, dent=.0022, dr=.010, rot=(.1, t, 0))); big[-1]['wt'] = .55; n_ = V((x + q * math.sin(t) * .9, yy - q * .08, z + q * 1.62)); turn(b, [(.0055, -.004), (.0042, 0), (.0085, .0085), (0, .005)], C(c), n_, n=6, rot=(.1, t, 0), r=r, jit=.12); turn(b, [(.0054, -.0025), (.0062, 0), (.0050, .0022)], C('#CF3F30'), n_, n=6, rot=(.1, t, 0))
    parcel(b, (-.020, -.056, .030), (.030, .024, .018), '#B98B58', '#CF3F30', .15, r); parcel(b, (.022, -.058, .030), (.022, .022, .022), '#8FB4C4', '#F6F1E6', -.2, r); parcel(b, (-.018, -.055, .048), (.018, .016, .010), '#E9DDC4', '#3E7E78', .4, r)
    stick(b, [(0, -.112, .058), (0, -.114, .100), (0, -.124, .106)], .0030, C(INK), n=4); lantern(b, g, (0, -.126, .105), 1.3, lit='#FFD27A')
    for sd in (-1, 1):
        for s_ in (.36, .62, .86): p = V((sd * P(s_, 1)[0], P(s_, 1)[1], P(s_, 1)[2])); blob(b, p + V((sd * .007, 0, -.018)), (.0085, .0085, .0125), C('#F1E4C8' if s_ != .62 else '#D8543A', .2), sub=1, r=r, jit=.04); stick(b, [p + V((0, 0, .003)), p + V((sd * .007, 0, -.008))], .0018, C(ROPE), n=3)
    ringp = At(.0375, yc + .004, .056, math.pi / 2); stick(b, [ringp(math.cos(TAU * i / 9) * .0125, math.sin(TAU * i / 9) * .0125, .003) for i in range(10)], .0042, C('#F6F1E6'), n=5, loop=True, tint=None); [slab(b, ringp(math.cos(a) * .0125, math.sin(a) * .0125, .0055), rect(.0065, .009, .001), .0022, C('#D8342A'), X=ringp.X * math.sin(a) - ringp.Y * math.cos(a), Y=ringp.X * math.cos(a) + ringp.Y * math.sin(a)) for a in (.8, 2.4, 3.9, 5.5)]
    return make('postBoat', [*big, b, g], 3300, warp=bent(kx=.03, wob=.0025, seed=42))


# ================================================================ street furniture
def lampPost():
    """June's round. Crooked iron, a hat on the light, a note tied where only the stonemason would look"""
    r = random.Random(51); b, g, lg = Bag('lp'), Bag('lpg'), Bag('lpl'); ir = '#3D5560'; pts = [(0, 0, .012), (.004, 0, .070), (-.006, .001, .140), (.004, .002, .205), (.000, 0, .252), (-.018, -.004, .272), (-.038, -.006, .266), (-.045, -.006, .250)]
    big = [lathe('foot', [(0, 0), (.024, 0), (.0255, .006), (.018, .013), (.0135, .024), (.0150, .029), (.0100, .036), (0, .038)], C(ir, .3), dents=4, seg=24)]; stick(b, pts, [.0092, .0084, .0076, .0070, .0064, .0056, .0048, .0042], C(ir, .3), n=7, per=2)
    for z, q in ((.072, .0125), (.206, .0105)): turn(b, [(q * .8, -.005), (q, 0), (q * .8, .005)], C(ir, .3), V((.004, .001 if z < .1 else .002, z)), n=8)
    stick(b, [(.004, 0, .222), (-.016, -.003, .246), (-.022, -.004, .262)], .0030, C(ir, .3), n=4); stick(b, [(-.020, .002, .212), (.028, .002, .216)], .0038, C(ir, .3), n=5)
    P = V((-.045, -.006, .240)); turn(b, [(.030, -.010), (.032, -.006), (.020, .006), (.008, .013), (.004, .020), (0, .021)], C(NAVY, .3), P, n=12, r=r, jit=.02); turn(b, [(.0115, -.054), (.0135, -.050), (.0115, -.046)], C(ir, .3), P, n=8); blob(b, P + V((0, 0, -.056)), .0045, C(MUSTARD, .5))
    turn(lg, [(0, -.050), (.0120, -.048), (.0205, -.036), (.0225, -.027), (.0195, -.015), (.0120, -.007), (0, -.006)], glow('#FFE2A2', 2), P, n=12, tints=[(1, .66, .36), (1, .72, .42), (1, .88, .66), (1, 1, .9), (1, .92, .72), (1, .8, .5), (1, .8, .5)])
    a = At(.005, -.0085, .118, .15); slab(b, a(0, 0, 0), rect(.017, .020, .001, full=True), .0016, C('#F6F1E6'), X=a.X + V((0, 0, .15)), Y=a.Y - V((.15, 0, 0))); turn(b, [(.0092, -.0025), (.0102, 0), (.0092, .0025)], C('#D8544A'), (-.002, .000, .127), n=7)
    barnacles(b, [((.010, -.020, .008), (.3, -1, .4)), ((-.004, -.0235, .006), (-.1, -1, .3)), ((.018, -.014, .012), (.7, -.8, .6))], r, .0055); plant(b, (-.020, -.014, 0), .012, r, n=3)
    return make('lampPost', {'body': (None, [*big, b]), 'lamp': (P, [lg])}, 1100, warp=bent(wob=.003, seed=51))


def shingleroof(b, w, z, rise, dp, cols, seed, rows=2, tw=.022, at=(0, 0), under=DWOOD, cap=None):
    return gable(b, w, dp, z, rise, ax='x', at=at, rows=rows, tw=tw, cols=cols, seed=seed, oe=.006, og=.006, sag=.003, flare=.002, caps=3, capr=.0045, t=.003, under=under, cap=cap or DWOOD)


def tideBoard():
    r = random.Random(52); b = Bag('tb'); big = []
    for s_ in (-1, 1): stick(b, [(s_ * .050, -.014, 0), (s_ * .042, .006, .142)], [.0058, .0050], C(WOOD), n=5, tint=jt(r))
    stick(b, [(0, .050, 0), (.002, .010, .136)], [.0052, .0046], C(DWOOD), n=5); a = At(0, -.0075, .082, 0, -.13); slate = block('slate', (0, 0, 0), (.094, .010, .084), C('#3A4A4C'), dents=6, dent=.0012, round_=.4, cuts=7); slate.data.transform(Matrix.Translation(a(0, -.042, -.004)) @ Euler((-.13, 0, 0)).to_matrix().to_4x4()); big.append(slate)
    frame(b, a(0, 0, -.001), rect(.088, .076, .003, full=True), .010, .010, C('#B08A5A'), **a.k)
    slab(b, a(0, -.046, .006), rect(.112, .012, .002), .012, C('#A07C50'), **a.k, mid=True); stick(b, [a(-.030, -.0395, .013), a(-.014, -.0393, .014)], .0030, C('#F6F1E6'), n=5); stick(b, [a(.000, -.0395, .014), a(.008, -.0395, .010)], .0028, C('#E58F86'), n=5); parcel(b, a(.032, -.040, .012), (.020, .010, .008), '#8FA9B4', '#6E95A6', .1, r)
    shingleroof(b, .116, .143, .020, .034, SLATES, 52, at=(0, .004)); stick(b, [(-.047, .000, .100), (-.062, -.004, .080)], .0016, C(ROPE), n=3); float_(b, (-.063, -.005, .068), .0095, '#D8543A', r=r)
    for x in (-.012, .010): slab(b, a(x, -.058, .002), rect(.0085, .0085, .002), .003, C(MUSTARD), **a.k)
    return make('tideBoard', [*big, b], 1000, warp=bent(kx=.05, wob=.004, seed=52))


def noticeBoard():
    r = random.Random(53); b = Bag('nb')
    for s_ in (-1, 1): stick(b, [(s_ * .062, 0, 0), (s_ * .060, .001, .138)], [.0066, .0056], C(DWOOD), n=5, tint=jt(r))
    a = At(0, -.004, .092)
    for i in range(4): slab(b, a(r.uniform(-.001, .001), -.030 + .0205 * i, 0), rect(.128, .0195, .002, full=True), .008, C(('#B9956A', '#A98458', '#C4A274', '#A07C50')[i]), **a.k, tint=jt(r, .08), r=r, jit=.0012, mid=True)
    slab(b, (0, .004, .092), rect(.126, .080, .002, full=True), .005, C('#8A6A4A'), X=(-1, 0, 0), tint=(.9, .9, .9))
    for x, z, w, h, c, an, pc in ((-.040, .010, .032, .040, '#F6F1E6', .08, '#D8543A'), (-.006, .016, .026, .026, '#F2D98A', -.12, '#2E6CA8'), (.030, .008, .034, .042, '#EBDCC0', .05, '#3E7E78'), (-.008, -.018, .030, .022, '#F0B8AE', .10, '#E3B34A'), (.046, -.020, .018, .016, '#B8D4DA', -.2, '#D8543A')):
        X, Y = V((math.cos(an), 0, math.sin(an))), V((-math.sin(an), 0, math.cos(an))); O = a(x, z, .0082); vs = [O + X * sx * w / 2 + Y * sy * h / 2 + a.N * o for sx, sy, o in ((-1, -1, .0045), (0, -1, .0015), (1, -1, .003), (-1, 1, .001), (0, 1, .0012), (1, 1, .001))]; b.add(vs, [(0, 1, 4, 3), (1, 2, 5, 4)], C(c), [(1, 1, 1)] * 3 + [(.93, .92, .9)] * 3, a.N); blob(b, O + Y * h * .40 + a.N * .0025, .0036, C(pc, .7))
        if h > .03: [slab(b, O + Y * (h * .16 - .0075 * k) + a.N * .0016, rect(w * (.62 - .12 * (k == 2)), .0020, .0003), .0010, C('#9A948A'), X, Y) for k in range(3)]
    shingleroof(b, .146, .140, .024, .038, ('#4F8F88', '#3E7E78', '#64A39A'), 53, tw=.024, cap='#2E5F5A'); plant(b, (.064, -.012, 0), .013, r, flowers=(PINK,), n=3); plant(b, (-.066, -.010, 0), .011, r, n=3)
    return make('noticeBoard', [b], 1100, warp=bent(kx=-.05, wob=.004, seed=53))


def bench():
    """a plank on two beach stones, the back a broken oar"""
    r = random.Random(54); b = Bag('be'); big = []
    for s_ in (-1, 1): big.append(block(f's{s_}', (s_ * .054, .004, 0), (.034, .044, .034), C(('#8E8B84', '#9A948A')[s_ > 0]), dents=5, dent=.003, round_=.7, cuts=5, rot=.2 * s_))
    for i, (yy, c) in enumerate(((-.013, '#B9956A'), (.012, '#A98458'))): slab(b, (r.uniform(-.002, .002), yy, .034), rect(.162 - .008 * i, .0235, .003, full=True), .009, C(c), X=(1, .01, 0), Y=(0, 1, 0), mid=True, tint=jt(r, .06), r=r, jit=.0015)
    for s_ in (-1, 1): stick(b, [(s_ * .062, .026, .010), (s_ * .064, .036, .084)], [.0056, .0048], C(DWOOD), n=5, tint=jt(r))
    stick(b, [(-.088, .032, .078), (.030, .031, .071), (.052, .031, .070)], [.0052, .0052, .0062], C('#C79A62'), n=6); slab(b, (.076, .0325, .0685), [(-.026, -.006), (-.018, -.012), (.022, -.013), (.028, -.008), (.028, .008), (.022, .012), (-.018, .011), (-.026, .006)], .006, C('#D8543A'), X=(1, 0, -.06), Y=(0, 0, 1), mid=True); slab(b, (.076, .0300, .0685), [(-.026, -.006), (.022, -.012), (.022, .012), (-.026, .006)], .003, C('#D8543A'), X=(-1, 0, .06), Y=(0, 0, 1))
    for i in range(3): stick(b, [(-.064 + .002 * i, .022, .070 + .004 * i), (-.066, .040, .073 + .004 * i)], .0024, C(ROPE), n=4)
    big.append(ell('cush', (-.042, .002, .049), (.022, .017, .0085), C('#C94F6D'), power=.75, sub=3, dents=3, dent=.0014, rot=(.1, .05, .2))); turn(b, [(.0052, 0), (.0066, .009), (.0052, .0085), (0, .004)], C('#F6F1E6', .5), (.044, -.004, .043), n=7, tints=[(1, 1, 1)] * 3 + [(.45, .3, .2)])
    return make('bench', [*big, b], 800, warp=bent(kx=.02, wob=.003, seed=54))


def signpost():
    r = random.Random(55); b = Bag('sp'); big = []; stick(b, [(0, 0, 0), (.003, 0, .08), (-.003, 0, .160), (.001, 0, .206)], [.0095, .0082, .0074, .0066], C(WOOD), n=7, per=2); blob(b, (.001, 0, .213), .0105, C('#D8543A', .3), sub=1)
    for z, an, L, c, s_ in ((.182, .22, .078, '#4F8F88', 1), (.154, -.30, .070, '#E3B34A', -1), (.126, .10, .066, '#D9634A', 1), (.100, -.15, .050, '#8FB4C4', -1)):
        X = V((s_ * math.cos(an), -math.sin(an) * .8, r.uniform(-.06, .08))).normalized(); w = .0095; O = V((0, -.007, z)); pts = [(-.014, -w), (L * .82, -w * 1.05), (L, 0), (L * .82, w * 1.05), (-.014, w), (-.010, 0)]
        for side in (1, -1): slab(b, O + V((0, .002 * (1 - side), 0)), pts if s_ * side > 0 else [(-x, y) for x, y in pts[::-1]], .0052, C(c), X=X if s_ * side > 0 else -X, Y=(0, 0, 1), tint=jt(r, .06), base=0)
        blob(b, O + V((0, -.006, 0)), .0028, C(INK))
        N = V((0, -1, 0)); q = O + X * L * .42 + N * .0058
        if c == '#E3B34A': slab(b, q, [(-.010, -.0045), (.008, -.0045), (.012, .002), (-.012, .002)], .0016, C(NAVY), X=(1, 0, 0)); b.add([q + V((-.001, -.001, .003)), q + V((-.001, -.001, .0095)), q + V((.008, -.001, .003))], [(0, 1, 2)], C(NAVY), None, N)       # a boat
        elif s_ > 0 and z > .15: slab(b, q, circ(.0052, 7), .0016, C('#F6F1E6'), X=(1, 0, 0)); [b.add([q + V((math.cos(t - .3) * .0062, -.001, math.sin(t - .3) * .0062)), q + V((math.cos(t + .3) * .0062, -.001, math.sin(t + .3) * .0062)), q + V((math.cos(t) * .0095, -.001, math.sin(t) * .0095))], [(0, 1, 2)], C('#F6F1E6'), None, N) for t in [TAU * i / 6 for i in range(6)]]       # a sun: the hill
        elif s_ > 0: fish(b, q + V((0, -.001, 0)), .024, '#F6F1E6', eye=False)
        else: slab(b, q, [(-.004, -.005), (.004, -.005), (.005, .001), (0, .006), (-.005, .001)], .0016, C('#F6F1E6'), X=(1, 0, 0))       # a house
    for x, y, q in ((.012, -.008, .012), (-.013, -.004, .010), (.002, .013, .011), (-.004, -.014, .009)): blob(b, (x, y, q * .4), (q, q * .9, q * .75), C(r.choice((ROCK, '#8E8B84'))), sub=1, r=r, jit=.1)
    coil(b, (-.002, -.009, .066), .013, seed=4); 
    return make('signpost', [b], 1000, warp=bent(kx=.05, bend=.1, wob=.004, seed=55))


def postbox():
    r = random.Random(56); b = Bag('pb'); red = '#CF3F30'; big = [lathe('box', [(0, 0), (.0275, 0), (.0285, .008), (.0245, .013), (.0245, .080), (.0280, .083), (.0284, .087), (.0262, .092), (.0170, .1005), (.0060, .1035), (0, .104)], C(red, .35), dents=8, dent=.0016, seg=32)]; a = At(0, -.0245, .070); slab(b, a(0, 0, -.001), rect(.030, .0055, .001), .0022, C(INK), **a.k); slab(b, a(0, .0055, -.001), rect(.036, .0048, .001), .0070, C(red, .35), **a.k, tint=(1.2, 1.2, 1.2)); slab(b, a(0, -.018, -.0015), rect(.022, .018, .002, full=True), .003, C('#F6F1E6'), **a.k); stick(b, [a(-.006, .002, .002), a(.012, .004, .010)], .0012, C('#F6F1E6'), n=3); slab(b, a(.004, .001, .003), rect(.016, .012, .001), .0014, C('#F2E6C8'), X=(1, -.2, .12), Y=(0, -.45, .8)); blob(b, a(.012, -.034, 0), .0026, C(MUSTARD, .7))
    turn(b, [(.0285, 0), (.0298, .002), (.0292, .010), (.0255, .0135)], C(INK, .4), n=14); turn(b, [(.0058, .1025), (.0066, .106), (.0040, .1115), (0, .1125)], C(red, .35), n=8); barnacles(b, [((.014, -.0245, .006), (.4, -1, .2)), ((-.012, -.026, .009), (-.3, -1, .2)), ((.005, -.0285, .005), (.1, -1, .2))], r, .0055); plant(b, (-.026, -.014, 0), .012, r, n=3, flowers=('#F6F1E6',))
    return make('postbox', [*big, b], 800, warp=bent(kx=-.08, wob=.003, seed=56))


def barrel_():
    r = random.Random(57); b = Bag('bl'); n = 12; s_ = .080       # each stave its own piece
    for i in range(n):
        a0, a1 = TAU * (i + .04) / n, TAU * (i + .96) / n; vs, tt = [], []; tn = jt(r, .12)
        for q, z in ((.026, 0), (.0315, .022), (.0335, .040), (.0315, .060), (.0265, .083 + r.uniform(-.0012, .0012)), (.0225, .083)):
            for a, e in ((a0, -.0012), ((a0 + a1) / 2, .0010), (a1, -.0012)): vs.append(((q + e) * math.cos(a), (q + e) * math.sin(a), z)); tt.append(tn)
        b.add(vs, [(j * 3 + k, j * 3 + k + 1, j * 3 + k + 4, j * 3 + k + 3) for j in range(5) for k in range(2)], C(('#A9784A', '#9A6C42', '#B98B58')[i % 3]), tt)
    turn(b, [(.0245, .0005), (.0322, .040), (.0245, .080)], C(DWOOD), n=8, tint=(.5, .5, .5))
    for z, q in ((.012, .0312), (.030, .0352), (.056, .0346), (.072, .0313)): turn(b, [(q - .0014, -.0036), (q + .0010, -.0010), (q - .0002, .0040)], C('#4A5660', .4), (0, 0, z), n=12)
    turn(b, [(.0245, .0765), (0, .0770)], C('#8FC4C8', .85), (0, 0, 0), n=12); leaf(b, (.006, .004, .0775), (1, .3, .1), .014, .008, C('#C98A3A'), droop=.1); stick(b, [(.0315, -.012, .034), (.040, -.016, .036)], .0028, C(MUSTARD, .6), n=5); stick(b, [(.038, -.015, .036), (.038, -.015, .030)], .0024, C(MUSTARD, .6), n=4)
    return make('barrel', [b], 800, warp=bent(kx=.03, wob=.002, seed=57))


def crates():
    r = random.Random(58); b = Bag('cr')
    def apples(p, w, d, rot):
        for i in range(4):
            for j in range(3): blob(b, p + V((w * ((i + .5) / 4 - .5) * .88, d * ((j + .5) / 3 - .5) * .84, .003 + r.uniform(0, .003))), .0072, C(r.choice(('#D8443A', '#C94F3D', '#E0A83A', '#9DB04A')), .3), sub=1, r=r, jit=.05)
    crate(b, (-.026, .006, 0), .062, .050, .040, WOOD, .06, r); crate(b, (.036, .002, 0), .050, .046, .034, '#A98458', -.12, r, fill=apples); crate(b, (-.024, .004, .041), .052, .042, .034, '#B9956A', -.10, r, lid=True)
    stick(b, [(-.050, -.018, .078), (-.024, -.022, .0785), (.002, -.016, .078)], .002, C(ROPE), n=3); slab(b, (-.020, .000, .0752), rect(.034, .026, .002, full=True), .0035, C('#D8543A'), X=(1, .2, 0), Y=(-.2, 1, 0)); slab(b, (-.020, .000, .0752), rect(.009, .027, .001), .0042, C('#F1E4C8'), X=(1, .2, 0), Y=(-.2, 1, 0)); float_(b, (.056, -.034, .0105), .0110, '#E3B34A', r=r, tilt=(1.4, 0, .6))
    return make('crates', [b], 1100, warp=bent(wob=.003, seed=58))


def netwrap(b, S, nu, nv, rr, col, closed=False, r=None):
    """a coarse knotted net laid over a surface"""
    for i in range(nu + (0 if closed else 1)):
        for d in (1, -1):
            pts = [S(((i + d * .5 * j) / nu) % 1 if closed else max(0, min(1, (i + d * .5 * j) / nu)), j / nv) for j in range(nv + 1)]
            stick(b, pts, rr, C(col), n=3, cap=.1)


def lobsterPot():
    r = random.Random(59); b = Bag('lo'); W, R = .068, .034; wd = C('#B9956A')
    for i in range(5): slab(b, (0, -.026 + .013 * i, .002), rect(W, .0105, .001), .005, wd, X=(1, 0, 0), Y=(0, 1, 0), tint=jt(r, .12), r=r, jit=.0008)
    arc = lambda x, t: V((x, -R * math.cos(math.pi * t), .006 + R * 1.05 * math.sin(math.pi * t) ** .85))
    for x in (-W / 2 + .003, 0, W / 2 - .003): stick(b, [arc(x, t / 6) for t in range(7)], .0034, C('#8A6A4A'), n=5, tint=jt(r))
    for t in (.16, .38, .62, .84): p, q = arc(-W / 2, t), arc(W / 2, t); stick(b, [p, q], .0030, wd, n=4, tint=jt(r))
    N = '#4F8F88'; netwrap(b, lambda u, v: arc(-W / 2 + W * u, .06 + .88 * v), 4, 5, .0014, N)
    for s_ in (-1, 1):
        x = s_ * (W / 2 - .003); [stick(b, [V((x, math.cos(a) * .0125, .022 + math.sin(a) * .0125)), arc(x, .5 - math.cos(a) * .48) if math.sin(a) > -.1 else V((x, math.cos(a) * .032, .007))], .0013, C(N), n=3) for a in [TAU * i / 7 for i in range(7)]]; stick(b, [V((x, math.cos(TAU * i / 8) * .0125, .022 + math.sin(TAU * i / 8) * .0125)) for i in range(9)], .0022, C(N), n=4, loop=True)
    stick(b, [(.030, -.020, .034), (.046, -.034, .012), (.036, -.046, .004), (.020, -.050, .0035)], .0021, C(ROPE), n=4, per=2); float_(b, (.012, -.050, .0085), .0105, '#D8543A', r=r, tilt=(0, 1.5, .4)); plant(b, (-.030, -.030, .0), .010, r, cols=('#6E7E36', '#86924A'), n=3); stick(b, [(-.010, 0, .042), (0, 0, .050), (.010, 0, .042)], .0024, C(ROPE), n=4)
    return make('lobsterPot', [b], 1100, warp=bent(wob=.003, seed=59))


def netRack():
    r = random.Random(60); b = Bag('nr')
    for x in (-.098, .098): [stick(b, [(x + r.uniform(-.003, .003), s_ * .030, 0), (x * .985, -s_ * .006, .148)], [.0060, .0050], C(WOOD), n=5, tint=jt(r)) for s_ in (-1, 1)]
    stick(b, [(-.112, 0, .137), (0, .001, .133), (.112, 0, .138)], [.0056, .0060, .0054], C('#A98458'), n=6)
    S = lambda u, v: V((-.088 + .176 * u + .006 * math.sin(v * 5 + u * 3), -.007 - .016 * math.sin(math.pi * v) - .006 * math.sin(u * 14), .140 - (.112 + .012 * math.sin(u * 7)) * v)); netwrap(b, S, 7, 5, .0019, '#4F8F88'); stick(b, [S(i / 9, 1) for i in range(10)], .0024, C(ROPE), n=3); stick(b, [S(i / 9, 0) + V((0, 0, .003)) for i in range(10)], .0026, C(ROPE), n=3)
    for i in range(5): u = .08 + .21 * i; blob(b, S(u, 1) + V((0, -.002, -.003)), (.0085, .0075, .0072), C(('#D8543A', '#E3B34A', '#F1E4C8')[i % 3], .3), sub=1, r=r, jit=.04)
    q = S(.36, .42); arms = [q + V((math.cos(t) * .017, -.004, math.sin(t) * .017)) for t in [TAU * k / 5 + .3 for k in range(5)]]; [stick(b, [q + V((0, -.004, 0)), a_], [.0058, .0018], C('#E8863A'), n=4) for a_ in arms]       # a star nobody noticed
    coil(b, (.103, -.010, .094), .016, turns=2, seed=6); turn(b, [(.013, 0), (.0165, .019), (.0175, .021), (.0145, .020), (0, .012)], C('#6FA3B8', .4), (.074, -.028, 0), n=9)
    return make('netRack', [b], 1200, warp=bent(kx=.03, wob=.003, seed=60))


def garment(b, ln, X_, t, pts, c, th=.003, r=None, hem=None):
    """a piece of washing hung at t along the line"""
    o = ln(t); n = len(pts); Yb = V((X_.y, -X_.x, 0)).normalized(); sw = lambda x, z: .004 * math.sin(x * 160 + t * 9) * min(1, -z / .02 + .1)
    f = [o + X_ * x + V((0, 0, z)) + Yb * (th + sw(x, z)) for x, z in pts]; k = [o + X_ * x + V((0, 0, z)) - Yb * (th - sw(x, z)) for x, z in pts]; tt = [(1, 1, 1) if z > -.01 or not hem else hem for x, z in pts]
    for q, s_ in ((f, 1), (k, -1)): m = sum(q, V()) / n + Yb * s_ * .003; b.add(q + [m], [(i, (i + 1) % n, n) for i in range(n)], C(c), tt + [(1.05, 1.05, 1.05)], Yb * s_)
    b.add(f + k, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], C(c), (.84, .84, .84), None)


SHIRT = [(-.011, 0), (.011, 0), (.026, -.014), (.020, -.022), (.0125, -.014), (.0135, -.044), (-.0135, -.044), (-.0125, -.014), (-.020, -.022), (-.026, -.014)]
TROUS = [(-.0125, 0), (.0125, 0), (.0150, -.050), (.0035, -.050), (0, -.018), (-.0035, -.050), (-.0150, -.050)]
SHEET = [(-.027, 0), (0, -.001), (.027, 0), (.028, -.028), (.026, -.056), (0, -.053), (-.027, -.057), (-.0275, -.028)]


def washingLine():
    r = random.Random(61); b = Bag('wl')
    for s_ in (-1, 1): stick(b, [(s_ * .146, 0, 0), (s_ * .149, 0, .080), (s_ * .143, 0, .165)], [.0068, .0058, .0048], C('#B7A183'), n=6, tint=jt(r)); stick(b, [(s_ * .143 - .002, -.016, .150), (s_ * .143, .016, .152)], .0040, C('#B7A183'), n=4)
    ln = lambda t: V((-.143 + .286 * t, -.001, .157 - .020 * 4 * t * (1 - t))); stick(b, [ln(i / 7) for i in range(8)], .0018, C(ROPE), n=3); X = V((1, 0, 0))
    garment(b, ln, X, .14, [(-.0045, 0), (.0045, 0), (.0045, -.016), (.013, -.021), (.012, -.027), (-.0035, -.026)], '#D8543A'); garment(b, ln, X, .29, SHIRT, '#4F8F88'); garment(b, ln, X, .52, SHEET, '#F4EDDD', hem=(1.0, .62, .55)); garment(b, ln, X, .745, TROUS, '#2F5E86'); garment(b, ln, X, .90, [(-.012, 0), (.012, 0), (.0125, -.024), (.0, -.028), (-.0125, -.024)], '#E3B34A')
    for t in (.12, .16, .25, .33, .43, .52, .61, .71, .78, .87, .93): slab(b, ln(t) + V((0, -.004, .001)), rect(.0030, .0100, .001), .0030, C('#D9B47E'))
    stick(b, [(.052, .010, 0), (.030, -.002, .150)], [.0040, .0034], C(WOOD), n=5); turn(b, [(.017, 0), (.023, .018), (.0245, .020), (.021, .019), (0, .013)], C('#B98B58'), (-.080, -.010, 0), n=10); blob(b, (-.082, -.012, .019), (.015, .013, .008), C('#F4EDDD'), sub=1, r=r, jit=.12); blob(b, (-.072, -.006, .021), (.010, .009, .007), C('#8FB4C4'), sub=1, r=r, jit=.12)
    return make('washingLine', [b], 1200, warp=bent(wob=.003, seed=61))


def flowerBox():
    r = random.Random(62); b = Bag('fb')
    for s_, ang in ((-1, 0), (1, math.pi)):
        for i in range(2): a = At(0, s_ * .015, .012 + .0135 * i, ang); slab(b, a(0, 0, -.002), rect(.104, .0128, .002, full=True), .006, C(('#4F8F88', '#5E9E96')[i]), **a.k, tint=jt(r, .08), r=r, jit=.0008, mid=True)
    for s_ in (-1, 1): a = At(s_ * .050, 0, .0185, s_ * math.pi / 2); slab(b, a(0, 0, -.002), rect(.034, .028, .002, full=True), .006, C('#4F8F88'), **a.k, mid=True); [stick(b, [(s_ * .040, y, 0), (s_ * .040, y, .008)], .0060, C(DWOOD), n=5) for y in (-.009, .009)]
    slab(b, (0, 0, .024), rect(.098, .028, .002, full=True), .006, C('#5E4030'), X=(1, 0, 0), Y=(0, 1, 0))
    for i in range(9): x = -.044 + .011 * i; blob(b, (x, r.uniform(-.007, .007), .036), (.0105, .0098, .0100), C(r.choice((LEAF, '#7E9A48', '#5A7838'))), sub=1, r=r, jit=.12, tint=(.75, .8, .7), top=(1.15, 1.12, 1))
    for i in range(11): x = -.046 + .0092 * i; c = (PINK, '#C94F6D', MUSTARD, '#F6F1E6', LILAC)[i % 5]; p = V((x, r.uniform(-.013, .008), .046 + r.uniform(-.002, .010))); blob(b, p, .0072, C(c), sub=1, r=r, jit=.12); blob(b, p + V((0, -.003, .0045)), .0030, C(MUSTARD if c != MUSTARD else RUST))
    for x in (-.034, .010, .042): stick(b, [(x, -.012, .034), (x + .003, -.023, .026), (x + .001, -.021, .008)], [.0046, .0050, .0018], C(LEAF), n=3)
    return make('flowerBox', [b], 1000, warp=bent(wob=.0025, seed=62))


def flowerPot():
    r = random.Random(63); b = Bag('fp'); big = [lathe('pot', [(0, 0), (.0155, 0), (.0170, .003), (.0215, .023), (.0250, .0245), (.0255, .031), (.0225, .032), (.0200, .027), (0, .026)], C('#C6703E'), dents=6, dent=.0014, seg=26)]; turn(b, [(.0200, .0150), (.0212, .0165), (.0208, .0190)], C('#F1E4C8'), (0, 0, 0), n=12)
    for i in range(5): a = TAU * i / 5 + .3; leaf(b, (0, 0, .027), (math.cos(a), math.sin(a), .55), .026, .013, C(r.choice((LEAF, '#7E9A48'))), tint=jt(r), droop=.45)
    for i, (x, y, h, c) in enumerate(((-.008, -.004, .060, '#E8604C'), (.009, -.002, .053, '#F0A03A'), (.001, .007, .068, '#E58F86'))):
        stick(b, [(x * .3, y * .3, .026), (x * .8, y, h * .7), (x, y, h)], .0020, C('#5F7F3C'), n=3); p = V((x, y, h)); turn(b, [(.003, -.004), (.0085, -.001), (.0095, .006), (.0070, .013), (.0045, .008), (0, .006)], C(c), p, n=6, r=r, jit=.10, tints=[(.8, .8, .8), (1, 1, 1), (1.05, 1.05, 1.05), (1.1, 1.1, 1.1), (.7, .6, .6), (.6, .5, .5)])       # tulips
    return make('flowerPot', [*big, b], 600, warp=bent(kx=.04, wob=.002, seed=63))


def gardenBed():
    r = random.Random(64); b = Bag('gb'); big = [ell('soil', (0, 0, .004), (.090, .042, .017), C('#5E4030'), power=.7, sub=4, dents=14, dent=.003, dr=.012, lump=.002)]; [setattr(v.co, 'z', max(0, v.co.z)) for v in big[0].data.vertices]
    for i in range(16):
        t = TAU * i / 16 + r.uniform(-.06, .06); x, y = math.copysign(abs(math.cos(t)) ** .6, math.cos(t)) * .092, math.copysign(abs(math.sin(t)) ** .6, math.sin(t)) * .046; blob(b, (x, y, .006), (.0125 * r.uniform(.85, 1.15), .0095, .0090), C(r.choice(('#A8A295', '#8E8B84', '#B9B2A4', '#9A948A'))), sub=1, r=r, jit=.10, rot=(0, 0, t + 1.57), tint=(.8, .8, .8), top=(1.1, 1.1, 1.08))
    for i in range(4):       # cabbages
        c = V((-.064 + .030 * i, -.012 + .002 * (i % 2), .021)); g_ = ('#8FB86A', '#7FAE7A')[i % 2]; blob(b, c + V((0, 0, .002)), .0088, C(g_), sub=1, r=r, jit=.06, top=(1.25, 1.2, 1.1)); [leaf(b, c + V((math.cos(a) * .003, math.sin(a) * .003, -.003)), (math.cos(a), math.sin(a), .55), .0165, .0165, C(g_), tint=jt(r, .1), droop=.12) for a in [TAU * k / 5 + i for k in range(5)]]
    for i in range(5): x = -.066 + .021 * i; [leaf(b, (x, .018, .018), (math.cos(a) * .4, math.sin(a) * .4, 1), .024 + r.uniform(-.003, .003), .0070, C('#6C9A3C'), tint=jt(r), droop=.3) for a in (0.3, 2.3, 4.4)]; blob(b, (x, .017, .019), (.0048, .0048, .0040), C('#EE8A2E'))       # carrots
    for x, y, c in ((.056, .012, '#E3B34A'), (.068, -.012, '#E58F86'), (.050, -.018, '#F6F1E6')): stick(b, [(x, y, .015), (x + .002, y, .050)], .0020, C('#5F7F3C'), n=3); [blob(b, (x + .002 + math.cos(a) * .0062, y - .002 + math.sin(a) * .003, .052 + math.sin(a) * .0055), .0046, C(c)) for a in [TAU * k / 5 for k in range(5)]]; blob(b, (x + .002, y - .0045, .052), .0042, C('#8A5A24')); leaf(b, (x, y, .026), (1, -.3, .4), .016, .009, C(LEAF)); leaf(b, (x, y, .022), (-1, -.3, .4), .016, .009, C(LEAF))
    stick(b, [(-.086, -.026, .008), (-.086, -.026, .034)], .0024, C('#A98458'), n=4); slab(b, (-.086, -.027, .034), rect(.018, .013, .002), .003, C('#F1E4C8'), tint=(1, 1, 1)); blob(b, (-.086, -.031, .034), (.0030, .0018, .0042), C('#EE8A2E'))
    return make('gardenBed', [*big, b], 1200, warp=bent(wob=.002, seed=64))


def buoys():
    r = random.Random(65); b = Bag('bu'); big = []
    for i, (x, y, z, s_, c, bc, tl) in enumerate(((-.020, .006, .036, .036, '#D8543A', '#F6F1E6', (.10, .22, 0)), (.028, -.002, .031, .031, '#E3B34A', '#2F4858', (-.1, -.30, 0)), (.002, -.030, .019, .024, '#3E7E9E', '#F6F1E6', (1.25, .15, .5)))):
        o = lathe(f'bu{i}', [(0, -s_), (s_ * .42, -s_ * .90), (s_ * .66, -s_ * .40), (s_ * .68, s_ * .05), (s_ * .52, s_ * .62), (s_ * .22, s_ * .92), (0, s_ * .98)], C(c, .35), loc=(x, y, z), rot=tl, dents=5, dent=.0014, seg=24); big.append(o); turn(b, [(s_ * .680, -s_ * .26), (s_ * .735, -s_ * .20), (s_ * .740, .0), (s_ * .690, s_ * .08)], C(bc, .3), (x, y, z), n=12, rot=tl)
        R = Euler(tl).to_matrix(); p = V((x, y, z)) + R @ V((0, 0, s_ * .95)); stick(b, [p, p + R @ V((0, 0, s_ * .40))], s_ * .10, C(DWOOD), n=5); stick(b, [p + R @ V((0, 0, s_ * .20)), p + R @ V((.010, 0, s_ * .36)), p + R @ V((.015, 0, s_ * .1))], .0020, C(ROPE), n=3)
    stick(b, [(-.044, -.018, .003), (-.026, -.036, .003), (.006, -.056, .003), (.038, -.038, .003), (.050, -.018, .003)], .0028, C(ROPE), n=4, per=2); coil(b, (.046, -.026, .002), .014, (1, 0, 0), (0, 1, 0), turns=2, seed=2); barnacles(b, [((-.036, -.012, .014), (-.6, -.8, -.2)), ((-.024, -.018, .012), (-.1, -1, -.3))], r, .0055)
    return make('buoys', [*big, b], 900, warp=bent(wob=.002, seed=65))


def anchor():
    r = random.Random(66); b = Bag('an'); ir = C('#5A6E7A', .4); T_ = .16       # leaning on a stone, paint coming off in rust
    stick(b, [(0, 0, .024), (0, 0, .126)], [.0085, .0068], ir, n=7); stick(b, [(-.050, 0, .052), (-.040, 0, .032), (-.018, 0, .018), (0, 0, .013), (.018, 0, .018), (.040, 0, .032), (.050, 0, .052)], [.0045, .0074, .0090, .0098, .0090, .0074, .0045], ir, n=7)
    for s_ in (-1, 1): b.add([(s_ * .052, 0, .064), (s_ * .030, 0, .044), (s_ * .058, 0, .036), (s_ * .045, -.010, .046), (s_ * .045, .010, .046)], [(0, 1, 3), (1, 2, 3), (2, 0, 3), (1, 0, 4), (2, 1, 4), (0, 2, 4)], ir, None, None)
    stick(b, [(-.034, 0, .108), (0, 0, .110), (.034, 0, .107)], [.0046, .0060, .0046], C(DWOOD), n=6); [blob(b, (s_ * .036, 0, .1075), .0072, C(DWOOD), sub=1) for s_ in (-1, 1)]; stick(b, [(math.cos(TAU * i / 9) * .0105, 0, .138 + math.sin(TAU * i / 9) * .0105) for i in range(10)], .0034, ir, n=5, loop=True)
    for i in range(3): blob(b, (r.uniform(-.004, .004), -.006, .05 + .022 * i), (.0042, .0030, .0070), C('#B4532F'), r=r, jit=.2)
    M = Matrix.Translation((0, .004, 0)) @ Euler((-.26, .12, 0)).to_matrix().to_4x4(); b.v = [M @ p for p in b.v]; big = [ell('st', (.010, .040, .016), (.034, .024, .024), C('#8E8B84'), dents=6, dent=.003, lump=.003)]
    stick(b, [(.017, .034, .136), (.026, .010, .110), (.012, -.012, .070), (.030, -.026, .020), (.046, -.030, .004), (.020, -.038, .003), (-.020, -.032, .003), (-.040, -.020, .003)], .0030, C(ROPE), n=5, per=2); barnacles(b, [((-.034, -.004, .034), (-.4, -1, .3)), ((-.026, -.006, .026), (-.1, -1, .3)), ((.030, .018, .030), (.5, -1, .5))], r, .006); plant(b, (.036, .018, 0), .012, r, n=3)
    return make('anchor', [*big, b], 900, warp=bent(wob=.002, seed=66))


def wheelbarrow():
    r = random.Random(67); b = Bag('wb'); wd = '#4F8A6A'
    q = V((-.054, 0, .018)); stick(b, [q + V((math.cos(TAU * i / 12) * .0150, 0, math.sin(TAU * i / 12) * .0150)) for i in range(13)], .0040, C('#6B4A34'), n=5, loop=True); [stick(b, [q + V((math.cos(a) * .015, 0, math.sin(a) * .015)), q - V((math.cos(a) * .015, 0, math.sin(a) * .015))], .0022, C('#B9956A'), n=4) for a in (.3, 1.35, 2.4)]; stick(b, [q + V((0, -.012, 0)), q + V((0, .012, 0))], .0036, C(INK), n=5)
    for s_ in (-1, 1): stick(b, [(-.056, s_ * .010, .018), (.0, s_ * .020, .030), (.074, s_ * .028, .046)], [.0040, .0044, .0044], C('#A98458'), n=5, tint=jt(r)); stick(b, [(.026, s_ * .023, .034), (.030, s_ * .025, 0)], .0042, C('#A98458'), n=5, tint=jt(r)); stick(b, [(.066, s_ * .027, .044), (.082, s_ * .029, .048)], .0056, C('#D8543A'), n=5)
    top = [(-.050, -.026, .062), (.036, -.032, .062), (.036, .032, .062), (-.050, .026, .062)]; bot = [(-.030, -.017, .032), (.022, -.021, .035), (.022, .021, .035), (-.030, .017, .032)]
    for i in range(4):
        j = (i + 1) % 4; A, B_, C_, D = V(bot[i]), V(bot[j]), V(top[j]), V(top[i]); X = (B_ - A).normalized(); O = (A + B_ + C_ + D) / 4; Yv = ((C_ + D) - (A + B_)) / 2; h = Yv.length; Y = Yv.normalized(); N = X.cross(Y); w0, w1 = (B_ - A).length, (C_ - D).length
        for k in (0, 1): t0, t1 = k / 2 - .5, (k + 1) / 2 - .5; ww = lambda t: w0 + (w1 - w0) * (t + .5); slab(b, O, [(ww(t0) / 2, h * t0 + .0005), (ww(t1) / 2, h * t1 - .0005), (-ww(t1) / 2, h * t1 - .0005), (-ww(t0) / 2, h * t0 + .0005)], .0040, C(wd), X, Y, tint=jt(r, .08))
        slab(b, O, [(-w0 / 2, -h / 2), (-w1 / 2, h / 2), (w1 / 2, h / 2), (w0 / 2, -h / 2)], .0016, C('#8A6A4A'), -X, Y)
    big = [ell('heap', (-.006, 0, .058), (.036, .024, .016), C('#5E4030'), power=.8, dents=8, dent=.003, lump=.002)]
    for x, y, c in ((-.022, -.008, '#E58F86'), (-.004, .006, MUSTARD), (.012, -.008, '#F6F1E6'), (.020, .010, LILAC)): plant(b, (x, y, .064), .017, r, n=3); blob(b, (x, y - .003, .083), .0062, C(c), sub=1, r=r, jit=.1); blob(b, (x + .006, y, .079), .0048, C(c), r=r)
    stick(b, [(.024, .012, .060), (.040, .020, .092)], .0030, C(WOOD), n=5); stick(b, [(.036, .018, .093), (.044, .022, .092)], .0034, C(WOOD), n=4)
    return make('wheelbarrow', [*big, b], 1100, warp=bent(wob=.002, seed=67))


def kettleStand():
    """a copper kettle on three iron legs over a small fire"""
    r = random.Random(68); b, g = Bag('ks'), Bag('ksg'); T_ = V((0, 0, .104))
    for i in range(3): a = TAU * i / 3 + .52; stick(b, [(math.cos(a) * .050, math.sin(a) * .050, 0), (math.cos(a) * -.006, math.sin(a) * -.006, .118)], [.0040, .0032], C(INK, .3), n=5)
    stick(b, [(0, 0, .112), (0, 0, .072)], .0017, C(INK), n=3); K_ = V((0, 0, .030)); cu = C('#B8683C', .7); big = [lathe('kettle', [(0, 0), (.0190, 0), (.0215, .003), (.0200, .012), (.0130, .0205), (.0085, .022), (0, .0225)], cu, loc=K_, seg=26, dents=3, dent=.001)]; turn(b, [(.0092, .0215), (.0098, .0235), (.005, .0262), (0, .0268)], C('#D98A52', .7), K_, n=8); blob(b, K_ + V((0, 0, .0295)), .0034, C(INK, .5)); stick(b, [K_ + V((-.016, -.002, .008)), K_ + V((-.028, -.004, .013)), K_ + V((-.034, -.005, .025))], [.0058, .0042, .0034], cu, n=6); stick(b, [K_ + V((-.0145, 0, .016)), K_ + V((-.0125, 0, .034)), K_ + V((0, 0, .041)), K_ + V((.0125, 0, .034)), K_ + V((.0145, 0, .016))], .0024, C(INK, .4), n=4)
    for i in range(7): a = TAU * i / 7; blob(b, (math.cos(a) * .029, math.sin(a) * .029, .005), (.0098, .0080, .0074), C(r.choice((ROCK, '#8E8B84', DROCK))), sub=1, r=r, jit=.1)
    for i in range(3): a = 2.1 * i + .4; stick(b, [(math.cos(a) * .017, math.sin(a) * .017, .004), (-math.cos(a) * .012, -math.sin(a) * .012, .010)], .0045, C(DWOOD), n=5)
    for x, y, h, q in ((0, -.002, .028, .0098), (.008, .004, .019, .0068), (-.008, .001, .021, .0072)): turn(g, [(0, .003), (q, .008), (q * .72, .008 + (h - .008) * .45), (0, h)], glow('#FFC24A', 1.4), (x, y, .002), n=6, r=r, jit=.12, tints=[(1, .45, .2), (1, .62, .3), (1, .9, .6), (1, 1, 1)])
    for x, z, q in ((-.037, .068, .0060), (-.043, .080, .0078), (-.037, .094, .0095)): blob(b, (x, 0, z), (q, q, q * .8), C('#FBF6EA'), sub=1, r=r, jit=.05)
    for x, y, c in ((.038, -.026, '#F6F1E6'), (.050, -.016, '#6E95A6')): turn(b, [(.0050, 0), (.0072, .009), (.0056, .0085), (0, .004)], C(c, .5), (x, y, 0), n=7, tints=[(1, 1, 1)] * 3 + [(.45, .3, .2)])
    return make('kettleStand', [*big, b, g], 1000, warp=bent(wob=.0015, seed=68))


def birdBath():
    r = random.Random(69); b = Bag('bb'); st = C('#A8A295'); big = [lathe('bath', [(0, 0), (.0270, 0), (.0285, .006), (.0200, .012), (.0120, .022), (.0105, .046), (.0135, .060), (.0300, .068), (.0385, .076), (.0395, .083), (.0350, .084), (.0290, .077), (0, .074)], st, seg=30, dents=12, dent=.0018)]
    turn(b, [(.0322, .0800), (0, .0804)], C('#7FC4C4', .9), (0, 0, 0), n=14); gull(b, (.022, .010, .083), .028, 1.1, r); turn(b, [(.008, .0806), (.0065, .0812)], C('#CDEBE8', .9), (-.012, -.006, 0), n=9); leaf(b, (-.014, .012, .0815), (-1, .4, .05), .012, .008, C('#C98A3A'), droop=.05)
    for x, y, z, q in ((.016, -.022, .008, .008), (-.006, -.011, .040, .0062), (-.030, -.022, .078, .0060)): blob(b, (x, y, z), (q * 1.3, q, q * .8), C(MOSS), r=r, sub=1, jit=.14)
    plant(b, (-.026, -.010, 0), .013, r, flowers=('#F6F1E6',), n=3); 
    return make('birdBath', [*big, b], 800, warp=bent(kx=.05, wob=.002, seed=69))


def ladder():
    r = random.Random(70); b = Bag('la')
    for s_ in (-1, 1): stick(b, [(s_ * .026, -.036, 0), (s_ * .023, -.002, .120), (s_ * .020, .030, .240)], [.0062, .0056, .0050], C('#A98458'), n=5, tint=jt(r, .08))
    for i in range(8):
        t = (i + .7) / 8.2; w = .029 - .006 * t; y, z = -.036 + .066 * t, .240 * t; tl = r.uniform(-.004, .004)
        if i == 5: stick(b, [(-w, y, z), (-.002, y - .003, z - .006)], .0042, C('#8FB4C4'), n=5); continue      # one rung went
        stick(b, [(-w, y - .003, z - tl), (w, y - .003, z + tl)], .0043, C('#C4A274' if i != 2 else '#D8543A'), n=5, tint=jt(r, .10))
    for s_, z in ((-1, .118), (1, .204)):
        for k in range(3): t = z / .24; stick(b, [(s_ * (.026 - .006 * t) - .008, -.036 + .066 * t - .006, z + .004 * k), (s_ * (.026 - .006 * t) + .008, -.036 + .066 * t - .005, z + .004 * k + .002)], .0022, C(ROPE), n=4)
    return make('ladder', [b], 600, warp=bent(kx=.03, wob=.004, seed=70))


def ropeCoil():
    r = random.Random(71); b = Bag('rc'); pts, q = [], []
    for i in range(46): t = i / 45; a = t * TAU * 4.6; lay = int(t * 4.6) ; rad = .027 - .0016 * (t * 4.6) + .0012 * math.sin(a * 2.3); pts.append((rad * math.cos(a), rad * math.sin(a), .0052 + .0072 * t * 4.6 * .92))
    pts += [(-.030, -.014, .026), (-.038, -.026, .008), (-.026, -.038, .0050), (.000, -.044, .0050), (.022, -.040, .0050)]; stick(b, pts, .0056, C('#CDAE78'), n=5, tint=[jt(r, .05) if k % 10 < 5 else (.80, .75, .68) for k in range(len(pts) * 5)] + [(1, 1, 1)] * 2)
    turn(b, [(.0066, -.004), (.0074, 0), (.0066, .004)], C('#D8543A'), (.020, -.0405, .0050), n=7, rot=(0, 1.5, .1)); blob(b, (.006, .004, .003), (.018, .018, .002), C('#8A6A4A')); float_(b, (.010, .008, .034), .0120, '#3E7E9E', r=r, tilt=(.9, .4, 0))
    return make('ropeCoil', [b], 900, warp=bent(wob=.002, seed=71))


def bunting():
    r = random.Random(72); b = Bag('bn'); ln = lambda t: V((-.2 + .4 * t, 0, .0775 - .034 * 4 * t * (1 - t) + .004 * t)); stick(b, [ln(i / 12) for i in range(13)], .0020, C(ROPE), n=4); cols = ('#D8543A', '#F1E4C8', '#4F8F88', '#E3B34A', '#C94F6D', '#8FB4C4', '#F1E4C8', '#9A86B0')
    for i in range(8):
        t0, t1 = (i + .10) / 8, (i + .90) / 8; A, B_ = ln(t0), ln(t1); m = (A + B_) / 2; tip = m + V((r.uniform(-.003, .003), r.uniform(-.010, .006), -.046)); bl = r.choice((-1, 1)) * .005
        for s_ in (-1, 1): o = V((0, s_ * .0010, 0)); mid = (A + B_ + tip) / 3 + V((0, bl, 0)); vs = [A + o, m + V((0, bl * .4, -.001)) + o, B_ + o, (B_ + tip) / 2 + V((-.001, bl * .7, 0)) + o, tip + o, (A + tip) / 2 + V((.001, -bl * .5, 0)) + o, mid + o]; b.add(vs, [(k, (k + 1) % 6, 6) for k in range(6)], C(cols[i]), [(.92, .92, .92)] * 3 + [(1, 1, 1)] * 4, V((0, s_, 0)))
        if i % 2: slab(b, (A + B_ + tip) / 3 + V((0, -.0015 + bl, .004)), circ(.0062, 7), .0016, C('#F6F1E6' if cols[i] != '#F1E4C8' else '#D8543A'))
    for t in (0, 1): p = ln(t); blob(b, p, .0050, C(ROPE), r=r); stick(b, [p, p + V((-.004 if t == 0 else .004, 0, -.018))], .0018, C(ROPE), n=3)
    return make('bunting', [b], 500, ground=False)


def creel():
    """the player's own pot: a withy basket, teal rope, a bright float you can see from the wall"""
    r = random.Random(73); b, l = Bag('ce'), Bag('cl'); n = 10; prof = [(.036, 0), (.044, .014), (.0455, .030), (.040, .046), (.0315, .057)]; cr = K._cr
    for i in range(n): a = TAU * i / n; stick(b, [(q * math.cos(a), q * math.sin(a), z) for q, z in prof], .0027, C('#8A6A4A'), n=3, tint=jt(r, .12))
    for k, (q, z) in enumerate(((.0395, .005), (.0450, .016), (.0470, .028), (.0445, .040), (.0385, .050))): stick(b, [((q + (.0022 if (i + k) % 2 else -.0010)) * math.cos(TAU * i / n), (q + (.0022 if (i + k) % 2 else -.0010)) * math.sin(TAU * i / n), z + r.uniform(-.0008, .0008)) for i in range(n + 1)], .0040, C(('#B9956A', '#A98458', '#C4A274')[k % 3]), n=4, loop=True, tint=jt(r, .06))
    turn(b, [(0, .003), (.036, .003)], C('#5E4030'), n=10); turn(b, [(.0345, .001), (.0425, .024), (.030, .056)], C('#6B4A34'), n=9, tint=(.55, .5, .46))
    stick(b, [(.0315 * math.cos(TAU * i / n), .0315 * math.sin(TAU * i / n), .058) for i in range(n + 1)], .0046, C('#8A6A4A'), n=5, loop=True)
    a = At(0, -.0445, .026); stick(b, [a(math.cos(TAU * i / 9) * .0135, math.sin(TAU * i / 9) * .0115, .003) for i in range(10)], .0036, C('#4FA39A'), n=5, loop=True); slab(b, a(0, 0, .0012), circ(.0125, 9, .86), .0008, C(INK), **a.k)
    stick(b, [(.030, -.012, .058), (.046, -.022, .046), (.056, -.036, .016), (.044, -.052, .0040), (.012, -.060, .0035), (-.018, -.058, .0040)], .0030, C('#4FA39A'), n=4); float_(b, (-.036, -.056, .0130), .0165, '#FF5A3C', band='#FFF4DC', r=r, tilt=(0, -1.5, .25))
    pv = (0, .030, .060); turn(l, [(.0335, .060), (.0345, .064), (.0200, .0725), (0, .075)], C('#8A6A4A'), n=10, r=r, jit=.02)
    for k, (q, z) in enumerate(((.0352, .0640), (.0220, .0725))): stick(l, [(q * math.cos(TAU * i / 10), q * math.sin(TAU * i / 10), z + (.0010 if i % 2 else -.0006)) for i in range(11)], .0040 - .0003 * k, C(('#C4A274', '#B9956A', '#C4A274')[k]), n=4, loop=True)
    for i in range(5): t = TAU * i / 5 + .2; stick(l, [(math.cos(t) * .035, math.sin(t) * .035, .0645), (math.cos(t) * .018, math.sin(t) * .018, .0750), (0, 0, .0770)], .0024, C('#8A6A4A'), n=3)
    stick(l, [(-.011, 0, .076), (-.007, -.001, .088), (.007, -.001, .088), (.011, 0, .076)], .0030, C('#4FA39A'), n=5, per=2)
    return make('creel', {'body': (None, [b]), 'lid': (pv, [l])}, 1500)


# ================================================================ growing things
def dab(b, p, N, s, mat, tint=None, r=None):
    """one pressed leaf lying on a bush: four triangles"""
    N = V(N).normalized(); X = N.cross(V((.3, .2, 1))).normalized(); Y = N.cross(X); a = r.uniform(0, TAU) if r else 0; X, Y = X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a); p = V(p)
    return b.add([p + X * s * .55, p + Y * s, p - X * s * .55, p - Y * s * .8, p + N * s * .42], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], mat, tint, N)


def clump(b, c, rad, r, base, leaves, n, s, sub=2, jit=.09, low=(.62, .68, .62), top=(1.16, 1.12, 1.0)):
    """a bush or a pine pad: a soft body with leaves pressed into it"""
    blob(b, c, rad, C(base), sub=sub, r=r, jit=jit, tint=low, top=top)
    for i in range(n):
        u = r.uniform(-.25, 1); a = r.uniform(0, TAU); q = math.sqrt(max(0, 1 - u * u)); d = V((q * math.cos(a), q * math.sin(a), u)); N = V((d.x / rad[0], d.y / rad[1], d.z / rad[2])); k = .75 + .4 * max(0, u); dab(b, V(c) + V((d.x * rad[0], d.y * rad[1], d.z * rad[2])) * 1.0, N, s * r.uniform(.8, 1.25), C(r.choice(leaves)), tint=tuple(k * v for v in jt(r, .08)), r=r)


def pineA():
    """forty years of west wind"""
    r = random.Random(81); b = Bag('pa'); bark = C('#7A5238'); G = ('#4F7A4A', '#5E8A4E', '#446C48')
    stick(b, [(-.050, 0, -.002), (-.046, 0, .050), (-.022, .004, .120), (.014, .000, .190), (.050, -.004, .245), (.078, 0, .280)], [.0220, .0160, .0135, .0115, .0090, .0060], bark, n=8, per=2)
    for a in (.4, 1.9, 3.4, 5.0): stick(b, [(-.050 + math.cos(a) * .008, math.sin(a) * .008, .018), (-.050 + math.cos(a) * .034, math.sin(a) * .030, .001)], [.0095, .0045], bark, n=5)
    for p, q in (((-.018, .003, .128), (.052, -.034, .160)), ((.012, 0, .186), (.085, .030, .214)), ((-.006, .002, .160), (-.040, -.010, .214))): stick(b, [p, tuple((x + y) / 2 + (0, 0, .006)[i] for i, (x, y) in enumerate(zip(p, q))), q], [.0080, .0065, .0050], bark, n=5)
    for (x, y, z), rad, n in (((.066, -.036, .172), (.052, .040, .020), 12), ((.098, .026, .226), (.054, .042, .021), 12), ((-.040, -.008, .228), (.036, .032, .017), 9), ((.040, -.010, .272), (.058, .048, .024), 14), ((.092, -.004, .298), (.050, .040, .021), 11), ((.028, .010, .318), (.040, .036, .020), 10)): clump(b, (x, y, z), rad, r, G[0], G, n, .0150, jit=.11)
    for x, y, z in ((.050, -.060, .162), (.082, -.030, .288), (.020, -.042, .262)): blob(b, (x, y, z), (.0062, .0062, .0085), C('#8A5A34'), sub=1, r=r, jit=.06)
    for x, y, q in ((-.082, -.022, .013), (-.020, -.030, .010)): blob(b, (x, y, q * .4), (q, q * .8, q * .7), C(ROCK), sub=1, r=r)
    return make('pineA', [b], 1500, warp=bent(wob=.004, seed=81))


def pineB():
    r = random.Random(82); b = Bag('pb'); bark = C('#6E4A34'); G = ('#567F58', '#678F5A', '#4A7052')
    stick(b, [(-.020, .004, -.002), (-.030, .002, .060), (-.018, 0, .130), (.010, .002, .190), (.022, .002, .228)], [.0190, .0145, .0118, .0085, .0060], bark, n=8, per=2); stick(b, [(-.028, .002, .066), (-.056, -.010, .100), (-.064, -.014, .138)], [.0110, .0085, .0060], bark, n=6)
    for a in (.9, 2.6, 4.2, 5.6): stick(b, [(-.020 + math.cos(a) * .008, math.sin(a) * .008, .016), (-.020 + math.cos(a) * .031, math.sin(a) * .028, .001)], [.0085, .0040], bark, n=5)
    stick(b, [(-.016, 0, .136), (.030, -.020, .152)], [.0070, .0050], bark, n=5)
    for (x, y, z), rad, n in (((-.062, -.014, .150), (.046, .040, .022), 11), ((.036, -.022, .166), (.046, .038, .019), 11), ((-.012, .010, .206), (.050, .044, .022), 12), ((.032, -.002, .234), (.046, .040, .021), 11), ((.022, .004, .270), (.032, .030, .024), 9)): clump(b, (x, y, z), rad, r, G[0], G, n, .0140, jit=.11)
    stick(b, [(-.050, -.020, .096), (-.056, -.024, .078)], .0018, C(ROPE), n=3); [stick(b, [(-.056 + s_ * .007, -.024, .080), (-.056 + s_ * .009, -.024, .050)], .0016, C(ROPE), n=3) for s_ in (-1, 1)]; slab(b, (-.056, -.024, .048), rect(.030, .012, .002), .004, C('#D8543A'), X=(1, .1, .05), Y=(-.1, 1, 0))       # somebody's swing
    return make('pineB', [b], 1300, warp=bent(kx=.05, wob=.004, seed=82))


def gorse():
    r = random.Random(83); b = Bag('go'); G = ('#4E6B34', '#5E7C3A', '#45602F')
    cs = (((-.022, .004, .036), (.042, .038, .042)), ((.028, -.004, .030), (.036, .034, .034)), ((.004, .010, .060), (.034, .032, .034)), ((-.004, -.024, .022), (.034, .024, .024)))
    for c, rad in cs:
        clump(b, c, rad, r, G[0], G, 5, .013, jit=.13)
        for i in range(5): u = r.uniform(-.1, 1); a = r.uniform(0, TAU); q = math.sqrt(1 - u * u); d = V((q * math.cos(a), q * math.sin(a), u)); p = V(c) + V((d.x * rad[0], d.y * rad[1], d.z * rad[2])) * .9; stick(b, [p, p + d * .017], [.0036, .0006], C(r.choice(G)), n=3, cap=.1, tint=(1.2, 1.2, 1.1))
        for i in range(14):
            u = r.uniform(.0, 1); a = r.uniform(-math.pi, .2) if i < 9 else r.uniform(0, TAU); q = math.sqrt(1 - u * u); d = V((q * math.cos(a), q * math.sin(a), u)); p = V(c) + V((d.x * rad[0], d.y * rad[1], d.z * rad[2])) * 1.03; c_ = C(('#F2C42E', '#F7D84E', '#EFB51E')[i % 3])
            if i % 3 == 0: blob(b, p, (.0066, .0066, .0056), c_, sub=1, r=r, jit=.12)
            else: dab(b, p, d, .0068, c_, tint=jt(r, .08), r=r)
    return make('gorse', [b], 1100, warp=bent(wob=.003, seed=83))


def bushA():
    r = random.Random(84); b = Bag('ba'); G = ('#6F9440', '#83A84E', '#5E8238')
    for c, rad, n in (((-.018, .004, .036), (.040, .036, .040), 20), ((.024, .002, .031), (.034, .032, .034), 17), ((.004, -.020, .024), (.034, .024, .026), 12), ((.002, .006, .058), (.030, .028, .030), 14)): clump(b, c, rad, r, G[0], G, n, .0125)
    for x, y, z in ((-.034, -.028, .040), (-.012, -.036, .050), (.018, -.034, .046), (.040, -.024, .034), (.004, -.022, .082), (-.026, -.014, .070), (.024, -.044, .020)): [blob(b, (x + dx, y, z + dz), .0044, C('#D23F2E', .5)) for dx, dz in ((0, 0), (.0062, .003))]
    return make('bushA', [b], 800, warp=bent(wob=.003, seed=84))


def bushB():
    """a hydrangea, blue on one side and pink on the other because of a nail in the ground"""
    r = random.Random(85); b = Bag('bb'); G = ('#5E8A4A', '#6F9A52', '#4F7840')
    for c, rad, n in (((-.018, .002, .028), (.038, .034, .032), 14), ((.022, .002, .026), (.034, .032, .030), 12), ((.000, .006, .044), (.030, .028, .026), 8)): clump(b, c, rad, r, G[0], G, n, .0150)
    for i, (x, y, z) in enumerate(((-.044, -.014, .036), (-.024, -.030, .048), (.002, -.034, .036), (-.010, -.012, .070), (.018, -.020, .062), (.030, -.030, .040), (.050, -.008, .038), (.020, .016, .068), (-.034, .014, .058))): c = ('#7E9AD0', '#8FA6DC', '#9A8EC8', '#A892CC', '#C08CB8', '#D88AA6', '#E58F9A', '#C08CB8', '#8FA6DC')[i]; blob(b, (x, y, z), (.0125, .0120, .0100), C(c), sub=1, r=r, jit=.10, tint=(.82, .82, .86), top=(1.18, 1.16, 1.14)); [dab(b, V((x, y, z)) + V((math.cos(a) * .0085, math.sin(a) * .0085, .0062)), (math.cos(a), math.sin(a), .8), .0058, C(c), tint=(1.2, 1.2, 1.2), r=r) for a in (.6, 2.7, 4.6, 5.6)]
    return make('bushB', [b], 800, warp=bent(wob=.003, seed=85))


def tussock(b, r, n, h, spread, cols, lean=.35, w=.0042):
    for i in range(n):
        a = TAU * i / n + r.uniform(-.3, .3); q = r.uniform(.15, 1) * spread; L = h * r.uniform(.65, 1.05); o = V((math.cos(a) * q * .35, math.sin(a) * q * .35, -.001)); d = V((math.cos(a) * q + lean * L * .5, math.sin(a) * q, 0)); stick(b, [o, o + d * .35 + V((0, 0, L * .62)), o + d * 1.15 + V((0, 0, L * (1 - .25 * q / spread)))], [w, w * .85, w * .15], C(r.choice(cols)), n=3, cap=.1, flat=.6, tint=[(.68, .72, .66)] * 3 + [(1, 1, 1)] * 3 + [(1.2, 1.18, 1.05)] * 3 + [(.6, .6, .6), (1.2, 1.18, 1.05)])


def grassA():
    r = random.Random(86); b = Bag('ga'); tussock(b, r, 20, .050, .026, ('#8FA04E', '#A3B05A', '#7E9444', '#BDB86A')); blob(b, (0, 0, .002), (.017, .015, .006), C('#6E7E3A'), sub=1, r=r)
    for x, y, h in ((-.006, .002, .052), (.006, -.004, .046), (.001, .006, .050)): stick(b, [(x, y, 0), (x + .010, y, h * .7), (x + .022, y, h)], .0014, C('#C9B878'), n=3); blob(b, (x + .025, y, h + .001), (.0062, .0030, .0036), C('#D9C486'), r=r, rot=(0, -.5, 0))
    return make('grassA', [b], 500)


def grassB():
    r = random.Random(87); b = Bag('gb'); tussock(b, r, 15, .040, .022, ('#7E9A48', '#94AA54', '#6C8A3C'), lean=-.2, w=.0050); blob(b, (0, 0, .002), (.015, .014, .005), C('#5E7434'), sub=1, r=r)
    for x, y, z, c in ((.012, -.012, .022, '#F6F1E6'), (-.014, -.008, .026, '#F6F1E6')): stick(b, [(x * .4, y * .4, 0), (x, y, z)], .0014, C('#6C8A3C'), n=3); turn(b, [(.0066, -.0006), (.0060, .0016), (0, .0020)], C(c), (x, y, z), n=7, r=r, jit=.18, rot=(.4, 0, 0)); blob(b, (x, y - .001, z + .0020), .0026, C(MUSTARD))
    return make('grassB', [b], 400)


def thrift():
    r = random.Random(88); b = Bag('tr'); tussock(b, r, 14, .016, .022, ('#6F8F58', '#7FA062', '#5E7E4C'), lean=0, w=.0036); blob(b, (0, 0, .003), (.019, .017, .0075), C('#5E7E4C'), sub=1, r=r)
    for i, (x, y, h) in enumerate(((-.014, -.004, .024), (-.005, -.012, .021), (.007, -.009, .025), (.016, -.001, .021), (.003, .005, .028), (-.010, .008, .026), (.013, .010, .025))): stick(b, [(x * .5, y * .5, .004), (x, y, h)], .0014, C('#8FA66E'), n=3); blob(b, (x, y, h + .001), (.0060, .0058, .0046), C(('#E58FA6', '#EFA0B4', '#D97C98')[i % 3]), sub=1, r=r, jit=.12, tint=(.85, .8, .85), top=(1.15, 1.2, 1.15))
    return make('thrift', [b], 450)


# ================================================================ the backdrop
def hill(name, humps, H0, seed, extras, fields, walls, sheep):
    """a pressed relief, 30 units wide and 3 deep. humps: (centre x, half width, height). Patchwork is painted, walls are laid stone by stone"""
    r = random.Random(seed); b = Bag(name + 'b'); g = Bag(name + 'g'); off = V((seed * 1.7, seed * .9, 2.2))
    def H(x): return max(.012, sum(h * max(0, math.cos(max(-1, min(1, (x - c) / w)) * math.pi / 2)) ** 1.6 for c, w, h in humps) * min(1, (1.5 - abs(x)) / .22 + .02))
    def S(x, t, lump=1.0):
        h = H(x) * (1 + .035 * noise.noise(V((x * 5, 1, seed)))); a = min(1, t) * math.pi / 2; y = -.15 + .245 * (1 - math.cos(a)) ** .85 + max(0, t - 1) * .25; z = h * math.sin(a) ** .92 * (1 - max(0, t - 1) * 1.2); p = V((x, y, z)); n = noise.noise(p * 7 + off) * .022 + noise.noise(p * 18 + off) * .009; return p + V((0, -n * .8, n * .5)) * lump * min(1, z / .06)
    nx, nt = 46, 12; vs, tt = [], []; base = V(lin('#7E9A4E'))
    for j in range(nt + 1):
        t = j / (nt - 2)
        for i in range(nx + 1):
            x = -1.5 + 3.0 * i / nx; p = S(x, t); vs.append(p); w = noise.noise(p * 3 + off) * .14; best, col = 9, None
            for fx, ft, c in fields:
                d = math.hypot((x - fx + w) * 1.0, (t - ft + w * .8) * .85)
                if d < best: best, col = d, c
            c = V(lin(col)); k = (.80 + .34 * min(1, t)) * (1 + .10 * noise.noise(p * 24)); tt.append(tuple(max(0, q * k / m_) for q, m_ in zip(c, base)))
    b.add(vs, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nt) for i in range(nx)], C('#7E9A4E'), tt)
    for pts, step in walls:       # dry stone, one pinch at a time
        n = len(pts) - 1; q = [S(*pts[max(0, min(n, int(k)))] if k == int(k) else (pts[int(k)][0] + (pts[int(k) + 1][0] - pts[int(k)][0]) * (k - int(k)), pts[int(k)][1] + (pts[int(k) + 1][1] - pts[int(k)][1]) * (k - int(k)))) for k in [i / 12 for i in range(n * 12 + 1)]]; run = 0
        stick(b, [p_ + V((0, -.003, .002)) for p_ in q[::4]], .0090, C('#8E8B84'), n=3, tint=(.86, .86, .86))
        for a, c in zip(q, q[1:]):
            run += (c - a).length
            if run >= step:
                run = 0
                if r.random() < .06: continue
                D = (c - a).normalized(); s_ = step * r.uniform(.56, .74); blob(b, a + V((0, -.004, .008)), (s_, step * .36, step * .44 * r.uniform(.8, 1.2)), C(r.choice(('#A8A295', '#B9B2A4', '#8E8B84'))), sub=0, r=r, jit=.12, rot=(0, -math.asin(max(-1, min(1, D.z))), math.atan2(D.y, D.x)), tint=(.82, .82, .82), top=(1.12, 1.1, 1.06))
    for x, t, f in sheep:
        p = S(x, t) + V((0, -.012, .016)); blob(b, p, (.0290, .0190, .0205), C('#F6EFDF'), sub=1, r=r, jit=.09, tint=(.82, .82, .84), top=(1.05, 1.05, 1.05)); blob(b, p + V((f * .030, -.006, .008)), (.0105, .0085, .0095), C(INK), sub=0); [stick(b, [p + V((dx, -.006, -.010)), p + V((dx, -.008, -.030))], .0036, C(INK), n=3) for dx in (-.013, .012)]
    extras(b, g, S, r)
    return make(name, [b, g], 3200, ao=.12, ground=False)


def tree(b, p, s, r, c='#5E8A46', kind=0):
    stick(b, [p, V(p) + V((0, 0, s * .55))], [s * .12, s * .08], C('#6B4A34'), n=4)
    if kind == 0: blob(b, V(p) + V((0, 0, s * .85)), (s * .42, s * .38, s * .46), C(c), sub=1, r=r, jit=.10, tint=(.72, .78, .7), top=(1.2, 1.16, 1.0))
    else: turn(b, [(s * .36, s * .30), (s * .20, s * .72), (s * .26, s * .70), (0, s * 1.35)], C(c), p, n=6, r=r, jit=.08, tints=[(.7, .75, .7), (.9, .95, .9), (1, 1, 1), (1.2, 1.15, 1)])


def hillA():
    def ex(b, g, S, r):
        for x, t, s, k in ((-.86, .74, .085, 0), (-.80, .80, .070, 0), (-.92, .82, .064, 0), (.52, .40, .080, 0), (.60, .36, .066, 0), (.98, .62, .075, 1), (1.05, .58, .062, 1), (.92, .56, .058, 1), (-.30, .28, .070, 0), (.14, .98, .055, 0)): tree(b, S(x, t) + V((0, -.004, -.006)), s, r, r.choice(('#5E8A46', '#6F9A4E', '#4F7A48')) if k == 0 else '#4A7050', k)
        # a white road winding up to a very small farm
        P = [S(-.06 + .26 * k_ ** 1.5 + .085 * math.sin(k_ * 9.5) * (1 - .6 * k_), .02 + .74 * k_) + V((0, -.005, .006)) for k_ in [i / 15 for i in range(16)]]
        stick(b, P, [.0190 - .0125 * i / 15 for i in range(16)], C('#E2CFA4'), n=4, flat=.35)
        p = S(.24, .80); o = p + V((.02, -.010, .004)); slab(b, o + V((0, -.030, .026)), rect(.100, .060, .004, full=True), .008, C('#F1E8D4')); slab(b, o + V((-.050, 0, .026)), rect(.060, .060, .004, full=True), .004, C('#F1E8D4'), X=(0, -1, 0)); slab(b, o + V((.050, 0, .026)), rect(.060, .060, .004, full=True), .004, C('#F1E8D4'), X=(0, 1, 0)); S2 = slope(o + V((-.060, -.040, .050)), o + V((.060, -.040, .050)), o + V((-.058, 0, .092)), o + V((.058, 0, .092))); tiles(b, S2, 2, .034, TERRAS, seed=5, t=.004); b.add([o + V((-.060, .04, .050)), o + V((.060, .04, .050)), o + V((.058, 0, .092)), o + V((-.058, 0, .092))], [(1, 0, 3, 2)], C(TERRAS[0])); stick(b, [o + V((.036, 0, .080)), o + V((.038, 0, .116))], .0085, C('#A85A44'), n=4)
        for x in (-.026, .024): slab(b, o + V((x, -.0375, .028)), rect(.016, .020, .001), .0016, C('#8A5A34')); pane(g, o + V((x, -.0385, .028)), rect(.014, .018, .001), glow(LIT), up=.0022)
    return hill('hillA', ((-.12, 1.00, .70), (.62, .80, .34), (-.95, .62, .34)), .9, 91, ex,
                ((-1.2, .3, '#8FA656'), (-.8, .75, '#A3B45E'), (-.5, .25, '#7E9A4E'), (-.35, .8, '#8AA052'), (.1, .45, '#96AC58'), (.1, .95, '#7E9650'), (.5, .7, '#C9B45E'), (.55, .2, '#86A04E'), (.95, .5, '#A8B862'), (1.25, .3, '#7C964C')),
                (([(-1.30, .55), (-.95, .52), (-.62, .50), (-.36, .52)], .034), ([(-.62, .50), (-.58, .25), (-.60, .04)], .034), ([(-.36, .52), (-.40, .75), (-.34, .97)], .034), ([(.32, .06), (.36, .34), (.32, .56), (.42, .92)], .034), ([(.36, .42), (.70, .46), (1.02, .44), (1.30, .50)], .034)),
                ((-1.02, .34, 1), (-.88, .28, -1), (-.76, .40, 1), (-.18, .70, -1), (-.05, .78, 1), (.62, .62, 1), (.76, .60, -1), (1.06, .26, -1), (-.46, .14, 1)))


def hillB():
    def ex(b, g, S, r):
        for x, t, s, k in ((-1.05, .62, .070, 1), (-.98, .66, .060, 1), (-1.12, .58, .056, 1), (.10, .34, .072, 0), (.18, .30, .058, 0), (1.12, .52, .074, 0), (1.04, .46, .060, 0), (.36, .90, .050, 0)): tree(b, S(x, t) + V((0, -.004, -.006)), s, r, '#4F7A48' if k else '#6F9A4E', k)
        # a chalk fish cut in the turf by somebody with a long afternoon
        c = (-.42, .60); out = [(-.20, .02), (-.13, .085), (-.02, .115), (.09, .080), (.150, .035), (.215, .095), (.200, .010), (.215, -.070), (.150, -.015), (.08, -.060), (-.03, -.080), (-.14, -.045)]; pt = [S(c[0] + x, c[1] + y * 1.55) + V((0, -.0045, .0045)) for x, y in out]; n = len(pt); stick(b, pt + [pt[0]], .0085, C('#F4EEDC'), n=4, loop=True, flat=.6); p = S(c[0] - .115, c[1] + .06) + V((0, -.006, .006)); blob(b, p, (.013, .007, .012), C('#F4EEDC'), sub=1); stick(b, [S(c[0] - .06, c[1] + y) + V((0, -.004, .005)) for y in (-.09, 0, .12)], .0070, C('#F4EEDC'), n=4, flat=.6)
        # three standing stones and the one that fell over
        for i, (x, hh, w) in enumerate(((.62, .092, .022), (.72, .112, .024), (.82, .078, .021))): p = S(x, .93); stick(b, [p + V((0, 0, -.012)), p + V((r.uniform(-.008, .008), 0, hh * .6)), p + V((r.uniform(-.012, .012), 0, hh))], [w, w * .9, w * .62], C(('#8E8B84', '#9A948A', '#7C7F86')[i]), n=5, tint=jt(r))
        p = S(.92, .88); stick(b, [p + V((-.030, -.01, .010)), p + V((.044, -.012, .014))], [.0190, .0150], C('#9A948A'), n=5)
    return hill('hillB', ((-.45, .85, .62), (.70, .74, .56), (.12, .6, .10)), .75, 92, ex,
                ((-1.2, .35, '#86A04E'), (-.75, .25, '#9AB058'), (-.45, .7, '#7E9A4E'), (-.1, .3, '#A8B45E'), (.2, .7, '#8FA656'), (.45, .3, '#7C964C'), (.75, .75, '#96AC58'), (.95, .3, '#B8A860'), (1.25, .4, '#86A04E')),
                (([(-1.25, .30), (-.90, .34), (-.55, .30), (-.18, .36), (.06, .46)], .034), ([(.06, .46), (.08, .72), (.04, .96)], .034), ([(-.92, .32), (-.96, .14), (-.92, .02)], .034), ([(.40, .05), (.46, .30), (.42, .52), (.48, .72)], .034), ([(.46, .42), (.78, .48), (1.04, .40), (1.32, .44)], .034)),
                ((-.62, .16, 1), (-.48, .10, -1), (.62, .62, -1), (.74, .66, 1), (.88, .58, 1), (.96, .20, 1), (1.10, .16, -1), (-.08, .16, 1)))


def hillC():
    def ex(b, g, S, r):
        for x, t, s, k in ((-.70, .60, .066, 0), (-.62, .66, .074, 0), (-.54, .60, .060, 0), (-.46, .66, .052, 0), (.92, .42, .066, 1), (1.00, .48, .072, 1), (1.08, .42, .056, 1), (.10, .20, .062, 0), (-1.16, .36, .056, 0)): tree(b, S(x, t) + V((0, -.004, -.006)), s, r, r.choice(('#6F9A4E', '#5E8A46')) if k == 0 else '#4A7050', k)
        # an old mill with one sail short
        p = S(.38, .97) + V((0, .004, -.012)); turn(b, [(.046, 0), (.040, .05), (.032, .118), (.034, .122)], C('#F1E8D4'), p, n=10, r=r, jit=.02); turn(b, [(.041, .118), (.034, .140), (.015, .160), (0, .165)], C('#B4532F'), p, n=9); h = p + V((-.004, -.040, .122)); blob(b, h, .0085, C(DWOOD), sub=1)
        for i, L in enumerate((.105, .105, .064, .105)): a = .5 + i * math.pi / 2; d = V((math.cos(a), 0, math.sin(a))); e = V((-d.z, 0, d.x)); stick(b, [h + V((0, -.004, 0)), h + d * L + V((0, -.004, 0))], .0042, C(DWOOD), n=4); q = [h + d * L * k_ + e * w_ + V((0, -.006, 0)) for k_, w_ in ((.28, .003), (.28, .026), (1, .030), (1, .003))]; b.add(q, [(0, 1, 2, 3)], C('#F4EEDC'), None, V((0, -1, 0))); b.add([v + V((0, .003, 0)) for v in q], [(3, 2, 1, 0)], C('#F4EEDC'), (.8, .8, .8), V((0, 1, 0)))
        slab(b, p + V((0, -.042, .018)), rect(.020, .034, .003, full=True), .005, C(TEAL)); pane(g, p + V((.002, -.0385, .074)), circ(.0085, 7), glow(LIT), up=.001)
        for i in range(5): x = -.30 + .11 * i; stick(b, [S(x, .30 + .02 * i) + V((0, -.004, .004)), S(x + .02, .48 + .015 * i) + V((0, -.004, .004))], .0075, C('#9A7A46'), n=4, flat=.6)       # furrows
    return hill('hillC', ((-.55, .95, .44), (.45, .95, .42), (1.05, .5, .12)), .6, 93, ex,
                ((-1.2, .4, '#96AC58'), (-.8, .8, '#7E9A4E'), (-.7, .25, '#A3B45E'), (-.12, .42, '#B39A5C'), (-.15, .85, '#8AA052'), (.35, .75, '#9AB058'), (.45, .2, '#7C964C'), (.85, .7, '#8FA656'), (1.05, .25, '#C2B460'), (1.3, .5, '#86A04E')),
                (([(-1.28, .58), (-.96, .54), (-.62, .46), (-.40, .52)], .034), ([(-.40, .52), (-.44, .28), (-.40, .04)], .034), ([(-.40, .60), (-.05, .66), (.22, .62), (.26, .36), (.22, .06)], .034), ([(.24, .48), (.62, .52), (.84, .58), (1.24, .54)], .034), ([(.70, .54), (.72, .28), (.68, .06)], .034)),
                ((-.92, .30, 1), (-.80, .24, 1), (-.66, .34, -1), (-1.02, .72, 1), (.48, .28, -1), (.54, .16, 1), (.62, .74, 1), (.20, .80, -1), (.98, .20, 1)))


def cloud(name, balls, seed, W):
    """cotton wool teased out by hand: many balls fused into one soft piece"""
    r = random.Random(seed); obs = []
    for i, (x, y, z, q) in enumerate(balls):
        obs.append(ell(f'{name}{i}', (x, y, z), (q * 1.08, q * .82, q), C('#FBF6EA'), sub=3, dents=0, lump=0))
        for k in range(5): a = r.uniform(0, TAU); e = r.uniform(-.1, 1.2); d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e) * .8, math.sin(e))); s_ = q * r.uniform(.30, .46); obs.append(ell(f'{name}{i}{k}', V((x, y, z)) + d * q * .86, (s_, s_, s_), C('#FBF6EA'), sub=2, dents=0, lump=0))
    o = K._join(obs, name + 'f'); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = W / 75; k = o.modifiers.new('s', 'SMOOTH'); k.iterations = 5; k.factor = .5
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='r'); bpy.ops.object.modifier_apply(modifier='s')
    bm = bmesh.new(); bm.from_mesh(o.data); lo = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= lo
        if v.co.z < .03: v.co.z = .03 - (.03 - v.co.z) * .45
    lo = min(v.co.z for v in bm.verts)
    for v in bm.verts: v.co.z -= lo
    bpy.data.objects.remove(o); o = K._finish(name, bm, C('#FBF6EA'), lump=.0040, freq=22, dents=6, dent=.004, dr=.035, seed=seed); o['wall'] = 1; hi = max(v.co.z for v in o.data.vertices)
    return make(name, [o], 1200, ao=.10, ground=False, dirt=lambda p: tuple(a + (c - a) * max(0, min(1, p.z / hi * 1.5)) for a, c in zip((.80, .80, .86), (1.03, 1.02, 1.0))))


def cloudA(): return cloud('cloudA', tuple(tuple(v * 1.16 for v in q) for q in ((-.15, 0, .055, .055), (-.075, .01, .090, .078), (.015, 0, .115, .098), (.110, .005, .080, .072), (.185, 0, .050, .046), (-.02, -.035, .055, .055))), 95, .58)
def cloudB(): return cloud('cloudB', ((-.31, 0, .050, .046), (-.215, .005, .085, .076), (-.100, 0, .070, .068), (.020, .01, .115, .100), (.140, 0, .095, .086), (.245, .005, .062, .060), (.325, 0, .040, .036), (.06, -.04, .060, .058)), 96, .78)
def cloudC(): return cloud('cloudC', ((-.235, 0, .038, .036), (-.150, 0, .062, .056), (-.045, .005, .056, .054), (.060, 0, .078, .070), (.160, .005, .058, .054), (.240, 0, .040, .034)), 97, .62)


# ================================================================ run
BUILD = [tideHouse, houseA, houseB, houseC, houseD, lighthouse, cafe, postOffice, tailor, workshop, study, quarryHut, smallsBoat, marketBoat, postBoat, lampPost, tideBoard, noticeBoard, bench, signpost, postbox, barrel_, crates, lobsterPot, netRack, washingLine, flowerBox, flowerPot, gardenBed, buoys, anchor, wheelbarrow, kettleStand, birdBath, ladder, ropeCoil, bunting, creel, pineA, pineB, gorse, bushA, bushB, grassA, grassB, thrift, hillA, hillB, hillC, cloudA, cloudB, cloudC]

if __name__ == '__main__':
    args = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])]; made = []
    table = {f.__name__.strip('_'): f for f in BUILD}
    for a in args or table:
        n, _, opt = a.partition(':'); res = table[n](opt.replace('0', '')) if opt else table[n](); made += res if isinstance(res, list) else [res]
    export('village_wip' if args else 'village', made)
