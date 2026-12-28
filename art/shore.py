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
    if len(skip) < len(objs): _kit_ao([o for o in objs if o not in skip], dist)
    for o in skip: o.hide_render = False
    for o in objs:       # seventy-two steps per channel: the eye cannot tell, and the pack is a tenth smaller
        a = o.data.color_attributes.get('Col')
        if a: c = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4); c[:, :3] = (np.round(np.sqrt(np.clip(c[:, :3], 0, 1)) * 72) / 72) ** 2; c[:, 3] = np.round(c[:, 3] * 24) / 24; a.data.foreach_set('color', c.ravel())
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


# ================================================================ soft clay: rocks and big forms
# A Clay is a distance field: lumps pressed together so the joins round over, then thumbed, scored and stippled.
# It is turned into a dense skin, thinned to an exact budget, and keeps the shading of the dense skin.
_PT = np.random.RandomState(7).permutation(256); _PT = np.concatenate([_PT, _PT, _PT]); _GR = np.random.RandomState(3).normal(size=(16, 3)); _GR = (_GR / np.linalg.norm(_GR, axis=1)[:, None]).astype(np.float32)
def pn(P, f=1.0, s=0.0):
    """noise for many points at once, about -1 to 1"""
    q = np.asarray(P, np.float32) * f + np.array([7.31, 3.17, 5.73], np.float32) * s; i = np.floor(q); t = (q - i).astype(np.float32); i = i.astype(np.int64) & 255; u = t * t * t * (t * (t * 6 - 15) + 10); out = np.zeros(len(q), np.float32)
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                g = _GR[_PT[_PT[_PT[i[:, 0] + a] + i[:, 1] + b] + i[:, 2] + c] & 15]; w = (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if c else 1 - u[:, 2]); out += w * (g[:, 0] * (t[:, 0] - a) + g[:, 1] * (t[:, 1] - b) + g[:, 2] * (t[:, 2] - c))
    return out * 1.7
def ns(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def cmix(A_, c, t): return A_ + (np.array(L(c), np.float32) - A_) * np.clip(t, 0, 1)[:, None]


class Clay:
    def __init__(s, name, seed=0, warp=.07, wf=1.0, k=.14):
        s.n, s.k, s.warp, s.wf, s.ops = name, k, warp, wf, []; s.R = random.Random(f'{name}{seed}'); s.ph = [s.R.uniform(0, 6.28) for _ in range(6)]; s.off = s.R.uniform(0, 40)
    def _op(s, fn, lo, hi, k, col, gloss=.1, sub=False): s.ops.append((fn, np.array(lo, float), np.array(hi, float), s.k if k is None else k, None if col is None else np.array(L(col), np.float32), gloss, sub)); return s
    def _box(s, c, ext, rot): M = np.array(Euler(rot if not isinstance(rot, (int, float)) else (0, 0, rot)).to_matrix(), np.float32); c = np.array(c, np.float32); e = np.abs(M) @ np.array(ext, float); return M, c, c - e, c + e
    def ball(s, c, r, col=None, rot=0, k=None, gloss=.1, sub=False):
        r = np.array((r,) * 3 if isinstance(r, (int, float)) else r, np.float32); M, c, lo, hi = s._box(c, r, rot)
        def f(P): q = (P - c) @ M / r; a = np.sqrt((q * q).sum(1)) + 1e-6; b = np.sqrt(((q / r) ** 2).sum(1)) + 1e-6; return a * (a - 1) / b
        return s._op(f, lo, hi, k, col, gloss, sub)
    def slab(s, c, size, col=None, rot=0, rnd=.42, tx=0.0, k=None, gloss=.1, sub=False):
        """a pressed block. rnd: how round the corners are, as a share of the smallest side; tx pinches the top"""
        h = np.array(size, np.float32) / 2; r = float(min(size)) * rnd; M, c, lo, hi = s._box(c, h, rot); hr = float(min(h[0], h[1])) * .55
        def f(P):
            q = (P - c) @ M
            if tx: g = 1 + tx * (q[:, 2] / h[2]) * .5; q = np.stack([q[:, 0] * g, q[:, 1] * g, q[:, 2]], 1)
            a = np.abs(q[:, :2]) - h[:2] + hr; d2 = np.sqrt((np.maximum(a, 0) ** 2).sum(1)) + np.minimum(a.max(1), 0) - hr      # round plan
            b = np.stack([d2 + r, np.abs(q[:, 2]) - h[2] + r], 1); return np.sqrt((np.maximum(b, 0) ** 2).sum(1)) + np.minimum(b.max(1), 0) - r
        return s._op(f, lo, hi, k, col, gloss, sub)
    def log(s, pts, r, col=None, k=None, gloss=.1, sub=False, flat=None):
        """a rolled sausage through points; r one number or one per point"""
        Q = np.array([tuple(p) for p in pts], np.float32); r = np.array([r] * len(Q) if isinstance(r, (int, float)) else r, np.float32); m = float(r.max())
        def f(P):
            d = np.full(len(P), 9.0, np.float32)
            for a, b, ra, rb in zip(Q, Q[1:], r, r[1:]): v = b - a; w = P - a; t = np.clip(w @ v / max(1e-9, float(v @ v)), 0, 1); e = w - t[:, None] * v; d = np.minimum(d, np.sqrt((e * e).sum(1)) - (ra + (rb - ra) * t))
            return d
        return s._op(f, Q.min(0) - m, Q.max(0) + m, k, col, gloss, sub)
    def ring(s, c, R_, r, col=None, rot=0, k=None, gloss=.1, sq=1.0):
        M, c, lo, hi = s._box(c, (R_ + r, (R_ + r) * sq, r), rot)
        def f(P): q = (P - c) @ M; q[:, 1] /= sq; a = np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2) - R_; return np.sqrt(a * a + q[:, 2] ** 2) - r
        return s._op(f, lo, hi, k, col, gloss)
    def plane(s, fn, lo, hi, k=None, col=None, sub=True): return s._op(fn, lo, hi, k, col, .1, sub)
    # ---- field
    def _w(s, P):
        if not s.warp: return P
        a, f, h = s.warp, s.wf, s.ph; x, y, z = P[:, 0], P[:, 1], P[:, 2]
        return np.stack([x + a * (np.sin(1.7 * f * y + h[0]) + .6 * np.sin(2.9 * f * z + h[1])), y + a * (np.sin(1.5 * f * x + h[2]) + .6 * np.sin(2.6 * f * z + h[3])), z + a * .7 * (np.sin(1.9 * f * x + h[4]) + .7 * np.sin(2.3 * f * y + h[5]))], 1).astype(np.float32)
    @staticmethod
    def _join(d, e, k, sub):
        if sub: e = -e; h = np.maximum(k - np.abs(d - e), 0) / max(k, 1e-6); return np.maximum(d, e) + h * h * k * .25
        h = np.maximum(k - np.abs(d - e), 0) / max(k, 1e-6); return np.minimum(d, e) - h * h * k * .25
    def field(s, P):
        P = np.asarray(P, np.float32); W = s._w(P); d = np.full(len(P), 9.0, np.float32)
        for fn, lo, hi, k, col, g, sub in s.ops: d = s._join(d, fn(W), k, sub)
        return d
    def grad(s, P, e=.03): P = np.asarray(P, np.float32); G = np.stack([s.field(P + np.eye(3, dtype=np.float32)[i] * e) - s.field(P - np.eye(3, dtype=np.float32)[i] * e) for i in range(3)], 1); return G / (np.linalg.norm(G, axis=1)[:, None] + 1e-9)
    def land(s, P, it=12):
        """slide points onto the skin"""
        P = np.array([tuple(p) for p in P], np.float32)
        for _ in range(it): P = P - s.grad(P) * np.clip(s.field(P), -.3, .3)[:, None] * .9
        return P, s.grad(P)
    # ---- hands
    def thumb(s, p, r, depth, k=None):
        """press a thumb in near p"""
        q, n = s.land([p]); c = q[0] + n[0] * (r - depth); W = s._w(np.array([c]))[0]; return s.ball(W, (r, r, r), None, k=r * .5 if k is None else k, sub=True)
    def score(s, a, b, r=.05, depth=.03, n=9, bow=.0):
        """draw a tool across the skin from a to b"""
        a, b = Vector(a), Vector(b); m = [a.lerp(b, i / n) + Vector((0, 0, bow * math.sin(math.pi * i / n))) for i in range(n + 1)]; q, nn = s.land(m); c = s._w((q + nn * (r - depth)).astype(np.float32)); return s.log(c, r, None, k=r * .7, sub=True)
    # ---- skin
    def grid(s, cell, lump=.03, lf=2.2, fine=.012, ff=7.0, lo=None, hi=None):
        import openvdb
        A0 = np.min([o[1] for o in s.ops if not o[6]], 0) - .12 - s.warp * 2; A1 = np.max([o[2] for o in s.ops if not o[6]], 0) + .12 + s.warp * 2
        if lo is not None: A0 = np.maximum(A0, lo)
        if hi is not None: A1 = np.minimum(A1, hi)
        n = np.ceil((A1 - A0) / cell).astype(int) + 1; ax = [(A0[i] + np.arange(n[i]) * cell).astype(np.float32) for i in range(3)]; D = np.full(n, 1.0, np.float32)
        for fn, l, h, k, col, g, sub in s.ops:
            m = k + s.warp * 2 + cell * 3; i0 = np.maximum(0, np.floor((l - m - A0) / cell).astype(int)); i1 = np.minimum(n, np.ceil((h + m - A0) / cell).astype(int) + 1)
            if (i1 <= i0).any(): continue
            sl = tuple(slice(a, b) for a, b in zip(i0, i1)); G = np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing='ij'); P = np.stack([q.ravel() for q in G], 1); D[sl] = s._join(D[sl].ravel(), fn(s._w(P)), k, sub).reshape(D[sl].shape)
        near_ = np.nonzero(np.abs(D) < lump * 2 + fine * 2 + cell * 2.5); P = np.stack([ax[i][near_[i]] for i in range(3)], 1); D[near_] += (lump * pn(P, lf, s.off) + (fine * pn(P, ff, s.off + 3) if fine else 0)).astype(np.float32)
        g = openvdb.FloatGrid(1.0); g.copyFromArray(D); p, t, q = g.convertToPolygons(isovalue=0.0, adaptivity=0.0); return p * cell + A0, q
    def tint(s, P, soft=.10):
        """colour of the clay at points: every lump keeps its own, blended where they meet"""
        W = s._w(np.asarray(P, np.float32)); w = []; C = []; G = []
        for fn, lo, hi, k, col, g, sub in s.ops:
            if col is None: continue
            w.append(-fn(W) / soft); C.append(col); G.append(g)
        w = np.stack(w, 1); w = np.exp(w - w.max(1)[:, None]); w /= w.sum(1)[:, None]; return w @ np.array(C, np.float32), w @ np.array(G, np.float32)
    def curve(s, P, N, e=.09):
        """above 0 on ridges, below 0 in creases"""
        P = np.asarray(P, np.float32); a = np.cross(N, np.array([.3, .2, .93], np.float32)); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-6; b = np.cross(N, a); return sum(s.field(P + v * e) for v in (a, -a, b, -b)) / (4 * e)
    def skin(s, tris, cell=.05, paint=None, floor=None, eye=None, lump=.03, lf=2.2, fine=.012, ff=7.0, soft=.10, lo=None, hi=None, hide=None):
        """the finished piece. floor: cut away what is below this height (number or fn(x, y) arrays). eye: list of camera points,
        drop what none of them can see. paint(P, N, C, G, K) -> (C, G) works on arrays: points, normals, colours, gloss, creases"""
        V, F = s.grid(cell, lump, lf, fine, ff, lo, hi); keep = np.ones(len(F), bool)
        if floor is not None: z = floor(V[:, 0], V[:, 1]) if callable(floor) else floor; keep &= ~(V[:, 2] < z)[F].all(1)
        if hide is not None: keep &= ~hide(V)[F].all(1)
        F = F[keep]; me = bpy.data.meshes.new('~' + s.n); me.from_pydata((V * U).tolist(), [], F.tolist()); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('~' + s.n, me); bpy.context.collection.objects.link(o); me.materials.append(clay('#999999')); T_ = K._tris(o)
        def thin(r):
            for q in bpy.context.selected_objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = r; bpy.ops.object.modifier_apply(modifier='d')
        if eye:
            if T_ > tris * 6: thin(tris * 6 / T_)
            m = o.data; t = BVHTree.FromPolygons([v.co / U for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); vis = np.zeros(len(m.vertices), bool)
            for p in m.polygons:
                if vis[list(p.vertices)].all(): continue
                c = p.center / U; n_ = p.normal
                for e in eye:
                    d = (Vector(e) - c).normalized()
                    if n_.dot(d) > -.12 and t.ray_cast(c + n_ * .02 + d * .03, d, 60)[0] is None: vis[list(p.vertices)] = True; break
            for _ in range(2):
                v2 = vis.copy()
                for p in m.polygons:
                    if vis[list(p.vertices)].any(): v2[list(p.vertices)] = True
                vis = v2
            bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(vis[v.index] for v in f.verts)], context='FACES'); bm.to_mesh(m); bm.free(); T_ = K._tris(o)
        if T_ > tris: thin(tris / T_)
        me = o.data; P = np.array([tuple(v.co / U) for v in me.vertices], np.float32); N = s.grad(P, max(.03, cell * .8)); jit = lump * 1.2; e = .05
        if lump: q = np.stack([pn(P + np.eye(3, dtype=np.float32)[i] * e, lf, s.off) - pn(P - np.eye(3, dtype=np.float32)[i] * e, lf, s.off) for i in range(3)], 1) / (2 * e) * lump; N = N + q; N /= np.linalg.norm(N, axis=1)[:, None]
        fn_ = np.array([tuple(v.normal) for v in me.vertices], np.float32); bad = (N * fn_).sum(1) < .35; N[bad] = fn_[bad]
        C, G = s.tint(P, soft); K_ = s.curve(P, N)
        if paint: C, G = paint(P, N, C, G, K_)
        for p in me.polygons: p.use_smooth = True
        me.normals_split_custom_set_from_vertices(N.tolist()); PAINT[o.name] = [(tuple(float(x) for x in c), float(g)) for c, g in zip(np.clip(C, 0, 1), G)]; return o


