"""Model container: collects parts, assigns bones, bakes ambient occlusion and writes the game's binary format.
Blender space: Z up, characters look towards -Y. Game space: Y up, so (x, y, z) becomes (x, z, -y)."""
import sys, os, math, struct, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, bmesh
from mathutils import Matrix, Vector, Euler
from mathutils.bvhtree import BVHTree
from sdf import *
import sdf as S
PI = math.pi

# ---------- hard surface primitives: each returns (verts Nx3, polygons) ----------
def _out(bm):
    bm.verts.index_update(); r = (np.array([v.co[:] for v in bm.verts], float).reshape(-1, 3), [tuple(v.index for v in f.verts) for f in bm.faces]); bm.free(); return r
def cube(sx, sy, sz, b=.03, seg=2, taper=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        k = 1 if taper is None or v.co.z < 0 else taper; ky = k if not isinstance(k, tuple) else k[1]; kx = k if not isinstance(k, tuple) else k[0]
        v.co = (v.co.x * sx * kx, v.co.y * sy * ky, v.co.z * sz)
    if b > 0 and seg > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(b, .49 * min(sx, sy, sz)), segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    return _out(bm)
def cyl(r1, r2, h, n=16, b=0, seg=1, caps=True):
    prof = []
    if caps: prof.append((0, -h / 2))
    if b > 0:
        for i in range(seg + 1): a = PI / 2 * i / seg; prof.append((r1 - b + b * math.sin(a), -h / 2 + b - b * math.cos(a)))
        for i in range(seg + 1): a = PI / 2 * i / seg; prof.append((r2 - b + b * math.cos(a), h / 2 - b + b * math.sin(a)))
    else: prof += [(r1, -h / 2), (r2, h / 2)]
    if caps: prof.append((0, h / 2))
    return lathe(prof, n)
def lathe(prof, n=24, a0=0, a1=2 * PI):
    full = abs(a1 - a0 - 2 * PI) < 1e-6; m = n if full else n + 1; V = []; idx = []
    for (r, z) in prof:
        if abs(r) < 1e-7: idx.append([len(V)] * m); V.append((0, 0, z))
        else:
            idx.append(list(range(len(V), len(V) + m)))
            for j in range(m): a = a0 + (a1 - a0) * j / n; V.append((r * math.cos(a), r * math.sin(a), z))
    F = []
    for i in range(len(prof) - 1):
        for j in range(n):
            k = (j + 1) % m; q = [idx[i][j], idx[i][k], idx[i + 1][k], idx[i + 1][j]]; u = []
            for x in q:
                if x not in u: u.append(x)
            if len(u) > 2: F.append(tuple(u))
    return np.array(V, float), F
def tube(pts, r, n=8, caps=True, closed=False, up=(0, 0, 1)):
    P = [Vector(p) for p in pts]; R = r if isinstance(r, (list, tuple)) else [r] * len(P); V = []; F = []; L = len(P); prev = None
    for i, p in enumerate(P):
        d = (P[(i + 1) % L] - P[i - 1]) if closed or 0 < i < L - 1 else (P[1] - P[0] if i == 0 else P[-1] - P[-2]); d.normalize()
        if prev is None: u = Vector(up); u = u if abs(u.dot(d)) < .95 else Vector((1, 0, 0)); a = d.cross(u).normalized()
        else: a = (prev - d * prev.dot(d)).normalized()
        b = d.cross(a); prev = a
        for j in range(n): t = 2 * PI * j / n; V.append(tuple(p + (a * math.cos(t) + b * math.sin(t)) * R[i]))
    for i in range(L if closed else L - 1):
        for j in range(n): k = (j + 1) % n; i2 = (i + 1) % L; F.append((i * n + j, i * n + k, i2 * n + k, i2 * n + j))
    if caps and not closed: F.append(tuple(range(n))[::-1]); F.append(tuple((L - 1) * n + j for j in range(n)))
    return np.array(V, float), F
def prism(poly, h, b=0, seg=1):
    """poly: outline in the XZ plane, extruded along Y"""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, -h / 2, z)) for x, z in poly]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, h, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if b: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    return _out(bm)
