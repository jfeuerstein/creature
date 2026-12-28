"""Three beds and twenty two things to look under, so that no two grounds of the shore are lifted the same way.  Pack `covers`.
tools/blender.sh art/covers.py                 builds everything into public/models/covers.glb
tools/blender.sh art/covers.py bedRib coverHat builds just those into the scratch pack public/models/_covers.glb

Units are game units, as in shore.py and sets.py. The player works on basinA's floor, so each bed takes its heights from
that finished mesh (Stage in sets2.py) and may leave it by LIM at most inside |x| < 2, y -3.4 to 3.8. Everything else is new.

The close-ups stand under a sheet of water, and the clay shader dims red and lifts blue below it: every floor turned
the same mint green. Colours of the beds are therefore written the way they should LOOK, and drown() works out the paint.

  bedRib bedMussel bedWeed                                       zones 2, 4, 5
  coverScallop coverOyster coverPlank coverWhelk coverSaucer     zone 2
  coverClumpA coverClumpB coverClumpC (.t1 .t2 .t3) coverRope    zone 4
  matA matB matC (.s1 in .s2 in .s3 ...)                         zone 5: turn every segment about x and the mat rolls up
  kelpGateA kelpGateB (.l .r) coverBoulder                       zone 6: turn .l and .r about the depth axis
  potLid coverBucket coverColander coverSlate coverTub coverHat coverPlatter      zone 7
"""
import shore, sets, sets2
from sets2 import *

REG = {}
def scene(*names):
    def deco(fn):
        for n in names: REG[n] = fn
        return fn
    return deco
TAU = 2 * math.pi


# ================================================================ helpers
LIM = .026
def middle(x, y): return sm(2.55, 2.05, abs(x)) * sm(4.25, 3.80, y) * sm(-4.1, -3.45, y)
def over(old, new):
    """basinA's floor where the player works, the new one outside"""
    def h(x, y): m = middle(x, y); a, b_ = old(x, y), new(x, y); q = LIM + (1 - m) ** 2 * 4; return a + max(-q, min(q, b_ - a))
    return h


def drown(*obs, k=1.12, soft=1.0):
    """what the shader does to a set under water, undone (render/clay.ts: tint .40 1.03 1.68 at .78, then 1.24 brighter)"""
    for o in obs:
        fix(o); out = []
        for v, (c, g) in zip(o.data.vertices, PAINT[o.name]):
            d = min(1, max(0, (1.35 - v.co.z / U) * 1.1)); f = [(1 + (t - 1) * .78 * d) * (1 + .24 * d) for t in (.40, 1.03, 1.68)]; c = [x * ((1 - soft) + soft / y) * k for x, y in zip(L(c), f)]; m = max(1.0, *c) ** .85; out.append((tuple(min(1.0, x / m) for x in c), g))
        PAINT[o.name] = out
    return list(obs)


def film(name, xs, ys, mask, at, col, up=None):
    """a skin laid on a surface wherever mask(x, y) > 0, with an outline cut to the zero line: puddles, flaking paint.
    at(x, y) gives the point; col(x, y, m) the colour and gloss; up(x, y) the normal (straight up if left out)"""
    V, N, C, F, vid = [], [], [], [], {}; M = {}
    def m(i, j):
        if (i, j) not in M: M[i, j] = mask(xs[i], ys[j])
        return M[i, j]
    def add(key, x, y, q):
        if key not in vid: vid[key] = len(V); V.append(Vector(at(x, y))); N.append(Vector(up(x, y)) if up else Vector((0, 0, 1))); C.append(col(x, y, q))
        return vid[key]
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            for T_ in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1))):
                w = [m(*q) for q in T_]
                if max(w) <= 0: continue
                P = []
                for a in range(3):
                    p, q, u, v = T_[a], T_[(a + 1) % 3], w[a], w[(a + 1) % 3]
                    if u > 0: P.append(add(p, xs[p[0]], ys[p[1]], u))
                    if (u > 0) != (v > 0): t = u / (u - v); P.append(add((min(p, q), max(p, q)), xs[p[0]] + (xs[q[0]] - xs[p[0]]) * t, ys[p[1]] + (ys[q[1]] - ys[p[1]]) * t, 0))
                F += [(P[0], P[k], P[k + 1]) for k in range(1, len(P) - 1) if len({P[0], P[k], P[k + 1]}) == 3]
    return mesh(name, V, F, C, normals=N)


def patch(b, pts, at, col, mid=None, up=.004):
    """a flat shape painted onto a surface: pts is its outline in the surface's own x, y (star shaped round its middle)"""
    m = len(pts); cx, cy = sum(p[0] for p in pts) / m, sum(p[1] for p in pts) / m; A_ = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])); P = pts if A_ > 0 else pts[::-1]
    b.add([at(cx, cy, up)] + [at(x, y, up) for x, y in P], [(0, j + 1, (j + 1) % m + 1) for j in range(m)], [cg(mid or col)] + [cg(col)] * m)
def stroke(b, pts, w, at, col, up=.005, per=3):
    """one pull of the brush along pts; w is the half width, one number or one per point"""
    pts = [Vector((p[0], p[1], 0)) for p in pts]; n = len(pts); w = [w] * n if isinstance(w, (int, float)) else list(w); P, W_ = [], []
    for i in range(n - 1):
        q = [pts[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]; ww = [w[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)]
        for j in range(per): P.append(K._cr(*q, j / per)); W_.append(max(.004, K._cr(*ww, j / per)))
    P.append(pts[-1]); W_.append(w[-1]); V, C = [], []; m = len(P)
    for i, p in enumerate(P): t = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); s_ = Vector((-t.y, t.x, 0)) * W_[i]; V += [at((p - s_).x, (p - s_).y, up), at((p + s_).x, (p + s_).y, up)]; C += [cg(col, i, m)] * 2
    b.add(V, [f for i in range(m - 1) for f in ((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1))], C)


def turnd(b, rows, S, pt, col, a=None, z=None, ca=None, cz=None):
    """a turned form that need not be round. rows: anything, one per ring; pt(row, angle) the point; col(row, angle, p) the colour.
    Rings run from the middle of the top, over the rim, to the middle of the underside. a and z are those two middles"""
    R_ = [[Vector(pt(r, TAU * j / S)) for j in range(S)] for r in rows]; C = [[cg(col(r, TAU * j / S, p)) for j, p in enumerate(q)] for r, q in zip(rows, R_)]; b.loft([q[::-1] for q in R_], [c[::-1] for c in C], a, z, ca, cz)


def cast_(b, p, r, R, col):
    """a lugworm's cast: short curls of squeezed sand dropped on each other, no two the same way"""
    p = Vector(p); a0 = R.uniform(0, 6.28)
    for i in range(7):
        lay = (0, 0, 0, 0, 1, 1, 2)[i]; a = a0 + i * 1.65 + R.uniform(-.3, .3); c = p + pol(r * (.50, .24, .04)[lay], a) + Z * r * (.12 + .27 * lay); l = r * (.62, .50, .34)[lay]; h_ = a + 1.57 + R.uniform(-.5, .5); bw = R.choice((-1, 1)) * l * .55
        pts = [c + pol(l * u, h_) + pol(bw * (1 - (u * 1.25) ** 2), h_ + 1.57) + Z * r * v for u, v in ((-.85, -.06), (-.45, .06), (0, .10), (.45, .06), (.85, -.05))]; t = .30 + .20 * lay + R.uniform(0, .25); w = r * R.uniform(.19, .235)
        b.tube(pts, [w * .8, w, w, w, w * .65], lambda q, t=t: (mix(col[0], col[1], t + .22 * math.sin(q * 21)), .3), seg=6, per=1, caps=(1, 1))
def razor_(b, p, a, l, tilt, R, w=.105):
    """a razor shell standing half in the sand, both halves still joined: olive skin over cream, lilac bands"""
    d = (pol(1, a) + Z * tilt).normalized(); s_ = d.cross(Z).normalized(); u = s_.cross(d).normalized(); u = u if u.z > 0 else -u; n = 9; p = Vector(p); an = (0, .5, 1.05, math.pi / 2, math.pi - 1.05, math.pi - .5, math.pi)
    for v, off in ((1, .0), (-1, .0)):
        rings, C = [], []
        for i in range(n):
            t = i / (n - 1); c = p + d * l * t + s_ * (v * w * (.95 + .25 * t) + l * .10 * (t - t * t) * 2); k = 1 - .55 * (i == n - 1) - .10 * (i == n - 2); rings.append([c + s_ * w * k * math.cos(q) * v + u * w * .72 * k * math.sin(q) for q in an]); e = .5 + .5 * math.sin(i * 2.4 + v); C.append([(mix(mix('#FFF3DC', '#C49A62', .22 + .5 * e), '#8E5C8A', .55 * (i % 3 == 1) + .25 * (j in (0, 6))), .62) for j in range(7)])
        if v < 0: rings = [r_[::-1] for r_ in rings]; C = [c[::-1] for c in C]
        b.loft([r_[::-1] for r_ in rings], [c[::-1] for c in C], None, rings[-1][3] * .5 + (p + d * l * 1.03) * .5 + s_ * v * w * .6, closed=False)


# ================================================================ the beds
XS = [-8, -5.6, -4.3, -3.5] + steps(-3.0, 3.0, .40) + [3.0, 3.5, 4.3, 5.6, 8]
def shell_mix(b, S_, R, x, y, r, i):
    """one shell from a mixed handful, lying as it fell"""
    p = S_.down(x, y)[0] + Z * .02; C = (('#FFF3DC', '#E8A890'), ('#F7D6D0', '#B8506A'), ('#FFFAEE', '#C9A27A'), ('#EFE3F0', '#8A5E8E'), ('#FFE6BE', '#D8743C'))[i % 5]; a = R.uniform(0, 6.28)
    if i % 4 == 3: shell_spire(b, p, r * 1.75, r * .55, *C, rot=a, S=8, whorls=4)
    elif i % 4 == 1 and r > .26: scallop(b, p, r * 1.25, a, *C, R, S=13, bite=None, tilt=.10)
    else: shell_fan(b, p, r, *C, rot=a, S=11, tilt=.10, ears=i % 2 == 0)


@scene('bedRib')
def bed_rib(n):
    """zone 2: a sunny flat of gold ribs with the sky lying in the troughs, shells in a loose ring, and one bleached plank from somewhere else"""
    R = random.Random(71); old = stage('basinA'); far = lambda x, y: sm(4.0, 6.5, y)
    def ph_(x, y): return (y + .17 * x + 1.15 * nz((x * .8, y * .55, 0), .30, 73) + .10 * nz((x, y, 0), .9, 5)) / 1.22
    def rib(x, y): f = ph_(x, y) % 1.0; f = f ** .82; return (.5 - .5 * math.cos(TAU * f)) ** .85 * (.80 + .40 * nz((x * .5, y, 0), .5, 8))      # long soft ridges, a little steeper toward the sea
    new = lambda x, y: .11 + .09 * rib(x, y) + far(x, y) * (.22 * rib(x, y) + .10 * nz((x, y, 0), .3, 4)) + .55 * sm(9.5, 13, y); h = over(old, new)
    pud = lambda x, y: .30 * sm(-.10, .42, nz((x * .30, math.floor(ph_(x, y) + .5) * 2.7 + .3, 0), 1.0, 31) + .22 * nz((x, y, 0), .55, 12) + .10 * far(x, y)) - .02 - rib(x, y)
    def paint(p, q):
        t = rib(p.x, p.y); m = pud(p.x, p.y); c = mix(mix('#B98B52', '#E0B874', sm(.03, .50, t)), '#F6E2B2', sm(.38, 1.0, t)); c = mix(c, '#94683E', .50 * sm(-.20, -.01, m)); return mix(c, '#EBD3A2', .55 * sm(4.8, 9, p.y) + .16 * nz(p, .8, 5)), .14 + .30 * sm(-.2, .0, m)
    fl = terrain(n + 'f', XS, span(-8.8, .8, -5.6, .18, 4.6, .32, 9.4, .9, 13.7), h, paint, lambda x, y: .17 * rib(x, y) * (1 + .8 * far(x, y)), k=1.3); G_ = Skin(fl); gz = lambda x, y, e=0: G_.down(x, y)[0] + Z * e
    # water left in the troughs: flat, so the whole puddle takes the sky at once
    def sky(x, y, m): t = sm(.0, .07, m); s_ = nz((x * .6, y * 2.6, 0), 1.0, 3); return mix(mix('#F3DDB0', '#D4EEEC', t), mix('#9AD0DA', '#F2FBF6', sm(-.15, .30, s_)), sm(.05, .20, m) * .85), .9
    wet = film(n + 'w', steps(-5.2, 5.2, .24), steps(-6.0, 9.6, .085), pud, lambda x, y: gz(x, y, .014), sky); NOAO.add(wet.name)
    # a plank from a wreck, bleached like a bone, half under
    k = Clay(n + 'k', 5, warp=.035, wf=1.0, k=.03); ro = (.05, .10, -.50); M = Euler(ro).to_matrix(); c0 = Vector((2.35, 5.55, .30)); at = lambda x, y, z=0: c0 + M @ Vector((x, y, z)); k.slab(c0, (4.3, 1.02, .27), '#EFE4CE', ro, rnd=.34)
    for x, y, r in ((-1.72, -.24, .085), (-1.66, .25, .085)): k.log([at(x, y, -.3), at(x, y, .4)], r, None, k=.03, sub=True)
    k.score(at(-2.2, .06, .16), at(.6, .02, .16), .045, .05); k.score(at(-1.2, -.3, .16), at(1.4, -.26, .16), .03, .03); k.ball(at(-2.18, .16, .0), (.20, .13, .3), None, ro, k=.05, sub=True); k.ball(at(-2.2, -.42, .1), (.14, .16, .3), None, ro, k=.05, sub=True)
    def bleached(P, N, C, G, K_):
        q = (P - np.array(tuple(c0), np.float32)) @ np.array(M, np.float32); g = np.sin(q[:, 1] * 30 + 3 * pn(q * np.array([.25, 1, 1], np.float32), 1.6, 3)); C = C * (1 + .10 * g)[:, None]; C = cmix(C, '#B9A184', ns(.2, 1, -g) * .45); C = cmix(C, '#4A3426', ns(-.02, -.40, K_) * .8); C = cmix(C, '#FFFDF2', ns(.12, .6, K_) * .6); return cmix(C, '#9A7146', (1 - ns(.12, .42, P[:, 2])) * .7), G * 0 + .12
    pl = k.skin(900, .05, bleached, floor=.05, eye=EYES, lump=.012, lf=2.5); S_ = Skin([fl, pl]); b = Bag(n + 'b')
    for x, y in ((-.55, .1), (.35, -.2), (.62, .02)): p, q = S_.down(*at(x, y).xy); acorn(b, p, q, R.uniform(.09, .13), '#FFF8E8', seg=7)
    # casts, with the dimple where the worm breathes in
    for x, y, s_ in ((-1.95, 3.35, 1.15), (2.25, 1.05, 1.0), (-2.15, -1.35, 1.1), (1.75, -2.75, 1.2), (.45, 4.55, 1.0), (-2.75, 5.9, 1.1)): g = gz(x, y); cast_(b, g - Z * .03, .34 * s_, R, ('#A86A30', '#F0CB88')); b.dome(g + pol(.60 * s_, R.uniform(3.4, 5.6), .012), Z, .10, .003, ('#9A6232', .3), seg=9, sink=.0)
    # razor shells standing in the sand, at a slant
    for x, y, a, l, ti in ((-2.28, .05, 1.28, 1.35, .20), (.55, 3.78, -.22, 1.55, .16)): razor_(b, gz(x, y) - Z * .10, a, l, ti, R)
    # the ring
    ring_ = [(-2.05, 2.75, .30), (-1.15, 3.55, .38), (-.35, 3.95, .22), (2.05, 3.05, .34), (2.4, 2.35, .20), (2.15, -.95, .26), (2.22, -1.75, .36), (-2.25, -2.15, .24), (-1.98, -3.05, .38), (-1.05, -3.75, .26), (-.1, -4.0, .20), (.85, -3.85, .34), (-2.3, .05, .20), (1.55, 3.75, .20), (-2.45, 4.35, .30), (-1.6, 4.95, .24), (.2, 5.6, .26), (-.9, 6.5, .30), (-3.0, 7.2, .34), (.9, 7.6, .30)]
    for i, (x, y, r) in enumerate(ring_): shell_mix(b, S_, R, x, y, r, i)
    flakes(b, lambda x, y: S_.down(x, y)[0].z, R, [(x + R.gauss(0, .38), y + R.gauss(0, .26)) for x, y, r in ring_ for _ in range(4)], ['#FFFFFF', '#F6CFC2', '#E59A90', '#D8C0D0', '#FFF0C8'], r=(.05, .10), up=.02)
    return A(n, drown(fl, k=1.3, soft=.74) + drown(b.obj(), k=1.2, soft=.8) + drown(pl) + drown(wet, k=1.05), ao=.08)


