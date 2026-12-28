"""What the year does to the village: trees, flowers, window boxes and litter for spring, summer, autumn and winter.

  tools/blender.sh art/seasons.py                       everything -> public/models/seasons.glb
  tools/blender.sh art/seasons.py snowman holly         just those -> public/models/xseasons.glb (scratch, delete after)
  tools/blender.sh art/seasons.py draft                 everything -> public/models/xseasons.glb

Same small pressed pieces as village.py. Two things are new here. `fuse` melts kit shapes into one skin, so a tree has one
trunk and a snowdrift has no seams, then thins it and paints it by height and facing. Everything else is painted straight
onto the points (`tone`), so a petal can be pink at the rim and yellow in the eye without costing a triangle.
The four apple trees share one skeleton: swap them in place and only the season changes.
"""
import village
from village import *
from mathutils.bvhtree import BVHTree

GREY = lin('#BCBCBC')[0]
def P_(gloss=0.0): return C('#BCBCBC', gloss)                       # neutral clay: all the colour is in the tint
def tone(h, k=1.0): return tuple(c / GREY * k for c in lin(h))
def mix(a, b, k): k = max(0, min(1, k)); return tuple(x + (y - x) * k for x, y in zip(a, b))
def ns(a, b, x): k = max(0, min(1, (x - a) / (b - a))); return k * k * (3 - 2 * k)
def jog(r, t, a=.10): k = 1 + r.uniform(-a, a); return tuple(c * k for c in t)
UP = V((0, 0, 1))
SNOW, SHADE = '#EDF3FD', '#8DB2DC'


# ================================================================ melted forms
def ball(c, rad, rot=(0, 0, 0)): return ell('ball', c, rad, P_(), rot=rot, sub=3, dents=0, lump=0)
def tube(pts, rads, flat=1.0): return sweep('tube', pts, rads, P_(), seg=14, per=6, flat=flat, dents=0, lump=0)


def thin(o, goal):
    t = K._tris(o)
    if t <= goal * 1.03: return o
    src = o.copy(); src.data = o.data.copy(); bpy.context.collection.objects.link(src); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = goal / t
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
    for p in o.data.polygons: p.use_smooth = True
    n = o.modifiers.new('n', 'DATA_TRANSFER'); n.object = src; n.use_loop_data = True; n.data_types_loops = {'CUSTOM_NORMAL'}; n.loop_mapping = 'POLYINTERP_NEAREST'; bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(src); return o


def paint(o, fn):
    a = o.data.attributes.new('Tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [c for v in o.data.vertices for c in (*fn(v.co, v.normal), 1)]); return o


def fuse(objs, tris, fn, voxel=.003, smooth=2, gloss=0.0, ground=True, cuts=(), push=None, lump=.0014, freq=42, dents=5, dent=.0022, dr=.016, seed=0):
    """melt, soften, cut flat at the ground, give it a hand finish, thin it, paint it. fn(point, normal) -> tone"""
    j = K._join(objs, 'melt'); m = j.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    for q in bpy.context.selected_objects: q.select_set(False)
    j.select_set(True); bpy.context.view_layer.objects.active = j; bpy.ops.object.modifier_apply(modifier='r'); bm = bmesh.new(); bm.from_mesh(j.data); bpy.data.objects.remove(j)
    for _ in range(smooth): bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    if push:
        bm.normal_update()
        for v, q in [(v, push(v.co.copy(), v.normal.copy())) for v in bm.verts]: v.co = q
    for co, no in ([((0, 0, .0008), (0, 0, 1))] if ground else []) + list(cuts): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_inner=True)
    o = K._finish('melt', bm, P_(gloss), lump=lump, freq=freq, dents=dents, dent=dent, dr=dr, seed=seed)
    if ground:
        for v in o.data.vertices:
            if v.co.z < .0028: v.co.z = 0
    thin(o, tris); paint(o, fn); o['keep'] = 1; return o


def snowy(p, n): return mix(tone(SHADE), tone(SNOW, .94), ns(-.45, .90, n.z + .35 * noise.noise(p * 30)))


def spread(o, n, r, gap, ok=None):
    """n places on a finished form, none closer than gap, with the way they face"""
    me = o.data; fs = [(p.area, [me.vertices[i].co for i in p.vertices], p.normal.copy()) for p in me.polygons if len(p.vertices) == 3]; w = [f[0] for f in fs]; out = []
    for _ in range(n * 60):
        if len(out) >= n: break
        _, (a, b, c), N = r.choices(fs, w)[0]; u, v = r.random(), r.random(); u, v = (1 - u, 1 - v) if u + v > 1 else (u, v); p = a + (b - a) * u + (c - a) * v
        if (ok is None or ok(p, N)) and all((p - q).length > gap for q, _ in out): out.append((p.copy(), N))
    return out


# ================================================================ petals and leaves
def axes(N, spin=0.0):
    N = V(N).normalized(); X = UP.cross(N); X = X.normalized() if X.length > .05 else V((1, 0, 0)); Y = N.cross(X); return X * math.cos(spin) + Y * math.sin(spin), Y * math.cos(spin) - X * math.sin(spin), N


def fan(b, ring, mid, tr, tm, gloss=0.0, back=None):
    """a pressed petal, leaf or whole flower from its outline and its middle. back: a point behind it, to close the other side"""
    n = len(ring); tr = tr if isinstance(tr, list) else [tr] * n; vs = [V(p) for p in ring] + [V(mid)]; b.add(vs, [(i, (i + 1) % n, n) for i in range(n)], P_(gloss), tr + [tm])
    if back is not None: b.add([V(p) for p in ring] + [V(back)], [((i + 1) % n, i, n) for i in range(n)], P_(gloss), [tuple(c * .72 for c in t) for t in tr] + [tuple(c * .6 for c in tr[0])])


def flower(b, p, N, R, n, col, eye, r, k=.62, cup=.18, spin=None, wide=False, back=None, gloss=0.0, eyeup=0.0, edge=1.0):
    """an open flower facing N. wide: two points to a petal, rounder"""
    X, Y, N = axes(N, r.uniform(0, TAU) if spin is None else spin); p = V(p); ring, tr = [], []; c = tone(col) if isinstance(col, str) else col; st = [(-.24, 1), (.24, 1), (.5, k)] if wide else [(0, 1), (.5, k)]
    for i in range(n):
        q = r.uniform(.9, 1.1); h = cup + r.uniform(-.06, .06)
        for a, m in st: t = TAU * (i + a) / n; ring.append(p + (X * math.cos(t) + Y * math.sin(t)) * R * m * q + N * R * h * m); tr.append(jog(r, tuple(x * (edge if m == 1 else .80) for x in c), .05))
    fan(b, ring, p + N * R * eyeup, tr, tone(eye) if isinstance(eye, str) else eye, gloss, None if back is None else p - N * R * back)


def rows(b, rws, tns, gloss=0.0):
    """skin over rings of points, bottom to top; a ring of one closes it. tns: a tone per ring, or a list for its points"""
    vs, ix, tt, fs = [], [], [], []
    for R, t in zip(rws, tns): ix.append(list(range(len(vs), len(vs) + len(R)))); vs += R; tt += t if isinstance(t, list) else [t] * len(R)
    for a, c in zip(ix, ix[1:]):
        n = max(len(a), len(c))
        for s in range(n):
            q = (s + 1) % n
            fs.append((a[0], c[q], c[s]) if len(a) == 1 else (a[s], a[q], c[0]) if len(c) == 1 else (a[s], a[q], c[q], c[s]))
    return b.add(vs, fs, P_(gloss), tt)


def cup(b, p, N, R, H, col, r, n=6, eye='#F2A52E', zig=.30, base=.55, flare=1.0, low=None, gloss=.05, spin=None, deep=.30):
    """a goblet of petals: crocus, tulip, poppy. 4n triangles"""
    X, Y, N = axes(N, r.uniform(0, TAU) if spin is None else spin); p = V(p); c = tone(col); lo = tone(low) if low else tuple(x * .62 for x in c)
    def ring(q, h, ph=0.0, z=0.0): return [p + (X * math.cos(TAU * (i + ph) / n) + Y * math.sin(TAU * (i + ph) / n)) * q + N * h * (1 - (z if i % 2 else 0)) for i in range(n)]
    rim = ring(R * flare, H, 0, zig); rows(b, [[p], ring(R * base * 1.25, H * .38), rim, [p + N * H * deep]], [lo, c, [tuple(x * (1.12 if i % 2 == 0 else .86) for x in c) for i in range(n)], tone(eye) if isinstance(eye, str) else eye], gloss)


def stalk(b, pts, w, t, n=3):
    """a bare stem, open ends: 2n triangles a joint"""
    pts = [V(p) for p in pts]; R = [w] * len(pts) if isinstance(w, (int, float)) else w; vs = village._tube(pts, R, n, 1.0); t = t if isinstance(t, list) else [t] * len(pts)
    b.add(vs, [(a * n + s, a * n + n + s, a * n + n + (s + 1) % n, a * n + (s + 1) % n)[::-1] for a in range(len(pts) - 1) for s in range(n)], P_(), [q for q in t for _ in range(n)])


def spike(b, p, tip, w, t0, t1, bow=None):
    """a blade: 3 triangles straight, 9 if it bows through a middle point"""
    p, tip = V(p), V(tip); d = (tip - p).normalized(); s = d.cross(V((0, -1, .3))); s = s.normalized() if s.length > .1 else V((1, 0, 0)); f = s.cross(d).normalized(); f = -f if f.y > 0 else f
    def tri(c, k): return [c - s * w * k, c + s * w * k, c - f * w * k * .7]
    fr = [tri(p, 1 if bow is None else .8)] + ([] if bow is None else [tri(V(bow), 1)]) + [[tip]]; tn = [t0] + ([] if bow is None else [mix(t0, t1, .6)]) + [t1]; n = len(b.v)
    a = fr[0]; flip = (a[1] - a[0]).cross(a[2] - a[0]).dot(d) < 0
    if flip: fr = [q[::-1] for q in fr]
    rows(b, fr, tn)


