"""The shore: rocks, pools, weed, driftwood, walls, ruins and tools.  Pack `shore`.
tools/blender.sh art/shore.py                 builds everything into public/models/shore.glb
tools/blender.sh art/shore.py rockA kelpB     builds just those into the scratch pack public/models/xshore.glb

The helpers at the top are shared with art/sets.py. They work in GAME UNITS (the player is 1.9 tall) and add three
things the kit lacks: colour that varies across one mesh (a paint function or a colour per vertex), exact triangle
counts per piece, and a Bag that collects many tiny low-poly pieces (barnacles, straps, pebbles) into one mesh.
"""
import clay as K
from clay import *
from mathutils.bvhtree import BVHTree

U = .1                      # game units to Blender metres
PAINT = {}                  # object name -> fn(p, n) -> (colour, gloss), or a list with one entry per vertex
_lin = {}
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def L(c):
    if not isinstance(c, str): return c
    if c not in _lin: _lin[c] = tuple(lin(c))
    return _lin[c]
def mix(a, b, t): a, b = L(a), L(b); t = min(1, max(0, t)); return tuple(x + (y - x) * t for x, y in zip(a, b))
def nz(p, f=1.0, s=0): return noise.noise(Vector((p[0] * f + s * 7.31, p[1] * f + s * 3.17, p[2] * f + s * 5.73)))
def sm(a, b, x): t = min(1, max(0, (x - a) / (b - a))) if b != a else float(x > a); return t * t * (3 - 2 * t)
def V3(*a): return Vector(a[0]) if len(a) == 1 else Vector(a)
def pol(r, a, z=0): return Vector((r * math.cos(a), r * math.sin(a), z))


_kit_color = K._color
def _color(o):
    """per-vertex colour from PAINT, with the kit's hand-mixed unevenness"""
    if o.name not in PAINT: return _kit_color(o)
    me = o.data; fn = PAINT[o.name]; A = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); out = []
    for v in me.vertices:
        p = v.co / U; c, g = fn[v.index] if isinstance(fn, list) else fn(p, v.normal); c = L(c)
        t = 1 if g > .85 else 1 + .13 * nz(p, 5) + .05 * nz(p, 23); out += [min(1, c[0] * t), min(1, c[1] * t), min(1, c[2] * t), g]
    A.data.foreach_set('color', np.array(out, np.float32)); return A
K._color = _color
NOAO = set()                # names of pieces that neither cast nor take baked shadow (sheets of water)
_kit_ao = K._ao
def _ao(objs, dist):
    skip = [o for o in objs if o.name in NOAO]
    for o in skip: o.hide_render = True
    _kit_ao([o for o in objs if o not in skip], dist)
    for o in skip: o.hide_render = False
K._ao = _ao


# ---------------------------------------------------------------- meshes
def mesh(name, V, F, paint, mat=None, normals=None):
    name = '~' + name; me = bpy.data.meshes.new(name); me.from_pydata([Vector(v) * U for v in V], [], F); me.update()
    for f in me.polygons: f.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(mat or clay('#999999')); PAINT[o.name] = paint
    if normals: me.normals_split_custom_set_from_vertices(normals)
    return o


def shade(o, src):
    """borrow the smooth shading of the full sculpt"""
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    for p in o.data.polygons: p.use_smooth = True
    n = o.modifiers.new('n', 'DATA_TRANSFER'); n.object = src; n.use_loop_data = True; n.data_types_loops = {'CUSTOM_NORMAL'}; n.loop_mapping = 'POLYINTERP_NEAREST'
    bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(src); return o


def low(o, tris, bands=None):
    """decimate to an exact budget. bands = (direction, [(from, colour), ...]) cuts crisp colour zones into the mesh"""
    t = K._tris(o)
    if t <= tris and not bands: return o
    src = o.copy(); src.data = o.data.copy(); bpy.context.collection.objects.link(src)
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / t); bpy.ops.object.modifier_apply(modifier='d')
    if bands:
        dr, zs = Vector(bands[0]).normalized(), bands[1]; bm = bmesh.new(); bm.from_mesh(o.data)
        for z, _ in zs: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=dr * z * U, plane_no=dr, dist=.003)
        idx = lambda f: sum(f.calc_center_median().dot(dr) / U > z for z, _ in zs); F = {f: idx(f) for f in bm.faces}
        bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) == 2 and F[e.link_faces[0]] != F[e.link_faces[1]]]); bm.verts.index_update()
        fn = PAINT[o.name]; bm.normal_update(); PAINT[o.name] = [fn(v.co / U, v.normal, idx(v.link_faces[0]) if v.link_faces else 0) for v in bm.verts]; bm.to_mesh(o.data); bm.free()
    return shade(o, src)


def fix(o):
    """settle a paint function into vertex colours, so the piece can be moved afterwards"""
    fn = PAINT[o.name]
    if not isinstance(fn, list): PAINT[o.name] = [fn(v.co / U, v.normal) for v in o.data.vertices]
    return o


def put(objs, loc=(0, 0, 0), rot=(0, 0, 0), s=1.0): return move(objs, Vector(loc) * U, rot, s)
def kit(o, paint, tris): PAINT[o.name] = paint; return low(o, tris)      # adopt a piece made with the kit


def pick(o, R, k, cond=lambda p, n: n.z > .3, gap=.2, tries=4000):
    """k scattered points on a surface: [(point, normal)]"""
    me = o.data; ar = [p.area for p in me.polygons]; ps = R.choices(range(len(ar)), ar, k=tries); out = []
    for i in ps:
        if len(out) >= k: break
        f = me.polygons[i]; vs = [me.vertices[j] for j in f.vertices[:3]]; a, b = R.random(), R.random()
        if a + b > 1: a, b = 1 - a, 1 - b
        q = (vs[0].co + (vs[1].co - vs[0].co) * a + (vs[2].co - vs[0].co) * b) / U; n = (vs[0].normal * (1 - a - b) + vs[1].normal * a + vs[2].normal * b).normalized()
        if cond(q, n) and all((q - w[0]).length > gap for w in out): out.append((q, n))
    return out


class Skin:
    """find the surface of finished pieces, to press things onto them"""
    def __init__(s, objs):
        V, F = [], []
        for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
            b = len(V); V += [v.co / U for v in o.data.vertices]; F += [tuple(b + i for i in p.vertices) for p in o.data.polygons]
        s.t = BVHTree.FromPolygons(V, F)
    def down(s, x, y, z=20.0):
        h = s.t.ray_cast(Vector((x, y, z)), Vector((0, 0, -1))); return (h[0], h[1]) if h[0] else (Vector((x, y, 0)), Vector((0, 0, 1)))
    def cast(s, p, d, far=50.0):
        h = s.t.ray_cast(Vector(p), Vector(d).normalized(), far); return (h[0], h[1]) if h[0] else None
    def near(s, p): h = s.t.find_nearest(Vector(p)); return h[0], h[1]


# ---------------------------------------------------------------- rocks
def rock(name, size, seed, tris, paint, planes=9, k=9, cut=.36, strata=0.0, sf=5.0, tilt=(.15, .1), lump=.07, lf=1.3, dents=4, dent=.07, tall=0.0, flat=None, flatb=None, zr=(-.35, .85), settle=True, open_=True, bands=None):
    """a weathered lump: a ball cut by soft planes, with optional strata steps, noise and thumb dents.
    cut = how much of the height is buried. flat adds a level top at that fraction of the height. tris is exact."""
    R = random.Random(f'{name}{seed}'); P = []; name = '~' + name
    for i in range(planes):
        a = 2 * math.pi * (i + R.uniform(-.3, .3)) / planes * 2.4; z = R.uniform(*zr); q = math.sqrt(1 - z * z); P.append((Vector((q * math.cos(a), q * math.sin(a), z)), R.uniform(.62, .98)))
    if flat: P.append((Vector((R.uniform(-.12, .12), R.uniform(-.12, .12), 1)).normalized(), flat))
    if flatb: P.append((Vector((R.uniform(-.08, .08), R.uniform(-.08, .08), -1)).normalized(), flatb))
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1); S = Vector(size) * .5; off = seed * 1.7 + R.random() * 9
    ds = [(Vector((R.gauss(0, 1), R.gauss(0, 1), R.uniform(-.2, 1))).normalized(), R.uniform(.25, .5)) for _ in range(dents)]
    for v in bm.verts:
        d = v.co.normalized(); r = (sum(max(0, d.dot(n) / h) ** k for n, h in P) + .85 ** k) ** (-1 / k); q = d * r
        for c, w in ds:
            e = (d - c).length / w
            if e < 1: q -= d * dent * (1 - e * e) ** 2 * 2
        p = Vector((q.x * S.x, q.y * S.y, q.z * S.z))
        if strata:
            h = (p.z + p.x * tilt[0] + p.y * tilt[1]) * sf + nz(p, .8, off) * 1.2; f = h - math.floor(h); w = 1 + strata * (sm(0, .25, f) - sm(.55, 1, f) - .3 + .5 * nz((math.floor(h), 0, 0), 1.7, off)); p.x *= w; p.y *= w
        nn = Vector((d.x / S.x, d.y / S.y, d.z / S.z)).normalized(); p += nn * (nz(p, lf, off) * lump + nz(p, lf * 2.9, off + 3) * lump * .4); v.co = p
    lo = Vector([min(v.co[i] for v in bm.verts) for i in range(3)]); hi = Vector([max(v.co[i] for v in bm.verts) for i in range(3)]); f = [size[i] / (hi[i] - lo[i]) for i in range(3)]
    H = size[2]; full = H / (1 - cut)
    for v in bm.verts:
        c = v.co; z = (c.z - lo.z) / (hi.z - lo.z) * full - full * cut; x = (c.x - (lo.x + hi.x) / 2) * f[0]; y = (c.y - (lo.y + hi.y) / 2) * f[1]
        if tall: g = 1 - tall * sm(0, H, z); x *= g; y *= g
        v.co = Vector((x, y, max(z, 0) if open_ else z))
    if open_: bmesh.ops.delete(bm, geom=[g for g in bm.faces if all(v.co.z < 1e-4 for v in g.verts)], context='FACES')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name)
    for v in bm.verts: v.co *= U
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(clay('#999999')); PAINT[o.name] = paint; low(o, tris, bands)
    return fix(o) if settle else o


def weathered(base, H, seed=0, alt=None, cap='#CFC4AE', cap_at=.78, foot='#34383F', foot_to=.34, lichen=None, green=None, gloss=.12, band=None):
    """rock colours by height: dark wet foot, warm body, pale dry barnacle cap, lichen blooms"""
    alt = alt or mix(base, '#A88B72', .45)
    def f(p, n):
        h = p[2] / H; c = mix(base, alt, .5 + 1.1 * nz(p, 1.3, seed)); g = gloss
        if band: c = mix(c, band[0], sm(.25, .55, math.sin((p[2] + .22 * p[0] + .25 * nz(p, .9, seed)) * band[1])) * .8)
        t = sm(.2, .85, n[2]) * sm(cap_at - .25, cap_at + .3, h + .6 * nz(p, 1.7, seed + 2)); c = mix(c, cap, t * .8); g *= 1 - t
        if lichen: c = mix(c, lichen, sm(.08, .2, nz(p, 2.4, seed + 5)) * sm(0, .4, n[2]) * sm(.3, .6, h) * .75)
        t = 1 - sm(foot_to * .6, foot_to * 1.2, h + .3 * nz(p, 1.9, seed + 1)); c = mix(c, foot, t * .9); g = g + (.5 - g) * t
        if green: k = sm(-.15, .2, nz(p, 1.6, seed + 8)) * (1 - sm(.35, .7, h)); c = mix(c, green, k * (.8 - .35 * t))
        return c, g
    return f


