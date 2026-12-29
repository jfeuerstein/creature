"""What the tide leaves besides weed: a nailed crate, a barrel with something stuck in it, a net rolled up in its own rope.  Pack `tideline`.
tools/blender.sh art/tideline.py                 everything -> public/models/tideline.glb
tools/blender.sh art/tideline.py washNet         just that  -> public/models/xtideline.glb (scratch, delete after)

Game units, facing -Y, base at z 0.
  washCrate   .p1 .p2 .p3 the lid from the back to the front, each turning about its far end (p1 and p3 about the left, p2 about the right); .n1 .n2 .n3
              the two nails at the end that lifts; .straw what it is packed in
  washBarrel  lies with its mouth to -Y. .roll turns about its long axis (y) at height AX; .plug the board across the mouth
  washNet     .t1 to .t5 five turns of rope, outermost first, each round the z axis; .ball the net inside; .end the loose end with its cork
"""
import deep
from deep import *

AX = .66
REG = {}
def prop(fn): REG[fn.__name__] = fn; return fn
WOOD, WOODD, PALE = '#D9A566', '#8E6038', '#F2DDB2'
def plank(c=WOOD, d=WOODD, seed=0, ax=0):
    """long grain, darker knots, rubbed pale on what stands out. ax: the way the grain runs"""
    f = [1.0, 1.0, 1.0]; f[ax] = .22
    def g(p): q = Vector((p.x * f[0], p.y * f[1], p.z * f[2])); t = .5 + .9 * nz(q, 5.2, seed) + .35 * nz(q, 13, seed + 4); return mix(mix(c, d, max(0, min(1, t)) * .8), PALE, .3 * sm(.1, .5, nz(p, 2.3, seed + 9))), .12
    return g
def damp(b, z=.22, k=.5, i0=0):
    """dark and wet toward the sand"""
    for i in range(i0, len(b.V)): t = k * sm(z, -.02, b.V[i].z + .04 * nz(b.V[i], 4, 3)); c, g = b.C[i]; b.C[i] = (mix(c, '#4A3A34', t), g + .35 * t)
    return b


def bob(b, p, r, c, n=(0, 0, 1)):
    """a net float: a full round ball, painted in two, with a plug at either end"""
    W = ('#F6EDD6', .5); C = (c, .5); D = dk(C, .25); pr = [(math.sin(math.pi * i / 10) * r, -math.cos(math.pi * i / 10) * r) for i in range(1, 10)]; turn(b, pr[:5] + [(r * 1.0, -.012), (r * .985, .012)] + pr[5:], [D, C, C, C, C, C, W, W, W, W, W], S=16, c=p, bot=-r, top=r, axis=Vector(n)); b.dome(Vector(p) + Vector(n).normalized() * r * .97, Vector(n), r * .26, r * .13, ('#8A5E38', .2), seg=8)