def tuft(b, r, n, rad, h, g0, g1, lean=.5, w=.0036, bow=False, at=(0, 0), ph=0.0):
    for i in range(n):
        a = TAU * i / n + r.uniform(-.25, .25) + ph; q = rad * r.uniform(.25, .6); L = h * r.uniform(.75, 1.1); o = V((at[0] + math.cos(a) * q, at[1] + math.sin(a) * q, 0)); d = V((math.cos(a), math.sin(a), 0)) * L * lean * r.uniform(.7, 1.2); t = o + d + UP * L * (.80 if bow else 1)
        spike(b, o, t, w * r.uniform(.85, 1.15), jog(r, tone(g0)), jog(r, tone(g1)), o + d * .38 + UP * L * .66 if bow else None)


BEECH = [(0, -1), (.46, -.62), (.66, -.05), (.44, .55), (0, 1.12), (-.44, .52), (-.64, -.06), (-.44, -.62)]
MAPLE = [(0, -.62), (.52, -.82), (.46, -.32), (1.06, -.12), (.52, .20), (.56, .78), (.20, .52), (0, 1.16), (-.22, .50), (-.60, .74), (-.50, .20), (-1.04, -.06), (-.48, -.34), (-.56, -.80)]
OAKY = [(0, -1), (.34, -.62), (.26, -.30), (.62, -.10), (.36, .22), (.52, .66), (0, 1.05), (-.50, .62), (-.34, .20), (-.62, -.08), (-.26, -.32), (-.36, -.62)]
ROUND = [(0, -.9), (.62, -.55), (.80, .10), (.46, .72), (0, 1.0), (-.48, .70), (-.80, .08), (-.60, -.56)]

SCAL = [(0, -.9), (.75, -.45), (.80, .40), (0, 1), (-.80, .40), (-.75, -.45)]


def lying(b, p, N, s, kind, col, r, spin=None, curl=.12, vein=1.28, gloss=.05, stem=True, back=None, edge=.86, lift=.10):
    """one big leaf lying on something. curl + lifts the rim, - lets it droop over"""
    X, Y, N = axes(N, r.uniform(0, TAU) if spin is None else spin); p = V(p); c = tone(col) if isinstance(col, str) else col; ph = r.uniform(0, 6)
    def at(x, y, z=0.0): return p + X * x * s + Y * y * s + N * s * (z + curl * (x * x * 1.1 + y * y * .5) + .05 * math.sin(3 * y + ph) + lift)
    fan(b, [at(x, y) for x, y in kind], at(0, .05, .10), [jog(r, tuple(q * edge for q in c), .07) for _ in kind], tuple(q * vein for q in c), gloss, None if back is None else at(0, 0, -back))
    if stem: b.add([at(-.07, kind[0][1] + .12), at(.07, kind[0][1] + .12), at(r.uniform(-.2, .2), kind[0][1] - .62, .04)], [(0, 2, 1)], P_(), tuple(q * .62 for q in c), N)


def pressed(b, p, N, s, col, r, w=.62, lift=.32, drop=None, gloss=.05, k0=.74):
    """a leaf laid on a crown of leaves, its tip hanging down and out: six triangles"""
    N = V(N).normalized(); d = V((N.x, N.y, -.55 - .4 * max(0, N.z))) if drop is None else V(drop); d = d - N * d.dot(N); d = d.normalized() if d.length > .05 else V((0, -1, 0)); a = r.uniform(-.75, .75); X = N.cross(d); d = d * math.cos(a) + X * math.sin(a); X = N.cross(d); p = V(p) - d * s * .5
    c = tone(col) if isinstance(col, str) else col; pts = [(0, 0, -.10), (w * .46, .34, .06), (w * .42, .72, .14), (0, 1.12, lift), (-w * .42, .72, .14), (-w * .46, .34, .06)]
    b.add([p + X * x * s + d * y * s + N * z * s for x, y, z in pts] + [p + d * s * .5 + N * s * .26], [(i, (i + 1) % 6, 6) for i in range(6)], P_(gloss), [tuple(q * k0 for q in c)] + [tuple(q * .92 for q in c)] * 2 + [tuple(q * 1.16 for q in c)] + [tuple(q * .92 for q in c)] * 2 + [tuple(q * 1.06 for q in c)], N)


def front(r, k=.55):
    """spend most of the small pieces on the side people see"""
    return lambda p, n: n.y < .30 or r.random() > k


def pinch(b, p, rad, r, fn, sub=2, jit=.05, rot=(0, 0, 0), gloss=0.0, full=False):
    """a blob whose colour depends on which way it faces: fn(unit direction) -> tone. full: round even when tiny"""
    if isinstance(rad, (int, float)): rad = (rad,) * 3
    i, k = len(b.v), 100 if full else 1; blob(b, (0, 0, 0), tuple(q * k for q in rad), P_(gloss), sub=sub, r=r, jit=jit, rot=rot); b.v[i:] = [q / k + V(p) for q in b.v[i:]]
    big = sub if full or sub > 1 or max(rad) >= .0056 else 0; b.t[i:] = [tuple(fn(u)) for u in village._ICO[big][0]]


def shaded(hexv, lo=.72, hi=1.14): t = tone(hexv); return lambda u: tuple(c * (lo + (hi - lo) * (u.z * .5 + .5)) for c in t)


# ================================================================ the apple tree
BARK, BARKD, BARKL = '#7A5440', '#4A3128', '#A5785A'
TRUNK = ([(.008, .004, -.010), (.004, .001, .016), (-.012, -.003, .048), (-.010, -.002, .076), (.002, .001, .104)], [.0330, .0250, .0195, .0190, .0215])
LIMBS = [([(-.002, .000, .094), (-.034, -.012, .120), (-.066, -.024, .136), (-.078, -.022, .172), (-.106, -.020, .204)], [.0165, .0125, .0110, .0090, .0072]),
         ([(.002, .000, .096), (.036, -.016, .124), (.070, -.028, .132), (.082, -.026, .168), (.110, -.024, .194)], [.0165, .0125, .0105, .0088, .0070]),
         ([(.002, .004, .098), (.010, .010, .146), (-.014, .012, .186), (-.004, .004, .230), (.012, .006, .268)], [.0165, .0125, .0110, .0088, .0068]),
         ([(.004, .006, .098), (.030, .036, .140), (.052, .052, .180), (.048, .058, .226)], [.0150, .0115, .0095, .0070]),
         ([(-.026, -.008, .118), (-.040, .024, .158), (-.058, .042, .206)], [.0110, .0090, .0068])]
CROWN = [((-.098, -.022, .214), (.050, .046, .034)), ((.102, -.028, .206), (.050, .045, .033)), ((.050, .056, .240), (.054, .044, .038)), ((.004, -.044, .230), (.050, .040, .033)), ((-.014, .002, .288), (.058, .052, .043)), ((.054, -.004, .268), (.044, .042, .034)), ((-.060, .046, .246), (.048, .042, .036))]


def trunk(tris=400, extra=()):
    r = random.Random(11); objs = [tube(*TRUNK)] + [tube(*l) for l in LIMBS] + [tube(*e) for e in extra]
    for i, a in enumerate((-2.2, -.7, .7, 2.0, 3.3)): L = .046 + .010 * (i % 2); objs.append(tube([(.004 + math.cos(a) * .010, .002 + math.sin(a) * .009, .024), (.006 + math.cos(a) * L * .62, .002 + math.sin(a) * L * .55, .007), (.006 + math.cos(a + .25) * L, .002 + math.sin(a + .25) * L * .9, -.001)], [.0130, .0085, .0040]))
    objs += [ball((-.026, -.012, .070), .0105), ball((.012, -.010, .036), .0110), ball((-.028, .004, .044), .0100)]       # burrs
    def bark(p, n): a = math.atan2(p.y, p.x + .006) + p.z * 16; return p + n * ((math.sin(a * 6 + 3 * noise.noise(p * 26)) * .0013 + noise.noise(V((p.x * 90, p.y * 90, p.z * 24))) * .0018) * ns(.30, .05, p.z))
    def col(p, n): k = .5 + .5 * noise.noise(V((p.x * 60, p.y * 60, p.z * 20))) * 1.6; return mix(mix(tone(BARKD), tone(BARK), ns(0, .55, k + n.z * .3 + .1)), tone(BARKL), ns(.55, 1.1, k + n.z * .25) * .8)
    return fuse(objs, tris, col, voxel=.0024, smooth=2, push=bark, lump=.0006, dents=4, dent=.0016, seed=3)


def knot(b): X, Y, N = axes((-.25, -1, .25)); p = V((-.012, -.0225, .064)); rows(b, [[p + (X * math.cos(TAU * i / 7) * q + Y * math.sin(TAU * i / 7) * q * 1.25) + N * h for i in range(7)] for q, h in ((.0105, -.003), (.0080, .0030), (.0050, .0022))] + [[p - N * .001]], [tone(BARK), tone(BARKL, 1.1), tone(BARKD), tone('#1E1512')])


def crown(tris, fn, k=1.0, lobes=8, seed=5, balls=CROWN, lump=.0024):
    """the leaf mass: big soft pads with knuckles"""
    r = random.Random(seed); objs = []
    for c, rad in balls:
        c = V(c); objs.append(ball(c, tuple(q * k * .86 for q in rad)))
        for i in range(lobes): a = TAU * i / lobes + r.uniform(-.3, .3); z = (-.15, .62)[i % 2] + r.uniform(-.12, .12); q = math.sqrt(1 - z * z) * .80; s = r.uniform(.36, .46) * k; objs.append(ball(c + V((math.cos(a) * q * rad[0], math.sin(a) * q * rad[1], z * rad[2] * .80)), (rad[0] * s, rad[1] * s, rad[2] * s * 1.2)))
    return fuse(objs, tris, fn, voxel=.0032, smooth=1, ground=False, lump=lump, freq=34, dents=0, seed=seed)


TREE = lambda s=1: bent(wob=.003, seed=90)


def litter(b, r, n, r0, r1, f):
    """things fallen in a ring under the tree"""
    for i in range(n): a = TAU * (i + r.uniform(-.35, .35)) / n; q = r.uniform(r0, r1); f(i, V((math.cos(a) * q, math.sin(a) * q * .85, .0012)))


