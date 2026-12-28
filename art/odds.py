"""Odds: small things that ride on animals, homes they borrow, the house number, and what a rowing boat meets at night.  Pack `odds`.
tools/blender.sh art/odds.py                               builds everything into public/models/odds.glb
SCRATCH=.shots/odds blender ... art/odds.py -- oddCup      builds just those into <SCRATCH>/art/build/xodds.glb (.shots/odds/build.sh does it)

Game units, facing -Y, as in shore.py. The names say where a thing belongs: `odd` beside or on an animal, `sea` afloat with
its waterline at z 0, seen from about 50 degrees above. Homes carry an empty node `seat` where the animal's base goes.
"""
import wardrobe
from wardrobe import *
from year import wedges, rect
from mathutils.geometry import tessellate_polygon

REG = {}
def prop(*names):
    def deco(fn):
        for n in names: REG[n] = fn
        return fn
    return deco
def P_(*p): return tuple(Vector(p) * U)          # a pivot, in game units
class Bag(wardrobe.Bag):
    """the usual Bag, content with plain '#hex' wherever a colour spec is asked for"""
    def loft(s, rings, cols, a=None, b=None, ca=None, cb=None, closed=True): assert len(rings) == len(cols), (s.n, len(rings), len(cols)); q = lambda c: None if c is None else cg(c); wardrobe.Bag.loft(s, rings, [[cg(x) for x in c] if isinstance(c, list) else cg(c) for c in cols], a, b, q(ca), q(cb), closed)
def node(p, *objs): return (P_(*p), [o.obj() if isinstance(o, Bag) else o for o in objs])
def light(n, col='#FFC868', power=1.6): g = Bag(n, glow(col, power)); NOAO.add('~' + n); return g


# ---------------------------------------------------------------- bench
def flat(b, at, w, h, d, col, u=0, v=0, col2=None):
    """one square of clay lying on a wall"""
    P = ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)); b.add([at(u + x, v + y, d) for x, y in P], [(0, 1, 2, 3)], [cg(col)] * 2 + [cg(col2 or col)] * 2)
def cut(b, at, O, th, col, edge=None, bev=.02, back=True):
    """any outline cut from rolled clay, edges thumbed over. Unlike `press` it may have arms: letters, puddles, flukes"""
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(O, O[1:] + O[:1])) < 0: O = O[::-1]
    n = len(O); I = []; c, e = cg(col), cg(edge or dk(col, .3))
    for i in range(n):
        p, q, r = (Vector((*O[(i + k) % n], 0)) for k in (-1, 0, 1)); a, d = (q - p).normalized(), (r - q).normalized(); m = Vector((-a.y - d.y, a.x + d.x, 0)); m = m.normalized() * bev / max(.45, m.length / 2); I.append((q.x + m.x, q.y + m.y))
    T = tessellate_polygon([[Vector((*p, 0)) for p in I]]); area = lambda t: (I[t[1]][0] - I[t[0]][0]) * (I[t[2]][1] - I[t[0]][1]) - (I[t[2]][0] - I[t[0]][0]) * (I[t[1]][1] - I[t[0]][1]); T = [t if area(t) > 0 else t[::-1] for t in T]
    b.loft([[at(*p, 0) for p in O], [at(*p, th * .7) for p in O], [at(*p, th) for p in I]], [e, e, c]); b.add([at(*p, th) for p in I], T, [c] * n)
    if back: b.add([at(*p, 0) for p in O], [t[::-1] for t in T], [e] * n)
def settle(bags, marks, loc, yaw=0.0, s=1.0, lean=(0, 0)):
    """set down whatever was made since the marks: scaled, leaning like old houses do, turned and moved"""
    M = Euler((0, 0, yaw)).to_matrix(); loc = Vector(loc)
    for b, i0 in zip(bags, marks):
        for i in range(i0, len(b.V)): v = b.V[i] * s; b.V[i] = loc + M @ Vector((v.x + lean[0] * v.z * v.z, v.y + lean[1] * v.z * v.z, v.z))
def spin(b, i0, p, rot): turned_by(b, i0, rot, p)
def prof_at(prof, z):
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        if z0 <= z <= z1: return r0 + (r1 - r0) * (z - z0) / max(1e-6, z1 - z0)
    return prof[-1][0]


# ================================================================ the village from the water
LIT0, LIT1, DARKPANE = '#FFE7A6', '#FFB650', ('#33404F', .5)


def walls(b, w, d, h, col, gab=0.0, ax='y', x=0.0, y=0.0, top=.95, c=.07):
    P = [(w / 2 - c, -d / 2), (w / 2, -d / 2 + c), (w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2 + c), (-w / 2 + c, -d / 2)]; o = Vector((x, y, 0))
    b.loft([[o + Vector((p * k, q * k, z)) for p, q in P] for k, z in ((1.03, -.10), (top, h))], [dk(col, .10), lt(col, .08)])
    if gab:
        for s in (-1, 1) if ax == 'x' else (-1,): t = top * .985; q = [(s * w / 2 * t, s * -d / 2 * t), (s * w / 2 * t, s * d / 2 * t), (s * w / 2 * t, 0)] if ax == 'x' else [(-w / 2 * t, -d / 2 * t), (w / 2 * t, -d / 2 * t), (0, -d / 2 * t)]; b.add([o + Vector((*p, z)) for p, z in zip(q, (h - .03, h - .03, h + gab))], [(0, 1, 2)], [lt(col, .06), lt(col, .06), lt(col, .14)])


def slates(b, a0, a1, r0, r1, cols, rows=3, n=2, th=.055, sag=.0):
    """one side of a roof: fat slates, every one its own colour, the lowest row with a thick edge"""
    a0, a1, r0, r1 = (Vector(p) for p in (a0, a1, r0, r1)); N = (a1 - a0).cross(r0 - a0).normalized(); R = b.R
    if N.z < 0: a0, a1, r0, r1, N = a1, a0, r1, r0, -N
    f = lambda u, v: a0.lerp(a1, u).lerp(r0.lerp(r1, u), v) - Z * sag * math.sin(math.pi * u) * (.3 + .7 * v)
    for i in range(rows):
        us = [0] + [(j + R.uniform(-.16, .16) + (.22 if i % 2 else -.05)) / n for j in range(1, n)] + [1]; v0, v1 = i / rows - .05, (i + 1) / rows
        for u0, u1 in zip(us, us[1:]):
            c = R.choice(cols); c = (mix(c, '#FFF3DC' if R.random() < .5 else '#1E1C22', R.uniform(0, .14)), .2); k = R.uniform(.85, 1.25); d0, d1 = R.uniform(-.03, .03), R.uniform(-.03, .03)
            V = [f(u0, v0 + d0) + N * th * k, f(u1, v0 + d1) + N * th * k, f(u1, v1) + N * th * .35, f(u0, v1) + N * th * .35]; F = [(0, 1, 2, 3)]; C = [dk(c, .10)] * 2 + [c, c]
            if i == 0: V += [f(u0, v0 + d0) - N * th * .2, f(u1, v0 + d1) - N * th * .2]; F.append((4, 5, 1, 0)); C += [dk(c, .5)] * 2
            b.add(V, F, C)


def win(b, g, at, w, h, fr=CREAM, d=.0):
    """a frame, a dark pane that stays, and the light that comes on in front of it"""
    flat(b, at, w + .075, h + .075, d + .020, fr); flat(b, at, w, h, d + .026, DARKPANE)
    for s in (-1, 1): flat(g, at, w * .44, h * .94, d + .034, (LIT1, 0), s * w * .26, 0, (LIT0, 0))
def portal(b, g, at, r, fr, lit=(LIT1, LIT0), S=8, d=0.0):
    P = disc(r, S, 1, .4); stamp(b, at, disc(r + .05, S, 1, .4), fr, h=d + .03, w=d + .012); b.add([at(*p, d + .036) for p in P], [tuple(range(S))], [DARKPANE] * S); g.add([at(*p, d + .044) for p in P], [tuple(range(S))], [(mix(*lit, .5 + .5 * p[1] / r), 0) for p in P])
def door(b, at, w, h, col, case=CREAM): flat(b, at, w + .07, h + .03, .018, case, 0, h / 2); stamp(b, at, [(-w / 2, 0), (w / 2, 0), (w / 2, h * .78), (0, h), (-w / 2, h * .78)], dk(col, .12), h=.045, w=.024, mid=lt(col, .10))
def stack(b, p, h, w=.13, col='#B9583A', lean=(0, 0), pot='#E08A54'):
    p = Vector(p); q = p + Vector((lean[0], lean[1], h)); b.loft([[c + Vector((x * k, y * k, 0)) for x, y in ((-w / 2, -w / 2), (w / 2, -w / 2), (w / 2, w / 2), (-w / 2, w / 2))] for c, k in ((p, .95), (q, 1.10))], [dk(col, .3), lt(col, .1)], None, q + Z * .10, cb=(pot, .1))
def beam(b, p, q, r, col, up=Z, sag=0.0):
    """a rolled strip lying along an edge: two faces and a sagging middle"""
    p, q = Vector(p), Vector(q); P = [p, (p + q) / 2 - Z * sag, q] if sag else [p, q]; s = (q - p).cross(Vector(up)).normalized(); u = s.cross(q - p).normalized(); b.loft([[c - s * r - u * r * .6, c + u * r, c + s * r - u * r * .6] for c in P], [dk(col, .1), col, lt(col, .1)][:len(P)], closed=False)
def front(y, lean=.0): return lambda x, z, yaw=0.0: on((x, y, z), (math.sin(yaw), -math.cos(yaw), lean))
SL, PL, TE, DA, ST = ['#5F7A94', '#4E6884', '#7590AE', '#64789A'], ['#7E4A86', '#683C72', '#96609E', '#78467A'], ['#DC6236', '#C44E2A', '#EA7E4A', '#D05A32'], ['#465878', '#3A4A68', '#566A8C', '#4E4E74'], ['#E6C06A', '#CFA24A', '#F4D486', '#BE9040']


def gabled(b, w, d, h, rise, cols, oe=.09, og=.06, ax='y', x=0.0, y=0.0, rows=3, n=2, cap=RUST, trim=None, sag=.03, back=True):
    if ax == 'y':
        for s in (-1, 1): slates(b, (x + s * (w / 2 + oe), y - d / 2 - og, h - oe * rise / (w / 2)), (x + s * (w / 2 + oe), y + d / 2, h - oe * rise / (w / 2)), (x, y - d / 2 - og, h + rise), (x, y + d / 2, h + rise), cols, rows, n, sag=sag)
        beam(b, (x, y - d / 2 - og - .03, h + rise + .035), (x, y + d / 2, h + rise + .035), .062, cap, sag=sag)
        if trim: [beam(b, (x + s * (w / 2 + oe + .01), y - d / 2 - og - .012, h - oe * rise / (w / 2) + .02), (x, y - d / 2 - og - .012, h + rise + .03), .044, trim, up=(0, -1, 0)) if s < 0 else beam(b, (x, y - d / 2 - og - .012, h + rise + .03), (x + s * (w / 2 + oe + .01), y - d / 2 - og - .012, h - oe * rise / (w / 2) + .02), .044, trim, up=(0, -1, 0)) for s in (-1, 1)]
    else:
        slates(b, (x - w / 2 - oe, y - d / 2 - og, h - og * rise / (d / 2)), (x + w / 2 + oe, y - d / 2 - og, h - og * rise / (d / 2)), (x - w / 2 - oe, y, h + rise), (x + w / 2 + oe, y, h + rise), cols, rows, n + 1, sag=sag)
        if back: slates(b, (x - w / 2 - oe, y + d / 2, h), (x + w / 2 + oe, y + d / 2, h), (x - w / 2 - oe, y, h + rise), (x + w / 2 + oe, y, h + rise), cols, 1, 1, sag=sag)
        beam(b, (x - w / 2 - oe - .03, y, h + rise + .03), (x + w / 2 + oe + .03, y, h + rise + .03), .062, cap, sag=sag)
def dormer(b, g, x, y, z, col, roof, fr=CREAM, w=.24, h=.25):
    """a window that has pushed up through the roof, so that the house looks at you even from above"""
    a = on((x, y, z)); P = [(-w / 2, 0), (w / 2, 0), (w / 2, h * .7), (0, h * 1.15), (-w / 2, h * .7)]; b.add([a(*p) for p in P], [(0, 1, 2, 3, 4)], [cg(col)] * 5); win(b, g, lift(a, 0, h * .42), w * .50, h * .50, fr)
    for s in (-1, 1): e, r_ = Vector((x + s * (w / 2 + .06), y - .05, z + h * .60)), Vector((x, y - .05, z + h * 1.28)); V = [e, r_, r_ + Y * .30, e + Y * .22]; b.add(V, [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], [lt(roof, .12), lt(roof, .2), cg(roof), cg(roof)]); q = [e, r_, r_ - Z * .05, e - Z * .05]; b.add(q, [(3, 2, 1, 0) if s < 0 else (0, 1, 2, 3)], [dk(roof, .3)] * 4)
def hipped(b, w, d, h, rise, cols, oe=.10, cap=None, tw=.10):
    """a witch's hat in two courses, a little twisted"""
    R_ = b.R; P = [(-1, -1), (0, -1.03), (1, -1), (1.03, 0), (1, 1), (0, 1), (-1, 1), (-1.03, 0)]; rr, cc = [], []
    for k, z, q in ((1.0, -.03, .3), (.52, .52, 0), (.62, .49, .3), (.17, .93, 0)):
        a = tw * z; row = []
        for x, y in P: x, y = x * (w / 2 + oe) * k, y * (d / 2 + oe * .8) * k; row.append(Vector((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), h + rise * z)))
        rr.append(row); cc.append([dk((R_.choice(cols), .2), q) for _ in P])
    b.loft(rr, cc, None, Vector((0, 0, h + rise * 1.05)), cb=(cap or cols[0], .2))
    if cap: [beam(b, rr[0][i] + Z * .03, Vector((0, 0, h + rise * 1.06)), .045, (cap, .2)) for i in (0, 2)]