def torus(R, r, n=32, m=10, a0=0, a1=2 * PI): 
    return tube([(R * math.cos(a0 + (a1 - a0) * i / n), R * math.sin(a0 + (a1 - a0) * i / n), 0) for i in range(n if abs(a1 - a0 - 2 * PI) < 1e-6 else n + 1)], r, m, closed=abs(a1 - a0 - 2 * PI) < 1e-6)
def sphere(r, n=16, m=10, z0=-1, z1=1):
    a, b = math.asin(z0), math.asin(z1); return lathe([(r * math.cos(a + (b - a) * i / m) if abs(math.cos(a + (b - a) * i / m)) > 1e-6 else 0, r * math.sin(a + (b - a) * i / m)) for i in range(m + 1)], n)
def at(mesh, loc=(0, 0, 0), rot=(0, 0, 0), scl=1):
    V, F = mesh; s = scl if isinstance(scl, (tuple, list)) else (scl,) * 3; M = np.array(Euler(rot).to_matrix()); V2 = (V * np.array(s)) @ M.T + np.array(loc)
    if s[0] * s[1] * s[2] < 0: F = [f[::-1] for f in F]
    return V2, F
def join(*ms):
    V, F, n = [], [], 0
    for v, f in ms: V.append(v); F += [tuple(i + n for i in q) for q in f]; n += len(v)
    return np.concatenate(V), F
def mirror(mesh): return at(mesh, scl=(-1, 1, 1))
def both(mesh): return join(mesh, mirror(mesh))
def shade(mesh, angle=42):
    """triangulated, split normals: faces meeting under `angle` degrees are smoothed"""
    V, F = mesh; ca = math.cos(math.radians(angle)); fn = []; keep = []
    for f in F:
        p = V[list(f)]; n = np.zeros(3)
        for i in range(len(f)): n += np.cross(p[i], p[(i + 1) % len(f)])
        l = np.linalg.norm(n)
        if l > 1e-12: fn.append(n / l * l * .5); keep.append(f)
    F = keep; area = [np.linalg.norm(n) for n in fn]; un = [n / a for n, a in zip(fn, area)]; key = {}; rep = []
    for v in V: rep.append(key.setdefault(tuple(np.round(v, 5)), len(key)))
    inc = {}
    for fi, f in enumerate(F):
        for v in f: inc.setdefault(rep[v], []).append(fi)
    out = {}; P, N, T = [], [], []
    for fi, f in enumerate(F):
        c = []
        for v in f:
            n = sum(fn[g] for g in inc[rep[v]] if un[g] @ un[fi] > ca); n = n / max(np.linalg.norm(n), 1e-12); k = (rep[v], tuple(np.round(n, 2)))
            if k not in out: out[k] = len(P); P.append(V[v]); N.append(n)
            c.append(out[k])
        T += [(c[0], c[i], c[i + 1]) for i in range(1, len(c) - 1)]
    return np.array(P).T, np.array(N).T, np.array(T)

# ---------- skin weights ----------
def rigid(b): return lambda V: (np.full(V.shape[1], b), np.full(V.shape[1], b), np.ones(V.shape[1]))
def chain(parent, bones, pts, blend):
    """parent -> bones[0] at pts[0] -> bones[1] at pts[1] ... ; weights are blended around every joint"""
    P = [np.array(p, float) for p in pts]; B = [parent] + list(bones); bl = blend if isinstance(blend, (list, tuple)) else [blend] * len(bones)
    def w(V):
        n = V.shape[1]; best = np.full(n, 1e9); s = np.zeros(n); acc = 0; J = []
        for i in range(len(P) - 1):
            J.append(acc); d = P[i + 1] - P[i]; L = np.linalg.norm(d); d = d / L; q = V.T - P[i]; t = q @ d; tc = np.clip(t, -9 if i == 0 else 0, L if i < len(P) - 2 else 9); dist = np.linalg.norm(q - tc[:, None] * d, axis=1); m = dist < best - 1e-9; best[m] = dist[m]; s[m] = acc + tc[m]; acc += L
        b0 = np.full(n, B[0]); b1 = np.full(n, B[1]); w1 = np.zeros(n)
        for i, j in enumerate(J):
            lo = j - bl[i] if i == 0 else (J[i - 1] + j) / 2 if i > 0 else -9; m = s >= (lo if i else -1e9); x = np.clip((s - (j - bl[i])) / (2 * bl[i]), 0, 1); x = x * x * (3 - 2 * x); b0[m] = B[i]; b1[m] = B[i + 1]; w1[m] = x[m]
        return b0, b1, 1 - w1
    return w
