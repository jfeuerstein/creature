"""Sights: stages and props for the small scenes that happen once on the shore.  Pack `sights`.
tools/blender.sh art/sights.py            builds everything into public/models/sights.glb
tools/blender.sh art/sights.py twoPools   builds just that one into the scratch pack public/models/xsights.glb

Stages stand under the close-up camera and are made like the ones in sets.py and sets2.py: units are game units, y runs
away from the player (game z = -y), the middle stays quiet. Where the player works the floor is flat and says so below.

  twoPools      sand at .10. Small pool (-.9, -1.35) r .75, floor -.02; big pool (.5, 2.7) r 1.7, floor -.25
  anemoneRock   a low wet boulder, |x| < 2.2, y -1.6 to 2.6, top .3 to 1.1
  scarRock      a pale pavement, level at .12 for |x| < 2, y -1.8 to 2.2
  icePool       an oval opening 3.6 x 3.2 round (0, .4), lip at .10, floor at -.50.  iceLid drops in at the same origin
"""
import creatures1 as C1        # first: its colour code runs under the one in shore.py
import shore, sets, sets2
from sets2 import *

REG = {}
def sight(*names):
    def deco(fn):
        for n in names: REG[n] = fn
        return fn
    return deco
def at(*p): return tuple(Vector(p) * U)          # a pivot, in game units
TAU = 2 * math.pi


# ---------------------------------------------------------------- small helpers
def star(b, p, r, rot, cols, n=(0, 0, 1), fat=.34, sag=.0):
    """a five-armed star with a row of pale knobs down each arm"""
    u, v, n = frame(n); p = Vector(p)
    for i in range(5):
        a = rot + i * TAU / 5; d = u * math.cos(a) + v * math.sin(a); s_ = n.cross(d); c = b.R.uniform(-.12, .12)
        b.tube([p + n * r * .20, p + d * r * .52 + s_ * r * c * .5 + n * r * .15, p + d * r * 1.0 + s_ * r * c + n * r * (.06 - sag)], [r * fat, r * fat * .80, r * fat * .30], grad([cols[0], cols[1], cols[1]], .5), seg=7, per=2, flat=.62, up=n)
        for t in (.22, .46, .70, .88): b.dome(p + d * r * t + s_ * r * c * t * t + n * r * (.20 + fat * .60 - (.20 + .26 * fat) * t * t), n, r * .055, r * .04, (cols[2], .5), seg=5, sink=.02)
    b.dome(p + n * r * .38, n, r * .10, r * .05, (cols[2], .5), seg=6, sink=.03)


def flat_zone(o, m, z, keep=.0):
    """press part of a finished skin dead level: m(x, y) is 1 where it must be flat"""
    for v in o.data.vertices:
        x, y, q = v.co / U; k = m(x, y)
        if k > 0 and q > z - .6: v.co.z = (q + (z + keep * nz((x, y, 0), 2.2, 3) - q) * k) * U
    o.data.update(); return o


def cells(R, pts, inside):
    """Voronoi cells of the first points (flat polygons), clipped by all their neighbours"""
    out = []
    for i, p in enumerate(pts):
        if not inside(p): continue
        P = [p + pol(3, a) for a in (.4, 1.97, 3.54, 5.11)]
        for j, q in enumerate(pts):
            if j == i or (q - p).length > 6: continue
            m, d = (p + q) / 2, (q - p).normalized(); N = []
            for a, c in zip(P, P[1:] + P[:1]):
                s, t = (a - m).dot(d), (c - m).dot(d)
                if s <= 0: N.append(a)
                if s * t < 0: N.append(a.lerp(c, s / (s - t)))
            P = N
            if len(P) < 3: break
        if len(P) > 2: out.append((p, P))
    return out


def boulders_(C, R, L, cols):
    for x, y, z, rx, ry, rz in L: C.ball((x, y, z), (rx, ry, rz), R.choice(cols), (0, R.uniform(-.08, .08), R.uniform(-.25, .25)))


def tufts(b, sk, R, pts, cols, l=(.07, .15), g=.35):
    """green fuzz: tiny spikes that stand close together"""
    for p, q in pts:
        for _ in range(2):
            s = p + pol(R.uniform(0, .05), R.uniform(0, 6.28)); h = R.uniform(*l); u, v, w = frame(q + Vector((R.uniform(-.5, .5), R.uniform(-.7, .3), .2)), R.uniform(0, 6)); r = h * .34; c = R.choice(cols)
            b.add([s + u * r - w * .02, s - u * r * .5 + v * r * .87 - w * .02, s - u * r * .5 - v * r * .87 - w * .02, s + w * h], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], [(mix(c, '#16240E', .5), g)] * 3 + [(mix(c, '#F2F8B0', .25), g)])


def far_sea(n, xs, ys, g, y0=9.0):
    return sheet(n + 'w', xs, ys, lambda x, y: -.04, g, ('#D8CFA8', '#8CCBC0', '#3E98A4'), lambda x, y: sm(y0 - .6, y0 + 2.0, y))


# ================================================================ stages
@sight('twoPools')
def two_pools(n):
    """a pool that will not last the tide, a pool that will, and the damp sand between them"""
    R = random.Random(61); S0 = .10; A_, B_ = Vector((-.9, -1.35, 0)), Vector((.5, 2.7, 0)); ra, rb = .75, 1.7
    def rel(x, y, c, r, s, w): d = math.hypot(x - c.x, y - c.y); a = math.atan2(y - c.y, x - c.x); return d / (r * (1 + w * (math.sin(2 * a + s) + .7 * math.sin(3 * a + 2.1 * s) + .4 * math.sin(5 * a + s))))
    da = lambda x, y: rel(x, y, A_, ra, 1.0, .030); db = lambda x, y: rel(x, y, B_, rb, 2.2, .032)
    def lane(x, y): v = B_ - A_; t = max(-.05, min(1, Vector((x - A_.x, y - A_.y, 0)).dot(v) / v.dot(v))); q = A_ + v * t; return 1 - sm(1.45, 2.15, math.hypot(x - q.x, y - q.y) + .12 * nz((x, y, 0), .9, 2))
    sea = lambda x, y: sm(8.8, 10.4, y + .3 * nz((x, y, 0), .6, 6)); beyond = lambda x, y: sm(4.5, 5.6, y)
    rib = lambda x, y: ripples(x, y, .66, 33, bend=.40, lean=-.10); calm = lambda x, y: max(lane(x, y), 1 - sm(1.15, 1.6, da(x, y)), 1 - sm(1.03, 1.25, db(x, y)))
    bowl = lambda x, y: .12 * (1 - sm(.12, 1.0, da(x, y))) + .35 * (1 - sm(.35, 1.0, db(x, y)))
    def h(x, y): return S0 + (.115 * rib(x, y) - .03) * (1 - calm(x, y)) * (1 - .6 * sea(x, y)) - bowl(x, y) + .10 * sm(4.6, 7.5, y) * (1 - sea(x, y)) - .5 * sea(x, y)
    soft = lambda x, y: h(x, y) + .012 * rib(x, y) * calm(x, y) * sm(1.0, 1.3, min(da(x, y), db(x, y))) + .010 * nz((x, y, 0), 2.6, 4)          # the light sees faint ribs where the hand feels none
    def paint(p, q):
        x, y = p.x, p.y; t = rib(x, y); u = .5 + .9 * nz(p, .5, 1) + .25 * nz(p, 2.0, 6); k = calm(x, y); a, b_ = da(x, y), db(x, y)
        c = mix('#C08E58', '#F8D9A2', sm(.12, .95, t) * .9 + .3 * (u - .5)); c = mix(c, '#8A6244', (1 - sm(.02, .42, t)) * .6); damp = mix('#B98B5E', '#D8AE7C', .15 + .7 * u); c = mix(c, damp, k); g = .16 + .30 * k
        c = mix(c, '#8A6A50', (1 - sm(1.0, 1.16, b_)) * .75); w = 1 - sm(.35, 1.0, b_); c = mix(c, mix('#A58A5C', '#4F6E5C', sm(.05, .85, w + .15 * nz(p, 1.6, 3))), 1 - sm(.88, 1.02, b_)); g += .15 * (1 - sm(.9, 1.1, b_))
        c = mix(c, '#4A382C', (1 - sm(1.28, 1.42, a)) * .92); c = mix(c, mix('#6E5A48', '#4C4038', .5 + .8 * nz(p, 3, 2)), 1 - sm(.50, .62, a)); return mix(c, '#F6DDA6', .4 * sm(6.0, 7.6, y) * (1 - sea(x, y))), g + .2 * (1 - sm(.5, .8, a))
    xs = span(-8, 1.3, -4.2, .55, -2.0, .20, .2, .36, 2.8, .6, 4.6, 1.2, 8); ys = span(-8.8, .42, -5.2, .22, -2.4, .17, -.3, .3, .9, .20, 4.8, .36, 8.4, .6, 10.4, 1.2, 13.7)
    fl = terrain(n + 'f', xs, ys, h, paint, soft, k=1.35); water = far_sea(n, span(-8, 1.6, 8), span(8.2, .4, 10.2, 1.7, 13.7), h)
    # the far bank: low stones with their feet in the water
    k = Clay(n + 'k', 4, warp=.08, wf=1.0, k=.14); RC = ['#7A7480', '#8C7F78', '#66687A', '#9A8A80']
    boulders_(k, R, [(-1.15, 4.35, .10, .58, .50, .42), (-.25, 4.70, .12, .66, .56, .54), (.75, 4.80, .10, .62, .52, .44), (1.65, 4.55, .12, .70, .58, .58), (2.55, 4.05, .05, .54, .52, .40), (-2.1, 4.95, .05, .70, .56, .46), (3.4, 4.7, .1, .8, .7, .6), (1.2, 5.5, .15, .9, .6, .62), (-.9, 5.6, .1, .85, .6, .5)], RC)
    for q in ((-.3, 4.3, .5), (1.6, 4.1, .5), (.8, 4.5, .4), (-1.2, 4.0, .35)): k.thumb(q, .24, .06)
    rk = k.skin(1150, .055, rubbed(dark='#26242E', pale='#E8DCCC', foot='#3C3E3A', H=.9, foot_to=.40, z0=-.1, crust='#C97F92', crust_z=(.12, .55), seed=5, tops=.2), floor=lambda x, y: np.where(np.hypot(x - B_.x, y - B_.y) < 1.8, -.32, -.02), eye=EYES, lump=.035); S_ = Skin([fl, rk]); b = Bag(n + 'b')
    for x, y, a, l, kk in ((-1.05, 4.60, -1.35, 1.10, ['olive', 'mustard']), (-.15, 5.05, -1.5, 1.35, ['green', 'bottle']), (.85, 5.10, -1.65, 1.15, ['ox', 'ox', 'brown']), (1.75, 4.95, -1.85, 1.35, ['olive', 'green']), (2.55, 4.40, -2.3, 1.0, ['mustard', 'olive'])): weedy(b, S_, R, x, y, a, l, kk, k=4, w=.10, fan=.26, spread=.9, n=5, lite=True, per=1)
    for x, y, r_, c in ((-.75, 3.55, .23, GREEN[0]), (1.25, 3.80, .26, GREEN[1]), (1.75, 3.30, .18, REDS[0]), (.30, 3.95, .20, REDS[1])): frill(b, S_.down(x, y)[0] + Z * .01, (0, -.35, 1), r_, c, R, seg=14)
    bloom(b, *S_.down(-.35, 2.25), .20, '#B8402E', '#EE6E50', '#F6B39A', k=8); bloom(b, *S_.down(1.55, 2.35), .17, '#7E9A54', '#A9D07A', '#C487D0', k=8, style='long'); star(b, S_.down(.75, 2.95)[0], .22, .5, ('#C8502C', '#EE8A44', '#FBD9A8'))
    for x, y in ((-.55, 3.05), (1.05, 1.85), (1.75, 2.75), (.25, 1.75), (.95, 3.35), (-.05, 3.30)): h_ = S_.down(x, y); bead(b, h_[0], Z, R.uniform(.08, .15), (R.choice(['#EFE4D0', '#8E8A96', '#C97F6E', '#B9A2A8']), .5), h=.6, seg=7, sq=R.uniform(.65, 1))
    # the small pool is drying: its mud has split into plates that curl at the edges
    P = []
    for _ in range(4000):
        p = A_ + pol(1.35 * math.sqrt(R.random()), R.uniform(0, TAU)); gap = .150 + .055 * nz(p, 2.0, 5) + .05 * sm(.8, 1.4, da(p.x, p.y))
        if all((p - q).length > gap for q in P): P.append(p)
    for c, Q in cells(R, P, lambda p: .56 < da(p.x, p.y) < 1.22 + .16 * nz(p, 2.2, 8)):
        d = da(c.x, c.y); dry = sm(.55, 1.15, d); cc = mix(mix('#7A6450', '#C9AC88', dry), '#E6CFA8', R.uniform(0, .22)); g = .5 - .38 * dry; O = []
        for u, v in zip(Q, Q[1:] + Q[:1]): O += [c + (u - c) * (1 - .034 / max(.05, (u - c).length))] if (u - v).length > .05 else []
        up = (.030 if d < 1.05 else .022) * R.uniform(.8, 1.1); z = lambda p, e: Vector((p.x, p.y, h(p.x, p.y) + e))
        if len(O) < 3: continue
        b.loft([[z(p, -.012) for p in O], [z(p, up) for p in O], [z(c.lerp(p, .62), up * .50) for p in O]], [(mix(cc, '#3A2A20', .7), g), (mix(cc, '#FFF0D0', .18), g), (cc, g)], None, z(c, up * .42), cb=(mix(cc, '#6A5442', .10), g))
    # things for the edges only
    for x, y, r_, c in ((2.55, -.55, .26, ('#F7EBD2', '#C98A5A')), (-2.75, 1.75, .24, ('#F9D3C4', '#D9786E')), (2.75, -3.4, .27, ('#F7EBD2', '#C98A5A')), (-2.6, -4.6, .24, ('#F9D3C4', '#D9786E'))): shell_fan(b, S_.down(x, y)[0] + Z * .02, r_, *c, rot=R.uniform(0, 6), S=9)
    for x, y in ((-2.65, .15), (2.45, -1.9), (1.0, -4.3)): shell_spire(b, S_.down(x, y)[0], .40, .13, '#F1E4C9', '#B0784E', rot=R.uniform(0, 6), S=7, whorls=3)
    stones_(b, S_, R, [(-2.8, -.7), (-2.6, -.9), (2.8, .1), (2.65, .35), (2.95, -1.2), (-2.7, 2.9), (-1.9, -3.9), (2.2, -2.9), (3.0, 2.4), (-3.1, -2.2)], ['#EFE4D0', '#8B8A8C', '#C98A76', '#5F6872', '#D9B99A'], r=(.07, .16))
    for i in range(3): fucus(b, S_.down(-3.2 + .1 * i, -2.4 - .2 * i)[0] + Z * .03, -.3 + i * .5, .95, ('olive', 'mustard', 'brown')[i], R, S_, w=.078, lite=True)
    return A(n, [fl, water, rk, b.obj()], ao=.06)


