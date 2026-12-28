"""The village year in eight parts: what early and late spring, summer, autumn and winter each put out that the other half does not.  Pack `year2`.

  tools/blender.sh art/year2.py                    everything -> public/models/year2.glb
  tools/blender.sh art/year2.py budTree lambs      just those -> public/models/xyear2.glb (scratch, delete after)

Trees grow on the skeleton in seasons.py (same trunk, same roots, same warp), so any of them swaps with `orchardTree` in place.
Small pressed pieces come from works2.py, melted forms and petals from seasons.py. The late summer tree is `fruitTree` and the
pole is `ribbonPole`, because `appleTree` and `maypole` are things you can buy and live in the works pack.
"""
import clay
KIT = clay._color, clay._ao
import seasons as S
import village
import works2
from works2 import *
from mathutils.bvhtree import BVHTree
works2._color0, works2._ao0 = KIT           # both files dress the kit up; one coat is enough

ONLY = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
tone, mixt, ns, ball, tube, fuse, rows, fan, pinch, lying, spike, stalk, flower, shaded, jog, spread, P_ = S.tone, S.mix, S.ns, S.ball, S.tube, S.fuse, S.rows, S.fan, S.pinch, S.lying, S.spike, S.stalk, S.flower, S.shaded, S.jog, S.spread, S.P_
UP, LIMBS, TWIGS, CROWN, TREE = S.UP, S.LIMBS, S.TWIGS, S.CROWN, S.TREE
SNOW, SHADE = S.SNOW, S.SHADE


def pol(q, a, z=0.0): return V((math.cos(a) * q, math.sin(a) * q, z))
def rg(p, N, q, h, n, ph=0.0, sq=1.0): X, Y, N = S.axes(N, 0); return [V(p) + (X * math.cos(TAU * (i + ph) / n) + Y * math.sin(TAU * (i + ph) / n) * sq) * q + N * h for i in range(n)]
def form(b, p, N, prof, tns, n=6, ph=0.0, gloss=0.0, sq=1.0):
    """a small turned thing pointing along N, coloured ring by ring. prof: (radius, height), radius 0 closes it"""
    p = V(p); N = V(N).normalized(); return rows(b, [rg(p, N, q, h, n, ph, sq) if q > 0 else [p + N * h] for q, h in prof], [tone(t) if isinstance(t, str) else t for t in tns], gloss)
def repaint(o, fn):
    """paint over a melted form: fn(point, normal, what was there)"""
    a = o.data.attributes['Tint'].data
    for v in o.data.vertices: c = a[v.index].color; a[v.index].color = (*fn(v.co, v.normal, tuple(c[:3])), 1)
    return o


_obj = Bag.obj
def _split(self):
    """cut quads that are not flat into two, or the search for buried faces takes them for buried in themselves"""
    F, M = [], []
    for f, m in zip(self.f, self.m):
        if len(f) == 4:
            a, c, d, e = (self.v[i] for i in f); n = (c - a).cross(d - a)
            if n.length > 1e-12 and abs((e - a).dot(n.normalized())) > 1e-4: F += [(f[0], f[1], f[2]), (f[0], f[2], f[3])]; M += [m, m]; continue
        F.append(f); M.append(m)
    self.f, self.m = F, M; return _obj(self)
Bag.obj = _split


# ================================================================ the four trees
def bud(b, p, d, s, pink, r):
    d = V(d).normalized(); g0, g1 = tone('#5E8A2E'), tone('#B4DC58'); k0, k1 = tone('#F0709C'), tone('#FFC4D4')
    form(b, V(p) - d * s * .3, d, ((0, 0), (.58 * s, .55 * s), (.50 * s, 1.25 * s), (0, 2.1 * s)), (g0, g1 if not pink else jog(r, g1), k0 if pink else mixt(g1, k0, .25), k1 if pink else tone('#E8F09A')), n=5, ph=r.random())


def budTree():
    """March: nothing is out yet except three that could not wait"""
    r = random.Random(201); b = Bag('bt'); S.knot(b); tr = repaint(S.trunk(620, TWIGS), lambda p, n, c: mixt(c, tone('#8FA04A'), ns(.10, .5, n.z) * ns(-.1, .4, noise.noise(p * 26)) * .75 * ns(.02, .06, p.z)))
    for i, (pts, _) in enumerate(TWIGS):
        P = [V(p) for p in pts]; d = P[2] - P[1]; bud(b, P[2], d + V((0, -.008, .006)), .0128 * r.uniform(.92, 1.12), i % 3 != 2, r); m = P[1].lerp(P[2], .35); s_ = V((d.z, -.012, -d.x)) * (1 if i % 2 else -1); bud(b, m, s_ + d * .7 + V((0, -.010, .010)), .0104 * r.uniform(.9, 1.1), i % 3 == 2, r)
    for p, d, s, k in (((-.106, -.024, .206), (-.5, -.6, .8), .0100, 1), ((.110, -.028, .196), (.4, -.7, .8), .0100, 1), ((-.066, -.030, .150), (-.3, -1, .4), .0086, 0), ((.076, -.034, .150), (.4, -1, .3), .0086, 0), ((.012, -.004, .160), (.7, -.8, .5), .0090, 1), ((-.014, .002, .200), (-.9, -.6, .5), .0092, 0), ((.050, .046, .204), (.6, -.6, .5), .0088, 1)): bud(b, p, d, s, k, r)
    for p, N in (((-.1130, -.0330, .2330), (-.35, -1, .35)), ((.0240, -.0220, .2360), (.1, -1, .45)), ((.1240, -.0420, .2080), (.4, -1, .4))):
        N = V(N).normalized(); flower(b, V(p) + N * .004, N, .0225, 5, '#FFF3F3', '#F2A83C', r, k=.56, cup=.20, edge=1.08, wide=True, back=.14)
        for a in (-.6, 3.6): X, Y, _ = S.axes(N); S.lying(b, V(p) + (X * math.cos(a) + Y * math.sin(a)) * .017 - N * .002, N, .0105, S.BEECH, '#A6D04E', r, spin=a - 1.57, stem=False, curl=.2)
    for i in range(9): a = TAU * i / 9 + .2; o = pol(.050 * r.uniform(.9, 1.2), a) * .9; spike(b, o, o + pol(.007, a) + UP * r.uniform(.018, .028), .0046, tone('#5C9A34'), tone('#B4DE62'))
    return make('budTree', [tr, b], 1600, warp=TREE())


def fruitTree():
    """August: as full as it gets, and every apple still hard"""
    r = random.Random(202); b = Bag('ft'); S.knot(b); G = ('#7AA63A', '#92BA48', '#668E32', '#AACB5C'); balls = CROWN + [((-.012, -.040, .262), (.052, .036, .032)), ((.074, -.036, .236), (.036, .032, .028))]
    o = S.crown(380, lambda p, n: mixt(tone('#345F28'), tone('#628A32'), ns(-.6, .7, n.z)), k=1.05, seed=8, balls=balls); fr = S.front(r, .75)
    for i, (p, N) in enumerate(spread(o, 80, r, .0170, lambda p, n: n.z > -.5 and fr(p, n))): S.pressed(b, p, N, r.uniform(.0285, .0345), G[i % 4], r, w=.80)
    def hard(u): return mixt(mixt(tone('#C2C83E'), tone('#F6F28A', 1.12), ns(-.6, .4, u.z)), tone('#F0603C'), ns(.10, .60, -u.x * .6 - u.y * .35 + u.z * .35 - .15) * .9)
    for p, N in spread(o, 13, r, .042, lambda p, n: -.55 < n.z < .55 and (n.y < .15 or p.z > .26)): q = p + N * .0085 - UP * .003; pinch(b, q, (.0128, .0128, .0118), r, hard, sub=1, jit=.03, gloss=.5)
    q = V((.056, -.058, .0105)); pinch(b, q, (.0138, .0138, .0120), r, hard, sub=1, jit=.03, gloss=.5, rot=(.5, .3, 0)); stick(b, [q + V((-.004, -.004, .008)), q + V((-.009, -.007, .016))], .0018, C('#5A3E28'), n=3); S.lying(b, q + V((-.014, -.008, .008)), (-.3, -.5, 1), .0095, S.BEECH, '#84B646', r, stem=False)
    return make('fruitTree', [S.trunk(300), o, b], 1600, warp=TREE())


GOLDS = ('#F4C62E', '#FFDC5A', '#E8A824', '#F9E07E', '#D9B83A')


def goldTree():
    """September: the wind comes from the right"""
    r = random.Random(203); b = Bag('gt'); S.knot(b); right = [TWIGS[i] for i in (3, 4, 5, 9, 11)]
    balls = [CROWN[0], ((.036, .050, .244), (.040, .036, .032)), CROWN[3], CROWN[4], ((.036, -.004, .272), (.034, .036, .030)), CROWN[6]]; fr = S.front(r, .8)
    o = S.crown(330, lambda p, n: tuple(c * (.50 + .36 * ns(-.6, .7, n.z)) for c in mixt(tone('#D9A21E'), tone('#8E9A36'), ns(.05, .45, noise.noise(p * 22)))), k=.98, seed=9, balls=balls)
    for i, (p, N) in enumerate(spread(o, 78, r, .0162, lambda p, n: n.z > -.55 and fr(p, n))): S.pressed(b, p, N, r.uniform(.0270, .0330), GOLDS[i % 5] if noise.noise(p * 22) < .22 or i % 3 else '#A9B446', r, w=.74, lift=.40)
    for pts, _ in right + [LIMBS[1]]:           # the last few on the bare side
        P = [V(p) for p in pts]
        for t in (.45, 1.0): k = t * (len(P) - 1); i = min(len(P) - 2, int(k)); p = P[i].lerp(P[i + 1], k - i); d = V((r.uniform(.2, .9), r.uniform(-1, -.3), r.uniform(-.7, .1))); leaf(b, p, d, r.uniform(.024, .030), .0185, P_(.05), tint=jog(r, tone(r.choice(GOLDS)), .06), droop=.25, fat=False)
    for i in range(15): a = r.uniform(-1.9, .5); q = r.uniform(.045, .125); lying(b, pol(q, a, .0012) * 1.0, UP + V((r.uniform(-.2, .2), r.uniform(-.2, .1), 0)), r.uniform(.0120, .0150), S.BEECH, GOLDS[(i * 3) % 5], r, curl=.16, stem=False)
    return make('goldTree', [S.trunk(430, right), o, b], 1600, warp=TREE())


LAMPS = (('#E85A24', 0), ('#F0A026', 2), ('#DC3C44', 1), ('#F2B848', 0), ('#3FA88E', 2), ('#EC7E1E', 1))


def lightTree():
    """December: it gets dark at four, so somebody went up with a string"""
    r = random.Random(204); b, g = Bag('lt'), Bag('ltg'); S.knot(b)
    tr = repaint(S.trunk(430, TWIGS), lambda p, n, c: mixt(c, tone('#DCE8F6'), ns(.45, .95, n.z + .4 * noise.noise(p * 40)) * .85))
    A_, B_, D_ = V((-.143, -.022, .250)), V((-.006, -.030, .226)), V((.147, -.024, .238)); L = []
    for p, q, sag in ((A_, B_, .034), (B_, D_, .036)):
        f = lambda t, p=p, q=q, sag=sag: p.lerp(q, t) + V((0, -.030 * math.sin(math.pi * t), -4 * sag * t * (1 - t))); stick(b, [f(i / 6) for i in range(7)], .0024, C('#6A4A34'), n=3, cap=None); L += [f(t) for t in (.17, .50, .83)]
    for q, d in ((A_, (0, .4, -1)), (B_, (0, 1, -.1)), (D_, (0, .4, -1))): lash(b, q + V(d).normalized() * .002, (1, 0, .2), .0046, '#6A4A34', turns=1, t=.0026, n=5)
    for p, (c, k), q in zip(L, LAMPS, (1, 1.05, .95, .98, 1.05, 1.0)): paperlamp(b, g, p, .0215 * q, (.036, .042, .033)[k] * q, c, k, n=7)
    sn = fuse([ball((-.028, -.006, -.002), (.036, .032, .013)), ball((.030, .006, -.002), (.040, .034, .014)), ball((.004, -.028, -.003), (.040, .022, .011)), ball((.000, .026, -.002), (.040, .026, .014))], 80, S.snowy, voxel=.0026, smooth=1, lump=.0008, dents=0, seed=6)
    return make('lightTree', {'body': (None, [tr, sn, b]), 'glow': (None, [g])}, 1600, warp=TREE())


