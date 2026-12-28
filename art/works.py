"""Works: the set pieces the player can buy for the village. Everything on them was something else first: a mast, an oar,
a buoy, half a boat.

  tools/blender.sh art/works.py                    everything -> public/models/works.glb
  tools/blender.sh art/works.py fountain slide     just those -> public/models/works_wip.glb (scratch, delete after)

Same method as village.py: a few big forms from the kit (clay.py), thinned to fit the budget, and many small pressed pieces
built here with very few triangles and never thinned (Bag, slab, stick, turn, blob, sheet). One warp bends the lot.
Moving parts sit at their real joints; each piece says in its first line how its part wants to move.
"""
import clay as K
from clay import *

V = Vector
TAU = math.tau
C = clay
SAND, CREAM, RUST, BRICK, TEAL, NAVY, MOSS, MUSTARD, PINK, LILAC, ROCK, DROCK, WOOD, DWOOD, INK = '#E2BE8C', '#EBDCC0', '#B4532F', '#C65D3C', '#3E7E78', '#2F4858', '#7E8F4A', '#E3B34A', '#E58F86', '#9A86B0', '#7C7F86', '#565E68', '#8A6A4A', '#5A3520', '#2F2924'
ROPE, LEAF, WASH, RED, HONEY, DRIFT, SEA, COPPER, PATINA, BRASS = '#CDAE78', '#6C8A3C', '#F3EBDA', '#D8432F', '#C4925A', '#B79C78', '#6FBFC4', '#C9703C', '#74B09C', '#DDA63A'


# ================================================================ small pressed pieces (from village.py)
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
        if mat not in self.mats: self.mats.append(mat)
        k = self.mats.index(mat)
        self.f += [tuple(n + i for i in f) for f in fs]; self.m += [k] * len(fs)
        if tint is None: tint = (1, 1, 1)
        if isinstance(tint, list) and len(tint) != len(vs): raise ValueError(f'{len(tint)} tints for {len(vs)} points')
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


def _tube(P, R, n, flat, twist=0.0):
    T0 = (P[1] - P[0]).normalized(); up = V((0, 0, 1)) if abs(T0.z) < .9 else V((0, 1, 0)); Uv = (up - T0 * up.dot(T0)).normalized(); vs = []
    for i, p in enumerate(P):
        T2 = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); Uv = (T0.rotation_difference(T2) @ Uv).normalized(); T0 = T2; W = T0.cross(Uv)
        for s in range(n): a = TAU * (s + .5) / n + twist * i; vs.append(p + (Uv * math.cos(a) * flat + W * math.sin(a)) * R[i])
    return vs


def stick(bag, pts, r, mat, n=6, per=1, flat=1.0, cap=.5, tint=None, twist=0.0, loop=False):
    """a cheap sausage: posts, rope, rails, branches. r one number or one per point. cap None leaves the ends open (buried ones)"""
    pts = [V(p) for p in pts]; R = [r] * len(pts) if isinstance(r, (int, float)) else list(r); P, Q = [], []; m = len(pts); n = min(n, 3 if max(R) < .0028 else 4 if max(R) < .0045 else 5 if max(R) < .009 else n)
    if per > 1:
        for i in range(m - 1):
            q = [pts[(i + j) % (m - 1)] if loop else pts[max(0, min(m - 1, i + j))] for j in (-1, 0, 1, 2)]; w = [R[max(0, min(m - 1, i + j))] for j in (-1, 0, 1, 2)]
            for j in range(per): P.append(K._cr(*q, j / per)); Q.append(K._cr(*w, j / per))
        P.append(pts[-1]); Q.append(R[-1])
    else: P, Q = pts, R
    vs = _tube(P, Q, n, flat, twist); k = len(P); fs = [(a * n + s, a * n + (s + 1) % n, a * n + n + (s + 1) % n, a * n + n + s) for a in range(k - 1) for s in range(n)]
    if not loop and cap is not None:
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


def cone(cx, cy, prof, ph=0.0):
    """a round roof as a surface. prof: (radius, height) from the eave up"""
    def S(u, v):
        k = max(0, min(.9999, v)) * (len(prof) - 1); i = int(k); f = k - i; q = [prof[max(0, min(len(prof) - 1, i + j))] for j in (-1, 0, 1, 2)]
        r = max(.0004, K._cr(*[p[0] for p in q], f)); z = K._cr(*[p[1] for p in q], f); a = TAU * u + ph - math.pi / 2; return V((cx + r * math.cos(a), cy + r * math.sin(a), z))
    return S


class At:
    """a little drawing plane fixed to a wall: at(x, z, out) gives world points; bits drawn on it use its axes"""

    def __init__(self, x, y, z, ang=0.0, tilt=0.0):
        R = Euler((tilt, 0, ang)).to_matrix(); self.O, self.X, self.Y, self.N = V((x, y, z)), R @ FX, R @ FZ, R @ V((0, -1, 0)); self.k = dict(X=self.X, Y=self.Y)

    def __call__(self, x=0.0, z=0.0, out=0.0): return self.O + self.X * x + self.Y * z + self.N * out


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


def barrel(b, p, s, col=WOOD, hoop=INK, n=9, rot=(0, 0, 0), water=False, r=None):
    turn(b, [(s * .40, 0), (s * .50, s * .30), (s * .52, s * .55), (s * .49, s * .80), (s * .41, s * 1.08), (s * .34, s * 1.07), (s * .33, s * .98), (0, s * .98)], C(col), p, n=n, rot=rot, r=r or random.Random(int(s * 9999)), jit=.02, tints=[(.75, .75, .75), (.95, .95, .95), (1, 1, 1), (1, 1, 1), (1.05, 1.05, 1.05), (1, 1, 1), (.5, .5, .5), (.7, 1.3, 1.6) if water else (.8, .78, .75)])
    R = Euler(rot).to_matrix()
    for z, q in ((.22, .475), (.82, .485)): turn(b, [(s * q + .001, -s * .045), (s * (q + .025), 0), (s * q - .001, s * .05)], C(hoop, .3), V(p) + R @ V((0, 0, s * z)), n=n, rot=rot)


def dab(b, p, N, s, mat, tint=None, r=None):
    """one pressed leaf lying on a bush: four triangles"""
    N = V(N).normalized(); X = N.cross(V((.3, .2, 1))).normalized(); Y = N.cross(X); a = r.uniform(0, TAU) if r else 0; X, Y = X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a); p = V(p)
    return b.add([p + X * s * .55, p + Y * s, p - X * s * .55, p - Y * s * .8, p + N * s * .42], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], mat, tint, N)


# ================================================================ warp, budget, soft shadow, export
def bent(kx=0.0, ky=0.0, tw=0.0, bend=0.0, wob=.0035, f=8, seed=0):
    """one bend for a whole building: lean, twist and a slow wobble that spares the ground line"""
    off = V((seed * 7.31 + .5, seed * 3.17 + .2, seed * 5.77 + .9))
    def W(p):
        z = max(0, p.z); a = tw * z; c, s = math.cos(a), math.sin(a); q = V((p.x * c - p.y * s + kx * z + bend * z * z, p.x * s + p.y * c + ky * z, p.z)); n = noise.noise_vector(p * f + off) * wob * min(1, z / .05); return q + V((n.x, n.y, n.z * .7))
    return W


PAINT = {}


def paint(o, F):
    """F(point) -> tint for a big form, worked out after thinning"""
    k = f'{o.name}{len(PAINT)}'; PAINT[k] = F; o['paint'] = k; return o


def make(name, parts, tris, parents=None, ao=.045, ground=True, warp=None):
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
        t = K._tris(o); goal = max(o.get('min', 36), left * wi / tot)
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
                a = o.data.attributes.new('Tint', 'FLOAT_COLOR', 'POINT'); F = PAINT.get(o.get('paint')); a.data.foreach_set('color', [c for v in o.data.vertices for c in (*(F(v.co) if F else (1, 1, 1)), 1)])
        kinds = {}
        for o in objs: kinds.setdefault(o.data.materials[0]['kind'], []).append(o)
        res = []
        for kind, gs in kinds.items(): j = K._join(gs, f'{name}_{pn}_{kind}'); j['gnd'] = 1 if ground else 0; res.append(j)
        out[pn] = (piv, res)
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
    """soft shadow for clay only. Glass neither gets it nor casts it"""
    kind = lambda o: o.data.materials[0]['kind']; solid = [o for o in objs if kind(o) == 'clay']; pl = None
    for o in objs:
        if kind(o) != 'clay': o.hide_render = True
    if objs[0].get('gnd'):
        me = bpy.data.meshes.new('gnd'); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); pl = bpy.data.objects.new('gnd', me); bpy.context.collection.objects.link(pl)
    if solid: _ao0(solid, dist)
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


# ================================================================ more small tools, for this pack
def soft(name, objs, vox=.0016, smooth=5, lump=.0008, dents=6, dent=.0014, dr=.013, seed=0):
    """press several big pieces together and rub the joins away: one skin"""
    mat = objs[0].data.materials[0]; o = K._join(objs, name + '_f') if len(objs) > 1 else objs[0]
    for kind, kw in (('REMESH', dict(mode='VOXEL', voxel_size=vox)), ('SMOOTH', dict(factor=.5, iterations=smooth))):
        m = o.modifiers.new('m', kind)
        for k, v in kw.items(): setattr(m, k, v)
        for q in bpy.context.selected_objects: q.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='m')
    bm = bmesh.new(); bm.from_mesh(o.data); bpy.data.objects.remove(o); return K._finish(name, bm, mat, lump=lump, dents=dents, dent=dent, dr=dr, seed=seed)


def reshape(o, f):
    for v in o.data.vertices: v.co = f(v.co.copy())
    o.data.update(); return o


def wt(o, k): o['wt'] = k; return o


def frm(p, z=(0, 0, 1), y=(0, 1, 0), s=1.0):
    """a frame at p whose z looks along z and whose y leans toward y"""
    Z = V(z).normalized(); X = V(y).cross(Z).normalized(); Y = Z.cross(X); return Matrix.Translation(V(p)) @ Matrix((X, Y, Z)).transposed().to_4x4() @ Matrix.Scale(s, 4)


def at(p, ang=0.0, s=1.0, tilt=(0, 0)):
    """a frame standing at p, turned by ang (0 looks at the viewer), leaning by tilt"""
    return Matrix.Translation(V(p)) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Rotation(tilt[0], 4, 'X') @ Matrix.Rotation(tilt[1], 4, 'Y') @ Matrix.Scale(s, 4)


class Local:
    """with Local(bag, M): everything added inside is built in M's own space"""
    def __init__(self, b, M): self.b, self.M = b, M
    def __enter__(self): self.i = len(self.b.v); return self.b
    def __exit__(self, *a): self.b.v[self.i:] = [self.M @ p for p in self.b.v[self.i:]]


def sheet(b, rows, mat, th=.002, tint=None, back=.84, edge=True):
    """cloth, petals, falling water: a grid of points with two sides. The front looks along (along a row) x (down the rows)"""
    rows = [[V(p) for p in q] for q in rows]; m, n = len(rows), len(rows[0]); N = []
    for j in range(m):
        for i in range(n): k = (rows[j][min(n - 1, i + 1)] - rows[j][max(0, i - 1)]).cross(rows[min(m - 1, j + 1)][i] - rows[max(0, j - 1)][i]); N.append(k.normalized() if k.length > 1e-14 else V((0, 0, 1)))
    P = [p for q in rows for p in q]; f = [p + k * th / 2 for p, k in zip(P, N)]; g = [p - k * th / 2 for p, k in zip(P, N)]; T = tint if isinstance(tint, list) else [tint or (1, 1, 1)] * len(P)
    fs = [(j * n + i, j * n + i + 1, j * n + n + i + 1, j * n + n + i) for j in range(m - 1) for i in range(n - 1)]; b.add(f, fs, mat, T); b.add(g, [q[::-1] for q in fs], mat, [tuple(c * back for c in t) for t in T])
    if edge:
        L = [i for i in range(n)] + [j * n + n - 1 for j in range(1, m)] + [(m - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(m - 2, 0, -1)]; k = len(L)
        b.add([f[i] for i in L] + [g[i] for i in L], [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)], mat, [tuple(c * .93 for c in T[i]) for i in L] * 2)
    return b


def scallop(b, M, R, depth, col, ribs=8, rings=3, th=None, S=1.15, ridge=.055, ear=True, gloss=.3, bands=None, pale=1.14):
    """a scallop shell. In its own space it is a dish opening up (+z), hinge at the back (+y), lip toward the viewer (-y)"""
    th = th or R * .10; n = 2 * ribs + 1; rows, tt = [], []; bands = bands or [(1.10, 1.08, 1.05), (.93, .88, .88), (1.12, 1.12, 1.10), (.96, .92, .92), (1.15, 1.15, 1.15)]
    for j in range(rings + 1):
        v = .06 + .94 * j / rings
        for_row = []
        for i in range(n):
            a = S - 2 * S * i / (n - 1); c = 1 if i % 2 == 0 else -1; D = 1.95 * R * math.cos(a) ** .5 * (1 + .035 * c * v); x, y = math.sin(a) * D * v, R - math.cos(a) * D * v; d = min(1.1, math.hypot(x, y) / R)
            for_row.append(M @ V((x, y, depth * (d * d - 1) + ridge * R * c * v))); k = pale if c > 0 else .90; tt.append(tuple(k * q for q in bands[j % len(bands)]))
        rows.append(for_row)
    sheet(b, rows, C(col, gloss), th=th, tint=tt)
    if ear:
        Q = M.to_3x3()
        for s in (-1, 1): slab(b, M @ V((s * R * .20, R * .90, -th * .3)), [(R * .24, -R * .07), (R * .22, R * .13), (-R * .22, R * .10), (-R * .2, -R * .14)] if s > 0 else [(R * .2, -R * .14), (R * .22, R * .10), (-R * .22, R * .13), (-R * .24, -R * .07)], th * 1.5, C(col, gloss), X=Q @ FX, Y=Q @ V((0, 1, 0)), tint=(1.08, 1.05, 1.05))


def rock(b, p, rad, r, col=ROCK, rot=None, sub=2, jit=.05, box=.78, tint=None):
    """a chunky stone, squarer than a ball"""
    rad = (rad,) * 3 if isinstance(rad, (int, float)) else rad; i = len(b.v); k = jt(r, .07); blob(b, (0, 0, 0), 1, C(col), sub=sub, r=r, jit=jit, tint=tuple(.80 * q for q in (tint or k)), top=tuple(1.12 * q for q in (tint or k)))
    R = Euler(rot or (r.uniform(-.15, .15), r.uniform(-.15, .15), r.uniform(0, TAU))).to_matrix(); b.v[i:] = [R @ V([math.copysign(abs(c) ** box, c) * q for c, q in zip(v, rad)]) + V(p) for v in b.v[i:]]


def blade(b, p, d, h, w, mat, tint=None):
    """one fat blade of grass, six triangles, bending toward d"""
    p, d = V(p), V(d); s = d.cross(FZ).normalized() * w / 2; m = p + d * .35 + FZ * h * .6; vs = [p - s, p + s, m - s * .9, m + s * .9, p + d + FZ * h]; fs = [(0, 1, 3, 2), (2, 3, 4)]; t = tint or (1, 1, 1); tt = [tuple(c * k for c in t) for k in (.66, .66, 1, 1, 1.22)]; N = (vs[1] - vs[0]).cross(vs[2] - vs[0])
    b.add(vs, fs, mat, tt, N); b.add(vs, fs, mat, [tuple(c * .9 for c in t) for t in tt], -N)


def hoop(b, M, rx, ry, q, h, cols, n=12, m=6, wob=0.0):
    """a fat ring lying flat in M, in bands of color: lifebuoys, scarves. q thick, h high"""
    for k, c in enumerate(cols):
        vs, fs = [], []
        for i in range(n):
            if i % len(cols) != k: continue
            for d in (0, 1):
                a = TAU * (i + d) / n
                for j in range(m): e = TAU * j / m; o = q * math.cos(e); vs.append(M @ V(((rx + o) * math.cos(a), (ry + o) * math.sin(a), h * math.sin(e) + wob * math.sin(a * 2))))
            t = len(vs) - 2 * m; fs += [(t + j, t + m + j, t + m + (j + 1) % m, t + (j + 1) % m) for j in range(m)]
        b.add(vs, fs, C(c, .2))


def tuft(b, p, s, r, n=7, cols=('#7E9A48', '#94AA54', '#6C8A3C'), flower=None):
    """a few fat blades, and maybe a flower or two"""
    p = V(p)
    for i in range(n): a = TAU * i / n + r.uniform(-.4, .4); d = V((math.cos(a), math.sin(a), 0)); blade(b, p, d * s * r.uniform(.45, .8), s * r.uniform(.7, 1.25), s * .40, C(r.choice(cols)), jt(r, .1))
    for i in range(2 if flower else 0):
        q = p + V(((i - .5) * s * 1.0 + r.uniform(-.1, .1) * s, -r.uniform(.1, .5) * s, s * r.uniform(.9, 1.35))); stick(b, [p, q], s * .07, C(cols[0]), n=3, cap=None); blob(b, q, (s * .29, s * .29, s * .22), C(flower), sub=1, r=r, tint=(.86, .82, .86), top=(1.15, 1.15, 1.15))


def eye(b, p, q, look=(0, -1, .1), lid=None, shut=None):
    """a bead eye: white ball and pupil; shut: colour of the closed lid, with a sleepy line"""
    p, d = V(p), V(look).normalized()
    if shut:
        blob(b, p, q, C(shut), sub=1); s = d.cross(V((0, 0, 1))).normalized(); stick(b, [p + d * q * .80 - s * q * .75 + V((0, 0, q * .05)), p + d * q * 1.02 - V((0, 0, q * .30)), p + d * q * .80 + s * q * .75 + V((0, 0, q * .05))], q * .17, C(INK), n=3); return
    blob(b, p, q, C(WHITE, .9), sub=1); blob(b, p + d * q * .62, q * .60, C(BLACK, 1.0), sub=1)


def star(b, p, R, N, up, col, t=None, r=None, face=True, gloss=.2, curl=0.0):
    """a fat starfish lying on N, one arm pointing along up"""
    M = frm(p, N, up); r = r or random.Random(int(R * 1e5)); c = C(col, gloss); t = t or R * .30; vs, tt = [M @ V((0, 0, t * 1.15))], [(1.12, 1.1, 1.05)]
    for i in range(5):
        a = math.pi / 2 + TAU * i / 5; k = r.uniform(.92, 1.06)
        for da, q, z in ((-.62, .40, 0), (-.13, .98, 0), (.13, .98, 0)): vs.append(M @ V((math.cos(a + da) * q * R * k, math.sin(a + da) * q * R * k, z + curl * R * (q > .5)))); tt.append((.82, .76, .72))
        vs.append(M @ V((math.cos(a) * R * .55 * k, math.sin(a) * R * .55 * k, t * .95 + curl * R * .3))); tt.append((1.06, 1.04, 1.02)); vs.append(M @ V((math.cos(a - TAU / 10) * R * .30, math.sin(a - TAU / 10) * R * .30, t * .80))); tt.append((.92, .88, .86))
    fs = []
    for i in range(5):
        a, n = 1 + i * 5, 1 + ((i + 1) % 5) * 5; fs += [(0, a + 4, a + 3), (0, a + 3, n + 4), (a + 4, a, a + 1), (a + 4, a + 1, a + 3), (a + 3, a + 1, a + 2), (a + 3, a + 2, n), (a + 3, n, n + 4)]
    b.add(vs, fs, c, tt, M.to_3x3() @ FZ); b.add([M @ V((0, 0, -t * .15))] + [vs[1 + i * 5 + j] for i in range(5) for j in range(3)], [(0, 1 + (i + 1) % 15, 1 + i) for i in range(15)], c, (.72, .66, .62), -(M.to_3x3() @ FZ))
    if face:
        Q = M.to_3x3()
        for s in (-1, 1): blob(b, M @ V((s * R * .16, R * .10, t * 1.10)), R * .085, C(BLACK, 1), sub=1)
        stick(b, [M @ V((x * R, y * R, t * 1.12)) for x, y in ((-.13, -.07), (0, -.14), (.13, -.07))], R * .035, C(INK), n=3)