@sight('anemoneRock')
def anemone_rock(n):
    """a broad wet back of rock with room for a crowd on it"""
    R = random.Random(62); gx, gy = 0, .5
    ring_ = lambda x, y: math.hypot((x - gx) / 2.45, (y - gy) / 2.3); scour = lambda x, y: math.exp(-((ring_(x, y) - 1.0) / .16) ** 2); sea = lambda x, y: sm(9.6, 11.2, y + .3 * nz((x, y, 0), .6, 6)); rib = lambda x, y: ripples(x, y, .70, 9, bend=.45, lean=.12)
    def h(x, y): return .10 + .11 * rib(x, y) * (1 - .85 * scour(x, y)) - .14 * scour(x, y) + .06 * nz((x, y, 0), .5, 2) + .12 * sm(5, 8, y) - .5 * sea(x, y)
    def paint(p, q): t = rib(p.x, p.y); s = scour(p.x, p.y); u = .5 + .9 * nz(p, .5, 1); c = mix('#B98654', '#F0CC94', sm(.12, .95, t) * .9 + .3 * (u - .5)); c = mix(c, '#80583E', (1 - sm(.02, .42, t)) * .6); return mix(c, '#5E4638', sm(.05, .8, s) * .85), .18 + .45 * s
    fl = terrain(n + 'f', span(-8, 1.1, -4.4, .60, 4.4, 1.1, 8), span(-8.8, .5, -5.8, .27, -1.4, .7, 2.6, .27, 5.0, .6, 9.4, 1.0, 13.7), h, paint, k=1.4); water = far_sea(n, span(-8, 1.6, 8), span(8.8, .4, 11.2, 1.3, 13.7), h, 10.0)
    k = Clay(n + 'k', 3, warp=.07, wf=.9, k=.30); RC = ['#6A3F36', '#784E3E', '#583632', '#6C4742']
    for (x, y, z, w, d, h_), c, r_ in (((-.75, .85, .22, 2.95, 2.75, 1.42), 0, (.05, .02, .22)), ((.85, .55, .10, 2.75, 3.00, 1.30), 1, (.02, .07, -.20)), ((.35, 1.75, .14, 3.10, 1.75, 1.42), 3, (-.03, -.04, .06)), ((-1.20, -.40, .02, 2.05, 1.95, 1.02), 1, (.07, -.05, -.25)), ((.35, -.75, -.06, 2.50, 1.75, .96), 2, (.08, .03, .12)), ((1.62, 1.35, .02, 1.45, 1.75, 1.05), 0, (0, .12, .30)), ((-1.72, 1.45, .02, 1.30, 1.75, 1.10), 2, (0, -.10, -.10))): k.slab((x, y, z), (w, d, h_), RC[c], r_, rnd=.48)
    boulders_(k, R, [(-1.75, -.95, -.02, .55, .50, .40), (1.45, -1.05, -.04, .62, .50, .38), (2.05, .2, 0, .42, .62, .42), (-2.12, .55, 0, .36, .55, .40)], RC)
    for q, r_, d in (((-1.9, -.6, .4), .30, .07), ((1.9, .1, .4), .32, .07), ((-.4, -1.55, .3), .30, .07), ((1.2, -1.4, .3), .26, .06), ((-.2, .1, .9), .5, .05), ((1.0, 1.0, .9), .5, .05), ((-1.0, 1.2, .9), .45, .05)): k.thumb(q, r_, d, k=.16)
    for a_, b_ in (((-2.2, .2, .35), (-1.4, -.9, .40)), ((1.3, -1.2, .30), (2.2, .2, .35)), ((-.9, 2.5, .5), (.9, 2.6, .5)), ((-.25, -1.5, .3), (.15, .3, .9)), ((.15, .3, .9), (-.10, 1.5, 1.0)), ((-1.9, 1.0, .7), (-.9, 1.75, .95)), ((1.0, .1, .8), (2.0, 1.0, .5))): k.score(a_, b_, .045, .038)
    base = rubbed(dark='#1A1014', pale='#B99480', foot='#241A1C', H=.8, foot_to=.34, seed=6, z0=.05, pale_k=.50, dark_k=.9, wet=.7)
    def wet(P, N, C, G, K_):
        C, G = base(P, N, C, G, K_); m = pn(P, 1.1, 9) + .5 * pn(P, 2.8, 4); C = cmix(C, '#35211F', ns(.05, .55, m) * .55); C = cmix(C, '#8A6450', ns(-.10, -.60, m) * .45)
        side = ns(.90, .70, N[:, 2]) * ns(.20, .30, P[:, 2]) * ns(-.42, -.2, K_); pk = ns(.10, .40, pn(P, 1.5, 12)) * ns(-1.3, -.9, P[:, 1] - 2 * (np.abs(P[:, 0]) > 1.3)); C = cmix(C, '#A8646C', side * pk * .45); return C, np.maximum(G, .60 - .30 * side * pk)
    rk = k.skin(3400, .055, wet, floor=.0, eye=EYES, lump=.024, lf=1.8, fine=.008)
    f2 = Clay(n + 'g', 8, warp=.12, wf=.8, k=.2); boulders_(f2, R, [(-2.9, 5.6, .1, 1.2, .9, .9), (-1.2, 6.5, .2, 1.3, 1.0, 1.15), (.9, 6.2, .1, 1.1, .8, .75), (2.7, 5.7, .15, 1.3, 1.0, 1.05), (4.6, 5.0, .1, 1.3, 1.2, 1.2), (-4.8, 4.6, .1, 1.4, 1.2, 1.1), (.2, 8.0, .2, 1.8, 1.1, 1.2), (3.2, 8.0, .2, 1.8, 1.2, 1.5), (-3.6, 8.2, .2, 2.0, 1.2, 1.5), (-3.9, -.6, 0, .8, .9, .55), (3.9, -2.2, 0, .9, 1.0, .6), (-3.8, -4.6, 0, 1.0, 1.0, .6), (3.7, 2.4, 0, .7, .8, .5)], RC)
    for q in ((-2.9, 4.8, .5), (-1.0, 5.6, .8), (1.0, 5.5, .5), (2.6, 4.8, .7)): f2.thumb(q, .4, .10)
    fr = f2.skin(1100, .085, rubbed(dark='#1E1416', pale='#CDAE98', foot='#2C201E', H=1.2, foot_to=.34, seed=9, crust='#B87684', crust_z=(.35, .8), crust_k=.45, tops=.25), floor=.0, eye=EYES, lump=.05); S_ = Skin([fl, rk, fr]); b = Bag(n + 'b')
    side = lambda p, q: q.z < .82 and .22 < p.z < .75 and q.y < .4 and abs(p.x) < 2.5
    for p, q in pick(rk, R, 13, lambda p, q: q.z < .85 and .24 < p.z < .62 and q.y < .3 and abs(p.x) < 2.45, .44): lichen(b, S_, p, q, R.uniform(.11, .23), (R.choice(['#D98A9C', '#C9708A', '#E8AFAC', '#B98AB0']), .4), R, seg=12, h=.03)
    for i, (p, q) in enumerate(cluster(rk, R, 34, side, .42, .13, 7)): acorn(b, p, q, R.uniform(.08, .12), seg=6) if i % 4 == 0 else b.barnacle(p, q, R.uniform(.05, .10), seg=6)
    for x, y, a, kk in ((-2.35, -.2, 3.3, ['ox', 'brown']), (2.35, -.7, -.3, ['olive', 'mustard']), (-2.1, 2.5, 2.4, ['olive', 'bottle']), (2.2, 2.35, .7, ['ox', 'ox'])): weedy(b, S_, R, x * .93, y * .93, a, 1.05, kk, k=3, w=.09, fan=.36, spread=.8, n=5, lite=True, per=1)
    for i, (x, y) in enumerate(((-1.2, 6.2), (2.7, 5.5), (-2.9, 5.3))): weedy(b, S_, R, x, y, -1.57 + R.uniform(-.2, .2), 1.7, (['olive', 'green'], ['ox', 'mustard'], ['bottle', 'olive'])[i], k=3, w=.13, fan=.28, spread=.9, n=5, lite=True, per=1)
    for p, q in cluster(fr, R, 14, lambda p, q: q.z > .3 and p.z > .4 and p.y > 4 and abs(p.x) < 4, .5, .16, 4): b.barnacle(p, q, R.uniform(.08, .13), seg=6)
    stones_(b, S_, R, [(gx + (2.6 + R.uniform(0, .3)) * math.cos(a), gy + (2.45 + R.uniform(0, .35)) * math.sin(a)) for a in [TAU * i / 9 + R.uniform(-.3, .3) for i in range(9)]], ['#8A4A40', '#C9A48E', '#5E3A3A', '#EADCC6', '#A8706A', '#8B8A8C'], r=(.06, .15))
    shell_fan(b, S_.down(2.4, -3.0)[0] + Z * .02, .27, '#F7EBD2', '#C98A5A', rot=2.0, S=9); shell_spire(b, S_.down(-2.3, -2.8)[0], .44, .14, '#F1E4C9', '#B0784E', rot=.6, S=8, whorls=3); star(b, S_.down(1.3, -3.2)[0], .27, .3, ('#B8482C', '#E87E3E', '#FBD9A8'))
    return A(n, [fl, water, rk, fr, b.obj()], ao=.08)


@sight('scarRock')
def scar_rock(n):
    """a pavement of pale stone, worn level, with weed down in its cracks"""
    R = random.Random(63); T_ = .12; k = Clay(n + 'k', 5, warp=.0, k=.05); RC = ['#D6C7AC', '#CDBDA4', '#DDD0B8', '#C8B69E']
    k.slab((0, .15, T_ - .55), (4.75, 4.85, 1.10), '#D8CAB0', (0, 0, .03), rnd=.13)
    for x, y, w, d, ro in ((-2.15, 1.55, 1.7, 1.5, .35), (2.10, -.55, 1.9, 1.7, -.30), (1.15, 2.25, 1.9, 1.2, .18), (-1.25, -1.95, 1.8, 1.2, .22), (-2.2, -.9, 1.1, 1.0, -.2), (1.5, -2.0, 1.2, 1.0, -.35)): k.slab((x, y, T_ - .53), (w, d, 1.06), R.choice(RC), (0, 0, ro), rnd=.12)
    for x, y, r_ in ((-2.75, -2.65, .85), (2.75, -2.65, .80), (2.95, 1.25, .62), (-2.90, .35, .50), (-2.75, 3.1, .80), (2.75, 3.05, .75), (.35, -2.85, .50), (-.45, 3.20, .55)): k.ball((x, y, .1), (r_, r_ * .9, 1.2), None, 0, k=.16, sub=True)
    L_ = [(-4.6, -.6, -.02, 3.9, 3.6), (-4.7, 3.3, .22, 3.7, 3.7), (4.7, -1.4, .06, 3.9, 3.9), (4.65, 2.7, .28, 3.7, 3.7), (-2.6, -5.0, -.05, 4.2, 4.3), (1.9, -5.1, .02, 4.4, 4.4), (6.0, -5.2, .1, 3.4, 4.0), (-6.4, -5.0, .1, 3.0, 4.2), (-1.8, 4.75, .34, 3.5, 3.0), (2.0, 4.85, .42, 3.7, 3.1)]
    for x, y, z, w, d in L_: k.slab((x, y, z - .5), (w, d, 1.0), R.choice(RC), (R.uniform(-.015, .03), R.uniform(-.02, .02), R.uniform(-.07, .07)), rnd=.15)
    for a_, b_ in (((-4.6, 4.4, .3), (-2.6, 4.9, .4)), ((1.2, 3.8, .4), (2.9, 5.6, .4)), ((-3.8, -4.0, 0), (-1.4, -4.9, 0)), ((1.0, -3.9, 0), (2.4, -5.6, 0)), ((-4.0, -.4, 0), (-2.9, -1.0, 0)), ((3.0, -1.1, .1), (4.4, -.2, .1)), ((3.1, 2.2, .3), (4.2, 3.2, .3))): k.score(a_, b_, .06, .05)
    for x, y, r_ in ((-4.2, 1.35, .6), (4.4, .75, .6), (0, -3.9, .5), (.2, 3.7, .55)): k.ball((x, y, .1), (r_, r_ * .7, 1.0), None, 0, k=.14, sub=True)
    g = Clay(n + 'g', 9, warp=.03, wf=.7, k=.06)
    for x, y, z, w, d in ((-4.6, 7.4, .62, 3.6, 2.7), (-.9, 7.7, .80, 3.7, 2.8), (2.9, 7.6, .70, 3.6, 2.7), (6.4, 6.6, .75, 3.2, 3.6), (-3.0, 10.4, 1.20, 4.4, 3.0), (1.6, 10.6, 1.35, 4.6, 3.0), (6.0, 10.4, 1.30, 4.0, 3.4), (-7.0, 9.6, 1.1, 3.4, 4.0), (-6.9, 5.2, .5, 3.0, 3.0), (6.9, 2.4, .5, 1.8, 4.0), (-6.9, 1.4, .3, 1.8, 3.8)): g.slab((x, y, z - .7), (w, d, 1.4), R.choice(RC), (R.uniform(-.01, .05), R.uniform(-.03, .03), R.uniform(-.08, .08)), rnd=.15)
    base = rubbed(dark='#4A4438', pale='#FBF3E2', foot='#3E4430', H=1.0, foot_to=.30, z0=-.55, seed=7, pale_k=.55, dark_k=.8)
    E = lambda P: np.maximum(np.abs(P[:, 0]) / 2.15, np.maximum((P[:, 1] - .2) / 2.2, (.2 - P[:, 1]) / 2.15))          # below 1 on the clear top
    def pale_(P, N, C, G, K_):
        C, G = base(P, N, C, G, K_); m = pn(P, .8, 3) + .5 * pn(P, 2.3, 5); C = cmix(C, '#EFE4CC', ns(.0, .6, m) * .45); C = cmix(C, '#B9A486', ns(-.05, -.6, m) * .55); v = np.abs(pn(P * np.array([.6, 1.2, .6], np.float32), 1.0, 21)); C = cmix(C, '#FFF8E8', (1 - ns(.0, .05, v)) * .45)
        e = E(P) + .10 * pn(P, 1.6, 2); gr = ns(.98, 1.14, e) * (1 - ns(1.35, 1.75, e)) * ns(-.25, .15, pn(P, 1.9, 8) + .2); C = cmix(C, '#7E9A3E', gr * .85); C = cmix(C, '#5A7030', gr * ns(.1, .5, pn(P, 5, 9)) * .6)
        C = cmix(C, '#8C9A4A', ns(.05, .5, pn(P, 1.1, 14)) * ns(1.5, 1.8, e) * .45); C = cmix(C, '#2A3020', ns(-.05, -.40, P[:, 2]) * .85); return C, G * .8 + .06 + .35 * ns(-.1, -.4, P[:, 2])
    top = k.skin(5200, .062, pale_, floor=-.62, eye=EYES, lump=.016, lf=2.4, fine=.006); flat_zone(top, lambda x, y: sm(2.35, 2.05, abs(x)) * sm(2.55, 2.25, y) * sm(-2.15, -1.85, y), T_, .006)
    far_ = g.skin(1100, .095, rubbed(dark='#4A4438', pale='#FBF3E2', foot='#4A5034', H=1.6, foot_to=.4, z0=-.2, seed=12, tops=.35, moss='#8FA24C', moss_at=.30), floor=-.3, eye=EYES, lump=.035, lf=1.4)
    dk = terrain(n + 'd', span(-8, 2, 8), span(-8.8, 2.2, 13.7), lambda x, y: -.58, lambda p, q: ('#2C3222', .5)); S_ = Skin([top, far_, dk]); b = Bag(n + 'b')
    out = lambda p, m: max(abs(p.x) / 2.15, (p.y - .2) / 2.2, (.2 - p.y) / 2.15) > m
    for i, (p, q) in enumerate(cluster(top, R, 78, lambda p, q: q.z > -.2 and p.z > -.15 and out(p, 1.02) and not out(p, 1.5) and p.y < 3.3, .42, .13, 13)): acorn(b, p, q, R.uniform(.075, .12), seg=6) if i % 3 == 0 else b.barnacle(p, q, R.uniform(.05, .09), seg=6)
    tufts(b, S_, R, pick(top, R, 200, lambda p, q: out(p, 1.0) and not out(p, 1.45) and p.z > -.2 and nz(p, 1.9, 8) > -.10, .09, 14000), ['#6E8E34', '#8FAE3E', '#567A30', '#A9BE50'])
    # weed standing in the cracks
    for x, y, a, l, kk in ((-2.62, .55, 1.4, .9, ['green', 'olive']), (-2.75, 2.75, -.6, 1.1, ['olive', 'mustard']), (2.72, 1.15, 1.8, .9, ['ox', 'brown']), (2.65, -2.45, 2.2, 1.0, ['green', 'bottle']), (-2.6, -2.5, .6, 1.0, ['ox', 'olive']), (.45, -2.78, .1, .8, ['green', 'olive']), (-.6, 3.10, 3.0, .9, ['green', 'mustard']), (2.4, 3.05, 2.8, 1.0, ['olive', 'mustard'])): weedy(b, S_, R, x, y, a, l, kk, k=3, w=.09, fan=.42, spread=.8, n=5, lite=True, per=1, lift=.06)
    for x, y, a in ((-1.6, 6.3, -1.5), (1.7, 6.4, -1.7), (.2, 9.2, -1.57)): weedy(b, S_, R, x, y, a, 1.4, ['olive', 'mustard', 'green'], k=4, w=.12, fan=.25, spread=.9, n=5, lite=True, per=1)
    stones_(b, S_, R, [(-3.4, -1.4), (3.5, -.4), (3.2, 2.2), (-3.5, 2.6), (-1.6, -4.2), (2.2, -4.0), (-3.0, -4.4), (3.6, -4.3)], ['#B98A7A', '#8B8A8C', '#F0E6D2', '#5F6872'], r=(.08, .17)); limpet(b, *S_.down(-3.1, -.9), .20, R); limpet(b, *S_.down(3.2, -1.9), .22, R); limpet(b, *S_.down(1.3, 4.3), .20, R)
    return A(n, [top, far_, dk, b.obj()], ao=.07)


