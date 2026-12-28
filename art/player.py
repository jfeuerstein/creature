"""The keeper of the Tide House. This file is also the worked example for people: read it before sculpting a neighbor.

The wool hat and the scarf come off: `hat` and `hair` hang on the head and turn about its joint, `scarf` hangs on the body.
The hair is cut to fit inside the hat, so nothing has to be hidden when the hat is on. Other hats are in wardrobe.py.
"""
import clay as K
from clay import *

COAT, HAT, SKIN, WOOL, BOOT, BRASS, HAIR = '#3E7E78', '#B4532F', '#E8B48C', '#EBDCC0', '#4B3A33', '#E3B34A', '#5A3520'
OFF = ('hat', 'brim', 'pom', 'scarf', 'scarf2')     # what comes off

_kit_ao = K._ao
def _ao(objs, dist):
    """bake twice, dressed and undressed: what was under the hat or the scarf must not stay black when they are taken off"""
    under = [o for o in objs if o.name in ('skull', 'hair', 'coat')]; off = [o for o in objs if o.name in OFF]
    if not under or not off: return _kit_ao(objs, dist)
    get = lambda o: np.array([tuple(c.color) for c in o.data.color_attributes['Col'].data], np.float32); put = lambda o, a: o.data.color_attributes['Col'].data.foreach_set('color', a.ravel())
    raw = {o: get(o) for o in under}
    for o in off: o.hide_render = True
    _kit_ao(under, dist); bare = {o: get(o) for o in under}
    for o in off: o.hide_render = False
    for o in under: put(o, raw[o])
    _kit_ao(objs, dist)
    for o in under: put(o, bare[o] if o.name == 'hair' else np.maximum(get(o), bare[o] * [.72, .72, .72, 1]).astype(np.float32))
K._ao = _ao


def crop(H):
    """a short tousled mop, one lump: a cap that turns under above the ears, and locks combed out from the crown"""
    C, c = clay(HAIR), Vector((0, -.0013, H + .003)); R = Vector((.0355, .0327, .0317)); cap = ell('hair', c, R, C, sub=4, lump=.0010, dents=0); zr = H + .0095
    for v in cap.data.vertices:
        if v.co.z < zr: v.co = Vector((v.co.x * .84, v.co.y * .84, zr + (v.co.z - zr) * .12))
    on = lambda a, t, up=0.0: c + Vector((R.x * math.sin(t) * math.cos(a), R.y * math.sin(t) * math.sin(a), R.z * math.cos(t))) * (1 + up); r = random.Random(4); L = [cap]
    for i in range(11):
        a = i * math.tau / 11 + r.uniform(-.12, .12); e = r.uniform(1.30, 1.40); w = r.uniform(.0078, .0094)
        L.append(sweep(f'lock{i}', [on(a - .5, .10, .0), on(a - .22, .55, .0), on(a, 1.0, .0), on(a + r.uniform(.10, .24), e, .005)], [.0040, w, w * .92, .0030], C, seg=10, per=5, flat=.46, dents=0))
    for i, (x, y, h) in enumerate(((.0095, -.001, .0085), (-.0085, .0040, .0070), (.002, .0125, .0060))):      # the bits that will not lie down stand up inside the pompom
        L.append(sweep(f'tuft{i}', [(x * -.3, .004, H + .030), (x * .35, .004 + (y - .004) * .4, H + .0335 + h * .55), (x, y, H + .0335 + h)], [.0064, .0050, .0022], C, seg=8, per=4, dents=0))
    o = K._join(L, 'hair'); hc, hr = Vector((0, .0025, H + .0185)), Vector((.0365, .0345, .0245)) * .915      # keep it all inside the hat
    for v in o.data.vertices:
        d = v.co - hc; e = math.sqrt(sum((x / y) ** 2 for x, y in zip(d, hr)))
        if e > 1 and d.z > .002 and (v.co - Vector((0, .004, H + .0455))).length > .0100: v.co = hc + d / e
    return o