# ================================================================ in the grass
def bluebells():
    """three stalks, all nodding the same way"""
    r = random.Random(211); b = Bag('bb'); g0, g1 = tone('#3E7434'), tone('#86B45A')
    for i, (x, y, h, l) in enumerate(((-.012, .004, .044, -.010), (.004, .008, .052, .012), (.014, -.006, .036, .014))):
        P = [V((x * .4, y * .5, 0)), V((x * .9, y, h * .62)), V((x + l * .6, y - .003, h)), V((x + l * 1.5, y - .008, h * .90))]; stalk(b, P, [.0017, .0015, .0012, .0010], [g0, g1, g1, tone('#6A74C0')])
        for k, (t, q) in enumerate(((3.0, .80), (2.55, 1.0), (2.05, 1.12), (1.6, 1.15))[:4 if i < 2 else 3]):
            a = min(2, int(t - 1e-6)); p = P[a].lerp(P[a + 1], t - a); c = ('#6E7CF0', '#5563DC', '#8290FF')[(i + k) % 3]; side = V((l * 18 + (.35 if k % 2 else -.35), -.55 - .2 * (k % 2), -.9)).normalized(); p2 = p + V((side.x, side.y, -.1)) * .0030
            form(b, p2, side, ((0, -.0012), (.0053 * q, .0034 * q), (.0062 * q, .0128 * q)), (tone('#4A54B4'), tone(c), tuple(v * 1.30 for v in tone(c))), n=5, ph=k * .3)
    for a, L in ((-2.7, .034), (-1.9, .026), (-1.0, .030), (-.2, .034), (1.4, .036)): o = pol(.004, a); d = pol(1, a); spike(b, o, o + d * L * .75 + UP * L * .55, .0036, g0, tone('#93C25C'), o + d * L * .30 + UP * L * .55)
    return make('bluebells', [b], 260)


def foxglove():
    """tall, and leaning to hear better"""
    r = random.Random(212); b = Bag('fg'); g0, g1 = tone('#3F6E34'), tone('#8FB45A')
    for x, y, h, kx, bells in ((-.006, .006, .094, .10, ((.30, -2.3, 1.12), (.38, -.7, 1.12), (.46, -1.7, 1.06), (.56, -2.6, .98), (.62, -.9, .94), (.72, -1.8, .84), (.80, -.6, .72))), (.014, -.004, .056, .22, ((.42, -1.9, .92), (.58, -.8, .82)))):
        at = lambda t: V((x + kx * h * t * t, y - .06 * h * t, h * t)); stalk(b, [at(0), at(.5), at(1.0)], [.0024, .0020, .0010], [g0, g1, g1])
        for i, (t, a, q) in enumerate(bells):
            d = V((math.cos(a) * .9, math.sin(a), -.55)).normalized(); c = tone(('#D9569C', '#E878B4', '#C8448E')[i % 3]); X = at(t) + V((d.x, d.y, 0)) * .0016
            form(b, X, d, ((0, -.001), (.0052 * q, .0060 * q), (.0082 * q, .0150 * q), (0, .0070 * q)), (tuple(v * .7 for v in c), c, tuple(v * 1.28 for v in c), tone('#6E1E4E')), n=5, ph=i * .3)
        for t, a in ((.88, -2.0), (.93, -.9)) if h > .06 else ((.76, -1.6),): blob(b, at(t) + pol(.0024, a), (.0030, .0030, .0036), C('#D98AB4'), sub=0)
    for a, L in ((-2.75, .032), (-1.7, .026), (-.5, .034), (1.2, .030)): leaf(b, pol(.003, a, .001), pol(1, a, .55), L, .015, P_(), tint=jog(r, tone('#6E9A46')), droop=.35, fat=False)
    return make('foxglove', [b], 260)


def strawberry():
    """three, and it is not telling you about the fourth"""
    r = random.Random(213); b = Bag('sb'); G = ('#4F8E3A', '#62A446', '#458234'); T3 = [(0, -.9), (.62, -.25), (.62, .55), (0, .95), (-.62, .55), (-.62, -.25)]
    for i, (a, q, h) in enumerate(((-2.75, .021, .019), (-1.6, .009, .027), (-.35, .022, .020), (1.45, .017, .031))):
        c = pol(q, a, h); stalk(b, [(0, 0, 0), c], .0013, [tone('#6E8E3E'), tone('#8FB04E')])
        for k in range(3): e = a + (k - 1) * 1.55; N = V((math.cos(e) * .5, math.sin(e) * .5 - .15, 1)).normalized(); X, Y, _ = S.axes(N); d = pol(1, e); lying(b, c + d * .0085 - UP * .0015, N, .0096, T3, G[(i + k) % 3], r, spin=math.atan2(-d.dot(X), d.dot(Y)), curl=-.12, stem=False, vein=.74, edge=1.22)
    for x, y, z, s in ((-.0155, -.0200, .0100, 1.0), (.0040, -.0270, .0085, 1.12), (.0205, -.0175, .0110, .92)):
        N = V((x * 8, -.35, -1)).normalized(); p = V((x, y, z + .0075)); stalk(b, [V((x * .3, y * .3, .024)), p], .0010, tone('#8FB04E')); form(b, p, N, ((.0030 * s, 0), (.0078 * s, .0030 * s), (.0066 * s, .0090 * s), (0, .0158 * s)), ('#F6D9A0', '#FF4A32', '#E8281E', '#B8161A'), n=6, ph=.2, gloss=.5); fan(b, [q + V((0, 0, .0004 - (.0024 if i % 2 == 0 else 0))) for i, q in enumerate(rg(p, UP, .0082 * s, 0, 8)) for q in [p + (q - p) * (1 if i % 2 == 0 else .45)]], p + UP * .0018, tone('#6EAE46'), tone('#8CC858'))
    flower(b, (.003, .001, .0330), (.1, -.6, 1), .0092, 5, '#FFFFFF', '#F6C22E', r, k=.62, cup=.1, wide=True)
    return make('strawberry', [b], 260)


def barley():
    """gone gold, and whispering"""
    r = random.Random(214); b = Bag('ba')
    for i, (x, y, h, l) in enumerate(((-.0190, -.004, .032, -.012), (-.0120, .008, .045, -.008), (-.0070, -.010, .035, -.004), (-.0015, .004, .053, -.001), (.0045, -.011, .037, .003), (.0085, .009, .049, .005), (.0135, -.004, .041, .009), (.0200, .002, .034, .013))):
        q = V((x + l * .5, y - .002, h)); stalk(b, [V((x * .35, y * .4, 0)), q], [.0022, .0016], [tone('#A86A1E'), tone('#E8A83C')]); d = V((l * 36, -.34, 1)).normalized(); c = ('#F7B836', '#EFA428', '#FFC94E')[i % 3]
        form(b, q, d, ((0, -.002), (.0066, .0060), (.0060, .0210), (0, .0330)), ('#A8601A', c, '#DE9426', '#FFE08A'), n=4, ph=.5 + i * .06, sq=.8); X, Y, _ = S.axes(d)
        for s_ in (-1, 1): o = q + d * .0200 + X * s_ * .0030; spike(b, o, o + d * .0250 + X * s_ * .0085, .0015, tone('#E8A83C'), tone('#FFE9A6'))
    for i in range(7): a = TAU * i / 7 + .3; o = pol(.008, a); L = r.uniform(.026, .036); spike(b, o, o + pol(L * .55, a) + UP * L * .80, .0046, tone('#A8701E'), tone('#F2BE4E'))
    return make('barley', [b], 260)


def toadring():
    """a meeting. They stop talking when you come near"""
    r = random.Random(215); b = Bag('to'); caps = ('#C9662E', '#D98A3A', '#B4532F', '#E3A650')
    for i in range(8):
        a = TAU * i / 8 + r.uniform(-.14, .14); R = .0370 * r.uniform(.92, 1.08); s = (.0112, .0088, .0102, .0080)[i % 4] * r.uniform(.92, 1.08); h = s * r.uniform(1.15, 1.6); p = V((math.cos(a) * R, math.sin(a) * R * .82, 0)); N = V((-math.cos(a) * .22, -math.sin(a) * .22 - .10, 1)).normalized(); t = p + V((N.x, N.y, 0)) * h * .5 + UP * h; c = tone(caps[(i * 3) % 4])
        stalk(b, [p, t + N * s * .1], [s * .36, s * .26], [tone('#D9C49A'), tone('#FFF3DA')], n=3); form(b, t, N, ((0, s * .12), (s, -s * .12), (s * .66, s * .46), (0, s * .70)), (tone('#E8CDA0', .8), tuple(v * .82 for v in c), c, tuple(v * 1.30 for v in c)), n=6, ph=r.random(), gloss=.25)
    S.tuft(b, r, 4, .018, .012, '#5C8A34', '#A4CC58', lean=.6, w=.0030)
    return make('toadring', [b], 260)


def conkers():
    """two out, one thinking about it"""
    r = random.Random(216); b = Bag('ck')
    def conker(p, s, N, pn): p, N = V(p), V(N).normalized(); c0, c1, c2 = tone('#4A1C0E'), tone('#8E3A18'), tone('#C4602A'); return form(b, p - N * s, N, ((0, 0), (s * .80, s * .34), (s * 1.06, s * .92), (s * .84, s * 1.50), (s * .46, s * 1.74), (0, s * 1.80)), (c0, c0, c1, c2, tone('#E8CFA2'), tone('#F2DEB8')) if pn else (c0, c0, c1, c2, tuple(v * 1.1 for v in c2), c2), n=7, ph=.2, gloss=.7)
    conker((-.0185, -.0080, .0098), .0100, (-.35, -.75, .55), True); conker((.0010, -.0175, .0088), .0090, (.35, .1, 1), False); q = V((.0170, .0030, .0110)); N = V((-.45, -.70, .75)).normalized(); s = .0125
    form(b, q - N * s, N, ((0, 0), (s * .86, s * .36), (s * 1.12, s * 1.0), (s * 1.02, s * 1.42), (s * .78, s * 1.30), (s * .60, s * .9)), ('#5E7E2E', '#86A83C', '#A4C04A', '#B4CC5A', '#F6F0D2', '#D9CC9E'), n=7); form(b, q, N, ((s * .74, s * .02), (s * .62, s * .36), (0, s * .62)), ('#4A1C0E', '#A84A1E', '#C4602A'), n=6, gloss=.7)
    X, Y, _ = S.axes(N)
    for i in range(9): a = TAU * i / 9 + .3; z = (-.25, .30)[i % 2]; d = (X * math.cos(a) + Y * math.sin(a)) * math.sqrt(1 - z * z) - N * -z; o = q + d * s * .98; spike(b, o, o + d * s * .55, .0020, tone('#86A83C'), tone('#D6DE86'))
    for i, a in enumerate((2.5, 1.85, 1.2, 3.2, .55)): d = pol(1, a); X_ = V((-d.y, d.x, 0)); L = (.030, .034, .030, .022, .022)[i]; o = V((-.004, .004, .0010 + .0004 * i)); b.add([o, o + d * L * .6 + X_ * L * .22 + UP * .002, o + d * L, o + d * L * .6 - X_ * L * .22 + UP * .002, o + d * L * .55 + UP * .0004], [(0, 3, 4), (3, 2, 4), (2, 1, 4), (1, 0, 4)], P_(), [tone('#B8782A'), tone('#E8A83A'), tone('#F2C050'), tone('#E8A83A'), tone('#B8782A')], UP)
    return make('conkers', [b], 260)


