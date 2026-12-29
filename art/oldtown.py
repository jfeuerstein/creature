"""What is left standing on the old street when the tide goes right out: the plans of houses, knee high, with their floors still in.  Pack `oldtown`.
tools/blender.sh art/oldtown.py                everything -> public/models/oldtown.glb
tools/blender.sh art/oldtown.py plotA          just that  -> public/models/xoldtown.glb (scratch, delete after)

Game units, facing -Y, base at z 0. A plot goes where a door (archA..C) stands: the door's frame fills the gap at its origin, the house lies behind it.
  plotA  a kitchen: check tiles, the range with its kettle on, a chair that has fallen over
  plotB  a bedroom: boards, a brass bed made up in weed, a clock
  plotC  a shop: flagstones, the counter with its scales, three stairs that go up to nothing
  stubA stubB   what is left of a front wall, to stand beside a door
  roadA roadB   cobbles, sinking into the sand at the edges
  oldSign       a boot on a bracket. It was a boot shop. Or somebody was proud of a boot
"""
import deep, tideline
from deep import *
from tideline import plank as _grain

def both(f): return lambda p: f(p if hasattr(p, 'x') else Vector((p * 1.7, p * .9, p * 2.3)))      # tubes ask with a fraction, blocks with a point
def grain(*a, **k): return both(_grain(*a, **k))

REG = {}
def prop(fn): REG[fn.__name__] = fn; return fn
ST = ['#8E877C', '#7C8088', '#A3917A', '#97897E', '#6E727A']
W2, D = 1.78, 3.1                       # half the front, and how deep the house goes


def course(b, p0, p1, H, R, th=.40, w=(.42, .74), gap=None, cap=True):
    """a rubble wall from p0 to p1. H(t) how high it still stands; gap(t, z) True where there is a hole"""
    p0, p1 = Vector((*p0, 0)), Vector((*p1, 0)); L_ = (p1 - p0).length; u = (p1 - p0) / L_; a = math.atan2(u.y, u.x); z = -.10; r = 0
    while z < 2.4:
        h = R.uniform(.26, .36); x = -.05 - .2 * (r % 2)
        while x < L_:
            k = R.uniform(*w); m = min(1, max(0, (x + k / 2) / L_)); t = H(m)
            if z + h * .55 < t and not (gap and gap(m, z + h / 2)):
                last = z + h * 1.5 > t; s = R.uniform(-.03, .03); cube(b, p0 + u * (x + k / 2) + u.cross(Z) * s + Z * (z + h / 2), (k - .035, th * R.uniform(.9, 1.06), h - .02), tide(ST, R, .6, fade=.3), rot=(R.uniform(-.05, .05) * (2 if last else 1), R.uniform(-.05, .05) * (2 if last else 1), a + R.uniform(-.04, .04)), jit=.055, bottom=False)
            x += k
        z += h; r += 1


def shell(b, R, back, side=(.95, .45), lip=.7, win=None):
    """front stubs, two sides falling away from the door, and the back wall, which held up best"""
    lo = lambda a, c, f=2.2: (lambda t: max(.24, a + (c - a) * t + .16 * math.sin(t * 9 * f)))
    for s in (-1, 1): course(b, (s * 1.22, 0), (s * W2, 0), lo(lip, lip * .8), R, w=(.3, .5)); course(b, (s * W2, .1), (s * W2, D), lo(side[0 if s < 0 else 1], .78), R)
    g = (lambda t, z: abs(t * 2 * W2 - W2 - win[0]) < win[1] / 2 and win[2] < z) if win else None
    course(b, (-W2, D), (W2, D), back, R, gap=g)


def weeds(b, R, P):
    for x, y, z, k, c in P: drapes(b, [(x, y - .22, z)], R, (.4, .85), .075, cs=(WEED[c][:3], WEED[c][:3]), k=k)


def drift(b, x, y, r, h, R, sq=(1.3, .9)):
    """sand that came in and stayed"""
    n = 14; f = R.uniform(0, 6); rg = lambda q, z: [Vector((x + math.cos(TAU * j / n) * r * sq[0] * q * (1 + .16 * math.sin(3 * TAU * j / n + f)), y + math.sin(TAU * j / n) * r * sq[1] * q * (1 + .16 * math.sin(2 * TAU * j / n + f)), z)) for j in range(n)]
    s = lambda k: (mix('#C89A62', '#E8C58E', k), .08); b.loft([rg(1, -.02), rg(.8, h * .45), rg(.45, h * .9)], [s(.35), s(.6), s(.85)], None, Vector((x, y, h)), cb=s(.95))