def tide_house(b, g):
    W = '#F8EEDA'; walls(b, .66, .80, .54, W, .50, 'y', -.24, 0); walls(b, .60, .60, .50, W, 0, 'x', .33, .06); gabled(b, .60, .60, .50, .32, SL, ax='x', x=.36, y=.06, rows=2, n=1, oe=.06, og=.03, back=False); gabled(b, .66, .80, .54, .52, SL, x=-.24, trim=CREAM, cap='#D4552C')
    f = front(-.40); portal(b, g, f(-.24, .31), .170, '#E0A840', ('#4FD0C4', '#A6F2E0')); win(b, g, f(-.24, .73), .11, .12); q = front(-.245); door(b, q(.22, .0), .18, .36, '#1F66BA'); win(b, g, q(.47, .28), .13, .15)
    b.tube([(.70, .10, .0), (.74, .10, .52), (.67, .12, .94), (.70, .12, 1.28)], [.175, .155, .09, .118], grad(['#C2552F', '#DE6C3C', '#B84C2A'], .15), seg=5, per=1, tip=.1, caps=(0, 1))
def house_a(b, g):
    walls(b, .74, .70, .68, '#F08A86', .44); gabled(b, .74, .70, .68, .46, DA, trim=CREAM, cap='#A24C60'); f = front(-.35); door(b, f(-.17, 0), .18, .37, '#2A7A6C'); win(b, g, f(.16, .22), .19, .17); win(b, g, f(-.16, .56), .14, .15); win(b, g, f(.16, .56), .14, .15); portal(b, g, f(0, .87), .06, CREAM, S=6); stack(b, (.22, .12, .80), .42, lean=(.03, 0))
def house_b(b, g):
    walls(b, .98, .66, .54, '#F4B832', .36, 'x'); gabled(b, .98, .66, .54, .40, PL, ax='x', oe=.06, og=.03, rows=2, sag=.05, cap='#5A3C66'); f = front(-.33); door(b, f(-.02, 0), .17, .36, '#983A58'); win(b, g, f(-.31, .28), .18, .18); win(b, g, f(.29, .28), .18, .18); stack(b, (-.36, .06, .78), .30, .14, lean=(-.03, 0)); dormer(b, g, .12, -.24, .62, '#F4B832', '#8E5A98')
def house_c(b, g):
    walls(b, .64, .62, .82, '#8CC4E0', top=.90); hipped(b, .60, .56, .80, .62, TE, oe=.09, tw=.35); f = front(-.31); door(b, f(-.12, 0), .17, .35, '#E0562F'); win(b, g, f(.15, .24), .16, .17); win(b, g, on((0, -.288, .58)), .18, .20); stack(b, (.27, .12, .70), .56, .12, lean=(.05, 0))
def house_d(b, g):
    walls(b, 1.0, .68, .50, '#FBEBC6', .38, 'x'); gabled(b, 1.0, .68, .50, .42, ST, ax='x', oe=.07, og=.05, rows=2, n=2, cap='#B0843A', sag=.05); f = front(-.34); door(b, f(.04, 0), .17, .35, '#2F74B8'); win(b, g, f(-.29, .26), .20, .17); win(b, g, f(.33, .26), .17, .17); stack(b, (.30, .06, .80), .22, .15, '#A8A096', pot='#D8683E'); dormer(b, g, -.10, -.27, .56, '#FBEBC6', '#E6C06A')
def tailor_shop(b, g):
    walls(b, .62, .60, .92, '#A680D6', .46); gabled(b, .62, .60, .92, .50, PL, trim='#F6C040', cap='#E04E78'); f = front(-.30); flat(b, f(0, .20), .60, .40, .012, '#F6EAD2'); door(b, f(.15, 0), .16, .34, '#1F7A68'); win(b, g, f(-.12, .21), .20, .19); win(b, g, f(0, .64), .31, .20, '#F6C040'); portal(b, g, f(0, .99), .085, '#F6C040', S=6); stack(b, (.19, .10, 1.10), .30, .11)
def post_office(b, g):
    walls(b, .78, .66, .66, '#2FA098'); hipped(b, .74, .60, .64, .48, DA, cap='#EA4632', oe=.08, tw=.0); b.dome((0, 0, 1.10), Z, .075, .12, ('#2E80D0', .7), seg=5, sink=.03); f = front(-.33); door(b, f(.21, 0), .18, .38, '#EA4632'); win(b, g, f(-.14, .27), .34, .21)
    for i in range(4): u = -.34 + .10 * i; b.add([f(u, .54, 0)(0, 0, .02), f(u + .10, .54)(0, 0, .02), f(u + .10, .44)(0, 0, .12), f(u, .44)(0, 0, .12)], [(0, 3, 2, 1)], [(('#EA4632', '#FFF4E0')[i % 2], .1)] * 4)
def kiosk(b, g):
    turned(b, [(.54, -.12), (.47, .13)], [('#6E6A66', .3), ('#A8A296', .1)], S=8, z=.14); turned(b, [(.37, .12), (.37, .50)], [('#D0645E', .1), ('#F68E7E', .1)], S=8)
    for a in (-.62, 0, .62): win(b, g, on((.36 * math.sin(a), -.36 * math.cos(a), .32), (math.sin(a), -math.cos(a), 0)), .18, .19)
    wedges(b, [(.51, .50), (.33, .68)], [('#EE4A32', .1), ('#FFF4E0', .1)], 10, per=1, a0=.1); turned(b, [(.40, .64), (.38, .74), (.13, .96)], [('#1D5E58', .2), ('#2FA698', .2), ('#4CC4B0', .2)], S=8)
    for i in range(4): a = TAU * i / 4 + .5; d = pol(1, a); b.tube([d * .05 + Z * .92, d * .14 + Z * 1.14, d * .24 + Z * 1.26], [.055, .046, .024], grad(['#D8587E', '#F58CA8', '#FFC0CC'], .2), seg=3, per=1, caps=(0, 0))
def shell_tower(b, g):
    C_ = [('#EAD0A6', .3), ('#FBEBCC', .3), ('#F2917E', .3), ('#FBD0B8', .3), ('#E07FC0', .3), ('#EBA6D6', .3)]
    turned(b, [(.43, -.08), (.36, .38), (.36, .42), (.26, .76), (.29, .80), (.05, 1.34)], C_, S=8, z=1.42); b.add([Vector((0, 0, 1.46)) + (pol(.12, a) if i % 2 else pol(.04, a)) for i, a in enumerate([TAU * i / 8 for i in range(8)])] + [Vector((0, 0, 1.52))], [(i, (i + 1) % 8, 8) for i in range(8)], [('#7A4AA0', .3)] * 9)
    door(b, on((0, -.385, .0), (0, -1, .10)), .17, .34, '#1F8A76'); win(b, g, on((.14, -.30, .57), (.42, -1, .25)), .14, .16); win(b, g, on((-.15, -.30, .57), (-.45, -1, .25)), .14, .16); win(b, g, on((0, -.245, .93), (0, -1, .40)), .11, .12)
    b.tube([(.10, -.05, .98), (.38, -.22, 1.10)], [.05, .070], ('#F0B440', .6), seg=4, per=1, caps=(0, 1))


@prop('seaVillage')
def sea_village(n):
    """home, from the water. Terraces, nine crooked houses, the light, the wall, and everybody out with a lantern"""
    k = Clay(n + 'k', 3, warp=.10, wf=.7, k=.40); G1, G2, G3, RK = '#5C9640', '#72A848', '#8CBA58', '#8E877C'
    k.slab((0, .70, .10), (8.7, 4.3, 1.35), G1, (0, 0, .02), rnd=.36); k.slab((-.25, 1.35, .75), (7.0, 3.3, 1.80), G2, (0, 0, -.03), rnd=.30); k.slab((-.45, 1.95, 1.55), (4.9, 2.4, 1.90), G3, (0, 0, .03), rnd=.32); k.ball((-.55, 2.35, 2.35), (1.75, .95, 1.10), G2)
    k.ball((3.25, .75, .75), (1.25, 1.35, 1.02), G2); k.ball((-3.75, .75, .30), (.95, 1.45, .72), G1)
    for c, r in (((-4.05, -.75, .0), (.62, .55, .46)), ((4.05, -.55, .0), (.66, .60, .50)), ((4.35, .55, .0), (.45, .80, .55)), ((-4.45, .5, 0), (.42, .8, .45)), ((3.65, -1.20, -.02), (.45, .38, .34))): k.ball(c, r, RK, k=.12)
    def turf(P, N, C, G, K_):
        m = pn(P, .8, 3) + .4 * pn(P, 2.1, 5); C = cmix(C, '#A9CC68', ns(.05, .6, m) * .55); C = cmix(C, '#3F7C3A', ns(-.05, -.6, m) * .6); st = ns(.62, .30, N[:, 2]) * ns(3.0, 2.2, P[:, 2]); C = cmix(C, '#3F7438', st * .6)
        r = ns(.62, .30, P[:, 2] + .15 * pn(P, 1.5, 2)) * ns(.92, .62, N[:, 2]); C = cmix(C, '#9A9084', r); C = cmix(C, '#3E423E', ns(.22, .02, P[:, 2]) * .8); return C, G * 0 + .08 + .35 * ns(.3, .0, P[:, 2])
    hill = k.skin(224, .095, turf, floor=-.06, lump=.05, lf=1.3, fine=0); S_ = Skin(hill); z = lambda x, y: S_.down(x, y)[0].z
    b, W = Bag(n), [light(f'{n}w{i}') for i in range(1, 6)]; lamp, glim, folk, fl = light(n + 'l', '#FFF0B8', 2.4), light(n + 's', '#FFC868', 1.8), Bag(n + 'f'), light(n + 'fl', '#FFD070', 1.8); R = b.R
    for fn, x, y, yaw, s, w, le in ((kiosk, -3.12, -.86, .12, 1.10, 0, (0, 0)), (tide_house, -1.72, -.84, .06, 1.16, 0, (.04, 0)), (post_office, .98, -.90, -.06, 1.12, 1, (-.05, 0)), (house_a, 2.24, -.78, -.16, 1.12, 1, (.06, 0)), (house_b, -2.55, .40, .10, 1.12, 2, (0, 0)), (house_c, -1.14, .40, .02, 1.10, 2, (.05, 0)), (tailor_shop, .42, .40, -.05, 1.08, 3, (-.05, 0)), (shell_tower, 1.74, .44, -.10, 1.12, 3, (.03, 0)), (house_d, -1.72, 1.44, .08, 1.12, 4, (0, 0))):
        m = (len(b.V), len(W[w].V)); fn(b, W[w]); settle((b, W[w]), m, (x, y, min(z(x - .3, y - .3), z(x + .3, y - .3), z(x, y))), yaw, s, le)
    # the light on its knoll
    L0 = Vector((3.32, .62, 0)); L0.z = z(L0.x, L0.y) - .12; pr = [(.42, 0), (.36, .38), (.315, .76), (.28, 1.12), (.25, 1.46), (.235, 1.72)]; m = (len(b.V), len(lamp.V), len(W[4].V))
    for i, (p, q) in enumerate(zip(pr, pr[1:])): turned(b, [p, q], [(('#FFF6E6', '#EA5430')[i % 2], .15)] * 2, S=8)
    turned(b, [(.24, 1.68), (.38, 1.77), (.38, 1.84), (.19, 1.84)], [dk('#33506E', .3), ('#3A5C80', .2), ('#54789E', .2), ('#33506E', .2)], S=8); turned(b, [(.29, 2.11), (.26, 2.18), (.05, 2.48)], [('#A8361E', .2), ('#EA5430', .2), ('#F67C52', .2)], S=8, z=2.52); b.dome((0, 0, 2.48), Z, .055, .10, ('#F6C040', .6), seg=4)
    turned(lamp, [(.18, 1.84), (.21, 1.97), (.18, 2.14)], [('#FFC45A', 0), ('#FFF9DC', 0), ('#FFC45A', 0)], S=7)
    for a in (-.75, 0, .75): flat(b, on((.215 * math.sin(a), -.215 * math.cos(a), 1.99), (math.sin(a), -math.cos(a), 0)), .035, .32, .0, NAVY)
    for zz, a in ((.58, -.25), (1.28, .2)): r_ = next(p[0] + (q[0] - p[0]) * (zz - p[1]) / (q[1] - p[1]) for p, q in zip(pr, pr[1:]) if p[1] <= zz <= q[1]); win(b, W[4], on((r_ * math.sin(a), -r_ * math.cos(a), zz), (math.sin(a), -math.cos(a), .1)), .11, .15)
    settle((b, lamp, W[4]), m, L0, 0, 1, (.02, 0)); LP = L0 + Vector((.08, 0, 1.99))
    # harbor wall: two rows of stones, a kerb, sand on top, steps down to the water
    y0, zt = -2.18, .60; bow_ = lambda x: y0 + .16 * (x / 3.4) ** 2 + .55 * max(0, abs(x) - 3.05) ** 1.5; N_ = 11; xs = [-3.8 + 7.2 * i / N_ + (R.uniform(-.07, .07) if 0 < i < N_ else 0) for i in range(N_ + 1)]; ST_ = ['#B0A492', '#9A9082', '#C2B49E', '#8E867C', '#CCBCA2']; MO = ('#5A5448', .1)
    def stone(P, c, g=.12): b.add(P, [(0, 1, 2, 3)], [dk((c, g), .22)] * 2 + [(c, g)] * 2)
    bk = xs[::2] + xs[-1:]; b.loft([[Vector((x, bow_(x) + .02, -.12)) for x in bk], [Vector((x, bow_(x) + .02, zt - .03)) for x in bk]], [MO, MO], closed=False)
    for x0, x1 in zip(xs, xs[1:]):
        for zz0, zz1, wet, o in ((-.10, .25, .55, .06), (.27, .50, .12, .03)): j = R.uniform(-.02, .03); stone([Vector((x0 + .014, bow_(x0) - o - j, zz0)), Vector((x1 - .014, bow_(x1) - o - j, zz0)), Vector((x1 - .014, bow_(x1) - o + .03, zz1)), Vector((x0 + .014, bow_(x0) - o + .03, zz1))], mix(R.choice(ST_), '#4A5A48', wet), .15 + wet * .5)
        c = R.choice(ST_); h = zt + R.uniform(-.015, .025); a0, a1 = Vector((x0 + .008, bow_(x0) - .09, h)), Vector((x1 - .008, bow_(x1) - .09, h)); b.add([a0 - Z * .13, a1 - Z * .13, a1, a0, a1 + Y * .28, a0 + Y * .28], [(0, 1, 2, 3), (3, 2, 4, 5)], [dk((c, .1), .35)] * 2 + [lt((c, .1), .25)] * 4)
    SN = '#EACB98'; q = [[Vector((x, bow_(x) + .17, zt - .01)) for x in bk], [Vector((x, -1.10, max(zt + .02, z(x, -1.10) + .02) if abs(x) < 3.3 else zt)) for x in bk]]; b.loft(q, [(SN, .05), (mix(SN, '#A8B860', .4), .05)], closed=False)
    sx = .02
    for i in range(5): y1, zz = y0 - .06 - .15 * i, zt - .02 - .125 * i; w = .40 + .02 * (i % 2); c = (mix('#D6C6AA', '#5C6A54', .16 * i), .12 + .1 * i); b.add([Vector((sx + a * w, y, h)) for y, h in ((y1 + .02, zz), (y1 - .16, zz - .01), (y1 - .16, zz - .15)) for a in (-1, 1)], [(2, 3, 1, 0), (4, 5, 3, 2)], [lt(c, .2)] * 4 + [dk(c, .4)] * 2)
    for s in (-1, 1): x = sx + s * .43; P = [Vector((x, y0 - .06, zt - .02)), Vector((x, y0 - .82, -.06)), Vector((x, y0 - .06, -.06))]; b.add(P, [(0, 2, 1) if s < 0 else (0, 1, 2)], [('#7E7668', .2), ('#46523F', .4), ('#46523F', .4)])
    # the road up, trees, and a string of lanterns along the quay
    RD = pinned([Vector((x, y, 0)) for x, y in ((-.02, -1.36), (-.12, -.80), (-.36, -.20), (-.40, .40), (-.44, .95), (-.62, 1.45), (-.66, 1.85))], 3); rows = []
    for i, p in enumerate(RD): f = (RD[min(len(RD) - 1, i + 1)] - RD[max(0, i - 1)]).normalized(); t = f.cross(Z) * (.19 - .005 * i); h = lambda e: max(z(*(p + t * e + f * q).xy) for q in (-.05, 0, .07)) + .05; m = max(h(-1), h(0), h(1)); rows.append([Vector((*(p - t).xy, (m + h(-1)) / 2)), Vector((*(p + t).xy, (m + h(1)) / 2))])
    b.loft(rows, [('#F2D9A6', .05)] * len(rows), closed=False)
    for x, y, s in ((.55, 1.80, 1.0), (1.08, 1.58, .80)): p = Vector((x, y, z(x, y))); b.tube([p - Z * .1, p + Z * .4 * s], .06 * s, '#7A4A30', seg=3, per=1, caps=(0, 0)); ball(b, p + Vector((.04, 0, .62 * s)), (.38 * s, .34 * s, .38 * s), ('#2F7A48', .1), S=6, K=3, rough=.14, top=('#62B05E', .1))
    tops = [Vector((x, bow_(x) + .30, 1.20)) for x in (-3.35, -1.15, .72, 2.95)]
    for p in tops: b.tube([p - Z * .64, p], [.038, .030], ('#6A4A34', .1), seg=3, per=1, caps=(0, 1))
    def lamplet(g, c, r): g.loft([[c + pol(r, TAU * j / 3 - .52) for j in range(3)]], [('#FFD27A', 0)], c - Z * r * 1.35, c + Z * r * 1.25, ('#FF9A3C', 0), ('#FFF0B4', 0))
    for p, q in zip(tops, tops[1:]):
        L_ = [p.lerp(q, i / 4) - Z * .20 * math.sin(math.pi * i / 4) for i in range(5)]; b.loft([[c - Z * .022 - Y * .004, c + Z * .010] for c in L_][::-1], [('#4A3A30', .1)] * 5, closed=False)
        for i in (1, 2, 3): lamplet(glim, L_[i] - Z * .10, .080)
    coat = ['#F6C032', '#EA4632', '#2FA098', '#A680D6', '#2F6AB8', '#F4903C']; hats = ['#F6C032', '#F6F1E6', '#7A4A30', '#4A3A6A', '#EA5430', '#3E7A44']
    for i, (x, h, s) in enumerate(((-3.0, .52, 1), (-2.25, .44, 1), (-.80, .50, -1), (.70, .40, 1), (1.50, .54, -1), (2.35, .47, 1))):
        p = Vector((x, bow_(x) + .06, zt + .01)); hd = p + Z * h * .78; folk.loft([[p + pol(r, TAU * j / 5 + .3) + Z * zz for j in range(5)] for r, zz in ((.135, 0), (.080, h * .62))], [dk((coat[i], .1), .2), (coat[i], .1)])
        ball(folk, hd, .110, ('#F6B890', .1), S=5, K=3, rough=.03); folk.loft([[hd + Y * .015 + pol(.122, TAU * j / 5) + Z * .035 for j in range(5)]], [dk((hats[i], .1), .1)], None, hd + Z * .16 + Y * .03, cb=lt((hats[i], .1), .1)); hn = p + Vector((s * .21, -.06, h * .92)); folk.tube([p + Vector((s * .05, 0, h * .50)), hn], [.040, .034], (coat[i], .1), seg=3, per=1, caps=(0, 0)); lamplet(fl, hn + Vector((s * .015, -.01, .02)), .066)
    hand(b, *W, lamp, glim, amp=.018, f=1.7)
    parts = {'body': (None, [hill, b.obj()]), 'lanterns': (None, [glim.obj()]), 'lamp': node(LP, lamp), 'folk': node((0, y0 + .06, zt), folk, fl)}; parts.update({f'win{i + 1}': (None, [w.obj()]) for i, w in enumerate(W)}); return A(n, parts, ao=.035)