def crab(b, p, s, ang=0.0, col='#D8543A', r=None, towel=False, up=False):
    """a small crab, s wide, looking at the viewer when ang is 0"""
    c = C(col, .3); lo = (.80, .74, .72); hi = (1.12, 1.1, 1.05)
    with Local(b, at(p, ang, s)):
        turn(b, [(0, .04), (.30, .12), (.41, .28), (.33, .44), (0, .52)], c, (0, 0, 0), n=9, sq=(1, .76), tints=[lo, lo, (1, 1, 1), hi, hi])
        for q in (-1, 1):
            e = V((q * .56, -.26, .40 if not up else .74)); stick(b, [(q * .30, -.14, .26), (q * .52, -.16, .26), e], [.075, .07, .07], c, n=4, cap=None); blob(b, e + V((q * .02, -.05, .05)), (.16, .14, .14), c, sub=1, top=hi)
            stick(b, [e + V((q * .10, -.09, .10)), e + V((q * .05, -.14, .30))], [.085, .02], c, n=4, cap=None); stick(b, [e + V((-q * .06, -.09, .12)), e + V((-q * .03, -.14, .26))], [.065, .02], c, n=4, cap=None)
            for k in range(3): y = -.02 + .13 * k; stick(b, [(q * .32, y, .24), (q * (.54 - .03 * k), y + .05 * k, .24), (q * (.66 - .05 * k), y + .08 * k, 0)], [.06, .055, .02], c, n=3, tint=(.88, .84, .84), cap=None)
            eye(b, (q * .14, -.25, .50), .105, shut=col if towel else None)
        stick(b, [(-.09, -.312, .27), (0, -.325, .225), (.09, -.312, .27)], .024, C(INK), n=3, cap=None)
        if towel:
            for x, w_, c_, h in ((0, .50, '#FBF7EE', .17), (-.13, .07, '#4E98C4', .176), (.13, .07, '#4E98C4', .176)): slab(b, (x, .05, .47), rect(w_, .36, .05, full=w_ > .1), h, C(c_), X=(1, 0, .06), Y=(0, 1, .10), mid=w_ > .1, bev=.04)


def hen(b, s, col, r, wing=None, look=0.0, tail=None):
    """a fat hen, s tall, feet at the origin, looking at the viewer"""
    c = C(col); w = C(wing or col); lo, hi = (.76, .72, .72), (1.12, 1.1, 1.06); red = C('#DC3B2C', .2)
    with Local(b, Matrix.Scale(s, 4)):
        blob(b, (0, .06, .42), (.29, .40, .29), c, sub=2, r=r, jit=.03, rot=(-.22, 0, 0), tint=lo, top=hi)
        with Local(b, at((0, -.14, .48), look)):
            turn(b, [(.24, -.06), (.165, .16), (.135, .34), (.08, .44), (0, .46)], c, (0, -.05, 0), n=8, rot=(.16, 0, 0), tints=[(.9, .88, .86), (1.02, 1.0, 1), hi, hi, hi])
            for y, z, q in ((-.21, .455, .070), (-.12, .51, .088), (-.02, .485, .072)): blob(b, (0, y, z), (q * .62, q, q * 1.25), red, sub=0)
            stick(b, [(0, -.20, .33), (0, -.37, .27)], [.070, .008], C('#EFA63A', .3), n=4, cap=None); blob(b, (0, -.235, .205), (.044, .036, .076), red, sub=0)
            for q in (-1, 1): blob(b, (q * .112, -.165, .365), .040, C(BLACK, 1), sub=1)
        for q in (-1, 1):
            sheet(b, [[(q * (.285 + .03 * math.sin(j * .9)), y, z) for y, z in ((-.12 + .10 * j, .56 - .02 * j), (-.10 + .13 * j, .40 - .01 * j), (.02 + .11 * j, .28 + .06 * j))] for j in range(4)][::q], w, th=.07, tint=[(1.02, 1, 1)] * 6 + [(.86, .84, .86)] * 6 if q > 0 else [(.86, .84, .86)] * 6 + [(1.02, 1, 1)] * 6, edge=False)
            stick(b, [(q * .10, .04, .20), (q * .11, .02, .02), (q * .12, -.13, .012)], .036, C('#E8963C'), n=3, cap=None)
        for i, x in enumerate((-.13, 0, .13)): stick(b, [(x * .6, .34, .48), (x, .50, .68 + .05 * (i == 1)), (x * 1.3, .47, .92 + .06 * (i == 1))], [.10, .105, .02], C(tail or col), n=4, flat=.6, tint=jt(r, .1), cap=None)


def snail(b, p, s, ang=0.0, shell='#C9703C', skin='#E7CFA2', tilt=(0, 0)):
    """a snail, s long"""
    with Local(b, at(p, ang, s, tilt)):
        stick(b, [(0, .46, .04), (0, .15, .08), (0, -.22, .09), (0, -.40, .20), (0, -.46, .32)], [.03, .11, .12, .10, .095], C(skin, .4), n=5)
        for q in (-1, 1): stick(b, [(q * .05, -.46, .36), (q * .11, -.52, .56)], .03, C(skin, .4), n=3); blob(b, (q * .11, -.53, .58), .05, C(BLACK, 1), sub=1)
        blob(b, (0, .06, .36), (.20, .30, .30), C(shell, .5), sub=2, tint=(.86, .82, .8), top=(1.1, 1.1, 1.05))
        for q in (-1, 1): stick(b, [(q * (.17 + .05 * (1 - k / 9)), .06 + math.cos(k * .95) * (.23 - .021 * k), .36 + math.sin(k * .95) * (.23 - .021 * k)) for k in range(10)], .032, C('#F1E0BC', .5), n=3)


def gullbody(b, s, r, tuck=False, back='#8FA0AC'):
    """a fat herring gull, s tall when standing, feet at the origin, looking at the viewer. tuck: asleep, bill in its shoulder"""
    w, g, y = C('#F6F1E6'), C(back), C('#EFA63A', .3); hi = (1.05, 1.05, 1.05)
    with Local(b, Matrix.Scale(s, 4)):
        turn(b, [(.05, -.40), (.21, -.26), (.285, .02), (.19, .30), (.085, .50), (.065, .66), (0, .67)], w, (0, .04, .41), n=8, rot=(-math.pi / 2 + .12, 0, 0), sq=(1, .96), tints=[hi, hi, (1, 1, 1), (.92, .92, .95), (.95, .95, .97), hi, hi])
        for q in (-1, 1):
            rows = [[(q * (.09 - .022 * j), -.17 + .22 * j, .735 - .030 * j - .016 * j * j), (q * (.315 - .035 * j), -.20 + .22 * j, .56 - .018 * j), (q * (.295 - .065 * j), -.10 + .22 * j, .34 + .034 * j)] for j in range(4)] + [[(q * .008, .82, .40), (q * .050, .83, .385), (q * .035, .80, .36)]]
            sheet(b, [x[::q] for x in rows], g, th=.05, tint=[(1.10, 1.10, 1.10)] * 3 + [(1, 1, 1)] * 6 + [(.86, .86, .88)] * 3 + [(.20, .20, .24)] * 3, edge=False)
            stick(b, [(q * .09, .02, .20), (q * .10, .0, .015), (q * .12, -.13, .012)], .034, C('#E8963C'), n=3, cap=None)
        if tuck:
            blob(b, (.03, -.19, .70), (.205, .20, .185), w, sub=2, top=hi); stick(b, [(.13, -.10, .70), (.21, .10, .625)], [.070, .02], y, n=4, cap=None)
            for q in (-1, 1): e = V((.03 + q * .105, -.355, .715)); stick(b, [e + V((-.060, .020, .014)), e + V((0, -.014, -.022)), e + V((.060, .022, .014))], .020, C(INK), n=3, cap=None)
        else:
            stick(b, [(0, -.16, .48), (0, -.24, .72)], [.19, .16], w, n=6, cap=None); blob(b, (0, -.26, .80), (.185, .20, .18), w, sub=2, top=hi); stick(b, [(0, -.42, .79), (0, -.60, .755), (0, -.66, .72)], [.070, .05, .02], y, n=4); blob(b, (0, -.60, .725), .030, C('#D8432F'), sub=0)
            for q in (-1, 1): blob(b, (q * .125, -.385, .855), .042, C(BLACK, 1), sub=1)


# ================================================================ the green
def fountain():
    """water: scale it a little, up and down. Its pivot is the surface of the pool"""
    r = random.Random(101); b, w, g = Bag('ft'), Bag('ftw'), Bag('ftg'); st = C('#B2AB9B'); n = 11; wat = C('#74C4CC', .9); pale = C('#DDF3F2', .9); fallc = C('#A5DAE0', .9)
    cuts = [TAU * (i + r.uniform(-.12, .12)) / n for i in range(n)]; cuts.append(cuts[0] + TAU)
    for i in range(n):       # the rim: eleven worn stones, each its own
        a0, a1 = cuts[i] + .012, cuts[i + 1] - .012; o, h = r.uniform(-.003, .0025), r.uniform(-.003, .0045); t = jt(r, .17, .08); vs, tt = [], []
        for a, k in ((a0, 1), (a0 + (a1 - a0) * .2, 0), (a1 - (a1 - a0) * .24, 0), (a1, 1)):
            for q, z, c in ((.0920, 0, .66), (.0940, .0130, .95), (.0890, .0255, 1.1), (.0760, .0245, 1.05)): q += o - (.0045 * k if q > .08 else -.001 * k); z = z + (h - .0050 * k) * (z > .02); vs.append((q * math.cos(a), q * math.sin(a), z)); tt.append(tuple(c * (.80 if k else 1) * e for e in t))
        b.add(vs, [(j * 4 + q, j * 4 + 4 + q, j * 4 + 5 + q, j * 4 + 1 + q) for j in range(3) for q in range(3)], st, tt)
    turn(b, [(.0885, .001), (.0880, .0215), (.0740, .0190)], C('#6E6A60'), n=14, tint=(.8, .8, .8))
    col = lathe('col', [(0, .010), (.032, .012), (.033, .022), (.022, .031), (.0165, .042), (.022, .054), (.0175, .064), (.014, .080), (.018, .090), (.013, .104), (.012, .116), (0, .118)], st, seg=22, dents=9)
    turn(b, [(.0765, .0195), (.066, .0203), (.040, .0199), (0, .0202)], wat, (0, 0, 0), n=16, tints=[(1.35, 1.18, 1.15), (1.02, 1.02, 1.02), (.86, .94, .97), (.8, .9, .95)])
    M1 = at((0, -.005, .086), .32, 1, (.14, 0)); M2 = at((.002, .004, .124), -.45, 1, (.12, .02)); scallop(b, M1, .0590, .019, '#EE8E82', ribs=7, rings=3, ridge=.085); scallop(b, M2, .0410, .013, '#F6D592', ribs=6, rings=2, ridge=.085, bands=[(1.05, 1, .9), (1, .84, .68), (1.08, 1.06, 1.02)])
    for M, R, d in ((M1, .0590, .019), (M2, .0410, .013)): b.add([M @ V((math.cos(TAU * i / 12) * R * .74, math.sin(TAU * i / 12) * R * .74 + R * .06, -d * .40)) for i in range(12)], [tuple(range(12))], wat, (1.12, 1.08, 1.06), FZ)
    # water over the lips: a few broad tongues, thin glass between them
    def fall(M, R, z1, tongues, out):
        def P(a, t, o): D = 1.95 * R * math.cos(a) ** .5; p = M @ V((math.sin(a) * D, R - math.cos(a) * D, .001)); d = (M.to_3x3() @ V((math.sin(a) * 1.1, -math.cos(a), 0))); d.z = 0; q = p + d.normalized() * o * out; q.z = p.z + (z1 - p.z) * t + (.0062 if t < .1 else .0015 if t < .2 else 0); return q
        prof = ((-.012, -.03), (.0058, -.02), (.0120, .15), (.0135, .55), (.0150, 1.0))
        sp = max(abs(c) + h for c, h in tongues) * .92; sheet(g, [[P(sp * (1 - i / 3), t, o * .86) for i in range(7)] for o, t in prof[1:]], glass('#CDEFF0'), th=.0010, edge=False)
        for c, h in tongues:
            wd = (.8, 1.05, .92, .82, 1.15); sheet(w, [[P(c + h * wd[j] * (1 - i), t + (.03 if j == 3 and i == 1 else 0), o + (.0024 if i == 1 else 0)) for i in range(3)] for j, (o, t) in enumerate(prof)], fallc, th=.0022, tint=[k for j in range(5) for k in (((.98, 1, 1), (1.18, 1.10, 1.08), (.98, 1, 1)) if j < 4 else ((1.3, 1.14, 1.12),) * 3)], edge=False)
            for i in (0, 1): q = P(c + h * (.65 - 1.3 * i), 1, .0165); blob(w, (q.x, q.y, z1 + .0012), (.0084, .0066, .0036), pale, sub=0)
    fall(M1, .0590, .0205, ((.66, .12), (.18, .17), (-.52, .13)), 1.0); fall(M2, .0410, .0765, ((.10, .24),), .8)
    # the fish: belly in the shell, tail in the air, blowing for all it is worth
    A = .30; F = lambda p: V((p[0] * math.cos(A) - p[1] * math.sin(A), p[0] * math.sin(A) + p[1] * math.cos(A), p[2])); fc = C('#E8743A', .6)
    fs = sweep('fish', [F(p) for p in ((0, .0290, .1660), (0, .0265, .1540), (0, .0170, .1415), (0, .0030, .1380), (0, -.0120, .1430), (0, -.0215, .1500))], [.0052, .0085, .0145, .0190, .0180, .0095], fc, seg=20, per=6, dents=3); paint(fs, lambda p: (1.12, 1.45, 1.5) if p.z < .1345 + .3 * max(0, -p.y - .012) else (1, 1, 1) if noise.noise(p * 95) < .22 else (.86, .72, .7)); wt(fs, 1.5)
    ax = (F((0, -.0215, .1500)) - F((0, -.0120, .1430))).normalized(); m0 = F((0, -.0225, .1507)); e1 = V((math.cos(A), math.sin(A), 0)); e2 = ax.cross(e1); stick(b, [m0 + (e1 * math.cos(TAU * i / 8) + e2 * math.sin(TAU * i / 8)) * .0080 for i in range(9)], .0036, C('#F6B884', .6), n=5, loop=True); b.add([m0 + (e1 * math.cos(TAU * i / 7) + e2 * math.sin(TAU * i / 7)) * .0070 + ax * .0004 for i in range(7)], [tuple(range(7))], C('#5E2418'), None, ax)
    for q in (-1, 1):
        eye(b, F((q * .0158, -.0105, .1520)), .0066, F((q * .80, -.50, .35))); fin = [(0, -.005), (.014, -.013), (.021, -.004), (.016, .008), (0, .006)]
        for k in (1, -1): slab(b, F((q * .0165, .0010, .1400)), [(x * k, y) for x, y in fin], .0028, C('#F6BE62', .5), X=F((q * .85 * k, .35 * k, .40 * k)), Y=F((0, -.3, .95)), mid=True)
    T = [(-.004, 0), (-.019, .008), (-.025, .026), (-.010, .020), (0, .025), (.010, .020), (.025, .026), (.019, .008), (.004, 0)]
    for k in (1, -1): slab(b, F((0, .0290, .1650)), [(x * k, y) for x, y in T], .0026, C('#F6BE62', .5), X=e1 * k, Y=F((0, .10, 1)))
    stick(b, [F(p) for p in ((0, .0150, .1580), (0, .0040, .1620), (0, -.0060, .1615))], [.0028, .0062, .0030], C('#F6BE62', .5), n=4)
    # the spout: a fat arc over both shells
    for o, L, h, q in ((.004, .048, .024, .0054), (-.012, .036, .018, .0038)):
        d = (F((o * 1.8, -.05, 0))).normalized(); z1 = .0215 if L > .04 else .078; pts = [m0 + d * (L * t) + V((0, 0, h * 4 * t * (1 - t) - (m0.z - z1) * t * t * t)) for t in (0, .14, .32, .5, .68, .85, 1)]; stick(w, pts, [q * .85, q, q * .95, q, q * .9, q, q * 1.2], C('#BFE8EA', .9), n=4); blob(w, pts[-1], (q * 1.9, q * 1.9, q * .9), pale, sub=1)
        for t, u in ((.58, .010),): blob(w, m0 + d * (L * t) + V((d.y * u, -d.x * u, h * 4 * t * (1 - t) - (m0.z - z1) * t ** 3 + .006)), (.0028, .0028, .0036), pale, sub=0)
    crab(b, (-.054, -.0650, .0265), .038, -.30, '#CF4A34', r, towel=True)
    tuft(b, (-.088, -.040, 0), .019, r, 6, flower='#F0A0B4')
    for x, y, z, q in ((.0780, -.030, .0270, .0070),): blob(b, (x, y, z), (q * 1.4, q, q * .55), C(MOSS), r=r, jit=.14)
    return make('fountain', {'body': (None, [col, fs, b]), 'water': ((0, 0, .020), [w, g])}, 2250, warp=bent(wob=.002, seed=101))


def sundial():
    """shade: turn it about z. At rest it points at the teacup, four o'clock; one hour is 30 degrees, clockwise from above"""
    r = random.Random(102); b, s = Bag('sd'), Bag('sds'); iron = C('#3C5568', .25); top = .0740; noon = math.radians(122)
    turn(b, [(.0370, 0), (.0390, .004), (.0350, .010), (.0240, .017), (.0200, .030), (.0205, .046), (.0290, .053), (.0345, .059), (.0320, .066)], iron, n=16, r=r, jit=.02, tints=[(.62, .62, .66), (1, 1, 1), (1.18, 1.18, 1.18), (.9, .9, .9), (.85, .85, .88), (.9, .9, .9), (.95, .95, .95), (1.1, 1.1, 1.1), (.7, .7, .7)])
    turn(b, [(.0480, .0640), (.0640, .0660), (.0665, .0700), (.0640, .0732), (.0590, .0741), (.0300, .0740), (0, .0740)], C('#5F7486'), n=20, r=r, jit=.016, tints=[(.6, .6, .62), (.78, .78, .8), (.95, .95, .97), (1.22, 1.22, 1.22), (1, 1, 1), (.96, .97, 1), (.96, .97, 1)])
    for q, h in ((.0400, .0026),): turn(b, [(q - h, top - .0004), (q, top + .0012), (q + h, top - .0004)], C('#E9DDC2'), n=20)
    def at_(h, q): a = noon - math.radians(30) * h; return V((math.cos(a) * q, math.sin(a) * q, top))
    cols = ['#F1E6D2', '#D8674A', '#8FB7B4', '#E3B34A', '#F1E6D2', '#5B9AC0', '#F1E6D2', '#C4573C', '#7FA884', '#EBDCC0', '#B9A4D0', '#E3A24A']
    for h in range(1, 12):
        if h == 4: continue
        p = at_(h, .0520); q = .0074 * (1.22 if h % 3 == 0 else r.uniform(.90, 1.04)); blob(b, p + V((0, 0, .0022)), (q, q * r.uniform(.8, 1.05), q * .66), C(cols[h], .5), sub=1, r=r, jit=.05, rot=(0, 0, r.uniform(0, 3)), tint=(.9, .9, .9), top=(1.12, 1.12, 1.12))
    a = at_(0, .0510); d = V((math.cos(noon), math.sin(noon), 0)); scallop(b, frm(a + V((0, 0, .0050)), V((0, 0, 1)) - d * .35, -d, 1), .0135, -.0050, '#F08A7A', ribs=5, rings=2)
    # four o'clock is a cup of tea
    p = at_(4, .0505); k = 1.18; turn(b, [(0, 0), (.0135 * k, .0006), (.0145 * k, .0024), (.0090 * k, .0020), (0, .0018)], C('#F6F1E6', .7), p, n=11, tints=[(1, 1, 1), (1, 1, 1), (.50, .74, .96), (1, 1, 1), (1, 1, 1)]); turn(b, [(.0052 * k, .0018), (.0092 * k, .0060 * k), (.0100 * k, .0128 * k), (.0084 * k, .0128 * k), (.0080 * k, .0105 * k)], C('#F6F1E6', .7), p, n=11, tints=[(1, 1, 1), (1, 1, 1), (.44, .70, .95), (1, 1, 1), (.9, .9, .9)]); turn(b, [(.0083 * k, .0110 * k), (0, .0112 * k)], C('#A65A28', .9), p, n=11); stick(b, [p + V(q) * k for q in ((.0088, -.003, .0105), (.0155, -.006, .0095), (.0140, -.0055, .0045), (.0075, -.003, .0040))], .0020, C('#F6F1E6', .7), n=4)
    # copper fin with a wave cut out of it
    nd = d; fin = [(-.0290, 0), (.0230, 0), (.0250, .0060), (.0180, .0125), (.0205, .0215), (.0285, .0315), (.0245, .0345), (.0060, .0235), (-.0130, .0110)]
    for k in (1, -1): slab(b, V((0, 0, top)), [(x * k, y) for x, y in fin], .0040, C(COPPER, .55), X=nd * k, Y=FZ, mid=True, bev=.0012, tint=[(.60, 1.25, 1.6) if i in (1, 2) else (.75, 1.1, 1.3) if i in (0, 3) else (1.08, 1.05, 1.02) for i in range(9)] * 2 + [(.72, 1.15, 1.4) if i in (1, 2) else (1.05, 1, 1) if i != 0 else (.8, 1.1, 1.2) for i in range(9)])
    turn(b, [(.0100, top - .0005), (.0090, top + .0030), (0, top + .0034)], C(COPPER, .5), n=9, tint=(.75, 1.1, 1.3))
    z = V((0, 0, top)); q4 = (at_(4, 1) - z).normalized(); sd = V((-q4.y, q4.x, 0)); q = [z + q4 * .0070 + sd * .0080, z + q4 * .0070 - sd * .0080, z + q4 * .0260 - sd * .0056, z + q4 * .0400, z + q4 * .0260 + sd * .0056]; up = V((0, 0, .0016)); s.add([p + up for p in q] + [p for p in q], [(0, 1, 2, 3, 4)] + [(i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5) for i in range(5)], C('#1F2732'), None, FZ)
    # rope round the neck, a tail of it on the ground
    P = [(-.058, -.040, .0040), (-.046, -.052, .0040), (-.030, -.057, .0040), (-.012, -.056, .0040), (.006, -.0520, .0040), (.022, -.045, .0050), (.033, -.034, .0085), (.0320, -.021, .0150), (.0270, -.013, .0200)]
    for i in range(20): t = i / 19; a = -.40 + TAU * 2.2 * t; q = .0240 + .0012 * math.sin(a * 3); P.append((q * math.cos(a), q * math.sin(a), .0205 + .0150 * t))
    stick(b, P, .0042, C('#D2B27C'), n=4, tint=[(1.06, 1.04, 1) if k % 2 else (.84, .80, .74) for k in range(len(P)) for _ in range(4)] + [(1, 1, 1)] * 2)
    for x, y, q in ((-.040, -.004, .0135), (.040, .012, .0120), (-.024, .034, .0125), (.018, .040, .010)): rock(b, (x, y, q * .42), (q, q * .85, q * .66), r, r.choice(('#A9A498', '#8A929A', '#C0B69C')), sub=1)
    tuft(b, (-.052, .010, 0), .022, r, 7, flower='#F0A0B4')
    k = noon - math.radians(30) * 7.5; snail(b, (math.cos(k) * .0625, math.sin(k) * .0625, .0738), .024, k + .12, '#D9743A')
    return make('sundial', {'body': (None, [b]), 'shade': (tuple(z), [s])}, 2000, warp=bent(wob=.0012, seed=102))


