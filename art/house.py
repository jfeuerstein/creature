"""Inside the Tide House: the room, the pottery, the furniture, the eight glaze jars.  pack: house

  tools/blender.sh art/house.py                 builds everything into public/models/house.glb
  tools/blender.sh art/house.py wheel kiln      builds just those into a scratch pack, _house.glb, for a quick look

The first half of this file is a small workshop of helpers on top of the clay kit; art/machines.py uses them too.
All measures are Blender metres: one game unit is 0.1."""
import clay as K
from clay import *

V = Vector
PI = math.pi

# palette
SAND, CREAM, RUST, BRICK, TEAL, NAVY, MOSS, MUST, PINK, LILAC = '#E2BE8C', '#EBDCC0', '#B4532F', '#C65D3C', '#3E7E78', '#2F4858', '#7E8F4A', '#E3B34A', '#E58F86', '#9A86B0'
ROCK, DROCK, WOOD, DWOOD, INK = '#7C7F86', '#565E68', '#8A6A4A', '#5A3520', '#2F2924'
OAK, HONEY, BRASS, COPPER, IRON, TERRA = '#A06C40', '#C08A50', '#E0A93C', '#CC6A3A', '#3C4148', '#CB7350'


# ================================================================ helpers
_c = [0]
def nm(p='q'):
    _c[0] += 1
    return f'{p}{_c[0]}'


def mix(a, b, t):
    A, B = ([int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)] for h in (a, b))
    return '#%02X%02X%02X' % tuple(max(0, min(255, round(x + (y - x) * t))) for x, y in zip(A, B))


def tint(h, r, amt=.10):
    """the same clay, mixed again on another day"""
    t = r.uniform(-amt, amt)
    return mix(mix(h, '#FFF0D0' if t > 0 else '#3A2016', abs(t)), '#C06A3A', r.uniform(0, amt * .5))


def _axes(d, up=(0, 0, 1)):
    z = V(d).normalized(); u = V(up)
    if abs(z.dot(u)) > .96: u = V((0, 1, 0))
    x = u.cross(z).normalized(); y = z.cross(x)
    return Matrix((x, y, z)).transposed()


def beam(a, b, w, t, mat, roll=0, tx=1, ty=1, round_=.3, cuts=4, up=(0, 0, 1), **k):
    """a hewn length of wood or iron from a to b: w across, t thick (thickness points up on a level board)"""
    a, b = V(a), V(b); M = _axes(b - a, up) @ Matrix.Rotation(roll, 3, 'Z')
    return block(nm('beam'), a, (w, t, (b - a).length), mat, tx=tx, ty=ty, rot=tuple(M.to_euler()), round_=round_, cuts=cuts, **k)


def rod(pts, r, mat, seg=9, per=5, **k): return sweep(nm('rod'), pts, r, mat, seg=seg, per=per, **k)
def ball(loc, r, mat, **k): k.setdefault('sub', 3); return ell(nm('ball'), loc, r, mat, **k)
def turned(prof, mat, loc=(0, 0, 0), rot=(0, 0, 0), seg=26, per=4, **k): return lathe(nm('turn'), prof, mat, loc=loc, rot=rot, seg=seg, per=per, **k)
def loop(center, r, thick, mat, rot=(0, 0, 0), n=16, sides=5, wob=.04):
    """a light closed ring: n * sides * 2 triangles"""
    rx, ry = (r, r) if isinstance(r, (int, float)) else r; R = Euler(rot).to_matrix(); bm = bmesh.new(); q = random.Random(nm('lp')); g = []
    for i in range(n):
        a = 2 * PI * i / n; c = V((rx * math.cos(a), ry * math.sin(a), 0)); d = V((math.cos(a) / rx, math.sin(a) / ry, 0)).normalized(); t = thick * (1 + q.uniform(-wob, wob) * 2)
        g.append([bm.verts.new(R @ (c + d * t * math.cos(2 * PI * j / sides) + V((0, 0, t * math.sin(2 * PI * j / sides)))) + V(center)) for j in range(sides)])
    for i in range(n):
        for j in range(sides): bm.faces.new((g[i][j], g[(i + 1) % n][j], g[(i + 1) % n][(j + 1) % sides], g[i][(j + 1) % sides]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = K._finish(nm('loop'), bm, mat, lump=0, dents=0); o['keep'] = 1; return o
def box(loc, size, mat, **k): k.setdefault('cuts', 5); return block(nm('box'), loc, size, mat, **k)


def aim(d):
    """Euler that turns +Z to point along d"""
    return tuple(V((0, 0, 1)).rotation_difference(V(d).normalized()).to_euler())


def disc(loc, d, r, h, mat, bevel=.3, seg=22, **k):
    """a thick coin of clay, starting at loc and growing h along d"""
    b = min(h * bevel, r * .3)
    return turned([(0, 0), (r - b, 0), (r, b), (r, h - b), (r - b, h), (0, h)], mat, loc=loc, rot=aim(d), seg=seg, per=2, **k)


def warp(objs, f):
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
        for v in o.data.vertices: v.co = f(v.co.copy())
        o.data.update()
    return objs


def crook(objs, amp=.002, freq=9, seed=0):
    """lean and sag a whole group together, so nothing is straight but everything still touches"""
    o = V((seed * 3.1 + 7, seed * 1.7, seed * 5.3))
    return warp(objs, lambda p: p + noise.noise_vector(p * freq + o) * amp)


def skin(f, nu, nv, mat, thick=0, closed=False, pick=None, mats=None, keep=None, fin=None):
    """a sheet of clay over f(u, v) -> point, u and v 0..1. thick gives it a back. pick(u, v) -> index into mats."""
    bm = bmesh.new(); g = [[bm.verts.new(V(f(i / nu, j / nv))) for j in range(nv + 1)] for i in range(nu if closed else nu + 1)]; n = len(g)
    for i in range(nu):
        for j in range(nv):
            u, v = (i + .5) / nu, (j + .5) / nv
            if keep and not keep(u, v): continue
            q = bm.faces.new((g[i][j], g[(i + 1) % n][j], g[(i + 1) % n][j + 1], g[i][j + 1]))
            if pick: q.material_index = pick(u, v)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.normal_update()
    if thick: bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=thick); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    k = dict(lump=.0008, dents=0); k.update(fin or {})
    o = K._finish(nm('skin'), bm, mat, **k)
    for m in (mats or [])[1:]: o.data.materials.append(m)
    return o


def relief(f, nu, nv, mat, sub=3, thick=.03, hole=None, back=False, fin=None):
    """a big thumb-pressed wall: an even, light mesh that keeps the shading of a much finer one. The front faces du x dv."""
    hi = skin(f, nu * sub, nv * sub, mat, fin=fin); N = (nv * sub + 1); hv = hi.data.vertices; hn = hi.data.vertex_normals
    P = lambda i, j: hv[i * sub * N + j * sub]; bm = bmesh.new(); g = [[bm.verts.new(P(i, j).co) for j in range(nv + 1)] for i in range(nu + 1)]; nor = {}
    for i in range(nu + 1):
        for j in range(nv + 1): nor[g[i][j]] = hn[i * sub * N + j * sub].vector.copy()
    for i in range(nu):
        for j in range(nv):
            q = (g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1])
            if hole and (sum((v.co for v in q), V()) / 4 - V(hole[0])).length < hole[1]: continue
            bm.faces.new(q)
    if hole:
        dead = [v for v in bm.verts if not v.link_faces]; [nor.pop(v) for v in dead]; bmesh.ops.delete(bm, geom=dead, context='VERTS')
        for v in bm.verts:
            d = v.co - V(hole[0])
            if v.is_boundary and d.length < hole[1] * 1.5: v.co = V(hole[0]) + d.normalized() * hole[1]
        for v in bm.verts:                                                    # even out the first ring round the hole
            if not v.is_boundary and any(e.other_vert(v).is_boundary for e in v.link_edges) and (v.co - V(hole[0])).length < hole[1] * 1.5: v.co = v.co * .5 + sum((e.other_vert(v).co for e in v.link_edges), V()) / len(v.link_edges) * .5
    bm.normal_update(); front = -sum((f.normal for f in bm.faces), V()).normalized() * thick; rim = [e for e in bm.edges if e.is_boundary]
    m = {}
    for e in rim:
        for v in e.verts:
            if v not in m: m[v] = bm.verts.new(v.co + front); nor[m[v]] = None
    for e in rim:
        a, b = e.verts; l = e.link_loops[0]; a, b = (l.vert, l.link_loop_next.vert); bm.faces.new((b, a, m[a], m[b]))
    if back:
        s0 = next(iter(m)); L = [s0]; nxt = {}
        for e in rim: l = e.link_loops[0]; nxt[l.link_loop_next.vert if False else l.vert] = l.link_loop_next.vert
        while nxt[L[-1]] is not s0: L.append(nxt[L[-1]])
        bmesh.ops.triangulate(bm, faces=[bm.faces.new([m[v] for v in L][::-1])])
    bm.normal_update(); bm.verts.index_update(); ns = []
    for v in bm.verts:
        n = nor.get(v); ns.append(tuple(v.normal if n is None else (n if v not in m else (n + v.normal * .8).normalized())))
    me = bpy.data.meshes.new(nm('relief')); bm.to_mesh(me); bm.free(); bpy.data.objects.remove(hi)
    for q in me.polygons: q.use_smooth = True
    me.normals_split_custom_set_from_vertices(ns); o = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(o); me.materials.append(mat); o['keep'] = 1
    return o


def lean(o):
    """keep this piece exactly as built: it is already light. Normals follow the big faces, so flats stay flat and edges stay soft."""
    me = o.data; n = [V() for _ in me.vertices]
    for q in me.polygons:
        for i in q.vertices: n[i] += q.normal * q.area
    me.normals_split_custom_set_from_vertices([tuple(x.normalized()) if x.length > 0 else (0, 0, 1) for x in n]); o['keep'] = 1; return o


def slab(loc, size, mat, nx=1, ny=1, rot=(0, 0, 0), bevel=.004, lump=.0008, sag=0, under=False):
    """a board or tile with a soft edge, 18 triangles when nx = ny = 1. Same placing as block. No underside unless asked."""
    if isinstance(rot, (int, float)): rot = (0, 0, rot)
    R = Euler(rot).to_matrix(); sx, sy, sz = size[0] / 2, size[1] / 2, size[2]; b = min(bevel, sx * .6, sy * .6, sz * .8); bm = bmesh.new(); r = random.Random(nm('sl')); off = V([r.random() * 40 for _ in range(3)])
    def at(x, y, z): p = V((x, y, z)); q = p + noise.noise_vector(p * 22 + off) * lump * 1.6; q.z -= sag * (1 - (x / sx) ** 2); return bm.verts.new(R @ q + V(loc))
    top = [[at((-1 + 2 * i / nx) * (sx - b), (-1 + 2 * j / ny) * (sy - b), sz) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny): bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
    path = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] + [(i, ny) for i in range(nx, 0, -1)] + [(0, j) for j in range(ny, 0, -1)]
    A = [top[i][j] for i, j in path]; rings = [A]
    for z in (sz - b, 0): rings.append([at((-1 + 2 * i / nx) * sx if 0 < i < nx else (sx if i else -sx), (-1 + 2 * j / ny) * sy if 0 < j < ny else (sy if j else -sy), z) for i, j in path])
    for P, Q in zip(rings, rings[1:]):
        for i in range(len(P)): k = (i + 1) % len(P); bm.faces.new((P[k], P[i], Q[i], Q[k]))
    if under: bm.faces.new(rings[-1][::-1])
    bm.normal_update(); return lean(K._finish(nm('slab'), bm, mat, lump=0, dents=0))


def line(pts, r, mat, seg=6, per=2, cap=False, **k):
    """rope, rail or post, as light as it can be: rings are only kept where the line bends or swells. cap rounds the ends off."""
    o = sweep(nm('line'), pts, r, mat, seg=seg, per=per, cap=False, dents=0, **k); o['keep'] = 1; co = [v.co.copy() for v in o.data.vertices]; G = [co[i:i + seg] for i in range(0, len(co), seg)]
    mid = lambda g: sum(g, V()) / seg
    size = lambda g: sum((v - mid(g)).length for v in g) / seg
    C, S = [mid(g) for g in G], [size(g) for g in G]; keep = [0]
    while keep[-1] < len(G) - 1:                                               # the furthest ring that a straight piece can reach
        i = keep[-1]; j = i + 1
        while j + 1 < len(G):
            d = C[j + 1] - C[i]; L = d.length_squared or 1e-12
            if any((C[i] + d * max(0, min(1, (C[m] - C[i]).dot(d) / L)) - C[m]).length > .09 * S[m] + .0003 or abs(S[i] + (S[j + 1] - S[i]) * (C[m] - C[i]).dot(d) / L - S[m]) > .09 * S[m] + .0001 for m in range(i + 1, j + 1)): break
            j += 1
        keep.append(j)
    bm = bmesh.new(); R = [[bm.verts.new(v) for v in G[i]] for i in keep]
    for A, B in zip(R, R[1:]):
        for i in range(seg): bm.faces.new((A[i], A[(i + 1) % seg], B[(i + 1) % seg], B[i]))
    if cap and (C[0] - C[-1]).length > 1e-5:
        for L, c, n, q in ((R[0], C[keep[0]], C[keep[1]], S[0]), (R[-1], C[keep[-1]], C[keep[-2]], S[-1])):
            d = (c - n).normalized()
            if q > .0052:                                                      # thick ends get a proper dome, thin ones a tip
                m = [bm.verts.new(c + (v.co - c) * .62 + d * q * .55) for v in L]
                for i in range(seg): bm.faces.new((L[i], L[(i + 1) % seg], m[(i + 1) % seg], m[i]))
                bm.faces.new(m)
            else:
                t = bm.verts.new(c + d * q * .50)
                for i in range(seg): bm.faces.new((L[i], L[(i + 1) % seg], t))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if not cap: face_away_line(o, C[keep[0]], C[keep[1]])
    for f in o.data.polygons: f.use_smooth = True
    return o


def face_away_line(o, a, b):
    """an open tube has no inside: make sure its skin looks outward"""
    p = o.data.polygons[0]; m = a + (b - a) * max(0, min(1, (p.center - a).dot(b - a) / max(1e-12, (b - a).length_squared)))
    if (p.center - m).dot(p.normal) < 0: o.data.flip_normals()


def knob(loc, r, mat, seg=8, rows=4, rot=(0, 0, 0), lump=.05):
    """a light round bead (48 triangles) that still shades as a ball"""
    if isinstance(r, (int, float)): r = (r,) * 3
    bm = bmesh.new(); R = Euler(rot).to_matrix(); q = random.Random(nm('kn')); ns = []; g = []
    def put(d): bm.verts.new(R @ V([d[i] * r[i] * (1 + q.uniform(-lump, lump)) for i in range(3)]) + V(loc)); ns.append(tuple((R @ V([d[i] / r[i] for i in range(3)])).normalized())); bm.verts.ensure_lookup_table(); return bm.verts[-1]
    for j in range(1, rows): a = PI * j / rows; g.append([put((math.sin(a) * math.cos(2 * PI * (i + .5 * j) / seg), math.sin(a) * math.sin(2 * PI * (i + .5 * j) / seg), math.cos(a))) for i in range(seg)])
    t, b = put((0, 0, 1)), put((0, 0, -1))
    for i in range(seg):
        k = (i + 1) % seg; bm.faces.new((t, g[0][i], g[0][k])); bm.faces.new((b, g[-1][k], g[-1][i]))
        for A, B in zip(g, g[1:]): bm.faces.new((A[i], B[i], B[k], A[k]))
    me = bpy.data.meshes.new(nm('knob')); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for f in me.polygons: f.use_smooth = True
    me.normals_split_custom_set_from_vertices(ns); o = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(o); o['keep'] = 1; return o