# ---------------------------------------------------------------- small low-poly pieces
one = lambda c: c[len(c) // 2] if isinstance(c, list) else c
def cg(c, i=0, n=1):
    """a colour spec for vertex i: '#hex', (colour, gloss) or fn(t)"""
    if callable(c): return c(i / max(1, n - 1))
    return c if isinstance(c, tuple) and len(c) == 2 else (c, .1)
def grad(cs, g=.3):
    def f(t): x = min(.9999, max(0, t)) * (len(cs) - 1); i = int(x); return mix(cs[i], cs[i + 1], x - i), g
    return f
def frame(n, spin=0.0):
    n = Vector(n).normalized(); a = Vector((0, 0, 1)) if abs(n.z) < .9 else Vector((0, 1, 0)); u = a.cross(n).normalized(); v = n.cross(u); return u * math.cos(spin) + v * math.sin(spin), v * math.cos(spin) - u * math.sin(spin), n


def strap(b, pts, rads, col, **k): k.setdefault('per', 1); k.setdefault('flat', .16); return b.tube(pts, rads, col, strap=True, **k)      # weed ribbon


class Bag:
    """many small pieces in one mesh, each vertex with its own colour"""
    def __init__(s, name, mat=None, seed=0): s.n, s.mat, s.V, s.F, s.C, s.R = name, mat, [], [], [], random.Random(f'{name}{seed}')
    def add(s, V, F, C): b = len(s.V); s.V += [Vector(v) for v in V]; s.F += [tuple(b + i for i in f) for f in F]; s.C += C; return b
    def tris(s): return sum(len(f) - 2 for f in s.F)
    def obj(s): return mesh(s.n, s.V, s.F, s.C, s.mat)

    def loft(s, rings, cols, a=None, b=None, ca=None, cb=None, closed=True):
        """skin rings of points; a and b are end points; cols one per ring (or a list per ring)"""
        n = len(rings[0]); V = [p for r in rings for p in r]; F = []; C = []
        for c in cols: C += c if isinstance(c, list) else [c] * n
        m = n if closed else n - 1
        for i in range(len(rings) - 1):
            for j in range(m): k = (j + 1) % n; F.append((i * n + j, i * n + k, i * n + n + k, i * n + n + j))
        if a is not None: V.append(a); C.append(ca or one(cols[0])); F += [((j + 1) % n, j, len(V) - 1) for j in range(m)]
        if b is not None: q = (len(rings) - 1) * n; V.append(b); C.append(cb or one(cols[-1])); F += [(q + j, q + (j + 1) % n, len(V) - 1) for j in range(m)]
        s.add(V, F, C)

    def tube(s, pts, rads, col, seg=6, per=3, flat=1.0, up=(0, 0, 1), ruff=0.0, rf=9.0, tip=.7, twist=0.0, caps=(1, 1), grain=0.0, strap=False, under=.3):
        """strap, stalk or tentacle along a smooth path. flat < 1 squashes it along `up`; ruff ripples the edges"""
        pts = [Vector(p) for p in pts]; n = len(pts); rads = [rads] * n if isinstance(rads, (int, float)) else list(rads)
        P, W = [], []
        for i in range(n - 1):
            q = [pts[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]; w = [rads[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]
            for j in range(per): P.append(K._cr(*q, j / per)); W.append(max(.004, K._cr(*w, j / per)))
        P.append(pts[-1]); W.append(rads[-1]); T = (P[1] - P[0]).normalized(); up = Vector(up); m = len(P)
        if abs(T.dot(up)) > .95: up = Vector((0, 1, .1))
        A = (up - T * up.dot(T)).normalized(); rings, cols, und = [], [], []; ph = s.R.uniform(0, 6); gr = [1 + grain * s.R.uniform(-1, 1) for _ in range(seg)]
        for i, p in enumerate(P):
            T2 = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); A = (T.rotation_difference(T2) @ A).normalized(); T = T2
            if twist: A = Quaternion(T, twist / m) @ A
            B = T.cross(A); r = []
            if strap:
                w = W[i]; k = ruff * math.sin(i * rf / per + ph), ruff * math.sin(i * rf / per + ph + 1.9); e0, e1 = p - B * w + A * k[0], p + B * w + A * k[1]; und.append(A * max(.016, w * .13)); rings.append((e0, p + A * (w * flat + (k[0] + k[1]) / 2), e1)); cols.append(cg(col, i, m)); continue
            for j in range(seg):
                a = 2 * math.pi * j / seg + (0 if seg == 3 else math.pi / 2); q_ = gr[j] * (1 + grain * .6 * s.R.uniform(-1, 1)); x, y = math.cos(a) * q_, math.sin(a) * q_
                r.append(p + A * (x * W[i] * flat + (ruff * abs(y) ** 3 * math.sin(i * rf / per + ph + (1.9 if y < 0 else 0)) if ruff else 0)) + B * y * W[i])
            c = cg(col, i, m); rings.append(r); cols.append([(mix(c[0], '#2A201A', .38 * (1 - gr[j]) / grain * .5 + .19), c[1]) for j in range(seg)] if grain else c)
        if strap:       # a ribbon: flat top with a soft rib, flat underside, crisp edges
            q0, q1 = P[0], P[-1] + T * W[-1] * tip * 1.4; dk = [(mix(c[0], '#1E1A10', under), c[1]) for c in cols]; rb = [[c, (mix(c[0], '#2A2410', .22), c[1]), c] for c in cols]
            s.loft([list(r) for r in rings][::-1], rb[::-1], q1 if caps[1] else None, None, closed=False); s.loft([[r[2] - U_, r[1] - U_, r[0] - U_] if ruff > .02 else [r[2] - U_, r[0] - U_] for r, U_ in zip(rings, und)][::-1], dk[::-1], q1 - und[-1] if caps[1] else None, None, closed=False); return P
        s.loft(rings, cols, P[0] - (P[1] - P[0]).normalized() * W[0] * tip * .7 if caps[0] else None, P[-1] + T * W[-1] * tip if caps[1] else None)
        return P

    def dome(s, p, n, r, h, col, seg=6, top=None, sink=.03, mid=(.84, .62), wob=.14, sq=(1, 1), spin=None):
        """half-sunk pebble, bump or bud"""
        u, v, n = frame(n, s.R.uniform(0, 6) if spin is None else spin); p = Vector(p); w = [1 + s.R.uniform(-wob, wob) for _ in range(seg)]
        def ring_(k, z): return [p + (u * math.cos(2 * math.pi * j / seg) * sq[0] + v * math.sin(2 * math.pi * j / seg) * sq[1]) * r * k * w[j] + n * z for j in range(seg)]
        s.loft([ring_(1, -sink), ring_(mid[0], h * mid[1])], [cg(col), cg(col)], None, p + n * h, cb=cg(top or col))

    def barnacle(s, p, n, r, col='#F1EADA', seg=7, dark='#5A4C42'):
        u, v, n = frame(n, s.R.uniform(0, 6)); p = Vector(p); h = r * s.R.uniform(.75, 1.0); q = (u * s.R.uniform(-1, 1) + v * s.R.uniform(-1, 1)) * r * .18
        def ring_(k, z, w): return [p + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg)) * r * k * s.R.uniform(1 - w, 1 + w) + q * z / h + n * z * s.R.uniform(1 - w * 1.4, 1 + w * 1.4) for j in range(seg)]
        s.loft([ring_(1.12, -.02, .08), ring_(.62, h, .12)], [(mix(col, '#A8987E', .3), .05), (col, .15)], None, p + q + n * h * .6, cb=(dark, .1))

    def pad(s, skin, p, n, r, col, h=.06, seg=9, wob=.32, edge=None, sq=(1, 1), spin=None, bump=.0, top=None):
        """a flattened patch of clay pressed onto whatever surface it lands on: crusts, sponge, lichen"""
        u, v, n = frame(n, s.R.uniform(0, 6) if spin is None else spin); p = Vector(p); f1, f2 = s.R.uniform(0, 6), s.R.uniform(0, 6); w = [1 + wob * (.75 * math.sin(2 * 2 * math.pi * j / seg + f1) + .6 * math.sin(3 * 2 * math.pi * j / seg + f2)) * .8 for j in range(seg)]; c = cg(col); e = cg(edge or (mix(c[0], '#3A2420', .25), c[1]))
        def on(k, z, j):
            q = p + (u * math.cos(2 * math.pi * j / seg) * sq[0] + v * math.sin(2 * math.pi * j / seg) * sq[1]) * r * k * w[j]; hit = skin.cast(q + n * r * .8, -n, r * 1.7)
            if not hit or hit[1].dot(n) < .25: hit = skin.near(p + (q - p) * .62)       # do not fold over sharp edges
            return hit[0] + (hit[1] * .4 + n * .6).normalized() * z
        rings = [[on(1.06, .004, j) for j in range(seg)], [on(.92, h * .85, j) for j in range(seg)], [on(.5, h + bump * s.R.uniform(-1, 1), j) for j in range(seg)]]; q = skin.cast(p + n * r * .8, -n, r * 2.2) or skin.near(p)
        s.loft(rings, [e, c, cg(top or col)], None, q[0] + n * (h * .95 + bump), cb=cg(top or col))

    def ruffle(s, p, n, r, col, seg=11, wave=.3, waves=3.0, lift=.35, th=.025, spin=None):
        """a frilled sheet with two sides: sea lettuce, sponge plates"""
        u, v, n = frame(n, s.R.uniform(0, 6) if spin is None else spin); p = Vector(p); ph = s.R.uniform(0, 6); w = [1 + s.R.uniform(-.16, .16) for _ in range(seg)]; cr = [.55 * math.sin(waves * .7 * 2 * math.pi * j / seg + ph) + (.6 if j % 2 else -.6) * s.R.uniform(.4, 1) for j in range(seg)]
        def ring_(k, d): return [p + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg)) * r * k * w[j] + n * (lift * r * k ** 1.5 + wave * r * k * k * cr[j] + d) for j in range(seg)]
        a, m, b = cg(col, 0, 3), cg(col, 1, 3), cg(col, 2, 3); s.loft([ring_(.5, -th), ring_(1, 0), ring_(.55, th)], [a, b, m], p - n * th, p + n * th, a, a)


def barnacles_on(bag, o, R, k, r=(.05, .1), cond=lambda p, n: n.z > .35, gap=.12, seg=7):
    for p, n in pick(o, R, k, cond, gap): bag.barnacle(p, n, R.uniform(*r), seg=seg)


# ================================================================ the pack
REG = {}
def asset(*names):
    def deco(fn):
        for n in names: REG[n] = fn
        return fn
    return deco
def A(name, parts, ao=.03): return Asset(name, parts, tris=10 ** 7, ao=ao)       # pieces already carry their exact budgets


def build(pack, scratch):
    ids = [a for a in sys.argv[sys.argv.index('--') + 1:]] if '--' in sys.argv else []
    export(scratch if ids else pack, [REG[i](i) for i in REG if not ids or any(i.startswith(q) for q in ids)])


ROCKS = {  # size, seed, planes, cut, strata, base, lichen, extra
    'rockA': dict(size=(2.4, 1.7, 1.25), planes=8, base='#7E7C7D', lichen='#C99A3C', seed=3, k=13, flat=.6),
    'rockB': dict(size=(1.3, 1.1, 1.35), planes=7, base='#5F6875', seed=11, tall=.3, k=13),
    'rockC': dict(size=(2.6, 1.2, .8), planes=9, base='#857868', seed=5, strata=.15, sf=6.5, green='#66783C', flat=.55),
    'rockD': dict(size=(.95, .8, .55), planes=7, base='#6E6D74', seed=8, k=15),
    'rockE': dict(size=(1.7, 1.5, 1.7), planes=9, base='#74706F', seed=21, tall=.42, k=12, lichen='#C4803A', strata=.10, sf=4),
    'rockF': dict(size=(1.6, 1.25, .62), planes=8, base='#525C6A', seed=14, k=14, flat=.5, green='#5A7848'),
}
@asset(*ROCKS)
def rocks(n):
    d = dict(ROCKS[n]); seed = d['seed']; R = random.Random(n); H = d['size'][2]
    pk = {k: d.pop(k) for k in ('lichen', 'green', 'cap') if k in d}; body = rock(n, tris=160, paint=weathered(d.pop('base'), H, seed, **pk), **d)
    b = Bag(n + 'b'); c = pick(body, R, 1, lambda p, q: q.z > .55 and p.z > H * .55)[0][0]
    barnacles_on(b, body, R, 4, (.05 + .02 * d['size'][0], .09 + .03 * d['size'][0]), lambda p, q: q.z > .3 and p.z > H * .4 and (p - c).length < .25 + .16 * d['size'][0], .17)
    return A(n, [body, b.obj()])


BOULD = {
    'boulderA': dict(size=(4.8, 3.6, 2.3), planes=10, seed=2, strata=.13, sf=1.9, base='#7B7876', lichen='#C99A3C', green='#667A40', flat=.62),
    'boulderB': dict(size=(3.6, 3.2, 2.9), planes=9, seed=7, strata=.12, sf=1.7, base='#5E6773', green='#5F7650', tall=.25, tilt=(-.3, .1)),
    'boulderC': dict(size=(4.2, 2.9, 1.7), planes=11, seed=9, strata=.15, sf=2.6, base='#887A6A', lichen='#C4803A', green='#77803F', flat=.5, tilt=(.25, -.1)),
}
@asset(*BOULD)
def boulders(n):
    d = dict(BOULD[n]); seed = d['seed']; R = random.Random(n); H = d['size'][2]
    pk = {k: d.pop(k) for k in ('lichen', 'green', 'cap') if k in d}; body = rock(n, tris=440, lump=.14, lf=.8, dent=.06, dents=6, paint=weathered(d.pop('base'), H, seed, foot_to=.22, **pk), **d)
    b = Bag(n + 'b')
    for p, q in pick(body, R, 6, lambda p, q: q.z > .35 and p.z > H * .3, .35): limpet(b, p, q, R.uniform(.13, .2), R)
    k = Skin(body)
    for p, q in pick(body, R, 2, lambda p, q: q.z > .4 and p.z > H * .45 and p.y < .3, 1.0): b.pad(k, p, q, R.uniform(.3, .42), ('#D2A64B' if n != 'boulderC' else '#CF7F4A', .1), h=.05, seg=7)
    c = pick(body, R, 1, lambda p, q: q.z > .3 and p.z > H * .5 and p.y < 0)[0][0]
    barnacles_on(b, body, R, 7, (.08, .17), lambda p, q: q.z > .1 and (p - c).length < .75, .16)
    return A(n, [body, b.obj()], ao=.06)


def limpet(b, p, n, r, R, cols=('#B8A78A', '#7C6B58'), seg=7):
    u, v, n = frame(n, R.uniform(0, 6)); h = r * R.uniform(.62, .8); tip = p + n * h + u * r * .15
    b.loft([[p + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg)) * r * (1.08 if j % 2 else .94) - n * .02 for j in range(seg)]], [[(cols[j % 2], .15) for j in range(seg)]], None, tip, cb=('#EDE3CC', .1))



# ---------------------------------------------------------------- stones to lift
def underside(top, seed=0, pale='#E3D2B6'):
    """top colours above, a pale damp belly below with a dark wet line where it met the sand"""
    def f(p, n):
        c, g = top(p, n); t = sm(-.05, -.4, n[2]); c = mix(c, '#4A443F', sm(.25, -.1, n[2]) * .75); return mix(c, mix(pale, '#C9A88C', .5 + 1.2 * nz(p, 2.1, seed)), t), g + (.35 - g) * t
    return f


def belly(b, skin, R, at=((-.35, .1), (.3, -.15)), pad='#E2794F'):
    """worm tubes and a patch of sponge on the underside"""
    for x, y in at:
        a = R.uniform(0, 6); pts = []; q = Vector((x, y, 0))
        for i in range(5):
            h = skin.cast((q.x, q.y, -1), (0, 0, 1)); pts.append((h[0] if h else q) - Vector((0, 0, .02))); a += R.uniform(-1.3, 1.3); q = q + pol(.15, a); q.x = max(-.45, min(.45, q.x)); q.y = max(-.3, min(.3, q.y))
        b.tube(pts, [.045, .05, .05, .05, .04], grad(['#F4ECDC', '#DCCFB8', '#F6F1E6'], .2), seg=4, per=1)
    if pad: h = skin.cast((-.1, -.32, -1), (0, 0, 1)); h and b.pad(skin, h[0], h[1], .2, (pad, .35), h=.04, seg=7)


STONES = {
    'stoneA': dict(size=(2.1, 1.35, .5), planes=7, k=18, zr=(-.12, .1), flat=.42, flatb=.5, strata=.10, sf=7, seed=4, base='#4F5B6B', alt='#66707C', cap='#8E97A0', tris=235),
    'stoneC': dict(size=(1.75, 1.45, .8), planes=8, k=11, flat=.75, flatb=.55, seed=12, base='#746F6C', tris=170),
    'stoneD': dict(size=(1.9, 1.4, .68), planes=8, k=10, flat=.6, flatb=.55, seed=17, base='#685E55', tris=130),
    'stoneE': dict(size=(1.8, 1.45, .74), planes=7, k=13, flat=.7, flatb=.5, seed=23, base='#C98E84', alt='#DBAA9C', cap='#EBCBBB', tris=200),
    'stoneF': dict(size=(1.7, 1.3, .7), planes=9, k=8, flat=.7, flatb=.55, seed=31, base='#DDD6C6', alt='#F0EADB', cap='#FBF7EC', tris=235, dent=.1),
    'stoneH': dict(size=(1.85, 1.5, .72), planes=8, k=9, flat=.65, flatb=.5, seed=40, base='#6C6A60', alt='#7D7560', tris=165),
}
@asset(*STONES)
def stones(n):
    d = dict(STONES[n]); R = random.Random(n + '7'); seed = d['seed']; H = d['size'][2]; pk = {k: d.pop(k) for k in ('alt', 'cap') if k in d}; tris = d.pop('tris')
    top = weathered(d.pop('base'), H, seed, foot_to=.2, **pk)
    if n == 'stoneH':
        t0 = top; top = lambda p, q: (mix(t0(p, q)[0], mix('#4F7A34', '#86A244', .5 + nz(p, 3)), sm(-.05, .35, q[2] + .5 * nz(p, 1.8, 3))), .15)
    if n == 'stoneE':
        t1 = top; top = lambda p, q: (mix(t1(p, q)[0], '#7B4B4A', sm(.18, .3, nz(p, 6, 2)) * .7), .2)
    o = rock(n, open_=False, cut=0, tris=tris, lump=.045, paint=underside(top, seed), **d); k = Skin(o); b = Bag(n + 'b'); up = lambda p, q: q.z > .45
    belly(b, k, R, pad={'stoneA': '#E2794F', 'stoneE': '#D9A13C'}.get(n))
    if n == 'stoneA':
        for p, q in pick(o, R, 3, up, .4): b.barnacle(p, q, R.uniform(.06, .1))
    if n == 'stoneC': barnacles_on(b, o, R, 9, (.07, .17), lambda p, q: q.z > .3, .2)
    if n == 'stoneD':
        for i in range(8):       # a comb-over of weed
            x = -.62 + .17 * i + R.uniform(-.04, .04); fr = R.uniform(.75, 1.1); pts = []
            for f in (0, .4, .75, 1): q = Vector((x + .22 * f * fr + .10 * math.sin(i + f * 4), .42 - 1.35 * f * fr + .12 * abs(i - 3.5) / 3, 0)); h = k.down(q.x, q.y); pts.append(Vector((q.x, q.y, max(.03, h[0].z) + .035 + .035 * (i % 3))))
            strap(b, pts, [.10, .17, .15, .07], grad(R.choice([['#4E4A22', '#77732A', '#A98A35'], ['#4A3C1C', '#7A5F28', '#B08B3C'], ['#46501F', '#6F7F2E', '#93A03C']]), .5), per=1, flat=.2)
            if i % 2: b.dome(pts[1] + Vector((.05, 0, .0)), (0, 0, 1), .075, .09, ('#B39A3C', .5), seg=5)
    if n == 'stoneE':
        for p, q in pick(o, R, 9, up, .2): b.dome(p, q, R.uniform(.03, .06), .018, (R.choice(['#F7E9DC', '#4E383C', '#4E383C']), .3), seg=5, sink=.01)
    if n == 'stoneF':
        for p, q in pick(o, R, 3, up, .45): b.pad(k, p, q, .15, ('#F8F3E6', .05), h=.03, seg=6); b.dome(p, q, .09, .075, ('#3A3F47', .6), seg=5)
    if n == 'stoneH':
        for p, q in pick(o, R, 8, up, .3): r = R.uniform(.1, .19); b.dome(p, q, r, r * .75, (R.choice(['#6E9A3A', '#89A83F', '#547E35']), .1), seg=6, top=('#A9BF55', .1))
        for p, q in pick(o, R, 3, up, .3): b.dome(p, q, .05, .1, ('#C8553A', .4), seg=4)
    return A(n, [o, b.obj()])