@prop
def plotA(n):
    R = random.Random(41); b = Bag(n); shell(b, R, lambda t: 1.15 + .85 * sm(.2, .55, t) - .75 * sm(.80, .98, t) + .1 * math.sin(t * 23), win=(-.82, .74, .72))
    # the window that looked at the hill
    for x in (-1.20, -.44): bx(b, (x, D - .10, 1.10), (.09, .12, .82), grain('#7FA6A0', '#4E6A62', 3, 2), bev=.02, rot=(0, R.uniform(-.05, .05), 0))
    bx(b, (-.82, D - .16, .70), (.98, .34, .10), grain('#7FA6A0', '#4E6A62', 4), bev=.025, rot=(0, .02, 0)); bx(b, (-.82, D - .10, 1.10), (.05, .07, .78), grain('#7FA6A0', '#4E6A62', 5, 2), bev=.012); bx(b, (-.80, D - .10, 1.12), (.72, .07, .05), grain('#7FA6A0', '#4E6A62', 6), bev=.012, rot=(0, .06, 0))
    b.dome((-.62, D - .22, .76), Z, .10, .11, ('#C4506A', .5), seg=7); b.dome((-1.02, D - .24, .75), Z, .085, .15, ('#5F8FA0', .6), seg=8)
    # check tiles, and the ones that went
    N, M_ = 8, 6; tw, td = 3.16 / N, 2.62 / M_
    for i in range(N):
        for j in range(M_):
            x, y = -1.58 + tw * (i + .5), .30 + td * (j + .5)
            if math.hypot(x - 1.5, (y - .5) * 1.0) < 1.02 or R.random() < .06: continue
            c = ('#E9DEC4', '#3F7F86')[(i + j) % 2]; bx(b, (x, y, .05 + R.uniform(-.02, .015)), (tw - .03, td - .03, .07), (mix(c, '#7A8A6A', R.uniform(0, .22)), .42), rot=(R.uniform(-.03, .03), R.uniform(-.03, .03), R.uniform(-.03, .03)), bev=.016)
    b.add([Vector((x, y, .025)) for x, y in ((-1.6, .2), (1.6, .2), (1.6, 2.95), (-1.6, 2.95))], [(0, 1, 2, 3)], [('#9A7C58', .1)] * 4); drift(b, 1.25, .55, .95, .20, R)
    # the range, the color of a boiler, with its kettle on
    iron = both(lambda p: (mix('#2E3438', '#8A4E32', .62 * sm(.0, .45, nz(p, 3.1, 4))), .45)); cx, cy = .72, D - .62
    bx(b, (cx, cy, .52), (1.12, .68, .82), iron, bev=.05, nx=2); bx(b, (cx, cy - .02, .96), (1.24, .80, .09), iron, bev=.03, nx=2)
    for x, w, h in ((cx - .26, .46, .40), (cx + .30, .36, .40)): bx(b, (x, cy - .36, .54), (w, .05, h), (mix('#3E474A', '#96573A', .25), .5), bev=.02); b.tube([(x - w * .28, cy - .42, .66), (x + w * .28, cy - .42, .66)], .022, ('#D9A53C', .7), seg=5, per=1)
    bx(b, (cx - .26, cy - .37, .27), (.42, .04, .10), ('#17191A', .1), bev=.01); b.tube([(cx + .40, D - .42, .98), (cx + .40, D - .40, 1.7), (cx + .46, D - .38, 2.12)], [.115, .11, .12], iron, seg=8, per=2); b.tube([(cx + .40, D - .41, 1.42), (cx + .40, D - .41, 1.50)], [.14, .14], ('#B0633A', .4), seg=8, per=1)
    k = Vector((cx - .22, cy - .02, 1.0)); kc = ('#5FA39B', .72); turn(b, [(.17, 0), (.24, .05), (.255, .15), (.21, .26), (.12, .31), (.10, .33)], [dk(kc), kc, kc, kc, lt(kc), lt(kc)], S=12, c=k, bot=0, top=.35); b.dome(k + Z * .345, Z, .045, .06, ('#D9A53C', .7), seg=6); b.tube([k + Vector((-.20, -.02, .10)), k + Vector((-.36, -.03, .20)), k + Vector((-.42, -.03, .31))], [.055, .04, .034], kc, seg=6, per=2); b.tube([k + Vector((-.15, 0, .28)), k + Vector((-.10, 0, .48)), k + Vector((.10, 0, .48)), k + Vector((.15, 0, .28))], .022, ('#3A4144', .5), seg=5, per=2)
    turn(b, [(.15, 0), (.17, .03), (.17, .13)], [('#4A3A34', .5)] * 3, S=10, c=(cx + .24, cy - .10, 1.0), bot=0, top=.10); b.tube([(cx + .38, cy - .16, 1.10), (cx + .72, cy - .30, 1.13)], [.028, .032], ('#8A5E38', .2), seg=5, per=1)
    # a chair, on its back, with somebody living under it
    cb = b; i0 = len(cb.V); wd = grain('#D8603A', '#8A3A24', 12)
    bx(cb, (0, 0, .46), (.52, .50, .07), wd, bev=.03, under=True)
    for x in (-.21, .21):
        for y in (-.20, .20): cb.tube([(x, y, .44), (x * 1.12, y * 1.12, 0)], [.036, .028], wd, seg=5, per=1)
        cb.tube([(x, .22, .48), (x * 1.05, .30, 1.02)], [.036, .03], wd, seg=5, per=1)
    for z in (.70, .92): bx(cb, (0, .245 + (z - .48) * .14, z), (.46, .04, .11), wd, bev=.015)
    lay(cb, i0, loc=(-.92, .95, .30), rot=(1.62, .05, .55)); hermit = Vector((-.50, .55, .06)); turn(b, [(.10, 0), (.13, .05), (.10, .12), (.05, .18)], [('#E9B27A', .4), ('#F4DDB8', .4), ('#D98A5A', .4), ('#F4DDB8', .4)], S=9, c=hermit, top=.22)
    weeds(b, R, [(-1.55, 2.86, 1.02, 3, 'olive'), (.35, 2.9, 1.86, 3, 'mustard'), (1.55, 2.9, 1.1, 2, 'olive'), (-1.78, 1.2, .8, 2, 'mustard')]); acornish(b, R); return A(n, [b.obj()], ao=.05)


