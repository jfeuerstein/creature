"""The village year: props for its twelve dates and the keepsake each one leaves on your shelf.  Pack `year`.
tools/blender.sh art/year.py                  builds everything into public/models/year.glb
tools/blender.sh art/year.py feast keepStar   builds just those into the scratch pack public/models/xyear.glb

Game units, facing -Y, as in shore.py. Most of it is cut from rolled clay: `press` is a flat piece with a soft edge,
`cloth` a sheet that hangs or fills with wind, `tongue` one lick of flame. Fires and lights are the part `flame` in the
glow material; anything that floats has its waterline at z 0.
"""
import shore
from shore import *

REG = {}
def prop(*names):
    def deco(fn):
        for n in names: REG[n] = fn
        return fn
    return deco


SAND, CREAM, RUST, BRICK, TEAL, NAVY, MOSS, MUSTARD, PINK, LILAC, ROCK, DROCK, WOOD, DWOOD, INK = '#E2BE8C', '#EBDCC0', '#B4532F', '#C65D3C', '#3E7E78', '#2F4858', '#7E8F4A', '#E3B34A', '#E58F86', '#9A86B0', '#7C7F86', '#565E68', '#8A6A4A', '#5A3520', '#2F2924'
MILK, RED, SKY, BRASS, PAPER = '#F6F1E6', '#D8483A', '#8FB9C8', '#D9A441', '#F1E4C6'
DRIFT = ['#C9AE86', '#B9956A', '#D6C19A', '#A98458']
TAU = 2 * math.pi


# ---------------------------------------------------------------- cut, hung and lit
def on(o, n=(0, -1, 0), spin=0.0):
    """a flat place to work: at(u, v, w) is u right, v up, w out of the page"""
    o = Vector(o); u, v, n = frame(n, spin); return lambda a, b, c=0.0: o + u * a + v * b + n * c
def lift(at, u=0, v=0, w=0, r=0.0): cr, sr = math.cos(r), math.sin(r); return lambda a, b, c=0.0: at(u + a * cr - b * sr, v + a * sr + b * cr, w + c)
def disc(r, n=10, sq=1.0, a=0.0): return [(r * math.cos(a + TAU * i / n), r * sq * math.sin(a + TAU * i / n)) for i in range(n)]
def rect(w, h, R=None, j=.0): R = R or random; return [(x * w / 2 + R.uniform(-j, j), y * h / 2 + R.uniform(-j, j)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def soft(P, k=2):
    """round off an outline"""
    n = len(P); out = []
    for i in range(n):
        q = [Vector((*P[(i + j) % n], 0)) for j in (-1, 0, 1, 2)]
        for j in range(k): v = K._cr(*q, j / k); out.append((v.x, v.y))
    return out


def press(b, at, P, th, col, edge=None, puff=.012, k=.86, back=True, c=None, mid=None):
    """a flat piece cut from rolled clay. P: outline round a middle c that can see all of it; col: spec or fn(u, v); puff: how full the face is"""
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1])) < 0: P = P[::-1]
    c = c or (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); f = col if callable(col) else (lambda u, v: cg(col)); g = [f(*p) for p in P]; e = [cg(edge)] * len(P) if edge else [(mix(q[0], '#2A1E18', .32), q[1]) for q in g]
    I = [(c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k) for p in P]; b.loft([[at(*p) for p in P], [at(*p, th * .72) for p in P], [at(*p, th + puff * .45) for p in I]], [e, g, [f(*p) for p in I]], at(*c) if back else None, at(*c, th + puff), ca=e[0], cb=cg(mid) if mid else f(*c))


def cloth(b, f, us, vs, col, back=None, th=.022, both=True):
    """a sheet seen from both sides: f(u, v) -> point, us and vs the grid lines (put two close together for a hard stripe)"""
    us = [i / us for i in range(us + 1)] if isinstance(us, int) else us; vs = [i / vs for i in range(vs + 1)] if isinstance(vs, int) else vs; e = .02; n, m = len(us), len(vs); V, F, C = [], [], []
    for s in (1, -1):
        for v in vs if both or s > 0 else ():
            for u in us:
                p = f(u, v); d = (f(u + e, v) - f(u - e, v)).cross(f(u, v + e) - f(u, v - e)); V.append(p + d.normalized() * th * .5 * s); q = cg(col(u, v)); C.append(q if s > 0 else (cg(back(u, v)) if back else (mix(q[0], '#2A1E18', .25), q[1])))
    at = lambda s, i, j: s * n * m + j * n + i
    for j in range(m - 1):
        for i in range(n - 1): F += [(at(0, i, j), at(0, i + 1, j), at(0, i + 1, j + 1), at(0, i, j + 1))] + both * [(at(1, i, j), at(1, i, j + 1), at(1, i + 1, j + 1), at(1, i + 1, j))]
    for i in range((n - 1) * both): F += [(at(1, i, 0), at(1, i + 1, 0), at(0, i + 1, 0), at(0, i, 0)), (at(0, i, m - 1), at(0, i + 1, m - 1), at(1, i + 1, m - 1), at(1, i, m - 1))]
    for j in range((m - 1) * both): F += [(at(0, 0, j), at(0, 0, j + 1), at(1, 0, j + 1), at(1, 0, j)), (at(1, n - 1, j), at(1, n - 1, j + 1), at(0, n - 1, j + 1), at(0, n - 1, j))]
    b.add(V, F, C)


FIRE = ['#FFF3B8', '#FFD860', '#FF9E32', '#EE5A1E']
def tongue(b, p, h, r, cols=FIRE, lean=(0, 0), curl=.25, seg=6, ph=0.0, sq=.8):
    """one lick of flame: fat near the foot, a curled tip"""
    p = Vector(p); prof = ((0, .62), (.16, 1.0), (.36, .92), (.58, .60), (.80, .26)); at = lambda t: p + Vector((lean[0] * t * t + curl * r * math.sin(t * 5 + ph), lean[1] * t * t, h * t)); g = grad(cols, 0)
    ring_ = lambda k, a: Vector((r * k * math.cos(a), r * k * sq * math.sin(a), 0))
    b.loft([[at(t) + ring_(k, TAU * j / seg + ph) for j in range(seg)] for t, k in prof], [g(t) for t, _ in prof], at(0) - Z * r * .1, at(1), ca=g(0), cb=g(.999))


def wedges(b, prof, cols, N, p=(0, 0, 0), per=2, a0=0.0, sq=1.0, top=None):
    """a lathe in N slices with hard colour edges: cushions, umbrellas, rosettes. prof from the bottom up, top = height of the middle"""
    p = Vector(p)
    for i in range(N):
        c = cg(cols[i % len(cols)]); A_ = [a0 + TAU * (i + j / per) / N for j in range(per + 1)]; b.loft([[p + Vector((r * math.cos(a), r * sq * math.sin(a), z)) for a in A_] for r, z in prof], [(mix(c[0], INK, .28), c[1])] + [c] * (len(prof) - 1), None, None if top is None else p + Z * top, closed=False)


def sized(b, k): b.V = [v * k for v in b.V]; return b
def fires(n): b = Bag(n + 'g', glow('#FFB95C', 1.8)); NOAO.add('~' + n + 'g'); return b
def warm(b, p, r, col='#FF9A48', k=.5, i0=0):
    """firelight rubbed onto whatever stands near it"""
    p = Vector(p)
    for i in range(i0, len(b.C)): t = max(0, 1 - (b.V[i] - p).length / r); c = cg(b.C[i]); b.C[i] = (mix(c[0], mix(c[0], col, .75), k * t * 1.6), c[1])
def stick(b, pts, r, c1=DRIFT[0], c2=DRIFT[1], seg=6, per=2, g=.10, **k): return b.tube(pts, r, grain(c1, c2, 17), seg=seg, per=per, grain=g, **k)
def bow(b, at, s, col, knot=None):
    """a ribbon bow: two pinched loops and a knot"""
    for q in (-1, 1): press(b, lift(at, r=q * .12), [(q * .02 * s, -.05 * s), (q * .50 * s, -.26 * s), (q * .58 * s, .02 * s), (q * .46 * s, .27 * s), (q * .02 * s, .05 * s)], .05 * s, (col, .15), puff=.06 * s, k=.7)
    b.dome(at(0, 0, .03 * s), at(0, 0, 1) - at(0, 0, 0), .12 * s, .10 * s, (knot or mix(col, '#2A1E18', .25), .15), seg=5)
def pinned(P, k):
    """points along a smooth line"""
    P = [Vector(p) for p in P]; n = len(P); return [K._cr(*[P[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2)], q / k) for i in range(n - 1) for q in range(k)] + [P[-1]]


# ================================================================ props
@prop('candleJar')
def candle_jar(n):
    """a jam jar with a candle stub, twine round the neck. The glass is lit from inside, so the belly is in the glow material"""
    b, g, f = Bag(n), Bag(n + 'g', glow('#FFC46A', 1.2)), fires(n + 'f'); NOAO.add('~' + n + 'g'); S = 12; GL, W = '#A9CDBF', '#FFE7A8'
    turned(b, [(.172, .0), (.205, .02), (.208, .07)], [(mix(GL, INK, .35), .5), (GL, .7), (mix(GL, '#FFFFFF', .2), .7)], S=S)
    turned(g, [(.208, .07), (.207, .15), (.196, .255)], [('#93B08E', 0), ('#F2BC62', 0), ('#A9B98A', 0)], S=S)
    turned(b, [(.196, .255), (.158, .300), (.166, .318), (.158, .336), (.186, .348), (.186, .378), (.150, .380)], [(mix(GL, '#FFFFFF', .2), .7), (GL, .7), ('#C79A5C', .1), (GL, .6), ('#D6EBE0', .75), ('#E6F4EC', .75), (mix(GL, W, .4), .7)], S=S)
    turned(g, [(.150, .380), (.140, .30), (.150, .20)], [('#D9A860', 0), ('#F7C56C', 0), ('#FFDD8E', 0)], S=S, z=.20)
    turned(b, [(.088, .20), (.082, .39), (.062, .425)], [('#F6E3BC', .4), ('#FBEFD2', .4), ('#FFF3CE', .4)], S=7, z=.41, a=None)
    bow(b, on((.01, -.170, .318), (0, -1, .1)), .17, '#C2492F'); tongue(f, (0, 0, .425), .150, .046, ['#FFF6CC', '#FFE48A', '#FFB648', '#F98A2C'], seg=6)
    return A(n, {'body': (None, [b.obj(), g.obj()]), 'flame': (Vector((0, 0, .42)) * U, [f.obj()])})


def kite_tail(b, P, cols, k=5):
    """string with bows, hanging in a lazy S"""
    b.tube(P, .016, ('#F3EBDA', .1), seg=4, per=3); q = pinned(P, 6); m = len(q) - 1
    for i in range(k): j = int(m * (i + .9) / (k - .1)); T = (q[min(m, j + 1)] - q[max(0, j - 1)]).normalized(); bow(b, on(q[j] - Y * .02, (0, -1, 0), math.atan2(-T.x, -T.z) * -.8), .44 - .03 * i, cols[i % len(cols)])


@prop('kiteA')
def kite_fish(n):
    """a fish flying nose up, sewn from three cloths on two canes"""
    b, t = Bag(n), Bag(n + 't'); at = on((0, 0, 0)); O, D, C_ = '#E8713A', '#B8432A', '#F7E3B0'; bow_ = lambda u, v: -.55 * (u * u * .16 + v * v * .5)     # cloth pulled back by the wind
    face = lambda w0: (lambda u, v, w=0: at(u, v, w + w0 + bow_(u, v)))
    b.tube([(-.80, .05, .02), (0, .05, .0), (.80, .20, -.02)], .022, ('#C99B54', .2), seg=4, per=2); b.tube([(-.10, .06, -.56), (-.14, .05, 0), (-.08, .06, .58)], .022, ('#C99B54', .2), seg=4, per=2)
    press(b, face(-.02), soft([(-.40, .20), (-.22, .50), (.02, .57), (.18, .47), (.32, .12)], 2), .03, (MUSTARD, .15), c=(-.06, .28)); press(b, face(-.02), soft([(-.25, -.20), (-.16, -.48), (.02, -.55), (.12, -.42), (.22, -.12)], 2), .03, (MUSTARD, .15), c=(-.02, -.30))
    for s in (1, -1): press(b, face(-.01), soft([(.36, .0), (.60, s * .10), (.80, s * .43), (.63, s * .36), (.42, s * .16)], 2), .03, (TEAL, .2), c=(.56, s * .17)); press(b, face(.02), [(.50, s * .09), (.565, s * .11), (.70, s * .345), (.64, s * .335)], .016, (C_, .15), back=False)
    B_ = soft([(-.80, .0), (-.64, -.20), (-.36, -.33), (-.05, -.32), (.24, -.19), (.44, -.06), (.44, .08), (.24, .21), (-.05, .34), (-.36, .35), (-.64, .22)], 2)
    press(b, face(0), B_, .045, lambda u, v: (mix(O, C_, sm(-.02, -.16, v + .05 * math.sin(u * 6))), .15), c=(-.2, .0), puff=.03)
    for x, w in ((-.09, .30), (.10, .24), (.28, .14)): press(b, face(.045), [(x - .045, w * .95), (x - .085, .02), (x - .055, -w * .50), (x + .02, -w * .58), (x - .005, .02), (x + .035, w * .90)], .02, (D, .15), back=False, puff=.004, c=(x - .035, .06))
    press(b, face(.05), soft([(-.36, .05), (-.40, -.12), (-.22, -.20), (-.10, -.12), (-.20, .0)], 1), .035, (MUSTARD, .15), back=False)
    e = lift(face(.05), -.52, .08); press(b, e, disc(.118, 10), .035, (MILK, .5), back=False); press(b, lift(e, -.012, -.006, .035), disc(.066, 8), .028, (INK, .9), back=False, puff=.012); b.dome(e(-.035, .025, .075), (0, -1, 0), .022, .012, ('#FFFFFF', .9), seg=5)
    b.tube([face(.055)(-.735, -.045), face(.065)(-.66, -.075), face(.065)(-.585, -.06)], .016, (D, .3), seg=4, per=2)
    A0 = Vector((.10, .03, -.38)); kite_tail(t, [A0, A0 + Vector((.10, 0, -.32)), A0 + Vector((-.06, 0, -.72)), A0 + Vector((.12, 0, -1.10)), A0 + Vector((.02, 0, -1.46))], [TEAL, MUSTARD, RED], 4)
    return A(n, {'body': (None, [b.obj()]), 'tail': (A0 * U, [t.obj()])})