def keeper():
    C = clay; T = math
    torso = [lathe('coat', [(0, .022), (.040, .022), (.0425, .030), (.036, .055), (.028, .080), (.021, .094), (0, .098)], C(COAT), dents=9, dent=.0024, dr=.016, lump=.0016)]
    for z in (.044, .060, .076): torso.append(ell(f'btn{z}', (0, -.0415 + (z - .03) * .27, z), (.003, .0022, .003), C(BRASS, .5), sub=2))
    scarf = [ring('scarf', (0, 0, .0945), (.024, .022), .0082, C(WOOL), n=14, wob=.002, dents=3),
             sweep('scarf2', [(.012, -.024, .092), (.017, -.034, .078), (.016, -.037, .060)], [.007, .0075, .0068], C(WOOL), flat=.5)]
    legs = {}
    for s, n in ((-1, 'legL'), (1, 'legR')):
        legs[n] = ((s * .017, .004, .032), [sweep(f'boot{s}', [(s * .017, .004, .034), (s * .018, .002, .012), (s * .019, -.014, .008)], [.0120, .0125, .0105], C(BOOT, .3))])
    H = .130  # head centre
    head = [ell('skull', (0, -.002, H), (.0345, .0315, .0325), C(SKIN), dent=.0008, lump=.0008, sub=5), ell('nose', (0, -.0355, H - .0045), (.0052, .0056, .0046), C('#DE9474'), sub=3)]
    for s in (-1, 1):
        head.append(ell(f'chk{s}', (s * .0205, -.0262, H - .0085), (.0062, .0030, .0044), C('#EA8F78'), sub=3, rot=(0, 0, s * .5)))
        head.append(ell(f'ear{s}', (s * .0345, .002, H - .002), (.0045, .0055, .0075), C('#DE9474'), sub=3))
    hat = [ell('hat', (0, .0025, H + .0185), (.0365, .0345, .0245), C(HAT), dents=7, dent=.0014, sub=5),
           ring('brim', (0, .0025, H + .0135), (.0355, .0330), .0072, C(HAT), n=18, dents=6), ell('pom', (0, .004, H + .0455), .0115, C(WOOL), dents=6, dent=.0014, dr=.007)]
    for i, x in enumerate((-.015, -.006, .004, .013)): head.append(sweep(f'hair{i}', [(x, -.0275, H + .0140), (x + .003, -.0345, H + .0095), (x + .008, -.0338, H + .0055)], [.0042, .0040, .0015], C(HAIR), seg=8))
    neck = (0, 0, .100)
    parts = {'body': (None, torso), 'scarf': ((0, 0, 0), scarf), **legs, 'head': (neck, head), 'hair': (neck, [crop(H)]), 'hat': (neck, hat)}
    # eyes: two replacement sets. mouths: four. The game shows one of each family at a time.
    E = H - .0005; M = H - .0145
    op = []
    for s in (-1, 1):
        op += [ell(f'eo{s}', (s * .0125, -.0318, E), (.0043, .0026, .0056), eye_black(), sub=3, rot=(0, 0, s * .28)), ell(f'eg{s}', (s * .0125 + .0014, -.0342, E + .0022), .0011, eye_white(), sub=2)]
    parts['eyes_open'] = (neck, op)
    parts['eyes_shut'] = (neck, [sweep(f'es{s}', [(s * .0085, -.0332, E), (s * .0125, -.0336, E - .0022), (s * .0165, -.0306, E)], .0011, C('#6B2A1C'), seg=6) for s in (-1, 1)])
    red = C('#7A2E20')
    parts['mouth_smile'] = (neck, [sweep('ms', [(-.0070, -.0302, M + .0016), (-.0035, -.0318, M - .0004), (0, -.0322, M - .0010), (.0035, -.0318, M - .0004), (.0070, -.0302, M + .0016)], [.0008, .0013, .0014, .0013, .0008], red, seg=8)])
    parts['mouth_flat'] = (neck, [sweep('mf', [(-.005, -.0312, M), (.005, -.0312, M)], .0011, red, seg=8)])
    parts['mouth_o'] = (neck, [ell('mo', (0, -.0308, M - .001), (.0040, .0020, .0046), red, sub=3)])
    parts['mouth_grin'] = (neck, [ell('mg', (0, -.0303, M - .001), (.0085, .0024, .0050), red, sub=3, power=.8), ell('mt', (0, -.0322, M + .0014), (.0060, .0010, .0014), C('#F6F1E6'), sub=2)])
    for s, n in ((-1, 'armL'), (1, 'armR')):
        parts[n] = ((s * .022, -.002, .085), [sweep(f'arm{s}', [(s * .020, -.002, .084), (s * .036, -.004, .068), (s * .043, -.008, .048)], [.0112, .0112, .0104], C(COAT)), ell(f'hand{s}', (s * .043, -.010, .040), (.0085, .0082, .0085), C(SKIN), sub=3)])
    # things carried in the right hand; the game toggles them
    met = C('#5B4A3A', .4); L = (.043, -.016, .012)
    lamp = [ell('lglow', (L[0], L[1], L[2] + .006), (.0088, .0088, .011), glow('#FFC36B', 2.2), sub=3), lathe('lbase', [(0, -.010), (.0115, -.010), (.0115, -.005), (0, -.004)], met, loc=L, seg=16), lathe('ltop', [(0, .018), (.0118, .017), (.006, .024), (0, .026)], met, loc=L, seg=16)]
    for a in range(4): x, y = L[0] + .0102 * T.cos(a * 1.57 + .7), L[1] + .0102 * T.sin(a * 1.57 + .7); lamp.append(sweep(f'lbar{a}', [(x, y, L[2] - .006), (x, y, L[2] + .018)], .0012, met, seg=6, per=2))
    hand = (.043, -.010, .040)
    parts['held_lantern'] = (hand, lamp)
    rod = [sweep('rod', [(.043, -.006, .034), (.056, -.060, .110), (.064, -.120, .165)], [.0034, .0024, .0013], C('#5A3520'), seg=8), ell('reel', (.046, -.018, .046), (.006, .004, .006), C(BRASS, .5), sub=3)]
    parts['held_rod'] = (hand, rod)
    net = [sweep('nstick', [(.043, .010, .020), (.043, -.060, .090)], .0028, C('#8A6A4A'), seg=8), ring('nring', (.043, -.076, .106), .017, .0020, met, rot=(.75, 0, 0)), lathe('nbag', [(.0165, .0), (.015, -.010), (.009, -.020), (0, -.023)], C('#D8CDB4'), loc=(.043, -.076, .106), rot=(.75, 0, 0), seg=16)]
    parts['held_net'] = (hand, net)
    B = (-.043, -.014, .014)
    parts['bucket'] = ((-.043, -.010, .040), [lathe('bk', [(0, -.010), (.012, -.010), (.016, .012), (.0172, .013), (.015, .012), (.0125, .002), (0, .001)], C('#6E95A6', .4), loc=B, seg=22), sweep('bh', [(B[0] - .0155, B[1], B[2] + .012), (B[0], B[1], B[2] + .027), (B[0] + .0155, B[1], B[2] + .012)], .0013, met, seg=6)])
    par = {k: 'head' for k in parts if k.startswith(('eyes_', 'mouth_'))}; par.update({k: 'armR' for k in parts if k.startswith('held_')}); par.update(bucket='armL', hat='head', hair='head', scarf='body')
    return Asset('keeper', parts, tris=9803.5, parents=par)          # 9000 and the hair


if __name__ == '__main__':
    export('player', [keeper()])