@asset('stoneB')
def stone_banded(n):
    """tilted bands of pale, rust and dark clay, cut crisp"""
    R = random.Random(5); cs = [('#CDB795', .3), ('#565259', .25), ('#E6D8BC', .1), ('#A9674C', .15), ('#EADFC8', .1), ('#6A6266', .1), ('#DCC7A6', .1)]
    o = rock(n, (1.9, 1.45, .8), 9, 148, lambda p, q, i: cs[i], planes=8, k=10, flat=.7, flatb=.55, cut=0, open_=False, lump=.05, bands=((.42, -.25, 1), [(.07, 0), (.24, 0), (.36, 0), (.60, 0), (.70, 0), (.86, 0)]))
    c = Bag(n + 'b'); belly(c, Skin(o), R, at=((.2, .1),), pad='#E58F86')
    for p, q in pick(o, R, 2, lambda p, q: q.z > .5, .3): c.barnacle(p, q, .11)
    return A(n, [o, c.obj()])


@asset('stoneG')
def stone_holed(n):
    R = random.Random(3); N, M = 15, 8; b = Bag(n); cx, cy = .16, .05; H = .56; V = []; C = []
    for i in range(N):
        a = 2 * math.pi * i / N; ro = 1.0 * (1 + .10 * math.cos(2 * a + .5) + .06 * math.sin(3 * a) + R.uniform(-.03, .03)); ex, ey = .92 * ro * math.cos(a), .74 * ro * math.sin(a); ix, iy = cx + .24 * math.cos(a), cy + .21 * math.sin(a); r = []
        for j in range(M):
            t = 2 * math.pi * j / M; x, z = -math.cos(t), math.sin(t); u = (1 + math.copysign(abs(x) ** .7, x)) / 2; h = math.copysign(abs(z) ** .75, z); r.append(Vector((ix + (ex - ix) * (1 - u), iy + (ey - iy) * (1 - u), H / 2 + h * H / 2 * (1 + .12 * math.sin(a * 2 + 1)))))
        V.append(r); C.append([(mix(mix('#9A8F80', '#C2B49A', .5 + nz(p, 2)), '#4C443E', sm(.4, .2, (p - Vector((cx, cy, p.z))).length) * .6) if p.z > H * .3 else mix('#E3D2B6', '#C9A88C', .5 + nz(p, 2)), .2) for p in r])
    V.append(V[0]); C.append(C[0]); b.loft([v[::-1] for v in V], [c[::-1] for c in C]); o = b.obj(); c = Bag(n + 'b'); k = Skin(o); belly(c, k, R, at=((-.45, .1),), pad='#D9A13C')
    for p, q in pick(o, R, 5, lambda p, q: q.z > .5 and abs(p.x - cx) > .4, .24): c.dome(p, q, R.uniform(.05, .09), .012, ('#CDBFA5', .1), seg=5, top=('#352C28', .1), sink=.01)
    for p, q in pick(o, R, 1, lambda p, q: q.z > .5 and p.x < -.3, .3): c.pad(k, p, q, .19, ('#D98FA0', .1), h=.03, seg=7)
    return A(n, [o, c.obj()])



# ---------------------------------------------------------------- pools
POOLS = {  # inner radius, rock colours, tallest rock angle, rock heights, extras
    'poolA': dict(r=1.3, base=('#7A7879', '#6A7079'), hi=.75, crust='#DE8597', k=11, seed=1),
    'poolB': dict(r=1.5, base=('#4F5B6B', '#5B6470'), hi=.55, crust='#E07F3E', k=17, seed=2, flat=.45, strata=.12),
    'poolC': dict(r=1.25, base=('#94826C', '#83766A'), hi=.42, crust='#C76F88', k=10, seed=3, flat=.45, strata=.16),
    'poolD': dict(r=1.1, base=('#6C6B6E', '#5C6B62'), hi=1.05, crust='#D9A03C', k=11, seed=4),
}
@asset(*POOLS)
def pools(n):
    d = POOLS[n]; R = random.Random(n); r = d['r']; N = 15; b = Bag(n); ang = [2 * math.pi * j / N for j in range(N)]; lip = -math.pi / 2 + R.uniform(-.5, .5)
    w = [1 + .06 * math.sin(2 * a + d['seed']) + .05 * math.sin(3 * a + 1) for a in ang]; low_ = [sm(.9, .3, abs((a - lip + math.pi) % (2 * math.pi) - math.pi)) for a in ang]   # 1 on the sandy side
    def ring_(k, z): return [pol(r * k * w[j], a, z if not isinstance(z, tuple) else z[0] + (z[1] - z[0]) * low_[j]) for j, a in enumerate(ang)]
    b.loft([ring_(1.62, -.02), ring_(1.3, (.17, .15)), ring_(1.12, (.24, .17)), ring_(.96, (.05, .06)), ring_(.55, .02)], [('#C9A272', .0), ('#A87E52', .35), ('#6E5238', .55), ('#6F8272', .5), ('#5FA095', .5)], None, Vector((0, 0, .015)), cb=('#4F9A92', .5))
    parts = [b.obj()]; b = Bag(n + 'b'); a = lip + .95; end = lip + 2 * math.pi - .8; i = 0; rk = []
    while a < end:
        back = .5 - .5 * math.cos(a - lip); sz = R.uniform(.8, 1.35); H = d['hi'] * (.45 + .75 * back) * R.uniform(.75, 1.2); dp = R.uniform(.65, .95); aa = a + sz / 2 / (r * 1.25)
        o = rock(f'{n}{i}', (sz * 1.08, dp, H), d['seed'] * 20 + i, 70 if n == 'poolB' else 74, weathered(d['base'][i % 2], H, i + d['seed'], foot_to=.4), planes=7, k=d['k'], flat=d.get('flat', .7), strata=d.get('strata', 0), sf=6, lump=.05, dents=2)
        put(o, pol(r * 1.05 + dp * .5, aa), (R.uniform(-.1, .1), R.uniform(-.1, .1), aa + math.pi / 2)); rk.append(o); a = aa + sz / 2 / (r * 1.25) * .93; i += 1
        if len(rk) > 9: break
    k = Skin(rk + parts); inner = lambda p, q: p.length < r * 1.55 and q.z > .2
    for o in R.sample(rk, 3): [b.pad(k, p, q, R.uniform(.16, .24), (d['crust'], .3), h=.035, seg=7) for p, q in pick(o, R, 1, inner)]
    for o in R.sample(rk, 3): barnacles_on(b, o, R, 2, (.06, .11), lambda p, q: q.z > .4, .14)
    for j in range(4): t = lip + R.uniform(-.7, .7); q = pol(r * R.uniform(.62, 1.2), t); h = k.down(q.x, q.y); b.dome(h[0], h[1], R.uniform(.05, .1), .05, (R.choice(['#E9DCC4', '#8B8A8C', '#C98A78', '#5F6872']), .4), seg=5)
    t = lip + math.pi * R.choice((.6, 1.35)); q = pol(r * .86, t, .03)      # one small treasure under the ledge
    if n in ('poolA', 'poolC'):
        c, tip = (('#C4567E', '#F6CBD0'), ('#6E9A54', '#C9E08E'))[n == 'poolC']; b.dome(q, (0, 0, 1), .17, .16, (c, .5), seg=7)
        for j in range(9): u = 2 * math.pi * j / 9; b.tube([q + pol(.09, u, .13), q + pol(.2, u, .24), q + pol(.26, u + .3, .2)], [.035, .03, .02], grad([c, tip], .4), seg=3, per=1)
    else:
        for j in range(5): u = t + math.pi + R.uniform(-1, 1); q0 = pol(r * 1.05, t + (j - 2) * .12, .3); strap(b, [q0, q0 + pol(.2, u, .02), q0 + pol(.5, u, -.22)], [.08, .12, .06], grad(['#4F6B2A', '#8FB23E'], .5), per=2)
    return A(n, parts + rk + [b.obj()], ao=.05)


# ---------------------------------------------------------------- clusters for rock faces
def mussel(b, p, d, n, l, R):
    """one shell: pointed at p, round at the far end, keel along the top"""
    d = Vector(d).normalized(); n = (Vector(n) - d * Vector(n).dot(d)).normalized(); s = d.cross(n); p = Vector(p); rings = []; cols = []
    for t, w, h, bow in ((.0, .12, .12, 0), (.3, .29, .30, .03), (.68, .35, .26, .05), (.94, .22, .14, .02)):
        c = p + d * l * t + s * l * bow; rings.append([c + s * l * w * math.cos(a) * (1.1 if math.cos(a) > 0 else .85) + n * l * h * math.sin(a) for a in (math.pi / 2, math.pi * 1.02, -math.pi / 2, -.02)])
        k = mix('#4A5A90', '#AAB8E4', .05 + .9 * t); cols.append([(mix(k, '#C3B6DA', .15 + .3 * t), .65), ('#343C5E' if t < .5 else '#5A679A', .6), ('#262A3A', .4), (k, .6)])
    b.loft(rings, cols, p - d * l * .05, p + d * l * 1.02, ca=('#8B5E3A', .5), cb=('#7F8DB5', .6))


@asset('mussels')
def mussels(n):
    """a packed bed: pointed ends down, round ends up and out"""
    b = Bag(n); R = random.Random(8); b.dome((0, 0, 0), (0, 0, 1), .27, .12, ('#23242C', .4), seg=6)
    for i in range(9): r, a = ((.05, 0), (.17, 1.2), (.17, 3.3), (.17, 5.3), (.31, .3), (.31, 1.9), (.31, 2.9), (.31, 4.2), (.31, 5.7))[i]; q = pol(r, a); d = Vector((q.x * 1.9, q.y * 1.9, .72 - .9 * r)) + pol(.25, i * 2.2); mussel(b, q * .6 + Vector((0, 0, .08)), d, pol(1, a + i * 1.1, .4), R.uniform(.34, .42), R)
    return A(n, [b.obj()])


@asset('barnacles')
def barnacles(n):
    b = Bag(n); R = random.Random(2); pts = []
    while len(pts) < 16:
        a, q = R.uniform(0, 6.28), .5 * R.random() ** .6; p = pol(q, a) * 1.0; r = R.uniform(.05, .15) * (1.15 - q)
        if all((p - o).length > (r + s) * .82 for o, s in pts): pts.append((p, r)); b.barnacle(p, pol(q * .7, a, 1), r, col=R.choice(['#F1EADA', '#E6DAC4', '#F1EADA', '#DCCFC0']))
    return A(n, [b.obj()])


@asset('limpets')
def limpets(n):
    b = Bag(n); R = random.Random(6); pal = [('#C9B48F', '#6B5A4B'), ('#A9A294', '#5E636B'), ('#D8C3A0', '#9A6B4A'), ('#B8A78A', '#6B7A52')]
    for i, (x, y, r) in enumerate(((0, .02, .25), (.36, .16, .15), (-.33, .15, .17), (.12, -.33, .16), (-.25, -.22, .12), (.36, -.16, .1), (.08, .36, .13))):
        c = pal[i % 4]; S = 12 if r > .14 else 9; u, v, m = frame((x * .5, y * .5, 1), R.uniform(0, 6)); h = r * R.uniform(.7, .85); p = Vector((x, y, 0)); rings = [[p + (u * math.cos(2 * math.pi * j / S) + v * math.sin(2 * math.pi * j / S) * .88) * r * k * (1.05 if j % 2 else .95) + m * z + u * r * sh for j in range(S)] for k, z, sh in ((1.05, -.01, 0), (.6, h * .55, .08))]
        b.loft(rings, [[(c[j % 2], .2) for j in range(S)], [(mix(c[j % 2], c[0], .4), .15) for j in range(S)]], None, p + m * h + u * r * .16, cb=('#F0E6D0', .1))
    for i in range(4): b.barnacle(pol(R.uniform(.3, .48), i * 1.7 + .9), (0, 0, 1), .05)
    return A(n, [b.obj()])


# ---------------------------------------------------------------- weed
def wrack(b, p, a, l, cs, R, z=.03, rise=.14, skin=None, bub=2, w=.055):
    """a bladder wrack frond: ribbons that fork twice, bubbles at the forks, pale swollen tips"""
    p = Vector(p); on = (lambda q, h: skin.down(q.x, q.y)[0] + Vector((0, 0, h))) if skin else (lambda q, h: Vector((q.x, q.y, h))); c0, c1, c2 = cs; cm = mix(c1, c2, .4)
    m = p + pol(l * .18, a, rise); f = on(p + pol(l * .38, a + .1), z + .05); strap(b, [p, m, f], [w * .7, w, w], grad([c0, c1], .5), caps=(0, 0))
    for s in (-1, 1):
        a2 = a + s * R.uniform(.32, .55); q = on(f + pol(l * .26, a2), z + .03 * (s + 1)); strap(b, [f, q], [w * .85, w * .95], grad([c1, cm], .5), caps=(0, 0))
        if bub or s > 0: b.dome(q - Vector((0, 0, .012)), Z, w * .85, w * 1.3, (mix(c1, c2, .75), .65), seg=5)
        for s2 in (-1, 1): a3 = a2 + s2 * R.uniform(.25, .5); e = on(q + pol(l * .34 * R.uniform(.8, 1.1), a3), z * .6 + .02); strap(b, [q, e], [w * .65, w * 1.0], grad([cm, c2], .5), caps=(0, 1), tip=1.1)
    if bub > 1: b.dome(m - Vector((0, 0, .0)), Z, w * .8, w * 1.2, (mix(c1, c2, .55), .65), seg=5)


WR = [['#4A3A1C', '#74602A', '#C09A3C'], ['#40391D', '#666A2A', '#A9A43E'], ['#54361E', '#855A28', '#D0A24A']]
@asset('wrackA', 'wrackB')
def wracks(n):
    A_ = n == 'wrackA'; b = Bag(n); R = random.Random(n)
    for i in range(4): a = (i * 1.571 + .5 if A_ else -.8 + i * .55) + R.uniform(-.2, .2); wrack(b, pol(.04, a, .10), a, R.uniform(.60, .72) if A_ else (1.1, 1.3, 1.0, 1.25)[i], WR[i % 3], R, z=.02 + .04 * (i % 3), rise=.17 if A_ else .12 + .05 * (i % 2), bub=2, w=.06 if A_ else .078)
    b.dome((0, 0, 0), (0, 0, 1), .11, .14, ('#3E3018', .3), seg=5)
    if not A_: b.V = [v - Vector((.5, 0, 0)) for v in b.V]
    return A(n, [b.obj()])


@asset('lettuce')
def lettuce(n):
    b = Bag(n); R = random.Random(4)
    for i in range(4): a = i * 2.1; q = pol(.0 if i == 3 else .26, a, .05 + .02 * i); b.ruffle(q, pol(.3 * (i < 3), a, 1), (.36, .30, .33, .27)[i], grad(['#3B7A2A', '#62A836', '#B4DE62'], .55), seg=12, wave=.24, waves=3, lift=.4, th=.02)
    return A(n, [b.obj()])


@asset('dulse')
def dulse(n):
    b = Bag(n); R = random.Random(9)
    for i in range(5):
        a = i * 1.26 + R.uniform(-.25, .25); l = R.uniform(.42, .6); q = pol(l * .5, a, .24); b.tube([pol(.02, a, .02), pol(l * .25, a, .18), q], [.03, .08, .15], grad(['#5A1524', '#9C2338', '#B8304A'], .5), strap=True, per=1, flat=.2, caps=(0, 0))
        for s in (-1, 0, 1): e = a + s * .55; b.tube([q + pol(.05 * abs(s), e), q + pol(.18, e, .02), q + pol(.36 - .08 * abs(s), e + s * .15, -.10)], [.09, .075, .05], grad(['#B8304A', '#CB4258', '#E8707A'], .5), strap=True, per=1, flat=.2, caps=(0, 1))
    return A(n, [b.obj()])


@asset('coralline')
def coralline(n):
    b = Bag(n); R = random.Random(3)
    for i in range(10):
        a = i * 2.4; r = .05 + .019 * i; q = pol(r, a); d = pol(r * 1.5, a + R.uniform(-.3, .3), .24 + .1 * R.random() - r * .3); m = q + d * .55; b.tube([q, m, q + d], [.035, .05, .035], grad(['#A8486A', '#DB7F9A', '#F7D3D6'], .15), seg=3, per=1)
        s = R.choice((-1, 1)); b.tube([m, m + pol(.11, a + s, .09)], [.04, .032], grad(['#DB7F9A', '#F9DEDC'], .15), seg=3, per=1, caps=(0, 1))
    b.dome((0, 0, 0), (0, 0, 1), .2, .07, ('#B65A78', .2), seg=7)
    return A(n, [b.obj()])