@prop('kiteB')
def kite_ray(n):
    """a diamond with a ray's pale, pleased face"""
    b, t = Bag(n), Bag(n + 't'); at = on((0, 0, 0)); face = lambda w0: (lambda u, v, w=0: at(u, v, w + w0 - .20 * abs(u) ** 1.5 - .05 * v * v)); BL, C_ = '#3D6FA0', '#FBEBCB'
    b.tube([(-.80, .20, .08), (0, .05, .10), (.80, .20, .08)], .022, ('#C99B54', .2), seg=4, per=2); b.tube([(0, .05, .80), (0, .04, 0), (0, .06, -.84)], .022, ('#C99B54', .2), seg=4, per=2)
    out = [(0, .78), (-.24, .60), (-.52, .32), (-.80, .08), (-.55, -.10), (-.26, -.42), (0, -.80), (.26, -.42), (.55, -.10), (.80, .08), (.52, .32), (.24, .60)]; press(b, face(0), soft(out, 2), .04, lambda u, v: (mix(BL, '#274B74', sm(.30, .78, abs(u))), .15), puff=.02, c=(0, .02))
    press(b, face(.045), soft([(0, .58), (-.22, .42), (-.42, .20), (-.52, .09), (-.36, -.06), (-.16, -.30), (0, -.56), (.16, -.30), (.36, -.06), (.52, .09), (.42, .20), (.22, .42)], 2), .03, lambda u, v: (mix(C_, '#F2BFA2', sm(.22, .5, abs(u)) * .7), .15), back=False, puff=.02, c=(0, .05))
    f = face(.075)
    for s in (-1, 1):
        press(b, lift(f, s * .165, .22), disc(.062, 9, 1.15), .03, (INK, .9), back=False, puff=.02); b.dome(f(s * .165 - .02, .25, .05), (0, -1, 0), .02, .012, ('#FFFFFF', .9), seg=5); press(b, lift(f, s * .295, .085), disc(.06, 8, .75), .012, ('#EE9384', .1), back=False)
        for i in range(3): press(b, lift(f, s * (.155 - .025 * i), -.13 - .075 * i, r=s * .35), rect(.085, .022), .014, ('#C98C78', .1), back=False, puff=.002)
        press(b, face(.045), [(s * .60, .155), (s * .66, .125), (s * .64, .03), (s * .58, .0)], .02, (MUSTARD, .15), back=False)
    b.tube([f(-.16, .115), f(-.09, .045, .012), f(0, .02, .014), f(.09, .045, .012), f(.16, .115)], .022, ('#A34A3E', .3), seg=5, per=2)
    A0 = Vector((0, .05, -.80)); kite_tail(t, [A0, A0 + Vector((-.10, 0, -.30)), A0 + Vector((.10, 0, -.68)), A0 + Vector((-.08, 0, -1.04)), A0 + Vector((.05, 0, -1.36))], [RED, MUSTARD, '#3D6FA0'], 4)
    return A(n, {'body': (None, [b.obj()]), 'tail': (A0 * U, [t.obj()])})


BIRDS = {'gull': (MILK, '#9FB0B8', '#E9A03A'), 'cormorant': ('#33404A', '#4E6470', '#E3B34A'), 'oyster': ('#F3EBDD', '#2C2B30', '#E2502E'), 'plover': ('#EBD2A4', '#B98448', '#3A3230')}
def painted(b, at, s, kind, flip=1, legs=True):
    """a bird as a child would cut it out: body, wing, beak, two legs"""
    c, w, k = BIRDS[kind]; f = lambda P: [(flip * x * s, y * s) for x, y in P]; g = .15
    if legs: [press(b, at, f([(x - .014, -.40), (x + .018, -.40), (x + .018, -.14), (x - .014, -.14)]), .02 * s, (k, g), back=False) for x in (-.02, .10)]
    press(b, at, f([(-.72, .12), (-.52, .04), (-.50, .17), (-.60, .19)]), .05 * s, (k, .3), back=False)
    B_ = [(-.54, .12), (-.44, .0), (-.28, -.12), (.02, -.20), (.28, -.12), (.62, .10), (.36, .12), (.10, .13), (-.14, .14), (-.24, .26), (-.38, .32), (-.50, .25)]; press(b, at, f(B_), .06 * s, (w if kind == 'oyster' else c, g), back=False, puff=.05 * s, c=(flip * -.08 * s, 0))
    if kind == 'oyster': press(b, lift(at, 0, 0, .05 * s), f([(-.34, -.06), (-.20, -.15), (.04, -.20), (.30, -.10), (.44, .02), (.0, -.01)]), .03 * s, (c, g), back=False)
    press(b, lift(at, 0, 0, .07 * s), f([(-.14, .03), (.02, -.09), (.26, -.05), (.56, .12), (.24, .12), (.0, .12)]), .035 * s, (mix(w, INK, .35) if kind == 'oyster' else w, g), back=False)
    b.dome(at(flip * -.40 * s, .19 * s, .075 * s), at(0, 0, 1) - at(0, 0, 0), .045 * s, .03 * s, (RED if kind == 'oyster' else INK, .9), seg=5)


@prop('tallyBoard')
def tally(n):
    """the bird count: a slate on an easel, four birds down the side and what the village has seen of each"""
    b = Bag(n); R = b.R; T = .17; tilt = lambda x, z, w=0: Vector((x, -.20 + (z - .55) * T - w, z)); at = lambda u, v, w=0: tilt(u, v) + Vector((0, -math.cos(T), math.sin(T))) * w; FR = ['#A9764A', '#8E5F3A']
    for s in (-1, 1): stick(b, [(s * .74, -.36, .0), (s * .58, -.06, 1.1), (s * .40, .13, 2.12)], [.058, .055, .048], *FR, tip=.4)
    stick(b, [(0, .74, .0), (.02, .42, 1.1), (0, .14, 2.10)], [.058, .055, .048], *FR, tip=.4); stick(b, [(-.48, .11, 1.98), (.48, .12, 2.0)], .05, *FR, tip=.4)
    W_, z0, z1 = 1.42, .56, 1.92; zm = (z0 + z1) / 2; press(b, lift(at, 0, zm, .02), soft(rect(W_, z1 - z0), 1), .07, ('#2F4A48', .10), edge=('#1E302F', .1), k=.95, puff=.004)
    for q0, q1, w in (((-W_ / 2 - .05, z0), (W_ / 2 + .05, z0 + .01), .13), ((-W_ / 2 - .04, z1), (W_ / 2 + .05, z1 - .02), .12), ((-W_ / 2, z0), (-W_ / 2 + .01, z1), .11), ((W_ / 2, z0), (W_ / 2 - .01, z1), .11)): plank(b, at(*q0, .07), at(*q1, .07), w, .10, '#B98652', up=at(0, 0, 1) - at(0, 0, 0), segs=2, end='#D9B27C')
    CH = ('#F4F1E4', .0); f = lift(at, 0, 0, .092)
    def mark(x, y, h, r=0.0): press(b, lift(f, x, y, r=r + R.uniform(-.10, .10)), rect(.030, h, R, .004), .014, CH, back=False, puff=.002)
    for i, (kind, m) in enumerate((('gull', 9), ('oyster', 6), ('cormorant', 3), ('plover', 12))):
        y = z1 - .24 - .295 * i; painted(b, lift(f, -.47, y), .27, kind, -1); x = -.20
        for j in range(m):
            if j % 5 == 4: mark(x - .125, y, .30, -1.02); x += .06
            else: mark(x, y, .17); x += .062
    plank(b, at(-.62, z0 - .03, .16), at(.62, z0 - .02, .16), .15, .05, '#A9764A', end='#D9B27C'); [b.tube([at(x, z0 + .03, .17 + .02 * i), at(x + .13, z0 + .03, .15)], .024, (c, .0), seg=5, per=1) for i, (x, c) in enumerate(((-.3, '#F6F1E6'), (.05, '#F2B8A8')))]
    cloth(b, lambda u, v: at(.42 + .20 * u, z0 - .02 - .26 * (1 - v), .24 + .03 * math.sin(u * 7 + v * 2)), 3, 2, lambda u, v: (mix('#D8D6CC', '#8FB9C8', .5 * (1 - v)), .05))
    g_ = on((-.02, .10, 2.11), (0, -1, .1)); painted(b, lift(g_, .02, .13), .36, 'gull', 1); return A(n, [b.obj()])


def tin(b, p, r, h, col, S=13, label=None):
    """an open paint tin, paint to the brim and down the side"""
    x, y, z = p; M = '#A8ADB0'; turned(b, [(r * .95, 0), (r, .015), (r, h * .06), (r * .97, h * .10), (r * .97, h * .86), (r, h * .90), (r * 1.05, h * .97), (r * 1.0, h), (r * .90, h * .98), (r * .88, h * .90)], [(mix(M, INK, .4), .5), (M, .5), (M, .5), (label or '#C8C2B4', .3), (label or '#C8C2B4', .3), (M, .5), (mix(col, '#FFFFFF', .1), .6), (mix(col, '#FFFFFF', .25), .6), (mix(col, INK, .25), .6), (col, .75)], S=S, p=p, z=h * .90)
    R = b.R
    for i in range(3): a = -1.57 + (i - 1) * .62 + R.uniform(-.15, .15); l = h * R.uniform(.3, .72); q = Vector(p) + pol(r * 1.03, a, h); b.tube([q + Z * .01, q - Z * l * .5, q - Z * l], [r * .13, r * .10, r * .14], (col, .7), seg=5, per=1, flat=.6, up=pol(1, a))


def brush(b, p, d, up, l, col, hair='#C9A56A', wood='#C0793C'):
    """a fat round-shouldered brush: handle, ferrule, loaded hair. p is the tip of the hair, d points up the handle"""
    p, d = Vector(p), Vector(d).normalized(); up = Vector(up); q = lambda t: p + d * l * t
    b.tube([q(.02), q(.12), q(.27)], [l * .05, l * .088, l * .080], lambda t: (mix(col, hair, sm(.45, .8, t)), .5), seg=7, per=2, flat=.45, up=up, tip=.3); b.tube([q(.27), q(.40)], [l * .088, l * .078], ('#B9C0C4', .6), seg=7, per=1, flat=.5, up=up, tip=.1); b.tube([q(.40), q(.52), q(.72), q(.93)], [l * .062, l * .040, l * .034, l * .050], grain(wood, mix(wood, '#5A3520', .35), 9), seg=6, per=2, flat=.7, up=up)


def splat(b, at, r, col, R, seg=12):
    """a drip that landed: flat, glossy, uneven"""
    ph = R.uniform(0, 6); k_ = lambda a: r * (1 + .16 * math.sin(3 * a + ph) + .10 * math.sin(2 * a + ph * 2)); P = [(k_(a) * math.cos(a), k_(a) * math.sin(a)) for a in [TAU * i / seg for i in range(seg)]]; press(b, at, P, .012, (col, .7), edge=(col, .7), back=False, puff=.012, k=.8)


