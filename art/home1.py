"""The front room made over: eight rugs, eight chairs, seven lamps, six pairs of curtains.  pack: home1

  tools/blender.sh art/home1.py                      builds everything into public/models/home1.glb
  tools/blender.sh art/home1.py rugFish chairClam    builds just those into a scratch pack, _home1.glb, for a quick look

Every piece stands exactly where the plain one stood: rugs for `rugRound`, chairs for `armchair` (seat .086 up), lamps for
`lampTable` (what shines is <asset>.glow). A curtain's origin is the middle of the round window, its rod at +.170, and the
ring of .100 round the origin stays open. Blender metres: one game unit is 0.1. Helpers come from art/house.py."""
import house as H
from house import *
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

TAU = 2 * PI
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a))))
lerp = lambda a, b, t: a + (b - a) * t
REG = {}
def piece(f): REG[f.__name__] = f; return f


# ================================================================ helpers: exact meshes, crisp colors, soft edges
def mk(vs, fs, mats, idx=None, lump=0, freq=70, push=None):
    """a mesh kept exactly as built. Shading follows the big faces; two colors that meet never bleed into each other."""
    mats = mats if isinstance(mats, (list, tuple)) else [mats]; idx = idx or [0] * len(fs); vs = [V(v) for v in vs]; r = random.Random(nm('mk')); off = V([r.random() * 40 for _ in range(3)])
    if lump: vs = [v + noise.noise_vector(v * freq + off) * lump for v in vs]
    N = [V() for _ in vs]
    for f in fs:
        p = [vs[i] for i in f]; n = V()
        for i in range(1, len(p) - 1): n += (p[i] - p[0]).cross(p[i + 1] - p[0])
        for i in f: N[i] += n
    at, co, no, out = {}, [], [], []
    for f, m in zip(fs, idx):
        q = []
        for i in f:
            k = (i, m)
            if k not in at: at[k] = len(co); co.append(tuple(vs[i])); no.append(tuple(N[i].normalized()) if N[i].length > 1e-14 else (0, 0, 1))
            if at[k] not in q: q.append(at[k])
        out.append(q)
    me = bpy.data.meshes.new(nm('mk')); me.from_pydata(co, [], out); me.update()
    for m in mats: me.materials.append(m)
    for p, m in zip(me.polygons, idx): p.material_index = m; p.use_smooth = True
    me.normals_split_custom_set_from_vertices(no); o = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(o); o['keep'] = 1; return o


def spun(prof, mat, loc=(0, 0, 0), rot=(0, 0, 0), seg=18, per=1, lump=None, dents=0, dent=0):
    """a turned form, kept as built. Read the profile from the bottom outward and up: its skin is always on the outside"""
    P = [V(p) for p in prof]; n = len(P); Q = P if per == 1 else [K._cr(*[P[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)], k / per) for i in range(n - 1) for k in range(per)] + [P[-1]]; M = Euler(rot).to_matrix(); vs, ix, fs = [], [], []; r = random.Random(nm('spun')); a0 = r.random()
    for q in Q:
        if q.x < 1e-5: ix.append([len(vs)] * seg); vs.append(M @ V((0, 0, q.y)) + V(loc))
        else: ix.append(list(range(len(vs), len(vs) + seg))); vs += [M @ V((q.x * math.cos(a0 + TAU * i / seg), q.x * math.sin(a0 + TAU * i / seg), q.y)) + V(loc) for i in range(seg)]
    for A, B in zip(ix, ix[1:]):
        for i in range(seg):
            f = []; [f.append(k) for k in (A[i], A[(i + 1) % seg], B[(i + 1) % seg], B[i]) if k not in f]
            if len(f) > 2: fs.append(tuple(f))
    return mk(vs, fs, mat, lump=(min(.0007, max(p.x for p in P) * .018) if lump is None else lump), freq=55)
def studs(pts, r, mat, seg=6, flat=.6):
    """buttons and nail heads, kept as built. pts = [(place, direction), ...]"""
    vs, fs = [], []; rr = random.Random(nm('st')); big = r > .0042
    for p, d in pts:
        M = V((0, 0, 1)).rotation_difference(V(d).normalized()).to_matrix(); q = r * rr.uniform(.9, 1.1); a0 = rr.random(); k = len(vs); L = ((1, -.25), (.74, .50)) if big else ((1, -.2),)
        for w, h in L: vs += [M @ V((q * w * math.cos(a0 + TAU * i / seg), q * w * math.sin(a0 + TAU * i / seg), q * flat * h)) + V(p) for i in range(seg)]
        vs.append(M @ V((0, 0, q * flat * .95)) + V(p)); t = len(vs) - 1; b = t - seg; fs += [(b + i, b + (i + 1) % seg, t) for i in range(seg)]
        if big: fs += [(k + i, k + (i + 1) % seg, b + (i + 1) % seg, b + i) for i in range(seg)]
    return mk(vs, fs, mat)
def puff(loc, size, mat, power=.62, rot=(0, 0, 0), seg=16, rows=8, lump=.0009, press=()):
    """a stuffed cushion, kept as built: an egg squeezed toward a box. press = [(direction, how wide, how deep)]"""
    M = Euler(rot).to_matrix(); pw = lambda x: math.copysign(abs(x) ** power, x); vs, fs = [], []
    def at(a, b):
        d = V((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))); k = 1
        for q, w, h in press: k -= h * math.exp(-(d.angle(V(q)) / w) ** 2)
        return M @ V((pw(d.x) * size[0] * k, pw(d.y) * size[1] * k, pw(d.z) * size[2] * k)) + V(loc)
    vs.append(at(0, 0)); vs += [at(PI * j / rows, TAU * (i + .5) / seg) for j in range(1, rows) for i in range(seg)]; vs.append(at(PI, 0)); e = len(vs) - 1
    for i in range(seg): k = (i + 1) % seg; fs += [(0, 1 + i, 1 + k), (e, 1 + (rows - 2) * seg + k, 1 + (rows - 2) * seg + i)]; fs += [(1 + j * seg + i, 1 + (j + 1) * seg + i, 1 + (j + 1) * seg + k, 1 + j * seg + k) for j in range(rows - 2)]
    return mk(vs, fs, mat, lump=lump, freq=45)


def along(pts, step, closed=False):
    """a smooth path through pts, cut into even steps"""
    P = [V((*p, 0)) if len(p) == 2 else V(p) for p in pts]; n = len(P); D = []
    for i in range(n if closed else n - 1): q = [P[(i + j) % n] if closed else P[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]; D += [K._cr(*q, j / 12) for j in range(12)]
    D.append(P[0] if closed else P[-1]); L = [0]
    for a, b in zip(D, D[1:]): L.append(L[-1] + (b - a).length)
    k = max(2, round(L[-1] / step)); out = []; i = 0
    for s in range(k + (not closed)):
        t = L[-1] * s / k
        while i < len(D) - 2 and L[i + 1] < t: i += 1
        out.append(D[i].lerp(D[i + 1], (t - L[i]) / max(1e-9, L[i + 1] - L[i])))
    return out


def cord(pts, w, h, mats, step=.012, closed=False, z=0, twist=0, bump=0, pick=None, prof=((-1, 0), (-.6, 1), (.6, 1), (1, 0)), raw=False):
    """a coil of wool or rope lying on the floor: round on top, open below. w half width, h height, numbers or f(0..1). twist slants every
    ring, bump makes them rise and fall in turn: rope. pick(i) chooses the color of step i."""
    P = [V((*p, 0)) if len(p) == 2 else V(p) for p in pts] if raw else along(pts, step, closed); n = len(P); vs, fs, idx = [], [], []; m = len(prof); W = w if callable(w) else (lambda t: w); Hh = h if callable(h) else (lambda t: h)
    for i, p in enumerate(P):
        a, b = (P[(i - 1) % n], P[(i + 1) % n]) if closed else (P[max(0, i - 1)], P[min(n - 1, i + 1)]); t = (b - a); L = t.length / 2; t = V((t.x, t.y, 0)).normalized(); s = V((t.y, -t.x, 0)); u = i / (n - 1 if not closed else n); up = 1 + bump * (1 if i % 2 else -1)
        for x, y in prof: vs.append(p + s * x * W(u) * (1 + .35 * bump * (1 if i % 2 else -1)) + t * twist * x * L + V((0, 0, z + y * Hh(u) * up)))
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(m - 1): fs.append((i * m + k, i * m + k + 1, j * m + k + 1, j * m + k)); idx.append(pick(i) if pick else 0)
    if not closed: fs += [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))]; idx += [idx[0], idx[-1]]
    return mk(vs, fs, mats, idx)


def ring2(poly, n=None, closed=True, step=.012): return [(p.x, p.y) for p in along(poly, step, closed)]
def polar(r, n, a0=0, y=1.0, c=(0, 0)): return [(c[0] + (r(a0 + TAU * i / n) if callable(r) else r) * math.cos(a0 + TAU * i / n), c[1] + (r(a0 + TAU * i / n) if callable(r) else r) * y * math.sin(a0 + TAU * i / n)) for i in range(n)]
def rrect(hx, hy, r, n=4): return [(sx * (hx - r) + r * math.cos(a0 + PI / 2 * i / n), sy * (hy - r) + r * math.sin(a0 + PI / 2 * i / n)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, 1.5 * PI)) for i in range(n + 1)]
def edge_len(poly, step):
    """more points on the long straight sides"""
    o = []
    for a, b in zip(poly, poly[1:] + poly[:1]): k = max(1, round(math.dist(a, b) / step)); o += [(lerp(a[0], b[0], i / k), lerp(a[1], b[1], i / k)) for i in range(k)]
    return o