HUSK = ('#2C3A78', '#22305E', '#3A4C8E', '#2A2E52', '#43406E', '#25345F')
def packed(b, S_, R, spots, size, tilt=.35):
    """mussels shoulder to shoulder, round ends up: spots are (x, y), size(x, y) the length"""
    for x, y in spots:
        i0 = len(b.C); p, q = S_.down(x, y); l = size(x, y) * R.uniform(.86, 1.12); a = -math.pi / 2 + R.gauss(0, .62); d = pol(1, a, .42 + R.gauss(0, .12)); k = (q * .5 + Vector((R.gauss(0, .16), -.45, .8))).normalized(); husk(b, p - pol(l * .42, a) + q * l * .02, d, k, l, R.choice(HUSK), R, w=1.22, far=y > 7.4); dark = R.uniform(.38, .62); b.C[i0:] = [(mix(c, '#080B1C', dark), min(.8, g + .06)) for c, g in b.C[i0:]]
def poisson(R, box, gap, ok, tries=9000):
    """points no nearer to each other than gap(x, y)"""
    P = []; G = {}; c = .5
    for _ in range(tries):
        x, y = R.uniform(box[0], box[1]), R.uniform(box[2], box[3])
        if not ok(x, y): continue
        g = gap(x, y); i, j = int(x // c), int(y // c); r = int(g // c) + 1
        if all((x - u) ** 2 + (y - v) ** 2 > g * g for a in range(i - r, i + r + 1) for e in range(j - r, j + r + 1) for u, v in G.get((a, e), ())): P.append((x, y)); G.setdefault((i, j), []).append((x, y))
    return P


@scene('bedMussel')
def bed_mussel(n):
    """zone 4: a bright clearing in a crowd. Blue black mussels shoulder to shoulder on every side, gaps of cream and orange, the stump of a mooring post"""
    R = random.Random(81); old = stage('basinA')
    side = lambda x, y: sm(2.02, 2.75, abs(x) + .55 * nz((x * .6, y, 0), .55, 21) + .10 * nz((x, y, 0), 1.6, 5)); back = lambda x, y: sm(3.45, 4.35, y - .05 * x * x + .55 * nz((x, y * .5, 0), .55, 3)); front = lambda x, y: sm(-3.95, -4.7, y + .10 * x * x + .35 * nz((x, y, 0), .7, 9)); edge = lambda x, y: max(side(x, y), back(x, y), front(x, y))
    gaps = ((.55, 4.62, .62, .42), (-2.42, 1.15, .40, .55), (2.45, -1.35, .42, .60), (2.65, 5.5, .70, .55), (-.6, 7.0, .85, .55), (-2.4, -3.3, .40, .45)); gap_ = lambda x, y: max(sm(1.15, .55, math.hypot((x - a) / r, (y - c) / s_) + .22 * nz((x, y, 0), 1.7, 4)) for a, c, r, s_ in gaps)
    new = lambda x, y: .11 + .05 * nz((x, y, 0), .7, 2) + .30 * side(x, y) + .34 * back(x, y) + .12 * front(x, y) + .26 * max(0, y - 4.4) * (1 + .5 * nz((x, y, 0), .45, 7)) + .20 * edge(x, y) * nz((x, y, 0), .9, 6); h = over(old, new)
    def paint(p, q):
        e = edge(p.x, p.y); g = gap_(p.x, p.y) * e; v = .5 + .9 * nz(p, .8, 2) + .4 * nz(p, 2.6, 4); c = mix('#5E8A84', '#A6CDBC', v); c = mix(c, '#D6EEDC', .50 * sm(2.6, .6, math.hypot(p.x, (p.y - .3) * .7))); c = mix(c, '#0E1426', sm(.10, .55, e)); return mix(c, mix('#F3E2C0', '#EE8A3C', sm(-.05, .20, nz(p, 1.3, 14))), sm(.25, .7, g)), .30 - .15 * g
    fl = terrain(n + 'f', XS, span(-8.8, 1.0, -5.6, .42, 6.0, .6, 9.5, 1.4, 13.7), h, paint, lambda x, y: h(x, y) + .035 * nz((x, y, 0), 2.6, 5), k=1.2); G_ = Skin(fl); gz = lambda x, y: G_.down(x, y)[0].z
    # shingle: flat pebbles in greens and grays, then nacre
    b = Bag(n + 's'); clear = lambda x, y: edge(x, y) < .35
    P = poisson(R, (-2.6, 2.6, -5.0, 4.2), lambda x, y: .370 + .10 * nz((x, y, 0), .7, 3), clear, 5000)
    for x, y in P:
        r = R.uniform(.15, .25); c = R.choice(['#7FB0A4', '#9CC8B4', '#5F8E8A', '#74A8AC', '#B4D2BC', '#8EA8A4', '#4F7F80']); c = mix(c, '#D8F0DE', .34 * sm(2.4, .6, math.hypot(x, (y - .3) * .7))); m = 8 if r > .20 else 7; jt = [R.uniform(.90, 1.08) for _ in range(m)]; a = R.uniform(0, 6.28); s_ = R.uniform(.62, .95); Q = lambda k, z: [Vector((x + u.x, y + u.y, z)) for u in [(pol(1, a) * math.cos(TAU * j / m) + pol(1, a + math.pi / 2) * s_ * math.sin(TAU * j / m)) * r * k * jt[j] for j in range(m)]]; z0 = gz(x, y)
        b.loft([Q(1.0, z0 - .006), Q(.70, z0 + .020)], [(mix(c, '#3E5450', .26), .35), (c, .45)], None, Vector((x, y, z0 + .026)), cb=(mix(c, '#FFFFFF', .10), .45))
    NAC = ['#FFFFFF', '#D8F6F0', '#F6D4EE', '#BEE6FA', '#FFF0D0']
    for i in range(46):       # broken mother of pearl: thin bright scales
        x, y = (R.uniform(-1.9, 1.9), R.uniform(-4.0, 3.7)); r = R.uniform(.05, .125)
        if not clear(x, y): continue
        a = R.uniform(0, 6.28); t = pol(R.uniform(.05, .22), R.uniform(3.6, 5.8)); m = R.choice((4, 5, 5)); z0 = gz(x, y) + .026; O = [Vector((x, y, 0)) + pol(r * R.uniform(.7, 1.15), a + TAU * j / m) for j in range(m)]; O = [Vector((q.x, q.y, z0 + max(.0, (q.x - x) * t.x + (q.y - y) * t.y))) for q in O]; c = NAC[i % 5]; b.add([Vector((x, y, z0 + .022))] + O, [(0, j + 1, (j + 1) % m + 1) for j in range(m)], [(c, .8)] + [(mix(c, NAC[(i + 2) % 5], .6), .8)] * m)
    shin = b.obj()
    # the post: tarred, worn to a pale crown, with the ring nobody has tied to since
    k = Clay(n + 'k', 4, warp=.05, wf=1.1, k=.05); B0 = Vector((-1.72, 5.15, .2)); ax = Vector((-.10, .06, 1)).normalized(); up_ = lambda t: B0 + ax * t; k.log([up_(-.2), up_(.9), up_(1.62)], [.70, .60, .56], '#2A2230'); k.slab(up_(2.12), (2, 2, .62), None, (.16, -.12, 0), rnd=.1, k=.10, sub=True)
    for a, r in ((-2.2, .05), (-1.2, .045), (-.5, .05), (-1.75, .04), (-2.9, .05)): k.score(up_(.2) + pol(.66, a), up_(1.7) + pol(.58, a + .08), r, .05)
    def tar(P, N, C, G, K_):
        q = P - np.array(tuple(B0), np.float32); top_ = ns(.62, .9, N[:, 2]) * ns(1.1, 1.4, q[:, 2]); rr = np.hypot(q[:, 0] + .16, q[:, 1] - .1); C = cmix(C, '#5E4E6A', ns(.05, .5, K_) * .6); C = cmix(C, '#0C0A10', ns(-.02, -.35, K_) * .8); C = cmix(C, '#E9D3A8', top_); C = cmix(C, '#A5763E', top_ * ns(.1, .9, np.sin(rr * 34 + 1.5 * pn(P, 2, 3))) * .75); C = cmix(C, '#6E9A4A', (1 - ns(.15, .55, q[:, 2])) * .5); return C, .55 - .4 * top_
    post = k.skin(760, .055, tar, floor=.15, eye=EYES, lump=.02, lf=3)
    b = Bag(n + 'b'); S_ = Skin([fl, post]); c1 = up_(.86) + Vector((.10, -.66, 0)); rust = lambda t: (mix('#C4531E', '#F08A3A', .5 + .5 * math.sin(t * 21)), .3); b.tube([c1 + Vector((-.16, .14, .16)), c1 + Vector((-.10, -.02, .17)), c1 + Vector((.10, -.02, .17)), c1 + Vector((.16, .14, .16))], .075, rust, seg=6, per=2)
    S = 16; rg = [c1 + Vector((.36 * math.sin(TAU * j / S), -.10 - .10 * math.cos(TAU * j / S), -.18 + .36 * math.cos(TAU * j / S))) for j in range(S)]; T_ = [[g + (g - c1 - Vector((0, -.1, -.18))).normalized() * .075 * math.cos(q) + Vector((0, -.97, -.26)) * .075 * math.sin(q) for q in [TAU * i / 6 for i in range(6)]] for g in rg]; b.loft(T_ + [T_[0]], [rust(j / S) for j in range(S + 1)])
    # the crowd
    ok = lambda x, y: edge(x, y) > .30 and gap_(x, y) < .55 and math.hypot(x - B0.x, y - B0.y) > .74 and abs(x) < 3.05 + .16 * max(0, y); sz = lambda x, y: .74 + .14 * sm(4, 6, y) + .24 * sm(6, 9, y); packed(b, S_, R, poisson(R, (-4.8, 4.8, -5.7, 10.6), lambda x, y: sz(x, y) * (.555 + .05 * sm(6, 8, y)), ok, 14000), sz)
    # strays that crept in
    for x, y, m in ((-2.0, 2.95, 3), (1.95, .98, 3), (-1.9, -1.95, 2), (2.05, -2.85, 3)):
        for i in range(m): a = i * 2.2 + x; p = Vector((x, y, gz(x, y) + .02)) + pol(.17, a); husk(b, p - pol(.16, a), (pol(1, a) + Z * .35), Z, .46, R.choice(HUSK), R, w=1.1)
    # barnacle gaps: cones on the cream, cushions of orange
    for a, c, r, s_ in gaps:
        for i in range(15 if c < 5 else 11): t = pol(math.sqrt(R.random()) * .98, R.uniform(0, 6.28)); x, y = a + t.x * r, c + t.y * s_; p, q = S_.down(x, y); b.barnacle(p, q, R.uniform(.08, .15), '#FFF4DE', seg=6) if i % 3 else bead(b, p, q, R.uniform(.09, .16), ('#EE7E2C', .5), top=('#FFB45A', .5), h=.7, seg=6)
    return A(n, drown(fl, shin, post, b.obj()), ao=.09)


WR = {'amber': ('#4E2408', '#A0560E', '#D9982E'), 'olive': ('#262A0C', '#545E1A', '#8E9438'), 'honey': ('#3E1C08', '#84441A', '#C47E30'), 'moss': ('#1E260E', '#3E4E1E', '#748236')}
def wrack(b, sk, R, x, y, a, l, kind, w=.13, br=3, lift=.05, curl=.35, plain=False, ds=.12):
    """one big arm of bladderwrack thrown over the ground: a ribbed strap that forks left and right, bladders in pairs at every fork, fat pale tips"""
    c = WR[kind]; P = drape(sk, x, y, a, l, lift=lift, R=R, curl=curl, ds=ds); g = .6
    if len(P) < 5: return
    q = thin_path(P, 6); m = len(q) - 1
    if plain: b.tube(q, [w * (.7 + .5 * math.sin(math.pi * min(1, t / m + .15))) for t in range(m + 1)], grad([c[0], mix(c[0], c[1], .7), mix(c[0], c[1], .9)], .5), strap=True, flat=.3, per=1); return
    frond(b, q, [w * (.70 + .35 * sm(0, .5, t / m) - .10 * (t == m)) for t in range(m + 1)], grad([c[0], mix(c[0], c[1], .75), c[1], mix(c[1], c[2], .4)], g), per=1, lite=True, ruff=.03, rf=1.7, start=.8, th=.26)
    def limb(p, d, f, t, z=0):       # a side arm with two tips
        d = Vector((d.x, d.y, 0)).normalized(); s2 = Vector((-d.y, d.x, 0)); on = lambda v, h: Vector((v.x, v.y, max(sk.down(v.x, v.y)[0].z + h, v.z - f * .45))); e = on(p + d * f * .55, lift + z); c1 = mix(c[1], c[2], .15 + .35 * t); frond(b, [p - d * w * .3, p.lerp(e, .55) + Z * .05, e], [w * .72, w * .88, w * .86], grad([mix(c[0], c[1], .7), c1], g), per=1, lite=True, tip=.4, th=.30)
        for s_ in (-1, 1): v = on(e + d * f * .42 + s2 * s_ * f * R.uniform(.20, .34), lift + z); frond(b, [e - d * w * .35, v], [w * .66, w * .98], grad([c1, mix(c[1], c[2], .75), mix(c[2], '#FFF2B0', .22)], g), per=1, lite=True, tip=.95, th=.40)
    def pair(p, d, r):
        d = Vector((d.x, d.y, 0)).normalized(); s2 = Vector((-d.y, d.x, 0))
        for s_ in (-1, 1): bead(b, p + s2 * s_ * w * .92 + Z * r * .1, s2 * s_ * .25 + Vector((0, -.25, 1)), r, (mix(c[1], c[2], .40), .8), top=(mix(c[2], '#FFF6C0', .50), .8), h=1.25, seg=6, sink=.5)
    n = len(P) - 1; hd = lambda j: (P[min(j + 2, n)] - P[max(0, j - 1)])
    for i in range(br):
        t = .28 + .50 * i / max(1, br - 1) if br > 1 else .5; j = int(t * n); h_ = math.atan2(hd(j).y, hd(j).x); s_ = 1 if (i + int(x * 7)) % 2 else -1; limb(P[j], pol(1, h_ + s_ * R.uniform(.50, .80)), l * R.uniform(.26, .36) + .12, t, .02 * (i % 2)); pair(P[max(1, j - 2)], hd(j), w * R.uniform(.62, .86))
    h_ = math.atan2(hd(n - 2).y, hd(n - 2).x)
    for s_ in (-1, 1): limb(P[-1] - pol(w * .5, h_), pol(1, h_ + s_ * R.uniform(.24, .42)), l * R.uniform(.20, .26) + .14, 1.0, .02 * s_)
    pair(P[-2], hd(n - 2), w * R.uniform(.70, .90))


@scene('bedWeed')
def bed_weed(n):
    """zone 5: a glade. Bladderwrack hangs in from all sides, amber and olive, and a thread of clean sand runs down the middle"""
    R = random.Random(91); old = stage('basinA'); cx = lambda y: .50 * math.sin(y * .82 + .5) + .16 * math.sin(y * 1.9) + .10 * max(0, y - 3.5); wd = lambda y: .33 + .07 * math.sin(y * 1.3 + 2) + .03 * max(0, y - 3)
    run = lambda x, y: 1 - abs(x - cx(y)) / wd(y) + .16 * nz((x, y, 0), 1.6, 3)      # above 0 in the bed of the trickle
    bank = lambda x, y: sm(2.15, 3.3, abs(x) + .45 * nz((x * .6, y, 0), .6, 21)); back = lambda x, y: sm(3.7, 5.2, y - .02 * x * x + .5 * nz((x, y, 0), .6, 3)) * sm(.0, -.9, run(x, y) - .25 * sm(5, 7, y)); edge = lambda x, y: max(bank(x, y), back(x, y))
    new = lambda x, y: .12 + .05 * nz((x, y, 0), .8, 2) - .07 * sm(-.15, .4, run(x, y)) + .42 * bank(x, y) + .50 * back(x, y) + .20 * max(0, y - 5) + .22 * edge(x, y) * nz((x, y, 0), .8, 6); h = over(old, new)
    def paint(p, q):
        t = run(p.x, p.y); v = .5 + .9 * nz(p, .7, 2) + .35 * nz(p, 2.3, 4); c = mix('#6A4726', '#A87C46', v); c = mix(c, '#43280F', .65 * sm(-.55, -.02, t)); return mix(c, '#1E1C08', sm(.06, .55, edge(p.x, p.y))), .30
    fl = terrain(n + 'f', [-8, -5.6, -4.3, -3.5, -3.0] + steps(-2.6, 2.6, .43) + [2.6, 3.0, 3.5, 4.3, 5.6, 8], span(-8.8, .9, -5.6, .34, 5.6, .6, 9.6, 1.2, 13.7), h, paint, lambda x, y: h(x, y) - .14 * sm(-.35, .30, run(x, y)) + .03 * nz((x, y, 0), 2.2, 5), k=1.3); G_ = Skin(fl); gz = lambda x, y, e=0: G_.down(x, y)[0] + Z * e
    # the trickle: a ribbon of washed sand, and in it a thread of water
    def sand_(x, y, m): t = .5 + .5 * math.sin((y + .5 * abs(x - cx(y))) * 9 + 3 * nz((x, y, 0), .9, 8)); return mix(mix('#A9753C', mix('#DDB878', '#F6E2B4', t), sm(.0, .16, m)), '#FFF3D2', .25 * sm(.3, .8, m)), .25
    snd = film(n + 's', steps(-1.7, 2.7, .17), steps(-6.0, 7.8, .27), lambda x, y: run(x, y) - 1.35 * sm(4.4, 7.4, y), lambda x, y: gz(x, y, .010), sand_, lambda x, y: Vector((.35 * sm(.35, .0, run(x, y)) * math.copysign(1, cx(y) - x), .10 * math.cos(y * 9), 1)).normalized()); NOAO.add(snd.name)
    thread = lambda x, y: 1 - abs(x - cx(y) - .10 * math.sin(y * 2.1)) / (wd(y) * .42) + .34 * nz((x * .6, y * .55, 0), 1.3, 6) + .04 - 1.3 * sm(3.8, 6.4, y)
    wet = film(n + 'w', steps(-1.7, 2.7, .12), steps(-6.0, 6.8, .19), thread, lambda x, y: gz(x, y, .020), lambda x, y, m: (mix('#FFF6DA', mix('#A9DCD8', '#F2FFFA', sm(-.1, .4, nz((x * 2.2, y * .7, 0), 1.2, 3))), sm(0, .35, m)), .9)); NOAO.add(wet.name)
    b = Bag(n + 'b'); KD = ('amber', 'olive', 'honey', 'amber', 'moss', 'olive', 'amber', 'honey')
    # under layer, dark and plain, then the arms that catch the light
    for i in range(6): s_ = -1 if i % 2 else 1; y = -5.0 + 9.6 * (i + R.random()) / 6; wrack(b, G_, R, s_ * R.uniform(2.9, 3.3), y, -math.pi / 2 + s_ * R.uniform(-.9, -.2), R.uniform(1.1, 1.6), ('moss', 'olive')[i % 3 == 0], w=.15, plain=True, lift=.03 + .02 * (i % 3), ds=.16)
    for i, (x, y, a, l) in enumerate(((-2.75, 4.7, -1.15, 1.9), (2.95, 4.6, -2.05, 1.9), (-2.85, 2.6, -1.42, 1.9), (2.95, 2.3, -1.74, 1.9), (-2.75, .75, -1.40, 1.7), (2.85, .45, -1.75, 1.7), (-2.75, -1.15, -.90, 1.9), (2.80, -1.3, -2.25, 1.9), (-2.9, -2.3, -.70, 1.3), (2.95, -2.6, -2.40, 1.3), (-2.5, -3.2, -.95, 1.6), (2.55, -3.5, -2.15, 1.5))): wrack(b, G_, R, x, y, a, l, KD[i % 8], w=.105, br=2 if i < 8 else 1, lift=.07, curl=.25)
    for i, (x, y, a, l) in enumerate(((-3.3, 7.4, -1.25, 2.8), (-2.1, 7.0, -1.45, 2.7), (-1.0, 7.2, -1.75, 2.4), (3.6, 7.3, -1.95, 2.8), (2.75, 6.9, -1.70, 2.6), (1.9, 7.6, -1.40, 2.5), (-3.7, 5.6, -1.0, 1.9), (-2.4, 9.6, -1.40, 2.5), (-.4, 9.4, -1.5, 2.2), (2.6, 9.7, -1.65, 2.5), (1.15, 8.7, -1.45, 2.6), (1.40, 6.7, -1.66, 2.1), (.45, 8.0, -1.62, 2.3))): wrack(b, G_, R, x, y, a, l, KD[(i * 3 + 1) % 8], w=.14 if y < 9 else .18, br=(3 if i < 6 else 2) if y < 9 else 1, lift=.12 + .04 * (i % 3), ds=.13)
    return A(n, drown(fl, k=1.05, soft=.78) + drown(b.obj(), k=1.05, soft=.85) + drown(snd, k=.95, soft=.8) + drown(wet, k=.9), ao=.10)


# ================================================================ the covers: helpers
def tops(sk): return lambda x, y, e=0: (lambda h: h[0] + h[1] * e)(sk.down(x, y))
def unders(sk):
    """the same from below: a point on the roof of the hollow"""
    def f(x, y, e=0): h = sk.cast((x, y, -1), (0, 0, 1)); return h[0] + h[1] * e if h else Vector((x, y, .0))
    return f
def beneath(b, sk, R, spots, r=(.05, .09), col='#E9DCC4'):
    """barnacles on the roof of the hollow"""
    for x, y in spots:
        h = sk.cast((x, y, -1), (0, 0, 1))
        if h: b.barnacle(h[0], h[1], R.uniform(*r), col, seg=6)
def flip(b, i0):
    """turn over what was painted since face i0: the underside is read from below"""
    b.F[i0:] = [f[::-1] for f in b.F[i0:]]
def trail(b, sk, pts, w=.035, col=('#C9D8D4', .85)): i0 = len(b.F); stroke(b, pts, w, unders(sk), col, up=.006, per=2); flip(b, i0)      # where a snail has been
def sticker(b, sk, x, y, w=.17, h=.11, a=.3, col='#F0B93A'):
    """a price sticker, nothing written on it"""
    i0 = len(b.F); q = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)); O = [(-1, -1), (1, -1), (1, .45), (.62, 1), (-1, 1)]; patch(b, [q(u * w * 1.18, v * h * 1.25) for u, v in O], unders(sk), ('#F6EBD2', .4), up=.010); patch(b, [q(u * w, v * h) for u, v in O], unders(sk), (col, .4), up=.016); stroke(b, [q(-w * .6, h * .1), q(w * .5, h * .1)], h * .16, unders(sk), ('#B4532F', .3), up=.021, per=1); flip(b, i0)