def rubbed(dark='#2B2830', pale='#F0E4CE', foot='#33363C', wet=.45, dry=.0, H=1.0, foot_to=.25, moss=None, moss_at=.0, crust=None, crust_z=(.1, .8), crust_k=.6, dark_k=.75, pale_k=.42, seed=0, z0=0.0, tops=.0):
    """how a hand would tint a clay rock: a dark wash left in the creases, ridges rubbed pale, a wet foot, moss on the shoulders"""
    def f(P, N, C, G, Kv):
        n1, n2, n3 = pn(P, .9, seed + 1), pn(P, 2.1, seed + 2), pn(P, 1.3, seed + 5); z = P[:, 2] - z0; C = C * (1 + .16 * n1 + .07 * n2)[:, None]; G = G.copy()
        if tops: C = cmix(C, pale, ns(.35, .95, N[:, 2]) * tops * (1 + .5 * n1))
        C = cmix(C, pale, ns(.10, .55, Kv) * pale_k); C = cmix(C, dark, ns(-.02, -.42, Kv) * dark_k)
        if moss: m = ns(-.05 + moss_at, .32 + moss_at, N[:, 2] * .55 + n3 * .55 - .12); C = cmix(C, moss, m * .88); G = G * (1 - .5 * m)
        if crust: t = ns(crust_z[0] - .1, crust_z[0] + .12, z + .25 * n3) * (1 - ns(crust_z[1] - .2, crust_z[1] + .15, z + .3 * n3)); C = cmix(C, crust, t * ns(-.12, .16, n1) * crust_k)
        t = 1 - ns(foot_to * .35 * H, foot_to * 1.3 * H, z + .12 * n2 * H); C = cmix(C, foot, t * .62); G = G + (wet - G) * t; return np.clip(C, 0, 1), G
    return f


# ---------------------------------------------------------------- soft small pieces
def bead(b, p, n, r, col, top=None, h=1.0, seg=8, sq=1.0, sink=.25, spin=None):
    """a rolled pellet pressed on: bladder, pebble, bud"""
    u, v, n = frame(n, b.R.uniform(0, 6) if spin is None else spin); p = Vector(p); w = [1 + b.R.uniform(-.05, .05) for _ in range(seg)]; c = cg(col); t = cg(top or col)
    R_ = lambda k, z: [p + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg) * sq) * r * k * w[j] + n * r * h * z for j in range(seg)]
    b.loft([R_(.94, -sink), R_(.99, .22), R_(.66, .76)], [(mix(c[0], '#1E1814', .3), c[1]), c, (mix(c[0], t[0], .6), t[1])], None, p + n * r * h * 1.0, cb=t)


def acorn(b, p, n, r, col='#EFE6D4', dark='#4A3B36', seg=9):
    """an acorn barnacle: a fluted cone with a soft lip and a dark mouth"""
    u, v, n = frame(n, b.R.uniform(0, 6)); p = Vector(p); h = r * b.R.uniform(.75, 1.05); q = (u * b.R.uniform(-1, 1) + v * b.R.uniform(-1, 1)) * r * .12; fl = [1 + (.07 if j % 2 else -.07) + b.R.uniform(-.03, .03) for j in range(seg)]
    R_ = lambda k, z, w=1: [p + q * z / h + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg)) * r * k * (1 + (fl[j] - 1) * w) + n * z for j in range(seg)]
    b.loft([R_(1.12, -.02), R_(.80, h * .62), R_(.60, h), R_(.40, h * .97, .5)], [(mix(col, '#9A8672', .55), .05), (col, .1), (mix(col, '#FFFFFF', .35), .15), (mix(col, dark, .45), .1)], None, p + q + n * h * .55, cb=(dark, .15))


def cluster(o, R, k, cond, r=.35, gap=.13, clumps=2):
    """barnacles and lichens grow in company: k spots in a few clumps"""
    c = pick(o, R, clumps, cond, r * 2.2); return [q for q in pick(o, R, k * 6, lambda p, n: cond(p, n) and any((p - a[0]).length < r * R.uniform(.4, 1.1) for a in c), gap)][:k] if c else []


def lichen(b, sk, p, n, r, col, R, h=.035, seg=14, lobes=3):
    """a pellet pressed flat with a thumb: rolled lobed edge, dimpled middle"""
    u, v, n = frame(n, R.uniform(0, 6)); p = Vector(p); ph = R.uniform(0, 6); c = cg(col); w = [1 + .09 * math.sin(lobes * 2 * math.pi * j / seg + ph) + .11 * math.sin(2 * 2 * math.pi * j / seg + ph * 2) for j in range(seg)]
    def on(k, z, j):
        q = p + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg)) * r * k * w[j]; t = sk.cast(q + n * r * .7, -n, r * 1.5)
        if not t or t[1].dot(n) < .3: t = sk.near(p + (q - p) * .7)
        return t[0] + (t[1] * .5 + n * .5).normalized() * z
    q = sk.cast(p + n * r * .7, -n, r * 1.5) or sk.near(p); dk = mix(c[0], '#2A1E1E', .35)
    b.loft([[on(1.05, .0, j) for j in range(seg)], [on(.97, h * .8, j) for j in range(seg)], [on(.76, h * 1.15, j) for j in range(seg)], [on(.38, h * .75, j) for j in range(seg)]], [(dk, c[1]), c, (mix(c[0], '#FFF2D8', .22), c[1]), (mix(c[0], dk, .18), c[1])], None, q[0] + n * h * .7, cb=(mix(c[0], dk, .25), c[1]))