def maypole():
    """ribbons: turn about z, slowly"""
    r = random.Random(103); b, w = Bag('mp'), Bag('mpr'); H = .3080
    m = lambda z: V((.004 * math.sin(z * 14), .003 * math.sin(z * 11 + 1), z)); R = lambda z: .0098 - .0040 * z / H
    stick(b, [m(z) for z in (.010, .08, .16, .24, H)], [R(z) for z in (0, .08, .16, .24, H)], C('#F1E6D0'), n=8)
    k = 34; P = [(t, .036 + (H - .040) * t / k) for t in range(k + 1)]; stick(b, [m(z) + V((math.cos(t * .78), math.sin(t * .78), 0)) * (R(z) + .0002) for t, z in P], .0052, C(RED, .2), n=4, flat=.42)
    # half a barrel, stones, flowers
    n = 11
    for i in range(n):
        a0, a1 = TAU * (i + .04) / n, TAU * (i + .96) / n; vs = []
        for q, z in ((.0400, 0), (.0455, .018), (.0465, .036 + r.uniform(-.002, .003)), (.0405, .036)):
            for a, e in ((a0, -.0010), ((a0 + a1) / 2, .0016), (a1, -.0010)): vs.append(((q + e) * math.cos(a), (q + e) * math.sin(a), z))
        b.add(vs, [(j * 3 + q, j * 3 + q + 1, j * 3 + q + 4, j * 3 + q + 3) for j in range(3) for q in range(2)], C(('#A9784A', '#9A6C42', '#B98B58')[i % 3]), jt(r, .10))
    for z, q in ((.0100, .0445), (.0270, .0476)): turn(b, [(q - .0010, -.0042), (q + .0032, 0), (q - .0004, .0044)], C('#3F7F86', .35), (0, 0, z), n=11, ph=math.pi / 11)
    turn(b, [(.0415, .029), (0, .034)], C('#6B4A34'), n=11)
    for i in range(6): a = TAU * i / 6 + .3; q = .0130 * r.uniform(.8, 1.15); rock(b, (math.cos(a) * .0255, math.sin(a) * .0255, .034), (q, q * .8, q * .8), r, r.choice(('#A7A296', '#8A8E94', '#C2B79E', '#7C8792')), sub=1)
    for a, c in ((-1.9, '#F0A0B4'), (-.75, '#F6F1E6'), (2.6, '#F0A0B4'), (.6, '#F3C55A')): q = V((math.cos(a) * .035, math.sin(a) * .035, .034)); [blob(b, q + V((k * .0085, r.uniform(-.004, .004), r.uniform(.005, .012))), (.0066, .0066, .0056), C(c), sub=1, r=r, top=(1.1, 1.1, 1.1)) for k in (-1, .3)]; tuft(b, q, .013, r, 4)
    # the crown is a lifebuoy
    zc = .2720; q_ = .0290; nn = 16
    hoop(w, Matrix.Translation(m(zc)), q_, q_, .0084, .0072, (RED, '#F6F1E6', '#F6F1E6', '#F6F1E6'), n=nn, m=7)
    for i in range(4): a = TAU * (i + .5) / 4; d = V((math.cos(a), math.sin(a), 0)); stick(w, [m(zc) + d * q_, m(.3030) + d * .004], .0027, C(ROPE), n=3, cap=None)
    turn(w, [(.0105, -.004), (.0125, 0), (.0100, .005)], C(ROPE), m(.3010), n=8)
    # ribbons: cloth, net, and somebody's stocking
    kinds = [('c', '#E0533A'), ('n', '#3E8F8A'), ('c', '#F0B73E'), ('c', '#F29AA8'), ('n', '#E9DFC6'), ('c', '#4C86B4'), ('c', '#E0533A'), ('s', None), ('c', '#F0B73E'), ('c', '#F29AA8'), ('c', '#4C86B4')]; N = len(kinds)
    for i, (kd, c) in enumerate(kinds):
        a0 = TAU * i / N - 1.32; L = r.uniform(.90, 1.0); ph = r.uniform(0, 6)
        def S(u, v, a0=a0, L=L, ph=ph):       # u across, v down
            q = .030 + .056 * L * v ** .72 + .003 * math.sin(v * 7 + ph); z = zc - .004 - (.196 * L) * v ** 1.18 + .012 * max(0, v - .8) * 5 * .8; a = a0 + .34 * v + .05 * math.sin(v * 6 + ph); wd = .0092 + .0050 * v; d = V((math.cos(a), math.sin(a), 0)); t = V((-d.y, d.x, 0)); tw = .5 * math.sin(v * 5 + ph); return m(zc) * V((0, 0, 0)).x + d * q + V((0, 0, z)) + (t * math.cos(tw) + V((0, 0, 1)) * math.sin(tw) * .6 + d * math.sin(tw) * .4) * wd * (2 * u - 1)
        if kd == 'c': sheet(w, [[S(u, j / 7) for u in (0, 1)] for j in range(8)], C(c), th=.0010, tint=[tuple(q * (1 + .12 * math.sin(j * 1.9 + ph)) for q in (1, 1, 1)) for j in range(8) for _ in range(2)], edge=False)
        elif kd == 'n':
            for d in (0, 1): stick(w, [S((j + d) % 2, j / 9) for j in range(10)], .0020, C(c), n=3)
            for u in (0, 1): stick(w, [S(u, j / 6) for j in range(7)], .0021, C(c), n=3)
            for u, v in ((.0, 1), (1, .98), (.5, 1.02)): blob(w, S(u, min(1, v)), .0055, C('#E8963C', .3), sub=0)
        else:
            for j in range(9): stick(w, [S(.5, j / 9 * .92), S(.5, (j + 1) / 9 * .92)], [.0082 + .0004 * j, .0086 + .0004 * j], C('#F6F1E6' if j % 2 else '#7A5AA8'), n=5, cap=None)
            e = S(.5, .92); d = V((math.cos(a0 + .3), math.sin(a0 + .3), 0)); stick(w, [e + V((0, 0, .004)), e + V((0, 0, -.006)) + d * .002, e + V((0, 0, -.012)) + d * .012, e + V((0, 0, -.012)) + d * .022], [.0085, .0095, .0082, .0066], C('#7A5AA8'), n=6)
    star(b, m(H) + V((0, -.004, .016)), .0235, (0, -1, .32), (.12, 0, 1), '#F08A3C', t=.0085); turn(b, [(.0075, -.004), (.0095, .001), (.0060, .005), (0, .006)], C(BRASS, .6), m(H), n=8)
    return make('maypole', {'body': (None, [b]), 'ribbons': (tuple(m(zc)), [w])}, 2200, warp=bent(wob=.001, seed=103))


# ================================================================ behind the Smalls
def beehives():
    """bees: turn about z; let it rise and fall a little too"""
    r = random.Random(104); b, w = Bag('bh'), Bag('bhb')
    # bench: one long driftwood board on two stumps of mast
    top = .0300; out = [(-.090, -.020), (-.060, -.0265), (-.020, -.0240), (.030, -.0275), (.068, -.0235), (.092, -.0140), (.089, .012), (.060, .0225), (.010, .0255), (-.040, .0220), (-.082, .0245), (-.093, .004)]
    slab(b, (0, .002, top - .0100), out, .0100, C('#A9825A'), X=(1, 0, 0), Y=(0, 1, 0), mid=True, bev=.0022, tint=[jt(r, .08) for _ in range(12)] * 3)
    b.add([V((x, y + .002, top - .0100)) for x, y in out], [tuple(range(12))], C('#A9825A'), (.5, .46, .42), V((0, 0, -1)))
    for x, q in ((-.058, .0145), (.060, .0160)): turn(b, [(q * 1.08, 0), (q * .95, .012), (q, .0225)], C('#8A6446'), (x, .002, 0), n=8, r=r, jit=.04, tint=jt(r)); turn(b, [(q * .98, .006), (q * 1.12, .0085), (q * .98, .011)], C('#3C5568', .3), (x, .002, 0), n=8)
    def skep(x, y, R, H, cols, k, door, ph):
        prof, tt = [(R * .92, 0)], [(.7, .66, .62)]
        for i in range(k):
            t0, t1 = i / k, (i + 1) / k; f = lambda t: R * (1 + .07 * math.sin(t * math.pi)) * (1 - t ** 2.7) ** .52; e = r.uniform(.96, 1.05); prof += [(max(.003, f(t0 + .5 / k) * 1.045), H * (t0 + .5 / k))] + ([(f(t1) * .955, H * t1)] if i < k - 1 else []); tt += [(1.10 * e, 1.08 * e, 1.02 * e)] + ([(.60, .54, .46)] if i < k - 1 else [])
        prof.append((0, H * 1.015)); tt.append((1.05, 1.02, .95)); turn(b, prof, C(cols), (x, y, top), n=11, tints=tt, r=r, jit=.012)
        a = At(x + math.sin(ph) * R * 1.05, y - math.cos(ph) * R * 1.05, top, ph, .04); d = arch(.0165, .0185, 5); slab(b, a(0, .0005, 0), d, .0014, C('#2E2119'), **a.k); frame(b, a(0, .0005, 0), d, .0046, .0052, C(door, .3), **a.k, open_=(len(d) - 1,), base=-.0080); slab(b, a(0, -.0008, -.004), rect(.0290, .0036, .0008, full=True), .0150, C(door, .3), **a.k)
    skep(-.0530, .004, .0265, .0470, '#E6BC62', 5, '#3F8F96', -.14); skep(.0040, .000, .0290, .0600, '#D9A349', 6, '#D8553A', .02); skep(.0585, .003, .0255, .0430, '#EFD08A', 5, '#7A6CB0', .16)
    for x, H in ((-.0530, .0470), (.0585, .0430)): stick(b, [(x - .006, .003, top + H * .97), (x, .003, top + H * 1.16), (x + .006, .003, top + H * .97)], .0030, C('#A97A3C'), n=4)
    # the middle one feels the cold
    hz = top + .0545; T = (.10, .10, 0); Q = Euler(T).to_matrix(); h0 = V((.0040, 0, hz)); turn(b, [(.0215, -.004), (.0228, .003), (.0190, .013), (.0110, .0215), (0, .0245)], C('#3E8F9A'), h0, n=11, rot=T, tints=[(.8, .8, .8), (1, 1, 1), (1.05, 1.05, 1.05), (1.1, 1.1, 1.1), (1.1, 1.1, 1.1)])
    turn(b, [(.0205, -.0065), (.0262, -.0050), (.0268, .0005), (.0222, .0030)], C('#F3EBDA'), h0, n=14, rot=T, r=r, jit=.03, tints=[(.8, .78, .76), (1, 1, 1), (1.05, 1.05, 1.05), (.9, .88, .86)]); blob(b, Q @ V((0, 0, .0290)) + h0, .0098, C('#F3EBDA'), sub=1, r=r, jit=.08)
    # honey, with the lid off
    p = V((-.0800, -.0420, 0)); turn(b, [(.0110, 0), (.0140, .004), (.0140, .015), (.0108, .0175), (.0116, .0205), (0, .0200)], C('#E8952A', .8), p, n=9, tints=[(.85, .8, .8), (1, 1, 1), (1.08, 1.05, 1), (1.1, 1.1, 1.2), (1.15, 1.2, 1.5), (1.1, 1.05, .9)]); stick(b, [p + V((0, 0, .016)), p + V((.011, .004, .034))], .0024, C(WOOD), n=4, cap=None); blob(b, p + V((.012, .0045, .037)), (.0056, .0056, .0070), C('#C4925A'), sub=1)
    for x, y, c in ((-.036, -.030, '#F0A0B4'), (.078, -.032, '#8E7CC3')): tuft(b, (x, y, 0), .019, r, 5, flower=c)
    # bees, fat
    yl, dk = (1.06, 1.03, .9), (.13, .11, .16)
    for i, (a, q, z, h) in enumerate(((-1.25, .080, .066, .1), (-2.30, .084, .092, -.2), (-.35, .087, .080, .2), (.75, .080, .104, 0), (1.9, .078, .086, .25), (3.25, .086, .060, -.1))):
        with Local(w, at((math.cos(a) * q, math.sin(a) * q, z), a + math.pi, 1.12, (h, .1))):
            turn(w, [(0, -.0135), (.0080, -.0088), (.0088, -.0076), (.0098, -.0022), (.0098, -.0008), (.0092, .0040), (.0060, .0102), (0, .0126)], C('#F2BE3A', .3), n=6, rot=(-math.pi / 2, 0, 0), tints=[dk, dk, yl, yl, dk, dk, yl, yl], ph=.3)
            for s_ in (-1, 1): sheet(w, [[(s_ * .002, -.002, .0085), (s_ * .004, .005, .0085)], [(s_ * .0125, -.005, .0150), (s_ * .0145, .008, .0145)], [(s_ * .0180, .000, .0172), (s_ * .0170, .006, .0168)]][::s_], C('#EAF3F2', .5), th=.0008, back=.95, edge=False); blob(w, (s_ * .0044, .0112, .0030), .0024, C(BLACK, 1), sub=0)
    return make('beehives', {'body': (None, [b]), 'bees': ((0, 0, .075), [w])}, 2200, warp=bent(wob=.0015, seed=104))


