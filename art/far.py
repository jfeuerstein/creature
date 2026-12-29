"""Nether Quay, straight across the bay: twenty-four houses on a steep hill, every window its own node, so that they can come on one at a time.  Pack `far`.
tools/blender.sh art/far.py        -> public/models/far.glb        tools/blender.sh art/far.py keepBook -> the scratch pack xfar

Game units, facing -Y, waterline at z 0.  farQuay .w1 to .w24 the lit panes, .k17 a blanket and .k19 the nailed shutters (they come away with the light), .l three lamps that were always there
keepBook the first logbook, much too full to shut.   farPicture what Miss Tew has been painting
"""
import odds
from odds import *
from deep import bx, done as finish
from year import soft, crab, cloth, stick

REG = {}
def prop(fn): REG[fn.__name__] = fn; return fn
WH, CRM, ROSE, SKYB, SAGE, OCH, PLUMW, MINT, CLAYW, SLATW = '#F6EEDC', '#F2DFB8', '#E9938A', '#8DBCD6', '#A9BF86', '#E9B24A', '#A88AC6', '#8CCDB8', '#D98E62', '#9FB0BE'


def cot(b, g, w, d, h, rise, col, roof, ax='x', dr=None, wins=(), stacks=(), cap=RUST, trim=None, sag=.04, rows=2, n=2, fr=CREAM, dorm=(), top=.95):
    """a small house. dr (x, w, h, colour, turn); wins (x, z, w, h); stacks (x, y, z, h, w, colour); dorm (x, y, z)"""
    walls(b, w, d, h, col, rise * .92, ax, top=top); gabled(b, w, d, h, rise, roof, ax=ax, oe=.07, og=.05, rows=rows + (ax == 'y'), n=n, cap=cap, trim=trim, sag=sag, back=False); f = front(-d / 2)
    if dr: x, dw, dh, c, r = dr; door(b, lift(f(x, 0), 0, 0, 0, r=r), dw, dh, c)
    for x, z, ww, hh in wins: win(b, g, f(x, z), ww, hh, fr)
    for x, y, z, hh, ww, c in stacks: stack(b, (x, y, z), hh, ww, c, lean=(.04 * (1 if x > 0 else -1), 0))
    for x, y, z in dorm: dormer(b, g, x, y, z, col, roof[0], fr)
    return f


def h1(b, g): f = cot(b, g, .92, .62, .50, .40, WH, TE, dr=(-.02, .17, .35, '#2F74B8', 0), wins=((-.30, .26, .17, .18), (.29, .26, .17, .18)), stacks=((.32, .05, .74, .28, .14, '#A8A096'),))
def h2(b, g): cot(b, g, .66, .60, .98, .36, ROSE, DA, dr=(-.14, .16, .35, '#2A7A6C', 0), wins=((.14, .22, .15, .17), (-.15, .66, .14, .17), (.14, .66, .14, .17)), stacks=((-.27, .02, 1.14, .46, .12, '#B9583A'), (.27, .02, 1.14, .46, .12, '#B9583A')), n=1)
def h3(b, g):
    f = cot(b, g, .86, .64, .60, .38, SLATW, SL, wins=((.20, .40, .13, .13),), stacks=((-.28, .02, .84, .34, .13, '#8E8478'),)); b.tube([f(-.36, .58)(0, 0, .04), f(-.36, .30)(0, 0, .05), f(-.36, .06)(0, 0, .05)], .022, '#4C5866', seg=4, per=1)      # a drainpipe, and what it runs into
    turned(b, [(.085, 0), (.10, .10), (.085, .21)], [('#8A5A34', .1), ('#A9713F', .1), ('#8A5A34', .1)], S=7, p=(-.30, -.42, 0), z=.20)
def h4(b, g): cot(b, g, .40, .46, .36, .26, CRM, PL, dr=(-.07, .12, .25, '#D9643A', 0), wins=((.09, .19, .10, .12),), stacks=((.11, .02, .52, .18, .09, '#B9583A'),), n=1, ax='x')
def h5(b, g):
    f = cot(b, g, .86, .72, .62, .46, '#C8604A', SL, ax='y', dr=(-.24, .16, .33, '#2F6B62', 0), wins=((.12, .28, .30, .26),), trim=WH, cap='#33506E'); portal(b, g, f(0, .80), .085, WH, S=7)
    for x, y in ((-.09, -.24), (.09, -.24), (.09, -.06), (-.09, -.06)): b.tube([(x, y, 1.02), (x, y, 1.36)], .020, WH, seg=4, per=1)                                                                                                    # the bell nobody is late for
    turned(b, [(.16, 1.34), (.02, 1.60)], [('#C4603A', .1), ('#EA7E4A', .1)], S=6, p=(0, -.15, 0), z=1.62); turned(b, [(.055, 1.16), (.050, 1.22), (.020, 1.29)], [('#D9A636', .8), ('#F2CB62', .8), ('#D9A636', .8)], S=7, p=(0, -.15, 0), z=1.30)
def h6(b, g):
    f = cot(b, g, .84, .60, .54, .42, MINT, ST, dr=(-.14, .19, .37, '#B23A5A', .20), wins=((.22, .28, .19, .20),), stacks=((.28, .02, .80, .26, .13, '#B9583A'),), cap='#B0843A'); flat(b, f(-.16, .47), .36, .10, .03, '#FFF4DC'); flat(b, f(-.16, .47), .28, .025, .034, '#5A4438')