def frond(b, pts, w, col, th=.30, per=3, up=(0, 0, 1), ruff=0.0, rf=1.0, tip=.8, lite=False, rib=.35, start=.55, close=False, twist=0.0, edge=.28):
    """a strap of weed cut from rolled clay: thick, with a rolled edge on both sides and a groove down the middle.
    w: half width, one number or one per point. The end is rounded off."""
    pts = [Vector(p) for p in pts]; n = len(pts); W = [w] * n if isinstance(w, (int, float)) else list(w); P, Q = [], []
    for i in range(n - 1):
        q = [pts[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]; ww = [W[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]
        for j in range(per): P.append(K._cr(*q, j / per)); Q.append(max(.006, K._cr(*ww, j / per)))
    P.append(pts[-1]); Q.append(W[-1]); m = len(P); T = (P[1] - P[0]).normalized(); up = Vector(up)
    if abs(T.dot(up)) > .95: up = Vector((0, -1, .1))
    A_ = (up - T * up.dot(T)).normalized(); rings, cols = [], []; ph = b.R.uniform(0, 6.28)
    sec = ((-1.0, .12), (-.80, 1.0), (0, .50), (.80, 1.0), (1.0, .12)) if lite else ((-.90, .0), (-1.03, .55), (-.74, 1.05), (0, .52), (.74, 1.05), (1.03, .55), (.90, .0))
    for i, p in enumerate(P):
        T2 = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); A_ = (T.rotation_difference(T2) @ A_).normalized(); T = T2
        if twist: A_ = Quaternion(T, twist / m) @ A_
        B_ = T.cross(A_); wi = Q[i] * (start + (1 - start) * min(1, i / max(1, .22 * m))); t = th * Q[i]; s1, s2 = ruff * math.sin(i * rf + ph), ruff * math.sin(i * rf + ph + 2.1); c = cg(col, i, m); r = []; cc = []
        for x, y in sec: r.append(p + B_ * x * wi + A_ * (y * t + (abs(x) ** 2) * (s1 if x < 0 else s2))); cc.append((mix(c[0], '#1C160E', .45) if y < .05 else mix(c[0], '#1C160E', rib) if x == 0 else mix(c[0], '#F2D98A', edge * (.6 if abs(x) > .9 else 1)), c[1]))
        rings.append(r); cols.append(cc)
    c = cg(col, m - 1, m); e = P[-1] + T * Q[-1] * tip; r = [e * .62 + P[-1] * .38 + B_ * x * Q[-1] * .66 + A_ * y * th * Q[-1] * .9 for x, y in sec]; rings.append(r); cols.append([(mix(c[0], '#F2D98A', edge * .7), c[1])] * len(sec))
    b.loft(rings, cols, None, e + A_ * th * Q[-1] * .3, cb=(mix(c[0], '#F2D98A', edge), c[1]), closed=close); return P


def drape(sk, x, y, a, l, lift=.03, ds=.09, curl=.45, R=random, over=1.05, z=None):
    """the way a wet strap lies: along the ground from (x, y) heading a, and straight down where the ground drops"""
    at = Vector((x, y, 0)); g = sk.down(x, y)[0].z if z is None else z; ph = R.uniform(0, 6.28); P = [Vector((x, y, g + lift))]; run = 0
    while run < l:
        aa = a + curl * math.sin(run * 2.1 + ph); st = pol(ds, aa); q = at + st; h = sk.down(q.x, q.y)[0].z
        if h < g - ds * over: at = at + st * .16; g -= ds; k = sk.down(at.x, at.y)[0].z; g = max(g, k)
        elif h > g + ds * 1.9: break
        else: at = q; g = h
        P.append(Vector((at.x, at.y, g + lift))); run += ds
    return P


def thin_path(P, k):
    n = len(P) - 1; return [P[round(n * i / (k - 1))] for i in range(k)] if n >= k else P


WEED = {  # root, middle, tip
    'olive': ('#3F3A18', '#7B7A2A', '#B9A83E'), 'bottle': ('#163A2A', '#2C6A42', '#6FA24C'), 'ox': ('#3E0F1C', '#84202F', '#C24A4C'), 'mustard': ('#6A4A16', '#B98A26', '#E8C24E'), 'brown': ('#3A2412', '#7A4E20', '#BC8A38'), 'green': ('#2A5420', '#5E9A30', '#B2DA5A')}


def fucus(b, p, a, l, kind, R, sk=None, w=.07, z=.02, rise=.12, pods=True, lite=False, g=.55, depth=2, up=None):
    """bladder wrack: a strap that forks and forks again, paired bladders at the forks, fat pale tips"""
    c0, c1, c2 = WEED[kind]; p = Vector(p); gd = (lambda q, h: sk.down(q.x, q.y)[0] + Z * h) if sk else (lambda q, h: Vector((q.x, q.y, max(0, p.z) * .0 + h)))
    f = gd(p + pol(l * .36, a + R.uniform(-.1, .1)), z + .03); m = (p + f) / 2 + Z * rise; per = 1 if lite else 2; frond(b, [p, m, f], [w * .8, w * .95, w], grad([c0, mix(c0, c1, .8)], g), per=per, tip=.4, lite=lite)
    if pods:
        for s_ in (-1, 1): bead(b, m.lerp(f, .55) + pol(w * .75, a + s_ * 1.57, w * .25), Z, w * .62, (mix(c1, c2, .55), .7), top=(mix(c2, '#FFF3B8', .25), .75), h=1.1, seg=6)
    for s_ in (-1, 1):
        a2 = a + s_ * R.uniform(.34, .56); q = gd(f + pol(l * .27, a2), z + .035 * (s_ + 1)); frond(b, [f - pol(w * .5, a2), f.lerp(q, .5) + Z * .03, q], [w * .8, w * .95, w * .95], grad([mix(c0, c1, .8), mix(c1, c2, .3)], g), per=1, tip=.4, lite=lite)
        if pods and (s_ > 0 or not lite): bead(b, q - pol(w * .3, a2), Z, w * .72, (mix(c1, c2, .6), .7), top=(mix(c2, '#FFF3B8', .3), .75), h=1.15, seg=6 if lite else 7)
        for s3 in (-1, 1): a3 = a2 + s3 * R.uniform(.28, .52); e = gd(q + pol(l * .34 * R.uniform(.8, 1.15), a3), z * .6 + .02); frond(b, [q - pol(w * .4, a3), q.lerp(e, .55) + Z * .02, e], [w * .7, w * .85, w * 1.0], grad([mix(c1, c2, .3), c2], g), per=1, tip=1.0, th=.42, lite=lite)


def feather(b, p, a, l, cols=('#F7F2E8', '#D9D2C6', '#4A4650'), n=(0, 0, 1), w=.17, rows=13, curve=.16, lift=.02):
    """a gull feather: a rolled quill, two pressed vanes with a few splits, a dark tip"""
    n = Vector(n).normalized(); d = Vector((math.cos(a), math.sin(a), 0)); d = (d - n * d.dot(n)).normalized(); s_ = n.cross(d); p = Vector(p); at = lambda t: p + d * l * t + s_ * l * curve * (t - t * t) * 2 + n * (lift + l * .10 * math.sin(math.pi * t))
    q = [at(t) for t in (-.22, 0, .3, .6, .93)]; b.tube(q, [l * .020, l * .026, l * .024, l * .018, l * .010], ('#EADBB8', .4), seg=5, per=2)
    R_, C = [], []
    for i in range(rows):
        t = .03 + .97 * i / (rows - 1); c = at(t); wl = w * l * (sm(0, .16, t) * (1 - .92 * sm(.62, 1.0, t))) + .004; k1 = 1 - .30 * (i in (4, 8)) + b.R.uniform(-.05, .05); k2 = 1 - .30 * (i in (6, 9)) + b.R.uniform(-.05, .05); col = mix(mix(cols[0], cols[1], .5 + .5 * math.sin(t * 24)), cols[2], sm(.68, .82, t))
        R_.append([c + s_ * wl * k1 * 1.1 - d * l * .05 - n * wl * .28, c + s_ * wl * .55 * k1 + n * wl * .10, c + n * .006, c - s_ * wl * .5 * k2 + n * wl * .10, c - s_ * wl * .85 * k2 - d * l * .05 - n * wl * .28]); C.append([(mix(col, '#8C8478', .25), .15), (col, .15), (mix(col, '#8C8478', .2), .15), (col, .15), (mix(col, '#8C8478', .25), .15)])
    b.loft(R_, C, closed=False)


def frill(b, p, n, r, cols, R, waves=6, seg=18, cup=.42, wave=.15, th=.05, g=.55, sq=.85):
    """sea lettuce: a sheet of clay pinched into waves along its thick rolled edge"""
    u, v, n = frame(n, R.uniform(0, 6)); p = Vector(p); ph = R.uniform(0, 6); w = [1 + .10 * math.sin(2 * 2 * math.pi * j / seg + ph) + R.uniform(-.05, .05) for j in range(seg)]
    def R_(k, z, amp): return [p + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg) * sq) * r * k * w[j] * (1 + .05 * amp * math.sin(waves * 2 * math.pi * j / seg + ph + 1.2)) + n * r * (z + wave * amp * math.sin(waves * 2 * math.pi * j / seg + ph)) for j in range(seg)]
    a, m, e = cols; dk = mix(a, '#0E1A0E', .35); b.loft([R_(.95, cup - th * 2.2, 1), R_(1.06, cup + .02, 1.1), R_(.93, cup + th, 1), R_(.60, cup * .42, .55), R_(.26, .10, .15)], [(dk, g), (mix(e, '#FFFFFF', .12), g), (e, g), (m, g), (a, g)], None, p + n * r * .06, cb=(dk, g))


def skirt(b, p, d, side, m, wide, l, kinds, R, w=.10, lean=0.0, g=.55, per=1, lite=True):
    """straps hanging from a line on a wall or post. p: middle of the line, d: out of the wall"""
    d = Vector(d).normalized(); side = Vector(side).normalized(); p = Vector(p)
    for i in range(m):
        t = (i + .5) / m - .5 + R.uniform(-.3, .3) / m; q = p + side * wide * t + Z * R.uniform(-.10, .10); L_ = l * R.uniform(.62, 1.15); c = WEED[R.choice(kinds)]; k = lean + R.uniform(-.14, .14); o = .05 + .05 * (i % 3)
        frond(b, [q - d * .07 + Z * .05, q + d * (.06 + o) - Z * L_ * .28 + side * k * .25, q + d * (.10 + o) - Z * L_ * .64 + side * k * .7, q + d * (.05 + o) - Z * L_ + side * k], [w * .85, w * 1.0, w * R.uniform(.95, 1.2), w * .85], grad([mix(c[0], c[1], .2), c[1], mix(c[1], c[2], .5), c[2]], g), per=per, up=d, lite=lite, start=.9)


def cordage(b, pts, r, cols=('#2F7F92', '#5FB0B8'), per=4, seg=6, turns=2.6, tuft=True):
    """laid rope: three strands you can count, with a frayed end"""
    pts = [Vector(q) for q in pts]; n = len(pts); P = []
    for i in range(n - 1):
        q = [pts[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]
        for j in range(per): P.append(K._cr(*q, j / per))
    P.append(pts[-1]); T = (P[1] - P[0]).normalized(); A_ = (Z - T * T.z); A_ = (A_ if A_.length > .1 else X).normalized(); rings, C, s_ = [], [], 0
    for i, p in enumerate(P):
        T2 = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); A_ = (T.rotation_difference(T2) @ A_).normalized(); T = T2; B_ = T.cross(A_); s_ += (p - P[i - 1]).length if i else 0; ph = s_ / r * turns * .32
        rings.append([p + (A_ * math.cos(a) + B_ * math.sin(a)) * r * (1 + .20 * math.cos(3 * (a - ph))) for a in [2 * math.pi * j / seg for j in range(seg)]]); C.append([(mix(cols[0], cols[1], .5 + .5 * math.cos(3 * (2 * math.pi * j / seg - ph))), .15) for j in range(seg)])
    b.loft(rings, C, P[0], P[-1])
    if tuft:
        for i in range(4): d = (T + pol(.5, i * 1.57, .1)).normalized(); b.tube([P[-1] - T * r * .4, P[-1] + d * r * 1.6, P[-1] + d * r * 3.2 - Z * r * .5], [r * .45, r * .38, r * .2], (cols[1], .1), seg=4, per=1)


# ================================================================ the pack
REG = {}
def asset(*names):
    def deco(fn):
        for n in names: REG[n] = fn
        return fn
    return deco
def A(name, parts, ao=.03):
    return Asset(name, parts, tris=10 ** 7, ao=ao)       # pieces already carry their exact budgets


def build(pack, scratch):
    ids = [a for a in sys.argv[sys.argv.index('--') + 1:]] if '--' in sys.argv else []
    export(scratch if ids else pack, [REG[i](i) for i in REG if not ids or any(i.startswith(q) for q in ids)])


def fit(o, size, z0=0.0, at=(0, 0)):
    """bring a sculpt to its exact footprint: x and y centred on `at`, the top at size[2]"""
    P = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3) / U; lo, hi = P.min(0), P.max(0); N = [tuple(q.vector) for q in o.data.vertex_normals]
    P[:, 0] = (P[:, 0] - (lo[0] + hi[0]) / 2) * size[0] / (hi[0] - lo[0]) + at[0]; P[:, 1] = (P[:, 1] - (lo[1] + hi[1]) / 2) * size[1] / (hi[1] - lo[1]) + at[1]; b = max(lo[2], 0) if z0 is None else lo[2]
    P[:, 2] = P[:, 2] * size[2] / hi[2] if z0 is None else z0 + (P[:, 2] - b) * (size[2] - z0) / (hi[2] - b); o.data.vertices.foreach_set('co', (P * U).ravel()); o.data.update(); return o


def lump_rock(n, d):
    """balls and slabs pressed together. d: size, balls [(c, r, rot, colour)], slabs [(c, size, rot, colour)], cols, thumbs, scores"""
    k = Clay(n, d.get('seed', 1), warp=d.get('warp', .07), wf=d.get('wf', 1.1), k=d.get('k', .20))
    for c, r, ro, i in d.get('balls', ()): k.ball(c, r, d['cols'][i], ro)
    for c, s_, ro, i in d.get('slabs', ()): k.slab(c, s_, d['cols'][i], ro, rnd=d.get('rnd', .48), tx=d.get('tx', .12))
    for q, r, dp in d.get('thumbs', ()): k.thumb(q, r, dp)
    for a, b_, r, dp in d.get('scores', ()): k.score(a, b_, r, dp)
    return k