def henhouse():
    """hen1 on the grass, hen2 on the keel: pivots at their feet, let them bob"""
    r = random.Random(105); b = Bag('hh'); x0, y0 = .010, .010; W, D, Z0, Z1 = .110, .070, .018, .068; pl = '#D0A268'
    for sx in (-1, 1):
        for sy in (-1, 1): stick(b, [(x0 + sx * W * .43, y0 + sy * D * .40, 0), (x0 + sx * W * .41, y0 + sy * D * .38, Z0 + .004)], [.0082, .0070], C('#8A6446'), n=5, tint=jt(r), cap=None)
    # walls: upright boards, no two alike
    for ang, hw, off, n in ((0, W, D, 7), (math.pi / 2, D, W, 4), (math.pi, W, D, 4), (-math.pi / 2, D, W, 4)):
        a = At(x0 + math.sin(ang) * off / 2, y0 - math.cos(ang) * off / 2, Z0, ang); w_ = hw / n
        for i in range(n): slab(b, a((i + .5) * w_ - hw / 2, (Z1 - Z0) / 2, -.002), rect(w_ * .91, (Z1 - Z0) + r.uniform(0, .004), .0016), .0050, C(pl if r.random() > .3 else r.choice(('#7FB0AE', '#B98B58', '#E2BE86'))), **a.k, tint=jt(r, .12), r=r, jit=.0006)
    vs = [V((x0 + sx * (W / 2 - .001), y0 + sy * (D / 2 - .001), z)) for z in (Z0, Z1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; b.add(vs, [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], C(DWOOD), (.6, .55, .5))
    # the dinghy, keel up, bow to the right
    keel = Z1 + .0385; bx, by = x0 + .002, y0 + .006; M = Matrix.Translation((bx, by, keel)) @ Matrix.Rotation(math.pi / 2 + .03, 4, 'Z') @ Matrix.Rotation(math.pi - .06, 4, 'Y'); hull(b, .160, .088, .038, ['#DB553A', '#F4EAD6', '#3E95A0', '#F4EAD6'], M=M, n=9, strakes=4, open_=False, gun='#7A4A2E', gr=.0060, r=r, stern=.80)
    b.add([M @ V((s_ * .040 * (1 - max(0, -y / .080) ** 3), y, .034)) for y, s_ in ((-.070, 1), (-.04, 1), (.077, 1), (.077, -1), (-.04, -1), (-.070, -1))], [tuple(range(6))], C(DWOOD), (.5, .45, .4), V((0, 0, -1)))
    # door, slide, ramp
    dx = -.022; a = At(x0 + dx, y0 - D / 2 - .0030, Z0); d = arch(.0290, .0360, 6); slab(b, a(0, .001, 0), d, .0012, C('#2E2119'), **a.k); frame(b, a(0, .001, 0), d, .0046, .0052, C('#F4EAD6', .2), **a.k, open_=(len(d) - 1,)); slab(b, a(.0010, .0340, .0045), rect(.0270, .0130, .0020, full=True), .0034, C('#3E95A0', .2), **a.k, tint=jt(r))
    p0, p1 = V((x0 + dx, y0 - D / 2 - .001, Z0 + .001)), V((x0 + dx - .022, -.090, .0030)); dr = (p1 - p0); L = dr.length; dr.normalize(); sd = V((-dr.y, dr.x, 0)).normalized(); sd = sd if sd.x > 0 else -sd; up = sd.cross(-dr); up = up if up.z > 0 else -up
    slab(b, (p0 + p1) / 2 - up * .004, rect(.0290, L * 1.02, .002, full=True), .0050, C('#E2BE86'), X=(-dr).cross(up), Y=-dr, mid=True, tint=jt(r, .05))
    for i in range(5): q = p0 + dr * L * (.12 + .185 * i) + up * .0018; stick(b, [q - sd * .0130, q + sd * .0135], .0027, C('#8A6446'), n=4, tint=jt(r))
    # one egg has had enough
    q = p0 + dr * L * .60 + up * .0092 + sd * .002; blob(b, q, (.0088, .0088, .0112), C('#FBF3E2', .4), sub=2, rot=(.9, .7, 0), tint=(.92, .9, .88), top=(1.05, 1.05, 1.05))
    for k in (-1, 1): stick(b, [q + sd * k * .0135 - dr * .004 + up * .004, q + sd * k * .0125 - dr * .016 + up * .004], .0015, C('#FBF3E2'), n=3)
    # porthole with a curtain
    a = At(x0 + .026, y0 - D / 2 - .0028, Z0 + .024); slab(b, a(), circ(.0115, 9), .0010, C('#F6D98C', .4), **a.k); frame(b, a(), circ(.0112, 9), .0044, .0054, C(BRASS, .6), **a.k); slab(b, a(-.0055, .0010, .0010), [(-.0045, -.009), (.0035, -.008), (.0015, .0095), (-.0045, .0070)], .0020, C('#E0533A'), **a.k); slab(b, a(.0060, .0010, .0010), [(-.0035, -.008), (.0045, -.0085), (.0040, .0070), (-.001, .0095)], .0020, C('#E0533A'), **a.k)
    for x, y, k, c in ((-.078, -.010, .020, '#F6F1E6'), (.078, .020, .018, None)): tuft(b, (x, y, 0), k, r, 7, flower=c)
    turn(b, [(.0125, 0), (.0155, .0030), (.0162, .0066), (.0132, .0060), (0, .0042)], C('#4E98C4', .4), (.024, -.066, 0), n=10); [blob(b, (.024 + math.cos(k * 1.9) * .0025 * (k + .4) ** .8, -.066 + math.sin(k * 1.9) * .0025 * (k + .4) ** .8, .0056), .0028, C('#F0CC62'), sub=0) for k in range(6)]
    h1, h2 = Bag('h1'), Bag('h2'); P1 = V((.062, -.058, 0)); P2 = V((x0 + .014, by, keel - .0010))
    hen(h1, .050, '#F6EEDD', r, wing='#E6D5B8', tail='#3A3A46', look=.4); h1.v = [at(P1, -.75) @ v for v in h1.v]; hen(h2, .048, '#C4623A', r, wing='#A84C2C', tail='#2F5A5C', look=-.5); h2.v = [at(P2, .75) @ v for v in h2.v]
    return make('henhouse', {'body': (None, [b]), 'hen1': (tuple(P1), [h1]), 'hen2': (tuple(P2), [h2])}, 2200, warp=bent(wob=.0018, seed=105))


def appleTree():
    """crown: sway, a few degrees; the pivot is the top of the trunk"""
    r = random.Random(106); b, w = Bag('at'), Bag('atc'); bark = C('#8A5E40'); piv = (.016, 0, .128)
    stick(b, [(-.040, .004, -.002), (-.041, .003, .022), (-.034, .001, .056), (-.012, 0, .094), (.016, 0, .128), (.036, 0, .152)], [.0260, .0180, .0150, .0135, .0120, .0085], bark, n=8, per=2, tint=None, cap=None)
    stick(b, [(-.022, 0, .080), (-.036, .006, .112), (-.034, .010, .150)], [.0105, .0085, .0060], bark, n=6, cap=None)
    for a in (.3, 1.5, 2.7, 3.9, 5.2): stick(b, [(-.040 + math.cos(a) * .010, .004 + math.sin(a) * .010, .020), (-.040 + math.cos(a) * .024, .004 + math.sin(a) * .022, .007), (-.040 + math.cos(a) * .042, .004 + math.sin(a) * .036, .0005)], [.0110, .0080, .0036], bark, n=5, cap=None)
    # one soft head of leaves, combed downwind
    lobes = (((.030, .004, .186), (.058, .050, .036)), ((-.022, .008, .186), (.040, .040, .030)), ((.072, .000, .196), (.034, .036, .027)), ((.018, -.030, .172), (.040, .030, .026)), ((.056, -.030, .180), (.034, .028, .024)), ((.034, .006, .222), (.046, .042, .030)), ((.066, .004, .232), (.034, .032, .024)), ((.006, .012, .220), (.032, .032, .024)), ((.056, .006, .256), (.030, .028, .020)))
    cr = soft('crown', [ell(f'cl{i}', p, q, C('#6F9A42'), sub=3, dents=0, lump=.002, freq=30) for i, (p, q) in enumerate(lobes)], vox=.0036, smooth=1, lump=.0030, dents=14, dent=.0030, dr=.012, seed=6)
    paint(cr, lambda p: tuple(c * (.66 + .50 * max(0, min(1, (p.z - .150) / .10)) + .16 * noise.noise(p * 40)) for c in (1.03, 1.0, .90))); cr['min'] = 380
    vs = [(v.co.copy(), v.normal.copy()) for v in cr.data.vertices]; top = [q for q in vs if q[1].z > -.25]
    for i in range(42): p, N = r.choice(top); k = .82 + .30 * max(0, N.z); dab(w, p + N * .0006, N + V((.45, 0, .1)), r.uniform(.0130, .0190), C(r.choice(('#86B04A', '#98C054', '#557F36', '#AECB5E'))), tint=(k, k, k), r=r)
    got = []; front = [q for q in vs if (q[1].y < .1 or q[1].z > .5) and q[1].z > -.55 and q[0].z > .158]; r.shuffle(front)
    for p, N in front:
        if len(got) >= 10: break
        if all((p - q).length > .0290 for q in got): got.append(p)
        else: continue
        N = (N + V((0, -.2, 0))).normalized(); c = p + N * .0050; q = r.uniform(.0098, .0118); t = Euler((r.uniform(-.4, .4), r.uniform(-.4, .4), 0)); turn(w, [(q * .60, -q * .80), (q * 1.0, -q * .05), (q * .74, q * .74), (0, q * .50)], C('#DB3A2A' if len(got) % 5 else '#E9A83A', .5), c, n=7, rot=t, tints=[(.80, .75, .7), (1, 1, 1), (1.1, 1.3, 1.1), (.6, .7, .5)]); e = t.to_matrix(); stick(w, [c + e @ V((0, 0, q * .5)), c + e @ V((.002, 0, q * 1.4))], .0016, C(DWOOD), n=3, cap=None); leaf(w, c + e @ V((0, 0, q * .9)), e @ V((1, -.4, .3)), .0125, .0080, C('#A8CC5C'))
    # an old oar holds it up, with a cushion where they touch
    q0, q1 = V((.050, -.012, 0)), V((.0125, -.006, .1080)); d = (q1 - q0).normalized(); sd = V((1, 0, .3)); stick(b, [q0 + d * .050, q0 + d * .080, q1], [.0062, .0056, .0056], C('#D9B27C'), n=6); fan = [(.0052, .056), (.0125, .044), (.0145, .020), (.0120, .000), (-.0120, .000), (-.0145, .020), (-.0125, .044), (-.0052, .056)]
    X = V((0, 1, 0)).cross(d).normalized()
    for k in (1, -1): slab(b, q0, [(x * k, y) for x, y in fan], .0040, C('#3E8F96', .3), X=X * k, Y=d, bev=.0022); slab(b, q0 + d * .012, [(x * k, y) for x, y in ((.0142, .009), (.0142, 0), (-.0142, 0), (-.0142, .009))], .0046, C('#F1E6D0', .3), X=X * k, Y=d, bev=.001)
    blob(b, q1 + V((-.001, 0, .0035)), (.0180, .0155, .0085), C('#E0533A'), sub=1, rot=(0, -.72, 0), top=(1.12, 1.1, 1.1)); stick(b, [q1 + V((-.010, -.012, .010)), q1 + V((.002, -.018, .004)), q1 + V((.010, -.011, -.004))], .0022, C('#F1E6D0'), n=3)
    # ladder made of two oar looms; it leans in the back
    for s_ in (-1, 1): stick(b, [(-.071 + s_ * .0135, -.048, 0), (-.052 + s_ * .0115, -.028, .085), (-.034 + s_ * .010, -.010, .168)], [.0048, .0044, .0040], C('#C99B62'), n=5, tint=jt(r))
    for i in range(5): t = (i + .7) / 5.5; p = V((-.071 + .037 * t, -.048 + .038 * t, .168 * t)); e = r.uniform(-.0015, .0015); stick(b, [p + V((-.0165, 0, e)), p + V((.0165, 0, -e))], .0038, C('#E0BC84' if i != 3 else '#E0533A'), n=4, tint=jt(r))
    # basket, windfalls, and a hedgehog with an apple of its own
    bx, by = .060, -.052; turn(b, [(.0130, 0), (.0165, .006), (.0160, .0078), (.0185, .0135), (.0180, .0155), (.0198, .0205), (.0172, .0205), (.0165, .0150), (0, .0140)], C('#C08A4C'), (bx, by, 0), n=11, tints=[(.7, .7, .7), (1.05, 1.05, 1.05), (.66, .62, .6), (1.08, 1.05, 1), (.66, .62, .6), (1.12, 1.1, 1.05), (.9, .9, .9), (.6, .55, .5), (.5, .45, .4)]); stick(b, [(bx - .018, by, .019), (bx - .012, by, .036), (bx + .012, by, .036), (bx + .018, by, .019)], .0026, C('#A8743C'), n=4)
    for x, y, z in ((-.007, -.007, .022), (.008, -.005, .022), (-.001, .007, .024)): blob(b, (bx + x, by + y, z), .0084, C('#DB3A2A' if x < .006 else '#E9A83A', .5), sub=1, top=(1.1, 1.2, 1.1))
    with Local(b, at((.012, -.070, 0), .7, .034)):
        blob(b, (0, .10, .30), (.36, .44, .32), C('#7A5A42'), sub=2, r=r, jit=.10, tint=(.72, .7, .68), top=(1.1, 1.08, 1.05)); turn(b, [(.24, 0), (.15, .20), (.045, .36), (0, .38)], C('#E3C49A'), (0, -.24, .24), n=7, rot=(math.pi / 2 + .12, 0, 0)); blob(b, (0, -.62, .22), .065, C(BLACK, 1), sub=1)
        for s_ in (-1, 1): blob(b, (s_ * .115, -.40, .345), .048, C(BLACK, 1), sub=1); blob(b, (s_ * .20, -.22, .46), (.075, .05, .075), C('#C9A27C'), sub=1); blob(b, (s_ * .17, -.20, .05), (.08, .10, .06), C('#C9A27C'), sub=1)
        for i in range(9): a = r.uniform(0, TAU); e = r.uniform(.15, 1.3); d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); p = V((d.x * .34, .12 + d.y * .42, .30 + d.z * .30)); stick(b, [p, p + (d + V((0, .5, .1))).normalized() * .15], [.05, .008], C('#4E382A'), n=3, cap=None) if d.y > -.45 else None
        blob(b, (.02, .10, .74), .235, C('#DB3A2A', .5), sub=1, top=(1.1, 1.25, 1.1)); stick(b, [(.02, .10, .9), (.06, .10, 1.04)], .035, C(DWOOD), n=3)
    tuft(b, (-.068, .034, 0), .018, r, 6, flower='#F6F1E6')
    return make('appleTree', {'body': (None, [b]), 'crown': (piv, [cr, w])}, 2200, warp=bent(wob=.003, seed=106))


# ================================================================ by Hobb's yard
OAR = [(.0050, .052), (.0115, .042), (.0140, .022), (.0118, .000), (-.0118, .000), (-.0140, .022), (-.0115, .042), (-.0050, .052)]


def oar(b, p, q, col, r_=.0052, k=1.0, face=(0, -1, .3), shaft='#DDB67C', band='#F4EAD6'):
    """an oar with its blade at p and its grip at q; face: the way the flat of the blade looks"""
    p, q = V(p), V(q); d = (q - p).normalized(); N = V(face); N = (N - d * N.dot(d)).normalized(); X = d.cross(N); stick(b, [p + d * .044 * k, p + d * .07 * k, q], [r_ * 1.15, r_, r_ * .95], C(shaft), n=6)
    for s_ in (1, -1):
        slab(b, p, [(x * k * s_, y * k) for x, y in OAR], .0036 * k, C(col, .3), X=X * s_, Y=d, bev=.0020 * k)
        if band: slab(b, p + d * .010 * k, [(x * k * s_, y * k) for x, y in ((.0136, .009), (.0128, 0), (-.0128, 0), (-.0136, .009))], .0043 * k, C(band, .3), X=X * s_, Y=d, bev=.0008)


def slide():
    r = random.Random(107); b = Bag('sl'); bx, by = -.050, .020; ht = .108
    # the barrel, big enough to stand on
    n = 13
    for i in range(n):
        a0, a1 = TAU * (i + .03) / n, TAU * (i + .97) / n; vs, tt = [], []; t = jt(r, .10)
        for q, z, c in ((.0400, 0, .7), (.0470, .030, .95), (.0490, .058, 1), (.0465, .086, 1.03), (.0405, ht + r.uniform(-.001, .002), 1.12), (.0365, ht - .001, 1.0)):
            for a, e in ((a0, -.0009), ((a0 + a1) / 2, .0012), (a1, -.0009)): vs.append((bx + (q + e) * math.cos(a), by + (q + e) * math.sin(a), z)); tt.append(tuple(c * k for k in t))
        b.add(vs, [(j * 3 + k, j * 3 + k + 1, j * 3 + k + 4, j * 3 + k + 3) for j in range(5) for k in range(2)], C(('#B5824E', '#A67444', '#C4935C')[i % 3]), tt)
    turn(b, [(.0380, ht - .005), (0, ht - .004)], C('#D9B27C'), (bx, by, 0), n=12); turn(b, [(.0395, .001), (.0475, .058), (.0395, ht - .004)], C(DWOOD), (bx, by, 0), n=12, tint=(.5, .5, .5))
    for z, q in ((.016, .0455), (.036, .0496), (.080, .0494), (.097, .0452)): turn(b, [(q - .0006, -.0042), (q + .0026, 0), (q - .0006, .0044)], C('#3E8792', .4), (bx, by, z), n=13, ph=math.pi / 13)
    # rungs nailed up the front, and a keg to start from
    for i, z in enumerate((.036, .058, .080)): a = At(bx - .010, by - .0480 + .001 * abs(i - 1), z, -.20, 0); stick(b, [a(-.0165, r.uniform(-.0015, .0015), .003), a(.0165, r.uniform(-.0015, .0015), .003)], .0046, C(('#E4BE84', '#D8432F', '#E4BE84')[i], .2), n=5, tint=jt(r))
    barrel(b, (-.060, -.054, 0), .0250, '#C9A066', '#D8432F', n=9, r=r); turn(b, [(.0100, .0268), (0, .0275)], C('#C9A066'), (-.060, -.054, 0), n=9, tint=(1.1, 1.1, 1.1))
    # the chute: a polished plank between two halves of a mast
    P = [V(p) for p in ((-.022, .006, .1085), (-.008, -.002, .1060), (.012, -.0135, .0860), (.031, -.0245, .0560), (.049, -.0350, .0290), (.066, -.0450, .0140), (.084, -.0555, .0095))]; L = V((.49, .87, 0)); w = .0185
    prof = lambda j: (P[min(6, j + 1)] - P[max(0, j - 1)]).normalized(); up = lambda j: prof(j).cross(L).normalized() * (1 if prof(j).cross(L).z > 0 else -1)
    sheet(b, [[P[j] + L * w * u + up(j) * (.0018 * abs(u)) for u in (1, .33, -.33, -1)][::-1] for j in range(7)], C('#F0C27A', .75), th=.0050, tint=[tuple(k * q for q in (1, 1, 1)) for j in range(7) for k in (.92, 1.06, 1.0, .94)], edge=True)
    for s_ in (-1, 1):
        for j in range(6):
            p, q = [P[k] + L * s_ * (w + .0035) + up(k) * .0042 for k in (j, j + 1)]; c = '#F4EAD6' if (j + (s_ > 0)) % 3 else '#D8432F'; stick(b, [p, q], [.0066 * (1.15 if j == 0 else 1), .0066 * (1.2 if j == 5 else 1)], C(c, .3), n=6, cap=.5 if j in (0, 5) else None, tint=jt(r, .04))
        e = P[0] + L * s_ * (w + .0035); stick(b, [e + V((-.004, .002, -.004)), e + V((-.006, .003, .030))], [.0050, .0042], C('#3E8792', .3), n=5, cap=None); blob(b, e + V((-.006, .003, .034)), .0078, C('#EDB53C', .4), sub=2, top=(1.1, 1.1, 1.1))
    m = P[3] - up(3) * .004
    for s_ in (-1, 1): stick(b, [m + L * s_ * .017 + V((0, 0, .004)), V((m.x, m.y, 0)) - L * s_ * .015 + V((.004, 0, 0))], .0044, C('#8A6446'), n=5, tint=jt(r))
    # the mast that lost its other half keeps the flag
    top = V((-.084, .048, .1960)); stick(b, [(-.088, .053, 0), (-.0855, .050, .10), top], [.0082, .0070, .0056], C('#F4EAD6', .2), n=7); [stick(b, [V((-.088, .053, 0)).lerp(top, t), V((-.088, .053, 0)).lerp(top, t + .075)], .0088 - .0022 * t, C('#D8432F', .3), n=7) for t in (.28, .52, .76)]; blob(b, top + V((0, 0, .003)), .0092, C('#EDB53C', .5), sub=2, top=(1.1, 1.1, 1.1))
    fl = lambda u, v: top + V((.006 + .050 * u, -.004 * math.sin(u * 5) - .012 * u, -.0060 - .024 * (v * (1 - .80 * u) + .40 * u) + .003 * math.sin(u * 6)))
    for k, c in ((0, '#3E8792'), (.5, '#EDB53C')): sheet(b, [[fl(i / 4, k), fl(i / 4, k + .5)] for i in range(5)], C(c), th=.0014, edge=False)
    # one starfish going down, arms up
    q = P[2].lerp(P[3], .55); star(b, q + up(3) * .0028, .0225, up(3), -prof(3) + L * .10, '#E8563E', r=r, t=.0075, curl=.10)
    # a rope mat to land on
    turn(b, [(.0175, 0), (.0175, .0045), (.0135, .0056), (.0125, .0044), (.0085, .0058), (.0072, .0046), (0, .0056)], C('#D2B27C'), (.0845, -.0560, 0), n=11, tints=[(.7, .68, .64), (1, 1, 1), (1.1, 1.08, 1.05), (.68, .64, .6), (1.1, 1.08, 1.05), (.68, .64, .6), (1.1, 1.08, 1.05)])
    tuft(b, (-.010, .060, 0), .020, r, 7, flower='#F6F1E6'); tuft(b, (-.096, .012, 0), .018, r, 6)
    for x, y, q in ((-.072, .072, .0110), (-.100, .046, .0090), (.030, .010, .0080)): rock(b, (x, y, q * .4), (q, q * .8, q * .7), r, r.choice(('#A9A498', '#8A929A')), sub=1)
    return make('slide', [b], 2200, warp=bent(wob=.0016, seed=107))


def seesaw():
    """plank: tilts left and right about the barrel, up to a quarter of a radian; level at rest"""
    r = random.Random(108); b, w = Bag('se'), Bag('sew'); pz = .0600
    # the barrel, on its side, held by two stones
    n = 11; R = .0268
    for i in range(n):
        a0, a1 = TAU * (i + .03) / n, TAU * (i + .97) / n; vs, tt = [], []; t = jt(r, .10)
        for q, y, c in ((.80, -.0370, 1.1), (.86, -.0365, 1.1), (1.0, -.014, 1), (1.03, 0, 1), (1.0, .014, .98), (.86, .0365, .9), (.80, .0370, .9)):
            for a, e in ((a0, -.0008), ((a0 + a1) / 2, .0010), (a1, -.0008)): vs.append(((q * R + e) * math.cos(a), y, R * 1.02 + (q * R + e) * math.sin(a))); tt.append(tuple(c * k for k in t))
        b.add(vs, [(j * 3 + k + 3, j * 3 + k + 4, j * 3 + k + 1, j * 3 + k) for j in range(6) for k in range(2)], C(('#B5824E', '#A67444', '#C4935C')[i % 3]), tt)
    for y in (-.030, -.016, .016, .030): q = R * (.93 if abs(y) > .02 else 1.03); turn(b, [(q - .0002, -.0036), (q + .0026, 0), (q - .0002, .0036)], C('#D8432F', .4), (0, y, R * 1.02), n=11, rot=(math.pi / 2, 0, 0), ph=math.pi / 11)
    for s_ in (-1, 1): b.add([V((math.cos(TAU * i / 11) * R * .82, s_ * .0340, R * 1.02 + math.sin(TAU * i / 11) * R * .82)) for i in range(11)], [tuple(range(11))], C('#D9B27C'), (.95, .93, .9), V((0, s_, 0)))
    for x in (-.0085, .0045): stick(b, [(x, -.0345, R * .36), (x + .001, -.0345, R * 1.70)], .0010, C('#7A5434'), n=3)
    turn(b, [(.0044, 0), (.0040, .004), (0, .0045)], C('#7A5434'), (.012, -.0345, R * .80), n=7, rot=(math.pi / 2, 0, 0))
    for x, y, q in ((-.030, -.018, .0120), (.031, -.012, .0125), (-.029, .022, .0110), (.030, .022, .0115)): rock(b, (x, y, q * .45), (q, q * .95, q * .72), r, r.choice(('#A9A498', '#8A929A', '#C0B69C')), sub=1)
    # an oar with room for two
    O = V((0, 0, pz)); T = .0080; pts = [(-.0960, -.0085), (-.0880, -.0140), (-.030, -.0130), (.020, -.0125), (.050, -.0140), (.074, -.0215), (.092, -.0205), (.0980, -.0120), (.0985, .010), (.093, .0200), (.074, .0215), (.050, .0140), (.020, .0130), (-.030, .0125), (-.0880, .0140), (-.0965, .0080)]
    slab(w, O - V((0, 0, .004)), pts, T, C('#E4BE84', .3), X=(1, 0, 0), Y=(0, 1, 0), mid=True, bev=.0018, tint=[(.82, .8, .78)] * 16 + [(1, 1, 1)] * 32); w.add([O + V((x, y, -.004)) for x, y in pts], [tuple(range(16))], C('#E4BE84', .3), (.72, .68, .64), V((0, 0, -1)))
    bl = [(.0560, -.0150), (.074, -.0212), (.092, -.0203), (.0978, -.0120), (.0983, .010), (.093, .0198), (.074, .0212), (.0560, .0150)]; slab(w, O - V((0, 0, .0050)), bl, T + .0022, C('#3E8792', .3), X=(1, 0, 0), Y=(0, 1, 0), bev=.0018, mid=True)
    for y in (-.0085, .0085): stick(w, [O + V((-.009, y * 1.75, -.002)), O + V((-.006, y * 1.4, .0065)), O + V((.006, y * 1.4, .0065)), O + V((.009, y * 1.75, -.002))], .0030, C(ROPE), n=4)
    stick(w, [O + V((0, -.0170, .000)), O + V((.001, -.012, .0070)), O + V((0, .012, .0070)), O + V((-.001, .0170, .000))], .0034, C(ROPE), n=4)
    for s_, c in ((-1, '#D8432F'), (1, '#EDB53C')):       # half a buoy each, and something to hold on to
        p = O + V((s_ * .0745, 0, .0050)); turn(w, [(.0165, -.002), (.0182, .003), (.0178, .0062)], C(c, .4), p, n=11, tints=[(.8, .78, .76), (1, 1, 1), (1, 1, 1)]); turn(w, [(.0181, .0058), (.0166, .0108), (.0150, .0126)], C('#F6F1E6', .4), p, n=11); turn(w, [(.0156, .0120), (.0090, .0166), (0, .0176)], C(c, .4), p, n=11, tints=[(1, 1, 1), (1.08, 1.06, 1.05), (1.1, 1.1, 1.1)])
        h = O + V((s_ * .0460, 0, .003)); stick(w, [h, h + V((s_ * .002, 0, .0270))], .0040, C('#F4EAD6', .3), n=5, cap=None); stick(w, [h + V((s_ * .002, -.0155, .0265)), h + V((s_ * .002, .0155, .0275))], .0044, C(c, .4), n=5)
    # the snail has been waiting for somebody heavier
    snail(w, O + V((-.0760, .001, .0215)), .031, -1.45 + math.pi, '#4E98C4')
    for x, y, a in ((-.079, -.002, .024), (.080, .002, .024)): slab(b, (x, y, 0), [(a * math.cos(TAU * i / 10) * r.uniform(.85, 1.05), a * .75 * math.sin(TAU * i / 10) * r.uniform(.85, 1.05)) for i in range(10)], .0016, C('#B08A5C'), X=(1, 0, 0), Y=(0, 1, 0), tint=(.95, .95, .95))
    tuft(b, (-.052, .032, 0), .018, r, 7, flower='#F0A0B4'); tuft(b, (.054, -.034, 0), .017, r, 6, flower='#F6F1E6'); tuft(b, (.010, .050, 0), .016, r, 6)
    return make('seesaw', {'body': (None, [b]), 'plank': (tuple(O), [w])}, 2000, warp=bent(wob=.0010, seed=108))


def sandBoat():
    r = random.Random(109); b = Bag('sb'); A = 1.02; M = at((.004, .010, .0075), A, 1, (0, -.15)); sand, wet = C('#EFD39C'), C('#DDB576'); I = M.to_3x3()
    L_, H_ = .188, .044; P = hull(b, L_, .104, H_, ['#D8553A', '#F4EAD6', '#3E95A0'], inner='#C99B62', M=M, n=9, strakes=3, gun='#EBCB92', gr=.0066, r=r, stern=.78, floor=.60)
    ss = (.045, .14, .28, .44, .60, .76, .90, .985); bump = lambda x, y: .0055 * noise.noise(V((x * 45, y * 45, 3))) + .0100 * (1 - (x / .05) ** 2)
    rows, tt = [], []
    for s in ss:
        x, y, z = P(s, .88); x = max(.002, x - .0050); row = []
        for u in (-1, -.5, 0, .5, 1): e = bump(u * x, y); row.append(M @ V((u * x, y, H_ * .88 + (e if abs(u) < 1 else -.001) + (z - H_ * .88) * .55 * (s < .2)))); tt.append((.90, .88, .86) if abs(u) == 1 else (1.03, 1.02, 1.0))
        rows.append(row)
    sheet(b, rows, sand, th=.001, tint=tt, edge=False)
    z0 = H_ * .88 + .0085
    for y in (-.054,):       # a thwart, just showing
        x = P((y + L_ / 2) / L_, .95)[0]; slab(b, M @ V((0, y, H_ * .88 + .0085)), rect(2 * x, .0150, .002, full=True), .0042, C('#C99B62'), X=I @ V((1, 0, 0)), Y=I @ V((0, 1, 0)), tint=jt(r))
    # the castle: turrets out of a bucket
    def turret(x, y, h, q, n=9, m=5):
        p = M @ V((x, y, z0 - .004)); turn(b, [(q * 1.18, 0), (q * 1.02, h * .5), (q * .92, h * .86), (q * 1.06, h * .90), (q * 1.04, h), (0, h * .985)], wet, p, n=n, r=r, jit=.02, tints=[(.86, .84, .82), (1, 1, 1), (.88, .86, .84), (1.06, 1.05, 1.03), (1.12, 1.1, 1.06), (.92, .9, .88)])
        for i in range(m): a = TAU * i / m + .4; cube(b, p + V((math.cos(a) * q * .80, math.sin(a) * q * .80, h - .001)), q * .46, .0075, '#E9C68E', X=(math.cos(a), math.sin(a), 0), Y=(-math.sin(a), math.cos(a), 0), tint=jt(r, .06))
        return p + V((0, 0, h))
    k1 = turret(.004, .034, .0430, .0215, 10, 6); turret(-.0270, .0440, .0300, .0125, 8, 4); turret(.0320, .0140, .0290, .0125, 8, 4)
    # the door is a shell; it is not quite shut
    F = V((-.05, -1, 0)).normalized(); X = V((-F.y, F.x, 0)); c0 = M @ V((.004, .034, z0 - .004)); dp = c0 + F * .0232; slab(b, dp + V((0, 0, .002)) - F * .001, arch(.0210, .0250, 6), .0030, C('#3A2618'), X=X, Y=FZ); [eye(b, dp + X * (q * .0042 - .0022) + V((0, 0, .0170)) + F * .0022, .0037, F + V((0, 0, .3))) for q in (-1, 1)]
    scallop(b, frm(dp + X * .0105 + F * .0060 + V((0, 0, .0135)), F * .85 + X * .55, (0, 0, -1)), .0145, .0046, '#F0887C', ribs=5, rings=2)
    # flag, buckets, spade
    t = k1 + V((0, 0, .0265)); stick(b, [k1 - V((0, 0, .003)), t], .0022, C(DWOOD), n=4, cap=None); fl = lambda u, v: t + V((.002 + .0240 * u, -.004 * u - .003 * math.sin(u * 5), -.0010 - .0150 * (v * (1 - .85 * u) + .42 * u)));  sheet(b, [[fl(i / 3, 0), fl(i / 3, 1)] for i in range(4)], C('#D8432F'), th=.0014, edge=False); blob(b, t, .0032, C('#EDB53C', .5), sub=0)
    q = M @ V((.006, -.032, z0 - .001)); turn(b, [(.0108, -.002), (.0098, .001), (.0140, .0185), (.0154, .0190), (.0152, .0212), (.0128, .0208), (0, .0165)], C('#D8432F', .4), q, n=10, rot=(.12, .10, 0), tints=[(.8, .8, .8)] + [(1, 1, 1)] * 2 + [(1.12, 1.1, 1.1)] * 2 + [(.8, .75, .75), (.5, .4, .4)]); blob(b, q + V((.0015, -.002, .0185)), (.0115, .0115, .0060), sand, sub=1, r=r); stick(b, [q + V((-.0145, 0, .020)), q + V((-.0120, -.0140, .0150)), q + V((.0060, -.0165, .0135)), q + V((.0170, 0, .0190))], .0018, C('#F4EAD6'), n=3)
    q = M @ V((-.0310, -.024, z0 - .004)); d = V((-.26, -.10, 1)).normalized(); stick(b, [q + d * .004, q + d * .034], .0030, C('#E4BE84'), n=5, cap=None); stick(b, [q + d * .035 + V((-.0065, .002, 0)), q + d * .035 + V((.0065, -.002, 0))], .0034, C('#D8432F', .4), n=4); slab(b, q - d * .006, [(-.0065, .012), (-.0070, .001), (0, -.004), (.0070, .001), (.0065, .012)][::-1], .0030, C('#4E98C4', .4), X=(1, -.2, 0), Y=d)
    # it stands on two bits of driftwood; what spilled stays spilled; one oar out in case
    for y in (-.045, .050): p = M @ V((0, y, 0)); e = I @ V((1, 0, 0)); stick(b, [V((p.x, p.y, .006)) - e * .036, V((p.x, p.y, .0055)) + e * .034], [.0070, .0062], C('#8A6446'), n=5, tint=jt(r))
    turn(b, [(.0300, 0), (.0200, .0045), (.0080, .0085), (0, .0092)], sand, (-.058, -.056, 0), n=11, r=r, jit=.10, tints=[(.92, .9, .88), (1, 1, 1), (1.05, 1.04, 1.02), (1.05, 1.04, 1.02)]); star(b, (-.060, -.060, .0062), .0130, (-.1, -.35, 1), (.3, 1, .3), '#E8563E', r=r)
    oar(b, (.046, -.070, .003), (.020, .034, .066), '#D8432F', r_=.0046, k=.92, face=(.2, -1, .6))
    tuft(b, (-.074, .040, 0), .020, r, 7, flower='#F0A0B4'); tuft(b, (.078, .016, 0), .017, r, 6)
    return make('sandBoat', [b], 2200, warp=bent(wob=.0016, seed=109))


# ================================================================ the lookout
def telescope():
    """tube: yaws slowly, left and right, about the tripod head"""
    r = random.Random(110); b, w = Bag('te'), Bag('tet'); hd = V((-.004, 0, .0960)); br = C(BRASS, .75)
    # three oars, blades down
    for a, c, l in ((-2.25, '#D8432F', .054), (-.62, '#3E95A0', .055), (1.45, '#EDB53C', .050)): d = V((math.cos(a), math.sin(a), 0)); oar(b, V((hd.x, hd.y, 0)) + d * l + V((0, 0, .001)), hd + d * .006 + V((0, 0, .002)), c, r_=.0056, k=.86, face=d + V((0, 0, .5)))
    for k, z in enumerate((.0830, .0880)): turn(b, [(.0125, -.0034), (.0150, 0), (.0118, .0034)], C(ROPE), (hd.x, hd.y, z), n=9, rot=(.05 * k, -.06, 0), tint=(1.05 - .1 * k,) * 3)
    turn(b, [(.0125, .0915), (.0140, .0950), (.0110, .0985), (0, .0990)], br, (hd.x, hd.y, 0), n=10, tints=[(.75, .72, .7), (1, 1, 1), (1.1, 1.1, 1.1), (1.1, 1.1, 1.1)])
    ring_ = [V((hd.x, hd.y, .0400)) + V((math.cos(TAU * i / 3 - 2.25), math.sin(TAU * i / 3 - 2.25), 0)) * .029 for i in range(4)]; stick(b, [ring_[0], ring_[1], ring_[2], ring_[0]], .0024, C(ROPE), n=3)
    # the tube, up and out to sea
    D = V((-.70, -.62, .40)).normalized(); O = hd + V((0, 0, .0230)); T = frm(O, D, (0, 0, 1)); tl = [(1, 1, 1)] * 20
    def tb(prof, c, n=11, tints=None):
        with Local(w, T): turn(w, prof, c, n=n, tints=tints)
    tb([(.0066, -.0660), (.0105, -.0650), (.0110, -.0600), (.0078, -.0570), (.0088, -.0400)], C('#3A2C28', .5), 9); tb([(0, -.0640), (.0068, -.0655)], C('#8FC4D8', .95), 9)
    tb([(.0092, -.0460), (.0118, -.0450), (.0122, -.0410), (.0106, -.0390), (.0112, -.0180)], br, tints=[(.8, .76, .7), (1.1, 1.1, 1.05), (1.1, 1.1, 1.05), (.88, .84, .8), (1, 1, 1)])
    tb([(.0118, -.0200), (.0158, -.0185), (.0160, -.0140), (.0140, -.0125)], br, tints=[(.8, .76, .7), (1.12, 1.12, 1.05), (1.12, 1.12, 1.05), (.85, .8, .76)]); tb([(.0142, -.0130), (.0150, .0060), (.0158, .0260)], C('#2F6E7C', .4)); 
    for z in (-.004, .008): tb([(.0146 + z * .05, z - .0014), (.0164 + z * .05, z), (.0146 + z * .05, z + .0014)], C('#E4BE84'))
    tb([(.0155, .0240), (.0192, .0260), (.0196, .0310), (.0178, .0330), (.0205, .0560), (.0236, .0575), (.0238, .0625), (.0200, .0628), (.0186, .0560)], br, 13, [(.8, .76, .7), (1.12, 1.12, 1.05), (1.12, 1.12, 1.05), (.86, .82, .78), (1, 1, 1), (1.15, 1.15, 1.08), (1.15, 1.15, 1.08), (.8, .76, .7), (.4, .38, .36)]); tb([(.0190, .0575), (.0120, .0605), (0, .0615)], C('#9AD2E4', .95), 13, [(.6, .75, .85), (1, 1, 1), (1.25, 1.15, 1.1)])
    with Local(w, T): stick(w, [(0, .0205, -.020), (0, .0215, .012)], .0046, br, n=6); [stick(w, [(0, .012, z), (0, .0205, z)], .0022, br, n=3, cap=None) for z in (-.014, .008)]; turn(w, [(.0060, .010), (.0066, .016), (.0050, .016), (0, .0145)], C('#3A2C28', .5), (0, .0215, 0), n=7)
    X = D.cross(FZ).normalized()
    for s_ in (-1, 1): stick(w, [hd + V((0, 0, .001)), hd + X * s_ * .0175 + V((0, 0, .008)), O + X * s_ * .0178], [.0052, .0048, .0044], C('#8A4A2E'), n=5); q = O + X * s_ * .0205; blob(w, q, .0060, br, sub=1, top=(1.12, 1.1, 1.05))
    # a step, a smaller step, and a step
    crate(b, (.047, .030, 0), .042, .034, .0300, '#C99B62', .22, r); slab(b, (.047, .030, .0305), rect(.045, .037, .003, full=True), .0036, C('#D8432F', .2), X=(1, .22, 0), Y=(-.22, 1, 0), tint=jt(r)); slab(b, (.0600, -.0060, 0), rect(.030, .021, .003, full=True), .0140, C('#C4603A'), X=(1, .1, 0), Y=(-.1, 1, 0), mid=True, bev=.002, tint=jt(r)); 
    p = V((.0560, -.0350, 0)); turn(b, [(.0125, 0), (.0100, .0045), (.0055, .0078), (0, .0084)], C('#E9DDC2', .3), p, n=10, r=r, jit=.05, tints=[(.75, .72, .7), (1.05, 1, .95), (.82, .76, .72), (1.1, 1.08, 1.05)]); crab(b, p + V((0, 0, .0075)), .0200, -.5, '#E2583E', r, up=True)
    tuft(b, (-.056, .022, 0), .019, r, 7, flower='#F6F1E6'); tuft(b, (.010, -.054, 0), .016, r, 6)
    for x, y, q in ((-.020, .050, .0100), (-.062, -.006, .0085)): rock(b, (x, y, q * .4), (q, q * .8, q * .7), r, '#A9A498', sub=1)
    return make('telescope', {'body': (None, [b]), 'tube': (tuple(hd), [w])}, 2200, warp=bent(wob=.0012, seed=110))


def windHarp():
    """chimes: sway from the crossing of the ribs"""
    r = random.Random(111); b, w = Bag('wh'), Bag('whc'); bone = C('#F0E4CC', .3)
    ribs = []
    for s_, y0, top in ((-1, .004, (.0240, -.004, .2380)), (1, -.004, (-.0210, .005, .2330))):
        pts = [V(p) for p in ((s_ * .0560, y0, -.002), (s_ * .0720, y0, .045), (s_ * .0755, y0, .095), (s_ * .0635, y0, .148), (s_ * .0350, y0 * .8, .194), (s_ * .0040, y0 * 1.2, .2200), top)]; ribs.append(pts); rad = [.0135, .0118, .0110, .0104, .0094, .0076, .0030]
        stick(b, pts, rad, bone, n=8, per=2, flat=.80, tint=[tuple(c * k for c in (1, 1, 1)) for i in range(13) for k in (((.80, 1.0) if i < 2 else (.96, 1.04))[(j // 2) % 2] for j in range(8))] + [(1, 1, 1)] * 2)
    X0 = V((.0005, 0, .2195))
    for k in range(3): a = .5 - .5 * k; stick(b, [X0 + V((-.013, 0, -.006 + .006 * k)), X0 + V((-.004, -.0115, -.003 + .003 * k)), X0 + V((.006, -.0115, .001 + .001 * k)), X0 + V((.013, 0, .005 - .004 * k)), X0 + V((.004, .0115, .002)), X0 + V((-.008, .0115, -.001))], .0036, C(ROPE), n=4, loop=False, tint=jt(r))
    # a driftwood sound box, and the wires
    stick(b, [(-.0800, .002, .0330), (-.030, .001, .0290), (.030, .003, .0310), (.0800, .001, .0350)], [.0085, .0100, .0098, .0080], C('#A98458'), n=7, per=2)
    for s_ in (-1, 1):
        for k in range(2): stick(b, [(s_ * .0720 - .012, -.0065, .024 + .012 * k), (s_ * .0720, -.0160, .030 + .002 * k), (s_ * .0720 + .012, -.0065, .040 - .012 * k)], .0034, C(ROPE), n=4, tint=jt(r))
    for i, x in enumerate((-.0520, -.0350, -.0175, 0, .0175, .0350, .0520)):
        t = abs(x); z1 = .2150 - 7.2 * t ** 1.95 * 1.6 if t > .001 else .2140; z1 = .2145 - (t / .0755) ** 2.1 * .118; stick(b, [(x, .003, .0380), (x * 1.0, .004, z1)], .0015, C('#E0A94A', .8), n=3, cap=None); blob(b, (x, .000, .0390), (.0042, .0042, .0036), C(COPPER, .6), sub=0)
    # what hangs in it
    pv = V((.0005, -.004, .2140)); bar = [pv + V(p) for p in ((-.0430, -.0090, -.0400), (-.012, -.0110, -.0365), (.018, -.0110, -.0380), (.0430, -.0090, -.0350))]; stick(w, bar, [.0050, .0060, .0060, .0046], C('#C9B08A'), n=6)
    for x in (-.0270, .0270): stick(w, [pv, pv + V((x, -.0105, -.0350))], .0019, C(ROPE), n=3, cap=None)
    for i, (x, l, k) in enumerate(((-.0390, .052, 'mussel'), (-.0210, .082, 'scallop'), (.0000, .058, 'glass'), (.0190, .090, 'spoon'), (.0375, .056, 'cockle'))):
        a = pv + V((x, -.0125, -.0390)); e = a + V((r.uniform(-.002, .002) - .003, 0, -l)); stick(w, [a, e], .0017, C(ROPE), n=3, cap=None); h = a.lerp(e, .45); blob(w, h, (.0050, .0050, .0056), C(('#F6F1E6', '#4E98C4', '#D8432F', '#EDB53C', '#7FB6A6')[i], .5), sub=1)
        if k == 'scallop': scallop(w, frm(e + V((0, 0, -.012)), (.2, -1, .1), (0, 0, 1)), .0190, .0056, '#F0887C', ribs=6, rings=2)
        elif k == 'cockle': scallop(w, frm(e + V((0, 0, -.009)), (-.3, -1, .1), (.1, 0, 1)), .0150, .0052, '#F3C878', ribs=5, rings=2)
        elif k == 'mussel': blob(w, e + V((0, 0, -.012)), (.0094, .0056, .0170), C('#3F5690', .6), sub=2, rot=(0, .25, .2), top=(1.5, 1.45, 1.4)); 
        elif k == 'glass': blob(w, e + V((0, 0, -.009)), (.0106, .0062, .0126), C('#6FC2A4', .8), sub=1, r=r, jit=.10, top=(1.2, 1.15, 1.15))
        else: stick(w, [e + V((0, 0, .004)), e + V((0, -.001, -.020))], [.0026, .0021], C('#C9D2D8', .8), n=4); blob(w, e + V((0, -.001, -.0290)), (.0104, .0046, .0132), C('#C9D2D8', .8), sub=2, top=(1.1, 1.1, 1.1)); blob(w, e + V((0, -.0040, -.0290)), (.0070, .0016, .0094), C('#A5B4BE', .8), sub=1)
    for s_ in (-1, 1):
        for k, (dx, dy, q) in enumerate(((-.014, -.010, .0130), (.013, -.008, .0140), (.002, .013, .0145), (.002, -.018, .0095))): rock(b, (s_ * .0580 + dx, dy, q * .5), (q, q * .85, q * .75), r, r.choice(('#A9A498', '#8A929A', '#C0B69C', '#7C8792')), sub=1)
    tuft(b, (-.036, -.018, 0), .020, r, 7, flower='#F0A0B4'); tuft(b, (.080, .014, 0), .018, r, 6)
    return make('windHarp', {'body': (None, [b]), 'chimes': (tuple(pv), [w])}, 2200, warp=bent(wob=.0016, seed=111))


def kiteMast():
    """kite: swings and dips from the mast top"""
    r = random.Random(112); b, w = Bag('km'), Bag('kmk'); f0 = V((-.012, .012, 0)); tp = V((-.030, .012, .2060)); m = lambda t: f0.lerp(tp, t) + V((-.004 * math.sin(t * math.pi), 0, 0))
    stick(b, [m(t) for t in (0, .25, .5, .75, 1)], [.0110, .0098, .0086, .0076, .0066], C('#A9784A'), n=8, tint=None)
    for t, c in ((.30, '#F4EAD6'), (.38, '#D8432F'), (.46, '#F4EAD6')): stick(b, [m(t), m(t + .08)], .0112 - .004 * t, C(c, .3), n=8)
    stick(b, [m(.80) + V((-.036, -.006, -.004)), m(.80) + V((0, -.0085, 0)), m(.80) + V((.034, -.006, .005))], [.0040, .0052, .0038], C('#C99B62'), n=5)
    turn(b, [(.0088, -.004), (.0108, 0), (.0086, .005), (0, .0075)], C(BRASS, .7), tp, n=9)
    for s_ in (-1, 1): stick(b, [m(.80) + V((s_ * .032, -.006, 0)), m(.10) + V((s_ * .026, -.004, 0))], .0018, C(ROPE), n=3, cap=None)
    for k in range(4): z = .026 + .0068 * k; turn(b, [(.0118, -.0034), (.0146, 0), (.0116, .0034)], C(ROPE), (f0.x - .001, f0.y, z), n=9, rot=(.06 * (-1) ** k, .05, 0), tint=(1.05 if k % 2 else .9,) * 3)
    # the kite, sewn from whatever sail was left
    K0 = V((.0180, -.0160, .2620)); N = V((-.05, -.90, .50)).normalized(); U = V((-.34, 0, 1)); Y = (U - N * U.dot(N)).normalized(); X = Y.cross(N); Wd, Hu, Hd = .0560, .0520, .0740
    def S(u, v): return K0 + X * u * Wd + Y * (v * (Hu if v > 0 else Hd)) - N * (.0170 * (1 - (abs(u) + abs(v)) ** 1.5))      # u, v in the diamond
    quad = [((0, 1), (1, 0), '#EDB53C'), ((-1, 0), (0, 1), '#D8432F'), ((0, -1), (-1, 0), '#3E95A0'), ((1, 0), (0, -1), '#F4EAD6')]; k = 3
    for A_, B_, c in quad:       # each quarter a small fan of cloth
        rows = [[V((0, 0)).lerp(V((A_[0], A_[1])).lerp(V((B_[0], B_[1])), i / k), j / 3) for i in range(k + 1)] for j in range(4)]; rows[0] = [V((A_[0] * .001 * (1 - i / k) + B_[0] * .001 * i / k, A_[1] * .001 * (1 - i / k) + B_[1] * .001 * i / k)) for i in range(k + 1)]; g_ = [[S(p.x, p.y) for p in q] for q in rows]; e = (g_[1][1] - g_[1][0]).cross(g_[2][0] - g_[1][0]).dot(N); g_ = g_ if e > 0 else [q[::-1] for q in g_]; sheet(w, g_, C(c), th=.0012, edge=False)
    C4 = [(0, 1), (1, 0), (0, -1), (-1, 0)]; stick(w, [S(*p) + N * .001 for p in (*C4, C4[0])], .0026, C('#7A4A2E'), n=4)
    stick(w, [S(0, t) + N * .0018 for t in (1.04, .5, 0, -.5, -1.03)], .0024, C('#C99B62'), n=4); stick(w, [S(t, 0) + N * .0022 for t in (-1.04, -.5, 0, .5, 1.04)], .0024, C('#C99B62'), n=4)
    # a face, because it looked lonely
    for s_, c in ((-1, '#F6F1E6'), (1, '#2F4858')): p = S(s_ * .30, .30) + N * .0014; slab(w, p, circ(.0092, 9), .0030, C(c, .5), X=X, Y=Y); [blob(w, p + X * q * .0028 + N * .0034, .0014, C('#2F2924' if s_ < 0 else '#F6F1E6'), sub=0) for q in (-1, 1)]
    sm = [S(u, v) + N * .0022 for u, v in ((-.40, -.12), (-.26, -.27), (-.06, -.35), (.14, -.34), (.32, -.24), (.42, -.10))]; stick(w, sm, .0025, C('#2F2924'), n=4); [stick(w, [sm[i] + (X * k + Y) * .0032, sm[i] - (X * k + Y) * .0032], .0017, C('#2F2924'), n=3) for i, k in ((0, .5), (5, -.5))]
    e = S(0, -1.0); tail = [e, e + V((.010, -.004, -.016)), e + V((.004, -.008, -.034)), e + V((.016, -.010, -.052)), e + V((.012, -.014, -.072)), e + V((.028, -.016, -.086))]; stick(w, tail, .0021, C(ROPE), n=3, per=2)
    for i, c in enumerate(('#D8432F', '#EDB53C', '#3E95A0', '#F29AA8')):
        p = tail[i + 1]; d = (tail[i + 2 if i < 4 else i + 1] - tail[i]).normalized(); sd = d.cross(V((0, -1, .3))).normalized(); [sheet(w, [[p + d * .0018, p - d * .0018], [p + sd * q * .0085 + d * .0062, p + sd * q * .0085 - d * .0062], [p + sd * q * .0130 + d * .0045, p + sd * q * .0130 - d * .0050]][::1], C(c), th=.0030, edge=False) for q in (-1, 1)]; blob(w, p + V((0, -.001, 0)), .0036, C(c), sub=0, tint=(.8, .8, .8))
    stick(w, [tp + V((0, 0, .004)), tp + V((.012, -.004, .018)), S(0, 0) - N * .002], .0022, C(ROPE), n=3)
    # foot: stones, a coil, a crate of spare tail
    for a, q in ((-2.6, .0155), (-1.7, .0135), (-.6, .0160), (.5, .0145), (1.5, .0150), (2.6, .0140)): rock(b, (f0.x + math.cos(a) * .024, f0.y + math.sin(a) * .023, q * .5), (q, q * .85, q * .75), r, r.choice(('#A9A498', '#8A929A', '#C0B69C', '#7C8792')), sub=1)
    turn(b, [(.0190, 0), (.0205, .004), (.0185, .0076), (.0150, .0088), (.0125, .0060), (.0120, .001)], C('#D2B27C'), (.036, -.034, 0), n=11, tints=[(.7, .68, .64), (1, 1, 1), (.84, .8, .76), (1.1, 1.08, 1.05), (.8, .76, .72), (.5, .48, .44)]); stick(b, [(.053, -.028, .004), (.062, -.040, .003), (.050, -.054, .003), (.034, -.058, .003)], .0034, C('#D2B27C'), n=4, per=2)
    tuft(b, (-.048, -.014, 0), .020, r, 7, flower='#F6F1E6'); tuft(b, (.022, .040, 0), .018, r, 6)
    return make('kiteMast', {'body': (None, [b]), 'kite': (tuple(tp), [w])}, 2200, warp=bent(wob=.0014, seed=112))


# ================================================================ the meadow
def cube(b, p, s, h, col, X=FX, Y=V((0, 1, 0)), tint=None):
    """a small square lump, ten triangles"""
    slab(b, p, [(s / 2, s / 2), (-s / 2, s / 2), (-s / 2, -s / 2), (s / 2, -s / 2)], h, C(col), X=X, Y=Y, bev=s * .12, tint=tint)


def swingTree():
    """swing: back and forth from the branch. crown: sways a little, from the top of the trunk"""
    r = random.Random(113); b, w, c = Bag('st'), Bag('sts'), Bag('stc'); bark = C('#80553A'); G = ('#4F7F4E', '#5F9052', '#447050', '#74A05A')
    tr = [(.0600, .022, -.002), (.0610, .022, .030), (.0700, .020, .080), (.0660, .017, .135), (.0420, .012, .190), (.0080, .008, .235), (-.0220, .006, .268)]; stick(b, tr, [.0270, .0190, .0160, .0148, .0128, .0098, .0060], bark, n=9, per=2, tint=None)
    for a, l in ((.2, .036), (1.4, .034), (2.7, .040), (3.8, .042), (5.1, .036)): stick(b, [(.060 + math.cos(a) * .010, .022 + math.sin(a) * .010, .022), (.060 + math.cos(a) * .024, .022 + math.sin(a) * .023, .008), (.060 + math.cos(a) * l * .98, .022 + math.sin(a) * l * .98, .0005)], [.0115, .0085, .0036], bark, n=5, cap=None)
    br = [(.0620, .016, .140), (.0350, .006, .176), (-.0050, -.004, .1930), (-.0500, -.010, .1960), (-.0820, -.012, .2050)]; stick(b, br, [.0125, .0105, .0094, .0082, .0050], bark, n=7, per=2); stick(b, [(-.060, -.010, .198), (-.072, -.016, .214)], [.0050, .0030], bark, n=4)
    stick(b, [(.0700, .020, .090), (.0850, .022, .118), (.0860, .022, .138)], [.0080, .0066, .0050], bark, n=5)
    # somebody's initials would be lettering; a heart will do
    h = [(0, -.0095), (.0085, .0005), (.0090, .0060), (.0050, .0090), (0, .0055), (-.0050, .0090), (-.0090, .0060), (-.0085, .0005)]; slab(b, V((.0690, .0040, .070)), h, .0022, C('#EBC792'), X=V((1, .10, -.12)), Y=V((.12, .02, 1)), bev=.0014)
    # needles in pads, combed by the wind
    def pad(g, p, q, n, k=0):
        i = len(g.v); blob(g, p, q, C(G[k % 3]), sub=2, r=r, jit=.09, tint=(.60, .68, .64), top=(1.14, 1.12, .98))
        for _ in range(n):
            u = r.uniform(-.15, 1); a = r.uniform(0, TAU); e = math.sqrt(max(0, 1 - u * u)); d = V((e * math.cos(a), e * math.sin(a), u)); N = V((d.x / q[0], d.y / q[1], d.z / q[2])).normalized() + V((-.35, 0, .15)); kk = .78 + .40 * max(0, u); dab(g, V(p) + V((d.x * q[0], d.y * q[1], d.z * q[2])) * .99, N, r.uniform(.0130, .0190), C(r.choice(G)), tint=tuple(kk * v for v in jt(r, .07)), r=r)
    for k, (p, q, n) in enumerate((((.026, .012, .262), (.060, .050, .026), 15), ((-.050, .002, .272), (.050, .044, .023), 14), ((-.006, .010, .306), (.050, .043, .025), 14), ((.012, -.030, .284), (.036, .030, .019), 8))): pad(c, p, q, n, k)
    pad(b, (.0860, .022, .148), (.0270, .026, .017), 7, 1); pad(b, (-.0800, -.014, .222), (.0260, .024, .015), 6, 2)
    for x, y, z in ((.010, -.058, .272), (-.060, -.036, .258), (.044, -.030, .246)): blob(c, (x, y, z), (.0066, .0066, .0090), C('#9A6438'), sub=1, r=r, jit=.06)
    # swing: a plank, two ropes, and boots waiting underneath
    pv = V((-.0400, -.0088, .1950)); z0 = .0460
    for s_ in (-1, 1):
        x = pv.x + s_ * .0195; zt = .1945 + (.0004 if s_ < 0 else -.0005); stick(w, [(x, pv.y, zt), (x + s_ * .0012, pv.y, .12), (x + s_ * .0024, pv.y, z0 - .006)], .0029, C('#DDBE86'), n=4, tint=jt(r, .05)); blob(w, (x + s_ * .0024, pv.y, z0 - .0062), .0052, C('#DDBE86'), sub=0); stick(w, [(x - .0045, pv.y, zt - .010), (x - .005, pv.y - .009, zt + .002), (x, pv.y - .003, zt + .0105), (x + .005, pv.y + .007, zt + .002), (x + .003, pv.y, zt - .010)], .0029, C('#DDBE86'), n=4)
    slab(w, (pv.x, pv.y, z0 - .003), rect(.0620, .0240, .004, full=True), .0072, C('#D8432F', .2), X=(1, 0, .03), Y=(0, 1, 0), mid=True, tint=jt(r, .03)); w.add([V((pv.x + x, pv.y + y, z0 - .003)) for x, y in ((-.030, -.0115), (.030, -.0115), (.030, .0115), (-.030, .0115))], [(3, 2, 1, 0)], C('#D8432F'), (.6, .58, .56), V((0, 0, -1)))
    for x, a, l in ((-.062, .25, 0), (-.041, -.35, .5)):
        with Local(b, at((x, -.058, 0), a, 1, (0, l * .3))): stick(b, [(0, .003, .030), (0, .003, .012), (0, .0010, .0065)], [.0082, .0074, .0080], C('#EDB53C', .55), n=7); blob(b, (0, -.0085, .0052), (.0078, .0120, .0064), C('#EDB53C', .55), sub=1, top=(1.1, 1.1, 1.1)); turn(b, [(.0078, .0282), (.0094, .0300), (.0092, .0326), (.0068, .0326), (0, .027)], C('#F4EAD6', .4), (0, .003, 0), n=7, tints=[(.9, .9, .9), (1, 1, 1), (1.05, 1.05, 1.05), (.5, .45, .42), (.3, .26, .24)])
    slab(b, (-.040, -.012, 0), [(.030 * math.cos(TAU * i / 10) * r.uniform(.9, 1.1), .017 * math.sin(TAU * i / 10) * r.uniform(.9, 1.1)) for i in range(10)], .0016, C('#B08A5C'), X=(1, 0, 0), Y=(0, 1, 0))
    tuft(b, (.030, -.020, 0), .021, r, 7, flower='#F6F1E6'); tuft(b, (-.086, .010, 0), .018, r, 6, flower='#F0A0B4'); tuft(b, (.088, -.006, 0), .017, r, 6)
    for x, y, q in ((.034, .048, .0110), (.088, .046, .0090)): rock(b, (x, y, q * .4), (q, q * .8, q * .7), r, '#A9A498', sub=1)
    return make('swingTree', {'body': (None, [b]), 'swing': (tuple(pv), [w]), 'crown': ((.004, .008, .232), [c])}, 2200, warp=bent(wob=.003, seed=113))


def windPump():
    """fan: turns about the line to the viewer"""
    r = random.Random(114); b, w = Bag('wp'), Bag('wpf'); cx, cy = .006, .016; zt = .2320; wd = '#A98458'
    leg = lambda sx, sy, t: V((cx + sx * (.0440 - .0310 * t), cy + sy * (.0400 - .0280 * t), zt * t)) + V((.0020 * math.sin(t * 9 + sx), 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1): stick(b, [leg(sx, sy, t) for t in (0, .35, .7, 1.0)], [.0070, .0064, .0058, .0052], C(wd), n=6, tint=jt(r))
    for t in (.24, .60):
        q = [leg(sx, sy, t) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [stick(b, [q[i], q[(i + 1) % 4]], .0040, C('#8A6446'), n=4, tint=jt(r), cap=None) for i in range(4)]
    for (sx, sy), (tx, ty) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((-1, 1), (-1, -1))): stick(b, [leg(sx, sy, .27), leg(tx, ty, .58)], .0034, C('#8A6446'), n=4, tint=jt(r), cap=None); stick(b, [leg(tx, ty, .27), leg(sx, sy, .58)], .0034, C('#8A6446'), n=4, tint=jt(r), cap=None)
    turn(b, [(.0200, zt - .002), (.0260, zt), (.0255, zt + .0060), (0, zt + .0066)], C('#C99B62'), (cx, cy, 0), n=9, r=r, jit=.03)
    # the head is a keg, the tail is a herring
    hb = V((cx, -.0160, .2620)); turn(b, [(0, -.026), (.0130, -.0255), (.0165, -.010), (.0165, .008), (.0130, .022), (0, .0225)], C('#D8553A', .3), (cx, cy - .002, hb.z), n=9, rot=(math.pi / 2, 0, 0), tints=[(.8, .8, .8)] * 2 + [(1, 1, 1)] * 2 + [(1.05, 1.05, 1.05)] * 2)
    for y in (-.012, .012): turn(b, [(.0160, -.0026), (.0180, 0), (.0160, .0026)], C('#2F4858', .4), (cx, cy - .002 + y, hb.z), n=9, rot=(math.pi / 2, 0, 0))
    stick(b, [(cx, cy + .018, hb.z), (cx - .002, cy + .050, hb.z + .006)], .0040, C(wd), n=5, cap=None); F = V((cx - .003, cy + .066, hb.z + .009))
    for k in (1, -1): slab(b, F, [(x * k, y) for x, y in ((-.030, .002), (-.018, .014), (.004, .015), (.016, .006), (.030, .018), (.026, .001), (.031, -.013), (.016, -.004), (.002, -.013), (-.018, -.011))], .0036, C('#5FA0C4', .4), X=(0, k, 0), Y=FZ, bev=.0016, tint=[(1, 1, 1)] * 10 + [(1.1, 1.1, 1.1)] * 4 + [(.95, .95, .95)] * 6); eye(b, F + V((k * .0034, -.0190, .0045)), .0034, (k, -.2, 0))
    # sails: whatever cloth there was
    turn(w, [(0, -.004), (.0130, -.003), (.0145, .003), (.0100, .0085), (0, .0105)], C(BRASS, .7), hb, n=10, rot=(math.pi / 2, 0, 0), tints=[(.7, .7, .7), (.9, .9, .9), (1, 1, 1), (1.1, 1.1, 1.1), (1.15, 1.15, 1.1)]); tips = []
    for i, (c, e) in enumerate((('#F4EAD6', 'stripe'), ('#EDB53C', 'patch'), ('#3E95A0', None), ('#F4EAD6', 'patch'), ('#D8553A', 'dots'), ('#EFA0AC', None))):
        a = TAU * i / 6 + .26; d = V((math.cos(a), 0, math.sin(a))); t = V((-d.z, 0, d.x)); k = r.uniform(.97, 1.03); O = hb + V((0, -.0030, 0)); stick(w, [O + d * .008, O + d * .0915 * k], [.0036, .0028], C('#8A5A38'), n=4, tint=jt(r)); tips.append(O + d * .0880 * k + V((0, -.0005, 0)))
        S = lambda u, v, d=d, t=t, k=k, O=O: O + d * (.0200 + .0660 * v * k) + t * (.0020 + (.0220 + .0270 * v) * u) + V((0, .0012 + .0125 * u * (.7 + .5 * v) + .0035 * math.sin(math.pi * u) * math.sin(math.pi * v), 0))
        g = [[S(u, v) for u in (0, .5, 1)] for v in (0, .33, .67, 1)]; nrm = (g[1][1] - g[1][0]).cross(g[2][0] - g[1][0]); g = g if nrm.y < 0 else [q[::-1] for q in g]; tn = jt(r, .05); sheet(w, g, C(c), th=.0014, edge=False, tint=[tuple(q * (.92 + .10 * (j % 2 if e != 'stripe' else 1)) for q in tn) for j in range(12)])
        P_ = lambda u, v: S(u, v) + V((0, -.0014, 0))
        if e == 'stripe':
            for v0 in (.10, .42, .74): q = [[P_(u, v) for u in (.03, .5, .97)] for v in (v0, v0 + .15)]; q = q if (q[0][1] - q[0][0]).cross(q[1][0] - q[0][0]).y < 0 else [z[::-1] for z in q]; sheet(w, q, C('#4E98C4'), th=.0010, edge=False)
        elif e == 'patch': q = P_(.52, .60); slab(w, q, rect(.0150, .0140, .002, full=True), .0018, C('#D8553A' if i == 1 else '#7FB28A'), X=(math.cos(a + .3), .22, math.sin(a + .3)), Y=(-math.sin(a + .3), .05, math.cos(a + .3)))
        elif e == 'dots':
            for u, v in ((.35, .35), (.62, .62), (.30, .80), (.75, .88)): slab(w, P_(u, v), circ(.0040, 6), .0014, C('#F4EAD6'), bev=.0005)
    stick(w, tips + [tips[0]], .0021, C(ROPE), n=3)
    # rod, spout, and a trough that was a fish box
    stick(b, [(cx, cy, zt), (cx, cy, .030)], .0034, C('#2F4858', .3), n=5, cap=None); turn(b, [(.0110, 0), (.0100, .004), (.0078, .006), (.0074, .040), (.0098, .042), (.0090, .046), (0, .047)], C('#3E8792', .4), (cx, cy, 0), n=8)
    sp = V((cx - .006, cy - .006, .0360)); q = V((-.026, -.0360, .0400)); stick(b, [sp, sp.lerp(q, .5) + V((0, 0, .004)), q, q + V((-.003, -.004, -.0060))], [.0050, .0048, .0048, .0054], C('#3E8792', .4), n=6); e = q + V((-.0045, -.006, -.008)); stick(b, [e, e + V((-.001, -.002, -.008)), V((e.x - .002, e.y - .003, .0210))], [.0028, .0034, .0044], C('#BFE8EA', .9), n=5)
    O = V((-.0300, -.0560, 0)); an = .14; X, Y = V((math.cos(an), math.sin(an), 0)), V((-math.sin(an), math.cos(an), 0)); W, D, H = .0920, .0400, .0270
    for s_ in (-1, 1):
        for k in range(2): slab(b, O + Y * s_ * D / 2 + V((0, 0, H * (.25 + .5 * k) + .002)), rect(W, H * .46, .002, full=True), .0048, C(('#D9B27C', '#C99B62')[k]), X=X * -s_, Y=FZ, tint=jt(r, .08))
        slab(b, O + X * s_ * (W / 2 - .003) + V((0, 0, H * .5 + .002)), rect(D, H * .98, .002, full=True), .0050, C('#B98B58'), X=Y * s_, Y=FZ, tint=jt(r, .06)); stick(b, [O + X * s_ * W * .34 - Y * D * .72 + V((0, 0, .003)), O + X * s_ * W * .34 + Y * D * .72 + V((0, 0, .003))], .0050, C('#8A6446'), n=5)
        b.add([O + Y * s_ * (D / 2) + X * W * .49 * a_ + V((0, 0, z)) for a_, z in ((-1, .014), (1, .014), (1, H), (-1, H))], [(0, 1, 2, 3)], C('#B98B58'), (.7, .66, .6), -Y * s_)
    b.add([O + X * W * .48 * a_ + Y * D * .5 * c_ + V((0, 0, H * .78)) for a_, c_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], C('#74C4CC', .9), None, FZ); p = V((e.x - .002, e.y - .003, H * .78)); [turn(b, [(q_, .0004), (q_ - .0016, .0012), (q_ - .0030, .0004)], C('#DDF3F2', .9), p, n=9) for q_ in (.0085, .0135)]
    # a paper boat, making for the far end
    p = O + X * .0220 - Y * .002 + V((0, 0, H * .78)); c = C('#FBF7EE'); L, Bm, h = .0210, .0090, .0105; d2 = (X * .95 + Y * .3).normalized(); s2 = V((-d2.y, d2.x, 0)); v = [p - d2 * L + FZ * h, p + d2 * L + FZ * h, p - d2 * L * .55, p + d2 * L * .55, p + s2 * Bm + FZ * h * .75, p - s2 * Bm + FZ * h * .75, p + FZ * h * 2.4, p - d2 * L * .52 + FZ * h * .8, p + d2 * L * .52 + FZ * h * .8]
    for sd in (4, 5): m = s2 if sd == 4 else -s2; b.add([v[0], v[2], v[3], v[1], v[sd]], [(0, 1, 4), (1, 2, 4), (2, 3, 4)], c, (.92, .93, .97), m); b.add([v[7] + m * .001, v[8] + m * .001, v[6]], [(0, 1, 2)], c, (1.05, 1.05, 1.05), m)
    for x, y, q in ((.050, -.026, .0110), (-.040, .056, .0120), (.052, .056, .0100)): rock(b, (x, y, q * .4), (q, q * .8, q * .7), r, '#A9A498', sub=1)
    tuft(b, (.048, -.044, 0), .022, r, 7, flower='#F0A0B4'); tuft(b, (-.058, .024, 0), .019, r, 6, flower='#F6F1E6')
    return make('windPump', {'body': (None, [b]), 'fan': (tuple(hb), [w])}, 2200, warp=bent(wob=.0014, seed=114))


def scarecrow():
    """gull: breathes, or shifts its feet; pivot under them"""
    r = random.Random(115); b, w = Bag('sc'), Bag('scg'); oil = '#EDB235'; ST = C('#EAC96E'); dz = .0240
    # coat and sleeves in one skin, stiff with salt
    A1, A2 = V((-.0610, -.006, .1270)), V((.0600, -.004, .1370))
    coat = soft('coat', [lathe('c0', [(0, .042 + dz), (.0330, .040 + dz), (.0355, .044 + dz), (.0310, .062 + dz), (.0250, .086 + dz), (.0225, .104 + dz), (.0175, .117 + dz), (.0100, .123 + dz), (0, .124 + dz)], C(oil, .4), seg=36, per=5, dents=0), sweep('c1', [(-.008, 0, .133), (-.034, -.003, .1330), tuple(A1)], [.0120, .0104, .0124], C(oil, .4), seg=16, dents=0), sweep('c2', [(.008, 0, .133), (.034, -.002, .1380), tuple(A2)], [.0120, .0104, .0124], C(oil, .4), seg=16, dents=0)], vox=.0021, smooth=3, lump=.0010, dents=5)
    def f(v):
        k = max(0, min(1, (.100 + dz - v.z) / .055)); a = math.atan2(v.y, v.x); q = 1 + .095 * k * math.sin(a * 6 + .8) + .03 * k * math.sin(a * 11); v.x *= q; v.y *= q * (.86 if abs(v.x) < .045 else 1); return v
    reshape(coat, f); coat['min'] = 420; paint(coat, lambda p: tuple(c * (.72 + .32 * max(0, min(1, (p.z - .040 - dz) / .060)) + .10 * noise.noise(p * 50)) for c in (1, .98, .92)))
    turn(b, [(.0335, .0415 + dz), (.0100, .0560 + dz), (0, .056 + dz)], C('#7A4E26'), n=11, tint=(.5, .45, .4), sq=(1, .86))
    # trousers with nobody in them; the pole is a mast end
    stick(b, [(.001, .010, -.001), (.001, .006, .075)], [.0080, .0070], C('#8A6446'), n=7, cap=None)
    for s_, z in ((-1, .0240), (1, .0190)): stick(b, [(s_ * .0110, -.001, .076), (s_ * .0135, -.003, .050), (s_ * .0145, -.004, z)], [.0110, .0102, .0118], C('#3F6188'), n=7, tint=jt(r, .05))
    slab(b, (-.0135, -.0135, .0410), rect(.0120, .0120, .002, full=True), .0026, C('#D8553A'), X=(1, .1, .15), Y=(-.15, -.08, 1), base=-.002)
    def straw(p, d, n, l, sp, q=.0034):
        d = V(d).normalized(); X = d.cross(V((.2, 1, .1))).normalized(); Y = d.cross(X)
        for i in range(n): a = TAU * i / n + r.uniform(-.3, .3); e = (d + (X * math.cos(a) + Y * math.sin(a)) * sp * r.uniform(.6, 1.2)).normalized(); o = V(p) + (X * math.cos(a) + Y * math.sin(a)) * q * 1.4; stick(b, [o, o + e * l * r.uniform(.75, 1.15)], [q, q * .55], ST, n=3, tint=jt(r, .14), cap=.3)
    for A_, d in ((A1, V((-1, -.1, -.25))), (A2, V((1, -.1, -.05)))): e = d.normalized(); stick(b, [A_ + e * .0035, A_ + e * .0125], [.0132, .0140], C('#C98A24', .4), n=9, tint=(1, .98, .95), cap=.1); straw(A_ + e * .010, d, 6, .0300, .42, .0040)
    for s_, z in ((-1, .0240), (1, .0190)): straw((s_ * .0145, -.004, z + .002), (0, -.1, -1), 5, .0150, .35)
    # head: a flour sack with a kind face, looking at the weather
    H = Matrix.Translation(V((0, -.0060, .1640))) @ Matrix.Rotation(-.50, 4, 'X') @ Matrix.Rotation(.07, 4, 'Y')
    turn(b, [(.0150, -.006), (.0190, -.001), (.0150, .004)], C('#D8432F'), (0, -.003, .1500), n=9, rot=(-.15, 0, 0)); slab(b, (0, -.0165, .1500), [(.0130, .001), (-.0130, .002), (-.0020, -.0190), (.0030, -.0185)], .0032, C('#D8432F'), X=(1, 0, 0), Y=(0, .30, 1), bev=.0010, base=-.001)
    with Local(b, H):
        blob(b, (0, 0, 0), (.0235, .0215, .0225), C('#EBD3A6'), sub=2, r=r, jit=.02, tint=(.86, .82, .78), top=(1.05, 1.04, 1.02))
        for s_, c in ((-1, '#2F4858'), (1, '#3E95A0')):
            p = V((s_ * .0094, -.0190, .0022)); N = V((s_ * .35, -1, .02)).normalized(); X = FZ.cross(N).normalized(); slab(b, p, circ(.0062, 8), .0030, C(c, .7), X=X, Y=N.cross(X), bev=.0010); [blob(b, p + N * .0032 + X * k * .0020, .0012, C('#F4EAD6'), sub=0) for k in (-1, 1)]; blob(b, (s_ * .0158, -.0140, -.0070), (.0046, .0030, .0038), C('#EE9080'), sub=1)
        stick(b, [(0, -.0195, -.0020), (.001, -.0330, -.0030)], [.0052, .0022], C('#E8863C'), n=6); sm = [V(q) for q in ((-.0125, -.0172, -.0078), (-.0066, -.0194, -.0116), (0, -.0200, -.0130), (.0066, -.0194, -.0112), (.0130, -.0168, -.0070))]; stick(b, sm, .0015, C(INK), n=3); [stick(b, [q + V((0, -.0008, .0028)), q + V((0, -.0008, -.0028))], .0011, C(INK), n=3) for q in sm[1:4]]
        for s_ in (-1, 1): straw((s_ * .0165, -.004, .002), (s_, -.3, -.7), 2, .0150, .4)
        # sou'wester: turned up in front, long behind
        n = 14; hz = V((0, .0030, .0090)); vs, tt = [], []
        for q, z, t in ((.0350, -.0065, .84), (.0345, -.0040, 1.10), (.0236, .0010, .90), (.0230, .0080, 1.0), (.0175, .0170, 1.08), (.0072, .0215, 1.12)):
            for i in range(n):
                a = TAU * i / n; bk = max(0, math.sin(a)); fr = max(0, -math.sin(a)); o = q > .03; m = 1 + (.36 * bk ** 1.5 - .16 * fr if o else 0); vs.append(hz + V((math.cos(a) * q, math.sin(a) * q * m, z + (.0125 * fr ** 2 - .0100 * bk ** 1.5 if o else 0)))); tt.append((t,) * 3)
        k = len(vs); vs.append(hz + V((0, 0, .0222))); tt.append((1.12,) * 3); vs.append(hz + V((0, .004, -.0010))); tt.append((.45, .42, .38)); b.add(vs, [(j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i) for j in range(5) for i in range(n)] + [(5 * n + i, 5 * n + (i + 1) % n, k) for i in range(n)] + [((i + 1) % n, i, k + 1) for i in range(n)], C(oil, .45), tt)
        turn(b, [(.0232, .0020), (.0252, .0050), (.0230, .0078)], C('#C98A24', .4), hz, n=12)
    # toggles, a pocket with somebody's lunch in it, a mend
    F = lambda x, z: (lambda q: V((x, -math.sqrt(max(0, q * q - x * x)) * .88, z + dz)))(.0335 - (z - .045) * .175 if z < .105 else .022)
    for z in (.0640, .0810, .0980): p = F(0, z) + V((0, -.0036, 0)); stick(b, [p + V((-.0072, 0, .0012)), p + V((.0072, 0, -.0012))], .0033, C('#8A4A2E', .3), n=5); stick(b, [p + V((.006, .001, 0)), p + V((.0125, .0038, .001))], .0016, C('#F4EAD6'), n=3)
    p = F(.0175, .0610) + V((0, -.0024, 0)); X = V((1, .55, 0)).normalized(); fish(b, p + V((.0005, .0000, .0110)), .0320, '#6FB0D0', X=V((.15, -.05, 1)).normalized(), Y=V((-1, -.55, .15)).normalized()); slab(b, p - V((0, 0, .0010)), rect(.0180, .0165, .002, full=True), .0056, C('#C98A24', .4), X=X, Y=V((0, -.18, 1)))
    p = F(-.0185, .0590) + V((0, -.0016, 0)); X = V((1, -.58, 0)).normalized(); slab(b, p, rect(.0150, .0140, .002, full=True), .0022, C('#4E98C4'), X=X + V((0, 0, .15)), Y=V((-.15, -.18, 1))); [stick(b, [p + X * sx * .0045 + V((0, -.0024, sz * .0045)), p + X * sx * .0045 + V((0, -.0020, sz * .0090))], .0012, C('#F4EAD6'), n=3) for sx in (-1, 1) for sz in (-1, 1)]
    # what he is supposed to frighten
    P = V((.0440, -.0030, .1475)); gullbody(w, .0540, r, tuck=True); w.v = [at(P, .30) @ v for v in w.v]
    for x, y, q in ((-.015, .012, .0125), (.016, .014, .0130)): rock(b, (x, y, q * .4), (q, q * .85, q * .7), r, r.choice(('#A9A498', '#8A929A')), sub=1)
    tuft(b, (-.036, -.004, 0), .022, r, 7, flower='#F0A0B4'); tuft(b, (.038, -.008, 0), .020, r, 7, flower='#F6F1E6')
    return make('scarecrow', {'body': (None, [coat, b]), 'gull': (tuple(P), [w])}, 2200, warp=bent(wob=.0012, seed=115))


# ================================================================ the top of the hill
def stoneRing():
    r = random.Random(116); b = Bag('sr'); cols = ('#A39E93', '#8F959B', '#B5AC98', '#9A948A', '#7F8A94')
    def stone(p, h, wx, wy, ang, col, lean=(0, 0), n=8, slant=.2):
        """one standing stone: long flat sides that keep their width, a broken top"""
        k = [r.uniform(.84, 1.10) for _ in range(n)]; t0 = jt(r, .06, .05); vs, tt = [], []; ph = r.uniform(0, 6)
        for t, q, c in ((0, 1.08, .62), (.14, 1.05, .88), (.48, .96, 1.0), (.80, .84, 1.04), (.95, .64, 1.12)):
            for i in range(n): a = TAU * (i + .5) / n; e = r.uniform(.97, 1.03); x, y = math.cos(a), math.sin(a); x, y = math.copysign(abs(x) ** .75, x), math.copysign(abs(y) ** .75, y); vs.append(V((x * wx * k[i] * q * e, y * wy * k[i] * q * e, h * t * (1 + slant * x * t * .35) - (.003 if t == 0 else 0)))); tt.append(tuple(c * v * (.90 if i % 2 else 1.04) for v in t0))
        vs.append(V((slant * wx * .3, 0, h * 1.0))); tt.append((1.15,) * 3); m = len(vs) - 1; M = at(p, ang, 1, lean)
        b.add([M @ v for v in vs], [(j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i) for j in range(4) for i in range(n)] + [(4 * n + i, 4 * n + (i + 1) % n, m) for i in range(n)], C(col), tt); return M
    R = .0690; pol = lambda d, q=R: V((math.cos(math.radians(d)) * q, math.sin(math.radians(d)) * q, 0))
    big = stone(pol(92), .1500, .0235, .0165, .05, cols[2], (.02, -.03), slant=-.3); fr = stone(pol(143, .068), .1080, .0205, .0165, .55, cols[1], (0, .02), slant=.3); stone(pol(40), .1200, .0200, .0155, -.60, cols[0], (.03, .05), slant=.4)
    # this one is tired, and has a friend
    stone(pol(196, .0790), .1120, .0165, .0150, 1.10, cols[3], (.36, .10), slant=.25)
    stone(pol(-12, .0720), .0880, .0190, .0150, -1.35, cols[4], (.04, -.03), slant=-.3); stone(pol(-52, .0730), .0520, .0205, .0165, .45, cols[2], (-.05, .04), slant=.3); sm = stone(pol(243, .0720), .0620, .0165, .0145, -.25, cols[0], (.03, -.04), slant=-.25)
    # and this one feels the cold
    with Local(b, sm):
        hoop(b, at((0, 0, .0400), .3, 1, (.10, .06)), .0158, .0138, .0060, .0074, ('#D8432F', '#D8432F', '#F4EAD6', '#F4EAD6'), n=16, m=6, wob=.0008)
        for j in range(5): p = V((.0060 + .0010 * j, -.0195 - .0002 * j, .0390 - .0063 * j)); slab(b, p, rect(.0125, .0075, .001, full=True), .0050, C('#D8432F' if j % 2 == 0 else '#F4EAD6'), X=(1, .1, .1), Y=(-.1, -.15, 1), base=-.002)
        for x in (.0055, .0100, .0140): stick(b, [(x, -.0222, .0105), (x + .001, -.0232, .0040)], .0018, C('#F4EAD6'), n=3)
    # a spiral on the oldest, lichen, moss at the feet
    Q = big.to_3x3(); c = big @ V((0, -.0180, .0880)); stick(b, [c + Q @ V((math.cos(t * .80) * (.0020 + .00072 * t), .0012 * (t / 13) ** 2, math.sin(t * .80) * (.0020 + .00072 * t))) for t in range(14)], .0021, C('#EBDCC0'), n=4)
    for d, q, s_ in ((78, .052, .0110), (108, .050, .0095), (52, .052, .0100), (150, .050, .0105), (-24, .058, .0090), (222, .062, .0090), (-66, .062, .0095)): p = pol(d, q); blob(b, (p.x, p.y, .003), (s_ * 1.5, s_, s_ * .55), C(r.choice(('#8A9A4E', '#7E8F4A', '#97A85A'))), sub=1, r=r, jit=.14, top=(1.15, 1.15, 1.0))
    # flowers where they stand and talk, and a stool of slate
    for x, y, c in ((-.020, .008, '#F0A0B4'), (.024, .014, '#F6F1E6'), (.012, -.030, '#F3C55A'), (-.016, -.046, '#F6F1E6')): tuft(b, (x, y, 0), .017, r, 6, flower=c)
    slab(b, (.000, -.006, 0), [(x * r.uniform(.9, 1.1), y * r.uniform(.9, 1.1)) for x, y in circ(.0175, 8, .8)], .0085, C('#66788A'), X=(1, 0, 0), Y=(0, 1, 0), mid=True, bev=.002); scallop(b, frm((.000, -.007, .0125), (0, -.25, 1), (.3, 1, 0)), .0105, .0040, '#F0887C', ribs=5, rings=2)
    return make('stoneRing', [b], 1900, warp=bent(wob=.0025, seed=116))


def glasshouse():
    r = random.Random(117); b, g = Bag('gh'), Bag('ghg'); W, D, Z0, Z1, ZR = .1500, .1000, .0160, .0800, .1240; y0 = .012; gl = glass('#D4F0EC'); wh = '#F4EAD6'
    # a footing of slate and hull planks
    for ang, hw, off in ((0, W, D), (math.pi / 2, D, W), (math.pi, W, D), (-math.pi / 2, D, W)): a = At(math.sin(ang) * off / 2, y0 - math.cos(ang) * off / 2, 0, ang); [slab(b, a(-hw / 2 + hw * (i + .5) / n, Z0 * .5, -.004), rect(hw / n * .95, Z0 * 1.02, .002, full=True), .0085, C(r.choice(('#C4603A', '#B4532F', '#CF7448', '#A9A498'))), **a.k, tint=jt(r, .10), r=r, jit=.0008) for n in (4 if ang in (0, math.pi) else 2,) for i in range(n)]
    b.add([V((sx * W * .49, y0 + sy * D * .49, .0030)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], C('#7A5436'), (.9, .85, .8), FZ)
    # old window frames, no two the same paint
    def win(a, w_, h_, col, bars=(1, 1), pane_=True, X=None, Y=None, z=0.0):
        k = a.k; fw = .0056; frame(b, a(0, h_ / 2 + z, 0), rect(w_ - 2 * fw, h_ - 2 * fw, 0), fw, .0052, C(col, .2), **k, tint=jt(r, .05), base=-.0020)
        for i in range(bars[0]): x = (w_ - 2 * fw) * ((i + 1) / (bars[0] + 1) - .5); stick(b, [a(x, fw + z, .0014), a(x, h_ - fw + z, .0014)], .0025, C(col, .2), n=4, cap=None)
        for i in range(bars[1]): y = fw + (h_ - 2 * fw) * (i + 1) / (bars[1] + 1) + z; stick(b, [a(-w_ / 2 + fw, y, .0014), a(w_ / 2 - fw, y, .0014)], .0025, C(col, .2), n=4, cap=None)
        if pane_: g.add([a(x * (w_ / 2 - fw * .6), y, .0004) for x, y in ((-1, fw * .6 + z), (1, fw * .6 + z), (1, h_ - fw * .6 + z), (-1, h_ - fw * .6 + z))], [(0, 1, 2, 3)], gl, None, k['X'].cross(k['Y']))
    h = Z1 - Z0; yf = y0 - D / 2
    win(At(-.0510, yf, Z0, 0), .0470, h, '#3E95A0'); win(At(-.0030, yf, Z0, 0), .0470, h * 1.02, wh, (0, 2)); win(At(.0725, yf - .0190, Z0 * .3, 1.12), .0410, h * 1.12, '#D8553A', (0, 1))      # the door stands open
    for s_, c in ((-1, '#EDB53C'), (1, wh)): a = At(s_ * W / 2, y0, Z0, s_ * math.pi / 2); win(a, D * .98, h, c, (2, 1)); g.add([V((s_ * W * .497, y0 + y, z)) for y, z in ((-D * .48, Z1), (D * .48, Z1), (0, ZR - .002))], [(0, 1, 2)], gl, None, V((s_, 0, 0)))
    win(At(-.0375, y0 + D / 2, Z0, math.pi), .0735, h, '#7FB28A', (1, 0)); win(At(.0375, y0 + D / 2, Z0, math.pi), .0735, h, '#3E95A0', (1, 0))
    # posts, eaves, ridge, rafters
    for sx in (-1, 1):
        for sy in (-1, 1): stick(b, [(sx * W / 2, y0 + sy * D / 2, Z0 * .5), (sx * W / 2, y0 + sy * D / 2, Z1 + .001)], .0056, C(wh, .2), n=5, tint=jt(r, .05))
        stick(b, [(-W / 2 - .003, y0 + sx * (D / 2 + .001), Z1 + .001), (W / 2 + .003, y0 + sx * (D / 2 + .001), Z1 + .002)], .0050, C(wh, .2), n=5, tint=jt(r, .05))
    stick(b, [(-W / 2 - .006, y0, ZR), (0, y0, ZR - .002), (W / 2 + .006, y0, ZR + .001)], .0056, C(wh, .2), n=5); [blob(b, (s_ * (W / 2 + .0075), y0, ZR + .001), .0072, C('#EDB53C', .5), sub=1) for s_ in (-1, 1)]
    ef, er_, rd = V((0, yf - .001, Z1 + .002)), V((0, y0 + D / 2 + .001, Z1 + .002)), V((0, y0, ZR))
    for x in (-W / 2, -.0270, .0290, W / 2):
        for e in (ef, er_): stick(b, [V((x, 0, 0)) + e, V((x, 0, 0)) + rd], .0044, C(wh, .2), n=4, cap=None, tint=jt(r, .05))
    for x0_, x1_ in ((-W / 2, -.0270), (.0290, W / 2)): g.add([V((x, 0, .0010)) + e for x, e in ((x0_, ef), (x1_, ef), (x1_, rd), (x0_, rd))], [(0, 1, 2, 3)], gl, None, V((0, -1, 1))); m = ef.lerp(rd, .5) + V((0, 0, .0008)); stick(b, [V((x0_, 0, 0)) + m, V((x1_, 0, 0)) + m], .0026, C(wh, .2), n=4, cap=None)
    g.add([V((x, 0, .0010)) + e for x, e in ((-W / 2, er_), (W / 2, er_), (W / 2, rd), (-W / 2, rd))], [(0, 1, 2, 3)], gl, None, V((0, 1, 1)))
    # the tomato has other plans
    px, py = .0010, y0 - .018; turn(b, [(.0125, .003), (.0165, .0200), (.0185, .0215), (.0180, .0260), (.0150, .0260), (0, .0230)], C('#CF6A40', .2), (px, py, 0), n=9, tints=[(.85, .85, .85), (1, 1, 1), (1.05, 1.05, 1.05), (1.1, 1.1, 1.1), (.5, .4, .35), (.4, .32, .28)]); vine = [V((px, py, .024)), V((px + .006, py - .002, .060)), V((px - .004, py - .004, .095)), V((px + .004, py - .006, .128)), V((px + .002, py - .004, .158)), V((px - .004, py - .004, .180))]; stick(b, vine, [.0052, .0050, .0046, .0044, .0040, .0030], C('#6E9440'), n=5, per=2)
    def frond(p, d, l, w_, k):       # a tomato leaf: a midrib and three pairs of fat lobes in one sheet
        p, d = V(p), V(d).normalized(); s = d.cross(FZ).normalized(); rows = [[p + d * l * t + s * u * w_ * f - FZ * (.45 * l * t * t + abs(u) * w_ * .28) for u in (1, 0, -1)][::-1] for t, f in ((0, .10), (.22, .85), (.34, .45), (.56, 1.0), (.68, .50), (1, .06))]; e = (rows[1][1] - rows[1][0]).cross(rows[2][0] - rows[1][0]); rows = rows if e.z > 0 else [q[::-1] for q in rows]; sheet(b, rows, C(('#5E8E3E', '#74A648', '#86B452')[k % 3]), th=.0014, edge=False, tint=[(1.0, 1.0, 1.0), (.84, .84, .84), (1.0, 1.0, 1.0)] * 6, back=.78)
    for i, (p, a, e, l) in enumerate(((vine[1], -2.2, .2, .030), (vine[3], -2.4, .35, .042), (vine[3], -.6, .30, .044), (vine[3], 1.2, .4, .038), (vine[4], -1.5, .35, .040), (vine[4], 2.9, .40, .042), (vine[5], -2.6, .9, .034), (vine[5], -.5, .8, .036), (vine[5], 1.6, .9, .034))): frond(p, (math.cos(a), math.sin(a), e), l, .0145 if i > 3 else .0110, i)
    for i, (x, y, z, q) in enumerate(((.016, -.014, .136, .0112), (-.016, -.012, .140, .0104), (.003, -.020, .152, .0116), (-.010, -.012, .165, .0096), (.014, -.008, .166, .0092), (.012, -.012, .080, .0096))): p = V((px + x, py + y, z)); turn(b, [(q * .55, -q * .74), (q * 1.02, -q * .05), (q * .70, q * .62), (0, q * .70)], C('#DE3C2A' if i != 4 else '#EFA23A', .6), p, n=7, tints=[(.80, .77, .75), (1, 1, 1), (1.1, 1.15, 1.1), (1.05, 1.1, 1.0)]); [leaf(b, p + V((0, 0, q * .72)), (math.cos(k * 2.1 + i), math.sin(k * 2.1 + i), .05), q * .95, q * .5, C('#6E9440'), droop=.5) for k in range(3 if i < 2 else 0)]
    # the pane it pushed off, worn like a hat
    M = at(vine[5] + V((.004, -.001, .0075)), .30, 1, (-.10, .24)); Q = M.to_3x3(); frame(b, M @ V((0, 0, 0)), rect(.0440, .0360, 0), .0056, .0052, C('#D8553A', .2), X=Q @ FX, Y=Q @ V((0, 1, 0)), base=-.0010); stick(b, [M @ V((0, -.018, .002)), M @ V((0, .018, .002))], .0025, C('#D8553A', .2), n=4, cap=None); g.add([M @ V((x, y, .0012)) for x, y in ((-.0235, -.0195), (.0235, -.0195), (.0235, .0195), (-.0235, .0195))], [(0, 1, 2, 3)], gl, None, FZ)
    # pots inside, a watering can by the door
    for x, y, c, q in ((-.050, y0 - .018, '#4E98C4', .0135), (.050, y0 + .024, '#EDB53C', .0120)): turn(b, [(q * .75, .003), (q, .018), (q * 1.1, .020), (0, .0195)], C(c, .3), (x, y, 0), n=7); blob(b, (x, y, .0290), (q * 1.15, q * 1.1, q * .95), C(r.choice(('#74A648', '#5E8E3E'))), sub=1, r=r, jit=.14, tint=(.8, .8, .8), top=(1.15, 1.15, 1.0)); blob(b, (x - .004, y - .008, .036), .0044, C(('#F0A0B4', '#F6F1E6', '#EDB53C')[int(q * 1e4) % 3]), sub=0)
    p = V((.0480, -.0660, 0)); turn(b, [(.0120, 0), (.0130, .002), (.0125, .0170), (.0135, .0190), (.0105, .0188), (0, .0150)], C('#4E98C4', .45), p, n=9, tints=[(.8, .8, .8), (1, 1, 1), (1, 1, 1), (1.12, 1.12, 1.12), (.7, .7, .7), (.4, .5, .55)]); stick(b, [p + V((-.010, 0, .006)), p + V((-.0215, -.003, .0205))], [.0042, .0030], C('#4E98C4', .45), n=5, cap=None); turn(b, [(.0030, -.002), (.0066, .003), (0, .0036)], C(BRASS, .6), p + V((-.0220, -.0032, .0210)), n=7, rot=(0, -.75, 0)); stick(b, [p + V((-.006, 0, .019)), p + V((-.001, 0, .032)), p + V((.012, 0, .027)), p + V((.0135, 0, .008))], .0024, C('#4E98C4', .45), n=4)
    tuft(b, (-.088, -.030, 0), .020, r, 7, flower='#F0A0B4')
    return make('glasshouse', [b, g], 2200, warp=bent(wob=.0022, seed=117))


def dovecote():
    """bird1 is stuck in the front door (pivot in the doorway: let it wriggle); bird2 stands on top (pivot at its feet)"""
    r = random.Random(118); b, b1, b2 = Bag('dc'), Bag('dc1'), Bag('dc2'); zf = .1280; R = .0410; HB = .0640
    # a mast, wedged with stones, with three knees under the floor
    stick(b, [(.004, .002, 0), (.003, .001, .06), (0, 0, zf + .004)], [.0130, .0116, .0105], C('#F4EAD6', .2), n=8, cap=None); [stick(b, [V((.004, .002, 0)).lerp(V((0, 0, zf)), t), V((.004, .002, 0)).lerp(V((0, 0, zf)), t + .11)], .0142 - .0022 * t, C('#4E98C4', .3), n=8, tint=jt(r, .04)) for t in (.22, .50)]
    for a in (-.6, -2.5, 1.6): d = V((math.cos(a), math.sin(a), 0)); stick(b, [d * .008 + V((0, 0, .090)), d * .022 + V((0, 0, .104)), d * .040 + V((0, 0, zf - .001))], [.0046, .0054, .0050], C('#A9784A'), n=5, tint=jt(r), cap=None)
    turn(b, [(.0480, zf - .003), (.0560, zf - .001), (.0555, zf + .0050), (.0400, zf + .0058)], C('#C99B62'), n=13, r=r, jit=.025, tints=[(.65, .6, .56), (.9, .88, .86), (1.1, 1.08, 1.05), (1, 1, 1)]); b.add([V((math.cos(TAU * i / 13) * .049, math.sin(TAU * i / 13) * .049, zf - .003)) for i in range(13)], [tuple(range(13))[::-1]], C('#C99B62'), (.55, .5, .46))
    # the house was a barrel of ship's biscuit
    n = 12
    for i in range(n):
        a0, a1 = TAU * (i + .03) / n, TAU * (i + .97) / n; vs, tt = [], []; t = jt(r, .05)
        for q, z, c in ((R * .92, 0, .80), (R * 1.03, HB * .34, .98), (R * 1.03, HB * .66, 1.02), (R * .90, HB, 1.02)):
            for a, e in ((a0, -.0008), ((a0 + a1) / 2, .0010), (a1, -.0008)): vs.append(((q + e) * math.cos(a), (q + e) * math.sin(a), zf + .005 + z)); tt.append(tuple(c * k for k in t))
        b.add(vs, [(j * 3 + k, j * 3 + k + 1, j * 3 + k + 4, j * 3 + k + 3) for j in range(3) for k in range(2)], C('#F6EEDC' if i % 5 else '#EFE0C4', .2), tt)
    for z, q in ((.0060, .955), (HB * .86, .99)): turn(b, [(R * q - .0010, -.0036), (R * q + .0034, 0), (R * q - .0010, .0036)], C('#3E8792', .4), (0, 0, zf + .005 + z), n=n, ph=math.pi / n)
    # doors: one is taken, one has a mat
    def hole(ang, z, w_, h_, col):
        a = At(math.sin(ang) * R * 1.035, -math.cos(ang) * R * 1.035, zf + z, ang); d = arch(w_, h_, 5); slab(b, a(0, 0, 0), d, .0010, C('#33251C'), **a.k); frame(b, a(), d, .0044, .0046, C(col, .3), **a.k, open_=(len(d) - 1,), base=-.004); return a
    hole(-1.12, .0130, .0200, .0260, '#D8553A'); a1_ = hole(-.06, .0110, .0290, .0350, '#D8553A'); a3 = hole(1.02, .0130, .0200, .0260, '#D8553A')
    for a in (a3,): stick(b, [a(0, -.0030, -.002), a(0, -.0035, .0130)], .0027, C('#A9784A'), n=5)
    # roof: scales of old slate, and a ball for standing on
    S = cone(0, 0, [(.0570, zf + .0640), (.0420, zf + .0750), (.0260, zf + .0900), (.0110, zf + .1080)]); turn(b, [(R * .9, zf + .0660), (.0550, zf + .0625), (.0400, zf + .0740), (.0240, zf + .0885), (.0060, zf + .1060)], C('#5A4A6A'), n=8, tint=(.6, .6, .62))
    pal = ('#E58FA0', '#D8788E', '#EFA6B0', '#CF6C86')
    for row, (v0, v1, m) in enumerate(((0, .40, 12), (.30, .70, 10), (.60, 1.0, 7))):
        for i in range(m):
            u0, u1 = (i + .5 * (row % 2)) / m + .0045, (i + 1 + .5 * (row % 2)) / m - .0045; A_, B_ = S(u0, v0), S(u1, v0); D_, E_ = S(u1, v1), S(u0, v1); X = (B_ - A_).normalized(); O = (A_ + B_) / 2; Y = ((D_ + E_) / 2 - O); hh = Y.length; Y.normalize(); N = X.cross(Y); w0, w1 = (B_ - A_).length / 2, (D_ - E_).length / 2; q = [O + X * w1 * .98 + Y * hh, O - X * w1 * .98 + Y * hh, O - X * w0 + Y * hh * .22 + N * .0044, O - X * w0 * .5 - Y * hh * .02 + N * .0052, O + X * w0 * .5 - Y * hh * .02 + N * .0052, O + X * w0 + Y * hh * .22 + N * .0044]; q = [p + Y * (r.uniform(-.0012, .0012) if 1 < k < 6 else 0) for k, p in enumerate(q)]; tn = jt(r, .09); b.add(q + [q[k] - N * .0044 for k in (2, 3, 4, 5)], [(0, 1, 2, 3, 4, 5), (2, 6, 7, 3), (3, 7, 8, 4), (4, 8, 9, 5)], C(r.choice(pal)), [tn] * 6 + [tuple(c * .62 for c in tn)] * 4, N)
    top = zf + .1080; turn(b, [(.0125, top - .006), (.0140, top - .002), (.0085, top + .002), (.0070, top + .004)], C(BRASS, .7), n=9); blob(b, (0, 0, top + .0085), (.0092, .0092, .0085), C(BRASS, .7), sub=2, top=(1.12, 1.1, 1.1))
    # sardines drying off the edge, a mat, a ladder for visitors
    for x, y, c in ((-.0410, -.0370, '#7FB4CC'), (-.0290, -.0465, '#9CC4D2')): stick(b, [(x, y, zf + .001), (x, y, zf - .012)], .0015, C(ROPE), n=3, cap=None); fish(b, (x, y - .001, zf - .0250), .0280, c, X=V((0, 0, -1)), Y=V((1, .3, 0)).normalized())
    L0, L1 = V((.0560, -.0420, 0)), V((.0420, -.0330, zf + .0040)); sd = V((.60, .80, 0)); 
    for s_ in (-1, 1): stick(b, [L0 + sd * s_ * .0110, L1 + sd * s_ * .0090 + (L1 - L0) * .05], .0036, C('#C99B62'), n=5, tint=jt(r))
    for i in range(5): t = (i + .6) / 5.2; p = L0.lerp(L1, t); e = r.uniform(-.001, .001); stick(b, [p - sd * .0125 + V((0, 0, e)), p + sd * .0125 - V((0, 0, e))], .0030, C('#E4BE84' if i != 3 else '#D8553A'), n=4, tint=jt(r))
    # bird1: all breast and beak, wedged
    pv = a1_(0, .0165, .0015); w = C('#F6F1E6')
    with Local(b1, Matrix.Translation(pv) @ Matrix.Rotation(-.06, 4, 'Z')):
        blob(b1, (0, -.0060, -.0015), (.0160, .0150, .0150), w, sub=2, r=r, jit=.02, tint=(.84, .84, .88), top=(1.05, 1.05, 1.05)); blob(b1, (.0010, -.0145, .0135), (.0112, .0118, .0108), w, sub=2, top=(1.05, 1.05, 1.05)); stick(b1, [(.001, -.0235, .0128), (.001, -.0345, .0108), (.001, -.0380, .0082)], [.0040, .0031, .0010], C('#EFA63A', .3), n=5); blob(b1, (.001, -.0345, .0088), .0019, C('#D8432F'), sub=0)
        for q in (-1, 1): blob(b1, (.001 + q * .0074, -.0218, .0168), .0025, C(BLACK, 1), sub=1); stick(b1, [(.001 + q * .0048, -.0236, .0204), (.001 + q * .0095, -.0205, .0206)], .0010, C('#5E6A74'), n=3)
        sheet(b1, [[(.0120, -.004, .006), (.0135, -.004, -.006)], [(.0230, -.0100, .010), (.0225, -.0105, -.002)], [(.0330, -.0120, .0175), (.0345, -.0125, .0110)]], C('#8FA0AC'), th=.0030, tint=[(1.05,) * 3] * 2 + [(1,) * 3] * 2 + [(.28, .28, .32)] * 2)
    P2 = V((0, 0, top + .0165)); gullbody(b2, .0420, r); b2.v = [at(P2, -.75) @ v for v in b2.v]
    for a, q in ((-2.5, .0135), (-1.3, .0150), (-.2, .0130), (1.3, .0150)): rock(b, (.004 + math.cos(a) * .0225, .002 + math.sin(a) * .0215, q * .45), (q, q * .85, q * .75), r, r.choice(('#A9A498', '#8A929A', '#C0B69C')), sub=1)
    tuft(b, (-.038, -.022, 0), .021, r, 7, flower='#F0A0B4'); tuft(b, (.034, .034, 0), .018, r, 6, flower='#F6F1E6')
    return make('dovecote', {'body': (None, [b]), 'bird1': (tuple(pv), [b1]), 'bird2': (tuple(P2), [b2])}, 2200, warp=bent(wob=.0014, seed=118))


# ================================================================ run
BUILD = [fountain, sundial, maypole, beehives, henhouse, appleTree, slide, seesaw, sandBoat, telescope, windHarp, kiteMast, swingTree, windPump, scarecrow, stoneRing, glasshouse, dovecote]

if __name__ == '__main__':
    args = [a for a in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])]; table = {f.__name__: f for f in BUILD}
    export('works_wip' if args else 'works', [table[n]() for n in args or table])