# ---------------------------------------------------------------- the pool in winter
OC = Vector((0, .4, 0))          # the middle of the opening
def oval(a, k=1.0, z=0.0):
    """the edge of the ice: never inside 1.8 x 1.6, a little wider where the stones give way"""
    w = 1 + .018 + .012 * math.sin(3 * a + .7) + .006 * math.sin(7 * a + 2); return Vector((OC.x + 1.8 * k * w * math.cos(a), OC.y + 1.6 * k * w * math.sin(a), z))
def rho(P):
    x, y = (P[:, 0] - OC.x) / 1.8, (P[:, 1] - OC.y) / 1.6; a = np.arctan2(y, x); return np.hypot(x, y) / (1.018 + .012 * np.sin(3 * a + .7) + .006 * np.sin(7 * a + 2))


@sight('icePool')
def ice_pool(n):
    """dark stones white with frost round a pool, snow blown into the corners"""
    R = random.Random(64); RC = ['#38405A', '#465068', '#2E364A', '#54586A', '#40465C']; LIP, FL = .10, -.50
    k = Clay(n + 'k', 3, warp=.0, k=.07); m = 15
    for i in range(m):
        a = TAU * (i + R.uniform(-.22, .22)) / m; r_ = R.uniform(.46, .66); q = oval(a, 1.20 + R.uniform(-.02, .10)); k.ball((q.x, q.y, R.uniform(-.12, .02)), (r_ * R.uniform(.95, 1.25), r_, R.uniform(.44, .62)), R.choice(RC), a + 1.57 + R.uniform(-.4, .4))
        q = oval(a + .2, 1.10); k.ball((q.x, q.y, -.28), (.42, .42, .42), R.choice(RC), 0)
    boulders_(k, R, [(-2.95, 1.7, .15, .85, .80, .72), (-3.0, -.3, .1, .75, .95, .62), (3.0, 1.2, .1, .80, .90, .80), (3.05, -.7, .1, .80, .80, .58), (-2.5, -2.0, .0, .80, .70, .50), (2.4, -2.2, .0, .85, .70, .52), (-.8, -2.35, -.1, .95, .60, .46), (.9, -2.45, -.1, .90, .62, .42), (-1.7, 3.05, .15, .90, .72, .80), (-.2, 3.25, .15, .85, .66, .68), (1.3, 3.1, .15, .90, .70, .86), (2.6, 2.7, .1, .75, .70, .66), (0, -3.7, -.15, 1.3, .8, .5), (-2.0, -3.6, -.1, 1.0, .8, .55), (2.0, -3.7, -.1, 1.1, .8, .5)], RC)
    k.plane(lambda P: (rho(P) - 1.0) * 1.65, (-1.9, -1.3, -2), (1.9, 2.1, 3), k=.05)                                   # the opening
    k.plane(lambda P: LIP + .62 * ns(.02, 1.5, (rho(P) - 1.03) * 1.7) * 1.7 - P[:, 2], (-3.9, -3.9, -1), (3.9, 3.9, 3), k=.05)       # no stone stands higher than this near the ice
    for q in ((-2.6, 1.2, .7), (2.6, .9, .7), (-1.5, 2.6, .8), (1.2, 2.7, .8), (-2.3, -1.6, .4), (2.2, -1.9, .4)): k.thumb(q, .26, .06)
    base = rubbed(dark='#141824', pale='#AEBBCB', foot='#20283A', H=1.0, foot_to=.2, z0=-.1, seed=4, pale_k=.45, dark_k=.8)
    def rime(at_, k_, ek=.75):
        def f(P, N, C, G, K_): C, G = base(P, N, C, G, K_); t = ns(at_, at_ + .34, N[:, 2] + .42 * pn(P, 1.7, 5) + .20 * pn(P, 6, 2)) * ns(.0, .14, P[:, 2]); C = cmix(C, '#CFDEEC', t * k_); e_ = ns(.12, .40, K_) * ns(.02, .10, P[:, 2]); return cmix(C, '#F2F8FF', e_ * ek), G + (.12 - G) * np.maximum(t, e_) * .7
        return f
    rk = k.skin(3950, .052, rime(.86, .74), floor=FL - .08, eye=EYES, lump=.024, lf=2.0)
    f2 = Clay(n + 'g', 8, warp=.12, wf=.8, k=.16); boulders_(f2, R, [(-3.6, 4.3, .4, 1.5, 1.1, 1.05), (-1.3, 4.9, .5, 1.5, 1.1, 1.20), (1.2, 4.8, .45, 1.4, 1.0, 1.05), (3.5, 4.3, .4, 1.5, 1.2, 1.25), (-4.4, 1.7, .3, 1.1, 1.3, .95), (4.5, 1.2, .3, 1.1, 1.4, 1.0), (-4.3, -1.6, .1, 1.0, 1.3, .7), (4.3, -2.0, .1, 1.0, 1.3, .75), (-2.6, 7.2, .8, 2.0, 1.3, 1.7), (.6, 7.5, .9, 2.0, 1.4, 1.75), (3.9, 7.1, .8, 2.0, 1.4, 1.8), (-6.4, 6.0, .6, 2.0, 2.0, 1.6), (6.6, 5.4, .6, 1.8, 2.0, 1.6), (-1.8, 10.4, 1.2, 3.0, 1.6, 2.3), (2.8, 10.6, 1.2, 3.2, 1.6, 2.4), (-6.5, 10, 1, 2.6, 1.8, 2.2), (7, 10, 1, 2.4, 1.8, 2.2), (-3.4, -4.6, 0, 1.2, 1.2, .6), (3.4, -4.8, 0, 1.3, 1.2, .6), (0, -5.4, -.35, 1.7, 1.1, .5), (-1.8, -6.8, -.1, 1.6, 1.2, .5), (1.9, -7.0, -.1, 1.7, 1.2, .5), (5.6, -4.5, 0, 1.4, 2.4, .7), (-5.8, -4.2, 0, 1.4, 2.4, .7), (5.0, -7.6, 0, 1.6, 1.4, .6), (-4.8, -7.6, 0, 1.6, 1.4, .6)], RC)
    base = rubbed(dark='#141824', pale='#AEBBCB', foot='#20283A', H=1.0, foot_to=.2, z0=-.1, seed=6, pale_k=.05, dark_k=.8); fr = f2.skin(1250, .09, rime(.92, .85, .0), floor=-.05, eye=EYES, lump=.05)
    # snow: heaped where the wind left it, thickest in the corners of the picture
    s_ = Clay(n + 's', 2, warp=.07, wf=1.2, k=.34); SN = [(-3.0, -2.9, .20, 1.05, .85, .42), (-3.7, -3.6, .3, 1.3, 1.1, .5), (3.1, -3.0, .20, 1.10, .80, .40), (3.8, -3.8, .3, 1.3, 1.1, .5), (-3.0, 3.35, .72, 1.05, .70, .50), (-3.9, 3.0, .8, 1.0, .9, .6), (3.15, 3.25, .72, 1.0, .72, .52), (4.0, 2.8, .8, 1.0, .9, .6), (.15, 3.95, .78, 1.0, .50, .36), (-1.5, 5.4, 1.60, 1.0, .55, .32), (1.3, 5.2, 1.42, .85, .50, .28), (3.4, 4.7, 1.55, .95, .60, .32), (-3.7, 4.7, 1.38, .95, .60, .30), (-2.6, 7.8, 2.45, 1.3, .8, .40), (.7, 8.2, 2.55, 1.3, .8, .40), (4.0, 7.7, 2.5, 1.3, .8, .40), (0, 11.6, 3.2, 5.5, 1.6, .7), (0, -6.0, .10, 3.2, 1.3, .55), (0, -8.2, .1, 6, 1.4, .7), (-.2, -4.55, .10, 1.2, .55, .30)]
    for x, y, z, rx, ry, rz in SN: s_.ball((x, y, z), (rx, ry, rz), '#F4F8FC', R.uniform(-.3, .3))
    def snow(P, N, C, G, K_): C = cmix(C, '#B4CBE2', ns(.75, .15, N[:, 2]) * .75); C = cmix(C, '#C6D8EA', ns(-.05, -.35, K_) * .7); return cmix(C, '#FFFFFF', ns(.1, .4, K_) * .6), G * 0 + .22
    sn = s_.skin(1650, .07, snow, floor=-.1, eye=EYES, lump=.03, lf=1.6)
    # the floor of the pool, and what is keeping still down there
    def paint(p, q): u = .5 + .9 * nz(p, 1.0, 2) + .3 * nz(p, 3.5, 4); d = math.hypot(p.x / 1.8, (p.y - .4) / 1.6); return mix(mix('#4E6A66', '#C2B48C', sm(.1, 1.0, u)), '#22343C', sm(.55, 1.05, d) * .85), .45
    ff = terrain(n + 'f', span(-2.2, .24, 2.2), span(-1.6, .24, 2.4), lambda x, y: FL + .02 * nz((x, y, 0), 1.6, 3), paint, lambda x, y: .05 * ripples(x, y, .5, 5), k=1.4)
    un = terrain(n + 'u', span(-8, 2, 8), span(-8.8, 1.9, 13.7), lambda x, y: -.62 + .55 * sm(2.6, 3.6, math.hypot(x, y - .4)), lambda p, q: ('#1E2634', .3)); S_ = Skin([ff, rk, fr, sn]); b = Bag(n + 'b')
    star(b, S_.down(-.62, .15)[0] + Z * .01, .36, .35, ('#B0281E', '#E2452E', '#FBC7A0'), fat=.38)
    for x, y, a, l in ((.75, 1.25, -2.2, .85), (.95, 1.15, -1.5, .75), (.60, 1.30, 2.9, .7)): weedy(b, S_, R, x, y, a, l, ['green', 'green', 'bottle'], k=4, w=.075, fan=.45, spread=.7, n=6, lite=True, per=1, lift=.06)
    lettuce(b, S_, -1.0, 1.1, .30, R, GREEN[1], seg=22); lettuce(b, S_, -.62, 1.42, .22, R, GREEN[0], seg=18)
    shell_fan(b, S_.down(.62, -.22)[0] + Z * .03, .30, '#FBD0CC', '#E8788E', rot=1.9, S=13, tilt=.10); bloom(b, *S_.down(-.05, .95), .16, '#7A3E66', '#C46A94', '#F6CBD6', k=8)
    for x, y, r_, c in ((.15, .1, .12, '#E9DDC6'), (.32, .22, .09, '#8E9AA6'), (-1.15, .35, .13, '#7E8A92'), (-1.0, -.25, .11, '#E2C9B6'), (1.25, .35, .14, '#D8C8B0'), (1.1, .15, .09, '#A2685E'), (-.2, -.6, .10, '#C9B79C'), (.1, 1.55, .12, '#9AA6AE'), (-.45, -.70, .08, '#EFE6D6'), (1.35, .75, .10, '#6E7A84')): bead(b, S_.down(x, y)[0], Z, r_, (c, .55), h=.6, seg=7, sq=R.uniform(.65, 1))
    # weed frozen stiff: it stands the way the last wave left it
    def stiff(x, y, a, m_, l, c):
        g = S_.down(x, y)[0]
        for i in range(m_):
            aa = a + (i - (m_ - 1) / 2) * .42 + R.uniform(-.1, .1); L2 = l * R.uniform(.7, 1.1); d = pol(1, aa); e = [g - Z * .04, g + d * L2 * .35 + Z * L2 * .24, g + d * L2 * .72 + Z * L2 * .34, g + d * L2 + Z * L2 * R.uniform(.22, .44)]; w = .085
            frond(b, e, [w * .7, w, w * .95, w * .8], grad([c[0], mix(c[1], '#C8DCE8', .25), mix(c[2], '#E4F0F8', .62), '#F6FBFF'], .25), per=1, lite=True, edge=0, rib=.2)
            for s2 in (-1, 1): q = e[3]; t = (e[3] - e[2]).normalized(); sd = t.cross(Z).normalized(); frond(b, [q - t * .04, q + t * .12 + sd * s2 * .09, q + t * .22 + sd * s2 * .15], [w * .6, w * .7, w * .6], grad(['#D4E4EE', '#FAFDFF'], .25), per=1, lite=True, edge=0, rib=.1)
    for x, y, a, m_, l, c in ((-2.35, .75, 2.9, 3, .75, WEED['olive']), (2.38, .05, .2, 3, .75, WEED['ox']), (1.95, 2.15, .8, 3, .75, WEED['olive']), (-1.95, -1.35, 3.8, 3, .7, WEED['mustard']), (1.65, -1.6, -.6, 3, .7, WEED['olive'])): stiff(x, y, a, m_, l, c)
    return A(n, [rk, fr, sn, ff, un, b.obj()], ao=.08)