def frostFern():
    """what the cold draws on a window, standing up"""
    r = random.Random(217); b = Bag('fr'); I0, I1, I2 = tone('#4F8CC8'), tone('#9CCBF0'), tone('#F4FBFF')
    L1 = tone('#CFEAFF')
    for a, L, w0, st, m in ((-2.86, .130, .0040, 1.60, 11), (-.20, .108, .0037, 1.42, 11), (-1.80, .064, .0029, 1.42, 8)):
        d = pol(1, a); P = []; p, el, u0 = pol(.0025, a), st, 0.0
        for k in range(m + 1):
            u1 = 1 - (1 - k / m) ** 1.55
            for j in range(12 if k else 0): du = (u1 - u0) / 12; u = u0 + du * (j + .5); el -= (.38 + 23 * u ** 3.4) * du; p = p + (d * math.cos(el) + UP * math.sin(el)) * L * du
            u0 = u1; P.append(p.copy())
        stalk(b, P, [w0 * (1 - .60 * k / m) for k in range(m + 1)], [mixt(I0, I1, k / (m * .6)) for k in range(m + 1)]); pairs = 5 if m > 9 else 3
        for i in range(pairs):          # leaflets lean the way the stem is going, and the last ones are small
            t_ = .55 + i * (.80 if m > 9 else .75); k = int(t_); p = P[k].lerp(P[k + 1], t_ - k); t = (P[k + 1] - P[k]).normalized(); o = V((-t.z * d.x, -t.z * d.y, t.x * d.x + t.y * d.y)); h = L * (.165, .205, .195, .150, .100)[i + (0 if m > 9 else 1)]
            for q in (1, -1): e_ = (o * q + t * .42 + V((0, -.30, 0))).normalized(); b.add([p - t * h * .10, p + e_ * h * .50 - t * h * .13, p + e_ * h + t * h * .24, p + e_ * h * .42 + t * h * .19], [(0, 1, 2), (0, 2, 3)], P_(.3), [I0, I1, I2, L1], V((0, -1, .2)))
    for a in (-2.4, -.9, 1.6): o = pol(.004, a); spike(b, o, o + pol(.020, a) + UP * .010, .0036, I1, L1)
    return make('frostFern', [b], 260)


# ================================================================ set out in one or two places
WOODS = ('#B98A54', '#A87848', '#C99A62', '#9A6E40')
RIB = (RUST, '#E8B640', '#3F8E88', '#FFF0D2')


def plank(b, p, w, h, t, col, X=FX, Y=FZ, r=None, k=.06): return slab(b, V(p), rect(w, h, .0022, full=True), t, C(col), X=X, Y=Y, back=True, tint=jt(r, k) if r else None, r=r, jit=.0008 if r else 0)
def daisy(b, p, N, R, r, col='#FFFFFF', eye='#F6C22E'): return flower(b, p, N, R, 6, col, eye, r, k=.52, cup=.12, back=.10)


def ribbonPole():
    """four colours wound on, and enough left over to dance with. The gull has not been asked"""
    r = random.Random(221); b, w = Bag('rp'), Bag('rpw'); H = .318; m = lambda z: V((.0045 * math.sin(z * 13), .003 * math.sin(z * 9 + 1), z)); R = lambda z: .0112 - .0040 * z / H
    stick(b, [m(z) for z in (-.002, .07, .15, .23, H)], [R(z) for z in (0, .07, .15, .23, H)], C('#EAD8B2'), n=8, tip='#EAD8B2')
    for k, c in enumerate(RIB):
        n = 24; vs, tt = [], []
        for i in range(n + 1):
            t = i / n; a = TAU * (k / 4 + 3.3 * t); z = .034 + .252 * t; hw = .0070 * (1 if 0 < i < n else .5)
            for dz, dq, q in ((-hw, .0004, .72), (0, .0022, 1.06), (hw, .0004, .88)): e = m(z + dz) + pol(R(z) + dq, a); vs.append(e); tt.append((q, q, q))
        b.add(vs, [(3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j) for i in range(n) for j in range(2)], C(c, .1), tt, None)
    # a wreath to hold the rest up
    zc = .284; q = .0270; stick(b, [m(zc) + pol(q, TAU * i / 12, .0015 * math.sin(i * 2.2)) for i in range(13)], .0076, C('#5E8A3C'), n=5, loop=True, tint=(.72, .76, .7))
    for i in range(12): a = TAU * i / 12 + r.uniform(-.1, .1); p = m(zc) + pol(q + .004, a, r.uniform(-.004, .006)); leaf(b, p, pol(1, a + r.choice((-.9, .9)), r.uniform(-.5, .6)), .017, .0115, C(('#6E9A46', '#86B050', '#5C8438')[i % 3]), droop=.25, fat=False)
    for i in range(8): a = TAU * i / 8 - 1.25; N = V((math.cos(a), math.sin(a), .45)); flower(b, m(zc) + pol(q + .0055, a, .0050), N, (.0118, .0098)[i % 2], 5, ('#F58CA8', '#FFFFFF', '#F6C23A', '#FFF0F2')[i % 4], ('#F6C22E', '#F2A02E', '#B4601E')[i % 3], r, k=.62, cup=.14, wide=True, back=.12)
    # the loose ends, each with its own idea of the wind
    for i in range(8):
        a0 = TAU * i / 8 - 1.18; L = r.uniform(.88, 1.06); ph = r.uniform(0, 6); c = RIB[i % 4]
        def F(u, v, a0=a0, L=L, ph=ph):
            q_ = .026 + .082 * L * v ** .80; z = zc - .004 - .150 * L * v ** 1.5 + .055 * max(0, v - .62) ** 1.3; a = a0 + .42 * v + .10 * math.sin(v * 5 + ph); d = pol(1, a); t = V((-d.y, d.x, 0)); tw = .7 * math.sin(v * 4.6 + ph); return m(zc) - UP * zc + d * q_ + UP * (z + .006 * math.sin(v * 8 + ph)) + (t * math.cos(tw) + UP * math.sin(tw)) * (.0085 + .0040 * v) * (2 * u - 1)
        cloth(w, F, 1, 7, lambda i_, j, c=c: c, th=.0011, gloss=.1)
    village.gull(b, m(H) + UP * .003, .0330, -.5)
    stones(b, ((-.020, -.014, .017), (.004, -.022, .015), (.024, -.006, .016), (-.010, .019, .016), (-.027, .003, .014)), r)
    for x, y, c in ((-.034, -.020, '#FFFFFF'), (.034, -.022, '#FFFFFF'), (-.008, -.036, '#FFFFFF')): stalk(b, [(x, y, 0), (x, y, .010)], .0014, tone('#6E9A46')); daisy(b, (x, y, .0115), (x * 9, -.5, 1), .0085, r)
    tuft(b, (.030, .006, 0), .020, r, 5); tuft(b, (-.030, -.006, 0), .018, r, 5)
    return make('ribbonPole', {'body': (None, [b]), 'ribbons': (tuple(m(zc)), [w])}, 1600, warp=bent(wob=.0015, seed=221))


def beeHive():
    """a straw skep that has been rained on, and the two bees everybody knows"""
    r = random.Random(222); b = Bag('bh'); n = 14; zt = .0430
    for a in (-2.35, -.80, 1.55): stick(b, [pol(.046, a), pol(.030, a, zt - .004)], [.0068, .0078], C('#8A5E3A'), n=6, rnd=r, jit=.05)
    turn(b, [(.030, zt - .006), (.0470, zt - .005), (.0500, zt), (.0485, zt + .0055), (.030, zt + .0062)], C('#B98A54'), n=n, r=r, jit=.015, tints=[(.6, .6, .6), (.7, .7, .7), (1, 1, 1), (1.12, 1.1, 1.06), (.9, .9, .9)])
    prof, tn = [], []; K_ = 7; top = .088; shp = lambda t: .0425 * (1 - max(0, t - .12) ** 2.3 * 1.0) ** .62; z = zt + .005
    for i in range(K_): t0, t1 = i / K_, (i + 1) / K_; tm = (t0 + t1) / 2; prof += [(shp(t0) * .90, z + top * t0), (shp(tm) * 1.045, z + top * tm)]; tn += [(.50, .42, .32), (1.08 - .03 * (i % 2), 1.04, .96)]
    prof += [(.0085, z + top * .985), (0, z + top)]; tn += [(.6, .5, .4), (1, .95, .85)]; lean = Matrix.Rotation(.055, 4, 'Y'); at = b.mark(); turn(b, prof, C('#DDAA4C'), n=n, r=r, jit=.012, tints=tn, cols=[(1, 1, 1), (.90, .88, .84), (1.05, 1.03, 1)])
    stick(b, [(-.0085, 0, z + top - .001), (-.0070, 0, z + top + .010), (.0070, 0, z + top + .011), (.0085, 0, z + top - .001)], .0034, C('#C28E36'), n=5, per=2)
    # way in, and what comes out of it
    y0 = -.0425; arc = [V((math.cos(t) * .0125, y0 - .0015 + .0040 * (1 - math.sin(t)) * 0, z + .0008 + math.sin(t) * .0175)) for t in [math.pi * i / 8 for i in range(9)]]; arc = [V((p.x, y0 - .0030 + .0035 * (p.x / .0125) ** 2 + .10 * max(0, p.z - z - .008), p.z)) for p in arc]
    b.add(arc + [V((0, y0 - .0026, z + .004))], [(i, i + 1, 9) for i in range(8)] + [(8, 0, 9)], C('#2E1A10'), None, V((0, -1, 0))); stick(b, [p + V((0, -.0006, 0)) for p in arc], .0030, C('#B07C2C'), n=5)
    hn = C('#F0A01E', .85); stick(b, [(.004, y0 - .0045, z + .003), (.005, y0 - .0068, zt + .0050), (.0055, -.0520, zt + .0030), (.0055, -.0522, zt - .0060), (.0055, -.0518, zt - .0150)], [.0042, .0044, .0034, .0030, .0046], hn, n=6); b.place(at, lean)
    # two fat bees on two wires
    for P, s_, a, tl in (([(-.012, -.010, z + top - .006), (-.034, -.022, z + top + .018), (-.055, -.034, z + top + .012), (-.060, -.040, z + top - .008)], .0145, -.75, .25), ([(.014, .000, z + top - .010), (.036, -.008, z + top + .010), (.058, -.022, z + top - .012), (.060, -.032, z + top - .034)], .0135, .65, -.12)):
        stick(b, P, .0013, C('#4A4640', .4), n=3, per=3, cap=None); bee(b, V(P[-1]) - UP * s_ * 1.10, s_, a, tl)
    tuft(b, (-.040, -.030, 0), .022, r, 5); tuft(b, (.044, .004, 0), .020, r, 5); stalk(b, [(-.030, -.044, 0), (-.030, -.044, .013)], .0014, tone('#6E9A46')); flower(b, (-.030, -.044, .0145), (-.2, -.5, 1), .0095, 5, '#B48AE0', '#F6C22E', r, k=.6, cup=.15, wide=True)
    return make('beeHive', [b], 1500, warp=bent(wob=.002, seed=222))