def h7(b, g):
    f = cot(b, g, .78, .66, .90, .44, '#5E4A3C', DA, ax='y', dr=(0, .28, .36, '#3F5E58', 0), wins=((0, .66, .28, .24),), trim='#A8835A', cap='#7A5A3C')
    for i in range(5): u = -.31 + .155 * i; flat(b, f(u, .45), .012, .84, .012, '#3A2C24')
    b.tube([(0, -.30, 1.16), (0, -.62, 1.18)], .034, '#A8835A', seg=4, per=1); b.tube([(0, -.58, 1.15), (.01, -.58, .92)], .010, '#E2C48C', seg=3, per=1)
    for i in range(6): b.tube([(.42 + .02 * i, -.36 + .02 * i, .50 - .02 * i), (.50, -.40 + .05 * i, .26), (.40 + .07 * i, -.42 + .03 * i, .02)], .014, ('#3F9A8C', '#57B4A2')[i % 2], seg=3, per=1)                                      # a net over the rail
    b.tube([(.36, -.38, .50), (.62, -.26, .48)], .018, '#A8835A', seg=4, per=1); [b.dome((.44 + .06 * i, -.42, .05 + .02 * (i % 2)), Z, .042, .06, ('#EA5430', '#F6C040', '#EA5430')[i], seg=5) for i in range(3)]
def h8(b, g):
    f = cot(b, g, .88, .60, .66, .40, WH, PL, wins=(), dr=(-.32, .15, .34, '#6A4A92', 0), stacks=((.32, .02, .88, .26, .12, '#A8A096'),), cap='#5A3C66'); win(b, g, f(.11, .36), .50, .40, '#6A4A92')
    for s, c in ((-1, 0), (1, 0)): flat(b, f(.11 + s * .085, .36), .016, .40, .037, '#6A4A92')
    flat(b, f(.11, .36), .50, .016, .037, '#6A4A92')
def h9(b, g):
    cot(b, g, 1.02, .60, .36, .22, SKYB, SL, dr=(.10, .16, .30, '#F6C040', 0), wins=((-.24, .20, .20, .14), (.36, .20, .14, .14)), n=2); i0 = len(b.V)                # a boat on the roof, keel up, waiting to be asked
    b.loft([[Vector((x * k, y * (1 - .35 * abs(x) ** 2.6), z)) for x, y in ((-.62, 0), (-.40, -.17), (0, -.20), (.40, -.17), (.62, 0), (.40, .17), (0, .20), (-.40, .17))] for k, z in ((1, 0), (.95, .09))] + [[Vector((x, y, .19)) for x, y in ((-.42, 0), (-.28, -.07), (0, -.09), (.28, -.07), (.42, 0), (.28, .07), (0, .09), (-.28, .07))]], [('#F4F0E2', .2), ('#D8482E', .2), ('#B83A26', .2)], None, Vector((0, 0, .21)), cb=('#8E2C1E', .2)); b.tube([(-.52, 0, .16), (0, 0, .235), (.52, 0, .16)], .022, '#F6EAD2', seg=4, per=1)
    settle((b,), (i0,), (0, -.12, .56), .06, .96, (0, 0))
def h10(b, g):
    f = cot(b, g, .92, .62, .92, .34, OCH, TE, wins=((-.27, .74, .14, .16), (0, .74, .14, .16), (.27, .74, .14, .16)), dr=(.28, .16, .34, '#7A3E28', 0)); win(b, g, f(-.13, .25), .36, .22, '#7A3E28')
    for i in range(6): u = -.42 + .15 * i; b.add([f(u, .54)(0, 0, .02), f(u + .15, .54)(0, 0, .02), f(u + .15, .43)(0, 0, .15), f(u, .43)(0, 0, .15)], [(0, 3, 2, 1)], [(('#EA5430', '#FFF4E0')[i % 2], .1)] * 4)
    turned(b, [(.13, .0), (.12, .8), (.09, 1.30), (.12, 1.34)], [('#A8442A', .1), ('#C2552F', .1), ('#DE6C3C', .1), ('#F08A54', .1)], S=8, p=(.50, .10, 0), z=1.30)
def h11(b, g): cot(b, g, 1.16, .60, .56, .40, '#F2C9A0', PL, dr=(-.03, .16, .33, '#2F8A78', 0), wins=((-.42, .26, .13, .17), (-.22, .26, .13, .17), (.18, .26, .13, .17), (.40, .26, .13, .17)), stacks=((-.40, .02, .80, .24, .12, '#B9583A'),), sag=.22, n=3, dorm=((.26, -.20, .58),))
def h12(b, g):
    f = cot(b, g, .84, .74, .62, .48, '#EFE3C4', SL, ax='y', dr=(0, .20, .36, '#3A5C80', 0), wins=((-.27, .32, .13, .26), (.27, .32, .13, .26)), trim='#3A5C80', cap='#33506E'); flat(b, f(0, .60), .50, .11, .03, '#3A5C80'); flat(b, f(0, .60), .40, .03, .034, '#FFF4DC'); portal(b, g, f(0, .82), .065, '#3A5C80', S=6)
    b.tube([(.02, -.40, 1.10), (.02, -.40, 1.62)], .016, '#F6EEDC', seg=4, per=1); cloth(b, lambda u, v: Vector((.02 + .30 * u, -.40 - .03 * math.sin(u * 5), 1.42 + .17 * v - .04 * u * u)), 4, 2, lambda u, v: (('#EA5430', '#FFF4E0')[int(u * 3.9) % 2], .05))      # a flag of nowhere in particular
def h13(b, g): cot(b, g, .40, .54, 1.44, .34, PLUMW, ST, ax='y', dr=(-.06, .14, .32, '#F6C040', 0), wins=((.10, .42, .10, .13), (-.09, .66, .10, .13), (.09, .90, .10, .13), (-.07, 1.14, .10, .13)), trim=CREAM, cap='#B0843A', n=2, stacks=((.12, .06, 1.52, .26, .09, '#A8A096'),))
def h14(b, g):
    R = random.Random(14); k = Clay('~rk', 14, warp=.14, wf=1.4, k=.16); k.ball((0, .08, .26), (.54, .44, .50), '#8E867C'); k.ball((-.30, -.02, .14), (.30, .32, .30), '#7E776E'); k.ball((.34, .04, .16), (.28, .30, .34), '#988F84'); o = k.skin(150, .055, None, floor=-.05, lump=.05, lf=2.4, fine=0); sk = Skin(o); p, q = sk.cast(Vector((-.10, -2, .16)), Y); f = on((-.10, p.y + .035, 0)); door(b, f, .17, .30, '#5E7A4A', '#5E564E')
    p, q = sk.cast(Vector((.17, -2, .34)), Y); win(b, g, on((.17, p.y - .005, .34), (.12, -1, .25)), .15, .14, '#5E564E'); stack(b, (.20, .16, .66), .24, .10, '#8E867C')
    for x, y in ((-.34, 0), (.05, .1), (.36, .1), (-.12, .2)): h = sk.down(x, y); h and b.dome(h[0], h[1], .12, .05, ('#6E9A44', '#84B050')[R.randint(0, 1)], seg=6)
    return o