@asset('thongweed')
def thongweed(n):
    b = Bag(n); R = random.Random(12)
    for i in range(7):
        a = -.75 + i * .25 + R.uniform(-.06, .06) + (3.3 if i in (2, 5) else 0); l = R.uniform(1.0, 1.35) if i not in (2, 5) else .6; w = R.uniform(-.3, .3)
        b.tube([pol(.03, a, .05), pol(l * .22, a, .20 + .05 * (i % 3)), pol(l * .62, a + w * .5, .06 + .035 * (i % 3)), pol(l * 1.08, a - w * .5, .035)], [.04, .06, .06, .03], grad(['#5E6A24', '#8E9A34', '#A9B040', '#CDBE5C'], .5), strap=True, per=2, flat=.2)
    b.dome((0, 0, 0), (0, 0, 1), .13, .12, ('#6B6A2A', .4), seg=6); b.V = [v - Vector((.4, 0, 0)) for v in b.V]
    return A(n, [b.obj()])


def holdfast(b, p, r, cs, R, k=7, seg=4, skin=None, per=1):
    """kelp roots gripping the ground like fingers"""
    p = Vector(p)
    for i in range(k):
        a = 2 * math.pi * i / k + R.uniform(-.25, .25); l = r * R.uniform(.8, 1.15); q = p + pol(l, a + .25)
        if skin: q = skin.down(q.x, q.y)[0]
        b.tube([p + pol(r * .12, a, r * .75), p + pol(l * .62, a, r * .42), q + Vector((0, 0, .02))], [r * .17, r * .15, r * .08], grad(cs, .4), seg=seg, per=per, caps=(0, 1))


@asset('kelpA', 'kelpB')
def kelps(n):
    """A: oarweed, a hand of long straps. B: sugar kelp, two frilled belts and three small ones. Both stream toward +X"""
    A_ = n == 'kelpA'; R = random.Random(n); b = Bag(n); top = Vector((.22, 0, 1.75) if A_ else (.12, .05, 1.0)); st = grad(['#5B3A1E', '#7A5226', '#8E6A2C'], .4)
    holdfast(b, (0, 0, 0), .42, ['#6B4524', '#8A5D30', '#A87B45'], R, k=7); b.tube([(0, 0, .2), (-.10, .02, top.z * .4), (.04, .02, top.z * .75), top], [.14, .10, .085, .12], st, seg=6, per=1); parts = {'body': (None, [b.obj()])}
    for i in range(5):
        c = Bag(f'{n}{i}'); f = (i - 2) / 2; side = Vector((.25, 1, 0)) * f; w = 1 if A_ else (.55, 1.3, .6, 1.35, .5)[i]; l = (2.35, 2.05, 2.3, 1.9, 2.2)[i] if A_ else (1.7, 2.9, 1.9, 2.6, 1.6)[i]
        pts = [top, top + side * .28 + Vector((.05, 0, l * .22)), top + side * .62 + Vector((.22 + .1 * abs(f), .10 * math.sin(i * 2), l * .52)), top + side * .85 + Vector((.62, -.16 * math.sin(i * 2), l * .82)), top + side * 1.0 + Vector((1.15 + .12 * (i % 2), .1, l * .98)), top + side * 1.1 + Vector((1.62, .05 * i, l * (.92 - .12 * (i % 2))))]
        cs = (['#8A6426', '#B08C34', '#A5A23E', '#D3C056'], ['#7E6426', '#9C8A3A', '#8E9E42', '#BDBB50'], ['#96702F', '#C09A3A', '#ACA040', '#DDC55C'])[i % 3]
        c.tube(pts, [.10, .19, .23, .20, .14, .05] if A_ else [.07 * w, .20 * w, .27 * w, .25 * w, .19 * w, .06], grad(cs, .5), strap=True, under=.08, per=3, flat=.18, up=(-1, .15, .35), ruff=.03 if A_ else .12, rf=4.6, tip=.8, twist=.5 * f + R.uniform(-.3, .3))
        parts[f'blade{i + 1}'] = (tuple(top * U), [c.obj()])
    return A(n, parts, ao=.02)


# ---------------------------------------------------------------- anemones
def column(b, p, r, h, c, S=10, ridge=0.0, disc=None):
    p = Vector(p); pr = [(1.18, 0), (.92, .22), (.86, .55), (1.0, .85), (.86, 1.0), (.45, .93)]
    b.loft([[p + pol(r * k * (1 + (ridge if j % 2 else -ridge)), 2 * math.pi * j / S, h * z) for j in range(S)] for k, z in pr], [(mix(c, '#2A1014', .25), .5), (c, .5), (c, .55), (mix(c, '#FFFFFF', .08), .55), (disc or c, .5), (disc or c, .5)], None, p + Vector((0, 0, h * .86)), cb=(mix(disc or c, '#3A1418', .5), .5))


@asset('anemoneRed', 'anemoneGreen', 'anemonePink')
def anemones(n):
    b = Bag(n); t = Bag(n + 't'); R = random.Random(n); P = (0, 0, 0)
    if n == 'anemoneRed':
        column(b, P, .2, .27, '#A32A24', disc='#C4473A')
        for j in range(7): b.dome(pol(.2, j * .8976, .25), pol(1, j * .8976, .5), .04, .03, ('#6FA6D8', .7), seg=4, sink=.01)
        for i in range(18): o = i % 2; a = i * 2 * math.pi / 18 + R.uniform(-.08, .08); l = R.uniform(.9, 1.1); t.tube([pol(.16 - .06 * o, a, .24), pol(.24 - .08 * o, a, .37 + .06 * o), pol((.33 - .1 * o) * l, a + .12, .42 + .1 * o), pol((.37 - .1 * o) * l, a + .25, .36 + .15 * o)], [.036, .038, .034, .02], grad(['#B5332B', '#D6524A', '#F0938A'], .55), seg=4, per=1, caps=(0, 1))
    if n == 'anemoneGreen':
        column(b, P, .16, .16, '#7A7F4A', disc='#8D9A58')
        for i in range(20): o = i % 3; a = i * 2 * math.pi / 20 + R.uniform(-.1, .1); w = R.uniform(-.5, .5); l = R.uniform(.85, 1.1); t.tube([pol(.12 - .03 * o, a, .15), pol(.2 * l, a, .27 + .06 * o), pol(.30 * l, a + w * .5, .20 + .12 * o), pol(.38 * l, a + w, .24 + .13 * o)], [.034, .036, .032, .024], grad(['#6F8F3E', '#94BC58', '#B7DB7C', '#B672C4'], .5), seg=4, per=1, caps=(0, 1))
    if n == 'anemonePink':
        column(b, P, .22, .2, '#B4456E', ridge=.04, disc='#E9A66E')
        for i in range(21): o = i % 3; a = i * 2 * math.pi / 21 + R.uniform(-.06, .06); q = .20 - .045 * o; t.tube([pol(q, a, .17), pol(q + .09 - .02 * o, a, .28 + .03 * o), pol(q + .16 - .05 * o, a + .06, .31 + .07 * o), ], [.05, .05, .03], lambda x: ((mix('#F6D9D2', '#DB6F8E', .5 + .5 * math.cos(x * 9.4)) if x < .9 else L('#F8E6DC')), .5), seg=4, per=2 if o < 1 else 1, caps=(0, 1))
    return A(n, {'body': (None, [b.obj()]), 'tent': ((0, 0, .02), [t.obj()])})


@asset('anemoneShut')
def shut(n):
    b = Bag(n); S = 12; pr = [(1.14, 0), (1.10, .16), (1.0, .42), (.78, .78), (.46, .97), (.24, .93)]; b.loft([[pol(.18 * k * (1 + (.03 if j % 2 else -.02)), 2 * math.pi * j / S, .27 * z) for j in range(S)] for k, z in pr], [('#6FA6D8', .6), ('#6E1218', .6), ('#94201F', .7), ('#B52C2A', .75), ('#D65A4C', .75), ('#8A1C20', .6)], None, Vector((0, 0, .215)), cb=('#4E1014', .5)); return A(n, [b.obj()])



# ---------------------------------------------------------------- timber, blocks and stone setts
WOOD = ['#8C7A66', '#7A6856', '#9C8A74', '#6F5B4A']
def plank(b, p0, p1, w, th, col, up=(0, 0, 1), segs=2, wob=.03, end=None, twist=0.0):
    """a soft-edged board between two points"""
    p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0).normalized(); up = Vector(up); up = (up - d * up.dot(d)).normalized(); s = up.cross(d); rings = []; cols = []; g = .15
    for i in range(segs + 1):
        t = i / segs; q = p0 + (p1 - p0) * t + s * b.R.uniform(-wob, wob) * w * 2 * (0 < i < segs) + up * b.R.uniform(-wob, wob) * w; u2 = Quaternion(d, twist * (t - .5)) @ up; s2 = u2.cross(d); k = 1 + b.R.uniform(-.07, .07)
        rings.append([q + s2 * w * .5 * k * x + u2 * th * .5 * y for x, y in ((-1, 0), (-.84, -1), (.84, -1), (1, 0), (.84, 1), (-.84, 1))]); c = col(t) if callable(col) else (mix(col, '#E8D8BC', b.R.uniform(0, .18)), g); cols.append([c, (mix(c[0], '#1E1814', .35), c[1]), (mix(c[0], '#1E1814', .35), c[1]), c, c, c])
    e = end or mix(col(0)[0] if callable(col) else col, '#E8D8BC', .35); b.loft(rings, cols, p0 - d * th * .15, p1 + d * th * .15, ca=(e, .1), cb=(e, .1))


def outline(w, h, R, c=.26, jit=.05):
    """rounded, slightly irregular rectangle as 8 points"""
    k = c * min(w, h); P = [(-w / 2 + k, -h / 2), (w / 2 - k, -h / 2), (w / 2, -h / 2 + k), (w / 2, h / 2 - k), (w / 2 - k, h / 2), (-w / 2 + k, h / 2), (-w / 2, h / 2 - k), (-w / 2, -h / 2 + k)]; m = min(w, h) * jit
    return [(x + R.uniform(-m, m), y + R.uniform(-m, m)) for x, y in P]


def brick(b, c, x, y, z, w, h, d, col, edge=None, full=False, jit=.05, tone=.12):
    """a pressed stone on a wall or floor: centre of its back face, axes, size. col may be fn(point)"""
    c, x, y, z = Vector(c), Vector(x), Vector(y), Vector(z); P = outline(w, h, b.R, jit=jit); f = col if callable(col) else (lambda p: (col, .12)); t = b.R.uniform(-tone, tone); lift = b.R.uniform(-.08, .08)
    def C(p, k=0): q, g = f(p); return mix(mix(q, '#FFF3DC' if t > 0 else '#1E1C22', abs(t)), '#2A2422', k), g
    def R_(k, e): return [c + x * px * k + y * py * k + z * (e + lift * px * d) for px, py in P]
    r0, r1 = R_(1.0, 0), R_(.93, d * .72); rings = [r0, r1]; cols = [[C(p, .55) for p in r0], [C(p) for p in r1]]
    if full: r2 = R_(.62, d); rings.append(r2); cols.append([C(p, -.0) for p in r2])
    top = c + z * d * 1.04; b.loft(rings, cols, None, top, cb=C(top))


def cube(b, c, size, col, rot=(0, 0, 0), jit=.05, bottom=True, tone=.12):
    """a free-standing soft block: capstones, lintels, crates. c is the centre"""
    M = Euler(rot).to_matrix(); c = Vector(c); w, d, h = size; P = outline(w, d, b.R, c=.2, jit=jit); f = col if callable(col) else (lambda p: (col, .12)); t = b.R.uniform(-tone, tone); e = min(size) * .16
    def R_(k, z): return [c + M @ Vector((px * k, py * k, z)) for px, py in P]
    def C(p, k=0): q, g = f(p); return mix(mix(q, '#FFF3DC' if t > 0 else '#1E1C22', abs(t)), '#2A2422', k), g
    k = 1 - 1.6 * e / max(w, d); rings = [R_(k, -h / 2), R_(1, -h / 2 + e), R_(.98, h / 2 - e), R_(k, h / 2)]
    if not bottom: rings = rings[1:]
    b.loft(rings, [[C(p, .3 * (i == 0 and bottom)) for p in r] for i, r in enumerate(rings)], c + M @ Vector((0, 0, -h / 2)) if bottom else None, c + M @ Vector((0, 0, h / 2 * 1.03)), ca=C(c, .3), cb=C(c + M @ Vector((0, 0, h / 2))))


def tide(cols, R, wet=.9, green='#5F7A3A', dark='#39423C', fade=.5):
    """stone colour for a wall in the tide: dark and green toward the bottom"""
    base = R.choice(cols)
    def f(p):
        t = 1 - sm(wet - fade, wet + fade, p[2] + .5 * nz(p, .9)); d = 1 - sm(0, wet * .7, p[2] + .3 * nz(p, 1.3, 4)); return mix(mix(base, green, t * .75), dark, d * .7), .12 + .35 * t
    return f


# ---------------------------------------------------------------- strandline
def shell_fan(b, p, r, c1, c2, rot=0.0, tilt=0.0, S=7, dome=.42, ears=False, n=(0, 0, 1)):
    """cockle or scallop, hinge at p, opening along rot"""
    M = Matrix.Rotation(rot, 3, 'Z') @ Matrix.Rotation(-tilt, 3, 'Y'); p = Vector(p); rings = []; cols = []; A0 = 1.12
    for k, h in ((.12, .10), (.55, dome), (.90, dome * .62), (1.05, .0)):
        rings.append([p + M @ Vector((r * (k * math.cos(a) * 1.05), r * k * math.sin(a) * 1.05, r * (h * (.55 + .45 * math.cos(a)) + (.05 if j % 2 else -.03) * k))) for j, a in enumerate([-A0 + 2 * A0 * j / (S - 1) for j in range(S)])]); t = k; cols.append([(mix(c1, c2, (.75 if j % 2 else .15) * (.4 + .6 * t)), .3) for j in range(S)])
    b.loft(rings[::-1], cols[::-1], None, p + M @ Vector((-.05 * r, 0, .07 * r)), cb=(c2, .3), closed=False)
    b.loft([[p + M @ Vector((r * 1.05 * math.cos(a), r * 1.05 * math.sin(a), 0)) for a in [A0 - 2 * A0 * j / 3 for j in range(4)]]], [(mix(c1, '#FFFFFF', .4), .4)], None, p + M @ Vector((0, 0, .0)), closed=False)
    if ears: b.tube([p + M @ Vector((.02 * r, -.3 * r, .03 * r)), p + M @ Vector((.02 * r, .3 * r, .03 * r))], [.09 * r, .09 * r], (c1, .3), seg=3, per=1)


def shell_spire(b, p, l, r, c1, c2, rot=0.0, S=6, whorls=3, flat=1.0):
    """whelk or topshell lying on its side, or standing if flat = 0"""
    p = Vector(p); d = pol(1, rot, 0) if flat else Vector((0, 0, 1)); u, v, _ = frame(d); rings = []; cols = []; q0 = p + (Vector((0, 0, r * .8)) if flat else Vector((0, 0, 0)))
    for i in range(whorls * 2 + 1): t = i / (whorls * 2); w = r * (1 - t) ** .85 * (1.0 if i % 2 else .80) + .012; rings.append([q0 + d * l * (t * .92 + .03 * math.sin(2 * math.pi * j / S)) + (u * math.cos(2 * math.pi * j / S) + v * math.sin(2 * math.pi * j / S)) * w for j in range(S)]); cols.append((c1 if i % 2 else c2, .35))
    b.loft(rings, cols, q0 - d * l * .10, q0 + d * l, ca=('#6E4A38', .4), cb=(c2, .35))