CRUST = ['#8A4A1E', '#C07A32', '#E3A654', '#F6DDA6']
def fish_loaf(n):
    """the middle of the table: a loaf in the shape of a bream, scales snipped with scissors"""
    k = Clay(n, 3, warp=.012, wf=2, k=.09); k.ball((-.10, 0, .10), (.52, .245, .175), CRUST[1]); k.ball((-.46, 0, .10), (.24, .19, .145), CRUST[1]); k.ball((.38, 0, .08), (.20, .10, .10), CRUST[1])
    for s in (-1, 1): k.log([(.46, s * .02, .08), (.62, s * .13, .08), (.76, s * .25, .06)], [.085, .095, .055], CRUST[1]); k.log([(-.02, s * .20, .07), (.10, s * .32, .06), (.22, s * .34, .05)], [.08, .07, .035], CRUST[1])
    for s in (-1, 1): [k.score((.58 + .05 * i, s * (.09 + .05 * i), .16), (.70 + .02 * i, s * (.14 + .10 * i), .14), .022, .018, n=4) for i in (0, 1)]
    k.log([(-.70, -.05, .11), (-.62, .0, .135), (-.70, .05, .11)], .018, None, k=.015, sub=True)
    def f(P, N, C, G, K_):
        C = C * (1 + .12 * pn(P, 5, 2))[:, None]; C = cmix(C, CRUST[2], ns(.10, .24, P[:, 2]) * .7); C = cmix(C, CRUST[0], ns(.10, .02, P[:, 2]) * .7); C = cmix(C, CRUST[0], ns(.10, .5, K_) * .25); return cmix(C, CRUST[3], ns(-.03, -.35, K_) * ns(.06, .13, P[:, 2]) * .9), G * 0 + .28
    o = k.skin(760, .02, f, floor=0.0, lump=.006, lf=5, fine=.003, ff=20); sk = Skin(o); b = Bag(n + 's'); P_ = (CRUST[3], .15)
    for i in range(6):      # scales: points of dough snipped up with scissors, pale where the crust tore
        x = -.22 + .115 * i; w = .185 * (1 - .10 * i)
        for y in ((-.66, 0, .66), (-.99, -.33, .33, .99))[i % 2] if i < 5 else (0,): p, m = sk.down(x, y * w); d = (X * .9 + m * .55).normalized(); s_ = m.cross(X).normalized(); q = p - m * .012; b.loft([[q - X * .055, q - s_ * .050, q + d * .075, q + s_ * .050]], [[(CRUST[1], .25), (CRUST[2], .2), P_, (CRUST[2], .2)]], None, q + m * .034 + X * .005, cb=(CRUST[2], .25))
    for s in (-1, 1):
        for i in range(3): a = Vector((.56 + .07 * i, s * (.08 + .055 * i), 0)); e = a + Vector((.10, s * .035, 0)); b.tube([sk.down(p.x, p.y)[0] + Z * .004 for p in (a, (a + e) / 2, e)], .013, P_, seg=4, per=1)
    b.tube([sk.down(-.36 - .055 * math.cos(y * 8), y)[0] + Z * .004 for y in (-.17, -.09, 0, .09, .17)], .015, P_, seg=4, per=1)
    for y in (-.105, .105): p, m = sk.down(-.50, y); b.dome(p, m, .046, .020, (CRUST[3], .2), seg=8); b.dome(p + m * .012, m, .028, .020, (INK, .9), seg=6)
    return [o, b.obj()]


def plate(b, x, y, z, r, rim, S=10): turned(b, [(r * .96, .0), (r, .042), (r * .90, .040), (r * .66, .020)], [(MILK, .6), (rim, .6), (MILK, .6), ('#E9E4D6', .6)], S=S, p=(x, y, z), z=.018)
def jug(b, p, s, body, band, a=0.0):
    """a fat jug: spout to one side, handle to the other"""
    p = Vector(p); S = 11; i0 = len(b.V); turned(b, [(.12, .0), (.19, .06), (.205, .16), (.17, .27), (.115, .35), (.12, .41), (.135, .435), (.105, .43), (.09, .33)], [(mix(body, INK, .25), .5), (body, .6), (band, .6), (body, .6), (body, .6), (body, .6), (mix(body, '#FFFFFF', .3), .6), (body, .6), (mix(body, INK, .6), .4)], S=S, z=.33)
    for i in range(i0, len(b.V)): v = b.V[i]; t = sm(.33, .43, v.z) * max(0, math.cos(math.atan2(v.y, v.x))) ** 6; v.x += .075 * t; v.z += .02 * t
    b.tube([(-.11, 0, .38), (-.24, 0, .38), (-.28, 0, .26), (-.19, 0, .12)], [.026, .030, .030, .026], (body, .6), seg=5, per=2); M = Matrix.Rotation(a, 3, 'Z')
    for i in range(i0, len(b.V)): b.V[i] = p + M @ (b.V[i] * s)
def mug(b, p, col, a, inside='#6E4426'):
    turned(b, [(.070, .0), (.078, .02), (.078, .14), (.064, .14), (.062, .10)], [(mix(col, INK, .3), .5), (col, .6), (mix(col, '#FFFFFF', .3), .6), (col, .5), (inside, .7)], S=8, p=p, z=.10); d = pol(1, a); b.tube([Vector(p) + d * .07 + Z * .12, Vector(p) + d * .125 + Z * .10, Vector(p) + d * .115 + Z * .05, Vector(p) + d * .07 + Z * .03], .015, (col, .6), seg=3, per=1)
def pie(b, p, r, kind):
    """a deep pie in an enamel dish. star: with sardines looking out of it, as it should be"""
    x, y, z = p; S = 16; c = (CRUST[1], .3); turned(b, [(r * .78, .0), (r * .98, .10), (r * 1.06, .125), (r * 1.02, .135)], [('#8FA9B0', .5), ('#E9E4D6', .6), ('#3D6FA0', .6), (MILK, .6)], S=S, p=p)
    turned(b, [(r * 1.0, .125), (r * .97, .175), (r * .84, .165), (r * .55, .205)], [[(mix(CRUST[0], CRUST[2], .2 + .5 * (j % 2)), .25) for j in range(S)], [(mix(CRUST[1], CRUST[3], .7 * (j % 2)), .25) for j in range(S)], c, (CRUST[2], .3)], S=S, p=p, z=.225)
    if kind == 'star':
        for i in range(5):
            a = TAU * i / 5 + .3; q = Vector(p) + pol(r * .52, a, .16); d = pol(.42, a, 1).normalized(); b.tube([q, q + d * .10, q + d * .19], [.050, .054, .026], lambda t: (mix('#7E97A6', '#C9D6DA', .5 + .5 * math.sin(t * 5)), .7), seg=6, per=1, tip=.6)
            for s in (-1, 1): m = d.cross(pol(1, a)).normalized() * s; b.dome(q + d * .125 + m * .044, m, .020, .012, (INK, .9), seg=5)
    else:
        for i in range(3): press(b, on((x, y, z + .205), (0, 0, 1), TAU * i / 6), rect(.022, r * 1.35), .022, (CRUST[3], .2), back=False, puff=.006)
        bead(b, (x, y, z + .225), Z, .045, (CRUST[2], .3), seg=7)
def cob(b, p, r, a, h=.75):
    p = Vector(p); bead(b, p, Z, r, (CRUST[1], .2), top=(CRUST[2], .2), h=h, seg=11, sq=.85, spin=a)
    for q in (-.35, 0, .35): d = pol(1, a); s_ = pol(1, a + 1.57); b.tube([p + d * r * q + s_ * r * t + Z * r * h * z for t, z in ((-.42, .80 - .2 * abs(q)), (0, 1.0 - .25 * abs(q)), (.42, .80 - .2 * abs(q)))], r * .07, (CRUST[3], .1), seg=4, per=1, flat=.6)


@prop('feast')
def feast(n):
    """the long table: somebody's front door and three planks on trestles, and everything anybody could bake"""
    b = Bag(n); R = random.Random(8); T = .95; DO, FR = '#4E8296', '#5F97A8'
    for x in (-1.85, .25, 1.95):
        for s in (-1, 1): plank(b, (x - .16, s * .62, 0), (x + .06, s * .34, T - .09), .12, .07, '#9A7148', up=(1, 0, .2), segs=1); plank(b, (x + .20, s * .62, 0), (x - .02, s * .34, T - .09), .12, .07, '#8A6440', up=(1, 0, .2), segs=1)
        plank(b, (x + .02, -.62, T - .13), (x + .02, .62, T - .13), .12, .09, '#A97C50', segs=1)
    # the door, still with its knob, hinges and letter flap
    cube(b, (-1.62, 0, T - .055), (1.96, 1.40, .07), mix(DO, INK, .18), jit=.004, cut=.02, tone=0)
    for y, w in ((-.61, .20), (0, .16), (.61, .20)): plank(b, (-2.60, y, T - .015), (-.64, y, T - .015), w, .035, (FR), segs=2, wob=.004, end=FR)
    for x, w in ((-2.50, .22), (-1.62, .20), (-.74, .20)): plank(b, (x, -.70, T - .012), (x, .70, T - .012), w, .035, FR, segs=2, wob=.004, end=FR)
    for y in (.72,): [plank(b, (x, y - .10, T + .008), (x, y + .02, T + .008), .16, .02, '#3A3F44', segs=1) for x in (-2.2, -.98)]
    bead(b, (-1.62, -.655, T + .02), Z, .055, (BRASS, .7), top=('#F6D98A', .7), h=1.2, seg=8)
    for i, (y, w, c, x1) in enumerate(((-.53, .44, '#C99A62', 2.52), (-.06, .46, '#B4844E', 2.64), (.40, .43, '#D3A970', 2.56))): plank(b, (-.62, y, T - .035), (x1, y + .01, T - .035), w, .075, c, segs=3, wob=.008, end='#E6CB9C')
    # the cloth hangs down in front, where the camera sees it
    W0, W1 = -1.22, 1.38; hem = lambda u: .035 * math.sin(u * 22 + .6)
    def lay(u, v):
        s = (v - .5) * 2; k = abs(s); y = min(k / .62, 1) * .775 + .035 * sm(.62, 1, k); z = T + .014 - max(0, k - .62) / .38 * .40; return Vector((W0 + (W1 - W0) * u + .03 * s, math.copysign(y + hem(u) * sm(.62, 1, k) * 1.1, s), z + .006 * math.sin(u * 9) * (k < .62)))
    BL = '#4F86A6'; us = [0, .045, .05, .10, .105, .30, .5, .70, .895, .90, .95, .955, 1]; cloth(b, lay, us, [0, .045, .05, .095, .10, .19, .25, .81, 1], lambda u, v: ((BL if .047 < u < .102 or .897 < u < .952 or .047 < v < .097 else MILK), .08), th=.02, both=False)
    # food, middle lane first
    cube(b, (.04, .0, T + .035), (1.72, .58, .05), '#9A6A3C', jit=.01, cut=.12, tone=0); Zf = T + .055; lf = fish_loaf(n + 'loaf'); move(lf, Vector((.04, 0, Zf)) * U)
    pie(b, (-1.62, .02, T + .005), .30, 'star'); pie(b, (1.62, .04, T + .005), .28, 'lid'); jug(b, (-2.22, .08, T), 1.0, '#E9DFC8', '#3D6FA0', -2.4); jug(b, (2.24, .16, T), 1.12, '#C8613C', '#F0DDB4', -.7)
    turned(b, [(.10, .0), (.20, .09), (.225, .13), (.19, .11)], [('#8E6236', .3), ('#B98652', .3), ('#D3A970', .3), ('#8E6236', .3)], S=12, p=(1.16, .10, T + .014), z=.08); [bead(b, Vector((1.16, .10, T + .13)) + pol(.10 * (i > 0), i * 1.257, .06 * (i == 0)), (.2, -.2, 1), .068, ((RED, '#E0912E', '#C7C04A')[i % 3], .5), h=1.4, seg=7) for i in range(6)]
    cob(b, (-1.08, .16, T + .014), .165, .4); cob(b, (1.92, -.12, T), .13, 1.2)
    # ten places
    XS = (-2.18, -1.13, -.02, 1.06, 2.12); RM = ['#3D6FA0', '#C8503A', '#3E7E78', '#D9A441', '#9A86B0']; pl = [(x + R.uniform(-.04, .04), s * .52, s) for s in (-1, 1) for x in XS]
    for i, (x, y, s) in enumerate(pl):
        z = T + (.016 if -1.3 < x < 1.4 else .004); plate(b, x, y, z, .205, RM[(i * 3) % 5]); q = Vector((x, y, z + .02))
        if i in (0, 6): press(b, on(q + pol(.03, 1), (0, 0, 1), i * .9), [(-.12, -.05), (.12, -.05), (.0, .15)], .075, (CRUST[2], .2), edge=('#B5472E', .4), back=False, puff=.012)
        if i in (1, 8): [press(b, on(q + Vector((-.03 + .06 * j, .02 * j, .01 + .02 * j)), (.15, 0, 1), .3 + .5 * j), soft([(-.08, -.07), (.08, -.07), (.085, .04), (.0, .085), (-.085, .04)], 1), .03, ('#F6E3B8', .1), edge=(CRUST[1], .1), back=False, puff=.004) for j in (0, 1)]
        if i in (2, 4, 7): [b.tube([q + Vector((-.13, -.03 + .07 * j, .02)), q + Vector((-.03, -.05 + .07 * j, .03)), q + Vector((.08, -.03 + .07 * j, .025)), q + Vector((.14, -.02 + .07 * j, .025))], [.018, .034, .022, .034], ('#8FA6B2', .7), seg=5, per=1, flat=.7) for j in (0, 1)]
        if i in (3, 9): [bead(b, q + pol(.06, 2.1 * j), Z, .055, ((MOSS, '#E0912E', RED)[j], .5), h=1.3, seg=7) for j in range(3)]
        if i not in (4, 5, 7, 9): mug(b, (x + .28, y - .06 * s, z - .004), ('#E9DFC8', '#6E95A6', '#C8613C', '#D9A441')[i % 4], R.uniform(-.8, .8))
    return A(n, [b.obj()] + lf)


