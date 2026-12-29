"""Twelve birthday cakes, each made by Ines for one person, and the table they stand on.  Pack `cakes`.
tools/blender.sh art/cakes.py        -> public/models/cakes.glb        tools/blender.sh art/cakes.py cakeBram -> the scratch pack xcakes

Game units, facing -Y, base at z 0. Every candle is a part: .c1 .c2 ... with its foot at the pivot, CH tall, in the order they are nicest to light.
  cakeTable  a round table with a cloth, seven plates and a jug          cakeFlame  one flame, foot at 0 (glow)          cakeMatch  a long match, the head at the origin, the stick up toward you
"""
import odds
from odds import *
from deep import bx, done as finish, turn, plate, lay
from year import tongue, cloth

REG = {}
def prop(fn): REG[fn.__name__] = fn; return fn
CH = .36
SPONGE, SPONGED, CREAMI, BUTTER, PINKI, CHOC, CHOCD, BERRY = '#E6B878', '#B9813F', '#FBF1DC', '#F6D98A', '#F0A2AE', '#7A452A', '#4E2A1C', '#C2314A'
STRIPES = (('#E2503C', '#FFF3DC'), ('#3F9A90', '#FFF3DC'), ('#F0B43C', '#FFF7E2'), ('#D77BA2', '#FFF3DC'), ('#5B78C2', '#FFF3DC'))


def candle(n, i, at, k=None, h=CH, r=.036, lean=(0, 0)):
    """a birthday candle with a twist in it, and a wick"""
    a, c = STRIPES[i % 5 if k is None else k % 5]; b = Bag(f'{n}c{i}'); S, N = 6, 7; rings, cols = [], []
    for q in range(N): t = q / (N - 1); z = h * t; o = Vector((lean[0] * t * h, lean[1] * t * h, z)); rr = r * (1.06 if q == 0 else 1 if q < N - 1 else .82); rings.append([o + pol(rr, TAU * j / S) for j in range(S)]); cols.append([((a if (j + q) % 3 == 0 else c), .3) for j in range(S)])
    b.loft(rings, cols, None, Vector((lean[0] * h, lean[1] * h, h + .006)), cb=(c, .3)); b.tube([Vector((lean[0] * h, lean[1] * h, h - .01)), Vector((lean[0] * h + .006, lean[1] * h, h + .055))], .008, ('#3A2A22', 0), seg=4, per=1)
    lay(b, 0, at); return {f'c{i + 1}': (tuple(at), [finish(b, None)])}


def tier(b, r, z0, z1, side, ice, drip=.16, S=40, seed=0, p=None, c=(0, 0, 0), sq=(1, 1), dn=9, crumb=True):
    """sponge with icing poured over it: the icing has run, further in some places than others"""
    f = lambda q: (mix(side, dkn(side), .28 * max(0, nz(q, 9, seed)) + .16 * max(0, nz(q, 22, seed + 1))), .06); w = lambda a: 1 + .016 * math.sin(a * 3 + seed) + .012 * math.sin(a * 7 + seed * 2)
    turn(b, [(r * .97, z0), (r, z0 + .05), (r * 1.0, z1 - .06), (r * .93, z1)], f, S=S, mod=lambda a, i, q, z: (q * w(a), z), p=p, c=c, sq=sq, top=z1)
    if ice:
        def m(a, i, q, z):
            d = drip * (.42 + .58 * max(0, math.sin(a * dn * .5 + seed * 1.7)) ** 2 * (.55 + .45 * math.sin(a * 2.3 + seed))); return (q * w(a), z - d) if i == 0 else (q * w(a), z - d * .72) if i == 1 else (q * w(a), z + .012 * math.sin(a * 5 + seed) * (i > 3))
        turn(b, [(r * 1.004, z1 - .04), (r * 1.040, z1 - .03), (r * 1.034, z1 - .01), (r * .985, z1 + .035), (r * .72, z1 + .046), (r * .34, z1 + .042)], [(mix(ice, '#5A3A2A', .22), .35), (ice, .5), (ice, .5), (mix(ice, '#FFFFFF', .18), .5), (ice, .45), (ice, .45)], S=S, mod=m, p=p, c=c, sq=sq, top=z1 + .04)
def dkn(c, k=.45): return mix(c, '#3A2118', k)


def piped(b, r, z, col, n=26, s=.055, c=(0, 0), sq=(1, 1), p=None, h=1.0, two=None):
    """a rope of blobs out of a paper bag, every one a slightly different size"""
    for i in range(n):
        a = TAU * i / n; x, y = math.cos(a), math.sin(a)
        if p: k = (abs(x) ** p + abs(y) ** p) ** (-1 / p); x *= k; y *= k
        bead(b, (c[0] + x * r * sq[0], c[1] + y * r * sq[1], z), (x * .25, y * .25, 1), s * b.R.uniform(.88, 1.14), (two if two and i % 2 else col, .4), top=('#FFFFFF' if col == CREAMI else mix(col, '#FFFFFF', .25), .4), h=h, seg=6)


def board(b, r, col='#F4E7CE', rim='#D9A441', sq=(1, 1), p=None): turn(b, [(r * .80, 0), (r * .98, .035), (r, .06), (r * .955, .072), (r * .92, .056)], [(mix(col, '#3A2A22', .35), .3), (rim, .5), (rim, .5), (rim, .5), (col, .4)], S=36, sq=sq, p=p, top=.058)


def cherry(b, p, r=.085, c='#C22A3A'): bead(b, p, (.1, -.1, 1), r, (c, .8), top=('#E85A58', .8), h=1.15, seg=9); b.tube([Vector(p) + Vector((0, 0, r * .9)), Vector(p) + Vector((r * .5, 0, r * 2.1)), Vector(p) + Vector((r * 1.4, .02, r * 2.7))], .010, ('#6A7A34', .1), seg=4, per=2)