@asset('shellA', 'shellB', 'shellC', 'shellD', 'shellE', 'shellF')
def shells(n):
    b = Bag(n); R = random.Random(n)
    if n == 'shellA': shell_fan(b, (-.10, 0, .02), .20, '#F2E2C4', '#C98A5A', S=9)
    if n == 'shellB': shell_fan(b, (-.11, 0, .02), .21, '#F6C9BE', '#D9626A', S=9, dome=.28, ears=True)
    if n == 'shellC': shell_spire(b, (-.18, 0, 0), .40, .125, '#EADCC0', '#B08D66', whorls=3, S=5)
    if n == 'shellD': shell_spire(b, (0, 0, 0), .26, .17, '#EFD9CB', '#B8536A', whorls=2, S=7, flat=0)
    if n == 'shellE': mussel(b, (-.19, 0, .06), (1, 0, .02), (0, 0, 1), .38, R)
    if n == 'shellF':
        for s in (-1, 1): shell_fan(b, (0, s * .01, .02), .19, '#F9DDD2', '#E8948F', rot=s * math.pi / 2 + .1, tilt=.12, S=6, dome=.3)
    return A(n, [b.obj()])


@asset('seaglassA', 'seaglassB', 'seaglassC', 'seaglassD', 'seaglassE')
def seaglass(n):
    i = 'ABCDE'.index(n[-1]); c = ('#4FAE7E', '#EAF4EC', '#D9882E', '#3E7FC4', '#EE9FB0')[i]; sz = ((.34, .24, .13), (.28, .26, .12), (.38, .20, .14), (.30, .27, .13), (.26, .22, .15))[i]
    o = rock(n, sz, 60 + i, 78, lambda p, q: (mix(c, '#FFFFFF', .10 + .22 * sm(.3, 1, q[2]) + .2 * nz(p, 9)), .84), planes=(3, 5, 4, 4, 3)[i], k=9, zr=(-.1, .1), flat=.6, flatb=.6, cut=0, open_=False, lump=.006, dents=1, dent=.03); return A(n, [o])


@asset('driftA', 'driftB', 'driftC')
def drift(n):
    b = Bag(n); R = b.R; c = lambda t: (mix('#BBAE9E', '#94836F', .5 + .5 * math.sin(t * 9 + 1)), .08)
    if n == 'driftA':      # long wind-bent branch with two stubs
        b.tube([(-1.5, .1, .10), (-.8, -.08, .20), (0, .05, .16), (.8, .22, .24), (1.45, .08, .42)], [.13, .17, .14, .10, .05], c, seg=7, per=2, tip=.3, grain=.14); b.tube([(-.5, -.02, .2), (-.32, -.35, .30), (-.02, -.62, .22)], [.10, .07, .035], c, seg=5, per=2, grain=.12); b.tube([(.45, .14, .2), (.62, .40, .42)], [.08, .05], c, seg=5, per=2, tip=.4)
        k = ((-.9, -.1, .33), (.2, .02, .28))
    if n == 'driftB':      # a stout log, cut end and shipworm holes
        r = [[Vector((x, .27 * w * math.cos(a) * (1 + .08 * math.sin(3 * a + x)), .26 + .26 * w * math.sin(a))) for a in [2 * math.pi * j / 9 for j in range(9)]] for x, w in ((-.62, .92), (-.56, 1.04), (-.1, .95), (.3, 1.0), (.62, .7), (.8, .35))]; b.loft(r[::-1], [('#B8A896', .1), ('#9A8874', .1), ('#AC9A86', .1), ('#947F6A', .1), ('#AE9C88', .1), ('#CDB592', .1)], Vector((.92, .03, .3)), None); b.loft([r[0]], [('#D6BE96', .1)], None, Vector((-.63, 0, .26)), cb=('#A98A62', .1))
        b.tube([(.0, -.05, .45), (.1, -.12, .66), (.22, -.12, .74)], [.09, .06, .04], c, seg=5, per=1); k = ((.25, -.1, .52), (-.3, -.12, .5), (-.35, .1, .52))
        for x, z in ((-.35, .28), (-.1, .22), (.2, .3), (.05, .36)): b.dome((x, -.265, z), (0, -1, .1), .035, .008, ('#5A4838', .1), seg=5, top=('#1E1612', .1), sink=.02)
    if n == 'driftC':      # a root, antlers up
        b.tube([(-.75, .1, .12), (-.3, 0, .22), (.1, 0, .30), (.42, .05, .62), (.55, .0, 1.0)], [.10, .17, .20, .11, .04], c, seg=7, per=2, grain=.14); b.tube([(.05, 0, .3), (-.1, .15, .65), (-.35, .2, .95)], [.14, .08, .03], c, seg=5, per=2, grain=.12); b.tube([(.1, 0, .25), (.5, -.25, .28), (.95, -.3, .10)], [.14, .10, .04], c, seg=5, per=2, grain=.12); b.tube([(.4, .05, .6), (.7, .22, .75), (.8, .3, 1.0)], [.07, .05, .03], c, seg=3, per=1); k = ()
    for q in k: b.barnacle(q, (0, -.2, 1), .05, seg=5)
    return A(n, [b.obj()])


def rope(b, pts, r, col='#C9A66B', seg=5, per=2): b.tube(pts, r, lambda t: (mix(col, '#7E5F3A', .5 + .5 * math.sin(t * len(pts) * per * 2.1)), .1), seg=seg, per=per)
def cork(b, p, r, c, rot=0.0):
    """a fishing float: ball with a band"""
    p = Vector(p); d = pol(1, rot, .3).normalized(); u, v, d = frame(d); b.loft([[p + (u * math.cos(2 * math.pi * j / 7) + v * math.sin(2 * math.pi * j / 7)) * r * k + d * r * z for j in range(7)] for k, z in ((.75, -.68), (1, -.15), (1, .15), (.75, .68))], [(c, .5), (c, .5), ('#F2E7D0', .5), ('#F2E7D0', .5)], p - d * r, p + d * r, cb=(c, .5))


@asset('wrackLine')
def wrack_line(n):
    b = Bag(n); R = random.Random(5); dry = [['#3A2C1E', '#5E4630', '#80643E'], ['#2E2824', '#4C4038', '#6E5C4A'], ['#4A3220', '#74502A', '#A07A3C'], ['#4A4E2A', '#6E7038', '#98924A'], ['#4E2430', '#7A3440', '#9A5A54']]
    for i in range(17):
        x = -1.85 + 3.7 * i / 16 + R.uniform(-.1, .1); y = .16 * math.sin(x * 1.7) + R.uniform(-.14, .14); a = R.choice((0, math.pi)) + R.uniform(-.7, .7); l = R.uniform(.5, .85); h = R.uniform(.08, .2); w = R.uniform(.06, .12)
        b.tube([Vector((x, y, h * .5)) - pol(l / 2, a), Vector((x, y, h)) + pol(.08, a + 1.5), Vector((x, y, h * .4)) + pol(l / 2, a + .2)], [w * .6, w, w * .4], grad(dry[i % 5], .15), strap=True, per=1, flat=.25)
        if i % 3 == 0: b.dome((x, y, h), (0, 0, 1), .05, .07, (dry[i % 5][2], .3), seg=5)
    for i in range(4): x = -1.4 + i * .95; b.dome((x, .16 * math.sin(x * 1.7), 0), (0, 0, 1), .24, .13, (dry[i][0], .1), seg=6, sq=(1.5, .7), spin=0)
    shell_fan(b, (-1.25, -.2, .12), .17, '#F2E2C4', '#C98A5A', rot=.6, S=5); shell_fan(b, (.75, .16, .16), .15, '#F6C9BE', '#D9626A', rot=2.2, S=5); shell_spire(b, (1.5, -.12, .10), .26, .08, '#EADCC0', '#B08D66', rot=-.4, S=5, whorls=2); cork(b, (-.35, -.02, .24), .11, '#D8603A', 1)
    rope(b, [(.05, .1, .15), (.3, -.08, .24), (.6, .05, .15), (.9, -.12, .14), (1.12, .05, .08)], .032, '#3E8F9A', seg=4, per=1); return A(n, [b.obj()])


@asset('bundle')
def bundle(n):
    """a mound of washed-up weed. Pull l1 to l6 off in order; body is the last nest with a hollow for the find"""
    R = random.Random(3); b = Bag(n); parts = {}
    b.loft([[pol(r * (1 + .10 * math.sin(3 * a + z * 9)), a, z) for a in [2 * math.pi * j / 12 for j in range(12)]] for r, z in ((.82, -.02), (.70, .17), (.50, .25), (.32, .12))], [('#5B4630', .1), ('#7A5F3C', .1), ('#8A6E46', .1), ('#4E3B28', .1)], None, Vector((0, 0, .05)), cb=('#3A2C20', .1))
    for i in range(12): a = i * .524 + R.uniform(-.15, .15); r = .60 + .12 * (i % 2); z = .15 + .07 * (i % 3); b.tube([pol(r, a - .5, z - .03), pol(r + .08, a, z + .08), pol(r - .04, a + .5, z)], [.03, .07, .03], grad([('#6E4E2C', '#A3824A'), ('#4E4A26', '#8B8740'), ('#8A6A42', '#C9A76A')][i % 3], .15), seg=4, per=1, flat=.6)
    parts['body'] = (None, [b.obj()])
    def layer(k, a, r=.95): b = Bag(f'{n}{k}'); parts[k] = (tuple(pol(r, a, .04) * U), [b]); return b
    z = lambda x, y, h: max(.05, h * (1 - (x * x + y * y) / 1.15))
    c = layer('l6', 2.6)                      # foam: a soft pile of dirty cream bubbles
    for i in range(9): a = i * 2.4; r = .13 * i ** .6; q = pol(r, a) + pol(.18, 2.6); c.dome(Vector((q.x, q.y, .18)), pol(r, a, .6), R.uniform(.17, .25), R.uniform(.16, .24), (('#F1E8D4', '#E3D3B4', '#F7F1E2')[i % 3], .5), seg=6)
    c = layer('l5', -.3); pts = []            # rope: a loose coil with a frayed end
    for i in range(15): a = -.3 + i * .92; r = .62 - .018 * i + .05 * math.sin(i * 2.1); pts.append(pol(r, a, .30 + .018 * i + .03 * math.sin(i * 1.3)))
    rope(c, [pol(1.0, -.3, .05)] + pts, .055, '#D3AE70', seg=5, per=2)
    c = layer('l4', 1.2)                      # dry wrack
    for i in range(7): a = 1.2 + math.pi + (i - 3) * .28; r = .75; o = pol(.62, 1.2); pt = [Vector((o.x, o.y, 0)) + pol(l, a) for l in (0, .45, .95, 1.35)]; c.tube([(q.x, q.y, z(q.x, q.y, .56) + .02 * (i % 3)) for q in pt], [.05, .11, .10, .04], grad(('#3E2C1C', '#6E5030', '#A27E48') if i % 2 else ('#4A3A24', '#7C6A38', '#A89A52'), .2), strap=True, per=2, flat=.2, ruff=.02)
    for i in range(4): q = pol(.45, i * 1.6); c.dome((q.x, q.y, z(q.x, q.y, .56)), (0, 0, 1), .06, .09, ('#A9843E', .4), seg=5)
    c = layer('l3', math.pi - .35, 1.05)      # a plank with old blue paint and two nails
    plank(c, (-1.12, .34, .42), (.98, -.30, .66), .34, .10, lambda t: (mix('#5C8C9C', '#9C8A74', .5 + .5 * math.sin(t * 11)), .15), segs=4, up=(.1, .25, 1), end='#C9AE86')
    for t in (.12, .86): q = Vector((-1.12, .34, .42)).lerp(Vector((.98, -.30, .66)), t); c.dome(q + Vector((0, .02, .05)), (0, 0, 1), .04, .04, ('#7A4A34', .4), seg=5)
    c = layer('l2', -2.0)                     # scrap of green net, draped, with a cork
    def nt(i, j): x = -.62 + .31 * i + .06 * math.sin(j * 2); y = -.78 + .31 * j + .05 * math.cos(i * 2); return Vector((x, y, z(x, y, .74) + .03))
    for i in range(5): c.tube([nt(i, j) for j in (0, 1, 2, 3, 4)], .022, ('#4FA08C', .25), seg=3, per=1); c.tube([nt(j, i) for j in range(5)], .022, ('#3E8A7C', .25), seg=3, per=1)
    cork(c, nt(0, 0) + Vector((0, 0, .07)), .11, '#E0703C', .5); cork(c, nt(4, 1) + Vector((0, 0, .07)), .10, '#E3B34A', 2)
    c = layer('l1', .35)                      # wet kelp straps thrown over the top
    for i in range(6): a = .35 + math.pi + (i - 2.5) * .30; o = pol(.85, .35 + (i - 2.5) * .12); pt = [Vector((o.x, o.y, 0)) + pol(l, a) for l in (0, .5, 1.0, 1.5, 1.9)]; c.tube([(q.x, q.y, z(q.x, q.y, .84) + .035 * (i % 2)) for q in pt], [.05, .13, .16, .13, .06], grad((['#5E5422', '#7F7A30', '#A09A42'], ['#6A4A1E', '#93702C', '#BC9A46'])[i % 2], .6), strap=True, per=3, flat=.12, ruff=.035, rf=3)
    return A(n, {k: (p, [q.obj() if isinstance(q, Bag) else q for q in o]) for k, (p, o) in parts.items()}, ao=.04)


# ---------------------------------------------------------------- signs in the sand
SAND, DAMP = '#CFA876', '#A97F52'
@asset('wormCast')
def worm_cast(n):
    b = Bag(n); R = random.Random(2); pts = []
    for i in range(19): t = i / 18; r = .19 * (1 - t) ** .7 + .03; a = i * 1.09 + .2 * math.sin(i); pts.append(pol(r, a, .04 + .24 * t ** 1.3 + .012 * math.sin(i * 2)))
    b.tube(pts, [.046] * 18 + [.03], lambda t: (mix('#A97F52', '#D8B384', .5 + .5 * math.sin(t * 30)), .3), seg=4, per=1, caps=(0, 1)); return A(n, [b.obj()])
@asset('sandMound')
def sand_mound(n):
    b = Bag(n); R = random.Random(7); S = 13; w = [1 + R.uniform(-.06, .06) for _ in range(S)]; b.loft([[pol(r * w[j], 2 * math.pi * j / S, z) for j in range(S)] for r, z in ((.41, -.01), (.33, .06), (.22, .145), (.10, .19))], [(SAND, .0), (mix(SAND, DAMP, .4), .1), (SAND, .05), ('#DDBB8C', .0)], None, Vector((.01, 0, .195)), cb=(DAMP, .1)); return A(n, [b.obj()])
def dent(b, P, R, S=12):
    """a raised rim round a dark hollow. P: outline fn(angle) -> (x, y)"""
    pts = [Vector((*P(2 * math.pi * j / S), 0)) for j in range(S)]; c = sum(pts, Vector()) / S; q = lambda k, z, e=0: [c + (p - c) * k + (p - c).normalized() * e + Vector((0, 0, z)) for p in pts]
    b.loft([q(1, -.01, .13), q(1, .055, .05), q(1, .03, .0), q(.72, .012, 0)], [(SAND, 0), ('#DDBB8C', .05), (DAMP, .35), ('#5A3F2A', .5)], None, c + Vector((0, 0, .008)), cb=('#2E1F16', .5))
@asset('keyhole')
def keyhole(n): b = Bag(n); dent(b, lambda a: (.155 * math.cos(a) * (1.0 if math.cos(a) > 0 else 1.25), (.085 if math.cos(a) > -.2 else .042) * math.sin(a)), b.R, 14); return A(n, [b.obj()])
@asset('dimple')
def dimple(n):
    b = Bag(n)
    for s, r in ((-1, .055), (1, .045)): dent(b, lambda a: (s * .125 + r * math.cos(a), r * math.sin(a) + .02 * s), b.R, 9)
    return A(n, [b.obj()])


# ---------------------------------------------------------------- old timber on the beach
def seaworn(R, base='#5E4C40', h=1.0, dry='#A3917C'):
    return lambda t: (mix(mix('#2E3228', '#5F6E38', .5 + .5 * math.sin(t * 23)), mix(base, dry, sm(.3, 1, t)), sm(.12, .42, t)), .45 - .35 * sm(.1, .5, t))


