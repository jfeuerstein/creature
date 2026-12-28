"""What a neighbor holds up while they talk to you.  Pack `hands`.

  tools/blender.sh art/hands.py                     everything -> public/models/hands.glb
  tools/blender.sh art/hands.py handPage handCup    just those -> public/models/xhands.glb (scratch, delete after)

Each thing is held out by somebody 1.6 tall and seen 40 to 60 pixels high, so it is thick, has one idea and few colours.
The origin is where it is gripped: bottom middle, top end up, face to -Y. Nothing stands on the ground, so backs and
undersides are kept. Small pressed pieces come from works2.py, petals and pinches from seasons.py through year2.py.
"""
from year2 import *

ONLY = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
INKB, PAPER, UNDER = '#34465C', '#FFF2D6', '#DDB878'
PI = math.pi


def held(name, parts, seed, kx=0.0, wob=.0012, tris=1600): return make(name, parts, tris, ground=False, warp=bent(wob=wob, kx=kx, seed=seed))


# ================================================================ writing on things that bend
def face(F, u, v):
    e = .01; X = F(min(1, u + e), v) - F(max(0, u - e), v); Y = F(u, min(1, v + e)) - F(u, max(0, v - e)); return X.cross(Y).normalized()


def coil(b, F, uv, w, mat, th=.0016, tint=(1, 1, 1)):
    """a thin roll of clay pressed along a line on the sheet F(u, v). w: half its width, one number or one per point"""
    W = [w] * len(uv) if isinstance(w, (int, float)) else w; P, N = [F(*q) for q in uv], [face(F, *q) for q in uv]; m = len(uv); vs, tt = [], []
    for i in range(m):
        t = (P[min(m - 1, i + 1)] - P[max(0, i - 1)]).normalized(); s = N[i].cross(t).normalized(); o = P[i] + N[i] * th; vs += [o - s * W[i], o + N[i] * W[i] * .7, o + s * W[i]]; tt += [tuple(c * .82 for c in tint), tint, tuple(c * .82 for c in tint)]
    return b.add(vs, [(3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j) for i in range(m - 1) for j in (0, 1)], mat, tt, N[m // 2])


def dab(b, F, c, pts, mat, wh, th=.0016, up=.0008):
    """a flat dab with this outline round c on the sheet. pts in metres, wh: width and height of the sheet"""
    q = [(c[0] + x / wh[0], c[1] + y / wh[1]) for x, y in pts]; N = face(F, *c); return b.add([F(*p) + N * th for p in q] + [F(*c) + N * (th + up)], [(i, (i + 1) % len(q), len(q)) for i in range(len(q))], mat, None, N)


def scrawl(b, F, r, v, u0, u1, w, mat, th=.0016, amp=.010, m=9):
    ph = r.uniform(0, 6); return coil(b, F, [(u0 + (u1 - u0) * i / (m - 1), v + amp * math.sin(i * 1.35 + ph) + r.uniform(-.3, .3) * amp) for i in range(m)], [w * (.55 if i in (0, m - 1) else r.uniform(.88, 1.1)) for i in range(m)], mat, th)


def claw(b, F, c, s, mat, wh, th=.0016):
    """a lobster signs here"""
    at = lambda x, y: (c[0] + x * s / wh[0], c[1] + y * s / wh[1])
    dab(b, F, at(.04, -.34), [(math.cos(TAU * i / 9) * .46 * s, math.sin(TAU * i / 9) * .44 * s) for i in range(9)], mat, wh, th); dab(b, F, at(0, -1.02), [(math.cos(TAU * i / 6) * .22 * s, math.sin(TAU * i / 6) * .15 * s) for i in range(6)], mat, wh, th)
    coil(b, F, [at(*q) for q in ((.26, -.10), (.46, .26), (.42, .66), (.12, .98))], [.24 * s, .27 * s, .21 * s, .03 * s], mat, th); coil(b, F, [at(*q) for q in ((-.26, -.04), (-.44, .26), (-.36, .54), (-.12, .72))], [.16 * s, .17 * s, .12 * s, .03 * s], mat, th)


# ================================================================ paper
def handPage():
    """five lines and a signature that did not need a pen"""
    r = random.Random(301); b = Bag('pg'); w, h = .0470, .0600; o, d, R = V((.0110, 0, .0475)), V((.70, 0, .714)), .0062
    def F(u, v):
        x, z = (u - .5) * w * (1 + .02 * math.sin(v * 7)), v * h * (1 + .012 * math.sin(u * 5 + 1)); p = V((x, -.0040 * (1 - (2 * u - 1) ** 2) + .0022 * math.sin(v * 4.2), z)); s = (V((x, 0, z)) - o).dot(d)
        if s > 0: a = s / R; p = p - d * s + d * R * math.sin(a) + V((0, -R * (1 - math.cos(a)), 0))
        return p
    cloth(b, F, 11, 13, lambda i, j: PAPER, th=.0017, back=lambda i, j: UNDER); ink = C(INKB)
    for v, u1 in ((.86, .50), (.725, .66), (.59, .90), (.455, .87), (.32, .50)): scrawl(b, F, r, v, .11, u1, .00135, ink, .0017)
    claw(b, F, (.735, .165), .0078, C('#D2402C'), (w, h), .0017)
    return held('handPage', [b], 301)


def handList():
    """half of it is done, which is more than anybody expected"""
    r = random.Random(302); b = Bag('li'); w = .0300; La, Ls, Lt = .0520, .0480, .0250; n = 160; P = []; p, a = V((0, 0, 0)), 0.0
    for i in range(n + 1): P.append(p.copy()); s = La * i / n; a += La / n / (.0082 - .0046 * s / La); p = p + V((0, -math.sin(a), -math.cos(a))) * La / n
    foot = P[::-1]; Q = []; p, a = V((0, 0, Ls)), 0.0
    for i in range(n + 1): Q.append(p.copy()); a += Lt / n / (.0098 - .0030 * i / n); p = p + V((0, -math.sin(a), math.cos(a))) * Lt / n
    L = La + Ls + Lt; z0 = min(q.z for q in P)
    def F(u, v):
        s = v * L; k = lambda A, t: (lambda i: A[i].lerp(A[i + 1], t * n - i))(min(n - 1, int(t * n)))
        q = k(foot, s / La) if s < La else k(Q, (s - La - Ls) / Lt) if s > La + Ls else V((0, -.0014 * math.sin(PI * (s - La) / Ls), s - La)); return V(((u - .5) * w, q.y, q.z - z0))
    cloth(b, F, 3, 32, lambda i, j: PAPER, th=.0015, back=lambda i, j: UNDER); ink, red = C(INKB), C('#D2402C')
    for i in range(6):
        v = (La + Ls - .0040 - .0074 * i) / L; scrawl(b, F, r, v, .37, (.90, .78, .92, .70, .86, .80)[i], .00130, ink, .0015, amp=.0045, m=6)
        if i in (0, 1, 3): coil(b, F, [(.09, v + .001), (.165, v - .021), (.31, v + .032)], [.0008, .0017, .0009], red, .0015)
    return held('handList', [b], 302)


def handCards():
    """seven places, one of which he has been to"""
    r = random.Random(303); b = Bag('cd'); w, h, t = .0235, .0400, .0022; cols = ('#D2502E', '#EDB636', '#2F8F88', '#EE7E97', '#3A66A8', '#86A63E', '#83509A')
    pic = (('#CFE6EA', '#3F8E88'), ('#FFE3B0', '#C9743A'), ('#F9D3C4', '#5A7FB0'), ('#D9ECF2', '#7E9A48'), ('#FBE7B6', '#D8705A'), ('#DCE6F4', '#4C7F8C'))
    for i in range(7):
        a = math.radians(44 - 88 * i / 6); X, Y = V((math.cos(a), 0, -math.sin(a))), V((math.sin(a), 0, math.cos(a))); O = V((0, .0085 - .0026 * i, .0085)) - Y * .0040; slab(b, O, rect(w, h, .0030, cy=h / 2, full=True), t, C(cols[i], .15), X=X, Y=Y, back=True, tint=jt(r, .04)); f = O + V((0, -t, 0)); a_, c_ = w / 2 - .0028, h - .0028
        if i < 6: k = h * .60; patch(b, f, [(a_, k), (a_, c_), (-a_, c_), (-a_, k)], C(pic[i][0]), X=X, Y=Y); patch(b, f, [(a_, .003), (a_, k), (0, k + .0022), (-a_, k), (-a_, .003)], C(pic[i][1]), X=X, Y=Y); continue
        patch(b, f, [(a_, .003), (a_, c_), (-a_, c_), (-a_, .003)], C('#FFF6E2'), X=X, Y=Y); F = lambda u, v: f + X * (u - .5) * w + Y * v * h
        for v, u1 in ((.46, .84), (.335, .78), (.21, .60)): scrawl(b, F, r, v, .18, u1, .00115, C(INKB), .0006, m=6)
        s = f + X * .0040 + Y * .0300; slab(b, s, rect(.0098, .0116, .0010, full=True), .0012, C('#FFFFFF'), X=X, Y=Y); slab(b, s, rect(.0074, .0092, .0008, full=True), .0020, C('#D2402C'), X=X, Y=Y); blob(b, s + V((0, -.0022, 0)), (.0021, .0009, .0021), C('#FFE2A0'), sub=1)
        coil(b, F, [(.12, .80), (.22, .84), (.32, .80), (.42, .84), (.52, .80)], .0010, C('#8792A8'), .0006)
    return held('handCards', [b], 303)


def handLetter():
    """he only looked at the first line. Then he looked at the rest"""
    r = random.Random(304); b = Bag('le'); w, h, t = .0640, .0430, .0190; kr = '#DFAC66'; bul = lambda u, v: t / 2 * max(0, (1 - abs(u) ** 2.6) * (1 - abs(v) ** 2.6)) ** .5
    def P(u, v, s): return V((u * w / 2 * (1 - .05 * (1 - abs(v) ** 2.6) * abs(u)), -s * (bul(u, v) + .0010), h / 2 + v * h / 2 * (1 - .05 * (1 - abs(u) ** 2.6) * abs(v))))
    tear = [(-1, 1), (.02, 1), (.08, .84), (.20, .70), (.32, .82), (.44, .60), (.58, .74), (.70, .58), (.82, .80), (.90, .74), (1, .98)]
    def top(u):
        for (a, p), (c, q) in zip(tear, tear[1:]):
            if u <= c + 1e-6: return p + (q - p) * (u - a) / (c - a)
        return 1
    gape = lambda u: .0052 * math.sin(PI * max(0, min(1, (u - .02) / .98)))
    F = lambda a, c: (lambda u, v: P(u, v, 1) + V((0, -gape(u) * c ** 3, 0)))(2 * a - 1, -1 + c * (1 + top(2 * a - 1))); B = lambda a, c: P(2 * a - 1, 2 * c - 1, -1)
    cloth(b, F, 18, 7, lambda i, j: kr, th=.0013, back=lambda i, j: '#8A5C34'); cloth(b, B, 8, 6, lambda i, j: '#9A6A3C', th=.0013, back=lambda i, j: kr)
    # the letter, folded, coming out to see
    for y, x, z, a, k, c in ((.0028, .0135, .0220, .13, 0, '#EBDCBA'), (-.0006, .0125, .0205, .10, 1, '#FFFFF6')): X, Y = V((math.cos(a), 0, -math.sin(a))), V((math.sin(a), 0, math.cos(a))); slab(b, (x, y, z), rect(.0300, .0350, .002, cy=.0175, full=True), .0026, C(c), X=X, Y=Y, back=True, r=r, jit=.0006)
    # the flap, what is left of it
    ur = lambda c: .02 + .20 * c * (1 - c) + (.05 if int(round(c * 5)) % 2 else -.02) * (1 - c); G = lambda a, c: (lambda u: P(u, max(-1, .98 - 1.10 * c), 1) + V((0, -.0024, 0)))(-(1 - c) * .96 - .02 + a * (ur(c) + (1 - c) * .96 + .04)); cloth(b, G, 5, 5, lambda i, j: kr, th=.0015, back=lambda i, j: '#FFE3B0')
    f_ = lambda u, v: P(2 * u - 1, 2 * v - 1, 1); coil(b, f_, [(.03 + .47 * i / 6, .955 - .555 * i / 6) for i in range(7)], .0011, C('#A8703A'), .0022)
    q = P(.0, -.10, 1) + V((0, -.0028, 0)); lb = [r.uniform(.86, 1.14) for _ in range(12)]; wx = C('#C41F2A', .6); turn(b, [(.0092, -.0010), (.0108, .0010), (.0100, .0032), (.0076, .0036), (.0066, .0020), (0, .0022)], wx, q, n=12, ax=(0, -1, .05), tints=[(.7, .7, .7), (.95, .95, .95), (1.15, 1.15, 1.15), (1.1, 1.1, 1.1), (.68, .68, .68), (.9, .9, .9)], lobes=lambda s: lb[s]); star(b, q + V((0, -.0018, 0)), (0, -1, .05), .0058, '#E2414A', t=.30, gloss=.6, bumps=False); blob(b, q + V((.0070, .0002, -.0098)), (.0030, .0020, .0036), wx, sub=1)
    return held('handLetter', [b], 304)


# ================================================================ tools
def handPencil():
    """he chews when he counts"""
    r = random.Random(305); b = Bag('pc'); n, R = 18, .0112; blue, dk, wood, raw, lead = tone('#2F74C4'), tone('#1D4C8C'), tone('#EBC488'), tone('#C98F4E'), tone('#1F3E78')
    hexr = lambda i: .5 * (math.cos(PI / 6) / math.cos((TAU * i / n) % (PI / 3) - PI / 6)) + .5 * (1.0 if i % 3 == 0 else .93)
    edge = lambda i: .0135 + .0042 * math.sin(i * 2.1 + .6) + .0022 * math.sin(i * 5.3); gn = lambda a, z: noise.noise(V((math.cos(a) * 2.1, math.sin(a) * 2.1, z * 210)))
    rings, tn = [[V((0, 0, .0022))]], [raw]
    for k, z in enumerate((.0008, .0030, .0058, .0086, .0112)):          # bare wood, all toothmarks
        rings.append([pol(R * ((.62, .80, .74, .88, .84)[k] + .20 * gn(TAU * i / n, z)), TAU * i / n - PI / 2, z + .0012 * math.sin(i * 1.9 + k)) for i in range(n)]); tn.append([mixt(wood, raw, ns(.02, -.18, gn(TAU * i / n, z))) for i in range(n)])
    lip = [pol(R * hexr(i) * .90, TAU * i / n - PI / 2, edge(i)) for i in range(n)]; rings.append(lip); tn.append(raw); rows(b, rings, tn)
    rows(b, [lip, [pol(R * hexr(i) * 1.02, TAU * i / n - PI / 2, edge(i) + .0014) for i in range(n)], [pol(R * hexr(i) * (.90 if i in (1, 2, 7, 8, 13) else 1), TAU * i / n - PI / 2, .0215) for i in range(n)], [pol(R * hexr(i), TAU * i / n - PI / 2, .0250) for i in range(n)], [pol(R * hexr(i), TAU * i / n - PI / 2, .0400) for i in range(n)]], [[mixt(blue, dk, .5 if i % 3 == 0 else 0) if k or i % 2 else wood for i in range(n)] for k in range(5)], .35)
    scal = lambda i: .0420 + (.0034 if i % 3 == 0 else -.0012); up = [pol(R * hexr(i), TAU * i / n - PI / 2, .0400) for i in range(n)]; e = [pol(R * hexr(i) * (.93 if i % 3 == 0 else 1), TAU * i / n - PI / 2, scal(i)) for i in range(n)]; rows(b, [up, e], [[mixt(blue, dk, .55 if i % 3 == 0 else 0) for i in range(n)]] * 2, .35)
    cone = lambda f, z: [pol(R * f, TAU * i / n - PI / 2, z) for i in range(n)]; rows(b, [e, cone(.38, .0585)], [wood, tuple(c * 1.08 for c in wood)]); rows(b, [cone(.40, .0580), cone(.13, .0660), [V((0, 0, .0668))]], [lead, dk, lead], .4)
    return held('handPencil', [b], 305, kx=.03)


def handSpool():
    """the needle has been looking for that for a week"""
    r = random.Random(306); b = Bag('sp'); n = 16; wd = C('#D9A465'); zb, zt = .0095, .0405
    turn(b, [(0, .0004), (.0180, 0), (.0202, .0016), (.0202, .0056), (.0170, .0086), (.0090, .0100)], wd, n=n, r=r, jit=.012, tints=[(.6, .6, .6), (.75, .75, .75), (.95, .95, .95), (1.08, 1.08, 1.08), (1, 1, 1), (.6, .5, .5)])
    turn(b, [(.0090, .0400), (.0170, .0414), (.0202, .0444), (.0202, .0484), (.0180, .0500), (.0062, .0500), (.0054, .0482)], wd, n=n, r=r, jit=.012, tints=[(.5, .42, .42), (.7, .66, .64), (1, 1, 1), (1.08, 1.08, 1.08), (1.14, 1.14, 1.12), (.9, .86, .82), (.4, .3, .26)]); turn(b, [(.0056, .0484), (0, .0484)], C('#5A3420'), n=8)
    prof, tt = [], []; m = 7
    for i in range(m): t0, tm = i / m, (i + .5) / m; g = lambda t: .0132 + .0036 * math.sin(PI * t); prof += [(g(t0) * .93, zb + (zt - zb) * t0), (g(tm) * 1.03, zb + (zt - zb) * tm)]; tt += [(.62, .55, .58), (1.12, 1.10, 1.10)]
    th = C('#C01A34', .1); turn(b, prof + [(.0125, zt)], th, n=n, tints=tt + [(.6, .5, .5)], r=r, jit=.01)
    stick(b, [(.0060, -.0150, .0290), (.0150, -.0140, .0305), (.0255, -.0110, .0250), (.0312, -.0080, .0145), (.0305, -.0075, .0050), (.0240, -.0085, .0040), (.0225, -.0090, .0110), (.0275, -.0092, .0128)], [.0018, .0019, .0019, .0019, .0018, .0017, .0016, .0012], th, n=5, per=3)
    st = C('#DCE4EA', .85); a, e = V((.0060, -.0100, .0170)), V((-.0265, -.0215, .0530)); d = (e - a).normalized(); s = d.cross(V((0, -1, 0))).normalized(); stick(b, [a, a.lerp(e, .6), e], [.0010, .0016, .0019], st, n=6, cap=None); stick(b, [e + d * .0045 + d * math.cos(q) * .0052 + s * math.sin(q) * .0029 for q in [PI + TAU * i / 10 for i in range(11)]], .0014, st, n=5, loop=True)
    return held('handSpool', [b], 306)


def handRule():
    """measures twice"""
    r = random.Random(307); b = Bag('ru'); L = .0325; y0 = V((-.0090, 0, .0060)); angs = (35, 157, 29, 153); J = [y0]
    for a in angs: a = math.radians(a); J.append(J[-1] + V((math.cos(a), 0, math.sin(a))) * L)
    w, t = .0118, .0050; blk = C('#1F1B1A'); br = C(BRASS, .7)
    for i, (p, q) in enumerate(zip(J, J[1:])):
        d = (q - p).normalized(); d = d if d.x > 0 else -d; Y = V((-d.z, 0, d.x)); O = (p + q) / 2 + V((0, -.0052 * (i % 2 == 0), 0)); l = L + .0118; k = .0036; O = O + V((0, .0050, 0)); pts = [(l / 2, w / 2 - k), (l / 2 - k, w / 2), (-l / 2 + k, w / 2), (-l / 2, w / 2 - k), (-l / 2, -w / 2 + k), (-l / 2 + k, -w / 2), (l / 2 - k, -w / 2), (l / 2, -w / 2 + k)]
        slab(b, O, pts, t, C('#F5C21E' if i % 2 == 0 else '#EDB414', .15), X=d, Y=Y, back=True, r=r, jit=.0004, tint=jt(r, .03)); f = O + V((0, -t, 0))
        for j in range(7): x = -.0135 + .0045 * j; h = .0066 if j % 3 == 0 else .0038; patch(b, f, [(x + .0008, w / 2 - .0006), (x - .0008, w / 2 - .0006), (x - .0008, w / 2 - h), (x + .0008, w / 2 - h)], blk, X=d, Y=Y, up=.0005)
        if i in (0, 3): e = -1 if i == 0 else (1 if (J[4] - J[3]).x > 0 else -1); slab(b, O + V((0, .0006, 0)) + d * e * (l / 2 - .0022), rect(.0060, w * 1.06, .0016, full=True), t + .0012, br, X=d, Y=Y, back=True)
    for p in J[1:4]: turn(b, [(.0038, 0), (.0040, .0016), (.0026, .0026), (0, .0022)], br, p + V((0, -.0050, 0)), n=9, ax=(0, -1, 0), tints=[(.7, .7, .7), (1, 1, 1), (1.2, 1.2, 1.2), (.85, .85, .85)])
    b.place((0, 0), Matrix.Translation((0, 0, .0012)) @ Matrix.Scale(.90, 4)); return held('handRule', [b], 307)


def handBlock():
    """smooth enough. He says that about everything"""
    r = random.Random(308); b = Bag('bl'); w, d, h = .0600, .0330, .0250; Xq, Yq = (1, 0, 0), (0, 1, 0)
    slab(b, (0, 0, .0006), rect(w, d, .0045, full=True), h, C('#DDB074'), X=Xq, Y=Yq, bev=.0034, back=True, r=r, jit=.0008)
    slab(b, (0, 0, 0), rect(w * 1.01, d + .0036, .0030, full=True), .0128, C('#A4432A'), X=Xq, Y=Yq, bev=.0016, back=True, r=r, jit=.0009, tint=(1, 1, 1))
    for i in range(30): x, z = r.uniform(-w * .45, w * .45), r.uniform(.0020, .0104); q = r.uniform(.0007, .0012); c = ('#D9805A', '#6E2A1C', '#E8A078')[i % 3]; blob(b, (x, -(d + .0036) / 2 * 1.0, z), (q, .0006, q), C(c), sub=0)       # grit
    for x0, z in ((-.022, .0190), (.006, .0172), (.008, .0212)): stick(b, [(x0, -d / 2 - .0002, z), (x0 + .009, -d / 2 - .0002, z + .0010), (x0 + .017, -d / 2 - .0002, z)], [.0005, .0009, .0004], C('#B98548'), n=3, cap=None)
    # one long shaving, still thinking about being a plank
    T_, cx, cz = TAU * 1.72, -.0060, h + .0144; R = lambda a: .0040 + .0104 * a / T_; La, tail = 30, .0190
    def F(u, v):
        if v < .86: a = T_ * v / .86; q = R(a); ph = -PI / 2 - (T_ - a); x, z = cx + math.cos(ph) * q, cz + math.sin(ph) * q
        else: k = (v - .86) / .14; x, z = cx + tail * k, cz - R(T_) + .0070 * k * k
        return V((x, (u - .5) * .0210 - .0050 * (1 - v), z + .0006 * math.sin(v * 40)))
    cloth(b, F, 2, La, lambda i, j: '#FBE2AE', th=.0011, back=lambda i, j: '#D9A25E')
    for x, y, z in ((.0225, -.0060, h + .0010), (.0190, .0050, h + .0010), (-.0250, -.0080, h + .0008)): pinch(b, (x, y, z), (.0024, .0016, .0013), r, shaded('#F6D79E'), sub=0)
    return held('handBlock', [b], 308)


def handHammer():
    """for small opinions"""
    r = random.Random(309); b = Bag('ha'); zc = .0560
    stick(b, [(0, 0, .0010), (0, 0, .0080), (0, 0, .0200), (0, 0, .0340), (0, 0, .0470), (0, 0, .0660)], [.0062, .0072, .0070, .0054, .0050, .0056], C('#C98F54'), n=9, per=2, flat=.86, rnd=r, jit=.02, tip='#EBC890'); stick(b, [(0, 0, .0020), (0, 0, .0080), (0, 0, .0190)], [.0069, .0079, .0077], C('#C2492F', .15), n=9, per=2, flat=.88, cap=None)
    st = C('#8494A6', .6); turn(b, [(0, -.0232), (.0112, -.0232), (.0124, -.0216), (.0124, -.0136), (.0086, -.0112), (.0082, -.0076), (.0100, -.0056), (.0100, .0056), (.0068, .0078), (.0064, .0098), (.0086, .0120), (.0106, .0160), (.0102, .0208), (.0068, .0246), (0, .0262)], st, (0, 0, zc), n=14, ax=(1, 0, 0), r=r, jit=.012, tints=[(1.15, 1.15, 1.15), (1.2, 1.2, 1.2), (1.1, 1.1, 1.1), (.95, .95, .95), (.8, .8, .8), (.78, .78, .78), (.95, .95, .95), (.95, .95, .95), (.76, .76, .76), (.76, .76, .76), (.95, .95, .95), (1.05, 1.05, 1.05), (1.1, 1.1, 1.1), (1.15, 1.15, 1.15), (1.2, 1.2, 1.2)])
    b.place((0, 0), Matrix.Translation((0, 0, .0030)) @ Matrix.Scale(.96, 4)); return held('handHammer', [b], 309)


def handReel():
    """the other end is up there somewhere"""
    r = random.Random(310); b = Bag('re'); n = 18; zc = .0215; c = (0, 0, zc); ax = (1, 0, 0); hw = .0118
    for s in (-1, 1):
        turn(b, [(.0048, .0160), (.0050, .0220), (.0066, .0275), (.0068, .0325), (.0052, .0350), (0, .0350)], C('#EDB636', .15), c, n=9, ax=(s, 0, 0), r=r, jit=.02, tints=[(.6, .6, .6), (.85, .85, .85), (.95, .95, .95), (1, 1, 1), (1.1, 1.1, 1.1), (1.05, 1.05, 1.05)])
        turn(b, [(.0120, hw - .0004), (.0198, hw - .0004), (.0215, hw + .0010), (.0215, hw + .0038), (.0198, hw + .0052), (.0120, hw + .0052), (.0040, hw + .0052)], C('#2F8F88', .15), c, n=n, ax=(s, 0, 0), r=r, jit=.008, tints=[(.5, .5, .5), (.85, .85, .85), (1.1, 1.1, 1.1), (1.15, 1.15, 1.15), (1.05, 1.05, 1.05), (.92, .92, .92), (.8, .8, .8)])
    prof, tt = [], []; m = 6
    for i in range(m): g = lambda t: .0140 + .0034 * math.sin(PI * t); t0, tm = i / m, (i + .5) / m; prof += [(g(t0) * .93, -hw + 2 * hw * t0), (g(tm) * 1.03, -hw + 2 * hw * tm)]; tt += [(.66, .62, .56), (1.02, 1.01, 1.0)]
    wh = C('#FFFBF0'); turn(b, prof + [(.0130, hw)], wh, c, n=n, ax=ax, r=r, jit=.01, tints=tt + [(.66, .62, .56)])
    E = V((.0150, -.0060, .0650)); stick(b, [(-.0020, -.0168, zc + .0020), (-.0005, -.0160, zc + .0110), (.0030, -.0125, zc + .0215), (.0095, -.0090, zc + .0310), E], [.0017, .0018, .0018, .0018, .0016], wh, n=5, per=3)
    k = V((.0068, -.0104, .0480)); rd = C('#D2402C')
    for d, L in (((-1, -.1, .30), .0125), ((1, -.1, -.10), .0120)): leaf(b, k, d, L, .0098, rd, up=(0, -1, .2), droop=.05, fat=True)
    blob(b, k + V((0, -.0010, 0)), (.0026, .0022, .0026), rd, sub=1)
    return held('handReel', [b], 310)


# ================================================================ things to eat, keep, read and drink
def handBun():
    """it was like that when he found it"""
    r = random.Random(311); b = Bag('bu'); q = 20; cr, tl = C('#FFF3DC', .5), C('#2F8F88', .5)
    turn(b, [(0, .0014), (.0140, .0002), (.0156, .0014), (.0200, .0030), (.0290, .0054)], cr, n=q, tints=[(.7, .7, .7), (.78, .78, .78), (.86, .86, .86), (.92, .92, .92), (.96, .96, .96)]); turn(b, [(.0290, .0054), (.0330, .0074), (.0338, .0090), (.0326, .0098), (.0288, .0084)], tl, n=q, tints=[(.85, .85, .85), (.95, .95, .95), (1.1, 1.1, 1.1), (1.15, 1.15, 1.15), (.95, .95, .95)]); turn(b, [(.0288, .0084), (.0200, .0052), (0, .0046)], cr, n=q, tints=[(1, 1, 1), (.94, .93, .92), (.8, .78, .75)])
    n, R, H, z0, a0 = 40, .0232, .0205, .0048, -1.02; bites = [(a0 - .40, .0192, .0092), (a0 + .44, .0196, .0092)]
    def reach(a):
        best = R
        for A, D, s in bites: k = D * math.cos(a - A); g = s * s - (D * math.sin(a - A)) ** 2; best = min(best, k - math.sqrt(g)) if g > 0 and k > 0 else best
        return best
    ang = [TAU * i / n for i in range(n)]; rr = [reach(a) for a in ang]; bit = [x < R * .985 for x in rr]; cb, cw, cd = tone('#B8662A'), tone('#FFE9BE'), tone('#8E4A1C')
    side = lambda f, z: [pol((rr[i] if bit[i] else R * f), ang[i], z0 + z) for i in range(n)]; tt = lambda t, w: [tuple(c * w for c in cw) if bit[i] else t for i in range(n)]
    rows(b, [side(.90, 0), side(1.0, .0050), side(1.0, .0115), side(.955, .0160)], [tt(cd, .80), tt(cb, .95), tt(mixt(cb, tone('#E09A44'), .6), 1.0), tt(tone('#E8A44C'), 1.05)], .35)
    ph = lambda f, a: math.cos(TAU * (f * 2.0) - a + 2.0)
    def F2(x, y): d = math.hypot(x, y); f = min(1, d / R); return V((x, y, z0 + H * (1 - .22 * f ** 3.2) + .0013 * ph(f, math.atan2(y, x)) * ns(.05, .25, f)))
    lv = (1.0, .87, .75, .63, .51, .39, .27, .14); rw, tn = [], []
    for k, f in enumerate(lv):
        P = []; t_ = []
        for i in range(n): d = min(R * .955 * f, rr[i] * (1 if k == 0 else 1 - .02 * k)); p = F2(math.cos(ang[i]) * d, math.sin(ang[i]) * d); p.z = z0 + .0160 if k == 0 and not bit[i] else p.z; P.append(p); t_.append(mixt(tone('#8A4318'), tone('#F0AE52'), ns(-.9, .4, ph(d / R, ang[i]))))
        rw.append(P); tn.append(t_)
    rows(b, [side(.955, .0160)] + rw[1:] + [[F2(0, 0)]], [[tone('#E8A44C') if not bit[i] else tn[0][i] for i in range(n)]] + tn[1:] + [tone('#E8A44C')], .6)
    for i in range(n):          # the bitten edge goes up to the glaze
        j = (i + 1) % n
        if bit[i] and bit[j]: p, s = [pol(rr[x], ang[x], z0 + .0160) for x in (i, j)], [F2(math.cos(ang[x]) * rr[x], math.sin(ang[x]) * rr[x]) for x in (i, j)]; b.add(p + s, [(0, 1, 3, 2)], P_(), [cw, cw, tone('#D9943E'), tone('#D9943E')], pol(1, a0))
    G = lambda u, v: F2((u - .5) * 2 * R, (v - .5) * 2 * R); m = 26; coil(b, G, [(lambda f, a: (.5 + .5 * f * math.cos(a), .5 + .5 * f * math.sin(a)))(.06 + .66 * i / m, TAU * 2.0 * (.06 + .66 * i / m) + 2.0) for i in range(m + 1)], [.0021 * (.5 if i in (0, m) else r.uniform(.8, 1.15)) for i in range(m + 1)], C('#FFFBF0', .5), .0002)
    for x, y in ((.0215, -.0195), (.0265, -.0120), (.0165, -.0235)): pinch(b, (x, y, .0078), (.0017, .0015, .0013), r, shaded('#E8B060'), sub=0)
    b.place((0, 0), Matrix.Translation((0, 0, .0080)) @ Matrix.Rotation(.27, 4, 'X')); return held('handBun', [b], 311)


def handStone():
    """it was the only one like it. There are nine more at home"""
    r = random.Random(312); b = Bag('st'); s = .0290
    def nap(k, turn_, lift):
        def F(u, v): x, y = (2 * u - 1) * s * k, (2 * v - 1) * s * k; d = math.hypot(x, y); a = math.atan2(y, x) + PI / 4 + turn_; q = min(d, .0210) + .52 * max(0, d - .0210); z = .0085 + .0125 * ns(.004, .0205, d) - .80 * max(0, d - .0220) + (.0016 * math.sin(a * 6 + 1) + .0010 * math.sin(a * 9)) * ns(.014, .030, d); return V((math.cos(a) * q, math.sin(a) * q, z + lift))
        return F
    m = 10; hem = lambda i, j: '#D2502E' if i in (0, m - 1) or j in (0, m - 1) else '#F0BE48'; cloth(b, nap(1.0, .30, -.0022), m, m, lambda i, j: '#D9A02E', th=.0013); cloth(b, nap(.98, 0, .0014), m, m, hem, th=.0013)
    N = V((.80, -.18, .42)).normalized(); A = .0240; g, w = tone('#8C939C'), tone('#FFFFFF', 1.04); prof, tt = [(0, -A)], [tuple(c * .92 for c in g)]; e = lambda x: .0170 * math.sqrt(max(0, 1 - (x / A) ** 2)) ** .92; c0, hw = .0030, .0031
    for x in (-.0228, -.0190, -.0135, -.0065, c0 - hw): prof.append((e(x), x)); tt.append(g)
    for x, k in ((c0 - hw, 1.0), (c0 - hw * .6, 1.035), (c0 + hw * .6, 1.035), (c0 + hw, 1.0)): prof.append((e(x) * k, x)); tt.append(w)
    for x in (c0 + hw, .0110, .0165, .0205, .0230): prof.append((e(x), x)); tt.append(g)
    prof.append((0, A)); tt.append(tuple(c * 1.05 for c in g)); at = b.mark(); turn(b, prof, P_(.35), (0, 0, 0), n=20, ax=N, tints=tt); b.place(at, Matrix.Translation((0, -.0005, .0268)) @ Matrix.Diagonal((1.0, .92, .96, 1)))
    return held('handStone', [b], 312)


def handBook():
    """falls open at the good part by itself"""
    r = random.Random(313); b = Bag('bk'); W_, H = .0335, .0460; yb = lambda x: .0060 - .20 * x; KT = ((0, .0012), (.0030, .0062), (.0070, .0094), (.0130, .0098), (.0200, .0084), (.0270, .0064), (W_, .0046)); cv = '#2F8F88'; at = b.mark(); pg = [tone('#FFF4D8'), tone('#D9BE8C')]
    for s in (-1, 1):
        X = V((s, -.20, 0)).normalized() * s; slab(b, (s * .0002, yb(0) + .0042, H / 2 + .0006), [(s * x, y) for x, y in ((.0372, .0225), (.0350, .0252), (0, .0252), (0, -.0252), (.0350, -.0252), (.0372, -.0225))][::s], .0040, C(cv, .1), X=X, Y=(0, 0, 1), back=True, r=r, jit=.0006, tint=jt(r, .03))
        z = lambda e, x: .0012 + (.0004 * math.sin(x * 900)) if e == 0 else H - .0012 + (.0006 * math.sin(x * 700 + s)); f = [V((s * x, yb(x) - t, z(0, x))) for x, t in KT] + [V((s * x, yb(x) - t - .0006, H * .5)) for x, t in KT] + [V((s * x, yb(x) - t, z(1, x))) for x, t in KT]; m = len(KT)
        b.add(f, [(j * m + i, j * m + i + 1, j * m + m + i + 1, j * m + m + i) for j in (0, 1) for i in range(m - 1)], P_(), [tuple(c * (.62 if i == 0 else .92 if i == 1 else 1) for c in pg[0]) for _ in range(3) for i in range(m)], V((0, -1, 0)))
        for e, out in ((0, V((0, 0, -1))), (1, UP)):           # the edges of the leaves, in stripes
            for k in range(4): b.add([V((s * x, yb(x) - t * q, z(e, x) - out.z * .0006 * (k % 2))) for q in (k / 4, (k + 1) / 4) for x, t in KT], [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], P_(), pg[k % 2], out)
        for k in range(4): b.add([V((s * (W_ - .0005 * (k % 2)), yb(W_) - KT[-1][1] * q, zz)) for q in (k / 4, (k + 1) / 4) for zz in (z(0, W_), z(1, W_))], [(0, 1, 3, 2)], P_(), pg[k % 2], V((s, 0, 0)))
    def page(s, lift=.0002):
        def F(u, v):
            x = (u if s > 0 else 1 - u) * W_; i = max(j for j in range(len(KT) - 1) if KT[j][0] <= x + 1e-9); k = (x - KT[i][0]) / (KT[i + 1][0] - KT[i][0]); return V((s * x, yb(x) - KT[i][1] * (1 - k) - KT[i + 1][1] * k - .0006 - lift, .0012 + v * (H - .0024)))
        return F
    R_, L_ = page(1), page(-1); wh = (W_, H - .0024)
    for v, u1 in ((.86, .88), (.72, .90), (.58, .84), (.44, .89), (.30, .60)): scrawl(b, R_, r, v, .24, u1, .00115, C('#6A5A50'), .0002, m=7)
    dab(b, L_, (.42, .60), [(math.cos(TAU * i / 12) * .0085, math.sin(TAU * i / 12) * .0056) for i in range(12)], C('#D2402C'), wh, .0004, .0012); dab(b, L_, (.72, .60), [(-.0035, 0), (.0036, -.0060), (.0022, 0), (.0036, .0060)], C('#D2402C'), wh, .0004, .0010); blob(b, L_(.27, .64) + V((0, -.0014, 0)), .0011, C(BLACK), sub=0)          # a picture of a fish
    for v, u0 in ((.30, .14), (.17, .22)): scrawl(b, L_, r, v, u0, .76, .00115, C('#6A5A50'), .0002, m=6)
    # a corner turned down
    q = [L_(0, 1), L_(.26, 1), L_(0, .80)]; n_ = V((0, -.0014, 0)); b.add([q[1] + n_, q[2] + n_, L_(.22, .84) + n_ * 1.6], [(0, 1, 2)], P_(), pg[1], V((0, -1, 0)))
    rd = '#D2402C'; path = [V((0, .0040, H + .0015)), V((.0004, -.0020, H + .0022)), V((.0008, -.0052, H - .0040)), V((.0002, -.0068, H * .62)), V((.0014, -.0080, H * .30)), V((.0050, -.0110, .0010)), V((.0075, -.0112, -.0080)), V((.0064, -.0104, -.0150))]; Q = smooth(path, 2)[0]; k_ = len(Q) - 1
    def rib(u, v): i = min(k_ - 1, int(v * k_)); p = Q[i].lerp(Q[i + 1], v * k_ - i); return p + V(((.5 - u) * .0060, 0, .0030 * (abs(2 * u - 1) - 1) * -1 * ns(.92, 1, v)))
    cloth(b, rib, 2, k_, lambda i, j: rd, th=.0010, gloss=.2); b.place(at, Matrix.Translation((0, .0060, .0010)) @ Matrix.Rotation(-.20, 4, 'X')); return held('handBook', [b], 313)


def handCup():
    """careful, it's hot. It has been hot since four"""
    r = random.Random(314); b = Bag('cu'); n = 20; H = .0400; R = lambda t: .0178 + .0020 * math.sin(PI * (t * .85 + .10)); c = ('#D2502E', '#FFF3DC'); m = 5
    turn(b, [(0, .0008), (.0150, 0), (R(0) * .97, .0016)], C(c[0], .55), n=n, tints=[(.7, .7, .7), (.8, .8, .8), (.9, .9, .9)])
    for i in range(m): z = lambda t: .0016 + (H - .0016) * t; t0, tm, t1 = i / m, (i + .5) / m, (i + 1) / m; turn(b, [(R(t0) * (.97 if i == 0 else 1), z(t0)), (R(tm) * 1.018, z(tm)), (R(t1), z(t1))], C(c[i % 2], .55), n=n, r=r, jit=.004, tints=[(.90, .90, .90), (1.04, 1.04, 1.04), (.95, .95, .95)])
    turn(b, [(R(1), H), (R(1) * .97, H + .0016), (R(1) * .86, H + .0012), (R(1) * .83, H - .0040)], C(c[0], .55), n=n, tints=[(1, 1, 1), (1.15, 1.15, 1.15), (1.05, 1.05, 1.05), (.6, .6, .6)]); turn(b, [(R(1) * .84, H - .0034), (0, H - .0030)], C('#5A2E18', .7), n=n)
    stick(b, [(.0165, 0, .0325), (.0250, 0, .0335), (.0305, 0, .0265), (.0295, 0, .0170), (.0235, 0, .0110), (.0160, 0, .0115)], [.0038, .0038, .0040, .0040, .0038, .0038], C(c[1], .55), n=8, per=3)
    stick(b, [(-.0010, -.0010, H - .0030), (.0050, -.0015, H + .0050), (-.0010, -.0020, H + .0125), (-.0065, -.0020, H + .0190), (-.0025, -.0020, H + .0255), (.0045, -.0020, H + .0235), (.0045, -.0020, H + .0175), (.0008, -.0020, H + .0175)], [.0022, .0036, .0042, .0040, .0036, .0030, .0023, .0014], C('#FFFFFA'), n=7, per=3)
    stick(b, [(-.0085, .0030, H - .0030), (-.0120, .0030, H + .0035), (-.0085, .0030, H + .0085), (-.0115, .0030, H + .0140)], [.0018, .0028, .0026, .0010], C('#FFFFFA'), n=6, per=3)
    return held('handCup', [b], 314)


BUILD = [handPage, handList, handCards, handLetter, handPencil, handSpool, handRule, handBlock, handHammer, handReel, handBun, handStone, handBook, handCup]

if __name__ == '__main__':
    T_ = {f.__name__: f for f in BUILD}; export('xhands' if ONLY else 'hands', [T_[n]() for n in ONLY or T_])
