"""Small pure-Python geometry kit for the avatar generator.

A surface is (points, triangles, uv, weights): weights[i] maps joint index -> weight.
Coordinates: metres, +Y up, +Z forward, +X = figure's left.
"""
import math


def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def length(a): return math.sqrt(dot(a, a))
def lerp(a, b, t): return a + (b - a) * t
def vlerp(a, b, t): return (lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t))
def clamp01(t): return max(0., min(1., t))


def norm(a):
    n = length(a)
    return (a[0] / n, a[1] / n, a[2] / n) if n > 1e-12 else (0., 1., 0.)


def smooth(t):
    t = clamp01(t)
    return t * t * (3 - 2 * t)


def smoothstep(e0, e1, x):
    return smooth((x - e0) / (e1 - e0))


def normals(points, tris):
    """Area-weighted smooth normals, shared across duplicated positions (UV seams)."""
    acc = {}
    keys = [(round(p[0], 6), round(p[1], 6), round(p[2], 6)) for p in points]
    for k in range(0, len(tris), 3):
        a, b, c = tris[k], tris[k + 1], tris[k + 2]
        n = cross(sub(points[b], points[a]), sub(points[c], points[a]))
        for v in (a, b, c):
            t = acc.setdefault(keys[v], [0., 0., 0.])
            t[0] += n[0]; t[1] += n[1]; t[2] += n[2]
    return [norm(acc.get(key, (0., 1., 0.))) for key in keys]


def grid(rings, centers=None, closed=True, cap_start=False, cap_end=False):
    """rings[j] = list of (point, weights). Returns a surface wound to face away from `centers`."""
    rows, cols = len(rings), len(rings[0])
    width = cols + 1 if closed else cols
    points, uv, weights = [], [], []
    for j, ring in enumerate(rings):
        for i in range(width):
            p, w = ring[i % cols]
            points.append(p); weights.append(w)
            uv.append((i / (width - 1), j / max(1, rows - 1)))
    tris = []
    for j in range(rows - 1):
        for i in range(width - 1):
            a = j * width + i
            tris += [a, a + 1, a + width, a + 1, a + width + 1, a + width]
    for flag, j in ((cap_start, 0), (cap_end, rows - 1)):
        if not flag:
            continue
        ring = rings[j]
        c = tuple(sum(p[k] for p, _ in ring) / cols for k in range(3))
        centre = len(points)
        points.append(c); weights.append(ring[0][1]); uv.append((.5, j / max(1, rows - 1)))
        for i in range(width - 1):
            a = j * width + i
            tris += [centre, a + 1, a] if j == 0 else [centre, a, a + 1]
    if centers:
        j, i = rows // 2, cols // 4
        a, b, c = points[j * width + i], points[j * width + i + 1], points[(j + 1) * width + i]
        if dot(cross(sub(b, a), sub(c, a)), sub(a, centers[j])) < 0:
            tris = [tris[k + o] for k in range(0, len(tris), 3) for o in (0, 2, 1)]
    return points, tris, uv, weights


def merge(surfaces):
    points, tris, uv, weights = [], [], [], []
    for p, t, u, w in surfaces:
        base = len(points)
        points += p; uv += u; weights += w
        tris += [base + k for k in t]
    return points, tris, uv, weights


def ellipsoid(center, radii, weights, rings=10, segments=16):
    out, centers = [], []
    for r in range(1, rings):
        a = math.pi * r / rings
        y = center[1] - radii[1] * math.cos(a)
        ring = [((center[0] + radii[0] * math.sin(a) * math.cos(t), y, center[2] + radii[2] * math.sin(a) * math.sin(t)), weights)
                for t in (2 * math.pi * i / segments for i in range(segments))]
        out.append(ring); centers.append((center[0], y, center[2]))
    return grid(out, centers, cap_start=True, cap_end=True)