@prop
def washCrate(n):
    """nailed shut by somebody who meant it. This way up, it says, and it is not"""
    R = random.Random(5); w, d, h = 1.86, 1.24, .82; b = Bag(n)
    # the walls: two boards a side, posts at the corners, the inside dark and plum
    for i in range(2):
        z = .02 + h * (i + .5) / 2; e = h / 2 * .93
        for s in (-1, 1): bx(b, (0, s * (d / 2 - .02), z), (w * R.uniform(.985, 1.0), e, .085), plank(seed=i + s * 3), rot=(math.pi / 2, R.uniform(-.012, .012), 0 if s < 0 else math.pi), nx=3, bev=.024, under=True)
        for s in (-1, 1): bx(b, (s * (w / 2 - .02), 0, z), (d * .96, e, .085), plank(WOOD, WOODD, 7 + i + s, 1), rot=(math.pi / 2, R.uniform(-.012, .012), s * math.pi / 2), nx=2, bev=.024, under=True)
    for x in (-1, 1):
        for y in (-1, 1): bx(b, (x * (w / 2 - .085), y * (d / 2 + .035), h / 2 + .01), (.19, h * 1.0, .06), plank('#C48C50', '#7E5230', 11 + x + y, 2), rot=(math.pi / 2, 0, 0 if y < 0 else math.pi), bev=.018); b.dome((x * (w / 2 - .085), y * (d / 2 + .10), h * .76), (0, y, 0), .032, .014, (IRONP, .5), seg=6); b.dome((x * (w / 2 - .085), y * (d / 2 + .10), h * .24), (0, y, 0), .032, .014, (RUST, .4), seg=6)
    b.loft([[Vector((x, y, .10)) for x, y in hull_ring(w / 2 - .07, d / 2 - .07, 9, 16)], [Vector((x, y, .11)) for x, y in hull_ring(.2, .2, 2, 16)]], [('#33242C', .05), ('#33242C', .05)], None, Vector((0, 0, .11)), cb=('#33242C', .05))
    # the stencil: a fish, and two arrows that point at the ground
    f = on((.0, -d / 2 - .065, h * .52)); red = (BRICK, .12); fish = [(-.17, .0), (-.10, .085), (.02, .105), (.13, .06), (.19, .005), (.13, -.055), (.02, -.095), (-.10, -.08)]
    plate(b, lift(f, .04, .0), soft([(-.17, .0), (-.10, .085), (.02, .105), (.13, .06), (.19, .005), (.13, -.055), (.02, -.095), (-.10, -.08)], 2), .012, red, bev=.006); plate(b, lift(f, .04, 0), [(-.15, .0), (-.28, .10), (-.25, .0), (-.28, -.10)], .012, red, bev=.006); b.dome(f(.17, .03, .014), (0, -1, 0), .016, .008, (PALE, .2), seg=6)
    for x in (-.52, .54): plate(b, lift(f, x, .0), [(-.04, .15), (.04, .15), (.04, -.02), (.10, -.02), (0, -.15), (-.10, -.02), (-.04, -.02)], .012, red, bev=.006)
    # rope handles, one of them let go
    for s, dz in ((-1, 0), (1, .10)): x = s * (w / 2 + .03); cordage(b, [(x, -.24, .58), (x + s * .10, -.20, .46 - dz), (x + s * .14, 0, .40 - dz * 1.4), (x + s * .10, .20, .46), (x, .24, .58)], .036, ('#B98F56', '#EBCF9A'), per=3, seg=6, tuft=False); [b.dome((x, y, .59), (s, 0, 0), .06, .035, ('#B98F56', .1), seg=6) for y in (-.24, .24)]
    crook(b, .010, 1.4); damp(b); o = b.obj(); sk = Skin([o]); g = Bag(n + 'g')
    for x, z, r in ((-.70, .16, .085), (-.60, .10, .06), (-.76, .29, .05), (.40, .10, .07), (.50, .17, .05), (.62, .09, .055)): q, m = sk.cast((x, -3, z), Y); g.barnacle(q, m, r, seg=7)
    for x, l, k in ((-.80, .62, 'olive'), (.72, .50, 'mustard')): c = WEED[k]; P = [sk.cast((x + .10 * t, -3, .74 - t * l), Y)[0] - Y * (.025 + .03 * math.sin(t * 3)) for t in (0, .33, .66, 1)]; frond(g, P, [.05, .075, .085, .05], grad([mix(c[0], c[1], .3), c[1], c[2]], .5), per=2, up=(0, -1, 0), lite=True)
    # the lid
    parts = {'body': (None, [o, g.obj()])}; top = h + .055
    for i in range(3):
        q, nn = Bag(f'{n}p{i}'), Bag(f'{n}n{i}'); y = d / 2 * .66 - i * d / 3 * .99; s = -1 if i == 1 else 1; c = ('#DCA868', '#CF9858', '#E2B47C')[i]; bx(q, (0, y, top), (w * R.uniform(1.0, 1.035), d / 3 * .93, .075), plank(c, WOODD, 20 + i), rot=(0, 0, R.uniform(-.014, .014)), nx=5, bev=.024, under=True)
        for e in (-1, 1): bead(q, (-s * (w / 2 - .10), y + e * .09, top + .036), Z, .034, (IRONP, .5), h=.5, seg=6)
        if i == 0: plate(q, lambda u, v, k=0.0, y=y: Vector((-.30 + u, y + v, top + .037 + k)), [(-.20, -.10), (.20, -.10), (.20, .10), (-.20, .10)], .010, ('#F2E9CF', .15), bev=.006); q.tube([(-.42, y + .03, top + .052), (-.18, y + .03, top + .052)], .010, (NAVY, .1), seg=3, per=1); q.tube([(-.42, y - .03, top + .052), (-.27, y - .03, top + .052)], .010, (NAVY, .1), seg=3, per=1)
        for e in (-1, 1): p = Vector((s * (w / 2 - .10), y + e * .09, top)); nn.tube([p - Z * .26, p + Z * .02], [.014, .026], ('#8FA3A6', .6), seg=6, per=1); turn(nn, [(.028, 0), (.062, .012), (.058, .034), (.03, .044)], [('#A9BCBE', .65)] * 4, S=8, c=p + Z * .034, top=.046)
        crook(q, .006, 1.7); parts[f'p{i + 1}'] = (tuple(Vector((-s * w / 2, y, top)) * U), [q.obj()]); parts[f'n{i + 1}'] = (tuple(Vector((s * (w / 2 - .10), y, top)) * U), [nn.obj()])
    # packed in straw, and something has been sleeping in it
    st = Bag(n + 's'); straw = lambda p: (mix('#E9CB72', '#B08A3E', .5 + .8 * nz(p, 7, 3)), .1); st.loft([[Vector((x, y, z + .05 * nz((x, y, 0), 5, 2))) for x, y in hull_ring(a, e, p_, 18)] for a, e, z, p_ in ((w / 2 - .10, d / 2 - .10, .40, 6), (.62, .40, .52, 3), (.34, .20, .47, 2))], [[straw(Vector((i, j, .3))) for i in range(18)] for j in range(3)], None, Vector((0, 0, .44)), cb=straw(Vector((.3, .3, .1))))
    for i in range(46): a = R.uniform(0, 6.28); r = R.uniform(.12, .92); p = Vector((r * .78 * math.cos(a), r * .46 * math.sin(a), .47 + R.uniform(-.02, .05))); e = pol(R.uniform(.10, .20), R.uniform(0, 6.28), R.uniform(-.02, .07)); st.tube([p - e, p + Z * .03, p + e], [.011, .014, .009], (mix('#F6DE92', '#C89A48', R.random()), .15), seg=3, per=1)
    parts['straw'] = (None, [st.obj()]); return A(n, parts, ao=.035)