# ================================================================ props
@sight('iceLid')
def ice_lid(n):
    """the ice off that pool, cracked in six. Panes lie where they froze: top at .10, underside at .01"""
    R = random.Random(65); T_, D = .10, .09; S_ = [Vector(p) for p in ((-1.02, 1.00, 0), (.52, 1.22, 0), (1.22, .42, 0), (-.18, .28, 0), (-1.05, -.42, 0), (.62, -.55, 0))]; edge = [oval(TAU * i / 72, .992) for i in range(72)]
    wander = lambda p: p + Vector((nz(p, 2.3, 1) * .16 + nz(p, 6.5, 2) * .045, nz(p, 2.3, 5) * .16 + nz(p, 6.5, 7) * .045, 0)) * sm(1.0, .78, rho(np.array([tuple(p)]))[0]); parts = {}
    bags = []; polys = []
    for i, p in enumerate(S_):       # the oval cut by the lines half way between the seeds
        P = list(edge)
        for j, q in enumerate(S_):
            if j == i: continue
            m, d = (p + q) / 2, (q - p).normalized(); N = []
            for a, c in zip(P, P[1:] + P[:1]):
                s, t = (a - m).dot(d), (c - m).dot(d)
                if s <= 0: N.append(a)
                if s * t < 0: N.append(a.lerp(c, s / (s - t)))
            P = N
        Q = []
        for a, c in zip(P, P[1:] + P[:1]): m = max(1, round((c - a).length / .19)); Q += [a.lerp(c, k / m) for k in range(m)]
        while True:       # two points almost on top of each other fold the bevel over: keep the sharper corner of the two
            bend = lambda j: (Q[j] - Q[j - 1]).angle(Q[(j + 1) % len(Q)] - Q[j], 0); near = [j for j in range(len(Q)) if (Q[j] - Q[j - 1]).length < .08]
            if not near: break
            j = near[0]; Q.pop(j if bend(j) < bend(j - 1) else j - 1)
        Q = [wander(q) for q in Q]; c = sum(Q, Vector()) / len(Q); polys.append((c, Q))
    r_ = lambda p: float(rho(np.array([tuple(p)], np.float32))[0])
    for i, (c, Q) in enumerate(polys):
        b = Bag(f'{n}{i}'); m = len(Q); inn = []
        for j, q in enumerate(Q): t = (Q[(j + 1) % m] - Q[j - 1]).normalized(); inn.append(Vector((-t.y, t.x, 0)))      # points into the pane
        def col(p, k):
            e = sm(.80, 1.02, r_(p) + .06 * nz(p, 4, 3)); q = mix('#A9CDE2', '#D3E7F1', .5 + .7 * nz(p, 1.4, i)); return mix(mix(q, '#FFFFFF', e * .85), '#F2FAFD', k), .85 - .5 * max(e, k * .5)
        ring_ = lambda d, z: [Vector((q.x + w.x * d, q.y + w.y * d, z)) for q, w in zip(Q, inn)]; sc = lambda k, d=.03: [Vector((c.x + (q.x + w.x * d - c.x) * k, c.y + (q.y + w.y * d - c.y) * k, T_)) for q, w in zip(Q, inn)]
        b.loft([ring_(.030, T_ - D), ring_(.008, T_ - D * .55), ring_(.009, T_ - .018), ring_(.030, T_)], [('#7FB0CC', .7), ('#A4CCE0', .8), ('#D6EAF3', .8), ('#F4FBFE', .5)], Vector((c.x, c.y, T_ - D)), None, ca=('#8AB8D2', .7))
        R0 = ring_(.030, T_); R1, R2, R3 = sc(.86), sc(.60), sc(.30); b.loft([R0, R1, R2, R3], [[col(p, .75) for p in R0], [col(p, .10) for p in R1], [col(p, 0) for p in R2], [col(p, 0) for p in R3]], None, Vector((c.x, c.y, T_)), cb=col(c, 0))
        inside = lambda p, mar=.05: sum((u_.y > p.y) != (v_.y > p.y) and p.x < u_.x + (v_.x - u_.x) * (p.y - u_.y) / (v_.y - u_.y) for u_, v_ in zip(Q, Q[1:] + Q[:1])) % 2 == 1 and min((p - q).length for q in Q) > mar
        # frost ferns growing in from the rim, bubbles caught under the surface
        fr = Bag(f'{n}{i}f'); lift = lambda q, h: Vector((q.x, q.y, T_ + h)); wh = lambda t: (mix('#FFFFFF', '#EAF5FB', t), .2)
        for a in [TAU * (k + R.uniform(-.2, .2)) / 26 for k in range(26)]:
            p = oval(a, .965)
            if not inside(p, .03): continue
            d = (OC - p).normalized(); d = pol(1, math.atan2(d.y, d.x) + R.uniform(-.45, .45)); sd = Vector((-d.y, d.x, 0)); l = R.uniform(.42, .72); bow = R.uniform(-.45, .45); w = lambda t: p + (d + sd * bow * t * .5) * l * t; ts = [t for t in (.0, .16, .32, .48, .64, .80, 1.0) if inside(w(t), .02)]
            for t, u in zip(ts, ts[1:]): h1, h2 = sd * .017 * (1 - .75 * t), sd * .017 * (1 - .75 * u); fr.add([lift(w(t) - h1, .006), lift(w(t) + h1, .006), lift(w(u) + h2, .006), lift(w(u) - h2, .006)], [(0, 3, 2, 1)], [wh(t), wh(t), wh(u), wh(u)])
            for t in ts[1:-1]:
                for s2 in (-1, 1):
                    L2 = l * .36 * (1 - .75 * t) * R.uniform(.8, 1.15); e = (d * .70 + sd * s2 * .72).normalized(); o = w(t); v_ = Vector((-e.y, e.x, 0)) * .022
                    if inside(o + e * L2, .02): fr.add([lift(o, .007), lift(o + e * L2 * .55 + v_, .007), lift(o + e * L2, .007), lift(o + e * L2 * .55 - v_, .007)], [(0, 3, 2, 1)], [wh(t)] * 4)
        for _ in range(4):
            q = c + pol(R.uniform(.08, .42), R.uniform(0, TAU))
            if inside(q, .1): fr.dome(lift(q, .001), Z, R.uniform(.018, .04), .004, ('#F6FCFF', .8), seg=6, sink=.0)
        if fr.V: fo = fr.obj(); NOAO.add(fo.name)
        parts[f'pane{i + 1}'] = (at(c.x, c.y, T_ - D / 2), [b.obj()] + ([fo] if fr.V else [])); print(f'PANE {i + 1} game center x {c.x:.3f} y {T_ - D / 2:.3f} z {-c.y:.3f}')
    return A(n, parts, ao=.006)


# ---------------------------------------------------------------- home scars
def bump(a, a0, w): d = (a - a0 + math.pi) % TAU - math.pi; return math.exp(-(d / w) ** 2)
def scar_line(k, a):
    """how far a limpet of this outline reaches at angle a (0 is to the right, a quarter turn is away from the player)"""
    if k == 'A': return .475 * (1 + .010 * math.sin(3 * a + 1) + .012 * math.sin(5 * a + .4) + .012 * math.sin(2 * a))
    if k == 'B': c, s = math.cos(a), math.sin(a); r = 1 / math.sqrt((c / .515) ** 2 + (s / (.435 - .060 * c)) ** 2); return r * (1 + .010 * math.sin(4 * a)) - .150 * bump(a, -.95, .30)
    if k == 'C': c, s = abs(math.cos(a)), abs(math.sin(a)); r = 1 / ((c / .55) ** 2.3 + (s / .33) ** 2.3) ** (1 / 2.3); d = abs((a - .72 + math.pi) % TAU - math.pi); return r * (1 + .012 * math.sin(3 * a + 2)) + .185 * math.exp(-(d / .26) ** 1.15)
def shape(k, seg, m=1.0, z=0.0, off=(0, 0)):
    """ring of the outline, moved out or in by scaling"""
    return [pol(scar_line(k, TAU * j / seg) * m, TAU * j / seg, z) + Vector((off[0], off[1], 0)) for j in range(seg)]


@sight('scarA', 'scarB', 'scarC')
def scar(n):
    """where a limpet has sat for years: a raised lip, a clean dark ring ground to fit, a pale worn middle"""
    k = n[-1]; R = random.Random(n); b = Bag(n); S = 44; w = [R.uniform(-1, 1) for _ in range(S)]; w = [(w[j - 1] + 2 * w[j] + w[(j + 1) % S]) / 4 for j in range(S)]; rk = '#D8CAB0'
    def ring_(d, z, wob): return [pol(scar_line(k, TAU * j / S) + d + wob * w[j], TAU * j / S, z * (1 + .25 * w[j]) if z > .03 else z) for j in range(S)]
    moss = [sm(-.1, .45, nz((math.cos(TAU * j / S), math.sin(TAU * j / S), 0), 1.3, ord(k))) for j in range(S)]
    b.loft([ring_(.112, -.012, .035), ring_(.080, .022, .028), ring_(.048, .050, .015), ring_(.026, .046, .006), ring_(.004, .014, 0), ring_(-.052, .009, 0), ring_(-.075, .016, .004), ring_(-.105, .024, .01), ring_(-.24, .020, .02)],
           [[(mix(rk, '#7E9A3E', .8 * q), .12) for q in moss], [(mix(rk, '#86A048', .75 * q), .12) for q in moss], [(mix('#F0E6D0', '#A8B868', .35 * q), .15) for q in moss], ('#EADFC8', .2), ('#4A3C38', .45), ('#5A4A42', .45), ('#7E6C5C', .35), ('#B8A68C', .2), ('#C4B498', .15)], None, Vector((0, 0, .018)), cb=('#BBAA8E', .15))
    for a in ((.5, 2.2, 2.5, 4.6), (1.9, 3.3, 5.6), (2.4, 4.4, 5.3))['ABC'.index(k)]: p = pol(scar_line(k, a) + .088, a, .015); b.barnacle(p, pol(.35, a, 1), R.uniform(.040, .058), seg=6)
    return A(n, [b.obj()], ao=.012)


@sight('limpetB')
def limpet_b(n):
    """an old ribbed limpet that fits scar B and nothing else: its rim carries the same dent"""
    R = random.Random(66); b = Bag(n); S = 48; H = .62; top_ = Vector((-.05, .03, H)); ph = [R.uniform(.75, 1.25) for _ in range(S)]; c1, c2 = '#6E5A48', '#D9C6A0'
    def ring_(m, z, ribs):
        out = []
        for j in range(S): a = TAU * j / S; r = scar_line('B', a); s = .475 * (1 + .02 * math.sin(2 * a)); q = s + (r - s) * min(1, m * 1.15); k = 1 + ribs * (.055 if j % 2 else -.045) * ph[j] * (1 - .5 * m) * (m < .995); p = pol(q * m * k, a, 0); t = (1 - m) ** 1.0; out.append(Vector((p.x + top_.x * t, p.y + top_.y * t, z + (.014 * ph[j] if j % 2 and m < .99 else 0) * ribs)))
        return out
    Rn = [(1.0, .0), (.985, .040), (.90, .115), (.76, .225), (.60, .345), (.43, .465), (.26, .562), (.12, .608)]; C = []
    for i, (m, z) in enumerate(Rn):
        g = .5 + .5 * math.sin(i * 2.4 + 1); C.append([(mix(mix(mix(c1, c2, .68 if j % 2 else .10), '#8E6A4A', .30 * g), '#F2E8D2', sm(.35, .05, m) * .75), .28) for j in range(S)])
    b.loft([ring_(m, z, 1) for m, z in Rn], C, None, top_, cb=('#F4EBD8', .3))
    inn = [(.12, .555), (.42, .42), (.72, .215), (.93, .045), (1.0, .0)]; b.loft([ring_(m, z, 0) for m, z in inn], [('#6A4634', .7), ('#A87E60', .7), ('#DCE2E4', .75), ('#EDE6D4', .7), ('#8E7458', .4)], ring_(.0, .575, 0)[0], None, ca=('#5A3A2C', .7))
    for a, m in ((2.3, .62), (2.6, .55), (2.15, .50)): j = int(a / TAU * S); p = ring_(m, .62 * (1 - m) * .86, 1)[j]; b.barnacle(p, pol(1, a, .9), .045, seg=6)
    return A(n, [b.obj()], ao=.02)