def h15(b, g):
    f = cot(b, g, .74, .56, .50, .36, SAGE, TE, dr=(-.20, .16, .33, '#EA5430', 0), wins=((.14, .27, .24, .18),), stacks=(), cap='#A8361E')
    for i in range(4): u = -.03 + .085 * i; b.add([f(u, .47)(0, 0, .02), f(u + .085, .47)(0, 0, .02), f(u + .085, .38)(0, 0, .13), f(u, .38)(0, 0, .13)], [(0, 3, 2, 1)], [(('#2F74B8', '#FFF4E0')[i % 2], .1)] * 4)
    flat(b, f(.14, .60), .34, .10, .03, '#FFF4DC'); flat(b, f(.12, .60), .20, .03, .034, '#EA5430')
def h16(b, g):
    for s, c, rf, dc in ((-1, '#F0B6A0', TE, '#2F6B62'), (1, '#B8D0B0', DA, '#B23A5A')):
        i0, j0 = len(b.V), len(g.V); cot(b, g, .50, .58, .62, .34, c, rf, dr=(s * .09, .13, .31, dc, 0), wins=((-s * .10, .24, .12, .15), (0, .50, .12, .12)), stacks=((s * .14, .02, .82, .26, .10, '#B9583A'),), n=1); settle((b, g), (i0, j0), (s * .275, 0, 0), 0, 1, (s * .045, 0))
    b.add([Vector((-.03, -.27, 0)), Vector((.03, -.27, 0)), Vector((.10, -.27, .9)), Vector((-.10, -.27, .9))], [(0, 1, 2, 3)], [('#1E1A22', .05)] * 4)
def h17(b, g): cot(b, g, .76, .60, .54, .42, '#C9BFA8', SL, dr=(-.20, .16, .34, '#54647A', 0), wins=((.14, .30, .24, .22),), stacks=((-.26, .02, .78, .24, .12, '#8E8478'),))
def h18(b, g):
    f = cot(b, g, .70, .56, .44, .34, '#B98A58', ['#6E9A44', '#5C8638', '#84B050', '#7AA64A'], dr=(-.16, .15, .31, '#F2E4C4', 0), wins=((.15, .26, .16, .15),), stacks=((.22, .02, .66, .24, .10, '#8E8478'),), cap='#8CB858')
    def goat(x, y, z, a, s, c):
        i0 = len(b.V); b.tube([(-.13, 0, .20), (0, 0, .215), (.12, 0, .21)], [.060, .072, .062], (c, .05), seg=6, per=1); b.tube([(.11, 0, .22), (.18, 0, .33)], [.042, .034], (c, .05), seg=5, per=1); b.tube([(.165, 0, .345), (.265, 0, .305)], [.044, .026], (c, .05), seg=5, per=1); b.tube([(.255, 0, .29), (.25, 0, .235)], [.014, .004], ('#F6EEDC', .05), seg=3, per=1)
        for yy in (-.036, .036): b.tube([(.165, yy, .38), (.13, yy * 1.5, .455)], [.013, .005], ('#8E8478', .2), seg=3, per=1); [b.tube([(xx, yy, .19), (xx + .01, yy, 0)], [.022, .015], dk((c, .05), .15), seg=4, per=1) for xx in (-.10, .085)]
        settle((b,), (i0,), (x, y, z), a, s)
    goat(-.10, -.08, .73, .25, .95, '#F6F0E2'); goat(.62, -.22, 0, 2.7, 1.05, '#B08A66'); goat(-.66, -.10, .02, -.5, .9, '#5A4A44')
def h19(b, g): cot(b, g, .78, .60, .62, .38, '#D8A88A', ST, dr=(.22, .16, .34, '#2A5E7A', 0), wins=((-.14, .32, .26, .24),), stacks=((.26, .02, .84, .26, .12, '#B9583A'),), cap='#B0843A')
def h20(b, g):
    f = cot(b, g, .66, .78, .66, .52, WH, DA, ax='y', dr=(0, .18, .36, '#7A3E28', 0), wins=(), trim='#C9BFA8', cap='#33404F'); P = [(-.075, -.12), (.075, -.12), (.075, .06), (0, .15), (-.075, .06)]
    for u in (-.21, .21): a = f(u, .36); b.add([a(x * 1.35, y * 1.2, .02) for x, y in P], [(0, 1, 2, 3, 4)], [('#C9BFA8', .1)] * 5); b.add([a(*p, .026) for p in P], [(0, 1, 2, 3, 4)], [DARKPANE] * 5); g.add([a(*p, .034) for p in P], [(0, 1, 2, 3, 4)], [(LIT1, 0), (LIT1, 0), ('#FFD070', 0), (LIT0, 0), ('#FFD070', 0)])
    portal(b, g, f(0, .70), .095, '#C9BFA8', S=8); i0 = len(b.V); walls(b, .26, .26, .40, WH); hipped(b, .26, .26, .40, .62, DA, oe=.05, cap='#465878', tw=0); settle((b,), (i0,), (0, -.16, 1.00)); b.dome((0, -.16, 2.02), Z, .045, .10, ('#F6C040', .7), seg=5)