@asset('wreckRibs')
def wreck(n):
    b = Bag(n); R = random.Random(4); b.tube([(-3.0, .1, .30), (-2.2, 0, .10), (0, -.03, .06), (2.2, .02, .10), (2.8, .05, .5), (3.0, .04, 1.15)], [.10, .16, .17, .16, .14, .09], lambda t: (mix('#4A3C32', '#8C7864', sm(.6, 1, t)), .3), seg=6, per=1, tip=.4)
    for i in range(6):
        x = -2.1 + i * .82 + R.uniform(-.07, .07); wd = .95 * (1 - (x / 3.6) ** 2)
        for s in (-1, 1):
            h = (1.5, 2.35, 1.0, 2.5, 1.9, 1.3)[i] * (R.uniform(.8, 1) if s > 0 else R.uniform(.45, .95)); k = min(1, h / 2.2); pts = [(x, s * .1, .08), (x + .02, s * wd * .75, .22), (x + .04, s * wd * (1.05 + .1 * k), .25 + h * .5), (x + .08, s * wd * (1.12 - .12 * k), .1 + h * .93)]
            b.tube(pts, [.12, .16, .14, .09], seaworn(R), seg=5, per=1 if h < 1.3 else 2, tip=.9)
        if i % 2 == 0: b.barnacle((x, -wd * .78 - .06, .36), (0, -1, .5), .08, seg=5); b.barnacle((x + .05, -wd * .98 - .08, .62), (0, -1, .3), .06, seg=5)
    plank(b, (-2.35, -1.02, .55), (.1, -1.10, .72), .30, .09, lambda t: ('#6E5A4A', .25), up=(0, -1, .1), segs=3); plank(b, (.4, 1.05, .62), (2.0, .85, .8), .28, .09, lambda t: ('#7E6A58', .2), up=(0, 1, .1), segs=2); plank(b, (-1.2, -1.75, .05), (.35, -1.5, .10), .30, .09, '#8C7864', segs=2)
    for i in range(5): x = -1.9 + i * .3; strap(b, [(x, -1.10, .62), (x + .04, -1.2, .38), (x + .1 * (i % 2), -1.22, .12)], [.05, .08, .03], grad(['#4F5A24', '#7F8A34', '#A8A040'], .5), per=2)
    return A(n, [b.obj()], ao=.05)


@asset('groyne')
def groyne(n):
    b = Bag(n); R = random.Random(6)
    for i in range(8):
        x = -1.78 + i * .51; h = 1.15 - .06 * i + (.22, -.1, .12, -.32, .16, -.04, .1, -.22)[i]; r = R.uniform(.17, .215); dx, dy = R.uniform(-.09, .09), R.uniform(-.07, .07); S = 6; rings = []; cols = []
        for k, z, c in ((1.12, -.02, '#30362C'), (1.0, h * .42, '#5F6E3A'), (.98, h * .60, '#7E6A56'), (.93, h, '#A6937C')): rings.append([Vector((x + dx * z, dy * z, z)) + pol(r * k * (1.10 if j % 2 else .94), j * 2 * math.pi / S + i) for j in range(S)]); cols.append((mix(c, '#6E5B4B', R.uniform(0, .25)), .4 if z < h * .5 else .1))
        t = Vector((x + dx * h, dy * h, h + R.uniform(-.05, .03))); b.loft(rings, cols); b.loft([rings[-1]], [('#CDB898', .05)], None, t, cb=('#A58E72', .05))
        if i % 2 and i < 7: b.barnacle((x, -r * 1.02, h * .5), (0, -1, .2), .07, seg=5)
        elif i < 7: strap(b, [(x, -r, h * .55), (x + .05, -r - .10, h * .3), (x - .04, -r - .14, .04)], [.06, .10, .04], grad(['#5E6A28', '#8A9238'], .5), per=2)
    return A(n, [b.obj()], ao=.05)


# ---------------------------------------------------------------- harbor stonework
WALLC = ['#8C857C', '#7A7C82', '#9C8E7C', '#6F6A68', '#A3937C', '#868078']
@asset('wallSeg')
def wall_seg(n):
    """tiles along x every 4 units: courses interlock with the next section"""
    b = Bag(n); R = random.Random(11); F = -.34; g = lambda z: (mix(mix('#D9CCB2', '#8A9560', 1 - sm(.5, 1.5, z)), '#4A5240', 1 - sm(0, .7, z)), .1); zs = (-.02, .6, 1.2, 2.72)
    b.loft([[Vector((x, F, z)) for x in (-2, -.7, .7, 2)] for z in zs], [g(z) for z in zs], closed=False); b.loft([[Vector((x, .45, z)) for x in (2, -2)] for z in (-.02, 2.72)], [('#8A8074', .1)] * 2, closed=False)
    H = (.56, .50, .46, .44, .40, .36); z = 0; off = (.0, .22, -.16, .18, -.2, .1)
    for r, h in enumerate(H):
        k = (3, 4, 4, 4, 4, 4)[r]; ws = [R.uniform(.75, 1.3) for _ in range(k)]; t = sum(ws); x = -2 + off[r]
        for w in ws: w = w * 4 / t; brick(b, (x + w / 2, F + .02, z + h / 2), X, Z, -Y, w - .05, h - .045, R.uniform(.12, .2), tide(WALLC, R, 1.0), full=(r in (1, 3) and w > .95), jit=.07); x += w
        z += h
    x = -2
    for w in (1.12, .86, 1.16, .86): cube(b, (x + w / 2, 0, 2.86), (w - .04, .98, .30), lambda p, c=R.choice(['#A79A86', '#9A9288', '#B3A48A']): (c, .08), jit=.035, bottom=False); x += w
    for i, x in enumerate((-1.5, 1.3)): strap(b, [(x, F - .16, .70 - .1 * (i % 2)), (x + .06, F - .26, .4), (x + .02, F - .24, .08)], [.05, .10, .04], grad(['#4F6A28', '#86A63C', '#A9BE50'], .5), per=2)
    for x, z in ((.7, .72),): b.barnacle((x, F - .16, z), -Y, .08, seg=5)
    return A(n, [b.obj()], ao=.05)


@asset('wallSteps')
def wall_steps(n):
    """top landing at z = 3 (back), foot at z = 0 (front)"""
    b = Bag(n); R = random.Random(12); N = 8; rise = 3 / N; run = .42; D = N * run
    for i in range(N):
        y = -D / 2 + i * run; z = i * rise; ks = ((1.6, 1.4), (1.0, 2.0), (1.75, 1.25), (1.3, 1.7), (1.55, 1.45), (1.15, 1.85), (1.7, 1.3), (1.4, 1.6))[i]; x = -1.5
        for w in ks: col = tide(WALLC, R, .95); cube(b, (x + w / 2, y + run * .5 + .03, z + rise * .5), (w - .03, run + .10, rise * R.uniform(.98, 1.04)), lambda p, c=col: (mix(c(p)[0], '#C4B69C', .35 * sm(-.1, .1, p[2] - z - rise * .7)), c(p)[1]), jit=.035, bottom=False); x += w
    for s in (-1, 1):       # rough cheeks
        P = [(-D / 2 + .1, -.02), (D / 2, -.02), (D / 2, 2.72), (D / 2 - .4, 2.72)]; V = [Vector((s * 1.44, y, z)) for y, z in P]; b.add(V, [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], [('#5E6448', .3), ('#6A6458', .1), ('#9C8E7C', .1), ('#9C8E7C', .1)])
        for y, z, w, h in ((1.15, .4, .9, .7), (.15, .35, .95, .62), (1.2, 1.2, .8, .7), (1.3, 2.0, .6, .6)): brick(b, (s * 1.44, y, z), Y * s, Z, X * s, w, h, .12, tide(WALLC, R, 1.0))
    b.add([Vector((-1.45, D / 2 + .08, -.02)), Vector((1.45, D / 2 + .08, -.02)), Vector((1.45, D / 2 + .08, 2.9)), Vector((-1.45, D / 2 + .08, 2.9))], [(3, 2, 1, 0)], [('#7A7468', .1)] * 4)
    for i, x in enumerate((-1.1, .9)): strap(b, [(x, -1.40 + .42 * (i % 2), .44 + .375 * (i % 2)), (x + .02, -1.74 + .42 * (i % 2), .40 + .375 * (i % 2)), (x + .05, -1.84 + .42 * (i % 2), .06 + .375 * (i % 2))], [.08, .13, .05], grad(['#4F6A28', '#86A63C', '#A9BE50'], .5), per=2)
    return A(n, [b.obj()], ao=.05)


@asset('jettySeg')
def jetty(n):
    """tiles along y every 4 units; plank tops at z = 0"""
    b = Bag(n); R = random.Random(13)
    for i in range(9): y = -2 + 4 * (i + .5) / 9; c = mix(R.choice(['#8A6A4A', '#7C6048', '#977653', '#84705A']), '#C9A97C', R.uniform(0, .15)); plank(b, (-1.5 - R.uniform(0, .06), y, -.06 + R.uniform(-.012, .012)), (1.5 + R.uniform(0, .06), y + R.uniform(-.02, .02), -.06), .415, .13, c, segs=2, wob=.012)
    for i in range(1, 9, 3):
        for s in (-1, 1): b.dome((s * 1.15, -2 + 4 * (i + .5) / 9, .0), Z, .03, .022, ('#4A3A33', .4), seg=4, sink=.01)
    for s in (-1, 1):
        plank(b, (s * 1.15, -2, -.25), (s * 1.15, 2, -.25), .16, .26, '#5E4636', segs=1)
        for y in (-1.3, 1.3):
            j = R.uniform(-.06, .06); rings = [[Vector((s * 1.32 + j * z / -5, y, z)) + pol(r, a * math.pi / 3.5) for a in range(7)] for z, r in ((-5, .20), (-3.2, .17), (-1.9, .165), (-.1, .15))]; b.loft(rings, [('#2C3A30', .5), ('#51683A', .5), ('#5E5040', .35), ('#7A5F48', .15)], None, Vector((s * 1.32, y, .0)), cb=('#A58A68', .1))
            b.barnacle((s * 1.32 - s * .02, y - .17, -2.2), -Y, .10, seg=5)
            strap(b, [(s * 1.32 + .1, y - .15, -2.1), (s * 1.32 + .18, y - .28, -2.6), (s * 1.32 + .1, y - .25, -3.2)], [.06, .11, .04], grad(['#5E6A28', '#8A9238'], .5), per=2)
    for y in (-1.3, 1.3): plank(b, (-1.35, y - .02, -.45), (1.35, y - .02, -.45), .13, .22, '#6A4E3A', segs=1)
    plank(b, (-1.35, 1.32, -2.7), (1.35, 1.32, -.8), .12, .12, '#4E4A38', segs=1); return A(n, [b.obj()], ao=.05)


@asset('streetTile')
def street_tile(n):
    b = Bag(n); R = random.Random(14); b.add([Vector((x, y, .03)) for x, y in ((-2, -2), (2, -2), (2, 2), (-2, 2))], [(0, 1, 2, 3)], [('#A89272', .1)] * 4); N = 6; h = 4 / N
    for r in range(N):
        ws = [R.uniform(.8, 1.2) for _ in range(5 if r % 3 else 4)]; t = sum(ws); x = -2 + (.0, .3, -.12, .38, .1, -.25)[r]
        for w in ws: w = w * 4 / t; c = R.choice(['#8A8580', '#77787E', '#9A8C7A', '#6E6C70', '#A2907A', '#857A78']); brick(b, (x + w / 2, -2 + (r + .5) * h, .03), X, Y, Z, w - .055, h - .06, R.uniform(.09, .13), lambda p, c=c: (c, .2), jit=.06); x += w
    return A(n, [b.obj()], ao=.03)