def blossomTree():
    r = random.Random(101); b = Bag('bl'); knot(b); W_, PK, DP = '#FFF4F2', '#FFC9D6', '#E8709A'
    o = crown(500, lambda p, n: mix(tone('#D24F82'), tone('#FFD3DC'), ns(-.50, .85, n.z + .5 * noise.noise(p * 38))), lobes=9); fr = front(r, .6)
    for i, (p, N) in enumerate(spread(o, 53, r, .0190, lambda p, n: n.z > -.40 and fr(p, n))): flower(b, p + N * .0022, N + V((0, -.22, .16)), r.uniform(.0128, .0160), 5, (W_, W_, PK, W_)[i % 4], (DP, DP, '#F2B23C')[i % 3], r, k=.58, cup=.16, edge=1.06, wide=True)
    for p, N in spread(o, 9, r, .045, lambda p, n: n.z < .5 and n.y < .3): pressed(b, p, N, .0215, '#96C24E', r, w=.7)
    litter(b, r, 10, .052, .098, lambda i, p: lying(b, p, UP, .0082, ROUND[::2], (PK, W_)[i % 2], r, stem=False, curl=.2))
    return make('blossomTree', [trunk(330), o, b], 1800, warp=TREE())


def orchardTree():
    r = random.Random(102); b = Bag('ap'); knot(b); G = ('#4E8A34', '#66A63C', '#3F7C32', '#7DB646')
    o = crown(420, lambda p, n: mix(tone('#1F4A28'), tone('#3E7A32'), ns(-.6, .7, n.z))); fr = front(r)
    for i, (p, N) in enumerate(spread(o, 96, r, .0160, lambda p, n: n.z > -.5 and fr(p, n))): pressed(b, p, N, r.uniform(.0265, .0325), G[i % 4], r, w=.76)
    ap = lambda u: mix(tone('#A81E1C'), tone('#F03A24'), ns(-.7, .4, u.z)) if u.z < .75 else tone('#F2A23A')
    for p, N in spread(o, 14, r, .040, lambda p, n: -.6 < n.z < .5 and (n.y < .25 or p.z > .25)): q = p + N * .0085 - UP * .004; pinch(b, q, (.0138, .0138, .0128), r, ap, sub=1, jit=.03, gloss=.5)
    for x, y in ((-.058, -.050), (.066, -.034), (.040, -.066)): pinch(b, (x, y, .0110), (.0130, .0130, .0118), r, ap, sub=1, jit=.03, gloss=.5, rot=(.5, .3, 0))
    return make('orchardTree', [trunk(330), o, b], 1800, warp=TREE())


RUSTS = ('#D9541E', '#F08A24', '#F2B632', '#B93A1C', '#E86F22', '#F6C94A')


def rustTree():
    r = random.Random(103); b = Bag('ru'); knot(b); reg = [(V(c), RUSTS[i]) for (c, _), i in zip(CROWN, (1, 0, 3, 4, 2, 1, 0))]; fr = front(r)
    def near(p): return min(reg, key=lambda q: (q[0] - p).length + .020 * noise.noise(p * 40))[1]
    o = crown(420, lambda p, n: tuple(c * (.44 + .36 * ns(-.6, .7, n.z)) for c in tone(near(p))), k=.94)
    for i, (p, N) in enumerate(spread(o, 104, r, .0155, lambda p, n: n.z > -.55 and fr(p, n))): pressed(b, p, N, r.uniform(.0260, .0320), near(p) if r.random() < .60 else r.choice(RUSTS), r, w=.72, lift=.42)
    litter(b, r, 18, .044, .112, lambda i, p: lying(b, p, UP + V((r.uniform(-.2, .2), r.uniform(-.2, .1), 0)), r.uniform(.0120, .0150), BEECH, RUSTS[(i * 5) % 6], r, curl=.16, stem=False))
    return make('rustTree', [trunk(330), o, b], 1800, warp=TREE())


TWIGS = [([(-.078, -.022, .170), (-.110, -.034, .176), (-.134, -.030, .204)], [.0070, .0058, .0040]), ([(-.104, -.020, .200), (-.116, -.018, .234), (-.140, -.014, .252)], [.0068, .0054, .0038]), ([(-.100, -.020, .196), (-.086, -.030, .232), (-.092, -.028, .262)], [.0062, .0052, .0038]),
         ([(.080, -.026, .162), (.112, -.044, .166), (.136, -.042, .190)], [.0068, .0056, .0040]), ([(.108, -.024, .190), (.118, -.020, .224), (.144, -.016, .240)], [.0066, .0054, .0038]), ([(.100, -.024, .186), (.088, -.036, .220), (.096, -.030, .252)], [.0062, .0050, .0038]),
         ([(-.012, .010, .190), (.018, -.012, .220), (.040, -.018, .258)], [.0070, .0056, .0040]), ([(-.004, .004, .230), (-.034, -.006, .258), (-.046, -.004, .296)], [.0070, .0056, .0040]), ([(.010, .006, .262), (.004, .002, .300), (.018, .000, .326)], [.0064, .0052, .0040]), ([(.010, .006, .262), (.040, .010, .286), (.056, .008, .314)], [.0064, .0050, .0038]),
         ([(.048, .056, .220), (.040, .060, .262), (.050, .062, .290)], [.0066, .0052, .0038]), ([(.050, .054, .190), (.082, .050, .226), (.098, .052, .262)], [.0064, .0052, .0038]), ([(-.056, .040, .200), (-.078, .050, .240), (-.076, .050, .280)], [.0066, .0052, .0038])]


def robin(b, p, s, r, ang=0.0):
    """round as an orange. s: half its height"""
    i0 = len(b.v); br, rd, cr = tone('#8A5E3A'), tone('#F0501E'), tone('#F4E6CC')
    def coat(u): return (rd if u.z > -.45 else cr) if u.y < -.38 and u.z < .62 else (cr if u.z < -.5 else br)
    pinch(b, (0, 0, 0), (.86, .90, .95), r, coat, sub=2, jit=.02); stick(b, [(0, .60, -.10), (0, 1.45, .28)], [.30, .20], C('#6E4A2E'), n=4, flat=.5)
    b.add([(-.17, -.80, .34), (.17, -.80, .34), (0, -.78, .54), (0, -1.24, .34)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], C('#3A2E28', .3), None, V((0, -1, 0)))
    for q in (-1, 1): blob(b, (q * .40, -.66, .50), .135, C(BLACK, 1.0)); blob(b, (q * .36, -.78, .57), .05, C(WHITE, .9)); b.add([(q * .80, -.25, .25), (q * .92, .20, -.05), (q * .40, 1.05, -.12), (q * .74, .25, .45)], [(0, 1, 3), (1, 2, 3)], C('#5E3F26'), None, V((q, .2, .3)))
    M = Matrix.Translation(p) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Scale(s, 4); b.v[i0:] = [M @ q for q in b.v[i0:]]


def bareTree():
    r = random.Random(104); b = Bag('br'); knot(b); s = []
    for pts, rad in LIMBS + TWIGS:       # snow lies along whatever is flat enough to hold it
        P, R = [V(p) for p in pts], rad
        for i in range(len(P) - 1):
            d = P[i + 1] - P[i]; f = math.hypot(d.x, d.y) / d.length
            if f < .30: continue
            k = .62 + .62 * f; q = [P[i] + (P[i + 1] - P[i]) * t for t in (.04, .5, .98)]; w = [(R[i] + (R[i + 1] - R[i]) * t) for t in (.04, .5, .98)]
            s.append(tube([p + UP * h * .80 for p, h in zip(q, w)], [max(.0046, h * k * m) for h, m in zip(w, (.9, 1.12, .9))]))
    for x, y, z, q in ((0, 0, .120, .017), (-.066, -.024, .148, .0125), (.070, -.028, .144, .0125), (-.014, .012, .197, .011), (.052, .052, .190, .011)): s.append(ball((x, y, z), (q, q, q * .62)))
    s += [ball((-.030, -.006, -.002), (.038, .034, .016)), ball((.034, .008, -.002), (.042, .036, .017)), ball((-.002, .026, -.002), (.044, .028, .017)), ball((.012, -.030, -.003), (.044, .024, .013)), ball((-.020, -.032, -.003), (.024, .016, .010))]
    sn = fuse(s, 530, snowy, voxel=.0021, smooth=1, lump=.0008, dents=0, seed=6); robin(b, (.050, -.029, .1640), .0200, r, -.62)
    return make('bareTree', [trunk(740, TWIGS), sn, b], 1500, warp=TREE())


# ================================================================ window boxes
def trough(b, r):
    """the box under village.flowerBox, stave for stave"""
    for s_, ang in ((-1, 0), (1, math.pi)):
        for i in range(2): a = At(0, s_ * .015, .012 + .0135 * i, ang); slab(b, a(0, 0, -.002), rect(.104, .0128, .002, full=True), .006, C(('#4F8F88', '#5E9E96')[i]), **a.k, tint=jt(r, .08), r=r, jit=.0008, mid=s_ < 0)
    for s_ in (-1, 1): a = At(s_ * .050, 0, .0185, s_ * math.pi / 2); slab(b, a(0, 0, -.002), rect(.034, .028, .002, full=True), .006, C('#4F8F88'), **a.k, mid=True); [stick(b, [(s_ * .040, y, 0), (s_ * .040, y, .008)], .0060, C(DWOOD), n=4) for y in (-.009, .009)]
    slab(b, (0, 0, .024), rect(.098, .028, .002, full=True), .006, C('#5E4030'), X=(1, 0, 0), Y=(0, 1, 0))
def sized(k): return lambda p: p * k                                 # brings a finished piece to its exact size
BOX = lambda: bent(wob=.0025, seed=62)