def h21(b, g):
    f = cot(b, g, 1.10, .66, .80, .40, '#B8503A', SL, dr=(-.02, .20, .36, '#1F5A50', 0), wins=((-.34, .26, .24, .22), (.33, .26, .24, .22), (-.34, .62, .14, .15), (0, .62, .14, .15), (.34, .62, .14, .15)), stacks=((-.42, .02, .98, .36, .14, '#8E8478'), (.40, .02, .98, .28, .14, '#8E8478')), n=3, cap='#33506E')
    b.tube([f(.50, .56)(0, 0, 0), f(.50, .56)(0, 0, .30)], .018, INK, seg=4, per=1); stamp(b, on((.50, -.55, .44), (0, -1, 0)), rect(.20, .20), '#2F74B8', h=.03, w=.0, mid='#F6C040')                                                                       # The Lost Anchor
def h22(b, g):
    f = cot(b, g, .68, .60, .76, .44, SKYB, PL, ax='y', dr=(-.16, .15, .34, '#7A4AA0', 0), wins=((.14, .27, .20, .20),), trim=CREAM, cap='#5A3C66', stacks=((.20, .10, .92, .28, .11, '#A8A096'),)); stamp(b, f(0, .68), disc(.155, 12), '#F6C040', h=.03, w=0); portal(b, g, f(0, .68), .115, '#F6C040', ('#FFE9B0', '#FFF6D8'), S=12, d=.014)
    b.tube([f(0, .68)(0, 0, .075), f(0, .68)(0, .085, .075)], .012, INK, seg=3, per=1); b.tube([f(0, .68)(0, 0, .075), f(0, .68)(.055, -.02, .075)], .014, INK, seg=3, per=1)
def h23(b, g):
    turned(b, [(.42, -.10), (.38, .0), (.34, .62)], [('#8E867C', .2), ('#C65D3C', .1), ('#DE7A50', .1)], S=10); hipped(b, .66, .66, .60, .52, TE, oe=.08, cap='#33506E', tw=.3); f = on((-.05, -.36, 0)); door(b, lift(f, -.06, 0, -.01), .16, .34, '#33506E'); win(b, g, on((.20, -.31, .32), (.55, -1, .05)), .14, .18); win(b, g, on((-.22, -.29, .46), (-.6, -1, .05)), .11, .12)
    b.tube([(.52, -.20, 0), (.52, -.20, .38)], [.055, .045], ('#2F74B8', .5), seg=6, per=1); b.tube([(.52, -.20, .36), (.66, -.24, .52), (.76, -.27, .46)], .020, ('#2F74B8', .5), seg=4, per=1); b.tube([(.52, -.24, .30), (.52, -.36, .28), (.52, -.38, .20)], .024, ('#2F74B8', .5), seg=4, per=1)
def h24(b, g):
    walls(b, .46, .36, .34, '#8A6A4A'); S = ['#6E7A66', '#5C6A5A', '#7C8A72', '#66745E']; slates(b, (-.29, -.25, .32), (.29, -.25, .32), (-.27, .20, .50), (.27, .20, .50), S, 2, 2); f = front(-.18); win(b, g, f(.08, .19), .16, .14, '#C9A878'); door(b, f(-.12, 0), .12, .25, '#5A7A8A', '#C9A878')
    for i in range(3): flat(b, f(-.20 + .20 * i, .17), .01, .32, .012, '#5A4430')


YS, ZS, XR = [0, 1.06, 2.06, 3.04, 3.98, 4.90], [.46, 1.42, 2.38, 3.32, 4.22, 5.02], 3.95
def profile(y):
    """terraces: flat where the houses stand, a wall between each and the next"""
    z = ZS[0]
    for i in range(5): m = (YS[i] + .36, YS[i + 1] - .46); z += (ZS[i + 1] - ZS[i]) * sm(m[0], m[1], y)
    return z - max(0, y - 5.4) * .5
def cap_(x): return 6.0 * (1 - min(1, (abs(x) / XR)) ** 2.3)
def ground_z(x, y): a, c = profile(y), cap_(x); k = .30; h = max(k - abs(a - c), 0) / k; return min(a, c) - h * h * k * .25