# ---------------------------------------------------------------- the drowned street
def drapes(b, pts, R, ls=(.4, .9), w=.06, cs=(['#4F5A24', '#7F8A34', '#B5AC48'], ['#5A3E1E', '#8A6428', '#C49A42']), out=(0, -1, 0), k=2):
    """weed hanging in front of a wall: a few strands of different lengths from each point"""
    o = Vector(out); side = o.cross(Z).normalized()
    for i, p in enumerate(pts):
        l0 = R.uniform(*ls)
        for q in range(k): p1 = Vector(p) + side * (q - (k - 1) / 2) * w * 1.7; l = l0 * (1, .68, .85)[(q + i) % 3]; m = R.uniform(-.09, .09); strap(b, [p1 + Z * .03, p1 + o * .10 + side * m - Z * l * .5, p1 + o * .07 - side * m * .8 - Z * l], [w * .7, w, w * .6], grad(cs[(i + q // 2) % len(cs)], .5), up=o)


ARCH = {'archA': ('#8E877C', '#3E7E78', 1.18, 2.15), 'archB': ('#7C8088', '#A5452F', 1.2, 1.75), 'archC': ('#A3917A', '#C99A3C', 1.15, 1.5)}
@asset(*ARCH)
def arches(n):
    """A: square lintel and a teal door. B: round arch, red door. C: pointed chapel arch, mustard door. All lean"""
    st, dc, W, H = ARCH[n]; R = random.Random(n); b = Bag(n); i_ = 'ABC'.index(n[-1]); y0 = -.30; T = [st, mix(st, '#6A6C74', .5), mix(st, '#B5A488', .4)]; col = lambda: tide(T, R, .55, fade=.35)
    bk = [(-W / 2 - .1, -.05), (W / 2 + .1, -.05), (W / 2 + .1, H + .1)] + ([] if i_ == 0 else [(.42, H + .45), (0, H + (.68, .95)[i_ - 1]), (-.42, H + .45)]) + [(-W / 2 - .1, H + .1)]; b.add([Vector((x, .12, z)) for x, z in bk], [tuple(range(len(bk)))], [('#17191A', .1)] * len(bk))
    for s in (-1, 1):
        z = -.05
        hs = ((.62, .48, .66, .44) if s < 0 else (.45, .7, .5, .55)) if i_ == 0 else ((.62, .5, .55) if s < 0 else (.45, .7, .52))
        for h in hs: h = h * (H + .05) / sum(hs); cube(b, (s * (W / 2 + .19 + R.uniform(-.03, .03)), R.uniform(-.03, .03), z + h / 2), (R.uniform(.36, .46), .58, h - .02), col(), jit=.05, bottom=False); z += h
    if i_ == 0: cube(b, (0, -.02, H + .19), (W + .95, .64, .36), col(), rot=(0, .03, 0), jit=.04); cube(b, (.05, -.06, H + .50), (W + 1.1, .74, .20), col(), rot=(0, .03, 0), jit=.03)
    else:
        rr = W / 2 + .19; K_ = 7 if i_ == 1 else 6
        for k in range(K_):
            if i_ == 1: a = math.pi * (k + .5) / K_; c = Vector((rr * math.cos(a), 0, H + rr * math.sin(a))); an = a
            else: s = 1 if k < 3 else -1; m = k if k < 3 else 5 - k; a = (m + .5) * math.radians(62) / 3; c = Vector((s * (-rr + 2 * rr * math.cos(a)), 0, H + 2 * rr * math.sin(a) * .92)); an = a if s > 0 else math.pi - a
            cube(b, c, (.40, .58, 1.0 * (math.pi * rr / K_ if i_ == 1 else 2 * rr * math.radians(62) / 3 * 1.02)), col(), rot=(0, -an + (math.pi if an > 1.58 else 0), 0), jit=.05, bottom=False)
        if i_ == 1: cube(b, (0, -.08, H + rr + .06), (.34, .66, .5), col(), jit=.05)
    sx = (1, -1, 1)[i_]                         # a broken stub of wall on one side
    for x, z, w, h in ((.72, .22, .62, .44), (.66, .68, .5, .4), (.74, 1.06, .62, .34)): cube(b, (sx * (W / 2 + x - .02), .08, z), (w * .8, .42, h), col(), jit=.08, bottom=False)
    cube(b, (0, -.36, .06), (W + .2, .42, .18), col(), jit=.05, bottom=False)
    d = Bag(n + 'd'); hx = -W / 2 + .02; N = 4; pw = (W - .04) / N       # swollen planks
    top_ = lambda x: H - .03 if i_ == 0 else (H + math.sqrt(max(.01, (W / 2) ** 2 - x * x)) * .96 if i_ == 1 else H + (W * .92) * math.sin(math.acos(min(1, (abs(x) + W / 2) / W))) * .97)
    for k in range(N):
        x = -W / 2 + .02 + pw * (k + .5); t = top_(x - .5 * pw * (1 if x > 0 else -1)) + R.uniform(-.03, .0); c = mix(dc, '#C9B99A', R.uniform(.0, .22)); plank(d, (x, y0 + .10 - .02 * (k % 2), .06), (x, y0 + .10 - .02 * (k % 2), t), pw * .98, .10, lambda q, c=c: (mix('#3F4A34', c, sm(.05, .35, q)), .4 - .25 * q), up=(0, -1, 0), segs=3, wob=.02)
    for z in (.45, H - .35): d.tube([(hx, y0, z), (0, y0 - .03, z + .02), (W * .32, y0 - .01, z)], [.055, .06, .035], ('#4A3A34', .35), seg=4, per=1, up=(0, -1, 0), flat=.5)
    hz = H * .55; d.tube([Vector((W * .30, y0 - .07, hz)) + Vector((.09 * math.sin(a), -.02, .09 * math.cos(a))) for a in (0, 1.57, 3.14, 4.71, 6.28)], .022, ('#C79A45', .5), seg=4, per=1); d.dome((W * .30, y0 + .03, hz + .09), -Y, .05, .06, ('#C79A45', .5), seg=5)
    for q in range(3 - (n == 'archB')): d.barnacle((W * (-.3 + .28 * q), y0 + .04, .25 + .13 * (q % 2)), -Y, .07, seg=5)
    drapes(b, [(x * (W / 2 + .3), -.34, H + (.42, .3, .2)[i_]) for x in (-1, -.8, .9)] + [(sx * (W / 2 + .7), -.18, 1.2)], R, (.6, 1.2), .07)
    for q in range(5): s = R.choice((-1, 1)); b.barnacle((s * (W / 2 + R.uniform(.08, .3)), -.31, R.uniform(.15, .9)), -Y, R.uniform(.06, .1), seg=5)
    b.dome((-(W / 2 + .30), -.36, .05), pol(1, -1.6, 1), .16, .13, ('#C4506A', .5), seg=6); parts = {'body': (None, [b.obj()]), 'door': ((hx, y0 + .06, 0), [d.obj()])}
    tilt = Euler((-.05, (.06, -.07, .05)[i_], (.10, -.08, .05)[i_])); [move(o, (0, 0, -.008), tuple(tilt)) for _, os_ in parts.values() for o in os_]; pv = tilt.to_matrix() @ Vector((hx, y0 + .06, 0)) * U; parts['door'] = (tuple(pv), parts['door'][1]); return A(n, parts, ao=.06)


@asset('drownedWall')
def drowned_wall(n):
    b = Bag(n); R = random.Random(21); tops = (1.0, 1.75, 1.95, 1.2, .62); xs = [-1.7 + .68 * i for i in range(6)]
    for i, t in enumerate(tops):                 # rubble core with a crumbled top
        cube(b, ((xs[i] + xs[i + 1]) / 2, .05, t / 2 - .05), (.74, .40, t), lambda p: (mix('#6A6656', '#BFB196', sm(.3, 1.4, p[2])), .1), jit=.06, bottom=False)
    z = 0
    for r, h in enumerate((.46, .42, .40, .38)):
        x = -1.72 + .18 * (r % 2)
        while x < 1.6:
            w = R.uniform(.5, .8); i = min(4, max(0, int((x + w / 2 + 1.7) / .68)))
            if z + h * .7 < tops[i] and x + w < 1.8: brick(b, (x + w / 2, -.14, z + h / 2), X, Z, -Y, w - .05, h - .05, R.uniform(.09, .16), tide(WALLC, R, .8), jit=.08)
            x += w
        z += h
    cube(b, (1.35, -.45, .12), (.6, .42, .34), tide(WALLC, R, .5), rot=(.2, .1, .5), bottom=False); cube(b, (-1.15, -.62, .10), (.48, .4, .3), tide(WALLC, R, .5), rot=(-.1, .2, -.4), bottom=False)
    drapes(b, [(-.9, -.2, 1.6), (.1, -.22, 1.9)], R, (.6, 1.1)); return A(n, [b.obj()], ao=.05)


@asset('drownedLamp')
def drowned_lamp(n):
    """a street lamp leaning in the weed, glass gone, a pink anemone where the flame was"""
    b = Bag(n); R = random.Random(22); q = lambda z, x=0, y=0: Vector((x + z * .16, y + .05 * math.sin(z), z)); ir = lambda t: (mix('#4F6A48', '#3F5A58', sm(.1, .5, t)) if t < .5 else mix('#3F5A58', '#7A5040', sm(.5, 1, t) * .5), .35)
    cube(b, (0, 0, .14), (.8, .8, .34), tide(['#8C857C'], R, .4), bottom=False)
    b.tube([q(.25), q(.7), q(1.3), q(2.0), q(2.35)], [.17, .11, .085, .075, .09], ir, seg=7, per=1); b.tube([q(.72), q(.80)], [.17, .17], ('#58706A', .35), seg=7, per=1); b.tube([q(1.95, -.32), q(1.98), q(1.95, .32)], [.04, .05, .04], ('#4A5F5C', .35), seg=4, per=1)
    for a in range(4): u = pol(.17, a * 1.571 + .6); w = pol(.27, a * 1.571 + .6); b.tube([q(2.36) + u, q(2.86) + w], [.026, .026], ('#4A5F5C', .35), seg=4, per=1, caps=(0, 0))
    r_ = lambda k, z: [q(z) + pol(k, a * 1.571 + .6 + o) for a in range(4) for o in (0, .785)]; b.loft([r_(.19, 2.32), r_(.21, 2.38)], [('#58706A', .35)] * 2, q(2.3), q(2.4)); b.loft([r_(.35, 2.84), r_(.36, 2.90), r_(.13, 3.12)], [('#3F5A58', .35), ('#6A5548', .3), ('#58706A', .35)], q(2.86), q(3.24), ca=('#1E2A2A', .2))
    b.dome(q(2.38), Z, .11, .14, ('#C4506A', .5), seg=6)
    for a in range(7): b.tube([q(2.5) + pol(.05, a * .9), q(2.60) + pol(.14, a * .9)], [.032, .024], ('#F3B9BE', .5), seg=3, per=1, caps=(0, 1))
    drapes(b, [q(1.95, -.3, -.03), q(1.98, -.15, -.05), q(1.95, .28, -.03), q(2.84, -.2, -.25), q(2.86, .2, -.24)], R, (.5, 1.0), .05)
    for i in range(5): b.barnacle(q(.4 + i * .13) + pol(.12 - .01 * i, -1.6 + .7 * math.sin(i * 2)), pol(1, -1.6 + .7 * math.sin(i * 2), .2), .065, seg=5)
    for i in range(4): a = -2.4 + i * .55; strap(b, [pol(.36, a, .3), pol(.62, a, .22), pol(.95, a + .2, .04)], [.07, .12, .05], grad(['#4F5A24', '#7F8A34', '#A8A040'], .5), per=2)
    return A(n, [b.obj()], ao=.05)


def wheel(b, c, r, u, v, R, col='#7A5E48', gap=(), hub='#4A3A34', S=10):
    c, u, v = Vector(c), Vector(u), Vector(v); P = [c + u * r * math.cos(2 * math.pi * i / S) + v * r * math.sin(2 * math.pi * i / S) for i in range(S + 1)]; b.tube(P[len(gap):], r * .10, lambda t: (mix(col, '#A08A70', .5 + .5 * math.sin(t * 14)), .25), seg=4, per=1, up=u.cross(v), caps=(1, 1))
    for i in range(6):
        if i in gap: continue
        a = i * math.pi / 3 + .26; b.tube([c + (u * math.cos(a) + v * math.sin(a)) * r * .15, c + (u * math.cos(a) + v * math.sin(a)) * r * .95], [r * .065, r * .05], (mix(col, '#B09A7C', .3), .2), seg=4, per=1, caps=(0, 0))
    w = u.cross(v); b.tube([c - w * r * .16, c + w * r * .16], [r * .19, r * .19], (hub, .35), seg=6, per=1, tip=.4)


@asset('drownedCart')
def drowned_cart(n):
    """a handcart on its last wheel, bed full of sand and mussels"""
    b = Bag(n); R = random.Random(23); M = Euler((.0, .20, .25)).to_matrix(); O = Vector((0, 0, .72)); q = lambda x, y, z: M @ Vector((x, y, z)) + O; ex, ey, ez = M @ X, M @ Y, M @ Z; pc = lambda c: (lambda t: (mix(c, '#4E5A34', .5 * (1 - abs(2 * t - 1))), .25))
    for i in range(4): plank(b, q(-.95, -.42 + .28 * i, 0), q(.95, -.42 + .28 * i, 0), .27, .08, pc(R.choice(WOOD)), up=ez, segs=1)
    for s in (-1, 1): plank(b, q(-.98, s * .58, .16), q(.98 if s > 0 else .3, s * .58, .16), .26, .07, pc('#4F7F86'), up=ey * s, segs=2)
    plank(b, q(.98, -.55, .16), q(.98, .55, .16), .26, .07, pc('#4F7F86'), up=ex, segs=1)
    for s in (-1, 1): plank(b, q(-.9, s * .42, -.08), q(-1.9, s * .36, -.02 + .1 * s), .09, .09, '#7A6856', up=ez, segs=1)
    wheel(b, q(.25, -.74, -.12), .60, ex, ez, R); u, v, w = frame((.25, -.3, 1)); wheel(b, (.95, -1.15, .14), .55, u, v, R, gap=(0, 1, 2))
    b.dome(q(.3, .05, .02), ez, .52, .26, ('#C2A074', .1), seg=5, top=('#D8BA8C', .05)); [mussel(b, q(-.35 + .16 * i, -.15 + .1 * (i % 2), .10), pol(1, 1 + i, .5), Z, .28, R) for i in range(3)]
    b.barnacle(q(.98, -.3, .3), ez, .075, seg=5)
    drapes(b, [q(-.3, -.62, .3), q(-.8, -.62, .28)], R, (.4, .7), .07); return A(n, [b.obj()], ao=.05)


@asset('drownedWell')
def drowned_well(n):
    b = Bag(n); R = random.Random(24); N = 7
    for r in range(3):
        for i in range(N):
            if r == 2 and i in (3, 4, 5): continue
            a = 2 * math.pi * (i + .5 * (r % 2)) / N; u = pol(1, a)
            if r < 2: brick(b, pol(.66, a, .17 + r * .32), pol(1, a + math.pi / 2), Z, u, .74, .31, .30, tide(WALLC, R, .55, fade=.3), jit=.07)
            else: cube(b, pol(.78, a, .80), (.70, .36, .32), tide(WALLC, R, .55, fade=.3), rot=(0, 0, a + math.pi / 2 + R.uniform(-.06, .06)), jit=.06, bottom=False)
    S = 7; b.loft([[pol(r, 2 * math.pi * j / S, z) for j in range(S)] for r, z in ((.70, .64), (.62, .46))], [('#3F4A40', .4), ('#1E3436', .6)], None, Vector((0, 0, .45)), cb=('#173034', .7))
    plank(b, (-.80, .05, .9), (-.92, .08, 2.1), .17, .16, seaworn(R), up=(0, -1, 0), segs=2); plank(b, (.80, .05, .9), (.86, .02, 1.55), .15, .14, seaworn(R), up=(0, -1, 0), segs=1); plank(b, (-1.0, .1, 2.06), (.3, .0, 1.55), .12, .12, '#8C7864', up=Z, segs=1)
    rope(b, [(-.45, .03, 1.84), (-.42, .0, 1.2), (-.35, .0, .5)], .035, seg=3, per=1); drapes(b, [(-.8, -.05, 1.95), (-.4, -.92, 1.0)], R, (.45, .8), .07)
    return A(n, [b.obj()], ao=.05)


@asset('caveMouth')
def cave(n):
    R = random.Random(31); N = 19; V = []; prof = [(.55, 1.55), (.78, .75), (.98, .10), (1.08, -.42), (1.34, -.58), (1.62, -.30), (1.86, .35), (1.95, 1.0)]; J = [1 + R.uniform(-.09, .09) for _ in range(N)]; F = [R.uniform(-.2, .2) for _ in range(N)]
    for k, (r, y) in enumerate(prof):
        ring_ = []
        for j in range(N):
            a = math.pi * j / (N - 1); t = sm(.9, 1.4, r); g = 1 + (J[j] - 1) * (1 + t) + .12 * t * math.sin(5 * a + 1.2) + .05 * math.sin(k * 2.1 + j); flare = 1 + .16 * t * abs(math.cos(a)) ** 3; x = 1.33 * r * g * math.cos(a) * flare; z = 1.80 * r * g * math.sin(a) ** .85 - .02; ring_.append(Vector((x, y + (F[j] + .10 * math.sin(4 * a + k)) * t, max(-.02, min(3.5, z)))))
        V.append(ring_)
    def col(p, k): c = weathered('#6A676B', 3.6, 3, alt='#85766A', foot_to=.2, green='#5F7440', cap_at=.95)(p, Vector((0, -.6, .8)) if k > 4 else Vector((0, -1, 0))); return ((L('#0C0B0C'), .0), (L('#141216'), .0), (mix(c[0], '#1A1618', .72), .3), c, c, c, c, c)[k]
    b = Bag(n); b.loft([v[::-1] for v in V], [[col(p, k) for p in v][::-1] for k, v in enumerate(V)], closed=False); b.loft([V[0][::-1]], [(L('#080708'), 0)], Vector((0, 1.7, .4)), None, ca=('#080708', 0), closed=False); b.loft([[Vector((x * w, y, .012)) for x in (-1, -.3, .3, 1)] for y, w in ((-.62, 1.45), (-.1, 1.3), (.75, 1.05), (1.6, .75))], [('#8A6A48', .4), ('#4A382A', .4), ('#120E0C', .1), ('#080708', 0)], closed=False)
    parts = [b.obj()]
    for i, (x, y, sz, ro) in enumerate(((-2.0, -.75, (1.7, 1.2, 1.0), .3), (2.05, -.7, (1.4, 1.2, 1.35), -.4), (-1.35, -1.2, (.9, .8, .5), .8), (1.45, -1.3, (.7, .6, .34), .2), (.45, -.42, (1.9, .9, .62), .1))):
        o = rock(f'cv{i}', sz, 70 + i, 95, weathered('#726E70', sz[2], i, foot_to=.4, green='#5F7440'), k=12, strata=.10, sf=5, planes=8, flat=.7); put(o, (x, y, 0 if i < 4 else 2.86), (0, 0, ro)); parts.append(o)
    b = Bag(n + 'b'); k = Skin(parts); drapes(b, [(x, -.80, 2.55 - .35 * abs(x) ** 1.4) for x in (-1.1, -.7, -.3, .15, .6, 1.0)], R, (.5, 1.2), .085)
    for x, z, c in ((-1.72, 1.25, '#D98A3C'), (1.68, 1.55, '#D77F98'), (-1.35, 2.1, '#D77F98'), (1.9, .95, '#D98A3C')): h = k.cast((x, -4, z), Y); h and b.pad(k, h[0], h[1], .26, (c, .3), h=.06, seg=8)
    for i in range(7): x = R.choice((-1, 1)) * R.uniform(1.45, 2.1); h = k.cast((x, -4, R.uniform(.7, 1.9)), Y); h and b.barnacle(h[0], h[1], R.uniform(.07, .12), seg=5)
    return A(n, parts + [b.obj()], ao=.08)


@asset('bubble')
def bubble(n):
    b = Bag(n, glass('#EAF7F4')); b.loft([[pol(.1 * r, 2 * math.pi * j / 7, .1 + .1 * z) for j in range(6)] for r, z in ((.72, -.7), (1, 0), (.72, .7))], [('#DDF2EE', .9), ('#DDF2EE', .9), ('#FFFFFF', .9)], Vector((0, 0, 0)), Vector((0, 0, .2))); return A(n, [b.obj()])
@asset('silt')
def silt(n):
    b = Bag(n); R = random.Random(5)
    for i, (x, y, r) in enumerate(((0, 0, .17), (.15, .05, .12), (-.14, .06, .13), (.03, -.14, .11), (-.04, .15, .10))): b.dome((x, y, .06), (x * 2, y * 2, 1), r, r * 1.15, (('#E2C79E', '#D6B888', '#EAD3AE')[i % 3], 0), seg=6 if i == 0 else 5, sink=.05, mid=(.92, .6))
    return A(n, [b.obj()])



# ---------------------------------------------------------------- tools, seen close. Working end toward -Y, handle toward +Y
STEEL, RUST, IRON, CANE = '#7F949C', '#A4603A', '#4E4742', '#B98A4E'
def turned(b, prof, cols, S=13, p=(0, 0, 0), a=None, z=None, sq=1.0):
    """lathe around z: [(radius, height)] from the bottom up"""
    p = Vector(p); b.loft([[p + Vector((r * math.cos(2 * math.pi * j / S), r * math.sin(2 * math.pi * j / S) * sq, h)) for j in range(S)] for r, h in prof], cols, None if a is None else p + Vector((0, 0, a)), None if z is None else p + Vector((0, 0, z)))
def grain(c1, c2, f=14, g=.2): return lambda t: (mix(c1, c2, .5 + .5 * math.sin(t * f)), g)


@asset('net')
def net(n):
    b = Bag(n); c = Bag(n + 'c'); C = Vector((0, -.55, .82)); E = lambda a, k=1.0, z=0: C + Vector((.92 * k * math.sin(a), -.78 * k * math.cos(a), z + .10 * math.cos(a) * k))
    P = [E(-2.85 + 5.7 * i / 13) for i in range(14)]; b.tube([Vector((-.05, .42, .74))] + P + [Vector((.05, .42, .74))], .055, grain('#8E6A42', '#B58A56', 22), seg=5, per=1)
    b.tube([(0, .22, .74), (.015, 1.0, .77), (-.01, 1.8, .83), (0, 2.35, .88)], [.075, .085, .08, .095], grain('#A87C4C', '#8A6238', 17), seg=6, per=1); rope(b, [Vector((.10 * math.sin(i * 1.57), .30 + .035 * i, .745 + .10 * math.cos(i * 1.57))) for i in range(9)], .035, '#E6D3A8', seg=3, per=1)
    b.tube([(0, 1.9, .84), (0, 2.38, .885)], [.105, .11], ('#3E7E78', .35), seg=7, per=1)
    K_ = 8; D = ((.0, 1), (-.32, .92), (-.66, .60), (-.82, .08))
    for i in range(K_):
        for s in (-1, 1): c.tube([E(2 * math.pi * (i + s * .5 * k) / K_, r, z) for k, (z, r) in enumerate(D)], .021, (('#EADFC2', '#CDBE9A')[s > 0], .15), seg=3, per=1, caps=(0, 0))
    c.tube([E(2 * math.pi * i / 14, 1.0, -.02) for i in range(15)], .04, ('#C65D3C', .15), seg=4, per=1); return A(n, {'body': (None, [b.obj()]), 'bag': (tuple(C * U), [c.obj()])})


@asset('spade')
def spade(n):
    b = Bag(n); W = [(-1.62, .03, .10), (-1.50, .30, .13), (-1.2, .40, .15), (-.75, .43, .17), (-.42, .42, .21), (-.36, .34, .23)]; rings = []; cols = []
    for i, (y, w, z) in enumerate(W):
        top = [Vector((w * t, y + .06 * abs(t) ** 2 * (i < 3), z + .12 * t * t * (w / .43))) for t in (-1, -.5, 0, .5, 1)]; bot = [p - Vector((0, 0, .05)) for p in (top[4], top[2], top[0])]; rings.append(top + bot); k = mix(STEEL, RUST, (.0, .1, .25, .55, .8, .9)[i]); e = mix('#C9D6D8', RUST, .15 * i); cols.append([(e, .6), (k, .5), (mix(k, '#5E6E74', .3), .5), (k, .5), (e, .6), (mix(k, '#2A2A2C', .4), .4), (mix(k, '#2A2A2C', .5), .4), (mix(k, '#2A2A2C', .4), .4)])
    b.loft(rings, cols, Vector((0, -1.66, .08)), Vector((0, -.34, .22)))
    b.tube([(0, -.75, .20), (0, -.40, .27), (0, .05, .34)], [.05, .10, .09], (mix(STEEL, IRON, .5), .45), seg=7, per=2); b.tube([(0, -.02, .335), (.01, .7, .44), (0, 1.35, .53)], [.075, .085, .08], grain('#B07F4A', '#8E6236', 15), seg=7, per=2)
    for s in (-1, 1): b.tube([(0, 1.30, .52), (s * .16, 1.44, .55), (s * .24, 1.66, .58)], [.07, .06, .06], grain('#A67646', '#8E6236'), seg=6, per=2)
    b.tube([(-.29, 1.68, .58), (0, 1.70, .585), (.29, 1.68, .58)], [.075, .085, .075], ('#C65D3C', .35), seg=7, per=2); [b.dome((s * .3, -.44, .30), Z, .035, .02, (IRON, .5), seg=5) for s in (-1, 1)]; return A(n, [b.obj()])


@asset('bucket')
def bucket(n):
    b = Bag(n); EN, IN, CR = '#6E95A6', '#DCE4DC', '#F0E6D0'
    turned(b, [(.44, .02), (.47, .0), (.49, .10), (.565, .55), (.60, .80), (.605, .90), (.645, .96), (.69, 1.06), (.70, 1.11), (.66, 1.12), (.61, 1.02), (.50, .30), (.45, .12)], [(EN, .5), (mix(EN, '#24384A', .3), .55), (EN, .6), (EN, .6), (EN, .6), (CR, .6), (CR, .6), (EN, .6), (mix(EN, '#24384A', .35), .6), (mix(EN, '#24384A', .3), .6), (IN, .5), (mix(IN, EN, .3), .5), (mix(IN, EN, .5), .5)], S=16, a=.03, z=.10); b.R.seed(3)
    for i, v in enumerate(b.V): k = 1 + .025 * math.sin(3 * math.atan2(v.y, v.x) + v.z * 2); b.V[i] = Vector((v.x * k, v.y * k, v.z))
    for s in (-1, 1): b.dome((s * .69, 0, .96), X * s, .085, .06, (IRON, .5), seg=6)
    b.tube([Vector((.74 * math.cos(a), -.10 * math.sin(a), .97 + .66 * math.sin(a))) for a in [math.pi * i / 10 for i in range(11)]], .028, (IRON, .5), seg=5, per=1); b.tube([(-.17, -.10, 1.61), (0, -.10, 1.64), (.17, -.10, 1.61)], [.055, .07, .055], grain('#B07F4A', '#8E6236'), seg=7, per=1, tip=.4)
    for a, z in ((-1.2, .3), (-1.9, .72), (-.7, .75)): b.dome(pol(.49 + .13 * z, a, z), pol(1, a), .06, .012, ('#8A5A40', .3), seg=5, sink=.02)      # chips in the enamel
    return A(n, [b.obj()])


@asset('lantern')
def lantern(n):
    b = Bag(n); BR, DK = '#B28C40', '#5B4A3A'
    turned(b, [(.40, .0), (.44, .05), (.42, .14), (.30, .20), (.31, .30), (.34, .33)], [(DK, .4), (BR, .55), (BR, .55), (DK, .4), (BR, .55), (DK, .4)], a=.0, z=.33)
    turned(b, [(.35, 1.08), (.40, 1.10), (.38, 1.18), (.20, 1.32), (.22, 1.38), (.13, 1.46)], [(DK, .4), (BR, .55), (BR, .55), (DK, .4), (BR, .55), (BR, .5)], a=1.07, z=1.50)
    for i in range(5): a = i * 2 * math.pi / 5 + .3; b.tube([pol(.36, a, .24), pol(.41, a, .70), pol(.38, a, 1.12)], .028, (DK, .45), seg=4, per=1)
    b.tube([Vector((.15 * math.sin(a), .0, 1.62 - .15 * math.cos(a))) for a in [2 * math.pi * i / 8 for i in range(9)]], .032, (BR, .55), seg=4, per=1); b.tube([(-.42, 0, .70), (-.52, 0, .70)], [.05, .06], (BR, .55), seg=6, per=1)
    turned(b, [(.10, .33), (.11, .42), (.05, .46)], [(BR, .5), (DK, .4), (DK, .4)], S=8, z=.47)
    g = Bag(n + 'g', glow('#FFB95C', 2.2)); turned(g, [(.05, .44), (.14, .54), (.12, .68), (.05, .86)], [('#FFF0B4', 0), ('#FFE08A', 0), ('#FFC45C', 0), ('#FF9A3C', 0)], S=8, a=.42, z=.97); g.V = [v + Vector((.03 * math.sin(v.z * 9), 0, 0)) for v in g.V]
    h = Bag(n + 'h', glass('#F4E9D0')); turned(h, [(.24, .32), (.32, .50), (.33, .80), (.27, 1.08)], [('#F4E9D0', .9)] * 4, S=10); return A(n, [b.obj(), g.obj(), h.obj()])


@asset('rod')
def rod(n):
    b = Bag(n); R = random.Random(3); y = lambda t: -2.0 + 3.6 * t; z = lambda t: .30 + .25 * (1 - t) ** 2 * 1.2
    b.tube([(0, y(t), z(t)) for t in (0, .2, .42, .66, .8)], [.022, .034, .046, .056, .062], grain('#C2924E', '#8E5F30', 34), seg=6, per=2)
    b.tube([(0, y(.72), z(.72)), (0, y(.76), z(.76)), (0, y(.86), z(.86)), (0, y(.96), z(.96)), (0, y(1.0), z(1))], [.06, .095, .085, .10, .085], lambda t: (mix('#D8B280', '#B98A58', .5 + .5 * math.sin(t * 40)), .1), seg=8, per=2)
    for t in (.12, .32, .54): b.tube([Vector((.0, y(t), z(t) - .075)) + Vector((.055 * math.sin(a), 0, .055 * math.cos(a))) for a in (0, 1.26, 2.51, 3.77, 5.03, 6.28)], .015, ('#D9A441', .6), seg=3, per=1); b.tube([(0, y(t) - .05, z(t)), (0, y(t) + .05, z(t))], .062, ('#A5402F', .5), seg=6, per=1, tip=.2)
    c = Vector((0, y(.70), z(.70) - .22)); u, v = Y, Z; b.loft([[c + X * x + (u * math.cos(2 * math.pi * j / 12) + v * math.sin(2 * math.pi * j / 12)) * r for j in range(12)] for x, r in ((-.12, .15), (-.11, .19), (-.06, .13), (.06, .13), (.11, .19), (.12, .15))], [('#B8863A', .6), ('#E3B34A', .6), ('#EADFC2', .2), ('#EADFC2', .2), ('#E3B34A', .6), ('#B8863A', .6)], c - X * .12, c + X * .12)
    b.tube([c + X * .12, c + X * .17, c + X * .18 + Vector((0, .10, .08))], .024, ('#8A6428', .5), seg=5, per=1); b.dome(c + X * .16 + Vector((0, .11, .09)), X, .05, .09, ('#C65D3C', .5), seg=6); b.tube([c + Z * .13, c + Z * .20], .05, ('#8A6428', .5), seg=5, per=1)
    b.tube([c + Vector((0, -.12, .06)), (0, y(.54), z(.54) - .115), (0, y(.32), z(.32) - .115), (0, y(.12), z(.12) - .11), (0, y(0) - .01, z(0) - .01)], .011, ('#F2EAD6', .2), seg=3, per=1); return A(n, [b.obj()])


@asset('float')
def float_(n):
    b = Bag(n); turned(b, [(.03, .10), (.12, .16), (.205, .30), (.215, .37), (.212, .39), (.17, .52), (.07, .62)], [('#F4EBDA', .6), ('#F4EBDA', .6), ('#F4EBDA', .6), ('#F4EBDA', .6), ('#D2452E', .65), ('#D2452E', .65), ('#B93A26', .6)], S=14, a=.08, z=.64)
    b.tube([(0, 0, .0), (0, 0, .12)], [.022, .03], ('#3A332E', .5), seg=6, per=1); b.tube([(0, 0, .60), (.0, 0, .84)], [.035, .026], ('#E3B34A', .5), seg=6, per=1); b.tube([(0, 0, .84), (0, 0, .92)], [.04, .034], ('#F4EBDA', .5), seg=6, per=1)
    b.tube([Vector((.05 * math.sin(a), 0, .02 - .05 * math.cos(a) + .03)) for a in (0, 1.26, 2.51, 3.77, 5.03, 6.28)], .014, ('#C08A3E', .6), seg=4, per=1); return A(n, [b.obj()])


@asset('hook')
def hook(n):
    """a big blunt brass hook dressed as a fly: red wool, teal feather"""
    b = Bag(n); P = [(0, .34, .10), (0, .10, .085), (0, -.14, .08), (.03, -.31, .10), (.13, -.40, .14), (.25, -.35, .17), (.29, -.22, .18), (.28, -.12, .18)]; b.tube(P, [.028, .030, .032, .034, .034, .032, .028, .012], (('#C79A45'), .7), seg=6, per=2, tip=1.6); b.tube([P[6], (.21, -.17, .175)], [.024, .010], ('#C79A45', .7), seg=5, per=1, tip=1.2)
    b.tube([Vector((.055 * math.sin(a), .39 - .055 * math.cos(a), .10)) for a in [6.283 * i / 8 for i in range(9)]], .018, ('#C79A45', .7), seg=5, per=1)
    for i in range(6): b.tube([(-.05, .22 - i * .055, .10 + .012 * (i % 2)), (.05, .20 - i * .055, .10)], [.058, .058], (('#C6452F', '#DE6A48')[i % 2], .1), seg=6, per=1)
    for s, c in ((-1, '#3E7E78'), (0, '#F1E3C6'), (1, '#5FA79A')): strap(b, [(.0, .20, .15), (s * .06, .02, .23), (s * .13, -.20, .22)], [.03, .065, .04], (c, .2), per=2)
    b.dome((0, .235, .10), Y, .05, .05, ('#2F2924', .7), seg=6); return A(n, [b.obj()])


@asset('handL', 'handR')
def hands(n):
    """palm down, fingers toward -Y, cuff toward +Y"""
    s = 1 if n == 'handR' else -1; S = 14; b = Bag(n); CR, TE = '#EBDCC0', '#3E7E78'
    pr = [(.60, .250, .235, .30, TE), (.50, .285, .265, .30, TE), (.34, .30, .275, .30, TE), (.29, .285, .26, .30, mix(TE, '#1E3A3A', .3)), (.29, .20, .175, .30, mix(CR, '#A08E70', .5)), (.25, .225, .20, .30, CR), (.205, .205, .18, .305, mix(CR, '#C9B48E', .5)), (.16, .23, .20, .31, CR), (.11, .215, .185, .315, mix(CR, '#C9B48E', .5)), (.03, .265, .195, .325, CR), (-.10, .295, .195, .325, CR), (-.23, .295, .185, .305, CR), (-.36, .275, .165, .265, CR), (-.46, .245, .142, .22, CR), (-.53, .195, .115, .18, CR), (-.575, .115, .07, .15, mix(CR, '#C9B48E', .25))]
    rings = [[Vector((w * (1 + .02 * math.sin(i * 2.3)) * math.copysign(abs(math.cos(a)) ** .85, math.cos(a)) + s * .02 * sm(.1, -.4, y), y, z + h * math.sin(a) * (1 + (.055 * math.cos(a * 6) * sm(-.15, -.4, y) if math.sin(a) > 0 else -.10))) ) for a in [2 * math.pi * j / S for j in range(S)]] for i, (y, w, h, z, c) in enumerate(pr)]
    b.loft(rings, [(c, .1) for *_, c in pr], Vector((0, .61, .30)), Vector((s * .02, -.59, .135)), ca=('#2A5450', .1))
    b.dome((s * .19, .42, .53), Vector((s * .4, 0, 1)), .045, .035, ('#E3B34A', .6), seg=7)
    for i in range(-2, 3): b.dome((i * .085, -.02 + .035 * (abs(i) % 2), .515 - .012 * i * i), (i * .15, 0, 1), .036, .016, ('#C65D3C', .1), seg=4, spin=0)
    t = Bag(n + 't'); base = Vector((s * .17, .06, .29)); t.tube([base, (s * .29, -.03, .27), (s * .365, -.15, .235), (s * .355, -.29, .195)], [.12, .13, .118, .09], (CR, .1), seg=9, per=2, tip=.8)
    lo_ = min(v.z for v in b.V + t.V); b.V = [v - Z * lo_ for v in b.V]; t.V = [v - Z * lo_ for v in t.V]
    if s < 0: b.F = b.F      # the ring runs the same way round on both hands
    return A(n, {'body': (None, [b.obj()]), 'thumb': (tuple((base - Z * lo_) * U), [t.obj()])})


if __name__ == '__main__': build('shore', 'xshore')