# ---------------------------------------------------------------- the mermaid's purse
@sight('eggCase')
def egg_case(n):
    """a catshark's egg case held up to the light: it stands upright in the picture plane, broad side to the player, middle at the origin"""
    R = random.Random(67); b = Bag(n + 's'); S = 44; V_ = lambda x, z, y=0: Vector((x, y, z))
    def out(j):
        a = TAU * j / S; c, s = math.cos(a), math.sin(a); x = math.copysign(abs(c) ** .42, c) * .5; z = math.copysign(abs(s) ** .36, s) * 1.12; x *= 1.06 - .21 * math.exp(-(z / .55) ** 2) + .02 * math.sin(z * 5 + 1); cn = sm(.72, 1.12, abs(z)) * sm(.18, .5, abs(x)); return x * (1 + .05 * cn), z * (1 + .075 * cn) - .045 * math.copysign(1, z) * (1 - cn) * sm(.9, 1.1, abs(z))
    P = [out(j) for j in range(S)]
    def ring_(k, y, e=0): return [V_(x * k - (.0 if not e else e * math.copysign(1, x) * (abs(x) > .3)), z * (k + (1 - k) * .45), y) for x, z in P]
    def cc(k):
        o = []
        for x, z in P: st = .5 + .5 * math.sin(x * k * 38 + 1.5 * math.sin(z * 2.2)); q = mix(mix('#8E5628', '#B87C3A', (1 - k) * 1.1), '#6E3C18', .5 * st * k); o.append((mix(q, '#4A260F', .62 * sm(.72, 1.0, k) + .35 * sm(.8, 1.15, abs(z * k))), .62))
        return o
    rim = ('#482410', .6); f = [(.985, -.052, rim), (.915, -.075, None), (.86, -.098, None), (.66, -.185, None), (.36, -.235, None)]
    half = lambda s: ([ring_(k, y * s) for k, y, c in f], [c or cc(k) for k, y, c in f])
    r1, c1 = half(1); r2, c2 = half(-1); mid = [ring_(1.03, 0)]
    # from the back centre round the stiff keel to the front centre
    b.loft((r2[::-1] + mid + r1), c2[::-1] + [('#6A3818', .6)] + c1, V_(0, 0, .245), V_(0, 0, -.245), ca=('#BE8240', .62), cb=('#BE8240', .62))
    for y_, m in ((1, 7), (-1, 4)):       # the grain of the horn, running from end to end
        for i in range(m):
            u = (i - (m - 1) / 2) / ((m - 1) / 2) * .74; L2 = [V_(u * .5 * (1.02 - .20 * math.exp(-(z / .55) ** 2)) + .012 * math.sin(z * 4 + i), z, -y_ * (.012 + .225 * (1 - (abs(u) / 1.02) ** 2.6) ** .6 * (1 - (abs(z) / 1.12) ** 3.4) ** .6)) for z in (-.98, -.78, -.42, 0, .42, .78, .98)]; b.tube(L2, [.004, .016, .021, .022, .021, .016, .004], ('#84491C', .6), seg=3, per=1, up=(0, -1, 0))
    # tendrils: each corner runs out into a string that has let go of its weed and curled up
    for sx, sz, L_, tw, r0 in ((-1, 1, 1.0, 1, .17), (1, 1, 1.15, 1, .22), (-1, -1, 1.1, 1, .21), (1, -1, .95, 1, .16)):
        p = V_(sx * .505, sz * 1.12); d = V_(sx * .30, sz * 1.0).normalized(); sd = V_(sx, -sz * .1); q = [p - d * .22 - sd * .03, p + d * .06 + sd * .010, p + d * .24 + sd * .06]; c = q[-1] + sd * r0 * .9 + d * .06; m = 13
        for i in range(m): t = i / (m - 1); a = math.pi - (t * TAU * 1.55 + .15); rr = r0 * (1 - .62 * t); q.append(c + (sd * math.cos(a) + d * math.sin(a) * 1.05) * rr + V_(0, 0, -.05 * t - .03 * math.sin(t * 6)))
        b.tube(q, [.085, .098, .068] + [.054 - .034 * i / (m - 1) for i in range(m)], lambda t: (mix('#5E3214', '#B87830', sm(.0, .9, t)), .6), seg=5, per=1, up=(0, -1, 0), tip=.6)
    sk = b.obj(); NOAO.add(sk.name)
    # the pup: head down, back along the outside, tail round toward the yolk
    e = Bag(n + 'e'); path = [(-.290, .140), (-.275, .300), (-.185, .520), (-.030, .660), (.110, .600), (.185, .400), (.170, .150), (.190, -.080), (.180, -.280), (.110, -.440)]; rad = [.040, .120, .140, .135, .118, .098, .074, .054, .040, .020]
    skin_ = lambda t: (mix(mix('#F0D6B4', '#7E4E34', sm(.35, .75, .5 + .5 * math.sin(t * 34 + .8))), '#F6E2C4', .1), .5)
    e.tube([V_(x, z) for x, z in path], rad, skin_, seg=9, per=3, flat=1.0, up=(0, -1, 0), tip=.9)
    def fin_(p, a, c, tip, y=0, col='#A8765A'):       # a leaf of clay between two points on the body and a tip
        p, a, c, tip = [V_(*q) for q in (p, a, c, tip)]; V = [a + Y * -.018, c + Y * -.018, tip + Y * -.008, a + Y * .018, c + Y * .018, tip + Y * .008]
        if (V[1] - V[0]).cross(V[2] - V[0]).y > 0: F = [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]
        else: F = [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
        e.add([v + V_(0, 0, y) for v in V], F, [('#8A5A40', .5), ('#8A5A40', .5), (mix(col, '#F4DCC0', .3), .5)] * 2)
    fin_((0, 0), (.225, .380), (.215, .170), (.400, .150)); fin_((0, 0), (.200, .060), (.205, -.080), (.360, -.110)); fin_((0, 0), (.195, -.210), (.100, -.450), (.335, -.400)); fin_((0, 0), (.170, -.330), (.095, -.460), (.010, -.300))
    fin_((0, 0), (-.265, .440), (-.150, .600), (-.420, .690)); fin_((0, 0), (-.130, .520), (-.010, .560), (-.050, .330), -.07); fin_((0, 0), (.115, .290), (.115, .150), (.010, .130))
    bead(e, V_(-.272, .290, -.092), (-.2, -1, 0), .052, (BLACK, 1.0), h=.9, seg=8); e.dome(V_(-.284, .310, -.138), (0, -1, 0), .015, .008, (WHITE, 1.0), seg=5)
    for t in (0, 1, 2): x, z = (-.215 + .034 * t, .440 + .040 * t); e.tube([V_(x - .024, z + .030, -.128), V_(x + .022, z - .026, -.130)], [.010, .010], ('#6A3E2C', .4), seg=3, per=1)
    yk = V_(-.085, -.560); u, v, w_ = X, Z, -Y
    ell_ = lambda k, y: [yk + V_(math.cos(-TAU * j / 14) * .262 * k * (1 + .02 * math.sin(3 * j)), math.sin(-TAU * j / 14) * .285 * k, y) for j in range(14)]
    e.loft([ell_(.45, .150), ell_(.82, .100), ell_(1.0, 0), ell_(.82, -.100), ell_(.45, -.150)], [('#D98A22', .7), ('#E09A2C', .7), ('#EDAE3C', .75), ('#F6C250', .8), ('#FBD676', .85)], yk + V_(0, 0, .170), yk + V_(0, 0, -.170), ca=('#D98A22', .7), cb=('#FDE09A', .85))
    e.tube([V_(-.055, .560, -.02), V_(.010, .380, -.03), V_(-.030, .160, -.03), V_(.015, -.060, -.03), V_(-.060, -.300, -.03)], [.042, .034, .032, .034, .050], lambda t: (mix('#E8A08A', '#F0B45A', t), .6), seg=6, per=3, up=(0, -1, 0))
    for a in (.6, 1.5, 2.5): e.tube([yk + V_(-.01, .26, -.05), yk + V_(math.cos(a) * .12, .10, -.150), yk + V_(math.cos(a) * .20, -.06, -.115)], [.013, .011, .006], ('#C4532E', .6), seg=3, per=2, up=(0, -1, 0))
    return A(n, {'skin': (None, [sk]), 'embryo': ((0, 0, 0), [e.obj()])}, ao=.015)


# ---------------------------------------------------------------- the net
NET = {'o': ('#D9541E', '#F79A4E'), 'b': ('#1E5C84', '#69B4D4')}
def cordage_end(b, pts, r, c):
    p = pts[-1]; t = (pts[-1] - pts[-2]).normalized()
    for k in range(3): e = (t + pol(.5, k * 2.09 + 1, .05)).normalized(); b.tube([p - t * r * .4, p + e * r * 1.6, p + e * r * 3.0 - Z * r * .4], [r * .5, r * .42, r * .2], (c[1], .1), seg=3, per=1)
LOOPS = [('o', -.62, .36), ('b', 2.62, .33), ('o', 1.28, .34), ('b', -1.95, .35), ('o', .30, .31)]       # colour, way out (radians, y away from the player), half width
@sight('netTangle')
def net_tangle(n):
    """a scrap of trawl net with something under it: five loops cross over the middle, one on another, each held only by its own weight"""
    R = random.Random(68); b = Bag(n + 'n'); inn = lambda p: math.hypot(p.x / .76, p.y / .62); far = lambda p: math.hypot(p.x / 1.72, p.y / 1.52) * (1 + .22 * nz((math.atan2(p.y, p.x) * 1.2, 0, 0), 1.0, 4) + .10 * nz(p, 1.6, 2)); g = .49
    node = {}
    def N(i, j):
        if (i, j) not in node: x, y = (i + j) * g * .70, (i - j) * g * .62; q = Vector((x, y, 0)); q += Vector((nz(q, 1.1, 1), nz(q, 1.1, 6), 0)) * .20 + pol(R.uniform(0, .035), R.uniform(0, 6)); r = inn(q); q = q * (1 + .55 * max(0, 1.15 - r)) if 0 < r < 1.15 else q; node[i, j] = Vector((q.x, q.y, .045 + .03 * max(0, nz(q, 2.2, 3))))
        return node[i, j]
    ok = lambda p: inn(p) > 1.06 and far(p) < 1.0
    for i in range(-7, 8):
        for j in range(-7, 8):
            p = N(i, j)
            if not ok(p): continue
            blue = p.x * .6 - p.y > .62; c = NET['b' if blue else 'o']; k = 0
            for d in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                q = N(i + d[0], j + d[1]); full = ok(q)
                if full and (d in ((-1, 0), (0, -1))): k += 1; continue
                if not full: q = p.lerp(q, R.uniform(.25, .6)); q.z = .03
                if inn(q) < 1.0: continue
                m = (p + q) / 2 + pol(R.uniform(0, .04), R.uniform(0, 6)) - Z * .012; k += 1; b.tube([p, m, q], [.036, .032, .036 if full else .018], lambda t, c=c: (mix(c[0], c[1], .45 + .3 * math.sin(t * 20)), .2), seg=3, per=1, caps=(0, 0 if full else 1))
            if k > 1: b.dome(p + Z * .012, Z, .068, .044, (mix(c[0], c[1], .55), .2), seg=5, sink=.04, top=(mix(c[1], '#FFFFFF', .15), .2))
    cork(b, Vector((-1.36, -.70, .14)), .17, '#F2C94A', rot=.5); parts = {'scrap': (None, [b.obj()])}
    for i, (c, a, w) in enumerate(LOOPS):
        d, s = pol(1, a), pol(1, a + math.pi / 2); z = .80 + .105 * i; o = R.uniform(-.05, .05); r = .072; V = lambda u, v, h: d * u + s * (v + o) + Z * h; L_ = [V(1.98, -w * .75, .06), V(1.62, -w * 1.15, .07), V(1.28, -w * 1.12, .30), V(1.00, -w * 1.05, z * .80), V(.60, -w * 1.02, z), V(.05, -w * .96, z + .02), V(-.27, -w * .52, z), V(-.27, w * .52, z), V(.05, w * .96, z + .02), V(.60, w * 1.05, z), V(1.00, w * 1.08, z * .80), V(1.28, w * 1.0, .30), V(1.58, w * 1.05, .07), V(1.86, w * 1.35, .06)]
        q = Bag(f'{n}{i}'); cordage(q, L_, r, NET[c], per=2, seg=6, turns=2.2, tuft=False); cordage_end(q, L_, r, NET[c]); p = L_[0]; t = (L_[0] - L_[1]).normalized()
        for k in range(3): e = (t + pol(.5, k * 2.09, .05)).normalized(); q.tube([p - t * r * .4, p + e * r * 1.6, p + e * r * 3.0 - Z * r * .4], [r * .5, r * .42, r * .2], (NET[c][1], .1), seg=3, per=1)
        parts[f'loop{i + 1}'] = (at(*(d * 1.6)), [q.obj()]); print(f'LOOP {i + 1} pivot game ({d.x * 1.6:.2f}, 0, {-d.y * 1.6:.2f}) slides out along ({d.x:.3f}, 0, {-d.y:.3f}), crosses at y {z:.2f}')
    return A(n, parts, ao=.02)


# ---------------------------------------------------------------- piddocks at home
HOLES = [(-1.16, -.16), (-.60, .24), (.02, .38), (.62, .20), (1.16, -.22)]
@sight('piddockRock')
def piddock_rock(n):
    """soft gray stone, bored by hand as it were: five round holes and what lives in them, looking out"""
    R = random.Random(69); k = Clay(n, 3, warp=.0, k=.16); GC = ['#8E9298', '#9CA0A2', '#80858E']
    k.slab((0, .02, .36), (3.18, 2.00, .92), GC[0], (.02, .02, .03), rnd=.46); k.ball((-1.05, -.12, .30), (.66, .80, .52), GC[1], .3); k.ball((.95, .10, .30), (.74, .88, .54), GC[2], -.3); k.ball((.05, .42, .36), (.90, .66, .50), GC[1]); k.ball((.35, -.62, .20), (.80, .46, .42), GC[0], .1); k.ball((-.65, -.62, .16), (.55, .44, .36), GC[2], -.2)
    for q, r_, d in (((-.2, -1.0, .5), .24, .06), ((1.3, -.6, .6), .22, .05), ((-1.5, .3, .6), .20, .05), ((.35, -.35, .85), .22, .035)): k.thumb(q, r_, d, k=.1)
    k.score((-1.5, -.6, .30), (.2, -.95, .30), .035, .03); k.score((.5, -.9, .42), (1.6, -.3, .40), .035, .028); mouths = []
    for x, y in HOLES:
        z = np.linspace(1.4, .3, 221, dtype=np.float32); f = k.field(np.stack([np.full(221, x, np.float32), np.full(221, y, np.float32), z], 1)); zz = float(z[np.argmax(f < 0)]); mouths.append(zz)
    for (x, y), z in zip(HOLES, mouths): k.log([(x, y, z - .46), (x, y, z + .5)], .190, None, k=.035, sub=True); k.ball((x, y, z + .05), (.25, .25, .09), None, 0, k=.05, sub=True)
    base = rubbed(dark='#3E424A', pale='#D9DAD4', foot='#5A5648', H=.9, foot_to=.25, seed=5, pale_k=.55)
    def dark(P, N, C, G, K_):
        C, G = base(P, N, C, G, K_); m = pn(P, 1.6, 4); C = cmix(C, '#B9B6A6', ns(.1, .6, m) * .45)
        for (x, y), z in zip(HOLES, mouths): d = np.hypot(P[:, 0] - x, P[:, 1] - y); C = cmix(C, '#1C1A1E', (1 - ns(.17, .215, d)) * ns(z + .02, z - .10, P[:, 2])); C = cmix(C, '#E2DFD2', np.exp(-((d - .245) / .045) ** 2) * .55)
        return C, G + .1
    rk = k.skin(1340, .034, dark, floor=0, lump=.016, lf=2.6, fine=.006); parts = {}
    for i, ((x, y), z) in enumerate(zip(HOLES, mouths)):
        b = Bag(f'{n}{i}'); H = (.55, .60, .50, .57, .53)[i]; ln = Vector(((-.10, .05, -.03, .08, .12)[i], (-.06, -.10, -.05, -.09, -.04)[i], 0)); tw = (.3, -.2, .1, -.35, .15)[i]; o = Vector((x, y, z)); r = .098 * (1.0, 1.06, .94, 1.0, .97)[i]
        def eight(h, k, c=.80):       # two tubes grown together
            q = []; p = o + ln * (max(0, h) / H) ** 1.5 + Z * h
            for j in range(14): a = TAU * j / 14; ca, sa = math.cos(a), math.sin(a); rr = c * r * abs(ca) + math.sqrt(max(0, r * r - (c * r * sa) ** 2)); q.append(p + pol(rr * k, a + tw))
            return q
        cr_ = ['#F3E6CC', '#EED9BC', '#F6ECD8', '#EFDDC4', '#F4E4CE'][i]; dk = mix(cr_, '#B07A5C', .55); hs = [(-.13, .95), (.02, 1.04), (.12, .93), (.24, 1.05), (H * .60, .98), (H * .74, .96)]
        b.loft([eight(h, k_) for h, k_ in hs], [(dk, .5), (mix(cr_, '#D09A7C', .30), .5), (cr_, .55), (mix(cr_, '#FFFFFF', .15), .55), (cr_, .55), (mix(cr_, '#C98A6A', .15), .55)], None, None)
        for s_, hh in ((-1, H), (1, H * .90)):
            c0 = o + ln * .75 + pol(s_ * r * .80, tw) + Z * H * .70; ax = (ln * .35 + pol(s_ * .17, tw) + Z).normalized(); u, v, w = frame(ax); c1 = o.z + hh - c0.z; q = lambda k_, t: [c0 + ax * c1 * t + (u * math.cos(TAU * j / 10) + v * math.sin(TAU * j / 10)) * r * k_ * (1 + (.10 if j % 2 else -.06) * (t > .85)) for j in range(10)]
            rs = [q(.96, -.12), q(.98, .35), q(.92, .75), q(1.10, .97), q(.96, 1.02), q(.58, .92), q(.46, .45)]; b.loft(rs, [(mix(cr_, '#C98A6A', .15), .55), (cr_, .55), (mix(cr_, '#B8664A', .30), .5), ('#9A5440', .5), ('#C08468', .5), ('#6E2E26', .5), ('#2A1214', .4)], None, c0 + ax * c1 * .35, cb=('#1C0C0E', .3))
        for _ in range(8): a = R.uniform(0, TAU); h = R.uniform(.05, H * .72); E = eight(h, 1.0); j = int(a / TAU * 14); p = E[j]; nn = (p - (o + ln * (h / H) ** 1.5 + Z * h)).normalized(); b.dome(p - nn * .004, nn, R.uniform(.014, .024), .006, ('#9A4A30', .5), seg=4, sink=.012, sq=(1, 1.4))
        parts[f'tube{i + 1}'] = (at(x, y, z), [b.obj()]); print(f'HOLE {i + 1} game ({x:.2f}, {z:.3f}, {-y:.2f}) tube stands {H} out, tip at y {z + H:.2f}')
    c = Bag(n + 'b'); S_ = Skin(rk)
    for p, q in cluster(rk, R, 9, lambda p, q: q.y < -.1 and .15 < p.z < .7 and q.z < .8, .35, .12, 2): c.barnacle(p, q, R.uniform(.045, .075), seg=6)
    return A(n, {'body': (None, [rk, c.obj()]), **parts}, ao=.03)


# ---------------------------------------------------------------- the crab and the suit it climbed out of. In metres, with the bench of creatures1.py
V3 = Vector
def dome_plate(name, half, hu, z, mat, col, inner, relief=None, th=.0013, rings=7, p=2.3, q=.62, cy=0.0):
    """a crab's back as a real shell: outside, a rolled edge, and a clean inside"""
    r = random.Random(name); L_ = [(x, y) for x, y in half] + [(-x, y) for x, y in half[-2:0:-1]]; L_ = [(x + r.uniform(-1, 1) * .0004, y + r.uniform(-1, 1) * .0004) for x, y in L_]; n = len(L_); rad = [math.hypot(x, y - cy) for x, y in L_]; sm_ = [sum(rad[(i + j) % n] for j in range(-3, 4)) / 7 for i in range(n)]; rows, cols = [], []
    for s, side in [(i / rings, 1) for i in range(1, rings)] + [(.965, 1), (1, 0), (.95, -1), (.75, -1), (.45, -1), (.15, -1)]:
        row, cc = [], []
        for i, (x, y) in enumerate(L_):
            f = (sm_[i] + (rad[i] - sm_[i]) * s ** 3) / rad[i] * s; X_, Y_ = x * f, cy + (y - cy) * f; e = hu * (1 - s ** p) ** q; Z_ = z + (e if side == 1 else 0 if side == 0 else max(0, e - th))
            if relief and side == 1: Z_ += relief(X_, Y_) * (1 - s ** 6)
            row.append(V3((X_, Y_, Z_))); cc.append(inner(s) if side < 0 else col(X_, Y_, s))
        rows.append(row); cols.append(cc)
    V = [p_ for r_ in rows for p_ in r_]; F = []; C = [c for r_ in cols for c in r_]
    for i in range(len(rows) - 1):
        for j in range(n): F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    for e in (0, len(rows) - 1): V.append(sum((V3(p_) for p_ in rows[e]), V3()) / n); C.append(C[e * n]); F += [((e * n + (j + 1) % n, e * n + j, len(V) - 1) if e == 0 else (e * n + j, e * n + (j + 1) % n, len(V) - 1)) for j in range(n)]
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in V]
    for f in F: bm.faces.new([vs[i] for i in f[::-1]])       # rows run from the middle outward
    o = K._finish(name, bm, mat, lump=.0005, dents=0); C1.setpaint(o, C, mat['gloss']); return C1.keep(o)