ROCKS = {  # built from the same few gestures: a big mass, a shoulder, a chip pressed on, thumbs, one or two lines of the tool
    'rockA': dict(size=(2.4, 1.7, 1.25), seed=3, tris=1060, cols=('#8A8583', '#9C9288', '#77757D'), balls=(((-.12, .08, .32), (.95, .72, .86), .1, 0), ((.72, -.22, .16), (.52, .50, .56), .3, 1), ((-.78, -.24, .10), (.48, .50, .44), -.2, 2), ((-.05, -.55, .02), (.48, .30, .30), 0, 1)),
                  thumbs=(((-.35, -.5, .75), .30, .08), ((.35, -.3, .85), .24, .07), ((.85, -.55, .35), .2, .05)), scores=(((-.75, -.35, .62), (.15, -.55, .55), .045, .035), ((-.5, -.2, .95), (.2, -.32, .98), .04, .03)), wash=dict(dark='#2C2932', pale='#E9DCC2', foot='#3B3B42', moss='#A98A3C', moss_at=.20, tops=.25), spots=('#D9A63E', '#E7C67A', '#C9739A')),
    'rockB': dict(size=(1.3, 1.1, 1.35), seed=11, tris=1000, cols=('#64707F', '#7E8794', '#566172'), balls=(((.03, .04, .55), (.46, .42, .84), .2, 0), ((-.30, -.18, .16), (.36, .34, .40), 0, 1), ((.36, -.12, .12), (.30, .34, .30), .2, 2)),
                  thumbs=(((-.05, -.4, .9), .24, .07), ((.3, -.2, .55), .2, .06)), scores=(((-.35, -.3, .62), (.30, -.35, .74), .04, .03),), wash=dict(dark='#1E2430', pale='#D5DCE0', foot='#2C3440', crust='#B86E8C', crust_z=(.15, .6), crust_k=.35, tops=.3), spots=('#E7DCC0', '#D9A63E', '#C9739A')),
    'rockC': dict(size=(2.6, 1.2, .8), seed=5, tris=1150, cols=('#94826C', '#A8967C', '#7C6E60'), rnd=.5, k=.07, warp=.06, slabs=(((-.05, .02, .16), (2.45, 1.10, .42), (.02, .03, .03), 0), ((.10, .06, .45), (2.10, .92, .30), (.03, -.05, -.05), 1), ((-.38, .08, .66), (1.20, .72, .26), (.03, .06, .08), 2)),
                  thumbs=(((.6, -.4, .55), .24, .07), ((-.9, -.35, .3), .22, .06), ((-.2, -.2, .78), .22, .05)), scores=(((-.3, -.5, .2), (.8, -.52, .22), .035, .028),), wash=dict(dark='#33281F', pale='#F0DEBC', foot='#46463A', moss='#71823E', moss_at=.12, tops=.15), spots=('#EFE2C4', '#D88A4C', '#EFE2C4')),
    'rockD': dict(size=(.95, .8, .55), seed=8, tris=620, cols=('#807A86', '#94899A'), balls=(((-.05, .02, .14), (.40, .34, .40), .2, 0), ((.20, -.06, .10), (.26, .28, .27), 0, 1)), thumbs=(((-.12, -.2, .45), .16, .05),), scores=(((-.3, -.22, .25), (.12, -.32, .24), .03, .022),), wash=dict(dark='#2A2530', pale='#E6DCE0', foot='#3A3740', tops=.3), spots=('#D9A63E', '#C9739A')),
    'rockE': dict(size=(1.7, 1.5, 1.7), seed=21, tris=1080, cols=('#807873', '#95897C', '#6E6A70'), k=.12, balls=(((.0, .05, .30), (.80, .70, .62), 0, 0), ((-.08, .06, .92), (.60, .56, .48), .3, 1), ((.10, .02, 1.42), (.36, .36, .34), 0, 2), ((.55, -.30, .10), (.34, .36, .32), 0, 2)),
                  thumbs=(((-.35, -.45, .6), .26, .07), ((.25, -.45, 1.05), .22, .07), ((.0, -.3, 1.5), .16, .04)), scores=(((-.45, -.45, .92), (.35, -.45, .86), .045, .035), ((-.6, -.4, .35), (.0, -.6, .30), .04, .03)), wash=dict(dark='#2B2628', pale='#EADBC4', foot='#38383C', crust='#B9708A', crust_z=(.15, .6), crust_k=.35, tops=.3), spots=('#E08A3C', '#E9BE5A', '#E08A3C')),
    'rockF': dict(size=(1.6, 1.25, .62), seed=14, tris=850, cols=('#5B6877', '#6E7B88', '#4E5A6A'), rnd=.5, k=.08, slabs=(((0, 0, .15), (1.50, 1.12, .40), (.03, 0, .05), 0), ((.10, .04, .42), (1.12, .86, .30), (.0, .07, -.12), 1)), balls=(((-.5, -.3, .12), (.26, .22, .2), 0, 2),),
                  thumbs=(((.25, -.2, .6), .24, .05), ((-.45, .1, .4), .18, .05)), scores=(((-.3, -.45, .28), (.55, -.48, .30), .035, .028),), wash=dict(dark='#1C242E', pale='#CBD6D8', foot='#2A323C', moss='#5C7650', moss_at=.16, tops=.18), spots=('#EFE2C4', '#D9A63E')),
}
BOULD = {
    'boulderA': dict(size=(4.8, 3.6, 2.3), seed=2, tris=2000, k=.34, warp=.16, wf=.6, cols=('#868180', '#9A9086', '#74727A', '#A2978A'), balls=(((-.35, .25, .55), (1.75, 1.35, 1.65), .1, 0), ((1.35, -.05, .30), (1.0, 1.15, 1.15), .2, 1), ((-1.55, -.45, .20), (.85, .95, .85), -.1, 2), ((.35, -1.15, .05), (1.0, .62, .62), 0, 3), ((1.7, -1.0, .0), (.55, .6, .5), 0, 2)),
                     thumbs=(((-.8, -.9, 1.2), .55, .14), ((.5, -.9, 1.35), .45, .12), ((1.6, -.9, .8), .4, .10), ((-1.8, -1.1, .5), .4, .09), ((-.2, .2, 2.2), .5, .10)), scores=(((-1.6, -.9, 1.05), (.1, -1.1, 1.0), .08, .06), ((-1.1, -.6, 1.65), (.3, -.75, 1.75), .07, .05), ((.9, -1.0, 1.1), (1.9, -.7, 1.05), .07, .05)), wash=dict(dark='#2B2830', pale='#EBDDC4', foot='#3C4044', moss='#73863F', moss_at=.16, crust='#B9708A', crust_z=(.2, .8), crust_k=.26, tops=.25), spots=('#D9A63E', '#EAC878', '#C9739A')),
    'boulderB': dict(size=(3.6, 3.2, 2.9), seed=7, tris=2000, k=.30, warp=.15, wf=.6, cols=('#66717F', '#7C8792', '#586474', '#8A9098'), balls=(((-.10, .15, .9), (1.20, 1.10, 1.95), .15, 0), ((.85, -.2, .5), (.85, 1.0, 1.15), 0, 1), ((-.95, -.35, .35), (.78, .90, .95), 0, 2), ((.1, -1.05, .1), (.85, .55, .62), 0, 3)),
                     thumbs=(((-.3, -.85, 1.7), .45, .12), ((.6, -.8, 1.3), .4, .11), ((-1.0, -.9, .8), .36, .09), ((.0, -.3, 2.6), .4, .09)), scores=(((-1.0, -.7, 1.45), (.4, -.95, 1.62), .075, .055), ((-.6, -.6, 2.15), (.5, -.65, 2.25), .065, .05)), wash=dict(dark='#1D2430', pale='#D6DEE0', foot='#2C363C', moss='#668048', moss_at=.20, crust='#B86E8C', crust_z=(.2, .9), crust_k=.24, tops=.25), spots=('#E9DFC4', '#D9A63E', '#C9739A')),
    'boulderC': dict(size=(4.2, 2.9, 1.7), seed=9, tris=2000, k=.13, warp=.13, wf=.7, rnd=.5, cols=('#968470', '#AA977E', '#7F7062', '#B7A48A'), slabs=(((-.05, .05, .30), (3.95, 2.65, .84), (.02, .03, .02), 0), ((.22, .12, .88), (3.2, 2.15, .62), (.03, -.05, -.06), 1), ((-.45, .18, 1.36), (2.0, 1.55, .56), (.02, .07, .10), 2)), balls=(((1.35, -.95, .15), (.62, .5, .45), .2, 3), ((-1.5, -.9, .12), (.55, .5, .40), 0, 1)),
                     thumbs=(((.8, -.85, 1.05), .42, .11), ((-.9, -1.0, .6), .4, .10), ((-.5, -.3, 1.65), .4, .08), ((-1.5, -.2, .9), .36, .09)), scores=(((-.9, -1.25, .42), (.7, -1.3, .40), .06, .05),), wash=dict(dark='#33281F', pale='#F2E0BE', foot='#484838', moss='#80883F', moss_at=.14, tops=.18), spots=('#E08A4C', '#F0E2C2', '#E08A4C')),
}
@asset(*ROCKS)
def rocks(n):
    d = ROCKS[n]; R = random.Random(n); H = d['size'][2]; W_ = d['size'][0]; o = fit(lump_rock(n, d).skin(d['tris'], max(.03, W_ / 42), rubbed(H=H, foot_to=.20, seed=d['seed'], **d['wash']), floor=0.0, lump=.022 + .008 * W_, lf=2.0), d['size'], None); sk = Skin(o); b = Bag(n + 'b')
    for i, (p, q) in enumerate(pick(o, R, (3, 2, 3, 1, 4, 2)['ABCDEF'.index(n[-1])], lambda p, q: q.z > .25 and q.y < .45 and p.z > H * .32, .16 * W_ + .08)): lichen(b, sk, p, q, R.uniform(.065, .11) * (1 + .38 * W_), (mix(d['spots'][i % len(d['spots'])], d['cols'][1], .16), .12), R, h=.024, seg=11, lobes=4)
    for p, q in cluster(o, R, (7, 4, 4, 0, 5, 3)['ABCDEF'.index(n[-1])], lambda p, q: q.z > .05 and q.y < .6 and p.z > H * .22 and p.z < H * .85, .14 * W_ + .08, .10, 2): acorn(b, p, q, R.uniform(.045, .085) * (.8 + .18 * W_), seg=6)
    return A(n, [o, b.obj()], ao=.04)


@asset(*BOULD)
def boulders(n):
    d = BOULD[n]; R = random.Random(n); H = d['size'][2]; o = fit(lump_rock(n, d).skin(d['tris'] - 550, .10, rubbed(H=H, foot_to=.16, seed=d['seed'], **d['wash']), floor=0.0, lump=.06, lf=1.3), d['size'], None); sk = Skin(o); b = Bag(n + 'b')
    for i, (p, q) in enumerate(pick(o, R, 5, lambda p, q: q.z > .1 and p.z > H * .3, .6)): lichen(b, sk, p, q, R.uniform(.17, .32), (mix(d['spots'][i % 3], d['cols'][1], .18), .12), R, h=.038, seg=12, lobes=5)
    for p, q in cluster(o, R, 10, lambda p, q: q.z > .0 and H * .2 < p.z < H * .75, .55, .17, 4): acorn(b, p, q, R.uniform(.08, .15), seg=6)
    for p, q in pick(o, R, 4, lambda p, q: q.z > .3 and H * .25 < p.z < H * .8, .5): limpet(b, p, q, R.uniform(.13, .19), R)
    return A(n, [o, b.obj()], ao=.07)


def limpet(b, p, n, r, R, cols=('#B8A78A', '#7C6B58'), seg=8):
    u, v, n = frame(n, R.uniform(0, 6)); h = r * R.uniform(.62, .8); tip = p + n * h + u * r * .15; R_ = lambda k, z, s_=0: [p + (u * math.cos(2 * math.pi * j / seg) + v * math.sin(2 * math.pi * j / seg)) * r * k * (1.05 if j % 2 else .96) + n * z + u * r * s_ for j in range(seg)]
    b.loft([R_(1, -.02), R_(.62, h * .55, .07)], [[(cols[j % 2], .15) for j in range(seg)], [(mix(cols[j % 2], '#EDE3CC', .35), .12) for j in range(seg)]], None, tip, cb=('#EDE3CC', .1))


# ---------------------------------------------------------------- stones to lift
def bellied(top, seed=0, pale='#E3D2B6'):
    """top colours above, a pale damp belly below with a dark wet line where it met the sand"""
    a_, b_ = np.array(L(pale), np.float32), np.array(L('#C9A88C'), np.float32)
    def f(P, N, C, G, K_):
        C, G = top(P, N, C, G, K_); t = ns(-.05, -.45, N[:, 2]); C = cmix(C, '#4A443F', ns(.25, -.12, N[:, 2]) * .6); m = np.clip(.5 + .8 * pn(P, 2.1, seed), 0, 1)[:, None]; low_ = a_ * (1 - m) + b_ * m; return C + (low_ - C) * t[:, None], G + (.35 - G) * t
    return f


def belly(b, skin, R, at=((-.35, .1), (.3, -.15)), pad='#E2794F'):
    """worm tubes and a patch of sponge on the underside"""
    for x, y in at:
        a = R.uniform(0, 6); pts = []; q = Vector((x, y, 0))
        for i in range(5):
            h = skin.cast((q.x, q.y, -1), (0, 0, 1)); pts.append((h[0] if h else q) - Vector((0, 0, .02))); a += R.uniform(-1.3, 1.3); q = q + pol(.15, a); q.x = max(-.45, min(.45, q.x)); q.y = max(-.3, min(.3, q.y))
        b.tube(pts, [.045, .05, .05, .05, .04], grad(['#F4ECDC', '#DCCFB8', '#F6F1E6'], .2), seg=5, per=1)
    if pad: h = skin.cast((-.1, -.32, -1), (0, 0, 1)); h and b.pad(skin, h[0], h[1], .2, (pad, .35), h=.04, seg=8)