def tube(path, radius, weights, segments=10, squash=1., cap=True):
    """Round tube along a polyline. radius: number or f(t in 0..1); weights: dict or f(t)."""
    rings, centers = [], []
    ref = None
    for k, p in enumerate(path):
        t = k / (len(path) - 1)
        d = norm(sub(path[min(k + 1, len(path) - 1)], path[max(k - 1, 0)]))
        if ref is None:
            ref = (0., 0., 1.) if abs(d[2]) < .9 else (1., 0., 0.)
        n1 = norm(sub(ref, mul(d, dot(ref, d))))
        n2 = cross(d, n1)
        ref = n1
        r = radius(t) if callable(radius) else radius
        w = weights(t) if callable(weights) else weights
        rings.append([(add(p, add(mul(n1, r * math.cos(a)), mul(n2, r * squash * math.sin(a)))), w)
                      for a in (2 * math.pi * i / segments for i in range(segments))])
        centers.append(p)
    return grid(rings, centers, cap_start=cap, cap_end=cap)


def clip(points, nrm, tris, field):
    """Keep the part of each triangle where field(p) >= 0, splitting crossing edges."""
    values = [field(p) for p in points]
    points, nrm = list(points), list(nrm)
    cache, out = {}, []

    def cut(a, b):
        key = (a, b) if a < b else (b, a)
        if key not in cache:
            t = values[a] / (values[a] - values[b])
            points.append(vlerp(points[a], points[b], t))
            nrm.append(norm(vlerp(nrm[a], nrm[b], t)))
            values.append(0.)
            cache[key] = len(points) - 1
        return cache[key]

    for k in range(0, len(tris), 3):
        tri = tris[k:k + 3]
        inside = [values[v] >= 0 for v in tri]
        if all(inside):
            out.extend(tri)
            continue
        if not any(inside):
            continue
        poly = []
        for j in range(3):
            a, b = tri[j], tri[(j + 1) % 3]
            if inside[j]:
                poly.append(a)
            if inside[j] != inside[(j + 1) % 3]:
                poly.append(cut(a, b))
        for j in range(1, len(poly) - 1):
            out.extend((poly[0], poly[j], poly[j + 1]))
    used = sorted(set(out))
    remap = {v: i for i, v in enumerate(used)}
    return [points[v] for v in used], [nrm[v] for v in used], [remap[v] for v in out]


def drop_islands(points, nrm, tris, keep=.08):
    """Remove clipped slivers smaller than `keep` of the largest connected piece."""
    parent = list(range(len(points)))

    def find(v):
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v
    for k in range(0, len(tris), 3):
        a, b, c = find(tris[k]), find(tris[k + 1]), find(tris[k + 2])
        parent[b] = a
        parent[find(c)] = a
    sizes = {}
    for v in range(len(points)):
        r = find(v)
        sizes[r] = sizes.get(r, 0) + 1
    largest = max(sizes.values()) if sizes else 0
    kept = [tris[k + j] for k in range(0, len(tris), 3) if sizes[find(tris[k])] >= keep * largest for j in range(3)]
    used = sorted(set(kept))
    remap = {v: i for i, v in enumerate(used)}
    return [points[v] for v in used], [nrm[v] for v in used], [remap[v] for v in kept]


# --- quaternions (x, y, z, w) -------------------------------------------------------------------------
def q_mul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def q_inv(q):
    return (-q[0], -q[1], -q[2], q[3])


def q_rotate(q, v):
    x, y, z, _ = q_mul(q_mul(q, (v[0], v[1], v[2], 0.)), q_inv(q))
    return (x, y, z)


def q_between(a, b):
    """Shortest-arc rotation taking direction a to direction b."""
    a, b = norm(a), norm(b)
    d = dot(a, b)
    if d < -.999999:
        axis = norm(cross(a, (1., 0., 0.) if abs(a[0]) < .9 else (0., 1., 0.)))
        return (axis[0], axis[1], axis[2], 0.)
    c = cross(a, b)
    w = 1 + d
    n = math.sqrt(c[0] ** 2 + c[1] ** 2 + c[2] ** 2 + w * w)
    return (c[0] / n, c[1] / n, c[2] / n, w / n)


def q_axis(axis, angle):
    s = math.sin(angle / 2)
    a = norm(axis)
    return (a[0] * s, a[1] * s, a[2] * s, math.cos(angle / 2))