def flowerBoxP():
    r = random.Random(111); b = Bag('fp'); trough(b, r)
    for i in range(9):
        x = -.043 + .0108 * i; y = (-.006, .006)[i % 2]; h = (.050, .062)[i % 2] + r.uniform(-.003, .003); c = ('#EE3B2E', '#FFC928', '#F2719C', '#FFF2E2', '#EE3B2E', '#F2719C', '#FFC928', '#A65BC4', '#EE3B2E')[i]; p = V((x + r.uniform(-.002, .002), y - .003, h)); stalk(b, [(x, y, .028), p + UP * .002], .0019, tone('#5E9438')); cup(b, p, (r.uniform(-.12, .12), -.16, 1), .0082, .0185, c, r, eye=tuple(q * .35 for q in tone(c)), zig=.24, base=.86, flare=.90, gloss=.15, deep=.55)
        for k in (0, 1): a = r.uniform(-.5, .5) + math.pi * k - 1.57 * (i % 2); o = V((x, y, .026)); d = V((math.cos(a), math.sin(a) * .7 - .25, 0)); spike(b, o, o + d * .014 + UP * .026, .0042, tone('#3F7434'), tone('#8CC05A'), o + d * .004 + UP * .015)
    return make('flowerBoxP', [b], 1000, warp=BOX())


def flowerBoxS():
    r = random.Random(112); b = Bag('fs'); trough(b, r); G = ('#5C9A3C', '#74B048', '#4A8438')
    lv = [ball((-.048 + .0137 * i, r.uniform(-.003, .003), .036), (.013, .0150, .0120)) for i in range(8)] + [ball((x, -.0195, .026), (.012, .0085, .0100)) for x in (-.038, -.010, .020, .044)] + [ball((x, -.0225, .016), (.0085, .0065, .0100)) for x in (-.036, .022)]
    o = fuse(lv, 145, lambda p, n: mix(tone('#24502A'), tone('#467E34'), ns(-.5, .7, n.z)), voxel=.0022, ground=False, lump=.0010, dents=0, seed=2)
    for i, (p, N) in enumerate(spread(o, 20, r, .0110, lambda p, n: n.y < .30 and n.z > -.3)): lying(b, p, N, .0088, SCAL, G[i % 3], r, curl=.10, stem=False, vein=.62, edge=1.12)
    for i, (x, y, z, c) in enumerate(((-.043, -.008, .053, 0), (-.026, .005, .059, 1), (-.009, -.007, .054, 0), (.009, .006, .060, 2), (.025, -.007, .054, 0), (.043, .001, .057, 1), (-.036, -.027, .029, 1), (.021, -.028, .027, 0), (-.009, -.025, .036, 2))):
        q = .0098 if i < 6 else .0086; t = tone(('#F0322C', '#F4588C', '#FF8A5A')[c]); pinch(b, (x, y, z), (q, q, q * .85), r, lambda u: tuple(k * (.50 + .42 * (u.z * .5 + .5)) for k in t), sub=1, jit=.10)
        for a, el in ((r.uniform(-.3, .3) - 1.0, .45), (r.uniform(-.3, .3) - 2.3, .55), (r.uniform(-.4, .4) - 1.6, 1.15)): N = V((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))); flower(b, V((x, y, z)) + N * q * .88, N, .0070, 5, tuple(k * 1.14 for k in t), tuple(k * .55 for k in t), r, k=.66, cup=.05)
    return make('flowerBoxS', [o, b], 1000, warp=BOX())


def flowerBoxA():
    r = random.Random(113); b = Bag('fa'); trough(b, r)
    for i, (x, y, q, cs) in enumerate(((-.036, -.004, 1.0, ('#FFB8DC', '#E05AAC', '#9A4FB0', '#5E8E62')), (-.006, -.007, .92, ('#FFF4DC', '#F4E3B4', '#A9C26A', '#5E8E54')), (.025, -.004, 1.04, ('#FF9ACB', '#D0469E', '#8C46A8', '#568A5E')))):
        c = V((x, y, .034)); pinch(b, c + UP * .009, (.0054, .0054, .0052), r, shaded(cs[0], .8, 1.2), sub=1)
        for k, (n, L, w, el, z) in enumerate(((5, .0110, .0118, 1.0, .006), (6, .0165, .0140, .62, .002), (7, .0205, .0150, .22, -.002))):
            for j in range(n):
                a = TAU * (j + .5 * k) / n + i; d = V((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))) * q; X = V((-math.sin(a), math.cos(a), 0)); N = X.cross(d).normalized(); N = -N if N.z < 0 else N; o = c + UP * z; t0, t1 = tone(cs[k]), tone(cs[k + 1]); fr = r.uniform(.8, 1.2)
                b.add([o - X * w * .2, o + X * w * .2, o + d * L * .7 + X * w * .56 + N * .0018 * fr, o + d * L * 1.02 + X * w * .22 - N * .0008, o + d * L * 1.02 - X * w * .22 + N * .0020 * fr, o + d * L * .7 - X * w * .56 - N * .0004, o + d * L * .55 - N * .0014], [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)], P_(.05), [t0, t0] + [jog(r, t1, .08) for _ in range(4)] + [mix(t0, t1, .25)], N)
    for x, y, h in ((-.047, .009, .055), (-.021, .010, .062), (.009, .010, .058), (.046, .003, .055)):
        stalk(b, [(x, y, .026), (x + .001, y - .001, h)], .0017, tone('#6B4630'))
        for k in range(4): a = 2.2 * k + x * 90; pinch(b, (x + math.cos(a) * .0042, y + math.sin(a) * .0040 - .002, h - .0040 * k + .003), .0050, r, shaded(('#F24A1E', '#F98A1E')[k % 2], .75, 1.15), gloss=.55, sub=1, jit=.02, full=True)
        if x != -.047: lying(b, (x + .007, y - .005, h * .60), (.4, -.8, .6), .0098, BEECH, '#D9641E', r, curl=.1, stem=False)
    return make('flowerBoxA', [b], 1000, warp=BOX())


def fir(b, p, h, w, r, tiers=3, n=6):
    """a little evergreen: skirts of needles, each with snow on its shoulders"""
    p = V(p); g0, g1 = tone('#14402C'), tone('#3E8A56')
    for k in range(tiers):
        z0 = h * (.10 + .27 * k); q = w * (1 - .24 * k); z1 = z0 + h * (.40 if k < tiers - 1 else .46); ph = r.uniform(0, 1)
        def ring(m, z, zig, o=.80): return [p + V((math.cos(TAU * (i + ph) / n) * q * m * (1 if i % 2 else o), math.sin(TAU * (i + ph) / n) * q * m * (1 if i % 2 else o), z - (zig if i % 2 else 0))) for i in range(n)]
        rows(b, [ring(1, z0, h * .06), ring(.42, z0 + (z1 - z0) * .56, 0, 1)], [[g1 if i % 2 else tuple(c * .7 for c in g1) for i in range(n)], g0]); rows(b, [ring(.66, z0 + (z1 - z0) * .42, h * .035, .70), [p + UP * (z1 + h * .02)]], [tone(SNOW), tone('#FFFFFF')])


def flowerBoxW():
    r = random.Random(114); b = Bag('fw'); trough(b, r)
    for x, y, h, w in ((-.040, .002, .046, .0150), (-.016, .005, .058, .0165), (.040, .003, .050, .0155)): fir(b, (x, y, .024), h, w, r)
    for i in range(9): a = TAU * i / 9 + .2; o = V((.012, .000, .030)); d = V((math.cos(a), math.sin(a) * .8, .75 + .4 * (i % 2))); spike(b, o, o + d * .020, .0048, tone('#1F5236'), tone('#4F9256'))       # a sprig of fir with berries
    for k in range(6): a = 1.05 * k; pinch(b, (.012 + math.cos(a) * .0062, -.004 + math.sin(a) * .0050, .046 + .003 * (k % 2)), .0048, r, shaded('#E8261E', .8, 1.15), sub=1, gloss=.6)
    s = [tube([(-.053, -.013, .0345), (-.02, -.014, .0355), (.02, -.013, .0350), (.053, -.013, .0345)], [.0052, .0066, .0056, .0062]), tube([(-.052, .012, .034), (0, .013, .035), (.052, .012, .034)], [.0055, .006, .0055]), ball((-.028, -.006, .034), (.012, .009, .005)), ball((.027, -.006, .034), (.013, .009, .0055)), ball((0, -.004, .033), (.012, .009, .004)), ball((-.050, 0, .034), (.006, .013, .0055)), ball((.050, 0, .034), (.006, .013, .0055))]
    s += [ball((x, -.0185, z), (w, .0042, h)) for x, z, w, h in ((-.034, .031, .008, .0065), (-.008, .032, .006, .0050), (.018, .030, .0085, .0080), (.042, .032, .006, .0050))]
    return make('flowerBoxW', [fuse(s, 260, snowy, voxel=.0019, ground=False, lump=.0006, dents=0, seed=4), b], 1000, warp=BOX())


# ================================================================ spring
def daffodils():
    r = random.Random(121); b = Bag('df')
    for i, (x, y, h) in enumerate(((-.040, -.012, .040), (-.018, -.022, .034), (.010, -.020, .040), (.037, -.012, .036), (-.030, .012, .056), (-.002, .006, .060), (.026, .012, .054), (.046, .014, .046))):
        o = V((x * .72, y * .7 + .004, 0)); p = V((x, y, h)); N = V((r.uniform(-.35, .35) + x * 4, -1, .62 + r.uniform(-.1, .15))).normalized(); stalk(b, [o, p + V((0, .004, -.004)) - N * .003], .0020, [tone('#3F7434'), tone('#7CB04C')])
        flower(b, p, N, .0168 * r.uniform(.94, 1.06), 6, ('#FFD92E', '#FFE04A', '#FFF0A0')[i % 3], '#F0A81E', r, k=.50, cup=-.04, back=.12); X, Y, N = axes(N, r.uniform(0, 1))
        rg = lambda q, z, zz=0: [p + (X * math.cos(TAU * j / 6) + Y * math.sin(TAU * j / 6)) * q + N * z for j in range(6)]; rows(b, [rg(.0052, 0), rg(.0074, .0112), [p + N * .0035]], [tone('#F09A1A'), tone('#FF8A14'), tone('#A84A0C')])
    for i in range(12): a = TAU * i / 12 + .2; o = V((math.cos(a) * .024, math.sin(a) * .013, 0)); d = V((math.cos(a) * .024, math.sin(a) * .012 - .004, 0)); h = r.uniform(.034, .046); spike(b, o, o + d + UP * h, .0038, tone('#35702F'), tone('#86BE52'), o + d * .35 + UP * h * .6)
    return make('daffodils', [b], 500)