STONES = {
    # a slate skimmer: two flat layers with a white vein
    'stoneA': dict(size=(2.1, 1.35, .50), seed=4, tris=520, cols=('#46566C', '#5E6F84', '#3A485C'), k=.035, warp=.06, balls=(((-.12, .0, .19), (.90, .64, .21), .12, 0), ((.38, -.06, .20), (.66, .52, .19), -.3, 0), ((.10, .05, .38), (.80, .50, .15), -.10, 1), ((-.42, .12, .46), (.42, .34, .09), .3, 2)), thumbs=(((.45, .10, .5), .22, .035),), wash=dict(dark='#18202C', pale='#B4C4CE', foot='#2A323C', tops=.20)),
    # a rolled grey potato, crusted over
    'stoneC': dict(size=(1.75, 1.45, .80), seed=12, tris=440, cols=('#8E8984', '#7C7A7E', '#A09688'), balls=(((-.10, 0, .40), (.78, .68, .40), .1, 0), ((.45, .10, .42), (.42, .46, .34), 0, 1), ((-.1, -.25, .52), (.4, .36, .28), 0, 2)), thumbs=(((.12, -.35, .7), .22, .06),), wash=dict(dark='#2C2A2E', pale='#E9E0CE', foot='#3A3A3E', tops=.25)),
    # brown loaf with a comb-over
    'stoneD': dict(size=(1.9, 1.4, .68), seed=17, tris=360, cols=('#6E5A4C', '#80695A'), balls=(((-.12, 0, .34), (.80, .64, .34), 0, 0), ((.48, -.04, .34), (.46, .52, .30), .2, 1)), wash=dict(dark='#241A16', pale='#CBB394', foot='#33302E', tops=.10)),
    # a pink heart, stippled
    'stoneE': dict(size=(1.8, 1.45, .74), seed=23, tris=520, cols=('#D58F88', '#E3A99B', '#C77C7C'), k=.14, balls=(((-.38, .16, .38), (.50, .52, .37), .5, 0), ((.40, .16, .38), (.50, .50, .36), -.5, 1), ((.0, -.28, .36), (.52, .46, .34), 0, 2)), thumbs=(((0, .52, .62), .20, .07), ((-.4, 0, .74), .24, .045)), scores=(((-.05, .42, .66), (.02, -.05, .70), .035, .025),), wash=dict(dark='#7A3E44', pale='#FBE6D8', foot='#5A4346', tops=.32)),
    # chalk with flint eyes and a knuckled end
    'stoneF': dict(size=(1.7, 1.3, .70), seed=31, tris=560, cols=('#DAD0BC', '#E8DFCC', '#C9BCA4'), k=.10, balls=(((-.16, .06, .36), (.64, .56, .37), .2, 0), ((.46, -.02, .33), (.38, .44, .31), .3, 1), ((-.36, -.34, .24), (.36, .26, .23), .4, 2), ((.24, .36, .28), (.30, .26, .25), 0, 1)), thumbs=(((-.25, .1, .72), .22, .06), ((.1, -.1, .62), .16, .05)), wash=dict(dark='#7E6E5A', pale='#FBF5E6', foot='#7C7262', tops=.30)),
    # a mossy hump
    'stoneH': dict(size=(1.85, 1.5, .72), seed=40, tris=345, cols=('#6A6A58', '#7B775E'), balls=(((0, 0, .32), (.90, .72, .36), .1, 0), ((-.25, .1, .48), (.52, .46, .26), 0, 1)), wash=dict(dark='#26241A', pale='#D2C6A0', foot='#3C3A2C', moss='#5F7F38', moss_at=.10, tops=.15)),
}
@asset(*STONES)
def stones(n):
    d = STONES[n]; R = random.Random(n + '7'); H = d['size'][2]; o = fit(lump_rock(n, d).skin(d['tris'], .036, bellied(rubbed(H=H, foot_to=.16, seed=d['seed'], **d['wash']), d['seed']), lump=.022, lf=2.6), d['size'], 0.0); k = Skin(o); b = Bag(n + 'b'); up = lambda p, q: q.z > .45
    belly(b, k, R, at=((-.35, .1),) if n in ('stoneD', 'stoneC', 'stoneF') else ((-.35, .1), (.3, -.15)), pad={'stoneA': '#E2794F', 'stoneE': '#D9A13C'}.get(n))
    on = lambda x, y, z=0: k.down(x, y)[0] + Z * z
    if n == 'stoneA':
        b.tube([on(-.72 + .24 * i, -.38 + .13 * i + .03 * (-1) ** i, .002) for i in range(7)], [.022, .040, .032, .045, .034, .042, .02], ('#EEF0EA', .2), seg=5, per=1, flat=.6); b.tube([on(.02 + .12 * i, .02 + .15 * i, .0) for i in range(4)], [.026, .028, .022, .014], ('#E2E8E6', .2), seg=5, per=1, flat=.6)
        for p, q in cluster(o, R, 3, lambda p, q: q.z > .5 and p.x > .1, .25, .15, 1): acorn(b, p, q, R.uniform(.06, .10), seg=6)
    if n == 'stoneC':
        for p, q in cluster(o, R, 8, lambda p, q: q.z > .3, .42, .17, 2): acorn(b, p, q, R.uniform(.08, .17), seg=7)
    if n == 'stoneD':
        for i in range(8):
            x = -.60 + .17 * i + R.uniform(-.03, .03); fr = R.uniform(.8, 1.08); pts = []
            for f in (0, .35, .7, 1): q = Vector((x + .20 * f * fr + .09 * math.sin(i + f * 4), .42 - 1.16 * f * fr + .12 * abs(i - 3.5) / 3, 0)); h = k.down(q.x, q.y); pts.append(Vector((q.x, q.y, max(.03, h[0].z) + .025 + .035 * (i % 3))))
            c = WEED[('olive', 'mustard', 'brown', 'olive', 'ox')[i % 5]]; frond(b, pts, [.09, .125, .12, .10], grad([mix(c[0], c[1], .3), c[1], mix(c[1], c[2], .5), c[2]], .55), per=1, lite=True, start=.8)
            if i % 3 == 1: bead(b, pts[1] + Vector((.06, 0, .03)), Z, .065, ('#B99A3C', .6), top=('#EBD78A', .6), h=1.1, seg=6)
    if n == 'stoneE':
        for i, (p, q) in enumerate(pick(o, R, 11, up, .22)): b.dome(p, q, R.uniform(.035, .06), .016, (('#FFF3E4', '#6E3A44', '#FFF3E4')[i % 3], .3), seg=6, sink=.01)
    if n == 'stoneF':
        for x, y, r in ((-.42, .12, .13), (.08, .20, .09), (.40, -.10, .12), (-.02, -.22, .08)): p, q = k.down(x, y); bead(b, p, q, r, ('#343A44', .7), top=('#6C7684', .75), h=.45, seg=8, sq=.75)
        for p, q in pick(o, R, 3, up, .25): b.dome(p, q, .045, .006, ('#8E8068', .1), seg=6, top=('#5E5444', .1), sink=.01)
    if n == 'stoneH':
        for p, q in pick(o, R, 7, up, .30): r = R.uniform(.12, .20); bead(b, p, q, r, (R.choice(['#587A34', '#6E8A3A', '#4A6A30']), .1), top=(R.choice(['#93AC50', '#A9B45C']), .1), h=R.uniform(.35, .5), seg=9, sq=R.uniform(.7, 1))
        for i in range(4): p = on(.18 + .10 * i, -.12 - .12 * (i % 2), 0); q = p + Vector((.02 * (i - 1), -.03, .15 + .04 * (i % 2))); b.tube([p, q], [.016, .014], ('#A9BF6A', .2), seg=4, per=1, caps=(0, 0)); bead(b, q, Z, .042, ('#D8452F', .5), h=1.0, seg=5)
    return A(n, [o, b.obj()], ao=.03)


@asset('stoneB')
def stone_banded(n):
    """a layer cake on its side: rolled sheets of pale, rust and dark clay, pressed together at a slant"""
    R = random.Random(5); k = Clay(n, 5, warp=0, k=.03); D = Vector((.66, -.22, .72)).normalized(); ro = tuple(Vector((0, 0, 1)).rotation_difference(D).to_euler()); cs = ['#D2BC9A', '#5C5862', '#EADCC0', '#A8705A', '#EFE4CC', '#6E6670', '#CDB795', '#A0685A', '#E6D6B8']; t = -.92; cuts = []
    for i, th in enumerate((.30, .12, .22, .20, .11, .24, .13, .22, .34)): cuts.append((t, 0)); k.slab(D * (t + th / 2), (2.6, 2.6, th * 1.03), cs[i], ro, rnd=.42); t += th
    e = np.array([.93, .71, .40], np.float32)      # the egg they are cut from
    def egg(P): q = P / e; m = np.sqrt((q * q).sum(1)) + 1e-6; g = np.sqrt(((q / e) ** 2).sum(1)) + 1e-6; return -(m * (m - 1) / g)
    k.plane(egg, (-3, -3, -3), (3, 3, 3), k=.05); k.thumb((-.3, -.2, .36), .24, .045); k.thumb((.45, .1, .36), .2, .04); o = k.skin(500, .032, None, lump=.012, lf=2.4, lo=(-1.1, -.9, -.6), hi=(1.1, .9, .6))
    def paint(p, q, i): c = mix(cs[max(0, i - 1)], '#FFF6E2' if i % 2 else '#2E2622', .10 + .12 * nz(p, 2.2, i)); t_ = sm(-.05, -.45, q[2]); return mix(mix(c, '#4A443F', sm(.25, -.12, q[2]) * .5), mix('#E3D2B6', '#C9A88C', .5 + nz(p, 2.1, 5)), t_ * .8), .2
    PAINT[o.name] = paint; o = fit(low(o, 10 ** 9, bands=(D, cuts)), (1.9, 1.45, .80), 0.0)
    c = Bag(n + 'b'); belly(c, Skin(o), R, at=((.2, .1),), pad=None)
    for p, q in cluster(o, R, 2, lambda p, q: q.z > .5, .2, .14, 1): acorn(c, p, q, .09, seg=6)
    return A(n, [o, c.obj()], ao=.03)


@asset('stoneG')
def stone_holed(n):
    """a hagstone: a fat ring pinched thin on one side"""
    R = random.Random(3); k = Clay(n, 3, warp=.06, wf=1.1, k=.16); cs = ('#A89A86', '#BDAE94', '#8F8576'); cx, cy = .16, .05
    for i in range(9): a = 2 * math.pi * i / 9; r = .30 + .10 * math.cos(a - 3.3); m = Vector((cx * .3 + (.60 + .02 * math.cos(a)) * math.cos(a), .47 * math.sin(a), .28)); k.ball(m, (r * 1.02, r * .98, .27), cs[i % 3], a)
    k.ball((cx, cy, .28), (.27, .23, .6), None, .2, k=.12, sub=True); k.thumb((-.5, -.1, .55), .22, .05); k.thumb((.35, .42, .5), .18, .04); k.score((-.75, -.25, .42), (-.2, -.5, .45), .035, .025)
    base = rubbed(dark='#3A302A', pale='#F2E4C8', foot='#54493F', H=.56, foot_to=.12, seed=3, tops=.2)
    def f(P, N, C, G, K_): C, G = base(P, N, C, G, K_); return cmix(C, '#4C4038', ns(.36, .26, np.hypot(P[:, 0] - cx, P[:, 1] - cy)) * .55), G
    o = fit(k.skin(570, .034, bellied(f, 3), lump=.02, lf=2.4), (1.84, 1.44, .56), 0.0); c = Bag(n + 'b'); s_ = Skin(o); belly(c, s_, R, at=((-.45, .1),), pad='#D9A13C')
    for p, q in pick(o, R, 6, lambda p, q: q.z > .5 and abs(p.x - cx) > .4, .22): c.dome(p, q, R.uniform(.04, .07), .006, ('#CDBFA5', .1), seg=6, top=('#3A302A', .1), sink=.01)
    for i, (p, q) in enumerate(pick(o, R, 2, lambda p, q: q.z > .6 and p.x < -.2, .3)): lichen(c, s_, p, q, (.17, .12)[i], (('#D98FA0', '#E8B8A8')[i], .1), R, h=.03, seg=9)
    return A(n, [o, c.obj()], ao=.03)