def plate(b, P, Q, cp, cq, rim=None):
    """a two-sided sheet: P is the upper face as rows of points, Q the lower one, the same size. The edge between them is closed"""
    m, n = len(P), len(P[0]); a = sum(((P[i + 1][j] - P[i][j]).cross(P[i][j + 1] - P[i][j])).z for i in range(m - 1) for j in range(n - 1)) > 0
    def side(G, C, up): F = [q for i in range(m - 1) for j in range(n - 1) for k in [(i * n + j, i * n + n + j, i * n + n + j + 1, i * n + j + 1)] for q in ((k[0], k[1], k[2]), (k[0], k[2], k[3]))]; b.add([v for r in G for v in r], F if up else [f[::-1] for f in F], [cg(c) for r in C for c in r])
    side(P, cp, a); side(Q, cq, not a); L_ = [(0, j) for j in range(n)] + [(i, n - 1) for i in range(1, m)] + [(m - 1, j) for j in range(n - 2, -1, -1)] + [(i, 0) for i in range(m - 2, 0, -1)]; k = len(L_); V = [P[i][j] for i, j in L_] + [Q[i][j] for i, j in L_]; ed = [cg(rim) if rim else (mix(cg(cp[i][j])[0], '#FFF2DC', .25), cg(cp[i][j])[1]) for i, j in L_]
    F = [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)]; b.add(V, F[:] if a else [f[::-1] for f in F], ed + [(mix(c, '#2A1E1E', .35), g) for c, g in ed])