def crocus():
    r = random.Random(122); b = Bag('cr')
    for x, y, z, c, lo in ((-.0135, -.004, .006, '#8E4FD0', '#E9DDF6'), (.0005, -.011, .005, '#FFC61E', '#E08A16'), (.0140, -.003, .006, '#A56BE0', '#EFE4F8'), (-.0050, .008, .010, '#F4ECFC', '#A886D8'), (.0090, .010, .009, '#7C3FC0', '#D8C4EE')): cup(b, (x, y, z), (x * 16, -.24 + y * 8, 1), .0078, .0165, c, r, n=6, eye='#FF9A1A', zig=.26, base=.62, flare=1.02, low=lo, deep=.42)
    tuft(b, r, 13, .020, .017, '#3C7A34', '#8CC458', lean=.75, w=.0026)
    return make('crocus', [b], 160, warp=sized(.90))


def nestBox():
    r = random.Random(123); b = Bag('nb'); a = At(0, -.022, .090)
    stick(b, [(.004, .004, -.002), (.001, .003, .040), (.002, .004, .098)], [.0084, .0066, .0062], C('#8A6A4A'), n=6)
    tl = '#4FA39A'; blk = [(-.026, -.022), (.026, -.022), (.026, .024), (-.026, .024)]; hb, hf = .150, .134       # walls, taller behind
    for i, (q, ang, w) in enumerate((((0, -.022), 0, .056), ((.027, .001), math.pi / 2, .048), ((0, .024), math.pi, .056), ((-.027, .001), -math.pi / 2, .048))): w2 = w / 2; h0, h1 = ((.046, .046), (.046, .062), (.062, .062), (.062, .046))[i]; f = At(q[0], q[1], .086, ang); slab(b, f(0, 0, -.003), [(-w2, 0), (w2, 0), (w2 * .97, h1), (-w2 * .97, h0)], .006, C(('#F4A79C', '#E58F86', '#D97C78', '#E58F86')[i]), **f.k, tint=jt(r, .05))
    slab(b, (0, .001, .086), rect(.052, .046, .002), .003, C(DWOOD), X=(1, 0, 0), Y=(0, -1, 0))
    X, Y = V((1, 0, 0)), V((0, 1, .30)); slab(b, (0, .0045, .1420), rect(.070, .054, .004, full=True), .0075, C(tl), X=X, Y=Y, mid=True, tint=jt(r, .04), r=r, jit=.0012); stick(b, [(-.034, .027, .1535), (.034, .028, .1530)], .0044, C('#2F7F78'), n=5)
    for x in (-.011, .012): stick(b, [(x, -.0200, .1430), (x + .001, .026, .1570)], [.0022, .0022], C('#2F7F78'), n=3)
    f = At(0, -.0252, .1085); frame(b, f(), circ(.0165, 10), .0042, .004, C('#FFF1D8'), **f.k); fan(b, [f(x, z, .0006) for x, z in circ(.0168, 10)], f(0, 0, .0006), tone('#2A1A14'), tone('#1A100C'))
    def wren(u): return tone('#F6E2B8') if u.z < -.05 and u.y < .1 else tone('#A8662F') if u.z < .85 else tone('#85491F')
    H = V((.0005, -.0290, .1085)); pinch(b, H, (.0148, .0125, .0138), r, wren, sub=2, jit=.015)
    for q in (-1, 1): blob(b, H + V((q * .0068, -.0098, .0040)), .0040, C(BLACK, 1.0)); blob(b, H + V((q * .0068 - .0011, -.0130, .0062)), .0015, C(WHITE, .9)); stick(b, [H + V((q * .0034, -.0082, .0126)), H + V((q * .0086, -.0068, .0106)), H + V((q * .0132, -.0052, .0048))], [.0013, .0019, .0012], C('#FFEFCB'), n=3)
    b.add([H + V(q) for q in ((-.0026, -.0112, -.0012), (.0026, -.0112, -.0012), (0, -.0112, .0016), (.0004, -.0185, .0014))], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], C('#5A3E28', .3), None, V((0, -1, 0)))
    stick(b, [(0, -.024, .0885), (.001, -.0380, .0880)], .0026, C('#8A6A4A'), n=4)
    for x, y, z in ((.012, -.032, .0955), (-.013, -.031, .0960)): stick(b, [(x * .7, -.026, z), (x * 1.2, y - .003, z - .008)], .0012, C('#D9B66A'), n=3)       # nest straw
    pinch(b, (.002, .003, .002), (.022, .019, .010), r, shaded('#6F9A3E', .6, 1.15), sub=1, jit=.12)
    for x, y, c in ((-.014, -.013, '#FFD92E'), (.013, -.015, '#FFF0F0'), (.001, -.019, '#FFD92E')): flower(b, (x, y, .0105), (x * 14, -.7, 1), .0082, 5, c, '#F08A1E', r, k=.6, wide=True)
    return make('nestBox', [b], 500, warp=bent(kx=.05, wob=.0025, seed=123))


# ================================================================ summer
def sunflowers():
    r = random.Random(131); b = Bag('sf'); g0, g1 = tone('#3E6E2C'), tone('#6FA03C')
    for i, (x, y, h, R, tx) in enumerate(((-.026, -.010, .150, .0350, -.18), (.004, .010, .204, .0400, .05), (.030, -.004, .168, .0360, .22))):
        N = V((tx, -1, .42)).normalized(); p = V((x, y - .008, h)); q = V((x * .5, y * .6, 0)); stalk(b, [q, V((x * .85, y + .001, h * .5)), V((x, y + .008, h * .94)), p - N * .004], [.0062, .0052, .0046, .0050], [g0, g1, g1, g1], n=5)
        for k in range(5): z = h * (.20 + .13 * k); a = 2.4 * k + i * 1.3; a = a if math.sin(a) < .5 else -a; leaf(b, (x * (.5 + z / h * .45), y * .8, z), (math.cos(a), math.sin(a) - .25, .35), .036 - .002 * k, .026, P_(.05), tint=jog(r, tone(('#5E9A38', '#4C8632')[k % 2]), .08), droop=.42)
        flower(b, p - N * .0020, N, R, 12, '#FFB81C', '#E88A12', r, k=.66, cup=.02, back=.14, spin=.1); flower(b, p + N * .0012, N, R * .84, 12, '#FFD432', '#F09A16', r, k=.64, cup=.16, spin=.1 + TAU / 24)
        X, Y, N = axes(N); rg = lambda q_, z: [p + (X * math.cos(TAU * j / 12) + Y * math.sin(TAU * j / 12)) * q_ * R + N * z * R for j in range(12)]; rows(b, [rg(.50, .04), rg(.44, .22), rg(.24, .24), [p + N * R * .17]], [tone('#5A2E12'), [tone(('#8A4E1E', '#6A3614')[j % 2]) for j in range(12)], tone('#4A2410'), tone('#7E9A3A')])
    pinch(b, (0, 0, .001), (.034, .022, .012), r, shaded('#5E8A34', .55, 1.1), sub=1, jit=.15); tuft(b, r, 9, .040, .026, '#3F7432', '#8CBC50', lean=.7, w=.0046)
    return make('sunflowers', [b], 900, warp=bent(wob=.003, seed=131))


def parasol():
    r = random.Random(132); b = Bag('pa'); A_, B_ = '#EE6A54', '#FFF0D4'; st = fuse([ball((.012, .008, .004), (.032, .027, .019)), ball((.022, .012, .010), (.018, .016, .013))], 110, lambda p, n: mix(tone('#5E646C'), tone('#A2A4A4'), ns(-.3, .8, n.z)), voxel=.003, lump=.002, seed=2)
    D = V((.10, .03, 1)).normalized(); o = V((.012, .008, .012)); top = o + D * .172; stick(b, [o, top], [.0036, .0033], C('#E9D9B4'), n=5); tilt = V((.02, -.24, 1)).normalized(); X, Y, N = axes(tilt); c = top - N * .006; n = 8
    def ring(q, z, ph=0.0, sc=0.0): return [c + (X * math.cos(TAU * i / (2 * n) + ph) + Y * math.sin(TAU * i / (2 * n) + ph)) * q * (1 if i % 2 == 0 else .945) - N * (z + (sc if i % 2 else 0)) for i in range(2 * n)]
    r1, r2, r3 = ring(.034, .0045), ring(.077, .0270), ring(.081, .0400, 0, .0050)
    for g in range(n):       # eight gores: dark seams, then a frill
        t = tone((A_, B_)[g % 2], r.uniform(.92, 1.06)); i = [2 * g, 2 * g + 1, (2 * g + 2) % 16]
        b.add([c + N * .002] + [r1[k] for k in i] + [r2[k] for k in i] + [r3[k] for k in i], [(0, 1, 2), (0, 2, 3), (1, 4, 5, 2), (2, 5, 6, 3), (4, 7, 8, 5), (5, 8, 9, 6)], P_(), [t] + [tuple(q * m for q in t) for m in (.94, 1.05, .94, .90, 1.04, .90, .80, .95, .80)], N)
        b.add([c - N * .004] + [r3[k] for k in (i[0], i[2])], [(0, 2, 1)], P_(), tuple(q * .45 for q in t), -N)
    blob(b, top + N * .003, (.0062, .0062, .0070), C('#3E7E78', .3), sub=1, r=r)
    # the deckchair, folded, leaning on the stone
    M = Matrix.Translation((-.030, -.030, 0)) @ Euler((-.42, -.10, .30)).to_matrix().to_4x4(); w = lambda x, y, z: M @ V((x, y, z)); wd = '#B98A54'
    for s_ in (-1, 1): stick(b, [w(s_ * .0225, 0, 0), w(s_ * .0215, 0, .098)], .0040, C(wd), n=4, tint=jt(r)); stick(b, [w(s_ * .0165, .0070, .002), w(s_ * .0170, .0070, .088)], .0036, C('#9A6E40'), n=4, tint=jt(r))
    for z, y in ((.095, 0), (.012, 0), (.084, .007)): stick(b, [w(-.026, y, z), w(.026, y, z)], .0040, C(wd), n=4, tint=jt(r))
    zs = (.094, .066, .038, .014); ys = (-.0045, -.0085, -.0100, -.0050)
    for k in range(5): x0, x1 = -.0185 + .0074 * k, -.0185 + .0074 * (k + 1); t = tone(('#2F8FA0', '#FFF0D4')[k % 2]); b.add([w(x, y, z) for z, y in zip(zs, ys) for x in (x0, x1)], [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(3)], P_(), [tuple(q * m for q in t) for m in (1.05, 1.05, 1, 1, .92, .92, .85, .85)], w(0, -1, 0) - w(0, 0, 0))
    b.add([w(x, y + .002, z) for z, y in ((.094, -.0045), (.038, -.0100), (.014, -.0050)) for x in (-.0185, .0185)], [(0, 1, 3, 2), (2, 3, 5, 4)], P_(), tone('#8FB0A8', .7), w(0, 1, 0) - w(0, 0, 0))
    pinch(b, (.050, -.026, .0100), .0115, r, lambda u: tone('#FFF4DC') if abs(u.x) < .3 else tone('#EE4A34') if u.x * u.y > 0 else tone('#FFC928'), sub=2, jit=.0, gloss=.4)       # a beach ball
    return make('parasol', [st, b], 900, warp=bent(wob=.002, seed=132))