def washLine():
    """one shirt, one sock, and one sock belonging to somebody very small"""
    r = random.Random(223); b, c = Bag('wl'), Bag('wlc'); A_, B_ = V((-.122, .002, .158)), V((.124, 0, .146)); line = lambda x: A_.lerp(B_, (x - A_.x) / (B_.x - A_.x)) - UP * .017 * (1 - ((x - .001) / .123) ** 2)
    for P, q in (([(-.112, .004, -.002), (-.121, .003, .055), (-.113, .003, .110), (-.124, .002, .170)], .0074), ([(.118, .002, -.002), (.110, .001, .050), (.121, .001, .105), (.123, 0, .157)], .0070)): stick(b, P, [q, q * .92, q * .84, q * .74], C('#A98458' if q > .0072 else '#B9956A'), n=7, per=2, rnd=r, jit=.07, tip='#E4D2AC')
    stick(b, [(-.119, .003, .108), (-.106, -.002, .126)], [.0044, .0030], C('#A98458'), n=5, tip='#E4D2AC')         # a twig nobody cut
    for p in (A_, B_): lash(b, p, (0, 0, 1), .0062, turns=2, t=.0024, n=7)
    stick(b, [line(-.122 + .246 * i / 12) for i in range(13)], .0019, C('#F3EBDA'), n=3, cap=None); stick(b, [B_ + V((.004, -.004, 0)), B_ + V((.008, -.007, -.020)), B_ + V((.005, -.006, -.034))], .0018, C('#F3EBDA'), n=3)
    # the shirt: stripes round it, arms out
    x0 = -.046; hw, hh = .0330, .072; wind = lambda u, v: -.012 * math.sin(math.pi * min(1, v * .8 + .1)) * (.6 + .4 * math.sin(math.pi * u)) + .004 * math.sin(u * 7 + v * 3)
    def body(u, v): x = x0 + (u - .5) * 2 * hw * (1 + .10 * v); p = line(x); return V((x + .006 * v * v, wind(u, v), p.z - .0018 - hh * v - .0045 * math.sin(math.pi * u) * (1 - v) ** 2))
    S_ = ('#FFF3DC', '#C2492F'); stripe = lambda i, j: S_[1] if j in (2, 4, 6) else S_[0]; cloth(c, body, 4, 8, stripe, th=.0020, gloss=.05)
    for s_ in (-1, 1):
        def arm(u, v, s_=s_): p = body(.5 + .5 * s_ * .96, .02 + .30 * v); d = V((s_ * .60, -.10, -.80)).normalized(); e = V((s_ * .8, 0, .6)); return p + d * .038 * u + V((s_ * .001, .002 - .004 * math.sin(3 * u), .003 * u * (1 - v)))
        cloth(c, arm if s_ > 0 else (lambda u, v: arm(1 - u, v)), 3, 2, (lambda i, j, s_=s_: S_[1] if i == 1 else S_[0]), th=.0024, gloss=.05)
    k = body(.5, 0); b_ = [k + V((x, -.0032 - .10 * z_, -z_ + .0008)) for x, z_ in ((-.0085, 0), (-.0045, .0065), (0, .0085), (.0045, .0065), (.0085, 0))]; c.add(b_ + [k + V((0, -.0032, .0008))], [(i, i + 1, 5) for i in range(4)], C('#7A2E20'), None, V((0, -1, 0)))        # the neck
    def sock(x, k, c0, c1):
        p = line(x) - UP * .002; q = lambda a, y, z_: p + V((a, y, -z_)) * k; stick(c, [q(0, -.001, 0), q(.0005, -.003, .014), q(0, -.004, .030)], [.0086 * k, .0082 * k, .0082 * k], C(c0), n=7, flat=.62, ups=(0, 1, 0)); stick(c, [q(-.001, -.004, .029), q(.001, -.005, .036), q(.012, -.007, .0400)], [.0082 * k, .0092 * k, .0078 * k], C(c0), n=7, flat=.62, ups=(0, 1, 0), cap=.2)
        stick(c, [q(.0110, -.007, .0397), q(.0175, -.008, .0412)], [.0080 * k, .0070 * k], C(c1), n=7, flat=.66, ups=(0, 1, 0)); stick(c, [q(0, -.001, -.0010), q(0, -.0015, .0055)], .0094 * k, C(c1), n=7, flat=.66, ups=(0, 1, 0), cap=.1); blob(c, q(-.0040, -.0055, .0375), (.0062 * k, .0052 * k, .0060 * k), C(c1), sub=1)
    sock(.034, 1.12, '#E8B640', '#3F8E88'); sock(.082, .56, '#F29AA8', '#FFF3DC')
    for x, k in ((-.071, 1), (-.021, 1), (.034, 1), (.082, .8)): p = line(x); slab(c, p + V((0, -.0022, -.0070 * k)), rect(.0048 * k, .0150 * k, .001), .0040, C('#C99A62'), back=True, tint=jt(r, .10))
    tuft(b, (-.106, -.010, 0), .024, r, 6); tuft(b, (.124, -.008, 0), .022, r, 6); stones(b, ((-.126, -.006, .012), (.108, -.004, .011)), r)
    return make('washLine', {'body': (None, [b]), 'cloth': (tuple(line(0)), [c])}, 1500, warp=bent(wob=.002, seed=223))


def deckChair():
    """somebody has been sitting in it since May. They are coming back, they left their hat"""
    r = random.Random(224); b = Bag('dc'); W_ = .0400; wd = '#B98A54'
    top, foot, fr, back = V((0, .056, .1240)), V((0, -.036, 0)), V((0, -.054, .0530)), V((0, .058, 0))
    for s_ in (-1, 1):
        stick(b, [foot + V((s_ * W_ * 1.10, 0, 0)), top + V((s_ * W_ * 1.10, 0, .004))], .0050, C(wd), n=6, tint=jt(r, .07), rnd=r, jit=.03); stick(b, [back + V((s_ * W_ * .92, 0, 0)), fr + V((s_ * W_ * .92, -.003, .002))], .0048, C('#A87848'), n=6, tint=jt(r, .07), rnd=r, jit=.03)
        x = foot.lerp(top, .32); blob(b, V((s_ * (W_ * 1.10 + .005), x.y, x.z)), .0036, C(BRASS, .6), sub=1); p = foot.lerp(top, .62) + V((s_ * W_ * 1.12, 0, 0)); q = fr.lerp(back, .10) + V((s_ * W_ * 1.02, -.004, .030)); stick(b, [p, q, q + V((0, -.006, -.001))], [.0044, .0050, .0046], C('#C99A62'), n=6, tint=jt(r, .06)); stick(b, [q + V((0, .004, 0)), fr.lerp(back, .12) + V((s_ * W_ * .98, 0, 0))], .0036, C('#A87848'), n=5)
    for p, k in ((top, 1.20), (fr, 1.04), (foot.lerp(top, .05), 1.12), (back.lerp(fr, .06), .94)): stick(b, [p - V((W_ * k, 0, 0)), p + V((W_ * k, 0, 0))], .0046, C('#A87848'), n=6, tint=jt(r, .06))
    c = V((0, .028, -.034))
    def F(u, v): a = top + V((0, -.004, .003)); e = fr + V((0, -.004, .004)); p = a * (1 - v) ** 2 + c * 2 * v * (1 - v) + e * v * v; k = math.sin(math.pi * u); return p + V(((u - .5) * 2 * W_ * (.90 - .06 * math.sin(math.pi * v)), 0, -.008 * k * math.sin(math.pi * v)))
    cloth(b, F, 5, 10, lambda i, j: ('#2F8F92', '#FFF0D2', '#E8B640', '#FFF0D2', '#2F8F92')[i], th=.0016, gloss=.05)
    # the hat
    h = F(.54, .44) + V((0, -.006, .0125)); N = V((.14, -.74, 1)).normalized(); st = C('#F0D48A')
    turn(b, [(0, -.0010), (.0290, -.0020), (.0308, .0000), (.0285, .0022), (.0160, .0030)], st, h, n=14, ax=N, r=r, jit=.03, tints=[(.6, .6, .6), (.75, .75, .75), (.92, .92, .92), (1.05, 1.05, 1.05), (.85, .82, .78)], lobes=lambda s: 1 + .06 * math.sin(s * TAU / 14 * 2)); turn(b, [(.0162, .0022), (.0160, .0070)], C(RUST, .1), h, n=14, ax=N); turn(b, [(.0160, .0068), (.0150, .0130), (.0100, .0168), (0, .0158)], st, h, n=14, ax=N, r=r, jit=.03, tints=[(.9, .88, .85), (1.02, 1.02, 1.02), (1.10, 1.10, 1.08), (.92, .92, .9)])
    X, Y, N = axes(N); [leaf(b, h + N * .005 + X * .0165, X * .7 + Y * q - N * .15, .013, .007, C(RUST, .1), tint=(.9, .9, .9), droop=.2, fat=False) for q in (-.5, .3)]
    return make('deckChair', [b], 1300, warp=bent(wob=.002, seed=224))


