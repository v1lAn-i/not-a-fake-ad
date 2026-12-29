"""blender -b --python atlas.py -- <out.png>: 4 x 4 cells of 256 px, painted with numpy"""
import numpy as np, sys, zlib, struct
N = 256; rng = np.random.default_rng(11); y, x = np.mgrid[0:N, 0:N]; X, Y = (x + .5) / N * 2 - 1, (y + .5) / N * 2 - 1; R = np.hypot(X, Y); A = np.arctan2(Y, X)
S = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); out = np.zeros((N * 4, N * 4, 4))
def put(i, rgb, a):
    a = np.clip(a, 0, 1) * S(1., .94, np.maximum(np.abs(X), np.abs(Y))); c = np.ones((N, N, 3)) * (np.array(rgb) if not isinstance(rgb, np.ndarray) else rgb); out[(i // 4) * N:(i // 4 + 1) * N, (i % 4) * N:(i % 4 + 1) * N] = np.dstack([np.clip(c, 0, 1), a])
def noise(f, seed, oct=4):
    r = np.random.default_rng(seed); o = np.zeros((N, N)); amp = .5
    for k in range(oct): c = f * 2 ** k; g = r.random((c + 1, c + 1)); u, v = (X + 1) / 2 * c, (Y + 1) / 2 * c; i, j = np.minimum(u.astype(int), c - 1), np.minimum(v.astype(int), c - 1); s, t = S(0, 1, u - i), S(0, 1, v - j); o += amp * ((g[j, i] * (1 - s) + g[j, i + 1] * s) * (1 - t) + (g[j + 1, i] * (1 - s) + g[j + 1, i + 1] * s) * t); amp *= .5
    return o / (1 - .5 ** oct)
put(0, (1, 1, 1), np.exp(-R * R * 5.5) * S(1, .75, R))
t = (Y + 1) / 2; w = .62 * np.sqrt(np.clip(t / .16, 0, 1)) * np.clip(1 - (t - .16) / .84, 0, 1) ** .8 * (t > 0) + 1e-4; put(1, (1, 1, 1), S(1.05, .25, np.abs(X) / w) * S(1, .55, t) ** .6)          # tracer: round head at the top, tail below
def puff(seed, n, spread, r0, r1):
    r = np.random.default_rng(seed); H = np.full((N, N), -1.); L = np.zeros((N, N)); al = np.zeros((N, N)); D = noise(6, seed) - .5
    for k in range(n):
        a, d = r.random() * 6.283, spread * np.sqrt(r.random()); cx, cy, q = np.cos(a) * d, np.sin(a) * d, r0 + (r1 - r0) * r.random(); u, v = (X + D * .12 - cx) / q, (Y + D[::-1] * .12 - cy) / q; z2 = 1 - u * u - v * v; z = np.sqrt(np.clip(z2, 0, 1)); h = np.where(z2 > 0, z * q + r.random() * .1, -1); m = h > H; H = np.where(m, h, H); L = np.where(m, np.clip(.42 + .5 * (-v * .75 - u * .35) + .28 * z, 0, 1), L); al = np.maximum(al, S(0, .28, z2))
    return L, al, H
L, al, H = puff(3, 15, .52, .26, .44); k = np.clip(L * 1.15 + D if (D := (noise(9, 4) - .5) * .25) is not None else 0, 0, 1)[..., None]; hot = np.array([1., .97, .62]); mid = np.array([1., .74, .16]); red = np.array([.86, .3, .05]); put(2, np.where(k > .55, mid + (hot - mid) * (k - .55) / .45, red + (mid - red) * k / .55), al)
L, al, H = puff(8, 17, .52, .24, .42); k = .25 + .75 * L; put(3, np.dstack([k, k, k]), al * .92)
put(4, (1, 1, 1), np.exp(-((R - .82) / .055) ** 2) + .25 * np.exp(-((R - .74) / .14) ** 2))
sp = np.zeros((N, N))                                                                                                                                                                          # comic burst
for k in range(13): a = k / 13 * 6.283 + rng.random() * .3; l = .55 + .42 * rng.random(); d = np.abs((A - a + np.pi) % (2 * np.pi) - np.pi); sp = np.maximum(sp, S(1, .35, R / l + d / (.16 + .1 * rng.random())))
put(5, np.dstack([np.ones((N, N)), .72 + .28 * S(.7, .15, R), .25 + .75 * S(.5, .05, R)]), np.maximum(sp, S(.42, .2, R)))
put(6, (1, 1, 1), S(1, 0, np.abs(X) / (.34 * (1 - Y * Y) + .001)) * S(1, .5, np.abs(Y)))
n1 = noise(5, 21); ring = np.exp(-((R - .7 + (n1 - .5) * .22) / .16) ** 2) * (.45 + n1 * 1.1) + .25 * S(.9, .2, R) * (noise(7, 5)); put(7, np.dstack([np.ones((N, N)), .8 + .2 * n1, .45 + .4 * n1]), ring)
cr = np.zeros((N, N))                                                                                                                                                                          # cracks in the road
for k in range(11):
    a = k / 11 * 6.283 + rng.random() * .4; px, py = 0., 0.; l = .5 + .42 * rng.random(); w = .034
    for s_ in range(9):
        a += (rng.random() - .5) * .9; qx, qy = px + np.cos(a) * l / 9, py + np.sin(a) * l / 9; dx, dy = qx - px, qy - py; tt = np.clip(((X - px) * dx + (Y - py) * dy) / (dx * dx + dy * dy), 0, 1); d = np.hypot(X - px - dx * tt, Y - py - dy * tt); cr = np.maximum(cr, S(w * 1.25, w * .4, d)); w *= .84; px, py = qx, qy
        if s_ in (2, 4) : b = a + (.9 if rng.random() < .5 else -.9); ex, ey = px + np.cos(b) * .2, py + np.sin(b) * .2; dx, dy = ex - px, ey - py; tt = np.clip(((X - px) * dx + (Y - py) * dy) / (dx * dx + dy * dy), 0, 1); d = np.hypot(X - px - dx * tt, Y - py - dy * tt); cr = np.maximum(cr, S(w, w * .3, d + tt * w * .6))
put(8, (.08, .08, .1), np.maximum(cr * .9, S(.55, .0, R + (n1 - .5) * .3) * .55)); put(9, (.06, .055, .06), S(.95, .15, R + (n1 - .5) * .5) * .8)
mz = np.zeros((N, N))
for k in range(5): a = -np.pi / 2 + (k - 2) * .5; l = [.5, .75, .97, .75, .5][k]; d = np.abs((np.arctan2(Y - .75, X) - a + np.pi) % (2 * np.pi) - np.pi); r = np.hypot(X, Y - .75) / 1.7; mz = np.maximum(mz, S(1, .3, r / l + d / .3))
put(10, np.dstack([np.ones((N, N)), .85 + .15 * mz, .5 + .5 * mz]), np.maximum(mz, np.exp(-((X / .3) ** 2 + ((Y - .7) / .22) ** 2))))
put(11, (1, 1, 1), np.maximum(S(.93, .9, R) * S(.8, .84, R) * (np.sin(A * 14) > -.35), S(.8, .76, R) * (.22 + .3 * R ** 3)))
put(12, (1, 1, 1), np.clip(np.exp(-np.abs(X) * 16) * S(1, 0, np.abs(Y)) + np.exp(-np.abs(Y) * 16) * S(1, 0, np.abs(X)) + np.exp(-R * R * 40), 0, 1)); put(13, (1, 1, 1), (np.maximum(np.abs(X), np.abs(Y) * .9) < .8) * 1.)
L, al, H = puff(15, 12, .4, .3, .5); put(14, (1, 1, 1), al * S(1, .1, R) * .8); put(15, (1, 1, 1), S(1, .5, np.abs(X)) * np.clip(1 - (Y + 1) / 2, 0, 1) ** 0 * S(-1, -.2, Y) * S(1., .9, Y) * (.5 + .5 * noise(12, 9)[0:1, :]))    # upright light shaft
img = np.round(np.clip(out, 0, 1) * 255).astype(np.uint8); raw = b''.join(b'\0' + r.tobytes() for r in img); ch = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d)); f = sys.argv[sys.argv.index('--') + 1]
open(f, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', N * 4, N * 4, 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 9)) + ch(b'IEND', b'')); print('ATLAS ok')