def poppy():
    r = random.Random(133); b = Bag('po')
    for i, (x, y, h, R) in enumerate(((-.0130, -.006, .024, .0125), (.0095, -.011, .020, .0120), (-.0010, .008, .035, .0130), (.0165, .005, .030, .0112))):
        N = V((x * 14, -.62, 1)).normalized(); p = V((x, y, h)); stalk(b, [(x * .5, y * .5, 0), p], .0014, [tone('#3F7434'), tone('#7CA84C')]); flower(b, p, N, R, 4, ('#E8200C', '#F42E12')[i % 2], '#A81808', r, k=.82, cup=.36, wide=True, back=.12, spin=.5 + i, edge=1.10)
        X, Y, N = axes(N, i); o = p + N * R * .20; fan(b, [o + (X * math.cos(TAU * j / 6) + Y * math.sin(TAU * j / 6)) * R * .38 for j in range(6)], o + N * R * .20, tone('#140C12'), tone('#2E3026'))
    tuft(b, r, 5, .024, .022, '#4A7A36', '#93BC54', lean=.7, w=.0032)
    return make('poppy', [b], 160, warp=sized(.83))


# ================================================================ autumn
def leafPile():
    r = random.Random(141); b = Bag('lp')
    def col(p, n): k = noise.noise(p * 34 + V((3, 1, 7))) * 1.7 + .5; return tuple(c * (.36 + .30 * ns(-.2, .9, n.z)) for c in mix(tone('#B03A18'), tone('#D9801E'), k))
    o = fuse([ball((-.008, .004, .006), (.056, .044, .040)), ball((.030, -.006, 0), (.036, .032, .022)), ball((-.044, -.008, -.002), (.026, .026, .018)), ball((-.012, .006, .036), (.030, .026, .020))], 120, col, voxel=.0035, lump=.003, dents=6, seed=3)
    for i, (p, N) in enumerate(spread(o, 44, r, .0118, lambda p, n: n.z > -.1 and n.y < .55 and (p - V((.038, -.030, .012))).length > .012)): lying(b, p, N + V((r.uniform(-.25, .25), r.uniform(-.25, .1), .15)), r.uniform(.0130, .0158), (BEECH, BEECH, MAPLE)[i % 7 == 3 and 2 or 0], RUSTS[(i * 5 + i // 6) % 6], r, curl=.10, stem=False, lift=.16)
    for i, (x, y) in enumerate(((-.066, -.028), (.062, -.026), (.018, -.046), (-.030, -.044), (.066, .014))): lying(b, (x, y, .001), UP, .0115, BEECH, RUSTS[(i * 2 + 1) % 6], r, curl=.14)
    # the rake, stood in it to dry
    h0, h1 = V((.038, -.030, .012)), V((.052, .036, .128)); D = (h1 - h0).normalized(); stick(b, [h0, h1], [.0036, .0034], C('#C99A5E'), n=5); X = V((1, 0, -.12)).normalized(); F = X.cross(D).normalized(); F = -F if F.y > 0 else F; stick(b, [h0 - X * .021 + D * .002, h0 + D * .006, h0 + X * .021 + D * .002], .0036, C('#3E7E78'), n=4)
    for k in range(6): s_ = -1 + 2 * k / 5; q = h0 + X * s_ * .019 + D * .004; stick(b, [q, q - D * .010 + F * .006 + X * s_ * .003], [.0021, .0016], C('#3E7E78'), n=3)
    return make('leafPile', [o, b], 700, warp=sized(.88))


def leafDrift():
    r = random.Random(142); b = Bag('ld'); at = ((-.064, .004, 0), (-.046, -.014, 1), (-.040, .014, 0), (-.026, -.002, 2), (-.016, -.022, 0), (-.010, .018, 1), (.002, -.004, 0), (.014, .016, 2), (.018, -.018, 1), (.030, .002, 0), (.044, -.012, 2), (.046, .014, 0), (.064, .002, 1), (-.030, .032, 2), (.030, .032, 0), (-.062, -.024, 2), (.060, -.026, 0))
    for i, (x, y, k) in enumerate(at): lying(b, (x, y, .0010 + .0012 * (i % 3)), UP + V((r.uniform(-.14, .14), r.uniform(-.18, .06), 0)), (.0150, .0132, .0140)[k] * r.uniform(.92, 1.14), (BEECH, MAPLE, OAKY)[k], ('#F08A24', '#D9441C', '#F6C23A', '#C24A1C', '#F2A42C', '#E0601E')[(i * 5 + k) % 6], r, curl=.10, lift=.08)
    return make('leafDrift', [b], 260)


def pumpkin(c, R, H, col, r, ribs=9, tris=170, tilt=(0, 0, 0), lo=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=ribs * 8, v_segments=28, radius=1); M = Euler(tilt).to_matrix(); ph = r.uniform(0, 6); wob = [r.uniform(.94, 1.05) for _ in range(ribs)]
    for v in bm.verts:
        a = math.atan2(v.co.y, v.co.x) + ph; q = math.hypot(v.co.x, v.co.y); z = v.co.z; k = (a / TAU * ribs) % 1; w = wob[int(a / TAU * ribs) % ribs]; rib = 1 - .20 * (1 - math.sin(k * math.pi) ** .55); q2 = q ** .72 * rib * w; zz = math.copysign(abs(z) ** .9, z) * (1 - .34 * math.exp(-(q / .30) ** 2)) * (1 - .10 * (1 - math.sin(k * math.pi))); v.co = M @ V((math.cos(a - ph) * q2 * R, math.sin(a - ph) * q2 * R, zz * H)) + V(c)
    o = K._finish('pk', bm, P_(.28), lump=.0010, dents=3, dent=.0016); thin(o, tris); C_ = V(c); t, d = tone(col), tone(lo or '#B8480E')
    def fn(p, n): q = M.inverted() @ (p - C_); a = math.atan2(q.y, q.x) + ph; k = math.sin(((a / TAU * ribs) % 1) * math.pi); return tuple(x * (.80 + .28 * ns(-.6, .8, n.z)) for x in mix(d, t, ns(.05, .62, k)))
    paint(o, fn); o['keep'] = 1; return o


def pumpkins():
    r = random.Random(143); b = Bag('pk'); big = [pumpkin((-.022, .008, .031), .0345, .0290, '#F47A18', r, 9, 210, (.10, -.08, 0)), pumpkin((.034, .000, .0235), .0260, .0215, '#F9A22A', r, 8, 160, (-.12, .16, 0), '#C8641A'), pumpkin((.002, -.032, .0180), .0205, .0160, '#E2571A', r, 8, 130, (.1, .12, 0), '#9A3010')]
    straw = fuse([ball((-.018, .002, 0), (.050, .036, .0085)), ball((.030, -.006, 0), (.036, .032, .0080)), ball((0, -.030, 0), (.034, .020, .0070))], 80, lambda p, n: tone('#D9A840', .60 + .4 * ns(0, .9, n.z)), voxel=.003, lump=.0016, dents=0, seed=3)
    for i in range(25): a = TAU * i / 25 + r.uniform(-.1, .1); q = V((math.cos(a) * .046, math.sin(a) * .034 - .006, .005)); a += r.uniform(-.8, .8); spike(b, q, q + V((math.cos(a) * r.uniform(.018, .026), math.sin(a) * .016, r.uniform(-.002, .008))), .0026, tone('#C9942E'), tone('#F6D270'))
    for (x, y, z), s, d in (((.031, .004, .042), .9, (.5, -.3)), ((.000, -.033, .0315), .75, (-.5, -.2))): p = V((x, y, z)); stick(b, [p - UP * .003, p + UP * .007 * s, p + V((d[0] * .012, d[1] * .012, .013)) * s], [.0056 * s, .0036 * s, .0044 * s], C('#7A8A3A'), n=5)
    leaf(b, (.036, .000, .043), (1, -.6, .1), .018, .016, P_(), tint=tone('#5E8E3A'), droop=.4); stick(b, [(.030, .004, .044), (.044, -.012, .046), (.050, -.024, .036), (.045, -.028, .028)], [.0018, .0016, .0016, .0010], C('#7A8A3A'), n=3)
    limpet(b, (-.0245, .0060, .0560), (-.20, -.20, 1), .0225, .0240, r, n=10, bands=('#6A5444', '#C9B08A', '#A08464', '#FFF0D0'), rib=.52)
    return make('pumpkins', [*big, straw, b], 800, warp=scaled(.96, .96, bent(wob=.0015, seed=143)))


def limpet(b, p, N, R, H, r, n=12, bands=('#5E4A3A', '#D8BE92', '#8E7050', '#F0DEBA'), gloss=.2, lean=.18, rib=.80):
    """a shell with its growth rings, worn as a hat or round an eye. bands: rim, up, up, tip"""
    X, Y, N = axes(N, .2); p = V(p); m = len(bands) - 1; prof = [(1.06, 0), (.70, .34), (.30, .78)] if m == 3 else [(1.0, 0), (.60, .60)]
    rw = [[p + (X * math.cos(TAU * i / n) + Y * math.sin(TAU * i / n) * .92) * R * q * (1.05 if i % 2 == 0 else .95) + N * H * h + Y * R * lean * h for i in range(n)] for q, h in prof] + [[p + N * H + Y * R * lean]]
    rows(b, rw, [[tone(c, 1.14 if i % 2 == 0 else rib) for i in range(n)] for c in bands[:-1]] + [tone(bands[-1])], gloss)


def heather():
    r = random.Random(144); b = Bag('he'); pinch(b, (0, .001, .001), (.0170, .0140, .0100), r, lambda u: mix(tone('#46602E'), tone('#A03A8C'), ns(-.1, .7, u.z)), sub=1, jit=.10)
    for i in range(39):       # a cushion of small spires, sunflower-seed spacing
        q = math.sqrt((i + .5) / 39); a = 2.39996 * i; d = V((math.cos(a) * q, math.sin(a) * q * .86, 0)); o = d * .0165 + UP * (.0085 * (1 - q * q)); h = (.0230 - .0060 * q) * r.uniform(.72, 1.28); c = i % 3; spike(b, o, o + d * .0070 + UP * h, .0034 * r.uniform(.85, 1.15), tone(('#A62E8E', '#BE3EA0', '#8E2A84')[c]), tone(('#F79ADA', '#FFB4E4', '#E87CCB')[c]))
    for a in (-2.7, -2.0, -1.2, -.4, .6, 2.6): o = V((math.cos(a) * .014, math.sin(a) * .012, .001)); spike(b, o, o + V((math.cos(a) * .012, math.sin(a) * .010, .006)), .0034, tone('#3E5A30'), tone('#8AA850'))
    return make('heather', [b], 160)


def mushrooms():
    r = random.Random(145); b = Bag('mu'); rd = '#EE2E1C'
    for i, (x, y, h, R, tx) in enumerate(((-.0055, .004, .025, .0150, -.10), (.0115, -.005, .0165, .0110, .18), (-.0135, -.010, .0100, .0085, -.22))):
        n = (8, 7, 6)[i]; N = V((tx, -.22, 1)).normalized(); p = V((x, y, h)); X, Y, _ = axes(N); f = V((x + (0, .001, -.001)[i], y + .001, 0)); stalk(b, [f, p], [R * .44, R * .30], [tone('#E8D8B4'), tone('#FFF6E0')], n=4 if i else 5)
        rg = lambda q, z: [p + (X * math.cos(TAU * j / n) + Y * math.sin(TAU * j / n)) * R * q + N * R * z for j in range(n)]; i0, f0 = len(b.v), len(b.f); rows(b, [[p + N * R * .10], rg(1, -.10), rg(.68, .48), [p + N * R * .72]], [tone('#F3DDB0', .8), tone(rd, .80), tone(rd), tone('#FF5638')], .35); skin = BVHTree.FromPolygons(b.v[i0:], [tuple(k - i0 for k in q_) for q_ in b.f[f0:]])
        for a, el, q in (((-2.05, .62, .25), (-.85, .58, .22), (-1.4, 1.20, .20)), ((-1.75, .66, .26), (-.35, .62, .21)), ((-1.35, .74, .29), (-2.9, .70, .21)))[i]:       # white warts
            d = X * math.cos(a) * math.cos(el) + Y * math.sin(a) * math.cos(el) + N * math.sin(el); hit, m, _, _ = skin.ray_cast(p + d * R * 3, -d); U, W, m = axes((m + d).normalized(), a); q *= R; fan(b, [hit + (U * math.cos(TAU * k / 5) + W * math.sin(TAU * k / 5)) * q * r.uniform(.9, 1.1) + m * R * .055 for k in range(5)], hit + m * R * .15, tone('#FFF2DC'), tone('#FFFAF0', 1.1))
    tuft(b, r, 3, .018, .012, '#5E7434', '#A8B050', lean=.9, w=.0030, ph=-1.2)
    return make('mushrooms', [b], 160)


# ================================================================ winter
def snowman():
    r = random.Random(151); b = Bag('sm'); f = V((-.001, -.002, .1200)); body = fuse([ball((0, .002, .030), (.050, .046, .042)), ball((.001, .001, .080), (.0350, .0330, .0310)), ball(f, (.0300, .0285, .0270)), ball((-.030, -.014, 0), (.034, .026, .012)), ball((.034, -.006, 0), (.032, .030, .012)), ball((.004, .030, 0), (.040, .022, .012))], 316, snowy, voxel=.0028, smooth=1, lump=.0014, freq=36, dents=10, dent=.0022, seed=4)
    # a seaside bucket for a hat, pushed back so he can see
    H = V((.16, .34, 1)).normalized(); X, Y, H = axes(H); p = V((-.003, .0085, .1365)); n = 10; rg = lambda q, z: [p + (X * math.cos(TAU * j / n) + Y * math.sin(TAU * j / n)) * q + H * z for j in range(n)]; R_, W_ = tone('#E8382A'), tone('#FFF0D4')
    rows(b, [[p + H * .002], rg(.0282, -.001), rg(.0272, .0055)], [tone('#7A1A14'), tone('#FF5A40'), R_], .35); rows(b, [rg(.0252, .0050), rg(.0228, .0190)], [W_, W_], .35); rows(b, [rg(.0232, .0188), rg(.0212, .0275), [p + H * .0284]], [R_, R_, tone('#F04A36')], .35)
    stick(b, [p + X * .0285 + H * .003, p + X * .0350 - Y * .004 - H * .008, p + X * .0330 - Y * .012 - H * .020], .0021, C('#4A5058', .4), n=4)
    for q in (-1, 1):       # limpet eyes, a periwinkle in each
        d = V((q * .44, -1, .30)).normalized(); e = f + V((d.x * .0284, d.y * .0270, d.z * .0264)); limpet(b, e, d, .0092, .0040, r, n=8, bands=('#8A6A4C', '#E8CFA0', '#E8CFA0'), gloss=.3, lean=0); pinch(b, e + d * .0030, (.0060, .0060, .0066), r, lambda u: tone('#120F10'), sub=1, jit=0, gloss=1.0); blob(b, e + d * .0080 + V((-.0018, 0, .0028)), .0019, C(WHITE, .9))
    # razor shell nose, mussel smile
    n0 = f + V((.000, -.0240, .0005)); D = V((.20, -1, .16)).normalized(); X, Y, D = axes(D); rg = lambda t, q: [n0 + D * t + X * x * q + Y * (y * q - 3.0 * t * t) for x, y in ((.0052, .0008), (.0040, .0032), (-.0040, .0032), (-.0052, .0008), (-.0040, -.0024), (.0040, -.0024))]; rows(b, [rg(0, 1), rg(.016, 1.0), rg(.030, .86), [n0 + D * .0308 - Y * .003]], [tone('#B8661E'), tone('#F6A13C'), tone('#EE8A2A'), tone('#7A3E18')], .35)
    for k in range(5): a = -1.57 + (k - 2) * .30; e = -.50 + .060 * (k - 2) ** 2; pinch(b, f + V((math.cos(a) * math.cos(e) * .0300, math.sin(a) * math.cos(e) * .0288, math.sin(e) * .0262)), .0031, r, lambda u: tone('#26323E'), gloss=.5, sub=1)
    # a bladderwrack scarf
    W0, W1 = '#6A641C', '#96882A'; ring_ = [(math.cos(TAU * i / 10) * .0300, math.sin(TAU * i / 10) * .0290, .0950 + .0020 * math.sin(TAU * i / 10 + 1.8)) for i in range(11)]; stick(b, ring_, .0068, C(W0, .35), n=5, loop=True, flat=.9)
    def frond(pts, w): N = V((0, -1, .2)); Q = [V(p) for p in pts]; vs = []; [vs.extend([q - V((1, 0, 0)) * k * w, q + N * .0022, q + V((1, 0, 0)) * k * w]) for q, k in zip(Q, (.7, 1, 1.05))]; e = Q[-1]; vs += [e + V((-w * 1.5, -.001, -.013)), e + V((w * 1.5, -.001, -.011))]; b.add(vs, [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 7, 6), (4, 5, 8, 7), (6, 7, 9), (7, 8, 10)], P_(.35), [tone(W1, .8)] * 3 + [tone(W1)] * 3 + [tone(W1, 1.1)] * 3 + [tone('#C2B044')] * 2, N)
    frond([(-.010, -.0350, .0930), (-.014, -.0405, .0800), (-.017, -.0445, .0650)], .0072); frond([(.003, -.0355, .0930), (.008, -.0405, .0820), (.010, -.0440, .0710)], .0068)
    for x, y, z in ((-.015, -.0420, .083), (.008, -.0425, .084), (-.021, -.0320, .098), (.019, -.0325, .098)): pinch(b, (x, y, z), (.0057, .0046, .0062), r, shaded('#C4B23E', .8, 1.2), sub=1, gloss=.5, jit=.03)
    for s_, pts in ((-1, [(-.030, 0, .084), (-.056, -.008, .096), (-.074, -.010, .118)]), (1, [(.031, 0, .082), (.054, -.012, .086), (.076, -.020, .076)])): stick(b, pts, [.0040, .0034, .0024], C('#8A6A4A'), n=4); q = V(pts[1]); stick(b, [q, q + V((s_ * .010, -.006, .015))], [.0028, .0018], C('#8A6A4A'), n=3)
    for z, y in ((.050, -.0440), (.032, -.0465)): pinch(b, (.001, y, z), (.0056, .0036, .0056), r, shaded('#33404E', .8, 1.2), sub=1, gloss=.3, jit=.04)
    return make('snowman', [body, b], 900)


def snowHeap():
    r = random.Random(152); s = [ball((-.052, .012, 0), (.038, .034, .034)), ball((-.018, .014, .004), (.044, .038, .045)), ball((.026, .012, .002), (.042, .036, .038)), ball((.060, .010, -.002), (.030, .030, .026)), ball((-.030, -.014, -.004), (.034, .024, .022)), ball((.022, -.016, -.006), (.036, .024, .022)), ball((0, .022, .020), (.030, .024, .026))]
    fold = lambda p, n: mix(tone('#9DBFE6'), tone(SNOW, .96), ns(-.05, .92, n.z + .55 * noise.noise(p * 24 + V((2, 5, 1)))))
    return make('snowHeap', [fuse(s, 245, fold, voxel=.0036, smooth=2, push=lambda p, n: V((p.x, min(p.y, .034), p.z)), lump=.0018, freq=26, dents=7, dent=.003, dr=.02, seed=2)], 250)


def snowPatch():
    r = random.Random(153); b = Bag('sp'); n = 24; E = [1 + .26 * noise.noise(V((math.cos(TAU * i / n) * 1.3, math.sin(TAU * i / n) * 1.3, 4.1))) + .10 * math.sin(3 * TAU * i / n + 1) + r.uniform(-.03, .03) for i in range(n)]
    def ring(k, z, m=1): return [V((math.cos(TAU * i / n) * E[i] * .086 * k, math.sin(TAU * i / n) * E[i] * .064 * k, z + (r.uniform(-.0008, .0008) if z else 0))) for i in range(0, n, m)]
    a, c, d = ring(1.0, 0), ring(.965, .0044), ring(.84, .0068); e = ring(.45, .0056, 2); vs = a + c + d + e + [V((0, 0, .0062))]; fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)]; m = n // 2; D, F = 2 * n, 3 * n
    for i in range(m): p, q = i, (i + 1) % m; fs += [(D + 2 * i, D + 2 * i + 1, F + p), (D + 2 * i + 1, D + (2 * i + 2) % n, F + q), (D + 2 * i + 1, F + q, F + p), (F + p, F + q, F + m)]
    b.add(vs, fs, P_(), [tone(SHADE, .95)] * n + [tone('#DCE8F8')] * n + [tone(SNOW)] * n + [tone('#EAF2FD')] * m + [tone(SNOW)], None)
    for i in range(6): p = V((-.040 + .0145 * i, .012 - .0050 * i + (.0042 if i % 2 else -.0042), .0077)); a = -.35; f = V((math.cos(a), math.sin(a), 0)); s = V((-f.y, f.x, 0)); b.add([p - f * .003, p + f * .0085 + s * .0050, p + f * .0050 + s * .0012, p + f * .0096, p + f * .0050 - s * .0012, p + f * .0085 - s * .0050], [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 5, 4)], P_(), tone('#7FA6D0'), UP)       # a gull walked across
    return make('snowPatch', [b], 180, warp=sized(.96))