def lemonade():
    """help yourself. The one with the straw is taken"""
    r = random.Random(225); b = Bag('le'); w, d, h = .092, .060, .056; village.crate(b, (0, 0, 0), w, d, h, '#C99A62', r=r, slats=3, lid=True)
    # a cloth with scallops over the front edge
    zt = h + .0042; m = 7; vs = [V((-w * .53 + w * 1.06 * i / (2 * m), y, z + .0012)) for y, z in ((d * .50, zt), (-d * .53, zt), (-d * .56, zt - .006)) for i in range(2 * m + 1)]; k = 2 * m + 1; vs += [V((p.x, p.y - .001 - .0012 * (i % 2), zt - (.021 if i % 2 else .013))) for i, p in enumerate(vs[2 * k:3 * k])]; S2 = [tone('#FFF3DC') if (i // 2) % 2 else tone('#E8583A') for i in range(2 * m)]
    for i in range(2 * m): q = [vs[j * k + i + e] for j in range(4) for e in (0, 1)]; b.add(q, [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)], P_(), [tuple(c * z for c in S2[i]) for z in (1, 1, 1.05, 1.05, .96, .96, .86, .86)], V((0, -.7, .7)))
    zc = zt + .0014; j = V((-.020, .006, zc)); GL, LE = '#CFE8DC', '#FFD93A'
    turn(b, [(.0150, 0), (.0192, .0020), (.0208, .0120), (.0196, .0250), (.0172, .0310)], C(LE, .6), j, n=12, tints=[(.75, .70, .6), (.92, .86, .7), (1, 1, 1), (1.02, 1.05, 1.3), (1.05, 1.1, 1.8)]); turn(b, [(.0172, .0310), (.0150, .0370), (.0158, .0425), (.0178, .0460), (.0162, .0462), (.0140, .0400), (0, .0395)], C(GL, .7), j, n=12, tints=[(.95, .95, .95), (.92, .92, .92), (1, 1, 1), (1.15, 1.15, 1.15), (1.1, 1.1, 1.1), (.75, .78, .74), (.85, .82, .6)], lobes=lambda s: 1)
    stick(b, [j + V((-.0165, 0, .0400)), j + V((-.0270, -.002, .0390)), j + V((-.0310, -.002, .0270)), j + V((-.0255, -.001, .0160)), j + V((-.0195, 0, .0130))], .0032, C(GL, .7), n=6, per=2); b.add([j + V(q) for q in ((.0125, -.0080, .0462), (.0125, .0080, .0462), (.0245, 0, .0480), (.0150, 0, .0370))], [(0, 2, 1), (0, 3, 2), (1, 2, 3)], C(GL, .7), (1.1, 1.1, 1.1), V((.4, 0, .3)))
    def slice_(p, N, q): turn(b, [(0, -.0014), (q, -.0014), (q * 1.02, 0), (q, .0014), (q * .84, .0016)], C('#F6C21E', .3), p, n=10, ax=N, tints=[(.8, .8, .8)] + [(1, 1, 1)] * 3 + [(1.05, 1.15, 2.4)]); turn(b, [(q * .84, .0016), (0, .0018)], C('#FFE36A', .5), p, n=10, ax=N, cols=[(1, 1, 1), (1.05, 1.08, 1.5)])
    slice_(j + V((.0075, -.0135, .0470)), (.25, -1, .30), .0105)
    def lemon(p, q, a): d = pol(1, a, .1); turn(b, [(0, -q * 1.45), (q * .30, -q * 1.15), (q * .92, -q * .45), (q * .96, q * .35), (q * .34, q * 1.10), (0, q * 1.40)], C('#FFD42E', .35), V(p) + UP * q * .92, n=8, ax=d, r=r, jit=.03, tints=[(.85, .8, .5), (.95, .92, .8), (1, 1, 1), (1.02, 1.02, 1.1), (.98, .95, .8), (.9, .85, .6)])
    lemon((.004, .0170, zc), .0092, .5); lemon((.0190, .0190, zc), .0084, -1.0)
    for x, y, c, st in ((.0085, -.0150, '#3F9A92', 0), (.0270, -.0040, '#F2849A', 1), (.0370, -.0190, '#F6F1E6', 0)):
        p = V((x, y, zc)); turn(b, [(.0062, 0), (.0078, .0010), (.0092, .0150), (.0096, .0170), (.0082, .0168), (.0078, .0135)], C(c, .5), p, n=9, tints=[(.7, .7, .7), (.9, .9, .9), (1, 1, 1), (1.18, 1.18, 1.18), (1.1, 1.1, 1.1), (.8, .8, .8)]); turn(b, [(.0080, .0140), (0, .0142)], C('#FFE05A', .7), p, n=9)
        if st: stick(b, [p + V((-.002, 0, .010)), p + V((.0035, -.001, .026)), p + V((.0100, -.004, .0310))], .0016, C('#E8583A', .2), n=4)
    lemon((.056, -.030, 0), .0105, .3); tuft(b, (-.050, -.026, 0), .020, r, 5)
    return make('lemonade', [b], 1550, warp=bent(wob=.0018, seed=225))


def hayBale():
    """whoever it was had a good look at the sea"""
    r = random.Random(226); b = Bag('hb'); R, D = .0660, .0920; n = 26; cz = .0615; D_ = 40
    def press_(p): k = math.exp(-((p.x - .006) / .030) ** 2) * ns(.052, .016, abs(p.y + .012)) * ns(-.2, .5, (p.z - cz) / R); q = V((p.x * (1 + .06 * ns(.04, 0, p.z)), p.y, p.z - .0400 * k)); q.z = max(0, q.z); s = noise.noise(p * 34) * .0022; return q + V((p.x, 0, p.z - cz)).normalized() * s if (p.x or p.z - cz) else q
    P = lambda q, a, y: press_(V((math.cos(a) * R * q, y, cz + math.sin(a) * R * q)))
    rings, tn = [], []; cols = ('#C08A2C', '#E8BC54', '#D8A640', '#F2CE6E')
    for q, y, t in ((.30, -D / 2 - .0050, 0), (.58, -D / 2 - .0044, 1), (.84, -D / 2 - .0025, 2), (.975, -D / 2 + .0030, 3), (1.0, -D * .30, 1), (1.012, -D * .10, 3), (1.0, D * .12, 2), (1.005, D * .32, 1), (.97, D / 2 - .003, 2), (.80, D / 2 + .002, 0)): rings.append([P(q, TAU * i / n, y) for i in range(n)]); tn.append([mixt(jog(r, tone(cols[t]), .13), tone('#9A6A20'), .75 * ns(.8, 1.0, math.sin(TAU * i / n)) * ns(.052, .016, abs(y + .012))) for i in range(n)])
    rows(b, [[press_(V((0, D / 2 + .003, cz)))]] + rings[::-1] + [[V((0, -D / 2 - .0055, cz))]], [tone('#A87A28')] + tn[::-1] + [tone('#A87A28')])
    vs = [V((math.cos(a) * q, -D / 2 - .0052 + .0030 * (q / R) ** 3, cz + math.sin(a) * q)) for q, a in ((R * (.10 + .80 * i / D_), TAU * 3.1 * i / D_ + .6) for i in range(D_ + 1))]; stick(b, [press_(v) for v in vs], [.0022 + .0012 * i / D_ for i in range(D_ + 1)], C('#A8761E'), n=3, tint=(.86, .82, .76))         # rolled up like a bun
    for y in (-.022, .024): stick(b, [press_(V((math.cos(a) * R * 1.02, y, cz + math.sin(a) * R * 1.02))) for a in [-.45 + (math.pi + .9) * i / 18 for i in range(19)]], .0020, C('#3F8E88'), n=3, cap=None)
    for i in range(26):
        a = r.uniform(-.3, 3.5); y = r.uniform(-D * .5, D * .3); q = V((math.cos(a), 0, math.sin(a))); o = P(.97, a, y); d = (q + V((r.uniform(-.8, .8), r.uniform(-1.1, .3), r.uniform(-.7, .4)))).normalized(); spike(b, o, o + d * r.uniform(.014, .024), .0018, tone('#D8A640'), tone('#FFE9A0'))
    for i in range(9): a = TAU * i / 9 + .4; o = V((math.cos(a) * .066, math.sin(a) * .046 - .010, .001)); d = pol(1, a + r.uniform(-.8, .8)); spike(b, o, o + d * .026 + UP * .003, .0022, tone('#C9942E'), tone('#F6D270'))
    p = press_(V((.016, -.030, cz + R * .99))); daisy(b, p + V((.004, -.004, .004)), (.3, -.7, 1), .0095, r); stalk(b, [p + V((.004, -.003, .003)), p + V((-.012, .004, .006))], .0013, tone('#6E9A46'))
    return make('hayBale', [b], 1300, warp=lambda p: p)


def appleBasket():
    """one more would do it. The ladder is waiting to be leaned on something"""
    r = random.Random(227); b = Bag('ab'); x0 = -.018; n = 16; lv = 6; R = lambda t: .0330 + .0090 * t ** .8; H = .042
    prof, tt = [], []
    for i in range(lv): t = (i + .5) / lv; prof.append((R(t), H * t)); tt.append((1, 1, 1))
    at = b.mark(); vs = [V((math.cos(TAU * s / n) * R(t) * (1.045 if (s + i) % 2 else .955), math.sin(TAU * s / n) * R(t) * (1.045 if (s + i) % 2 else .955), H * t)) for i, t in enumerate([j / lv for j in range(lv + 1)]) for s in range(n)]; tn = [jog(r, tone(('#D9A85C', '#A87438')[(s + i) % 2]), .06) for i in range(lv + 1) for s in range(n)]
    b.add(vs, [(a * n + s, a * n + (s + 1) % n, a * n + n + (s + 1) % n, a * n + n + s) for a in range(lv) for s in range(n)], P_(), tn)
    stick(b, [pol(R(1) * 1.0, TAU * i / 14, H) for i in range(15)], .0044, C('#B07A3E'), n=5, loop=True, rnd=r); stick(b, [pol(R(0) * 1.0, TAU * i / 12, .003) for i in range(13)], .0040, C('#8A5E32'), n=4, loop=True)
    turn(b, [(R(1) * .96, H * .92), (0, H * .95)], C('#5A3A20'), n=10)
    stick(b, [pol(R(1) * 1.02, 2.75, H - .004), V((-.0400, .010, .066)), V((-.0230, .0150, .0880)), V((.0040, .0165, .0960)), V((.0290, .0140, .0820)), V((.0420, .0060, .060)), pol(R(1) * 1.02, -.05, H - .004)], .0038, C('#9A6A36'), n=5, per=2)
    red = lambda u: mixt(tone('#A81E1C'), tone('#F2402A'), ns(-.7, .4, u.z)) if u.x * .6 + u.z < .85 else tone('#F6B03A'); grn = lambda u: mixt(tone('#7E9A2E'), tone('#C9DC5A'), ns(-.7, .5, u.z))
    def apple(p, q, k=0): p = V(p); pinch(b, p, (q, q, q * .92), r, grn if k else red, sub=1, jit=.03, gloss=.5, rot=(r.uniform(-.4, .4), r.uniform(-.4, .4), 0)); stick(b, [p + UP * q * .7, p + V((q * .3, 0, q * 1.35))], .0014, C('#4A3020'), n=3)
    for i in range(8): a = TAU * i / 8 + .2; apple(pol(.0285, a, H + .0060 + .002 * (i % 2)), .0138, i in (3, 6))
    for i in range(5): a = TAU * i / 5 + .6; apple(pol(.0145, a, H + .0205), .0136, i == 1)
    apple((.001, -.001, H + .0360), .0136); b.place(at, Matrix.Translation((x0, .004, 0)))
    apple((-.040, -.044, .0125), .0136); apple((.002, -.052, .0125), .0132, 1); leaf(b, (.001, -.040, H + .030), (.6, -.6, .5), .018, .012, C('#6E9A46'), droop=.3)
    f = V((.0470, -.010, 0)); d = V((.04, .46, 1)).normalized(); X = V((1, .10, -.05)).normalized(); L = .150; rl = [f + X * s_ * .0165 for s_ in (-1, 1)]; hd = [f + d * L * k + X * s_ * .0118 for s_, k in ((-1, 1), (1, .96))]
    for p, q in zip(rl, hd): stick(b, [p, p.lerp(q, .5) + V((.001, .001, 0)), q], [.0050, .0046, .0043], C('#C99A62'), n=6, rnd=r, jit=.05, tip='#EBD3A2')
    for i in range(5): t = .14 + .18 * i; e = .012 * (i == 3); stick(b, [rl[0].lerp(hd[0], t) - X * .004, rl[1].lerp(hd[1], t + e) + X * .004], .0036, C('#A87848'), n=5, tint=jt(r, .08), tip='#EBD3A2')
    snail(b, rl[0].lerp(hd[0], .68).lerp(rl[1].lerp(hd[1], .68), .45) + V((0, -.0015, .0028)), .0088, -1.35, '#E8B640')
    tuft(b, (.036, -.024, 0), .018, r, 5)
    return make('appleBasket', [b], 1600, warp=bent(wob=.0015, seed=227))


def blackberry():
    """red ones look ready. They are not ready"""
    r = random.Random(231); b = Bag('by'); G = ('#3F7A3E', '#55944A', '#33683A', '#6AA652')
    o = fuse([ball((-.024, .004, .014), (.044, .036, .034)), ball((.026, .002, .016), (.040, .034, .042)), ball((.002, .006, .034), (.034, .028, .032)), ball((-.004, -.018, .008), (.044, .024, .024))], 130, lambda p, n: mixt(tone('#152E1E'), tone('#2C5A30'), ns(-.4, .8, n.z)), voxel=.0032, lump=.003, dents=4, seed=4)
    T3 = [(0, -1), (.56, -.55), (.66, .10), (.34, .58), (0, 1.12), (-.36, .56), (-.66, .06), (-.54, -.56)]; fr = S.front(r, .8)
    for i, (p, N) in enumerate(spread(o, 42, r, .0135, lambda p, n: n.y < .75 and n.z > -.3 and fr(p, n))):
        d = V((N.x, N.y, -.5)); d = d - N * d.dot(N); X, Y, _ = S.axes(N); lying(b, p, N, .0150 * r.uniform(.9, 1.12), T3, G[i % 4] if i % 9 else '#B8602E', r, spin=math.atan2(-d.dot(X), d.dot(Y)) + r.uniform(-.7, .7), curl=-.10, stem=False, edge=1.12, vein=.74, lift=.22)
    # canes that got away
    for P in ([(-.030, -.006, .036), (-.052, -.014, .072), (-.080, -.022, .064), (-.092, -.026, .030)], [(.030, .000, .050), (.048, -.008, .088), (.074, -.016, .086), (.092, -.022, .056)], [(.000, .010, .058), (-.006, .006, .096), (.012, -.004, .110), (.030, -.012, .100)]):
        P = [V(p) for p in P]; stick(b, P, [.0034, .0030, .0026, .0018], C('#8A4A4E'), n=5, per=3, cap=.3); Q = smooth(P, 4)[0]
        for k in (3, 5, 7, 9): p = Q[k]; t = (Q[k + 1] - Q[k - 1]).normalized(); s_ = V((0, -1, 0)).cross(t).normalized() * (1 if k % 4 == 1 else -1); spike(b, p, p + s_ * .0075 + t * .002, .0016, tone('#8A4A4E'), tone('#E8B8A0'))
        for k, q in ((6, 1), (10, -1)): p = Q[k]; t = (Q[min(12, k + 1)] - Q[k - 1]).normalized(); leaf(b, p, t + V((q * .4, -.6, .2)), .0230, .0155, C(G[k % 4]), droop=.35, fat=False)
    # the fruit: beads pressed round a bead, so it is knobbly even from across the green
    KN = [V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) for a, e in ((-1.57, .15), (-.4, .1), (-2.75, .1), (-1.57, 1.0), (-1.57, -.75), (.6, .5))]
    def berry(p, q, k):
        c = (('#A9BC58', '#D2DC86'), ('#D8283A', '#FF6A5E'), ('#2A1636', '#5E3A78'))[k]; p = V(p); q *= (.80, .95, 1.1)[k]; fn = lambda u: mixt(tone(c[0], .8), tone(c[1]), ns(-.4, .9, u.z)); pinch(b, p, (q * .88, q * .88, q), r, fn, sub=1, jit=.02, gloss=.65)
        for d in KN[:5 if k else 3]: blob(b, p + d * q * .66, q * .44, P_(.65), sub=0, tint=tone(c[0]), top=tone(c[1]))
        fan(b, rg(p + UP * q * .86, UP, q * .85, 0, 5, .2), p + UP * q * 1.25, tone('#6E9A46'), tone('#94BC5A'))
    for (x, z, dy), ks in (((-.036, .036, 0), (2, 2, 1)), ((.030, .046, 0), (2, 1, 0)), ((-.004, .024, 0), (2, 1)), ((.004, .060, 0), (1, 2)), ((.050, .022, 0), (0, 2)), ((-.058, .018, 0), (1, 0))):
        hit = next(((p, n) for p, n, *_ in [BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(q.vertices) for q in o.data.polygons]).ray_cast(V((x, -.2, z)), V((0, 1, 0)))] if p), None)
        if not hit: continue
        for j, k in enumerate(ks): berry(hit[0] + V(((-.0095, .0095, .0005)[j], -.0085 - .002 * j, (.002, .004, -.0125)[j])), .0108, k)
    return make('blackberry', [o, b], 1600, warp=bent(wob=.002, seed=231))