def acornish(b, R, k=16):
    """barnacles along the foot of the front and the sides"""
    for _ in range(k): s = R.choice((-1, 1)); t = R.uniform(0, 1); b.barnacle((s * (1.3 + .4 * t), -.23, R.uniform(.1, .5)), -Y, R.uniform(.05, .085), seg=5)


@prop
def plotB(n):
    R = random.Random(52); b = Bag(n); shell(b, R, lambda t: 1.75 - .9 * sm(.25, .75, t) + .5 * sm(.86, 1, t) + .08 * math.sin(t * 21), side=(1.1, .5))
    # wallpaper, where the back wall kept its plaster
    P = [(-1.5, .35), (-.62, .35), (-.50, .82), (-.72, 1.10), (-.95, 1.30), (-1.12, 1.52), (-1.5, 1.55)]; w = lambda u, v, k=0.0: Vector((u, D - .235 - k, v)); plate(b, w, P, .03, lambda u, v: (mix('#E7A79A', '#C98A86', .5 + .5 * math.sin(u * 22)), .15), edge=('#EFE2C8', .1), bev=.02)
    for u, v in ((-1.32, .60), (-1.0, .78), (-1.3, .98), (-.80, .56), (-1.02, 1.16), (-1.34, 1.36)): b.dome(w(u, v, .03), -Y, .055, .018, ('#8E3F4A', .2), seg=6); b.dome(w(u + .05, v - .07, .03), -Y, .03, .014, ('#6F8F5C', .2), seg=5)
    b.dome(w(-.86, .98, .04), -Y, .11, .03, ('#D9A53C', .6), seg=9); b.dome(w(-.86, .98, .055), -Y, .08, .03, ('#5B4A44', .3), seg=8)     # a small round picture, facing the other way for good
    x = -1.58
    while x < 1.55:
        k = R.uniform(.24, .34); y0, y1 = .28 + R.uniform(0, .1), 2.86; y0 = .95 + R.uniform(-.1, .3) if x > .7 else y0; bx(b, (x + k / 2, (y0 + y1) / 2, .045 + R.uniform(-.012, .012)), (k - .025, y1 - y0, .07), grain(R.choice(['#C08A58', '#B07C4E', '#CE9A66']), '#6E4A34', R.random() * 9, 1), ny=4, bev=.014, rot=(0, R.uniform(-.03, .03), R.uniform(-.008, .008))); x += k
    drift(b, 1.2, .5, .9, .17, R)
    # the bed. Brass, and made up, if not by anybody
    br = ('#D9A53C', .72); bc, bw, bl = Vector((.55, 1.75, 0)), .62, 1.95
    for y, h in ((bl / 2, 1.22), (-bl / 2, .74)):
        for s in (-1, 1): b.tube([bc + Vector((s * bw, y, 0)), bc + Vector((s * bw, y, h))], [.045, .04], br, seg=6, per=1); b.dome(bc + Vector((s * bw, y, h + .02)), Z, .07, .10, br, seg=7)
        b.tube([bc + Vector((-bw, y, h * .94)), bc + Vector((0, y, h * 1.06)), bc + Vector((bw, y, h * .94))], .032, br, seg=5, per=3); b.tube([bc + Vector((-bw, y, .40)), bc + Vector((bw, y, .40))], .028, br, seg=5, per=1)
        for q in (-.36, -.12, .12, .36): b.tube([bc + Vector((q * bw * 1.7, y, .40)), bc + Vector((q * bw * 1.7, y, h * .99))], .018, br, seg=4, per=1)
    quilt = ['#5E8F5C', '#A8B04A', '#3F7F6A', '#C9B24C', '#6FA08A']
    for i in range(4):
        for j in range(5): b.tube([bc + Vector((-.46 + .306 * i, -.80 + .29 * j, .47)), bc + Vector((-.46 + .306 * i, -.79 + .29 * j, .50 + .03 * math.sin(i * 2 + j)))], [.19, .13], (quilt[(i * 2 + j) % 5], .3), seg=6, per=1)
    bx(b, bc + Vector((0, -.05, .42)), (1.16, 1.8, .14), ('#D8CDB0', .1), bev=.05, nx=2, ny=3); bx(b, bc + Vector((0, .74, .58)), (.86, .34, .18), ('#F1E7D2', .12), bev=.08, nx=3, rot=(.12, 0, .04)); fivearm(b, bc + Vector((-.02, .68, .69)), .20)
    # what the time was
    k = Vector((-1.18, 2.42, 0)); wc = grain('#8A4E32', '#4E2A20', 8, 2); bx(b, k + Z * .62, (.38, .30, 1.2), wc, bev=.03, rot=(0, .05, .10)); bx(b, k + Vector((.05, 0, 1.38)), (.50, .36, .44), wc, bev=.04, rot=(0, .05, .10)); b.dome(k + Vector((.03, -.20, 1.38)), Vector((-.1, -1, 0)), .165, .03, ('#F4EBD3', .4), seg=12); f = k + Vector((.03, -.235, 1.38)); b.tube([f, f + Vector((.0, 0, .10))], .012, ('#2F2924', .2), seg=3, per=1); b.tube([f, f + Vector((-.10, .01, .05))], .012, ('#2F2924', .2), seg=3, per=1); b.dome(k + Vector((0, -.17, .62)), Vector((-.1, -1, 0)), .09, .03, br, seg=9)
    weeds(b, R, [(-.3, 2.9, 1.2, 3, 'olive'), (1.6, 2.9, 1.2, 2, 'mustard'), (-1.78, 1.6, .95, 2, 'olive')]); acornish(b, R); return A(n, [b.obj()], ao=.05)