def holly():
    r = random.Random(154); b = Bag('ho'); G = ('#24783E', '#318C4A', '#1E6838', '#43A056'); cs = [((-.020, .002, .032), (.036, .034, .034)), ((.022, .000, .030), (.034, .032, .031)), ((.000, .006, .056), (.030, .028, .028)), ((0, -.020, .022), (.030, .022, .022))]; fr = front(r, .9)
    o = fuse([ball(*c) for c in cs], 90, lambda p, n: mix(tone('#0E3622'), tone('#1F5A34'), ns(-.5, .7, n.z)), voxel=.003, lump=.002, seed=4)
    HL = [(0, -1), (.58, -.50), (.30, -.08), (.70, .38), (0, 1.25), (-.70, .38), (-.30, -.08), (-.58, -.50)]
    for i, (p, N) in enumerate(spread(o, 34, r, .0125, lambda p, n: n.y < .7 and n.z > -.35 and p.z < .070 and fr(p, n))): d = V((N.x, N.y, -.4)); d = d - N * d.dot(N); X, Y, _ = axes(N); lying(b, p, N, .0142, HL, G[i % 4], r, spin=math.atan2(-d.dot(X), d.dot(Y)) + r.uniform(-.7, .7), curl=-.10, stem=False, gloss=.28, edge=1.22, vein=.80, lift=.24)
    for x, y, z, m in ((-.030, -.034, .042, 3), (.026, -.035, .040, 3), (-.002, -.044, .026, 2), (.004, -.028, .062, 2)):
        for dx, dz in ((-.0045, 0), (.0050, .0012), (.0008, .0080))[:m]: pinch(b, (x + dx, y - .002, z + dz), .0060, r, shaded('#F4281C', .75, 1.15), sub=1, gloss=.7, jit=.02)
    sn = fuse([ball((.000, .006, .0790), (.026, .024, .0100)), ball((-.014, .000, .0730), (.018, .018, .0085)), ball((.014, .002, .0725), (.018, .018, .0085)), ball((-.040, .004, .0590), (.017, .020, .0080)), ball((.042, .000, .0560), (.016, .019, .0075)), ball((-.026, -.010, .0660), (.014, .013, .0070))], 135, snowy, voxel=.0024, smooth=2, ground=False, lump=.0010, dents=3, seed=3)
    return make('holly', [o, sn, b], 700, warp=bent(wob=.002, seed=154))