def bonfireHeap():
    """for the fifth of November, and for the chair, which had it coming"""
    r = random.Random(232); b = Bag('bo'); W4 = ('#9A7650', '#B9956A', '#7E5C40', '#A98458')
    pinch(b, (.004, .012, .030), (.052, .044, .052), r, lambda u: mixt(tone('#2E221C'), tone('#5E4632'), ns(-.3, .9, u.z)), sub=2, jit=.10)
    # brushwood round the skirts
    for i in range(20):
        a = TAU * i / 20 + r.uniform(-.15, .15); q = r.uniform(.070, .096); p = pol(q, a, .004 + .008 * (i % 3)); d = pol(1, a + r.choice((-1, 1)) * r.uniform(.6, 1.3), r.uniform(-.02, .28)).normalized(); L = r.uniform(.026, .042); p = p * .97; stick(b, [p - d * L, p + V((0, 0, .003)), p + d * L], [.0036, .0030, .0014], C(r.choice(W4)), n=4, rnd=r, jit=.12, cap=.4)
    # logs leaned together
    top = V((.004, .008, .150))
    for i, (a, q, k, R) in enumerate(((-2.75, .098, .96, .0092), (-2.05, .084, .90, .0082), (-1.05, .086, .94, .0088), (-.35, .100, 1.02, .0094), (.45, .092, .92, .0080), (1.25, .086, 1.0, .0088), (2.05, .090, .95, .0084), (2.75, .096, 1.0, .0080))):
        f = pol(q, a) + UP * .002; e = top * 1.0 + pol(.010, a + 2.6, 0); e = f.lerp(e, k * 1.06); n_ = (e - f).normalized(); mid = f.lerp(e, .5) + V((r.uniform(-.004, .004), r.uniform(-.004, .004), 0)); stick(b, [f, mid, e], [R, R * .92, R * .80], C(W4[i % 4]), n=7, rnd=r, jit=.07, tint=jt(r, .08), tip='#E8CFA0')
    # an old boat's rib, and a bit of the boat
    rib = [V((-.092, -.030, .0)), V((-.094, -.034, .052)), V((-.070, -.034, .104)), V((-.026, -.024, .142)), V((.022, -.010, .176)), V((.044, -.004, .200))]; stick(b, rib, [.0074, .0082, .0086, .0082, .0070, .0058], C('#8FA0A0'), n=6, per=2, flat=.70, rnd=r, jit=.04, tip='#D6D2C2'); Q = smooth(rib, 4)[0]
    for k in (4, 8, 12): blob(b, Q[k] + V((-.002, -.0085, .001)), .0026, C('#B4532F', .3), sub=0)
    pl = V((-.022, -.052, .030)); d = V((.93, .02, .30)).normalized(); N = V((0, -.86, .50)); Y = N.cross(d).normalized(); slab(b, pl, [(-.066, -.0100), (.058, -.0110), (.066, -.0020), (.056, .0105), (-.070, .0095)], .0064, C('#3F8E88'), X=d, Y=Y, back=True, r=r, jit=.0012); patch(b, pl + (d.cross(Y)) * .0066, [(-.050, -.0070), (-.018, -.0075), (-.024, .0010), (-.046, .0020)], C('#C9B08A'), X=d, Y=Y); patch(b, pl + (d.cross(Y)) * .0066, [(.018, -.0010), (.044, -.0040), (.048, .0060), (.026, .0072)], C('#C9B08A'), X=d, Y=Y)
    # the chair: three legs and a grudge
    M = Matrix.Translation((.026, -.024, .118)) @ Euler((-.10, .52, .42)).to_matrix().to_4x4(); at = b.mark(); c = '#C2492F'; s_ = .0215
    slab(b, (0, 0, 0), rect(.050, .046, .004, full=True), .0062, C(c), X=(1, 0, 0), Y=(0, 1, 0), back=True, tint=jt(r, .04))
    for x, y, L in ((-s_, -s_ * .9, .044), (s_, -s_ * .9, .044), (-s_, s_ * .9, .044), (s_, s_ * .9, .017)): stick(b, [(x * .92, y * .92, .001), (x * 1.08, y * 1.08, -L)], [.0044, .0036], C(c), n=5, tint=jt(r, .06), tip='#E8CFA0')
    for x in (-s_, s_): stick(b, [(x * .95, s_ * .9, .002), (x * 1.0, s_ * 1.12, .058)], [.0044, .0040], C(c), n=5, tint=jt(r, .06))
    for z, h in ((.050, .0095), (.030, .0080)): slab(b, (0, s_ * (.96 + z * 3.2), z), rect(.045, h, .002, full=True), .0050, C(c), back=True, tint=jt(r, .06))
    b.place(at, M)
    # and a good armful from the garden
    for i in range(9): a = -1.9 + .32 * i; p = pol(.066, a, .012 + .010 * (i % 2)); leaf(b, p, pol(1, a, .2), r.uniform(.018, .026), .016, C(('#D9782E', '#E8B640', '#B4532F')[i % 3]), droop=.4, fat=False)
    return make('bonfireHeap', [b], 1600, warp=bent(wob=.002, seed=232))


def woodStack():
    """enough for the winter, and a room to let"""
    r = random.Random(233); b = Bag('ws'); W_, D = .076, .044; W4 = ('#8A6244', '#9A7048', '#7A5438', '#A87C54')
    for s_ in (-1, 1):
        stick(b, [(s_ * W_, -.012, 0), (s_ * (W_ + .002), -.012, .066), (s_ * (W_ + .001), -.012, .118)], [.0066, .0060, .0056], C('#8A5E3A'), n=5, rnd=r, jit=.05, tip='#E0BE88'); stick(b, [(s_ * W_, .018, 0), (s_ * W_, .018, .132)], [.0062, .0056], C('#7A5236'), n=5, rnd=r)
    for y in (-.012, .016): stick(b, [(-W_ * .95, y, .006), (W_ * .95, y, .006)], .0062, C('#6E4A32'), n=5)
    # logs, end on; the gap in the third row is taken. Only the outer ones run right through, the rest is a dark filling
    q0 = .0118; gap = V((.0215, 0, 0)); m6 = 6
    x, y0, y1, z0, z1 = W_ * .93, -D / 2 + .010, D / 2, .010, .112
    for q, N in ((((-x, y0, z0), (x, y0, z0), (x, y0, z1), (-x, y0, z1)), (0, -1, 0)), (((-x, y1, z0), (x, y1, z0), (x, y1, z1), (-x, y1, z1)), (0, 1, 0)), (((x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)), (1, 0, 0)), (((-x, y0, z0), (-x, y1, z0), (-x, y1, z1), (-x, y0, z1)), (-1, 0, 0))): b.add([V(v) for v in q], [(0, 1, 2, 3)], C('#4A3426'), None, V(N))
    for k, m in ((0, 6), (1, 5), (2, 6), (3, 5), (4, 6)):
        z = .0215 + k * q0 * 1.74
        for i in range(m):
            x = (i - (m - 1) / 2) * q0 * 2.02; q = q0 * r.uniform(.88, 1.03)
            if k == 2 and i == 3: gap = V((x, 0, z)); continue
            y0 = -D / 2 - r.uniform(-.004, .005); lb = [r.uniform(.90, 1.06) for _ in range(m6)]; ph = r.random(); P = lambda f, y: [V((x + math.cos(TAU * (j + ph) / m6) * q * f * lb[j], y, z + math.sin(TAU * (j + ph) / m6) * q * f * lb[j])) for j in range(m6)]; bk = tone(r.choice(W4)); ct = r.uniform(.92, 1.08); e = lambda h: tuple(c * ct for c in tone(h))
            b.add([V((x, y0 - .0014, z))] + P(.84, y0 - .0004), [(0, 1 + j, 1 + (j + 1) % m6) for j in range(m6)], P_(), [e('#B87C44')] + [e('#F6DCAA')] * m6, V((0, -1, 0)))
            edge = i in (0, m - 1); c = V((x, 0, z)); F_, o_ = P(.84, y0 - .0004), P(1.0, y0 + (.0030 if edge else .0110))
            for j in range(m6): j2 = (j + 1) % m6; out = (F_[j] + F_[j2]) / 2 - c; out.y = 0; b.add([F_[j], F_[j2], o_[j2], o_[j]] + ([V((o_[j].x, D / 2, o_[j].z)), V((o_[j2].x, D / 2, o_[j2].z))] if edge else []), [(0, 1, 2, 3)] + ([(3, 2, 5, 4)] if edge else []), P_(), [tuple(v * .85 for v in bk)] * 2 + [bk] * 2 + ([tuple(v * .7 for v in bk)] * 2 if edge else []), out)
    # the lodger
    g = gap + V((0, -.0125, -.0010)); blob(b, g + V((0, .020, 0)), (.0125, .012, .0120), C('#2A1C16'), sub=1); pinch(b, g, (.0088, .0090, .0082), r, lambda u: tone('#F2DCC0') if u.z < -.15 and u.y < .2 else tone('#B88A66'), sub=1, jit=.02); blob(b, g + V((0, -.0100, -.0012)), .0020, C('#E58F86', .5), sub=1)
    for q in (-1, 1): bead(b, g + V((q * .0040, -.0074, .0022)), .0021, white=False); stick(b, [g + V((q * .0064, -.001, .0068)), g + V((q * .0072, -.0024, .0072))], [.0046, .0040], C('#D9A08A'), n=6, cap=.3); blob(b, g + V((q * .0038, -.0098, -.0066)), (.0022, .0020, .0016), C('#F2C6B0'), sub=0)
    # a roof of odd boards, and moss
    zr = .1210; Xr, Yr = V((1, 0, .02)).normalized(), V((0, .94, .34)).normalized()
    for i, (y, c) in enumerate(((-.0290, '#A8583A'), (-.0085, '#B8683E'), (.0120, '#A8583A'))):
        for j, (x0, x1) in enumerate(((-.092, -.030), (-.029, .036), (.037, .092)) if i % 2 == 0 else ((-.091, -.006), (-.005, .091))): o = V(((x0 + x1) / 2, y - .004, zr + (y + .029) * .37 + .0024 * (2 - i) * -1 + .004)); slab(b, o, rect(x1 - x0, .0265, .003, full=True), .0056, C(c), X=Xr, Y=(Yr + V((0, 0, -.12))).normalized(), back=True, tint=jt(r, .10), r=r, jit=.0014)
    N = Xr.cross(Yr)
    for x, y, q in ((-.060, -.030, .0110), (-.048, -.022, .0075), (.052, .004, .0100)): blob(b, V((x, y, zr + (y + .029) * .37 + .0088)), (q, q * .7, .0030), C('#7E9A48'), r=r, tint=(.86, .9, .8), top=(1.15, 1.15, 1.05))
    q = V((.098, -.026, .0085)); d = pol(1, .5); stick(b, [q - d * .020, q + d * .020], .0085, C(W4[1]), n=7, tip='#F0D09A', rnd=r, jit=.05)
    tuft(b, (-.086, -.018, 0), .022, r, 5); tuft(b, (.074, -.030, 0), .016, r, 4)
    return make('woodStack', [b], 1600, warp=bent(wob=.0022, kx=.03, seed=233))