@prop
def cakePell(n):
    """a parcel. The string is icing and the stamps are not"""
    b = Bag(n); KR, KD = '#C98F55', '#A06C3A'; board(b, 1.06, p=3.4, sq=(1.08, .86)); P = {}
    bx(b, (0, 0, .36), (1.74, 1.28, .62), lambda q: (mix(KR, KD, .35 * max(0, nz(q, 3)) + .3 * (1 - sm(.05, .4, q.z))), .16), bev=.10, nx=6, ny=5, jit=.012)
    st = ('#FFF3DC', .4)
    def rope(P_): 
        P_ = [Vector(q) for q in P_]; b.tube(P_, .040, st, seg=6, per=5); L = 0
        for u, v in zip(P_, P_[1:]):
            m = max(2, int((v - u).length / .085))
            for i in range(m): q = u.lerp(v, (i + .5) / m); d = (v - u).normalized(); bead(b, q + Vector((0, 0, .012)) if abs(d.z) < .5 else q, Vector((0, 0, 1)) if abs(d.z) < .5 else Vector((0, -1 if q.y < 0 else 1, 0)) if abs(q.y) > .6 else Vector((1 if q.x > 0 else -1, 0, 0)), .046, st, h=.55, seg=6)
    rope([(-.22, -.665, .08), (-.22, -.660, .60), (-.22, -.60, .695), (-.22, .60, .695), (-.22, .66, .60)]); rope([(-.885, .06, .08), (-.88, .06, .60), (-.82, .06, .695), (.82, .06, .695), (.88, .06, .60), (.885, .06, .08)])
    for s in (-1, 1): b.tube([(-.22, .06, .72), (-.22 + s * .22, -.05, .90), (-.22 + s * .36, .06, .80), (-.22 + s * .20, .12, .735), (-.22, .06, .73)], [.036, .042, .046, .040, .034], st, seg=6, per=4); b.tube([(-.22, .06, .73), (-.22 + s * .15, -.20, .75), (-.22 + s * .26, -.36, .715)], [.036, .036, .030], st, seg=6, per=3)
    bead(b, (-.22, .06, .72), Z, .085, st, h=.8, seg=9); bead(b, (-.62, -.38, .665), Z, .105, ('#C2314A', .6), top=('#DB5A62', .6), h=.36, seg=11)
    for x, y, c, r, d in ((.62, -.40, '#3F8E9A', .06, '#FFF3DC'), (.36, -.44, '#D9643A', -.10, '#FFE9A8')):
        o = [(x + (u * math.cos(r) - v * math.sin(r)), y + (u * math.sin(r) + v * math.cos(r))) for u, v in ((-.105, -.13), (.105, -.13), (.105, .13), (-.105, .13))]; plate(b, lambda u, v, w: Vector((u, v, .672 + w)), o, .018, '#FFF3DC', bev=.006); i = [(x + (u * math.cos(r) - v * math.sin(r)) * .78, y + (u * math.sin(r) + v * math.cos(r)) * .80) for u, v in ((-.105, -.13), (.105, -.13), (.105, .13), (-.105, .13))]; plate(b, lambda u, v, w: Vector((u, v, .688 + w)), i, .008, c, bev=.004); bead(b, (x, y, .695), Z, .045, (d, .3), h=.3, seg=8)
    pts = [(.05, -.50), (-.45, -.18), (.12, -.16), (.62, -.10), (-.66, .30), (-.42, .44), (.12, .36), (.44, .22), (.70, .44)]
    for i, (x, y) in enumerate(pts): P |= candle(n, i, (x, y, .665), lean=(.05 * math.sin(i * 2.3), .05 * math.cos(i * 3.1)))
    return A(n, {'body': (None, [finish(b, None)])} | sc(P), ao=.05)


def sc(P): return {k: (tuple(Vector(p) * U), o) for k, (p, o) in P.items()}


@prop
def cakeWick(n):
    """the lighthouse, to scale. He has checked"""
    b = Bag(n); P = {}; board(b, 1.08, '#CFE3DE', '#3F8E88'); g = Bag(n + 'g', glow('#FFD27A', 1.0))
    tier(b, .86, .05, .36, CHOC, '#8FC7C4', drip=.13, seed=2)
    for i in range(15): a = TAU * i / 15 + .2; bead(b, pol(.80 + .06 * math.sin(i * 2.1), a, .34), pol(1, a, .8), b.R.uniform(.07, .12), (('#8A8F94', '#6E757C', '#A3A6A4')[i % 3], .25), h=.85, seg=7)
    R0, R1, Z0, H = .40, .27, .38, .92
    for i in range(5):
        a, c = i / 5, (i + 1) / 5; r = lambda t: R0 + (R1 - R0) * t; col = ('#F9EEDA', '#D5463C')[i % 2]; turn(b, [(r(a) * .985, Z0 + H * a), (r(a) * 1.02, Z0 + H * a + .03), (r(c) * 1.03, Z0 + H * c - .03), (r(c) * .98, Z0 + H * c)], lambda q, col=col: (mix(col, '#FFFFFF' if col[1] == 'F' else '#8E2A28', .12 + .2 * nz(q, 6)), .4), S=24, mod=lambda an, k, q, z: (q * (1 + .014 * math.sin(an * 5 + z * 9)), z))
    turn(b, [(.30, 1.29), (.38, 1.31), (.38, 1.36), (.30, 1.37)], [('#4A5560', .3), ('#5E6B77', .4), ('#5E6B77', .4), ('#4A5560', .3)], S=20, top=1.37); piped(b, .36, 1.37, '#FBF1DC', n=16, s=.030)
    turn(g, [(.17, 1.37), (.19, 1.42), (.19, 1.58), (.16, 1.62)], [('#FFC766', 0), ('#FFF1C0', 0), ('#FFF1C0', 0), ('#FFC766', 0)], S=12)
    turn(b, [(.25, 1.61), (.24, 1.65), (.12, 1.78), (.04, 1.83)], [('#B8362E', .4), ('#D5463C', .4), ('#D5463C', .4), ('#E8685A', .4)], S=16, top=1.86); bead(b, (0, 0, 1.85), Z, .05, ('#F0B43C', .7), h=1.1, seg=8)
    for x, z in ((0, .74), (.02, 1.08)): bead(b, (x, -R0 + .075 + (z - .5) * .11, z), (0, -1, .05), .070, ('#4E3A34', .5), top=('#FFE6A2', .5), h=.35, seg=9)
    plate(b, lambda u, v, w: Vector((u, -.385 - w, v)), [(-.10, .39), (.10, .39), (.10, .58), (.05, .64), (-.05, .64), (-.10, .58)], .03, '#2F74B8', bev=.012)
    for i in range(10): a = -1.571 + TAU * ((i + .5) / 10) ; P |= candle(n, i, pol(.64, a, .39), lean=pol(.10, a)[:2])
    return A(n, {'body': (None, [finish(b, None), g.obj()])} | sc(P), ao=.05)