def valve(b, p, d, n, l, R, hue=None, S=8, w=1.0):
    """a big shut mussel, close enough to touch: pointed at p, straight along one side and swollen along the other, a keel, growth rings, the pale line where its halves meet"""
    d = Vector(d).normalized(); n = (Vector(n) - d * Vector(n).dot(d)).normalized(); s_ = d.cross(n); p = Vector(p); hue = hue or R.choice(('#4A66B8', '#3C52A0', '#5A74C4', '#46509A')); f_ = R.choice((-1, 1)); rings, C = [], []
    for i, (t, a_, c_, h) in enumerate(((.02, .045, .05, .05), (.20, .135, .18, .17), (.46, .18, .30, .22), (.74, .18, .31, .195), (.94, .09, .15, .085))):
        q = p + d * l * t; rings.append([q + s_ * f_ * l * w * (c_ if math.cos(a) > 0 else a_) * math.cos(a) + n * l * h * (1.0 if abs(math.sin(a)) > .9 else 1.05) * math.sin(a) for a in [TAU * j / S for j in range(S)]]); k = mix('#10163A', hue, .10 + .75 * t); C.append([(('#C9BC9C' if i > 1 else '#8E86A0'), .5) if j in (0, S // 2) else (mix(k, '#B9CCFF', (.42 if i in (1, 3) else .16) * (j == 2) + (.18 if i in (2, 4) else 0) + (.35 if i == 0 else 0)), .74) for j in range(S)])
    if f_ > 0: rings, C = [r[::-1] for r in rings], [c[::-1] for c in C]
    b.loft(rings, C, p - d * l * .02, p + d * l * 1.02, ca=('#A79CB4', .5), cb=('#C9BC9C', .6))


def strap(b, pts, w, col, th=.30, tip=.7, up=Z, edge=.12):
    """a strap of weed seen from both sides: four corners, a ridge along the top, closed at the end"""
    pts = [Vector(p) for p in pts]; m = len(pts); w = [w] * m if isinstance(w, (int, float)) else list(w); rings, C = [], []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized(); s_ = Vector(up).cross(t).normalized(); n = t.cross(s_).normalized(); c, g = cg(col, i, m); rings.append([p - s_ * w[i], p - n * w[i] * th * .5, p + s_ * w[i], p + n * w[i] * th]); C.append([(mix(c, '#FFF0B0', edge), g), (mix(c, '#140E10', .45), g), (mix(c, '#FFF0B0', edge), g), (mix(c, '#140E10', .10), g)])
    c, g = cg(col, m - 1, m); b.loft(rings, C, None, pts[-1] + (pts[-1] - pts[-2]).normalized() * w[-1] * tip, cb=(mix(c, '#FFF0B0', .3), g))


def snug(k, *obs):
    """a hair smaller: finished pieces brought to the size a stone would have"""
    for o in obs:
        for v in o.data.vertices: v.co *= k
    return list(obs)


def ring_of(c, r, n, a0=0, sq=1.0): return [(c[0] + r * math.cos(a0 + TAU * i / n), c[1] + r * sq * math.sin(a0 + TAU * i / n)) for i in range(n)]
def splotch(R, x, y, r, n=9, w=.28): return [(x + r * R.uniform(1 - w, 1 + w) * math.cos(TAU * i / n), y + r * R.uniform(1 - w, 1 + w) * math.sin(TAU * i / n)) for i in range(n)]
def chip(b, at, R, x, y, r, iron='#33282C', rust='#B9582C'): patch(b, splotch(R, x, y, r * 1.35), at, (rust, .25), up=.007); patch(b, splotch(R, x, y, r), at, (iron, .35), up=.013)      # enamel knocked off, iron and rust below


def whole(o):
    """only the biggest piece of a skin: hollowing leaves crumbs. The colours are kept in step"""
    m = o.data; near = {}; [near.setdefault(a, []).append(b) or near.setdefault(b, []).append(a) for a, b in (tuple(e.vertices) for e in m.edges)]; seen, best = set(), set()
    for v in near:
        if v in seen: continue
        q, me = [v], {v}
        while q: [(me.add(w), q.append(w)) for w in near[q.pop()] if w not in me]
        seen |= me; best = me if len(me) > len(best) else best
    if len(best) == len(m.vertices): return o
    keep = sorted(best); ix = {v: i for i, v in enumerate(keep)}; N = {}; [N.setdefault(m.loops[l].vertex_index, m.corner_normals[l].vector.copy()) for p in m.polygons for l in p.loop_indices]; F = [tuple(ix[v] for v in p.vertices) for p in m.polygons if p.vertices[0] in ix]; V = [m.vertices[v].co.copy() for v in keep]; P = [PAINT[o.name][v] for v in keep]
    me = bpy.data.meshes.new(o.name + 'w'); me.from_pydata(V, [], F); me.update(); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(m.materials[0]); me.normals_split_custom_set_from_vertices([N[v] for v in keep]); o.data = me; PAINT[o.name] = P; return o
def ribbon(b, sk, P, w, col, e=.012):
    """a stripe on a solid thing: P is [(point, normal)], w the half width, one number or a function of 0 to 1; both edges are pressed onto the surface"""
    V, C = [], []; m = len(P)
    def on(q): h = sk.near(q); return h[0] + h[1] * e
    for i, (p, n) in enumerate(P): t = (P[min(i + 1, m - 1)][0] - P[max(i - 1, 0)][0]).normalized(); s_ = n.cross(t).normalized() * (w(i / (m - 1)) if callable(w) else w); V += [on(p - s_), p + n * e * 1.5, on(p + s_)]; C += [cg(col, i, m)] * 3
    b.add(V, [f for i in range(m - 1) for j in (0, 1) for f in ((3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j), (3 * i + j, 3 * i + 4 + j, 3 * i + 1 + j))], C)
# ================================================================ zone 2: on the ribbed sand
@scene('coverScallop')
def cover_scallop(n):
    """one half of a scallop far too big for this coast"""
    R = random.Random(101); b = Bag(n); N = 12; m = N * 3 + 1; H_ = Vector((0, .70, 0)); KZ = ((.05, .20), (.15, .32), (.29, .43), (.45, .49), (.62, .46), (.78, .36), (.91, .21), (1.0, .075)); tm = 1.30
    def pt(k, j, under):
        u = -1 + 2 * j / (m - 1); a = -math.pi / 2 + u * tm; d = pol(1, a); c = Vector((0, -.03, 0)); q = H_ - c; e = Vector((d.x / .93, d.y / .80, 0)); f = Vector((q.x / .93, q.y / .80, 0)); A_, B_, C_ = e.dot(e), 2 * e.dot(f), f.dot(f) - 1; D = (-B_ + math.sqrt(max(0, B_ * B_ - 4 * A_ * C_))) / (2 * A_); r_ = (1 if j % 3 else -1) * min(1, k * 1.7) * (1 - abs(u) ** 6)
        return a, d, D, u
    P, Q, cp, cq = [], [], [], []
    for i, (k, z) in enumerate(KZ):
        rp, rq, c1, c2 = [], [], [], []
        for j in range(m):
            a, d, D, u = pt(1.0, j, 0); hi = 1 if j % 3 else 0; gr = min(1, k * 1.8); e = 1 - abs(u) ** 5 * .80; bd = (.10, .30, .85, .45, .95, .35, .80, .25)[i]; p = H_ + d * D * k * (1 + (.020 if hi else -.022) * gr); zt = z * e + (.026 if hi else -.034) * gr * (1 - .7 * abs(u) ** 4); zt = max(.055, zt); rp.append(p + Z * zt); rq.append(H_ + d * D * k * (.985 if k == 1 else 1) * (1 + (.012 if hi else -.012) * gr) + Z * (max(.0, zt - .075) if k < 1 else 0))
            c = mix('#FFF1DC', '#EE4C74', bd * (.80 if hi else 1.0)); c = mix(c, '#C03060', .10 if hi else .60); c1.append((mix(c, '#FFF8EA', .30 if hi and k > .4 else 0), .42)); q_ = nz(rp[-1], 1.6, 3); c2.append((mix(mix('#7E2F52', '#C9708A', k * .9 + .3 * q_), '#F4D8CC', .55 * sm(.86, 1, k)), .78))
        P.append(rp); Q.append(rq); cp.append(c1); cq.append(c2)
    plate(b, P, Q, cp, cq); b.tube([(-.46, .675, .065), (-.22, .70, .12), (0, .71, .13), (.22, .70, .12), (.46, .675, .065)], [.06, .10, .13, .10, .06], grad(['#F6D8C4', '#C9486A', '#F6D8C4'], .4), seg=7, per=2, up=Z)
    o = b.obj(); sk = Skin(o); c = Bag(n + 'b'); i0 = len(c.F); patch(c, ring_of((.10, -.02), .20, 11, sq=.75), unders(sk), ('#F2C9C2', .85), mid=('#FFE9DC', .85), up=.008); flip(c, i0); beneath(c, sk, R, ((-.42, -.28), (-.30, -.36), (-.46, -.40), (.46, -.34)), (.055, .085))
    for x, y in ((.42, -.12), (.52, -.02), (.40, .03), (.55, -.17)): p, q = sk.down(x, y); c.barnacle(p, q, R.uniform(.055, .085), seg=7)
    return A(n, [o, c.obj()], ao=.035)


@scene('coverOyster')
def cover_oyster(n):
    """an oyster as craggy as a cliff outside, and as bright as the inside of a cloud"""
    R = random.Random(102); b = Bag(n); S = 30; out_ = lambda a: 1 + .10 * math.sin(2 * a + 1.0) + .065 * math.sin(3 * a + 2.2) + .035 * math.sin(5 * a)
    T_ = ((.12, .56, 0, 0), (.27, .58, 0, 1), (.29, .47, 1, 0), (.46, .455, 1, 0), (.51, .50, 1, 1), (.52, .36, 2, 0), (.70, .33, 2, 0), (.77, .385, 2, 1), (.78, .22, 3, 0), (.95, .15, 3, 0), (1.03, .185, 3, 1), (1.02, .03, 3, 0))
    def top_(r, a): k, z, l, e = r; w = 1 + (.16 - .02 * l) * nz((1.5 * math.cos(a), 1.5 * math.sin(a), l * 3.1), 1.0, 5) + (.07 * nz((4 * math.cos(a), 4 * math.sin(a), l), 1.0, 9)); q = k * w * out_(a); return Vector((.91 * q * math.cos(a) - .20 * (1 - k), .745 * q * math.sin(a) + .10 * (1 - k), max(.02 if l < 3 or e else 0, z + .055 * nz((3 * math.cos(a), 3 * math.sin(a), k * 5), 1.0, 2) + (.05 * nz((5 * math.cos(a), 5 * math.sin(a), l), 1, 7) if e else 0))))
    def tc(r, a, p): k, z, l, e = r; c = mix(('#74609A', '#54447C', '#7A66A0', '#5A4A84')[l], '#4E6058', .55 * sm(.0, .3, nz(p, 2.0, 4))); c = mix(c, '#2A2038', .70 if not e and k in (.29, .52, .78) else 0); return mix(c, '#F3EADC', .60 if e else .04 + .22 * sm(.05, .4, nz(p, 5, 3))), .22
    U_ = ((.95, .03), (.80, .15), (.56, .27), (.28, .34)); bot = lambda r, a: Vector((.91 * r[0] * out_(a) * math.cos(a), .745 * r[0] * out_(a) * math.sin(a), r[1]))
    def bc(r, a, p): t = nz(p, 1.5, 6); c = mix(mix('#D9DDE8', '#F0C2D6', sm(-.3, .3, t)), '#B4DCDC', .6 * sm(.05, .4, nz(p, 2.1, 9))); return (mix(c, '#3E3048', (.75, .22, .06, .10)[[q[0] for q in U_].index(r[0])]), .86)
    turnd(b, T_ + tuple((k, z, 9, 9) for k, z in U_), S, lambda r, a: bot(r, a) if r[2] == 9 else top_(r, a), lambda r, a, p: bc(r, a, p) if r[2] == 9 else tc(r, a, p), Vector((-.19, .10, .57)), Vector((0, 0, .355)), ca=('#EDE3DA', .2), cz=('#F3E4EE', .86)); o = b.obj(); sk = Skin(o); c = Bag(n + 'b')
    i0 = len(c.F); patch(c, ring_of((.22, .02), .17, 10, sq=.8), unders(sk), ('#6E4A86', .85), mid=('#8E6AA6', .85), up=.010); flip(c, i0); bead(c, unders(sk)(-.22, -.18, .02), -Z, .085, ('#F6EEF0', .9), top=('#FFFFFF', .95), h=1.1, seg=8, sink=.3)
    for x, y in ((-.50, -.10), (-.40, -.22), (-.56, -.24), (.30, .28)): p, q = sk.down(x, y); c.barnacle(p, q, R.uniform(.06, .10), seg=7)
    for x, y, q_ in ((.40, -.04, .17), (.56, .10, .11)): p, m_ = sk.down(x, y); sponge(c, sk, p, (m_ + Z).normalized(), q_, '#E9A03A', R, holes=2, h=.06)
    return A(n, snug(.91, o, c.obj()), ao=.035)


@scene('coverPlank')
def cover_plank(n):
    """two lapped boards out of the side of somebody's boat, still teal where the sun did not find them"""
    R = random.Random(103); b = Bag(n); xs_ = [-.92 + 1.84 * i / 13 for i in range(14)]; ys_ = [-.63, -.60, -.44, -.26, -.10, -.02, .02, .20, .38, .57, .61]; brk = [R.uniform(-.17, .03) for _ in ys_]; saw_ = lambda j: -.02 * ys_[j]
    zt = lambda x, y: .345 - .165 * (x / .92) ** 2 + (.065 if y > .0 else 0) - .05 * (y / .62) ** 2 + .012 * nz((x * 1.2, y * 5, 0), 1.0, 3)
    def X_(i, j): t = i / 13; return -.93 + saw_(j) + (1.86 + brk[j] - saw_(j)) * t
    w_ = lambda x, y, k=0: mix(mix('#A08468', '#D4BC98', .5 + 1.1 * nz((x * .7, y * 7, 0), 1.0, 5)), '#5E4636', .5 * sm(.12, .35, nz((x * .5, y * 9, 0), 1.0, 9)) + k); ro = lambda j: (.02 if j in (0, 10) else 0)
    P = [[Vector((X_(i, j), y, zt(X_(i, j), y) - ro(j))) for i in range(14)] for j, y in enumerate(ys_)]; Q = [[Vector((v.x, v.y, max(0, zt(v.x, .0) - .155 - .04 * (abs(v.y) > .5)))) for v in r] for r in P]; b0 = b
    plate(b, P, Q, [[(w_(v.x, v.y, .45 * (j == 5)), .12) for v in r] for j, r in enumerate(P)], [[(mix(mix('#4A3428', '#2C1E1A', .5 + nz((v.x, v.y * 5, 0), 1, 2)), '#3E5A3C', .5 * sm(.05, .3, nz(v, 1.8, 4))), .62) for v in r] for r in Q], rim=('#C7AC84', .12)); o = b.obj(); sk = Skin(o); up = tops(sk)
    ed = lambda x, y: min(1, (x + .92) * 5, (.80 - x) * 4, (.63 - abs(y)) * 7) - .28 + .55 * nz((x, y, 0), 2.3, 21)
    mask = lambda x, y: min(ed(x, y), .20 + 1.05 * nz((x * .8, y * 1.9, 0), 1.35, 17) + .75 * nz((x * .8, y * 2.2, 0), 2.7, 8)) - .5 * math.exp(-(y / .035) ** 2)
    pc = lambda x, y, m: (mix('#F4ECD2', mix('#1E8C8A', '#4FBDB2', .5 + .9 * nz((x, y * 3, 0), 1.2, 2)), sm(.0, .10, m)), .38)
    pt_ = film(n + 'p', [-.92 + .0705 * i for i in range(26)], [-.63 + .0573 * i for i in range(23)], mask, lambda x, y: up(x, y, .016), pc, lambda x, y: (sk.down(x, y)[1] + Vector((0, .25 * nz((x, y, 0), 4, 1), 0))).normalized()); c = Bag(n + 'b')
    for x, y in ((-.58, .13), (.46, .15)): patch(c, splotch(R, x, y - .015, .105, 10, .16), up, ('#A9502A', .2), up=.026); patch(c, ring_of((x, y), .058, 9), up, ('#1C1416', .2), up=.032); stroke(c, [(x, y - .06), (x + .02, y - .10)], [.03, .012], up, ('#A9502A', .2), up=.028, per=1); q = unders(sk)(x, y - .16); c.tube([q + Z * .03, q - Z * .05, q - Z * .10 + X * .04], [.030, .026, .014], ('#B4582C', .4), seg=5, per=1)
    plank(c, (.06, -.55, .10), (.10, .53, .12), .19, .11, '#5A4032', segs=1); beneath(c, sk, R, ((-.45, -.35), (-.35, -.42), (-.50, -.46), (.55, .22), (.62, .12)), (.05, .08)); trail(c, sk, [(-.62, .1), (-.40, .22), (-.18, .10), (-.12, -.12)], .03)
    for x, y in ((.62, -.40), (.52, -.48), (.70, -.46)): p, q = sk.down(x, y); c.barnacle(p, q, R.uniform(.05, .08), seg=6)
    return A(n, [o, pt_, c.obj()], ao=.035)


@scene('coverWhelk')
def cover_whelk(n):
    """a whelk that has rolled about for a hundred years, worn through on top so that you see the stair inside"""
    R = random.Random(104); k = Clay(n, 4, warp=.012, wf=1.4, k=.045); Tn, G0, z0, S0, S1 = 3.55, .13, .13, -.93, 1.22; PH = -.55; g = lambda t: G0 ** (1 - t); sx = lambda q: S0 + S1 * q
    def way(t): q = g(t); a = TAU * (Tn * t) + PH; return Vector((sx(q) + .02, .355 * q * math.cos(a), z0 + .355 * q * math.sin(a))), .405 * q
    W_ = [way(i / 70) for i in range(71)]; k.log([w[0] for w in W_], [w[1] for w in W_], '#EFE0C6'); k.log([(.30, .02, z0 - .02), (.66, -.06, z0 - .02), (.93, -.10, .06)], [.34, .22, .13], '#EFE0C6', k=.12)
    k.ball((.20, .02, -.10), (.62, .52, .48), None, 0, k=.05, sub=True); k.log([(.35, .0, -.04), (.70, -.05, -.06), (1.0, -.10, -.03)], [.25, .13, .06], None, k=.03, sub=True); k.log([(-.62, 0, -.06), (-.2, 0, -.06)], [.11, .27], None, k=.03, sub=True); k.slab((0, 0, -1.02), (6, 6, 2.0), None, rnd=.01, k=.02, sub=True)
    WX = (.19, -.14, .80); WR_ = (.40, .27, .33); k.ball(WX, WR_, None, .10, k=.02, sub=True)
    def shell(P, N, C, G, K_):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]; win = 1 - ns(1.05, 1.16, np.sqrt(((x - WX[0]) / WR_[0]) ** 2 + ((y - WX[1]) / WR_[1]) ** 2 + ((z - WX[2]) / WR_[2]) ** 2)); C = cmix(C, '#C98A6E', ns(-.1, .5, pn(P, 1.7, 3)) * .4); C = cmix(C, '#FFFBEF', ns(.10, .5, K_) * .5 + ns(.45, .85, z) * .35); C = cmix(C, '#6A4A58', (1 - ns(.03, .20, z + .06 * pn(P, 2, 6))) * .5)
        C = cmix(C, '#4A1E34', win); inn = ns(1.14, 1.04, np.sqrt(((x - .20) / .62) ** 2 + ((y - .02) / .52) ** 2 + ((z + .10) / .48) ** 2)) * ns(.0, -.2, N[:, 2]); inn = np.maximum(inn, ns(-.3, -.7, N[:, 2]) * (z > .03) * (z < .45)); C = cmix(cmix(C, '#E2683A', inn), '#6A2434', inn * ns(.10, .40, z) * .8); return C, .28 + .5 * np.maximum(inn, win * .6)
    o = whole(k.skin(1000, .030, shell, lump=.010, lf=3, soft=.05)); sk = Skin(o); c = Bag(n + 'b')
    TW = [Vector((-.17 + .74 * t, -.12 - .03 * t, .58 + .03 * math.sin(3 * t))) for t in [i / 9 for i in range(10)]]; T3, C3 = [], []       # the stair: a twisted pillar down the middle
    for i, q in enumerate(TW): ph = i * 1.05; w = .125 - .05 * i / 9; T3.append([q + (Y * math.cos(a) + Z * math.sin(a)) * w * (1 + .30 * math.cos(2 * (a - ph))) for a in [TAU * j / 8 for j in range(8)]]); C3.append([(mix('#D8937A', '#FFF6E6', .5 + .5 * math.cos(2 * (TAU * j / 8 - ph))), .5) for j in range(8)])
    c.loft(T3, C3, TW[0], TW[-1])
    for dl, w, col in ((.5, .030, '#6A3A40'), (-.20, .062, '#A8553C'), (.17, .040, '#C07A54')):
        for i in range(4):       # the painted stripes, whorl by whorl, over the top
            P = []; m = 5 + 3 * i
            for j in range(m + 1): tau = i + (0 - PH / TAU) + .5 * j / m + dl * 1.0; q = G0 ** (1 - tau / Tn); a = TAU * (tau - dl) + PH; f = Vector((0, math.cos(a), math.sin(a))); h = sk.cast(Vector((sx(q), 0, z0)) + f * 1.6, -f, 3) if sx(q) < .62 else None; P.append(h if h and math.hypot((h[0].x - WX[0]) / (WR_[0] + .05), (h[0].y - WX[1]) / (WR_[1] + .06)) > 1 else None)
            run = []
            for q in P + [None]:
                if q: run.append(q); continue
                if len(run) > 2: ribbon(c, sk, run, lambda t, g_=G0 ** (1 - (i + .5) / Tn): w * (.35 + .75 * g_) * min(1, .15 + 5 * t, .15 + 5 * (1 - t)), (col, .3))
                run = []
    for x, y in ((-.16, .22), (-.05, .30), (-.24, .14), (.50, -.02), (.58, .06)): p, q = sk.down(x, y); p.z > .2 and c.barnacle(p, q, R.uniform(.055, .09), '#FFFFFF', seg=6)
    beneath(c, sk, R, ((.10, .22), (.24, .16), (.02, .10)), (.05, .08))
    return A(n, [o, c.obj()], ao=.035)


@scene('coverSaucer')
def cover_saucer(n):
    """a sand dollar the size of a saucer for a giant: five petals, five slots"""
    R = random.Random(105); b = Bag(n); S = 40; lb = lambda a: 1 + .020 * math.cos(5 * (a - math.pi / 2)) + .012 * math.sin(3 * a + 1); T_ = ((.22, .475, 0), (.46, .435, 0), (.68, .355, 0), (.85, .25, 0), (.96, .145, 0), (1.0, .075, 0), (.985, .012, 1), (.93, .0, 1), (.80, .055, 1), (.56, .15, 1), (.27, .20, 1))
    pt = lambda r, a: Vector((.91 * r[0] * lb(a) * math.cos(a), .79 * r[0] * lb(a) * math.sin(a), r[1] + (.016 * math.cos(5 * (a - math.pi / 2)) * math.sin(math.pi * r[0]) if not r[2] else 0)))
    def cl(r, a, p):
        if r[2]: return mix(mix('#5E4668', '#8A6A92', .5 + nz(p, 2, 3)), '#C9B2CC', .6 * (r[0] > .9)), .62
        c = mix('#F7EEF2', '#D2BCDC', sm(.45, 1.0, r[0]) + .35 * nz(p, 2.2, 4)); return mix(c, '#A98AB8', .8 * sm(.93, 1.0, r[0])), .30
    turnd(b, T_, S, pt, cl, Vector((0, 0, .485)), Vector((0, 0, .21)), ca=('#FFF8F4', .3), cz=('#3A2844', .6)); o = b.obj(); sk = Skin(o); up, un = tops(sk), unders(sk); c = Bag(n + 'b')
    for i in range(5):
        a = math.pi / 2 + TAU * i / 5; e = lambda t, o_=0: (pol(t, a).x * .91 - math.sin(a) * o_, pol(t, a).y * .79 + math.cos(a) * o_)
        stroke(c, [e(t) for t in (.09, .22, .38, .54, .66)], [.018, .092, .135, .105, .022], up, ('#8E62A6', .35), up=.008, per=2); stroke(c, [e(t) for t in (.15, .26, .38, .50, .58)], [.008, .050, .078, .058, .010], up, ('#EFDFF2', .35), up=.015, per=2)
        a2 = a + TAU / 10; q = lambda t: (pol(t, a2).x * .91, pol(t, a2).y * .79); stroke(c, [q(.70), q(.77), q(.84)], [.020, .040, .022], up, ('#4E3458', .3), up=.009, per=2)
        i0 = len(c.F); stroke(c, [q(.16), q(.45), q(.62)], [.020, .026, .020], un, ('#38243E', .6), up=.007, per=2); stroke(c, [q(.60), (pol(.80, a2 + .20).x * .91, pol(.80, a2 + .20).y * .79)], [.018, .008], un, ('#38243E', .6), up=.007, per=1); stroke(c, [q(.60), (pol(.80, a2 - .20).x * .91, pol(.80, a2 - .20).y * .79)], [.018, .008], un, ('#38243E', .6), up=.007, per=1); flip(c, i0)
    patch(c, ring_of((0, 0), .060, 5, .3), up, ('#E9B23E', .4), up=.012); beneath(c, sk, R, ((-.45, -.2), (-.36, -.30), (.52, .12)), (.05, .08))
    for x, y in ((.62, -.22), (.68, -.10), (.55, -.34)): p, q = sk.down(x, y); c.barnacle(p, q, R.uniform(.05, .08), '#FFFFFF', seg=6)
    return A(n, [o, c.obj()], ao=.035)


# ================================================================ zone 4: among the mussels
def raft(n, R, balls, cols=('#E8D6AE', '#D9BE8E', '#F0E2C2'), hollow=((0, .0, -.13), (.60, .44, .26)), tris=370, warp=.03):
    """the flat piece of rock the mussels have grown together on: pale, crusted, hollow below"""
    k = Clay(n + 'r', 3, warp=warp, wf=1.3, k=.09)
    for i, (x, y, rx, ry, h) in enumerate(balls): k.ball((x, y, h * .35), (rx, ry, h * .75), cols[i % 3], .2 * i)
    k.ball(*hollow, None, 0, k=.06, sub=True); k.slab((0, 0, -1.0), (6, 6, 2.0), None, rnd=.01, k=.02, sub=True)
    def wash(P, N, C, G, K_): t = ns(.05, -.25, N[:, 2]) * ns(-.02, .03, P[:, 2]); C = cmix(C, '#E88A3E', ns(.10, .34, pn(P, 1.5, 7)) * .85); C = cmix(C, '#FFF6E2', ns(.08, .4, K_) * .5); C = cmix(C, '#5A4A44', ns(-.05, -.4, K_) * .6); C = cmix(C, '#33404A', t * .82); return cmix(C, '#7A93A0', t * ns(.1, .4, pn(P, 2.3, 4)) * .6), .18 + .5 * t
    return k.skin(tris, .036, wash, lump=.022, lf=2.6)
def thread(n, i, p, q, R):
    """byssus: three spun gold strings side by side, pulled tight from the shell and glued to the floor. They hang from their upper ends"""
    b = Bag(f'{n}t{i}'); p, q = Vector(p), Vector(q); d = q - p; a = math.atan2(d.y, d.x); L_ = math.hypot(d.x, d.y); s_ = pol(1, a + math.pi / 2)
    for j, (o_, da, k) in enumerate(((-.085, -.24, .84), (.01, .05, 1.08), (.095, .22, .92))):
        u = p + s_ * o_ + Z * R.uniform(-.01, .02); v = u + pol(L_ * k, a + da); v.z = .010; m = u.lerp(v, .45) + Z * .035; f = lambda t: (mix('#B8701A', '#FFD96E', min(1, .35 + 1.0 * abs(math.sin(t * 5 + j)))), .66); b.tube([u - pol(.05, a), m, v], [.040, .031, .024], f, seg=5 if j == 1 else 4, per=1, caps=(0, 1)); b.dome(v - Z * .006, Z, .048, .020, ('#E8A02E', .6), seg=6, sink=.0)
    return (Vector(p) * U, [b.obj()])
def clump(n, R, ob, th, k=.95): return Asset(n, {'body': (None, snug(k, *ob)), **{f't{i + 1}': (lambda t: (t[0] * k, snug(k, *t[1])))(thread(n, i, p, q, R)) for i, (p, q) in enumerate(th)}}, tris=10 ** 7, ao=.035)


@scene('coverClumpA')
def cover_clump_a(n):
    """seven mussels standing up like a crown"""
    R = random.Random(111); o = raft(n, R, ((0, .05, .80, .56, .24), (.32, -.12, .52, .42, .20), (-.40, -.08, .46, .42, .22), (.0, .30, .55, .35, .22))); sk = Skin(o); b = Bag(n + 'b')
    for i, (x, y, dx, dy, dz, l) in enumerate(((-.38, .24, -.46, .70, .70, .70), (-.06, .28, .06, .85, .72, .80), (.30, .24, .58, .62, .66, .74), (-.42, .02, -.85, .05, .55, .70), (-.16, .08, -.24, .25, .90, .74), (.18, .06, .36, .20, .85, .68), (.42, -.02, .90, -.10, .50, .68), (-.22, -.18, -.48, -.78, .50, .70), (.18, -.16, .24, -.90, .48, .66))): p, q = sk.down(x, y); valve(b, p - Z * .06, (dx, dy, dz), (-dx * .6 + R.uniform(-.5, .5), -.8, .7), l, R, w=R.uniform(.95, 1.12))
    for x, y in ((.40, -.34), (.50, -.28), (.46, -.42), (-.58, -.24), (-.02, -.48)): p, q = sk.down(x, y); b.barnacle(p, q, R.uniform(.06, .095), '#FFFFFF', seg=6)
    beneath(b, sk, R, ((-.30, -.12), (-.20, -.22), (-.36, -.24), (.32, .12)), (.05, .085)); trail(b, sk, [(.36, -.16), (.20, .0), (.02, -.02), (-.10, .14)])
    return clump(n, R, [o, b.obj()], (((-.40, -.42, .20), (-.62, -.84, 0)), ((.03, -.50, .19), (.04, -.98, 0)), ((.42, -.42, .20), (.64, -.84, 0))))


@scene('coverClumpB')
def cover_clump_b(n):
    """a long low raft, two rows, and a crab's claw that did not get away"""
    R = random.Random(112); o = raft(n, R, ((-.36, .0, .58, .46, .22), (.40, .04, .56, .48, .24), (.0, -.10, .50, .42, .20)), hollow=((0, .0, -.13), (.66, .36, .26))); sk = Skin(o); b = Bag(n + 'b')
    for i, (x, y, dx, dy, dz, l) in enumerate(((-.30, .06, -.98, .12, .36, .64), (-.30, .14, -.62, .70, .56, .72), (-.10, .14, .12, .92, .60, .70), (.34, .14, .42, .85, .52, .74), (-.32, -.04, -.80, -.66, .36, .64), (-.16, -.04, -.10, -1.0, .46, .72), (.48, .02, .98, -.10, .36, .66))): p, q = sk.down(x, y); valve(b, p + Z * .03, (dx, dy, dz), (R.uniform(-.25, .25), -.25, 1), l, R, w=1.05)
    # the claw: a wrist, a fat palm, two fingers a little open
    c0 = sk.down(.17, -.10)[0] + Z * .02; ax = Vector((.32, -.28, .90)).normalized(); s_ = Vector((.92, .10, -.30)).normalized(); red = lambda t: (mix('#8E2A1C', '#F0683A', .25 + .9 * t), .5); b.tube([c0 - ax * .08, c0 + ax * .12], [.085, .10], ('#A83C24', .5), seg=7, per=1); b.tube([c0 + ax * .10, c0 + ax * .22, c0 + ax * .36, c0 + ax * .44], [.09, .185, .175, .12], red, seg=9, per=2, flat=.72, up=Vector((0, -1, .2)))
    for k_, ln, w in ((1, .36, .092), (-1, .30, .072)): q0 = c0 + ax * .42 + s_ * .085 * k_; b.tube([q0, q0 + ax * ln * .5 + s_ * .085 * k_, q0 + ax * ln * .88 + s_ * .045 * k_, q0 + ax * ln * 1.05 - s_ * .01 * k_], [w, w * .92, w * .58, w * .24], lambda t: (mix('#F0683A', '#2E2430', sm(.45, .8, t)), .55), seg=7, per=1)
    for u, v in ((.18, -.02), (.28, .07), (.33, -.08)): p = c0 + ax * u + s_ * v + Vector((0, -.13, .02)); b.barnacle(p, (0, -1, .35), R.uniform(.045, .065), '#FFF8E8', seg=6)
    for x, y in ((-.80, -.06), (-.74, -.16), (.18, -.44), (.08, -.46), (.80, .16)): p, q = sk.down(x, y); b.barnacle(p, q, R.uniform(.06, .09), '#FFFFFF', seg=6)
    beneath(b, sk, R, ((.34, -.10), (.44, .0), (.40, -.18), (-.40, .08)), (.05, .085)); trail(b, sk, [(-.44, -.14), (-.26, -.02), (-.06, -.10), (.12, .06)])
    return clump(n, R, [o, b.obj()], (((-.58, -.32, .16), (-.78, -.76, 0)), ((-.10, -.46, .16), (-.14, -.92, 0)), ((.48, -.36, .17), (.68, -.80, 0))), .92)


@scene('coverClumpC')
def cover_clump_c(n):
    """a heap with one giant in it and a sprig of red weed on its shoulder"""
    R = random.Random(113); o = raft(n, R, ((.05, .02, .74, .58, .26), (-.42, .10, .42, .40, .20), (.42, -.18, .44, .38, .18))); sk = Skin(o); b = Bag(n + 'b')
    for i, (x, y, dx, dy, dz, l, w) in enumerate(((-.06, .14, -.20, .70, .85, .90, 1.1), (.18, .18, .72, .60, .62, .74, 1), (.20, .02, .95, -.18, .42, .74, 1), (.12, -.10, .40, -.92, .42, .70, 1), (-.18, -.06, -.62, -.75, .42, .74, 1), (-.20, .12, -.98, .18, .40, .70, 1))): p, q = sk.down(x, y); valve(b, p - Z * .03, (dx, dy, dz), (-dx * .4, -.5, 1.0), l, R, w=w)
    p0 = sk.down(-.04, -.02)[0] + Z * .30
    for i, (a, l, h) in enumerate(((-2.35, .46, .26), (-1.75, .56, .30), (-1.15, .52, .28), (-.50, .44, .26))):
        c = (('#5E1226', '#C4283E', '#F2707A'), ('#6E1A2A', '#D8403E', '#FF9A84'))[i % 2]; q = p0 + pol(l * .55, a, h * .55); strap(b, [p0 - Z * .08, p0 + pol(l * .25, a, h * .55), q], [.03, .045, .05], grad([c[0], c[1]], .6))
        for s_ in (-1, 1): e = a + s_ * .45; v = q + pol(l * .28, e, -.04); strap(b, [q, v], [.042, .045], grad([c[1], c[1]], .6), tip=.3); [strap(b, [v, v + pol(l * .22, e + k_ * .42, -.08)], [.036, .042], grad([c[1], c[2]], .6), tip=.9) for k_ in (-1, 1)]
    for x, y in ((.60, .22), (.68, .12), (.56, .10), (-.18, -.50), (-.08, -.46), (.42, -.44)): p, q = sk.down(x, y); b.barnacle(p, q, R.uniform(.06, .095), '#FFFFFF', seg=6)
    beneath(b, sk, R, ((-.24, -.20), (-.34, -.10), (.20, .14), (.30, .06)), (.05, .085)); trail(b, sk, [(.34, -.20), (.14, -.10), (.0, .06), (-.24, .12)])
    return clump(n, R, [o, b.obj()], (((-.44, -.38, .19), (-.68, -.80, 0)), ((.02, -.50, .19), (-.06, -.96, 0)), ((.46, -.44, .18), (.66, -.86, 0))))


@scene('coverRope')
def cover_rope(n):
    """a coil of tarred rope left by a boat that left, set hard, with a garden on it"""
    R = random.Random(114); b = Bag(n); r = .155; P = [(-.86, -.56, .13), (-.60, -.66, .14)]; m = 32
    for i in range(m + 1): t = i / m; a = -1.95 + TAU * 2.62 * t; q = .66 * (1 - t) ** .62 + .085; P.append((q * 1.06 * math.cos(a) + .02 * math.sin(i * 1.3), q * .86 * math.sin(a) + .02 * math.cos(i * 1.7), .145 + .37 * sm(.10, .98, t) + .02 * math.sin(i * .9)))
    P = [Vector(p) for p in P]; T = (P[1] - P[0]).normalized(); A_ = (Z - T * T.z).normalized(); rings, C, s_, Pp = [], [], 0, []
    for i in range(len(P) - 1): Pp += [Vector(K._cr(*[P[max(0, min(len(P) - 1, i + j))] for j in (-1, 0, 1, 2)], u)) for u in ((0, .5) if (P[i] - P[i + 1]).length > .24 else (0,))]
    Pp.append(P[-1]); S = 9
    for i, p in enumerate(Pp):
        T2 = (Pp[min(i + 1, len(Pp) - 1)] - Pp[max(i - 1, 0)]).normalized(); A_ = (T.rotation_difference(T2) @ A_).normalized(); T = T2; B_ = T.cross(A_); s_ += (p - Pp[i - 1]).length if i else 0; ph = s_ * 5.2
        rings.append([p + (A_ * math.cos(a) + B_ * math.sin(a)) * r * (1 + .17 * math.cos(3 * (a - ph))) for a in [TAU * j / S for j in range(S)]]); C.append([(mix(mix('#1E1518', '#8A5A3C', .5 + .5 * math.cos(3 * (TAU * j / S - ph))), '#D8A878', .55 * sm(.2, .9, math.cos(TAU * j / S)) * (.5 + .5 * math.cos(3 * (TAU * j / S - ph)))), .42) for j in range(S)])
    b.loft(rings, C, Pp[0], Pp[-1])
    for i in range(3): d = pol(1, math.pi + .30 + (i - 1) * .5, -.12 + .12 * i); b.tube([Pp[0] + X * .06, Pp[0] + d * .14, Pp[0] + d * .28 - Z * .05], [.075, .062, .022], ('#A87A50', .2), seg=5, per=1)
    o = b.obj(); sk = Skin(o); c = Bag(n + 'b'); up = tops(sk)
    for x, y, q, h, cc in ((-.44, .40, .19, .13, '#F08A2E'), (.60, -.18, .18, .12, '#E8648A'), (-.62, .22, .12, .08, '#F2B43A'), (.46, .34, .13, .09, '#F08A2E')):
        p, m_ = sk.down(x, y); m_ = (m_ + Z).normalized(); c.dome(p, m_, q, h, (cc, .4), seg=9, top=(mix(cc, '#FFF0D0', .35), .4), sink=.06); u_, v_, _ = frame(m_); [c.barnacle(p + u_ * q * a_ + v_ * q * b_ + m_ * h * .72, m_, q * .26, mix(cc, '#FFF0D0', .3), seg=6, dark=mix(cc, '#2A1210', .7)) for a_, b_ in ((.25, .3), (-.35, -.1))]
    for x, y, a, l in ((.10, -.60, -1.2, .40), (.30, -.52, -.6, .38), (-.66, -.10, 2.9, .40)): p, q = sk.down(x, y); valve(c, p, pol(1, a, .5), (0, -.4, 1), l, R, S=7)
    c.dome((.0, .02, .42), Z, .20, .16, ('#F08A2E', .4), seg=10, top=('#FFC070', .4), sink=.08, sq=(1.1, .9)); [c.barnacle((x_, y_, .53), Z, .07, '#FFC070', seg=6, dark='#7A2E12') for x_, y_ in ((-.06, .0), (.08, .05))]
    for x, y in ((.36, .02), (.42, .12), (-.30, .10), (.74, .10)): p, q = sk.down(x, y); c.barnacle(p, q, R.uniform(.06, .09), '#FFFFFF', seg=6)
    beneath(c, sk, R, ((-.62, .15), (-.60, .28), (.52, -.40)), (.06, .09))
    return A(n, snug(.93, o, c.obj()), ao=.04)


# ================================================================ zone 5: mats that peel
MATS = {  # colours root, middle, tip; bladders; half width from far edge to near edge; straps: how many, half width, length, forked, bladders in a segment
    'matA': dict(c=('#18240E', '#4A6A22', '#A2C452'), pod=('#C2B83A', '#FFFFC4'), w=(.56, .72, .79, .76, .67, .52), n=5, sw=.085, l=1.60, pods=2, fork=True),
    'matB': dict(c=('#4A2408', '#F0A818', '#FFEE90'), pod=('#E8701E', '#FFE0A0'), w=(.46, .60, .72, .78, .78, .68), n=5, sw=.105, l=1.45, pods=2, fork=True),
    'matC': dict(c=('#2E0616', '#8E1434', '#D83A58'), pod=('#F08A8A', '#FFD8D0'), w=(.66, .76, .72, .78, .70, .56), n=4, sw=.165, l=1.70, pods=1, fork=False)}
@scene(*MATS)
def mat(n):
    """a carpet of weed in five strips, each hinged on the floor at the far edge of the one before. Turn each a little and the whole of it rolls up"""
    d = MATS[n]; R = random.Random(n + '5'); c0, c1, c2 = d['c']; N = 5; Y0, D = .73, .290; parts, par = {}, {}
    hw = lambda y: (lambda t: d['w'][int(t)] + (d['w'][min(5, int(t) + 1)] - d['w'][int(t)]) * (t - int(t)))(min(4.999, max(0, (Y0 - y) / D))) + .035 * math.sin(y * 9 + len(n) + ord(n[-1]))
    hump = lambda x, y: (.130 + .045 * nz((x * 1.6, y * 1.6, 0), 1.2, 4 + ord(n[-1]))) * (1 - .55 * min(1, abs(x) / hw(y)) ** 3) * sm(Y0 + .12, Y0 - .10, y)
    snail = lambda y: .13 * math.sin(y * 3.6 + 1.0) + .10
    for i in range(N):
        b = Bag(f'{n}{i}', seed=3); yf = Y0 - D * i; yn = yf - D; xs_ = [-1, -.55, 0, .55, 1]; rows = (yf + (.05 if i else .06), yf - D * .5, yn - .015)
        P = [[Vector((x * hw(y), y, max(.045, hump(x * hw(y), y)) - (.02 if q == 0 and i else 0))) for x in xs_] for q, y in enumerate(rows)]; ur = (yf + (.0 if i else .04), yf - D * .5, yn); Q = [[Vector((x * hw(y) * .97, y, .004 + .012 * (q == 1))) for x in xs_] for q, y in enumerate(ur)]
        tc = lambda v: (mix(mix(c0, c1, .22 + .5 * nz(v, 2.6, 5)), '#0E0C08', .30), .5); und = lambda v: (mix(mix(c0, '#0E0E0E', .30), mix(c1, '#C9B48A', .3), .55 * sm(.0, .35, nz((v.x * 3.5, v.y * .9, 0), 1.0, 9)) + .12 * abs(v.x)), .72)
        plate(b, P, Q, [[tc(v) for v in r] for r in P], [[und(v) for v in r] for r in Q], rim=(mix(c0, c1, .4), .5))
        m = d['n'] - (i % 2 if d['fork'] else 0); W_ = hw((yf + yn) / 2); on = lambda x, y, e: Vector((x, y, max(.03, hump(x, max(y, Y0 - D * 5 + .02)) * (1 if y > Y0 - 5 * D else .35)) + e))
        for j in range(m):       # straps lying toward the player, over the next seam. Both sides of them are there: rolled up, their backs show
            k_ = (i * 2 + j) % 3; u = (j - (m - 1) / 2) / ((m - 1) / 2) * .84 + (.09 if i % 2 else -.07) + R.uniform(-.05, .05); a = -math.pi / 2 + u * .62 + R.uniform(-.24, .24); x0 = u * W_ * .92; y0 = yf - D * R.uniform(-.02, .20); L_ = D * d['l'] * R.uniform(.82, 1.10) * (1 if i < 4 else .80); lay = (.022, .050, .078)[k_]; w = d['sw'] * R.uniform(.88, 1.15); q = lambda t, s_=0: (x0 + math.cos(a + .25 * t * math.sin(j * 2.1 + i)) * L_ * t - math.sin(a) * s_, y0 + math.sin(a + .25 * t * math.sin(j * 2.1 + i)) * L_ * t + math.cos(a) * s_)
            cc = [mix(k, '#0C0A08', .34) if k_ == 0 else mix(k, '#FFF0B0' if d['fork'] else '#FF7A9A', .12) if k_ == 2 else k for k in (c0, c1, c2)]
            if d['fork']:
                strap(b, [on(*q(0), lay * .4), on(*q(.36), lay + .02), on(*q(.66), lay)], [w * .8, w, w * .85], grad([mix(cc[0], cc[1], .5), cc[1], mix(cc[1], cc[2], .35)], .6), tip=.2)
                for s_ in (-1, 1): e = (.94 + .10 * R.random()); strap(b, [on(*q(.60, s_ * w * .30), lay), on(*q(e, s_ * w * 1.15), lay * .55)], [w * .55, w * .72], grad([mix(cc[1], cc[2], .35), cc[2]], .6), tip=.9)
            else: g = R.choice((-1, 1)) * R.uniform(.015, .035); frond(b, [on(*q(0), lay * .4), on(*q(.36, g), lay + .030), on(*q(.72, -g * .5), lay + .012), on(*q(1.0, -g * 1.6), lay * .6 + .015)], [w * .60, w * 1.05, w * 1.15, w * .80], grad([mix(cc[0], cc[1], .5), cc[1], mix(cc[1], cc[2], .5), cc[2]], .62), per=1, th=.22, ruff=.040, rf=2.4, tip=.8, start=.8, edge=.07, lite=True, close=True)
        for j in range(d['pods'] + (i == 1)): x = W_ * R.uniform(-.80, .80); y = yf - D * R.uniform(.05, .8); r_ = R.uniform(.062, .088) if d['fork'] else .045; bead(b, Vector((x, y, hump(x, y) + .06)), (0, -.25, 1), r_, (d['pod'][0], .8), top=(d['pod'][1], .8), h=1.2, seg=6, sink=.5)
        # what the floor never sees: where a snail went, rootlets, somebody's barnacles
        flat = lambda P, w, c: b.add([v + X * w * k for v in P for k in (-1, 1)], [f for q in range(len(P) - 1) for f in ((2 * q, 2 * q + 1, 2 * q + 3), (2 * q, 2 * q + 3, 2 * q + 2))], [c] * (2 * len(P)))
        if i: flat([Vector((snail(y), y, -.006)) for y in (yf, yf - D * .5, yn)], .017, ('#9FB0A6', .9))
        for x, y, r in {1: ((-.45, .5, .070), (-.31, .62, .05)), 2: ((.56, .4, .06),), 3: ((-.50, .55, .06), (-.62, .40, .075)), 4: ((.42, .4, .06),)}.get(i, ()): b.barnacle(Vector((W_ * x, yf - D * y, .006)), -Z, r, '#E9DCC4', seg=6)
        if i == 0:       # and a fringe the other way, so that the far edge is no ruler
            for j in range(4): a = math.pi / 2 - (j - 1.5) * .5 + R.uniform(-.15, .15); x = (j - 1.5) * W_ * .56; w = d['sw'] * R.uniform(.8, 1.0); q = Vector((x, yf - .10, .09)); strap(b, [q, q + pol(.17, a, .0), q + pol(R.uniform(.27, .34), a, -.07)], [w * .8, w, w * .8], grad([mix(c0, c1, .3), c1, mix(c1, c2, .4)], .6), tip=.8)
        parts[f's{i + 1}'] = (Vector((0, yf, 0)) * U, [b.obj()]); par[f's{i + 1}'] = f's{i}'
    par.pop('s1'); return Asset(n, parts, tris=10 ** 7, ao=.035, parents=par)


# ================================================================ zone 6: in the kelp forest
@scene('kelpGateA', 'kelpGateB')
def kelp_gate(n):
    """two bunches of kelp from one foot, leaning over a hollow like a pair of curtains"""
    A2 = n[-1] == 'A'; R = random.Random(n + '6'); C_ = (('#6A3C0C', '#DE961E', '#FFD66E'), ('#5A330E', '#C27A1A', '#F6BC4C'), ('#7A4A12', '#EDB032', '#FFE68E')) if A2 else (('#40081E', '#A81E48', '#EE6A78'), ('#34061C', '#84163E', '#D04A66'), ('#560E26', '#C42E50', '#FF8E8A')); F0 = Vector((0, .42, .10)); b = Bag(n + 'r')
    for i in range(9):       # the grip: rolled roots that split and hold on
        a = math.pi * (-.12 + 1.24 * i / 8) + R.uniform(-.1, .1); l = R.uniform(.34, .46); q = F0 + pol(l * .9, a) + Vector((0, .0, -.085)); q.y = min(q.y, .72); m = F0 + pol(l * .5, a, .09); b.tube([F0 + pol(.07, a, .12), m, q], [.060, .056, .032], grad(['#8A5A34', '#B98A52', '#D8B27C'], .4), seg=5, per=1, caps=(0, 1))
    for i in range(5): a = -math.pi * (.10 + .20 * i); q = F0 + pol(R.uniform(.24, .34), a) - Z * .085; b.tube([F0 + pol(.05, a, .10), F0 + pol(.16, a, .05), q], [.055, .048, .028], grad(['#7A4E2E', '#A87A48', '#D8B27C'], .4), seg=5, per=1, caps=(0, 1))
    b.dome(F0 + Z * .02, Z, .17, .16, ('#8A5A34', .4), seg=8, top=('#A87A48', .4), sink=.08)
    for x, y in ((-.30, .52), (.34, .48), (.24, .60)): b.barnacle((x, y, .05), pol(.4, 1.5, 1), .06, '#FFF6E4', seg=6)
    k = .94; out = {'body': (None, snug(k, b.obj()))}
    for s_, nm in ((-1, 'l'), (1, 'r')):       # x, top, how far it comes forward, how low it ends, half width. Those near the middle end high: turned aside they clear the hollow, the outer ones sink out of sight
        c = Bag(n + nm); f = F0 + X * .10 * s_ + Z * .04; K_ = ((.09, 1.0, -.76, .44, .17), (.36, 1.04, -.66, .26, .185), (.62, .92, -.70, .14, .165), (.82, .70, -.36, .08, .15)) if A2 else ((.08, .98, -.72, .46, .135), (.33, 1.06, -.80, .28, .15), (.58, .96, -.62, .14, .15), (.80, .72, -.42, .08, .14))
        for i, (x, h, y, z, w) in enumerate(K_):
            x += R.uniform(-.02, .02); h *= R.uniform(.96, 1.03); c_ = C_[(i + (s_ > 0)) % 3]; e = Vector((x * 1.10 * s_, y, z)); m1 = Vector((x * .45 * s_, .50, h * .55)); m2 = Vector((x * .80 * s_, .30, h * .93)); m3 = Vector((x * .98 * s_, -.02 - .05 * (i % 2), h)); m4 = Vector((x * 1.06 * s_, y * .72, max(z + .16, h * .66)))
            c.tube([f, f.lerp(m1, .45) + Y * .03, m1 + Z * .05], [.050, .034, .040], (mix(c_[0], c_[1], .4), .5), seg=5, per=1, caps=(0, 0))
            if A2: frond(c, [m1, m2, m3, m4, e], [w * .45, w * .92, w * 1.05, w * 1.05, w * .62], grad([mix(c_[0], c_[1], .5), c_[1], c_[1], mix(c_[1], c_[2], .4), c_[2]], .62), per=2 if i < 3 else 1, th=.20, ruff=.035, rf=1.9, tip=1.2, start=.6, edge=.40, close=True)
            else:       # winged kelp: a pale rib down a narrow ruffled blade, torn once near the end
                frond(c, [m1, m2, m3, m4, e], [w * .45, w * .95, w * 1.10, w * .95, w * .40], grad([mix(c_[0], c_[1], .5), c_[1], c_[1], mix(c_[1], c_[2], .4), c_[2]], .62), per=2 if i < 2 else 1, th=.16, ruff=.050, rf=2.6, tip=2.0, start=.6, edge=.12, rib=.0, lite=True, close=True)
                c.tube([m2 + Vector((0, .010, .012)), m3 + Z * .016, m4 + Vector((0, -.012, .010)), e + Vector((0, -.012, .010))], [.022, .026, .022, .010], (mix(c_[2], '#FFE9C0', .65), .6), seg=4, per=2, caps=(0, 0))
        out[nm] = (f * U * k, snug(k, c.obj()))
    return Asset(n, out, tris=10 ** 7, ao=.045)


def squirt(b, p, n, h, r, col, R, top='#FFF2DC'):
    """a sea squirt: a soft bottle with two mouths"""
    u, v, n = frame(n, R.uniform(0, 6)); p = Vector(p); S = 7; ring = lambda c, q, k: [c + (u * math.cos(TAU * j / S) + v * math.sin(TAU * j / S)) * q * (1 + k * (-1) ** j) for j in range(S)]; b.loft([ring(p - n * .03, r * .80, 0), ring(p + n * h * .35, r * 1.05, .03), ring(p + n * h * .72, r * .72, 0), ring(p + n * h, r * .52, .10)], [(mix(col, '#3A1420', .35), .6), (col, .7), (mix(col, top, .45), .7), (top, .6)], None, p + n * h * .80, cb=('#4A1626', .6)); m = p + n * h * .50 + u * r * .70; e = (n * .6 + u).normalized(); b.tube([m, m + e * r * .75], [r * .50, r * .36], grad([col, top], .7), seg=5, per=1, caps=(0, 1), tip=-.5)


@scene('coverBoulder')
def cover_boulder(n):
    """a round boulder in a coat of pink crust, with sea squirts for a hat"""
    R = random.Random(116); k = Clay(n, 6, warp=.035, k=.12); k.ball((-.04, .02, .31), (.80, .70, .37), '#6A7088'); k.ball((.34, -.12, .26), (.50, .48, .30), '#7A7E94', .3); k.ball((-.36, .16, .29), (.48, .46, .29), '#5E6480'); k.ball((0, 0, -.12), (.62, .52, .40), None, k=.06, sub=True); k.slab((0, 0, -1.0), (6, 6, 2.0), None, rnd=.01, k=.02, sub=True)
    def wash(P, N, C, G, K_):
        z = P[:, 2]; a = ns(.05, .13, z + .05 * pn(P, 2.2, 5)); C = cmix(C, '#CC4A7E', a); C = cmix(C, '#E878A0', ns(-.1, .35, pn(P, 1.3, 9)) * a * .8); C = cmix(C, '#FFD9DE', ns(.45, .85, z) * .50 * a); C = cmix(C, '#7E2450', a * ns(-.02, -.35, K_) * .7); t = ns(.05, -.25, N[:, 2]) * ns(-.02, .03, z); C = cmix(C, '#2E3448', t * .85); return cmix(C, '#8E6A9A', t * ns(.1, .4, pn(P, 2.3, 4)) * .6), .30 + .4 * t
    o = k.skin(660, .040, wash, lump=.020, lf=2.6); sk = Skin(o); c = Bag(n + 'b')
    for x, y, q_, cc in ((.10, -.42, .24, '#F7A8BE'), (-.36, -.34, .19, '#F2C6CE'), (.62, .04, .20, '#F7A8BE'), (-.58, .16, .20, '#A83A72'), (.24, .34, .18, '#A83A72'), (.38, -.44, .13, '#A83A72'), (-.10, -.60, .13, '#F2C6CE')): p, m = sk.down(x, y); lichen(c, sk, p, m, q_, (cc, .3), R, h=.035, seg=11)
    for x, y, h, r, cc in ((-.16, .08, .30, .125, '#F0862A'), (.04, .16, .24, .11, '#F2A63C'), (-.02, -.08, .22, .105, '#F0862A'), (-.34, -.02, .20, .095, '#F2B85A'), (.54, -.20, .20, .095, '#F0862A'), (.44, -.32, .16, .08, '#F2B85A')): p, m = sk.down(x, y); squirt(c, p, (m + Z * .8 + Vector((R.uniform(-.2, .2), -.25, 0))).normalized(), h, r, cc, R)
    for x, y in ((.30, .22), (.40, .14), (-.60, -.22), (-.52, -.30)): p, q = sk.down(x, y); c.barnacle(p, q, R.uniform(.055, .08), '#FFFFFF', seg=6)
    beneath(c, sk, R, ((-.26, -.20), (-.16, -.28), (.30, -.18), (.06, .16)), (.05, .085)); trail(c, sk, [(.40, .02), (.24, .14), (.08, .0), (-.10, .06), (-.24, .20)])
    return A(n, [o, c.obj()], ao=.04)


# ================================================================ zone 7: things out of the drowned houses
def turn_(b, rows, S, col, top, bot, ca, cz, sq=1.0, wob=.008, bend=None):
    """rows of (radius, height, tag) turned round, pressed by hand, not quite round. bend(p) may dent it"""
    def pt(r, a): q = Vector((r[0] * math.cos(a), r[0] * sq * math.sin(a), r[1])) * 1.0; k = 1 + wob * (math.sin(2 * a + 1) + .7 * math.sin(5 * a + r[1] * 3)); q.x *= k; q.y *= k; return bend(q, r) if bend else q
    turnd(b, rows, S, pt, col, Vector(top), Vector(bot), ca=ca, cz=cz)
def loop_(b, pts, r, col, seg=6, per=2): b.tube(pts, r, col, seg=seg, per=per)
def side(sk, a, z, sq=1.0, e=0): h = sk.cast(Vector((2 * math.cos(a), 2 * sq * math.sin(a), z)), Vector((-math.cos(a), -sq * math.sin(a), 0)).normalized(), 3); return (h[0] + h[1] * e, h[1]) if h else None


@scene('potLid')
def pot_lid(n):
    """the lid of somebody's soup pot: cream enamel, blue rim, a knob, black where it was dropped"""
    R = random.Random(121); b = Bag(n); T_ = ((.16, .345, 0), (.38, .325, 0), (.58, .265, 0), (.68, .205, 0), (.715, .165, 0), (.80, .135, 1), (.845, .10, 1), (.845, .045, 1), (.80, .02, 1), (.735, .0, 2), (.70, .02, 2), (.66, .12, 2), (.44, .215, 2), (.20, .25, 2))
    def cl(r, a, p):
        if r[2] == 1: return mix('#2E62C0', '#1C3E8C', .5 + .8 * nz(p, 1.5, 3) + (.3 if r[1] < .06 else 0)), .75
        if r[2] == 2: return mix(mix('#8E9A9A', '#5A6A70', .5 + nz(p, 2, 4)), '#9A5A34', .6 * sm(.05, .3, nz(p, 2.4, 8))), .7
        return mix(mix('#F7EEDA', '#D9C7A2', .5 + .9 * nz(p, 1.3, 6)), '#B9B08A', .5 * (r[0] > .7)), .75
    turn_(b, T_, 32, cl, (0, 0, .35), (0, 0, .255), ('#F7EEDA', .75), ('#6E7A7C', .7), sq=.95, wob=.010); o = b.obj(); sk = Skin(o); up = tops(sk); c = Bag(n + 'b')
    kn = lambda k, z: [(k * math.cos(TAU * j / 12), k * math.sin(TAU * j / 12), z) for j in range(12)]; blu = ('#2E62C0', .8); c.loft([[Vector(q) for q in kn(k, z)] for k, z in ((.105, .33), (.075, .40), (.080, .44), (.165, .485), (.180, .53), (.12, .575))], [('#1C3E8C', .7), blu, blu, blu, ('#4A80DA', .8), ('#6A9CEC', .8)], None, Vector((0, 0, .59)), cb=('#7FAEF4', .85))
    chip(c, up, R, -.40, -.30, .12); chip(c, up, R, .52, .22, .085); chip(c, up, R, -.26, .50, .06); [chip(c, up, R, x, y, r) for x, y, r in ((.22, -.55, .05), (.80, -.10, .045), (-.72, .32, .05))]
    for x, y in ((.40, -.36), (.50, -.30), (.46, -.44), (.36, -.46)): p, q = sk.down(x, y); c.barnacle(p, q, R.uniform(.06, .09), '#FFFFFF', seg=7)
    limpet(c, *sk.down(-.44, .18), .12, R, ('#D8B27C', '#8E5A3C')); beneath(c, sk, R, ((-.42, -.20), (-.30, -.30)), (.06, .09)); sticker(c, sk, .24, -.22, .15, .10, -.2)
    return A(n, [o, c.obj()], ao=.035)


@scene('coverBucket')
def cover_bucket(n):
    """a red bucket, mouth down, its handle fallen forward"""
    R = random.Random(122); b = Bag(n); f = .93
    T_ = ((.34, .655, 0), (.47, .655, 0), (.485, .70, 1), (.53, .715, 1), (.565, .69, 1), (.60, .52, 2), (.615, .47, 3), (.665, .27, 3), (.68, .22, 2), (.72, .085, 2), (.79, .085, 4), (.815, .045, 4), (.79, .0, 4), (.735, .0, 5), (.67, .10, 5), (.55, .56, 5), (.30, .60, 5))
    def cl(r, a, p):
        t = r[2]; w = nz(p, 1.8, 3); ru = sm(.16, .34, nz((p.x, p.y, p.z * .5), 2.1, 11))
        if t == 5: return mix(mix('#4A2A2A', '#2C1C22', .5 + w), '#8E5030', .5 * ru), .68
        c = {0: '#C24A36', 1: '#E0705A', 2: '#D2442E', 3: '#F4E2BE', 4: '#E0705A'}[t]; return mix(mix(c, '#7A2420' if t != 3 else '#CDB088', .35 + .7 * w), '#8A4A2A', .75 * ru), .5
    def dent(q, r): k = math.exp(-((q.x + .45) ** 2 + (q.y + .55) ** 2) / .06) * sm(.05, .3, q.z) * (r[2] != 5); return q + Vector((.10, .12, 0)) * k
    turn_(b, T_, 30, cl, (0, 0, .655), (0, 0, .61), ('#A83C2C', .5), ('#2C1C22', .7), sq=f, wob=.010, bend=dent); o = b.obj(); sk = Skin(o); c = Bag(n + 'b')
    for a in (.10, math.pi - .10): p, q = side(sk, a, .16, f, .01); bead(c, p, q, .075, ('#B9A48A', .6), top=('#E8DCC4', .7), h=.7, seg=8)
    pts = [side(sk, .10, .16, f, .05)[0]] + [Vector((.86 * math.cos(-a), -.10 - .74 * math.sin(a), .13 - .05 * math.sin(a))) for a in [math.pi * i / 8 for i in range(1, 8)]] + [side(sk, math.pi - .10, .16, f, .05)[0]]; loop_(c, pts, .026, ('#6A4A3C', .5), seg=5, per=1); g = pts[3:6]; c.tube([g[0], g[1], g[2]], [.060, .070, .060], grad(['#D9B27C', '#F0D6A4', '#D9B27C'], .3), seg=7, per=2)
    up = tops(sk)
    for x, y in ((.18, .12), (.27, .02), (.13, -.02), (.24, .20)): p, q = sk.down(x, y); c.barnacle(p, q, R.uniform(.06, .095), '#FFFFFF', seg=7)
    p, q = side(sk, -1.05, .40, f); c.barnacle(p, q, .08, '#FFFFFF', seg=7); p, q = side(sk, -.88, .36, f); c.barnacle(p, q, .065, '#FFFFFF', seg=7); limpet(c, *side(sk, -2.2, .28, f), .11, R, ('#D8C3A0', '#7A5A4A')); patch(c, splotch(R, -.16, -.08, .16, 11), up, ('#5E6E38', .3), mid=('#8E9A52', .3), up=.012)
    beneath(c, sk, R, ((-.20, -.10), (-.08, -.20), (.24, .10)), (.06, .09)); trail(c, sk, [(.34, -.24), (.18, -.10), (.02, .06), (-.18, .10)], .035)
    return A(n, [o, c.obj()], ao=.035)


@scene('coverColander')
def cover_colander(n):
    """a yellow colander upside down: three of the holes are taken"""
    R = random.Random(123); b = Bag(n); f = .94; T_ = ((.24, .555, 0), (.40, .53, 0), (.56, .45, 0), (.67, .33, 0), (.735, .19, 0), (.755, .10, 0), (.84, .085, 1), (.865, .045, 1), (.84, .0, 1), (.745, .0, 2), (.69, .08, 2), (.60, .28, 2), (.44, .425, 2), (.22, .475, 2))
    def cl(r, a, p):
        w = nz(p, 1.6, 3)
        if r[2] == 2: return mix('#B48A2A', '#6E5420', .5 + w), .7
        return mix(mix('#F7C83A', '#DE9A1E', .45 + .9 * w), '#F4EDD8' if r[2] == 1 else '#FFE68E', .85 if r[2] == 1 else .35 * (r[0] < .3)), .72
    turn_(b, T_, 32, cl, (0, 0, .56), (0, 0, .48), ('#F7C83A', .7), ('#6E5420', .7), sq=f, wob=.008); o = b.obj(); sk = Skin(o); up, un = tops(sk), unders(sk); c = Bag(n + 'b'); H_ = [(0, 0, 0)] + [(k, q, i) for k, q in ((.19, 5), (.47, 11), (.63, 15)) for i in range(q)]
    taken = {7, 8, 20}
    for i, (k, q, j) in enumerate(H_):
        a = TAU * j / max(1, q) + k * 2; x, y = k * math.cos(a), k * f * math.sin(a); p, m = sk.down(x, y); u, v, m = frame(m, .3); r = .050 * (1.06 if i % 3 else .92); O = [p + (u * math.cos(TAU * t / 7) + v * math.sin(TAU * t / 7)) * r + m * .008 for t in range(7)]; c.add([p + m * .006] + O, [(0, t + 1, (t + 1) % 7 + 1) for t in range(7)], [('#2A1C14', .3)] * 8)
        if i in taken: c.barnacle(p + m * .005, m, .088, '#FFFFFF', seg=7)
        h = sk.cast((x * .93, y * .93, -1), (0, 0, 1))
        if h and k < .6: u, v, m = frame(h[1], .3); O = [h[0] + (u * math.cos(TAU * t / 5) + v * math.sin(TAU * t / 5)) * .042 + m * .008 for t in range(5)]; c.add(O, [(0, t, t + 1) for t in range(1, 4)], [('#FFF2C0', .2)] * 5)
    for s_ in (0, 1): a0 = math.pi * s_ - .12; loop_(c, [(.80 * math.cos(a0 - .24), .80 * f * math.sin(a0 - .24), .09), (.98 * math.cos(a0 - .16), .98 * f * math.sin(a0 - .16), .11), (.98 * math.cos(a0 + .16), .98 * f * math.sin(a0 + .16), .11), (.80 * math.cos(a0 + .24), .80 * f * math.sin(a0 + .24), .09)], .042, ('#F4EDD8', .7), seg=6, per=2)
    ft = [(.33 * math.cos(TAU * i / 14), .33 * f * math.sin(TAU * i / 14)) for i in range(14)]; FR = [[], [], [], []]      # the ring it stands on when it stands the right way up
    for x, y in ft: z = sk.down(x, y)[0].z; [FR[q].append(Vector((x * k, y * k, z + e))) for q, (k, e) in enumerate(((1.08, -.01), (1.02, .085), (.92, .085), (.86, -.01)))]
    c.loft(FR, [('#DE9A1E', .7), ('#F4EDD8', .7), ('#F4EDD8', .7), ('#C98A1E', .7)]); chip(c, up, R, .36, -.36, .050); chip(c, up, R, -.66, .20, .040); beneath(c, sk, R, ((-.34, -.14), (.30, .12)), (.06, .08)); trail(c, sk, [(.30, -.16), (.12, -.04), (-.06, -.12), (-.20, .08)], .030)
    return A(n, snug(.93, o, c.obj()), ao=.035)


@scene('coverSlate')
def cover_slate(n):
    """a roof slate, split into its layers, lying on what is left of its battens"""
    R = random.Random(124); k = Clay(n, 7, warp=.020, wf=1.6, k=.02); k.slab((0, .0, .265), (1.78, 1.22, .10), '#6A5A96', .03, rnd=.30); k.slab((-.10, .05, .335), (1.50, 1.06, .07), '#7C6CA8', -.02, rnd=.35); k.slab((.24, .14, .385), (.96, .76, .06), '#8E80B8', .05, rnd=.4); k.slab((.03, .0, .225), (1.62, 1.12, .06), '#51447A', .0, rnd=.4)
    k.slab((-.60, .02, .11), (.26, 1.02, .24), '#5A4032', .06, rnd=.25); k.slab((.60, .0, .11), (.24, .98, .24), '#6A4C38', -.05, rnd=.25); k.ball((.92, -.62, .30), (.26, .20, .3), None, k=.02, sub=True); k.ball((-.95, -.50, .36), (.14, .12, .2), None, k=.02, sub=True); k.slab((0, 0, -1.0), (6, 6, 2.0), None, rnd=.01, k=.02, sub=True); k.log([(-.52, .44, .2), (-.52, .44, .5)], .055, None, k=.01, sub=True); k.log([(.50, .46, .2), (.50, .46, .5)], .055, None, k=.01, sub=True)
    def wash(P, N, C, G, K_): t = ns(-.05, -.35, N[:, 2]); C = cmix(C, '#CFC4EA', ns(.10, .5, K_) * .75); C = cmix(C, '#2A2244', ns(-.06, -.4, K_) * .7); C = cmix(C, '#5C8A8C', ns(.12, .4, pn(P * np.array([1, 2.5, 1], np.float32), 1.3, 3)) * .45 * (P[:, 2] > .2)); C = cmix(C, '#241E38', t * .75 * (P[:, 2] > .1)); return C, .30 + .4 * t
    o = k.skin(900, .030, wash, lump=.012, lf=3.2, soft=.02); sk = Skin(o); c = Bag(n + 'b')
    for x, y, r, cc in ((-.40, -.10, .17, ('#F0E2C2', '#C98A4A')), (-.12, -.26, .13, ('#F4EAD2', '#D8A05A')), (-.62, .14, .12, ('#E8D2A8', '#B4703A')), (.40, -.32, .15, ('#F0E2C2', '#C98A4A')), (.52, .20, .11, ('#F4EAD2', '#D8A05A'))): p, q = sk.down(x, y); limpet(c, p, q, r, R, cc, seg=10)
    for x, y, r in ((.18, .16, .17), (-.20, .32, .11), (.04, .0, .08)): p, q = sk.down(x, y); lichen(c, sk, p, q, r, ('#EDB73A', .3), R, h=.03, seg=11)
    beneath(c, sk, R, ((-.22, -.20), (-.10, -.30), (.26, .20)), (.05, .08)); trail(c, sk, [(.38, -.34), (.20, -.16), (.0, -.10), (-.14, .10), (-.34, .16)], .03)
    return A(n, [o, c.obj()], ao=.035)


@scene('coverTub')
def cover_tub(n):
    """a small tin bath, mouth down, kicked once"""
    R = random.Random(125); b = Bag(n); f = .77; T_ = ((.36, .50, 0), (.60, .50, 0), (.635, .535, 1), (.675, .525, 1), (.70, .47, 2), (.745, .33, 2), (.765, .315, 1), (.775, .27, 1), (.80, .10, 2), (.87, .095, 3), (.905, .05, 3), (.87, .0, 3), (.80, .0, 4), (.74, .10, 4), (.64, .42, 4), (.32, .455, 4))
    def cl(r, a, p):
        w = nz(p, 1.5, 3); ru = sm(.10, .30, nz((p.x * 1.0, p.y, p.z * .4), 1.9, 12)); t = r[2]
        if t == 4: return mix(mix('#4E5C68', '#2A343E', .5 + w), '#8E5030', .6 * ru), .7
        c = {0: '#C9D6DC', 1: '#EAF2F2', 2: '#AFC2CC', 3: '#C8743C'}[t]; return mix(mix(c, '#7F96A6' if t != 3 else '#8E4626', .30 + .8 * w), '#C06A34', .85 * ru), .6
    def dent(q, r): k = math.exp(-(((q.x - .36) / .20) ** 2 + ((q.y + .52) / .20) ** 2)) * sm(.02, .25, q.z); return q + Vector((-.05, .15, -.09)) * k * (.8 if r[2] == 4 else 1)
    turn_(b, T_, 34, cl, (0, 0, .485), (0, 0, .465), ('#BCCAD2', .6), ('#2A343E', .7), sq=f, wob=.008, bend=dent); o = b.obj(); sk = Skin(o); up = tops(sk); c = Bag(n + 'b')
    for s_ in (-1, 1): loop_(c, [(.74 * s_, -.17, .30), (.93 * s_, -.15, .27), (.95 * s_, .13, .27), (.74 * s_, .15, .30)], .036, ('#E0913E', .5), seg=6, per=2); [bead(c, (.75 * s_, y, .30), (s_, 0, .2), .065, ('#C8743C', .5), h=.6, seg=6) for y in (-.17, .15)]
    for x, y, r in ((-.34, .10, .20), (-.10, .24, .13)): p, q = sk.down(x, y); sponge(c, sk, p, q, r, '#E8587E' if r > .15 else '#F0A03A', R, holes=3 if r > .15 else 2, h=.08)
    for x, y in ((.28, .14), (.36, .06), (.40, .17), (.22, .02)): p, q = sk.down(x, y); c.barnacle(p, q, R.uniform(.055, .085), '#FFFFFF', seg=7)
    beneath(c, sk, R, ((-.40, -.12), (-.30, -.22), (.34, .16)), (.06, .09)); sticker(c, sk, .06, -.10, .16, .11, .25)
    return A(n, snug(.95, o, c.obj()), ao=.035)


@scene('coverHat')
def cover_hat(n):
    """a bowler, set hard by silt. Something has taken the button's place on top"""
    R = random.Random(126); b = Bag(n); f = .84
    T_ = ((.20, .735, 0), (.36, .70, 0), (.485, .60, 0), (.535, .45, 0), (.545, .33, 0), (.56, .325, 1), (.572, .17, 1), (.58, .165, 0), (.66, .125, 2), (.82, .135, 2), (.88, .175, 3), (.90, .145, 3), (.86, .09, 3), (.74, .025, 4), (.62, .02, 4), (.52, .07, 5), (.48, .42, 5), (.26, .62, 5))
    def cl(r, a, p):
        w = nz(p, 1.7, 3); t = r[2]; silt = sm(.02, .30, nz(p, 1.4, 14)) * (t in (0, 2))
        if t == 5: return mix('#6A2E44', '#341624', .5 + w), .6
        c = {0: '#6E5240', 1: '#E8B23A', 2: '#624838', 3: '#9A7656', 4: '#4A362E'}[t]; return mix(mix(c, '#3A2820' if t != 1 else '#B47A1E', .30 + .7 * w), '#E2CDA2', .70 * silt), .35
    def bend(q, r): k = r[0]; q.z += (.20 * max(0, abs(q.x) - .52) ** 1.5 if r[2] in (2, 3) else 0) * 1.4 - (.05 * max(0, abs(q.y) - .5) if r[2] in (2, 3, 4) else 0); q.x += .02 * math.sin(q.z * 6); q += Vector((0, 0, -.045)) * math.exp(-((q.x - .16) ** 2 + (q.y + .16) ** 2) / .03) * (r[2] == 0); q.z = max(0, q.z); return q
    turn_(b, T_, 30, cl, (0, 0, .745), (0, 0, .635), ('#8A6A50', .35), ('#341624', .6), sq=f, wob=.010, bend=bend); o = b.obj(); sk = Skin(o); c = Bag(n + 'b'); p = sk.down(0, 0)[0]
    for i in range(11): a = TAU * i / 11 + .2; c.tube([p + pol(.10, a, .03), p + pol(.19, a, .07), p + pol(.27, a, .035 + .02 * (i % 2))], [.040, .034, .022], grad(['#B8246A', '#F0589A', '#FFC4DC'], .6), seg=5, per=1, caps=(0, 1))
    c.dome(p, Z, .15, .10, ('#D83A7E', .7), seg=10, top=('#FF9CC4', .7), sink=.03); c.dome(p + Z * .085, Z, .05, .015, ('#8E1A50', .7), seg=7, sink=.01)
    q0, m0 = side(sk, -.42, .25, f); bow = '#F4C95A'
    for e in (-1, 1): t = Vector((math.sin(.42), math.cos(.42), 0)) * e; strap(c, [q0 + m0 * .03, q0 + t * .10 + m0 * .05 + Z * .03, q0 + t * .19 + m0 * .03 + Z * .01], [.030, .060, .065], (bow, .4), th=.5, up=m0, tip=.2)
    bead(c, q0 + m0 * .02, m0, .05, ('#D8952A', .4), h=.8, seg=6)
    for x, y in ((-.66, -.18), (-.72, -.08), (-.60, -.30), (-.70, .04)): p, q = sk.down(x, y); c.barnacle(p, q, R.uniform(.055, .08), '#FFFFFF', seg=6)
    for x, y, r in ((-.34, .02, .10), (-.30, -.20, .075)): p, q = sk.down(x, y); lichen(c, sk, p, q, r, ('#7E8A44', .3), R, h=.03, seg=10)
    beneath(c, sk, R, ((-.20, .10), (-.10, .20), (.22, -.06)), (.05, .08)); trail(c, sk, [(.28, .16), (.12, .02), (-.04, -.12), (-.22, -.16)], .03)
    return A(n, [o, c.obj()], ao=.035)


@scene('coverPlatter')
def cover_platter(n):
    """the plate that came out for guests: a willow, a boat, two birds, one crack"""
    R = random.Random(127); b = Bag(n); f = .77; T_ = ((.30, .245, 0), (.55, .25, 0), (.635, .275, 0), (.69, .335, 1), (.80, .375, 2), (.895, .395, 2), (.925, .37, 3), (.90, .335, 3), (.80, .30, 4), (.68, .235, 4), (.655, .02, 5), (.62, .0, 5), (.585, .02, 5), (.56, .165, 6), (.28, .175, 6))
    def cl(r, a, p):
        w = nz(p, 1.6, 3); t = r[2]; c = {0: '#FBF3DE', 1: '#EFE2C4', 2: '#FBF3DE', 3: '#3A6CC4', 4: '#D9CCAE', 5: '#B9A88C', 6: '#8C7E74'}[t]; return mix(mix(c, '#C9B48C' if t < 3 else '#6A5A54' if t > 3 else '#1E4490', .15 + .5 * w), '#A9B48A', .4 * sm(.12, .34, nz(p, 1.9, 21)) * (t in (0, 2))), .72 if t < 4 else .55
    turn_(b, T_, 36, cl, (0, 0, .245), (0, 0, .18), ('#FBF3DE', .72), ('#7A6C66', .6), sq=f, wob=.007); o = b.obj(); sk = Skin(o); up, un = tops(sk), unders(sk); c = Bag(n + 'b'); B1, B2, B3 = ('#1F4FA8', .7), ('#4A84D8', .7), ('#8FB8EC', .7); el = lambda k, a: (k * math.cos(a), k * f * math.sin(a))
    m = 30; V = [Vector(up(*el(k, TAU * j / m), .008)) for j in range(m) for k in (.735, .80)]; c.add(V, [q for j in range(m) for q in ((2 * j, 2 * j + 1, 2 * ((j + 1) % m) + 1), (2 * j, 2 * ((j + 1) % m) + 1, 2 * ((j + 1) % m)))], [B1] * (2 * m))
    for i in range(18): a = TAU * (i + .5) / 18; x, y = el(.848, a); patch(c, ring_of((x, y), .036, 5, a), up, B2, up=.009)
    tr = lambda P, w, col, u=.008, per=2: stroke(c, P, w, up, col, up=u, per=per)
    tr([(-.44, -.27), (-.20, -.33), (.05, -.29), (.12, -.31)], [.03, .055, .04, .01], B1); tr([(-.31, -.29), (-.29, -.10), (-.22, .06), (-.10, .17)], [.050, .038, .032, .018], B1); tr([(-.24, .02), (-.34, .16), (-.42, .20)], [.024, .020, .010], B1)       # the bank and the willow
    for i, (x, y, l) in enumerate(((-.48, .20, .24), (-.40, .24, .32), (-.29, .26, .26), (-.17, .25, .34), (-.06, .22, .30), (.03, .15, .24))): tr([(x, y), (x + .015 * (-1) ** i, y - l * .5), (x - .02, y - l)], [.020, .034, .008], (B2, B1)[i % 2], .010 + .002 * (i % 2)); 
    tr([(-.50, .20), (-.38, .29), (-.20, .32), (-.04, .27), (.05, .16)], [.02, .05, .055, .05, .015], B2, .013)
    tr([(.16, -.16), (.26, -.21), (.40, -.21), (.52, -.14)], [.012, .045, .045, .012], B1, .010); patch(c, [(.33, -.14), (.33, .10), (.49, -.12)], up, B2, up=.010); tr([(.315, -.19), (.315, .12)], [.010, .010], B1, .013, 1)      # the boat
    for y, x0, x1 in ((-.30, .22, .54), (-.24, .56, .62), (-.37, .16, .36)): tr([(x0, y), ((x0 + x1) / 2, y + .012), (x1, y)], [.006, .012, .006], B3, .008)
    for x, y, q in ((.22, .30, 1), (.40, .24, .8)): tr([(x - .10 * q, y + .055 * q), (x - .03 * q, y + .03 * q), (x, y)], [.008, .024 * q, .018 * q], B1, .010); tr([(x, y), (x + .04 * q, y + .045 * q), (x + .11 * q, y + .05 * q)], [.018 * q, .024 * q, .008], B1, .010)
    ck = [(.70, .54), (.62, .36), (.66, .22), (.55, .06), (.60, -.04)]; tr([(x * .98, y) for x, y in ck], [.026, .017, .016, .012, .004], ('#3A2A28', .2), .017, 1); tr([(.655, .23), (.74, .16)], [.012, .004], ('#3A2A28', .2), .017, 1)
    x, y = el(.875, math.atan2(.54 / f, .72)); patch(c, splotch(R, x, y, .075, 8), up, ('#C9A27A', .1), up=.016)
    for a, k in ((3.75, .82), (3.90, .86), (3.83, .74), (4.02, .80)): p, q = sk.down(*el(k, a)); c.barnacle(p, q, R.uniform(.055, .085), '#FFFFFF', seg=7)
    beneath(c, sk, R, ((-.36, -.10), (-.26, -.18), (.36, .10)), (.05, .08)); sticker(c, sk, .06, -.06, .17, .12, .3)
    return A(n, [o, c.obj()], ao=.03)


if __name__ == '__main__': shore.REG = REG; build('covers', '_covers')
