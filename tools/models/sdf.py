"""Organic shapes: signed distance fields -> naive surface nets -> projected vertices with exact normals -> decimation (Blender)."""
import numpy as np, math, bpy
F = np.float32
def v3(*a): return np.array(a, F).reshape(3, 1)
def ln(p): return np.sqrt((p * p).sum(0))
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rmat(rx=0, ry=0, rz=0):
    c, s = math.cos, math.sin; X = np.array([[1, 0, 0], [0, c(rx), -s(rx)], [0, s(rx), c(rx)]]); Y = np.array([[c(ry), 0, s(ry)], [0, 1, 0], [-s(ry), 0, c(ry)]]); Z = np.array([[c(rz), -s(rz), 0], [s(rz), c(rz), 0], [0, 0, 1]]); return (Y @ X @ Z).astype(F)
def ell(p, c, r, R=None):
    q = p - v3(*c); q = R.T @ q if R is not None else q; r = v3(*r); k0 = ln(q / r); k1 = ln(q / (r * r)); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def ball(p, c, r): return ln(p - v3(*c)) - r
def cone(p, a, b, ra, rb=None):
    a, b = v3(*a), v3(*b); rb = ra if rb is None else rb; ba = b - a; q = p - a; t = np.clip((q * ba).sum(0) / float((ba * ba).sum()), 0, 1); return ln(q - ba * t) - (ra + (rb - ra) * t)
def path(p, pts, rs, k=.01):
    d = None
    for (a, b, ra, rb) in zip(pts, pts[1:], rs, rs[1:]): e = cone(p, a, b, ra, rb); d = e if d is None else (np.minimum(d, e) if k <= 0 else smin(d, e, k))
    return d
def box(p, c, s, r=.01, R=None):
    q = p - v3(*c); q = R.T @ q if R is not None else q; q = np.abs(q) - v3(*s) + r; return ln(np.maximum(q, 0)) + np.minimum(q.max(0), 0) - r
def plane(p, n, d): return p[0] * n[0] + p[1] * n[1] + p[2] * n[2] - d
def mir(p): return np.stack([np.abs(p[0]), p[1], p[2]])
def grad(f, P, e=.0012):
    K = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], F); g = np.zeros_like(P)
    for k in K: g += k.reshape(3, 1) * f(P + k.reshape(3, 1) * e)
    return g / (4 * e)
def nets(f, lo, hi, h):
    lo = np.array(lo, F); n = [int(math.ceil((hi[i] - lo[i]) / h)) + 1 for i in range(3)]; ax = [lo[i] + h * np.arange(n[i], dtype=F) for i in range(3)]; cs = 4; cx = [a[::cs] for a in ax]
    C = f(np.stack(np.meshgrid(*cx, indexing='ij')).reshape(3, -1)).reshape([len(c) for c in cx]); ix = [np.minimum((np.arange(n[i]) + 2) // cs, len(cx[i]) - 1) for i in range(3)]; D = C[ix[0]][:, ix[1]][:, :, ix[2]].copy(); m = np.nonzero(np.abs(D) < h * 6); P = np.stack([ax[i][m[i]] for i in range(3)]); D[m] = np.concatenate([f(P[:, a:a + 400000]) for a in range(0, P.shape[1], 400000)]) if P.shape[1] else 0
    s = D < 0; c = sum(s[a:n[0] - 1 + a, b:n[1] - 1 + b, d:n[2] - 1 + d].astype(np.int8) for a in (0, 1) for b in (0, 1) for d in (0, 1)); act = (c > 0) & (c < 8); I = np.nonzero(act); cnt = len(I[0]); idm = np.full(act.shape, -1, np.int64); idm[I] = np.arange(cnt); S = np.zeros((3, cnt), F); W = np.zeros(cnt, F)
    for a in range(3):
        for u in (0, 1):
            for v in (0, 1):
                o = [0, 0, 0]; o[(a + 1) % 3] = u; o[(a + 2) % 3] = v; e = list(o); e[a] = 1; da = D[I[0] + o[0], I[1] + o[1], I[2] + o[2]]; db = D[I[0] + e[0], I[1] + e[1], I[2] + e[2]]; x = (da < 0) != (db < 0); t = np.where(x, da / np.where(x, da - db, 1), 0); q = [np.where(x, F(o[i]), 0) for i in range(3)]; q[a] = t
                for i in range(3): S[i] += q[i] * x
                W += x
    V = lo.reshape(3, 1) + h * (np.stack(I).astype(F) + S / W); Q = []
    for a in range(3):
        u, v = (a + 1) % 3, (a + 2) % 3; A = [slice(None)] * 3; B = [slice(None)] * 3; A[a] = slice(0, -1); B[a] = slice(1, None); s0, s1 = s[tuple(A)], s[tuple(B)]; e = np.nonzero(s0 != s1); ok = (e[u] > 0) & (e[u] < n[u] - 1) & (e[v] > 0) & (e[v] < n[v] - 1); e = [q[ok] for q in e]; fl = s0[tuple(e)]
        def cell(du, dv): q = list(e); q[u] = q[u] + du; q[v] = q[v] + dv; return idm[tuple(q)]
        q = np.stack([cell(-1, -1), cell(0, -1), cell(0, 0), cell(-1, 0)], 1); q[~fl] = q[~fl][:, ::-1]; Q.append(q)
    return V, np.concatenate(Q)
def project(f, V, it=3):
    for _ in range(it): g = grad(f, V); V = V - f(V) * g / np.maximum((g * g).sum(0), .05)
    return V
def decimate(V, Q, tris):
    me = bpy.data.meshes.new("s"); me.from_pydata(V.T.tolist(), [], Q.tolist()); ob = bpy.data.objects.new("s", me); bpy.context.scene.collection.objects.link(ob); n0 = len(Q) * 2
    if n0 > tris: m = ob.modifiers.new("d", "DECIMATE"); m.ratio = tris / n0
    m = ob.modifiers.new("t", "TRIANGULATE"); e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = e.to_mesh(); v = np.empty(len(m2.vertices) * 3, F); m2.vertices.foreach_get("co", v); t = np.empty(len(m2.loops), np.int32); m2.loops.foreach_get("vertex_index", t); e.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return v.reshape(-1, 3).T, t.reshape(-1, 3)
class Piece:
    """one extracted surface; lods = triangle budgets"""
    def __init__(s, f, lo, hi, h, tris, mat, col=(255, 255, 255), kind="torso", hide=None, acc=0, uv=None):
        s.f, s.mat, s.col, s.kind, s.acc, s.uv, s.L = f, mat, col, kind, acc, uv, []; V, Q = nets(f, lo, hi, h); V = project(f, V, 2)
        if hide is not None:                              # drop faces buried under clothing
            d = hide(V); keep = (d[Q] > -.004).any(1); Q = Q[keep]; u, inv = np.unique(Q, return_inverse=True); V = V[:, u]; Q = inv.reshape(-1, 4)
        for t in tris:
            if not t: s.L.append(None); continue
            v, i = decimate(V, Q, t); v = project(f, v, 1); g = grad(f, v); s.L.append((v, g / np.maximum(ln(g), 1e-6), i))