@prop('paintPots')
def paint_pots(n):
    b = Bag(n); R = random.Random(4); BL, RD, YL = '#2F78A8', '#D2452F', '#EDB23C'
    for i, (y, c) in enumerate(((-.27, '#BFA27A'), (.02, '#A98A62'), (.30, '#C7AC84'))): plank(b, (-.54 + .02 * i, y, .035), (.53 - .03 * (i == 1), y + .02, .035), .285, .07, c, segs=3, wob=.012, end='#DEC79C')
    for p, r, h, c, l in (((-.27, .14, .07), .185, .34, BL, '#E9DFC8'), ((.17, .20, .07), .205, .40, RD, '#7FA79A'), ((.02, -.16, .07), .150, .25, YL, '#D9C9A8')): tin(b, p, r, h, c, label=l)
    for x, y, r, c in ((-.42, -.24, .075, BL), (-.30, -.34, .04, BL), (.32, -.20, .085, RD), (.44, -.08, .04, RD), (.20, -.35, .05, YL), (-.10, -.36, .035, YL), (.45, .36, .05, MILK), (-.47, .02, .035, RD), (-.03, .36, .05, BL)): splat(b, on((x, y, .072), (0, 0, 1)), r, c, R)
    brush(b, (-.27, .13, .30), (.35, .10, 1), (0, 1, 0), .62, BL); brush(b, (.48, -.36, .115), (-1, .16, .05), (0, 0, 1), .60, RD, wood='#3E7E78'); stick(b, [(.17, .20, .40), (.24, .27, .62), (.27, .30, .80)], [.026, .024, .024], '#D9C29A', '#B99C70', seg=5)
    b.tube([(.17 + .215 * math.cos(a), .20 + .03 * math.cos(a) - .13 * abs(math.sin(a)) - .10, .40 - .21 * math.sin(a)) for a in [math.pi * i / 6 for i in range(7)]], .012, ('#8E969A', .5), seg=4, per=1); return A(n, [b.obj()])



@prop('tub')
def wash_tub(n):
    """a wash tub on its way round the buoy: broom for a mast, bedsheet for a sail"""
    b = Bag(n); S = 18; A_ = .85; q = .66; ST = ['#B98652', '#A8743F', '#C8965E', '#9C6A3A']; HO = ('#7F8C92', .5); b.R.seed(3); tone = [b.R.choice(ST) for _ in range(S)]
    row = lambda k=0: [(mix(tone[j], INK, k), .2) for j in range(S)]; turned(b, [(.62 * A_, -.35), (.70 * A_, -.33), (.80 * A_, -.10), (.83 * A_, -.04), (.86 * A_, .05), (.90 * A_, .16), (.93 * A_, .24), (1.0 * A_, .43), (.99 * A_, .47), (.93 * A_, .46), (.80 * A_, .10)], [row(.5), row(.4), row(.25), HO, HO, row(), row(), row(-.0), [(mix(t, '#F0DDB8', .45), .15) for t in tone], [(mix(t, '#F0DDB8', .3), .15) for t in tone], row(.4)], S=S, a=-.35, z=.08, sq=q)
    turned(b, [(.915 * A_, .20), (.955 * A_, .21), (.975 * A_, .28), (.93 * A_, .29)], [HO, HO, HO, HO], S=S, sq=q)
    for s in (-1, 1): b.tube([(s * .80, -.15, .42), (s * .96, -.12, .52), (s * .99, 0, .56), (s * .96, .12, .52), (s * .80, .15, .42)], .035, ('#8B6A42', .1), seg=5, per=2)
    stick(b, [(-.10, .02, .05), (-.09, .02, .9), (-.07, .02, 1.72)], .042, '#D8B47C', '#B98E54', per=3)
    turned(b, [(.055, 1.62), (.09, 1.66), (.115, 1.72), (.12, 1.73), (.225, 2.04), (.19, 2.08)], [(RED, .2), (RED, .2), (RED, .2), [('#B98A48', .1), ('#E3C584', .1)] * 6, [('#EBD39A', .05), ('#B5853F', .05)] * 6, ('#DDBB74', .05)], S=12, p=(-.07, .02, 0), z=2.06, sq=.55)
    stick(b, [(-.62, -.05, 1.50), (-.05, -.05, 1.55), (.66, -.05, 1.46)], .032, '#C99B54', '#A97C40'); stick(b, [(-.66, -.05, .68), (.0, -.05, .64), (.74, -.05, .66)], .032, '#C99B54', '#A97C40')
    sail = lambda u, v: Vector((-.60 - .03 * v + (1.26 + .06 * (1 - v)) * u, -.09 - .26 * math.sin(math.pi * u) * math.sin(math.pi * (.12 + .80 * v)), .70 + .78 * v + .04 * math.sin(math.pi * u)))
    cloth(b, sail, [0, .20, .21, .33, .34, .5, .66, .67, .79, .80, 1], 5, lambda u, v: (('#6FA0B8' if .205 < u < .335 or .665 < u < .795 else MILK), .1))
    def patch(u, v, w, h, c, r): o = sail(u, v); d = (sail(u + .02, v) - o).cross(sail(u, v + .02) - o).normalized(); a = lift(on(o + d * .012, d, r), 0, 0, 0); press(b, a, soft(rect(w, h, b.R, .02), 1), .016, (c, .1), back=False, puff=.004); [press(b, lift(a, x * w * .5, y * h * .5, .006, r=t), rect(.075, .02), .018, ('#5A3520', .1), back=False, puff=0) for x, y, t in ((-1, .3, 0), (1, -.3, 0), (.3, 1, 1.57), (-.3, -1, 1.57))]
    patch(.44, .62, .34, .28, BRICK, .12); patch(.73, .24, .26, .22, MUSTARD, -.2); b.tube([(.72, -.05, .66), (.80, -.02, .58), (.80, .0, .46)], .014, ('#EADBB8', .1), seg=4, per=1)
    return A(n, [b.obj()])


@prop('tubB')
def tea_chest(n):
    """the other entry: a tea chest with an umbrella up"""
    b = Bag(n); W_, D_ = 1.62, 1.02; ply = ['#D9A968', '#CB9858']; TI = ('#A9B2B6', .55); H = .46
    for s in (-1, 1): plank(b, (-W_ / 2, s * D_ / 2, .05), (W_ / 2, s * D_ / 2, .05), .80, .06, ply[0], up=(0, s, 0), segs=3, wob=.006); plank(b, (s * W_ / 2, -D_ / 2, .05), (s * W_ / 2, D_ / 2, .05), .80, .06, ply[1], up=(s, 0, 0), segs=2, wob=.006)
    plank(b, (-W_ / 2, 0, .04), (W_ / 2, 0, .04), D_, .05, '#8E6236', segs=1); plank(b, (-W_ / 2, 0, -.33), (W_ / 2, 0, -.33), D_, .04, '#6E4A2A', segs=1)
    for x in (-1, 1):
        for y in (-1, 1): plank(b, (x * (W_ / 2 + .005), y * (D_ / 2 + .005), -.35), (x * (W_ / 2 + .005), y * (D_ / 2 + .005), H + .01), .15, .10, TI[0], up=(x, y, 0), segs=1)
    for s in (-1, 1): plank(b, (-W_ / 2 - .03, s * D_ / 2, H), (W_ / 2 + .03, s * D_ / 2, H), .11, .07, TI[0], segs=2, wob=.01); plank(b, (s * W_ / 2, -D_ / 2, H + .005), (s * W_ / 2, D_ / 2, H + .005), .11, .07, TI[0], segs=1)
    f = on((0, -D_ / 2 - .03, .16)); press(b, lift(f, .02, 0), soft([(-.30, .0), (-.10, -.12), (.14, -.12), (.32, .02), (.14, .13), (-.10, .13)], 2), .014, (TEAL, .1), back=False, puff=.004); press(b, lift(f, .02, 0, .014), [(-.24, .0), (.02, -.02), (.25, .02), (.02, .02)], .01, (CREAM, .1), back=False, puff=0); [press(b, lift(f, .02 + x, 0, .014, r=r), [(0, -.012), (.10, -.01), (.10, .01), (0, .012)], .01, (CREAM, .1), back=False, puff=0) for x, r in ((-.08, .8), (.04, .8), (-.08, -.8), (.04, -.8))]      # a leaf, for tea
    # the umbrella: eight panels, handle down in the corner
    ax = Vector((.16, -.30, 1)).normalized(); foot = Vector((-.12, .16, .10)); top = foot + ax * 1.62; u_, v_, _ = frame(ax); N = 8; r_ = .82; P = lambda a, k, z: top + (u_ * math.cos(a) + v_ * math.sin(a)) * r_ * k + ax * z; COLS = [('#D2452F', .25), ('#F5E6C4', .2)]
    b.tube([foot, foot + ax * .8, top + ax * .16], [.034, .03, .026], ('#7A4A2C', .4), seg=6, per=1); b.dome(top + ax * .02, ax, .07, .10, (INK, .4), seg=6)
    for i in range(N):
        a0, am, a1 = [TAU * (i + t) / N + .2 for t in (0, .5, 1)]; prof = ((.03, .02, 0), (.40, -.06, .0), (.74, -.22, .0), (1.0, -.45, .0)); r = []
        for k, z, _ in prof: r.append([P(a0, k, z), P(am, k * .955, z - .015 * k + (.05 if k == 1.0 else 0)), P(a1, k, z)])
        c = COLS[i % 2]; b.loft(r[::-1], [(mix(c[0], INK, .12), c[1]), c, c, c], closed=False); b.loft([[p - ax * .02 for p in q] for q in r], [(mix(c[0], INK, .45), .1)] * 4, closed=False); b.dome(P(a0, 1.0, -.455), P(a0, 1, -.5) - P(a0, .8, -.3), .026, .04, (BRASS, .5), seg=5)
        if i % 2 == 0: b.tube([top - ax * .55, P(a0, .70, -.24)], .012, ('#8E969A', .5), seg=3, per=1, caps=(0, 0))
    b.tube([(.62, .30, .10), (.70, .36, .50), (.80, .44, .92)], .032, ('#B98652', .15), seg=5, per=1); press(b, on((.80, .44, .95), (-.5, -.8, .2), -.2), soft([(-.10, -.05), (.10, -.05), (.12, .26), (-.12, .26)], 1), .05, ('#C8965E', .15))      # a bread peel to steer with
    return A(n, [b.obj()])