def fivearm(b, p, r):
    """somebody in the bed"""
    for i in range(5): a = TAU * i / 5 + .3; b.tube([p, p + pol(r * .6, a, .01), p + pol(r, a + .12, -.03)], [.062, .05, .026], ('#E2794F', .35), seg=6, per=2, flat=.7)
    b.dome(p + Z * .02, Z, .07, .04, ('#F2A074', .35), seg=8)


@prop
def plotC(n):
    R = random.Random(63); b = Bag(n); shell(b, R, lambda t: .7 + 1.15 * sm(.45, .72, t) + .1 * math.sin(t * 19), side=(.5, 1.25), win=None)
    for i in range(5):
        for j in range(4):
            x, y = -1.24 + .62 * i, .56 + .64 * j
            if math.hypot(x + 1.4, y - .5) < .9: continue
            bx(b, (x + R.uniform(-.02, .02), y, .04 + R.uniform(-.02, .02)), (.59 * R.uniform(.92, 1), .60, .08), (R.choice(['#9A938A', '#8A8C92', '#A89A86', '#7E8086']), .3), rot=(R.uniform(-.03, .03), R.uniform(-.03, .03), R.uniform(-.05, .05)), bev=.03)
    b.add([Vector((x, y, .02)) for x, y in ((-1.6, .2), (1.6, .2), (1.6, 2.95), (-1.6, 2.95))], [(0, 1, 2, 3)], [('#9A7C58', .1)] * 4); drift(b, -1.2, .55, .95, .2, R)
    # stairs: three of them, and then the sky
    for i in range(4): bx(b, (1.22, 1.35 + .40 * i, .17 + .30 * i), (.86, .46, .32), tide(ST, R, .4) if i < 1 else grain('#B07C4E', '#6E4A34', 20 + i), bev=.03, rot=(0, R.uniform(-.02, .02), 0), under=True); bx(b, (1.22, 1.62 + .40 * i, .12 + .15 * i), (.78, .10, .24 + .30 * i), grain('#8A5E44', '#5A3A2C', 30 + i, 2), bev=.02)
    for i in (0, 2): b.tube([(.84, 1.22 + .4 * i, .30 + .3 * i), (.82, 1.22 + .4 * i, .98 + .3 * i)], [.038, .032], ('#D8CDB0', .2), seg=6, per=1); b.dome((.82, 1.22 + .4 * i, 1.0 + .3 * i), Z, .06, .07, ('#D8CDB0', .2), seg=6)
    b.tube([(.82, 1.16, .92), (.82, 2.10, 1.62)], [.035, .035], ('#7FA6A0', .3), seg=5, per=1)
    # the counter, and what a pound of something weighed
    c = Vector((-.62, 1.75, 0)); g = grain('#4F7F86', '#2F565C', 14); bx(b, c + Z * .40, (1.62, .54, .72), g, bev=.03, nx=3); bx(b, c + Z * .80, (1.80, .70, .09), grain('#D9A566', '#8E6038', 15), bev=.03, nx=4, rot=(0, -.02, 0))
    for i in range(3): bx(b, c + Vector((-.52 + .52 * i, -.285, .42)), (.42, .04, .44), grain('#5F939A', '#3A666C', 16 + i, 2), bev=.02); b.dome(c + Vector((-.52 + .52 * i, -.31, .44)), -Y, .035, .035, ('#D9A53C', .7), seg=6)
    br = ('#D9A53C', .72); s = c + Vector((.10, -.02, .85)); turn(b, [(.16, 0), (.15, .05), (.05, .08), (.035, .40)], [br] * 4, S=10, c=s, bot=0, top=.42); b.tube([s + Vector((-.36, 0, .32)), s + Vector((0, 0, .44)), s + Vector((.36, 0, .50))], .026, br, seg=5, per=2)
    for e, z in ((-.36, .32), (.36, .50)):
        q = s + Vector((e, 0, z)); turn(b, [(.05, -.24), (.15, -.21), (.17, -.17)], [br, br, lt(br)], S=10, c=q, bot=-.24, top=-.21)
        for a in (.5, 2.6, 4.7): b.tube([q, q + pol(.155, a, -.18)], .009, ('#8A6A3A', .4), seg=3, per=1)
    b.dome(s + Vector((-.36, 0, .11)), Z, .10, .09, ('#8E3F5A', .4), seg=8); [b.dome(s + Vector((.36 + dx, dy, .33)), Z, .05, .05, ('#EFE6D4', .4), seg=6) for dx, dy in ((-.05, 0), (.05, .03), (0, -.06))]
    for i, (h, c_) in enumerate(((.30, '#A9D0C6'), (.22, '#E3A93C'), (.34, '#C4506A'))): p = c + Vector((-.76 + .20 * i, .10, .85)); turn(b, [(.075, 0), (.085, .03), (.08, h * .7), (.05, h * .86), (.055, h)], [(c_, .75)] * 5, S=9, c=p, bot=0, top=h)
    weeds(b, R, [(.9, 2.9, 1.8, 3, 'mustard'), (-1.2, 2.9, .72, 2, 'olive'), (1.78, 1.2, 1.1, 2, 'olive')]); acornish(b, R); return A(n, [b.obj()], ao=.05)