@prop
def washBarrel(n):
    """it has been to places. Something in it slides about when you lean on it"""
    R = random.Random(9); S = 40; b = Bag(n); ax = Vector((0, -1, 0)); r0 = .485; prof = [(r0, -.80), (r0 + .012, -.785), (.565, -.55), (.615, -.28), (.630, -.115), (.631, -.095), (.632, .02), (.631, .135), (.630, .155), (.615, .28), (.565, .55), (r0 + .015, .80), (r0 - .005, .815), (r0 - .062, .80), (r0 - .055, .60), (.52, .1), (.40, -.60)]
    HUE = ['#C98B4E', '#B97A42', '#D89A5A', '#A96C3A', '#C48448', '#D2925A', '#B27240', '#E0A666', '#BD7E46', '#CB8E52']
    def stave(p):
        a = math.atan2(p.z - AX, p.x); i = int((a / TAU + .5) * 10) % 10; k = (a / TAU + .5) * 10 % 1; c = mix(HUE[i], '#6E4226', .85 * sm(.12, .0, min(k, 1 - k)) + .35 * max(0, nz((p.x * 3, p.y * .7, p.z * 3), 2.2, i))); c = mix(c, PALE, .22 * sm(.1, .5, nz(p, 2.6, 5)))
        # a painted band, and a star nobody remembers the meaning of
        if abs(p.y + .02) < .12: c = mix(c, TEAL, .86 * sm(-.42, -.1, nz(p, 3.1, 8)))
        return c, .14
    inn = lambda p: (mix('#5A3524', '#2A1A1C', sm(-.75, -.2, p.y)), .06)
    turn(b, prof, [stave] * 13 + [('#8A5530', .1), inn, inn, ('#241619', .05)], S=S, c=(0, 0, AX), axis=ax, bot=-.80, top=-.60, mod=lambda a, i, r, z: (r - (.016 if i < 12 and round(a / TAU * 40) % 4 == 0 else 0), z))
    for z, r in ((-.66, .548), (-.36, .612), (.36, .612), (.66, .548)): turn(b, [(r - .01, z - .055), (r + .022, z - .048), (r + .030, z), (r + .022, z + .048), (r - .01, z + .055)], lambda p: (mix(IRON, RUST, sm(-.1, .45, nz(p, 3.0, 2))), .4), S=S, c=(0, 0, AX), axis=ax); a = 2.2 + z; [b.dome(Vector((math.cos(a + q) * (r + .028), -z, AX + math.sin(a + q) * (r + .028))), (math.cos(a + q), 0, math.sin(a + q)), .028, .016, (IRONP, .5), seg=6) for q in (-.06, .06)]
    c = Vector((0, 0, AX)); at = lambda a, y, h=0.0: c + Vector((math.cos(a) * (.60 + h), y, math.sin(a) * (.60 + h)))
    # what has grown on it, so that you can see it turn
    for a, y, r in ((1.0, -.20, .10), (1.18, -.10, .075), (.92, -.03, .06), (1.24, -.27, .055), (2.75, .46, .085), (2.95, .40, .06), (-.8, -.45, .08), (-.62, -.38, .055)): b.barnacle(at(a, y, .0 if abs(y) < .3 else -.02), (math.cos(a), 0, math.sin(a)), r, seg=8)
    b.dome(at(1.75, .0, .015), (math.cos(1.75), 0, math.sin(1.75)), .085, .07, ('#E3C088', .1), seg=8)
    for a, y, k in ((2.1, -.50, 'olive'), (2.28, -.44, 'bottle')): cc = WEED[k]; frond(b, [at(a + .34 * t, y + .06 * math.sin(t * 3), .03) for t in (0, 1, 2, 3)], [.05, .085, .08, .045], grad([mix(cc[0], cc[1], .3), cc[1], cc[2]], .5), per=2, up=(math.cos(a + .5), 0, math.sin(a + .5)), lite=True)
    crook(b, .008, 1.4); P = Bag(n + 'p'); y0 = -.79; bx(P, (.0, y0, AX + .20), (.80, .27, .06), plank('#C98B4E', '#7A4A2A', 3), rot=(math.pi / 2, .05, 0), nx=3, bev=.02, under=True); bx(P, (.02, y0 + .01, AX - .24), (.72, .20, .06), plank('#B97A42', '#6E4226', 4), rot=(math.pi / 2, -.09, 0), nx=3, bev=.02, under=True)
    return A(n, {'roll': (tuple(c * U), [b.obj()]), 'plug': (tuple(c * U), [P.obj()])}, ao=.05)