CRAB = [(0, -.0350), (.0035, -.0334), (.0068, -.0352), (.0098, -.0318), (.0138, -.0278), (.0178, -.0292), (.0205, -.0325), (.0222, -.0268), (.0272, -.0286), (.0283, -.0222), (.0338, -.0232), (.0340, -.0166), (.0398, -.0164), (.0392, -.0096), (.0452, -.0078), (.0418, .0002), (.0370, .0095), (.0310, .0182), (.0240, .0252), (.0165, .0295), (.0080, .0312), (0, .0316)]
@sight('crabSuit')
def crab_suit(n):
    """a shore crab's old shell, every leg still on it and nobody at home: lift the lid and it is empty"""
    G_, D, M_, Y_, O = '#7C8C44', '#4C5C34', '#A8A650', '#F0E0A0', '#DE8440'; zc = .026; sh = clay(G_, .35); mx = C1.mix; r = random.Random(4)
    relief = lambda x, y: -.0016 * math.exp(-((y - .004 - abs(x) * .25) / .0022) ** 2) * C1.ss(.030, .012, abs(x)) - .0013 * math.exp(-((abs(x) - .0095 - .15 * (y + .01)) / .0020) ** 2) * C1.ss(.022, .010, abs(y - .004))
    def col(x, y, s): k = C1.nz((x, y, 0), 95, 3); c = mx(G_, D, C1.ss(.0, .35, k) * .8); c = mx(c, M_, C1.ss(.05, .4, C1.nz((x, y, 0), 120, 9))); c = mx(c, D, .5 * C1.ss(.5, 1.6, -relief(x, y) * 1000)); return mx(c, O, C1.ss(.70, 1.0, s) * .8)
    lid = dome_plate('cuLid', CRAB, .0205, zc + .0006, sh, col, lambda s: mx('#F4E2C2', '#E2B88C', C1.ss(.6, 1, s)), relief); sf = C1.Surf(lid)
    pale = [C1.T(s * x, y, rx, ry, s * a, Y_) for s in (-1, 1) for x, y, rx, ry, a in ((.0062, .0125, .0021, .0030, .5), (.0145, .0165, .0017, .0024, .3), (.0215, .0060, .0018, .0014, 0), (.0180, -.0120, .0016, .0021, .7), (.0275, -.0060, .0014, .0018, 0))] + [C1.N(q, r.uniform(.0007, .0012)) for q in sf.scatter(14, lambda p, k: k.z > .45, .0066, 5)]
    lids = [lid, C1.dabs('cuPale', sf, pale, clay(Y_, .35), th=.0006, seg=7, one=True)]
    # the lower half: a bowl with thin walls between the places where the muscles were
    b = Bag(n + 'b'); OL = CRAB[::2] + [(-x, y) for x, y in CRAB[::2][:0:-1]]; OL = [V3((x * 9.55, y * 9.55 + .005, 0)) for x, y in OL]; m = len(OL); rg = lambda k, z: [V3((p.x * k, p.y * k, z)) for p in OL]
    bone, pink = '#F6E8CC', '#E9BE98'; b.loft([rg(.42, .118), rg(.80, .160), rg(.98, .252), rg(1.0, .262), rg(.950, .258), rg(.86, .188), rg(.55, .146)], [(O, .35), ('#E8A664', .35), ('#C98A45', .35), ('#E9C48A', .3), ('#FBF0DA', .3), (bone, .3), (mix(bone, pink, .55), .3)], V3((0, 0, .112)), V3((0, 0, .140)), ca=(O, .35), cb=(mix(bone, pink, .75), .3))
    for s in (-1, 1):
        for i, (y0, y1) in enumerate(((-.13, -.09), (.01, .02), (.14, .11))): b.tube([V3((s * .36 * (1 - .10 * (i == 2)), y0, .196)), V3((s * .27, (y0 + y1) / 2, .172)), V3((s * .17, y1, .150))], [.016, .020, .010], (mix(bone, pink, .30), .3), seg=5, per=1)
    bowl = b.obj(); body = [bowl]
    body.append(C1.tri(ell('cuMouth', (0, -.0255, .0180), (.0125, .0065, .0070), clay('#E2B068', .3), sub=3), 60))
    for s in (-1, 1):
        body.append(C1.keep(C1.tube(f'cuAn{s}', [(s * .0085, -.0325, .0235), (s * .0110, -.0385, .0240), (s * .0170, -.0445, .0215)], [.0014, .0012, .0008], clay('#C9704A'), seg=5, per=2)))
        body.append(C1.keep(C1.tube(f'cuSt{s}', [(s * .0125, -.0290, .0235), (s * .0136, -.0325, .0265), (s * .0140, -.0340, .0305)], [.0034, .0032, .0034], clay('#A9A860', .3), seg=7, per=2)))
        body.append(C1.tri(ell(f'cuEy{s}', (s * .0140, -.0345, .0325), (.0043, .0043, .0046), clay('#DAD9B4', .8), sub=2, dents=0, lump=0), 60))       # the empty caps of the eyes: nothing looks out of them
        for i, (an, ln, ry) in enumerate(((-.42, .064, -.0105), (-.05, .071, -.0025), (.34, .068, .0060), (.80, .058, .0145))):
            an += r.uniform(-.06, .06); a = V3((s * (.0310 - i * .0022), ry, .0205)); d = V3((s * math.cos(an), math.sin(an), 0)); k = a + d * ln * .40 + V3((0, 0, .0100 + r.uniform(-.002, .002))); c = a + d * ln * .76 + V3((0, .002, -.0065)); e = a + d * ln * .98; e.z = .0010
            body.append(C1.keep(C1.crableg(f'cul{s}{i}', a, k, c, e, .0060 - i * .0003, clay(G_, .3), (G_ if i % 2 else '#8C9A50', '#C9A860', '#DE8440'), seg=6, per=1, band=True)))
    for s, (L2, W2, w, d, ro, arm, gp) in {1: (.0220, .0145, (.0510, -.0420, .0145), (-.60, -.72, -.02), .30, [(.0245, -.0215, .0205), (.0400, -.0260, .0230), (.0530, -.0330, .0180), (.0520, -.0420, .0145)], .45), -1: (.0185, .0102, (-.0480, -.0415, .0125), (.56, -.76, -.02), -.35, [(-.0240, -.0215, .0205), (-.0385, -.0265, .0225), (-.0500, -.0330, .0170), (-.0490, -.0415, .0125)], .25)}.items():
        cl = C1.claw(f'cuC{s}', L2, W2, clay(G_, .35), '#8E9A4C', '#F2D6A4', gape=gp, inner=-s, fl=.85); C1.aim(cl, w, d, ro); body += cl + [C1.keep(C1.tube(f'cuA{s}', arm, [.0060, .0068, .0070, .0055], clay(G_, .3), seg=7, per=2, stripes=[(0, G_), (.60, '#C9A860'), (.68, G_)]))]
    NOAO.update(o.name for o in lids); C1.keep(bowl)
    return C1.make(n, {'body': (None, body), 'lid': ((0, .0312, zc), lids)}, 3900, size=.17, ao=.011)


@sight('softCrab')
def soft_crab(n):
    """the same crab an hour later: a size too big, soft as dough, and it would rather nobody looked"""
    B_, D, P_, W_ = '#B4D6C8', '#86B4AE', '#D3E8D8', '#F0D9C6'; mx = C1.mix; zc = .0275; sh = clay(B_, .5); r = random.Random(9)
    half = [(0, -.0368), (.0060, -.0372), (.0120, -.0345), (.0170, -.0340), (.0215, -.0345), (.0262, -.0318), (.0315, -.0292), (.0358, -.0246), (.0398, -.0205), (.0430, -.0145), (.0458, -.0085), (.0452, .0005), (.0408, .0105), (.0345, .0200), (.0265, .0275), (.0180, .0322), (.0088, .0342), (0, .0346)]
    fold = lambda x, y: math.sin((y * 1.0 + .5 * abs(x) + .004 * math.sin(x * 160)) * 520) * C1.ss(.010, .026, abs(x)) * .0008 + math.sin((abs(x) * 1.2 - y * .5) * 430 + 1.5) * C1.ss(.004, .022, y) * .0006
    relief = lambda x, y: -.0018 * math.exp(-((y - .006 - abs(x) * .25) / .0034) ** 2) * C1.ss(.032, .012, abs(x)) - .0014 * math.exp(-((abs(x) - .0110 - .15 * (y + .01)) / .0030) ** 2) * C1.ss(.024, .010, abs(y - .004)) + fold(x, y)
    def col(x, y, s, top):
        if top == -1: return mx(W_, P_, .3)
        c = mx(B_, P_, C1.ss(-.1, .4, C1.nz((x, y, 0), 70, 3))); c = mx(c, D, .85 * C1.ss(.1, 1.8, -relief(x, y) * 1000)); return mx(c, '#E4EFDC', C1.ss(.88, 1.0, s) * .6)
    car = C1.keep(C1.carapace('sfCar', half, .0255, .0150, zc, sh, col, rings=8, relief=relief, p=2.1, q=.58, lump=.0008, dents=0)); sf = C1.Surf(car); body = [car]
    for i, (x, y, l_, a) in enumerate(((.026, -.006, .013, .5), (.030, .004, .011, .2), (.020, .017, .014, -.35), (.033, -.013, .008, .7), (.012, .025, .011, -.15))):       # creases: a skin with room to grow into
        for s in (-1, 1): q = [(s * (x + (t - .5) * l_ * math.cos(a)), y + r.uniform(-.001, .001) + (t - .5) * l_ * math.sin(a) + .0022 * math.sin(t * 3.14), .09) for t in (0, .35, .7, 1)]; q = [sf.ray(V3(p), V3((0, 0, -1)))[0] for p in q]; body.append(C1.keep(C1.tube(f'sfW{i}{s}', q, [.0003, .0009, .0008, .0003], clay('#7FB0A8', .4), seg=3, per=1, dents=0, lump=0)))
    body.append(C1.dabs('sfBlush', sf, [(V3((s * .0235, -.06, .0315)), V3((-s * .12, 1, 0)), .0068, .0038, s * .2, '#F2A095') for s in (-1, 1)], clay('#F0A79C', .4), th=.0006, seg=9))
    body.append(C1.keep(C1.tube('sfLip', [(-.0058, -.0372, .0232), (-.0030, -.0382, .0246), (.0002, -.0384, .0236), (.0032, -.0381, .0247), (.0060, -.0371, .0236)], .0010, clay('#6E5A5A'), seg=5, per=2)))
    for s in (-1, 1): body.append(C1.keep(C1.tube(f'sfAn{s}', [(s * .0080, -.0352, .0300), (s * .0115, -.0410, .0290), (s * .0160, -.0440, .0245 + s * .0008)], [.0017, .0015, .0010], clay('#D9A596', .4), seg=5, per=2)))
    parts = {'body': (None, body)}
    for s, nm in ((-1, 'legsL'), (1, 'legsR')):
        L_ = []
        for i, (an, ln, ry) in enumerate(((-.36, .058, -.0085), (-.02, .064, .0000), (.36, .061, .0090), (.80, .052, .0180))):
            an += r.uniform(-.07, .07); ln *= r.uniform(.95, 1.04); a = V3((s * (.0320 - i * .0024), ry, .0205)); d = V3((s * math.cos(an), math.sin(an), 0)); k = a + d * ln * .42 + V3((0, 0, .0060 + r.uniform(-.002, .001))); c = a + d * ln * .74 + V3((0, .003, -.0095)); e = a + d * ln * 1.0 + V3((0, .002, 0)); e.z = .0026; q = [a, a.lerp(k, .5) + V3((0, 0, .003)), k, k.lerp(c, .5) + V3((0, 0, .001)), c, e]; R_ = .0080 - i * .0004
            L_.append(C1.keep(C1.tube(f'sfl{s}{i}', q, [R_ * .85, R_ * 1.12, R_ * .80, R_ * 1.02, R_ * .72, R_ * .38], clay(B_, .5), seg=6, per=2, flat=.9, col=lambda t: mx(mx(B_, D, .5 + .5 * math.sin(t * 40)), W_, C1.ss(.72, 1, t) * .8))))
        parts[nm] = ((s * .031, .004, .0205), L_)
    # claws like mittens, held up in front of the mouth
    for s, nm, L2, W2, w, d, ro in ((1, 'clawR', .0190, .0158, (.0400, -.0465, .0130), (-.86, -.42, .16), .35), (-1, 'clawL', .0170, .0135, (-.0390, -.0455, .0120), (.86, -.44, .10), -.35)):
        cl = C1.claw(f'sfC{s}', L2, W2, clay(B_, .5), '#BADACC', '#F2DCCB', gape=.18, hook=.9, thick=.86, teeth=False, inner=-s, fl=.72); C1.aim(cl, w, d, ro)
        parts[nm] = ((s * .0255, -.0235, .0215), [C1.keep(C1.tube(f'sfA{s}', [(s * .0245, -.0225, .0205), (s * .0360, -.0285, .0215), (s * .0445, -.0370, .0180), (s * .0425, -.0455, .0135)], [.0074, .0084, .0084, .0068], clay(B_, .5), seg=6, per=2, col=lambda t: mx(mx(B_, D, .5 + .5 * math.sin(t * 34)), P_, .2)))] + cl)
    E_ = [(-.0118, -.0335, .0425), (.0122, -.0337, .0432)]
    for s, e in zip((-1, 1), E_): body.append(C1.keep(C1.tube(f'sfSt{s}', [(s * .0120, -.0250, .0330), (s * .0120, -.0300, .0370), e], [.0050, .0046, .0046], clay('#9CC8BA', .5), seg=7, per=2)))
    op, su = C1.eyes2('sfE', E_, .0072, [(-.62, -1, .12), (-.46, -1, .12)], iris=WHITE, lid='#A6CCBE', crease='#4E6A66', pr=.60, brow=.10)
    for i, (s, e) in enumerate(zip((-1, 1), E_)):       # brows that climb in the middle
        for l_ in (op, su): l_.append(C1.keep(C1.tube(f'sfB{i}{len(l_)}', [V3(e) + V3((-s * .0060, -.0030, .0108)), V3(e) + V3((s * .0004, -.0046, .0090)), V3(e) + V3((s * .0068, -.0030, .0050))], [.0013, .0020, .0012], clay('#5F958C', .4), seg=5, per=2)))
    C1.eyeparts(parts, op, su, (0, -.030, .038)); return C1.make(n, parts, 3540, size=.19)


