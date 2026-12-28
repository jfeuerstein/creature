"""June, Hobb, Dr. Quill."""
from people_kit import *
from people_kit import _grid, _orient


def june():
    C = clay; SKIN, BLUSH, LID, VIO, LILAC, CREAM, ICE, BELL, WOOD, BRASS = '#EAD6EE', '#F09CB8', '#C6A5D8', '#7C4DBA', '#BFA2E0', '#F4EADF', '#A9CDE0', '#CFC4F2', '#8A6A4A', '#D9A441'
    P = {}; r = random.Random(2)
    # body: a gown of folds, clay inside, glass over it
    gown = lathe('gown', [(0, .066), (.0120, .067), (.0215, .0700), (.0225, .0730), (.0170, .0840), (.0118, .0960), (.0105, .1060), (.0120, .1140), (.0080, .1190), (0, .1200)], C(LILAC), seg=40, dents=3)
    bend(gown, lambda c: V((c.x * (1 + .10 * max(0, 1 - (c.z - .066) / .030) * math.sin(math.atan2(c.y, c.x) * 7)), c.y * (1 + .10 * max(0, 1 - (c.z - .066) / .030) * math.sin(math.atan2(c.y, c.x) * 7)), c.z)))
    over = lathe('over', [(.0108, .1000), (.0150, .0925), (.0240, .0830), (.0325, .0755), (.0350, .0725)], glass(BELL), seg=36, per=2, dents=0, lump=.0004); bend(over, lambda c: V((c.x * (1 + .07 * max(0, 1 - (c.z - .072) / .022) * math.sin(math.atan2(c.y, c.x) * 9 + 1)), c.y * (1 + .07 * max(0, 1 - (c.z - .072) / .022) * math.sin(math.atan2(c.y, c.x) * 9 + 1)), c.z + .0016 * math.sin(math.atan2(c.y, c.x) * 9 + 1) * max(0, 1 - (c.z - .072) / .02))))
    edge = [V((.0350 * (1 + .07 * math.sin(a * 9 + 1)) * math.cos(a), .0350 * (1 + .07 * math.sin(a * 9 + 1)) * math.sin(a), .0725 + .0016 * math.sin(a * 9 + 1))) for a in [2 * PI * k / 36 for k in range(37)]]
    P['body'] = (None, [fine(gown, 1.4), keep(over) if K._tris(over) < 1100 else over, keep(sweep('ed', edge, .0016, C(VIO, .3), seg=5, per=1, cap=False, dents=0, lump=0)), ring('sash', (0, 0, .1010), .0112, .0030, C(VIO, .3), n=12)])
    # trailing ribbons, each with its own drift
    for i in range(6):
        a = 2 * PI * i / 6 + .5; d = V((math.cos(a), math.sin(a), 0)); sd = V((-d.y, d.x, 0)); b = d * .0135 + V((0, 0, .0720)); ph = r.uniform(0, 6); L = r.uniform(.0265, .0325); rows = []
        for k in range(12):
            t = k / 11; c = b + V((0, 0, -L * t)) + d * (.007 * t + .0040 * math.sin(t * 7 + ph)) + sd * .0065 * math.sin(t * 5.2 + ph) * t ** .7; w = (.0052 - .0026 * t) * (1 + .20 * math.sin(t * 13 + ph)); tw = .7 * math.sin(t * 4 + ph); ax = sd * math.cos(tw) + d * math.sin(tw); rows.append([c - ax * w, c - ax * w * .4 + d * .0008, c + ax * w * .4 + d * .0008, c + ax * w])
        P[f'rib{i+1}'] = (tuple(b), [keep(sheet(f'rb{i}', rows, C((CREAM, LILAC, ICE)[i % 3], .3), thick=.0022))])
    # head
    H = V((0, -.0030, .1380)); neck = (0, 0, .116)
    skin = fuse('skull', [ell('h0', H, (.0270, .0250, .0255), C(SKIN)), ell('h1', H + V((0, -.003, -.0090)), (.0245, .0215, .0150), C(SKIN))], vox=.0012, smooth=6, dents=3, dent=.0008); F = Surf(skin); head = [fine(skin, 1.6)]; f_ = lambda x, z: F.ray((x, -.2, H.z + z), (0, 1, 0))[0]
    for s in (-1, 1): head.append(ell(f'ck{s}', f_(s * .0165, -.0085) + V((0, .0008, 0)), (.0062, .0032, .0046), C(BLUSH), rot=(0, 0, s * .6), sub=3, dents=0))
    head.append(ell('nose', f_(0, -.0045) + V((0, -.0004, 0)), (.0030, .0032, .0028), C('#E3A9C6'), sub=3, dents=0))
    for s in (-1, 1):      # frilled mouth-arms falling like hair at her temples
        for q, (x0, y0, ln, c) in enumerate(((.0255, -.0060, .036, LILAC), (.0235, .0080, .044, '#D8C4EC'))):
            b = H + V((s * x0, y0, .008)); pts = [b + V((s * (.0030 * math.sin(t * 6.5 + q) + .0045 * t), -.002 * math.sin(t * 5), -ln * t)) for t in (0, .2, .4, .6, .8, 1)]; head.append(sweep(f'hr{s}{q}', pts, [.0062, .0070, .0058, .0062, .0048, .0024], C(c, .2), seg=12, per=4, flat=.75, dents=1))
    P['head'] = (neck, head)
    # the bell: glass, four violet rings, a rolled brim and a fringe
    zc = .1500; rim = .0560; lob = lambda a: 1 + .035 * math.sin(a * 8)
    bell = lathe('bell', [(0, .2010), (.0140, .1995), (.0290, .1930), (.0430, .1800), (.0525, .1660), (.0558, .1560), (rim, zc)], glass(BELL), seg=40, per=2, dents=0, lump=.0006); bend(bell, lambda c: V((c.x * (1 + (lob(math.atan2(c.y, c.x)) - 1) * max(0, 1 - (c.z - zc) / .025)), c.y * (1 + (lob(math.atan2(c.y, c.x)) - 1) * max(0, 1 - (c.z - zc) / .025)), c.z)))
    bl = [bell]
    brim = [V((rim * lob(a) * math.cos(a), rim * lob(a) * math.sin(a), zc + .0010 * math.sin(a * 8))) for a in [2 * PI * k / 40 for k in range(41)]]; bl.append(keep(sweep('brim', brim, .0028, C('#DDCBF2', .5), seg=6, per=1, cap=False, dents=0, lump=.0003)))
    for i in range(20):
        a = 2 * PI * (i + .5) / 20 + r.uniform(-.05, .05); q = V((rim * .985 * lob(a) * math.cos(a), rim * .985 * lob(a) * math.sin(a), zc - .001)); d = V((math.cos(a), math.sin(a), 0)); ln = r.uniform(.0075, .0120) * (.55 if math.sin(a) < -.6 else 1); bl.append(roll(f'fr{i}', [q, q + d * .0015 + V((0, 0, -ln * .6)), q + d * .0002 + V((r.uniform(-.001, .001), 0, -ln))], [.0018, .0016, .0011], C(LILAC if i % 2 else CREAM, .3), seg=5, per=1))
    for i, (x, y, rr) in enumerate(((.0006, -.0200, .0094), (-.0205, .0000, .0100), (.0205, .0010, .0092), (.0000, .0205, .0098))):
        c = V((x, y, .1860)); n = (V((x * 1.0, y * 1.0, .042))).normalized(); rt = V((0, 0, 1)).rotation_difference(n); g = [c + rt @ V((rr * (1 + .10 * math.sin(3 * a + i)) * math.cos(a), rr * .92 * (1 + .10 * math.sin(3 * a + i)) * math.sin(a), 0)) for a in [2 * PI * k / 13 for k in range(14)]]; bl.append(keep(sweep(f'gn{i}', g, .0032, C(VIO, .5), seg=6, per=1, cap=False, dents=0, lump=.0004)))
    tq = Matrix.Translation(V((0, .002, .150))) @ Euler((-.44, .05, 0)).to_matrix().to_4x4() @ Matrix.Translation(V((0, 0, -.150)))      # tipped back like a bonnet, so the face stays clear
    for o in bl: o.data.transform(tq); o.data.update()
    P['bell'] = ((0, .006, .1580), bl)
    # half asleep, or listening
    E = [f_(s * .0118, .0025) + V((0, .0042, 0)) for s in (-1, 1)]; er = .0094; op, sh_ = [], []
    for s, e in zip((-1, 1), E):
        op += ball_eye(f'e{s}', e, er, look=(s * .04, -1, .10), pupil=.50, iris='#7B5CC8', irisr=.80, lid=LID, lidup=(s * .10, -.12, 1), lida=1.38, sq=(1.02, .85, 1.05), sparkr=.17, spark=(-.40, -.10)); sh_ += shut_eye(f'e{s}', e, er, LID, sag=.34, sq=(1.02, .85, 1.05), lash=3, line='#54317E', th=.0012)
        for i, (a, z) in enumerate(((.55, .17), (.85, .10), (1.12, -.02))): q = e + V((s * er * math.sin(a) * 1.10, -er * .92 * math.cos(a) - .0004, er * z)); op.append(roll(f'la{s}{i}', [q, q + V((s * .0022, -.0016, .0008)), q + V((s * .0044, -.0014, .0032))], [.0010, .0010, .0007], C('#54317E'), seg=5, per=1))
    ec = tuple(H + V((0, -.022, .0025))); P['eyes_open'] = (ec, op); P['eyes_shut'] = (ec, sh_)
    for s, n in ((-1, 'browL'), (1, 'browR')): e = E[(s + 1) // 2]; P[n] = (tuple(e + V((0, -.006, .012))), [roll(f'br{s}', [f_(e.x + s * x, z) + V((0, -.0006, 0)) for x, z in ((-.0050, .0158), (.0008, .0172), (.0068, .0150))], [.0010, .0016, .0009], C('#9A78C0'), seg=6)])
    m = mouths(Face(F, H + V((0, 0, -.0135)), d=(0, -1, -.05)), .0090, .0105, th=.0014, curl=.46, skew=.0, lip='#D07FA6', dark='#6A2A56', tongue='#EE92A8')
    for k, v in m.items(): P[k] = (tuple(H + V((0, -.024, -.0135))), v)
    # arms like ribbons, thickening to soft hands
    P['armR'] = ((.0110, 0, .1090), [mitt('aR', [(.0100, .000, .1090), (.0290, -.006, .0990), (.0430, -.020, .1010), (.0500, -.031, .1120)], [.0062, .0058, .0056, .0062], C(SKIN), thumb=(-.6, -.6, .5), curl=(-.2, -.3, .6), hand=1.35, dents=1, vox=.0011)])
    P['armL'] = ((-.0110, 0, .1090), [mitt('aL', [(-.0100, .000, .1090), (-.0290, -.002, .1010), (-.0450, -.009, .1040), (-.0600, -.014, .1130)], [.0062, .0058, .0056, .0060], C(SKIN), thumb=(.3, -.3, 1), curl=(-.3, -.1, -.6), hand=1.30, dents=1, vox=.0011)])
    h = V((.0530, -.0370, .1190)); tp = h + V((.0050, -.0010, .0840)); pole = [roll('pole', [h + V((-.0060, .0010, -.0820)), h + V((-.0012, 0, -.03)), h, h + V((.0010, 0, .040)), tp], [.0026, .0029, .0030, .0027, .0024], C(WOOD), seg=8, per=3, dents=1), roll('hook', [tp + V((0, 0, -.012)), tp + V((.008, 0, -.010)), tp + V((.013, 0, -.002)), tp + V((.010, 0, .005))], .0016, C(BRASS, .6), seg=6), keep(lathe('cup', [(0, -.003), (.0040, -.002), (.0062, .003), (.0060, .0060), (.0044, .0056), (0, .003)], C(BRASS, .6), loc=tp, seg=12, per=2, dents=0)), ring('gripr', h + V((.0002, 0, -.012)), .0030, .0014, C(BRASS, .6), n=10)]
    fl = lathe('flame', [(0, .004), (.0046, .0060), (.0062, .0105), (.0046, .0170), (.0018, .0235), (0, .0262)], glow('#FFB347', 2.4), loc=tp, seg=14, per=3, dents=0, lump=.0004); fi = ell('fli', tp + V((0, -.0030, .0100)), (.0036, .0034, .0056), glow('#FFF0B8', 2.4), sub=3, dents=0)
    P['held_pole'] = (tuple(h), pole + keep([fl, fi]))
    return person('june', P, tris=8400, parents={'bell': 'head'})


def hobb():
    C = clay; SKIN, SK2, LID, S1, S2, S3, RUST, MOSS, LEATH, LD, WOOD, YEL = '#D9A66A', '#BE8748', '#C08A50', '#D8CBB2', '#8C8272', '#B7A88C', '#B9683E', '#7E8F4A', '#8F5A34', '#5E3A22', '#B98950', '#F0C24E'
    P = {}; r = random.Random(6)
    foot = lathe('foot', [(0, .0006), (.043, .0006), (.0500, .0040), (.0485, .0095), (.0420, .0150), (.0395, .0250), (.0390, .036), (.0340, .044), (0, .046)], C(SKIN), seg=44, dents=8, dent=.0018); bend(foot, lambda c: V((c.x * (1 + .045 * max(0, 1 - c.z / .015) * math.sin(math.atan2(c.y, c.x) * 7 + 1)), c.y * .95 * (1 + .045 * max(0, 1 - c.z / .015) * math.sin(math.atan2(c.y, c.x) * 7 + 1)), c.z))); S = Surf(foot); body = [fine(foot, 1.4)]
    for i in range(9): a = r.uniform(0, 6.28); body.append(gem(f'sp{i}', S, (.06 * math.cos(a), .06 * math.sin(a), r.uniform(.006, .014)), (r.uniform(.0025, .0042), r.uniform(.002, .003)), C(SK2), seg=8, rings=1, lift=.0007, sink=.0003))
    # tool belt
    belt = ribbon('belt', S, [(.0405 * math.cos(a), .0390 * math.sin(a), .0245 + .0015 * math.sin(a)) for a in [k * PI / 8 for k in range(16)]], .0092, C(LEATH), closed=True, per=2, lift=.0028, across=5, jit=.05); B = Surf(foot, belt); body.append(belt); fr = lambda x, z: B.ray((x, -.2, z), (0, 1, 0))[0]
    body += [hoop('buck', fr(0, .0235) + V((0, -.0012, 0)), (.0060, .0052), .0018, C('#D9A441', .6), rot=(PI / 2, 0, 0), n=10), roll('bp', [fr(0, .0235) + V((-.004, -.0018, 0)), fr(0, .0235) + V((.004, -.0018, 0))], .0013, C('#D9A441', .6), seg=5, per=1)]
    for s, w in ((-1, .0110), (1, .0090)):
        q, n = B.ray(V((s * .020, -.2, .0200)), (0, 1, 0)); yw = s * .55; body += [fine(ell(f'pch{s}', q + n * .0030, (w, .0062, .0105), C('#A56C3E'), rot=(0, 0, yw), power=.66, dents=2), 1.2), ell(f'pfl{s}', q + n * .0042 + V((0, 0, .0062)), (w * 1.08, .0062, .0046), C(LD), rot=(.1, 0, yw), power=.7, sub=3, dents=0)]
        for i in range(3 if s < 0 else 2): t = q + V((s * (-.005 + i * .005), .0020, .009)); body.append(roll(f'nl{s}{i}', [t, t + V((s * .001 * (i - 1), -.0006, .0085 - .002 * (i % 2)))], [.0013, .0016] if s < 0 else [.0024, .0030], C('#8C9298', .6) if s < 0 else C((RUST, '#3E7E78')[i]), seg=6, per=1))
    P['body'] = (None, body)
    # head: broad and low, like something under a stone that has seen the weather
    H = V((0, -.0060, .0520)); neck = (0, .004, .036)
    skin = fuse('skull', [ell('h0', H, (.0410, .0370, .0225), C(SKIN)), ell('h1', H + V((0, -.006, -.0080)), (.0345, .0330, .0155), C(SKIN)), ell('mz', H + V((0, -.0270, -.0070)), (.0200, .0130, .0110), C(SKIN))], vox=.0014, smooth=7, dents=6, dent=.0014); F = Surf(skin); head = [fine(skin, 1.5)]; f_ = lambda x, z: F.ray((x, -.2, H.z + z), (0, 1, 0))[0]
    head.append(ell('nose', f_(.0006, .0010) + V((0, -.0014, 0)), (.0066, .0056, .0050), C('#C98048'), dents=1, dent=.0005, sub=3))
    for i, (x, z) in enumerate(((-.027, -.006), (-.0305, -.002), (-.0245, -.0015), (.028, -.007), (.0255, -.002), (.0312, -.003))): head.append(gem(f'fk{i}', F, f_(x, z), (.0016, .0014), C(SK2), seg=7, rings=1, lift=.0008))
    # tentacle ears, and the pencil that lives behind one
    for s in (-1, 1): head.append(sweep(f'ear{s}', [H + V((s * .030, -.012, .002)), H + V((s * .045, -.018, .003)), H + V((s * .055, -.021, .0085)), H + V((s * .058, -.021, .0145))], [.0076, .0066, .0056, .0052], C(SKIN), seg=14, per=5, dents=1))
    pa, pb = H + V((.0560, -.047, .0090)), H + V((.0460, .010, .0170)); d = (pa - pb).normalized(); hx = [roll('pcl', [pb, (pa + pb) / 2, pa], .0030, C('#E9B035', .3), seg=6, per=1, end=.05), roll('pct', [pa, pa + d * .0040], [.0028, .0014], C('#EBD3A4'), seg=6, per=1, end=.2), keep(ell('pcp', pa + d * .0048, .0014, C('#2F2924'), sub=1, dents=0)), roll('pcr', [pb - d * .0035, pb - d * .0005], .0032, C('#D8736C'), seg=6, per=1, end=.4)]; head += hx
    # the shell: ribbed, weathered, mended
    nr = 48; rise = 11; ap = V((.0, -.004, .1345)); rib = [r.uniform(.6, 1.15) for _ in range(nr)]; rows = []; rimz = lambda a: .0605 - .0125 * max(0, math.sin(a)) + .0165 * max(0, -math.sin(a)) ** 1.6 + .0014 * math.sin(a * 5)
    def sp(j, t):      # t 0 rim, 1 top
        a = 2 * PI * (j % nr) / nr; k = 1 + (.048 * rib[j % nr] if j % 2 == 0 else -.030) * (1 - t) ** .8; step = .0014 * math.sin(t * 24 + math.sin(a * 3)); R_ = (.0640 * (1 - t) ** .86 * (1 + .10 * math.sin(PI * t)) + .0050 * t) * k + step; z = rimz(a) * (1 - t) + ap.z * t; return V((R_ * math.cos(a) + ap.x * t, R_ * (.97 - .19 * max(0, -math.sin(a)) * (1 - t)) * math.sin(a) + ap.y * t + .002, z))
    for i in range(rise + 1): rows.append([sp(j, (i / rise) ** .95 * .97) for j in range(nr + 1)])
    def col(i, j):      # rays down the ribs, broken where a hard winter stopped him growing
        q = (j // 2) * 7 % 5; dark = j % 4 == 1 or (q == 2 and j % 2 == 0)
        if i > 8: return C('#A0745A') if dark else C('#C7AC8A')
        return C('#756B5E' if i in (4, 7) else S2) if dark else C('#C4AE8C' if i in (4, 7) else S1)
    o, src = tiles('shell', rows, col, lump=.0006); tile_done(o, src, surf=Surf(ell('tmpc', (0, 0, .07), (.05, .05, .05), C(S1), dents=0, lump=0)))
    SS = Surf(o); shell = [o, ell('tip', ap + V((0, .002, -.0030)), (.0072, .0070, .0052), C(S2), sub=3, dents=1)]
    inn = [[sp(j, 0) for j in range(nr + 1)], [sp(j, 0) * .5 + (sp(j, 0) * .5) - V((0, 0, .0030)) - V((math.cos(2 * PI * j / nr), math.sin(2 * PI * j / nr), 0)) * .0045 for j in range(nr + 1)], [V((math.cos(2 * PI * j / nr) * .046, math.sin(2 * PI * j / nr) * .045, rimz(2 * PI * j / nr) + .010)) for j in range(nr + 1)], [V((0, 0, .074))] * (nr + 1)]
    bm = _grid('inn', inn, C('#7A6350')); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7); _orient(bm, (0, 0, -1)); shell.append(keep(K._finish('inn', bm, C('#8E765E'), dents=0, lump=.0003)))
    for i, (p, q) in enumerate((((-.040, -.034, .088), .0072), ((-.034, -.044, .083), .0052), ((-.046, -.030, .079), .0046), ((.030, .040, .095), .0062), ((.040, .034, .090), .0044))): shell += barnacle(f'bn{i}', SS, p, q, col='#EDE3CF')
    # a board where the storm got in, two nails
    q, n = SS.ray((.026, -.2, .0890), (0, 1, 0)); rt = V((0, -1, 0)).rotation_difference(n).to_matrix(); bd = [block('bd', (0, 0, -.0065), (.026, .0048, .013), C(WOOD), dents=2, cuts=3), block('bd2', (.001, .0004, .0060), (.022, .0046, .010), C('#A3743F'), dents=2, cuts=3)] + [keep(ell(f'nd{i}', (x, -.0026, z), .0017, C('#5D6268', .5), sub=1, dents=0)) for i, (x, z) in enumerate(((-.0095, .0002), (.0098, -.0004), (-.0080, .0110), (.0088, .0108)))]
    for b_ in bd: b_.data.transform(Matrix.Translation(q + n * .0012) @ rt.to_4x4() @ Euler((0, .16, 0)).to_matrix().to_4x4())
    for i, (x, y, z, q) in enumerate(((-.018, -.056, .0850, .0062), (-.008, -.056, .0862, .0040), (.046, .030, .0720, .0074), (.052, .018, .0700, .0046), (-.044, .036, .0700, .0060))): shell.append(gem(f'ms{i}', SS, (x, y, z), lambda a, q=q, i=i: q * (1 + .22 * math.sin(3 * a + i) + .10 * math.sin(5 * a)), C((MOSS, '#93A556')[i % 2]), lift=.0017, seg=12, rings=2))
    shell += bd; w_ = SS.near((-.010, .010, .128))[0]
    for i, (dx, dy, c) in enumerate(((-.010, .004, MOSS), (-.004, .010, '#93A556'), (.004, .006, MOSS), (-.007, -.003, '#6B7C3D'))): shell.append(roll(f'wd{i}', [w_, w_ + V((dx * .6, dy * .6, .0075)), w_ + V((dx * 1.3, dy * 1.2, .0090 - i * .002))], [.0030, .0034, .0016], C(c), seg=6, per=2, flat=.6))
    P['shell'] = ((0, .010, .058), shell)
    # lids that have never once been surprised in public
    E = [f_(s * .0155, .0035) + V((0, .0036, 0)) for s in (-1, 1)]; er = .0104; op, sh_ = [], []
    for s, e in zip((-1, 1), E): op += ball_eye(f'e{s}', e, er, look=(-s * .02, -1, .03), pupil=.44, lid=LID, lidup=(-s * .04, -.12, 1), lida=1.42, low=LID, lowa=.88, sparkr=.15, spark=(-.36, -.10)); sh_ += shut_eye(f'e{s}', e, er, LID, sag=.12, th=.0016, half=1.0)
    ec = tuple(H + V((0, -.034, .0035))); P['eyes_open'] = (ec, op); P['eyes_shut'] = (ec, sh_)
    for s, n in ((-1, 'browL'), (1, 'browR')): e = E[(s + 1) // 2]; P[n] = (tuple(e + V((0, -.008, .012))), [brow(f'br{s}', [e + V((-s * .0100, -.0070, .0116)), e + V((0, -.0082, .0126)), e + V((s * .0110, -.0040, .0114))], .0033, C('#8E5E30'), flat=.8)])
    m = mouths(Face(F, H + V((0, 0, -.0115)), d=(0, -1, -.05)), .0155, .0130, th=.0018, curl=.17, skew=.03, lip='#A8703A', flat=.92, wob=.012, grin=.92)
    for k, v in m.items(): P[k] = (tuple(H + V((0, -.036, -.0115))), v)
    P['head'] = (neck, head)
    P['armL'] = ((-.036, -.008, .0330), [mitt('aL', [(-.0340, -.008, .0330), (-.0520, -.016, .0290), (-.0580, -.032, .0260)], [.0098, .0092, .0088], C(SKIN), thumb=(.8, .1, .7), curl=(.5, .2, -.3), hand=1.30)])
    P['armR'] = ((.036, -.008, .0330), [mitt('aR', [(.0340, -.008, .0330), (.0530, -.015, .0300), (.0590, -.031, .0300)], [.0098, .0092, .0088], C(SKIN), thumb=(-.7, .1, .8), curl=(-.4, .2, .3), hand=1.30)])
    hR = V((.0590, -.0400, .0320)); a_ = V((0, 0, 0)); rl = []; ang = (1.25, -.55, 1.15, -.60); p = V((-.004, 0, -.006))
    for i, t in enumerate(ang):
        d_ = V((math.cos(t), 0, math.sin(t))); L = .030; b_ = block(f'rl{i}', (0, 0, -.0032), (L, .0030, .0064), C(YEL if i % 2 == 0 else '#E3AE36', .3), dents=0, cuts=2, round_=.5); b_.data.transform(Matrix.Translation(p + d_ * L * .46 + V((0, -.0016 * (i % 2), 0))) @ Euler((0, -t, 0)).to_matrix().to_4x4()); rl.append(b_)
        for k in range(4): q_ = p + d_ * L * (.16 + .2 * k); u = V((-d_.z, 0, d_.x)); rl.append(roll(f'rk{i}{k}', [q_ + u * .0030 + V((0, -.0030 - .0016 * (i % 2), 0)), q_ + u * (.0012 if k % 2 else .0002) + V((0, -.0030 - .0016 * (i % 2), 0))], .0007, C('#3A2A22'), seg=4, per=1))
        p = p + d_ * L * .92; rl.append(keep(ell(f'rj{i}', p + V((0, -.0026, 0)), (.0024, .0022, .0024), C('#A9762A', .6), sub=1, dents=0)))
    P['held_rule'] = (tuple(hR), move(rl, hR, (0, 0, .15)))
    P['held_hammer'] = (tuple(hR), move([roll('hh', [(0, 0, -.018), (0, 0, .008), (.0008, 0, .036)], [.0040, .0034, .0036], C(WOOD), seg=8, per=3), fuse('hd', [sweep('hd1', [(-.013, 0, .037), (.010, 0, .037)], [.0068, .0062], C('#6E767E', .5)), sweep('hd2', [(.008, 0, .037), (.018, 0, .0365), (.025, 0, .033)], [.0058, .0040, .0022], C('#6E767E', .5), flat=1)], vox=.0011, smooth=2, dents=2)], hR, (.35, .20, .4)))
    return person('hobb', P, tris=8000, parents={'shell': 'head'})


def quill():
    C = clay; SK, FACE, DARK, MID, TIP, NET, CAP, CREAM, BRASS, PAPER = '#7B53A4', '#D3B0DC', '#54357C', '#6E469A', '#B68CD0', '#5FA79A', '#C8462E', '#F3E8D2', '#DDA840', '#F6EFDC'
    P = {}; r = random.Random(9); O = V((0, .002, .0620)); R_ = .0400
    ball = ell('ball', O, (R_, R_ * .97, R_ * .96), C(SK), sub=5, dents=6, dent=.0014); S = Surf(ball); body = [fine(ball, 1.2)]; fd = V((0, -1, .20)).normalized()
    long_, short = [], []; N = 122; hat = V((.10, .12, 1)).normalized()
    for i in range(N):
        z = 1 - 2 * (i + .5) / N; a = i * 2.39996; d = V((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z)); d = (d + V((r.uniform(-.06, .06), r.uniform(-.06, .06), r.uniform(-.06, .06)))).normalized(); fa = d.angle(fd)
        if fa < .80 or d.angle(hat) < .46 or d.z < -.72: continue
        b, n = S.near(O + d * .06); k = 1.0 if fa > 1.05 else .72; dd = (d + V((0, .10 if fa < 1.3 else 0, .06))).normalized()
        if i % 3 != 0 or fa < 1.05: long_.append(spike(f's{i}', b, dd, r.uniform(.0205, .0260) * k, r.uniform(.0044, .0052), C(MID if i % 2 else DARK), C(TIP)))
        else: short.append(spike(f'h{i}', b, dd, r.uniform(.009, .013), .0048, C(DARK), C(SK)))
    body += short
    for i, a in enumerate((-2.2, -1.25, -.35, .7, 1.75, 2.75)): d = V((math.cos(a), math.sin(a), 0)); b = O + d * .021 + V((0, 0, -.033)); body.append(sweep(f'ft{i}', [b, b + d * .006 + V((0, 0, -.014)), V((b.x + d.x * .011, b.y + d.y * .011, .0052))], [.0088, .0076, .0060], C(DARK if i % 2 else MID), seg=12, per=4, dents=1))
    P['body'] = (None, body); P['spines'] = (tuple(O), long_)
    # head: only the face turns, so it carries hat, glasses and opinion
    H = O + V((0, -.0305, .0085)); neck = tuple(O + V((0, -.010, .004)))
    skin = fuse('skull', [ell('h0', H, (.0235, .0150, .0225), C(FACE)), ell('h1', H + V((0, -.003, -.0090)), (.0180, .0130, .0130), C(FACE)), ell('cn', H + V((0, -.0080, -.0165)), (.0080, .0075, .0062), C(FACE))], vox=.0011, smooth=6, dents=3, dent=.0008); bend(skin, lambda c: H + Euler((.20, 0, 0)).to_matrix() @ (c - H)); F = Surf(skin); head = [fine(skin, 1.8)]; f_ = lambda x, z: F.ray((x, -.2, H.z + z), (0, 1, 0))[0]
    nz = f_(0, -.0015); head.append(fuse('nose', [sweep('ns', [nz + V((0, .004, .0060)), nz + V((0, -.0030, .0020)), nz + V((0, -.0082, .0008))], [.0030, .0036, .0026], C('#C592CC'))], vox=.0009, smooth=2, dents=0))
    for s in (-1, 1): head.append(ell(f'ck{s}', f_(s * .0135, -.0075) + V((0, .0008, 0)), (.0050, .0026, .0038), C('#E58BA8'), rot=(0, 0, s * .6), sub=3, dents=0))
    # pince-nez with a cord
    E = [f_(s * .0092, .0050) + V((0, .0026, 0)) for s in (-1, 1)]; er = .0074; gl = []
    for s, e in zip((-1, 1), E): head.append(hoop(f'pn{s}', e + V((0, -.0082, -.0012)), .0086, .0013, C(BRASS, .7), rot=(PI / 2 + .12, 0, s * .12), n=16)); gl.append(e + V((s * .0084, -.0080, -.0020)))
    head.append(roll('pb', [E[0] + V((.0080, -.0088, 0)), nz + V((0, -.0052, .0062)), E[1] + V((-.0080, -.0088, 0))], .0013, C(BRASS, .7), seg=6)); c0 = gl[1]; head.append(roll('cord', [c0, c0 + V((.0075, .0010, -.0100)), c0 + V((.0085, .0060, -.0210)), c0 + V((.0020, .0050, -.0290))], .0010, C('#3A2440'), seg=5, per=3))
    op, sh_ = [], []
    for s, e in zip((-1, 1), E): op += ball_eye(f'e{s}', e, er, look=(-s * .06, -1, -.16), pupil=.50, iris='#4E8F6B', irisr=.80, lid='#A578BC', lidup=(-s * .12, -.02, 1), lida=1.28, sparkr=.20, spark=(-.34, .30)); sh_ += shut_eye(f'e{s}', e, er, '#A578BC', sag=.26, line='#3F2358', th=.0012, lash=2)
    ec = tuple(H + V((0, -.014, .0050))); P['eyes_open'] = (ec, op); P['eyes_shut'] = (ec, sh_)
    for s, n in ((-1, 'browL'), (1, 'browR')): e = E[(s + 1) // 2]; P[n] = (tuple(e + V((0, -.004, .010))), [roll(f'br{s}', [F.near(V((e.x + s * x, H.y - .016, H.z + .0050 + z)))[0] + V((0, -.0014, .0004)) for x, z in ((-.0060, .0098), (-.0006, .0126 + .0022 * (s > 0)), (.0070, .0098 + .0022 * (s > 0)))], [.0013, .0020, .0010], C(DARK), seg=6)])
    m = mouths(Face(F, H + V((0, 0, -.0110)), d=(0, -1, -.05)), .0078, .0095, th=.0014, curl=.30, skew=.06, lip='#B0527E', dark='#4C1A3A', flat=.70)
    for k, v in m.items(): P[k] = (tuple(H + V((0, -.018, -.0110))), v)
    # bottle cap, worn at an angle, with the best gull feather
    ct = O + hat * .0420 + V((.0040, -.0070, .0035)); cr = (-.30, .30, 0); CM = Euler(cr).to_matrix(); cp = lambda p: ct + CM @ V(p)
    cap_ = keep(lathe('bcap', [(0, .0010), (.0165, .0005), (.0214, -.0010), (.0218, .0015), (.0188, .0080), (.0165, .0110), (.0130, .0120), (0, .0117)], C(CAP, .45), seg=34, per=1, dents=0)); bend(cap_, lambda c: V((c.x * (1 + .095 * max(0, 1 - c.z / .0125) * math.cos(math.atan2(c.y, c.x) * 17)), c.y * (1 + .095 * max(0, 1 - c.z / .0125) * math.cos(math.atan2(c.y, c.x) * 17)), c.z))); move(cap_, ct, cr); head.append(cap_)
    head += [keep(ell('cd', cp((0, 0, .0110)), (.0112, .0112, .0016), C(CREAM, .4), rot=cr, sub=3, dents=0)), keep(ell('cd2', cp((0, 0, .0122)), (.0056, .0056, .0014), C('#2F7F78', .4), rot=cr, sub=2, dents=0))]
    rows = []; fb = cp((.0150, .0060, .0060)); fdv = (CM @ V((.30, .55, 1))).normalized(); fsd = (CM @ V((1, -.5, -.1))).normalized()
    for i in range(9): t = i / 8; w = .0062 * math.sin(PI * min(1, t * .92 + .06)) ** .6 * (1 - .15 * (i % 2)); c = fb + fdv * .040 * t + V((.004 * t * t, .012 * t * t, 0)); rows.append([c - fsd * w, c - fsd * w * .3 + V((0, -.0006, 0)), c + fsd * w * .3 + V((0, -.0006, 0)), c + fsd * w])
    fe = keep(sheet('fea', rows, C('#EDEBE4'), thick=.0020)); fe.data.materials.append(C('#7C858C'))
    for f in fe.data.polygons:
        if (V(f.center) - fb).dot(fdv) > .029: f.material_index = 1
    head += [fe, roll('qui', [fb - fdv * .006, fb + fdv * .02 + V((.001, .003, 0)), fb + fdv * .037 + V((.0036, .0100, 0))], [.0014, .0013, .0008], C(CREAM), seg=5, per=1)]; P['head'] = (neck, head)
    # a scrap of net for a shawl, a cockle for a brooch
    net = []; NS = Surf(ell('ns', O, (.0530, .0515, .0500), C(NET), dents=0, lump=0, sub=4)); top_ = lambda a: .0580 - .0200 * max(0, -math.sin(a)) ** 1.5; bot = lambda a: .0330 - .0150 * max(0, -math.sin(a)) ** 3
    at = lambda a, f: NS.near(V((.07 * math.cos(a), .002 + .07 * math.sin(a), top_(a) * (1 - f) + bot(a) * f)))[0]; M_ = 18; nc = C(NET)
    for f, th in ((0, .0021), (1, .0019)): net.append(keep(sweep(f'ne{f}', [at(2 * PI * k / M_ * 2 / 2, f) for k in range(M_ + 1)], th, nc, seg=5, per=1, cap=False, dents=0, lump=.0003)))
    for q in (-1, 1):
        for k in range(M_): a = 2 * PI * k / M_; net.append(strand(f'nx{q}{k}', [at(a, 0), at(a + q * .33, .5), at(a + q * .70, 1)], .0013, nc))
    for k in range(M_ // 2): a = 2 * PI * (2 * k + .5) / M_; c = at(a, 1); net.append(roll(f'nt{k}', [c, c + V((0, 0, -.0050))], [.0013, .0018], nc, seg=4, per=1))
    P['shawl'] = (tuple(O + V((0, 0, -.004))), net)
    bq = at(-PI / 2 + .10, .30) + V((0, -.0020, .0005)); sh = [keep(sweep(f'cb{i}', [bq + V((0, 0, -.0058)), bq + V((math.sin(a) * .0062, -.0034, -.0058 + math.cos(a) * .0072)), bq + V((math.sin(a) * .0100, -.0010, -.0058 + math.cos(a) * .0122))], [.0016, .0027, .0021], C('#F4C9A4' if i % 2 else '#E9A07C', .5), seg=6, per=2, cap=False, dents=0)) for i, a in enumerate((-1.05, -.7, -.35, 0, .35, .7, 1.05))]; P['shawl'][1].extend(sh + [ell('cbb', bq + V((0, -.0010, -.0060)), (.0038, .0028, .0026), C('#D9825E', .5), sub=2, dents=0)])
    # arms: one to hold the book, one to correct you
    P['armL'] = ((-.0330, -.0140, .0500), [mitt('aL', [(-.0310, -.0140, .0500), (-.0520, -.0260, .0430), (-.0500, -.0480, .0420), (-.0360, -.0580, .0440)], [.0074, .0070, .0066, .0064], C(MID), thumb=(-.2, .3, 1), curl=(.5, -.1, .3), hand=1.35, vox=.0011)])
    fing = [(.0310, -.0140, .0520), (.0560, -.0240, .0480), (.0660, -.0360, .0610), (.0680, -.0420, .0740)]; hd = V(fing[-1])
    P['armR'] = ((.0330, -.0140, .0520), [fuse('aR', [sweep('a1', fing, [.0074, .0070, .0066, .0066], C(MID)), ell('a2', hd + V((0, -.0006, .0050)), .0088, C(MID)), sweep('a3', [hd + V((-.0010, -.0030, .0080)), hd + V((-.0014, -.0050, .0170)), hd + V((-.0020, -.0056, .0235))], [.0048, .0042, .0032], C(MID)), sweep('a4', [hd + V((-.0070, -.0030, .0030)), hd + V((-.0100, -.0060, .0070))], [.0042, .0032], C(MID))], vox=.0011, smooth=4, dents=2)])
    bk = V((-.0290, -.0765, .0480)); b = [block('cv', (0, 0, 0), (.0270, .0110, .0340), C('#2F6E68', .3), dents=3, cuts=5), block('pg', (.0014, -.0002, .0016), (.0262, .0076, .0308), C(PAPER), dents=1, cuts=4), ribbon('el', Surf(block('tb', (0, 0, 0), (.0272, .0112, .0342), C(CAP), cuts=5)), [(.0085, -.02, .001), (.0085, -.02, .017), (.0085, -.02, .033)], .0022, C(CAP), per=3, lift=.0012, across=4), ell('lb', (-.0030, -.0056, .0215), (.0066, .0012, .0044), C(PAPER), sub=3, dents=0, power=.6), roll('pc', [(.0150, -.0010, .004), (.0152, -.0010, .036)], .0019, C('#E9B035', .3), seg=6, per=1), roll('mk', [(-.004, .0005, .032), (-.0045, -.0010, .040), (-.0020, -.0030, .044)], [.0018, .0018, .0012], C('#C65D3C'), seg=5, per=2)]
    P['held_book'] = (tuple(bk), move(b, bk + V((0, 0, -.012)), (-.30, .10, -.35)))
    grow(P, 1.13); return person('quill', P, tris=8600, parents={'held_book': 'armL'})


ALL = {'june': june, 'hobb': hobb, 'quill': quill}