def firTree():
    """dressed with what the tide left, which is as good as anything"""
    r = random.Random(234); b, g = Bag('fi'), Bag('fig'); n = 10; zt = .044
    turn(b, [(.0280, 0), (.0325, .010), (.0350, .026), (.0365, zt), (.0325, zt), (.0310, zt - .006)], C('#B9834E'), n=n, tints=[(.72, .7, .68), (.95, .95, .95), (1.05, 1.03, 1), (1.12, 1.1, 1.05), (1.0, .95, .9), (.5, .45, .4)], cols=[(1, 1, 1), (.84, .82, .80), (1.07, 1.05, 1.02)])
    for z, q in ((.0105, .0325), (.0320, .0355)): turn(b, [(q + .0002, -.0036), (q + .0028, 0), (q + .0006, .0038)], C('#3F8E88', .35), (0, 0, z), n=n)
    turn(b, [(.0320, zt - .004), (0, zt - .002)], C('#4A3426'), n=8); stick(b, [(0, 0, .036), (.001, 0, .080)], .0085, C('#6E4A32'), n=6)
    # five skirts, each a bit less sure of itself
    T_ = ((.062, .0640, .044), (.090, .0560, .042), (.118, .0455, .040), (.146, .0345, .038), (.172, .0225, .040)); m = 9; dk, md, lt = tone('#1C4A30'), tone('#2F7448'), tone('#5FA35E')
    for k, (z, w, h) in enumerate(T_):
        ph = r.random(); rim = [V((math.cos(TAU * (i / 2 + ph) / m) * w * (1 if i % 2 == 0 else .74) * r.uniform(.94, 1.06), math.sin(TAU * (i / 2 + ph) / m) * w * (1 if i % 2 == 0 else .74) * r.uniform(.94, 1.06), z - (.008 if i % 2 == 0 else -.001) + r.uniform(-.002, .002))) for i in range(2 * m)]; mid = [V((p.x * .52, p.y * .52, z + h * .42)) for p in rim[::2]]; apx = V((0, 0, z + h)); V0 = [V((0, 0, z + .006))] + rim + mid + [apx]
        F_ = [(0, 1 + (i + 1) % (2 * m), 1 + i) for i in range(2 * m)]; o = 1 + 2 * m
        for i in range(m): a, c, e = 1 + 2 * i, 2 + 2 * i, 1 + (2 * i + 2) % (2 * m); p, q = o + i, o + (i + 1) % m; F_ += [(a, c, p), (c, q, p), (c, e, q), (p, q, o + m)]
        b.add(V0, F_, P_(), [tuple(c * .55 for c in dk)] + [jog(r, lt if i % 2 == 0 else md, .10) for i in range(2 * m)] + [md] * m + [dk])
        for i in range(2 * m if k < 2 else m): j = i if k < 2 else i * 2; p = rim[j] if j < 2 * m else rim[0]; o_ = p.lerp(V((0, 0, z + h * .8)), .16 + .24 * (i % 3) / 2); d = V((p.x, p.y, 0)).normalized(); spike(b, o_ + UP * .0010, o_ + d * .0135 - UP * .0045 + V((r.uniform(-.004, .004), 0, 0)), .0042, md, jog(r, tone('#86C06E'), .10))
    at = lambda a, z, k=1.0: pol((.0700 - .0480 * (z - .050) / .150) * k, a, z)
    # a scrap of net, corks and all
    for e in (0, 1):
        P = [at(-2.75 + 2.35 * i / 12, .086 + .036 * i / 12 - .012 * math.sin(math.pi * i / 12) + (.0085 if (i + e) % 2 else -.0085), 1.02) for i in range(13)]; stick(b, P, .0016, C('#F0E2C0'), n=3, cap=None)
    for i, c in enumerate(('#E8583A', '#F6F1E6', '#E8583A', '#F6F1E6')): p = at(-2.65 + .70 * i, .0765 + .0105 * i - .008 * math.sin(math.pi * i / 3), 1.05); blob(b, p, .0060, C(c, .3), sub=0)
    # shells
    for a, z, c, q in ((-1.38, .071, '#F2A48E', .0110), (-2.35, .118, '#FFF0D8', .0100), (-.95, .142, '#E8B0C8', .0095)): p = at(a, z, 1.17); scallop(b, p, q, V((p.x, p.y, .042)).normalized(), (0, 0, 1), c, n=4, cup=.34)
    p = at(-.62, .094, 1.06); star(b, p, V((p.x, p.y, .02)), .0145, '#F08A3C', spin=.3, bumps=False); p = at(-1.75, .160, 1.10); star(b, p, V((p.x, p.y, .02)), .0105, '#D8583A', spin=-.2, bumps=False)
    N = V((0, -1, .18)); star(b, (0, -.001, .2205), N, .0205, '#F0B73E', up=(.10, 0, 1), t=.36, gloss=.65, bumps=False); stick(b, [(0, 0, .205), (0, 0, .216)], .0030, C(BRASS, .6), n=5)
    # lights
    for i, (a, z) in enumerate(((-2.90, .066), (-2.02, .064), (-.72, .062), (-.12, .074), (-2.62, .104), (-1.62, .100), (-.30, .110), (-2.10, .142), (-1.05, .124), (-.62, .150), (-1.62, .176), (1.5, .078))):
        p = at(a, z, 1.03); d = V((p.x, p.y, 0)).normalized() * .55 - UP; turn(g, [(.0032, -.0030), (.0090, .0046), (.0088, .0112), (0, .0172)], glow(('#FFC23A', '#FF8A2E', '#F2553E', '#5CC8A4')[i % 4], 1.6), p + UP * .010, n=7, ax=d, tints=[(.50, .42, .36), (.88, .82, .74), (1.08, 1.08, 1.08), (1.15, 1.2, 1.2)])
    return make('firTree', {'body': (None, [b]), 'glow': (None, [g])}, 1600, warp=bent(wob=.002, tw=.2, seed=234))


def birdTable():
    """one crust, one customer"""
    r = random.Random(235); b = Bag('bi'); zt = .080; X, Y = (1, 0, 0), (0, 1, 0)
    for a in (.35, .35 + math.pi / 2): d = pol(1, a); stick(b, [d * -.034 + UP * .004, d * .034 + UP * .005], .0052, C('#7A5236'), n=5, tint=jt(r, .06), tip='#D9B684')
    stick(b, [(0, 0, 0), (.003, .001, .040), (.001, 0, zt)], [.0078, .0066, .0070], C('#8A5E3A'), n=6, rnd=r, jit=.05); [stick(b, [(s_ * .0055, 0, .056), (s_ * .024, 0, zt)], .0036, C('#7A5236'), n=5) for s_ in (-1, 1)]
    for i, (y, c) in enumerate(((-.0225, '#C99A62'), (0, '#D6AA72'), (.0225, '#C0905A'))): slab(b, (r.uniform(-.001, .001), y, zt), rect(.096, .0215, .002, full=True), .0058, C(c), X=X, Y=Y, back=True, tint=jt(r, .05), r=r, jit=.0008)
    zf = zt + .0058
    for p, q in (((-.048, -.0335), (.048, -.0335)), ((-.048, .0335), (.048, .0335)), ((-.0475, -.033), (-.0475, .033)), ((.0475, -.033), (.0475, .033))): stick(b, [V((*p, zf + .0015)), V((*q, zf + .0015))], .0036, C('#9A6E40'), n=5, tint=jt(r, .06))
    for s_ in (-1, 1): stick(b, [(s_ * .040, .019, zf), (s_ * .0405, .017, zf + .060)], [.0042, .0038], C('#8A5E3A'), n=5)
    # the roof, shingled with what was left of the tailor's
    zr = zf + .056; ridge_ = V((0, .017, zr + .030)); cols = ('#3F8E88', '#4E9C94', '#357C78')
    for s_ in (-1, 1):
        d = V((0, s_ * .040, -.026)); L = d.length; Yd = -d.normalized()
        for k in range(3):
            m = 4 if k % 2 else 5
            for i in range(m): w = .118 / m; x = -.059 + w * (i + .5); o = ridge_ + d * ((k + 1.0) / 3) + V((0, 0, .0030 - .0010 * k)) ; slab(b, V((x, o.y, o.z)), [(w * .47, .0215), (-w * .47, .0215), (-w * .47, .003), (-w * .30, -.001), (w * .30, -.001), (w * .47, .003)], .0044, C(cols[(i * 2 + k) % 3], .1), X=(-s_, 0, 0) if s_ > 0 else (1, 0, 0), Y=Yd, tint=jt(r, .08), r=r, jit=.0008)
        b.add([ridge_ + V((x, 0, -.0005)) + d * t for x, t in ((-.058, 0), (.058, 0), (.058, 1.04), (-.058, 1.04))], [(0, 1, 2, 3)], C('#5A3E2A'), None, V((0, s_ * -.3, -1)))
    stick(b, [ridge_ + V((-.062, 0, .0040)), ridge_ + V((0, 0, .0030)), ridge_ + V((.062, 0, .0044))], .0050, C('#E8B640'), n=6)
    for s_ in (-1, 1): b.add([ridge_ + V((s_ * .055, 0, -.002)), ridge_ + V((s_ * .055, .034, -.024)), ridge_ + V((s_ * .055, -.034, -.024))], [(0, 1, 2)], C('#C99A62'), None, V((s_, 0, 0)))
    # the crust: the end of a loaf, one bite down
    c = V((-.0205, -.0120, zf)); R_ = lambda k, y: [V((c.x + x * k, c.y + y, c.z + .0002 + (z - .0115) * k + .0115)) for x, z in ((-.0135, 0), (.0135, 0), (.0150, .0120), (.0125, .0215), (.0060, .0195), (.0030, .0245), (-.0085, .0255), (-.0155, .0200), (-.0145, .0100))]; cr, ct = tone('#B8702E'), tone('#8A4A1E'); cm = tone('#FBE6B8'); q = [R_(.80, -.0075), R_(.97, -.0072), R_(1.02, 0), R_(.94, .0075)]; m = 9
    b.add([V((c.x, c.y - .0080, c.z + .0118))] + [p for w in q for p in w] + [V((c.x, c.y + .0080, c.z + .0118))], [(0, 1 + (i + 1) % m, 1 + i) for i in range(m)] + [(1 + a * m + i, 1 + a * m + (i + 1) % m, 1 + a * m + m + (i + 1) % m, 1 + a * m + m + i) for a in range(3) for i in range(m)] + [(1 + 3 * m + i, 1 + 3 * m + (i + 1) % m, 1 + 4 * m) for i in range(m)], P_(.05), [cm] + [cm] * m + [cr] * m + [cr] * m + [ct] * m + [ct]); f = len(b.f) - (m * 2 + 3 * m)
    if (b.v[b.f[f][1]] - b.v[b.f[f][0]]).cross(b.v[b.f[f][2]] - b.v[b.f[f][0]]).y > 0: b.f[f:] = [w[::-1] for w in b.f[f:]]
    for x, y in ((-.002, -.024), (-.034, -.027), (.004, -.016), (.034, -.026)): blob(b, (x, y, zf + .0012), (.0022, .0018, .0014), C('#F6DDA8'), sub=0)
    S.robin(b, V((.0200, -.0330, zf + .0205)), .0165, r, -.25)
    for q_ in (-1, 1): stick(b, [(.0200 + q_ * .005, -.0330, zf + .0090), (.0200 + q_ * .0055, -.0345, zf + .0040)], .0011, C('#5A3E2A'), n=3)
    tuft(b, (-.026, -.014, 0), .022, r, 6); tuft(b, (.030, -.004, 0), .018, r, 5)
    return make('birdTable', [b], 1300, warp=bent(wob=.0018, kx=-.03, seed=235))