@prop
def farQuay(n):
    b = Bag(n); R = b.R; W = {i: light(f'{n}w{i}', '#FFC868', 1.5) for i in range(1, 25)}; parts = {}; rocks = []
    # the hill
    xs = [-4.05 + 8.1 * i / 58 for i in range(59)]; ys = []; y = -.62
    while y < 5.9: ys.append(y); y += .055 if any(YS[i] + .30 < y < YS[i + 1] - .40 for i in range(5)) else .13
    ST_ = ['#B0A492', '#9A9082', '#C2B49E', '#8E867C', '#CCBCA2']; V, F, C = [], [], []
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            a, c = profile(y), cap_(x); z = ground_z(x, y) + .04 * nz((x, y, 0), 1.3, 2); z = max(z, -.12); st = (profile(y + .04) - profile(y - .04)) / .08; wall_ = sm(1.2, 2.2, st) * sm(-.05, .15, c - a); p = Vector((x, y + .05 * nz((x, 0, z), 2.2, 4), z)); V.append(p)
            g_ = mix(mix('#6FA044', '#8CBA58', .5 + .5 * nz(p, .9, 3)), '#4F8A3C', max(0, nz(p, 2.1, 5))); k = int((x * 3.1 + .5 * (int(z * 7) % 2)) // 1 + 40) * 7 + int(z * 7) * 13; s_ = mix(ST_[k % 5], '#6C8A48', .35 * max(0, nz(p, 1.7, 8))); col = mix(g_, s_, wall_)
            col = mix(col, '#8E877C', sm(.3, -.1, c - a) * .75); col = mix(col, '#4A5048', sm(.42, .02, z) * .85); C.append((col, .06 + .3 * sm(.3, 0, z)))
    w = len(xs); hill = Bag(n + 'h'); hill.add(V, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(ys) - 1) for i in range(w - 1)], C); o = finish(hill, None); rocks.append(o)
    # the houses: number, row, x, turn, size, lean, a step forward
    PLAN = [(1, 0, -2.86, .10, 1.0, (.03, 0), 0), (15, 0, -1.72, .04, 1.0, (0, 0), .08), (24, 0, -.92, -.04, 1.0, (.10, 0), -.14), (7, 0, .10, 0, 1.0, (.02, 0), 0), (21, 0, 1.36, -.03, 1.0, (0, 0), 0),
            (6, 1, -2.66, .10, 1.0, (.05, 0), 0), (10, 1, -1.42, .04, 1.0, (0, 0), 0), (2, 1, -.06, 0, 1.0, (.03, 0), 0), (4, 1, .56, .02, 1.0, (-.16, 0), -.05), (9, 1, 2.50, -.12, 1.0, (0, 0), 0),
            (16, 2, -2.30, .10, .96, (0, 0), 0), (12, 2, -.98, .03, 1.0, (0, 0), 0), (8, 2, .20, 0, 1.0, (-.02, 0), 0), (22, 2, 1.26, -.04, .98, (.04, 0), 0), (19, 2, 2.32, -.10, 1.0, (-.03, 0), 0),
            (23, 3, -1.94, .06, .96, (0, 0), 0), (5, 3, -.78, .03, 1.0, (.02, 0), 0), (13, 3, .10, 0, 1.0, (.05, 0), 0), (11, 3, 1.14, -.03, .98, (0, 0), 0), (3, 3, 2.32, -.10, .92, (.02, 0), 0),
            (17, 4, -1.30, .05, 1.0, (-.04, 0), 0), (20, 4, -.10, 0, 1.02, (0, 0), 0), (14, 4, 1.24, -.05, 1.0, (0, 0), 0), (18, 5, .34, -.03, 1.0, (.03, 0), .05)]
    AT = {}
    for i, row, x, yaw, s, le, fwd in PLAN:
        y, z = YS[row] + .02 + fwd, ZS[row] - .02; m = (len(b.V), len(W[i].V)); r = globals()[f'h{i}'](b, W[i]); settle((b, W[i]), m, (x, y, z), yaw, s, le); AT[i] = (x, y, z)
        if r is not None: put([r], (x, y, z), (0, 0, yaw), s); rocks.append(r)
        if row and i not in (14, 23): b.loft([[Vector((x + k * .52 * s, y - .36 * s + j, z + zz)) for k in (-1, 1)] for j, zz in ((0, -.10), (0, .025), (.3, .025))], [('#8E867C', .1), ('#B8AC98', .1), ('#B8AC98', .1)], closed=False)
    # things that come away: a blanket, and four boards
    k = Bag(n + 'k17'); cloth(k, lambda u, v: Vector((.155 + (u - .5) * .36, -.345 - .02 * math.sin(u * 9) * (1 - v), .15 + .30 * v)), 5, 3, lambda u, v: (('#B4532F', '#E6C06A', '#2F6B62')[int(u * 4.9) % 3], .03), th=.03); settle((k,), (0,), AT[17], .05, 1.0, (-.04, 0)); parts['k17'] = (None, [k.obj()])
    k = Bag(n + 'k19'); f = front(-.30)
    for j, (z, r) in enumerate(((.20, .05), (.28, -.03), (.36, .04), (.44, -.05))): stamp(k, lift(f(-.14, z), 0, 0, .04, r=r), rect(.38, .066), ('#A8835A', '#8E6A44')[j % 2], h=.03, w=0)
    stamp(k, lift(f(-.14, .32), 0, 0, .07, r=.9), rect(.42, .05), '#7A5A3C', h=.025, w=0); settle((k,), (0,), AT[19], -.10, 1.0, (-.03, 0)); parts['k19'] = (None, [k.obj()])
    # steps up the middle, bushes, trees, washing
    for i in range(5):
        x0 = (-.42, -.80, .74, -.30, .60)[i] + (0, .06, .02, .02, .02)[i]; y0, y1 = YS[i] + .34, YS[i + 1] - .44
        for j in range(7): t = j / 6; bx_ = Vector((x0 + .02 * math.sin(j * 2), y0 + (y1 - y0) * t - .06, ZS[i] + (ZS[i + 1] - ZS[i]) * sm(0, 1, t) + .02)); b.loft([[bx_ + Vector((q * .14, 0, -.14)) for q in (-1, 1)], [bx_ + Vector((q * .14, 0, 0)) for q in (-1, 1)], [bx_ + Vector((q * .14, .12, 0)) for q in (-1, 1)]], [('#A2988A', .1), ('#D6CAB2', .1), ('#D6CAB2', .1)], closed=False)
    G = ['#5C8638', '#7AA64A', '#4F7A38', '#8CB858']; PK = ['#E58FB0', '#F6C040', '#F6EEDC', '#D8587E']
    for i in range(46):
        row = R.randint(0, 5); x = R.uniform(-3.3, 3.3); y = YS[row] + R.choice((-.40, -.34, .30, .34)); 
        if any(abs(x - p[2]) < .46 and p[1] == row for p in PLAN) and y < YS[row]: continue
        z = ground_z(x, y)
        if cap_(x) < profile(y) - .2: continue
        r = R.uniform(.08, .17); c = G[i % 4]; b.dome((x, y, z), Z, r, r * 1.3, c, seg=6, top=lt(c, .2)); [b.dome((x + R.uniform(-.7, .7) * r, y - r * .6, z + r * R.uniform(.5, 1.0)), (0, -1, .6), .026, .02, PK[(i + q) % 4], seg=4) for q in range(2 if i % 3 else 0)]
    for x, y, h in ((-3.10, 1.5, .62), (3.0, 1.6, .7), (-2.86, 2.5, .6), (2.9, .7, .5), (2.2, 4.1, .66), (-2.15, 4.1, .55), (-.62, 4.75, .5), (1.22, 4.7, .62)):
        z = ground_z(x, y); b.tube([(x, y, z - .1), (x + .03, y, z + h * .6)], [.045, .03], '#6A4A34', seg=5, per=1)
        for a, q in ((0, .26), (.24, .22), (.46, .15)): b.dome((x + .03 + .05 * math.sin(a * 9), y, z + h * (.42 + a)), Z, q, q * .95, lt(G[int(a * 10) % 4], .06), seg=7, top=lt(G[1], .25))
    a, c = Vector((2.72, 1.98 - .30, ZS[2] + .52)), Vector((1.70, 1.98 - .32, ZS[2] + .50)); 
    for (x0, x1, row, zz) in ((.62, 1.02, 3, .50), (-3.05, -2.78, 0, .5)): pass
    p, q = Vector((-1.62, YS[3] - .36, ZS[3] + .46)), Vector((-1.10, YS[3] - .40, ZS[3] + .44)); b.tube([p, (p + q) / 2 - Z * .04, q], .008, '#F2E4C4', seg=3, per=1); [b.tube([v - Z * .5, v + Z * .02], .018, '#8E6A44', seg=4, per=1) for v in (p, q)]
    for j, cc in enumerate(('#F6EEDC', '#EA5430', '#8DBCD6', '#F6C040')): m = p.lerp(q, .16 + .22 * j) - Z * (.035 * math.sin(math.pi * (.16 + .22 * j))); b.add([m + Vector((-.045, -.012, 0)), m + Vector((.045, -.012, 0)), m + Vector((.04, -.03, -.15)), m + Vector((-.05, -.025, -.14))], [(0, 3, 2, 1), (0, 1, 2, 3)], [(cc, .05)] * 4)
    # the harbor wall, the slip, and what is tied up at it
    y0 = -.60; N_ = 17; X_ = [-3.55 + 7.0 * i / N_ + (R.uniform(-.06, .06) if 0 < i < N_ else 0) for i in range(N_ + 1)]
    for u0, u1 in zip(X_, X_[1:]):
        for z0, z1, wet, oo in ((-.14, .14, .6, .06), (.155, .36, .15, .03)): j = R.uniform(-.02, .03); c = mix(R.choice(ST_), '#4A5A48', wet); b.add([Vector((u0 + .012, y0 - oo - j, z0)), Vector((u1 - .012, y0 - oo - j, z0)), Vector((u1 - .012, y0 - oo + .02, z1)), Vector((u0 + .012, y0 - oo + .02, z1))], [(0, 1, 2, 3)], [dk((c, .2), .2)] * 2 + [(c, .2)] * 2)
        c = R.choice(ST_); h = .47 + R.uniform(-.01, .02); a0, a1 = Vector((u0 + .008, y0 - .08, h)), Vector((u1 - .008, y0 - .08, h)); b.add([a0 - Z * .11, a1 - Z * .11, a1, a0, a1 + Y * .22, a0 + Y * .22], [(0, 1, 2, 3), (3, 2, 4, 5)], [dk((c, .1), .3)] * 2 + [lt((c, .1), .25)] * 4)
    b.loft([[Vector((x, y0 + .02, -.2)) for x in (X_[0], X_[-1])], [Vector((x, y0 + .02, .45)) for x in (X_[0], X_[-1])]], [('#5A5448', .1)] * 2, closed=False)
    b.loft([[Vector((x, y0 - .75, -.10)), Vector((x, y0 + .10, .46))] for x in (-3.42, -2.92)], [('#8E867C', .3), ('#A89E8E', .3)], closed=False); b.loft([[Vector((-2.92, y0 - .75, -.3)), Vector((-2.92, y0 - .75, -.10))], [Vector((-2.92, y0, -.3)), Vector((-2.92, y0, .44))]], [('#6A6458', .3), ('#8E867C', .3)], closed=False)
    for x, y, a, s, c, d in ((-2.2, -1.02, .15, .74, '#2F8A78', '#F6EEDC'), (1.02, -1.05, -.2, .82, '#EA5430', '#F6EEDC'), (2.55, -1.0, .3, .7, '#2F74B8', '#F6C040')):
        i0 = len(b.V); b.loft([[Vector((px * k, py * k, z)) for px, py in ((-.50, 0), (-.40, -.17), (0, -.22), (.38, -.16), (.60, 0), (.38, .16), (0, .22), (-.40, .17))] for k, z in ((.72, -.10), (1, .13), (.90, .13), (.80, .04))], [dk(c, .2), c, d, '#8A5A34'], None, Vector((0, 0, .03)), cb=('#A9713F', .1)); b.tube([(0, -.19, .11), (0, .19, .11)], .03, '#D9A76C', seg=4, per=1); settle((b,), (i0,), (x, y, 0), a, s)
    for x in (-1.3, .52, 2.1): turned(b, [(.045, .44), (.04, .56), (.06, .60)], [(INK, .3)] * 3, S=6, p=(x, y0 - .0, 0), z=.62)
    # three that were always lit: the harbor's, Mr. Ormerod's on Sundays, and one that might be a star
    g = light(n + 'l', '#FFE0A0', 2.2)
    for x, y, z, h in ((-.52, y0 + .10, .46, .62), (1.62, YS[1] - .3, ZS[1] - .04, .66), (.98, YS[5] + .10, ZS[5] - .04, .86)):
        z = min(z, ground_z(x, y) + .05) if x != -.52 else z; b.tube([(x, y, z - .05), (x + .01, y, z + h)], [.024, .018], (INK, .3), seg=5, per=1); q = Vector((x + .01, y, z + h)); turned(b, [(.060, .105), (.055, .125), (.01, .18)], [(INK, .3)] * 3, S=6, p=q, z=.19); turned(g, [(.034, .005), (.050, .06), (.040, .105)], [('#FFD070', 0), ('#FFF6D8', 0), ('#FFD070', 0)], S=6, p=q, z=.11)
    parts['l'] = (None, [g.obj()])
    for i in W: parts[f'w{i}'] = (None, [W[i].obj()])
    P = {'body': (None, [b.obj()] + rocks)}; P.update(parts); print('WINDOWS', {i: tuple(round(sum(v[k] for v in W[i].V) / len(W[i].V), 2) for k in range(3)) for i in W}); return A(n, P, ao=.05)


