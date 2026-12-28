"""Dot, Tuck and Fen Small, Marguerite, and the gull on the post."""
from people_kit import *
from people_kit import _grid, _orient


def nod(P, names, piv, rot):
    """turn finished parts together about a point"""
    M = Matrix.Translation(V(piv)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Translation(-V(piv))
    for n in names:
        p, objs = P[n]; P[n] = (tuple(M @ V(p)), objs)
        for o in objs: o.data.transform(M); o.data.update()


def drape(F, c, axis, ang, lift, seg=26, rings=7, f0=0.0):
    """rows of points lying over a head, out to ang(azimuth) from axis; azimuth 0 is the front, + goes to the right"""
    ax = V(axis).normalized(); fr = (V((0, -1, 0)) - ax * -ax.y).normalized(); sd = fr.cross(ax) * -1; rows = []
    if sd.x < 0: sd = -sd
    for i in range(rings + 1):
        row = []
        for k in range(seg + 1):
            a = 2 * PI * k / seg; t = (f0 + (1 - f0) * i / rings) * ang(a); d = ax * math.cos(t) + (fr * math.cos(a) + sd * math.sin(a)) * math.sin(t); p, n = F.ray(V(c) + d * .09, -d); row.append(p + (n + d).normalized() * (lift(i / rings, a) if callable(lift) else lift))
        rows.append(row)
    return rows


def finhand(n, pts, r, mat, palm, fan=(-.8, -.3, .2, .7), L=.0125, w=.0040, **k):
    """arm that ends in a soft fan of a fin. palm: direction the hand faces"""
    P = [V(p) for p in pts]; d = (P[-1] - P[-2]).normalized(); s = d.cross(V(palm)).normalized(); e = P[-1]; o = [sweep(n + 'a', P, r, mat), ell(n + 'p', e + d * r[-1] * .5, r[-1] * 1.15, mat, dents=0)]
    for i, t in enumerate(fan): q = d * math.cos(t) + s * math.sin(t); l = L * (1.0 - .22 * abs(t)); o.append(sweep(n + f'f{i}', [e, e + q * l * .6, e + q * l + V(palm) * .0012], [w * .9, w, w * .74], mat, flat=.8))
    k.setdefault('dents', 2); return fuse(n, o, vox=.00105, smooth=4, dent=.0008, **k)


def shanny(skin, belly, spot, lid, k=1.0, wide=1.0, look=(0, -1, .05), er=.0108, lida=.92, seed=1, iris='#C9762E', mouth=.0155, curl=.36, skew=.0, bare=(1, 1)):
    """a young shore-pool blenny on its two front fins: big head, eyes on top, mouth nearly too wide for it"""
    C = clay; P = {}; r = random.Random(seed); H = V((0, -.0030, .0600)); neck = (0, .0005, .0410)
    prof = [(0, .0085), (.0110, .0085), (.0165, .0120), (.0185, .0190), (.0172, .0270), (.0142, .0345), (.0118, .0410), (0, .0430)]
    tor = lathe('tor', [(x * wide, z) for x, z in prof], C(skin), seg=36, dents=4, dent=.0010); bend(tor, lambda c: V((c.x, c.y * .94 - .0012 * max(0, 1 - abs(c.z - .019) / .012) * (c.y < 0), c.z))); S = Surf(tor); body = [fine(tor, 1.2)]
    body.append(fine(pad('bib', Face(S, (0, 0, .0215)), lambda a: .0128 * wide * (1 + .22 * abs(math.sin(a)) - .05), C(belly), lift=.0012, seg=26, rings=5), 1.1))
    # legs and feet: the two fins it props itself up on
    for s in (-1, 1):
        body.append(sweep(f'lg{s}', [(s * .0085 * wide, .000, .0150), (s * .0098 * wide, -.0012, .0070), (s * .0100 * wide, -.0024, .0042)], [.0070, .0058, .0052], C(skin), seg=14, per=5, dents=1))
        if bare[(s + 1) // 2]:
            a = V((s * .0100 * wide, -.0030, .0040)); body.append(fuse(f'ft{s}', [ell('f0', a, (.0062, .0068, .0040), C(skin), dents=0)] + [sweep(f'f{i}', [a, a + V((math.sin(t) * .0070, -math.cos(t) * .0070, -.0008)), a + V((math.sin(t) * .0118, -math.cos(t) * .0118, -.0016))], [.0036, .0034, .0024], C(skin)) for i, t in enumerate((-.62 + s * .22, 0 + s * .22, .62 + s * .22))], vox=.0010, smooth=3, dents=0))
    P['body'] = (None, body)
    # head
    hs = [ell('h0', H, (.0262, .0240, .0215), C(skin)), ell('h1', H + V((0, -.004, -.0085)), (.0268, .0225, .0135), C(skin)), ell('h2', H + V((0, -.0165, -.0070)), (.0185, .0115, .0110), C(skin))] + [ell(f'he{s}', H + V((s * .0130, -.0100, .0125)), (.0112, .0112, .0105), C(skin)) for s in (-1, 1)]
    sk = fuse('skull', hs, vox=.0013, smooth=7, dents=5, dent=.0012); F = Surf(sk); head = [fine(sk, 1.7)]; f_ = lambda x, z: F.ray((x, -.2, H.z + z), (0, 1, 0))[0]
    jw = pad('jaw', Face(F, H + V((0, 0, -.0130)), d=(0, -1, -.25)), lambda a: 1 / math.sqrt((math.cos(a) / .0205) ** 2 + (math.sin(a) / .0098) ** 2), C(belly), lift=.0011, sink=.0006, seg=30, rings=6, k=5); head.append(fine(jw, 1.4)); FJ = Surf(sk, jw)
    for s in (-1, 1):
        head.append(ell(f'nl{s}', f_(s * .0034, .0010) + V((0, .0002, 0)), (.0012, .0010, .0014), C(spot), sub=1, dents=0)); head.append(ell(f'ck{s}', f_(s * .0205, -.0060) + V((-s * .0008, .0006, 0)), (.0052, .0034, .0040), C('#E8897A'), rot=(0, 0, s * .75), sub=3, dents=0))
    for i in range(9):      # speckles, never two alike
        s = 1 if i % 2 else -1; a = r.uniform(.9, 2.6); z = r.uniform(-.006, .012); q, n = F.ray(H + V((s * math.sin(a) * .08, -math.cos(a) * .08, z)), (-s * math.sin(a), math.cos(a), 0)); R_ = r.uniform(.0022, .0042); head.append(gem(f'sp{i}', F, q, lambda t, R_=R_, i=i: R_ * (1 + .25 * math.sin(2 * t + i) + .12 * math.sin(3 * t)), C(spot), lift=.0008, seg=9, rings=1, sink=.0003))
    P['head'] = (neck, head)
    # eyes
    E = [H + V((s * .0132, -.0150, .0142)) for s in (-1, 1)]; op, sh = [], []
    for s, e in zip((-1, 1), E): op += ball_eye(f'e{s}', e, er, look=(look[0] - s * .06, look[1], look[2]), pupil=.52, iris=iris, irisr=.80, lid=lid, lidup=(s * .16, .16, 1), lida=lida, sparkr=.20, spark=(-.34, .36)); sh += shut_eye(f'e{s}', e, er, lid, sag=.32, th=.0013)
    ec = tuple(H + V((0, -.016, .0142))); P['eyes_open'] = (ec, op); P['eyes_shut'] = (ec, sh)
    mm = mouths(Face(FJ, H + V((0, 0, -.0082)), d=(0, -1, -.05)), mouth, min(mouth * .95, .0122), th=.0016, curl=curl, skew=skew, lip=spot, wob=.05, lift=.0024)
    for n, v in mm.items(): P[n] = (tuple(H + V((0, -.027, -.0082))), v)
    # tail with its long fin
    tp = [(0, .0120, .0165), (.0010, .0240, .0110), (.0045, .0350, .0105), (.0100, .0420, .0165), (.0120, .0440, .0250)]; tl = sweep('tl', tp, [.0100, .0082, .0062, .0046, .0032], C(skin), seg=16, per=7, dents=2, dent=.0008); T = [fine(tl, 1.1)]; rows = []; m = 15
    for i in range(m + 1):
        t = i / m; g = t * (len(tp) - 1); j = min(len(tp) - 2, int(g)); c = K._cr(*[V(tp[max(0, min(len(tp) - 1, j + a))]) for a in (-1, 0, 1, 2)], g - j); R_ = .0085 - .0055 * t; u = V((-.10, .30 - .9 * t, 1 - .5 * t)).normalized() if t < .6 else V((.1, .85, .35)).normalized(); h = (.0062 + .0016 * (i % 2)) * (1 - .15 * t); rows.append([c + u * R_ * .6, c + u * (R_ + h * .5), c + u * (R_ + h)])
    T.append(keep(sheet('tf', rows, C(spot), thick=lambda i, j: .0026 - .0004 * j))); e = V(tp[-1]); T.append(fuse('tfan', [sweep(f'q{i}', [e, e + V((math.sin(a) * .0085, .0010, math.cos(a) * .0085)), e + V((math.sin(a) * .0140, .0030, math.cos(a) * .0140))], [.0030, .0034, .0022], C(spot), flat=.8) for i, a in enumerate((-.65, -.1, .45, .95))], vox=.0010, smooth=3, dents=0))
    P['tail'] = ((0, .0110, .0170), T)
    return P, S, F, FJ, H, E, neck


def backfin(P, F, S, col, z0, z1, H):
    """the ragged fin down the back of head and coat"""
    rows = []; G = F
    for i in range(12): t = i / 11; z = z0 + (z1 - z0) * t; q, n = G.ray((0, .2, z), (0, -1, 0)); h = .0062 + .0016 * (i % 2) - .004 * (t < .05); rows.append([q - V((0, .0022, 0)), q + V((0, h * .5, .0004)), q + V((0, h, .0020))])
    P['head'][1].append(keep(sheet('bf', rows, clay(col), thick=.0026)))


def dot():
    C = clay; SK, BL, SP, LID, RED, NAVY, CREAM = '#D49A52', '#F1DDB0', '#8C5A2C', '#B9803E', '#D6402F', '#2F4F6E', '#F3EAD6'
    P, S, F, FJ, H, E, neck = shanny(SK, BL, SP, LID, look=(.02, -1, -.06), lida=1.10, seed=4, iris='#3F8F7C', mouth=.0170, curl=.34, skew=.10)
    # jersey, striped, a size up and proud of it
    body = P['body'][1]; rows = []; zs = [.0135 + (.0405 - .0135) * i / 12 for i in range(13)]
    for i, z in enumerate(zs): rows.append([(lambda q, n: q + n * (.0022 + (.0012 if i == 0 else 0)) + V((0, 0, .0010 * math.sin(3 * a) * (1 - i / 12))))(*S.ray((.08 * math.cos(a), .08 * math.sin(a), z), (-math.cos(a), -math.sin(a), 0))) for a in [2 * PI * k / 26 for k in range(27)]])
    o, src = tiles('jersey', rows, lambda i, j: C(NAVY) if i % 4 in (1, 2) else C(CREAM)); tile_done(o, src, surf=S); body += [o, ring('hem', (0, -.0004, .0136), (.0195, .0184), .0021, C(NAVY), n=18, dents=0), ring('col', (0, -.0002, .0405), (.0125, .0120), .0026, C(NAVY), n=14, dents=0)]
    # bandana, knotted behind, tails flying
    ang = lambda a: 1.10 - .32 * math.cos(a) + .05 * math.sin(3 * a); rw = drape(F, H + V((0, .004, 0)), (0, .28, 1), ang, lambda t, a: .0024 + .0078 * (1 - t) ** 1.1 + .0008 * math.sin(a * 5 + t * 3) * t, seg=26, rings=7); hd = P['head'][1]
    bm = _grid('ban', [r_[:-1] for r_ in rw], C(RED), closed=True); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7); _orient(bm, (0, 0, 1)); ban = keep(K._finish('ban', bm, C(RED), dents=0, lump=.0003)); B = Surf(ban); hd.append(ban); hd.append(keep(sweep('banr', rw[-1], .0021, C('#B8301F'), seg=5, per=1, cap=False, dents=0, lump=0)))
    for i, (a, t) in enumerate(((.35, .55), (-.45, .72), (1.15, .75), (-1.3, .5), (2.0, .55), (-2.1, .8), (3.0, .4), (0, .12), (1.7, .25))): j = int((a % (2 * PI)) / (2 * PI) * 26); hd.append(gem(f'bd{i}', B, rw[int(t * 7)][j], (.0021, .0021), C(CREAM), lift=.0008, seg=8, rings=1, sink=.0003))
    kn = V(rw[-1][15]) + V((0, .0020, .0004)); hd.append(ell('knot', kn, (.0040, .0036, .0034), C(RED), dents=1, dent=.0006, sub=3))
    for i, (dx, dy, dz) in enumerate(((-.013, .010, .004), (-.011, .013, -.008))): tw = [[kn + V((dx, dy, dz)) * t + V((0, .0015 * math.sin(t * 6 + i), (-.5 + j / 2) * (.0036 + .0050 * t))) for j in range(3)] for t in (0, .25, .5, .75, 1)]; hd.append(keep(sheet(f'bt{i}', tw, C(RED), thick=.0024)))
    backfin(P, F, S, SP, H.z + .004, H.z - .016, H)
    for s, n in ((-1, 'browL'), (1, 'browR')): e = E[(s + 1) // 2]; P[n] = (tuple(e + V((0, -.006, .010))), [brow(f'br{s}', [e + V((-s * .0078, -.0084, .0092)), e + V((0, -.0082, .0116)), e + V((s * .0084, -.0034, .0116))], .0023, C('#6E431E'), flat=.8)])
    # fists, or as near as fins come, on hips
    P['armL'] = ((-.0125, 0, .0350), [finhand('aL', [(-.0115, 0, .0350), (-.0265, .0010, .0330), (-.0290, -.0015, .0240), (-.0205, -.0050, .0190)], [.0056, .0056, .0050, .0044], C(SK), (0, -1, .2), fan=(-.5, 0, .5), L=.0090), sweep('slL', [(-.0095, 0, .0352), (-.0160, .0005, .0354), (-.0212, .0009, .0344)], [.0064, .0068, .0070], C(CREAM), seg=14, per=5, dents=0), ring('cfL', (-.0216, .0009, .0343), .0062, .0020, C(NAVY), rot=(0, 1.35, 0), n=12, dents=0)])
    P['armR'] = ((.0125, 0, .0350), [finhand('aR', [(.0115, 0, .0350), (.0265, .0010, .0330), (.0290, -.0015, .0240), (.0205, -.0050, .0190)], [.0056, .0056, .0050, .0044], C(SK), (0, -1, .2), fan=(-.5, 0, .5), L=.0090), sweep('slR', [(.0095, 0, .0352), (.0160, .0005, .0354), (.0212, .0009, .0344)], [.0064, .0068, .0070], C(CREAM), seg=14, per=5, dents=0), ring('cfR', (.0216, .0009, .0343), .0062, .0020, C(NAVY), rot=(0, 1.35, 0), n=12, dents=0)])
    nod(P, [n for n in P if n.startswith(('head', 'eyes', 'mouth', 'brow'))], neck, (-.16, 0, .05)); grow(P, .1 * .95 / .0925); return person('dot', P, tris=7200)


def tuck():
    C = clay; SK, BL, SP, LID, YEL, YD, TEAL, BRASS = '#97A45A', '#E6E2B4', '#5C6A34', '#7F8C48', '#F0B72E', '#CF9420', '#3E7E78', '#C98A3A'
    P, S, F, FJ, H, E, neck = shanny(SK, BL, SP, LID, wide=1.16, look=(.10, -1, .10), lida=.86, seed=9, iris='#B8742C', mouth=.0120, curl=.26, skew=-.10, bare=(0, 0))
    body = P['body'][1]; rows = []; m = 30
    top = lambda a: .0265 + .0085 * max(0, -math.sin(a)) ** 2 + .0030 * max(0, math.sin(a)) ** 2      # dungarees
    for i in range(8): t = i / 7; rows.append([(lambda q, n: q + n * (.0022 if 0 < i < 7 else .0017 if i else .0004))(*S.ray((.08 * math.cos(a), .08 * math.sin(a), .0095 + (top(a) - .0095) * t), (-math.cos(a), -math.sin(a), 0))) for a in [2 * PI * k / m for k in range(m)]])
    bm = _grid('dun', rows, C(TEAL), closed=True); _orient(bm, (0, 0, 1)); bm.normal_update()
    if sum(f.normal.dot(f.calc_center_median() - V((0, 0, .02))) for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    dn = keep(K._finish('dun', bm, C(TEAL), dents=4, dent=.0008, lump=.0004)); D = Surf(S and dn); DS = Surf(dn); body.append(dn)
    fr = lambda x, z: DS.ray((x, -.2, z), (0, 1, 0))[0]; body.append(ribbon('pkt', DS, [fr(-.0068, .0235), fr(0, .0232), fr(.0068, .0235)], .0098, C('#4C938B'), per=2, lift=.0016, across=4))
    for s in (-1, 1): q = [fr(s * .0072, .0322)] + [S.ray((s * x, y, z), (-s * .3, -y * 5, 0))[0] for x, y, z in ((.0085, -.05, .0370), (.0100, .05, .0370), (.0085, .05, .0310))]; body.append(ribbon(f'str{s}', S, q[:2] + [V((s * .0098, 0, .0420))] + q[2:], .0044, C(TEAL), per=3, lift=.0020, across=4)); body.append(ell(f'btn{s}', fr(s * .0072, .0318) + V((0, -.0006, 0)), (.0019, .0012, .0019), C(BRASS, .6), sub=2, dents=0))
    for s in (-1, 1):      # boots like buckets
        a = V((s * .0116, -.0022, 0)); body += [fuse(f'bt{s}', [sweep('b1', [a + V((0, .0010, .0130)), a + V((0, .0008, .0050))], [.0078, .0074], C(YEL, .4)), sweep('b2', [a + V((0, .0010, .0046)), a + V((s * .0012, -.0072, .0042))], [.0072, .0066], C(YEL, .4))], vox=.0011, smooth=4, dents=2, dent=.0008), ell(f'so{s}', a + V((s * .0006, -.0030, .0014)), (.0084, .0128, .0018), C('#8A5F1C'), sub=3, dents=0, power=.8), ring(f'br_{s}', a + V((0, .0010, .0132)), .0080, .0018, C(YD, .4), n=12, dents=0)]
    # sou'wester: his father's
    ang = lambda a: 1.02 - .20 * math.cos(a); rw = drape(F, H + V((0, .003, 0)), (.05, .12, 1), ang, lambda t, a: .0034 + .0125 * (1 - t) ** 1.15 + .0008 * math.cos(a * 6) * t, seg=30, rings=7); hd = P['head'][1]; bm = _grid('sw', [r_[:-1] for r_ in rw], C(YEL, .4), closed=True); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7); _orient(bm, (0, 0, 1)); hat = keep(K._finish('sw', bm, C(YEL, .4), dents=0, lump=.0005)); hd.append(hat); HS = Surf(hat)
    cc = H + V((0, .004, .008)); br = []
    for i in range(4):
        t = i / 3; row = []
        for k in range(30): a = 2 * PI * k / 30; p = V(rw[-1][k]); d = (p - cc); d.z = 0; d.normalize(); L = .0080 + .0060 * (.5 - .5 * math.cos(a)) ** 1.5 + .0100 * max(0, -math.cos(a)) ** 2; row.append(p - d * .0014 + d * L * t + V((0, 0, .0010 + .0026 * t * t * max(0, math.cos(a)) ** 1.5 - .0085 * t ** 1.4 * max(0, -math.cos(a)) - .0030 * t * (1 - abs(math.cos(a))) + .0007 * math.sin(a * 5) * t)))
        br.append(row)
    hd.append(keep(sheet('brim', br, C(YEL, .4), thick=.0026, closed=True))); hd.append(keep(sweep('band', rw[-1], .0022, C(YD, .4), seg=5, per=1, cap=False, dents=0, lump=0)))
    for i in range(4): a = i * PI / 2 + PI / 4; hd.append(keep(ribbon(f'sm{i}', HS, [rw[1][int(a / (2 * PI) * 30)], rw[3][int(a / (2 * PI) * 30)], rw[6][int(a / (2 * PI) * 30)]], .0024, C(YD, .4), per=2, lift=.0010, across=4)))
    hd.append(ell('knob', V(rw[0][0]) + V((0, 0, .0006)), (.0036, .0036, .0022), C(YD, .4), sub=2, dents=0))
    # round glasses, mended at the bridge
    for s, e in zip((-1, 1), E): hd.append(hoop(f'gl{s}', e + V((s * .0004, -.0118, -.0010)), .0118, .0016, C('#8C4A2A', .5), rot=(PI / 2 + .04, 0, s * .10), n=18)); q = e + V((s * .0120, -.0112, .0002)); hd.append(roll(f'ga{s}', [q, q + V((s * .0034, .0080, .0004)), q + V((s * .0036, .0200, -.0006))], .0014, C('#8C4A2A', .5), seg=5))
    b = (E[0] + E[1]) / 2 + V((0, -.0125, .0006)); hd.append(ell('tape', b, (.0030, .0021, .0024), C('#F3EAD6'), sub=2, dents=0))
    for s, n in ((-1, 'browL'), (1, 'browR')): e = E[(s + 1) // 2]; u = .0022 if s > 0 else -.0006; P[n] = (tuple(e + V((0, -.006, .010))), [brow(f'bw{s}', [e + V((-s * .0072, -.0090, .0102 + u)), e + V((0, -.0098, .0116 + u)), e + V((s * .0080, -.0060, .0092 + u * .5))], .0023, C('#46522A'), flat=.8)])
    # one fin to his chin, working it out
    P['armR'] = ((.0145, -.001, .0335), [finhand('aR', [(.0135, -.001, .0335), (.0275, -.0070, .0270), (.0290, -.0215, .0300), (.0205, -.0300, .0370)], [.0054, .0056, .0050, .0044], C(SK), (-.3, .8, .2), fan=(-.55, 0, .55), L=.0090)])
    P['armL'] = ((-.0145, 0, .0335), [finhand('aL', [(-.0135, 0, .0335), (-.0245, -.0010, .0270), (-.0275, -.0040, .0180)], [.0054, .0054, .0044], C(SK), (0, -1, 0), fan=(-.6, -.1, .4), L=.0105)])
    nod(P, [n for n in P if n.startswith(('head', 'eyes', 'mouth', 'brow'))], neck, (.02, .11, 0)); grow(P, .090 / .0935); return person('tuck', P, tris=7600)


def fen():
    C = clay; SK, BL, SP, LID, PINK, CREAM, LILAC, MUST, RED = '#8FAFA8', '#E4EAD6', '#4F7A7C', '#739891', '#E58F86', '#F3EAD6', '#A793C4', '#E3B34A', '#C9452F'
    P, S, F, FJ, H, E, neck = shanny(SK, BL, SP, LID, look=(.14, -1, .34), er=.0114, lida=.98, seed=21, iris='#6A7FC0', mouth=.0118, curl=.44, bare=(1, 0))
    body = P['body'][1]; rows = []; m = 28      # a jumper knitted for someone slightly longer
    for i in range(11): t = i / 10; rows.append([(lambda q, n: q + n * (.0026 + .0006 * (k % 2)) + V((0, 0, .0012 * math.sin(2 * a) * (1 - t))))(*S.ray((.08 * math.cos(a), .08 * math.sin(a), .0112 + .0290 * t), (-math.cos(a), -math.sin(a), 0))) for k, a in [(k, 2 * PI * k / m) for k in range(m + 1)]])
    o, src = tiles('jump', rows, lambda i, j: C(CREAM) if (i == 6 and j % 2 == 0) or (i == 7 and j % 2 == 1) else C('#8F79B2') if i == 0 else C(LILAC), lump=.0003); tile_done(o, src, surf=S); body += [o, ring('col', (0, -.0002, .0405), (.0132, .0126), .0034, C(LILAC), n=14, wob=.0006, dents=2)]
    a = V((.0100, -.0022, 0)); body += [fuse('boot', [sweep('b1', [a + V((0, .0010, .0118)), a + V((0, .0008, .0046))], [.0070, .0066], C(RED, .4)), sweep('b2', [a + V((0, .0010, .0044)), a + V((.0010, -.0070, .0040))], [.0064, .0058], C(RED, .4))], vox=.0011, smooth=4, dents=2, dent=.0008), ell('so', a + V((.0005, -.0030, .0013)), (.0076, .0118, .0016), C('#5A2A22'), sub=3, dents=0, power=.8), ring('br_', a + V((0, .0010, .0120)), .0072, .0016, C(CREAM), n=12, dents=0)]
    # hat: ribbed, striped, pulled down behind
    ang = lambda a: 1.12 - .32 * math.cos(a); rw = drape(F, H + V((0, .004, 0)), (0, .34, 1), ang, lambda t, a: .0040 + .0040 * (1 - t) ** 2 + .0007 * math.cos(a * 15), seg=30, rings=9); hd = P['head'][1]
    cols = (MUST, MUST, PINK, CREAM, PINK, MUST, MUST, PINK, CREAM); rows2 = [[V(p) + V((0, .0030, .0060)) * (1 - i / 9) ** 1.5 for p in r_] for i, r_ in enumerate(rw)]; o, src = tiles('knit', rows2, lambda i, j: C(cols[i]) if i not in (3, 8) or j % 2 else C(PINK)); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7); bm.to_mesh(o.data); bm.free(); tile_done(o, src, surf=Surf(ell('tmpf', H, (.02, .02, .02), C(CREAM), dents=0, lump=0))); hd.append(o)
    rb = rw[-1]; hd.append(keep(sweep('rib', [V(p) + (V(p) - H).normalized() * .0004 for p in rb], [.0036 if i % 2 else .0030 for i in range(31)], C(MUST), seg=6, per=1, cap=False, dents=0, lump=.0002)))
    bp = V(rows2[0][0]) + V((0, .0016, .0052)); bb = ell('bob', bp, .0082, C(CREAM), sub=4, dents=0, lump=.0030, freq=330); hd.append(fine(bb, 1.8))
    for s, n in ((-1, 'browL'), (1, 'browR')): e = E[(s + 1) // 2]; P[n] = (tuple(e + V((0, -.006, .010))), [brow(f'br{s}', [e + V((-s * .0066, -.0078, .0134)), e + V((0, -.0076, .0138)), e + V((s * .0078, -.0036, .0104))], .0021, C('#3F6466'), flat=.8)])
    backfin(P, F, S, SP, H.z - .001, H.z - .016, H)
    # both fins under the boat
    P['armL'] = ((-.0125, -.001, .0340), [finhand('aL', [(-.0115, -.001, .0340), (-.0250, -.0060, .0270), (-.0225, -.0200, .0205), (-.0125, -.0265, .0205)], [.0060, .0062, .0052, .0044], C(SK), (0, .2, 1), fan=(-.5, 0, .5), L=.0085), sweep('sL', [(-.0100, -.001, .0345), (-.0190, -.0028, .0318), (-.0250, -.0060, .0268), (-.0246, -.0140, .0230)], [.0070, .0074, .0076, .0070], C(LILAC), seg=14, per=5, dents=2, dent=.0006), ring('cL', (-.0245, -.0146, .0228), .0062, .0023, C('#8F79B2'), rot=(PI / 2, 0, -.25), n=12, dents=0)])
    P['armR'] = ((.0125, -.001, .0340), [finhand('aR', [(.0115, -.001, .0340), (.0250, -.0060, .0270), (.0225, -.0200, .0205), (.0125, -.0265, .0205)], [.0060, .0062, .0052, .0044], C(SK), (0, .2, 1), fan=(-.5, 0, .5), L=.0085), sweep('sR', [(.0100, -.001, .0345), (.0190, -.0028, .0318), (.0250, -.0060, .0268), (.0246, -.0140, .0230)], [.0070, .0074, .0076, .0070], C(LILAC), seg=14, per=5, dents=2, dent=.0006), ring('cR', (.0245, -.0146, .0228), .0062, .0023, C('#8F79B2'), rot=(PI / 2, 0, .25), n=12, dents=0)])
    # the rag boat
    q = V((0, -.0320, .0215)); hull = []
    for i in range(7):
        t = -1 + i / 3; w = .0066 * (1 - abs(t) ** 2.4) + .0006; up = .0022 * t * t; hull.append([V((t * .0170, sy * w * sw, zz + up)) for sy, sw, zz in ((-1, 1, .0078), (-1, .92, .0040), (-1, .45, .0006), (1, .45, .0006), (1, .92, .0040), (1, 1, .0078))])
    bt = [keep(sheet('hull', hull, C('#4F86A6'), thick=.0022)), ell('deck', (0, 0, .0066), (.0140, .0052, .0016), C('#B98950'), sub=3, dents=0), roll('gun', [(-.0165, 0, .0100), (-.0080, -.0062, .0082), (0, -.0070, .0080), (.0080, -.0062, .0082), (.0165, 0, .0100)], .0012, C(CREAM), seg=5), roll('mast', [(0, 0, .006), (.0004, 0, .0180), (0, 0, .0310)], [.0015, .0013, .0011], C('#8A6A4A'), seg=6)]
    sl = [[V((.0012 + (.0125 * (1 - t) + .0008) * u, -.0030 * math.sin(PI * u) * (1 - t * .5), .0095 + .0195 * t)) for u in (0, .33, .66, 1)] for t in (0, .25, .5, .75, 1)]; bt.append(keep(sheet('sail', sl, C(PINK), thick=.0020))); s2 = [[V((-.0012 - (.0095 * (1 - t) + .0008) * u, -.0022 * math.sin(PI * u), .0100 + .0150 * t)) for u in (0, .5, 1)] for t in (0, .33, .66, 1)]; bt.append(keep(sheet('sail2', s2, C(CREAM), thick=.0020))); bt.append(gem('pat', Surf(bt[-2]), (.0055, -.004, .0145), lambda a: .0024 * (1 + .18 * math.cos(4 * a)), C(MUST), lift=.0008, seg=8, rings=1)); bt.append(keep(sheet('flag', [[V((0, 0, .0288)), V((0, 0, .0325))], [V((.0055, -.0010, .0292)), V((.0055, -.0010, .0316))]], C(RED), thick=.0018)))
    P['held_boat'] = (tuple(q), move(bt, q, (0, .06, .12), .86))
    nod(P, [n for n in P if n.startswith(('head', 'eyes', 'mouth', 'brow'))], neck, (-.10, -.10, .04)); grow(P, .085 / .0955); return person('fen', P, tris=7600)


def quillrow(n, line, dirs, L, w, mat, mat2=None, tip=.35, thick=.0024, bow=.0):
    """a row of separate feathers. line: root points, dirs: directions, L: lengths, w: half widths"""
    o = []
    for i, (p, d) in enumerate(zip(line, dirs)):
        p, d = V(p), V(d).normalized(); s = d.cross(V((0, 1, 0))).normalized(); rows = []
        for t, k in ((0, .62), (.45, 1.04), (.86, .84), (1, tip)): c = p + d * L[i] * t + V((0, bow * math.sin(PI * t) + (.0010 if i % 2 else 0), 0)); rows.append([c - s * w[i] * k, c + V((0, -.0007, 0)), c + s * w[i] * k])
        f = keep(sheet(f'{n}{i}', rows, mat if not (mat2 and i % 2) else mat2, thick=thick)); o.append(f)
    return o


def marguerite():
    C = clay; INK, SHEEN, BRZ, EDGE, YEL, CHIN, HORN, SHAWL, SH2, STRAW, SBAND, LEATH, FOOT = '#24423F', '#2F5A50', '#6B6038', '#8E7C45', '#F0A030', '#EFE3C8', '#C9B48E', '#C04A63', '#F0C98C', '#E6CB8E', '#3E7E78', '#8F5A34', '#3A3634'
    P = {}; r = random.Random(12)
    tor = fuse('tor', [ell('t0', (0, .006, .0840), (.0330, .0330, .0440), C(INK, .5), rot=(-.12, 0, 0)), ell('t1', (0, -.006, .1080), (.0290, .0270, .0270), C(INK, .5)), sweep('nk', [(0, .000, .118), (0, .006, .142), (0, .000, .164), (0, -.010, .180)], [.0225, .0150, .0130, .0150], C(INK, .5)), sweep('tl', [(0, .026, .058), (0, .046, .036), (0, .062, .018)], [.0180, .0130, .0090], C(INK, .5), flat=.55)], vox=.0015, smooth=7, dents=9, dent=.0018); S = Surf(tor); body = [fine(tor, 1.6)]
    # scallops of bronze down the back, stiff tail
    for i in range(5):
        for j in range(5 - i % 2):
            x = (j - 2 + .5 * (i % 2)) * .0118; z = .1060 - i * .0110; q, n = S.ray((x, .2, z), (0, -1, 0)); body.append(gem(f'sc{i}{j}', S, q, lambda a: .0066 * (1 + .22 * max(0, -math.sin(a)) - .10 * max(0, math.sin(a))), C(BRZ if (i + j) % 3 else EDGE, .4), lift=.0016, seg=9, rings=2))
    body += quillrow('tf', [(x, .052 - abs(x) * .3, .030) for x in (-.0120, -.0060, 0, .0060, .0120)], [(x * 22, .62, -.75) for x in (-.0120, -.0060, 0, .0060, .0120)], [.030, .034, .036, .034, .030], [.0050] * 5, C(INK, .5), C(SHEEN, .5))
    for s in (-1, 1):
        k = [sweep(f'lg{s}', [(s * .0150, .002, .0480), (s * .0165, .000, .0250), (s * .0170, -.002, .0060)], [.0110, .0066, .0056], C(FOOT, .3), seg=14, per=6, dents=2)]; a = V((s * .0170, -.002, .0040)); toes = [sweep(f't{i}', [a, a + V((math.sin(t) * .013, -math.cos(t) * .013, -.0008)), a + V((math.sin(t) * .024, -math.cos(t) * .024, -.0014))], [.0052, .0046, .0030], C(FOOT, .3)) for i, t in enumerate((-.62 + s * .2, s * .2, .62 + s * .2))]
        web = [[a + V((math.sin(t) * R_, -math.cos(t) * R_, -.0012)) for t in [s * .2 - .62 + 1.24 * q / 6 for q in range(7)]] for R_ in (.004, .012, .0205)]; body += k + [fuse(f'ft{s}', toes + [sheet(f'wb{s}', web, C(FOOT, .3), thick=.0034)], vox=.0012, smooth=3, dents=0)]
    # coin pouch on a strap, a little open
    st = [S.ray((.09 * math.cos(a) * .8, .09 * math.sin(a), .0930 + .0230 * math.cos(a)), (-math.cos(a) * .8, -math.sin(a), 0))[0] for a in [2 * PI * k / 16 for k in range(16)]]; body.append(keep(ribbon('strap', S, st, .0052, C(LEATH), closed=True, per=2, lift=.0024, across=3))); pq = V((-.0255, -.0265, .0660)); body += [fine(fuse('pouch', [ell('p0', pq, (.0125, .0095, .0120), C('#A9683C')), ell('p1', pq + V((0, 0, .0110)), (.0078, .0064, .0050), C('#A9683C'))], vox=.0012, smooth=3, dents=4, dent=.0010), 1.2), ring('pdr', pq + V((0, 0, .0098)), (.0080, .0066), .0017, C(SH2), n=12, dents=0)]
    for i, (dx, dy, rz) in enumerate(((-.003, -.001, .4), (.0030, -.002, -.5), (.0002, .001, 0))): body.append(keep(lathe(f'coin{i}', [(0, -.0011), (.0052, -.0011), (.0056, 0), (.0052, .0011), (0, .0011)], C('#F2BE3E', .7), loc=pq + V((dx, dy, .0165 + .0014 * i)), rot=(PI / 2 - .2, rz, .3), seg=10, per=1, dents=0)))
    P['body'] = (None, body)
    # shawl: wrapped twice, pinned once
    ang = lambda a: .0160 + .0100 * max(0, -math.sin(a)) + .0140 * max(0, math.sin(a)); rows = []; m = 32; G = Surf(tor)
    for i in range(9):
        t = i / 8; row = []
        for k in range(m + 1):
            a = 2 * PI * k / m; z = .1300 - ang(a) * 1.30 * t; rr = .0190 + .0200 * t ** .75; q = V((rr * 1.10 * math.cos(a), -.001 + rr * math.sin(a), z)); h, n = G.ray((q.x * 4, q.y * 4, z), (-q.x, -q.y, 0)); hr = math.hypot(h.x, h.y + .001); d = V((math.cos(a), math.sin(a), 0)); R_ = max(hr + .0036, rr) + .0010 * math.sin(a * 7 + t * 2) * t; row.append(V((R_ * math.cos(a), -.001 + R_ * math.sin(a), z)))
        rows.append(row)
    o, src = tiles('shawl', rows, lambda i, j: C(SH2) if i == 5 or (i == 7 and j % 2) or (i == 3 and j % 4 == 0) else C('#8F3450') if i == 7 else C(SHAWL), lump=.0004); tile_done(o, src, surf=Surf(ell('tms', (0, 0, .120), (.012, .012, .012), C(INK), dents=0, lump=0))); shw = [o]
    shw.append(keep(sweep('shr', rows[0], .0036, C(SHAWL), seg=6, per=1, cap=False, dents=0, lump=.0003)))
    for k in range(m): p = V(rows[-1][k]); d = V((p.x, p.y, 0)).normalized(); shw.append(roll(f'fg{k}', [p + V((0, 0, .0004)), p + d * .0008 + V((r.uniform(-.0006, .0006), 0, -.0062))], [.0015, .0016], C(SH2 if k % 2 else SHAWL), seg=3, per=1))
    SH = Surf(o); pn = SH.ray((.006, -.2, .1200), (0, 1, 0))[0]; shw.append(ell('pin', pn + V((0, -.0010, 0)), (.0050, .0030, .0050), C('#2FA184', .9), sub=3, dents=0)); shw.append(hoop('pinr', pn + V((0, -.0012, 0)), .0056, .0014, C('#E9B844', .7), rot=(PI / 2, 0, 0), n=12)); P['shawl'] = ((0, 0, .1240), shw)
    # head: long, flat, seen it all
    H = V((0, -.0150, .1850)); neck = (0, -.002, .1680)
    sk = fuse('skull', [ell('h0', H, (.0205, .0245, .0190), C(INK, .5)), ell('h1', H + V((0, -.014, -.0035)), (.0150, .0160, .0130), C(INK, .5)), sweep('n2', [(0, -.004, .166), H], [.0135, .0160], C(INK, .5))], vox=.0013, smooth=6, dents=4, dent=.0010); F = Surf(sk); head = [fine(sk, 1.5)]
    fp = pad('face', Face(F, H + V((0, -.004, -.0062)), d=(0, -1, -.20)), lambda a: .0142 * (1 + .10 * math.cos(2 * a)), C(YEL), lift=.0015, sink=.0010, seg=28, rings=6, k=5); head.append(fine(fp, 1.3))
    for s in (-1, 1): head.append(ell(f'chn{s}', F.ray(H + V((s * .08, -.010, -.0125)), (-s, 0, 0))[0], (.0036, .0082, .0052), C(CHIN), rot=(0, 0, s * .25), sub=3, dents=0))
    b = H + V((0, -.0270, -.0040)); cut = b.z - .0016
    up = fuse('up', [sweep('u', [b + V((0, .006, .0016)), b + V((0, -.012, .0020)), b + V((0, -.032, .0010)), b + V((0, -.047, -.0002)), b + V((0, -.0535, -.0040)), b + V((0, -.0530, -.0092))], [.0088, .0074, .0056, .0052, .0044, .0022], C(HORN, .4))], vox=.0010, smooth=2, dents=2, dent=.0008); bend(up, lambda c: V((c.x, c.y, c.z if c.y < b.y - .044 else max(c.z, cut - .0004)))); head.append(fine(up, 1.3))
    US = Surf(up); head.append(roll('ridge', [US.ray((0, b.y + y, b.z + .05), (0, 0, -1))[0] - V((0, 0, .0004)) for y in (.001, -.012, -.022, -.032, -.044)], [.0020, .0018, .0017, .0015, .0012], C('#5B5344', .4), seg=6))
    lo = fuse('lo', [sweep('l', [b + V((0, .006, -.0044)), b + V((0, -.014, -.0052)), b + V((0, -.034, -.0050)), b + V((0, -.0465, -.0046))], [.0074, .0060, .0042, .0026], C(HORN, .4)), ell('pc', b + V((0, .004, -.0076)), (.0078, .0110, .0056), C(HORN))], vox=.0010, smooth=2, dents=1, dent=.0008); bend(lo, lambda c: V((c.x, c.y, min(c.z, cut - .0010)))); dabs(lo, [(b + V((0, .008, -.008)), .0145)], C(YEL)); P['bill'] = (tuple(b + V((0, .004, -.0020))), [fine(lo, 1.2), ell('tg', b + V((0, -.016, -.0020)), (.0034, .0150, .0012), C('#C23A4A', .4), sub=3, dents=0)])
    # emerald, half amused
    E = [H + V((s * .0120, -.0195, .0050)) for s in (-1, 1)]; er = .0094; op, sh_ = [], []
    for s, e in zip((-1, 1), E): lk = (s * .20, -1, .02); op += ball_eye(f'e{s}', e, er, look=(s * .20 + .10, -1, .02), face=lk, pupil=.44, iris='#17A673', irisr=.92, lid=SHEEN, lidup=(-s * .10, -.05, 1), lida=1.26, low=YEL, lowa=.72, sparkr=.19, spark=(-.36, .12)); sh_ += shut_eye(f'e{s}', e, er, SHEEN, look=lk, face=lk, sag=.26, line='#F0A030', th=.0013, lash=2)
    ec = tuple(H + V((0, -.020, .005))); P['eyes_open'] = (ec, op); P['eyes_shut'] = (ec, sh_)
    for s, n in ((-1, 'browL'), (1, 'browR')): e = E[(s + 1) // 2]; u = .0024 if s > 0 else 0; P[n] = (tuple(e + V((0, -.006, .010))), [brow(f'br{s}', [e + V((-s * .0076, -.0088, .0098 + u * .5)), e + V((0, -.0086, .0124 + u)), e + V((s * .0090, -.0024, .0106 + u))], .0026, C('#4F8573'), flat=.8)])
    # straw hat: the good one, twenty summers ago
    hc = H + V((.0010, .0068, .0120)); hr_ = (-.30, .12, 0); HM = Euler(hr_).to_matrix(); hp = lambda p: hc + HM @ V(p); rows = []; m = 34; pr = [(0, .0215), (.0100, .0212), (.0165, .0190), (.0195, .0140), (.0205, .0070), (.0212, .0010), (.0290, -.0008), (.0380, -.0018), (.0470, -.0010)]
    for i, (R_, z) in enumerate(pr):
        fr_ = max(0, i - 5) / 3; row = []
        for k in range(m + 1): a = 2 * PI * (k % m) / m; q = R_ * (1 + .028 * fr_ * math.sin(a * 5 + 1) + (.030 * (1 if k % 2 else -1) if i == 8 else 0)); row.append(hp((q * math.cos(a), q * math.sin(a), z + fr_ * (.0034 * math.sin(a * 2 + .6) + .0016 * math.sin(a * 5)))))
        rows.append(row)
    HT = lambda i, j: C(SBAND) if i == 4 else C('#D3B273') if (i + j // 2) % 2 else C(STRAW); o, src = tiles('straw', rows, HT); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7); bm.to_mesh(o.data); bm.free(); tile_done(o, src, surf=Surf(ell('tmh', hc, (.015, .015, .004), C(INK), dents=0, lump=0))); head.append(o)
    und = [[V(p) - HM @ V((0, 0, .0020)) for p in rows[i][:-1]] for i in (8, 7, 6, 5)]; bm = _grid('und', [[V(p) for p in rows[8][:-1]]] + und, C('#C9A868'), closed=True); _orient(bm, HM @ V((0, 0, -1))); head.append(keep(K._finish('und', bm, C('#C9A868'), dents=0, lump=.0002)))
    fl = hp((-.0170, -.0130, .0065)); head += [ell('fc', fl, (.0034, .0030, .0034), C('#F2BE3E'), sub=2, dents=0)] + [keep(ell(f'fp{i}', fl + HM @ (Euler((0, 0, -.65)).to_matrix() @ V((math.cos(a) * .0058, .0004, math.sin(a) * .0058))), (.0036, .0020, .0036), C('#F4EFE2'), rot=(0, 0, -.65), sub=1, dents=0)) for i, a in enumerate([k * 2 * PI / 6 for k in range(6)])]
    P['head'] = (neck, head)
    # wings hung out to dry
    for s, n in ((-1, 'armL'), (1, 'armR')):
        up_ = .004 if s > 0 else 0; bone = [V((s * .0220, .004, .1180)), V((s * .0480, .010, .1290 + up_)), V((s * .0760, .004, .1420 + up_ * 1.5)), V((s * .0960, .002, .1330 + up_ * 1.5)), V((s * .1090, .003, .1180 + up_ * 1.5))]; w = [fine(sweep('bn', bone, [.0112, .0098, .0092, .0072, .0044], C(INK, .5), seg=16, per=6, flat=.8, dents=4, dent=.0012), 1.3)]
        g = lambda t: K._cr(*[bone[max(0, min(4, int(min(3.999, t * 4)) + a))] for a in (-1, 0, 1, 2)], t * 4 - int(min(3.999, t * 4))); N = 10; T = [.10 + .88 * i / (N - 1) for i in range(N)]
        w += quillrow('pf', [g(t) + V((0, .0022, -.003)) for t in T], [(s * (.02 + .95 * max(0, t - .45) ** 1.3), .10, -1) for t in T], [.0440 + .0130 * math.sin(PI * min(1, t * .8 + .15)) - .010 * max(0, t - .8) * 5 * .5 for t in T], [.0068] * N, C(INK, .5), C(SHEEN, .5), bow=.0024)
        T2 = [.14 + .70 * i / 7 for i in range(8)]; w += quillrow('cv', [g(t) + V((0, -.0036, -.001)) for t in T2], [(s * (.02 + .8 * max(0, t - .45) ** 1.3), -.05, -1) for t in T2], [.0215] * 8, [.0066] * 8, C(BRZ, .4), C(EDGE, .4), tip=.5)
        w += quillrow('cb', [g(t) + V((0, .0066, -.001)) for t in T2], [(s * (.02 + .8 * max(0, t - .45) ** 1.3), .10, -1) for t in T2], [.0215] * 8, [.0066] * 8, C(BRZ, .4), C(EDGE, .4), tip=.5); P[n] = (tuple(bone[0]), w)
    grow(P, 1.04); return person('marguerite', P, tris=8600, parents={'bill': 'head'})


def gullPost():
    C = clay; WH, GREY, BLK, PINK, YEL, RED = '#F2EEE4', '#9AA7B2', '#33343D', '#EFA090', '#F2B632', '#D6402F'; P = {}
    b = fuse('b', [ell('b0', (0, .006, .0400), (.0215, .0300, .0205), C(WH), rot=(-.22, 0, 0)), ell('b1', (0, -.010, .0460), (.0190, .0180, .0190), C(WH)), sweep('t', [(0, .026, .0350), (0, .044, .0300)], [.0125, .0070], C(WH), flat=.6)], vox=.0014, smooth=6, dents=6, dent=.0014); body = [fine(b, 1.3)]
    for s in (-1, 1): a = V((s * .0090, -.001, .0032)); body += [roll(f'l{s}', [(s * .0090, .002, .0260), (s * .0092, .000, .0140), a], [.0030, .0026, .0030], C(PINK), seg=7), sheet(f'f{s}', [[a + V((math.sin(t) * R_, -math.cos(t) * R_, -.0014 + (.0012 if R_ < .004 else 0))) for t in [s * .2 - .6 + 1.2 * q / 4 for q in range(5)]] for R_ in (.002, .009, .0155)], C(PINK), thick=.0032)]
    P['body'] = (None, body); H = V((0, -.0170, .0720)); neck = (0, -.012, .0580)
    sk = fuse('sk', [ell('h0', H, (.0165, .0175, .0155), C(WH)), sweep('n', [(0, -.010, .0500), H], [.0155, .0140], C(WH))], vox=.0013, smooth=6, dents=3, dent=.0010); head = [fine(sk, 1.4)]; q = H + V((0, -.0150, -.0030))
    up = fuse('up', [sweep('u', [q + V((0, .004, .0008)), q + V((0, -.010, .0010)), q + V((0, -.0200, -.0010)), q + V((0, -.0225, -.0052))], [.0058, .0050, .0042, .0022], C(YEL, .3))], vox=.0010, smooth=2, dents=1); head.append(up)
    P['bill'] = (tuple(q + V((0, .002, -.0020))), [sweep('lo', [q + V((0, .003, -.0042)), q + V((0, -.010, -.0050)), q + V((0, -.0175, -.0056))], [.0046, .0040, .0026], C(YEL, .3), seg=12, dents=1), ell('rs', q + V((0, -.0135, -.0078)), (.0030, .0030, .0022), C(RED, .3), sub=2, dents=0)])
    E = [H + V((s * .0098, -.0112, .0034)) for s in (-1, 1)]; op, sh_ = [], []
    for s, e in zip((-1, 1), E): lk = (s * .30, -1, 0); op += ball_eye(f'e{s}', e, .0068, look=lk, face=lk, pupil=.42, white='#F6E08A', lid='#D9D6CC', lidup=(-s * .55, -.10, 1), lida=1.22, sparkr=.20, spark=(-.36, .14)); sh_ += shut_eye(f'e{s}', e, .0068, '#D9D6CC', look=lk, face=lk, sag=.2, th=.0012)
    P['eyes_open'] = (tuple(H + V((0, -.012, .0034))), op); P['eyes_shut'] = (tuple(H + V((0, -.012, .0034))), sh_)
    for s, n in ((-1, 'browL'), (1, 'browR')): e = E[(s + 1) // 2]; P[n] = (tuple(e + V((0, -.005, .007))), [brow(f'br{s}', [e + V((-s * .0056, -.0066, .0040)), e + V((0, -.0062, .0070)), e + V((s * .0066, -.0010, .0094))], .0021, C('#6B7078'), flat=.8)])
    P['head'] = (neck, head)
    for s, n in ((-1, 'armL'), (1, 'armR')):
        w = fuse('w', [sweep('w0', [(s * .0190, -.012, .0480), (s * .0240, .004, .0440), (s * .0200, .022, .0380), (s * .0110, .040, .0350)], [.0110, .0130, .0095, .0050], C(GREY), flat=1), ell('w1', (s * .0215, -.002, .0460), (.0075, .0170, .0130), C(GREY))], vox=.0013, smooth=5, dents=4, dent=.0012); bend(w, lambda c: V((s * (.0185 + (abs(c.x) - .0185) * .55), c.y, c.z)))
        tips = [roll(f'tp{i}', [(s * (.0125 - .001 * i), .030 + i * .003, .0370 + .0016 * i), (s * (.0085 - .001 * i), .044 + i * .004, .0355 + .0020 * i), (s * (.004 - .001 * i), .0560 + i * .003, .0350 + .0020 * i)], [.0040, .0036, .0020], C(BLK), seg=6, per=1) for i in range(2)]; P[n] = ((s * .0190, -.010, .0500), [w] + tips + [ell('sp', (s * .0052, .0530, .0372), (.0018, .0026, .0018), C(WH), sub=1, dents=0)])
    grow(P, 1.02); return person('gullPost', P, tris=2900, parents={'bill': 'head'})


ALL = {'dot': dot, 'tuck': tuck, 'fen': fen, 'marguerite': marguerite, 'gullPost': gullPost}