def coin(loc, d, r, mat, seg=16):
    """a flat round face looking along d"""
    bm = bmesh.new(); R = V((0, 0, 1)).rotation_difference(V(d).normalized()).to_matrix(); bm.faces.new([bm.verts.new(R @ V((r * math.cos(2 * PI * i / seg), r * math.sin(2 * PI * i / seg), 0)) + V(loc)) for i in range(seg)])
    bm.normal_update(); o = K._finish(nm('coin'), bm, mat, lump=0, dents=0); o['keep'] = 1; return o


def cells(f, nu, nv, mats, base, lift=.002, gap=.12, vgap=None, stagger=.5, skip=None, closed=True, seed=0, lump=.0007, jitter=.25, edge=(.16, .2)):
    """pillowy bricks, patches or slates laid over f(u, v). mats are mixed at random, base is the mortar."""
    r = random.Random(f'cells{seed}'); bm = bmesh.new(); vgap = vgap or gap; order = [[], [], []]; e = 1e-3
    def P(u, v, h):
        p = V(f(u % 1 if closed else u, v)); du = V(f((u + e) % 1 if closed else u + e, v)) - V(f((u - e) % 1 if closed else u - e, v)); dv = V(f(u, min(1, v + e))) - V(f(u, max(0, v - e)))
        n = du.cross(dv); n = n.normalized() if n.length > 1e-12 else V((0, 0, 1)); return p + n * h
    for j in range(nv):
        s = stagger * (j % 2)
        for i in range(nu if closed else nu + (1 if s else 0)):
            a, b = (i - s) / nu, (i + 1 - s) / nu
            if not closed: a, b = max(0, a), min(1, b)
            c, d = j / nv, (j + 1) / nv
            if b - a < 1e-6 or (skip and skip(((a + b) / 2) % 1 if closed else (a + b) / 2, (c + d) / 2)): continue
            ga, gc = gap / nu, vgap / nv; jt = lambda g: g * r.uniform(1 - jitter, 1 + jitter) * .5
            o = [bm.verts.new(P(u, v, 0)) for u, v in ((a, c), (b, c), (b, d), (a, d))]
            A, B, C, D = a + jt(ga), b - jt(ga), c + jt(gc), d - jt(gc); h = lift * r.uniform(.75, 1.25); m = 1 + r.randrange(len(mats))
            q = [bm.verts.new(P(u, v, h * .0)) for u, v in ((A, C), (B, C), (B, D), (A, D))]
            ia, ic = (B - A) * edge[0], (D - C) * edge[1]
            t = [bm.verts.new(P(u, v, h)) for u, v in ((A + ia, C + ic), (B - ia, C + ic), (B - ia, D - ic), (A + ia, D - ic))]
            for x in range(4):
                y = (x + 1) % 4; order[1].append((q[x], q[y], t[y], t[x], m))
            order[0].append((*o, 0)); order[2].append((*t, m))
    for L in order:
        for *vs, m in L: bm.faces.new(vs).material_index = m
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.normal_update()
    o = K._finish(nm('cells'), bm, base, lump=lump, dents=0); o['keep'] = 1
    for m in mats: o.data.materials.append(m)
    return o