# ---------------------------------------------------------------- pools
POOLS = {  # inner radius, rock colours, height of the tallest rock, extras
    'poolA': dict(r=1.3, cols=('#8A8686', '#76808A', '#9A9188'), hi=.82, crust='#DE8597', seed=1, wash=dict(dark='#2A2830', pale='#EADFCA', foot='#3A4046', tops=.25), size=(4.3, 4.1, .97)),
    'poolB': dict(r=1.5, cols=('#53617A', '#687688', '#465468'), hi=.62, crust='#E07F3E', seed=2, flat=True, wash=dict(dark='#1A222E', pale='#C6D4DA', foot='#2A343E', tops=.2), size=(5.05, 4.55, .72)),
    'poolC': dict(r=1.25, cols=('#A28E74', '#8E7E6C', '#B4A084'), hi=.50, crust='#C76F88', seed=3, flat=True, wash=dict(dark='#33281F', pale='#F2E0C0', foot='#4A4A3C', tops=.2, moss='#80883F', moss_at=.22), size=(4.3, 4.0, .57)),
    'poolD': dict(r=1.1, cols=('#787678', '#667268', '#86807C'), hi=1.12, crust='#D9A03C', seed=4, wash=dict(dark='#24262A', pale='#DDDCC8', foot='#343C3A', moss='#6A8446', moss_at=.10, tops=.2), size=(3.9, 3.7, 1.28)),
}
@asset(*POOLS)
def pools(n):
    """a ring of boulders around a sandy bowl, open on one side"""
    d = POOLS[n]; R = random.Random(n); r = d['r']; N = 20; b = Bag(n); ang = [2 * math.pi * j / N for j in range(N)]; lip = -math.pi / 2 + R.uniform(-.5, .5)
    w = [1 + .06 * math.sin(2 * a + d['seed']) + .05 * math.sin(3 * a + 1) for a in ang]; low_ = [sm(.9, .3, abs((a - lip + math.pi) % (2 * math.pi) - math.pi)) for a in ang]   # 1 on the sandy side
    def ring_(k, z): return [pol(r * k * w[j], a, z if not isinstance(z, tuple) else z[0] + (z[1] - z[0]) * low_[j]) for j, a in enumerate(ang)]
    b.loft([ring_(1.62, -.03), ring_(1.46, (.10, .08)), ring_(1.28, (.18, .155)), ring_(1.12, (.24, .165)), ring_(.96, (.05, .06)), ring_(.55, .02)], [('#CFA06C', .0), ('#DDB07A', .1), ('#A87E52', .35), ('#6E5238', .55), ('#6F8272', .5), ('#5FA095', .5)], None, Vector((0, 0, .015)), cb=('#4F9A92', .5)); bowl_ = b.obj()
    k = Clay(n + 'k', d['seed'], warp=.06, wf=1.1, k=.17 if not d.get('flat') else .07); a = lip + .95; end = lip + 2 * math.pi - .8; i = 0; tops_ = []
    while a < end and i < 10:
        back = .5 - .5 * math.cos(a - lip); sz = R.uniform(.80, 1.30); H = d['hi'] * (.50 + .70 * back) * R.uniform(.8, 1.12); dp = R.uniform(.70, .95) * (.82 if n == 'poolD' else 1); aa = a + sz / 2 / (r * 1.25); c = pol(r * 1.06 + dp * .5, aa); ro = aa + math.pi / 2; col = d['cols'][i % 3]
        if d.get('flat'): k.slab(c + Z * H * .30, (sz * 1.06, dp, H * .66), col, (R.uniform(-.06, .06), R.uniform(-.06, .06), ro), rnd=.48); k.slab(c + pol(.05, aa) + Z * H * .74, (sz * .80, dp * .76, H * .50), d['cols'][(i + 1) % 3], (R.uniform(-.08, .08), R.uniform(-.08, .08), ro + R.uniform(-.15, .15)), rnd=.48)
        else: k.ball(c + Z * H * .28, (sz * .53, dp * .52, H * .74), col, ro); k.ball(c + pol(sz * .30 * (-1) ** i, ro) + pol(-.10, aa) + Z * H * .12, (sz * .34, dp * .42, H * .46), d['cols'][(i + 1) % 3], ro + .4); k.ball(c + pol(.18, aa) + Z * H * .05, (sz * .52, dp * .40, H * .36), d['cols'][(i + 2) % 3], ro - .3)
        tops_.append((c, H)); a = aa + sz / 2 / (r * 1.25) * .95; i += 1
    for c, H in tops_[::2]: k.thumb(c - c.normalized() * .2 + Z * H * .8, .20, .055)
    for c, H in tops_[1::3]: s_ = Vector((-c.y, c.x, 0)).normalized(); k.score(c - c.normalized() * .3 - s_ * .3 + Z * H * .5, c - c.normalized() * .3 + s_ * .3 + Z * H * .55, .04, .03)
    rk = k.skin(1600, .058, rubbed(H=d['hi'], foot_to=.26, seed=d['seed'], **d['wash']), floor=0.0, lump=.03, lf=1.9); sk = Skin([rk, bowl_]); b = Bag(n + 'b'); inner = lambda p, q: p.length < r * 1.6 and q.z > .1 and p.z > .25
    for p, q in pick(rk, R, 5, inner, .7): lichen(b, sk, p, q, R.uniform(.12, .21), (mix(R.choice([d['crust'], d['crust'], '#EAC878']), d['cols'][1], .12), .25), R, h=.03, seg=11, lobes=4)
    for p, q in cluster(rk, R, 9, lambda p, q: q.z > .2 and p.z > .25, .3, .13, 3): acorn(b, p, q, R.uniform(.06, .11), seg=6)
    for j in range(5): t = lip + R.uniform(-.7, .7); q = pol(r * R.uniform(.62, 1.2), t); h = sk.down(q.x, q.y); bead(b, h[0], h[1], R.uniform(.05, .11), (R.choice(['#E9DCC4', '#8B8A8C', '#C98A78', '#5F6872']), .4), h=.65, seg=6, sq=.8)
    t = lip + math.pi * R.choice((.6, 1.35)); q = pol(r * .86, t, .03)      # one small treasure under the ledge
    if n in ('poolA', 'poolC'):
        c, tip = (('#C4567E', '#F6CBD0'), ('#6E9A54', '#C9E08E'))[n == 'poolC']; bead(b, q, Z, .17, (c, .5), h=.9, seg=8)
        for j in range(9): u = 2 * math.pi * j / 9; b.tube([q + pol(.09, u, .13), q + pol(.2, u, .24), q + pol(.27, u + .3, .2)], [.040, .038, .026], grad([c, tip], .5), seg=4, per=1)
    for s_ in (-1, 1):
        aa = t + s_ * R.uniform(.8, 1.3); c0 = pol(r * 1.35, aa); g = sk.down(c0.x, c0.y)[0]; kd = R.sample(['olive', 'bottle', 'mustard', 'ox'], 2)
        for j in range(4): u = aa + math.pi + (j - 1.5) * .22; p0 = g + pol((j - 1.5) * .13, aa + math.pi / 2, .0); P = [p0]; [P.append((lambda e: Vector((e.x, e.y, max(sk.down(e.x, e.y)[0].z + .04, g.z - .55 * f))))(p0 + pol(R.uniform(.62, .82) * f, u))) for f in (.33, .67, 1.0)]; cw = WEED[kd[j % 2]]; frond(b, P, [.075, .095, .10, .085], grad([mix(cw[0], cw[1], .3), cw[1], mix(cw[1], cw[2], .5), cw[2]], .55), per=1, lite=True, start=.8)
    return A(n, [bowl_, rk, b.obj()], ao=.05)


# ---------------------------------------------------------------- clusters for rock faces
def mussel(b, p, d, n, l, R):
    """one shell: pointed at p, round at the far end, a soft keel along the top"""
    d = Vector(d).normalized(); n = (Vector(n) - d * Vector(n).dot(d)).normalized(); s = d.cross(n); p = Vector(p); rings = []; cols = []; S = 7; hue = R.choice(('#3F4E86', '#36406E', '#4A5C96'))
    for t, w, h, bow in ((.0, .07, .07, 0), (.14, .20, .19, .01), (.42, .33, .30, .04), (.72, .34, .27, .05), (.93, .20, .15, .02)):
        c = p + d * l * t + s * l * bow; rings.append([c + s * l * w * math.cos(a) * (1.08 if math.cos(a) > 0 else .88) + n * l * h * (math.sin(a) if math.sin(a) > 0 else math.sin(a) * .55) for a in [math.pi * .5 + 2 * math.pi * j / S for j in range(S)]])
        k = mix('#1C2140', hue, .1 + .9 * t); cols.append([(mix(k, '#A9B6E6', (.05 + .30 * t) * max(0, math.cos(2 * math.pi * j / S)) + .06 * math.sin(t * 22)), .68) for j in range(S)])
    b.loft([r[::-1] for r in rings], [c[::-1] for c in cols], p - d * l * .05, p + d * l * 1.01, ca=('#6E5A4E', .5), cb=('#7C89BC', .65))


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
@asset('wrackA', 'wrackB')
def wracks(n):
    """bladder wrack cast up on the sand. A: a rosette, B: a hank combed one way by the last wave"""
    A_ = n == 'wrackA'; b = Bag(n); R = random.Random(n)
    for i in range(4): a = (i * 1.571 + .5 if A_ else -.72 + i * .48) + R.uniform(-.15, .15); fucus(b, pol(.05, a, .08), a, R.uniform(.66, .74) if A_ else (1.12, 1.32, 1.2, 1.05)[i], (('olive', 'mustard', 'brown', 'olive') if A_ else ('mustard', 'olive', 'brown', 'ox'))[i], R, w=.082 if A_ else .100, z=.035 + .035 * (i % 3), rise=.15 if A_ else .12 + .05 * (i % 2), pods=True, lite=True)
    bead(b, (0, 0, .02), Z, .15, ('#3E3018', .4), top=('#6E5626', .5), h=1.1, seg=8)
    if not A_: b.V = [v - Vector((.5, 0, 0)) for v in b.V]
    return A(n, [b.obj()])


@asset('lettuce')
def lettuce(n):
    """sea lettuce: three pinched sheets and a small one on top"""
    b = Bag(n); R = random.Random(4)
    for i in range(4): a = i * 2.1; frill(b, pol(.0 if i == 3 else .24, a, .03 + .05 * (i == 3)), pol(.42 * (i < 3), a, 1), (.36, .30, .33, .27)[i], (('#2F6A2A', '#5C9E34', '#AEDC5E'), ('#2A5E30', '#4F9240', '#96CC5C'))[i % 2], R, seg=20, waves=5, cup=.40, wave=.17)
    return A(n, [b.obj()])


@asset('dulse')
def dulse(n):
    """oxblood hands of weed: a short palm, three or four fat fingers"""
    b = Bag(n); R = random.Random(9); C = (('#3E0F1C', '#8A2032', '#C24250'), ('#4A1222', '#A02A3C', '#D86468'))
    for i in range(5):
        a = i * 1.26 + R.uniform(-.25, .25); l = R.uniform(.44, .60); q = pol(l * .5, a, .20); c = C[i % 2]; frond(b, [pol(.02, a, .03), pol(l * .25, a, .15), q], [.045, .085, .14], grad([c[0], mix(c[0], c[1], .8)], .6), per=1, tip=.3, lite=True, th=.24)
        for s_ in ((-1, 0, 1) if i % 2 else (-1.3, -.45, .45, 1.3)): e = a + s_ * .50; f = R.uniform(.85, 1.15); frond(b, [q - pol(.05, e), q + pol(.16 * f, e, .02), q + pol((.36 - .05 * abs(s_)) * f, e + s_ * .15, -.12)], [.075, .078, .062], grad([mix(c[0], c[1], .8), c[1], c[2]], .6), per=1, lite=True, th=.36, tip=1.0)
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
    """long bootlaces with a fat middle, all from one button"""
    b = Bag(n); R = random.Random(12); K3 = ('olive', 'mustard', 'olive', 'bottle', 'mustard', 'olive', 'brown')
    for i in range(7):
        a = -.75 + i * .25 + R.uniform(-.06, .06) + (3.3 if i in (2, 5) else 0); l = R.uniform(1.0, 1.3) if i not in (2, 5) else .6; w = R.uniform(-.3, .3); c = WEED[K3[i]]
        frond(b, [pol(.03, a, .06), pol(l * .22, a, .19 + .05 * (i % 3)), pol(l * .50, a + w * .4, .10 + .04 * (i % 3)), pol(l * .78, a + w * .2, .06 + .03 * (i % 3)), pol(l * 1.06, a - w * .5, .05)], [.075, .082, .092, .088, .070], grad([mix(c[0], c[1], .4), c[1], mix(c[1], c[2], .5), c[2]], .6), per=1, lite=True, th=.5, tip=1.1, start=.8)
    bead(b, (0, 0, .02), Z, .14, ('#5E5A26', .5), top=('#97903E', .5), h=.9, seg=8); b.V = [v - Vector((.4, 0, 0)) for v in b.V]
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