@prop
def keepBook(n):
    """a year of it. The strap has been let out twice, and there is a crab in October"""
    b = Bag(n, seed=4); R = b.R; W, D, H = .62, .46, .30; cv, cv2 = ('#2F6B62', .25), ('#1F4A44', .25)
    bx(b, (0, 0, .03), (W * 2 * .52 + .04, D * 2 * .52 + .04, .055), cv, bev=.02, jit=.004)                                                                                                    # the back board
    lay_ = lambda t, x, y: .06 + (H + .10 * max(0, x / W + .5) ** 1.3) * t                                                                                                                                # pages: fanned at the open side, because of what has been put in
    N = 11
    for i in range(N):
        t0, t1 = i / N, (i + .86) / N; j = R.uniform(-.018, .018); k = R.uniform(-.012, .012); P = [(-W / 2, -D / 2), (W / 2 + j, -D / 2 + k), (W / 2 + j, D / 2 + k), (-W / 2, D / 2)]; c = mix('#F4E6C4', '#D9C294', R.uniform(0, .55)); b.loft([[Vector((x, y, lay_(t, x, y))) for x, y in P] for t in (t0, t1)], [dk((c, .05), .18), (c, .05)])
    b.add([Vector((x, y, lay_(1, x, y) - .004)) for x, y in ((-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2))], [(0, 1, 2, 3)], [('#F4E6C4', .05)] * 4)
    top = lambda u, v, w=0.0: Vector((u, v, lay_(1, u, v) + .012 + w)); a = lambda u, v, w=0.0: top(u, v, w)
    cut(b, a, [(-W / 2 - .03, -D / 2 - .03), (W / 2 + .035, -D / 2 - .03), (W / 2 + .035, D / 2 + .03), (-W / 2 - .03, D / 2 + .03)], .05, cv, edge=cv2, bev=.02)                                      # the front board, riding on it all
    b.loft([[Vector((-W / 2 - .02 - .045 * math.sin(t * math.pi), y, .01 + (H + .10) * t)) for t in (0, .25, .5, .75, 1)] for y in (-D / 2 - .03, -D / 2 + .08, 0, D / 2 - .08, D / 2 + .03)], [cv, cv2, cv, cv2, cv], closed=False)
    for sx in (-1, 1):
        for sy in (-1, 1): c = Vector(((W / 2 + .025) * sx, (D / 2 + .02) * sy, 0)); q = [(c.x, c.y), (c.x - sx * .13, c.y), (c.x, c.y - sy * .13)]; sx > 0 and cut(b, lambda u, v, w=0.0: top(u, v, .052 + w), q, .012, ('#D9A636', .8), bev=.012)
    lab = lift(a, .02, .06, .052); cut(b, lab, soft(rect(.34, .17, R, .004), 1), .014, ('#F6EAD0', .05), edge=('#C9A878', .05), bev=.012); [b.tube([lab(-.12, .035 - .04 * i, .020), lab(.0, .038 - .04 * i, .024), lab(.12 - .05 * (i == 2), .034 - .04 * i, .020)], .0065, ('#5A4438', .05), seg=3, per=1) for i in range(3)]
    # what sticks out of it: a feather, a ticket, a ribbon, weed, and a corner of blue drawing
    b.tube([Vector((W / 2 - .05, -.02, .28)), Vector((W / 2 + .14, -.05, .33)), Vector((W / 2 + .30, -.10, .42))], [.020, .050, .006], ('#F6F0E2', .1), seg=5, per=2, flat=.22); b.tube([Vector((W / 2 - .05, -.02, .285)), Vector((W / 2 + .31, -.10, .43))], .007, ('#A89880', .2), seg=3, per=1)
    for y, z, l, wd, c in ((.13, .20, .11, .10, '#EA5430'), (-.15, .15, .09, .13, '#8DBCD6'), (.02, .11, .07, .09, '#F6C040')): b.add([Vector((W / 2 - .04, y - wd / 2, z)), Vector((W / 2 + l, y - wd / 2 + .01, z + .015)), Vector((W / 2 + l, y + wd / 2, z + .02)), Vector((W / 2 - .04, y + wd / 2, z))], [(0, 1, 2, 3), (3, 2, 1, 0)], [(c, .05)] * 4)
    for x, c in ((-.14, '#D8587E'), (.10, '#2F74B8')): b.tube([Vector((x, -D / 2 + .02, .22)), Vector((x + .01, -D / 2 - .05, .20)), Vector((x + .03, -D / 2 - .085, .09)), Vector((x + .02, -D / 2 - .13, .015))], [.026, .026, .024, .030], (c, .2), seg=4, per=2, flat=.22)
    frond_ = [Vector((-.24, -D / 2 + .01, .17)), Vector((-.25, -D / 2 - .06, .15)), Vector((-.29, -D / 2 - .10, .06)), Vector((-.36, -D / 2 - .13, .015))]; b.tube(frond_, [.020, .030, .032, .012], ('#7E7230', .6), seg=5, per=2, flat=.35); [b.dome(p, (0, -1, .4), .022, .03, ('#A89A40', .7), seg=5) for p in frond_[1:3]]
    # the strap, let out twice
    sx = .235; S_ = [Vector((sx, -D / 2 - .035, .02)), Vector((sx, -D / 2 - .055, .22)), top(sx, -D / 2 - .03, .065), top(sx, 0, .075), top(sx, D / 2 + .03, .065), Vector((sx, D / 2 + .05, .2)), Vector((sx, D / 2 + .035, .02))]; b.tube(S_, .034, ('#8A4A2A', .25), seg=4, per=2, flat=.3); bk = top(sx, -.05, .10); b.tube([bk + Vector((-.055, -.04, 0)), bk + Vector((.055, -.04, 0)), bk + Vector((.055, .045, 0)), bk + Vector((-.055, .045, 0)), bk + Vector((-.055, -.04, 0))], .010, ('#D9A636', .85), seg=4, per=1); [b.dome(top(sx, y, .083), Z, .010, .003, ('#3A2018', .1), seg=5) for y in (.05, .09, .13)]
    crab(b, Vector((-.12, -.13, lay_(1, -.12, -.13) + .062)), .16, .5); return A(n, [finish(b, None)], ao=.03)