def iceSlide():
    """somebody went the whole way. Their mitten did not"""
    r = random.Random(236); b = Bag('ic'); L, W_ = .150, .040; nx = 26
    def half(x): t = abs(x) / L; return W_ * max(0, 1 - t ** 5.0) ** .5 * (1 + .09 * noise.noise(V((x * 26, 1.7, 0))) + .05 * math.sin(x * 60))
    xs = [-L * math.cos(math.pi * i / nx) for i in range(nx + 1)]; wv = lambda x: .0065 * math.sin(x * 17 + .6)
    prof = ((-1.0, 0, '#A9C8EA'), (-.93, .0052, SNOW), (-.80, .0058, '#FFFFFF'), (-.71, .0030, '#BFDDF2'))
    for s_ in (-1, 1):        # the snow it was swept out of
        vs, tt = [], []
        for x in xs:
            for k, z, c in prof: vs.append(V((x * (1 if abs(k) > .9 else .985 if abs(k) > .75 else .965), wv(x) + s_ * k * -half(x) if k else 0, z * r.uniform(.86, 1.12) if z else 0))); tt.append(tone(c))
        b.add(vs, [(4 * i + j, 4 * i + 4 + j, 4 * i + 5 + j, 4 * i + 1 + j) for i in range(nx) for j in range(3)], P_(), tt, UP)
    ice = Bag('ice'); ks = (-.74, -.40, 0, .40, .74); vs, tt = [], []
    for x in xs:
        for k in ks: q = noise.noise(V((x * 22, k * 1.4, 3.1))); vs.append(V((x * .972, wv(x) + k * half(x), .0030 - .0004 * abs(k) + .0003 * q))); tt.append(mixt(mixt(tone('#6FB6E0'), tone('#B8E4F6'), ns(-.35, .45, q)), tone('#D8F1FB'), ns(.55, .74, abs(k)) * .7))
    b.add(vs, [(5 * i + j, 5 * i + 5 + j, 5 * i + 6 + j, 5 * i + 1 + j) for i in range(nx) for j in range(4)], P_(.72), tt, UP)
    # two boots' worth of line, wobbling where it nearly went wrong
    m = 15
    for s_ in (-1, 1):
        vs, tt = [], []
        for i in range(m + 1): t = i / m; x = -.122 + .216 * t; wob = .0075 * math.sin(t * 9 + .5) * ns(.35, .75, t); y = wv(x) + s_ * (.0085 + .0035 * t * t) + wob; w = .0034 * min(1, 5 * t + .25, 5 * (1 - t) + .4); vs += [V((x, y - w, .0037)), V((x, y, .0034)), V((x, y + w, .0037))]; tt += [tone('#FFFFFF', 1.08), tone('#7FB4D8'), tone('#FFFFFF', 1.08)]
        b.add(vs, [(3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j) for i in range(m) for j in range(2)], P_(.3), tt, UP)
    # the mitten
    at = b.mark(); rd = C('#D8402E'); blob(b, (0, .0010, .0060), (.0125, .0160, .0072), rd, sub=2, tint=(.80, .76, .76), top=(1.12, 1.1, 1.1)); stick(b, [(-.0090, .004, .0058), (-.0165, -.0045, .0066), (-.0185, -.0100, .0064)], [.0052, .0052, .0044], rd, n=6)
    turn(b, [(.0100, -.0050), (.0122, -.0030), (.0122, .0030), (.0100, .0048), (0, .0046)], C('#FFF3DC'), (0, .0165, .0066), n=10, ax=(0, 1, .06), sq=(1, .68), tints=[(.8, .8, .8), (1, 1, 1), (1.05, 1.05, 1.05), (.9, .88, .84), (.5, .4, .36)], cols=[(1, 1, 1), (.88, .87, .85)])
    b.place(at, Matrix.Translation((.113, wv(.113) - .004, .0012)) @ Euler((.10, -.14, -1.15)).to_matrix().to_4x4() @ Matrix.Scale(1.12, 4))
    for a, q in ((-2.6, .0062), (-1.5, .0070), (-.2, .0058), (.9, .0064), (2.2, .0056)): blob(b, V((.113, wv(.113) - .003, .0026)) + pol(.0165, a), (q, q * .8, .0026), P_(.5), sub=1, r=r, tint=tone('#8FC4E4'), top=tone('#F2FAFF'))
    return make('iceSlide', [b], 1100)


def lambs():
    """nobody has ever seen how they get up there"""
    r = random.Random(237); b = Bag('la'); wool = lambda c0, c1: (lambda p, n: mixt(tone(c0), tone(c1), ns(-.6, .75, n.z + .35 * noise.noise(p * 60)))); out = []
    def lamb(z0, k, side, turn_, face, cream, lid, seed):
        q = random.Random(seed); o = V((-.003 * side, 0, z0)); c = o + UP * .0460 * k; rx, ry, rz = .0360 * k, .0265 * k, .0250 * k; parts = [ball(c, (rx * .95, ry * .95, rz * .95))]
        for i in range(26): z = 1 - 2 * (i + .5) / 26; a = 2.39996 * i; e = math.sqrt(1 - z * z); parts.append(ball(c + V((math.cos(a) * e * rx * .86, math.sin(a) * e * ry * .86, z * rz * .86)), .0110 * k * q.uniform(.86, 1.12)))
        out.append(fuse(parts, 250, wool(*cream), voxel=.0022, smooth=1, ground=False, lump=.0008, dents=0, seed=seed)); fc = C(face)
        for x, y in ((-.0215, -.0125), (.0215, -.0125), (-.0205, .0125), (.0205, .0125)): p = o + V((x * k, y * k, 0)); stick(b, [p + UP * .0320 * k, p + V((0, -.0006, .0070 * k)), p + V((0, -.0010, .0012))], [.0062 * k, .0052 * k, .0060 * k], fc, n=6, tint=(1, 1, 1))
        h = c + V((side * .0350 * k, -.0170 * k, .0215 * k)); at = b.mark(); s_ = .0150 * k            # the head, at the origin, looking down -Y
        blob(b, (0, 0, 0), (s_ * .86, s_ * .88, s_ * .96), fc, sub=2, tint=(.88, .88, .88), top=(1.1, 1.1, 1.1)); blob(b, (0, -s_ * .72, -s_ * .34), (s_ * .60, s_ * .66, s_ * .52), fc, sub=2, tint=(.95, .95, .95), top=(1.16, 1.14, 1.12))
        b.add([(-s_ * .22, -s_ * 1.36, -s_ * .16), (s_ * .22, -s_ * 1.36, -s_ * .16), (0, -s_ * 1.42, -s_ * .40)], [(0, 1, 2)], C('#E58F86', .5), None, V((0, -1, 0)))
        for e in (-1, 1):
            leaf(b, (e * s_ * .70, s_ * .10, s_ * .30), (e, -.12, -.10 if lid else .22), s_ * 1.30, s_ * .78, fc, up=(0, -.35, 1), droop=.28, tint=(1, 1, 1)); blob(b, (e * s_ * .46, -s_ * .70, s_ * .26), s_ * .29, C(MILK, .9), sub=1); blob(b, (e * s_ * .46, -s_ * .90, s_ * (.22 if lid else .30)), s_ * .19, C(BLACK, 1), sub=1); blob(b, (e * s_ * .42, -s_ * 1.03, s_ * (.28 if lid else .37)), s_ * .055, C('#FFFFFF', .95), sub=0)
            if lid: blob(b, (e * s_ * .46, -s_ * .69, s_ * .36), (s_ * .31, s_ * .31, s_ * .24), fc, sub=1, tint=(1.12, 1.1, 1.08), rot=(.25, 0, 0))
        b.place(at, Matrix.Translation(h) @ Euler((.10 if lid else -.10, 0, turn_)).to_matrix().to_4x4()); t = tone(cream[1]); R3 = Euler((0, 0, turn_)).to_matrix()
        for x, y, z, w in ((0, -.10, .98, .62), (-.48, .10, .80, .46), (.48, .10, .80, .46), (0, .45, .80, .6)): pinch(b, h + R3 @ V((x, y, z)) * s_, s_ * w, q, lambda u: tuple(v * (.82 + .2 * u.z) for v in t), sub=1, jit=.08)
        stick(b, [c + V((-side * .0330 * k, .004, .008 * k)), c + V((-side * .0470 * k, .001, .010 * k)), c + V((-side * .0520 * k, -.001, -.002 * k))], [.0062 * k, .0072 * k, .0056 * k], P_(), n=6, tint=t)
        return c
    c = lamb(0, 1.0, -1, -.18, '#F0D2B0', ('#4A342C', '#A07A5E'), True, 5); zt = c.z + .0250 * 1.0 + .0065
    lamb(zt, .84, 1, .22, '#F2C9AE', ('#BCA898', '#FFFBF0'), False, 8)
    tuft(b, (-.040, -.026, 0), .020, r, 6); tuft(b, (.034, -.020, 0), .018, r, 5); stalk(b, [(.010, -.034, 0), (.010, -.034, .011)], .0014, tone('#6E9A46')); daisy(b, (.010, -.034, .0125), (.1, -.6, 1), .0088, r)
    return make('lambs', out + [b], 1600, warp=bent(wob=.0015, kx=.04, seed=237))


BUILD = [budTree, fruitTree, goldTree, lightTree, bluebells, foxglove, strawberry, barley, toadring, conkers, frostFern, ribbonPole, beeHive, washLine, deckChair, lemonade, hayBale, appleBasket, blackberry, bonfireHeap, woodStack, firTree, birdTable, iceSlide, lambs]

if __name__ == '__main__':
    T_ = {f.__name__: f for f in BUILD}; export('xyear2' if ONLY else 'year2', [T_[n]() for n in (T_ if ONLY == ['draft'] else ONLY) or T_])