def gear(loc, d, r, h, teeth, mat, depth=.16, bevel=.22, hole=0, **k):
    """chunky cog growing h along d from loc"""
    bm = bmesh.new(); b = h * bevel; n = teeth * 6; R = V((0, 0, 1)).rotation_difference(V(d).normalized()).to_matrix(); rr = random.Random(nm('g'))
    ex = [rr.uniform(-.25, .25) for _ in range(teeth)]
    def rad(s):
        t = (s % 6); q = 1 - depth if t in (0, 5) else (1 if t in (2, 3) else 1 - depth * .25); return r * (q + .02 * ex[(s // 6) % teeth])
    prof = [(-1, 0), (-b, 0), (0, b), (0, h - b), (-b, h), (-1, h)]; rings = []
    for off, z in prof:
        rings.append([bm.verts.new(R @ V(((hole if off == -1 else rad(s) + off) * math.cos(2 * PI * s / n), (hole if off == -1 else rad(s) + off) * math.sin(2 * PI * s / n), z)) + V(loc)) for s in range(n)])
    if hole: rings.append(rings[0])
    for A, B in zip(rings, rings[1:]):
        for s in range(n):
            bm.faces.new((A[s], A[(s + 1) % n], B[(s + 1) % n], B[s]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K._finish(nm('gear'), bm, mat, lump=min(.0008, h * .06), dents=2, dent=.0006, **k)


def studs(pts, r, mat, seg=7, flat=.6):
    """many small domes in one piece: rivets, buttons, nails. pts = [(place, direction), ...]"""
    bm = bmesh.new(); rr = random.Random(nm('s'))
    for p, d in pts:
        R = V((0, 0, 1)).rotation_difference(V(d).normalized()).to_matrix(); q = r * rr.uniform(.85, 1.15); g = []
        for a in (-.25, .35, .95):
            g.append([bm.verts.new(R @ V((q * math.cos(a) * math.cos(2 * PI * s / seg), q * math.cos(a) * math.sin(2 * PI * s / seg), q * flat * math.sin(a))) + V(p)) for s in range(seg)])
        for A, B in zip(g, g[1:]):
            for s in range(seg): bm.faces.new((A[s], A[(s + 1) % seg], B[(s + 1) % seg], B[s]))
        bm.faces.new(g[-1])
    bm.normal_update(); return K._finish(nm('studs'), bm, mat, lump=0, dents=0)


def on_circle(n, r, z, a0=0, y=1.0, c=(0, 0)):
    return [((c[0] + r * math.cos(a0 + 2 * PI * i / n), c[1] + r * y * math.sin(a0 + 2 * PI * i / n), z), (math.cos(a0 + 2 * PI * i / n), math.sin(a0 + 2 * PI * i / n), 0)) for i in range(n)]


def cartwheel(center, r, w, spokes, rim, spoke, hub, axis=(1, 0, 0), tyre=None):
    """a cart wheel: fat rim, thumb-rolled spokes"""
    o = [turned([(r * .80, -w * .42), (r * .97, -w * .5), (r, -w * .35), (r, w * .35), (r * .97, w * .5), (r * .80, w * .42), (r * .78, 0), (r * .80, -w * .42)], rim, seg=36, per=2)]
    if tyre: o.append(turned([(r * .985, -w * .40), (r * 1.045, -w * .36), (r * 1.045, w * .36), (r * .985, w * .40)], tyre, seg=36, per=2))
    for i in range(spokes):
        a = 2 * PI * i / spokes + .2; c, s = math.cos(a), math.sin(a); o.append(rod([(c * r * .12, s * r * .12, 0), (c * r * .5, s * r * .5, 0), (c * r * .84, s * r * .84, 0)], [w * .30, w * .22, w * .27], spoke, seg=8, per=3))
    o.append(turned([(0, -w * .8), (r * .13, -w * .8), (r * .19, -w * .4), (r * .20, w * .3), (r * .14, w * .85), (r * .07, w * 1.05), (0, w * 1.1)], hub, seg=18, per=3))
    return move(o, center, aim(axis))


def tuft(loc, n, h, r, mat, seed=0, spread=.6, width=.004, droop=.3):
    """leaves or weed straps growing from one point"""
    q = random.Random(f'tuft{seed}'); o = []
    for i in range(n):
        a = 2 * PI * i / n + q.uniform(-.4, .4); s = spread * q.uniform(.6, 1.2); L = h * q.uniform(.7, 1.15); c, d = math.cos(a), math.sin(a); m = mat[i % len(mat)] if isinstance(mat, list) else mat
        p = V(loc); o.append(sweep(nm('leaf'), [p, p + V((c * s * L * .35, d * s * L * .35, L * .55)), p + V((c * s * L * .8, d * s * L * .8, L * (1 - droop)))], [r * .5, width, width * .35], m, seg=8, per=4, flat=.35))
    return o


def barnacles(pts, r, seed=0, mat=None):
    """small open cones"""
    q = random.Random(f'b{seed}'); o = []; bm = bmesh.new()
    for p, d in pts:
        R = V((0, 0, 1)).rotation_difference(V(d).normalized()).to_matrix(); s = r * q.uniform(.6, 1.3); g = []
        for a, z in ((1, -.2), (.86, .45), (.52, .85), (.36, .8), (.22, .35)): g.append([bm.verts.new(R @ V((s * a * math.cos(2 * PI * i / 7), s * a * math.sin(2 * PI * i / 7), s * z)) + V(p)) for i in range(7)])
        for A, B in zip(g, g[1:]):
            for i in range(7): bm.faces.new((A[i], A[(i + 1) % 7], B[(i + 1) % 7], B[i]))
        bm.faces.new(g[-1])
    bm.normal_update(); return K._finish(nm('barn'), bm, mat or clay('#D9CDB4'), lump=r * .1, dents=0)


# ---------------------------------------------------------------- budget, paint and shade
PAINT = {}                                   # object name -> f(place, colour) -> colour, run after the kit has coloured it
def paint(o, f):
    for q in (o if isinstance(o, (list, tuple)) else [o]): PAINT[q.name] = f
    return o


def heavy(o, w):
    """give a piece more (or less) of the triangle budget"""
    for q in (o if isinstance(o, (list, tuple)) else [o]): q['w'] = w
    return o


def _shrink(o, goal):
    src = o.copy(); src.data = o.data.copy(); bpy.context.collection.objects.link(src)
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = goal / K._tris(o)
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
    for p in o.data.polygons: p.use_smooth = True
    n = o.modifiers.new('n', 'DATA_TRANSFER'); n.object = src; n.use_loop_data = True; n.data_types_loops = {'CUSTOM_NORMAL'}; n.loop_mapping = 'POLYINTERP_NEAREST'
    bpy.ops.object.modifier_apply(modifier='n'); bpy.data.objects.remove(src)


def build(name, parts, tris, ao=.03, parents=None, split=False, dark=.34, ground=True):
    """an Asset whose triangles are shared out exactly: pieces that need fewer hand the rest on"""
    if isinstance(parts, (list, tuple)): parts = {'body': (None, parts)}
    objs = [o for _, L in parts.values() for o in L]; bpy.context.view_layer.update()
    if ground:                                                                # stand it on z = 0
        z = min(v.co.z for o in objs for v in o.data.vertices); move(objs, (0, 0, -z)); parts = {k: (piv and tuple(V(piv) - V((0, 0, z))), L) for k, (piv, L) in parts.items()}
    w = {o.name: (math.sqrt(K._area(o)) + .004) * o.get('w', 1) for o in objs}; free = [o for o in objs if not o.get('keep')]; left = tris - sum(K._tris(o) for o in objs if o.get('keep'))
    for _ in range(12):
        s = sum(w[o.name] for o in free) or 1; done = [o for o in free if K._tris(o) <= max(26, left * w[o.name] / s)]
        if not done: break
        left -= sum(K._tris(o) for o in done)
        free = [o for o in free if o not in done]
    s = sum(w[o.name] for o in free) or 1
    for o in free: _shrink(o, max(26, left * w[o.name] / s))
    if '--why' in sys.argv: print('BUDGET', name, sorted(((K._tris(o), o.name) for o in objs), reverse=True)[:40], len(objs))
    a = Asset(name, parts, tris=10 ** 9, ao=ao, parents=parents); a.split = split
    for o in objs: o['dark'] = dark
    if split:
        for pn, (_, L) in parts.items():
            for o in L: GROUP[o.name] = pn
    return a


GROUP = {}
_color0 = K._color
def _color(o):
    a = _color0(o); f = PAINT.get(o.name)
    if f:
        n = len(o.data.vertices); c = np.empty(n * 4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4)
        for i, v in enumerate(o.data.vertices): c[i, :3] = np.clip(f(v.co, c[i, :3]), 0, 1)
        a.data.foreach_set('color', c.ravel())
    return a


def _bake(objs, dist):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.cycles.use_denoising = False
    if not s.world: s.world = bpy.data.worlds.new('w')
    s.world.light_settings.distance = dist; s.render.bake.target = 'VERTEX_COLORS'; out = {}
    for o in objs: o.data.color_attributes.active_color = o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT')
    for q in bpy.context.selected_objects: q.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.bake(type='AO')
    for o in objs:
        n = len(o.data.vertices); a = np.empty(n * 4, np.float32); o.data.color_attributes['AO'].data.foreach_get('color', a); out[o.name] = np.clip(a.reshape(-1, 4)[:, :1], 0, 1)
        o.data.color_attributes.remove(o.data.color_attributes['AO'])
    return out


def _ao(objs, dist):
    """soft shadow in the creases. Glass and glow neither cast it nor take it. A machine's parts are shaded half alone and half in place, because each is also shown by itself."""
    solid = [o for o in objs if o.data.materials[0]['kind'] == 'clay']; rest = [o for o in objs if o not in solid]
    for o in rest: o.hide_render = True
    A = _bake(solid, dist); gs = {}
    for o in solid: gs.setdefault(GROUP.get(o.name), []).append(o)
    if len(gs) > 1:
        for g, L in gs.items():
            for o in solid: o.hide_render = o not in L
            B = _bake(L, dist); t = .3 if g == 'body' else .45
            for o in L: A[o.name] = A[o.name] * t + B[o.name] * (1 - t)
    for o in objs: o.hide_render = False
    for o in solid:
        n = len(o.data.vertices); c = np.empty(n * 4, np.float32); C = o.data.color_attributes['Col']; C.data.foreach_get('color', c); c = c.reshape(-1, 4)
        d = o.get('dark', .34); k = d + (1 - d) * A[o.name] ** 1.15; warm = np.array([[1.0, .90, .82]]); c[:, :3] *= np.where(k < .98, k * (warm ** (1 - k)), k); C.data.foreach_set('color', c.ravel().astype(np.float32))


K._color, K._ao = _color, _ao


def run(pack, makers):
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    args = [a for a in args if not a.startswith('--')]; bad = [a for a in args if a not in makers]
    if bad: raise SystemExit(f'unknown: {bad}. have: {list(makers)}')
    L = []
    for n in (args or makers):
        _c[0] = 0; nm(n); _c[0] = sum(map(ord, n)) * 1000                    # every model gets its own hand, the same one each time
        L.append(makers[n]())
    export('_' + pack if args else pack, L)


# ================================================================ the room
def homeRoom():
    r = random.Random('homeRoom'); X, Y = .54, .35; o = []
    plaster, trim, dark = clay('#F0D3A2'), clay('#6E452A'), clay('#5B3620')
    WX, WZ, WR = .085, .425, .132                                            # round window
    gable = lambda x: .605 + .10 * (1 - abs(x - .02) / .56)
    lamp = V((-.158, .012, .285))

    def lit(p, c):                                                            # plaster: soft patches of older paint, warmer toward the window and lamp
        t = 1 + .10 * noise.noise(p * 9) + .05 * noise.noise(p * 26); d = max(0, 1 - (p - V((WX, Y, WZ))).length / .34); e = max(0, 1 - (p - lamp).length / .22)
        low = max(0, 1 - max(0, p.z - .15) / .20); c = c * t * (1 - .10 * low); return c * np.array([1 + .16 * d + .14 * e, 1 + .10 * d + .08 * e, 1 - .02 * d])

    # walls -------------------------------------------------------------
    press = dict(lump=.0030, freq=11, dents=70, dent=.0060, dr=.046)
    o.append(paint(relief(lambda u, v: (-X - .02 + u * (2 * X + .04), Y, .142 + v * (gable(-X - .02 + u * (2 * X + .04)) - .142)), 24, 11, plaster, thick=.034, hole=((WX, Y, WZ), WR), fin=press), lit))
    side_top = lambda y: .600 - .085 * max(0, (Y - y) / (2 * Y)) ** 1.3
    for s in (-1, 1):
        rows = 10 if s < 0 else 9; vv = (lambda v: v) if s < 0 else (lambda v, rows=rows: v * rows * .25 if v * rows < 1 else .25 + (v * rows - 1) / (rows - 1) * .75)
        f = lambda u, v, s=s, vv=vv: (s * X, (-Y + u * 2 * Y) * -s, vv(v) * side_top((-Y + u * 2 * Y) * -s)); o.append(paint(relief(f, 11, rows, plaster, thick=.034, back=True, fin=press), lit))

    # floor -------------------------------------------------------------
    y = -Y - .008; k = 0; rows = [.104, .099, .108, .097, .103, .101, .104]
    for j, d in enumerate(rows):
        x = -X; cuts = [[.40], [.70], [.26, .84], [.52], [.36, .78], [.60], [.44]][j]
        for e in cuts + [2 * X]:
            L = -X + e - x; h = tint(['#A8703F', '#99623A', '#B57C48', '#8E5A34'][k % 4], r, .09); k += 1
            o.append(slab((x + L / 2, y + d / 2, -.022 + r.uniform(-.0004, .0003)), (L - .0016, d - .0016, .022), clay(h, .12), nx=max(1, round(L / .22)), rot=r.uniform(-.0015, .0015), bevel=.0042, lump=.0006)); x = -X + e
        y += d
    o.append(slab((0, -Y - .013, -.046), (2 * X + .070, .034, .0448), dark, nx=9, bevel=.006, lump=.0012))
    q = box((0, 0, -.0225), (2 * X, 2 * Y, .004), clay('#3E2618'), cuts=0, round_=0, lump=0, dents=0); q['keep'] = 1; o.append(q)     # dark under the gaps

    # wainscot ----------------------------------------------------------
    teal = [clay(h, .14) for h in ('#3F827B', '#377770', '#468C82', '#3B7C74', '#4C8F80')]; groove = clay('#26524D')
    board = lambda a, b, at, n, seed: o.append(cells(lambda u, v: at(a + u * (b - a), v * .150), n, 1, teal, groove, lift=.0075, gap=.09, vgap=.01, closed=False, stagger=0, seed=seed, edge=(.07, .01), lump=.0005))
    board(-X, X, lambda c, z: (c, Y - .003, z), 17, 1); board(Y - .003, -.066, lambda c, z: (X - .003, c, z), 6, 2); board(-.02, Y - .003, lambda c, z: (-X + .003, c, z), 6, 4)
    cap = clay('#2F625E', .2)
    for a, b in (((-X, Y - .011, .144), (X, Y - .011, .146)), ((X - .011, -.066, .145), (X - .011, Y - .016, .145)), ((-X + .011, 0, .145), (-X + .011, Y - .016, .145))): L = V(b) - V(a); o.append(slab((V(a) + V(b)) / 2, (L.length, .024, .013), cap, nx=max(2, round(L.length / .2)), rot=math.atan2(L.y, L.x), bevel=.005))
    for a, b in (((-X, Y - .013, 0), (X, Y - .013, 0)), ((X - .013, -.066, 0), (X - .013, Y - .016, 0))): L = V(b) - V(a); o.append(slab((V(a) + V(b)) / 2, (L.length, .012, .021), cap, nx=max(2, round(L.length / .2)), rot=math.atan2(L.y, L.x), bevel=.005))

    # window ------------------------------------------------------------
    fr = clay('#7B4C2C', .18)
    q = lathe('winframe', [(WR - .013, .034), (WR - .014, .000), (WR + .000, -.013), (WR + .016, -.012), (WR + .026, .002), (WR + .012, .010)], fr, loc=(WX, Y, WZ), rot=(-PI / 2, 0, 0), seg=30, per=1, lump=.0012, dents=6, dent=.0022, dr=.02); q['keep'] = 1; o.append(q)
    o.append(line([(WX - .004, Y + .014, WZ - WR), (WX + .002, Y + .010, WZ), (WX - .001, Y + .014, WZ + WR)], .0068, fr, seg=7, per=3)); o.append(line([(WX - WR, Y + .014, WZ + .003), (WX, Y + .010, WZ - .002), (WX + WR, Y + .014, WZ + .002)], .0068, fr, seg=7, per=3))
    o.append(slab((WX + .001, Y - .024, WZ - WR - .023), (.262, .052, .016), fr, nx=3, bevel=.005, under=True))              # sill, with small treasures on it
    zs = WZ - WR - .007
    for z, s, h in ((.008, 1, '#8E949B'), (.0225, .68, '#D8C7A6'), (.0330, .46, PINK)): o.append(knob((WX - .088, Y - .028, zs + z), (.0155 * s, .0125 * s, .0098 * s), clay(h, .3), seg=7, rows=3 + (s == 1)))
    q = turned([(0, 0), (.0115, .001), (.0135, .010), (.0115, .021), (.0050, .029), (.0066, .039), (.002, .038)], clay('#4E9A86', .85), loc=(WX + .085, Y - .028, zs), seg=10, per=1); q['keep'] = 1; o.append(q)
    for a in (-.35, .05, .4): o.append(line([(WX + .085, Y - .028, zs + .036), (WX + .085 + a * .016, Y - .028, zs + .055), (WX + .085 + a * .034, Y - .029, zs + .070)], [.0010, .0012, .0036], clay(MUST), seg=5, per=1, cap=True))
    ca, cb, cc, cs = (np.array(K.lin(h)) for h in ('#F3CF95', '#FFE2A4', '#FFF3CF', '#7DBFB4'))
    def dawn(p, c): k = ((p.z - WZ) / WR + .30) / 1.3; return cc + (cb - cc) * min(1, max(0, k) * 2.2) if k < .45 else cb + (ca - cb) * min(1, (k - .45) / .55)
    def strip(z0, z1, n, m, y):                                                # the panes: a low sun over the sea, horizon and all
        zz = [z0 + (z1 - z0) * i / n for i in range(n + 1)]; bm = bmesh.new(); L = []
        for z in zz: w = math.sqrt(max(1e-7, (WR - .006) ** 2 - (z * WR) ** 2)); L.append([bm.verts.new((WX + x * w, y, WZ + z * WR)) for x in (-1, -.5, 0, .5, 1)])
        for A, B in zip(L, L[1:]):
            for i in range(4): bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
        bm.normal_update(); q = K._finish(nm('pane'), bm, m, lump=0, dents=0); q['keep'] = 1; return q
    win = [paint(strip(-.34, .99, 10, glow('#FFE7B6', 1.6), Y + .022), dawn), paint(strip(-.99, -.33, 5, glow('#9CCBBE', 1.6), Y + .0215), lambda p, c: cs * (1 + .30 * noise.noise(V((p.x * 25, 3, p.z * 160))))), coin((WX - .046, Y + .0205, WZ - .010), (0, -1, 0), .021, glow('#FFFBEA', 1.6))]
    for i, (a, w) in enumerate(((-.052, .034), (-.066, .022), (-.080, .028), (-.096, .014))): win.append(slab((WX - .046, Y + .0212, WZ + a), (w, .0036, .0008), glow('#FFF1C9', 1.6), rot=(PI / 2, 0, 0), bevel=.0004, lump=0))

    # the same view after dark: moon, stars, and the light on the water
    na, nb = np.array(K.lin('#1B2F4A')), np.array(K.lin('#3A5A78')); ns = np.array(K.lin('#173A46'))
    wn = [paint(strip(-.34, .99, 6, glow('#22384F', .5), Y + .022), lambda p, c: na + (nb - na) * max(0, 1 - ((p.z - WZ) / WR + .34) / .9)), paint(strip(-.99, -.33, 4, glow('#1B4350', .5), Y + .0215), lambda p, c: ns * (1 + .35 * noise.noise(V((p.x * 25, 3, p.z * 160))))), coin((WX + .048, Y + .0205, WZ + .052), (0, -1, 0), .017, glow('#D9DCC4', .8))]
    for x, z, q in ((-.070, .070, .0022), (-.040, .040, .0016), (-.022, .092, .0018), (-.088, .018, .0015), (.020, .024, .0016), (.090, .010, .0018), (.074, .092, .0014), (.022, .070, .0015)): wn.append(coin((WX + x, Y + .0205, WZ + z), (0, -1, 0), q, glow('#B9C4B4', .8), seg=5))
    for a, w in ((-.054, .034), (-.068, .020), (-.082, .026)): wn.append(slab((WX + .048, Y + .0212, WZ + a), (w, .0032, .0008), glow('#9FB3A6', .8), rot=(PI / 2, 0, 0), bevel=.0004, lump=0))

    # roof timbers, kept close to the back wall so they never cross the view ------------
    o.append(beam((-X, Y - .016, gable(-X) - .012), (.022, Y - .016, gable(.022) - .010), .030, .034, trim, dents=8, cuts=7)); o.append(beam((X, Y - .017, gable(X) - .012), (.016, Y - .017, gable(.016) - .012), .030, .034, trim, dents=8, cuts=7))
    o.append(beam((-X - .01, Y - .020, .594), (X + .01, Y - .020, .588), .036, .030, trim, dents=10, cuts=8))
    for a, b, w in (((.02, .600), (.02, .690), .030), ((-.17, .600), (-.09, .668), .022), ((.21, .600), (.13, .662), .022)): o.append(beam((a[0], Y - .019, a[1]), (b[0], Y - .019, b[1]), w, .024, trim, cuts=3))
    o.append(beam((.02, Y + .02, .698), (.022, Y - .115, .694), .036, .036, dark, ty=.92, tx=.92))
    for s in (-1, 1): o.append(beam((s * (X + .012), Y + .03, .606), (s * (X + .012), -Y - .004, .520), .044, .026, dark, dents=6, cuts=8))
    # cork floats on a line
    pts = [(.250 + .030 * i, Y - .040, .574 - .024 * math.sin(PI * (i % 5) / 5) - .002 * i) for i in range(10)]; o.append(line(pts, .0026, clay('#CDB182'), seg=5, per=1))
    for i, h in zip((1, 3, 4, 6, 8), (RUST, CREAM, MUST, TEAL, RUST)): p = pts[i]; o.append(knob((p[0], p[1] - .002, p[2] - .005), (.0130, .0110, .0100), clay(h, .35), rot=(0, r.uniform(-.4, .4), r.uniform(-.5, .5)), seg=9, rows=5))

    # stairs along the left wall, and the loft ---------------------------
    LZ, LX, LY = .360, -.165, .030; n = 9; sx0, sx1 = -X, -.392; w = sx1 - sx0
    for i in range(n):
        ya = -.335 + i * .0405; z = (i + 1) * LZ / n - .004
        o.append(slab(((sx0 + sx1) / 2 + .002, ya + .018 + r.uniform(-.001, .001), z - .0125), (w, .050, .0135), clay(tint('#B07A48', r, .08), .1), nx=3, rot=(0, r.uniform(-.006, .006), r.uniform(-.008, .008)), bevel=.0042, sag=.0012))
        q = block(nm('riser'), ((sx0 + sx1) / 2, ya + .004, z - LZ / n), (w - .004, .008, LZ / n - .006), clay(tint('#7A4E30', r, .06)), cuts=0, round_=0, lump=0, dents=0); q['keep'] = 1; o.append(q)
    o.append(beam((sx1 + .004, -.352, .006), (sx1 + .004, .040, LZ - .010), .016, .050, trim, dents=8, cuts=8))
    x = -X; j = 0
    while x < LX - .01:                                                       # loft boards run front to back
        w = min(r.uniform(.052, .062), LX + .012 - x); y0 = LY - .012 + r.uniform(-.004, .003); o.append(slab((x + w / 2, (y0 + Y) / 2, LZ - .013), (w - .0014, Y - y0, .0155), clay(tint(['#A8703F', '#B57C48', '#95603A'][j % 3], r, .08), .1), ny=3, bevel=.004)); x += w; j += 1
    q = box(((-X + LX) / 2, (LY + Y) / 2, LZ - .0155), (LX + X, Y - LY, .002), clay('#7A4E30'), cuts=0, round_=0, lump=0, dents=0); q['keep'] = 1; o.append(q)
    o.append(beam((-X, LY + .006, LZ - .034), (LX + .030, LY + .006, LZ - .031), .036, .038, trim, dents=8, cuts=7, tx=.94, ty=.92)); o.append(beam((LX, LY, LZ - .034), (LX, Y, LZ - .032), .032, .036, trim, cuts=6)); o.append(heavy(beam((-.37, LY, LZ - .032), (-.37, Y, LZ - .032), .024, .026, trim), .6))
    o.append(beam((LX - .001, LY + .005, 0), (LX + .001, LY + .006, LZ - .048), .036, .036, trim, tx=.86, ty=.86, dents=7, cuts=6)); o.append(slab((LX, LY + .005, 0), (.050, .050, .018), dark))
    o.append(beam((LX - .010, LY + .006, LZ - .135), (LX - .080, LY + .006, LZ - .050), .020, .020, trim, cuts=2)); o.append(beam((LX, LY + .018, LZ - .135), (LX, LY + .090, LZ - .050), .020, .020, trim, cuts=2))
    rail = clay('#E9D9B8', .15); rope = clay('#C9A56C'); posts = [(-.384, LY + .004), (-.312, LY + .002), (-.240, LY + .003), (LX, LY + .004), (LX, .135), (LX, .240), (LX, Y - .012)]
    for i, (px, py) in enumerate(posts[:-1]): b = r.uniform(-.004, .004); o.append(line([(px, py, LZ - .004), (px + b, py, LZ + .045), (px - b * .4, py, LZ + .092)], [.0080, .0066, .0074], rail, seg=7)); o.append(knob((px - b * .4, py, LZ + .099), .0104, clay(RUST, .4), seg=7, rows=3))
    for z, s in ((.082, .012), (.044, .014)):
        L = []
        for A, B in zip(posts, posts[1:]): L += [(*A, LZ + z), ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2, LZ + z - s)]
        o.append(line(L + [(*posts[-1], LZ + z)], .0036, rope, seg=5, per=1))
    sp = [(sx1 + .004, -.322, .030, .098), (sx1 + .004, -.155, .186, .094), (sx1 + .004, LY + .004, LZ - .004, .096)]           # rope hand rail up the stairs
    for x, yy, z, h in sp[:2]: o.append(line([(x, yy, z), (x + .002, yy, z + h * .5), (x, yy, z + h)], [.0085, .0068, .0078], rail, seg=7)); o.append(knob((x, yy, z + h + .008), .0112, clay(RUST, .4), seg=7, rows=3))
    L = []
    for A, B in zip(sp, sp[1:]): L += [(A[0], A[1], A[2] + A[3] - .012), (A[0], (A[1] + B[1]) / 2, (A[2] + A[3] + B[2] + B[3]) / 2 - .034)]
    o.append(line(L + [(sp[2][0], sp[2][1], sp[2][2] + sp[2][3] - .012)], .0042, rope, seg=5, per=3))
    # under the stairs: a crate and a sack
    o.append(slab((-.468, .100, 0), (.084, .070, .056), clay('#9B7148'), rot=.12)); o.append(slab((-.468, .062, .020), (.092, .006, .014), clay('#7A5436'), rot=.12, bevel=.002))
    o.append(knob((-.470, .102, .082), (.034, .029, .032), clay('#C9AF82'), rows=5)); o.append(knob((-.468, .100, .119), (.013, .012, .010), clay('#BDA071'), seg=7, rows=3)); o.append(knob((-.469, .101, .110), (.010, .010, .004), clay(RUST), seg=7, rows=3))
    # up in the loft: books
    for i, (w, h, c) in enumerate(((.044, .010, RUST), (.040, .009, TEAL), (.036, .010, MUST))): o.append(slab((-.500, .318, LZ + .002 + i * .0098), (w, .032, h), clay(c, .2), rot=r.uniform(-.25, .25), bevel=.002))
    # a lantern on the corner of the loft
    L = lamp; ly = L.y - .014; iron = clay(IRON, .45); o.append(line([(L.x + .022, L.y + .006, .318), (L.x + .010, L.y - .010, .331), (L.x, L.y - .014, .322)], .0032, iron, seg=6, per=3))
    for pr in ([(0, 0), (.018, 0), (.0185, .006), (.012, .009), (0, .009)], [(0, .029), (.020, .028), (.0125, .038), (.004, .043), (0, .044)]): q = turned(pr, iron, loc=(L.x, ly, L.z - .030), seg=11, per=1); q['keep'] = 1; o.append(q)
    q = loop((L.x, ly, L.z + .020), .0066, .0020, iron, rot=(PI / 2, 0, 0), n=9, sides=4); o.append(q)
    for a in range(4): c, s = math.cos(a * PI / 2 + .6) * .0150, math.sin(a * PI / 2 + .6) * .0150; o.append(line([(L.x + c, ly + s, L.z - .026), (L.x + c, ly + s, L.z + .001)], .0018, iron, seg=5, per=1))
    glo = [knob((L.x, ly, L.z - .011), (.0120, .0120, .0140), glow('#FFC36B', 2.2), lump=0)]

    # right wall: the blue door, pegs, a yellow oilskin, boots -----------
    x = X - .004; y0, y1, dh = -.236, -.092, .292
    o.append(cells(lambda u, v: (X - .010, y1 + u * (y0 - y1), .004 + v * dh), 4, 1, [clay(h, .2) for h in ('#3F6F92', '#4A80A3', '#3A6687')], clay('#274A63'), lift=.008, gap=.09, vgap=.01, closed=False, stagger=0, seed=9, edge=(.08, .01)))
    for z in (.060, .225): o.append(beam((x - .018, y0 + .006, z), (x - .018, y1 - .006, z + .004), .010, .024, clay('#345E7E', .2), up=(1, 0, 0), roll=PI / 2, cuts=3))
    o.append(beam((x - .005, y0 - .013, 0), (x - .005, y0 - .010, dh + .012), .030, .026, trim)); o.append(beam((x - .005, y1 + .013, 0), (x - .005, y1 + .011, dh + .012), .030, .026, trim)); o.append(beam((x - .006, y0 - .032, dh + .018), (x - .006, y1 + .030, dh + .022), .034, .026, trim))
    o.append(knob((x - .027, y0 + .022, .145), .0092, clay(BRASS, .75))); o.append(slab((X - .066, (y0 + y1) / 2, 0), (.088, .130, .007), clay('#B98A4E'), bevel=.006, ny=2))
    o.append(beam((x - .010, -.055, .300), (x - .010, .100, .304), .012, .022, trim, up=(1, 0, 0), roll=PI / 2, cuts=3))
    for yy in (-.036, .022, .080): o.append(line([(x - .012, yy, .302), (x - .026, yy, .300), (x - .031, yy, .310)], .0042, clay(BRASS, .5), seg=6, cap=True, per=1))
    coat = clay('#E2AC3B', .4)
    def oil(u, v):
        a = 2 * PI * u; w = .022 + .024 * v ** .8 + .004 * math.sin(a * 5 + 1) * v; return (x - .024 - math.cos(a) * w * .50 + .004 * v, -.036 + math.sin(a) * w * 1.05, .306 - .150 * v)
    o.append(heavy(skin(oil, 26, 10, coat, thick=.004, closed=True, fin=dict(lump=.0016, dents=3, dent=.002, dr=.02)), 1.6)); o.append(knob((x - .026, -.036, .298), (.020, .026, .017), coat))
    for s in (-1, 1): o.append(line([(x - .026, -.036 + s * .020, .290), (x - .034, -.036 + s * .046, .250), (x - .036, -.036 + s * .050, .205)], [.0125, .0125, .0118], coat, seg=7, per=2))
    for a, b, c in ((.022, .014, .018),): o.append(line([(x - .030, a, .306), (x - .036, b, .262), (x - .033, c, .200 if a < .023 else .232)], [.0085, .0092, .0082], clay(RUST), flat=.6, seg=6, per=2, cap=True))
    o.append(line([(x - .028 - .003 * math.sin(i * 1.7), .080 + (.029 + .003 * (i // 9)) * math.sin(i * 2 * PI / 8), .272 + .030 * math.cos(i * 2 * PI / 8)) for i in range(17)], .0074, clay('#D1B07A'), seg=5, per=1))
    for s, t in ((-.030, .2), (.004, -.25)):
        o.append(line([(X - .040, s - .020, .050), (X - .042, s - .020, .016), (X - .062, s - .020 + t * .02, .011)], [.0118, .0122, .0118], clay('#38504E', .45), seg=8, per=2, cap=True)); o.append(line([(X - .040, s - .020, .046), (X - .040, s - .020, .053)], .0134, clay(MUST, .3), seg=9, per=1))
    # a few bricks where the plaster has come away
    o.append(cells(lambda u, v: (-.128 + u * .078, Y - .0035, .498 + v * .064), 2, 4, [clay('#C0674A'), clay('#B4583C'), clay('#CD7B58')], clay('#D9BE93'), lift=.0045, gap=.14, vgap=.24, closed=False, seed=4, skip=lambda u, v: (u < .3 and v > .7) or (u > .8 and v < .3)))
    # how high the keeper has grown, one notch a birthday
    for i, z in enumerate((.182, .196, .207, .216, .222)): o.append(slab((-.140, Y - .002, z), (.015 + .004 * (i % 2), .0034, .0030), clay(RUST), rot=(PI / 2, 0, 0), bevel=.001))
    crook(o + win + wn + glo, .0032, 5.5, 3)
    return build('homeRoom', {'body': (None, o), 'window_day': ((WX, Y, WZ), win), 'window_night': ((WX, Y, WZ), wn), 'lamp': ((L.x, ly, L.z + .024), glo)}, 8000, ao=.06, dark=.44, ground=False)



# ================================================================ small helpers for furniture
def spun(prof, mat, loc=(0, 0, 0), rot=(0, 0, 0), seg=18, per=1, **k):
    """a turned form at exactly the triangles it is built with"""
    o = turned(prof, mat, loc=loc, rot=rot, seg=seg, per=per, **k); o['keep'] = 1; return o


def face_away(o, c, inward=False):
    """make a loose sheet show its outer (or inner) side"""
    bm = bmesh.new(); bm.from_mesh(o.data); c = V(c); bm.normal_update()
    if (sum((f.calc_center_median() - c).normalized().dot(f.normal) for f in bm.faces) < 0) != inward: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    for f in o.data.polygons: f.use_smooth = True
    return o


def candle(loc, h, r, tilt=0, power=2.4, seed=0, seg=12, face=(0, -1, 0)):
    """a flame with a pale heart: one drop of light, painted from cream at the wick to orange at the edge"""
    L = V(loc); f = V(face); sd = f.cross(V((0, 0, 1)))
    def surf(u, v):
        a = 2 * PI * u; q = r * (math.sin(PI * min(1, .10 + .90 * v ** .62)) ** .85) * (1 - .30 * v) + .0002; w = h * .10 * math.sin(v * 3.4 + seed) * v + tilt * v * v * h; return L + V((q * math.cos(a) + w * sd.x, q * math.sin(a) + w * sd.y, h * v))
    o = skin(surf, seg, 8, glow('#FF9632', power), closed=True, fin=dict(lump=.0003, dents=0)); face_away(o, L + V((0, 0, h * .4))); o['keep'] = 1; cols = [np.array(K.lin(c)) for c in ('#FFF4CE', '#FFD465', '#FF9A33', '#F2641F')]
    def ink(p, c):
        t = (p.z - L.z) / h; e = V((p.x - L.x, p.y - L.y, 0)); k = max(0, min(2.999, t * 3.1 - .25 + (.35 if (p.z - L.z) < h * .02 else 0))); i = int(k); return cols[i] + (cols[i + 1] - cols[i]) * (k - i)
    return paint(o, ink)


def leg(a, b, w, mat, **k): k.setdefault('tx', .8); return beam(a, b, w, w, mat, ty=k['tx'], cuts=3, **k)


# ================================================================ the pottery
def wheel():
    r = random.Random('wheel'); o = []; top = .086; oak = lambda: clay(tint('#A8713F', r, .09), .1); dk = clay('#6E452A')
    y = -.092
    for d in (.060, .066, .058): o.append(box((r.uniform(-.003, .003), y + d / 2, top - .017), (.310 + r.uniform(-.006, .006), d - .0015, .017), oak(), rot=r.uniform(-.006, .006), dents=5, dent=.0016, dr=.016, cuts=6)); y += d
    for sx in (-1, 1):
        for sy in (-1, 1): o.append(leg((sx * .128, sy * .074, 0), (sx * .116, sy * .064, top - .016), .027, dk, tx=1.0, dents=3))
        o.append(beam((sx * .121, -.074, .030), (sx * .121, .074, .032), .015, .017, dk, cuts=3))
    o.append(beam((-.124, .066, .058), (.124, .066, .060), .014, .020, dk, cuts=3)); o.append(beam((-.124, -.068, .066), (.124, -.068, .064), .012, .016, dk, cuts=3))
    wood = clay('#7D5231', .1); o.append(spun([(.0705, top - .002), (.0725, top + .0095), (.080, top + .0118), (.0865, top + .006), (.087, top - .003)], wood, seg=32, dents=8, dent=.0014))
    # clay waiting on the left, slip bowl, sponge and tools on the right
    for i, (x, yy, q, h) in enumerate(((-.122, -.052, .0190, TERRA), (-.110, -.018, .0150, '#D07F5C'), (-.130, -.014, .0135, TERRA))): o.append(knob((x, yy, top + q * .82), (q, q * .95, q * .86), clay(h, .25), seg=11, rows=6, lump=.035))
    o.append(spun([(0, .000), (.013, .000), (.022, .010), (.0265, .021), (.0245, .0215), (.019, .013), (0, .010)], clay('#4F7F9E', .7), loc=(.118, -.040, top), seg=18, per=1)); o.append(spun([(0, .0155), (.0205, .0145)][::-1], clay('#C98A68', .8), loc=(.118, -.040, top), seg=14))
    o.append(ell(nm('sponge'), (.120, .012, top + .009), (.017, .013, .009), clay('#E6B84E'), power=.7, sub=3, lump=.0016))
    o.append(line([(.090, -.078, top + .004), (.128, -.082, top + .004)], [.0034, .0026], clay('#C99A62'), cap=True)); o.append(line([(.094, -.070, top + .004), (.134, -.073, top + .004)], [.0024, .0034], clay(DWOOD), cap=True))
    # stool behind: the keeper sits facing us
    Y0 = .150
    for a in (.5, 2.6, 4.7): o.append(leg((.032 * math.cos(a), Y0 + .032 * math.sin(a), 0), (.018 * math.cos(a), Y0 + .018 * math.sin(a), .048), .013, dk))
    o.append(turned([(0, .044), (.030, .044), (.036, .050), (.035, .057), (.020, .0585), (0, .056)], clay('#B9793F', .15), loc=(0, Y0, 0), dents=4))
    # the part that spins: head, spindle, fly wheel
    slate = clay('#5E7C88', .25); d = [spun([(.050, .004), (.0615, .007), (.0630, .0125), (.0590, .0165), (.047, .0160), (.042, .0176), (.037, .0160), (.022, .0162), (.018, .0176), (.014, .0162), (0, .0166)], slate, loc=(0, 0, top - .002), seg=30, dents=3, dent=.0007, lump=.0006)]
    d.append(line([(.034 * math.cos(a), .034 * math.sin(a), top + .0140) for a in (.2, .6, 1.0, 1.4, 1.8, 2.1)], [.0030, .0056, .0062, .0050, .0036, .0016], clay('#B9745A', .6), seg=6, per=2, flat=.42, cap=True))   # a wet smear, so the turning shows
    d.append(line([(0, 0, .012), (0, 0, top + .006)], .0085, clay(IRON, .4), seg=9, per=1)); fly = spun([(.060, .013), (.071, .018), (.0715, .030), (.065, .0345), (.020, .034), (.014, .044), (0, .044)], clay('#8C8478'), seg=22, dents=8); d.append(fly)
    d.append(studs([((.053 * math.cos(a), .053 * math.sin(a), .0335), (0, 0, 1)) for a in (0, 1.57, 3.14, 4.71)], .008, clay(MUST, .3), seg=8))
    # treadle
    P = (.094, .070, .014); ped = [beam(P, (.094, -.040, .020), .034, .010, clay(RUST, .2), dents=3), beam((.070, .070, .010), (.118, .070, .012), .012, .012, clay(IRON, .4), cuts=2), line([(.094, -.020, .022), (.082, -.012, .050), (.030, -.004, .050)], .0034, clay(IRON, .4), seg=6)]
    ped += [beam((.080, -.026 + i * .014, .0255), (.108, -.026 + i * .014, .0258), .005, .0035, clay('#8E3F23'), cuts=1) for i in range(3)]
    crook(o + d[1:3] + ped, .0014, 12, 2)
    return build('wheel', {'body': (None, o), 'disc': ((0, 0, top), d), 'pedal': (P, ped)}, 1800, ao=.03)


def _kiln(name, prof, bricks, mortar, band, doorc, courses, around, chim, extra, seed):
    r = random.Random(name); o = []; Rz = lambda z: next((a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(prof, prof[1:]) if a[1] <= z <= b[1]), prof[-1][0]); z0, z1 = prof[0][1], prof[-1][1]
    sm = lambda z: (Rz(max(z0, z - .012)) + Rz(z) * 2 + Rz(min(z1, z + .012))) / 4
    DW, DZ, DA = .042, .040, .100; F = -(sm(.09) + .012)                       # doorway: half width, sill, spring of the arch
    top = DA + DW
    def f(u, v): z = z0 + (z1 - z0) * v; a = 2 * PI * u; q = sm(z); return (q * math.cos(a), q * math.sin(a), z)
    def gone(u, v): p = V(f(u, v)); return p.y < 0 and abs(p.x) < DW + .006 and DZ - .008 < p.z < top + .004
    o.append(cells(f, around, courses, [clay(h, .08) for h in bricks], clay(mortar), lift=.0062, gap=.12, vgap=.20, seed=seed, skip=gone, lump=.0012))
    zc, zt, rc = chim; g = lambda u, v: ((rc + .006 * (1 - v) ** 2) * math.cos(2 * PI * u), (rc + .006 * (1 - v) ** 2) * math.sin(2 * PI * u), zc + (zt - zc) * v)
    o.append(cells(g, 6, 4, [clay(h, .08) for h in bricks], clay(mortar), lift=.0045, gap=.13, vgap=.20, seed=seed + 1, lump=.0010))
    o.append(spun([(rc - .002, zt - .004), (rc + .010, zt), (rc + .012, zt + .008), (rc + .007, zt + .013), (rc - .006, zt + .011), (rc - .008, zt - .004)], clay(mix(bricks[0], '#3A2016', .35)), seg=16)); o.append(coin((0, 0, zt), (0, 0, 1), rc, clay('#241511')))
    o.append(spun([(prof[0][0] + .017, 0), (prof[0][0] + .021, .009), (prof[0][0] + .015, .021), (prof[0][0] - .006, .024)], clay('#7F7A74'), seg=24, dents=12, dent=.0026))
    for z in band[1:]:
        q = sm(z) + .0062; o.append(spun([(q - .002, z - .006), (q + .004, z - .0052), (q + .004, z + .0052), (q - .002, z + .006)], clay(band[0], .4), seg=22)); o.append(slab((q * math.cos(-.9), q * math.sin(-.9), z - .006), (.010, .014, .012), clay(band[0], .4), rot=-.9))
    # the arch of the doorway, brick by brick
    path = [(-DW - .009, DZ + .012 + i * .0195, 0) for i in range(3)] + [(-(DW + .009) * math.cos(a), DA + (DW + .009) * math.sin(a), a) for a in [PI * (i + .5) / 7 for i in range(7)]] + [(DW + .009, DZ + .012 + (2 - i) * .0195, PI) for i in range(3)]
    for i, (x, z, a) in enumerate(path): o.append(slab(V((x, F + .034, z)), (.0185, .0178 if 2 < i < 10 else .0182, .040 + r.uniform(-.001, .003)), clay(tint(bricks[i % len(bricks)], r, .10), .08), rot=(PI / 2, a, 0), bevel=.0045))
    AR = [(-DW, DZ - .01), (-DW, DZ + .03)] + [(-DW * math.cos(PI * i / 8), DA + DW * math.sin(PI * i / 8)) for i in range(9)] + [(DW, DZ + .03), (DW, DZ - .01)]
    def jamb(u, v): i = round(u * 12); x, z = AR[i]; c = V((x, 0, z)) - V((0, 0, min(z, DA))); return V((x, F + .031 + .010 * v, z)) + c.normalized() * (.027 * v)
    q = face_away(skin(jamb, 12, 1, clay(mortar), fin=dict(lump=0)), (0, 5, .09)); q['keep'] = 1; o.append(q)
    o.append(box((0, F + .014, DZ - .018), (2 * DW + .044, .050, .018), clay('#8B857D'), dents=3))
    # dark firebox with a flat floor for the pot
    n = lambda u, v: (DW * 1.04 * math.cos(2 * PI * u) * math.cos(v * PI / 2) ** .5, F + .028 + .085 * math.sin(v * PI / 2), .088 + .060 * math.sin(2 * PI * u) * math.cos(v * PI / 2) ** .5)
    q = face_away(skin(n, 12, 3, clay('#4A2A1C'), closed=True, fin=dict(lump=.0010)), (0, F + .03, .088), inward=True); q['keep'] = 1; o.append(q); o.append(slab((0, F + .062, DZ - .012), (DW * 2, .092, .012), clay('#6B4433')))
    # fire
    fire = [candle((x, F + y, DZ), h, w, t, 2.2, i, 9) for i, (x, y, h, w, t) in enumerate(((-.0200, .093, .054, .0130, .12), (.003, .096, .074, .0170, -.07), (.0225, .092, .048, .0120, .14), (-.009, .076, .034, .0085, -.18), (.012, .075, .030, .0080, .2)))]
    fire += [knob((x, F + .072 + .012 * (i % 2), DZ + .003), (.0085, .007, .0055), glow('#FF6A24', 1.8), seg=7, rows=3, lump=.15) for i, x in enumerate((-.028, -.013, .002, .016, .030))]
    # iron door, hung on the left
    hx = -DW - .001; dy = F - .012; dm, dk = clay(doorc, .35), clay(IRON, .4); door = []
    fr = [(hx + .004, dy, DZ + .004), (hx + .004, dy, DA)] + [(-(DW - .003) * math.cos(a), dy, DA + (DW - .003) * math.sin(a)) for a in [PI * i / 6 for i in range(1, 6)]] + [(-hx - .004, dy, DA), (-hx - .004, dy, DZ + .004)]; door.append(line(fr, .0058, dm, seg=7, per=1, cap=True)); door.append(line([fr[-1], fr[0]], .0058, dm, seg=7, per=1))
    for i in range(5):
        x = -.031 + i * .0155; h = DA + math.sqrt(max(0, (DW - .005) ** 2 - x * x)); door.append(slab((x, dy + .003, DZ + .004), (.0118, .006, h - DZ - .006), dm, bevel=.002, ny=1))
    for z in (DZ + .020, DA + .006): door.append(beam((hx - .008, dy - .004, z), (.030, dy - .004, z), .0075, .010, dk, up=(0, 1, 0), roll=PI / 2, cuts=2)); door.append(knob((hx - .006, dy - .002, z), (.0055, .0055, .0085), dk, seg=7, rows=3))
    door.append(line([(.030, dy - .003, .078), (.030, dy - .014, .080), (.030, dy - .014, .098), (.030, dy - .003, .100)], .0034, clay(BRASS, .6), per=2, cap=True))
    extra(o, r, F, sm); crook(o + door + fire, .0016, 10, seed)
    return build(name, {'body': (None, o), 'door': ((hx, dy, DZ), door), 'fire': ((0, F + .06, DZ), fire)}, 1800, ao=.03, dark=.38)


def kiln():
    def extra(o, r, F, sm):                                                    # firewood by the door
        for x, y, z, L, a in ((.118, -.086, .011, .052, .12), (.136, -.078, .011, .050, -.08), (.127, -.083, .029, .050, .05)):
            d = V((math.sin(a), -math.cos(a), 0)); c = V((x, y, z)); o.append(line([c - d * L / 2, c + d * L / 2], [.0112, .0106], clay(tint('#8A5A36', r, .1)), seg=8, per=1, cap=True)); o.append(coin(c + d * (L / 2 + .0062), d, .0068, clay('#D9B07A'), seg=8))
    return _kiln('kiln', [(.104, .018), (.114, .060), (.113, .100), (.100, .140), (.074, .176), (.050, .205), (.040, .222)], ['#C0603E', '#B24F31', '#CE7450', '#A8482D', '#D08560'], '#D8BE98', [('#4A4F55'), .160], '#3E7E78', 7, 11, (.216, .290, .034), extra, 3)


def kilnB():
    def extra(o, r, F, sm):                                                    # tongs on a peg, and three little test tiles on the shoulder
        o.append(line([(-.074, -.043, .126), (-.110, -.063, .131)], .0046, clay(DWOOD), cap=True)); 
        for s in (-1, 1): o.append(line([(-.106 + s * .002, -.066, .134), (-.108 + s * .007, -.068, .095), (-.107 + s * .003, -.067, .052)], .0028, clay(IRON, .4), cap=True))
        for i, h in enumerate((MUST, TEAL, PINK)): a = -.75 + i * .33; q = sm(.176) + .002; o.append(slab((q * math.cos(a), q * math.sin(a), .176), (.004, .014, .020), clay(h, .85), rot=(0, -.35, a), bevel=.0015))
    return _kiln('kilnB', [(.094, .018), (.100, .060), (.100, .110), (.094, .145), (.076, .180), (.048, .206), (.034, .220)], ['#DDB08C', '#D29B78', '#E8C4A2', '#C98E6C', '#E2A98C'], '#F0E0C0', [('#9C5A34'), .158, .030], '#B4532F', 7, 10, (.212, .345, .028), extra, 8)


def _glassbox(w, d, z0, z1, rad, mat, t=.0035):
    """four glass walls with round corners, open on top"""
    hx, hy = w / 2 - rad, d / 2 - rad; P = []
    for cx, cy, a0 in ((hx, hy, 0), (-hx, hy, PI / 2), (-hx, -hy, PI), (hx, -hy, 1.5 * PI)): P += [(cx, cy, a0 + PI / 2 * i / 4) for i in range(5)]
    def f(off):
        def g(u, v): i = round(u * 20) % 20; cx, cy, a = P[i]; return (cx + (rad + off) * math.cos(a), cy + (rad + off) * math.sin(a), z0 + (z1 - z0) * v)
        return g
    A = face_away(skin(f(0), 20, 2, mat, closed=True, fin=dict(lump=.0004)), (0, 0, (z0 + z1) / 2)); B = face_away(skin(f(-t), 20, 1, mat, closed=True, fin=dict(lump=0)), (0, 0, (z0 + z1) / 2), inward=True)
    rim = line([f(-t / 2)(i / 20, 1) for i in range(21)], .0030, mat, seg=6, per=1); A['keep'] = B['keep'] = 1; return [A, B, rim]


def _sand(w, d, z, h, r, round_=False):
    """a low bed of sand with a ripple in it"""
    def f(u, v):
        x, y = u * 2 - 1, v * 2 - 1
        if round_: q = max(abs(x), abs(y)); l = math.hypot(x, y) or 1; x, y = x / l * q, y / l * q
        e = max(abs(x), abs(y)) if not round_ else math.hypot(x, y); return (x * w / 2, y * d / 2, z + h * (.78 + .30 * noise.noise(V((x * 2.2, y * 2.2, 5))) + .06 * math.sin(x * 9 + y * 4)) if e < .99 else z + h * .55)
    o = skin(f, 12, 8, clay('#E6C78E'), fin=dict(lump=.0008)); o['keep'] = 1; return o


def tank():
    r = random.Random('tank'); o = []; w, d, st = .200, .130, .088; dk = clay('#6E452A')
    for sx in (-1, 1):
        for sy in (-1, 1): o.append(leg((sx * (w / 2 - .006), sy * (d / 2 - .008), 0), (sx * (w / 2 - .014), sy * (d / 2 - .014), st - .012), .022, dk, tx=1.05, dents=3))
        o.append(beam((sx * (w / 2 - .011), -d / 2 + .012, .030), (sx * (w / 2 - .011), d / 2 - .012, .030), .012, .013, dk, cuts=2))
    o.append(beam((-w / 2 + .010, 0, .030), (w / 2 - .010, 0, .031), .014, .013, dk, cuts=3)); o.append(beam((-w / 2 + .012, -d / 2 + .010, st - .024), (w / 2 - .012, -d / 2 + .010, st - .023), .009, .020, clay(TEAL, .15), cuts=4))
    for i, y in enumerate((-.049, 0, .049)): o.append(box((0, y, st - .014), (w + .018, .0475, .015), clay(tint('#A8713F', r, .09), .1), rot=r.uniform(-.006, .006), dents=3, cuts=5))
    b = st + .001; o.append(slab((0, 0, b), (w - .004, d - .004, .006), clay('#D3AE74'))); o.append(_sand(w - .010, d - .010, b + .004, .014, r))
    o.append(ell(nm('peb'), (.052, .020, b + .024), (.024, .018, .015), clay('#7F858C', .35), dents=3)); o.append(knob((.026, .030, b + .020), (.011, .009, .008), clay('#D9A08C', .35))); o.append(knob((-.066, -.026, b + .018), (.007, .006, .005), clay('#F0E4CC', .4), seg=7, rows=3))
    o += [q for i, x in enumerate((-.070, -.058, -.064)) for q in [line([(x, .034 - i * .006, b + .014), (x + .006, .034 - i * .006, b + .040), (x - .004 + i * .004, .032 - i * .006, b + .062 - i * .012)], [.0030, .0042, .0014], clay('#6F9A4E', .4), seg=5, flat=.5, cap=True)]]
    g = _glassbox(w, d, b, b + .130, .012, glass('#D6F1EA')); crook(o + g, .0010, 10, 4)
    return build('tank', o + g, 1500, ao=.03)


def tankTall():
    r = random.Random('tankTall'); o = []; R0, st, H = .062, .058, .185; dk = clay('#6E452A')
    for i in range(3): a = PI / 2 + i * 2 * PI / 3 + .3; o.append(leg((.064 * math.cos(a), .064 * math.sin(a), 0), (.048 * math.cos(a), .048 * math.sin(a), st - .008), .020, dk, tx=1.1, up=(math.cos(a), math.sin(a), 0), dents=2))
    o.append(turned([(0, st - .012), (.066, st - .012), (.073, st - .006), (.072, st + .003), (.066, st + .006), (0, st + .006)], clay('#A8713F', .1), seg=28, dents=6)); b = st + .006; brass = clay(BRASS, .6)
    o.append(spun([(R0 - .003, b), (R0 + .005, b), (R0 + .006, b + .010), (R0 - .001, b + .012)], brass, seg=24)); o.append(spun([(R0 - .006, b + H - .003), (R0 + .004, b + H - .004), (R0 + .005, b + H + .005), (R0 - .005, b + H + .006), (R0 - .006, b + H - .003)], brass, seg=24))
    o.append(_sand(R0 * 1.92, R0 * 1.92, b + .001, .018, r, True)); o.append(ell(nm('peb'), (.020, .012, b + .024), (.020, .016, .013), clay('#8B7F88', .35), dents=3)); o.append(knob((-.024, -.016, b + .018), (.009, .008, .006), clay('#F0E4CC', .35)))
    G = glass('#D6F1EA'); A = face_away(skin(lambda u, v: (R0 * (1 + .012 * math.sin(v * 3)) * math.cos(2 * PI * u), R0 * (1 + .012 * math.sin(v * 3)) * math.sin(2 * PI * u), b + .004 + H * v), 22, 3, G, closed=True, fin=dict(lump=.0004)), (0, 0, b + H / 2)); B = face_away(skin(lambda u, v: ((R0 - .0035) * math.cos(2 * PI * u), (R0 - .0035) * math.sin(2 * PI * u), b + .004 + H * v), 22, 1, G, closed=True, fin=dict(lump=0)), (0, 0, b + H / 2), inward=True); A['keep'] = B['keep'] = 1
    crook(o + [A, B], .0010, 10, 6); return build('tankTall', o + [A, B], 1100, ao=.03)


def shelfWide():
    r = random.Random('shelfWide'); o = []; dk = clay('#6E452A')
    for x in (-.145, .150): o.append(beam((x, .034, 0), (x + .002, .034, .300), .024, .012, dk, dents=5, cuts=6))
    for i, z in enumerate((.040, .150, .260)):
        o.append(box((r.uniform(-.003, .003), -.002, z - .015), (.400 + r.uniform(-.008, .004), .080, .015), clay(tint(['#A8713F', '#B57C48', '#9A6339'][i], r, .06), .12), rot=(r.uniform(-.004, .004), r.uniform(-.007, .007), r.uniform(-.006, .006)), dents=9, dent=.0018, dr=.016, cuts=7))
        for x in (-.145, .150): o.append(line([(x, .030, z - .046), (x, .012, z - .036), (x, -.012, z - .018)], [.0060, .0072, .0056], dk, seg=7, per=2, cap=True))
    crook(o, .0022, 7, 5); return build('shelfWide', o, 900, ao=.03)


def shelfSmall():
    r = random.Random('shelfSmall'); o = []; pt = clay('#B9583A', .2)
    for s in (-1, 1):
        o.append(box((s * .092, .002, .012), (.012, .062, .142), pt, dents=4, ty=.86)); o.append(knob((s * .092, .002, .160), (.0085, .010, .0085), clay(MUST, .4), seg=10, rows=6))
    for z in (.060, .124): o.append(box((0, -.001, z - .012), (.176, .066, .012), clay(tint('#B57C48', r, .07), .12), rot=(0, r.uniform(-.01, .01), 0), dents=5))
    o.append(beam((-.088, .028, .026), (.088, .028, .028), .009, .022, clay('#8E4128', .15), cuts=4))
    for x in (-.056, .002, .058): o.append(line([(x, .020, .027), (x, .004, .026), (x, -.002, .034)], .0040, clay(BRASS, .5), seg=6, cap=True))
    crook(o, .0016, 11, 9); return build('shelfSmall', o, 650, ao=.03)


def workbench():
    r = random.Random('workbench'); o = []; dk = clay('#6E452A'); T = .108; iron = clay('#4B5259', .45)
    for i, y in enumerate((-.045, .001, .046)): o.append(box((r.uniform(-.003, .003), y, T - .018), (.320, .0455, .018), clay(tint(['#B07A48', '#A06B3C', '#BC8650'][i], r, .06), .1), rot=r.uniform(-.005, .005), dents=8, dent=.0020, dr=.013, cuts=7))
    for sx in (-1, 1):
        for sy in (-1, 1): o.append(leg((sx * .142, sy * .054, 0), (sx * .136, sy * .050, T - .016), .029, dk, tx=1, dents=3))
        o.append(beam((sx * .139, -.05, .028), (sx * .139, .05, .028), .014, .018, dk, cuts=2))
    o.append(box((0, 0, .030), (.270, .088, .010), clay('#8F6038'), dents=3)); o.append(box((-.070, -.006, .040), (.066, .056, .036), clay('#C29058'), rot=.10, cuts=4)); o.append(slab((-.073, -.036, .052), (.030, .004, .010), clay('#6E452A'), rot=.10))
    o.append(ell(nm('coil'), (.056, 0, .052), (.036, .034, .013), clay('#D1B07A'), sub=3)); o.append(loop((.056, 0, .062), .024, .008, clay('#C6A268'), n=10)); o.append(box((0, -.056, T - .040), (.120, .006, .022), clay('#A06B3C'), cuts=4)); o.append(knob((0, -.063, T - .029), .0058, clay(BRASS, .6)))
    # vice at the front left corner: jaws, screw, bar
    vx = -.112; o.append(box((vx, -.052, T - .002), (.052, .024, .034), clay('#3F6E8C', .4), tx=.9)); o.append(box((vx, -.084, T - .012), (.050, .016, .044), clay('#3F6E8C', .4), tx=.9)); o.append(line([(vx, -.112, T + .006), (vx, -.060, T + .006)], .0062, iron, seg=8, per=1, cap=True)); o.append(line([(vx - .024, -.108, T - .006), (vx + .022, -.110, T + .020)], .0034, iron, seg=6, per=1, cap=True))
    for s in (-1, 1): o.append(knob((vx + (-.024 if s < 0 else .022), -.108 - (s > 0) * .002, T - .006 if s < 0 else T + .020), .0056, iron, seg=7, rows=3))
    # back board with its tools
    o.append(box((0, .066, T - .010), (.316, .010, .098), clay('#8F6038'), dents=6, cuts=6)); B = .058
    o.append(line([(-.118, B, T + .072), (-.118, B, T + .026)], [.0052, .0062], clay('#C99A62'), seg=7, cap=True)); o.append(beam((-.136, B - .002, T + .072), (-.098, B - .002, T + .074), .013, .015, iron, cuts=3))                      # hammer
    o.append(heavy(skin(lambda u, v: (-.076 + u * .080, B - .001, T + .034 + (v - .5) * (.036 - .018 * u) + (0 if v > .1 else .003 * math.sin(u * 60))), 20, 3, clay('#A9B2B6', .5), thick=.0032), 1)); o.append(box((-.086, B - .001, T + .020), (.024, .009, .030), clay(RUST, .2)))            # saw
    for s in (-1, 1): o.append(line([(.034 + s * .010, B, T + .018), (.034 + s * .006, B, T + .046), (.034 - s * .004, B, T + .064), (.034 - s * .001, B, T + .078)], [.0036, .0044, .0044, .0024], clay(TEAL, .4) if s < 0 else clay('#37716B', .4), cap=True))     # pliers
    o.append(slab((.078, B, T + .020), (.010, .004, .058), clay('#C99A62'), under=True)); o.append(slab((.092, B, T + .018), (.040, .004, .010), clay(BRASS, .5), under=True))   # square
    # pot of brushes and a mallet
    o.append(spun([(0, 0), (.015, 0), (.017, .014), (.0155, .030), (.013, .029), (.013, .012), (0, .010)], clay('#D9CDB0', .6), loc=(.128, .026, T), seg=14))
    for i, (a, h) in enumerate(((-.5, RUST), (.1, MUST), (.6, TEAL))): p = V((.128 + a * .010, .026, T + .012)); q = p + V((a * .022, .004 * i, .050)); o.append(line([p, q], .0024, clay('#C99A62'), seg=5, per=1)); o.append(knob(q + V((a * .003, 0, .006)), (.0048, .0040, .0092), clay(h, .3), seg=7, rows=3))
    o.append(line([(.070, -.044, T + .010), (.122, -.056, T + .010)], [.0044, .0056], clay('#C99A62'), seg=7, cap=True)); o.append(beam((.062, -.062, T + .011), (.074, -.022, T + .011), .024, .022, clay('#9A6339'), cuts=4))
    crook(o, .0016, 9, 12); return build('workbench', o, 1800, ao=.03)


def logDesk():
    r = random.Random('logDesk'); o = []; w = .180; dk, md = clay('#6B4027', .1), clay('#8C5732', .12); F, Bk, zf, zb = -.062, .040, .112, .150; sl = math.atan2(zb - zf, Bk - F)
    for sx in (-1, 1):
        o.append(leg((sx * .080, -.054, 0), (sx * .078, -.050, zf - .012), .020, dk, tx=1.1, dents=2)); o.append(leg((sx * .080, .052, 0), (sx * .078, .052, zb - .010), .020, dk, tx=1.1, dents=2))
        q = box((sx * .080, .000, .068), (.010, .104, .062), md, cuts=5); warp(q, lambda p: V((p.x, p.y, p.z if p.z < .09 else p.z + (p.y - .05) * math.tan(sl) * .9 + .018))); o.append(q)
    o.append(box((0, .050, .070), (.156, .008, .078), md, cuts=4)); o.append(box((0, -.050, .070), (.158, .010, .034), clay('#A06B3C', .12), cuts=4)); o.append(knob((-.030, -.058, .088), .0058, clay(BRASS, .6))); o.append(knob((.032, -.058, .087), .0058, clay(BRASS, .6)))
    o.append(beam((-.082, -.002, .026), (.082, .002, .027), .016, .014, dk, cuts=3))
    slope = lambda y: zf + (y - F) * math.tan(sl)
    q = box((0, (F + Bk) / 2 - .004, 0), (w + .014, .118, .012), clay('#A8713F', .15), dents=8, dent=.0014, cuts=7); move(q, (0, 0, 0), (0, 0, 0)); warp(q, lambda p: V((p.x, p.y, p.z + slope(p.y) - .002))); o.append(q)
    o.append(beam((-.092, F - .006, zf + .006), (.092, F - .006, zf + .007), .009, .013, dk, cuts=4))
    o.append(box((0, .058, zb + .001), (w + .010, .034, .011), clay('#A8713F', .15), dents=3))                                                                                                                                                                       # flat ledge at the back
    L = zb + .012; o.append(spun([(0, 0), (.0125, 0), (.0135, .008), (.0085, .014), (.0062, .019), (.0075, .021), (.004, .020)], clay('#2F4858', .85), loc=(.056, .058, L), seg=12)); 
    q = heavy(skin(lambda u, v: (.057 + .004 * v + .030 * v ** 1.5 + (u - .5) * .019 * math.sin(PI * min(1, v * 1.05)) ** .7 * (v > .22) + (u - .5) * .003, .058 - .003 * math.sin(u * PI), L + .012 + .072 * v), 6, 12, clay('#F4EAD2', .1), thick=.0018), 1.3); o.append(q)          # quill
    o.append(spun([(0, 0), (.0175, 0), (.0185, .004), (.009, .006), (0, .006)], clay(BRASS, .6), loc=(-.060, .058, L), seg=14)); o.append(spun([(.0082, .004), (.0078, .028), (.0060, .031), (0, .030)], clay('#F2E3C2', .4), loc=(-.060, .058, L), seg=10)); fl = [candle((-.060, .058, L + .031), .022, .0062, .05, 2.4, 1, 8)]
    for i, h in enumerate((RUST, TEAL, MUST)): o.append(slab((-.008 + i * .001, .060, L + i * .0092), (.046 - i * .004, .024, .0092), clay(h, .2), rot=[.06, -.10, .16][i], bevel=.002))
    # the big log book, open
    yb = -.018; zz = slope(yb) + .010; BW, BH = .078, .086; cover = clay('#8E3B28', .3); page = clay('#F3E7C8'); bk = []
    def leaf(s, lift): return lambda u, v: (s * u * BW * .96, (v - .5) * BH, .004 + lift * (.011 * math.sin(min(1, u * 1.9 + .12) * PI * .5) * (1 - .55 * u) - .0030 * (1 - u) ** 6))
    for s in (-1, 1):
        bk.append(slab((s * (BW / 2 + .001), 0, 0), (BW + .005, BH + .008, .0042), cover, bevel=.002, under=True)); q = heavy(skin(leaf(s, 1.0), 12, 6, page, fin=dict(lump=.0005)), 1); face_away(q, (0, 0, -1)); bk.append(q)
        for v in (0, 1):                                                                                                                                                                                                                                           # page edges
            q = skin(lambda u, w_, s=s, v=v: V(leaf(s, 1.0)(u, v)) * V((1, 1, 0)).length ** 0 if w_ > .5 else V((leaf(s, 1)(u, v)[0], leaf(s, 1)(u, v)[1], .003)), 10, 1, clay('#E3D2A8'), fin=dict(lump=0)); face_away(q, (0, 0, .004)); q['keep'] = 1; bk.append(q)
        q = skin(lambda u, w_, s=s: (s * BW * .96, (u - .5) * BH, .003 + w_ * (leaf(s, 1)(1, .5)[2] - .003)), 4, 1, clay('#E3D2A8'), fin=dict(lump=0)); face_away(q, (0, 0, .004)); q['keep'] = 1; bk.append(q)
    on = lambda x, y, up=.0012: V((x, y, leaf(1 if x > 0 else -1, 1)(abs(x) / (BW * .96), 0)[2] + up)); ink, sea = clay('#5E6B78'), clay('#4C8F92', .2)
    bk.append(line([on(.012 + i * .0060, .018 + .011 * math.sin(i * .95)) for i in range(10)], .0013, sea, seg=5, per=2))                                                                                                                                               # the tide, drawn as a wave
    for y, a, b in ((-.004, .012, .062), (-.014, .012, .056), (-.024, .012, .040)): bk.append(line([on(a, y), on((a + b) / 2, y + .0006), on(b, y)], .0010, ink, seg=4, per=2))
    c = on(-.040, .012); bk.append(knob(c, (.0125, .0085, .0022), clay('#C65D3C', .2), rows=3))                                                                                                                                                                       # and a crab, met today
    for s in (-1, 1):
        bk.append(line([c + V((s * .010, .004, 0)), c + V((s * .019, .010, .0004)), c + V((s * .015, .017, .0004))], [.0014, .0014, .0026], clay('#C65D3C', .2), seg=5, cap=True))
        for i in range(3): bk.append(line([c + V((s * .009, -.001 - i * .003, 0)), c + V((s * (.020 - i * .002), -.004 - i * .0055, .0002))], .0010, clay('#C65D3C', .2), seg=4, per=1))
    for y, a, b in ((-.016, -.062, -.018), (-.026, -.058, -.026)): bk.append(line([on(a, y), on((a + b) / 2, y - .0006), on(b, y)], .0010, ink, seg=4, per=2))
    bk.append(line([(0, .040, .0075), (.003, 0, .0062), (-.002, -.044, .0065), (.004, -.056, -.002)], .0024, clay(MUST, .3), flat=.35, seg=6, cap=True))
    move(bk, (0, yb, zz), (sl, 0, 0)); crook(o + bk + fl, .0014, 10, 14)
    return build('logDesk', {'body': (None, o + fl), 'book': ((0, yb, zz), bk)}, 1800, ao=.03)


def bed():
    r = random.Random('bed'); o = []; dk = clay('#7A4A2A', .12); W, L = .078, .122; Z = .062                     # half width, half length, mattress top
    for sx in (-1, 1):
        for y, h in ((L, .150), (-L, .098)):
            o.append(line([(sx * W, y, 0), (sx * W + r.uniform(-.002, .002), y, h * .5), (sx * W, y, h)], [.0105, .0092, .0100], dk, seg=9, per=2)); o.append(knob((sx * W, y, h + .009), .0125, clay(MUST, .35), seg=9, rows=5))
        o.append(beam((sx * W, -L, .034), (sx * W, L, .034), .012, .024, dk, cuts=5))
    def board(y, z0, z1, crest, n): return skin(lambda u, v: (-W + u * 2 * W, y, z0 + v * (z1 + crest * math.sin(PI * u) ** 1.4 - z0)), 14, 5, clay('#96603A', .12), thick=.010, fin=dict(lump=.0010, dents=4, dent=.0016))
    o.append(heavy(board(L + .004, .040, .122, .030, 5), 1.2)); o.append(heavy(board(-L + .004, .030, .078, .016, 5), 1)); o.append(box((0, 0, .032), (.150, .222, .030), clay('#EADCBC'), cuts=6))
    o.append(knob((0, L - .003, .118), (.016, .006, .015), clay(RUST, .3))); o.append(ell(nm('pill'), (-.004, L - .038, Z + .014), (.056, .029, .017), clay('#F4E9D0'), power=.72, rot=(.22, 0, .05), dents=5, dent=.0036, dr=.022))
    # the patchwork quilt, pulled up over the bed and hanging down its sides
    def q(u, v):
        x = (u - .5) * 2; a = abs(x); y = -L + .014 + v * (2 * L - .078); flat = .72; w = W + .006
        if a < flat: px, pz = x / flat * w * .90, Z + .020 - .004 * (a / flat) ** 3
        else: t = (a - flat) / (1 - flat); px, pz = math.copysign(w * (.90 + .18 * math.sin(t * PI / 2)), x), Z + .016 - .046 * t ** 1.25
        return (px, y, pz + .0030 * noise.noise(V((x * 2, y * 22, 1))) + (.004 if v > .97 else 0))
    pc = ['#3E7E78', '#C65D3C', '#E3B34A', '#EBDCC0', '#5F8FA6', '#D98A78', '#7E8F4A', '#EBDCC0']; g = cells(q, 7, 7, [clay(h) for h in pc], clay('#F6EBD2'), lift=.0052, gap=.05, stagger=0, closed=False, seed=21, edge=(.2, .2), lump=.0006); o.append(g)
    fold = lambda u, v: V(q(u, 1 - .10 * v)) + V((0, 0, .0085 - .0030 * (2 * v - 1) ** 2)); k = skin(fold, 16, 4, clay('#F2E4C4'), fin=dict(lump=.0008)); face_away(k, (0, .07, -.2)); k['keep'] = 1; o.append(k)
    for x, a in ((-.030, .2), (-.008, -.1)): o.append(ell(nm('slip'), (x, -L - .016, .008), (.0095, .016, .0072), clay('#C65D3C'), rot=(0, 0, a), sub=2)); o.append(ell(nm('slipin'), (x + a * .02, -L - .009, .013), (.0066, .0088, .0036), clay('#F0DFC0'), rot=(0, 0, a), sub=2))
    crook(o, .0014, 9, 17); return build('bed', o, 1800, ao=.03)


def armchair():
    r = random.Random('armchair'); o = []; A, B = clay('#C4623F'), clay('#D0744E')
    for sx in (-1, 1):
        for y in (-.056, .054): o.append(spun([(0, 0), (.0075, 0), (.011, .012), (.012, .022)], clay(DWOOD, .2), loc=(sx * .060, y, 0), seg=9))
    o.append(ell(nm('base'), (0, .002, .042), (.078, .074, .026), A, power=.62, dents=5, dent=.003)); o.append(ell(nm('back'), (0, .056, .112), (.076, .029, .068), A, power=.68, rot=(-.16, 0, 0), sub=5, dents=8, dent=.0034, dr=.022))
    for s in (-1, 1): o.append(ell(nm('wing'), (s * .064, .036, .118), (.017, .032, .048), B, power=.75, rot=(-.10, s * .10, -s * .22), dents=4)); o.append(ell(nm('arm'), (s * .073, -.012, .072), (.0205, .066, .024), B, power=.72, dents=5, dent=.0028)); o.append(ell(nm('armf'), (s * .073, -.074, .070), (.0195, .008, .021), A, power=.85)); o.append(knob((s * .073, -.083, .072), (.0058, .003, .0058), clay(BRASS, .5), seg=7, rows=3))
    o.append(ell(nm('seat'), (0, -.018, .071), (.054, .058, .017), clay('#DA835A'), power=.64, dents=6, dent=.003, dr=.02)); o.append(studs([((x, .0265 - (z - .10) * -.16, z), (0, -1, .15)) for x, z in ((-.026, .126), (.026, .126), (0, .106), (-.028, .088), (.028, .088))], .0048, clay('#8E3F23', .3)))
    cu = ell(nm('cush'), (.018, .006, .104), (.032, .013, .030), clay('#3E7E78'), power=.62, rot=(-.30, .22, .16), dents=4, dent=.003); o.append(cu)
    for a, b in ((-.6, .3), (.5, .5), (0, -.5)): o.append(knob((.018 + a * .022, -.0060 - b * .003, .104 + b * .022), (.0048, .0024, .0048), clay('#F0DFC0'), seg=7, rows=3))
    # a crocheted cover over the back, and a patch
    o.append(cells(lambda u, v: (-.040 + u * .080, .064 - .036 * math.cos(v * 2.5 - .35) * (1 - .05 * v) - .004 * v, .150 + .034 * math.sin(v * 2.5 - .35) if v < .55 else .150 + .034 * math.sin(.55 * 2.5 - .35) - 0), 5, 1, [clay('#F2E4C4')], clay('#E3CFA6'), lift=.0001, closed=False) if False else ell(nm('cover'), (0, .054, .152), (.044, .034, .031), clay('#F0E1C0'), power=.66, rot=(-.16, 0, 0), dents=3))
    for i in range(6): o.append(knob((-.036 + i * .0145, .0205 + .001 * (i % 2), .131 - .003 * (i % 2)), (.0074, .0046, .0074), clay('#F0E1C0'), seg=8, rows=4))
    o.append(slab((-.0735, -.030, .0935), (.026, .022, .0030), clay(MUST), rot=(0, -.05, .25), bevel=.002, nx=2)); crook(o, .0016, 11, 19)
    return build('armchair', o, 1500, ao=.04)


def rugRound():
    cols = ['#C65D3C', '#EBDCC0', '#3E7E78', '#E3B34A', '#C65D3C', '#EBDCC0', '#5F8FA6', '#E3B34A']; n = len(cols); R0 = .165; o = []
    for j, h in enumerate(cols):                                              # each ring is a plait, sewn to the next
        seg = 12 + j * 5; bm = bmesh.new(); rows = []; r0, r1 = R0 * j / n, R0 * (j + 1) / n; w = r1 - r0
        for k, (q, z) in enumerate(((r0 + w * .02, .0035), (r0 + w * .30, .0100), (r0 + w * .70, .0100), (r1 - w * .02, .0030 if j < n - 1 else 0))):
            rows.append([bm.verts.new((max(.0004, q + (w * .10 * (1 if (i + k) % 2 else -1) if k in (1, 2) else 0)) * math.cos(2 * PI * (i + .35 * k) / seg), max(.0004, q + (w * .10 * (1 if (i + k) % 2 else -1) if k in (1, 2) else 0)) * math.sin(2 * PI * (i + .35 * k) / seg), z + (.0022 * (1 if (i + (k == 2)) % 2 else -1) if k in (1, 2) else 0))) for i in range(seg)])
        for A, B in zip(rows, rows[1:]):
            for i in range(seg): bm.faces.new((A[i], B[i], B[(i + 1) % seg], A[(i + 1) % seg]))
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.normal_update(); q = K._finish(nm('plait'), bm, clay(h), lump=.0006, dents=0); q['keep'] = 1; o.append(q)
    crook(o, .0018, 12, 21)
    return build('rugRound', o, 1800, ao=.010)


def stove():
    r = random.Random('stove'); o = []; body, trim, iron = clay('#35606A', .35), clay(BRASS, .6), clay('#2E3A40', .4)
    for a in (.8, 2.35, 3.95, 5.5): o.append(line([(.066 * math.cos(a), .066 * math.sin(a), .004), (.060 * math.cos(a), .060 * math.sin(a), .016), (.040 * math.cos(a), .040 * math.sin(a), .032)], [.0085, .0070, .0110], iron, seg=8, cap=True))
    o.append(spun([(.046, .026), (.055, .034), (.054, .046), (.062, .064), (.068, .086), (.064, .108), (.053, .124), (.051, .134)], body, seg=22, dents=6, dent=.0014)); o.append(spun([(.050, .131), (.060, .131), (.063, .138), (.057, .1445), (0, .1455)], iron, seg=22, dents=3, dent=.0008)); o.append(spun([(.0530, .037), (.0590, .041), (.0540, .046)], trim, seg=22)); o.append(spun([(.0530, .121), (.0575, .125), (.0520, .130)], trim, seg=22))
    # door, with the fire behind its slots
    F = -.068; dr = [line([(-.026, F, .066), (-.028, F - .002, .088), (-.018, F, .106), (0, F + .001, .111), (.018, F, .106), (.028, F - .002, .088), (.026, F, .066), (-.026, F, .066)], .0052, trim, seg=7, per=2)]
    hot = [np.array(K.lin(c)) for c in ('#FFE9A0', '#FFB347', '#F2641F', '#7A2A18')]
    def coals(p, c): t = max(0, min(2.999, (p.z - .066) / .042 * 3.2 + .55 * math.sin(p.x * 330) - .3)); i = int(t); return hot[i] + (hot[i + 1] - hot[i]) * (t - i)
    def grate(u, v): x = (u - .5) * .054; z = .064 + v * (.047 - .020 * abs(2 * u - 1) ** 2); q = .0684 - .006 * abs((z - .086) / .022) ** 1.6; return (x, -math.sqrt(q * q - x * x) - .0008, z)
    fire = [skin(grate, 12, 6, glow('#FF9A3C', 2.2), fin=dict(lump=0))]; face_away(fire[0], (0, 5, .09)); fire[0]['keep'] = 1; paint(fire[0], coals)
    for x in (-.016, -.0055, .0055, .016): o.append(slab((x, F - .0025 + abs(x) * .1, .066), (.0062, .007, .042 - abs(x) * .45), iron, bevel=.002))
    o += dr; o.append(line([(.030, F - .001, .090), (.034, F - .012, .090)], .0040, iron)); o.append(knob((.034, F - .015, .090), .0062, clay('#C65D3C', .4))); o.append(slab((0, F - .008, .050), (.050, .024, .006), iron, under=True))
    # pipe up and back to the wall
    o.append(line([(0, .022, .140), (.001, .022, .250), (-.001, .022, .360), (0, .034, .392), (0, .074, .404)], [.0175, .0165, .0165, .0168, .0165], iron, seg=12, per=3))
    for z in (.152, .255, .345): o.append(spun([(.0165, z - .005), (.0205, z - .004), (.0205, z + .004), (.0165, z + .005)], trim if z > .16 else iron, loc=(0, .022, 0), seg=14))
    o.append(spun([(.014, 0), (.028, .001), (.029, .006), (.016, .008)], trim, loc=(0, .076, .404), rot=(PI / 2, 0, 0), seg=16))
    # blue enamel kettle keeping warm
    kx, ky, kz = -.014, -.016, .1455; en = clay('#5B8DB0', .75); o.append(spun([(.020, .000), (.0265, .009), (.0245, .022), (.0130, .032), (0, .0335)], en, loc=(kx, ky, kz), seg=16)); o.append(knob((kx, ky, kz + .036), .0048, clay(INK, .5), seg=7, rows=3)); o.append(line([(kx - .020, ky, kz + .012), (kx - .034, ky, kz + .020), (kx - .040, ky, kz + .032)], [.0070, .0050, .0036], en, seg=7, cap=True)); o.append(line([(kx - .020, ky, kz + .026), (kx - .012, ky, kz + .046), (kx + .012, ky, kz + .046), (kx + .020, ky, kz + .026)], .0032, clay(INK, .4), seg=6, per=3))
    crook(o + fire, .0014, 9, 23); return build('stove', {'body': (None, o), 'fire': ((0, F + .01, .087), fire)}, 1700, ao=.03)


def lampTable():
    r = random.Random('lampTable'); o = []; T = .088; dk = clay('#7A4A2A', .12)
    o.append(spun([(.012, T - .011), (.047, T - .011), (.0535, T - .006), (.051, T), (0, T + .0004)], clay('#A8713F', .15), seg=22, dents=5, dent=.0010)); o.append(spun([(.006, .012), (.0125, .028), (.008, .046), (.011, .062), (.018, T - .010)], dk, seg=10))
    for i in range(3): a = -PI / 2 + i * 2 * PI / 3 + .4; o.append(line([(.006 * math.cos(a), .006 * math.sin(a), .024), (.026 * math.cos(a), .026 * math.sin(a), .017), (.044 * math.cos(a), .044 * math.sin(a), .006)], [.0080, .0070, .0078], dk, seg=8, cap=True))
    o.append(spun([(.0350, T), (.0345, T + .0026), (0, T + .0032)], clay('#F0E1C0'), seg=20, lump=.0003, dents=0)); o.append(studs([((.0350 * math.cos(a), .0350 * math.sin(a), T + .0005), (0, 0, 1)) for a in [i * 2 * PI / 12 for i in range(12)]], .0062, clay('#F0E1C0'), seg=6, flat=.45))
    L = [spun([(.017, 0), (.018, .005), (.012, .010), (.021, .022), (.0235, .034), (.017, .048), (.0075, .056), (.0065, .064)], clay('#3F8C82', .85), loc=(0, 0, T + .003), seg=16, dents=3, dent=.0008)]; z = T + .058
    sh = skin(lambda u, v: ((.049 - .021 * v ** .9 + .0020 * math.cos(2 * PI * u * 12)) * math.cos(2 * PI * u), (.049 - .021 * v ** .9 + .0020 * math.cos(2 * PI * u * 12)) * math.sin(2 * PI * u), z + .050 * v), 36, 2, glow('#FFD08A', 1.8), closed=True, fin=dict(lump=.0005)); face_away(sh, (0, 0, z + .025)); sh['keep'] = 1; L.append(sh)
    inn = coin((0, 0, z + .049), (0, 0, 1), .027, glow('#FFF0C8', 2.2)); L.append(inn); L.append(spun([(.0470, z - .0010), (.0530, z - .0022), (.0535, z + .0030), (.0480, z + .0046), (.0470, z - .0010)], clay(RUST, .2), seg=22, lump=.0003, dents=0)); L.append(spun([(.0260, z + .0470), (.0312, z + .0462), (.0306, z + .0510), (.0262, z + .0520), (.0260, z + .0470)], clay(RUST, .2), seg=18, lump=.0003, dents=0)); L.append(line([(.020, -.004, z + .006), (.021, -.005, z - .012)], .0012, clay(BRASS, .5), seg=5, per=1)); L.append(knob((.021, -.005, z - .015), .0038, clay(BRASS, .6), seg=7, rows=3))
    crook(o + L, .0012, 12, 25); return build('lampTable', {'body': (None, o), 'lamp': ((0, 0, T + .003), L)}, 1200, ao=.03)


def pictureFrame():
    W, H = .062, .050; Z = .054; gold = clay('#D9A440', .45); o = []
    for a, b, w in (((-W, 0, Z - H), (W, 0, Z - H), .014), ((W, 0, Z - H - .004), (W, 0, Z + H + .004), .014), ((W, 0, Z + H), (-W, 0, Z + H), .014), ((-W, 0, Z + H + .004), (-W, 0, Z - H - .004), .014)): o.append(beam(a, b, .012, w, gold, up=(0, 1, 0), roll=PI / 2, dents=4, dent=.0012, cuts=5))
    for sx in (-1, 1):
        for sz in (-1, 1): o.append(knob((sx * W, -.007, Z + sz * H), (.0088, .0048, .0088), clay('#C98C2E', .45)))
    o.append(slab((0, .007, Z), (2 * W, 2 * H, .004), clay('#7A4E30'), rot=(PI / 2, 0, 0)))
    y = .001; P = [slab((0, y + .002, Z), (2 * W - .010, 2 * H - .010, .003), clay('#F1C98A'), rot=(PI / 2, 0, 0), bevel=.001, nx=4, ny=4)]; S = lambda pts, h, d, g=0: skin(lambda u, v: (lambda i, t: (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, y - d, Z + (pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t) * v + (1 - v) * (-H + .006)))(min(len(pts) - 2, int(u * (len(pts) - 1))), u * (len(pts) - 1) - min(len(pts) - 2, int(u * (len(pts) - 1)))), (len(pts) - 1) * 2, 1, clay(h, g), thick=-.0022 if False else 0, fin=dict(lump=.0003))
    for pts, h, d in (([(-.057, -.004), (-.03, -.003), (0, -.004), (.03, -.003), (.057, -.004)], '#5FA79E', .0016), ([(-.057, -.020), (-.036, -.014), (-.014, -.021), (.010, -.015), (.034, -.022), (.057, -.017)], '#3E7E78', .0032), ([(.010, -.044), (.024, -.012), (.040, -.006), (.057, -.010)], '#7E8F4A', .0046)): q = face_away(S(pts, h, d), (0, 5, Z)); q['keep'] = 1; P.append(q)
    P.append(coin((-.030, y - .0022, Z + .018), (0, -1, 0), .0105, clay('#F7EBC8', .2), seg=12)); P.append(slab((.040, y - .0040, Z - .010), (.012, .005, .036), clay('#F4EAD6'), bevel=.0015)); P.append(slab((.040, y - .0052, Z + .000), (.0125, .005, .007), clay(RUST), bevel=.001)); P.append(slab((.040, y - .0052, Z + .014), (.0125, .005, .006), clay(RUST), bevel=.001)); P.append(knob((.040, y - .004, Z + .029), (.0082, .0030, .0062), clay(RUST), seg=7, rows=3))
    P.append(line([(-.034, y - .0046, Z - .019), (-.022, y - .0050, Z - .023), (-.010, y - .0046, Z - .018)], [.0028, .0044, .0026], clay(BRICK, .2), seg=6, cap=True, flat=.8)); q = skin(lambda u, v: (-.022 + (1 - v) * .014 * u - .0006, y - .0046, Z - .017 + .026 * v), 2, 4, clay('#F6EFDC'), fin=dict(lump=.0002)); face_away(q, (0, 5, Z)); q['keep'] = 1; P.append(q)
    o.append(line([(-.034, .004, Z + H), (0, .004, Z + H + .022), (.034, .004, Z + H)], .0018, clay('#C9A56C'), seg=5, per=1)); o.append(knob((0, 0, Z + H + .023), .0046, clay(BRASS, .6), seg=7, rows=3))
    move(o + P, (0, 0, .002), (0, .035, 0)); crook(o + P, .0012, 14, 27); return build('pictureFrame', {'body': (None, o), 'pic': ((0, 0, Z), P)}, 700, ao=.012)


def plantPot():
    r = random.Random('plantPot'); o = [spun([(.034, 0), (.0395, .006), (.036, .0085), (.020, .007)], clay('#B95F42'), seg=18), spun([(.023, .006), (.0315, .040), (.0375, .043), (.0385, .056), (.0335, .058), (.030, .048)], clay(TERRA), seg=18, dents=6, dent=.0012), spun([(.0295, .022), (.0312, .024), (.0320, .030), (.0305, .032)], clay('#EBDCC0', .1), seg=18, lump=.0004, dents=0)]
    o.append(turned([(0, .0535), (.029, .051), (.030, .048)][::-1], clay('#4A3124'), seg=14)); gr = ['#6F8F45', '#5C7F40', '#86A351', '#4F7243']
    for i in range(14):
        a = i * 2.4; q = .010 + .030 * math.sqrt(i / 14); h = .100 - .040 * (i / 14) + r.uniform(-.006, .006); p = V((q * 1.25 * math.cos(a), q * 1.25 * math.sin(a), h)); o.append(line([(q * .25 * math.cos(a), q * .25 * math.sin(a), .050), (p.x * .6, p.y * .6, h * .82), p], .0018, clay('#7C9450'), seg=4, per=1))
        n = V((p.x * 1.1, p.y * 1.1, .030)).normalized(); o.append(knob(p, (.0150, .0150, .0038), clay(gr[i % 4], .15), rot=aim(n), seg=10, rows=3, lump=.06))
    for i, (a, h) in enumerate(((-1.9, .128), (-.7, .120), (.9, .134), (2.6, .122))):
        p = V((.017 * math.cos(a), .017 * math.sin(a), h)); o.append(line([(0, 0, .06), (p.x * .7, p.y * .7, h * .8), p], .0018, clay('#7C9450'), seg=4, per=1))
        for j in range(5): b = j * 2 * PI / 5; o.append(knob(p + V((.0070 * math.cos(b), .0070 * math.sin(b), .001 + .003 * (j % 2))), (.0062, .0062, .0052), clay(['#D9503C', '#E2694C'][j % 2], .1), seg=6, rows=4))
        o.append(knob(p + V((0, 0, .006)), .0060, clay('#EE8A66'), seg=6, rows=3))
    crook(o, .0014, 14, 29); return build('plantPot', o, 1700, ao=.02)


def clayLump():
    o = [ell('lump', (0, .004, .030), (.046, .038, .032), clay(TERRA, .3), power=.86, sub=5, dents=14, dent=.0050, dr=.016, lump=.0030, freq=22)]
    q = o[0]; warp(q, lambda p: V((min(p.x, .026 + (p.z - .03) * .18), p.y, max(0, p.z))))                                                 # one side cut clean with the wire
    o.append(ell('bit', (.044, -.016, .012), (.016, .013, .012), clay('#D5835F', .3), dents=4, dent=.003)); o.append(ell('bit2', (.030, -.034, .007), (.009, .008, .0070), clay(TERRA, .3), sub=2))
    o.append(line([(-.046, -.046, .0045), (-.026, -.050, .0045)], .0046, clay('#C99A62'), seg=7, cap=True)); o.append(line([(-.006, -.052, .0045), (.010, -.044, .0045)], .0046, clay('#C99A62'), seg=7, cap=True)); o.append(line([(-.036, -.048, .003), (-.030, -.062, .002), (-.014, -.060, .002), (-.012, -.046, .002), (.002, -.048, .003)], .0011, clay('#8E949B', .4), seg=4, per=3))
    return build('clayLump', o, 700, ao=.02)


def clayBag():
    r = random.Random('clayBag'); cloth = clay('#D8C39A')
    def f(u, v):
        a = 2 * PI * u; w = .036 + .012 * math.sin(PI * min(1, v * 1.15)) ** .8 - .010 * max(0, v - .72) / .28 + .0028 * math.sin(a * 6 + v * 5) * v ** 1.4; sq = 1 / max(abs(math.cos(a)), abs(math.sin(a))) ** .45; return (w * 1.10 * sq * math.cos(a) + .010 * v * v, w * .86 * sq * math.sin(a), .004 + .088 * v)
    o = [heavy(skin(f, 40, 16, cloth, thick=.0035, closed=True, fin=dict(lump=.0022, dents=6, dent=.0022, dr=.022, seed=5)), 1.4)]; o.append(coin((0, 0, .0015), (0, 0, -1), .04, cloth))
    o.append(line([V(f(i / 14, 1)) + V((0, 0, .001 + .003 * math.sin(i * 2.3))) for i in range(15)], .0070, clay('#E4D2AC'), seg=7, per=2)); o.append(ell('powder', (.009, 0, .082), (.032, .022, .015), clay('#C97A58'), dents=5, dent=.004, lump=.002, sub=4))
    o.append(ell('scoopb', (.020, -.008, .102), (.013, .010, .006), clay(BRASS, .5), rot=(.2, .5, .3), sub=3)); o.append(line([(.028, -.010, .104), (.050, -.016, .122)], .0042, clay(DWOOD), seg=7, cap=True))
    y = -.0412; mark = clay('#3E7E78'); o.append(line([(-.020, y + .001, .050), (-.016, y - .003, .034), (-.004, y - .005, .030), (.008, y - .005, .034), (.013, y - .003, .050)], .0026, mark, seg=6, cap=True)); o.append(line([(-.022, y, .052), (-.004, y - .005, .053), (.015, y - .002, .052)], .0026, mark, seg=6, cap=True))                # stamped with a bowl
    crook(o, .0012, 14, 31); return build('clayBag', o, 1100, ao=.025)


def drapes():
    r = random.Random('drapes'); o = [line([(-.215, 0, .310), (0, 0, .306), (.215, 0, .311)], .0062, clay('#6E452A', .2), seg=8, per=3)]; parts = {'body': (None, o)}
    for s in (-1, 1): o.append(knob((s * .222, 0, .311), .0125, clay(MUST, .4))); o.append(line([(s * .190, .000, .309), (s * .190, .022, .306)], .0050, clay('#6E452A'), seg=6, per=1))
    for s, n in ((-1, 'drapeL'), (1, 'drapeR')):
        tie = .56
        def f(u, v, s=s):
            g = math.exp(-((v - tie) / .20) ** 2); w = .090 * (1 - .66 * g) + (.012 * max(0, v - tie)); x0 = .205 - .004 * g; x = x0 - u * w; fold = math.sin(u * 2 * PI * 4 + .6 * math.sin(v * 3)) * (.0085 - .002 * g) * (.35 + .65 * min(1, v * 4)); return (s * x, -.004 + fold, .300 - .292 * v + .004 * math.sin(u * 9) * v)
        L = []
        for v0, v1, m, h in ((0, .855, 7, '#C4664A'), (.855, .925, 1, '#EBDCC0'), (.925, 1, 1, '#C4664A')):
            q = skin(lambda u, v, a=v0, b=v1: f(u, a + (b - a) * v), 26, m, clay(h), fin=dict(lump=.0006)); face_away(q, (0, 5, .15)); q['keep'] = 1; L.append(q)
        c = V((s * (.205 - .004 - .015), -.005, .300 - .292 * tie)); L.append(loop(c, (.0185, .0125), .0048, clay(MUST, .2), rot=(0, s * .15, 0), n=12)); L.append(knob(c + V((-s * .012, -.013, -.004)), .0062, clay(MUST, .2), seg=7, rows=3)); L.append(line([c + V((-s * .012, -.014, -.006)), c + V((-s * .015, -.015, -.026))], [.0036, .0062], clay(MUST, .2), seg=6, per=1, cap=True))
        for i in range(5): x = s * (.200 - i * .0195); L.append(spun([(.0080, -.002), (.0112, 0), (.0080, .002), (.0080, -.002)], clay(BRASS, .5), loc=(x, 0, .306), rot=(0, PI / 2, .25), seg=9))
        parts[n] = ((s * .205, 0, .306), L)
    crook([q for _, L in parts.values() for q in L], .0014, 10, 33); return build('drapes', parts, 1700, ao=.02)


# ---------------------------------------------------------------- eight glaze jars
SHAPES = {'round': [(.018, 0), (.0275, .006), (.0305, .022), (.0275, .038), (.0195, .047), (.0190, .053)], 'tall': [(.018, 0), (.0225, .004), (.0235, .030), (.0225, .054), (.0165, .061), (.0162, .067)], 'squat': [(.022, 0), (.0325, .006), (.0345, .018), (.0305, .030), (.0225, .036), (.0222, .042)], 'flask': [(.020, 0), (.0320, .005), (.0300, .018), (.0185, .036), (.0115, .048), (.0115, .058)], 'pot': [(.021, 0), (.0265, .005), (.0285, .024), (.0280, .044), (.0235, .050), (.0235, .056)]}
def _jar(name, shape, fillc, level, stuff, lid, seed, tag):
    r = random.Random(name); P = SHAPES[shape]; H = P[-1][1]; Rz = lambda z: next((a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(P, P[1:]) if a[1] <= z <= b[1]), P[-1][0]); o = []; zl = H * level; G = glass('#E4F4EC'); t = .0022
    fill = [(0, .002)] + [(Rz(z) - t, max(.002, z)) for z in [zl * i / 5 for i in range(5)]] + [(Rz(zl) - t, zl), (Rz(zl) * .5, zl + .002), (0, zl + .003)]
    if fillc: o.append(spun(fill, clay(*fillc), seg=16, lump=.0008, dents=4, dent=.0016))
    stuff(o, r, Rz, zl, t)
    g = [spun([(P[0][0] * .5, .0004)] + [(q, z + .0004) for q, z in P], G, seg=16, per=2, lump=.0004, dents=0), spun([(P[-1][0] - .001, H - .001), (P[-1][0] + .0032, H + .0005), (P[-1][0] + .0032, H + .0040), (P[-1][0] - .001, H + .0050)], G, seg=16, lump=0, dents=0)]
    q = P[-1][0] - .001
    if lid == 'cork': o.append(spun([(q - .002, H - .006), (q + .0008, H + .005), (q + .0002, H + .0115), (q - .003, H + .0130), (0, H + .0125)], clay('#C79A62'), seg=14, dents=5, dent=.0010))
    elif lid == 'cloth':
        c = clay(tag); o.append(spun([(q + .0095, H - .0075), (q + .0052, H + .0005), (q + .0056, H + .0060), (q - .001, H + .0115), (0, H + .0125)], c, seg=18, lump=.0014)); o.append(loop((0, 0, H + .0005), q + .0058, .0019, clay('#C9A56C'), n=14, sides=4))
    elif lid == 'tin': o.append(spun([(q + .0040, H - .001), (q + .0050, H + .001), (q + .0046, H + .0095), (q + .0020, H + .0115), (0, H + .0118)], clay('#A7B0B2', .55), seg=18, lump=.0005)); o.append(knob((0, 0, H + .014), .0040, clay('#A7B0B2', .55), seg=7, rows=3))
    elif lid == 'drop': o.append(spun([(0, H), (q, H), (q + .001, H + .006), (q * .5, H + .008), (q * .4, H + .012), (q * .85, H + .018), (q * .6, H + .024), (0, H + .026)], clay('#7FB6B0', .85), seg=12))
    # string and a paper tag with a thumb of the colour it makes
    n = P[-2]; o.append(loop((0, 0, H - .003), P[-1][0] + .0014, .0014, clay('#C9A56C'), n=13, sides=3)); ty = -(Rz(H * .55) + .0038); tz = H * .62; o.append(line([(.004, -P[-1][0] - .002, H - .003), (.003, ty * .92, H * .80), (.003, ty, tz + .006)], .0010, clay('#C9A56C'), seg=4, per=1)); o.append(slab((.003, ty + .0018, tz - .004), (.0150, .0190, .0022), clay('#F4E8CC'), rot=(PI / 2 + .12, .12, 0), bevel=.0008)); o.append(knob((.0025, ty - .0008, tz - .0045), (.0048, .0012, .0048), clay(tag, .7), seg=9, rows=4))
    crook(o + g, .0008, 20, seed); return build(name, o + g, 620, ao=.012)


def jarWrack():
    def st(o, r, R, z, t):                                                    # ash, and a sprig of bladder wrack still whole
        for a in (.4, 1.5, 2.6): o.append(line([(0, .006, z), (.010 * math.cos(a), .006, z + .012), (.014 * math.cos(a), .004, z + .016 + .004 * math.sin(a))], [.0022, .0032, .0020], clay('#6B6330', .4), seg=5, flat=.5, cap=True)); o.append(knob((.014 * math.cos(a), .003, z + .016 + .004 * math.sin(a)), .0034, clay('#8A7E3A', .5), seg=6, rows=3))
    return _jar('jarWrack', 'round', ('#8F8B62',), .50, st, 'cloth', 1, '#7E8F4A')
def jarCopper():
    def st(o, r, R, z, t):                                                    # bright turnings on green crumbs
        for i in range(3): c = V((r.uniform(-.006, .006), r.uniform(-.005, .002) - .003, z + .005 + i * .004)); o.append(line([c + V(((.006 + .001 * i) * math.cos(j * .9 + i), (.006 + .001 * i) * math.sin(j * .9 + i), j * .0009)) for j in range(9)], .0018, clay('#E07B42', .75), seg=5, per=1, cap=True))
    return _jar('jarCopper', 'pot', ('#3FA08C', .3), .58, st, 'cork', 2, '#2F9C88')
def jarShell():
    def st(o, r, R, z, t):
        for i in range(16): a = i * 2.4; h = .005 + z * (i / 16); q = (R(h) - .0095) * (.30 + .70 * (i % 3 > 0)); o.append(knob((q * math.cos(a), q * math.sin(a), h), (.0088, .0070, .0030), clay(['#F3E6CC', '#E9C9BC', '#DAD6D0', '#F7F0E0'][i % 4], .5), rot=(r.uniform(-.9, .9), r.uniform(-.9, .9), a), seg=8, rows=3))
    return _jar('jarShell', 'squat', None, .58, st, 'cloth', 3, '#F0D9C4')
def jarRust():
    def st(o, r, R, z, t):
        for i in range(9): a = i * 2.4; o.append(knob((R(z) * .55 * math.cos(a), R(z) * .55 * math.sin(a), z + .002), (.0056, .0044, .0022), clay(['#C2562A', '#E07A34', '#8E3A1E'][i % 3]), rot=(r.uniform(-.6, .6), r.uniform(-.6, .6), a), seg=6, rows=3, lump=.2))
        o.append(line([(-.010, -.004, z), (.006, .003, z + .022)], [.0026, .0032], clay('#7A3A22', .2), seg=6, per=1, cap=True)); o.append(gear((.006, .003, z + .021), (.5, .2, 1), .0085, .0050, 6, clay('#A84A26', .2), depth=.10))
    return _jar('jarRust', 'tall', ('#D0652E',), .60, st, 'tin', 4, '#C8562A')
def jarCoal():
    def st(o, r, R, z, t):
        for i in range(19): a = i * 2.4; h = .007 + z * (i / 19); q = (R(h) - .0085) * (.25 + .75 * (i % 3 > 0)); s = r.uniform(.0070, .0092); o.append(knob((q * math.cos(a), q * math.sin(a), h), (s, s * .85, s * .8), clay(['#2A2A30', '#36363E', '#1F1E22'][i % 3], .7), rot=(r.random() * 3, r.random() * 3, 0), seg=6, rows=3, lump=.12))
    return _jar('jarCoal', 'round', None, .52, st, 'cork', 5, '#2F2F38')
def jarGlass():
    def st(o, r, R, z, t):
        for i in range(17): a = i * 2.4; h = .006 + z * (i / 17); q = (R(h) - .0076) * (.3 + .7 * (i % 3 > 0)); o.append(knob((q * math.cos(a), q * math.sin(a), h), (.0074, .0060, .0046), clay(['#59B39A', '#7FC4D6', '#E9B45A', '#F0F3EA', '#4C8FC0', '#8CCB8A', '#E79AA0'][i % 7], .8), rot=(r.random() * 3, r.random() * 3, 0), seg=7, rows=3))
    return _jar('jarGlass', 'flask', None, .52, st, 'drop', 6, '#59B39A')
def jarSlate():
    def st(o, r, R, z, t):
        for i in range(9): h = .001 + i * .0056; q = min(R(h), R(h + .004)) * .66; a = r.random() * 3; o.append(slab((r.uniform(-.0015, .0015), r.uniform(-.0015, .0015), h), (q * 1.55, q * 1.25, .0050), clay(['#5B6B7C', '#6F7F8E', '#4A5868', '#7C7590'][i % 4], .2), rot=(r.uniform(-.08, .08), r.uniform(-.08, .08), a), bevel=.0012, under=True))
    return _jar('jarSlate', 'tall', None, .7, st, 'cork', 7, '#5B6B7C')
def jarSalt():
    def st(o, r, R, z, t):                                                    # moon salt: it keeps a little light
        for i in range(10): a = i * 2.4; q = (R(z) - .009) * math.sqrt(i / 10); s = r.uniform(.0056, .0082); o.append(slab((q * math.cos(a), q * math.sin(a), z - .001), (s, s, s * 1.5), clay(['#F4F3FA', '#D9D4F0', '#FFFFFF'][i % 3], .8), rot=(r.uniform(-.6, .6), r.uniform(-.6, .6), a), bevel=.0010))
        for a, q, h in ((-1.9, .4, .006), (-.9, .6, .004), (2.0, .3, .007)): o.append(slab((R(z) * q * math.cos(a), R(z) * q * math.sin(a), z), (.0050, .0050, .0068 + h), glow('#E6E2FF', 1.2), rot=(.2, -.15, a), bevel=.0010))
    return _jar('jarSalt', 'squat', ('#E9E6F2', .3), .56, st, 'tin', 8, '#B9B2E0')


MAKERS = {f.__name__: f for f in (homeRoom, wheel, kiln, kilnB, tank, tankTall, shelfWide, shelfSmall, workbench, logDesk, bed, armchair, rugRound, stove, lampTable, pictureFrame, plantPot, clayLump, clayBag, drapes,
                                  jarWrack, jarCopper, jarShell, jarRust, jarCoal, jarGlass, jarSlate, jarSalt)}
if __name__ == '__main__':
    run('house', MAKERS)