def sided(wl, wr): 
    def w(V):
        a, b = wl(V), wr(V); m = V[0] >= 0; return tuple(np.where(m, x, y) for x, y in zip(a, b))
    return w

class Model:
    def __init__(s, name, bones=None, nl=1, ao=.85, aod=.7, floor=False, meta=None):
        s.name, s.nl, s.ao, s.aod, s.floor, s.meta = name, nl, ao, aod, floor, meta or {}; s.bones = bones or [("root", -1, (0, 0, 0))]; s.L = [[] for _ in range(nl)]; s.anims = []; s.id = {b[0]: i for i, b in enumerate(s.bones)}
    def b(s, n): return rigid(s.id[n])
    def _put(s, l, V, N, T, col, w, rough, metal, emis):
        V = np.asarray(V, float); C = col(V) if callable(col) else np.repeat(np.array(col, float).reshape(3, 1), V.shape[1], 1); w = w or rigid(0); s.L[l].append((V, np.asarray(N, float), np.asarray(T), np.clip(C, 0, 255), w(V), rough, metal, emis))
    def sdf(s, f, lo, hi, h, tris, col, w=None, rough=.6, metal=0, emis=0):
        V, Q = nets(f, lo, hi, h); V = project(f, V, 2); tris = tris if isinstance(tris, (tuple, list)) else (tris,)
        for l in range(s.nl):
            t = tris[min(l, len(tris) - 1)] if l < len(tris) else 0
            if not t: continue
            v, i = decimate(V, Q, t); v = project(f, v.astype(F_), 1); g = grad(f, v); s._put(l, v, g / np.maximum(S.ln(g), 1e-6), np.asarray(i).reshape(-1, 3), col, w, rough, metal, emis)
    def prim(s, fn, col, w=None, rough=.55, metal=0, emis=0, lods=None, angle=42):
        for l in range(s.nl):
            if lods is not None and l not in lods: continue
            m = fn(l) if callable(fn) else fn
            if m is None: continue
            s._put(l, *shade(m, angle), col, w, rough, metal, emis)
    def anim(s, name, n, fps, loop, pose): s.anims.append((name, n, fps, loop, pose))
    def write(s, out):
        rng = np.random.default_rng(5); K = 56; u = (np.arange(K) + .5) / K; ph = np.arange(K) * 2.399963; rays = np.stack([np.sqrt(u) * np.cos(ph), np.sqrt(u) * np.sin(ph), np.sqrt(1 - u)], 1)
        Va = np.concatenate([p[0] for p in s.L[0]], 1).T; off = 0; Ta = []
        for p in s.L[0]: Ta += (p[2] + off).tolist(); off += p[0].shape[1]
        if s.floor: z = float(Va[:, 2].min()) if s.floor is True else s.floor; n = len(Va); e = 60; Va = np.concatenate([Va, [[-e, -e, z], [e, -e, z], [e, e, z], [-e, e, z]]]); Ta += [[n, n + 1, n + 2], [n, n + 2, n + 3]]
        bvh = BVHTree.FromPolygons(Va.tolist(), Ta); lo, hi = Va.min(0) if not s.floor else Va[:-4].min(0), Va.max(0) if not s.floor else Va[:-4].max(0); g = lambda v: np.array([v[0], v[2], -v[1]]); a, b = g(lo), g(hi); mn, mx = np.minimum(a, b) - .02, np.maximum(a, b) + .02
        for lod in s.L[1:]:
            for p in lod: q = np.stack([p[0][0], p[0][2], -p[0][1]]); mn = np.minimum(mn, q.min(1) - .001); mx = np.maximum(mx, q.max(1) + .001)
        cen, ext = (mn + mx) / 2, (mx - mn) / 2; blob = bytearray(); lods = []; info = []
        for lod in s.L:
            vb = bytearray(); ib = []; nv = 0
            for (V, N, T, C, (b0, b1, w0), rough, metal, emis) in lod:
                n = V.shape[1]; occ = np.ones(n)
                if s.ao > 0:
                    for i in range(n):
                        nn = N[:, i]; t = np.cross(nn, (0, 0, 1) if abs(nn[2]) < .9 else (1, 0, 0)); t /= np.linalg.norm(t); bt = np.cross(nn, t); o = Vector(V[:, i] + nn * .006 * max(1, s.aod)); h = 0
                        for r in rays:
                            d = bvh.ray_cast(o, Vector(t * r[0] + bt * r[1] + nn * r[2]), s.aod)[3]
                            if d is not None: h += 1 - (d / s.aod) ** 1.2 * .8
                        occ[i] = 1 - s.ao * h / K
                P = (np.stack([V[0], V[2], -V[1]]) - cen[:, None]) / ext[:, None]; Ng = np.stack([N[0], N[2], -N[1]]); buf = np.zeros(n, dtype=[('p', '<i2', 3), ('ao', '<i2'), ('n', 'i1', 3), ('r', 'i1'), ('c', 'u1', 3), ('m', 'u1'), ('b', 'u1', 2), ('w', 'u1'), ('e', 'u1')])
                buf['p'] = np.round(np.clip(P, -1, 1) * 32767).T; buf['ao'] = np.round(np.clip(occ, 0, 1) * 32767); buf['n'] = np.round(Ng * 127).T; buf['r'] = round(rough * 127); buf['c'] = np.round(C).T; buf['m'] = round(metal * 255); buf['b'][:, 0] = b0; buf['b'][:, 1] = b1; buf['w'] = np.round(np.clip(w0, 0, 1) * 255); buf['e'] = round(emis * 255)
                vb += buf.tobytes(); ib.append(T + nv); nv += n
            I = np.concatenate(ib).astype('<u2' if nv < 65536 else '<u4').ravel(); L = dict(v=len(blob), nv=nv); blob += vb; L['i'] = len(blob); L['ni'] = len(I); L['wide'] = nv >= 65536; blob += I.tobytes(); blob += b'\0' * (-len(blob) % 4); lods.append(L); info.append((nv, len(I) // 3))
        H = [np.array(b[2], float) for b in s.bones]; rows = []; an = {}; Cm = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); Ci = np.linalg.inv(Cm)
        for (name, n, fps, loop, pose) in s.anims or [("rest", 1, 1, 1, lambda t: {})]:
            an[name] = [len(rows), n, fps, int(loop)]
            for k in range(n + 1 if loop and n > 1 else n):
                q = pose((k % n) / n if loop else k / max(n - 1, 1)); M = []; row = []
                for i, (bn, pa, _) in enumerate(s.bones):
                    v = q.get(bn, ()); r = Euler(v[:3]).to_matrix() if len(v) >= 3 and not hasattr(v, 'to_matrix') else Matrix.Identity(3); t = np.array(v[3:6]) if len(v) >= 6 else np.zeros(3); sc = v[6] if len(v) > 6 else 1; L4 = np.eye(4); L4[:3, :3] = np.array(r) * sc; L4[:3, 3] = H[i] + t - L4[:3, :3] @ H[i]; W = L4 if pa < 0 else M[pa] @ L4; M.append(W); row.append((Cm @ W @ Ci)[:3])
                rows.append(np.concatenate(row).astype('<f4'))
        fr = len(blob); blob += np.stack(rows).tobytes(); json.dump(dict(name=s.name, lods=lods, cen=[round(float(c), 5) for c in cen], ext=[round(float(c), 5) for c in ext], nb=len(s.bones), frames=fr, nf=len(rows), anims=an, meta=s.meta), open(f"{out}/{s.name}.json", "w")); open(f"{out}/{s.name}.bin", "wb").write(blob); print(f"MODEL {s.name}: verts/tris {info} frames {len(rows)} {len(blob) / 1024:.0f} KB")
F_ = np.float32