# ---------------------------------------------------------------- shells to choose from
def spiral(b, L_, W, turns, D, T_, r, e, col, ribs=(0, 0), canal=0.0, seg=10, per=14, tilt=-.55, yaw=.35, lip=1.10, mouth=('#F6E3CE', '#E8B79C', '#A4614C', '#3A1E1C'), hole=None):
    """a real snail shell: one tube winding round an axis and growing as it goes, open at the end. It lies with its
    point to the right and its mouth toward the player, scaled to length L_. col(j, t): j round the tube, t 0 at the tip to 1.
    ribs: (how many per turn, how deep); canal: how far the front of the mouth is drawn out"""
    b0, f0 = len(b.V), len(b.F); N = int(per * turns); rad = lambda th: Vector((0, -math.sin(th), -math.cos(th)))
    def ring_(th, k=1.0, ext=1.0):
        q = W ** (th / TAU); n_ = rad(th); c = n_ * D * q - X * T_ * q; wav = 1 + ribs[1] * math.cos(ribs[0] * th); g = canal * sm(-2.6, 0, th) * ext; out = []
        for j in range(seg): a = TAU * j / seg; ca, sa = math.cos(a), math.sin(a); m = r * q * k * (wav if ca > -.2 else 1); out.append(c + n_ * m * ca * (1 - .35 * g * max(0, -sa)) + X * m * e * sa * (1 + g * max(0, -sa) ** 3))
        return out
    ths = [-TAU * turns * (1 - i / N) for i in range(N + 1)]; R_ = [ring_(t) for t in ths]; C = [[col(j, i / N) for j in range(seg)] for i in range(N + 1)]
    R_ += [ring_(.10, lip), ring_(.13, lip * .97), ring_(.05, .84), ring_(-.45, .78), ring_(-1.0, .72), ring_(-1.6, .62)]; C += [[(mix(mouth[0], '#FFFFFF', .3), .6)] * seg, [(mouth[0], .65)] * seg, [(mouth[1], .7)] * seg, [(mouth[2], .6)] * seg, [(mouth[3], .4)] * seg, [('#140A0A', .2)] * seg]
    b.loft(R_, C, Vector((T_ * W ** -turns * .6, 0, 0)), sum(R_[-1], Vector()) / seg, ca=col(0, 0), cb=('#0C0606', .1))
    if hole:       # broken through: take out a patch of the wall and roll its edge inward
        i0, i1, js = hole; win = {b0 + i * seg + (j % seg) for i in range(i0, i1 + 1) for j in js}; b.F[f0:] = [f for f in b.F[f0:] if not (len(f) == 4 and set(f) <= win)]
        rim = [b0 + i0 * seg + j % seg for j in js] + [b0 + i * seg + js[-1] % seg for i in range(i0 + 1, i1)] + [b0 + i1 * seg + j % seg for j in js[::-1]] + [b0 + i * seg + js[0] % seg for i in range(i1 - 1, i0, -1)]; P = [b.V[i].copy() for i in rim]; c = sum(P, Vector()) / len(P); n_ = (P[2] - P[0]).cross(P[len(P) // 2] - P[0]).normalized(); ax = Vector((c.x, 0, 0)); n_ = n_ if n_.dot(c - ax) > 0 else -n_; m = len(P); jag = [b.R.uniform(-.10, .10) for _ in P]
        rings = [P, [c + (p - c) * (.90 + g) + n_ * .015 for p, g in zip(P, jag)], [c + (p - c) * (.80 + g) - n_ * .035 for p, g in zip(P, jag)], [c + (p - c) * .80 - n_ * .16 for p in P]]; cl = [('#C9BCA6', .2), ('#FBF4E4', .3), ('#D8B49A', .3), ('#2A1814', .2)]
        flip = (P[1] - P[0]).cross(c - P[0]).dot(n_) < 0; rings = [q[::-1] for q in rings] if flip else rings; b.loft(rings, cl, None, c - n_ * .20, cb=('#120A0A', .1))
    M = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(tilt, 3, 'X') @ Matrix.Rotation(.10, 3, 'Y'); V = [M @ v for v in b.V[b0:]]; k = L_ / (max(v.x for v in V) - min(v.x for v in V)); V = [v * k for v in V]; o = Vector((-(max(v.x for v in V) + min(v.x for v in V)) / 2, -(max(v.y for v in V) + min(v.y for v in V)) / 2, -min(v.z for v in V))); b.V[b0:] = [v + o for v in V]


@sight('shellSmall')
def shell_small(n):
    b = Bag(n); spiral(b, .55, 2.15, 3.3, .30, .78, .43, 1.02, lambda j, t: (mix(mix('#5E5A34', '#8E8648', .5 + .5 * math.sin(t * 31)) if j not in (1, 4, 8) else '#C9B878', '#D9C9A0', sm(.25, .0, t) * .7), .55), seg=11, per=12, mouth=('#EAD8B4', '#A46A44', '#5E3626', '#24140F'), tilt=-.60); return A(n, [b.obj()], ao=.02)


@sight('shellRight')
def shell_right(n):
    """the one a hermit crab would choose: sound, light, striped like a deck chair"""
    b = Bag(n); spiral(b, 1.15, 1.72, 4.2, .22, 1.10, .31, 1.45, lambda j, t: (mix('#F8E6C6', '#FFF6E4', .3) if j % 3 else mix('#B4502C', '#D9803C', .5 + .5 * math.sin(t * 40)), .55), ribs=(9, .035), canal=.38, seg=12, per=13, mouth=('#FBEBDA', '#F2B79C', '#C46E54', '#4A221C')); return A(n, [b.obj()], ao=.03)


@sight('shellBig')
def shell_big(n):
    """a grand old whelk, thick as a plate, chalky, barnacled, with a hole knocked through it"""
    R = random.Random(71); b = Bag(n); spiral(b, 1.70, 1.74, 4.0, .23, 1.02, .33, 1.42, lambda j, t: (mix(mix('#A89C8C', '#D8CCB8', .5 + .5 * math.sin(t * 60 + j)), ('#7C8468', '#8E7A6C', '#C8BCA8')[j % 3], .38), .15), ribs=(8, .075), canal=.42, seg=12, per=14, mouth=('#E9DCC6', '#C9A48E', '#7E5648', '#2A1816'), hole=(45, 48, [-1, 0, 1])); o = b.obj(); S_ = Skin(o); c = Bag(n + 'b')
    for p, q in cluster(o, R, 11, lambda p, q: q.z > .35 and p.y > -.15 and p.z > .3, .30, .11, 3): c.barnacle(p, q, R.uniform(.045, .085), seg=6)
    for p, q in pick(o, R, 3, lambda p, q: q.z > .6 and p.z > .62, .4): lichen(c, S_, p, q, R.uniform(.09, .14), (R.choice(['#D98A9C', '#C98AB0', '#E8AFAC']), .3), R, seg=9, h=.02)
    return A(n, [o, c.obj()], ao=.04)


@sight('shellCup')
def shell_cup(n):
    """not a shell: a teacup with a bite out of its rim, lying on its side"""
    R = random.Random(72); b = Bag(n); S = 36; W_, B_ = '#F6F1E6', '#2F5FA8'; prof = [(.20, .0), (.215, .035), (.20, .065), (.29, .11), (.375, .24), (.415, .40), (.430, .54), (.442, .62), (.448, .66)]; HT = .66
    crack = lambda j: (lambda a: 1 - .60 * max(0, 1 - (abs(a) / .60) ** 1.2) * (1 + .20 * ((j * 7) % 3 - 1)))((TAU * j / S - 3.62 + math.pi) % TAU - math.pi)          # how high the wall still stands
    cr_ = [min(1, max(.38, crack(j))) for j in range(S)]; rr = lambda z: next(p[0] + (q[0] - p[0]) * (z - p[1]) / (q[1] - p[1]) for p, q in zip(prof[2:], prof[3:]) if z <= q[1] + 1e-6)
    def ring_(i, ins=0.0):
        r_, z = prof[i]; out = []
        for j in range(S): zz = min(z, HT * cr_[j]) if i > 2 else z; q = rr(zz) if i > 2 else r_; out.append(pol(q - ins, TAU * j / S, zz))
        return out
    def c_(i, w=W_): return [(w if prof[i][1] < HT * cr_[j] - .001 or cr_[j] > .99 else '#D9C4A2', .75 if cr_[j] > .99 else .3) for j in range(S)]
    out = [ring_(i) for i in range(9)]; cols = [c_(0), c_(1), (B_, .75), c_(3), c_(4), c_(5), c_(6), [(mix(B_, '#6F9AD8', .2) if q > .99 else '#D9C4A2', .75) for q in cr_], c_(8)]
    inn = [ring_(8, .030), ring_(7, .040), ring_(5, .045), ring_(4, .050), [pol(.17, TAU * j / S, .115) for j in range(S)]]; b.loft(out + inn, cols + [c_(8), [(B_ if q > .99 else W_, .75) for q in cr_], (mix(W_, '#C9BFA8', .15), .7), (mix(W_, '#B9A88C', .30), .7), (mix(W_, '#9A7A58', .45), .6)], Vector((0, 0, .02)), Vector((0, 0, .110)), ca=(W_, .7), cb=(mix(W_, '#8A6A48', .55), .6))
    H_ = 1.35; q = lambda r_, z: Vector((r_ * math.cos(H_), r_ * math.sin(H_), z)); b.tube([q(.40, .52), q(.52, .56), q(.635, .47), q(.615, .33), q(.50, .23), q(.345, .20)], [.042, .040, .042, .040, .038, .040], lambda t: (mix(W_, B_, .75 * sm(.25, .0, abs(t - .45))), .75), seg=7, per=2, up=(math.cos(H_ + 1.57), math.sin(H_ + 1.57), 0))
    # a small blue fish between two brush strokes, painted on the side that lies uppermost
    on = lambda a, z, l=.005: pol(rr(z) + l, a, z)
    def stroke(P, w, c=B_):
        for (a0, z0, k0), (a1, z1, k1) in zip(P, P[1:]): b.add([on(a0, z0 - w * k0), on(a1, z1 - w * k1), on(a1, z1 + w * k1), on(a0, z0 + w * k0)], [(0, 1, 2, 3)], [(c, .75)] * 4)
    for a0, z0, f in ((.45, .36, 1), (3.5, .34, 1), (-1.4, .37, -1)):
        m = 10; V = [on(a0 + f * .30 * math.cos(TAU * i / m), z0 + .062 * math.sin(TAU * i / m)) for i in range(m)]; b.add(V + [on(a0, z0, .012)], [((i, (i + 1) % m, m) if f > 0 else ((i + 1) % m, i, m)) for i in range(m)], [(B_, .75)] * m + [('#4E80C8', .75)]); T3 = [on(a0 - f * .26, z0), on(a0 - f * .46, z0 + .07), on(a0 - f * .46, z0 - .07)]; b.add(T3, [(0, 1, 2) if f > 0 else (0, 2, 1)], [(B_, .75)] * 3); b.dome(on(a0 + f * .17, z0 + .015, .008), pol(1, a0), .016, .006, (W_, .8), seg=5, sink=.0)
    for z0, ph in ((.225, 0), (.50, 1.5)): stroke([(TAU * i / 40, z0 + .014 * math.sin(i * 1.55 + ph), .5 + .5 * abs(math.sin(i * .78))) for i in range(41) if z0 < HT * cr_[int(i / 40 * S) % S] - .05 or i > 30][:41] if z0 < .3 else [(TAU * i / 40, z0 + .010 * math.sin(i * 1.55 + ph), .6) for i in range(20, 42)] + [(TAU * i / 40 + TAU, z0 + .010 * math.sin(i * 1.55 + ph), .6) for i in range(2, 9)], .011)
    sl = math.atan2(prof[8][0] - prof[1][0], HT - prof[1][1]); M = Matrix.Rotation(-.50, 3, 'Z') @ Matrix.Rotation(math.pi / 2 - sl, 3, 'X') @ Matrix.Rotation(-.20, 3, 'Z'); V = [M @ v for v in b.V]; lo, hi = [min(v[i] for v in V) for i in range(3)], [max(v[i] for v in V) for i in range(3)]; k = 1.0 / (hi[0] - lo[0]); b.V = [(v - Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))) * k for v in V]
    return A(n, [b.obj()], ao=.05)