def cube(b, c, size, col, rot=(0, 0, 0), jit=.05, bottom=True, tone=.12, cut=.2):
    """a free-standing soft block: capstones, lintels, crates. c is the centre"""
    M = Euler(rot).to_matrix(); c = Vector(c); w, d, h = size; P = outline(w, d, b.R, c=cut, jit=jit); f = col if callable(col) else (lambda p: (col, .12)); t = b.R.uniform(-tone, tone); e = min(size) * .16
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
    """what one tide leaves: a rope of tangled straps with lost things in it. Repeats every 3.8 along x"""
    b = Bag(n); R = random.Random(5); K4 = ('brown', 'olive', 'ox', 'mustard', 'brown', 'bottle', 'olive'); mid = lambda x: .13 * math.sin(x * 2 * math.pi / 3.8 * 2)
    b.loft([[Vector((x, mid(x), 0)) + Vector((0, math.cos(a) * w, math.sin(a) * h_)) for a in [math.pi * j / 6 for j in range(7)]] for x, w, h_ in [(-1.9 + 3.8 * i / 14, .20 + .035 * math.sin(i * 2 * math.pi / 14 * 3), .13 + .025 * math.cos(i * 2 * math.pi / 14 * 4)) for i in range(15)]], [[(mix('#4A3822', '#7E6236', .15 + .5 * math.sin(math.pi * j / 6) + .25 * math.sin(i * 2.3 + j)), .15) for j in range(7)] for i in range(15)], closed=False)
    for i in range(18):
        x = -1.75 + 3.5 * i / 17 + R.uniform(-.1, .1); y = mid(x) + R.uniform(-.15, .15); a = R.choice((0, math.pi)) + R.uniform(-.75, .75); l = R.uniform(.5, .82); h = R.uniform(.13, .24); w = R.uniform(.062, .098); c = WEED[K4[i % 7]]; c = [mix(q, '#6E5A44', .22) for q in c]; m = Vector((x, y, h))
        frond(b, [m - pol(l * .5, a) - Z * h * .75, m - pol(l * .22, a + .3), m + pol(l * .15, a - .3), m + pol(l * .52, a + .2) - Z * h * .8], [w * .7, w, w, w * .8], grad([mix(c[0], c[1], .3), c[1], mix(c[1], c[2], .6)], .35), per=1, lite=True)
        if i % 4 == 0: bead(b, m + Z * .02, Z, .05, (mix(c[1], c[2], .5), .4), h=1.1, seg=6)
    for x, a, k_ in ((-1.05, -1.7, 'mustard'), (.45, -1.3, 'olive'), (1.35, 1.4, 'brown')): fucus(b, (x, mid(x), .10), a, .46, k_, R, w=.055, z=.03, rise=.08, lite=True)
    shell_fan(b, (-1.35, -.22, .11), .17, '#F2E2C4', '#C98A5A', rot=.6, S=8); shell_fan(b, (.85, .20, .13), .15, '#F6C9BE', '#D9626A', rot=2.2, S=8); shell_spire(b, (1.55, -.20, .08), .28, .085, '#EADCC0', '#B08D66', rot=-.4, S=7, whorls=3); cork(b, (-.35, -.04, .26), .11, '#D8603A', 1)
    cordage(b, [(.05, .1, .18), (.3, -.08, .27), (.6, .05, .20), (.9, -.14, .18), (1.12, .05, .10)], .036, per=3, seg=5, tuft=False); return A(n, [b.obj()])


@asset('bundle')
def bundle(n):
    """a mound of washed-up weed. Pull l1 to l6 off in order; body is the last nest with a hollow for the find"""
    R = random.Random(3); parts = {}
    # the nest: a rolled ring with a hollow in it, straps and twigs pressed round
    k = Clay(n, 3, warp=.05, wf=1.6, k=.12)
    for i in range(8): a = i * .785; k.ball(pol(.52 + .05 * (i % 2), a, .06), (.30, .24, .20 + .03 * (i % 3 == 0)), ('#6E5638', '#80683F', '#5E4A30')[i % 3], a + 1.57)
    k.ball((0, 0, -.02), (.5, .5, .10), '#4A3726'); nest = k.skin(520, .045, rubbed(dark='#241A12', pale='#C9A76A', foot='#3E3020', H=.3, foot_to=.2, seed=2), floor=-.02, lump=.035, lf=4.5); b = Bag(n + 'b')
    for i in range(11): a = i * .571 + R.uniform(-.15, .15); r_ = .58 + .13 * (i % 2); z = .17 + .05 * (i % 3); c = WEED[('brown', 'olive', 'mustard', 'brown', 'ox')[i % 5]]; frond(b, [pol(r_, a - .55, z - .10), pol(r_ + .06, a - .15, z + .05), pol(r_ - .02, a + .2, z + .05), pol(r_ - .08, a + .6, z - .10)], [.045, .075, .075, .05], grad([mix(c[0], c[1], .4), c[1], mix(c[1], c[2], .5)], .35), per=1, lite=True)
    parts['body'] = (None, [nest, b.obj()])
    def layer(q, a, r=.95): b = Bag(f'{n}{q}'); parts[q] = (tuple(pol(r, a, .04) * U), [b]); return b
    z = lambda x, y, h: max(.05, h * (1 - (x * x + y * y) / 1.15))
    c = layer('l6', 2.6)                      # foam: a soft pile of dirty cream bubbles
    for i in range(10): a = i * 2.4; r = .13 * i ** .6; q = pol(r, a) + pol(.18, 2.6); bead(c, Vector((q.x, q.y, .20)), pol(r, a, .6), R.uniform(.16, .24), (('#E9DEC6', '#DCCBA8', '#F2EBDA')[i % 3], .6), top=('#FFFBEF', .7), h=1.0, seg=8)
    c = layer('l5', -.3); pts = []            # rope: a loose coil with a frayed end
    for i in range(15): a = -.3 + i * .92; r = .62 - .018 * i + .05 * math.sin(i * 2.1); pts.append(pol(r, a, .31 + .018 * i + .03 * math.sin(i * 1.3)))
    cordage(c, [pol(1.0, -.3, .06)] + pts, .062, ('#A8783C', '#EBC886'), per=3, seg=6)
    c = layer('l4', 1.2)                      # dry wrack, forked and crisp
    for i in range(8): a = 1.2 + math.pi + (i - 3.5) * .25; o = pol(.62, 1.2); w = R.uniform(.075, .10); cc = WEED[('brown', 'ox', 'mustard', 'brown')[i % 4]]; pt = [Vector((o.x, o.y, 0)) + pol(l, a) for l in (0, .35, .70, 1.05, 1.38)]; frond(c, [Vector((q.x, q.y, z(q.x, q.y, .56) + .03 * (i % 3))) for q in pt], [w * .6, w, w * 1.05, w, w * .8], grad([mix(cc[0], cc[1], .5), cc[1], mix(cc[1], cc[2], .6)], .3), per=1, lite=True, ruff=.02, rf=1.7)
    for i in range(6): q = pol(.45, i * 1.05); bead(c, (q.x, q.y, z(q.x, q.y, .56) + .04), Z, .062, ('#A9843E', .5), top=('#E0BE70', .5), h=1.1, seg=7)
    c = layer('l3', math.pi - .35, 1.05)      # a plank with old blue paint and two nails
    p0, p1 = Vector((-1.12, .34, .42)), Vector((.98, -.30, .66)); m = (p0 + p1) / 2; d = p1 - p0; k = Clay(n + 'pl', 4, warp=.018, wf=1.4, k=.03); ro = (.24, -math.atan2(d.z, math.hypot(d.x, d.y)), math.atan2(d.y, d.x)); k.slab(m, (d.length, .36, .13), '#5C8C9C', ro, rnd=.36)
    for t, e in ((.0, .10), (1.0, -.09)): k.ball(p0.lerp(p1, t) + Vector((0, e, .02)), (.09, .12, .14), None, 0, k=.04, sub=True)
    k.score(p0.lerp(p1, .06) + Z * .06, p0.lerp(p1, .62) + Z * .08 + Y * .04, .028, .024); k.score(p0.lerp(p1, .5) + Z * .06 - Y * .10, p0.lerp(p1, .96) + Z * .08 - Y * .07, .026, .022)
    wash = rubbed(dark='#27363C', pale='#D9C6A4', foot='#5C8C9C', H=1, foot_to=.01, z0=-5, seed=4, pale_k=.8)
    def worn(P, N, C, G, K_): C, G = wash(P, N, C, G, K_); t = ns(.0, .30, pn(P * np.array([.7, 1.6, 1.6], np.float32), 2.4, 3)); C = cmix(C, '#A8927A', t * .75); return cmix(C, '#CBB08A', ns(.90, 1.0, np.abs((P - np.array(m, np.float32)) @ np.array(d, np.float32)) / (d.length ** 2 / 2)) * .8), G
    c2 = [k.skin(260, .030, worn, lump=.010, lf=3)]
    for t in (.12, .86): bead(c, p0.lerp(p1, t) + Vector((0, .02, .065)), Z, .048, ('#6E4030', .4), h=.6, seg=7)
    parts['l3'] = (parts['l3'][0], parts['l3'][1] + c2)
    c = layer('l2', -2.0)                     # scrap of green net, draped, with two corks
    def nt(i, j): x = -.62 + .31 * i + .06 * math.sin(j * 2); y = -.78 + .31 * j + .05 * math.cos(i * 2); return Vector((x, y, z(x, y, .74) + .03))
    for i in range(5): c.tube([nt(i, j) for j in range(5)], .028, ('#4FA08C', .3), seg=4, per=2); c.tube([nt(j, i) for j in range(5)], .028, ('#3E8A7C', .3), seg=4, per=2)
    for i in range(5):
        for j in range(5): (i + j) % 2 == 0 and c.dome(nt(i, j), Z, .05, .045, ('#6CBBA4', .3), seg=5)
    cork(c, nt(0, 0) + Vector((0, 0, .07)), .115, '#E0703C', .5); cork(c, nt(4, 1) + Vector((0, 0, .07)), .105, '#E3B34A', 2)
    c = layer('l1', .35)                      # wet kelp straps thrown over the top
    for i in range(6): a = .35 + math.pi + (i - 2.5) * .30; o = pol(.85, .35 + (i - 2.5) * .12); cc = WEED[('olive', 'mustard', 'bottle')[i % 3]]; pt = [Vector((o.x, o.y, 0)) + pol(l, a) for l in (0, .38, .76, 1.14, 1.52, 1.86)]; frond(c, [Vector((q.x, q.y, z(q.x, q.y, .86) + .04 * (i % 2))) for q in pt], [.075, .13, .155, .155, .13, .085], grad([mix(cc[0], cc[1], .35), cc[1], mix(cc[1], cc[2], .4), cc[2]], .7), per=2, lite=True, ruff=.03, rf=1.1, th=.22)
    return A(n, {q: (p, [w.obj() if isinstance(w, Bag) else w for w in o]) for q, (p, o) in parts.items()}, ao=.04)


# ---------------------------------------------------------------- signs in the sand
SAND, DAMP = '#D9A86F', '#A87A52'
@asset('wormCast')
def worm_cast(n):
    b = Bag(n); R = random.Random(2); pts = []
    for i in range(19): t = i / 18; r = .19 * (1 - t) ** .7 + .03; a = i * 1.09 + .2 * math.sin(i); pts.append(pol(r, a, .04 + .24 * t ** 1.3 + .012 * math.sin(i * 2)))
    b.tube(pts, [.046] * 18 + [.03], lambda t: (mix('#A97F52', '#D8B384', .5 + .5 * math.sin(t * 30)), .3), seg=4, per=1, caps=(0, 1)); return A(n, [b.obj()])