def snowdrops():
    r = random.Random(155); b = Bag('sd'); g0, g1 = tone('#2F6E34'), tone('#6FAE4C')
    for i, (x, y, h, s_) in enumerate(((-.0110, -.004, .025, -1), (.0040, -.009, .021, 1), (-.0010, .005, .033, -1), (.0110, .003, .028, 1))):
        t = V((x, y, h)); p = t + V((s_ * .0050, -.0055, -.0035)); stalk(b, [(x * .5, y * .5, 0), t, p + UP * .0012], [.0014, .0012, .0011], [g0, g1, g1]); N = V((s_ * .25, -.35, -1)).normalized(); X, Y, N = axes(N, .5 * i); n = 6
        ring = lambda q, z, zig=0.0: [p + (X * math.cos(TAU * j / n) + Y * math.sin(TAU * j / n)) * q * (1 + (zig if j % 2 == 0 else -zig)) + N * (z + (.0030 if zig and j % 2 == 0 else 0)) for j in range(n)]; rows(b, [ring(.0068, .0110, .18)[::-1], ring(.0052, .0040)[::-1], [p - N * .0006]], [tone('#FFFFFF', 1.05), tone('#F4F8FF'), tone('#5E9A3E')], .1)
    tuft(b, r, 9, .018, .021, '#2F6E34', '#7CBA58', lean=.55, w=.0030)
    return make('snowdrops', [b], 160, warp=sized(.81))


def icicles():
    r = random.Random(156); b = Bag('ic'); x = -.095; i = 0; ice, deep, tip = tone('#86D0F6'), tone('#4C9FDC'), tone('#DDF6FF', 1.1)
    top = [(-.099, 0, -.0050), (-.060, 0, -.0058), (-.020, 0, -.0050), (.022, 0, -.0058), (.060, 0, -.0050), (.099, 0, -.0050)]; stick(b, top, [.0078, .0090, .0080, .0089, .0082, .0076], C(SNOW), n=6, cap=.2, flat=.62)
    for i, (x, L, w) in enumerate(((-.091, .022, .0068), (-.076, .037, .0086), (-.061, .017, .0058), (-.047, .030, .0074), (-.031, .045, .0098), (-.014, .023, .0066), (.001, .034, .0080), (.015, .013, .0054), (.029, .039, .0090), (.045, .024, .0068), (.060, .044, .0096), (.076, .019, .0062), (.091, .031, .0078))): n = 5 if L > .03 else 4; k = r.uniform(0, 1); rg = lambda q, z: [V((x + math.cos(TAU * (j + k) / n) * q, -.0050 + math.sin(TAU * (j + k) / n) * q, z)) for j in range(n)]; e = V((x + r.uniform(-.0015, .0015), -.0050, -L)); rows(b, [[e]] + ([rg(w * .64, -L * .45)] if L > .03 else []) + [rg(w, -.0085), [V((x, -.0020, -.0008))]], [tip] + ([ice] if L > .03 else []) + [deep, tone('#C4E4F8')], .75)
    o = make('icicles', [b], 260, ground=False, ao=.02)
    for _, objs in o.parts.values():
        for q in objs:
            for v in q.data.vertices: v.co.z = min(0, v.co.z)
    return o


def sledge():
    r = random.Random(157); b = Bag('sl'); rd = '#E03A2A'
    for s_ in (-1, 1): stick(b, [(s_ * .0262, .054, .0050), (s_ * .0268, .018, .0040), (s_ * .0268, -.024, .0040), (s_ * .0262, -.044, .0100), (s_ * .0250, -.052, .0220), (s_ * .0245, -.046, .0300)], [.0046, .0048, .0048, .0046, .0042, .0036], C(rd, .3), n=5, flat=.9, tint=jt(r, .05)); [stick(b, [(s_ * .0264, y, .004), (s_ * .0225, y, .020)], .0040, C('#A87848'), n=4) for y in (.040, -.018)]
    for i, x in enumerate((-.0170, .0000, .0172)): slab(b, (x, .006, .0190), rect(.0150, .092 - .004 * (i != 1), .003, full=True), .0062, C(('#D9A562', '#E6B674', '#CF9A56')[i]), X=(1, 0, 0), Y=(0, 1, 0), tint=jt(r, .05), r=r, jit=.0010)
    for y in (.038, -.026): slab(b, (0, y, .0250), rect(.060, .0095, .002), .0036, C('#A87848'), X=(1, 0, 0), Y=(0, 1, 0), tint=jt(r, .05))
    stick(b, [(-.0285, -.047, .0290), (.0285, -.047, .0290)], .0040, C('#A87848'), n=4)
    stick(b, [(-.0210, -.048, .0290), (-.028, -.066, .0060), (-.010, -.078, .0024), (.010, -.070, .0024), (.028, -.062, .0060), (.0210, -.048, .0290)], .0025, C('#E8C98A'), n=3, per=2)
    sn = fuse([ball((-.006, .030, .0275), (.018, .015, .0060)), ball((.010, .036, .0275), (.012, .011, .0050))], 47, snowy, voxel=.0022, ground=False, lump=.0006, dents=0)
    return make('sledge', [sn, b], 400)


# ================================================================ run
BUILD_S = [blossomTree, daffodils, crocus, nestBox, flowerBoxP, orchardTree, sunflowers, parasol, poppy, flowerBoxS, rustTree, leafPile, leafDrift, pumpkins, heather, mushrooms, flowerBoxA, bareTree, snowman, snowHeap, snowPatch, holly, snowdrops, icicles, sledge, flowerBoxW]

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; table = {f.__name__: f for f in BUILD_S}
    export('xseasons' if args else 'seasons', [table[n]() for n in ([] if args == ['draft'] else args) or table])