def felt(poly, z, h, mat, bevel=.003, step=0, crown=0, reach=.03, side=.75, lump=0, one=False):
    """a thick piece of felt cut to an outline (counter clockwise), soft at the edge. step puts points inside, crown swells it, reach is how far in the swelling goes. one: a small patch with one slope for an edge."""
    P = [V((p[0], p[1])) for p in poly]; n = len(P)
    if sum(a.x * b.y - b.x * a.y for a, b in zip(P, P[1:] + P[:1])) < 0: P = P[::-1]
    def out(i): a, b = P[i] - P[i - 1], P[(i + 1) % n] - P[i]; q = V((a.y, -a.x)).normalized() + V((b.y, -b.x)).normalized(); return q.normalized() if q.length > 1e-6 else V((0, 0))
    I = [P[i] - out(i) * bevel for i in range(n)]; ins = []
    def gap(p): return min((p - (a + (b - a) * max(0, min(1, (p - a).dot(b - a) / max(1e-12, (b - a).length_squared))))).length for a, b in zip(P, P[1:] + P[:1]))
    def inside(p):
        c = False
        for a, b in zip(P, P[1:] + P[:1]):
            if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x: c = not c
        return c
    if step:
        x0, x1, y0, y1 = min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P); j = 0; y = y0 + step * .5
        while y < y1:
            x = x0 + step * (.25 + .5 * (j % 2))
            while x < x1:
                q = V((x, y))
                if inside(q) and gap(q) > bevel + step * .45: ins.append(q)
                x += step
            y += step * .87; j += 1
    co, _, tri, *_ = delaunay_2d_cdt(I + ins, [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-7); top = lambda p: z + h + (crown * (1 - (1 - min(1, gap(p) / reach)) ** 2) if crown else 0)
    vs = [V((p.x, p.y, top(p))) for p in co]; fs = []
    for t in tri: a, b, c = (co[i] for i in t[:3]); fs.append(tuple(t) if (b - a).cross(c - a) > 0 else tuple(t)[::-1])
    k = len(vs); near = [min(range(len(co)), key=lambda j, i=i: (co[j] - I[i]).length) for i in range(n)]
    vs += [V((p.x, p.y, z + h * side * (not one))) for p in P] + ([] if one else [V((p.x, p.y, z)) for p in P])
    if one: fs += [(near[i], k + i, k + (i + 1) % n, near[(i + 1) % n]) for i in range(n)]
    for i in range(0 if one else n): j = (i + 1) % n; fs += [(near[i], k + i, k + j, near[j]), (k + i, k + n + i, k + n + j, k + j)]
    return mk(vs, fs, mat, lump=lump)


def dots(pts, mats, n=6, soft=True):
    """many small domes in one piece. pts = [(x, y, z, radius, height, color index), ...]"""
    vs, fs, idx = [], [], []; r = random.Random(nm('dots'))
    for x, y, z, q, h, m in pts:
        a0 = r.random() * 6; k = len(vs); lev = ((1, 0), (.72, .75)) if soft else ((1, 0),)
        for w, t in lev: vs += [V((x + q * w * math.cos(a0 + TAU * i / n), y + q * w * math.sin(a0 + TAU * i / n), z + h * t)) for i in range(n)]
        vs.append(V((x, y, z + h))); T = len(vs) - 1; L = k + (len(lev) - 1) * n
        if soft: fs += [(k + i, k + (i + 1) % n, L + (i + 1) % n, L + i) for i in range(n)]
        fs += [(L + i, L + (i + 1) % n, T) for i in range(n)]; idx += [m] * (n * len(lev))
    return mk(vs, fs, mats, idx)


def rug(name, o, amp=.0011, freq=9, seed=0):
    """lay it down: the floor is not quite even and neither is the rug"""
    s = V((seed * 3.7 + 2, seed * 1.3, 5)); warp(o, lambda p: V((p.x + .0022 * noise.noise(V((p.y * 14, seed, 1))), p.y + .0022 * noise.noise(V((p.x * 14, seed, 9))), p.z + amp * (.6 + noise.noise(V((p.x, p.y, 0)) * freq + s))))); a = build(name, o, 2200, ao=.012, dark=.30)
    for q in o:
        if q.get('under'): q['dark'] = .72                                    # wide cloth under other pieces: their hidden corners must not stain it
    return a
def under(o): o['under'] = 1; return o


# ================================================================ rugs
@piece
def rugWave():
    r = random.Random('wave'); hx, hy = .164, .128; out = edge_len(rrect(hx, hy, .036), .026); deep, foam = clay('#1F4B78'), clay('#F7F1E2'); o = [under(felt(out, 0, .0035, deep, step=.034))]
    o.append(cord(out, .0092, .0085, [clay('#173A60'), clay('#2C669A')], step=.0125, closed=True, twist=.5, bump=.12, pick=lambda i: i % 2))
    W = .080
    for j, (y0, n, x0, h) in enumerate(((.040, 4, -.156, '#7CC0C4'), (-.030, 4, -.166, '#4C9DB4'), (-.102, 4, -.156, '#3580AA'))):
        top = []
        for i in range(n):
            x = x0 + i * W; top += [(x + .004, y0 + .010), (x + .026, y0 + .026), (x + .046, y0 + .046), (x + .064, y0 + .047), (x + .066, y0 + .022)]
        lo, hi = -hx + .010, hx - .010; top = [(max(lo, min(hi, x)), y) for x, y in top]; poly = [(lo, y0), (0, y0 - .004), (hi, y0), (hi, y0 + .012)] + top[::-1]; keep = [poly[0]]
        for p in poly[1:]:
            if math.dist(p, keep[-1]) > .004: keep.append(p)
        o.append(felt(keep, .003, .0022, clay(h), bevel=.0015))
        for i in range(n):                                                     # a comber: one roll of white wool, up the back, over the top and in
            x = x0 + i * W + r.uniform(-.002, .002); k = r.uniform(.94, 1.06); pts = [(x - .006, y0 + .006), (x + .012, y0 + .013), (x + .031, y0 + .034 * k), (x + .052, y0 + .054 * k), (x + .071, y0 + .047 * k), (x + .073, y0 + .029), (x + .058, y0 + .023), (x + .053, y0 + .033)]
            pts = [(max(-hx + .012, min(hx - .012, a)), b) for a, b in pts]; o.append(cord(pts, lambda t: .0030 + .0040 * math.sin(PI * min(1, .12 + t * .92)) ** .8, lambda t: .0030 + .0022 * math.sin(PI * min(1, .1 + t)), foam, step=.0135, z=.0045))
    return rug('rugWave', o, seed=1)


@piece
def rugFish():
    r = random.Random('fish'); C = (-.014, 0); body = lambda a: 1 / ((abs(math.cos(a)) / .134) ** 2.15 + (abs(math.sin(a)) / .096) ** 2.0) ** (1 / 2.07); B = polar(body, 34, y=1, c=C)
    fin = polar(lambda a: body(a) + (.030 * sm(2.95, 2.45, abs((a + PI) % TAU - PI)) * sm(.10, .5, abs((a + PI) % TAU - PI)) + .001) * (1 + .20 * math.cos(a * 26)), 78, c=C)
    o = [felt(fin, 0, .0040, clay('#F0D9A6'), bevel=.003)]
    tail = [(.094, -.020), (.118, -.026), (.150, -.054), (.170, -.058), (.163, -.036), (.176, -.020), (.165, -.002), (.177, .016), (.164, .032), (.171, .055), (.150, .052), (.118, .024), (.094, .020)]; o.append(felt(tail, 0, .0050, clay('#F0D9A6'), bevel=.003))
    for y in (-.034, -.018, 0, .016, .032): o.append(cord([(.112, y * .42), (.158, y * 1.15)], lambda t: .0028 - .0010 * t, .0018, clay('#D98F3C'), step=.024, z=.0045))
    for i in range(26):                                                        # fin rays
        a = .42 + (TAU - .84) * i / 25
        if abs(a - PI) < .5: continue
        q = body(a); c, s = math.cos(a), math.sin(a); o.append(cord([(C[0] + c * (q - .002), C[1] + s * (q - .002)), (C[0] + c * (q + .023), C[1] + s * (q + .023))], .0022, .0018, clay('#DDA54C'), step=.03, z=.0036))
    o.append(under(felt(B, 0, .0052, clay('#D79A35'), bevel=.005, step=.028, crown=.0038, reach=.05))); up = lambda x, y: .0052 + .0038 * (1 - (1 - min(1, max(0, body(math.atan2(y, x - C[0])) - math.hypot(x - C[0], y)) / .05)) ** 2) - .0006
    for x, y, q in ((.034, .050, .0150), (.064, -.018, .0135), (.004, -.062, .0130), (.044, -.056, .0095), (.080, .028, .0100), (.026, .000, .0120), (-.034, -.074, .0080), (.092, -.004, .0070)): o.append(felt(polar(q, 9, r.random(), c=(x, y)), up(x, y) - .001, .0026, clay('#C2502C'), bevel=.002, one=True)); o.append(felt(polar(q * .45, 6, r.random(), c=(x, y)), up(x, y) + .001, .0014, clay('#EC8A48'), bevel=.001, one=True))
    # the face: both eyes on the one side, and quite happy about it
    o.append(cord([(-.130, .000), (-.124, -.026), (-.100, -.050), (-.066, -.054), (-.038, -.038), (-.030, -.018)], lambda t: .0044 + .0018 * math.sin(PI * t), .0036, clay('#6E2A1C'), step=.015, z=.0070)); o.append(felt(polar(.0125, 9, c=(-.016, -.018)), up(-.016, -.018) - .001, .0024, clay('#EE9A78'), bevel=.002, one=True))
    for x, y, q, a in ((-.092, .030, .0245, .2), (-.034, .046, .0275, -.1)):
        z = .0072; o.append(knob((x, y, z), (q * 1.22, q * 1.22, .0052), clay('#A86A22'), seg=11, rows=4)); o.append(knob((x, y - .001, z + .002), (q, q, .0070), clay(WHITE, .7), seg=11, rows=4, lump=.02)); o.append(knob((x - .002, y - q * .26, z + .0082), (q * .52, q * .52, .0034), clay(BLACK, 1), seg=10, rows=4, lump=0)); o.append(knob((x + .003, y - q * .06, z + .0112), (.0044, .0044, .0014), clay(WHITE, .9), seg=6, rows=3))
    return rug('rugFish', o, amp=.0009, seed=2)


@piece
def rugStar():
    r = random.Random('star'); n = 17; o = []; plum, org = clay('#6B3560'), clay('#E9822F'); hub = polar(lambda a: .096 + .010 * math.cos(a * n), n * 2)
    o.append(felt(hub, 0, .0040, plum, bevel=.003)); tips = []
    for i in range(n):
        a = TAU * i / n; L = .160 * r.uniform(.95, 1.03); b = r.uniform(.10, .20); P = [(q * math.cos(a + b * (q / .16) ** 2), q * math.sin(a + b * (q / .16) ** 2)) for q in (.034, .068, .100, .132, L)]
        o.append(cord([P[1], P[2], P[3], (P[4][0] * 1.035, P[4][1] * 1.035)], lambda t: .0185 - .0030 * t - .0075 * sm(.72, 1, t), .0042, plum, step=.026)); o.append(cord(P, lambda t: .0072 + .0068 * math.sin(PI * min(1, .18 + t * .62)) - .0066 * sm(.70, 1, t), lambda t: .0050 - .0026 * sm(.75, 1, t), org, step=.0245, z=.0036, prof=((-1, 0), (-.5, .92), (.5, .92), (1, 0))))
        tips += [(*K._cr(*[V(P[max(0, min(4, k + j))]) for j in (-1, 0, 1, 2)], 0), .0072, q, .0032, 0) for k, q in ((1, .0046), (2, .0050), (3, .0040))]
    o.append(dots(tips, [clay('#F8E3B4')], n=5, soft=False)); o.append(felt(polar(lambda a: .046 + .003 * math.cos(a * n), 34), .003, .0052, plum, bevel=.004, one=True))
    o.append(dots([(.034 * math.cos(TAU * i / 11), .034 * math.sin(TAU * i / 11), .0078, .0062, .0036, 0) for i in range(11)], [clay('#EDB548')], n=6)); o.append(dots([(0, 0, .0085, .0150, .0042, 0)], [org], n=11)); o.append(dots([(0, 0, .0118, .0060, .0024, 0)], [clay('#F8E3B4')], n=7))
    return rug('rugStar', o, seed=3)


@piece
def rugRope():
    w = .0146; n = 8; st = .038; P = [(-st, -w * .60), (0, -w * .60)]                                         # an oval coil: half circles pulled apart
    for k in range(n):
        for i in range(10): t = PI * i / 10; q = w * .62 + (k + i / 10) * w * .97; s = 1 if k % 2 == 0 else -1; P.append((s * (st + q * math.sin(t)), s * -q * math.cos(t)))
    q = w * .62 + n * w * .97; path = along(P + [(-st - .004, -q), (-.012, -q + .001), (.014, -q + .010), (.032, -q + .024), (.044, -q + .040)], .0128); N = len(path); cs = [clay('#E2BD80'), clay('#D3A763'), clay('#2F7F86')]
    path = [V((p.x, p.y, .0062 * sm(N - 8, N - 4, i) - .0050 * sm(N - 3, N - 1, i))) for i, p in enumerate(path)]           # the end climbs over its neighbor and dives between the coils
    o = [under(felt([(p.x * .97, p.y * .97) for p in along(polar(lambda a: 1 / math.sqrt((math.cos(a) / (st + q * .99)) ** 2 + (math.sin(a) / (q * .99)) ** 2), 26), .03, True)], 0, .0024, clay('#6E4526'), one=True)), cord(path, w * .84, .0098, cs, raw=True, twist=.95, bump=.09, pick=lambda i: 2 if i % 11 == 0 else i % 2)]
    for i in (N - 11, N - 10, N - 9): p, d = path[i], (path[i + 1] - path[i - 1]).normalized(); s = V((d.y, -d.x, 0)); o.append(cord([p + s * w * k for k in (-1.10, -.55, .55, 1.10)], .0046, lambda t: .0030 + .0088 * math.sin(PI * min(1, max(0, t))) ** .35, clay('#B8402C'), step=.0095, z=0))
    return rug('rugRope', o, amp=.0008, seed=4)


@piece
def rugCheck():
    r = random.Random('check'); nx, ny, sx, sy = 7, 5, .0415, .0465; X = [[((i - nx / 2) * sx + r.uniform(-.0034, .0034), (j - ny / 2) * sy + r.uniform(-.0034, .0034)) for j in range(ny + 1)] for i in range(nx + 1)]; cr, ru = ['#F3E6C8', '#EFDDB8', '#F6EBD2'], ['#B4502E', '#C15A35', '#A84728']; mats = [clay(h) for h in cr + ru + ['#3E7E78']]; vs, fs, idx = [], [], []
    for i in range(nx):
        for j in range(ny):
            q = [V((*p, 0)) for p in (X[i][j], X[i + 1][j], X[i + 1][j + 1], X[i][j + 1])]; c = sum(q, V()) / 4; h = r.uniform(.0062, .0078); m = r.randrange(3) + 3 * ((i + j) % 2); m = 6 if (i, j) == (4, 1) else m; k = len(vs)
            for s, z in ((1.0, .0022), (.90, .0055), (.70, h)): vs += [c + (p - c) * s + V((0, 0, z)) for p in q]
            vs.append(c + V((0, 0, h + .0006)))
            for a, b in ((0, 4), (4, 8)): fs += [(k + a + t, k + a + (t + 1) % 4, k + b + (t + 1) % 4, k + b + t) for t in range(4)]
            fs += [(k + 8 + t, k + 8 + (t + 1) % 4, k + 12) for t in range(4)]; idx += [m] * 12
    o = [mk(vs, fs, mats, idx, lump=.0004)]; hx, hy = nx * sx / 2 + .004, ny * sy / 2 + .004; o.append(cord(edge_len(rrect(hx, hy, .010, 2), .03), .0066, .0080, [mats[4], clay('#8E3A20')], step=.0140, closed=True, twist=.6, bump=.10, pick=lambda i: i % 2))
    for s in (-1, 1):                                                          # the fringe, tied in bunches
        for i in range(13):
            y = (i - 6) * .0180 + r.uniform(-.002, .002); L = r.uniform(.020, .029); d = r.uniform(-.005, .005); o.append(cord([(s * (hx + .003), y), (s * (hx + .003 + L * .5), y + d * .3), (s * (hx + .003 + L), y + d)], lambda t: .0030 + .0036 * t - .0024 * sm(.85, 1, t), lambda t: .0058 - .0022 * t, clay(cr[i % 3]), step=.012)); o.append(dots([(s * (hx + .0075), y, .0045, .0044, .0032, 0)], [mats[4]], n=5, soft=False))
    c = X[4][1]; p = lambda a, b: (lerp(X[4][1][0], X[5][2][0], a), lerp(X[4][1][1], X[5][2][1], b))
    for a, b in ((.16, .14), (.5, .10), (.84, .15), (.90, .5), (.85, .86), (.5, .90), (.15, .85), (.10, .5)): x, y = p(a, b); e = .0052; d = (0, e) if .3 < a < .7 else (e, 0) if .3 < b < .7 else (e * .7 * (1 if a > .5 else -1), e * .7 * (1 if b > .5 else -1)); o.append(cord([(x - d[0], y - d[1]), (x + d[0], y + d[1])], .0018, .0018, clay('#F3E6C8'), step=.012, z=.0052))
    return rug('rugCheck', o, seed=5)


@piece
def rugSail():
    r = random.Random('sail'); A, B, C, D = (-.166, -.104), (.158, -.128), (.150, .072), (-.104, .134)     # tack, clew, peak, throat of an old lugsail
    def f(u, v):
        x = lerp(lerp(A[0], B[0], u), lerp(D[0], C[0], u), v); y = lerp(lerp(A[1], B[1], u), lerp(D[1], C[1], u), v); return x + .012 * math.sin(PI * v) * (1 - 2 * u), y - .010 * math.sin(PI * u) * (1 - v) - .008 * math.sin(PI * u) * v
    n = 7; us = []
    for i in range(n): us += [(i + .03) / n, (i + .5) / n, (i + .97) / n]
    nv = 6; vs, fs, idx = [], [], []
    for a, u in enumerate(us):
        for j in range(nv + 1): vs.append(V((*f(u, j / nv), (.0056 if a % 3 == 1 else .0040) + .0008 * math.sin(j * 2.1 + a))))
    for a in range(len(us) - 1):
        for j in range(nv): k = a * (nv + 1) + j; fs.append((k, k + nv + 1, k + nv + 2, k + 1)); idx.append((a // 3) % 2)
    o = [mk(vs, fs, [clay('#C9604A'), clay('#F1E3C4')], idx, lump=.0004)]
    for i in range(1, n): o.append(cord([f(i / n, .02), f(i / n + .004, .5), f(i / n, .98)], .0020, .0014, clay('#A8563F' if i % 2 else '#B9654C'), step=.06, z=.0036))
    m = .010; rim = [f(u, 0) for u in (.02, .25, .5, .75, .98)] + [f(1, v) for v in (.04, .35, .65, .96)] + [f(u, 1) for u in (.98, .75, .5, .25, .02)] + [f(0, v) for v in (.96, .65, .35, .04)]; o.append(cord(rim, .0068, .0088, [clay('#D9B377'), clay('#BF9252')], step=.0125, closed=True, twist=1.1, bump=.13, pick=lambda i: i % 2))
    for (x, y), a in ((A, 3.9), (B, 5.5), (C, .6), (D, 2.0)):                                               # a rope eye at each corner
        c = V((x + .006 * math.cos(a), y + .006 * math.sin(a), 0)); L = polar(.0115, 9, c=(c.x, c.y)); o.append(cord(L, .0044, .0070, [clay('#D9B377'), clay('#BF9252')], step=.008, closed=True, twist=.9, bump=.12, pick=lambda i: i % 2))
    for u, v in [(x, .075) for x in (.215, .50, .785)] + [(.945, y) for y in (.10, .50)] + [(.055, y) for y in (.10, .50)] + [(x, .93) for x in (.07, .36, .64, .93)]:
        x, y = f(u, v); o.append(cord(polar(.0070, 8, c=(x, y)), .0030, .0030, clay(BRASS, .7), step=.0055, closed=True, z=.0040, prof=((-1, 0), (0, 1), (1, 0)))); o.append(dots([(x, y, .0040, .0048, .0006, 0)], [clay('#4A2A1E')], n=6, soft=False))
    for u0, v0, u1, v1, h, e in ((.60, .22, .80, .56, '#3E7E78', .03), (.20, .56, .36, .80, '#DBA23C', -.03)):
        q = [f(u0, v0 + e), f(u1, v0), f(u1 - .01, v1), f(u0 + .01, v1 + e)]; o.append(felt(edge_len(q, .03), .0040, .0034, clay(h), bevel=.0025, step=.03))
        for a, b in zip(q, q[1:] + q[:1]):
            k = max(2, round(math.dist(a, b) / .015)); d = V((b[0] - a[0], b[1] - a[1])).normalized(); s = V((d.y, -d.x))
            for i in range(k): p = V(a).lerp(V(b), (i + .5) / k); o.append(cord([p - s * .0056, p + s * .0040], .0018, .0018, clay('#FBF2DC'), step=.011, z=.0062))
    return rug('rugSail', o, amp=.0014, seed=6)


@piece
def rugMoon():
    r = random.Random('moon'); R = .154; o = [under(felt(polar(R, 32), 0, .0040, clay('#2A3460'), step=.040))]; o.append(cord(polar(R + .004, 40), .0098, .0090, [clay('#1C2346'), clay('#39457A')], step=.0140, closed=True, twist=.6, bump=.12, pick=lambda i: i % 2)); o.append(cord(polar(R - .013, 36), .0026, .0024, clay('#C9A24A', .2), step=.030, closed=True, z=.0036, prof=((-1, 0), (0, 1), (1, 0))))
    pale, dim = clay('#F6ECCB'), clay('#46558C'); o.append(felt(polar(lambda a: .0565 + .0012 * math.sin(a * 5), 26), .0034, .0036, pale, bevel=.005, step=.026, crown=.0022, reach=.03, one=True))
    for x, y, q in ((-.024, .022, .0150), (-.004, .034, .0070), (.030, .016, .0088), (.022, -.022, .0125), (.000, -.004, .0062), (-.030, -.018, .0075), (-.012, -.036, .0060)): o.append(felt(polar(q, 9, c=(x, y)), .0072, .0018, clay('#DCC792'), bevel=.003, one=True))
    q, D = .0245, .1070
    for i in range(8):                                                         # new moon at the back, full in front, waxing on the one side and waning on the other
        a = PI / 2 - TAU * i / 8; c = V((D * math.cos(a), D * math.sin(a))); k = math.cos(TAU * i / 8); s = 1 if i <= 4 else -1; o.append(felt(polar(q, 14, c=c), .0036, .0014, dim, bevel=.0015, one=True))
        if i == 0: o.append(cord(polar(q - .003, 13, c=c), .0024, .0022, pale, step=.011, closed=True, z=.0046)); continue
        if i == 4: o.append(felt(polar(q, 14, c=c), .0044, .0034, pale, bevel=.0030, one=True)); continue
        m = 8; arc = [(c.x + s * q * math.cos(t), c.y + q * math.sin(t)) for t in [-PI / 2 + PI * j / m for j in range(m + 1)]]; term = [(c.x + s * k * q * math.cos(t), c.y + q * math.sin(t)) for t in [PI / 2 - PI * j / m for j in range(1, m)]]; o.append(felt(arc + term, .0044, .0034, pale, bevel=.0024, one=True))
    for i in range(16):                                                        # stars
        a = PI / 2 + TAU * (i + .5) / 8 + (.0 if i < 8 else .06); d = (.131 if i < 8 else .075) + r.uniform(-.003, .003); z = .0040; x, y = d * math.cos(a), d * math.sin(a); e = r.uniform(.0070, .0092) * (1 if i < 8 else .8); o.append(mk([(x + e * (1 if j % 2 == 0 else .38) * math.cos(TAU * j / 8), y + e * (1 if j % 2 == 0 else .38) * math.sin(TAU * j / 8), z) for j in range(8)] + [(x, y, z + .0030)], [(j, (j + 1) % 8, 8) for j in range(8)], clay('#F0C65A', .2)))
    return rug('rugMoon', o, amp=.0009, seed=7)


@piece
def rugMeadow():
    r = random.Random('mead'); shape = lambda a: .148 + .016 * math.sin(a * 2 + .7) + .012 * math.sin(a * 3 + 2) + .007 * math.sin(a * 5 + 1); o = [felt(polar(shape, 44, y=.93), 0, .0050, clay('#748A3E'), bevel=.005, step=.034, crown=.0012, lump=.0008)]
    o.append(cord(polar(lambda a: shape(a) - .001, 44, y=.93), lambda t: .0100 + .0028 * math.sin(t * 70), lambda t: .0056 + .0014 * math.sin(t * 90), [clay('#66803A'), clay('#748A3E')], step=.0200, closed=True, bump=.12, pick=lambda i: i % 2))
    for x, y, q, h in ((-.062, .046, .050, '#8FA24C'), (.070, -.040, .046, '#8FA24C'), (.052, .070, .036, '#5F7834'), (-.078, -.050, .036, '#5F7834'), (.0, -.006, .030, '#9DB05A')): o.append(felt(polar(lambda a: q * (1 + .16 * math.sin(a * 3 + x * 90) + .08 * math.sin(a * 5)), 15, c=(x, y)), .0050, .0020, clay(h), bevel=.004, one=True, lump=.0006))
    vs, fs, idx = [], [], []; spots = [(-.100, .012), (.006, .058), (.102, .020), (.030, -.092), (-.034, -.076), (-.016, .100), (.112, -.058), (-.118, -.026), (.030, .020), (-.050, -.018), (.080, .094), (-.092, .086)]
    for i in range(97):                                                        # grass: little leaning blades in threes
        a = r.random() * TAU; q = math.sqrt(r.random()) * .93 if i < 72 else r.uniform(.94, 1.03); R_ = shape(a) * q; p = V((R_ * math.cos(a), R_ * .93 * math.sin(a), .0055 if i < 72 else .0034))
        if any(math.dist(p[:2], s) < .017 for s in spots) or (p.x + .004) ** 2 + (p.y + .030) ** 2 < .0009: continue
        for _ in range(2 if i % 2 else 3): b = r.random() * TAU; t = p + V((r.uniform(-.006, .006), r.uniform(-.006, .006), 0)); k = len(vs); e = .0034; vs += [t + V((e * math.cos(b + j * TAU / 3), e * math.sin(b + j * TAU / 3), 0)) for j in range(3)] + [t + V((r.uniform(-.005, .005), r.uniform(-.005, .005), r.uniform(.0065, .0100)))]; fs += [(k, k + 1, k + 3), (k + 1, k + 2, k + 3), (k + 2, k, k + 3)]; idx += [i % 3] * 3
    o.append(mk(vs, fs, [clay('#5C7832'), clay('#8EA548'), clay('#A9BC62')], idx))
    for i, (x, y) in enumerate(spots):                                         # daisies
        n = 7; q = r.uniform(.0120, .0150); a0 = r.random() * 3; vs, fs = [], []; z = .0088
        for j in range(n): a = a0 + TAU * j / n; c, s = math.cos(a), math.sin(a); k = len(vs); vs += [V((x, y, z)) + V((c * d * q - s * w * q, s * d * q + c * w * q, h)) for d, w, h in ((.25, -.14, .0008), (.72, -.30, .0024), (1.0, 0, .0004), (.72, .30, .0024), (.25, .14, .0008))]; fs.append((k, k + 1, k + 2, k + 3, k + 4))
        o.append(mk(vs, fs, clay('#FBF6E8'))); o.append(dots([(x, y, z + .0004, q * .40, .0044, 0)], [clay('#EDB13C')], n=6))
    # and somebody crossing it, in no hurry
    s = V((-.004, -.032, .0068)); o.append(line([s + V((-.024, .004, .0030)), s + V((-.008, .001, .0042)), s + V((.012, 0, .0046)), s + V((.026, -.003, .0085)), s + V((.031, -.004, .0125))], [.0022, .0050, .0058, .0056, .0044], clay('#E3B98C', .3), seg=6, per=2, cap=True)); c = s + V((-.002, 0, .0120))
    sp = [c + V((q * math.cos(a), -.0050 * (t * .9), q * math.sin(a))) for t in [i / 15 for i in range(16)] for a, q in [(-.6 - t * 11.5, .0094 * (1 - t) ** .8)]]; o.append(line(sp, [.0068 * (1 - .62 * i / 15) for i in range(16)], clay('#B8502E', .45), seg=6, per=1, cap=True))
    for t in (-.0022, .0026): o.append(line([s + V((.031, -.004 + t, .0140)), s + V((.0345, -.005 + t * 2, .0225))], [.0012, .0014], clay('#E3B98C'), seg=4, per=1)); o.append(knob(s + V((.0348, -.005 + t * 2, .0232)), .0023, clay(BLACK, 1), seg=5, rows=3))
    return rug('rugMeadow', o, amp=.0012, seed=8)


# ================================================================ chairs. Seat .086 up, facing -Y
OAKD, HONEYW = '#6B4128', '#C98F52'
def tilt(objs, a, c=(0, 0, 0)):
    """lean a group about the x axis through c"""
    M = Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Translation(-V(c))
    for o in objs: o.data.transform(M)
    return objs
def face(o, x, z, y0=-1, d=(0, 1, 0)):
    """where a line from the front first meets a piece: (point, normal)"""
    me = o.data; t = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); p, n, *_ = t.ray_cast(V((x, y0, z)), V(d)); return p, n
def tufts(o, pts, r, d, q, mat):
    """buttons pulled deep into the stuffing"""
    at = [face(o, x, z) for x, z in pts]; dimple(o, [(p, -n) for p, n in at], r, d); return studs([(p - n * d * .42, n) for p, n in at], q, mat, seg=6)
def dimple(o, pts, r, d):
    """press buttons in: everything within r of a point moves d along the given way"""
    pts = [(V(p), V(n).normalized()) for p, n in pts]
    def f(p):
        for c, n in pts:
            q = (p - c); q -= n * q.dot(n); k = q.length / r
            if k < 1 and (p - c).dot(n) < r: p = p + n * d * (1 - k * k) ** 2
        return p
    return warp(o, f)
def shell(f, nu, nv, mats, thick=.004, pick=None, lump=.0004, ends=True):
    """a sheet with a front, a back and a rim. f(u, v) -> point; the front faces du x dv. mats = [front, back, rim]"""
    e = 1e-3; P = lambda u, v: V(f(u, v)); g = [[P(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]
    def nn(i, j): u, v = i / nu, j / nv; return (P(min(1, u + e), v) - P(max(0, u - e), v)).cross(P(u, min(1, v + e)) - P(u, max(0, v - e))).normalized()
    vs = [p for r in g for p in r]; k = len(vs); vs += [g[i][j] - nn(i, j) * thick for i in range(nu + 1) for j in range(nv + 1)]; w = nv + 1; fs, idx = [], []; at = lambda i, j: i * w + j
    for i in range(nu):
        for j in range(nv): m = pick((i + .5) / nu, (j + .5) / nv) if pick else 0; fs += [(at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)), (k + at(i, j + 1), k + at(i + 1, j + 1), k + at(i + 1, j), k + at(i, j))]; idx += [m, 1]
    path = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    for a, b in zip(path, path[1:] + path[:1]): fs.append((at(*b), at(*a), k + at(*a), k + at(*b))); idx.append(2 if len(mats) > 2 else 1)
    return mk(vs, fs, mats, idx, lump=lump)
def pad(loc, size, mat, power=.62, rot=(0, 0, 0), w=1.0, **k): k.setdefault('dents', 5); k.setdefault('dent', .003); k.setdefault('dr', .02); return heavy(ell(nm('pad'), loc, size, mat, power=power, rot=rot, **k), w)


@piece
def chairBoat():
    r = random.Random('boat'); o = []; Ht = .212; blue, cream, rust = clay('#33678E', .25), clay('#C9DFD3', .1), clay('#B8472B', .25)
    b = lambda v: .077 + .012 * math.sin(PI * min(1, v * 1.25)) - .026 * max(0, v - .45) ** 1.5 * 2.4; yg = lambda v: -.050 + .012 * v + .010 * math.sin(PI * v); yk = lambda v: .078 - .050 * max(0, v - .35) ** 1.7 * 2.0
    def sec(u, v, g=0): a = u * PI / 2; s, c = math.sin(a), abs(math.cos(a)); return V((math.copysign(abs(s) ** .82, s) * (b(v) + g), yg(v) + (yk(v) + g - yg(v)) * c ** .72, .004 + v * (Ht - .004)))
    # lapped planks outside, smooth boards inside
    n = 7; us = []; vs, fs, idx = [], [], []; nv = 6
    for i in range(n): us += [(-1 + 2 * i / n, .0095 if i < n / 2 else .0040), (-1 + 2 * (i + 1) / n, .0040 if i < n / 2 - 1 else .0095)]
    us[n - 1] = (us[n - 1][0], .0095); us[n] = (us[n][0], .0095)
    for u, g in us: vs += [sec(u, j / nv, g) for j in range(nv + 1)]
    for i in range(len(us) - 1):
        for j in range(nv): k = i * (nv + 1) + j; fs.append((k, k + 1, k + nv + 2, k + nv + 1)); idx.append(0 if i % 2 == 0 and i // 2 != 3 else 1 if i % 2 else 2)
    q = mk(vs, fs, [blue, clay('#24506F'), clay('#EADBB8', .2)], idx, lump=.0006); H.face_away(q, (0, 0, .1)); H.lean(q) if False else None; o.append(q)
    m = 14; vs, fs, idx = [], [], []
    for i in range(m + 1): vs += [sec(-1 + 2 * i / m, j / nv, -.0015 * (i % 2)) for j in range(nv + 1)]
    for i in range(m):
        for j in range(nv): k = i * (nv + 1) + j; fs.append((k, k + nv + 1, k + nv + 2, k + 1)); idx.append((i // 2) % 2)
    o.append(mk(vs, fs, [cream, clay('#A9CBC0', .1)], idx, lump=.0004))
    for v in (.56, .74, .90): o.append(line([sec(u, v, -.003) for u in (-.98, -.7, -.35, 0, .35, .7, .98)], .0050, clay(HONEYW, .1), seg=5, per=2))
    for s in (-1, 1): o.append(line([sec(s, v, .003) + V((0, -.002, 0)) for v in (-.01, .2, .4, .6, .8, 1.0)], [.0080] * 6, rust, seg=7, per=2, cap=True))
    # the transom makes the roof, with a notch for the sculling oar
    T = [sec(u, 1, .012) for u in [(-1 + 2 * i / 12) for i in range(13)]]; T = [(p.x, p.y) for p in T]; T[0] = (T[0][0], T[0][1] - .004); T[-1] = (T[-1][0], T[-1][1] - .004); fr = [(.020, T[0][1] - .010), (.012, T[0][1] + .006), (-.012, T[0][1] + .006), (-.020, T[0][1] - .010)]; t = felt(T[::1] + fr, Ht - .006, .013, rust, bevel=.004); tilt([t], .10, (0, .02, Ht)); o.append(t); t = felt([(p[0] * .74, .016 + (p[1] - .016) * .66) for p in T], Ht + .006, .0030, clay('#F0E2C2', .1), bevel=.003, one=True); tilt([t], .10, (0, .02, Ht)); o.append(t)
    # thwart, cushion, a rope stowed underneath, and the rowlocks for elbows
    o.append(felt([(lambda q: (q.x, q.y))(sec(u, .31, -.003)) for u in [-1 + i / 6 for i in range(13)]], .062, .0115, clay('#B27A44', .15), bevel=.003)); o.append(puff((0, -.004, .0815), (.066, .050, .0130), clay('#D2553A'), power=.62, press=((( 0, 0, 1), .5, .22),))); o.append(knob((0, -.004, .0918), (.0080, .0080, .0032), clay('#F0E2C2'), seg=8, rows=3))
    for z, q in ((.008, .040), (.022, .036), (.035, .030)): o.append(loop((.012, -.012, z), (q, q * .72), .0082, clay('#D3AE72' if z != .022 else '#C49A5C'), n=12, sides=5))
    for s in (-1, 1):
        p = sec(s, .52, .004) + V((s * .004, -.004, 0)); o.append(line([p + V((-s * .004, .004, 0)), p + V((s * .006, -.004, 0))], .0058, clay(BRASS, .7), seg=6, per=1)); o.append(loop(p + V((s * .0125, -.0065, 0)), .0092, .0038, clay(BRASS, .7), n=10, sides=5))
    p = sec(1, .52, .004) + V((.0165, -.0105, 0)); a, b = V((p.x + .006, p.y - .002, .004)), V((p.x - .010, p.y + .012, .160)); W_ = clay('#EAD2A0', .15); o.append(line([a, a.lerp(b, .3), b], [.0070, .0056, .0052], W_, seg=6, per=1, cap=True)); d = (b - a).normalized(); M = H._axes(d, (0, 1, 0))
    for z0, z1, w0, w1, h in ((0, .040, .0060, .0150, '#EAD2A0'), (.040, .074, .0150, .0130, '#D2553A')): q = [b + M @ V((x * lerp(w0, w1, t), y * (.0042 - .0010 * t), lerp(z0, z1, t) - .003 * abs(x) * (z1 > .05) * t)) for t in (0, .5, 1) for x, y in ((-1, 0), (-.45, 1), (.45, 1), (1, 0), (.45, -1), (-.45, -1))]; o.append(mk(q, [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for i in range(2) for j in range(6)] + ([tuple(range(12, 18))] if z1 > .05 else []), clay(h, .15))); H.face_away(o[-1], b + d * (z0 + z1) / 2)
    o.append(line([(-.080, -.052, .0085), (0, -.058, .0085), (.080, -.052, .0085)], .0085, clay(OAKD, .1), seg=7, per=2, cap=True)); crook(o, .0014, 9, 41); return build('chairBoat', o, 2100, ao=.045)


@piece
def chairClam():
    r = random.Random('clam'); o = []; n = 9; coral, inn, rim = '#E2705A', '#FBE6D4', '#C9503F'; A = 1.36
    ins = [np.array(K.lin(c)) for c in ('#F2A79A', '#FBE3D2', '#F7C4B4', '#DE6B58')]
    def valve(R, sx, up):
        def f(u, v):
            t = (u * 2 - 1) * A; s = .10 + .90 * v; w = math.cos(t / A * PI * n); q = R * s * (1 + (.030 + .022 * w) * s ** 3) * (1 - .06 * abs(t / A) ** 3); x = sx * math.sin(t) * q; d = math.cos(t) * q; cup = math.sin(PI * min(1, s * .88) ** .9); g = .0045 * w * s
            if up: return V((x, .052 + .020 * s + .024 * cup - g + .012 * s * abs(t / A) * -1, .052 + d))
            return V((x, .058 - d, .046 - .036 * cup + .032 * s ** 2.2 + g))
        return f
    fan = lambda f, hinge, R: (lambda p, c: (lambda s: ins[min(2, int(s * 3))] * (1 - (s * 3 - min(2, int(s * 3)))) + ins[min(2, int(s * 3)) + 1] * (s * 3 - min(2, int(s * 3))))(max(0, min(.999, (p - V(hinge)).length / R))) if c[1] > .55 else c)
    for up, R, sx in ((0, .134, .70), (1, .150, .66)):
        f = valve(R, sx, up); q = shell(f if up else (lambda u, v, f=f: f(u, v)), n * 4, 4, [clay(inn, .35), clay(coral, .15), clay(rim, .2)], thick=.0085); front = V((0, -1, 0)) if up else V((0, 0, 1))
        if sum(p.normal.dot(front) for p in q.data.polygons if p.material_index == 0) < 0: q = (bpy.data.objects.remove(q), shell(lambda u, v, f=f: f(1 - u, v), n * 4, 4, [clay(inn, .35), clay(coral, .15), clay(rim, .2)], thick=.0085))[1]
        o.append(paint(q, fan(f, (0, .055, .048), R * .98)))
    o.append(mk([(x * w, y, z) for z, w, y0, y1 in ((.006, .036, .046, .066), (.020, .050, .044, .072), (.046, .054, .046, .076), (.070, .046, .058, .080), (.084, .030, .066, .080)) for x, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))], [(k * 4 + a, k * 4 + (a + 1) % 4, k * 4 + 4 + (a + 1) % 4, k * 4 + 4 + a) for k in range(4) for a in range(4)] + [(16, 17, 18, 19)], clay(coral, .2), lump=.0012))      # the two square ears where a scallop hinges
    for z, h in ((.030, .0040), (.052, .0046)): o.append(line([(-.050, .0465 + (z > .04) * .004, z), (0, .0440 + (z > .04) * .004, z), (.050, .0465 + (z > .04) * .004, z)], h, clay(rim, .2), seg=4, per=1, cap=True))
    # a pearl big enough to sit on, and a small one for the back
    prl = [np.array(K.lin(c)) for c in ('#FFFBF4', '#E9DCF6', '#FFE6D8', '#CFE3E2')]; sheen = lambda p, c: (lambda k: prl[0] * .55 + prl[1] * .45 * (1 - k) + prl[2] * .45 * k)(max(0, min(1, .5 + 2.2 * noise.noise(p * 16))))
    o.append(paint(knob((0, -.012, .0675), (.0610, .0540, .0205), clay('#F2EAEE', .75), seg=14, rows=6, lump=.015), sheen)); o.append(paint(knob((-.022, .030, .104), (.0235, .0225, .0235), clay('#F2EAEE', .85), seg=13, rows=8, lump=0), sheen))
    for a, q, h in ((-2.35, .044, '#7E8791'), (-.75, .046, '#6B747E'), (.9, .034, '#7E8791'), (2.3, .034, '#6B747E')): o.append(knob((q * math.cos(a), -.004 + q * math.sin(a), .014), (.022, .020, .0145), clay(h, .1), seg=6, rows=3, lump=.10))
    for i in range(5): a = -.9 + TAU * i / 5; o.append(line([(-.050, -.052, .0165), (-.050 + .010 * math.cos(a), -.053 + .008 * math.sin(a), .0150), (-.050 + .019 * math.cos(a), -.053 + .015 * math.sin(a), .0070)], [.0056, .0048, .0026], clay(MUST, .1), seg=5, per=1, cap=True))
    crook(o, .0013, 11, 42); return build('chairClam', o, 2200, ao=.035)


@piece
def chairRock():
    r = random.Random('rock'); o = []; W1, W2, W3 = clay('#C1864A', .15), clay('#A96F3A', .15), clay('#8A5630', .15); X = .064
    for s in (-1, 1):
        o.append(line([(s * X, -.092, .0215), (s * X, -.060, .0110), (s * X, -.015, .0070), (s * X, .035, .0085), (s * X, .078, .0170), (s * X, .100, .0265)], [.0074, .0082, .0082, .0082, .0082, .0074], W3, seg=7, per=2, cap=True))
        for y0, y1 in ((-.050, -.042), (.046, .040)): o.append(line([(s * X, y0, .011), (s * (X - .001), (y0 + y1) / 2, .042), (s * (X - .003), y1, .074)], [.0068, .0092, .0074], W1, seg=7, per=2))
        o.append(line([(s * .058, .046, .078), (s * .060, .060, .130), (s * .062, .078, .196)], [.0084, .0080, .0072], W1, seg=7, per=2)); o.append(knob((s * .0625, .080, .203), .0102, W2, seg=8, rows=4))
        o.append(line([(s * .072, -.040, .080), (s * .074, -.041, .098), (s * .073, -.040, .116)], [.0062, .0082, .0062], W2, seg=7, per=1)); o.append(slab((s * .074, .002, .115), (.021, .112, .0095), W1, ny=3, rot=(-.03, 0, s * .03), bevel=.004, under=True)); o.append(knob((s * .0755, -.054, .1195), (.0125, .0105, .0062), W1, seg=8, rows=4))
    o.append(line([(-X, -.046, .040), (0, -.048, .041), (X, -.046, .040)], .0056, W2, seg=6, per=1)); o.append(slab((0, .000, .0725), (.142, .118, .0130), W1, nx=5, ny=2, bevel=.0055, sag=-.003, under=True))
    for x in (-.036, -.012, .012, .036): o.append(line([(x, .046, .080), (x * 1.03, .058, .130), (x * 1.06, .074, .184)], [.0050, .0056, .0048], W2, seg=6, per=1))
    o.append(beam((-.064, .0765, .189), (.064, .0765, .189), .013, .022, W1, cuts=3))
    # granny's quilt, thrown over the back a little crooked
    cl = ['#3E7E78', '#E3B34A', '#C65D3C', '#F3E6C8', '#8E5A80', '#7E9BB0', '#E58F86', '#F3E6C8', '#7E8F4A']; nx, nf = 5, 7
    def q(u, v):
        x = (u - .5) * .118; t = v * (nf + .0) / nf; d = t * .172; sk = .010 * (u - .5) * (1 - t); w = .0032 * math.sin(u * 13 + 1) * max(0, 1 - t * 1.6)
        if d < .098: z = .108 + d + sk; y = .058 + (z - .125) * .275 - .0165 - w
        elif d < .134: a = (d - .098) / .036 * PI; z = .206 + .0075 * math.sin(a); y = .0805 - .0165 * math.cos(a)
        else: z = .206 - (d - .134); y = .097 + .0
        return V((x + .004 * (1 - t), y, z + (0 if d < .098 else sk)))
    vs, fs, idx = [], [], []; order = [4, 3, 0, 7, 2, 1, 5, 6, 8, 3, 2, 0, 7, 4, 1, 6, 5, 7, 8, 3]
    for i in range(nx):
        for j in range(nf):
            k = len(vs); a, b, c, d = i / nx, (i + 1) / nx, j / nf, (j + 1) / nf; P = [q(*p) for p in ((a, c), (b, c), (b, d), (a, d))]; n = (P[1] - P[0]).cross(P[3] - P[0]).normalized(); m = sum(P, V()) / 4; vs += P + [m + (p - m) * .80 + n * .0044 for p in P] + [m + n * .0050]; h = order[(i * 3 + j * 4) % 20]
            fs += [(k + t, k + (t + 1) % 4, k + 4 + (t + 1) % 4, k + 4 + t) for t in range(4)] + [(k + 4 + t, k + 4 + (t + 1) % 4, k + 8) for t in range(4)]; idx += [h] * 8
    o.append(mk(vs, fs, [clay(c) for c in cl], idx, lump=.0005)); hem = clay('#F3E6C8')
    for e in ([q(u, 0) for u in (0, .25, .5, .75, 1)], [q(0, v) for v in (0, .28, .56, .63, .70, .78, 1)], [q(1, v) for v in (0, .28, .56, .63, .70, .78, 1)]): o.append(line(e, .0040, clay('#B4502E'), seg=5, per=1, cap=True))
    o.append(pad((0, -.004, .0875), (.052, .046, .0070), clay('#3E7E78'), sub=3, dents=3)); crook(o, .0013, 11, 43); return build('chairRock', o, 2200, ao=.030)


@piece
def chairBarrel():
    r = random.Random('barrel'); o = []; n = 18; Rz = lambda z: .0765 + .0125 * math.sin(PI * min(1, max(0, z / .185))); wood = [clay(h, .1) for h in ('#A56A3A', '#96602F', '#B2763F', '#8C5629')]; inw = clay('#C08A50', .05)
    ht = lambda a: lerp(.186, .072, sm(.60, 2.05, a)) + .010 * math.exp(-((a - 1.35) / .30) ** 2)                                  # a: how far round from the back
    T = .0085; vs, fs, idx = [], [], []
    for i in range(n):                                                         # staves, each its own height
        a0, a1 = TAU * (i + .035) / n, TAU * (i + .965) / n; am = (a0 + a1) / 2; w = lambda a: ht(abs((a + PI) % TAU - PI)); j_ = r.uniform(-.0015, .0015); h, h0, h1 = w(am) + j_, w(a0) + j_, w(a1) + j_; D = lambda a, q, z: V((q * math.sin(a), q * math.cos(a), z)); m = r.randrange(4); k = len(vs); zs = [0, .045, .09, h] if h > .11 else [0, .03, h]; b = .0022
        for z in zs[:-1] + [None]: q = Rz(h if z is None else z); vs += [D(a0, q - b, h0 - .004 if z is None else z), D(am, q + .0008, h - .004 if z is None else z), D(a1, q - b, h1 - .004 if z is None else z)]
        L = len(zs); vs += [D(a0, Rz(h) - b - .003, h0), D(am, Rz(h) - .002, h + .0006), D(a1, Rz(h) - b - .003, h1), D(a0, Rz(h) - T, h0), D(am, Rz(h) - T, h + .0006), D(a1, Rz(h) - T, h1), D(a0, Rz(.06) - T, .058), D(am, Rz(.06) - T, .058), D(a1, Rz(.06) - T, .058)]
        for j in range(L + 2):
            for t in range(2): p = k + j * 3 + t; fs.append((p, p + 3, p + 4, p + 1)); idx.append(m if j < L + 1 else 4)
        for e, w in ((0, 1), (2, 0)):
            rail_ = [k + j * 3 + e for j in range(L + 3)]; f = [rail_[L - 2 if L > 3 else 1], rail_[L - 1], rail_[L], rail_[L + 1], rail_[L + 2]]; fs.append(tuple(f if w else f[::-1])); idx.append(m)
    top = lambda i: ht(abs((TAU * i / n + PI) % TAU - PI)) - .007; lv = (.02, .3, .6, 1); L_ = [V(((Rz(top(i) * t) - g) * math.sin(TAU * i / n), (Rz(top(i) * t) - g) * math.cos(TAU * i / n), top(i) * t)) for g in (.0035, .0050) for i in range(n) for t in lv]; f = []      # dark between the staves
    for g in (0, 1):
        for i in range(n):
            for j in range(3): a, b = g * n * 4 + i * 4 + j, g * n * 4 + ((i + 1) % n) * 4 + j; f.append((a, a + 1, b + 1, b) if g == 0 else (b, b + 1, a + 1, a))
    o.append(mk(L_, f, clay('#4A2C1A')))
    o.append(mk(vs, fs, wood + [inw], idx, lump=.0006)); o.append(spun([(.074, .058), (0, .059)], clay('#8C5629'), seg=14)); H.face_away(o[-1], (0, 0, 0)); br = clay('#E2A835', .75)
    for z, w in ((.014, .0060), (.050, .0066)): o.append(spun([(Rz(z) - .001, z - w), (Rz(z) + .0030, z - w * .8), (Rz(z) + .0034, z + w * .8), (Rz(z) - .001, z + w)], br, seg=24)); o.append(studs([((s * .012, -Rz(z) - .0025, z), (0, -1, 0)) for s in (-1, 1)], .0030, br, seg=5))
    for z, w, e in ((.150, .0060, .84), (.106, .0060, 1.34)): b = [V(((Rz(z) + g) * math.sin(a), (Rz(z) + g) * math.cos(a), z + d)) for a in [-e + 2 * e * i / 12 for i in range(13)] for g, d in ((-.001, -w), (.0034, -w * .8), (.0036, w * .8), (-.001, w))]; o.append(mk(b, [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(12) for j in range(3)], br)); H.face_away(o[-1], (0, 0, z)); o.append(studs([(((Rz(z) + .003) * math.sin(s * (e - .06)), (Rz(z) + .003) * math.cos(s * (e - .06)), z), (math.sin(s * e), math.cos(s * e), 0)) for s in (-1, 1)], .0032, br, seg=5))
    mu = clay('#E8B23C'); o.append(dimple(pad((0, -.003, .0730), (.0690, .0680, .0215), mu, power=.78, sub=5, w=1.7, dents=3), [((0, -.003, .094), (0, 0, -1))], .040, .0080)); o.append(knob((0, -.003, .0872), (.0074, .0074, .0036), clay('#B4532F'), seg=8, rows=3))
    bk = pad((0, .050, .122), (.043, .0175, .033), mu, power=.72, rot=(-.14, 0, .04), sub=5, w=1.2, dents=3); o.append(tufts(bk, [(0, .122)], .026, .0060, .0062, clay('#B4532F'))); o.append(bk)
    # it still has its tap
    y = -Rz(.03) - .001; o.append(line([(0, y, .032), (0, y - .016, .032), (0, y - .021, .024)], [.0068, .0056, .0060], br, seg=7, per=2, cap=True)); o.append(line([(0, y - .010, .034), (0, y - .010, .046)], .0032, br, seg=5, per=1)); o.append(line([(-.0095, y - .010, .0470), (0, y - .010, .0478), (.0095, y - .010, .0470)], .0036, clay('#B4532F', .3), seg=6, per=1, cap=True))
    crook(o, .0013, 11, 44); return build('chairBarrel', o, 2100, ao=.035)


@piece
def chairWing():
    r = random.Random('wing'); o = []; G, G2, G3 = clay('#1F5F49', .25), clay('#2A7258', .25), clay('#17483A', .25); br = clay('#E8B440', .75)
    for sx in (-1, 1):
        o.append(spun([(0, 0), (.0066, 0), (.0072, .005), (.0050, .009), (.0085, .018), (.0112, .030)], clay('#4A2A1C', .3), loc=(sx * .058, -.056, 0), seg=9)); o.append(spun([(0, 0), (.0070, 0), (.0105, .030)], clay('#4A2A1C', .3), loc=(sx * .056, .058, 0), seg=8))
    o.append(pad((0, .000, .044), (.076, .070, .0215), G, w=.9)); o.append(puff((0, -.015, .071), (.054, .058, .0170), G2, power=.62, seg=16, rows=8, press=(((0, 0, 1), .6, .10),)))
    bt = [(x, z) for z, xs in ((.196, (-.022, .022)), (.170, (-.040, 0, .040)), (.144, (-.022, .022)), (.118, (-.040, 0, .040))) for x in xs]; k = -.17
    bk = pad((0, .058, .138), (.064, .0245, .086), G, power=.66, rot=(k, 0, 0), sub=5, w=2.3, dents=0); o.append(tufts(bk, bt, .021, .0085, .0050, clay('#E8B440', .6))); o.append(bk)
    for s in (-1, 1):
        w = pad((s * .0640, .0280, .1600), (.0150, .0450, .0580), G2, power=.74, rot=(-.14, s * .06, -s * .22), sub=4, w=1.35, dents=3); warp(w, lambda p, s=s: V((p.x + s * .012 * max(0, (p.z - .17) / .05), p.y - .012 * max(0, (p.z - .13) / .08), p.z))); o.append(w); ears = w if s < 0 else ears
        o.append(pad((s * .0720, -.012, .082), (.0195, .0640, .0225), G, power=.72, w=1.0)); o.append(pad((s * .0720, -.0740, .0790), (.0190, .0080, .0215), G2, power=.85, sub=3, w=.7)); c = V((s * .0720, -.0815, .0790)); o.append(studs([(c + V((.0130 * math.cos(a), .001, .0150 * math.sin(a))), (0, -1, 0)) for a in [i * TAU / 8 for i in range(8)]], .0030, br, seg=5)); o.append(knob(c, (.0060, .0034, .0060), br, seg=7, rows=3))
        rim_ = []
        for z in (.112, .127, .142, .157, .172, .187, .202)[:7 if s > 0 else 4]:                     # nails down the front edge of the ear
            c = [v.co for v in w.data.vertices if abs(v.co.z - z) < .004]; q = min(c, key=lambda p: p.y); rim_.append((V((q.x, q.y - .0004, z)), (0, -1, 0)))
        o.append(studs(rim_, .0032, br, seg=5))
    # the other ear has been leaned on, slept on, and in one winter chewed: it has come open along the top
    co = [v.co.copy() for v in ears.data.vertices]; mid = V((0, .024, .160)); st = clay('#F3E2BA')
    rim_ = lambda t: max(co, key=lambda p: -(p.y - mid.y) * math.cos(t) * 1.25 + (p.z - mid.z) * math.sin(t) - .25 * abs(p.x - ears_x)).copy(); ears_x = sum(p.x for p in co if p.z > .19) / max(1, sum(1 for p in co if p.z > .19))
    for t, q, dx in ((.36, .0115, 0), (.62, .0150, -.002), (.90, .0135, .003), (1.14, .0165, -.001), (1.42, .0140, .002), (1.66, .0105, 0)): p = rim_(t); o.append(knob(p + V((dx, .004, -.003)), (q, q, q * .92), st, seg=8, rows=5, lump=.05))
    p = rim_(.36) + V((0, -.006, -.004)); fl = lambda u, v: p + V((-.004 + .030 * (u - .5) * (1 - .55 * v), -.0100 * math.sin(v * 2.6) - .003, .006 - .034 * v)); o.append(shell(fl, 2, 4, [G2, G3], thick=.0055))                      # and the torn flap hangs down in front
    o.append(studs([((x, -.0700, .040), (0, -1, 0)) for x in [(-.045 + .015 * i) for i in range(7)]], .0032, br, seg=5)); crook(o, .0013, 11, 45); return build('chairWing', o, 2200, ao=.035)


@piece
def chairDeck():
    r = random.Random('deck'); o = []; W, W2 = clay('#D9AC6C', .15), clay('#C4935A', .15); X = .073
    for s in (-1, 1):
        o.append(beam((s * X, -.082, .000), (s * X, .092, .205), .0145, .0115, W, up=(0, -.76, .64), cuts=3)); o.append(beam((s * (X - .014), .078, .000), (s * (X - .014), -.074, .106), .0125, .0115, W2, up=(0, .57, .82), cuts=3)); o.append(knob((s * (X + .0080), -.0225, .0700), (.0040, .0062, .0062), clay(BRASS, .7), seg=7, rows=3)); o.append(knob((s * X, .0935, .2075), (.0082, .0078, .0072), W, seg=8, rows=4))
    for y, z, q, x in ((.0865, .1960, .0072, X), (-.0700, .1040, .0072, X - .010), (-.0700, .0130, .0062, X), (.0690, .0090, .0060, X - .012)): o.append(line([(-x, y, z), (0, y, z - .0006), (x, y, z)], q, W2, seg=7, per=1, cap=True))
    # canvas: pulled down in the middle, and it has not yet sprung back
    prof = [V(p) for p in ((0, .0930, .1925), (0, .0850, .2045), (0, .0775, .1890), (0, .0610, .1500), (0, .0420, .1130), (0, .0140, .0860), (0, -.0160, .0800), (0, -.0420, .0890), (0, -.0620, .1050), (0, -.0720, .1125), (0, -.0790, .1020))]; path = along(prof, .0215); N = len(path) - 1; cw = .0600
    def f(u, v):
        i = min(N - 1, int(v * N)); p = path[i].lerp(path[i + 1], v * N - i); x = (u - .5) * 2; sag = math.sin(PI * min(1, max(0, (v - .10) / .80))) ** 1.5; seat = math.exp(-((v - .62) / .13) ** 2); dent = seat * .0060 * (math.exp(-((abs(x) - .38) / .24) ** 2)); w = cw * (1 - .05 * sag); return V((x * w, p.y + .006 * sag * (1 - x * x) * (1 - v), p.z - .0085 * sag * (1 - x * x) - dent + .0010 * math.sin(v * 40 + x * 2)))
    n = 7; o.append(shell(lambda u, v: f(u, 1 - v), n * 2, N, [clay('#2F8A86'), clay('#D8C9A4'), clay('#F6EBD0'), clay('#F6EBD0')], thick=.0042, pick=lambda u, v: 0 if int(u * n) % 2 == 0 else 3))
    for y, z in ((.0885, .1975), (-.0740, .1070)):                                # where it is sewn round the bars
        for i in range(n): x = (i + .5 - n / 2) * 2 * cw / n; o.append(line([(x - cw / n, y, z), (x + cw / n, y, z)], .0100, clay('#2F8A86' if i % 2 == 0 else '#F6EBD0'), seg=8, per=1))
    # and a hat left behind on the corner
    h = [spun([(.0325, .0010), (.0340, .0040), (.0180, .0060), (.0165, .0200), (.0110, .0255), (0, .0265)], clay('#F0CE7E'), seg=16, dents=5, dent=.0012), spun([(.0182, .0055), (.0198, .0065), (.0192, .0118), (.0172, .0125)], clay('#C2482E'), seg=16), spun([(0, .0005), (.0325, .0010)], clay('#C99F52'), seg=16)]; H.face_away(h[2], (0, 0, .02)); move(h, (.0700, .0760, .2060), (.62, .30, 0)); o += h
    crook(o, .0012, 11, 46); return build('chairDeck', o, 1900, ao=.035)


@piece
def chairCrab():
    r = random.Random('crab'); o = []; P, P2, P3 = clay('#7B3F6B', .12), clay('#8F4C7C', .12), clay('#5C2C52', .15); tip = clay('#F0D9C0', .35); br = clay(BRASS, .7)
    o.append(puff((0, .004, .045), (.072, .066, .0210), P3, seg=14, rows=6)); o.append(puff((0, -.016, .0720), (.055, .058, .0175), clay('#A05A8C', .12), power=.66, seg=15, rows=7, press=(((0, 0, 1), .6, .12),)))
    # the back is a carapace: broad, notched along the shoulders
    bk = pad((0, .056, .128), (.080, .0270, .064), P, power=.78, rot=(-.16, 0, 0), sub=5, w=2.0, dents=3); warp(bk, lambda p: V((p.x * (1 - .30 * max(0, (.110 - p.z) / .06)) * (1 - .10 * max(0, (p.z - .15) / .04)), p.y, p.z))); o.append(tufts(bk, [(-.034, .156), (.034, .156), (0, .136), (-.032, .114), (.032, .114)], .023, .0085, .0074, br)); o.append(bk)
    for s in (-1, 1):
        for x, z, q in ((.082, .148, .0100), (.074, .168, .0095), (.058, .184, .0090), (.038, .1925, .0080)): d = V((x, 0, z - .125)).normalized(); o.append(line([(s * (x - .010), .060 + (z - .128) * .16, z - .006), (s * (x + d.x * .010), .058 + (z - .128) * .16, z + d.z * .012)], [q, .0032], P2, seg=6, per=1, cap=True))
        o.append(line([(s * .014, .060, .188), (s * .016, .054, .206)], [.0056, .0046], P2, seg=6, per=1)); o.append(knob((s * .0165, .0520, .2135), .0092, clay('#241820', .95), seg=8, rows=5, lump=.02)); o.append(knob((s * .0165 - .0025, .0440, .2170), .0024, clay(WHITE, .9), seg=5, rows=3))
        # arms: up from the seat, bent at the elbow, and a claw held high
        o.append(line([(s * .066, .036, .074), (s * .084, .008, .078), (s * .088, -.030, .084), (s * .080, -.056, .100)], [.0165, .0190, .0185, .0130], P, seg=8, per=1, cap=True)); o.append(line([(s * .0835, -.044, .0905), (s * .0790, -.0585, .1030)], [.0150, .0150], P3, seg=9, per=1))
        c = [pad((0, 0, .026), (.0220, .0165, .0285), P2, power=.86, sub=3, dents=2, w=1.1), line([(-.010, 0, .040), (-.0215, -.001, .058), (-.0190, -.002, .076), (-.0040, -.003, .0880)], [.0125, .0120, .0090, .0034], P2, seg=6, per=2, cap=True), line([(.0120, -.001, .040), (.0200, -.002, .055), (.0170, -.003, .070), (.0070, -.004, .0790)], [.0088, .0082, .0066, .0030], P, seg=6, per=1, cap=True), knob((-.0050, -.0032, .0872), (.0052, .0042, .0046), tip, seg=6, rows=3), knob((.0075, -.0044, .0785), (.0046, .0040, .0042), tip, seg=6, rows=3)] + [knob((-.0095 + .001 * i, -.0025, .054 + .0105 * i), .0034, tip, seg=5, rows=3) for i in range(3)]
        if s > 0: warp(c, lambda p: V((-p.x, p.y, p.z))); [q.data.flip_normals() for q in c]
        move(c, (s * .0780, -.0600, .0980), (.12, -s * .16, -s * .25), .92 if s < 0 else 1.0); o += c
        for y, dy, L in ((-.044, -.020, 1.0), (.004, .002, 1.08), (.048, .020, 1.0)): o.append(line([(s * .052, y, .044), (s * .080 * L, y + dy * .5, .046), (s * .0935 * L, y + dy * .9, .026), (s * .0900 * L, y + dy, .004)], [.0100, .0105, .0080, .0036], P3, seg=6, per=1, cap=True)); o.append(knob((s * .0905 * L, y + dy, .0050), (.0046, .0046, .0062), tip, seg=5, rows=3))
    crook(o, .0013, 11, 47); return build('chairCrab', o, 2160, ao=.035)


def book(c, size, rot, cover, r, lie=True, g=.2, up=False):
    """a fat book. Lying down its spine looks at you (or away: turn it half round); w along the spine, d deep, h thick"""
    w, d, h = size; b = .0034; m = clay(cover, g); pg = clay(r.choice(['#F2E6C8', '#EBDBB6', '#F6EDD6'])); q = [slab((0, .003, b), (w - .008, d - .006, h - 2 * b), pg, bevel=.001), slab((0, 0, 0), (w, d, b), m, bevel=.0014, lump=.0010, under=up), slab((0, 0, h - b), (w, d, b), m, bevel=.0018, lump=.0010, nx=2, under=up), line([(-w / 2 + .001, -d / 2 + .0005, h / 2), (w / 2 - .001, -d / 2 + .0005, h / 2)], h * .52, m, seg=8, per=1, cap=False)]
    q.append(coin((-w / 2 + .0012, -d / 2 + .0005, h / 2), (-1, 0, 0), h * .5, m, seg=8)); q.append(coin((w / 2 - .0012, -d / 2 + .0005, h / 2), (1, 0, 0), h * .5, m, seg=8)); bd = clay(mix(cover, '#F2C860', .70), .4)
    for x in (-.30, .30): q.append(line([(x * w - .0026, -d / 2 + .0005, h / 2), (x * w + .0026, -d / 2 + .0005, h / 2)], h * .52 + .0011, bd, seg=8, per=1))
    if not lie: move(q, (0, 0, 0), (0, PI / 2, 0))
    move(q, c, rot if isinstance(rot, tuple) else (0, 0, rot)); return q


@piece
def chairBooks():
    r = random.Random('books'); o = []; z = 0
    for lay in ([(0, 0, .172, .158, .0225, '#2F4858', .02)], [(-.043, -.002, .086, .146, .0205, RUST, -.04), (.044, .002, .080, .150, .0205, '#D9A33C', .05)], [(.002, -.002, .160, .140, .0215, '#3E7E78', -.03)]):
        for x, y, w, d, h, c, a in lay: o += book((x, y, z), (w, d, h), a, c, r)
        z += lay[0][4] + .0004
    Z = z
    for x, h, w, c, a in ((-.054, .116, .034, '#7E8F4A', .02), (-.0185, .126, .032, '#8E4A6E', -.02), (.0165, .112, .034, '#C65D3C', .015), (.0525, .122, .034, '#4F7A94', -.03)):                               # four big ones standing up
        q = book((0, 0, 0), (h, .050, w), 0, c, r, up=True); M = Matrix.Translation((x, .052, Z + h / 2)) @ Matrix.Rotation(-.10, 4, 'X') @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Rotation(PI / 2, 4, 'Y') @ Matrix.Translation((0, 0, -w / 2)); [k.data.transform(M) for k in q]; o += q
    for s, L in ((-1, ((.112, .048, .021, MUST, .05), (.100, .044, .018, '#3E7E78', -.08))), (1, ((.108, .046, .019, '#8E4A6E', -.06), (.104, .046, .021, RUST, .07)))):
        z = Z
        for w, d, h, c, a in L: q = book((0, 0, 0), (w, d, h), 0, c, r); move(q, (s * .0700, -.016, z), (0, 0, -s * PI / 2 + a)); [warp(q, lambda p: p)]; o += q; z += h + .0004
    # one left open over the top, to keep the place
    for s in (-1, 1):
        n = (s * .74, 0, .67); q = [slab((0, 0, 0), (.056, .070, .0036), clay('#B4532F', .2), bevel=.0016, under=True), slab((-s * .002, 0, -.0050), (.050, .064, .0052), clay('#F2E6C8'), bevel=.0012, under=True)]; move(q, (s * .0215, .0640, .1970), (-.06, s * .72, 0)); o += q
    o.append(line([(0, .0300, .2135), (0, .0980, .2175)], .0050, clay('#B4532F', .2), seg=7, per=1, cap=True))
    # a blanket folded in three
    sg, cr = clay('#8FA57E'), clay('#F1E6CC'); zz = Z
    for i, (w, d) in enumerate(((.098, .098), (.100, .096), (.097, .098))):
        def f(u, v, w=w, d=d, zz=zz, i=i): x = (u - .5) * w; y = -.024 + (v - .5) * d; e = min(1, (.5 - abs(v - .5)) / .10); return V((x + .0012 * math.sin(v * 9 + i), y, zz + .0066 * math.sqrt(max(0, 1 - (1 - e) ** 2)) + .0008 * math.sin(u * 8 + i * 2)))
        vv = [0, .015, .06, .25, .5, .75, .94, .985, 1]; uu = [0, .16, .24, .44, .52, .76, .84, 1]; vs = [f(u, v) for u in uu for v in vv]; m = len(vv); fs = [(a * m + b, a * m + m + b, a * m + m + b + 1, a * m + b + 1) for a in range(len(uu) - 1) for b in range(m - 1)]; idx = [1 if a in (1, 3, 5) else 0 for a in range(len(uu) - 1) for b in range(m - 1)]
        if i == 2: idx = [1 if (a in (1, 3, 5)) != (b in (2, 5)) else 0 for a in range(len(uu) - 1) for b in range(m - 1)]
        k = len(vs); vs += [V((f(u, v).x, f(u, v).y, zz)) for u in (0, 1) for v in vv]; fs += [(b, b + 1, k + b + 1, k + b) for b in range(m - 1)] + [((len(uu) - 1) * m + b + 1, (len(uu) - 1) * m + b, k + m + b, k + m + b + 1) for b in range(m - 1)]; idx += [0] * (2 * m - 2); o.append(mk(vs, fs, [sg, cr], idx)); zz += .0066
    crook(o, .0012, 10, 48); return build('chairBooks', o, 2200, ao=.025)



# ================================================================ lamps. A stand, a light: what glows hangs in <asset>.glow
def shine(o, f):
    """paint a glowing piece. It has no shadows of its own, so its roundness has to be mixed into the color"""
    return paint(o, f)
def ramp(cs):
    cs = [np.array(K.lin(c)) for c in cs]; n = len(cs) - 1
    def g(t): t = max(0, min(.9999, t)) * n; i = int(t); return cs[i] + (cs[i + 1] - cs[i]) * (t - i)
    return g
def lit(name, o, glo, piv, tris=2000, amp=.0011, seed=0, ao=.025): crook(o + glo, amp, 12, seed); return build(name, {'body': (None, o), 'glow': (piv, glo)}, tris, ao=ao)
def ballg(c, r, mat, seg=14, rows=9, lump=0): return knob(c, r, mat, seg=seg, rows=rows, lump=lump)


@piece
def lampLight():
    r = random.Random('light'); o = []; W1, W2 = clay('#9C6A3C', .12), clay('#7A4A2A', .12); T = .062; red, cr = clay('#C23B28', .35), clay('#F4E8CF', .25)
    o.append(spun([(.020, T - .012), (.044, T - .011), (.0485, T - .005), (.046, T), (0, T + .0004)], W1, seg=18, dents=5, dent=.0010))
    for i in range(3): a = -PI / 2 + .5 + i * TAU / 3; o.append(line([(.026 * math.cos(a), .026 * math.sin(a), T - .006), (.038 * math.cos(a), .038 * math.sin(a), .030), (.045 * math.cos(a), .045 * math.sin(a), .000)], [.0090, .0082, .0072], W2, seg=8, per=1))
    for i in range(3): a, b = (-PI / 2 + .5 + k * TAU / 3 for k in (i, i + 1)); q = .0385; o.append(line([(q * math.cos(a), q * math.sin(a), .026), (q * math.cos(b), q * math.sin(b), .026)], .0044, W2, seg=5, per=1))
    for i in range(6): a = -PI / 2 + .75 + i * (TAU - 1.5) / 5; q = .030; o.append(knob((q * math.cos(a), q * math.sin(a), T + .004), (.0130 + .003 * (i % 2), .0115, .0085 + .003 * (i % 3)), clay(['#7C848C', '#646D77', '#8E9298'][i % 3], .1), rot=(0, 0, a), seg=7, rows=4, lump=.14))
    zs = [T + .002, T + .020, T + .036, T + .051, T + .065, T + .078]; R = lambda z: .0290 - .0100 * ((z - T) / .078) ** .8
    for i, (a, b) in enumerate(zip(zs, zs[1:])): o.append(spun([(R(a) - .001, a), (R(a) + .0006, a + .0016), (R((a + b) / 2) + .0004, (a + b) / 2), (R(b) + .0006, b - .0016), (R(b) - .001, b)], cr if i % 2 else red, seg=16))
    z = zs[-1]; o.append(spun([(.0170, z - .004), (.0290, z + .0010), (.0300, z + .0060), (.0270, z + .0068), (0, z + .0068)], red, seg=18)); z += .0068
    for i in range(8): a = i * TAU / 8 + .2; o.append(line([(.0272 * math.cos(a), .0272 * math.sin(a), z - .001), (.0276 * math.cos(a), .0276 * math.sin(a), z + .0105)], .0020, cr, seg=3, per=1))
    o.append(loop((0, 0, z + .0112), .0276, .0021, cr, n=16, sides=3)); o.append(spun([(.0160, z), (.0195, z + .0005), (.0190, z + .0040), (.0150, z + .0045)], cr, seg=14))
    zl, h = z + .003, .031
    for i in range(6): a = i * TAU / 6 + .26; o.append(line([(.0192 * math.cos(a), .0192 * math.sin(a), zl), (.0192 * math.cos(a), .0192 * math.sin(a), zl + h)], .0020, red, seg=4, per=1))
    z = zl + h; o.append(spun([(.0180, z - .0015), (.0268, z - .0005), (.0272, z + .0030), (.0200, z + .0100), (.0105, z + .0165), (0, z + .0185)], red, seg=18, dents=3, dent=.0008)); o.append(knob((0, 0, z + .0215), (.0056, .0056, .0060), clay(BRASS, .7), seg=8, rows=5))
    # door and windows look at you
    f = lambda z: -(R(z) + .0004); o.append(line([(0, f(T + .004) + .0010, T + .001), (0, f(T + .019) + .0010, T + .019)], [.0100, .0094], clay('#F4E8CF', .2), seg=7, per=1, cap=True)); o.append(line([(0, f(T + .004) - .0018, T + .001), (0, f(T + .018) - .0018, T + .0185)], [.0080, .0074], clay('#2F7F86', .3), seg=7, per=1, cap=True)); o.append(knob((.0036, f(T + .011) - .0088, T + .011), .0020, clay(BRASS, .7), seg=5, rows=3)); G = ramp(('#FFF6D8', '#FFE39A', '#FFB648'))
    glo = [spun([(.0168, zl), (.0172, zl + h * .5), (.0168, zl + h)], glow('#FFE7A8', 2.2), seg=14)]; H.face_away(glo[0], (0, 0, zl + h / 2)); shine(glo[0], lambda p, c: G(abs((p.z - zl) / h - .5) * 1.7)); q = []
    for i, (z, a) in enumerate(((T + .044, -.10), (T + .059, .12))): y = R(z); d = V((math.sin(a), -math.cos(a), .12)); q.append(knob(V((y * math.sin(a), -y * math.cos(a), z)), (.0052, .0022, .0060), glow('#FFD277', 1.8), seg=8, rows=4, lump=.03)); o.append(loop(V(((y + .0012) * math.sin(a), -(y + .0012) * math.cos(a), z)), (.0060, .0068), .0016, clay('#5A3520'), rot=(PI / 2 - .10, 0, a), n=9, sides=4))
    return lit('lampLight', o, glo + q, (0, 0, zl), seed=51)


@piece
def lampJelly():
    r = random.Random('jelly'); o = []; br, br2 = clay('#D9A23A', .7), clay('#B07C28', .6); ZJ = .056
    for i in range(3): a = -PI / 2 + .55 + i * TAU / 3; c, s = math.cos(a), math.sin(a); o.append(line([(.031 * c, .031 * s, ZJ + .012), (.036 * c, .036 * s, ZJ - .012), (.030 * c, .030 * s, .028), (.046 * c, .046 * s, .008), (.0520 * c, .0520 * s, .0040)], [.0056, .0060, .0056, .0060, .0076], br, seg=6, per=2, cap=True))
    o.append(loop((0, 0, ZJ + .010), .0315, .0050, br, n=16, sides=5)); o.append(loop((0, 0, .028), .0265, .0036, br2, n=12, sides=3)); o.append(spun([(0, ZJ - .004), (.0270, ZJ - .003), (.0300, ZJ + .002), (.0280, ZJ + .005)], clay('#4E8E8A', .7), seg=16))
    # the jar: thick, a little green, with a rolled lip
    J = spun([(.0275, ZJ + .001), (.0310, ZJ + .010), (.0290, ZJ + .034), (.0275, ZJ + .056), (.0310, ZJ + .070), (.0340, ZJ + .074)], glass('#A6DDCF'), seg=16, per=1, lump=0); o.append(J); o.append(loop((0, 0, ZJ + .0745), .0338, .0030, clay('#A9D8CC', .9), n=16, sides=4)); o.append(spun([(.0278, ZJ + .0040), (.0276, ZJ + .0065), (0, ZJ + .0070)], clay('#E8D3A4'), seg=14)); H.face_away(o[-1], (0, 0, 0))
    for a, q, h in ((.4, .015, '#C65D3C'), (2.6, .017, '#F0E1C0'), (4.4, .013, '#7C848C')): o.append(knob((q * math.cos(a), q * math.sin(a), ZJ + .008), (.0056, .0050, .0036), clay(h, .3), seg=6, rows=3))
    # the jelly: a bell of light, four rings in it, frilled arms let down into the jar
    Zb = ZJ + .092; Rb = .0475; Hb = .047; top, n = Zb + Hb, 26; G = ramp(('#FFE3EA', '#FFB9CC', '#F58DB2', '#C978C8', '#9A74CC'))
    def bell(u, v):
        a = TAU * u; t = v * 1.0; q = Rb * math.sin(min(PI / 2, t * 1.75)) ** .9 * (1 - .10 * sm(.86, 1, t)); z = top - Hb * (1 - math.cos(min(PI / 2, t * 1.75))) - .0135 * sm(.86, 1, t) ; f = 1 + .055 * math.cos(a * 9) * sm(.70, 1, t); return V((q * f * math.cos(a), q * f * math.sin(a), z - .0030 * math.cos(a * 9) * sm(.85, 1, t)))
    B = skin(bell, 27, 8, glow('#F7A3C0', 1.7), closed=True, fin=dict(lump=.0003)); B['keep'] = 1; H.face_away(B, (0, 0, Zb + .01)); shine(B, lambda p, c: G(max(0, min(1, (p.z - Zb + .012) / (Hb + .012))) * .80 + .10 * math.sin(math.atan2(p.y, p.x) * 9) * (p.z < Zb + .014) + .10)); glo = [B]
    for i in range(4):                                                         # four pale rings seen through the top of the bell
        P = []
        for k in range(10): b = TAU * k / 10; P.append(V(bell((i / 4 + .02 + .060 * math.cos(b) * (1.25 - .5 * math.sin(b))) % 1, .270 - .090 * math.sin(b))) * 1.0 + V((0, 0, .0004)))
        glo.append(line(P + P[:1], .0021, glow('#DBA0E0', 1.6), seg=3, per=1))
    u = coin((0, 0, Zb - .004), (0, 0, -1), Rb * .86, glow('#E47FA8', 1.2), seg=18); glo.append(u); A_ = ramp(('#FFE9DC', '#FF9FB6', '#C46FC0'))
    for i in range(5):
        a = i * TAU / 5 + .2; q0 = .017; P = [V((q0 * math.cos(a) * (1 - .30 * t) + .0042 * math.sin(t * 9 + i * 2), q0 * math.sin(a) * (1 - .30 * t) + .0042 * math.cos(t * 8 + i), Zb - .002 - (.074 + .010 * (i % 3) * .6) * t)) for t in (0, .16, .32, .48, .64, .80, .92)]
        q = line(P, [.0072, .0050, .0066, .0044, .0058, .0038, .0018], glow('#FFB2C4', 1.8), seg=5, per=1, cap=True); shine(q, lambda p, c: A_((Zb - p.z) / .085)); glo.append(q)
    for i in range(9): a = (i + .0) * TAU / 9; q = Rb * .93; L = .016 + .007 * (i % 3); k = line([(q * math.cos(a), q * math.sin(a), Zb - .008), (q * .97 * math.cos(a + .10), q * .97 * math.sin(a + .10), Zb - .010 - L * .5), (q * .86 * math.cos(a), q * .86 * math.sin(a), Zb - .010 - L)], [.0034, .0026, .0016], glow('#F08DB8', 1.5), seg=3, per=1, cap=True); glo.append(k)
    return lit('lampJelly', o, glo, (0, 0, Zb), tris=2200, seed=52)


@piece
def lampAngler():
    r = random.Random('angler'); o = []; st, st2 = clay('#D8C7A2', .1), clay('#BFA982', .1); sk, sk2, sk3 = clay('#34506B', .35), clay('#274056', .35), clay('#7FA0A6', .3)
    o.append(spun([(0, 0), (.0455, 0), (.0480, .004), (.0460, .011), (.0350, .014), (.0290, .022), (.0245, .038), (.0270, .050), (.0370, .056), (.0420, .058), (.0430, .065), (.0400, .068), (0, .068)], st, seg=12, dents=5, dent=.0012)); o.append(spun([(.0268, .0350), (.0295, .0375), (.0268, .0400)], clay('#3E7E78', .3), seg=12))
    C = V((0, .004, .108)); B = knob(C, (.0455, .0470, .0425), sk, seg=17, rows=11, lump=.012)
    def jaw(p):                                                                # an underbite you could keep things in
        d = p - C
        if d.y < 0 and d.z < .012: k = min(1, -d.y / .040) * math.exp(-((d.z + .014) / .016) ** 2); p = p + V((d.x * .10 * k, -.0130 * k, -.001 * k))
        return p
    warp(B, jaw); H.lean(B); o.append(B); belly = np.array(K.lin('#8FB0AE')); paint(B, lambda p, c: c + (belly - c) * sm(.094, .072, p.z) * .8)
    # the mouth: turned right down at both corners, dark, full of teeth
    def mouth(u, v): x = (u - .5) * .074; a = x / .037; z = .1085 - .0215 * abs(a) ** 2.0 + (v - .5) * .0150 * (1 - a ** 4); q = face(B, x, z)[0]; return q + V((0, -.0012, 0))
    q = skin(mouth, 12, 3, clay('#3A1420', .3), fin=dict(lump=0)); q['keep'] = 1; H.face_away(q, (0, .5, .1)); o.append(q)
    for k, th in ((0, .0062), (1, .0044)): o.append(line([mouth(u, k) + V((0, -.0014 - .0016 * (k == 0), 0)) for u in (.02, .12, .26, .40, .5, .60, .74, .88, .98)], [th * (.75 + .25 * math.sin(PI * u)) for u in (.02, .12, .26, .40, .5, .60, .74, .88, .98)], sk3 if k == 0 else sk2, seg=6, per=1, cap=True))
    tooth = clay('#F6EED8', .5)
    for i, u in enumerate((.16, .28, .39, .51, .62, .74, .85)): b = mouth(u, .05) + V((0, -.0034, 0)); L = (.0100, .0150, .0095, .0135, .0105, .0155, .0090)[i]; o.append(line([b, b + V((r.uniform(-.001, .001), -.0014, L * .55)), b + V((r.uniform(-.002, .002), .0002, L))], [.0036, .0028, .0008], tooth, seg=4, per=1, cap=True))
    for i, u in enumerate((.24, .36, .47, .58, .70)): b = mouth(u, .97) + V((0, -.0018, 0)); o.append(line([b, b + V((0, -.0006, -.0085 - .002 * (i % 2)))], [.0030, .0008], tooth, seg=4, per=1, cap=True))
    # small, tired eyes under one long frown
    for s in (-1, 1):
        q, n = face(B, s * .0205, .1290); o.append(knob(q + n * .0006, .0088, clay('#F2E3B0', .7), seg=9, rows=5, lump=.02)); o.append(knob(q + V((-s * .0010, -.0078, -.0016)), (.0038, .0022, .0042), clay(BLACK, 1), seg=7, rows=4)); o.append(line([q + V((-s * .0115, -.0070, .0008)), q + V((-s * .0010, -.0084, .0064)), q + V((s * .0110, -.0020, .0082))], [.0052, .0060, .0040], sk2, seg=6, per=1, cap=True))
        f = [V((s * .0420, .004, .104)), V((s * .0510, .006, .111)), V((s * .0565, .010, .120))]; o.append(line(f, [.0050, .0110, .0085], sk3, seg=6, per=1, cap=True, flat=.42)); o.append(knob((s * .0340, .012, .0730), (.0110, .0140, .0070), sk3, seg=7, rows=4))
    for i, (y, z) in enumerate(((.012, .150), (.024, .145), (.034, .137))): o.append(line([(0, y, z - .006), (0, y + .006, z + .012)], [.0050, .0016], sk3, seg=5, per=1, cap=True))
    for a in (-.6, 0, .6): o.append(line([(0, .044, .108), (0, .056, .110 + a * .018), (0, .066, .112 + a * .040)], [.0090, .0085, .0050], sk3 if a else sk2, seg=6, per=1, cap=True, flat=.6))
    # the lure
    Lp = V((.004, -.0560, .1740)); o.append(line([(0, -.004, .147), (-.002, .000, .176), (0, -.016, .1960), (.002, -.040, .1945), Lp + V((0, .002, .010))], [.0062, .0048, .0040, .0036, .0044], sk2, seg=5, per=2)); G = ramp(('#FFFFE8', '#F6FFB0', '#C9EE7A', '#7CC66A')); ey = Lp + V((0, -.010, .004)); b = ballg(Lp, (.0158, .0158, .0172), glow('#E6F79A', 2.4), seg=12, rows=8); shine(b, lambda p, c: G((p - ey).length / .026 - .12)); glo = [b]
    for i in range(5): a = i * TAU / 5 + .3; q = Lp + V((.0085 * math.cos(a), .0085 * math.sin(a), -.0125)); glo.append(line([q, q + V((.004 * math.cos(a), .004 * math.sin(a), -.0085))], [.0026, .0016], glow('#A6DE74', 1.8), seg=4, per=1, cap=True))
    return lit('lampAngler', o, glo, tuple(Lp), tris=2200, seed=53)


@piece
def lampBottle():
    r = random.Random('bottle'); o = []; T = .080; n = 14; R = lambda z: .0400 + .0110 * math.sin(PI * z / T); wood = [clay(h, .1) for h in ('#A56A3A', '#93592C', '#B2763F')]; vs, fs, idx = [], [], []
    for i in range(n):
        a0, a1 = TAU * (i + .03) / n, TAU * (i + .97) / n; k = len(vs); zs = (0, .020, .045, .066, T)
        for z in zs: vs += [V((R(z) * f * math.cos(a), R(z) * f * math.sin(a), z)) for a, f in ((a0, .985), ((a0 + a1) / 2, 1.012), (a1, .985))]
        vs += [V((R(T) * .88 * math.cos(a), R(T) * .88 * math.sin(a), z)) for z in (T, T - .006) for a in (a0, (a0 + a1) / 2, a1)]
        for j in range(6):
            for t in (0, 1): p = k + j * 3 + t; fs.append((p, p + 1, p + 4, p + 3)); idx.append(i % 3)
    o.append(mk(vs, fs, wood, idx, lump=.0005)); o.append(spun([(R(0) * .95, 0), (R(.04) * .965, .04), (R(T) * .93, T - .002)], clay('#4A2C1A'), seg=14)); o.append(spun([(.0440, T - .0016), (0, T - .0012)], clay('#C7925A', .1), seg=14)); H.face_away(o[-1], (0, 0, 0))
    for z in (.013, .058): o.append(spun([(R(z) + .0002, z - .0052), (R(z) + .0030, z - .0040), (R(z) + .0030, z + .0040), (R(z) + .0002, z + .0052)], clay('#4C5560', .5), seg=16))
    wx, wx2 = clay('#F7EBD0', .45), clay('#EBD8B0', .45); zt = T - .0012; glo = []
    for i, (x, y, rb, hb, hc, h, rn) in enumerate(((-.0160, .0080, .0150, .050, .0220, '#2E7A50', .0060), (.0175, .0060, .0165, .032, .0300, '#A8541E', .0064), (.0010, -.0195, .0140, .026, .0150, '#2C6B96', .0058))):
        gl = clay(h, .9); nk = hb * .42; o.append(spun([(rb, zt), (rb * 1.02, zt + hb * .42), (rb * .84, zt + hb * .62), (rn, zt + hb * .80), (rn * .95, zt + hb), (rn * 1.3, zt + hb + .0010), (rn * 1.2, zt + hb + .0040)], gl, loc=(x, y, 0), seg=10)); z = zt + hb + .002
        o.append(spun([(rn * .86, z), (rn * .84, z + hc * .6), (rn * .92, z + hc), (rn * .5, z + hc - .0010), (0, z + hc - .0016)], wx, loc=(x, y, 0), seg=8)); o.append(knob((x, y, z + .0005), (rn * 1.65, rn * 1.6, .0042), wx2, seg=9, rows=4, lump=.12))
        for j in range(3):                                                     # wax that ran, and stopped, and ran
            a = -PI / 2 + (j - 1) * 1.45 + r.uniform(-.2, .2) + i * .6; L = r.uniform(.40, .98) if j != 1 else 1.08; pr = [(rn * 1.35, hb + .001), (rn * 1.25, hb * .84), (rb * .86, hb * .62), (rb * 1.06, hb * .42), (rb * 1.05, .002)]; m = max(2, round(L * 4.0)); P = [V((x + q * math.cos(a + .1 * k), y + q * math.sin(a + .1 * k), zt + zz)) for k, (q, zz) in enumerate(pr[:m + 1])]
            o.append(line(P, [.0030] * (len(P) - 1) + [.0042], wx if j % 2 else wx2, seg=4, per=1, cap=True))
        f = H.candle((x, y, z + hc - .0015), .0240 if i != 1 else .0265, .0078, tilt=(.05, -.04, .06)[i], seed=i, seg=6); glo.append(f)
    lob = ((-1.95, .20, .040), (-1.20, .24, .058), (.05, .20, .034), (2.7, .30, .026)); pool = lambda a: .0355 + .0025 * math.sin(a * 5) + sum(.0130 * math.exp(-((((a - c + PI) % TAU) - PI) / (w * 1.25)) ** 2) for c, w, _ in lob); o.append(felt(polar(pool, 32), zt + .0004, .0034, wx, bevel=.0045, one=True))
    for c, w, L in lob:                                                        # where it ran over the rim, broad and flat, and hung there
        zz = (T + .0030, T - .004, T - L * .5, T - L * .86, T - L); ww = (1.0, .80, .52, .50, .22); vs = [V(((R(max(.02, min(T, z))) * 1.0 + g) * math.cos(c + d * w * k), (R(max(.02, min(T, z))) * 1.0 + g) * math.sin(c + d * w * k), z)) for z, k, h in zip(zz, ww, (.0026, .0050, .0054, .0074, .0036)) for d, g in ((-1, -.0010), (-.55, h * .8), (0, h), (.55, h * .8), (1, -.0010))]
        q = mk(vs, [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1) for i in range(4) for j in range(4)], wx); H.face_away(q, (0, 0, T - L / 2)); o.append(q)
    return lit('lampBottle', o, glo, (0, 0, zt + .05), tris=2300, amp=.0008, seed=54)


@piece
def lampFloat():
    r = random.Random('float'); o = []; S, Hc = .0430, .056; pl = ['#B98A54', '#A8763F', '#C99A62']
    q = box((0, 0, .004), (S * 1.86, S * 1.86, Hc - .010), clay('#3A2416'), cuts=0, round_=0, lump=0, dents=0); q['keep'] = 1; o.append(q)
    for k in range(4):
        a = k * PI / 2; M = Euler((0, 0, a)).to_matrix(); L = []
        for i, z in enumerate((.0015, .0205, .0395)): L.append(slab((0, -S - .001, z), (S * 2 + .004, .0070, .0165), clay(tint(pl[(i + k) % 3], r, .06), .1), nx=1, rot=(0, r.uniform(-.02, .02), r.uniform(-.02, .02)), bevel=.0025, under=True))
        for s in (-1, 1): L.append(slab((s * (S - .0055), -S - .0062, 0), (.0125, .0055, Hc + .001), clay(tint('#8F5F34', r, .05), .1), bevel=.002)); L.append(studs([((s * (S - .0055), -S - .0092, z), (0, -1, 0)) for z in (.009, .047)], .0021, clay('#4C5560', .6), seg=4))
        for q in L: q.data.transform(M.to_4x4())
        o += L
    for i in range(3): o.append(slab((0, (i - 1) * .0300, Hc - .003), (S * 2 + .006, .0270, .0060), clay(tint(pl[i], r, .05), .1), bevel=.0025))
    # a nest of rope, the float, and the net it was lost in
    for z, q, h in ((Hc + .0065, .0300, '#D7B47A'), (Hc + .0150, .0350, '#C49A5C')): o.append(loop((0, 0, z), q, .0066, clay(h), n=14, sides=4))
    C = V((0, 0, Hc + .0580)); R = .0490; rope = clay('#C8955A', .05); ey = C + V((.004, -R * .75, -.006)); G = ramp(('#F6FFE0', '#C8F5D0', '#7ADCBE', '#3BA998', '#237C7C')); b = ballg(C, R, glow('#86DEC2', 1.5), seg=15, rows=9); shine(b, lambda p, c: G((p - ey).length / (R * 1.75) + .05 * noise.noise(p * 60))); glo = [b]
    o.append(ballg(C, R + .0014, glass('#DFFBF0'), seg=15, rows=9)); m = 7
    for s in (-1, 1):
        for i in range(m): P = [C + V((math.sin(t) * math.cos(TAU * i / m + s * (t - .25) * .80), math.sin(t) * math.sin(TAU * i / m + s * (t - .25) * .80), math.cos(t))) * (R + .0024) for t in (.16, .55, .95, 1.35, 1.75, 2.15)]; o.append(line(P, .0031, rope, seg=3, per=1))
    for i in range(m):
        for t in (.71, 1.273): a = TAU * i / m + .0 * t; k = PI / m if round((t - .25) * .80 / (PI / m)) % 2 else 0; d = V((math.sin(t) * math.cos(a + k), math.sin(t) * math.sin(a + k), math.cos(t))); o.append(knob(C + d * (R + .003), .0052, clay('#B5813F'), seg=5, rows=3))
    top = C.z + R; o.append(spun([(.0030, top - .002), (.0120, top - .001), (.0115, top + .004), (.0066, top + .008), (.0086, top + .012), (.0050, top + .016)], rope, seg=9)); o.append(loop((0, 0, top + .0235), (.0110, .0100), .0036, rope, rot=(PI / 2, 0, .3), n=11, sides=5)); o.append(knob((.0085, -.0105, top + .0050), (.0066, .0056, .0056), clay('#C2482E', .3), seg=7, rows=4))
    return lit('lampFloat', o, glo, tuple(C), tris=2200, seed=55)


@piece
def lampShell():
    r = random.Random('shell'); o = []; T = .076; g1, g2 = clay('#8FA36A', .25), clay('#73894F', .25)
    o.append(spun([(0, T - .010), (.040, T - .010), (.0500, T - .006), (.0495, T - .001), (.0440, T + .0005), (0, T + .001)], g1, seg=20, dents=4, dent=.0010)); o.append(spun([(.0440, .0), (.0455, .005), (.0360, .010), (.0160, .014), (.0110, .022), (.0190, .032), (.0205, .038), (.0110, .046), (.0095, .054), (.0170, .062), (.0230, T - .010)], g2, seg=14)); o.append(spun([(.0190, .0325), (.0222, .0352), (.0195, .0380)], clay('#F0E1C0', .2), seg=14)); o.append(spun([(.0452, .0008), (.0470, .0030), (.0440, .0056)], clay('#F0E1C0', .2), seg=14))
    # the whelk stands on its long tail. Whorls wind up from the mouth, which is on the right and turned to you
    base = T + .001; turns = 4.4; nu = 44; nv = 12; a0 = .22; C1, C2, C3 = clay('#F3DDB6', .35), clay('#CF8450', .35), clay('#FBEEDA', .5)
    def whorl(u, b, g=1.0):
        k = u * turns; f = .59 ** k; a = a0 + TAU * k; q = .0205 * f; zc = base + .1140 - .0670 * f - .0035 * u; rr = .0240 * f * (1 - .9 * sm(.94, 1, u)) * g; lo = max(0, -math.sin(b)); L = 1.08 + .80 * (1 - sm(0, .95, k)); rad = (q + rr * math.cos(b) * (1 - .18 * lo)) * (1 - .52 * lo ** 1.6 * (L - 1.08) / .80)
        return V((rad * math.cos(a), rad * math.sin(a), zc + rr * (L if lo else 1.08) * math.sin(b) + .0040 * f * max(0, math.cos(b - 1.0)) ** 4))
    vs, fs, idx = [], [], []
    for i in range(nu + 1): vs += [whorl(i / nu, TAU * j / nv) for j in range(nv)]
    for i in range(nu):
        for j in range(nv):
            if 4.4 < j < 7.6 and i > 2: continue                                # hidden against the last turn
            fs.append((i * nv + j, i * nv + (j + 1) % nv, (i + 1) * nv + (j + 1) % nv, (i + 1) * nv + j)[::-1]); idx.append(1 if j in (1, 10) else 0)
    o.append(mk(vs, fs, [C1, C2], idx, lump=.0004)); o.append(spun([(0, base), (.0100, base), (.0120, base + .004), (.0115, base + .012), (.0200, base + .026), (.0240, base + .050), (.0140, base + .080)], C1, seg=12))
    dr = V((math.sin(a0), -math.cos(a0), 0)); m = nv; r0 = [whorl(0, TAU * i / m) for i in range(m)]; C0 = sum(r0, V()) / m; rim = [C0 + (p - C0) * 1.10 + dr * .0200 for p in r0]; Cn = C0 + dr * .0200; o.append(mk(r0 + [C0 + (p - C0) * 1.02 + dr * .0100 for p in r0] + rim, [(k + (i + 1) % m, k + i, k + m + i, k + m + (i + 1) % m) for k in (0, m) for i in range(m)], C1, lump=.0003)); H.face_away(o[-1], C0 + dr * .01); o.append(line([p + (p - Cn) * .06 + dr * .0015 for p in rim + rim[:1]], [.0052 + .0022 * max(0, math.cos(TAU * i / m)) for i in range(m + 1)], C3, seg=6, per=2))
    G = ramp(('#FFFBE6', '#FFE9AE', '#FFC377', '#EE7E58')); vs = [Cn - dr * .0010] + [Cn + (p - Cn) * .55 - dr * .0015 for p in rim] + [Cn + (p - Cn) * .97 - dr * .0030 for p in rim]; fs = [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)] + [(1 + i, 1 + m + i, 1 + m + (i + 1) % m, 1 + (i + 1) % m) for i in range(m)]
    g = mk(vs, fs, glow('#FFD59A', 2.0)); H.face_away(g, Cn - dr * .1); shine(g, lambda p, c: G(math.hypot((p - Cn).dot(dr.cross(V((0, 0, 1)))) / .026, (p.z - Cn.z) / .040) * .98)); glo = [g]
    return lit('lampShell', o, glo, tuple(Cn), tris=2300, amp=.0009, seed=56)


@piece
def lampShip():
    r = random.Random('ship'); o = []; dk, dk2 = clay('#6E3F26', .25), clay('#8A5230', .25); br, br2 = clay('#E3AA3C', .85), clay('#B9812A', .8); nv = clay('#2F4858', .3)
    o.append(slab((0, 0, 0), (.096, .096, .0090), dk2, nx=2, ny=2, bevel=.0035)); o.append(slab((0, 0, .0085), (.070, .070, .0085), dk, bevel=.003)); pts = lambda z, s, c=.32: [V((x * s, y * s, z)) for x, y in ((1, -1 + c), (1, 1 - c), (1 - c, 1), (-1 + c, 1), (-1, 1 - c), (-1, -1 + c), (-1 + c, -1), (1 - c, -1))]
    rings = [pts(.016, .0235), pts(.022, .0215), pts(.060, .0185), pts(.067, .0215), pts(.074, .0215)]; vs = [p for g in rings for p in g]; o.append(mk(vs, [(i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j) for i in range(4) for j in range(8)] + [tuple(range(32, 40))], dk2, lump=.0005))
    for z, s in ((.0245, .0232), (.0585, .0205)): a = pts(z - .0030, s) + pts(z + .0030, s); o.append(mk(a + pts(z - .0030, s - .003) + pts(z + .0030, s - .003), [(j, (j + 1) % 8, 8 + (j + 1) % 8, 8 + j) for j in range(8)] + [(8 + j, 8 + (j + 1) % 8, 24 + (j + 1) % 8, 24 + j) for j in range(8)], br))
    Z = .1330; o.append(spun([(.0180, .072), (.0200, .076), (.0110, .081), (.0070, .087), (0, .088)], br, seg=12))
    for s in (-1, 1): o.append(line([(0, 0, .084), (s * .022, 0, .086), (s * .042, 0, .100), (s * .0480, 0, .120), (s * .0480, 0, Z + .008)], [.0068, .0062, .0056, .0056, .0062], br, seg=7, per=2, cap=True)); o.append(knob((s * .0480, 0, Z), (.0066, .0076, .0076), br2, seg=8, rows=4)); o.append(knob((s * .0480, 0, Z + .012), .0066, br, seg=8, rows=4))
    # the ring swings, the lantern stays upright: that is the whole trick of it
    o.append(loop((0, 0, Z), .0415, .0040, br, rot=(.34, 0, 0), n=20, sides=6)); [o.append(line([(0, y * .0400 * math.cos(.34), Z + y * .0400 * math.sin(.34)), (0, y * .022, Z + y * .010)], .0032, br2, seg=5, per=1)) for y in (-1, 1)]
    L = [spun([(0, Z - .036), (.0120, Z - .035), (.0230, Z - .029), (.0275, Z - .020), (.0290, Z - .0175), (.0275, Z - .0150)], br, seg=16, dents=2, dent=.0008), spun([(.0270, Z + .0175), (.0300, Z + .0185), (.0290, Z + .0225), (.0215, Z + .0310), (.0140, Z + .0345), (.0135, Z + .0400), (.0170, Z + .0415), (.0145, Z + .0465), (0, Z + .0500)], br, seg=16, dents=2, dent=.0008), loop((0, 0, Z + .0570), .0085, .0026, br2, rot=(PI / 2, 0, .4), n=10, sides=5), loop((0, 0, Z), .0282, .0022, br, n=16, sides=4)]
    for i in range(6): a = i * TAU / 6 + .52; L.append(line([(.0278 * math.cos(a), .0278 * math.sin(a), Z - .018), (.0278 * math.cos(a), .0278 * math.sin(a), Z + .019)], .0025, br, seg=4, per=1))
    for s in (-1, 1): L.append(knob((s * .0345, -.0060, Z - .0215), (.0105, .0105, .0105), nv if s < 0 else clay('#B8402C', .4), seg=9, rows=5))
    o += L; G = ramp(('#FFFBE4', '#FFE9A6', '#FFC45C', '#F08A34')); b = spun([(.0205, Z - .0170), (.0250, Z - .009), (.0258, Z + .001), (.0250, Z + .010), (.0220, Z + .0185)], glow('#FFDC8A', 2.2), seg=16, lump=0, dents=0); H.face_away(b, (0, 0, Z)); shine(b, lambda p, c: G(abs(p.z - Z + .003) / .019 * .95)); glo = [b]
    return lit('lampShip', o, glo, (0, 0, Z), seed=57)



# ================================================================ curtains. The origin is the middle of the round window; nothing hangs inside r = .104
YR = -.0475                                                                    # the rod runs in front of the roof beam
def crv(keys):
    """a smooth edge: keys (v, x, z), v 0 at the rod and 1 at the hem"""
    P = [V(k) for k in keys]; n = len(P); D = [K._cr(*[P[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)], t / 8) for i in range(n - 1) for t in range(8)] + [P[-1]]; a = [p.x for p in D]
    return lambda v: V((float(np.interp(v, a, [p.y for p in D])), float(np.interp(v, a, [p.z for p in D]))))
def hang(out, inn, n, amp, y=lambda v: -.047 + .008 * min(1, v * 3), ph=0.0, sharp=1.0):
    """cloth between two edges, falling in n folds that run from the rod into the gather. -> F(u, v), u 0 at the outer edge"""
    def F(u, v):
        p = out(v).lerp(inn(v), u); w = math.sin(TAU * n * u + ph + .5 * math.sin(v * 5)); return V((p.x, y(v) - amp(v) * math.copysign(abs(w) ** sharp, w), p.y + .0016 * math.sin(u * 17) * v))
    return F
def drop(F, us, vv, s, mats, pick=None, roll=.012, lump=.0005):
    """the cloth itself. Its inner edge and hem turn back toward the wall, so it has thickness"""
    us = [i / us for i in range(us + 1)] if isinstance(us, int) else us; vv = [i / vv for i in range(vv + 1)] if isinstance(vv, int) else vv; g = [[F(u, v) for v in vv] + [F(u, 1) + V((0, roll, .002))] for u in us]; g.append([p + V((s * .0025, roll, 0)) for p in g[-1]]); g.insert(0, [p + V((-s * .001, roll, 0)) for p in g[0]]); m = len(g[0]); vs = [p for c in g for p in c]; fs, idx = [], []
    for i in range(len(g) - 1):
        for j in range(m - 1):
            f = (i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j); fs.append(f if s < 0 else f[::-1]); a, b = max(0, min(len(us) - 2, i - 1)), min(len(vv) - 2, j); idx.append(pick(a, b, i == len(g) - 2) if pick else 0)
    return mk(vs, fs, mats, idx, lump=lump)
def knobs(o, x, z, q, mat, seg=9, rows=6):
    for s in (-1, 1): o.append(knob((s * x, YR, z), q, mat, seg=seg, rows=rows))
def brackets(o, x, z, mat):
    for s in (-1, 1): o.append(line([(s * x, YR + .002, z - .001), (s * x, YR + .016, z - .003), (s * x, -.018, z - .012)], .0050, mat, seg=5, per=1))
def curtain(name, o, tris=2200, seed=0, amp=.0009): crook(o, amp, 10, seed); return build(name, o, tris, ao=.022, ground=False, dark=.30)


@piece
def curtRed():
    r = random.Random('red'); o = []; Z = .170; wd = clay('#D6A55E', .2); o.append(line([(-.200, YR, Z + .001), (0, YR, Z - .0015), (.200, YR, Z + .001)], .0064, wd, seg=7, per=2)); knobs(o, .205, Z + .001, (.0120, .0125, .0125), clay('#E9C27E', .25)); brackets(o, .190, Z, wd); red, dk, lin_ = clay('#B9482C'), clay('#A33C24'), clay('#F0DDB4'); vv = [0, .06, .17, .29, .41, .50, .57, .65, .77, .92, 1]
    for s in (-1, 1):
        tie = V((s * .1690, -.034)); out = crv([(0, s * .187, .1660), (.3, s * .184, .070), (.57, s * .187, -.033), (.75, s * .194, -.095), (1, s * .199, -.176 - .002 * s)]); inn = crv([(0, s * .012, .1660), (.14, s * .054, .1330), (.28, s * .096, .0920), (.42, s * .128, .0380), (.57, s * .1480, -.0340), (.72, s * .1420, -.090), (1, s * .1360, -.172)])
        F = hang(out, inn, 5, lambda v: .0064 - .0028 * math.exp(-((v - .57) / .10) ** 2) + .0022 * v, ph=.6 * s, y=lambda v: -.0505 + .0120 * sm(.15, .45, v) - .003 * math.exp(-((v - .57) / .1) ** 2)); o.append(drop(F, 18, vv, s, [red, dk, lin_], pick=lambda a, b, e: 2 if e else 1 if b == 8 else 0))
        for i in range(5): u = (i + .3) / 5; p = F(u, 0); o.append(loop((p.x, YR, Z - .001), .0102, .0030, clay('#8A5A30', .2), rot=(0, PI / 2, s * .25), n=7, sides=3))
        # a length of old rope, twice round, with the ends left hanging
        rp = (clay('#E0C088'), clay('#C9A263'))
        for k, dz in enumerate((-.0050, .0050)): o.append(line([(tie.x + .0265 * math.cos(a), -.0415 + .0165 * math.sin(a), tie.y + dz + .0040 * math.cos(a) * s) for a in [TAU * i / 10 for i in range(11)]], .0052, rp[k], seg=4, per=1))
        c = V((tie.x - s * .010, -.0575, tie.y)); o.append(knob(c, (.0088, .0070, .0088), rp[0], seg=7, rows=4))
        for dx, L in ((-.0060, .040), (.0075, .050)): o.append(line([c + V((0, .002, -.004)), c + V((dx * .8, .003, -L * .5)), c + V((dx, .004, -L))], [.0048, .0046, .0050], rp[1], seg=4, per=1)); o.append(line([c + V((dx, .004, -L + .001)), c + V((dx * 1.1, .004, -L - .014))], [.0052, .0084], rp[0], seg=5, per=1, cap=True)); o.append(line([c + V((dx, .004, -L + .001)), c + V((dx, .004, -L - .003))], .0066, clay('#B8402C'), seg=6, per=1))
    return curtain('curtRed', o, seed=61)


@piece
def curtNet():
    r = random.Random('net'); o = []; Z = .170; wd, wd2 = clay('#D8B27A', .2), clay('#B8402C', .3)
    # an oar for a rod
    o.append(line([(-.196, YR, Z - .002), (-.05, YR, Z), (.140, YR, Z + .001)], [.0070, .0064, .0062], wd, seg=7, per=1)); o.append(line([(-.206, YR, Z - .002), (-.196, YR, Z - .002), (-.176, YR, Z - .002)], [.0072, .0088, .0078], clay('#8A5A30', .2), seg=7, per=1, cap=True)); secs = ((.132, .0062, .0062), (.150, .0125, .0056), (.172, .0170, .0046), (.180, .0172, .0044), (.181, .0174, .0046), (.214, .0160, .0036)); vs = [V((x, YR + b * t, Z + .001 + a * w)) for x, w, t in secs for a, b in ((1, 0), (.5, -1), (-.5, -1), (-1, 0), (-.5, 1), (.5, 1))]
    q = mk(vs, [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for i in range(5) for j in range(6)] + [tuple(range(30, 36))], [wd, wd2], [0] * 18 + [1] * 12 + [1]); H.face_away(q, (.172, YR, Z)); o.append(q)
    tw, tw2 = clay('#8A5B34'), clay('#6E4526'); m, k = 3, 8
    for s in (-1, 1):
        out = crv([(0, s * .190, .1640), (.3, s * .186, .070), (.60, s * .186, -.045), (.8, s * .196, -.105), (1, s * .199, -.166)]); inn = crv([(0, s * .030, .1640), (.14, s * .066, .1240), (.28, s * .101, .0790), (.44, s * .130, .0180), (.60, s * .1440, -.0500), (.78, s * .1380, -.105), (1, s * .1360, -.158)])
        F = hang(out, inn, 2.5, lambda v: .0052, ph=.5, y=lambda v: -.0475 + .006 * min(1, v * 2.5)); vq = lambda j: (j / k) ** .96
        for d in (-1, 1):                                                      # the mesh: knotted twine on the slant, both ways
            for i in range(-k, m + k + 1):
                P = []
                for j in range(k + 1):
                    u = (i + d * j * .5) / m if d > 0 else (i + d * j * .5) / m
                    if -1e-6 <= u <= 1 + 1e-6: P.append(F(u, vq(j)) + V((0, .0012 * d, 0)))
                if len(P) > 1: o.append(line(P, .0030, tw if d > 0 else tw2, seg=3, per=1))
        rim = [F(1, v) + V((0, -.001, 0)) for v in (0, .14, .28, .44, .60, .78, 1)]; o.append(line(rim, .0042, clay('#C9A263'), seg=3, per=1)); hem = [F(u, 1) + V((0, -.001, 0)) for u in (0, .25, .5, .75, 1)]; o.append(line(hem, .0040, clay('#C9A263'), seg=4, per=1))
        for v, h, q in ((.13, 0, .0105), (.30, 1, .0130), (.47, 0, .0110)): # corks and glass along the free edge
            p = F(1, v) + V((0, -.004, 0)); a = F(1, v + .04) - F(1, v - .04)
            if h == 0: o.append(spun([(0, -.0085), (q, -.0080), (q * 1.06, 0), (q, .0080), (0, .0085)], clay('#C98F52'), loc=p, rot=aim(a), seg=6, lump=0)); o.append(spun([(q * 1.06, -.0022), (q * 1.12, 0), (q * 1.06, .0022)], clay('#B8402C', .2), loc=p, rot=aim(a), seg=6, lump=0))
            else: o.append(knob(p, q, clay('#4FA79A' if s > 0 else '#7FB9C6', .92), seg=8, rows=6, lump=.02)); o.append(loop(p, q + .0006, .0018, clay('#C9A263'), rot=(PI / 2, .5 * s, 0), n=7, sides=3))
        for i, (u, h, q) in enumerate(((.12, '#C98F52', .0110), (.50, '#4FA79A', .0140), (.90, '#C98F52', .0105)) if s < 0 else ((.10, '#7FB9C6', .0125), (.50, '#C98F52', .0115), (.88, '#D2553A', .0110))): p = F(u, 1) + V((0, -.003, -q * .7)); o.append(knob(p, (q, q * .9, q * (1 if h[1] in '47' else .85)), clay(h, .92 if h[1] in '47' else .15), seg=7, rows=5, lump=.03))
        c = V((s * .1650, -.0415, -.048)); [o.append(line([(c.x + .0245 * math.cos(a), c.y + .0130 * math.sin(a), c.z + dz + .003 * math.cos(a) * s) for a in [TAU * i / 6 for i in range(7)]], .0046, clay(h), seg=4, per=1)) for dz, h in ((-.0040, '#C9A263'), (.0040, '#DDBB82'))]; o.append(knob((c.x - s * .008, c.y - .0140, c.z), (.0085, .0065, .0085), clay('#DDBB82'), seg=7, rows=4))
        for i in range(3): p = F(i / 3 + .08, 0); o.append(loop((p.x, YR, Z - .001), .0092, .0030, clay('#C9A263'), rot=(0, PI / 2, .3 * s), n=6, sides=3))
    return curtain('curtNet', o, seed=62)


GING = ('#F6EBD2', '#8DBDB4', '#2F837D')
@piece
def curtGing():
    r = random.Random('ging'); o = []; Z = .170; wh = clay('#F3E6CC', .3); o.append(line([(-.200, YR + .0095, Z), (.200, YR + .0095, Z)], .0058, wh, seg=6, per=1)); knobs(o, .206, Z, (.0115, .0120, .0120), clay('#D2553A', .4)); mats = [clay(h) for h in GING]; chk = lambda a, b, e=False: (a % 2) + (b % 2)
    # the side curtains, short, hanging straight
    for s in (-1, 1):
        out = crv([(0, s * .183, .1500), (.5, s * .184, .036), (1, s * .190, -.072)]); inn = crv([(0, s * .104, .1500), (.35, s * .1130, .072), (.7, s * .1120, -.005), (1, s * .1060, -.070)]); F = hang(out, inn, 2.0, lambda v: .0060 + .0020 * v, ph=1.2, y=lambda v: -.0360 - .003 * v); o.append(drop(F, 8, 13, s, mats, pick=chk, roll=.010))
        G = lambda u, v, F=F: F(u, 1) + V((s * (.5 - u) * .010 * v, -.0010 - .0030 * math.sin(u * TAU * 5) * v, -.0210 * v + .0020 * math.cos(u * TAU * 5) * v)); o.append(drop(G, 20, 1, s, [clay('#FBF4E2')], roll=.008)); o.append(line([F(u, 1) + V((0, -.0020, -.0005)) for u in (0, .12, .25, .37, .5, .62, .75, .87, 1)], .0030, clay('#D2553A'), seg=4, per=1))
    # the pelmet: gathered on the rod, cut in a slow curve over the window, with a frill
    low = lambda x: .1180 - .0240 * sm(.05, .17, abs(x)) + .0035 * math.cos(x * 105); nx = 26
    def P(u, v): x = (u - .5) * .374; w = math.sin(u * TAU * 6.5 + 1.1); t = .1800 + .0010 * w; return V((x * (1 + .012 * v), -.0505 - .0045 * w * (.45 + .55 * v) - .0040 * math.sin(PI * v), lerp(t, low(x) + .016, v)))
    us = [i / nx for i in range(nx + 1)]; o.append(drop(P, us, [0, .20, .24, .50, .75, 1], -1, mats + [clay('#D2553A')], pick=lambda a, b, e: 3 if b == 1 else chk(a, (b + 1) // 1), roll=.006))
    fr = lambda u, v: P(u, 1) + V((0, -.0010 - .0045 * v * math.sin(u * TAU * 19), -.0170 * v + .0022 * v * math.cos(u * TAU * 19))); o.append(drop(fr, 57, 1, -1, [clay('#FBF4E2')], roll=.007)); o.append(line([P(u, 1) + V((0, -.0022, 0)) for u in [i / 26 for i in range(27)]], .0030, clay('#D2553A'), seg=4, per=1))
    return curtain('curtGing', o, seed=63, amp=.0007)


@piece
def curtWeed():
    r = random.Random('weed'); o = []; Z = .170; dw, dw2 = clay('#A89880', .05), clay('#8E7D66', .05)
    o.append(line([(-.207, YR, Z - .003), (-.150, YR, Z + .004), (-.070, YR, Z - .002), (.020, YR, Z + .003), (.110, YR, Z - .003), (.204, YR, Z + .005)], [.0062, .0090, .0078, .0088, .0074, .0056], dw, seg=6, per=1, cap=True)); o.append(line([(.108, YR, Z - .002), (.128, YR - .003, Z + .012), (.136, YR - .003, Z + .021)], [.0060, .0048, .0036], dw2, seg=6, per=1, cap=True)); o.append(line([(-.128, YR, Z + .003), (-.146, YR - .002, Z + .017)], [.0056, .0040], dw2, seg=6, per=1, cap=True))
    cs = ['#6F7D33', '#9A8A34', '#4E6A38', '#B08A32', '#7F9040']
    def frond(x, z1, w, h, dx, ph, y, n=9):
        """a strap of kelp: a thick rib, ruffled edges, a blunt torn end"""
        vs, fs = [], []; L = Z - z1; rib = lambda t: V((x + dx * t + .0060 * math.sin(t * 5 + ph) * t, y - .0035 * math.sin(t * 6 + ph), Z - .004 - L * t))
        for i in range(n + 1): t = i / n; q = w * (.26 + .74 * sm(0, .20, t)) * (1 - .55 * sm(.82, 1, t)); a = min(1, t * 4) * (1 if i % 2 else -1); p = rib(t); g = .24 * a; vs += [p + V((-q * (1 + g), -.0040 * a, .0020 * a)), p + V((-q * .26, -.0026, 0)), p + V((q * .26, -.0026, 0)), p + V((q * (1 - g), .0040 * a, .0020 * a)), p + V((0, .0034, 0))]
        for i in range(n): fs += [(i * 5 + j, i * 5 + 5 + j, i * 5 + 5 + (j + 1) % 5, i * 5 + (j + 1) % 5) for j in range(5)]
        fs.append(tuple(range(n * 5, n * 5 + 5))[::-1]); return mk(vs, fs, clay(h, .35), lump=.0004), rib
    for s in (-1, 1):
        L = [(.186, -.174, .0145, 0, .008), (.166, -.140, .0140, 1, .002), (.144, -.168, .0125, 2, .004), (.126, -.070, .0120, 3, .010), (.098, .040, .0110, 4, .018), (.068, .088, .0100, 1, .012), (.038, .118, .0090, 2, .006)]
        if s > 0: L = [(.178, -.150, .0140, 2, .012), (.156, -.174, .0135, 3, .006), (.136, -.112, .0125, 4, .008), (.116, -.034, .0110, 0, .014), (.096, .052, .0110, 1, .018), (.066, .094, .0100, 2, .010)]
        for i, (x, z1, w, c, dx) in enumerate(L):
            f, rib = frond(s * x, z1, w, cs[c], s * dx, i * 1.7 + s, -.0450 - .0055 * (i % 2) + .001 * i, n=max(4, round((Z - z1) / .0310))); o.append(f); o.append(knob((s * x, YR, Z + .001), (.0062, .0112, .0118), clay(mix(cs[c], '#2F2A18', .15), .3), rot=(0, .2 * s, 0), seg=6, rows=3, lump=.08))
            if i in (0, 3, 5): o.append(knob(rib(.16) + V((s * .0050, -.0060, 0)), (.0086, .0084, .0110), clay('#C9A842', .75), seg=6, rows=4)); 
            if i in (0, 2): o.append(knob(rib(.46) + V((-s * .0060, -.0060, 0)), (.0096, .0090, .0122), clay('#D6B652', .75), seg=6, rows=4))
            if i in (1, 2): o.append(knob(rib(.72) + V((s * .0070, -.0060, 0)), (.0080, .0076, .0100), clay('#B8963A', .75), seg=6, rows=4))
    # somebody came in with it
    c = V((.1720, -.0565, .0620)); [o.append(line([c, c + V((.0115 * math.cos(a), -.0010, .0115 * math.sin(a))), c + V((.0215 * math.cos(a), .0030, .0215 * math.sin(a)))], [.0078, .0062, .0030], clay('#E07A3C', .1), seg=5, per=1, cap=True)) for a in [.4 + TAU * i / 5 for i in range(5)]]
    return curtain('curtWeed', o, seed=64)


@piece
def curtStar():
    r = random.Random('starc'); o = []; Z = .170; br, br2 = clay('#E3B04A', .7), clay('#F3D27C', .6); o.append(line([(-.202, YR, Z), (0, YR, Z - .001), (.202, YR, Z)], .0060, br, seg=7, per=1)); knobs(o, .206, Z, (.0100, .0110, .0110), br2); n1, n2, sl = clay('#2C3A74', .1), clay('#222C5C', .1), clay('#8E8FC6', .2)
    # one great sweep of velvet, gathered to the left; on the right only a short fall
    out = crv([(0, -.198, .1660), (.3, -.198, .070), (.60, -.196, -.036), (.8, -.200, -.105), (1, -.203, -.178)]); inn = crv([(0, .184, .1660), (.10, .146, .1440), (.22, .064, .1230), (.32, -.012, .1130), (.42, -.078, .0850), (.51, -.120, .0330), (.60, -.1440, -.0360), (.76, -.1360, -.095), (1, -.1340, -.172)])
    F = hang(out, inn, 7, lambda v: .0068 - .0030 * math.exp(-((v - .60) / .10) ** 2) + .0024 * v, ph=.3, y=lambda v: -.0475 + .0080 * min(1, v * 2) - .003 * math.exp(-((v - .60) / .1) ** 2)); vv = [0, .05, .14, .23, .32, .41, .50, .60, .68, .78, .90, 1]; o.append(drop(F, 28, vv, -1, [n1, n2, sl], pick=lambda a, b, e: 2 if e else 0))
    out = crv([(0, .186, .1660), (.5, .184, .060), (1, .192, -.060)]); inn = crv([(0, .138, .1660), (.5, .1380, .070), (1, .1500, -.006)]); J = hang(out, inn, 2, lambda v: .0058, ph=.8, y=lambda v: -.0510 + .008 * v); o.append(drop(J, 9, 6, 1, [n1, n2, sl], pick=lambda a, b, e: 2 if e else 0))
    def star(p, q, a0, k=5):
        z = p + V((0, -.0030, 0)); P = [V((z.x + q * (1 if i % 2 == 0 else .46) * math.sin(a0 + PI * i / k), z.y, z.z + q * (1 if i % 2 == 0 else .46) * math.cos(a0 + PI * i / k))) for i in range(2 * k)]; e = mk(P + [z + V((0, -.0036, 0))] + [v + V((0, .0070, 0)) for v in P], [(i, (i + 1) % (2 * k), 2 * k)[::-1] for i in range(2 * k)] + [(i, 2 * k + 1 + i, 2 * k + 1 + (i + 1) % (2 * k), (i + 1) % (2 * k))[::-1] for i in range(2 * k)], br2); H.face_away(e, p + V((0, .03, 0))); return e
    f = lambda G, u, v: min((G(u + d, v) for d in (-.02, 0, .02)), key=lambda p: p.y)
    for u, v, q in ((.10, .12, .0105), (.36, .15, .0085), (.62, .10, .0110), (.86, .055, .0080), (.22, .30, .0085), (.56, .27, .0095), (.12, .46, .0080), (.55, .43, .0080), (.30, .74, .0085), (.70, .82, .0080), (.22, .92, .0090)): o.append(star(f(F, u, v), q, r.uniform(-.3, .3)))
    for u, v, q in ((.35, .16, .0085), (.70, .42, .0080), (.28, .66, .0095)): o.append(star(f(J, u, v), q, r.uniform(-.3, .3)))
    for i in range(10): u = (i + .4) / 10; o.append(loop((F(u, 0).x, YR, Z - .001), .0088, .0022, br, rot=(0, PI / 2, .25), n=8, sides=3))
    # the moon holds it back
    m = 9; R0 = .0300; arc = [(R0 * math.cos(t), R0 * math.sin(t)) for t in [PI * .30 + PI * 1.40 * i / m for i in range(m + 1)]]; x0 = arc[0][0]; h = arc[0][1]; inner = [(.0135 + .0235 * math.cos(t), .0245 * math.sin(t)) for t in [-PI * .62 - PI * .76 * i / (m - 2) for i in range(m - 1)]]
    q = felt(arc + [(x, y) for x, y in inner][::1], 0, .0085, br2, bevel=.0045); M = Matrix.Translation((-.1690, -.0500, -.0360)) @ Euler((PI / 2, 0, 0)).to_matrix().to_4x4() @ Matrix.Rotation(-.25, 4, 'Z'); q.data.transform(M); o.append(q); o.append(line([(-.1690 + .0270 * math.cos(a), -.0400 + .0135 * math.sin(a), -.0360) for a in [TAU * i / 10 for i in range(11)]], .0040, br, seg=5, per=1))
    return curtain('curtStar', o, seed=65)


@piece
def curtLace():
    r = random.Random('lace'); o = []; Z = .170; br = clay('#D9A441', .7); o.append(line([(-.200, YR, Z), (0, YR, Z - .001), (.200, YR, Z)], .0056, br, seg=6, per=1)); knobs(o, .206, Z, (.0110, .0115, .0115), clay('#F4ECDC', .8)); wh, wh2, hole = clay('#FBF3E0'), clay('#EFE2C4'), clay('#A88C62')
    # one piece, crocheted as an arch: its inner edge follows the window all the way round, in scallops
    A0 = 2.42; nu, nv = 39, 6; sc = 13
    def inn(t): a = t * A0; w = abs(math.sin((t + 1) / 2 * PI * sc)); q = .1120 + .0125 * (1 - w ** .8); return V((q * math.sin(a), q * math.cos(a)))
    def outr(t):
        k = abs(t); s = 1 if t >= 0 else -1
        if k < .40: return V((s * lerp(0, .186, k / .40), .1640))
        v = (k - .40) / .60; return V((s * (.186 + .009 * v + .002 * math.sin(v * 9)), lerp(.1640, -.168 + .008 * math.cos(t * 9), v)))
    def inn2(t):                                                               # below the middle it lets go of the circle and hangs straight
        k = abs(t); s = 1 if t >= 0 else -1; p = inn(t); e = sm(.66, .80, k); w = abs(math.sin((k - .66) * 9 * PI)); q = V((s * (.1290 - .0070 * w), lerp(-.010, -.160, (k - .66) / .34))); return p.lerp(q, e) if e > 0 else p
    def F(u, v): t = u * 2 - 1; p = inn2(t).lerp(outr(t), v); a = math.sin(t * 23) * .0030 * (.4 + .6 * v); return V((p.x, -.0490 + .0060 * sm(.45, .8, abs(t)) - a, p.y))
    vs, fs, idx = [], [], []; g = lambda i, j: i * (nv + 1) + j; vs = [F(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]
    for i in range(nu):
        for j in range(nv):
            q = [g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)]; c = [vs[k] for k in q]; n = (c[1] - c[0]).cross(c[3] - c[0]); q = q if n.y < 0 else q[::-1]; c = [vs[k] for k in q]
            if j in (1, 3, 4) and (i + (j == 3)) % 2 == 0:                        # a hole: pressed in with the end of a brush
                m = sum(c, V()) / 4; k = len(vs); vs += [m + (p - m) * .54 + V((0, .0042, 0)) for p in c]
                for t in range(4): u_ = (t + 1) % 4; fs.append((q[t], q[u_], k + u_, k + t)); idx.append(0)
                fs.append((k, k + 1, k + 2, k + 3)); idx.append(2)
            else: fs.append(tuple(q)); idx.append(0)
    o.append(mk(vs, fs, [wh, wh2, hole], idx, lump=.0004)); N = 65
    for v, q, h in ((0, .0044, wh), (.3334, .0032, wh2)): o.append(line([F(i / (N if v == 0 else 30), v) + V((0, -.0014, 0)) for i in range((N if v == 0 else 30) + 1)], q, h, seg=3, per=1))
    for s in (0, 1):
        o.append(line([F(s, v) + V((0, -.001, 0)) for v in (0, .5, 1)], .0042, wh, seg=5, per=1))
        for i in range(4): p = F(s, .08 + .28 * i); o.append(knob(p + V((0, -.0010, -.0085)), (.0086, .0072, .0092), wh, seg=5, rows=4)); 
    for i in range(7): p = F(.315 + .37 * i / 6, 1); o.append(loop((p.x, YR, Z - .0005), .0082, .0021, wh2, rot=(0, PI / 2, .3), n=6, sides=3))
    return curtain('curtLace', o, seed=66, amp=.0006)



if __name__ == '__main__':
    run('home1', REG)