# ================================================================ homes
@prop('oddCup')
def odd_cup(n):
    """somebody's good teacup, chipped just where you would look out"""
    b = Bag(n); S = 16; W, B, K1 = ('#FFF8EA', .75), ('#2A62B8', .7), ('#D8B48C', .05); IN = [('#F2E4CC', .5), ('#4A3428', .3), ('#2A1C16', .2)]
    out = [(.350, .0), (.315, .085), (.500, .26), (.572, .56), (.588, .715), (.594, .775)]; inn = [(.562, .800), (.530, .755), (.475, .400), (.28, .355)]; chip = {-1: .22, 0: .285, 1: .25, 2: .05, -2: .02}
    def mod(a, j, i, r, z):
        q = ((j + S // 2) % S) - S // 2; lim = .80 - chip.get(q, 0); e = .022 if i == 6 else 0
        if z > lim: r = prof_at(out, lim) if i < 6 else prof_at([(.475, .400), (.530, .755), (.562, .80)], lim) + e * .6; z = lim - (.012 if i < 5 else 0) + (.004 if i == 6 else 0)
        return r * (1 + .012 * math.sin(3 * a + 1)), z + .012 * math.sin(a * 2 + .7) * (i > 3)
    raw = lambda c, k=K1: (lambda j, a, i: k if chip.get(((j + S // 2) % S) - S // 2, 0) > .1 else c)
    turn(b, out + inn, [dk(W, .3), dk(W, .1), W, W, W, raw(B, W), raw(B), IN[0], IN[1], IN[2]], S=S, c=(0, 0, 0), sq=(1, 1), mod=mod, a0=-math.pi / 2, top=.36, cb=IN[2])
    for i, v in enumerate(b.V): d = (math.atan2(v.y, v.x) + math.pi / 2 + math.pi) % TAU - math.pi; q = math.copysign(np.interp(abs(d), (0, .393, .785, 1.571, 3.1416), (0, .37, .55, 1.45, 3.1416)), d) - math.pi / 2; h = math.hypot(v.x, v.y); b.V[i] = pol(h, q, v.z)          # the sides of the chip stand steep
    sk = skin(b)
    for a, z, r in ((-1.57, .30, .105), (-.72, .47, .115), (-2.42, .47, .115), (.95, .44, .11), (-3.90, .44, .11)):       # painted with a small brush: five petals each
        h = sk.cast(pol(1.2, a, z), -pol(1, a)); o = on(h[0], h[1], a); stamp(b, o, [(r * (1 if i % 3 else .42) * math.cos(TAU * (i + .5) / 15), r * (1 if i % 3 else .42) * math.sin(TAU * (i + .5) / 15)) for i in range(15)], B, h=.016, w=.007, mid=lt(B, .25)); b.add([o(*p, .017) for p in disc(r * .30, 5)], [(0, 1, 2, 3, 4)], [('#FFC83A', .5)] * 5)
    for a, z in ((-1.13, .30), (-2.01, .30), (-1.80, .52 - .12), (.0, .30)): h = sk.cast(pol(1.2, a, z), -pol(1, a)); stamp(b, on(h[0], h[1]), disc(.030, 4, 1.3), B, h=.012, w=.004)
    b.tube([(.54, .02, .66), (.70, .03, .71), (.80, .03, .56), (.70, .02, .36), (.50, .0, .28)], [.052, .050, .056, .050, .046], lambda t: B if .3 < t < .7 else W, seg=5, per=2, up=(0, 1, 0), flat=.85, caps=(0, 0)); hand(b, amp=.014, s=2)
    return A(n, {'body': (None, [b.obj()]), 'seat': node((0, -.03, .365))})


@prop('oddJar')
def odd_jar(n):
    """a jam jar on its side with a floor of dark sand, plum jam once"""
    b, g = Bag(n), Bag(n + 'x', glass('#BFE6DA')); NOAO.add('~' + n + 'x'); S = 14; zc = .525; GL = '#D6F2E8'; ring_ = lambda r, y, S=S, m=None: [Vector(((r * (m(j) if m else 1)) * math.cos(TAU * j / S), y, zc + r * (m(j) if m else 1) * math.sin(TAU * j / S))) for j in range(S)]
    g.loft([ring_(r, y) for r, y in ((.45, .735), (.505, .69), (.522, .55), (.525, -.36), (.47, -.50), (.425, -.55), (.440, -.60), (.415, -.66))], [('#9CCFC0', .9), ('#B4DED0', .9), (GL, .9), (GL, .9), ('#B4DED0', .9), ('#9CCFC0', .9), (GL, .9), ('#9CCFC0', .9)])
    b.loft([ring_(r, y) for r, y in ((.418, -.655), (.462, -.695), (.448, -.755), (.392, -.745), (.398, -.62))], [('#7DB8A8', .8), ('#C4EADC', .9), ('#EAFBF4', .95), ('#A8D8C8', .9), ('#7DB8A8', .8)])
    # what grew at the bottom of it: a dark film, ragged toward the light
    rag = [.13 * math.sin(TAU * j / S * 2 + .8) + b.R.uniform(-.05, .05) for j in range(S)]; DK = ['#141C1A', '#22302A', '#3A5240']; rr = [Vector((p.x, p.y + rag[j], p.z)) for j, p in enumerate(ring_(.500, .24))]
    b.loft([ring_(.38, .67), ring_(.485, .62), rr][::-1], [(DK[2], .3), (DK[1], .3), (DK[0], .2)], None, Vector((0, .69, zc)), cb=(DK[0], .2)); P = ring_(.482, .635); b.add(P + [Vector((0, .665, zc))], [((j + 1) % len(P), j, len(P)) for j in range(len(P))], [('#5F8C7E', .8)] * len(P) + [('#8DB8A8', .8)]); b.loft([ring_(.478, .60), [p + (Vector((0, p.y, zc)) - p) * .012 for p in rr]], [(DK[0], .2), (DK[2], .3)])
    b.add(ring_(.478, .60) + [Vector((0, .58, zc))], [(j, (j + 1) % S, S) for j in range(S)], [(DK[0], .1)] * S + [('#0E1413', .1)])
    fl_ = lambda y, h: [Vector((c, y, h + d)) for c, d in ((-math.sqrt(.50 ** 2 - (zc - h) ** 2), 0), (0, .02), (math.sqrt(.50 ** 2 - (zc - h) ** 2), 0))]; bed = []
    for y, h in ((-.47, .06), (-.40, .130), (-.05, .165), (.60, .20)): t = fl_(y, h); w = t[2].x; bed.append([Vector((-w * .55, y, zc - math.sqrt(.50 ** 2 - (w * .55) ** 2))), Vector((w * .55, y, zc - math.sqrt(.50 ** 2 - (w * .55) ** 2))), t[2], t[1], t[0]])
    b.loft(bed[::-1], [('#46342A', .3), ('#7A5A40', .2), ('#946E4A', .15), ('#A87E54', .15)], None, Vector((0, -.50, .05)))
    # the label, most of it
    rl = .536; L_ = lambda a, y, d=0: Vector(((rl + d) * math.cos(a), y, zc + (rl + d) * math.sin(a))); As, Ys = (1.05, 1.42, 1.80, 2.18), (-.30, -.02, .30); jag = [[(0, -.03), (.02, .05), (0, -.05), (-.06, .02)], [(.07, 0), (0, 0), (0, 0), (.05, 0)], [(-.02, .05), (0, -.07), (0, .06), (-.12, -.10)]]
    b.loft([[L_(a + jag[i][j][0], y + jag[i][j][1]) for j, a in enumerate(As)] for i, y in enumerate(Ys)][::-1], [[('#F7E8C6', .1), ('#FFF6DE', .1), ('#FFF6DE', .1), ('#E8CFA0', .1)]] * 3, closed=False); o = on(L_(1.62, -.02), (math.cos(1.62), 0, math.sin(1.62)), 0)
    o2 = lambda u, v, w: L_(1.62 - u / rl, v - .01, w); b.add([o2(u, v, .012) for u, v in disc(.105, 7, 1.0)] + [o2(0, 0, .055)], [(j, (j + 1) % 7, 7) for j in range(7)], [('#7A2C78', .5)] * 7 + [('#B45AB0', .6)]); b.add([o2(.0, .08, .02), o2(.13, .13, .035), o2(.03, .17, .02)], [(0, 1, 2)], [('#4E9A42', .3)] * 3)
    for a, y, l, w in ((.62, -.10, .40, .045), (.62, .30, .10, .04)): b.add([L_(a - w, y - l / 2, .002), L_(a + w, y - l / 2 + .03, .002), L_(a + w, y + l / 2, .002), L_(a - w, y + l / 2 - .03, .002)], [(0, 3, 2, 1)], [('#FFFFFF', .95)] * 4)      # a painted glint
    return A(n, {'body': (None, [b.obj(), g.obj()]), 'seat': node((0, -.22, .165))})


@prop('oddTin')
def odd_tin(n):
    """sardines, formerly. The lid is rolled back like a blanket"""
    b = Bag(n); S = 16; sgn = lambda v, e: math.copysign(abs(v) ** e, v); BL, GO, SI = ('#1F78D0', .6), ('#F2C45C', .8), ('#9FB2BC', .8); hw, hd = .655, .47
    O = [(hw * sgn(math.cos(a), .52), hd * sgn(math.sin(a), .52)) for a in [TAU * (j + .5) / S for j in range(S)]]; R_ = lambda k, z: [Vector((x - sgn(x, 0) * k if abs(x) > .01 else x, y - sgn(y, 0) * k, z + .010 * math.sin(3 * x + 2 * y))) for x, y in O]
    b.loft([R_(.02, 0), R_(0, .040)], [dk(GO, .4), GO]); b.loft([R_(0, .040), R_(-.004, .16), R_(0, .285)], [dk(BL, .2), BL, BL]); b.loft([R_(0, .285), R_(-.024, .315), R_(-.012, .355), R_(.030, .345), R_(.050, .06)], [GO, lt(GO, .2), lt(GO, .45), dk(GO, .35), ('#2A2220', .4)], None, Vector((0, 0, .055)), cb=('#3C322C', .4))
    f = on((0, -hd - .004, .16)); stamp(b, f, disc(.30, 9, .34), ('#FFE27A', .5), h=.018, w=.010); F_ = [(-.21, .0), (-.10, -.055), (.06, -.045), (.15, -.012), (.235, -.06), (.215, .0), (.235, .06), (.15, .014), (.06, .05), (-.10, .055)]; cut(b, lambda u, v, w: f(u, v, w + .014), F_, .018, ('#DCE8EE', .7), ('#5A86A8', .5), bev=.012, back=False); b.dome(f(-.145, .012, .032), (0, -1, 0), .016, .010, (BLACK, .9), seg=5, sink=0)
    # the roll: a fat scroll of thin tin on its key, the last of it still holding on at the back
    c = Vector((0, .330, .535)); T_ = 8; ro = lambda j, x: (.165 - .030 * j / T_) * (1 + .03 * math.sin(3 * x + 1)); X_ = (-.575, 0, .58); rg = lambda x, k=1.0: [Vector((x, c.y - k * ro(j, x) * math.cos(TAU * j / T_ - 1.2), c.z + .010 * math.sin(5 * x) - k * ro(j, x) * math.sin(TAU * j / T_ - 1.2))) for j in range(T_)]
    ti = [[((mix('#FFE08A', '#A8742C', .75 * (j in (0, 7)) + .25 * (j in (3, 5)))), .55) for j in range(T_)]] * 3; b.loft([rg(x) for x in X_], ti, closed=True)
    for s, x in ((-1, X_[0]), (1, X_[-1])):
        for k0, k1, c0, c1 in ((1, .72, '#F6D27C', '#5A3C1C'), (.72, 0, '#E8BC60', '#3A2818')): p, q = rg(x + s * .001, k0), rg(x - s * .012 * (k1 > 0), k1); V = p + (q if k1 else [Vector((x, c.y, c.z))]); b.add(V, [((j, (j + 1) % T_, T_ + (j + 1) % T_, T_ + j) if k1 else (j, (j + 1) % T_, T_))[::(1 if s < 0 else -1)] for j in range(T_)], [(c0, .7)] * T_ + [(c1, .4)] * (len(V) - T_))
    b.loft([[Vector((x, .455, .335)) for x in (-.54, 0, .54)], [Vector((x, .492, .46)) for x in (-.56, 0, .56)], [Vector((x, .470, .60)) for x in X_]], [dk(GO, .3), GO, lt(GO, .2)], closed=False); b.loft([[Vector((x, .440, .335)) for x in (-.54, 0, .54)], [Vector((x, .470, .47)) for x in (-.56, 0, .56)]][::-1], [dk(GO, .5), dk(GO, .4)], closed=False)
    b.tube([(-.66, c.y, c.z), (-.58, c.y, c.z)], .038, SI, seg=5, per=1); b.tube([(.58, c.y, c.z), (.70, c.y, c.z)], .036, SI, seg=5, per=1, caps=(0, 0)); q = Vector((.83, c.y - .01, c.z)); b.tube([q + Vector((.135 * math.cos(a), 0, .165 * math.sin(a))) for a in [math.pi + TAU * i / 8 for i in range(9)]], .034, SI, seg=4, per=1, up=(0, 1, 0), caps=(0, 0))
    hand(b, amp=.018, s=4); return A(n, {'body': (None, [b.obj()]), 'seat': node((0, -.12, .062))})


@prop('oddBoot')
def odd_boot(n):
    """one red boot. The other one is still on the child, everyone hopes"""
    b = Bag(n); S = 12; RD, WH, K_ = ('#E0301E', .7), ('#FFF3DC', .3), ('#2A0C0C', .15)
    st = [(0, .10, 0, .365, .275, .385), (0, -.40, 0, .405, .305, .385), (0, -.745, 0, .430, .325, .385), (0, -.785, 0, .460, .360, .385), (0, -.755, 0, .492, .385, .385), (0, -.60, 0, .487, .382, .385), None, (0, -.595, 0, .465, .365, .38), (0, -.15, 0, .430, .350, .36), (.02, .18, .25, .420, .335, .34), (.13, .36, .85, .435, .325, .325), (.36, .43, 1.45, .325, .305, .305), (.64, .43, 1.57, .315, .295, .295), (.86, .42, 1.57, .265, .250, .255), (.965, .415, 1.57, .150, .140, .235)]
    def ring_(s):
        x, y, t, w, h, z = s; u = Vector((-math.cos(t), math.sin(t), 0)); return [Vector((x, y, z)) + u * w * math.cos(TAU * j / S) + Z * h * math.sin(TAU * j / S) for j in range(S)]
    k = st.index(None); b.loft([ring_(s) for s in st[:k]], [K_, ('#5A1410', .2), ('#A8483A', .3), dk(WH, .1), WH, WH], Vector((0, .20, .385)), None, ca=('#160606', .1)); b.loft([ring_(s) for s in st[k + 1:]], [dk(RD, .25), RD, RD, RD, RD, RD, lt(RD, .06), lt(RD, .12)], None, Vector((1.0, .41, .225)))
    for i, v in enumerate(b.V): v.z = max(v.z, .012)
    o = on((.32, .60, .325), (0, 1, 0)); L_ = [(.60, -.10), (.55, .16), (.32, .25), (.05, .20), (-.25, .235), (-.52, .19), (-.655, .02), (-.60, -.17), (-.30, -.27), (.05, -.235), (.32, -.27), (.52, -.23)]; press(b, o, L_, .115, ('#F6E2B4', .2), puff=.01, k=.93); h_ = [(.60, -.10), (.55, .16), (.32, .25), (.18, .20), (.18, -.22), (.32, -.27), (.52, -.23)]; press(b, lambda u, v, w=0: o(u, v, w + .11), h_, .075, ('#D9BC82', .2), puff=.005, k=.92, back=False)
    for s in (-1, 1): b.tube([(s * .30, -.60, .385 + .30), (s * .31, -.80, .385 + .40), (s * .33, -.90, .385 + .30), (s * .33, -.76, .385 + .20)], .030, WH, seg=4, per=1)
    t = on((-.03, -.18, .715), (-.05, .03, 1), .25); stamp(b, t, star2(.20, .085, 5, 1.5), ('#FFD23E', .5), h=.040, w=.010); hand(b, amp=.022, s=1)
    lo = min(v.z for v in b.V); b.V = [Vector(((v.x - .22) * .94, v.y * .94 + .01, v.z - lo)) for v in b.V]; return A(n, {'body': (None, [b.obj()]), 'seat': node((-.207, -.40, .095 - lo))})


# ================================================================ the number on the door
def hoop(b, P, r, col, seg=6, flat=.75, up=(0, -1, 0)):
    """a roll of clay joined end to end, no seam. P goes round once, without repeating the first point"""
    P = [Vector(p) for p in P]; n = len(P); up = Vector(up).normalized(); R_ = []
    for i, p in enumerate(P): t = (P[(i + 1) % n] - P[i - 1]).normalized(); s = t.cross(up).normalized(); R_.append([p + (up * math.cos(TAU * j / seg) * flat + s * math.sin(TAU * j / seg)) * r for j in range(seg)])
    b.loft(R_ + R_[:1], [cg(col)] * (n + 1))


DIG = {'0': [[(.44 * math.cos(a), .50 * math.sin(a)) for a in [math.pi / 2 + TAU * i / 14 for i in range(15)]]], '1': [[(-.34, .24), (.06, .50)], [(.06, .50), (.06, -.50)], [(-.30, -.50), (.42, -.50)]], '2': [[(-.46, .22), (-.28, .46), (.10, .52), (.44, .30), (.30, .0), (-.10, -.26), (-.46, -.50)], [(-.46, -.50), (.48, -.50)]],
       '3': [[(-.44, .36), (-.08, .52), (.36, .40), (.36, .14), (-.02, .03)], [(-.02, .03), (.44, -.08), (.46, -.36), (.06, -.53), (-.46, -.38)]], '4': [[(.10, .50), (-.50, -.16)], [(-.50, -.18), (.52, -.18)], [(.20, .14), (.20, -.52)]], '5': [[(.42, .50), (-.34, .50)], [(-.34, .50), (-.40, .04)], [(-.40, .04), (.02, .15), (.44, -.04), (.42, -.36), (.0, -.53), (-.46, -.38)]],
       '6': [[(.32, .50), (-.10, .36), (-.38, .02), (-.44, -.26), (-.20, -.50), (.18, -.52), (.44, -.28), (.34, .0), (.0, .08), (-.34, -.10)]], '7': [[(-.46, .50), (.46, .50)], [(.46, .50), (.12, .06), (-.10, -.52)]], '8': [[(.33 * math.sin(a), .27 + .24 * math.cos(a)) for a in [TAU * i / 10 for i in range(11)]], [(.43 * math.sin(a), -.24 + .28 * math.cos(a)) for a in [TAU * i / 12 for i in range(13)]]]}
DIG['9'] = [[(-x, -y) for x, y in DIG['6'][0]]]


@prop('doorPlate')
def door_plate(n):
    """blue enamel with a white rim, one chip gone to rust. The digits are rolled clay, pressed on"""
    b = Bag(n); S = 26; at = on((0, 0, .31)); BL, WH = ('#1746A8', .85), ('#FFFBF0', .8); E = lambda d, w: [at((.45 - d) * math.cos(TAU * j / S), (.31 - d) * math.sin(TAU * j / S), w) for j in range(S)]
    b.loft([E(.006, 0), E(0, .030), E(.014, .052), E(.044, .054)], [('#2A3444', .4), dk(WH, .25), WH, WH], at(0, 0, 0), None, ca=('#2A3444', .2)); b.loft([E(.044, .054), E(.054, .040), E(.13, .050)], [dk(BL, .45), BL, BL], None, at(0, 0, .064), cb=lt(BL, .10))
    for s in (-1, 1): q = lift(at, s * .352, .004, .046); stamp(b, q, disc(.034, 8), ('#8E9AA8', .6), h=.012, w=.004); b.add([q(*p, .012) for p in disc(.021, 7)], [tuple(range(7))], [('#0E1016', .2)] * 7)
    q = lift(at, .268, -.192, .052, .5); O = [(-.098, .004), (-.074, -.030), (-.044, -.040), (-.012, -.066), (.030, -.052), (.066, -.046), (.092, -.008), (.074, .022), (.036, .034), (.022, .066), (-.016, .058), (-.040, .036), (-.078, .034)]; stamp(b, q, O, ('#3A2E34', .2), h=.005, w=.003)
    stamp(b, lift(q, .002, -.002), [(x * .86, y * .84) for x, y in O], ('#6A3420', .0), h=.008, w=.006, mid=('#7E4228', .0)); stamp(b, lift(q, -.020, -.008), [(-.030, -.006), (-.002, -.022), (.026, -.008), (.018, .016), (-.012, .014)], ('#8A4A2C', .0), h=.010, w=.009, mid=('#A0603A', .0))
    hand(b, amp=.010, f=3.0)
    parts = {'body': (None, [b.obj()])}
    for fam, x, ds in (('tens', -.138, '012'), ('ones', .138, '0123456789'), ('solo', 0, '123456789')):
        for d in ds:
            g = Bag(f'{n}{fam}{d}', seed=3); NOAO.add(f'~{n}{fam}{d}'); sx, sz = (.185, .285) if fam != 'solo' else (.21, .31)
            for path in DIG[d]:
                P = [at(u * sx, v * sz, .066 - .02 * (abs(u * sx + x) / .3) ** 2) + X * x for u, v in path]; r = .034 if fam != 'solo' else .037
                if (P[0] - P[-1]).length < .003: hoop(g, P[:-1], r, WH)
                else: g.tube(P, r, WH, seg=6, per=1 if len(path) < 3 else 2, up=(0, -1, 0), flat=.75, tip=.75)
            hand(g, amp=.010, f=5, s=int(d)); parts[f'{fam}_{d}'] = node((0, 0, 0), g)
    return A(n, parts, ao=.012)


# ================================================================ things that ride on an animal
@prop('oddEggs')
def odd_eggs(n):
    """a fat clutch, more of it than there is room for"""
    b = Bag(n); R = b.R; ball(b, (0, .01, .05), (.250, .165, .085), ('#C4601C', .5), S=6, K=3)
    for i in range(22):
        c = 1 - 1.10 * i / 21; q = math.sqrt(1 - c * c); a = 2.39996 * i + .3; d = Vector((q * math.cos(a), q * math.sin(a), c)); p = Vector((d.x * .274, d.y * .176 + .01, .060 + d.z * .072)); r = R.uniform(.062, .074); k = R.random(); C = mix('#F28A1E', '#FFB638', k) if k > .25 else '#E8661C'
        b.dome(p - d * r * .15, (d.x, d.y, d.z + .15), r, r * 1.0, (dk(C, .12)[0], .8), seg=7, top=(mix(C, '#FFE9A8', .55), .9), sink=r * .30, mid=(.80, .66), wob=.02)
    lo = min(v.z for v in b.V); b.V = [v - Z * lo for v in b.V]; return A(n, [b.obj()], ao=.012)


@prop('oddLay')
def odd_lay(n):
    """laid one at a time by somebody walking in a spiral and thinking about something else"""
    b = Bag(n); R = b.R; a, Q = .4, []
    while len(Q) < 25: r = .012 + .132 * a / TAU + .012 * math.sin(a * 1.7 + 1); Q.append((Vector((r * math.cos(a), r * math.sin(a) * .96, .010)), a)); a += .122 / max(.09, r)
    c = Vector(((min(p.x for p, _ in Q) + max(p.x for p, _ in Q)) / 2, (min(p.y for p, _ in Q) + max(p.y for p, _ in Q)) / 2, 0)); k = .350 / max((p - c).to_2d().length for p, _ in Q); Q = [(Vector(((p.x - c.x) * k, (p.y - c.y) * k, p.z)), a) for p, a in Q]
    e = lambda a: max(max(p.x * math.cos(a) + p.y * math.sin(a) for p, _ in Q) + .040, .2) + .010 * math.sin(5 * a); b.loft([[pol(e(a) * k, a, h) for a in [TAU * j / 12 for j in range(12)]] for k, h in ((1.0, .0), (.93, .014))], [('#C2A860', .5), ('#D8C27A', .6)], None, (0, 0, .018))
    for p, a in Q:
        w = R.uniform(.054, .064); u, v, nn = frame(Z, a + 1.57 + R.uniform(-.35, .35)); c = R.choice(['#FFF0A8', '#FFE98C', '#FFF6C4', '#F8DC7C'])
        rr = lambda k, z: [p + (u * math.cos(TAU * j / 6) * 1.0 + v * math.sin(TAU * j / 6) * .86) * w * k + Z * z for j in range(6)]; b.loft([rr(1, 0), rr(.78, .056)], [dk((c, .6), .28), (c, .7)], None, p + Z * .082, cb=('#FFFBE4', .8))
    return A(n, [b.obj()], ao=.010)


@prop('oddWeed')
def odd_weed(n):
    """a tuft that took root on somebody"""
    b, f = Bag(n), Bag(n + 'f'); b.dome((0, 0, .0), Z, .095, .055, ('#6A4A26', .3), seg=7, sink=.02)
    for a, h, w, bend, cs in ((-1.9, .60, .060, 1.0, ['#2E6A26', '#58A636', '#A6D850']), (.35, .52, .056, -1.05, ['#5E3416', '#A8642A', '#E0A048']), (2.75, .46, .052, 1.15, ['#3A7228', '#6CB43C', '#B8E060']), (-.75, .34, .046, 1.3, ['#6A3A18', '#B87430', '#EAB058'])):
        p = pol(.030, a, .015); d = pol(1, a); P, t, m = [p], .12, 8; W = [w * .72]
        for i in range(m): q = i / (m - 1); t += .10 + .85 * q * q * abs(bend); st = h * 1.55 / m * (1 - .50 * q); p = p + (Z * math.cos(t) + d * math.sin(t)) * st; P.append(p); W.append(w * (1.0 + .30 * math.sin(q * 5) * (q < .7) - .45 * q * q))
        f.tube(P, W, grad(cs, .45), seg=5, per=1, flat=.42, up=d, tip=.9, caps=(0, 1))
    k = .55 / max(v.z for v in f.V); f.V = [Vector((v.x, v.y, v.z * k)) for v in f.V]; return A(n, {'body': (None, [b.obj()]), 'frond': node((0, 0, .02), f)}, ao=.015)


@prop('oddBarnacles')
def odd_barnacles(n):
    """five who like the view"""
    b = Bag(n)
    for x, y, r in ((-.095, -.03, .118), (.095, .03, .100), (.03, -.115, .072), (.0, .125, .066), (.158, -.085, .050)): acorn(b, (x, y, .005), (x * 1.3, y * 1.3, 1), r, ('#FFF3E0', '#F4D9CC', '#F0E2C4')[int(r * 500) % 3], '#4A2434', seg=9)
    x0, x1 = min(v.x for v in b.V), max(v.x for v in b.V); k = .42 / (x1 - x0); lo = min(v.z for v in b.V) + .012; b.V = [Vector(((v.x - (x0 + x1) / 2) * k, v.y * k, max(0, (v.z - lo) * k * 1.12))) for v in b.V]; return A(n, [b.obj()], ao=.012)


@prop('oddThimble')
def odd_thimble(n):
    """brass, dented, a good fit"""
    b = Bag(n); S = 14; G, D = ('#E0B038', .95), ('#8A5A1A', .4); prof = [(.100, .10), (.128, .0), (.158, .004), (.160, .035), (.142, .050), (.136, .16), (.124, .262), (.088, .322)]
    def mod(a, j, i, r, z): k = max(0, math.cos(a + 1.1)) ** 3 * sm(.02, .16, z) * (1 - sm(.18, .33, z)) * (i > 3); return r * (1 - .20 * k), z - .02 * max(0, math.cos(a - 2.2)) * (i > 5)
    turn(b, prof, [('#2A1810', .2), D, lt(G, .2), G, dk(G, .3), G, G, lt(G, .15)], S=S, c=(0, 0, 0), sq=(1, 1), mod=mod, bot=.11, top=.336, ca=('#1E120C', .1), cb=lt(G, .3)); sk = skin(b)
    for row, (z, k) in enumerate(((.095, 12), (.150, 12), (.205, 11), (.258, 9))):
        for i in range(k): a = TAU * (i + .5 * (row % 2)) / k; h = sk.cast(pol(.5, a, z), -pol(1, a)); o = on(h[0], h[1]); b.add([o(*p, .003) for p in disc(.0140, 5, 1, .85)], [(0, 1, 2, 3, 4)], [D] * 5)
    for i in range(6): a = TAU * i / 6; h = sk.cast(pol(.050, a, 1), -Z); o = on(h[0], h[1]); b.add([o(*p, .003) for p in disc(.0125, 5)], [(0, 1, 2, 3, 4)], [D] * 5)
    return A(n, [b.obj()], ao=.012)


@prop('oddZ')
def odd_z(n):
    """the noise a sleeping animal makes"""
    b = Bag(n); at = on((0, .035, .17)); O = [(-.135, .165), (.0, .172), (.135, .160), (.142, .070), (.045, -.030), (-.022, -.082), (.060, -.078), (.140, -.085), (.138, -.168), (.0, -.170), (-.140, -.162), (-.146, -.075), (-.050, .022), (.020, .080), (-.060, .078), (-.138, .080)]
    cut(b, at, O, .085, ('#FFF6DE', .35), ('#D6AC74', .3), bev=.020); lo = min(v.z for v in b.V); b.V = [v - Z * lo for v in b.V]; hand(b, amp=.012, f=5); return A(n, [b.obj()], ao=.012)


# ================================================================ met at sea
GREY = ['#8C9AA8', '#A8B4C0', '#76848F']
def lids(b, p, r, d, col=INK, w=.3):
    """an eye that is shut: one curved line"""
    p, d = Vector(p), Vector(d).normalized(); u, v, _ = frame(d); b.tube([p + u * r * math.cos(a) + v * r * .6 * math.sin(a) + d * r * .35 * (1 + math.sin(a)) * -.4 for a in (math.pi, math.pi * 1.25, math.pi * 1.5, math.pi * 1.75, TAU)], r * w, (col, .4), seg=4, per=1, up=d)


@prop('seaGannet')
def sea_gannet(n):
    """one of several, falling out of the sky on purpose. Gliding here; the game folds it"""
    b = Bag(n); W, YL = '#FBF8F0', '#F4C25A'
    def body(i, a): t = i / 9; return (mix(W, '#CFD6DC', .5 * max(0, -math.sin(a)) * (t < .7)) if t < .62 else mix(W, YL, sm(.60, .80, t)), .2)
    limb(b, [((0, .46, .150), .030, .014), ((0, .34, .150), .058, .034), ((0, .20, .150), .095, .078), ((0, .04, .150), .122, .110), ((0, -.10, .152), .122, .114), ((0, -.22, .158), .096, .092), ((0, -.31, .165), .074, .076), ((0, -.39, .172), .082, .082), ((0, -.455, .172), .072, .070), ((0, -.505, .166), .040, .042)], body, S=12)
    b.loft([[Vector((x, .33 + .02, .150 + z)) for x, z in ((-.062, 0), (0, .024), (.062, 0), (0, -.016))][::-1], [Vector((x, .47, .150 + z)) for x, z in ((-.050, 0), (0, .018), (.050, 0), (0, -.012))][::-1]][::-1], [(W, .2), (W, .2)], Vector((0, .66, .150)), None, ca=('#C4CCD4', .2))
    b.tube([(0, -.49, .166), (0, -.58, .158), (0, -.665, .142)], [.036, .026, .010], lambda t: (mix('#C4D8E6', '#8CA4B8', t), .6), seg=6, per=1, tip=.8); b.tube([(0, -.485, .148), (0, -.60, .146)], [.030, .012], ('#2A2C38', .4), seg=4, per=1)
    for s in (-1, 1): p = Vector((s * .066, -.435, .196)); b.dome(p, (s, -.35, .35), .030, .010, ('#4FA8E0', .7), seg=7, sink=.01); look(b, p + Vector((s * .010, -.003, .003)), .017, (s, -.4, .3), S=6); b.tube([(s * .045, -.495, .186), (s * .070, -.440, .162), (s * .066, -.400, .150)], [.007, .010, .005], ('#2A2C38', .4), seg=3, per=1)
    parts = {}
    for nm, s in (('wingL', -1), ('wingR', 1)):
        w = Bag(n + nm); st = [(.07, -.02, .115, .034, .0), (.17, -.045, .118, .030, .028), (.29, -.075, .108, .024, .048), (.40, -.085, .092, .019, .052), (.50, -.050, .076, .015, .044)]; tp = [(.50, -.050, .078, .016, .044), (.60, -.002, .058, .012, .030), (.68, .046, .040, .009, .016), (.735, .086, .022, .007, .004)]
        sec = ((-1.0, .0), (-.72, .85), (-.10, 1.0), (.55, .45), (1.0, .0), (.35, -.55), (-.60, -.70))
        def rings(L): return [[Vector((s * x, yc + u * c, .190 + z + t * v)) for u, v in (sec if s < 0 else sec[::-1])] for x, yc, c, t, z in L]
        col = lambda i, u, v: (mix(W, '#C8D2DA', .55 * (v < 0) + .30 * (u > .9)), .15); sc = sec if s < 0 else sec[::-1]
        w.loft(rings(st), [[col(i, *q) for q in sc] for i in range(len(st))], Vector((s * .03, -.02, .190))); w.loft(rings(tp), [('#2A2830', .3)] * 4, None, Vector((s * .765, .115, .186)))
        for i, (x, y, l) in enumerate(((.55, .045, .060), (.61, .065, .062), (.67, .085, .060))): w.tube([(s * x, y - .03, .222 - .012 * i), (s * (x + .030), y + l, .214 - .014 * i)], [.022, .012], ('#1E1C24', .3), seg=4, per=1, flat=.5, caps=(0, 1))
        parts[nm] = node((s * .085, -.02, .190), w)
    return A(n, {'body': (None, [b.obj()]), **parts}, ao=.02)


@prop('seaDoorGull')
def sea_door_gull(n):
    """number nought, gone to sea. Somebody has already moved in"""
    b, g = Bag(n), Bag(n + 'g'); B1, B2, B3 = ('#2F86D4', .35), ('#1F64AE', .35), ('#4A9CE4', .3); L, Wd = 1.30, .60; at = lambda u, v, w=0: Vector((u, v, w))
    press(b, lambda u, v, w=0: at(u, v, w - .07), soft([(-Wd, -L), (0, -L - .015), (Wd, -L), (Wd + .012, 0), (Wd, L), (0, L + .012), (-Wd, L), (-Wd - .012, 0)], 1), .135, B2, puff=.0, k=.95, back=False)
    bar = lambda x0, x1, y0, y1, c=B1: press(b, lambda u, v, w=0: at(u, v, w + .055), [(x0, y0), ((x0 + x1) / 2, y0 + b.R.uniform(-.012, .012)), (x1, y0), (x1 + b.R.uniform(-.01, .01), (y0 + y1) / 2), (x1, y1), ((x0 + x1) / 2, y1 + b.R.uniform(-.012, .012)), (x0, y1), (x0 + b.R.uniform(-.01, .01), (y0 + y1) / 2)], .070, c, puff=.014, k=.80 if min(x1 - x0, y1 - y0) > .3 else .88, back=False)
    bar(-Wd, -.405, -L, L); bar(.405, Wd, -L, L); bar(-.41, .41, L - .20, L); bar(-.41, .41, -.36, -.02); bar(-.41, .41, -L, -L + .24); bar(-.085, .085, -.03, L - .19); bar(-.085, .085, -L + .22, -.35)
    for x in (-.245, .245):
        for y0, y1 in ((.05, L - .27), (-L + .31, -.43)): press(b, lambda u, v, w=0: at(u, v, w + .058), [(x - .115, y0), (x + .115, y0), (x + .115, y1), (x - .115, y1)], .030, B3, puff=.030, k=.70, back=False)
    BR = ('#F2BE4A', .75); q = lambda u, v, w=0: at(u, v - .275, w + .130); press(b, q, [(-.19, -.045), (0, -.052), (.19, -.045), (.20, 0), (.19, .045), (0, .052), (-.19, .045), (-.20, 0)], .026, BR, puff=.006, back=False); b.add([q(u, v, .036) for u, v in ((-.135, -.017), (.135, -.017), (.135, .017), (-.135, .017))], [(0, 1, 2, 3)], [('#1E1A1C', .2)] * 4)
    b.tube([at(.088 * math.cos(a), -.110 + .108 * math.sin(a), .155) for a in [TAU * i / 10 for i in range(11)]], .029, BR, seg=6, per=1, caps=(0, 0)); ball(b, (.50, -.20, .185), (.060, .060, .055), BR, S=8, K=4, rough=.02); b.dome(at(.50, -.20, .125), Z, .075, .022, dk(BR, .2), seg=8, sink=0)
    for y in (.82, -.86): press(b, lambda u, v, w=0: at(u - .575, v + y, w + .120), rect(.085, .24), .022, ('#8A4A2A', .1), puff=.006, back=False)
    for x, y, r in ((.55, -1.16, .070), (.46, -1.22, .050), (.57, -1.03, .044), (-.53, 1.18, .055)): acorn(b, (x, y, .120), (x * .3, y * .2, 1), r, seg=7)
    for P in ([(-.50, -1.20, .13), (-.62, -1.26, .10), (-.74, -1.36, .01), (-.70, -1.56, .0)], [(-.40, -1.24, .13), (-.42, -1.36, .06), (-.40, -1.50, .01), (-.30, -1.66, .0)], [(.58, .55, .12), (.68, .50, .04), (.80, .56, .01), (.90, .70, .0)]): b.tube(P, [.05, .06, .065, .04], grad(['#5E7A24', '#8CA83A', '#B8C45A'], .5), seg=5, per=1, flat=.4, caps=(0, 1))
    # the gull, side on, bill put away under a wing
    m = Vector((.02, .66, .125)); Wt, GR = ('#FFFCF4', .15), ('#93A6B8', .15); limb(g, [((.44, 0, .150), .040, .030), ((.30, 0, .145), .105, .080), ((.12, 0, .140), .170, .135), ((-.08, 0, .145), .200, .158), ((-.24, 0, .155), .175, .155), ((-.35, 0, .175), .105, .110)], lambda i, a: Wt if math.sin(a) > -.5 else dk(Wt, .12), S=12, X_=-Y)
    limb(g, [((.50, 0, .185), .050, .030), ((.36, 0, .200), .115, .066), ((.18, 0, .215), .180, .100), ((-.02, 0, .225), .205, .112), ((-.18, 0, .235), .165, .095), ((-.27, 0, .240), .080, .050)], lambda i, a: lt(GR, .25) if abs(math.sin(a) - .1) < .3 else GR, S=12, X_=-Y)
    for s in (-1, 1): g.tube([(.34, s * .070, .225), (.52, s * .034, .205), (.70, s * -.020, .200 + .01 * s)], [.050, .042, .014], lambda t: ('#26242C', .3) if t < .8 else ('#FFFCF4', .2), seg=5, per=2, flat=.5, caps=(0, 1)); g.tube([(-.20, s * .150, .245), (.02, s * .200, .215), (.26, s * .135, .195)], [.030, .045, .024], lt(GR, .12), seg=5, per=1, flat=.6, up=(0, s, .3))
    limb(g, [((-.30, -.01, .22), .100, .080), ((-.27, -.02, .33), .092, .080), ((-.17, -.04, .395), .090, .082)], Wt, S=9, X_=-Y); ball(g, (-.10, -.05, .395), (.132, .118, .108), Wt, S=10, K=6, rough=.02); g.tube([(-.005, -.062, .385), (.10, -.070, .352), (.18, -.070, .315)], [.040, .032, .018], ('#F6B73A', .5), seg=6, per=1); g.dome((.12, -.085, .340), (.2, -1, -.1), .014, .008, ('#E2432F', .5), seg=5)
    lids(g, (-.085, -.166, .405), .032, (.05, -1, .25), w=.26); lids(g, (-.085, .066, .405), .032, (.05, 1, .25), w=.26); g.V = [Vector(m) + Euler((0, 0, -.22)).to_matrix() @ (v * 1.08) for v in g.V]
    hand(b, amp=.024, f=1.8, s=3); return A(n, {'body': (None, [b.obj()]), 'gull': node((.02, .66, .135), g)}, ao=.025)


@prop('seaEider')
def sea_eider(n):
    """an eider drake, who has just been told something"""
    b = Bag(n); W, K1, GN, PK = ('#FFFBF0', .2), ('#1E1E26', .35), ('#5CC48A', .2), ('#FFDCC0', .2)
    limb(b, [((0, .410, .150), .030, .022), ((0, .340, .120), .110, .070), ((0, .220, .085), .185, .120), ((0, .060, .070), .228, .140), ((0, -.100, .075), .225, .145), ((0, -.220, .095), .180, .130), ((0, -.290, .115), .110, .090)], lambda i, a: K1 if i < 5 else PK if i == 5 else W, S=12)
    limb(b, [((0, .245, .165), .080, .045), ((0, .130, .175), .150, .072), ((0, -.030, .175), .180, .082), ((0, -.170, .170), .170, .085), ((0, -.275, .150), .110, .075)], lambda i, a: W if i < 3 else (mix('#FFFBF0', '#FFDCC0', .5 * (i - 2)), .2), S=12)
    for s in (-1, 1): b.tube([(s * .115, -.05, .235), (s * .185, .08, .215), (s * .150, .24, .190), (s * .075, .345, .175)], [.036, .048, .034, .014], lambda t: W if t < .45 else K1, seg=5, per=1, flat=.6, up=(s, 0, .6)); b.dome((s * .150, .275, .140), (s, .6, .5), .055, .025, W, seg=6)
    limb(b, [((0, -.185, .19), .105, .100), ((0, -.215, .28), .086, .088), ((0, -.225, .35), .090, .090)], W, S=10); H, k = Vector((0, -.235, .405)), .88; h = lambda x, y, z: H + Vector((x, y, z)) * k; ball(b, H, (.135 * k, .150 * k, .125 * k), W, S=12, K=6, rough=.01)
    for s in (-1, 1): b.dome(h(s * .058, .030, .072), (s * .55, .1, 1), .078, .036, K1, seg=9, sink=.04, sq=(1.0, 1.25), spin=0, wob=.05); b.dome(h(s * .088, .082, .034), (s * 1, .8, .5), .066, .034, GN, seg=8, sink=.04)
    for x, l in ((-.030, .075), (.004, .105), (.036, .070)): b.tube([h(x, .06, .10), h(x * 1.6, .075, .10 + l * .7), h(x * 2.6 + .01, .105, .10 + l * 1.25)], [.020, .017, .006], K1, seg=4, per=1)          # every feather on end
    b.tube([h(0, .100, .095), h(0, .148, .050), h(0, .155, -.03)], [.016, .022, .014], W, seg=5, per=1); BI = ('#C4C65A', .45)
    b.tube([h(0, -.110, .030), h(0, -.195, .022), h(0, -.280, .030)], [.062 * k, .052 * k, .036 * k], BI, seg=8, per=1, flat=.55, tip=.7); b.tube([h(0, -.110, -.050), h(0, -.180, -.100), h(0, -.235, -.135)], [.050 * k, .044 * k, .030 * k], dk(BI, .15), seg=7, per=1, flat=.42, tip=.7); ball(b, h(0, -.130, -.030), (.044, .050, .046), ('#8A2A34', .5), S=7, K=4); b.dome(h(0, -.285, .046), (0, -.3, 1), .015, .008, ('#F2E8C0', .5), seg=5)
    op, sh = Bag(n + 'o'), Bag(n + 's')
    for s in (-1, 1): d = Vector((s * .50, -1, .62)).normalized(); p = h(s * .088, -.082, .070); ball(op, p, .054, ('#FFFFFF', .9), S=10, K=6, rough=0, axis=d); q = p + d * .049; op.dome(q, d, .017, .009, (BLACK, 1), seg=7, sink=.006, wob=0); op.dome(q + Vector((-.006 * s, -.002, .011)), d, .0055, .011, ('#FFFFFF', .95), seg=4, sink=0); ball(sh, p, .046, W, S=9, K=5, rough=0, axis=d); lids(sh, p + d * .040, .034, d, w=.24)
    for bg in (b, op, sh): bg.V = [v * .865 for v in bg.V]
    return A(n, {'body': (None, [b.obj()]), 'eyes_open': node((0, 0, 0), op), 'eyes_shut': node((0, 0, 0), sh)}, ao=.02)


@prop('seaBuoy')
def sea_buoy(n):
    """a bell buoy: a cage, a green bell, a skirt of weed"""
    b, g = Bag(n), Bag(n + 'b'); RD, WH, IR = ('#EA3E2A', .45), ('#FFF8EA', .4), ('#C8321F', .4); S = 14; dent = lambda a, j, i, r, z: (r * (1 + .018 * math.sin(a * 3 + i)), z + .012 * math.sin(a * 2 + 1)); kw = dict(S=S, c=(0, 0, 0), sq=(1, 1), mod=dent)
    turn(b, [(.60, -.14), (.76, .02), (.80, .16)], [dk(RD, .5), dk(RD, .3), RD], **kw); turn(b, [(.80, .16), (.81, .30)], [WH, WH], **kw); turn(b, [(.81, .30), (.78, .46), (.66, .55), (.60, .54), (.54, .50)], [RD, RD, lt(RD, .15), dk(RD, .2), dk(RD, .4)], top=.50, cb=dk(RD, .35), **kw)
    for i in range(7): a = TAU * (i + .3) / 7; b.dome(pol(.70, a, .525), (math.cos(a) * .5, math.sin(a) * .5, 1), .034, .024, ('#F2C45C', .6), seg=5)
    legs = [math.pi / 4 + math.pi / 2 * i for i in range(4)]
    for a in legs: b.tube([pol(.52, a, .48), pol(.46, a, .92), pol(.34, a, 1.52), pol(.20, a, 1.90)], [.060, .052, .048, .050], lambda t: WH if .30 < t < .62 else RD, seg=6, per=2, caps=(0, 0))
    for r, h, w, c in ((.475, .86, .036, WH), (.345, 1.52, .036, RD)): b.tube([pol(r * (1.0), a, h) for a in [TAU * i / 12 for i in range(13)]], w, c, seg=5, per=1, caps=(0, 0))
    turn(b, [(.14, 1.84), (.27, 1.87), (.29, 1.92), (.16, 2.02), (.07, 2.08)], [dk(RD, .4), RD, RD, lt(RD, .1), RD], S=10, c=(0, 0, 0), sq=(1, 1), bot=1.85, top=2.10, ca=dk(RD, .5)); ball(b, (.0, .0, 2.24), (.150, .150, .145), WH, S=10, K=6, rough=.02)
    GN = ('#3FAE82', .55); turn(g, [(.19, 1.02), (.27, .98), (.285, 1.02), (.235, 1.14), (.195, 1.34), (.155, 1.48), (.07, 1.55)], [('#153A2C', .2), dk(GN, .25), lt(GN, .25), GN, GN, lt(GN, .2), GN], S=12, c=(0, 0, 0), sq=(1, 1), top=1.57, bot=1.20, ca=('#0E241C', .1)); g.tube([pol(.262, a, 1.075) for a in [TAU * i / 12 for i in range(13)]], .017, ('#F2C45C', .6), seg=4, per=1, caps=(0, 0)); g.tube([(0, 0, 1.54), (0, 0, 1.68), (0, 0, 1.86)], [.040, .030, .030], ('#6A5040', .3), seg=5, per=1); ball(g, (0, 0, .97), .070, ('#8A6A3A', .5), S=7, K=4); g.tube([(0, 0, 1.2), (0, 0, 1.0)], .022, ('#6A5040', .3), seg=4, per=1)
    for i in range(17):
        a = TAU * (i + b.R.uniform(-.3, .3)) / 17; l = b.R.uniform(.16, .34); d = pol(1, a); t = Vector((-d.y, d.x, 0)) * b.R.uniform(-.14, .14); cs = (['#3A6A22', '#6AA036', '#A8CC50'], ['#5E4A18', '#947A2A', '#C8AA48'], ['#2A5A34', '#4A9058', '#8CC878'])[i % 3]; b.tube([d * .80 + Z * b.R.uniform(.08, .20), d * .845 + Z * .05 + t * .3, d * (.86 + l * .5) + Z * .0 + t, d * (.86 + l) + t * 1.7 - Z * .015], [.056, .072, .068, .036], grad(cs, .5), seg=4, per=1, flat=.4, up=d + Z * .8, caps=(0, 1))
    for a, h in ((-1.2, .20), (-.95, .26), (-2.3, .22), (.4, .22), (2.4, .20)): acorn(b, pol(.80, a, h), pol(1, a), .052, seg=6)
    hand(b, amp=.020, f=1.6, s=2); return A(n, {'body': (None, [b.obj()]), 'bell': node((0, 0, 1.86), g)}, ao=.03)


@prop('seaFloe')
def sea_floe(n):
    """a slab of ice with one careful owner"""
    k = Clay(n + 'k', 5, warp=.07, wf=.9, k=.10); k.slab((-.05, .05, .08), (2.75, 2.0, .80), '#DDF2FA', (0, .02, .06), rnd=.26); k.slab((.80, .62, .18), (1.30, 1.05, .86), '#E8F7FD', (.03, -.04, -.35), rnd=.26); k.slab((-1.0, -.42, .02), (1.0, 1.0, .70), '#CDEAF6', (0, .05, .5), rnd=.26); k.slab((.62, -.75, .0), (1.1, .62, .62), '#D6EEF8', (0, 0, -.2), rnd=.26); k.slab((1.05, .84, .50), (.70, .60, .50), '#F2FBFF', (.10, .16, .3), rnd=.24)
    k.score((-1.45, .35, .3), (-.55, .95, .3), .07, .05); k.score((.05, -1.0, .25), (.35, -.45, .3), .06, .05); k.ball((-.10, -1.18, .25), (.30, .26, .5), None, k=.10, sub=True)
    def ice(P, N, C, G, K_):
        up = ns(.45, .85, N[:, 2]); C = cmix(C, '#7CC6E6', (1 - up) * .85); C = cmix(C, '#F8FDFF', up * .75); C = cmix(C, '#2F8CC0', ns(.30, .02, P[:, 2]) * (1 - up)); C = cmix(C, '#1F6A9C', ns(.02, -.12, P[:, 2])); C = cmix(C, '#A8DCF2', ns(.05, .5, pn(P, 1.5, 4)) * up * .55); C = cmix(C, '#5AB0DA', ns(-.02, -.3, K_) * .6); return C, G * 0 + .25 + .4 * (1 - up)
    ic = k.skin(620, .055, ice, floor=-.20, lump=.035, lf=1.6, fine=.008); top = Skin(ic).down(-.15, .05)[0].z
    s, h = Bag(n + 's'), Bag(n + 'h'); G1, G2, SP = '#94A2B0', '#DCE2E4', '#5A6876'
    fur = lambda i, a: (mix(mix(G1, G2, sm(.15, -.75, math.sin(a))), SP, .55 * (nz((i * 1.7, math.cos(a) * 2, math.sin(a) * 2), 1.3, 2) > .12) * (math.sin(a) > -.1)), .45)
    limb(s, [((.90, .16, .30), .060, .055), ((.76, .12, .215), .120, .100), ((.52, .06, .200), .220, .185), ((.24, .0, .245), .310, .240), ((-.06, -.02, .265), .345, .262), ((-.34, -.02, .270), .300, .255), ((-.55, -.04, .310), .225, .215)], fur, S=14, X_=-Y); s.R.seed(3)
    for q in (-1, 1): s.tube([(.86, .15 + q * .02, .28), (1.00, .16 + q * .12, .37), (1.12, .16 + q * .21, .43)], [.050, .080, .050], (SP, .45), seg=6, per=1, flat=.42, tip=.7, caps=(0, 1)); s.tube([(-.36, q * .24 - .03, .17), (-.42, q * .38 - .05, .07), (-.30, q * .50 - .06, .035)], [.095, .085, .050], (mix(G1, SP, .45), .45), seg=7, per=1, flat=.5, caps=(0, 1))
    sk = skin(s)
    for x, y, r in ((.45, -.10, .050), (.28, -.18, .062), (.12, -.06, .070), (-.05, -.22, .052), (-.18, -.08, .060), (.38, .06, .056), (.02, .12, .060), (.60, -.02, .042), (-.30, -.20, .040), (.20, -.27, .038)): q = sk.cast((x, y, 2), (0, 0, -1)); o = on(q[0], q[1], x * 9); stamp(s, o, disc(r * .8, 6, .2, .8), (SP, .4), h=.020, w=.012)
    neck = Vector((-.55, -.05, .33)); limb(h, [((-.46, -.03, .31), .200, .185), ((-.62, -.10, .400), .190, .180)], lambda i, a: (mix(G1, G2, sm(.1, -.8, math.sin(a))), .45), S=12, X_=-Y); H = Vector((-.66, -.15, .475)); ball(h, H, (.205, .200, .180), (G1, .45), S=12, K=7, rough=.02, top=(mix(G1, SP, .35), .45))
    for q in (-1, 1): ball(h, H + Vector((q * .055, -.175, -.050)), (.078, .070, .062), (G2, .45), S=8, K=5, rough=.02); [h.dome(H + Vector((q * (.060 + .030 * i), -.236 + .012 * i, -.045 - .018 * (i % 2))), (q * .4, -1, 0), .008, .005, (INK, .3), seg=4, sink=0) for i in range(2)]; [h.tube([H + Vector((q * .085, -.215, -.045 - .02 * i)), H + Vector((q * .185, -.250, -.050 - .035 * i))], [.007, .005], ('#F2F0E6', .3), seg=3, per=1) for i in range(2)]
    h.dome(H + Vector((0, -.226, .008)), (0, -1, .35), .040, .024, ('#24222A', .8), seg=7, sq=(1.15, .8), spin=0); h.tube([H + Vector((-.030, -.236, -.075)), H + Vector((0, -.240, -.088)), H + Vector((.030, -.236, -.075))], .007, ('#3A3640', .3), seg=3, per=1)
    op, sh = Bag(n + 'o'), Bag(n + 'e')
    for q in (-1, 1): p = H + Vector((q * .095, -.158, .046)); look(op, p, .042, (q * .35, -1, .25), S=8); lids(sh, p + Vector((q * .006, -.012, .004)), .040, (q * .45, -1, .3), w=.24)
    for bg in (s, h, op, sh): bg.V = [v + Vector((-.02, .06, top - .03)) for v in bg.V]
    o = Vector((-.02, .06, top - .03)); return Asset(n, {'body': (None, [ic]), 'seal': node((.15, .06, top), s), 'head': node(neck + o, h), 'eyes_open': node(neck + o, op), 'eyes_shut': node(neck + o, sh)}, tris=10 ** 7, ao=.03, parents={'head': 'seal', 'eyes_open': 'head', 'eyes_shut': 'head'})


@prop('seaPuffin')
def sea_puffin(n):
    """a puffin with its mouth full"""
    b = Bag(n); K1, W, GY = ('#23222C', .35), ('#FFFBF2', .2), ('#D8DADF', .2)
    limb(b, [((0, .350, .150), .035, .022), ((0, .270, .125), .100, .070), ((0, .140, .090), .165, .125), ((0, -.010, .080), .195, .150), ((0, -.140, .095), .180, .155), ((0, -.225, .120), .115, .115)], lambda i, a: K1 if math.sin(a) > (-.35 if i < 4 else .35) else W, S=14)
    for s in (-1, 1): b.tube([(s * .130, -.090, .190), (s * .190, .030, .165), (s * .130, .200, .155), (s * .045, .330, .160)], [.040, .055, .040, .014], dk(K1, 0), seg=6, per=1, flat=.55, up=(s, 0, .5)); b.tube([(s * .125, .165, .115), (s * .060, .285, .140)], [.018, .008], W, seg=4, per=1)
    limb(b, [((0, -.130, .20), .115, .110), ((0, -.155, .29), .100, .100)], K1, S=10); H = Vector((0, -.180, .385)); ball(b, H, (.132, .138, .125), K1, S=12, K=6, rough=.01)
    for s in (-1, 1): d = Vector((s * .80, -.60, .06)).normalized(); b.dome(H + d * .094, d, .096, .056, GY, seg=11, sink=.01, wob=.03, top=W, mid=(.86, .70))
    BL, YL, RD = ('#4A6484', .5), ('#FFD65A', .5), ('#F2542C', .55); st = [(-.095, .060, .092, BL), (-.140, .055, .088, BL), (-.146, .056, .089, YL), (-.166, .050, .082, YL), (-.172, .050, .081, RD), (-.225, .036, .060, RD), (-.275, .018, .030, lt(RD, .15))]      # tall, thin and striped
    b.loft([[H + Vector((w * math.cos(TAU * j / 8), y, -.018 - .10 * max(0, -y - .15) + h * math.sin(TAU * j / 8))) for j in range(8)] for y, w, h, c in st], [c for *_, c in st], None, H + Vector((0, -.300, -.040)), cb=RD)
    for s in (-1, 1): b.dome(H + Vector((s * .062, -.092, -.060)), (s, -.6, -.2), .026, .018, ('#FFB02E', .5), seg=6)
    for i in range(6):        # six fish, heads and tails by turns
        s = 1 if i % 2 else -1; y = -.128 - .026 * i; z = -.052 - .004 * i; l = .20 - .012 * i; c = H + Vector((0, y, z)); tl = b.R.uniform(-.10, .02); P = [c + Vector((s * l * .95, -.012, -.070 + tl * .3)), c + Vector((s * l * .55, 0, -.024)), c + Vector((-s * l * .05, 0, .004)), c + Vector((-s * l * .60, .0, -.028)), c + Vector((-s * l * .92, -.01, -.075 + tl * .3))]
        b.tube(P, [.012, .025, .027, .021, .007], lambda t: (mix('#E8F4FA', '#8FB4CC', .5 + .5 * math.sin(t * 6)), .8), seg=6, per=1, up=Z, flat=1.15); e = P[-1]; d = (P[-1] - P[-2]).normalized(); b.add([e - d * .01, e + d * .045 + Z * .028, e + d * .028, e + d * .045 - Z * .028, e + d * .01 + Y * .010, e + d * .01 - Y * .010], [(0, 5, 1), (5, 2, 1), (0, 3, 5), (5, 3, 2), (0, 1, 4), (4, 1, 2), (0, 4, 3), (4, 2, 3)], [('#B8D4E4', .7)] * 6); b.dome(P[0] * .75 + P[1] * .25 + Vector((0, -.016, .006)), (0, -1, .3), .007, .005, (BLACK, .9), seg=4, sink=0)
    op, sh = Bag(n + 'o'), Bag(n + 's')
    for s in (-1, 1): d = (s * .80, -.62, .30); p = H + Vector((s * .112, -.092, .026)); op.dome(p + Vector(d).normalized() * .004, d, .027, .010, ('#F2542C', .5), seg=8, sink=.01, wob=.03); look(op, p + Vector(d).normalized() * .008, .021, d, S=7); op.add([p + Vector((s * .004, -.004, .052)), p + Vector((-s * .012, -.026, .024)), p + Vector((s * .022, .012, .024))], [(0, 1, 2) if s > 0 else (0, 2, 1)], [('#4A6484', .4)] * 3); lids(sh, p + Vector(d).normalized() * .014, .028, d, w=.26)
    for bg in (b, op, sh): bg.V = [v * .84 for v in bg.V]
    return A(n, {'body': (None, [b.obj()]), 'eyes_open': node((0, 0, 0), op), 'eyes_shut': node((0, 0, 0), sh)}, ao=.02)


@prop('seaLightship')
def sea_lightship(n):
    """a very small lightship, bow to +X, and the whole of its crew"""
    b, gl, lp, arm = Bag(n), light(n + 'g', '#FFC868', 1.6), light(n + 'l', '#FFF0B8', 2.6), Bag(n + 'a'); RD, WH, DK_, WD = ('#E63A28', .4), ('#FFF8EA', .3), ('#2B2A34', .3), ('#C99A62', .15)
    st = [(-1.86, .30, .60), (-1.62, .47, .57), (-1.15, .60, .52), (-.50, .67, .48), (.20, .67, .48), (.85, .58, .53), (1.35, .40, .62), (1.70, .20, .72), (1.93, .05, .80)]
    side = lambda x, w, h, s: [(x - .10 * (x > 1.5), s * w * .70, -.10), (x - .04 * (x > 1.5), s * w * .86, .10), (x, s * w * .97, h * .62), (x, s * w * 1.0, h * .66), (x, s * w * 1.03, h * .86), (x, s * w * 1.02, h)]
    for s in (-1, 1):
        R_ = [[Vector(p) for p in side(*q, s)] for q in st]; rr = R_[::-1] if s < 0 else R_; b.loft([r[:3] for r in rr], [[dk(RD, .55), dk(RD, .12), RD]] * 9, closed=False); b.loft([r[2:4] for r in rr], [[RD, WH]] * 9, closed=False); b.loft([r[3:] for r in rr], [[WH, WH, RD]] * 9, closed=False)
        b.loft([[Vector((x, s * w * .92, h * .99)), Vector((x, s * w * .86, h - .18))] for x, w, h in (st[::-1] if s < 0 else st)], [[WH, dk(WH, .3)]] * 9, closed=False)
    x, w, h = st[0]; b.add([Vector((x, -w * .7, -.10)), Vector((x, w * .7, -.10)), Vector((x - .05, w * 1.02, h)), Vector((x - .05, -w * 1.02, h))], [(0, 3, 2, 1)], [dk(RD, .5)] * 2 + [RD] * 2)
    b.loft([[Vector((x, -w * .90, h - .17)), Vector((x, 0, h - .14)), Vector((x, w * .90, h - .17))] for x, w, h in st[::-1]], [dk(WD, .1 * (i % 2)) for i in range(9)], closed=False)
    rail = [Vector((x, -w * .98, h + .015)) for x, w, h in st] + [Vector((x, w * .98, h + .015)) for x, w, h in st[::-1]]; b.tube(rail + rail[:1], .044, WH, seg=4, per=1, caps=(0, 0))
    # house, lamps in its windows, a chimney with ideas
    hs = lambda k, z, dx=0: [Vector((-.72 + dx + x * k, y * k, z)) for x, y in ((.40, -.30), (.46, -.22), (.46, .22), (.40, .30), (-.40, .30), (-.46, .22), (-.46, -.22), (-.40, -.30))]
    b.loft([hs(1.0, .32), hs(.94, .92)], [dk(WH, .15), WH]); b.loft([hs(1.04, .90), hs(1.16, .94), hs(1.12, 1.01), hs(.6, 1.06)], [dk(RD, .4), RD, RD, lt(RD, .1)], None, Vector((-.72, 0, 1.07)))
    for x in (-.93, -.52): o = on((x, -.295, .66), (0, -1, .08)); portal(b, gl, o, .088, ('#F2BE4A', .6), S=8)
    portal(b, gl, on((-.275, .0, .66), (1, 0, .08)), .085, ('#F2BE4A', .6), S=8); b.tube([(-1.02, .10, .98), (-1.03, .10, 1.22), (-1.05, .10, 1.36)], [.075, .070, .085], DK_, seg=7, per=1, tip=.2); b.tube([(-1.03, .10, 1.24), (-1.035, .10, 1.29)], .080, RD, seg=7, per=1, caps=(0, 0))
    # the mast: three legs, two hoops, and the light
    MX = .42; top = Vector((MX, .08, 1.98)); legs = [Vector((MX + .22 * math.cos(a), .08 + .22 * math.sin(a), .30)) for a in (-.6, 1.5, 3.7)]
    for q in legs: e = top + (q - top) * .24; b.tube([q, q.lerp(e, .5) + (q - Vector((MX, .08, .3))) * .03, e], [.044, .038, .036], WH, seg=5, per=2, caps=(0, 0))
    for t, c in ((.30, RD), (.62, RD)): P = [q.lerp(top + (q - top) * .24, t) for q in legs]; [b.tube([p, q], .024, c, seg=4, per=1, caps=(0, 0)) for p, q in zip(P, P[1:] + P[:1])]
    T0 = Vector((MX, .08, 0)); turned(b, [(.10, 1.60), (.25, 1.66), (.26, 1.72), (.17, 1.73)], [dk(RD, .4), RD, RD, dk(RD, .2)], S=10, p=T0, z=1.73); turned(b, [(.22, 2.08), (.20, 2.14), (.08, 2.27)], [dk(RD, .4), RD, lt(RD, .1)], S=10, p=T0, z=2.31); ball(b, T0 + Z * 2.36, .052, ('#F2BE4A', .6), S=6, K=4)
    turned(lp, [(.150, 1.73), (.195, 1.82), (.200, 1.96), (.160, 2.10)], [('#FFC45A', 0), ('#FFF6D0', 0), ('#FFFBE4', 0), ('#FFC45A', 0)], S=9, p=T0); [b.tube([T0 + pol(.205, a, 1.71), T0 + pol(.215, a, 1.90), T0 + pol(.200, a, 2.10)], .017, DK_, seg=3, per=1, caps=(0, 0)) for a in (.2, 1.45, 2.7, 3.95, 5.2)]
    b.tube([(MX, .08, 1.62), (1.05, .02, 1.12), (1.80, 0, .82)], .012, DK_, seg=3, per=2); b.tube([(MX, .08, 1.62), (-.6, .06, 1.20), (-1.75, 0, .66)], .012, DK_, seg=3, per=2)
    for i, c in enumerate(('#F6C032', '#2FA098', '#EA4632', '#FFF4E0', '#A680D6')): t = .16 + .16 * i; p = Vector((MX, .08, 1.62)).lerp(Vector((1.80, 0, .82)), t) - Z * .06 * math.sin(math.pi * t); v = Vector((.055, 0, -.045)); [b.add([p - v, p + v, p - Z * .15 + Y * .004 * e], [(0, 2, 1) if e < 0 else (0, 1, 2)], [(c, .1)] * 3) for e in (-1, 1)]
    # a windlass, a lifebelt, an anchor chain
    b.tube([(1.12, -.20, .52), (1.12, .20, .52)], [.075, .075], WD, seg=7, per=1); ro = on((-.12, -.705, .335), (0, -1, 0)); P = [ro(.125 * math.cos(a), .125 * math.sin(a), .02) for a in [TAU * i / 12 for i in range(13)]]; b.tube(P, .036, lambda t: WH if int(t * 11.9 / 1.5) % 2 else ('#F28A2E', .4), seg=5, per=1, caps=(0, 0))
    b.tube([(1.52, -.33, .50), (1.60, -.35, .30), (1.68, -.38, .04), (1.72, -.40, -.08)], [.034, .028, .028, .028], DK_, seg=5, per=1)
    # the crew: round, in a yellow coat, delighted to see anybody
    C0 = Vector((.42, -.42, .32)); turned(b, [(.20, 0), (.255, .12), (.250, .30), (.165, .46), (.10, .50)], [dk(('#F6C032', .3), .25), ('#F6C032', .3), ('#F6C032', .3), ('#FFD44A', .3), ('#F6C032', .3)], S=11, p=C0, sq=.86); H = C0 + Vector((0, -.02, .635)); SK = ('#F6B48C', .15); ball(b, H, (.165, .155, .155), SK, S=11, K=6, rough=.01)
    ball(b, H + Vector((0, -.075, -.075)), (.135, .100, .090), ('#FFFBF0', .1), S=9, K=5, rough=.08); ball(b, H + Vector((0, -.165, .000)), (.040, .036, .034), ('#F08A72', .2), S=7, K=4); b.dome(H + Vector((0, -.172, -.058)), (0, -1, -.1), .034, .010, ('#7A2A30', .4), seg=6, sq=(1.2, .7), spin=0)
    for s in (-1, 1): look(b, H + Vector((s * .058, -.136, .040)), .020, (s * .2, -1, .2), S=6); b.tube([H + Vector((s * .085, -.130, .080)), H + Vector((s * .040, -.150, .090))], [.014, .017], ('#FFFBF0', .1), seg=4, per=1); ball(b, H + Vector((s * .160, .0, -.005)), (.032, .030, .040), SK, S=6, K=4)
    turned(b, [(.170, .055), (.185, .085), (.155, .150), (.080, .205)], [dk(('#2F6AB8', .1), .3), ('#2F6AB8', .1), ('#3F7ECC', .1), ('#3F7ECC', .1)], S=10, p=H, z=.215); ball(b, H + Z * .235, .042, ('#FFF4E0', .1), S=6, K=4); b.tube([C0 + Vector((-.21, -.03, .36)), C0 + Vector((-.30, -.12, .24)), C0 + Vector((-.24, -.24, .22))], [.075, .070, .062], ('#F6C032', .3), seg=7, per=1); ball(b, C0 + Vector((-.21, -.285, .225)), .058, SK, S=7, K=4)
    for v in (.16, .30): b.dome(C0 + Vector((0, -.222 + .02 * (v > .2), v)), (0, -1, .1), .022, .012, ('#8A4A2A', .5), seg=5)
    S0 = C0 + Vector((.19, -.03, .37)); arm.tube([S0, S0 + Vector((.15, -.06, .10)), S0 + Vector((.17, -.10, .30))], [.078, .070, .058], ('#F6C032', .3), seg=7, per=1); ball(arm, S0 + Vector((.17, -.11, .365)), .060, SK, S=7, K=4); m = S0 + Vector((.185, -.150, .37)); turned(arm, [(.072, .0), (.082, .02), (.084, .165), (.066, .165), (.062, .12)], [dk(('#2FA098', .6), .2), ('#2FA098', .6), ('#46C0B4', .6), ('#EAF6F0', .6), ('#6A3E22', .5)], S=9, p=m, a=0, z=.13); arm.tube([m + Vector((.075, 0, .135)), m + Vector((.145, 0, .115)), m + Vector((.140, 0, .055)), m + Vector((.075, 0, .040))], .018, ('#2FA098', .6), seg=4, per=1, up=(0, 1, 0), caps=(0, 0))
    hand(b, gl, amp=.022, f=1.5, s=5); return A(n, {'body': (None, [b.obj(), gl.obj()]), 'lamp': node(T0 + Z * 1.92, lp), 'arm': node(S0, arm)}, ao=.03)


@prop('seaTail')
def sea_tail(n):
    """the last of a whale, on its way down. The pale side faces you"""
    b, f = Bag(n + 't'), Bag(n); SL_, SD, PA = '#3A6288', '#264460', '#A4C2D4'; lean = .42; X0 = Vector((0, .10, 1.20)); up = Vector((0, math.sin(lean), math.cos(lean))); nn = Vector((0, -math.cos(lean), math.sin(lean)))
    limb(b, [((0, -.10, -.16), .50, .40), ((0, -.10, .02), .46, .37), ((0, -.09, .34), .34, .28), ((0, -.05, .70), .235, .20), ((0, .03, 1.02), .185, .145), ((0, .14, 1.28), .20, .10), ((0, .24, 1.50), .17, .055)], lambda i, a: (mix(SL_, PA, sm(.35, .95, -math.sin(a)) * .8 * (i > 0)) if i else SD, .5), S=14)
    lead = [(.0, -.32), (.28, .02), (.55, .16), (.84, .30), (1.12, .44), (1.36, .62), (1.53, .84), (1.60, 1.06)]; trail = [(.0, .60), (.16, .76), (.42, .90), (.72, .95), (1.00, .98), (1.24, 1.02), (1.43, 1.08), (1.58, 1.12)]; V_ = (0, .16, .5, .84, 1)
    def pt(s, i, v, face): a, c = lead[i], trail[i]; x, t = a[0] + (c[0] - a[0]) * v, a[1] + (c[1] - a[1]) * v; u = i / 7; th = (.095 * (1 - u) + .020) * (math.sin(math.pi * min(1, .12 + v * .80)) ** .6 if 0 < v < 1 else .10); droop = .34 * u * u - .10 * math.sin(math.pi * u); return X0 + X * s * x + up * (t - .16 * u * u) + nn * (droop + face * th + .02 * math.sin(i * 2.1 + v * 3))
    def tone(s, i, v, face):
        if face < 0: return (mix(SL_, SD, .35 * (v in (0, 1))), .5)
        k = sm(.10, .34, .5 - abs(v - .5) + .12 * nz((s * i, v * 4, 1), 1.7, 3)) * (1 - sm(5.0, 6.8, i)); return (mix(SL_, PA, k), .5)
    for s in (-1, 1):
        for face in (1, -1): R_ = [[pt(s, i, v, face) for v in V_] for i in range(8)]; C_ = [[tone(s, i, v, face) for v in V_] for i in range(8)]; o = s * face > 0; b.loft(R_ if not o else R_[::-1], C_ if not o else C_[::-1], closed=False)
        b.loft([[pt(s, i, v, face) for i in range(8)] for face in ((1, -1) if s > 0 else (-1, 1)) for v in (0,)], [(SD, .5)] * 2, closed=False); b.loft([[pt(s, i, 1, face) for i in range(8)] for face in ((-1, 1) if s > 0 else (1, -1))], [(SD, .5)] * 2, closed=False)
    sk = skin(b)
    for x, h, r in ((-.20, .30, .070), (-.10, .20, .052), (-.27, .20, .048), (.22, .52, .056), (.30, .42, .044), (-.05, .78, .044)): q = sk.cast((x, -3, h), (0, 1, 0)); q and acorn(b, q[0], q[1], r, seg=7)
    for s, i, v, r in ((-1, 3, .10, .056), (-1, 4, .12, .048), (1, 5, .12, .054), (1, 4, .06, .044), (1, 6, .22, .042), (-1, 6, .30, .040)): p = pt(s, i, v, 1); q = sk.cast(p + nn * .5, -nn); q and acorn(b, q[0], q[1], r, seg=7)
    hand(b, amp=.030, f=1.3, s=2)
    FO = ('#F4FCFF', .3)          # the water closing round it
    for k, (r, w, h) in enumerate(((.60, .085, .02), (.92, .052, .0))):
        for a0, a1 in (((-2.9, -.5), (-.2, 1.6), (2.0, 3.1)) if k == 0 else ((-2.4, -1.0), (.1, 1.0), (2.3, 3.4))): m = 7 if k == 0 else 5; P = [Vector((r * (1 + .06 * math.sin(3 * a + k)) * math.cos(a), -.08 + r * .84 * (1 + .06 * math.sin(3 * a + k)) * math.sin(a), h)) for a in [a0 + (a1 - a0) * i / m for i in range(m + 1)]]; f.tube(P, [w * (.35 + .75 * math.sin(math.pi * (i + .3) / (m + .6)) + .18 * (i % 2)) for i in range(m + 1)], lambda t: (mix('#F4FCFF', '#BFE4EE', .5 * (int(t * 9) % 2)), .3), seg=5, per=1, flat=.55)
    return A(n, {'body': (None, [f.obj()]), 'tail': node((0, -.08, 0), b)}, ao=.04)


@prop('seaBottle')
def sea_bottle(n):
    """a bottle with something to say"""
    g, b = Bag(n + 'x', glass('#4FB87A')), Bag(n); NOAO.add('~' + n + 'x'); S = 12; G1, G2 = ('#0F6A38', .9), ('#3FB472', .9); w = lambda a, j, i, r, z: (r * (1 + .02 * math.sin(2 * a + i)), z)
    turn(g, [(.080, -.105), (.122, -.075), (.130, .0), (.130, .16), (.112, .225), (.055, .285), (.048, .335)], [G1, G1, G2, G2, G1, G1, G2], S=S, c=(0, 0, 0), sq=(1, 1), bot=-.09, mod=w); turn(b, [(.046, .325), (.066, .335), (.068, .365), (.050, .372)], [dk(G1, .1), ('#2F9A5C', .8), ('#5CC88A', .85), ('#2F9A5C', .8)], S=S, c=(0, 0, 0), sq=(1, 1), top=.372, bot=.325)
    turn(b, [(.040, .368), (.050, .410), (.047, .438)], [('#B07A48', .1), ('#D9A46A', .1), ('#E8BC84', .1)], S=8, c=(0, 0, 0), sq=(1, 1), top=.444)
    i0 = len(b.V); PA_ = '#FFF2D0'; turn(b, [(.050, -.055), (.056, -.05), (.050, .06), (.057, .175), (.044, .178), (.030, .165), (.030, .185), (.014, .182)], [dk(PA_, .25), PA_, PA_, PA_, dk(PA_, .35), dk(PA_, .5), PA_, dk(PA_, .5)], S=9, c=(0, 0, 0), sq=(1, 1), top=.165, bot=-.055); b.tube([pol(.055, a, .055) for a in [TAU * i / 8 for i in range(9)]], .014, ('#EA4632', .3), seg=4, per=1, caps=(0, 0)); o = on((0, -.060, .055)); [b.tube([o(0, 0, .006), o(s * .022, -.028, .010), o(s * .018, -.060, .006)], [.010, .010, .006], ('#EA4632', .3), seg=4, per=1) for s in (-1, 1)]; spin(b, i0, (0, 0, .05), (.06, .20, .3))
    for a, z0, z1, wd in ((-2.05, .02, .16, .10), (-2.0, .185, .215, .08)): r0, r1 = (.133, .133) if z1 < .2 else (.126, .117); b.add([pol(r0, a - wd, z0), pol(r0, a + wd, z0 + .01), pol(r1, a + wd, z1), pol(r1, a - wd, z1 - .01)], [(0, 1, 2, 3)], [('#F4FFF8', .95)] * 4)
    b.tube([pol(.136, a, .012 + .012 * math.sin(3 * a)) for a in [-2.6 + .52 * i for i in range(8)]] + [Vector((.17, .115, -.01)), Vector((.23, .10, -.01)), Vector((.28, .13, -.012))], [.010] + [.017, .022, .018, .022, .017, .022, .020, .026, .022, .010], grad(['#4E8A2A', '#7CB43E', '#A8D050'], .5), seg=4, per=2, flat=.55, tip=.8)
    for a, h, r in ((-.30, .055, .026), (-.02, .085, .019), (-.22, .105, .014)): acorn(b, pol(.130, a, h), pol(1, a), r, '#FFF3E0', '#4A2434', seg=6)
    return A(n, [b.obj(), g.obj()], ao=.012)


if __name__ == '__main__':
    ids = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; bad = [i for i in ids if i not in REG]; assert not bad, bad
    if os.environ.get('SCRATCH'): K.ROOT = os.path.join(K.ROOT, os.environ['SCRATCH'])
    export('xodds' if ids else 'odds', [REG[i](i) for i in (ids or REG)])