@prop
def washNet(n):
    """a net that went round and round until it was a parcel. Somewhere there is an end"""
    R = random.Random(12); NB, NO = ('#2F7F92', '#7CC4C2'), ('#D9682E', '#F6A662'); parts = {}; H = .74
    body = lambda a, t: Vector((math.cos(a) * math.sin(t) * .84, math.sin(a) * math.sin(t) * .70, H * .82 + math.cos(t) * H * .84))
    b = Bag(n); rows, cols = [], []; S = 26
    for i in range(1, 12): t = math.pi * i / 12 * .93; rows.append([body(TAU * j / S, t) * (1) + Vector((nz((j * .7, i, 0), .6, 2), nz((j * .7, i, 4), .6, 3), 0)) * .06 for j in range(S)]); cols.append([(mix('#1E4650', '#2C6672', .5 + .8 * nz((j * .5, i * .7, 1), .9, 5)), .15) for j in range(S)])
    for r in rows:
        for p in r: p.z = max(.0, p.z)
    b.loft(rows[::-1], cols, Vector((0, 0, 0)), Vector((0, 0, H * 1.66)), cb=('#2C6672', .15))
    K1 = 13          # the mesh, pressed on: two families of slanting cords, with knots
    for s in (-1, 1):
        for i in range(K1): P = [body(TAU * i / K1 + s * t * .55, .12 + t * .62) * 1.0 for t in [q / 7 * 4.0 for q in range(8)]]; P = [p + (p - Vector((0, 0, H * .8))).normalized() * .018 for p in P if p.z > .01]; b.tube(P, .021, lambda t, s=s: (mix(NB[0], NB[1], .35 + .3 * (s > 0) + .2 * math.sin(t * 19)), .2), seg=4, per=2, caps=(0, 0))
    for i in range(40): a, t = R.uniform(0, 6.28), R.uniform(.15, 1.9); p = body(a, t); b.dome(p, (p - Vector((0, 0, H * .8))), .042, .034, (NB[1], .2), seg=5)
    for a, t, c_, r in ((-1.2, .62, '#F2C94A', .155), (-2.3, .95, '#D8603A', .135), (.4, .55, '#E9DFC6', .12), (2.0, .7, '#D8603A', .14)): p = body(a, t); m_ = (p - Vector((0, 0, H * .8))).normalized(); bob(b, p + m_ * .07, r, c_, (m_ + pol(.7, a + 1.4)).normalized())
    shell_fan(b, body(-1.75, 1.25) - Y * .05, .16, '#F6C9BE', '#D9626A', rot=1.2, S=9); parts['ball'] = (None, [b.obj()])
    # five turns of rope, the first on the outside
    TILT = [(.20, .3, .66), (-.26, 1.7, .60), (.30, 2.9, .74), (-.16, 4.2, .50), (.10, .2, .90)]
    for i, (tl, ph, z) in enumerate(TILT):
        q = Bag(f'{n}t{i}'); g = 1.075 - i * .018; L_ = []; m = 22; c = NO if i % 2 == 0 else ('#C9A66B', '#F0DBA8')
        for j in range(m + 1): a = ph + TAU * 1.04 * j / m; zz = z + tl * math.sin(a - ph + .6) + .05 * j / m; t = math.acos(max(-.95, min(.95, (zz - H * .82) / (H * .84)))); p = body(a, t); L_.append(Vector((p.x * g, p.y * g, zz)) + pol(.045, a))
        cordage(q, L_, .064 - .003 * i, c, per=2, seg=7, turns=2.2, tuft=False); parts[f't{i + 1}'] = ((0, 0, z * U), [q.obj()])
    e = Bag(n + 'e'); p0 = Vector((.62, -.66, .64)); P = [p0, (.80, -.78, .42), (.95, -.98, .13), (.70, -1.20, .07), (.38, -1.12, .07), (.10, -1.24, .07)]; cordage(e, P, .062, NO, per=4, seg=7, turns=2.2); bob(e, (.92, -.96, .17), .16, '#F2C94A', (.7, .5, .45)); parts['end'] = (tuple(p0 * U), [e.obj()]); return A(n, parts, ao=.045)


if __name__ == '__main__':
    ids = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    export('xtideline' if ids else 'tideline', [REG[i](i) for i in REG if not ids or any(i.startswith(q) for q in ids)])