# ---------------------------------------------------------------- stones to stack
def cut_bands(o, dr, zs):
    """slice a mesh along dr at the heights zs, so that every zone between two cuts takes its own colour, sharp to the line"""
    dr = Vector(dr).normalized(); src = o.copy(); src.data = o.data.copy(); bpy.context.collection.objects.link(src); bm = bmesh.new(); bm.from_mesh(o.data)
    for z in zs: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=dr * z * U, plane_no=dr, dist=1e-6)
    idx = {f_: sum(f_.calc_center_median().dot(dr) / U > z for z in zs) for f_ in bm.faces}; bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) == 2 and idx[e.link_faces[0]] != idx[e.link_faces[1]]]); fn = PAINT[o.name]
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); idx = {f_: sum(f_.calc_center_median().dot(dr) / U > z for z in zs) for f_ in bm.faces}; bm.normal_update(); PAINT[o.name] = [fn(v.co / U, v.normal, idx[v.link_faces[0]] if v.link_faces else 0) for v in bm.verts]; bm.to_mesh(o.data); bm.free(); return shade(o, src)
def flat_stone(n, w, d, h, seed, base, bands=None, seg=30, z0=0.0, at_=(0, 0), rot=0.0, dir_=(0, 0, 1), sq=.80, mot='#FFF6E2'):
    """sea-worn, level above and below. bands: [(from, colour), ...] along dir_, cut crisp into the clay"""
    R = random.Random(seed); f1, f2, f3 = [R.uniform(0, 6.28) for _ in range(3)]; b = Bag(f'{n}{seed}'); O = []
    for j in range(seg): a = TAU * j / seg; c, s = math.cos(a), math.sin(a); k = 1 + .035 * math.sin(2 * a + f1) + .030 * math.sin(3 * a + f2) + .014 * math.sin(5 * a + f3); O.append(Vector((math.copysign(abs(c) ** sq, c) * k, math.copysign(abs(s) ** sq, s) * k, 0)))
    mx_, my = max(abs(p.x) for p in O), max(abs(p.y) for p in O); O = [Vector((p.x / mx_ * w / 2, p.y / my * d / 2, 0)) for p in O]; lean = [.05 * math.sin(TAU * j / seg + f3) for j in range(seg)]
    ring_ = lambda k, z: [Vector((p.x * k, p.y * k, h * min(1, max(0, z + (lean[j] if .1 < z < .9 else 0))))) for j, p in enumerate(O)]; P = [(.40, 0), (.66, 0), (.83, .03), (.94, .17), (.995, .38), (1.0, .55), (.965, .74), (.87, .92), (.76, .99), (.62, 1), (.34, 1)]
    b.loft([ring_(k, z) for k, z in P], [(base, .2)] * len(P), Vector((0, 0, 0)), Vector((0, 0, h))); o = b.obj()
    def paint(p, q, i=0): c = base if not i else bands[i - 1][1]; c = mix(c, mot if nz(p, 2.0, seed) > 0 else '#4A3E3A', .06 + .22 * abs(nz(p, 2.0, seed))); c = mix(c, '#FFF4DE', .22 * sm(.6, 1, q.z)); return mix(c, '#3A302C', .30 * sm(.0, -.8, q.z)), .22
    PAINT[o.name] = paint
    if bands: o = cut_bands(o, dir_, [z for z, _ in bands])
    fix(o); put(o, (*at_, z0), (0, 0, rot)); return o
def freckle(b, o, R, k, cols, r=(.02, .045), cond=lambda p, q: q.z > -.1):
    for p, q in pick(o, R, k, cond, .075): b.dome(p, q, R.uniform(*r), .005, (R.choice(cols), .25), seg=7, sink=.006, mid=(.9, .8), sq=(1, R.uniform(.6, 1)))


@sight('cairnBase')
def cairn_base(n):
    R = random.Random(73); base = flat_stone(n, 1.8, 1.42, .30, 1, '#7E848C', seg=34, sq=.72); a_ = flat_stone(n, 1.46, 1.16, .29, 2, '#B98A72', [(-.52, '#F2E4CC'), (-.38, '#B98A72'), (.18, '#F2E4CC'), (.25, '#A87660')], z0=.30, at_=(.05, .03), rot=.35, dir_=(.92, .38, .06)); c = flat_stone(n, 1.32, 1.06, .26, 3, '#5E6874', [(-.05, '#EDE6D8'), (.05, '#5E6874')], z0=.59, at_=(-.04, .0), rot=-.4, dir_=(.35, .90, .25)); S_ = Skin([base, a_, c]); b = Bag(n + 'b')
    for p, q in cluster(base, R, 14, lambda p, q: .25 < q.z < .97 and p.z > .10 and q.y < .6 and p.length > .66, .30, .10, 4): b.barnacle(p, q, R.uniform(.035, .065), seg=6)
    for p, q in pick(base, R, 5, lambda p, q: .1 < q.z and p.length > .74, .4): lichen(b, S_, p, q, R.uniform(.07, .12), (R.choice(['#D9B04A', '#8FA050', '#E6C76A']), .15), R, seg=9, h=.015)
    return A(n, [base, a_, c, b.obj()], ao=.04)


CAIRN = {      # width, depth, height, base colour, bands, which way they are cut, freckles
    'cairn1': (1.25, 1.00, .30, '#5C7488', [(-.30, '#F2ECDC'), (-.21, '#5C7488'), (-.10, '#F2ECDC'), (-.06, '#4E6478')], (.80, .55, .24), None),
    'cairn2': (1.10, .90, .28, '#C07A5A', [(.055, '#F0D9B8'), (.095, '#A85E44'), (.165, '#F4E2C4'), (.200, '#C98A66')], (.10, -.06, 1), None),
    'cairn3': (.95, .80, .26, '#EDDFC4', None, None, ['#8A5A40', '#A8704E', '#6E4A3A']),
    'cairn4': (.80, .68, .25, '#484E5C', [(-.02, '#F4EEE0'), (.05, '#484E5C'), (.16, '#F4EEE0'), (.19, '#484E5C')], (-.62, .74, .20), None),
    'cairn5': (.60, .52, .24, '#DE9A8C', [(.085, '#FBEBDC'), (.150, '#DE9A8C')], (.14, .10, 1), ['#FBEBDC', '#B8685E'])}
@sight(*CAIRN)
def cairn(n):
    w, d, h, c, bands, dr, fr = CAIRN[n]; o = flat_stone(n, w, d, h, 10 + int(n[-1]), c, bands, seg=30 if w > .9 else 26, dir_=dr or (0, 0, 1)); L_ = [o]
    if fr: b = Bag(n + 'b'); freckle(b, o, random.Random(n), 26 if w > .9 else 9, fr, r=(.016, .045) if w > .9 else (.012, .024)); L_.append(b.obj())
    return A(n, L_, ao=.03)


# ---------------------------------------------------------------- a horn from the strandline
@sight('kelpHorn')
def kelp_horn(n):
    """a kelp stalk the sun has emptied and bent. Blow in the narrow end"""
    R = random.Random(74); b = Bag(n); S = 22; P = [Vector(p) for p in ((-1.32, .30, .13), (-1.02, .04, .15), (-.62, -.16, .18), (-.14, -.24, .22), (.32, -.13, .29), (.72, .02, .38), (1.02, .02, .47), (1.22, -.16, .54))]; W_ = [.092, .100, .125, .160, .205, .262, .350, .470]; per = 3; Q, r_ = [], []
    for i in range(len(P) - 1):
        for j in range(per): q = [max(0, min(len(P) - 1, i + k)) for k in (-1, 0, 1, 2)]; Q.append(K._cr(*[P[k] for k in q], j / per)); r_.append(K._cr(*[W_[k] for k in q], j / per))
    Q.append(P[-1]); r_.append(W_[-1]); m = len(Q); ph = [R.uniform(0, 6.28) for _ in range(4)]; F = []; T_ = (Q[1] - Q[0]).normalized(); u = (Z - T_ * T_.z).normalized()
    for i in range(m): T2 = (Q[min(i + 1, m - 1)] - Q[max(i - 1, 0)]).normalized(); u = (T_.rotation_difference(T2) @ u).normalized(); T_ = T2; F.append((u.copy(), T_.cross(u), T_.copy()))
    wr = lambda a, t: 1 + (.060 * math.sin(4 * a + 3.0 * t + ph[0]) + .045 * math.sin(7 * a - 4 * t + ph[1])) * sm(.0, .15, t) + .05 * math.sin(2 * a + 5 * t + ph[2]) * (1 - .5 * t)
    lipw = lambda a: .045 * math.sin(2 * a + ph[3]) + .016 * math.sin(5 * a)
    def ring_(i, k=1.0, d=0.0, lp=0.0): t = i / (m - 1); U_, V_, N_ = F[i]; return [Q[i] + (U_ * math.cos(a) + V_ * math.sin(a)) * r_[i] * k * wr(a, t) + N_ * (d + lp * lipw(a)) for a in [TAU * j / S for j in range(S)]]
    def c_(i):
        t = i / (m - 1); o = []
        for j in range(S): a = TAU * j / S; f = wr(a, t) - 1; q = mix('#6A3E1E', '#AE783C', .5 + 5.0 * f + .5 * nz(Q[i] + pol(.3, a), 1.7, 3)); q = mix(q, '#3E2214', .75 * sm(-.02, -.07, f)); q = mix(q, '#EAD9B4', .55 * sm(.12, .45, nz(Q[i] + pol(.4, a), 2.3, 8))); o.append((mix(q, '#D9A860', .35 * sm(.8, 1, t)), .30))
        return o
    outer = [ring_(i) for i in range(m)]; cols = [c_(i) for i in range(m)]; cut = [ring_(3, .50), ring_(1, .52), ring_(0, .58), ring_(0, .92, -.012)]
    lip = [ring_(m - 1, 1.08, .030, 1), ring_(m - 1, 1.04, .050, 1), ring_(m - 1, .93, .02, .8), ring_(m - 2, .86), ring_(m - 4, .82), ring_(m - 7, .74), ring_(m - 10, .6)]
    b.loft(cut + outer + lip, [('#1C100A', .2), ('#3A2012', .2), ('#E0BC84', .2), ('#F0D6A6', .2)] + cols + [('#D9A860', .3), ('#F0D29A', .3), ('#B87E44', .3), ('#8A5630', .3), ('#5A341C', .25), ('#2C180E', .2), ('#140A06', .1)], sum(cut[0], Vector()) / S, sum(lip[-1], Vector()) / S, ca=('#140A06', .1), cb=('#100804', .1))
    lo = [min(v[i] for v in b.V) for i in range(3)]; hi = [max(v[i] for v in b.V) for i in range(3)]; k = 2.8 / (hi[0] - lo[0]); b.V = [(v - Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2] + .02))) * k for v in b.V]
    return A(n, [b.obj()], ao=.06)


# ---------------------------------------------------------------- things that stand beside people, seen from the village camera
BOOTS = {'bootA': ('#E0A52E', '#F6D372', '#8A5A1E', .72, None), 'bootB': ('#24585A', '#4F908C', '#14282E', -.80, None), 'bootC': ('#B5442E', '#DB7A58', '#4A1E1A', .86, '#F1E2C4')}       # color, turned edge, sole, which way the toe points, patch
@sight(*BOOTS)
def boot(n):
    """one rubber boot, standing by itself: thick sole, a fold at the ankle, the top turned over"""
    c, e, sl, yaw, patch = BOOTS[n]; k = Clay(n, 3, warp=.006, wf=4, k=.10)
    k.log([(0, .085, .17), (.004, .095, .42), (0, .085, .72)], [.128, .138, .150], c); k.log([(0, .09, .13), (0, -.12, .135), (0, -.24, .125)], [.120, .122, .128], c); k.ball((0, -.265, .118), (.150, .140, .108), c); k.ball((0, .115, .11), (.128, .115, .10), c)
    k.slab((0, .09, .935), (.8, .8, .62), None, 0, rnd=.05, k=.01, sub=True)
    k.score((-.13, -.02, .275), (.13, -.02, .275), .030, .026); k.score((-.13, .0, .345), (.12, -.01, .325), .026, .020); k.thumb((.13, .10, .48), .10, .018)
    def rub(P, N, C, G, K_): C = cmix(C, e, ns(.25, .9, N[:, 2]) * .30 + ns(.15, .5, K_) * .25); return cmix(C, sl, ns(-.05, -.5, K_) * .7), G * 0 + .45
    o = k.skin(400 if patch else 440, .024, rub, floor=.03, lump=.006, lf=5, fine=0); b = Bag(n + 'b'); S = 16
    def sole(m, z): return [Vector(((.158 - .030 * math.exp(-((y - .02) / .10) ** 2)) * m * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)), -.085 + (y + .085) * m, z)) for a in [TAU * j / S for j in range(S)] for y in [-.085 + .325 * math.copysign(abs(math.sin(a)) ** .85, math.sin(a))]]
    b.loft([sole(1.0, 0), sole(1.05, .018), sole(1.05, .066), sole(.93, .088)], [(mix(sl, '#000000', .3), .2), (sl, .3), (mix(sl, e, .30), .3), (sl, .3)], None, Vector((0, -.085, .088)))
    cuff = lambda r_, z: [Vector((r_ * math.cos(t), .087 + r_ * math.sin(t), z + .010 * math.sin(2 * t + 1))) for t in [TAU * j / 14 for j in range(14)]]
    b.loft([cuff(.146, .592), cuff(.180, .588), cuff(.190, .610), cuff(.188, .715), cuff(.168, .740), cuff(.142, .728), cuff(.130, .675)], [(mix(c, sl, .6), .3), (mix(e, sl, .35), .4), (e, .45), (e, .45), (mix(e, '#FFF6E2', .35), .45), (mix(e, sl, .5), .3), ('#1E1614', .1)], None, Vector((0, .087, .662)), cb=('#120C0B', .1))
    if patch: S_ = Skin(o); q = S_.cast((.05, -.42, .50), (-.10, .35, -.75)) or S_.down(.03, -.25); b.pad(S_, q[0], q[1], .098, (patch, .3), h=.014, seg=9, wob=.10, edge=(mix(patch, '#6A4030', .45), .3), sq=(1, .82))
    L_ = [o, b.obj()]; put(L_, rot=(0, 0, yaw)); return A(n, L_, ao=.03)


@sight('anvil')
def anvil(n):
    """a small anvil on a sawn log, horn to the left"""
    R = random.Random(75); b = Bag(n + 'b'); S = 15; w = [1 + R.uniform(-.045, .045) for _ in range(S)]; g = [R.uniform(0, .5) for _ in range(S)]; ring_ = lambda r_, z: [pol(r_ * w[j], TAU * j / S, z) for j in range(S)]; bark = lambda t: [(mix(mix('#6A4A34', '#8E6A4A', g[j]), '#3A281E', t), .1) for j in range(S)]
    b.loft([ring_(.300, 0), ring_(.282, .07), ring_(.270, .24), ring_(.276, .395), ring_(.250, .425), ring_(.190, .428), ring_(.125, .428), ring_(.060, .428)], [bark(.45), bark(.1), bark(0), bark(.15), ('#D9B27C', .1), ('#B98A58', .1), ('#E3C08C', .1), ('#BE9060', .1)], None, Vector((0, 0, .428)), cb=('#E3C08C', .1))
    for j in (2, 9, 12): a = TAU * (j + .5) / S; b.tube([pol(.285, a, .03), pol(.279, a + .05, .20), pol(.281, a, .37)], [.010, .024, .010], ('#4A3426', .1), seg=3, per=1)
    k = Clay(n, 4, warp=.0, k=.045); st = '#58616E'; k.slab((.02, 0, .470), (.38, .25, .10), st, rnd=.22); k.slab((.02, 0, .60), (.21, .155, .24), st, rnd=.25); k.slab((.055, 0, .800), (.44, .205, .165), st, rnd=.13); k.log([(-.14, 0, .805), (-.30, 0, .825), (-.44, 0, .850)], [.082, .056, .016], st, k=.03); k.slab((.21, 0, .745), (.17, .15, .10), st, rnd=.3)
    def steel(P, N, C, G, K_): C = cmix(C, '#B9C2C8', ns(.75, .98, N[:, 2]) * ns(.80, .86, P[:, 2]) * .8 + ns(.10, .45, K_) * .5); C = cmix(C, '#2A2C34', ns(-.02, -.4, K_) * .8 + (1 - ns(.43, .52, P[:, 2])) * .3); return cmix(C, '#8A5A40', ns(.2, .5, pn(P, 5, 3)) * ns(.80, .60, P[:, 2]) * .5), G * 0 + .45
    o = k.skin(560, .020, steel, floor=.42, lump=.006, lf=5, fine=0); return A(n, [o, b.obj()], ao=.04)


if __name__ == '__main__': shore.REG = REG; build('sights', 'xsights')