@prop
def farPicture(n):
    """a good deal of blue, and one small yellow square"""
    b = Bag(n, seed=3); R = b.R; W, H = .98, .74; at = on((0, 0, H / 2 + .07), (0, -1, .10)); fr = ('#E2C48C', .1); N, M = 14, 10; V, F, C = [], [], []
    for j in range(M + 1):
        for i in range(N + 1):
            u, v = i / N - .5, j / M - .5; s = v + .06 * math.sin(u * 7 + v * 3); c = mix(mix('#0F2A4A', '#1F5A86', sm(-.5, .1, s)), '#2A3E6E', sm(.05, .4, s)); c = mix(c, '#5FA8B8', .65 * max(0, math.sin(s * 34 + u * 5 + 2 * nz((u, v, 0), 4, 2))) * sm(.10, -.15, v)); c = mix(c, '#1C2648', sm(.16, .2, v + .02 * math.sin(u * 9)) * .8); d = abs(u - .08); c = mix(c, '#FFC860', .8 * sm(.05, .0, d) * sm(.12, .05, v) * sm(-.46, -.1, v) * (.5 + .5 * math.sin(v * 70)))
            V.append(at(u * W, v * H, .035 + .012 * nz((u * 6, v * 6, 0), 1.6, 7))); C.append((c, .35))
    w = N + 1; b.add(V, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(M) for i in range(N)], C); q = lift(at, .08 * W, .19 * H, .055); cut(b, q, rect(.085, .085, R, .006), .022, ('#FFD04A', .3), edge=('#F0A030', .3), bev=.012); cut(b, lift(at, .08 * W, .19 * H + .062, .05), [(-.066, -.018), (.066, -.018), (.0, .042)], .014, ('#C4603A', .2), bev=.008)
    e = .055
    for (x0, y0), (x1, y1) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): p, r = at(x0 * (W / 2 + e * .5), y0 * (H / 2 + e * .5), .04), at(x1 * (W / 2 + e * .5), y1 * (H / 2 + e * .5), .04); b.tube([p + (p - r).normalized() * .03, (p + r) / 2, r + (r - p).normalized() * .03], [.050, .044, .050], grad(['#D9B27A', '#F0D6A4', '#C99A5E'], .1), seg=6, per=2)
    b.add([at(x * W / 2, y * H / 2, 0) for x, y in ((-1, -1), (-1, 1), (1, 1), (1, -1))], [(0, 1, 2, 3)], [('#8A6A4A', .05)] * 4); b.tube([at(.0, -H * .1, -.02), at(0, H * .1, -.20) - Z * .36, ], [.03, .025], ('#8A6A4A', .1), seg=4, per=1)
    return A(n, [finish(b, None)], ao=.02)