@prop('glowBloom')
def moon_jelly(n):
    """a moon jelly just under the surface, lit from inside: four rings of light in a soft bell"""
    b = Bag(n + 'g', glow('#8FE8E4', 1.6)); NOAO.add('~' + n + 'g'); S = 20; R = random.Random(5); ring_ = lambda r, z: [pol(r, TAU * j / S, z) for j in range(S)]; two = lambda c, d: [(c, 0), (mix(c, d, .5), 0)] * (S // 2)
    b.loft([ring_(.60, -.38), ring_(.75, -.31), ring_(.725, -.19), ring_(.62, -.09), ring_(.44, -.01), ring_(.20, .04)], [('#1E5F88', 0), two('#A8ECE4', '#6CC4CC'), two('#62BAC8', '#3E98B4'), two('#2F88AC', '#24749C'), two('#3A97B4', '#2F86A8'), ('#5CC0C8', 0)], None, Vector((0, 0, .05)), cb=('#A8F0E4', 0))
    for i in range(4):      # the four horseshoes
        a = TAU * i / 4 + .5; c = pol(.225, a); q = [c + pol(.125, a + t) for t in (-2.35, -1.7, -1.02, -.34, .34, 1.02, 1.7, 2.35)]; b.tube([Vector((p.x, p.y, .062 - .30 * (p.x * p.x + p.y * p.y))) for p in q], [.032, .044, .051, .054, .054, .051, .044, .032], (('#F3C8F4', '#DE9CE8')[i % 2], 0), seg=4, per=1)
    for j in range(8): a = TAU * j / 8 + .2; b.tube([pol(.71, a, -.30), pol(.77, a + .07, -.50), pol(.70, a + .18, -.74 - .10 * R.random())], [.026, .020, .010], ('#74C8CC', 0), seg=3, per=1, caps=(0, 1))
    for i in range(3): a = TAU * i / 3 + 1.28; strap(b, [pol(.10, a, -.18), pol(.24, a + .15, -.52), pol(.22, a + .5, -.86), pol(.34, a + .7, -1.12)], [.075, .10, .075, .03], lambda t: (mix('#E6D2FA', '#7FA6DC', t), 0), up=pol(1, a), ruff=.04)
    return A(n, [b.obj()])


@prop('soupPot')
def soup_pot(n):
    """soup for a whole street, on three stones over a low fire"""
    b, g = Bag(n), fires(n); R = random.Random(3); PO, S = '#3F5F74', 20
    for i in range(6): a = TAU * i / 6 + .35; stick(b, [pol(.70, a, .06), pol(.36, a + .1, .11), pol(.06, a, .15)], [.070, .078, .06], '#8E6B4A', '#5A3E2C', seg=6, per=1)
    for i in range(9): a = TAU * i / 9 + .1; bead(b, pol(.67 + .04 * (i % 2), a, .05), pol(.4, a, 1), R.uniform(.10, .135), (('#8E8B84', '#7C7F86', '#A29B8E')[i % 3], .1), h=R.uniform(.8, 1.0), seg=8, sq=R.uniform(.75, .95))
    for i in range(3): a = TAU * i / 3 + .52; b.tube([pol(.36, a, .50), pol(.42, a, .30), pol(.45, a, .05)], [.075, .065, .06], ('#2E3A42', .4), seg=6, per=1)
    i0 = len(b.V); turned(b, [(.30, .30), (.46, .34), (.575, .50), (.610, .68), (.585, .88), (.545, 1.00), (.560, 1.05), (.615, 1.09), (.620, 1.13), (.570, 1.145), (.515, 1.10), (.52, .98)], [('#1E2226', .3), ('#2A3036', .35), (mix(PO, INK, .4), .5), (PO, .6), (PO, .6), (mix(PO, INK, .15), .6), ('#F0E6D0', .6), ('#F7EFDC', .6), ('#F0E6D0', .6), ('#E6DAC0', .6), (mix(PO, '#FFFFFF', .2), .5), (mix(PO, INK, .3), .5)], S=S, a=.30)
    turned(b, [(.54, 1.03), (.36, 1.045), (.16, 1.05)], [('#C8622A', .8), ('#E0863A', .8), ('#EB9A48', .8)], S=S, z=1.05)
    for x, y, r, c, q in ((-.26, -.16, .085, '#F08A2C', .5), (.06, -.30, .075, '#F08A2C', .5), (.30, .10, .08, '#F08A2C', .5), (-.10, .14, .10, '#F3DFA8', .7), (.22, -.12, .085, '#F3DFA8', .7), (-.32, .12, .075, '#F3DFA8', .7), (.02, -.08, .05, '#6FA03C', .4), (.14, .30, .05, '#6FA03C', .4), (-.18, -.34, .045, '#6FA03C', .4), (.38, -.18, .04, '#6FA03C', .4)): bead(b, (x, y, 1.045), (R.uniform(-.3, .3), R.uniform(-.3, .3), 1), r, (c, .6), top=(mix(c, '#FFFFFF', .2), .6), h=q, seg=7)
    for s in (-1, 1): b.tube([pol(.57, a + (0 if s > 0 else math.pi), z) * 1.0 for a, z in ((-.28, .88), )] + [Vector((s * .70, -.15, .93)), Vector((s * .74, 0, .94)), Vector((s * .70, .15, .93)), Vector((s * .55, .16, .88))], .036, ('#2E3A42', .5), seg=5, per=2)
    b.tube([(.05, .12, 1.0), (.17, .20, 1.22), (.30, .28, 1.42), (.37, .32, 1.48), (.43, .34, 1.44), (.44, .34, 1.38)], [.034, .032, .034, .036, .032, .028], ('#C2C9CC', .6), seg=6, per=2)
    warm(b, (0, -.35, .22), .62, k=.42)
    for i in range(11):      # licks that curl up past the belly of the pot, orange tips against the blue
        a = TAU * i / 11 - 1.40; h = .54 + .10 * math.sin(i * 2.4); fr = max(0, -math.sin(a)); tongue(g, pol(.53 + .13 * fr, a, .05), h * (1 - .10 * fr), .080, FIRE, lean=pol(.17 * (1 - fr), a), curl=.5, seg=6, ph=i * 1.7)
        if math.sin(a + .28) < .2: tongue(g, pol(.60 + .12 * fr, a + .28, .04), h * .55, .055, ['#FFF6CC', '#FFE680', '#FFC24A', '#FF9A34'], lean=pol(.10 * (1 - fr), a), curl=.5, seg=5, ph=i * 2.7)
    b2 = Bag(n + 'e', glow('#FF6A24', 1.2)); NOAO.add('~' + n + 'e'); turned(b2, [(.42, .07), (.25, .13)], [('#B8381A', 0), ('#F07A2C', 0)], S=9, z=.14); return A(n, {'body': (None, [b.obj(), b2.obj()]), 'flame': (Vector((0, 0, .12)) * U, [g.obj()])})


@prop('stoolA')
def stool(n):
    b = Bag(n); S = 14
    for i in range(3): a = TAU * i / 3 - .52; stick(b, [pol(.13, a, .42), pol(.31, a, .0)], [.050, .042], '#B98652', '#8E5F3A', seg=6, per=1, tip=.1)
    turned(b, [(.24, .375), (.285, .39), (.29, .43), (.26, .445)], [('#8E5F3A', .15), ('#B98652', .2), ('#C8965E', .2), ('#B98652', .2)], S=S, a=.375)
    wedges(b, [(.20, .435), (.275, .465), (.285, .50), (.235, .555), (.11, .582)], [(BRICK, .1), ('#F0DDB4', .1)], 6, a0=.26, top=.568); b.dome((0, 0, .565), Z, .04, .028, (MUSTARD, .2), seg=6)
    b.tube([pol(.288, TAU * j / S, .482) for j in range(S + 1)], .016, (MUSTARD, .15), seg=3, per=1, caps=(0, 0)); return A(n, [b.obj()])


def raft(b, w, d, R, k=4):
    """a few sticks tied side by side, half under water"""
    for i in range(k): y = (i + .5) / k * d - d / 2; stick(b, [(-w / 2 * R.uniform(.88, 1.04), y, .0), (w / 2 * R.uniform(.88, 1.04), y, .01)], d / k * .54, DRIFT[i % 4], DRIFT[(i + 1) % 4], seg=6, per=1, tip=.25)
    for x in (-.30, .30): b.tube([(x * w, -d / 2 - .02, .0), (x * w, -d / 2 + .03, d / k * .62), (x * w, d / 2 - .03, d / k * .62), (x * w, d / 2 + .02, .0)], .018, (RED, .1), seg=4, per=1)


LIT = ['#FFF2BE', '#FFD784', '#F6A548', '#D9702E']
@prop('paperLantern')
def lantern_boat(n):
    """a folded paper boat with a light in its lap"""
    b, g = Bag(n), Bag(n + 'g', glow('#FFC46A', 1.5)); NOAO.add('~' + n + 'g'); raft(b, .98, .52, random.Random(2)); lit = lambda p: (mix(grad(LIT, 0)(min(.999, (p - Vector((0, 0, .26))).length / .62))[0], '#FFFFFF', 0), 0)
    V = {'l': (-.56, 0, .54), 'r': (.56, 0, .54), 'fl': (-.26, -.20, .37), 'fr': (.26, -.20, .37), 'bl': (-.26, .20, .37), 'br': (.26, .20, .37), 'kl': (-.30, 0, .10), 'kr': (.30, 0, .10), 'f': (0, -.235, .36), 'b': (0, .235, .36), 'ff': (0, -.10, .10), 'bb': (0, .10, .10)}; V = {k: Vector(v) for k, v in V.items()}
    def leaf(ks, bag=g, col=None): P = [V[k] for k in ks]; c = sum(P, Vector()) / len(P); bag.add(P + [c], [(i, (i + 1) % len(P), len(P)) for i in range(len(P))], [col or lit(p) for p in P] + [col or lit(c)])
    leaf(('kl', 'ff', 'f', 'fl', 'l')); leaf(('ff', 'kr', 'r', 'fr', 'f')); leaf(('kr', 'bb', 'b', 'br', 'r')); leaf(('bb', 'kl', 'l', 'bl', 'b')); [leaf(k) for k in (('l', 'fl', 'f', 'b', 'bl'), ('r', 'br', 'b', 'f', 'fr'))]
    for ks in (('l', 'fl', 'f', 'fr', 'r'), ('l', 'bl', 'b', 'br', 'r')): b.tube([V[k] + Z * .012 for k in ks], .024, (PAPER, .05), seg=4, per=1)          # the turned-up hem
    T = Vector((0, 0, .80)); q = [Vector(p) for p in ((-.24, 0, .34), (0, -.10, .34), (.24, 0, .34), (0, .10, .34))]
    for i in range(4): p0, p1 = q[i], q[(i + 1) % 4]; m = (p0 + p1) / 2; g.add([p0, m, p1, (p1 + T) / 2, T, (p0 + T) / 2, (p0 + p1 + T) / 3], [(j, (j + 1) % 6, 6) for j in range(6)], [lit(p) for p in (p0, m, p1)] + [(LIT[2], 0), (LIT[3], 0), (LIT[2], 0), (LIT[0], 0)])
    b.tube([T + Z * .0, q[1] - Y * .008], .012, (PAPER, .05), seg=3, per=1); [b.tube([T, q[i]], .013, (PAPER, .05), seg=3, per=1) for i in (0, 2)]; return A(n, [b.obj(), g.obj()])


@prop('paperLanternB')
def lantern_house(n):
    """a folded paper house, windows cut out, somebody home. The roof is paper too, so it glows from above"""
    b, g = Bag(n), Bag(n + 'g', glow('#FFC46A', 1.5)); NOAO.add('~' + n + 'g'); raft(b, .84, .62, random.Random(4)); w, d, h, z0, top = .25, .19, .46, .09, .74
    lit = lambda p: grad(['#FFE9A8', '#F9BC5C', '#E98A3C', '#C9602C'], 0)(min(.999, .18 + abs(p.z - .24) * 1.7 + .5 * abs(p.x) + .3 * abs(p.y)))
    def wall(p0, p1):
        p0, p1 = Vector(p0), Vector(p1); m = (p0 + p1) / 2; o = [p0 + Z * z0, m + Z * z0, p1 + Z * z0, p1 + Z * h, m + Z * h, p0 + Z * h]; c = m + Z * .25; g.add(o + [c], [(i, (i + 1) % 6, 6) for i in range(6)], [lit(p) for p in o] + [lit(c)]); return on(m + Z * .27, (p1 - p0).cross(Z))
    F = [wall((-w, -d, 0), (w, -d, 0)), wall((w, -d, 0), (w, d, 0)), wall((w, d, 0), (-w, d, 0)), wall((-w, d, 0), (-w, -d, 0))]
    for s in (-1, 1): g.add([Vector((s * w, -d * s, h)), Vector((s * w, d * s, h)), Vector((s * w, 0, top - .02))], [(0, 1, 2)], [lit(Vector((0, 0, .5))), lit(Vector((0, 0, .5))), lit(Vector((0, 0, .7)))])
    for x, y in ((-w, -d), (w, -d), (w, d), (-w, d)): b.tube([(x, y, z0 - .01), (x, y, h)], .020, (PAPER, .05), seg=4, per=1)
    for f, xs in ((F[0], (-.12, .12)), (F[1], (0,)), (F[3], (0,))):
        for x in xs: q = lift(f, x, .015, .004); a = [(-.062, -.085), (.062, -.085), (.062, .045), (0, .100), (-.062, .045)]; g.add([q(*p, .012) for p in a], [(0, 1, 2, 3, 4)], [('#FFF6D2', 0)] * 5); b.tube([q(*p, .012) for p in a + a[:1]], .013, ('#B4532F', .1), seg=3, per=1, caps=(0, 0)); b.tube([q(0, -.085, .014), q(0, .10, .014)], .009, ('#B4532F', .1), seg=3, per=1, caps=(0, 0))
    for s in (-1, 1):       # two folds of coral paper, brightest low down where the candle is
        f = lambda u, v, s=s: Vector(((u - .5) * 2 * (w + .055) * s, -s * (d + .055) * (1 - v), h - .045 + (top - h + .055) * v)); cloth(g, f, 2, 2, lambda u, v: (mix(mix('#F58A5E', '#C8432F', v), '#FFC07A', (1 - abs(u - .5) * 2) * (1 - v) * .7 + .15), 0), back=lambda u, v: ('#F6A548', 0), th=.02); b.tube([f(0, 0) - Z * .004, f(1, 0) - Z * .004], .020, (PAPER, .05), seg=4, per=1)
    b.tube([(-w - .07, 0, top + .010), (w + .07, 0, top + .010)], .024, (PAPER, .05), seg=4, per=1); cube(b, (.14, .07, top - .0), (.10, .10, .13), PAPER, jit=.02); return A(n, [b.obj(), g.obj()])


def letter(b, at, w=.36, h=.24, col=PAPER, seal='#B4322A', stamp=None, R=None, th=.022):
    """an envelope: flap and seal on one side, or a stamp and two lines of address on the other"""
    R = R or b.R; press(b, at, rect(w, h, R, .008), th, (col, .05), puff=.008, k=.94); f = lift(at, 0, 0, th + .004)
    if stamp: press(b, lift(f, w * .33, h * .26), rect(w * .22, h * .34, R, .004), .008, (stamp, .15), edge=(MILK, .1), back=False, puff=.002, k=.8); [press(b, lift(f, -w * .06, -h * (.05 + .18 * i), r=R.uniform(-.03, .03)), rect(w * (.52 - .16 * i), .014), .003, ('#5C6478', .05), back=False, puff=0) for i in range(2)]
    else: press(b, f, [(-w * .49, h * .47), (0, -h * .10), (w * .49, h * .47)], .008, (mix(col, '#A98A62', .16), .05), back=False, puff=.004, c=(0, h * .25)); b.dome(f(0, -h * .06, .006), f(0, 0, 1) - f(0, 0, 0), h * .15, .016, (seal, .5), seg=6)


def parcel(b, c, size, col, rot, tie='#E9DCC0', stamp=None, twine=.018):
    """brown paper and string"""
    cube(b, c, size, (lambda p: (mix(col, '#E6CFA2', .25 + .3 * nz(p, 4, 2)), .08)), rot=rot, tone=.03, cut=.07, jit=.02); M = Euler(rot).to_matrix(); c = Vector(c); w, d, h = size; q = lambda x, y, z: c + M @ Vector((x * w / 2, y * d / 2, z * h / 2)); e = 1.02
    b.tube([q(-.15, -e, -1), q(-.15, -e, e), q(-.15, e, e), q(-.15, e, -1)], twine, (tie, .1), seg=4, per=1); b.tube([q(-e, .1, -1), q(-e, .1, e), q(e, .1, e), q(e, .1, -1)], twine, (tie, .1), seg=4, per=1); bow(b, lift(on(q(-.15, .1, e), M @ Z), 0, 0, .012, r=.5), .22, tie)
    if stamp: press(b, on(q(.62, -.55, 1.02), M @ Z, 0), rect(.12, .14), .010, (stamp, .15), edge=(MILK, .1), back=False, puff=.002, k=.8)


def crab(b, p, s, rot=0.0):
    """a small crab with its claws tucked under its chin and its eyes shut"""
    p = Vector(p); u, v = pol(1, rot), pol(1, rot + math.pi / 2); q = lambda x, y, z: p + (u * x + v * y + Z * z) * s; O, D = ('#E2703A', .45), ('#B84A28', .45); n = lambda x, y, z: u * x + v * y + Z * z
    for i in range(3):
        for a in (-1, 1): b.tube([q(a * .34, .10 * i - .02, .16), q(a * .62, .16 * i - .02, .22), q(a * .70, .22 * i - .06, .0)], [.075 * s, .065 * s, .04 * s], D, seg=4, per=1)
    bead(b, q(0, .02, .12), Z, .46 * s, O, top=('#F29A5C', .45), h=.80, seg=12, sq=.80, spin=rot)
    for a in (-1, 1):
        b.tube([q(a * .36, -.18, .16), q(a * .44, -.38, .14)], [.08 * s, .09 * s], D, seg=5, per=1); bead(b, q(a * .26, -.46, .05), n(0, -.3, 1), .19 * s, O, top=('#F6B27A', .45), h=.75, seg=8, sq=.7, spin=rot + a * .4)
        b.dome(q(a * .15, -.27, .36), n(0, -.5, 1), .10 * s, .10 * s, O, seg=7); b.tube([q(a * .15 - .07, -.365, .43), q(a * .15, -.385, .395), q(a * .15 + .07, -.365, .43)], .020 * s, (INK, .4), seg=4, per=1)


@prop('postPile')
def post_pile(n):
    """a sack of post that went the long way round by sea"""
    b = Bag(n); R = random.Random(6); PC = [PAPER, '#EAD6B0', '#F3E9D2', '#DCC8A6', '#D9E0DC', '#F0D2C4']; ST = ['#C65D3C', '#3E7E78', '#5C7FB0', '#D9A441', '#9A5C8A']
    parcel(b, (-.28, .18, .35), (.90, .72, .70), '#B98A56', (.02, .03, .14), stamp='#3E7E78'); parcel(b, (.45, .16, .22), (.58, .62, .44), '#A97848', (-.05, .02, -.30), tie='#C9503A', stamp='#D9A441'); parcel(b, (-.20, .16, .87), (.60, .50, .34), '#C9A06A', (.05, -.06, -.22), tie='#3E7E78', stamp='#C65D3C')
    parcel(b, (.28, -.26, .12), (.42, .34, .24), '#C49A62', (.02, .05, .35), stamp='#5C7FB0')
    b.tube([(.30, .22, .55), (.72, .30, .50)], [.105, .105], ('#D6BC8E', .08), seg=9, per=1, tip=.05); [b.tube([(x + .105 * 0, .25 + .112 * math.cos(a) + (x - .42) * .19, .53 - (x - .42) * .12 + .112 * math.sin(a)) for a in [TAU * i / 8 for i in range(9)]], .016, (RED, .15), seg=3, per=1, caps=(0, 0)) for x in (.40, .62)]
    # letters: a skirt of them round the foot, some leaning, some on top
    for i in range(17):
        a = -2.95 + 2.75 * i / 16 + R.uniform(-.1, .1); q = R.uniform(.60, .86) if i % 2 else R.uniform(.40, .62); lean = R.uniform(.10, .5) if i % 2 else R.uniform(.5, 1.0); z = .03 + .012 * (i % 3) + (.0 if i % 2 else .10); o = Vector((q * math.cos(a) * 1.02, q * math.sin(a) * .80 + .05, z + .10 * lean))
        letter(b, on(o, pol(lean, a + R.uniform(-.3, .3), 1.05 - lean * .6), R.uniform(-.8, .8)), R.uniform(.32, .42), R.uniform(.21, .27), PC[i % 6], stamp=ST[i % 5] if i % 3 else None, R=R)
    for x, y, z, nx, r, i in ((-.44, -.04, .735, (-.1, -.15, 1), .5, 1), (.42, .02, .46, (.1, -.1, 1), -.4, 2), (.52, -.03, .49, (.12, -.25, 1), .3, 3), (-.02, .05, 1.065, (.05, -.05, 1), .2, 0), (-.22, -.235, .56, (0, -1, .25), .15, 5), (-.50, -.225, .33, (-.1, -1, .35), -.25, 4), (.05, -.10, .32, (.0, -.8, .6), -.3, 2)): letter(b, on((x, y, z), nx, r), .38, .25, PC[i % 6], stamp=ST[i % 5] if i % 2 else None, R=R)
    # the sea has been at it. Weed and barnacles are placed in the picture plane: across, up, as seen from 45 degrees above
    o = b.obj(); sk = Skin(o); c_ = Bag(n + 'c'); VW, UP = Vector((0, -.72, .70)), Vector((0, .70, .72)); hit = lambda x, y: sk.cast(X * x + UP * y + VW * 6, -VW) or (Vector((x, y, 0)), Z)
    for x, y, m, s_ in ((-.60, .50, 4, 1), (.52, .50, 3, -1)):      # knotted wrack: thin straps with bladders on them
        for i in range(m):
            t = i - (m - 1) / 2; l = R.uniform(.50, .74); P = [(x + .02 * t, y)] + [(x + (.05 + .13 * q) * t * 1.2 + .035 * math.sin(q * 7 + i * 2) + s_ * .06 * q, y - l * q) for q in (.25, .5, .75, 1)]; P = [p + (q + VW * 2).normalized() * (.016 + .010 * i) for p, q in (hit(*p) for p in P)]
            frond(c_, P, [.020, .028, .032, .034, .026], grad(['#4A431E', '#6E6428', '#A08C3A'], .55), per=1, lite=True, up=VW, th=.35); [bead(c_, P[j] + VW * .008, VW, .034, ('#7E7230', .7), top=('#C2AC54', .75), h=1.0, seg=6) for j in (2, 3) if (i + j) % 2]
    for x, y, r in ((-.36, .28, .040), (-.29, .255, .030), (-.34, .215, .026), (.02, -.02, .036), (.075, .01, .026)): p, m = hit(x, y); acorn(c_, p, m, r, '#D9BFA8', '#5A4440')
    crab(c_, (-.17, .08, 1.06), .42, .15); return A(n, [o, c_.obj()], ao=.05)


@prop('bonfire')
def bonfire(n):
    """a driftwood stack for the longest night"""
    b, g = Bag(n), fires(n); R = random.Random(9); CH = '#2E2420'
    for i in range(12): a = TAU * i / 12 + R.uniform(-.08, .08); bead(b, pol(.95, a, .07), pol(.25, a, 1), R.uniform(.15, .20), (('#8E8B84', '#7C7F86', '#A29B8E', '#6E7078')[i % 4], .1), h=R.uniform(.8, 1.1), seg=9, sq=R.uniform(.75, .95))
    for i in range(4): a = i * .80 + .2; stick(b, [pol(.72, a, .10 + .05 * i), pol(.0, a, .12 + .05 * i), pol(-.70, a, .10 + .05 * i)], [.085, .10, .08], '#A98A6A', '#6E523C', per=1)
    for i, (a, l, r) in enumerate(((-2.3, 1.72, .10), (-1.35, 1.40, .085), (-.45, 1.80, .105), (.45, 1.65, .09), (1.25, 1.85, .10), (2.15, 1.70, .095), (3.0, 1.55, .085))):
        c1, c2 = DRIFT[i % 4], DRIFT[(i + 1) % 4]; top = pol(-.16, a + .3, l); k = lambda t, c1=c1, c2=c2: (mix(mix(c1, c2, .5 + .5 * math.sin(t * 17)), CH, .75 * sm(.55, 1, t) + .1), .1); b.tube([pol(.78, a, .04), pol(.42, a + .06, l * .45), top], [r * 1.15, r, r * .7], k, seg=6, per=2, grain=.12)
        if i % 3 == 0: b.tube([pol(.45, a + .05, l * .42), pol(.66, a + .22, l * .55)], [r * .6, r * .35], (c1, .1), seg=5, per=1)
    warm(b, (0, 0, .75), 1.15, k=.55); HOT = ['#FFF8D0', '#FFF0A0', '#FFD450', '#FFA436']
    for i, (x, y, h, r, z) in enumerate(((0, .05, 2.02, .30, .32), (-.26, .02, 1.55, .22, .28), (.27, .04, 1.65, .23, .28), (-.10, .24, 1.60, .22, .3), (.14, .26, 1.4, .2, .3), (-.46, .0, .95, .15, .2), (.48, -.02, 1.0, .15, .2), (.02, .5, .9, .16, .2))): tongue(g, (x, y, z), h, r, ['#FFD860', '#FFB43C', '#F67A26', '#D9421A'], lean=(-.12 * x + .10 * math.sin(i * 2), .06), curl=.42, seg=7, ph=i * 1.9)
    for i, (x, y, h, r) in enumerate(((0, -.26, 1.30, .19), (-.27, -.24, .92, .15), (.27, -.24, 1.0, .15), (-.10, -.42, .70, .12), (.14, -.44, .62, .11), (-.46, -.22, .52, .09), (.46, -.24, .50, .09))): tongue(g, (x, y, .24), h, r, HOT if i in (0, 3, 4) else FIRE, lean=(-.1 * x, .12), curl=.4, seg=6, ph=i * 2.3 + 1)
    e = Bag(n + 'e', glow('#FF6A24', 1.2)); NOAO.add('~' + n + 'e'); turned(e, [(.74, .05), (.55, .12), (.25, .22)], [('#7E2A16', 0), ('#D8501E', 0), ('#FF9A3C', 0)], S=12, z=.24); return A(n, {'body': (None, [b.obj(), e.obj()]), 'flame': (Vector((0, 0, .20)) * U, [g.obj()])})



# ================================================================ keepsakes: seen from the front and a little above, on a shelf or a card
@prop('keepPebble')
def keep_pebble(n):
    """first tide: a round grey pebble with one white ring all the way round"""
    b = Bag(n); S = 22; u, v, ax = frame((.374, .347, .86)); C1, C2, W = '#5F7686', '#7C93A0', '#FBF6EA'; T = [.24, .52, .84, 1.12, 1.33, 1.34, 1.49, 1.64, 1.65, 1.86, 2.12, 2.46, 2.82]; rings, C = [], []
    for i, t in enumerate(T):
        r = [u * math.sin(t) * math.cos(TAU * j / S) + v * math.sin(t) * math.sin(TAU * j / S) + ax * math.cos(t + .035 * math.sin(3 * TAU * j / S)) for j in range(S)]; k = 1.012 if i == 6 else 1; rings.append([Vector((p.x * .335, p.y * .29, p.z * .245)) * k * (1 + .035 * nz(p, 1.4, 2)) for p in r]); C.append([(W, .3) if 5 <= i <= 7 else (mix(mix(C1, C2, .5 + .6 * nz(p, 2.6, 4)), '#2F3E4A', .45 * sm(.12, .35, nz(p, 9, 6))), .3) for p in r])
    q = lambda s: Vector((ax.x * .335, ax.y * .29, ax.z * .245)) * s; b.loft(rings[::-1], C[::-1], q(-1), q(1), ca=(C1, .3), cb=(C2, .3)); m = min(p.z for p in b.V); b.V = [Vector((p.x, p.y, max(0, p.z - m - .012))) for p in b.V]; return A(n, [b.obj()])


@prop('keepCandle')
def keep_candle(n):
    """the night of candles: a stub in a scallop shell"""
    b, f = Bag(n), fires(n + 'f'); S = 17; an = [-1.22 + 2.44 * j / (S - 1) for j in range(S)]; hinge = Vector((0, -.16, .045)); T = .72; back = Y * math.cos(T) + Z * math.sin(T); out = Y * math.sin(T) - Z * math.cos(T)      # opens up and back, hollow side to the candle
    def R_(k, d): return [hinge + (X * math.sin(a) + back * math.cos(a)) * .50 * k * (1 - .16 * (a / 1.22) ** 2) * (1 + (.022 if j % 2 else -.022) * k) + out * (.30 * k * (1 - k) + .05 * k * abs(math.sin(a)) * -1 + (.012 if j % 2 else -.012) * k + d) for j, a in enumerate(an)]
    st = lambda c1, c2, g=.3: [((c1, c2)[j % 2], g) for j in range(S)]; b.loft([R_(.10, 0), R_(.38, 0), R_(.68, 0), R_(.90, 0), R_(1.0, 0)], [st('#E89A86', '#F6D2BE'), st('#F0B8A2', '#FCE6D6'), st('#EFAE98', '#FFF0E0'), st('#E58B78', '#FBE2CC'), st('#CF5A46', '#F0B49A')], hinge, None, closed=False)
    b.loft([R_(1.0, .004), R_(.90, .022), R_(.68, .03), R_(.38, .035), R_(.10, .03)], [st('#C9503C', '#F0B49A'), st('#C9503C', '#F2C2A8'), st('#D9654F', '#F2C2A8'), st('#D9654F', '#F0B49A'), st('#D9654F', '#E8907A')], None, hinge + out * .03, closed=False)
    press(b, on(hinge + out * .03 + back * .05, back.cross(X) * -1), [(-.20, -.055), (.20, -.055), (.17, .085), (-.17, .085)], .045, ('#E58B78', .3), puff=.006)
    c = Vector((0, -.055, .025)); WX_ = ('#FBF0D6', .4); turned(b, [(.170, .0), (.150, .050), (.118, .10), (.115, .29), (.100, .315), (.070, .300)], [('#F4E2BC', .45), WX_, WX_, WX_, ('#FFF8E6', .45), ('#FFE9B0', .5)], S=11, p=c, z=.29)
    for a, l in ((-1.9, .15), (-.9, .10), (-2.9, .08)): b.tube([c + pol(.108, a, .31), c + pol(.124, a, .30 - l * .5), c + pol(.126, a, .30 - l)], [.022, .021, .028], WX_, seg=5, per=1)
    b.tube([c + Z * .28, c + Vector((.008, 0, .345))], .010, (INK, .1), seg=4, per=1); tongue(f, c + Vector((.006, 0, .325)), .24, .062, ['#FFF6CC', '#FFE48A', '#FFB648', '#F98A2C'], seg=7); return A(n, {'body': (None, [sized(b, .90).obj()]), 'flame': ((c + Z * .33) * .90 * U, [sized(f, .90).obj()])})


@prop('keepKite')
def keep_kite(n):
    """kite day: a kite no bigger than a hand, and its string wound on a stick"""
    b = Bag(n); M = Matrix.Rotation(.20, 3, 'Y') @ Matrix.Rotation(-.16, 3, 'X'); o = Vector((.03, .06, .44)); at = lambda u, v, w=0: o + M @ Vector((u, -w - .10 * abs(u), v)); q = [(0, .30), (-.255, .07), (0, -.36), (.255, .07)]; m = (0, .07); CO = [('#E8713A', .15), ('#F2C04A', .15), ('#3E8E8C', .15), ('#F7E8C4', .15)]
    for i in range(4): p0, p1 = q[i], q[(i + 1) % 4]; press(b, at, [m, p0, p1], .030, CO[i], puff=.006, k=.96, back=True)
    b.tube([at(0, .325, .035), at(0, .07, .045), at(0, -.385, .035)], .015, ('#A8743F', .2), seg=5, per=1); b.tube([at(-.275, .07, .035), at(0, .07, .05), at(.275, .07, .035)], .015, ('#A8743F', .2), seg=5, per=1)
    T = [at(0, -.36, .01), Vector((-.06, .06, .035)), Vector((-.22, .09, .03)), Vector((-.33, -.02, .03)), Vector((-.30, -.16, .03))]; b.tube(T, .011, ('#F3EBDA', .1), seg=4, per=2); [bow(b, on(T[i] + Z * .02 - Y * .01, (0, -.7, .7), r), .16, c) for i, c, r in ((2, RED, .3), (4, '#3E8E8C', -.5))]
    c = Vector((.12, -.17, .085)); d = Vector((.97, .10, .10)).normalized(); stick(b, [c - d * .28, c, c + d * .28], .028, '#C08A52', '#96643A', seg=6, per=1); u, v, d = frame(d); prof = [(-.135, .036), (-.12, .062)] + [(-.105 + .021 * i, .080 + .010 * (i % 2)) for i in range(11)] + [(.12, .062), (.135, .036)]
    b.loft([[c + d * x + (u * math.cos(TAU * j / 8) + v * math.sin(TAU * j / 8)) * r for j in range(8)] for x, r in prof], [(('#FBF3E0', '#CDB88E')[i % 2], .1) for i in range(len(prof))]); b.tube([c + d * .08 - Y * .07 + Z * .03, c + Vector((.10, .02, .14)), at(0, .05, .06)], .009, ('#F3EBDA', .1), seg=3, per=2); return A(n, [sized(b, .88).obj()])


@prop('keepTally')
def keep_tally(n):
    """the bird count: a notched stick with the gull that was painted for it"""
    b = Bag(n); x = lambda z: .06 * (z - .1); W_ = .088; zs = [.03, .18, .34, .47, .495]
    b.loft([[Vector((x(z) + p * k, q * k, z)) for p, q in ((-W_, -.026), (-W_ * .82, -.044), (W_ * .82, -.044), (W_, -.026), (W_, .026), (W_ * .82, .044), (-W_ * .82, .044), (-W_, .026))] for z, k in zip(zs, (1.04, 1, .97, 1, .9))], [(mix('#A9764A', '#C08A55', i % 2), .15) for i in range(4)] + [('#E3BE8C', .1)], None, Vector((x(.50), 0, .502)), cb=('#EBCB98', .1))
    for i in range(4): press(b, on((x(.2) + .020 + .004 * (i % 2), -.041, .205 + .062 * i), (0, -1, 0), .06 * (-1) ** i), rect(.138, .026), .009, ('#FBEFD0', .0), edge=('#4A2C18', .1), back=False, puff=.0, k=.80)      # four cuts and the one across
    press(b, on((x(.3) + .012, -.050, .298), (0, -1, 0), 1.02), rect(.255, .026), .009, ('#FBEFD0', .0), edge=('#4A2C18', .1), back=False, puff=.0, k=.86)
    bead(b, (0, .01, .035), Z, .20, ('#7C8A92', .2), top=('#9AA8AE', .2), h=.62, seg=12, sq=.72); at = on((x(.6) + .02, .025, .645), (0, -1, .05)); s_ = lambda a: lift(at, 0, 0, a)
    painted(b, at, .43, 'gull', -1); press(b, s_(-.028), [(.20, .055), (.05, -.095), (-.20, -.04), (-.25, .055), (-.10, .10)], .03, (MILK, .15)); return A(n, [b.obj()])


@prop('keepBrush')
def keep_brush(n):
    """boat painting: a brush so stiff with three colors, mostly blue, that it stands on its own hair"""
    b = Bag(n); BL = '#2F78A8'; S = 14; M = Matrix.Rotation(.13, 3, 'Y'); P = lambda x, y, z: M @ Vector((x, y, z)) + Vector((-.02, 0, .0)); ring_ = lambda w, d, z, j_=.0: [P(w * math.cos(TAU * j / S) * (1 + (j_ if j % 2 else -j_)), d * math.sin(TAU * j / S) * (1 + (j_ if j % 2 else -j_)), z - (j_ * .12 if j % 2 else 0)) for j in range(S)]
    CO = [BL] * 9 + ['#D2452F'] * 2 + ['#EDB23C'] * 2 + [BL]      # mostly blue; the front is at three quarters round
    hair = lambda t: [(mix(mix(CO[j], '#FFFFFF', .30 * (j % 2)), '#D9B878', t), .45) for j in range(S)]; b.loft([ring_(.235, .125, .012, .10), ring_(.215, .110, .06, .10), ring_(.170, .085, .16, .06), ring_(.140, .070, .235, .03), ring_(.132, .066, .29)], [hair(0), hair(0), hair(.0), hair(.25), hair(.8)], P(0, 0, .02), None)
    b.loft([ring_(.140, .074, .275), ring_(.144, .078, .285), ring_(.140, .072, .33), ring_(.144, .076, .345), ring_(.136, .070, .385), ring_(.120, .060, .395)], [('#8E979C', .6), ('#D3DADD', .65), ('#A8B1B6', .6), ('#D3DADD', .65), ('#B9C0C4', .6), ('#8E979C', .6)])
    q = lambda *a: [P(0, 0, z) for z in a]; b.tube(q(.385, .44, .52, .62, .70, .745), [.112, .082, .046, .044, .060, .045], lambda t: (mix('#D8663A', '#B84A28', .5 + .5 * math.sin(t * 7)), .45), seg=9, per=1, flat=.55, up=(0, 1, 0), tip=.5); b.dome(P(0, -.030, .70), (0, -1, 0), .018, .004, (INK, .3), seg=6)
    for x, z, l in ((-.05, .33, .10), (.07, .36, .07)): b.tube([P(x, -.074, z), P(x, -.078, z - l * .5), P(x, -.080, z - l)], [.016, .015, .021], (BL, .6), seg=5, per=1)
    m = min(p.z for p in b.V); b.V = [p - Z * m for p in b.V]; return A(n, [b.obj()])


@prop('keepSpoon')
def keep_spoon(n):
    """the long table: the serving spoon, with a fish cut into the bowl"""
    b = Bag(n); d = Vector((.90, .0, .436)).normalized(); s_ = Vector((-d.z, 0, d.x)); nn = Vector((0, -1, 0)); o = Vector((-.38, .0, .055)); at = lambda u, v, w=0: o + d * u + s_ * v + nn * w; S = 18; WD = '#B9743A'
    egg = lambda k, w: [at(.57 + .225 * k * math.cos(TAU * j / S), .182 * k * math.sin(TAU * j / S) * (1 + .12 * math.cos(TAU * j / S)), w) for j in range(S)]; g = .3
    b.loft([egg(.55, -.085), egg(.92, -.035), egg(1.0, .02), egg(.94, .038), egg(.80, .012), egg(.50, -.018)], [(mix(WD, INK, .35), g), (mix(WD, INK, .15), g), (WD, g), ('#E0A25E', g), ('#A8652E', g), ('#C4803F', g)], at(.57, 0, -.09), at(.57, 0, -.020), cb=('#C98744', g))
    b.tube([at(.0, 0, 0), at(.10, .004, 0), at(.26, -.004, .0), at(.40, 0, .005)], [.050, .040, .034, .050], grain('#C98744', '#A8652E', 9, .3), seg=8, per=2, flat=.75, up=nn, tip=.5); b.dome(at(.02, 0, .034), nn, .020, .004, (INK, .3), seg=6)
    f0 = on(at(.565, .0, -.022), nn, math.atan2(d.z, d.x)); f = lambda u, v, w=0: f0(u * 1.22, v * 1.22, w); PALE = ('#F6DDA6', .15); press(b, f, soft([(-.125, .0), (-.07, -.055), (.0, -.062), (.065, -.018), (.065, .018), (.0, .062), (-.07, .055)], 1), .030, PALE, edge=('#7A4420', .2), back=False, puff=.010); press(b, f, [(.05, .0), (.125, -.060), (.105, .0), (.125, .060)], .028, PALE, edge=('#7A4420', .2), back=False, puff=.002, c=(.09, 0))
    b.dome(f(-.075, .016, .036), nn, .013, .006, ('#5A2E14', .4), seg=5); [b.tube([f(x, -.034, .038), f(x + .016, 0, .042), f(x, .034, .038)], .007, ('#8A4E24', .2), seg=3, per=1) for x in (-.035, .0, .032)]
    bead(b, (.18, .0, .03), Z, .13, ('#8E8B84', .15), top=('#B0A896', .15), h=.80, seg=10, sq=.8); return A(n, [sized(b, .90).obj()])


@prop('keepRosette')
def keep_rosette(n):
    """the tub race: third"""
    b = Bag(n); c = Vector((0, .0, .46)); at = lift(on(c, (0, -1, .10)), 0, 0); S = 32; RD, CR = ('#D2452F', .2), ('#F8EBCB', .15)
    for s in (-1, 1): press(b, lift(at, s * .075, -.16, -.035, r=s * .20), [(-.070, .06), (-.080, -.29), (0, -.235), (.080, -.29), (.070, .06)], .030, (('#D2452F', '#3D6FA0')[s > 0], .2), puff=.006, c=(0, -.05), k=.9)
    pl = lambda r, w, k: [at(r * math.cos(TAU * j / S), r * math.sin(TAU * j / S), w + (k if j % 2 else -k)) for j in range(S)]; two = lambda c1, c2: [((c1, c2)[j % 2], .2) for j in range(S)]
    b.loft([pl(.12, -.02, 0), pl(.255, -.005, .016), pl(.262, .010, .016), pl(.17, .035, .010)], [('#7E2418', .2), two('#B23222', '#8E2618'), two('#F0705A', '#C23A28'), two('#D2452F', '#9A2A1C')], at(0, 0, -.02)); pl2 = lambda r, w, k: pl(r, w, k)[::2] if 0 else [at(r * math.cos(TAU * (j + .5) / 24), r * math.sin(TAU * (j + .5) / 24), w + (k if j % 2 else -k)) for j in range(24)]
    b.loft([pl2(.188, .022, .010), pl2(.192, .036, .010), pl2(.13, .052, .006)], [[(('#D9C08E', '#C2A878')[j % 2], .15) for j in range(24)], [(('#FFF6E0', '#E3CFA2')[j % 2], .15) for j in range(24)], [(('#F8EBCB', '#D6C092')[j % 2], .15) for j in range(24)]])
    press(b, lift(at, 0, 0, .045), disc(.138, 16), .030, ('#3D6FA0', .25), edge=('#E3B34A', .5), back=False, puff=.010, k=.90); f = lift(at, .004, 0, .092); arc = lambda y, a0, a1, r, m: [f(-.012 + r * math.cos(a0 + (a1 - a0) * i / m), y + r * .92 * math.sin(a0 + (a1 - a0) * i / m)) for i in range(m + 1)]
    b.tube(arc(.040, 2.5, -1.35, .042, 6), .0155, ('#FFFFFF', .2), seg=5, per=1); b.tube(arc(-.042, 1.35, -2.5, .047, 6), .0155, ('#FFFFFF', .2), seg=5, per=1); return A(n, [b.obj()])


@prop('keepGlow')
def keep_glow(n):
    """the glowing tide: a corked bottle that still has some of it"""
    b, g, h = Bag(n), Bag(n + 'g', glow('#4FE0D8', 1.6)), Bag(n + 'h', glass('#DDF6F0')); NOAO.update(('~' + n + 'g', '~' + n + 'h')); S = 14; RIM = ('#BFE6DC', .8)
    turned(g, [(.150, .035), (.192, .06), (.200, .16), (.196, .27), (.185, .335)], [('#1C7F9A', 0), ('#2AA6B6', 0), ('#4FDCD2', 0), ('#8FF4DE', 0), ('#D6FFEE', 0)], S=S, a=.035, z=.34); g.C[-1] = ('#A6FBE4', 0)
    for a, z, r in ((-1.9, .13, .018), (-1.2, .22, .024), (-2.6, .25, .020), (-.6, .12, .020), (-1.55, .30, .015), (-.9, .29, .014), (-2.2, .19, .013)): g.dome(pol(.200, a, z), pol(1, a), r, r * .5, ('#F4FFF6', 0), seg=5)
    turned(h, [(.17, .0), (.215, .03), (.222, .16), (.218, .32), (.185, .42), (.095, .485), (.080, .56)], [('#DDF6F0', .9)] * 7, S=S, a=.0); turned(b, [(.17, -.0), (.218, .012), (.222, .034), (.19, .036)], [RIM, RIM, ('#8CC9C4', .7), ('#8CC9C4', .7)], S=S, a=.0); turned(b, [(.078, .555), (.108, .565), (.110, .600), (.080, .610)], [RIM, RIM, RIM, RIM], S=11)
    turned(b, [(.070, .57), (.078, .64), (.092, .70), (.080, .725)], [('#A9764A', .1), ('#C8965E', .1), ('#D9AE78', .1), ('#E3BE8C', .1)], S=9, z=.728); b.tube([pol(.094, TAU * j / 10, .515) for j in range(11)], .018, ('#D8C08C', .1), seg=4, per=1, caps=(0, 0)); press(b, on((.075, -.125, .435), (.35, -1, .30), -.35), [(-.05, -.07), (.05, -.07), (.05, .045), (0, .085), (-.05, .045)], .016, (PAPER, .05)); return A(n, [b.obj(), g.obj(), h.obj()])


@prop('keepTin')
def keep_tin(n):
    """soup night: the tin you ate out of, dented, spoon and all"""
    b = Bag(n); S = 18; EN, BL = ('#F4EDDC', .6), ('#2F5F94', .6); turned(b, [(.205, .0), (.225, .012), (.228, .045), (.228, .050), (.226, .12), (.226, .19), (.226, .26), (.226, .33), (.228, .385), (.228, .390), (.240, .415), (.236, .435), (.212, .425), (.205, .33)], [('#B9B2A2', .5), BL, BL, EN, EN, EN, EN, EN, EN, BL, BL, ('#4F86BE', .6), ('#DAD3C2', .6), ('#C9C2B0', .5)], S=S, a=.0)
    q0 = pol(.235, -2.25, .19)
    for i, v in enumerate(b.V): t = max(0, 1 - ((v - q0) / .17).length_squared); b.V[i] = v - pol(1, -2.25) * .100 * t * t; b.C[i] = (mix(cg(b.C[i])[0], '#7E7C7A', .60 * t * t), .6)      # somebody dropped it
    turned(b, [(.212, .36), (.10, .365)], [('#D9742E', .75), ('#E88F40', .75)], S=S, z=.366); [bead(b, (x, y, .36), Z, r, (c, .6), h=.6, seg=6) for x, y, r, c in ((-.10, -.06, .036, '#F2C04A'), (-.02, .10, .032, '#F3DFA8'), (.03, -.12, .030, '#6FA03C'))]
    b.tube([(.215, 0, .33), (.34, 0, .34), (.375, 0, .22), (.33, 0, .10), (.215, 0, .10)], [.026, .030, .030, .028, .026], BL, seg=5, per=2, flat=.75, up=(0, 1, 0)); d = Vector((-.42, .16, 1)).normalized(); o = Vector((.03, -.02, .34)); q = lambda t: o + d * t
    b.tube([q(0), q(.12), q(.24), q(.34)], [.024, .020, .024, .046], ('#C9D0D4', .7), seg=6, per=2, flat=.45, up=(0, -1, .2), tip=.5); [b.dome(pol(.227, a, z), pol(1, a), r, .004, ('#5A4A44', .3), seg=7, sink=.02) for a, z, r in ((-1.52, .30, .016), (-1.60, .15, .022), (-1.42, .19, .012))]; return A(n, [b.obj()])


@prop('keepLantern')
def keep_lantern(n):
    """paper lanterns: a small one, folded like a concertina"""
    b, g = Bag(n), Bag(n + 'g', glow('#FFC46A', 1.3)); NOAO.add('~' + n + 'g'); S = 14; m = 11; prof = [((.155 + .105 * math.sin(math.pi * (.10 + .80 * i / (m - 1)))) * (1.0 if i % 2 else .87), .075 + .40 * i / (m - 1)) for i in range(m)]; w = lambda i: 1 - abs(i / (m - 1) - .42) * 1.7
    turned(g, prof, [(mix(mix('#D9582E', '#FFC258', max(0, w(i))), '#FFF0B8' if i % 2 else '#B8401E', .30), 0) for i in range(m)], S=S); RD = ('#3E7E78', .15)
    turned(b, [(.150, .0), (.175, .012), (.172, .070), (.13, .085)], [(mix('#3E7E78', INK, .3), .15), RD, ('#68AFA2', .15), RD], S=S, a=.0); turned(b, [(.13, .465), (.172, .480), (.170, .535), (.140, .545), (.11, .50)], [RD, RD, ('#68AFA2', .15), ('#8CC9BC', .15), ('#2C5A56', .1)], S=S, z=.50)
    b.tube([Vector((.150 * math.cos(a), 0, .525 + .185 * math.sin(a))) for a in [math.pi * i / 8 for i in range(9)]], .016, ('#A8743F', .2), seg=5, per=1); b.tube([(-.055, 0, .708), (.055, 0, .708)], .030, ('#C8965E', .2), seg=6, per=1); bow(b, on((.0, -.176, .505), (0, -1, .1)), .20, '#D8483A'); return A(n, [b.obj(), g.obj()])


@prop('keepLetter')
def keep_letter(n):
    """the returned post: still sealed, been in the sea, three stamps and none of them right"""
    b = Bag(n); at = on((0, .03, .24), (0, -1, .22)); W_, H_ = .68, .45; R = random.Random(3); ED = [(-.34, -.215), (-.10, -.228), (.14, -.220), (.335, -.225), (.342, -.02), (.336, .222), (.10, .214), (-.12, .226), (-.338, .216), (-.330, .02)]
    st = lambda u, v: sm(.03, -.03, math.hypot(u + .24, (v + .20) * 1.1) - .24 - .03 * math.sin(u * 30) - .02 * math.sin(v * 37)); press(b, at, ED, .045, lambda u, v: (mix('#EBCF9C', '#9A7442', .62 * st(u, v)), .1), puff=.012, k=.95)
    f = lift(at, 0, 0, .052); press(b, f, [(-.325, .205), (-.16, .065), (-.02, -.045), (.02, -.045), (.16, .065), (.325, .205)], .016, ('#F6E2B8', .1), edge=('#94703E', .1), back=False, puff=.006, c=(0, .12), k=.93)
    # tide marks, one inside the other
    for r, c in ((.235, '#7E5A30'), (.150, '#8E6A3C')): b.tube([f(-.24 + r * math.cos(a) * (1 + .06 * math.sin(a * 7)), -.20 + r * .9 * math.sin(a) * (1 + .06 * math.sin(a * 5)), .002) for a in [-.02 + 1.60 * i / 7 for i in range(8)]], .008, (c, .15), seg=3, per=1)
    for x, y, r, c, k in ((.252, -.118, .12, '#C8503A', 0), (.118, -.138, -.14, '#3E7E78', 1), (.258, .055, -.20, '#5C7FB0', 2)):
        a_ = lift(f, x, y, .004 + .004 * k, r); a = lambda u, v, w=0, a_=a_: a_(u * 1.28, v * 1.28, w); press(b, a, [(p[0], p[1]) for p in soft(rect(.100, .122), 1)], .010, (MILK, .1), edge=('#C9BC9E', .1), back=False, puff=.001, k=.9); q = lift(a, 0, 0, .012); press(b, q, rect(.074, .094), .004, (c, .15), back=False, puff=.001)
        if k == 0: press(b, lift(q, 0, 0, .004), [(-.026, 0), (0, -.016), (.014, -.004), (.030, -.016), (.030, .016), (.014, .004), (0, .016)], .005, (MILK, .1), back=False, puff=.001)
        if k == 1: press(b, lift(q, 0, 0, .004), [(-.014, -.034), (.014, -.034), (.008, .034), (-.008, .034)], .005, (MILK, .1), back=False, puff=.001)
        if k == 2: press(b, lift(q, 0, 0, .004), disc(.024, 7), .005, ('#F2C04A', .1), back=False, puff=.001)
    bead(b, f(0, -.035, .018), at(0, 0, 1) - at(0, 0, 0), .070, ('#B4281E', .55), top=('#D8483A', .55), h=.42, seg=11); b.dome(f(0, -.035, .044), at(0, 0, 1) - at(0, 0, 0), .034, .008, ('#8E1C16', .55), seg=7); m = min(p.z for p in b.V); b.V = [p - Z * m for p in b.V]; return A(n, [b.obj()])


@prop('keepStar')
def keep_star(n):
    """the longest night: five twists of straw and a length of red wool"""
    b = Bag(n); c = Vector((0, .0, .335)); r = .355; tip = [Vector((r * math.sin(TAU * i / 5), 0, r * math.cos(TAU * i / 5))) for i in range(5)]; R = b.R
    for i in range(5): p, q = tip[i], tip[(i + 2) % 5]; d = (q - p).normalized(); w = Y * (.024 if i % 2 else -.024); b.tube([c + p - d * .035 + w, c + (p + q) / 2 + w * .4 + Vector((R.uniform(-.008, .008), 0, R.uniform(-.008, .008))), c + q + d * .035 - w], [.030, .034, .028], grain(('#E9C566', '#DDB24E', '#F0D07C')[i % 3], '#C4933A', 13), seg=6, per=2, grain=.16, tip=.4)
    def wrap(p, d, r_, k):
        for i in range(k): u, v, d_ = frame(d); o = p + d * .022 * (i - (k - 1) / 2); b.tube([o + (u * math.cos(TAU * j / 7) * r_ + v * math.sin(TAU * j / 7) * r_ * 1.25) for j in range(8)], .0150, (('#D2352A', '#EE5A48')[i % 2], .1), seg=3, per=1, caps=(0, 0))
    for i in range(5): wrap(c + tip[i] * .86, tip[i].normalized(), .050, 2)
    for i in range(5): p = c - tip[i] * .382; b.dome(p - Y * .040, (0, -1, 0), .040, .022, ('#D2352A', .1), seg=6)
    b.tube([c + tip[0] * .92 + Vector((0, -.01, .0)), c + Vector((-.055, 0, .43)), c + Vector((0, 0, .49)), c + Vector((.055, 0, .43)), c + tip[0] * .92], .012, ('#D2352A', .1), seg=3, per=3); m = min(p.z for p in b.V); b.V = [p - Z * m for p in b.V]; return A(n, [sized(b, .87).obj()])


if __name__ == '__main__': shore.REG = REG; build('year', 'xyear')
