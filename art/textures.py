"""Seamless surface tiles: clay (thumbprints and tool grain) and sand (wind ripples and grain). RG = normal, B = height."""
import bpy, os, math
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = 512; rng = np.random.default_rng(11)

def pnoise(f, seed, oct=3, stretch=1):
    r = np.random.default_rng(seed); out = np.zeros((S, S)); amp = 1
    for o in range(oct):
        n = f * 2 ** o; nx = max(1, n // stretch); g = r.uniform(0, 2 * math.pi, (n, nx)); gx, gy = np.cos(g), np.sin(g)
        y = np.arange(S) / S * n; x = np.arange(S) / S * nx; xi = x.astype(int); yi = y.astype(int); xf = x - xi; yf = y - yi
        u = xf * xf * xf * (xf * (xf * 6 - 15) + 10); v = yf * yf * yf * (yf * (yf * 6 - 15) + 10); Y, X = np.meshgrid(yi, xi, indexing='ij'); YF, XF = np.meshgrid(yf, xf, indexing='ij'); V, U = np.meshgrid(v, u, indexing='ij')
        d = lambda a, b, fx, fy: gx[a % n, b % nx] * fx + gy[a % n, b % nx] * fy
        out += amp * ((d(Y, X, XF, YF) * (1 - U) + d(Y, X + 1, XF - 1, YF) * U) * (1 - V) + (d(Y + 1, X, XF, YF - 1) * (1 - U) + d(Y + 1, X + 1, XF - 1, YF - 1) * U) * V); amp *= .5
    return out

def save(h, k, name):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; l = np.sqrt(dx * dx + dy * dy + 1)
    hn = (h - h.min()) / (h.max() - h.min()); px = np.dstack([-dx / l * .5 + .5, -dy / l * .5 + .5, hn, np.ones_like(h)]).astype(np.float32)
    im = bpy.data.images.new(name, S, S); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(px.ravel()); s = bpy.context.scene
    s.render.image_settings.file_format = 'WEBP'; s.render.image_settings.quality = 88; s.view_settings.view_transform = 'Raw' if False else s.view_settings.view_transform
    p = os.path.join(ROOT, 'public', 'tex', name + '.webp'); im.filepath_raw = p; im.file_format = 'WEBP'; im.save(filepath=p, quality=88); print('WROTE', p, os.path.getsize(p) // 1024, 'KB')

X, Y = np.meshgrid(np.arange(S) / S, np.arange(S) / S)
def wrap(d): return d - np.round(d)
# clay: soft lumps, fine tool grain, and a scatter of thumbprints with curved ridges
h = pnoise(5, 1, 2) * .62 + pnoise(22, 5, 2) * .10 + pnoise(90, 2, 2) * .045
wx, wy = pnoise(5, 3, 2) * .035, pnoise(5, 4, 2) * .035
for i in range(15):
    cx, cy = rng.random(2); a = rng.random() * math.pi; r = rng.uniform(.085, .13); dx, dy = wrap(X - cx + wx), wrap(Y - cy + wy); u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a); v = v * .72
    d = np.sqrt((u * 1.0) ** 2 + (v + .35 * np.abs(u)) ** 2 + 1e-9); m = np.clip(1 - np.sqrt(u * u + v * v) / r, 0, 1); m = m * m * (3 - 2 * m)
    h = h * (1 - .3 * m) - .10 * m + np.sin(d * 2 * math.pi / .0125) * .062 * m * rng.uniform(.6, 1)
save(h, 9, 'clay')
# sand: long wind ripples bent by noise, with grain on top
b = pnoise(3, 7, 3) * .17 + pnoise(9, 8, 2) * .03; f = .55 + .75 * np.clip(pnoise(3, 9, 2) + .35, 0, 1)
t = (Y + b) * 9 * 2 * math.pi; rip = np.sin(t) + .28 * np.sin(2 * t + .9)
save(rip * .16 * f + pnoise(110, 10, 2) * .075 + pnoise(16, 12, 3) * .12, 9, 'sand')