@asset('sandMound')
def sand_mound(n):
    """a soft low heap: no point on top, a slumped side, the colours of the sand it lies on"""
    HEAP = '#CDA97F'; b = Bag(n); R = random.Random(7); S = 14; ph = R.uniform(0, 6); w = [1 + .05 * math.sin(2 * 2 * math.pi * j / S + ph) + .04 * math.sin(3 * 2 * math.pi * j / S + ph * 2) for j in range(S)]; rings, cols = [], []
    for r, z in ((.405, -.02), (.36, .055), (.265, .125), (.15, .165)):
        sh = Vector((.05, .03, 0)) * (z / .17); ring_ = [pol(r * w[j], 2 * math.pi * j / S, z * (1 + .10 * math.sin(2 * math.pi * j / S * 2 + ph)) if z > 0 else z) + sh for j in range(S)]; rings.append(ring_)
        cols.append([(mix(mix(HEAP, DAMP, .22 * (z < 0)), '#E7CFAB', .60 * sm(.0, .16, z) * (.75 + .5 * nz(p, 5, 3))), .06) for p in ring_])
    b.loft(rings, cols, None, Vector((.05, .03, .178)), cb=(mix(HEAP, '#E7CFAB', .55), .06)); return A(n, [b.obj()])
@asset('digHole')
def dig_hole(n):
    """what the spade leaves: a pit with a crumbled rim, wet walls with the marks of the blade, water at the bottom, three clods beside it.
    1.9 wide, 1.1 deep. The skirt ends at -.03 so it sits on flat ground"""
    b = Bag(n); R = random.Random(11); N = 26; ph = [R.uniform(0, 6.28) for _ in range(6)]; ang = [2 * math.pi * j / N for j in range(N)]; lit, mid, wet, deep = '#F0C893', '#D9A86F', '#8C6248', '#4E3526'
    wob = [1 + .045 * math.sin(2 * a + ph[0]) + .035 * math.sin(5 * a + ph[1]) + R.uniform(-.02, .02) for a in ang]; hi = [.70 + .20 * math.sin(3 * a + ph[2]) + .14 * math.sin(7 * a + ph[3]) + R.uniform(-.10, .10) for a in ang]
    prof = [(1.42, -.03, 0, mid, .0), (1.30, .05, .15, mix(mid, lit, .4), .0), (1.15, .17, .7, mid, .05), (1.02, .265, 1, lit, .0), (.93, .215, 1, mid, .15), (.875, .02, .3, wet, .40), (.83, -.32, 0, mix(wet, deep, .35), .5), (.75, -.66, 0, mix(wet, deep, .65), .55), (.62, -.97, 0, deep, .6), (.52, -1.10, 0, mix(deep, '#23302E', .5), .75)]
    rings, cols = [], []
    for i, (q, z, k, c, g) in enumerate(prof):
        cut_ = [(.045 if (j // 2) % 3 == 0 else -.012) * (4 < i < 9) for j in range(N)]; rings.append([pol(q * (1 + (wob[j] - 1) * (1 if i < 7 else .6)) * (1 - cut_[j]) + R.uniform(-.012, .012) * (i < 5), a, z * (hi[j] * k + 1 - k if k else 1)) for j, a in enumerate(ang)])
        cols.append([(mix(mix(c, '#2E2018', .5 * max(0, cut_[j]) / .045 * .5), lit, .25 * max(0, math.cos(a - 1.57)) * (4 < i < 7)), g) for j, a in enumerate(ang)])
    rings[4] = [Vector((p.x, p.y, min(p.z, .245))) for p in rings[4]]; b.loft(rings, cols)
    # water: a dark mirror with one streak of sky, brighter at the back where it catches the light
    W_ = lambda q: [pol(q * wob[j], a, -1.06) for j, a in enumerate(ang)][::2]; sky = lambda a, k: (mix('#26484A', '#9AD0C8', k * sm(.1, .95, math.sin(a + .35))), .95)
    b.loft([W_(.55), W_(.38), W_(.20)], [[sky(a, .35) for a in ang[::2]], [sky(a, 1.0) for a in ang[::2]], [sky(a, .45) for a in ang[::2]]], None, Vector((0, 0, -1.06)), cb=('#2F5654', .95))
    # crumbs along the rim and three clods thrown to the side
    for i in range(11): a = i * .5712 + R.uniform(-.15, .15); q = R.uniform(.97, 1.24); j = int(a / (2 * math.pi) * N) % N; bead(b, pol(q * wob[j], a, (.255 if q < 1.07 else .15) * hi[j]), pol(.3, a), R.uniform(.06, .12), (mix(mid, wet, R.uniform(0, .3)), .1), top=(mix(lit, mid, .3), .0), h=R.uniform(.7, 1.0), seg=7, sq=R.uniform(.7, 1))
    for x, y, q in ((1.36, .34, .21), (1.52, -.10, .14), (-1.38, -.48, .17)): bead(b, (x, y, .02), Vector((R.uniform(-.2, .2), R.uniform(-.2, .2), 1)), q, (wet, .3), top=(mid, .1), h=.95, seg=9, sq=.85); bead(b, (x + q * .5, y - q * .4, q * .3), (.6, -.5, .7), q * .55, (mix(wet, mid, .4), .25), top=(lit, .05), h=.8, seg=7)
    return A(n, [b.obj()], ao=.05)


# ---------------------------------------------------------------- bait, big and plain enough for a small button
@asset('baitWorm')
def bait_worm(n):
    """a fat lugworm in an S, ringed, with a darker tail"""
    b = Bag(n); m = 23; f = lambda t: Vector((.265 * math.sin(t * 5.6 - 2.7) * (1 - .10 * t), -.25 + .52 * t, .075 + .035 * math.sin(t * 9))); P = [f(i / (m - 1)) for i in range(m)]; rad = lambda t: .078 * (.70 + .5 * sm(0, .16, t) - .62 * sm(.55, 1, t))
    b.tube(P, [rad(i / (m - 1)) * (1.10 if i % 2 else .92) for i in range(m)], lambda t: (mix(mix('#D9667A', '#8E3A4E', sm(.45, .9, t)), '#F4A9A4', .5 + .5 * math.cos(t * (m - 1) * math.pi)), .6), seg=8, per=1, tip=.9)
    for i in range(5, 13): t = i / (m - 1); T = (P[i + 1] - P[i - 1]).normalized(); s_ = T.cross(Z).normalized(); [bead(b, P[i] + s_ * q * rad(t) * .95 + Z * .01, s_ * q + Z * .4, .026, ('#7A2A38', .5), h=1.0, seg=5) for q in (-1, 1)]
    return A(n, [b.obj()])


@asset('baitMussel')
def bait_mussel(n):
    """an opened mussel: blue shell, pearl inside, orange meat"""
    b = Bag(n); S = 16
    def sh(k, z, bow=0): return [Vector((k * .30 * math.cos(a) * (1 - .34 * max(0, -math.sin(a)) - .10 * math.cos(a)), k * .31 * math.sin(a) + .01, z + bow * abs(math.cos(a)))) for a in [2 * math.pi * j / S for j in range(S)]]
    b.loft([sh(.30, .0), sh(.72, .03), sh(.97, .11), sh(1.04, .17), sh(.96, .185), sh(.78, .12), sh(.40, .085)], [('#1E2648', .6), ('#2C3870', .6), ('#3F4E94', .65), ('#6E80C2', .65), ('#E6E4F0', .75), ('#CFCBE4', .8), ('#B4AED2', .8)], Vector((0, 0, -.005)), Vector((0, 0, .08)), ca=('#1E2648', .6), cb=('#B4AED2', .8))
    k = [(-.02, .10, .115, .155), (.06, -.04, .11, .115), (-.05, -.13, .105, .075)]
    for x, y, z, q in k: bead(b, (x, y, z), Z, q, ('#E07A2C', .75), top=('#F8B45E', .8), h=.62, seg=9, sq=.8)
    b.tube([(-.17, .16, .15), (-.10, .235, .18), (.02, .25, .18), (.12, .20, .17), (.15, .08, .155)], [.03, .038, .036, .038, .026], ('#8E4A24', .7), seg=6, per=2)
    return A(n, [b.obj()])


@asset('baitBread')
def bait_bread(n):
    """the round end of a loaf: brown crust, pale crumb, three slashes"""
    k = Clay(n, 6, warp=.012, wf=2.2, k=.05); k.ball((0, .02, .16), (.30, .27, .24), '#B9732E'); k.ball((0, -.36, .16), (.6, .22, .6), None, 0, k=.02, sub=True)
    for x in (-.13, .01, .15): k.log([(x - .03, -.10, .372 - .5 * x * x), (x + .02, .04, .408 - .9 * x * x), (x + .06, .16, .36 - .9 * x * x)], .036, None, k=.02, sub=True)
    for x, z in ((-.10, .20), (.06, .12), (.12, .25), (-.04, .30), (-.16, .10)): k.ball((x, -.145, z), .026, None, 0, k=.015, sub=True)
    def f(P, N, C, G, K_):
        C = C * (1 + .12 * pn(P, 6, 2))[:, None]; C = cmix(C, '#7A4218', ns(.12, .02, P[:, 2]) * .5); C = cmix(C, '#E0A254', ns(.25, .40, P[:, 2]) * .5); C = cmix(C, '#F7E2B4', ns(-.02, -.30, K_) * ns(.28, .34, P[:, 2]) * .95); m = ns(-.62, -.86, N[:, 1]) * ns(-.06, -.12, P[:, 1]); return cmix(cmix(C, '#F8EBCB', m), '#D9BC8A', ns(-.05, -.4, K_) * m * .8), G * 0 + .12
    return A(n, [k.skin(560, .018, f, floor=0.0, lump=.006, lf=6, fine=.004, ff=22)])


@asset('baitFeather')
def bait_feather(n):
    """a feather lure: a dark vane with four pale bars, a red whipping, a bright hook"""
    b = Bag(n); d = Vector((math.cos(.8), math.sin(.8), 0)); s_ = Z.cross(d); p = Vector((-.12, -.12, .05)); l = .60; at = lambda t: p + d * l * t + s_ * l * .10 * (t - t * t) * 2 + Z * (.02 + l * .12 * math.sin(math.pi * t)); DK, PALE = '#2C4A5C', '#F4EAD2'
    b.tube([at(t) for t in (-.22, .05, .4, .97)], [.018, .019, .015, .008], ('#EADBB8', .4), seg=5, per=2); R_, C = [], []
    for i in range(9):      # nine bands with hard edges: every bar is its own pair of rows
        c = (DK, .2) if i % 2 == 0 else (PALE, .15)
        for e in (.02, .98):
            t = .02 + .98 * (i + e) / 9; wl = .30 * l * (sm(-.10, .20, t) * (1 - .90 * sm(.66, 1.0, t))) + .006; q = at(t); dk = (mix(c[0], '#161E26', .28), .15); R_.append([q + s_ * wl * 1.08 - d * l * .07 - Z * wl * .25, q + s_ * wl * .55 - d * l * .02 + Z * wl * .12, q + Z * .008, q - s_ * wl * .5 - d * l * .02 + Z * wl * .12, q - s_ * wl * .92 - d * l * .07 - Z * wl * .25]); C.append([dk, c, dk, c, dk])
    b.loft(R_, C, closed=False); c = Vector((-.15, -.15, .07))
    for i in range(5): b.tube([c + d * (.032 * i - .06) + (d.cross(Z) * math.cos(a) + Z * math.sin(a)) * .046 for a in [2 * math.pi * j / 7 for j in range(8)]], .020, (('#D8402E', '#F06A4A')[i % 2], .5), seg=4, per=1, caps=(0, 0))
    h = [c - d * .06, c - d * .13 + Z * .0, Vector((-.29, -.20, .07)), Vector((-.29, -.05, .06)), Vector((-.21, .05, .06)), Vector((-.13, .02, .07))]; b.tube(h, [.022, .025, .025, .025, .022, .010], ('#A9B6C0', .8), seg=6, per=3, tip=2.0); b.tube([h[-1], h[-1] + Vector((-.045, -.035, .0))], [.015, .006], ('#A9B6C0', .8), seg=4, per=1)
    return A(n, [b.obj()])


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