def stub(n, seed, tops, c):
    R = random.Random(seed); b = Bag(n); course(b, (0, 0), (1.25, 0), lambda t: tops[0] + (tops[1] - tops[0]) * t + .12 * math.sin(t * 13 + seed), R, th=.42); cube(b, (1.45, -.42, .10), (.46, .36, .28), tide(ST, R, .5), rot=(.2, .1, .5), bottom=False)
    weeds(b, R, [(.35, 0, tops[0] - .05, 3, c)]); [b.barnacle((R.uniform(.1, 1.1), -.24, R.uniform(.1, .45)), -Y, R.uniform(.05, .08), seg=5) for _ in range(6)]; return A(n, [b.obj()], ao=.05)
@prop
def stubA(n): return stub(n, 71, (1.25, .45), 'olive')
@prop
def stubB(n): return stub(n, 82, (.80, .35), 'mustard')


def road(n, seed):
    """no edge to it: toward the sides and the ends the stones go under, one by one"""
    R = random.Random(seed); b = Bag(n); y = -2.3; r = 0
    while y < 2.3:
        h = R.uniform(.46, .58); x = -2.5 + .25 * (r % 2)
        while x < 2.5:
            w = R.uniform(.5, .84); cx, cy = x + w / 2, y + h / 2; e = max(abs(cx) / 2.35, abs(cy) / 2.75) + .22 * nz((cx, cy, 0), .9, seed); s = sm(.70, 1.12, e)
            if s < .97 and R.random() > .04 + .25 * s:
                c = R.choice(['#8A8580', '#77787E', '#9A8C7A', '#6E6C70', '#A2907A', '#857A78', '#66707A']); brick(b, (cx, cy, .02 - s * .10), X, Y, Z, w - .06, h - .06, R.uniform(.08, .12), lambda p, c=c, s=s: (mix(mix(c, '#B3C0BE', .3 * sm(.0, .5, nz(p, 2, 3))), '#B98E5E', s * .7), .34 - .25 * s), jit=.06)
            x += w
        y += h; r += 1
    for _ in range(4): p = Vector((R.uniform(-1.6, 1.6), R.uniform(-1.8, 1.8), .11)); b.barnacle(p, Z, .06, seg=5)
    return A(n, [b.obj()], ao=.03)