@prop
def farBox(n):
    """THIS WAY UP on all six sides. Shavings, and a lamp looking out"""
    b = Bag(n, seed=6); R = b.R; g = light(n + 'g', '#FFD084', 2.0); W, D, H = .36, .28, .40; WD = ['#C9985C', '#B98348', '#D9AC72', '#A9743C']
    for i in range(3):
        z = .07 + i * .135
        for s in (-1, 1): bx(b, (0, s * D, z), (W * 2 + .06, .04, .115), WD[(i + s) % 4], bev=.012, rot=(0, R.uniform(-.02, .02), 0)); bx(b, (s * W, 0, z), (.04, D * 2 - .02, .115), WD[(i + s + 1) % 4], bev=.012)
    for x in (-1, 1):
        for y in (-1, 1): bx(b, (x * (W - .01), y * (D - .01), H / 2 + .01), (.07, .07, H + .02), WD[3], bev=.012)
    bx(b, (0, 0, .03), (W * 2, D * 2, .04), WD[1], bev=.01)
    f = on((0, -D - .021, .205)); cut(b, lift(f, -.18, 0, .0), [(-.022, -.09), (.022, -.09), (.022, .02), (.065, .02), (0, .10), (-.065, .02), (-.022, .02)], .010, '#3A2C24', bev=.004); cut(b, lift(f, .18, 0, .0), [(-.022, -.09), (.022, -.09), (.022, .02), (.065, .02), (0, .10), (-.065, .02), (-.022, .02)], .010, '#3A2C24', bev=.004); [flat(b, lift(f, 0, .05 - .05 * i), .16 - .04 * i, .018, .008, '#3A2C24') for i in range(3)]
    for i in range(34): a = R.uniform(0, 6.28); r = R.uniform(.05, .30); p = Vector((r * 1.05 * math.cos(a), r * .8 * math.sin(a), .33 + R.uniform(0, .09))); q = p + Vector((R.uniform(-.09, .09), R.uniform(-.09, .09), R.uniform(-.01, .08))); b.tube([p, (p + q) / 2 + Z * R.uniform(.01, .05), q], [.016, .018, .010], ('#F2DDA8', '#E6C684', '#FBEFCB')[i % 3], seg=3, per=1, flat=.4)
    turned(b, [(.115, .34), (.125, .40), (.090, .43)], [('#B07A2A', .7), ('#E0AC48', .7), ('#B07A2A', .7)], S=9, z=.43); turned(g, [(.070, .43), (.100, .53), (.072, .64)], [('#FFC766', 0), ('#FFF4CC', 0), ('#FFC766', 0)], S=8); turned(b, [(.085, .63), (.105, .66), (.055, .73), (.020, .76)], [('#B07A2A', .7), ('#E0AC48', .7), ('#F2C66A', .7), ('#B07A2A', .7)], S=9, z=.77)
    for a in (.5, 2.1, 3.7, 5.3): b.tube([pol(.108, a, .42), pol(.120, a, .53), pol(.100, a, .65)], .009, ('#B07A2A', .7), seg=3, per=1)
    b.tube([Vector((-.10, 0, .66)), Vector((-.10, 0, .82)), Vector((0, 0, .90)), Vector((.10, 0, .82)), Vector((.10, 0, .66))], .010, ('#8E6A2A', .7), seg=4, per=2); return A(n, [finish(b, None), g.obj()], ao=.03)


if __name__ == '__main__':
    ids = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    export('xfar' if ids else 'far', [REG[i](i) for i in REG if not ids or i in ids])