@prop
def cakeInes(n):
    """she has made it herself, so it is four cakes"""
    b = Bag(n); P = {}; board(b, 1.06, '#FFF3DC', '#D9643A'); z = .055; o = Vector((0, 0, 0)); k = 0
    for i, (r, h, side, ice) in enumerate(((.88, .34, SPONGE, PINKI), (.68, .30, CHOC, CREAMI), (.49, .28, '#E8A24A', '#B9D78A'), (.31, .24, SPONGE, '#F6C453'))):
        o = o + Vector((.045 * (-1) ** i, .02 * (-1) ** (i // 2), 0)); tier(b, r, z, z + h, side, ice, drip=.15, seed=i * 3 + 1, c=(o.x, o.y, 0), S=40 - i * 6, dn=9 - i); z1 = z + h + .03
        nx_ = (.68, .49, .31, 0)[i]
        if i < 3:
            m = (5, 4, 3)[i]
            for j in range(m): a = -1.571 + (j - (m - 1) / 2) * (.62, .72, .80)[i]; q = o + pol((r + nx_) / 2 + .02, a, z1 + .005); P |= candle(n, k, q, lean=pol(.10, a)[:2]); k += 1
            for j in range(9 - i * 2): a = 1.0 + j * (4.4 / (9 - i * 2)) * .55; q = o + pol((r + nx_) / 2 + .02, a, z1 + .01); (cherry(b, q, .07) if j % 2 else bead(b, q, Z, .075, ('#6C4FA0', .7), top=('#9C82CC', .7), h=1.0, seg=8))
        z = z + h + .02
    cherry(b, o + Vector((0, 0, z + .02)), .12); return A(n, {'body': (None, [finish(b, None)])} | sc(P), ao=.05)


@prop
def cakeSepple(n):
    """a button, for something very large"""
    b = Bag(n); P = {}; board(b, 1.08, '#F2E3C8', '#8E6FB4'); c = '#C75A86'; cd = '#9C3A66'
    turn(b, [(.92, .05), (.96, .12), (.96, .34), (.90, .44), (.80, .45), (.74, .395)], lambda q: (mix(c, cd, .25 * max(0, nz(q, 4)) + .35 * (1 - sm(.05, .3, q.z))), .55), S=44, top=.385)
    for sx in (-1, 1):
        for sy in (-1, 1): bead(b, (sx * .20, sy * .20, .388), Z, .115, ('#5A1F3E', .3), h=.10, seg=12, sink=.05)
    th = ('#FFF3DC', .4)
    for s in (-1, 1): b.tube([(-.20 * s, -.20, .40), (-.10 * s, -.10, .455), (.10 * s, .10, .455 + (.05 if s > 0 else 0)), (.20 * s, .20, .40)], .055, th, seg=7, per=3)
    b.tube([(.20, -.20, .40), (.42, -.42, .47), (.62, -.68, .44), (.78, -.86, .22), (.95, -.98, .085), (1.20, -.86, .03)], [.04, .04, .04, .04, .04, .03], th, seg=6, per=4)
    for i in range(30): a = TAU * i / 30; q = pol(.975, a, .17); bx(b, q + pol(.004, a), (.012, .20, .13), ('#F6D060', .3), rot=(0, 0, a), bev=.005); bx(b, pol(.985, a + .02, .20 if i % 5 else .185), (.012, .014, .05 if i % 5 else .085), ('#3A3230', .2), rot=(0, 0, a), bev=.002)
    for i in range(10): a = -1.571 + TAU * (i + .5) / 10; P |= candle(n, i, pol(.68 if i % 2 else .56, a, .39), k=(3, 4, 1)[i % 3], lean=pol(.07, a)[:2])
    return A(n, {'body': (None, [finish(b, None)])} | sc(P), ao=.05)


@prop
def cakeQuill(n):
    """a portrait. The candles are the likeness"""
    b = Bag(n); P = {}; board(b, 1.02, '#FFF3DC', '#5B4A8A'); c, d = '#7A5BB0', '#4E3780'; prof = [(.62, .05), (.82, .16), (.88, .32), (.80, .50), (.62, .63), (.36, .71), (.14, .73)]
    turn(b, prof, lambda q: (mix(mix(c, d, .5 * (.5 + .5 * math.sin(math.atan2(q.y, q.x) * 10))), '#E9A3C6', .5 * sm(.55, .78, q.z)), .45), S=60, mod=lambda a, i, r, z: (r * (1 + .022 * math.sin(a * 10)), z), top=.735)
    for i in range(20):
        a = TAU * i / 20
        for t in range(5): r, z = [(.845, .20), (.875, .34), (.79, .50), (.60, .63), (.37, .70)][t]; bead(b, pol(r, a, z), pol(1, a, (-.2, .1, .8, 1.6, 3)[t]), (.034, .036, .034, .030, .022)[t], ('#F6E4F0', .5), h=.8, seg=6)
    k = 0
    for m, r, z, l in ((3, .26, .715, .30), (6, .60, .635, .55), (5, .79, .50, .80)):
        for j in range(m): a = (-1.571 + TAU * (j + .5 * (m == 6)) / m) if m != 5 else -1.571 + (j - 2) * .66; P |= candle(n, k, pol(r, a, z), lean=pol(l, a)[:2]); k += 1
    for s in (-1, 1): b.tube([(s * .30, -.86, .36), (s * .30, -.93, .39)], .10, ('#2C2436', .8), seg=9, per=1); b.tube([(s * .30 + .135 * math.cos(t), -.915 + .02 * abs(math.sin(t)), .38 + .135 * math.sin(t)) for t in [TAU * q / 12 for q in range(13)]], .014, ('#E0AC48', .7), seg=5, per=1)
    b.tube([(-.165, -.93, .40), (0, -.945, .43), (.165, -.93, .40)], .013, ('#E0AC48', .7), seg=5, per=2); return A(n, {'body': (None, [finish(b, None)])} | sc(P), ao=.05)


@prop
def cakeBram(n):
    """a cake the size of a boat, or as near as the oven would go"""
    b = Bag(n); P = {}; turn(b, [(.90, 0), (1.06, .035), (1.10, .06), (1.05, .075)], [('#2E6E86', .3), ('#D9A441', .5), ('#D9A441', .5), ('#4FA9B8', .6)], S=44, sq=(1.28, .74), top=.07)
    for i in range(22): a = TAU * i / 22; r = .86 + .05 * math.sin(i * 2.7); b.tube([Vector((1.28 * r * math.cos(a - .13), .74 * r * math.sin(a - .13), .07)), Vector((1.28 * r * 1.03 * math.cos(a), .74 * r * 1.03 * math.sin(a), .15)), Vector((1.28 * r * math.cos(a + .11), .74 * r * math.sin(a + .11), .09))], [.03, .055, .022], ('#F4FAF4' if i % 3 else '#9FDCE0', .5), seg=6, per=2)
    N = 13; X0, X1 = -1.05, 1.05; hw = lambda t: .44 * max(.02, math.sin(math.pi * min(1, .10 + .90 * t)) ** .62) * (1 if t > .06 else .8); sheer = lambda t: .50 + .30 * (2 * t - 1) ** 2 + (.10 if t > .9 else 0); rings, cols = [], []
    for i in range(N):
        t = i / (N - 1); x = X0 + (X1 - X0) * t; w, h = hw(t), sheer(t); ring_ = []
        for u, v in ((-.30, .06), (-.72, .16), (-.98, .62), (-1.02, 1.0), (-.84, 1.03), (-.80, .80), (0, .76), (.80, .80), (.84, 1.03), (1.02, 1.0), (.98, .62), (.72, .16), (.30, .06)): ring_.append(Vector((x + .05 * v * (2 * t - 1), u * w, v * h)))
        rings.append(ring_); cols.append([('#2F74B8' if j in (0, 1, 11, 12) else '#FFF3DC' if j in (2, 10) else '#D9543A' if j in (3, 4, 8, 9) else SPONGE, .45 if j not in (5, 6, 7) else .1) for j in range(13)])
    b.loft([q[::-1] for q in rings], [q[::-1] for q in cols], rings[0][6] + Vector((-.03, 0, -.1)), rings[-1][6] + Vector((.05, 0, -.05)), ca=('#2F74B8', .4), cb=('#2F74B8', .4))
    for x in (-.45, .05, .50): bx(b, (x, 0, .47), (.17, .74, .055), ('#D9A566', .15), bev=.015)
    for s in (-1, 1): b.tube([(-.10, s * .30, .56), (.20, s * .80, .40), (.36, s * 1.02, .20)], [.024, .024, .022], ('#F0CF94', .2), seg=6, per=2); bx(b, (.42, s * 1.06, .14), (.12, .30, .035), ('#F0CF94', .2), rot=(s * -.55, 0, -.5 * s), bev=.012)
    b.tube([(-.84, 0, .50), (-.86, 0, 1.12)], .028, ('#C48C50', .2), seg=6, per=1); plate(b, lambda u, v, w: Vector((-.84 + u, .0 - w, 1.10 + v)), [(0, 0), (.36, -.13), (0, -.26)], .025, '#E2503C', bev=.008, back=True)
    k = 0
    for x in (-.62, -.26, .10, .44, .74): 
        t = (x - X0) / (X1 - X0)
        for s in (-1, 1): P |= candle(n, k, (x, s * hw(t) * .95, sheer(t) * 1.0), k=(2, 0)[s > 0], h=.32, lean=(0, .12 * s)); k += 1
    return A(n, {'body': (None, [finish(b, None)])} | sc(P), ao=.05)


@prop
def cakeJune(n):
    """jelly. There was some talk about whether that counted.  .wob is everything that shakes"""
    b = Bag(n); w = Bag(n + 'w'); P = {}; board(b, 1.02, '#EAF4F2', '#8FB8D8'); prof = [(.80, .06), (.84, .16), (.80, .24), (.70, .28), (.72, .34), (.68, .44), (.56, .50), (.56, .56), (.50, .66), (.34, .73), (.14, .75)]
    col = lambda q: (mix(mix('#F29BC0', '#B79BE6', sm(.20, .42, q.z)), '#9FD6F0', sm(.46, .68, q.z)), .9); turn(w, prof, lambda q: (mix(col(q)[0], '#FFFFFF', .28 * max(0, math.sin(math.atan2(q.y, q.x) * 8)) ** 3), .92), S=48, mod=lambda a, i, r, z: (r * (1 + .055 * math.cos(a * 8) * (1 - sm(.6, .75, z))), z), top=.755)
    for i in range(16): a = TAU * i / 16; b.tube([pol(.86, a, .06), pol(.95, a + .1, .10), pol(.90, a + .22, .065)], [.035, .05, .02], (CREAMI, .4), seg=6, per=2)
    for i, (r, a, z) in enumerate(((.74, -1.9, .20), (.75, -1.1, .18), (.60, -1.5, .42), (.61, -2.3, .43), (.60, -.7, .43), (.42, -1.3, .68))): bead(w, pol(r, a, z), pol(1, a, .3), .085, ('#FFD75E' if i % 2 else '#F05A5A', .9), h=.5, seg=9)
    for i in range(9): a, r = (-1.571 + TAU * i / 8, .43) if i < 8 else (0, 0); P |= candle(n, i, pol(r, a, .69 if i < 8 else .745), k=(4, 3, 1)[i % 3], lean=pol(.10, a)[:2] if i < 8 else (0, 0))
    return A(n, {'body': (None, [finish(b, None)]), 'wob': ((0, 0, .06 * U), [finish(w, None)])} | sc(P), ao=.04)


@prop
def cakeHobb(n):
    """it is level. The bubble says so"""
    b = Bag(n); P = {}; bx(b, (0, 0, .035), (1.96, 1.66, .07), lambda q: ('#D9A566', .15), bev=.02, nx=4)
    for i, (h, c) in enumerate(((.17, SPONGE), (.045, BERRY), (.17, CHOC), (.045, CREAMI), (.17, SPONGE), (.07, '#F4DDA8'))): z = .07 + sum((.17, .045, .17, .045, .17, .07)[:i]); bx(b, (0, 0, z + h / 2), (1.56 + (.05 if h < .1 else 0), 1.26 + (.05 if h < .1 else 0), h), (lambda q, c=c: (mix(c, dkn(c), .30 * max(0, nz(q, 10, 3))), .1)) if h > .1 else (c, .5), bev=.022 if h > .1 else .03, nx=7, ny=6, jit=.006)
    T = .745
    for i in range(16): x = -.75 + i * .10; bx(b, (x, -.645, T - .035), (.012 if i % 5 else .018, .03, .05 if i % 5 else .085), ('#5A3A28', .3), bev=.003)
    bx(b, (.08, .38, T + .062), (.98, .17, .125), ('#F0B43C', .5), bev=.025, nx=2); bx(b, (.08, .30, T + .070), (.26, .035, .072), ('#D5F0D0', .9), bev=.012); bead(b, (.08, .276, T + .074), (0, -1, 0), .036, ('#F6FFE8', .9), h=.4, seg=8, sq=1.5)
    for s in (-1, 1): bx(b, (.08 + s * .06, .281, T + .070), (.008, .02, .072), ('#3A3230', .2), bev=.002)
    k = 0
    for y in (-.48, -.20, .08):
        for x in (-.60, -.30, 0, .30, .60)[::2] if y == -.20 else (-.60, -.20, .20, .60): P |= candle(n, k, (x, y, T), k=1 if k % 2 else 0); k += 1
    return A(n, {'body': (None, [finish(b, None)])} | sc(P), ao=.05)


@prop
def cakeOtto(n):
    """rock cake"""
    b = Bag(n); P = {}; board(b, 1.06, '#E9D3A4', '#A8794A'); R = random.Random(4); st = [(0, 0, .30, .52), (-.52, -.16, .22, .38), (.50, -.20, .22, .40), (.12, -.56, .17, .32), (-.30, .46, .22, .36), (.46, .40, .20, .34), (-.20, -.12, .60, .34), (.24, .06, .58, .32), (0, .02, .88, .24), (-.70, .26, .14, .24), (.80, .12, .13, .22), (-.40, -.62, .11, .20)]
    for i, (x, y, z, r) in enumerate(st):
        sd = i * 3; cc = ('#A79C8E', '#8E867C', '#B9AC98', '#9A8E86')[i % 4]
        def m(a, k, q, h, r=r, sd=sd): w = 1 + .16 * nz((math.cos(a) * 1.3, math.sin(a) * 1.3, h * 2 + sd), 1.0, sd); return q * w, h
        turn(b, [(r * .55, -r * .62), (r * .93, -r * .34), (r, .02), (r * .84, r * .42), (r * .48, r * .66)], lambda q, cc=cc, sd=sd: (mix(mix(cc, '#5E564E', .4 * max(0, nz(q, 5, sd))), '#F8EFDC', .75 * sm(.10, .34, nz(q, 4.2, sd + 5) + .22 * sm(0, r, q.z - z))), .15), S=14, c=(x, y, z + .02), mod=m, top=r * .70, a0=i)
    for i in range(12): a = R.uniform(0, 6.28); r = R.uniform(.72, .92); bead(b, pol(r, a, .06), Z, R.uniform(.03, .055), (('#7A3A4A', '#5E2E3E', '#C98F4A')[i % 3], .5), seg=6)
    b.tube([(.02, .05, 1.0), (.04, .06, 1.42)], .018, ('#E0C08A', .2), seg=5, per=1); plate(b, lambda u, v, w: Vector((.04 + u, .06 - w, 1.40 - v)), [(0, 0), (.30, .04), (.24, .11), (.30, .18), (0, .20)], .018, '#3F8E88', bev=.006, back=True)
    spots = [(-.52, -.18, .46), (-.22, -.18, .82), (.14, -.60, .37), (.50, -.24, .48), (.27, .0, .78), (-.02, -.08, 1.04), (-.72, .26, .29), (.80, .10, .27), (-.38, -.63, .24)]
    for i, (x, y, z) in enumerate(spots): P |= candle(n, i, (x, y, z), lean=(.10 * math.sin(i * 1.9), .10 * math.cos(i * 2.7)))
    return A(n, {'body': (None, [finish(b, None)])} | sc(P), ao=.05)


@prop
def cakeSmalls(n):
    """round. There was a corner last year. Three hands have been in the icing, and one mouth"""
    b = Bag(n); P = {}; board(b, 1.06, '#FFF3DC', '#4FA9B8'); cs = ('#8FD0E8', '#F6D060', '#F49A8A'); r, z0, z1, S = .90, .05, .50, 48; bite = 5.35
    def dent(a): d = abs((a - bite + math.pi) % TAU - math.pi); return 1 - .30 * (1 - sm(.12, .34, d)) * (1 - .12 * abs(math.sin((a - bite) * 14)))
    turn(b, [(r * .97, z0), (r, z0 + .05), (r, z1 - .06), (r * .94, z1)], lambda q: ((mix(SPONGE, CHOC, .8) if .22 < q.z < .30 else SPONGE), .06), S=S, mod=lambda a, i, q, z: (q * dent(a), z), top=z1)
    def ic(q): a = (math.atan2(q.y, q.x) + TAU) % TAU; return (cs[int(((a + .5) % TAU) / TAU * 3) % 3], .5)
    turn(b, [(r * 1.0, z1 - .06), (r * 1.045, z1 - .05), (r * 1.035, z1 + .01), (r * .97, z1 + .05), (r * .6, z1 + .055), (r * .2, z1 + .05)], ic, S=S, mod=lambda a, i, q, z: (q * (dent(a) if q > .7 else 1 - (1 - dent(a)) * .4), z - (.14 * max(0, math.sin(a * 5 + 1)) ** 2 if i < 2 else 0)), top=z1 + .05)
    R = random.Random(5)
    for i in range(70): a = R.uniform(0, 6.28); q = math.sqrt(R.uniform(.02, .74)); p = pol(q, a, z1 + .056); d = pol(.032, R.uniform(0, 6)); b.tube([p - d, p + d], .013, (('#E2503C', '#3F9A90', '#FFFFFF', '#8A5AB0', '#F0A030')[i % 5], .5), seg=4, per=1)
    for x, y, r0, s in ((-.40, -.36, .4, 1), (.06, .44, 2.2, .9), (.44, .02, -1.0, .84)):
        for i in range(5): a = r0 + (i - 2) * .42 + 1.571; bead(b, Vector((x, y, z1 + .058)) + pol(.13 * s, a), Z, .036 * s, (mix(ic(Vector((x, y, 0)))[0], '#4A3028', .30), .4), h=.12, seg=7, sq=1.6)
        bead(b, (x, y, z1 + .058), Z, .075 * s, (mix(ic(Vector((x, y, 0)))[0], '#4A3028', .30), .4), h=.10, seg=10)
    for i in range(9): a = -1.571 + TAU * (i + .5) / 9; P |= candle(n, i, pol(.70 if i % 2 else .62, a, z1 + .05), lean=(.16 * math.sin(i * 2.9), .16 * math.cos(i * 1.7)))
    return A(n, {'body': (None, [finish(b, None)])} | sc(P), ao=.05)


@prop
def cakeMarguerite(n):
    """it is a pie. She was asked, and she said a pie. The fish are looking at the candles"""
    b = Bag(n); P = {}; turn(b, [(.74, 0), (.90, .10), (.98, .28), (1.04, .34), (1.00, .38), (.90, .33)], [('#33547A', .6), ('#4A74A4', .6), ('#EADFC6', .6), ('#EADFC6', .6), ('#4A74A4', .6), ('#8A5A2C', .2)], S=40, top=.30); CR, CD = '#E9B562', '#B8742C'
    turn(b, [(.99, .33), (1.00, .40), (.92, .43), (.70, .50), (.40, .55), (.14, .565)], lambda q: (mix(CR, CD, .55 * max(0, nz(q, 5)) + .5 * sm(.80, 1.0, math.hypot(q.x, q.y)) * max(0, math.sin(math.atan2(q.y, q.x) * 22))), .35), S=44, mod=lambda a, i, r, z: (r * (1 + (.025 * math.sin(a * 22) if i < 2 else 0)), z), top=.57)
    for i in range(3):
        a = -1.571 + (i - 1) * .95; p = pol(.50, a, .50); d = (pol(1, a) * .55 + Vector((0, 0, 1))).normalized(); q0 = p; c = ('#8FB4C4', '#7FA0B8', '#9CC0C0')[i]; b.tube([q0 - d * .05, q0 + d * .10, q0 + d * .24, q0 + d * .33], [.115, .125, .105, .045], (c, .6), seg=10, per=3, flat=.8)
        s = Vector((-math.sin(a), math.cos(a), 0)); o = pol(1, a)
        for k in (-1, 1): e = q0 + d * .20 + s * k * .085 + o * .02; bead(b, e, s * k + o * .3, .042, ('#FFFDF2', .8), h=.6, seg=8); bead(b, e + s * k * .02 + o * .008, s * k + o * .3, .022, ('#1E1A1E', .9), h=.7, seg=7)
        b.tube([q0 + d * .30 - s * .05 + o * .03, q0 + d * .315 + o * .055, q0 + d * .30 + s * .05 + o * .03], .010, ('#4A5A66', .4), seg=4, per=2)
    for k in range(3): a = 1.571 + (k - 1) * .5; q = pol(.45, a, .54); b.tube([q - pol(.10, a + 1.57), q + Vector((0, 0, .015)), q + pol(.10, a + 1.57)], .016, (CD, .2), seg=5, per=2)
    b.tube([(.88, -.34, .40), (1.06, -.62, .30)], .012, ('#E8DCC0', .2), seg=4, per=1); plate(b, lambda u, v, w: Vector((1.06 + u * .9, -.66 - w + u * .2, .30 - v)), [(-.02, -.05), (.13, -.15), (.36, -.13), (.36, .13), (.13, .15), (-.02, .05)][::-1], .022, '#FFF3DC', bev=.008, back=True)
    for k in range(3): bx(b, (1.19 + k * .065, -.655 + k * .012, .30), (.03, .02, .12 if k != 1 else .09), ('#3A3230', .2), rot=(0, 0, .2), bev=.004)
    for i in range(8): a = -1.571 + (i - 3.5) * .60 + (0 if i in (3, 4) else .0); P |= candle(n, i, pol(.78 if i % 2 else .74, a, .465), k=(4, 2)[i % 2], lean=pol(.12, a)[:2])
    return A(n, {'body': (None, [finish(b, None)])} | sc(P), ao=.05)


@prop
def cakeKeeper(n):
    """yours. The house is sugar, and so is the tide"""
    b = Bag(n); P = {}; board(b, 1.08, '#FFF3DC', '#3F8E88'); g = Bag(n + 'g', glow('#FFD27A', 1.0)); tier(b, .92, .05, .46, SPONGE, '#F6E3B4', drip=.15, seed=5)
    def sea(a, i, r, z): return r, z + .02 * math.sin(a * 6 + i)
    plate(b, lambda u, v, w: Vector((u, v, .485 + w)), [(.86 * math.cos(a), .86 * math.sin(a)) for a in [math.pi + .12 + (math.pi - .24) * k / 16 for k in range(17)]] + [(.80 - 1.6 * k / 8, -.10 + .05 * math.sin(k * 2.2)) for k in range(9)], .035, '#5FBFC0', edge='#FFF9EC', bev=.03)
    for k in range(6): x = -.55 + k * .22; y = -.24 - .10 * (k % 2) - .16 * (k % 3); b.tube([(x - .07, y, .525), (x, y - .02, .55), (x + .07, y, .525)], [.012, .02, .010], ('#F4FAF4', .5), seg=5, per=2)
    W, D, H = .56, .40, .30; z = .49; bx(b, (0, .26, z + H / 2), (W, D, H), ('#FBF1DC', .4), bev=.03, nx=3, ny=2)
    for s in (-1, 1): bx(b, (s * .165, .26, z + H + .135), (.44, D + .14, .06), lambda q: (mix('#D5463C', '#8E2A28', .4 * max(0, nz(q, 12))), .4), rot=(0, s * .84, 0), bev=.02, nx=3)
    plate(b, lambda u, v, w: Vector((u, .26 - D / 2 + .012 - w, v)), [(-W / 2 + .02, z + H - .02), (W / 2 - .02, z + H - .02), (0, z + H + .27)], .03, '#FBF1DC', bev=.01); bead(g, (0, .055, z + .17), (0, -1, 0), .095, ('#FFE2A0', 0), top=('#FFF6D6', 0), h=.35, seg=12); b.tube([Vector((.10 * math.cos(t), .045, z + .17 + .10 * math.sin(t))) for t in [TAU * q / 12 for q in range(13)]], .018, ('#D9A441', .5), seg=5, per=1)
    turn(b, [(.055, z + H + .10), (.06, z + H + .30), (.075, z + H + .32), (.06, z + H + .36)], ('#C8603A', .3), S=8, c=(.20, .34, 0), top=z + H + .36)
    for i in range(12): a = -1.571 + TAU * (i + .5) / 12; P |= candle(n, i, pol(.80, a, .495), lean=pol(.10, a)[:2])
    piped(b, .95, .09, '#FBF1DC', n=34, s=.05, two='#F0A2AE'); return A(n, {'body': (None, [finish(b, None), g.obj()])} | sc(P), ao=.05)


@prop
def cakeTable(n):
    """the round table out of the cafe, whatever the cafe is this week"""
    b = Bag(n); T = 1.0; R0 = 1.72; wh, st = '#FBF3E2', '#5F9EA8'
    turn(b, [(.46, 0), (.40, .06), (.13, .14), (.11, .70), (.20, .86)], [('#7A5232', .2), ('#A9713F', .2), ('#A9713F', .2), ('#C48C50', .2), ('#8A5E38', .2)], S=14)
    S = 72; stripe = lambda q: ((st if int((math.atan2(q.y, q.x) + math.pi) / TAU * 36) % 2 else wh), .08); hem = lambda a: .07 * math.sin(a * 11) + .03 * math.sin(a * 5 + 1)
    turn(b, [(R0 * 1.07, T - .52), (R0 * 1.045, T - .30), (R0 * 1.015, T - .09), (R0 * .985, T - .015), (R0 * .93, T)], [stripe, stripe, stripe, (wh, .08), (wh, .08)], S=S, mod=lambda a, i, r, z: (r * (1 + hem(a) * (.5, .32, .12, 0, 0)[i]), z + (.04 * math.sin(a * 11 + 1) if i == 0 else 0)), top=T)
    b.tube([pol(R0 * .86, TAU * q / 36, T + .002) for q in range(37)], .022, (st, .1), seg=5, per=1)
    for i in range(6):
        a = -1.571 + (i - 2.5) * .62; q = pol(1.36, a, T + .01)
        if i in (2, 3): continue
        turn(b, [(.10, 0), (.21, .025), (.235, .045), (.17, .035)], [('#C9B99A', .5), (('#F4E7CE', '#E2A25A', '#9CC4BE')[i % 3], .6), ('#FFF9EC', .6), ('#F4E7CE', .6)], S=18, c=q, top=.034); b.tube([q + Vector((.28, .06, .012)), q + Vector((.26, -.24, .02))], [.022, .014], ('#C9CDD2', .8), seg=5, per=1)
    turn(b, [(.12, 0), (.20, .07), (.21, .20), (.12, .33), (.10, .38), (.13, .43)], [('#2F6B72', .7), ('#3F8E96', .7), ('#57A8AC', .7), ('#3F8E96', .7), ('#3F8E96', .7), ('#BFE3DC', .7)], S=16, c=(-1.18, .74, T)); b.tube([(-1.38, .72, T + .34), (-1.54, .70, T + .30), (-1.50, .72, T + .12), (-1.38, .73, T + .09)], .030, ('#3F8E96', .7), seg=6, per=3)
    return A(n, [finish(b, None)], ao=.06)


@prop
def cakeTent(n):
    """somebody's awning, somebody's sail and nobody's poles: it goes up behind whoever's birthday it is"""
    b = Bag(n); R0, H = 4.7, 6.4; A0, A1 = -.42, math.pi + .42; N = 18; a_, c_ = '#C4513F', '#EFD9B2'
    us = []
    for i in range(N): us += [i / N + .0005, (i + .5) / N, (i + 1) / N - .0005]
    def wall(u, v): u = 1 - u; a = A0 + (A1 - A0) * u; r = R0 + .13 * math.cos(u * N * TAU) * (1 - .5 * v) + .04 * math.sin(u * 31 + v * 3); return Vector((r * math.cos(a), r * math.sin(a) * .86 - .6, H * v + .05 * math.sin(u * 17)))
    def shade(u, v): c = a_ if int(u * N) % 2 else c_; k = .10 + .16 * (.5 - .5 * math.cos(u * N * TAU)) + .42 * sm(.45, 1.0, v); return mix(c, '#2B1E2C', k), .06
    cloth(b, wall, us, 7, shade, both=False)
    def roof(u, v): p = wall(u, 1); q = Vector((p.x * (1 - .80 * v), p.y * (1 - .75 * v) + .2 * v, H + 2.0 * v - .35 * math.sin(v * math.pi))); return q
    cloth(b, roof, us, 4, lambda u, v: (mix(a_ if int(u * N) % 2 else c_, '#2B1E2C', .50 + .15 * v), .06), both=False)
    for i in range(N): a0 = (i + .04) / N; a1 = (i + .96) / N; P = [wall(a0 + (a1 - a0) * k / 6, .965) * 1.0 for k in range(7)]; Q = [p + Vector((-.10 * p.x / R0, -.12, -.52 * math.sin(math.pi * k / 6) ** .6 - .02)) for k, p in enumerate(P)]; m = len(b.V); c = mix(c_ if i % 2 else a_, '#2B1E2C', .30); b.V += [p + Vector((-.10 * p.x / R0, -.10, 0)) for p in P] + Q; b.C += [(c, .06)] * 7 + [(mix(c, '#F6C453', .25), .06)] * 7; b.F += [(m + k + 1, m + k, m + 7 + k, m + 8 + k) for k in range(6)]
    for x in (-3.4, 3.4): b.tube([(x, .95, 0), (x * 1.01, .98, 3.2), (x * .99, .95, 6.6)], [.11, .10, .085], ('#A9713F', .15), seg=8, per=3); bead(b, (x * .99, .95, 6.65), Z, .15, ('#D9A441', .6), h=1.1, seg=9)
    F = ('#D9643A', '#3F9A90', '#F0B43C', '#5B78C2', '#D77BA2', '#8CC08A')
    for x0, x1, z0, dip, y in ((-3.35, 3.35, 5.15, .85, .60),):
        L = lambda t: Vector((x0 + (x1 - x0) * t, y, z0 - dip * math.sin(math.pi * t))); b.tube([L(k / 12) for k in range(13)], .018, ('#EFE2C6', .1), seg=4, per=1)
        for k in range(11): t = (k + .75) / 11.6; p = L(t); q = L(t + .066); c = F[k % 6]; mid = (p + q) / 2 + Vector((0, -.03, -.50)); m = len(b.V); b.V += [p + Vector((0, -.01, 0)), q + Vector((0, -.01, 0)), mid]; b.C += [(c, .1), (c, .1), (mix(c, '#FFFFFF', .2), .1)]; b.F += [(m, m + 2, m + 1)]
    f = lambda q: (mix(mix('#8FA858', '#6E8C46', .5 + .5 * nz(q, 1.3)), '#CDB78E', .85 * (1 - sm(1.4, 2.5, math.hypot(q.x, q.y + .2) + .5 * nz(q, 1.1, 3)))), .04); rings, cols = [], []
    for k in range(8): r = 5.6 * k / 7; ring_ = [Vector((r * math.cos(TAU * j / 28), r * math.sin(TAU * j / 28) - .3, .05 * nz((r * math.cos(TAU * j / 28), r * math.sin(TAU * j / 28), 0), .8, 7) * min(1, r))) for j in range(28)]; rings.append(ring_); cols.append([f(p) for p in ring_])
    b.loft([q[::-1] for q in rings[:0:-1]], [q[::-1] for q in cols[:0:-1]], None, None) if False else b.loft(rings[:0:-1], cols[:0:-1], None, rings[0][0], cb=cols[0][0])
    for x, y in ((-2.6, -1.5), (2.7, -1.2), (-3.2, .1), (3.3, -.2), (2.2, -2.3), (-2.0, -2.5)): shoots(b, Vector((x, y, 0)), 5, .30, .05, None, b.R) if False else [b.tube([Vector((x + .05 * i, y, 0)), Vector((x + .09 * (i - 2), y + .03, .16)), Vector((x + .16 * (i - 2), y + .05 * (i % 2), .30))], [.03, .026, .008], ('#7FA04C' if i % 2 else '#94B45A', .1), seg=4, per=1) for i in range(5)]; bead(b, (x + .02, y - .02, .30), (0, -.6, 1), .07, ('#FFF7E6', .2), top=('#F2C24A', .2), h=.4, seg=8)
    return A(n, [finish(b, None)], ao=.08)


@prop
def cakeFlame(n): g = Bag(n, glow('#FFC24A', 1.3)); tongue(g, (0, 0, 0), .21, .052, ['#FFF9DA', '#FFEFA6', '#FFC95A', '#FA9638'], seg=7, curl=.12); return A(n, [g.obj()], ao=.0)


@prop
def cakeMatch(n):
    b = Bag(n); bx(b, (0, 0, .62), (.052, .052, 1.24), lambda q: (mix('#E9CB92', '#3A2A22', .8 * (1 - sm(.0, .16, q.z))), .1), bev=.01, ny=1, under=True); turn(b, [(.030, -.05), (.052, -.01), (.050, .05), (.034, .085)], ('#4A2A26', .2), S=8, bot=-.06, top=.09); return A(n, [finish(b, None)], ao=.02)


if __name__ == '__main__':
    ids = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    export('xcakes' if ids else 'cakes', [REG[i](i) for i in REG if not ids or i in ids])