@prop
def roadA(n): return road(n, 14)
@prop
def roadB(n): return road(n, 27)


@prop
def oldSign(n):
    R = random.Random(91); b = Bag(n); ir = both(lambda p: (mix('#3E5452', '#8A5238', .6 * sm(.0, .45, nz(p, 2.4, 6))), .4)); q = lambda x, z: Vector((x + z * -.07, 0, z)); cube(b, (0, 0, .10), (.62, .62, .26), tide(ST, R, .5), bottom=False); b.tube([q(0, .1), q(0, 1.3), q(0, 2.85)], [.085, .065, .055], ir, seg=7, per=2); b.dome(q(0, 2.86), Z, .085, .12, ('#D9A53C', .6), seg=7)
    b.tube([q(0, 2.62), q(.6, 2.66), q(1.18, 2.60)], [.045, .038, .03], ir, seg=5, per=2); b.tube([q(.04, 2.10), q(.22, 2.42), q(.62, 2.62)], [.03, .03, .025], ir, seg=5, per=3)
    for x in (.42, 1.02): b.tube([q(x, 2.62), q(x, 2.42)], .016, ir, seg=4, per=1)
    at = lambda u, v, w=0.0: q(.72 + u, 1.95 + v) - Y * (.05 + w); B = [(-.30, .46), (.08, .46), (.09, .10), (.22, -.02), (.42, -.10), (.44, -.28), (.40, -.34), (-.02, -.34), (-.05, -.28), (-.12, -.34), (-.32, -.34), (-.31, 0)]
    red = lambda u, v: (mix('#BE4E31', '#8A5238', .5 * sm(.0, .5, nz((u, v, 0), 4, 2))), .4); plate(b, at, soft(B, 1), .10, red, edge=('#7E3322', .3), bev=.03, back=True); plate(b, lambda u, v, w=0.0: at(u, v, w + .10), [(-.31, .46), (.09, .46), (.09, .34), (-.31, .34)], .02, ('#F1E2BE', .3), bev=.01); [b.dome(at(-.02, .24 - .11 * i, .11), -Y, .026, .02, ('#D9A53C', .7), seg=6) for i in range(4)]
    drapes(b, [q(.2, 2.60), q(.9, 2.60), q(-.02, 2.0)], R, (.5, 1.0), .06); [b.barnacle(q(0, .4 + .16 * i) + Vector((.03 * (i % 2), -.075, 0)), -Y, .055, seg=5) for i in range(5)]; return A(n, [b.obj()], ao=.05)


if __name__ == '__main__':
    ids = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    export('xoldtown' if ids else 'oldtown', [REG[i](i) for i in REG if not ids or any(i.startswith(q) for q in ids)])
