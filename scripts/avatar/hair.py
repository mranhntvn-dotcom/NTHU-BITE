"""Lock-based hair for both base bodies.

Every style is a scalp cap plus overlapping locks. A lock is a spline through head-relative control
points with a lens cross-section (domed outside, flat inside) that tapers to a point, so neighbouring
locks meet in clean creases instead of z-fighting. Control points are expressed with the body's head
radial table (`Body.head_point`), so one definition fits the boy and the girl.

UVs: u follows the angle around the head (the hair texture repeats in u); v follows height, which puts
the texture's shine band on one ring across all locks, and the flat underside of each lock samples the
darker end of the texture. Sculpted clumps instead use a grayscale ramp in the same atlas.
"""
import math
import random

from geom import add, clamp01, cross, dot, grid, length, lerp, merge, mul, norm, smooth, smoothstep, sub, vlerp
from rig import BONES

ROWS, AROUND = 13, 8
PI = math.pi


def _wrap(a):
    return (a + PI) % (2 * PI) - PI


def _catmull(ctrl, per=10):
    pts = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for k in range(per):
            t = k / per
            t2, t3 = t * t, t * t * t
            out.append(tuple(.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                   + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(3)))
    out.append(ctrl[-1])
    return out


def _station(i, n, dense):
    """Arc-length fraction of row i: rows bunch toward the tip when dense > 1."""
    t = i / (n - 1)
    return 1 - (1 - t) ** dense


def _resample(pts, n, dense=1.):
    seg = [length(sub(b, a)) for a, b in zip(pts, pts[1:])]
    total = sum(seg) or 1e-9
    out, k, acc = [], 0, 0.
    for i in range(n):
        target = total * _station(i, n, dense)
        while k < len(seg) - 1 and acc + seg[k] < target:
            acc += seg[k]; k += 1
        t = clamp01((target - acc) / seg[k]) if seg[k] > 1e-12 else 0.
        out.append(vlerp(pts[k], pts[k + 1], t))
    return out


def _orient_caps(surf, main, outs):
    """grid() appends cap fans after `main` triangle indices; flip any cap triangle facing against
    its cap's outward direction (one entry of `outs` per cap, in order)."""
    points, tris, uv, weights = surf
    per = (len(tris) - main) // max(1, len(outs))
    out = tris[:main]
    for c, d in enumerate(outs):
        fan = tris[main + c * per: main + (c + 1) * per]
        for k in range(0, len(fan), 3):
            a, b, cc = fan[k:k + 3]
            n = cross(sub(points[b], points[a]), sub(points[cc], points[a]))
            out += [a, b, cc] if dot(n, d) >= 0 else [a, cc, b]
    return points, out, uv, weights


def _interp(table, x):
    """Piecewise smooth interpolation through [(x, y)] sorted by x."""
    if x <= table[0][0]:
        return table[0][1]
    for (x0, y0), (x1, y1) in zip(table, table[1:]):
        if x <= x1:
            return lerp(y0, y1, smooth((x - x0) / (x1 - x0)))
    return table[-1][1]


def shine_texture(size=512):
    """Greyscale Hair atlas with the original strand texture above the clump shading ramp."""
    from PIL import Image
    img = Image.new('L', (size, size))
    px = []
    for y in range(size):
        v = y / (size - 1)
        base = 238 - 30 * smooth(v / .4) - 42 * smooth((v - .35) / .65)
        for x in range(size):
            u = x / size
            tau = 2 * PI * u
            streak = .5 + .5 * math.sin(64 * tau + 2.2 * math.sin(5 * tau))
            g = base * (1 - .05 * streak)
            centre = .2 + .018 * math.sin(12 * tau) + .008 * math.sin(31 * tau)
            d = (v - centre) / (.03 if v < centre else .05)
            broken = .6 + .4 * max(0., math.cos(24 * tau + .8 * math.sin(7 * tau))) ** .6
            shine = math.exp(-d * d) * broken
            g = g + (255 - g) * .85 * shine
            px.append(max(0, min(255, round(g))))
    img.putdata(px)
    atlas = Image.new('L', (size, size * 2))
    atlas.paste(img)
    ramp = Image.new('L', (1, size))
    ramp.putdata([round(56 + 199 * y / (size - 1)) for y in range(size)])
    atlas.paste(ramp.resize((size, size)), (0, size))
    return atlas.convert('RGBA')


def shade_uv(light):
    return .5, .502 + .496 * clamp01(light)


def legacy_uv(surface):
    """Place the original styles on the strand texture, inside the atlas seam."""
    points, tris, uv, weights = surface
    return points, tris, [(u, .001 + .498 * v) for u, v in uv], weights


class Kit:
    """Head-relative helpers for one body."""

    def __init__(self, body, seed):
        self.b = body
        self.C = body.head_c
        self.r = body.head_r
        self.rng = random.Random(seed)
        ear = [p for p in body.points if abs(p[0]) > body.ear_x * .96 and p[1] > body.chin]
        self.ear_c = (max(abs(p[0]) for p in ear) - .022, (min(p[1] for p in ear) + max(p[1] for p in ear)) / 2 + .01,
                      (min(p[2] for p in ear) + max(p[2] for p in ear)) / 2)
        self.ear_top = max(p[1] for p in ear if body._is_ear(p))
        self.ear_r = (.036, .055, .042)
        self.top_y = max(p[1] for p in body.points)
        self.span = 2.1 * self.r
        self._torso = {}
        self.covers_ears = False

    def j(self, amount):
        return self.rng.uniform(-amount, amount)

    # --- placement -------------------------------------------------------------------------------------
    def S(self, alpha, theta, off=0.):
        return self.b.head_point(alpha, theta, off)

    def A(self, y, theta, off=0.):
        return self.b.alpha_at(y, theta, off)

    def Y(self, f):
        """Height at fraction f of the head radius above the head centre."""
        return self.C[1] + f * self.r

    def horizontal(self, theta):
        return (math.sin(theta), 0., math.cos(theta))

    # --- collision ------------------------------------------------------------------------------------
    def torso(self, y):
        key = round(y, 2)
        if key not in self._torso:
            ys = [key + d for d in (-.02, -.01, 0., .01, .02)]
            hw = max(self.b.half_width(v) for v in ys)
            zs = [self.b.depth(v) for v in ys]
            self._torso[key] = (min(hw, .16), min(z[0] for z in zs), max(z[1] for z in zs))
        return self._torso[key]

    def clear(self, p, margin):
        C = self.C
        d = sub(p, C)
        r = length(d)
        if r > 1e-9 and p[1] > self.b.chin - .02:
            alpha = math.acos(max(-1., min(1., -d[1] / r)))
            theta = math.atan2(d[0], d[2])
            need = self.b.head_radius(alpha, theta) + margin
            if r < need:
                p = add(C, mul(d, need / r))
        if self.covers_ears:
            for s in (1, -1):
                c = (s * self.ear_c[0], self.ear_c[1], self.ear_c[2])
                q = [(p[i] - c[i]) / (self.ear_r[i] + margin) for i in range(3)]
                m = math.sqrt(sum(v * v for v in q))
                if 1e-9 < m < 1:
                    p = tuple(c[i] + q[i] / m * (self.ear_r[i] + margin) for i in range(3))
        if p[1] < self.b.neck_y + .01:
            hw, z0, z1 = self.torso(p[1])
            zc, a, bb = (z0 + z1) / 2, hw + margin + .006, (z1 - z0) / 2 + margin + .006
            qx, qz = p[0] / a, (p[2] - zc) / bb
            m = math.sqrt(qx * qx + qz * qz)
            if 1e-9 < m < 1:
                p = (qx / m * a, p[1], zc + qz / m * bb)
        return p

    # --- skin, uv --------------------------------------------------------------------------------------
    def weights(self, p):
        t = smoothstep(self.b.chin - .12, self.b.chin - .01, p[1])
        if t >= 1:
            return {BONES['head']: 1.}
        if t <= 0:
            return {BONES['chest']: 1.}
        return {BONES['head']: t, BONES['chest']: 1 - t}

    def v_of(self, y):
        return clamp01((self.top_y + .01 - y) / self.span)

    # --- surfaces --------------------------------------------------------------------------------------
    def lock(self, ctrl, width, thick=.011, taper=.5, root=.75, flat=.3, margin=.004, rows=ROWS, twist=0., tip=1.8, dense=1.35):
        """A tapered lens-section lock through world-space control points (root first)."""
        pts = _resample(_catmull(ctrl), rows, dense)
        pts = [self.clear(p, margin) for p in pts]
        theta0 = math.atan2(pts[rows // 2][0] - self.C[0], pts[rows // 2][2] - self.C[2])
        rings, centers, uvs = [], [], []
        for i, p in enumerate(pts):
            s = _station(i, rows, dense)
            T = norm(sub(pts[min(i + 1, rows - 1)], pts[max(i - 1, 0)]))
            axis = (self.C[0], min(p[1], self.C[1]), self.C[2])
            N0 = norm(sub(p, axis))
            N = norm(sub(N0, mul(T, dot(N0, T))))
            B = norm(cross(T, N))
            if twist:
                c, sn = math.cos(twist * s), math.sin(twist * s)
                B, N = norm(add(mul(B, c), mul(N, sn))), norm(sub(mul(N, c), mul(B, sn)))
            x = (s - taper) / (1 - taper) if s > taper else 0.
            prof = max(0., 1 - x ** tip) ** .7
            prof *= lerp(root, 1., smoothstep(0., .18, s))
            w = (width(s) if callable(width) else width) * prof
            th = (thick(s) if callable(thick) else thick) * max(prof, 0.)
            ring, uv = [], []
            for k in range(AROUND):
                a = 2 * PI * k / AROUND
                c, sn = math.cos(a), math.sin(a)
                q = add(p, add(mul(B, w * c), mul(N, th * sn if sn > 0 else th * flat * sn)))
                ring.append((q, self.weights(q)))
                th_v = theta0 + _wrap(math.atan2(q[0] - self.C[0], q[2] - self.C[2]) - theta0)
                uv.append((th_v / (2 * PI), min(1., self.v_of(q[1]) + .45 * max(0., -sn) + .14 * abs(c) ** 3 * (sn >= 0))))
            rings.append(ring); centers.append(sub(p, mul(N, .02))); uvs.append(uv)
        T0 = norm(sub(pts[1], pts[0]))
        surf = _orient_caps(grid(rings, centers, cap_start=True), (rows - 1) * AROUND * 6, [mul(T0, -1)])
        points, tris, _, weights = surf
        uv = []
        for row in uvs:
            uv += row + [(row[0][0] + (1 / (2 * PI)) * 0, row[0][1])]
        uv.append(uvs[0][0])
        return points, tris, uv[:len(points)], weights

    def clump(self, ctrl, width, depth=.010, taper=.35, root=.55, twist=.18, tone=(.19, 1.), outward=None,
              tip_power=.50):
        """Sculpt a full, softly tapered lock with a transported elliptical section."""
        rows, sides, dense = 10, 10, 1.55
        pts = [self.clear(p, .006) for p in _resample(_catmull(ctrl), rows, dense)]
        tangents = [norm(sub(pts[min(i + 1, rows - 1)], pts[max(0, i - 1)])) for i in range(rows)]
        mid = rows // 2
        direction = outward if outward is not None else sub(pts[mid], self.C)
        T = tangents[mid]
        normals = [None] * rows
        normals[mid] = norm(sub(direction, mul(T, dot(direction, T))))
        # Propagate from the middle so locks that turn away from the head keep a stable section.
        for indices, step in ((range(mid - 1, -1, -1), 1), (range(mid + 1, rows), -1)):
            for i in indices:
                N, T = normals[i + step], tangents[i]
                normals[i] = norm(sub(N, mul(T, dot(N, T))))

        rings, uvs = [], []
        for i, (p, T, N) in enumerate(zip(pts[:-1], tangents, normals)):
            s = _station(i, rows, dense)
            B = cross(T, N)
            c, sn = math.cos(twist * s), math.sin(twist * s)
            B, N = add(mul(B, c), mul(N, sn)), sub(mul(N, c), mul(B, sn))
            tip = max(0., (s - taper) / (1. - taper))
            profile = lerp(root, 1., smoothstep(0., .3, s)) * (1 - tip ** 1.55) ** tip_power
            ring, uv = [], []
            for j in range(sides):
                a = 2 * PI * j / sides
                across, dome = math.cos(a), math.sin(a)
                thickness = depth if dome >= 0 else depth * .66
                offset = mul(add(mul(B, width * across), mul(N, thickness * dome)), profile)
                q = self.clear(add(p, offset), .005)
                ring.append((q, self.weights(q)))
                gleam = smoothstep(-.42, .91, dome) * lerp(.89, 1., smoothstep(.07, .35, s)) * (1 - .17 * s)
                uv.append(shade_uv(lerp(*tone, gleam)))
            rings.append(ring)
            uvs.extend(uv + uv[:1])
        points, tris, _, weights = _orient_caps(grid(rings, pts, cap_start=True),
                                               (len(rings) - 1) * sides * 6, [mul(tangents[0], -1)])
        uvs.append(shade_uv(tone[0]))
        tip_index = len(points)
        points.append(pts[-1])
        weights.append(self.weights(pts[-1]))
        uvs.append(shade_uv(lerp(*tone, .58)))
        last_ring = (len(rings) - 1) * (sides + 1)
        for j in range(sides):
            tris.extend((tip_index, last_ring + j, last_ring + j + 1))
        return _orient_caps((points, tris, uvs, weights), len(tris) - sides * 3, [tangents[-1]])

    def cap(self, hairline, off=.006, rows=11, cols=56, shade=None, bulge=0.):
        """Scalp cover from the crown down to hairline(theta) -> height."""
        rings, centers, uvs = [], [], []
        for jj in range(rows):
            f = (jj + 1) / rows
            lift = off + bulge * (1 - smoothstep(.28, .70, f))
            ring, uv = [], []
            for i in range(cols):
                th = 2 * PI * i / cols
                th_s = _wrap(th)
                a_h = self.A(hairline(th_s), th_s, off)
                a = PI - .03 - f ** 1.1 * (PI - .03 - a_h)
                q = self.S(a, th_s, lift)
                ring.append((q, self.weights(q)))
                uv.append(shade_uv(shade(th_s, f)) if shade else (th / (2 * PI), self.v_of(q[1])))
            rings.append(ring); uvs.append(uv)
            centers.append((self.C[0], sum(p[1] for p, _ in ring) / cols, self.C[2]))
        points, tris, _, weights = _orient_caps(grid(rings, centers, cap_start=True), (rows - 1) * cols * 6, [(0., 1., 0.)])
        points[-1] = self.S(PI - .001, 0., off + bulge)
        uv = []
        for row in uvs:
            uv += row + [row[0] if shade else (1., row[0][1])]
        uv.append(shade_uv(shade(0., 0.)) if shade else (.5, 0.))
        return points, tris, uv, weights

    def blob(self, center, radii, rows=9, segs=16):
        """Smooth hair-coloured ellipsoid (bun core, tie knots)."""
        rings, centers, uvs = [], [], []
        for r in range(1, rows):
            a = PI * r / rows
            y = center[1] - radii[1] * math.cos(a)
            ring, uv = [], []
            for i in range(segs):
                t = 2 * PI * i / segs
                q = (center[0] + radii[0] * math.sin(a) * math.cos(t), y, center[2] + radii[2] * math.sin(a) * math.sin(t))
                ring.append((q, self.weights(q))); uv.append((i / segs, self.v_of(q[1])))
            rings.append(ring); centers.append((center[0], y, center[2])); uvs.append(uv)
        points, tris, _, weights = _orient_caps(grid(rings, centers, cap_start=True, cap_end=True), (rows - 2) * segs * 6,
                                                [(0., -1., 0.), (0., 1., 0.)])
        uv = []
        for row in uvs:
            uv += row + [(1., row[0][1])]
        uv += [(.5, self.v_of(center[1] - radii[1])), (.5, self.v_of(center[1] + radii[1]))]
        return points, tris, uv, weights

    def torus(self, center, axis, R, r, weights=None, segs=20, around=8):
        """Ring (hair tie, scrunchie) around `axis` through `center`."""
        axis = norm(axis)
        ref = (0., 1., 0.) if abs(axis[1]) < .9 else (1., 0., 0.)
        e1 = norm(cross(axis, ref)); e2 = cross(axis, e1)
        rings, centers = [], []
        for i in range(segs):
            t = 2 * PI * i / segs
            d = add(mul(e1, math.cos(t)), mul(e2, math.sin(t)))
            c = add(center, mul(d, R))
            ring = []
            for k in range(around):
                a = 2 * PI * k / around
                q = add(c, add(mul(d, r * math.cos(a)), mul(axis, r * math.sin(a))))
                ring.append((q, weights or self.weights(q)))
            rings.append(ring); centers.append(c)
        # rings around the loop: transpose into a closed grid along the loop
        rows = rings + [rings[0]]
        points, tris, uv, w = grid(rows, None, closed=True)
        # orient outward from each ring centre
        a0, a1, a2 = points[0], points[1], points[around + 1]
        if dot(cross(sub(a1, a0), sub(a2, a0)), sub(a0, centers[0])) < 0:
            tris = [tris[k + o] for k in range(0, len(tris), 3) for o in (0, 2, 1)]
        return points, tris, uv, w

    # --- lock recipes ----------------------------------------------------------------------------------
    def strand(self, theta, end_y, root_a=2.85, vol=.02, stop_a=1.45, out=0., curl=0., swing=0., back=0.,
               root_theta=None, lift_end=0.):
        """Control points for a lock from the crown down one side of the head, then hanging to end_y.

        vol: crown lift; out: extra outward spread while hanging; curl > 0 tucks the tip toward the
        neck, < 0 flicks it out; swing: theta drift along the lock; back: pull toward the back while
        hanging (long hair stays off the shoulders)."""
        rt = theta if root_theta is None else root_theta
        a_end = self.A(end_y, theta + swing, .008)
        a_stop = max(a_end, stop_a)
        ctrl = []
        for k in range(5):
            f = k / 4
            a = lerp(root_a, a_stop, f)
            th = lerp(rt, theta + swing * (.6 if a_end < a_stop else 1.), f)
            off = .006 + vol * (1 - .45 * f) + (lift_end * f ** 3 if a_end >= a_stop else 0.)
            ctrl.append(self.S(a, th, off))
        if a_end < a_stop:
            p0 = ctrl[-1]
            th0 = theta + swing * .6
            R0 = math.hypot(p0[0] - self.C[0], p0[2] - self.C[2])
            steps = 4
            for k in range(1, steps + 1):
                t = k / steps
                y = lerp(p0[1], end_y, t)
                th = th0 + swing * .4 * t
                if back:
                    target = PI if th >= 0 else -PI
                    th = lerp(th, target, back * smooth(t))
                R = R0 + out * t - curl * smoothstep(.55, 1., t)
                y += abs(curl) * .5 * smoothstep(.7, 1., t) if curl > 0 else 0.
                h = self.horizontal(th)
                ctrl.append((self.C[0] + h[0] * R, y, self.C[2] + h[2] * R))
        return ctrl

    def bang(self, theta, tip_y, sweep=0., root_a=2.55, vol=.013, lift=.006, mid=.5):
        """A front lock lying on the forehead, from under the crown mass to a point above the eyes."""
        a_tip = self.A(tip_y, theta + sweep, .006 + lift)
        a_mid = lerp(root_a, a_tip, mid)
        return [self.S(root_a, theta * .5 - sweep * .2, .016 + vol),
                self.S(a_mid, theta + sweep * .45, .006 + vol * .9),
                self.S(lerp(a_mid, a_tip, .6), theta + sweep * .85, .005 + vol * .55 + lift * .5),
                self.S(a_tip, theta + sweep, .004 + lift)]

    def hairline(self, front=.6, temple=.25, sideburn=-.1, ear=-.2, behind=-.45, nape=None):
        nape_y = self.b.chin + .035 if nape is None else nape
        table = [(0., self.Y(front)), (.6, self.Y(temple)), (1.15, self.Y(sideburn)), (1.5, self.Y(ear)),
                 (2.05, self.Y(behind)), (PI, nape_y)]
        return lambda th: _interp(table, abs(th))

    def scalp_line(self, front, temple, nape_y):
        """Run down the temple, arch over the ear, then wrap down to the nape."""
        ear = math.atan2(self.ear_c[0], self.ear_c[2] - self.C[2])
        table = [(0., self.Y(front)), (.68, self.Y(temple)),
                 (ear - .32, self.ear_top - .008), (ear, self.ear_top + .005),
                 (ear + .34, self.ear_top - .018), (2.64, nape_y + .009), (PI, nape_y)]
        return lambda th: _interp(table, abs(th))


# --- styles --------------------------------------------------------------------------------------------
def _ring(k, n, phase, lo=.6):
    """n angles around the head (skipping the face), lightly jittered."""
    out = []
    for i in range(n):
        th = -PI + 2 * PI * (i + phase) / n + k.j(.035)
        if abs(th) >= lo:
            out.append(th)
    return out


def _fringe(k, n, half, tip_y, sweep=0., width=.08, vol=.016, lift=.006, taper=.5, tip=1.8, root_a=2.92):
    """n forehead locks spread over [-half, half]; tip_y(i, theta) -> height of the tip."""
    parts = []
    for i in range(n):
        th = -half + 2 * half * i / max(1, n - 1) + k.j(.02)
        sw = sweep(th) if callable(sweep) else sweep
        parts.append(k.lock(k.bang(th, tip_y(i, th), sw, vol=vol, lift=lift, root_a=root_a), width + k.j(.005), .013,
                            taper=taper, root=.9, tip=tip))
    return parts


def sculpted_fringe(k, tips, width, depth=.012):
    """Each tip specifies its angle, height and the amount of sweep from the root."""
    parts = []
    for i, (theta, height, sweep) in enumerate(tips):
        lift = .012 + .003 * (i % 2)
        alpha = 2.86 - .045 * (i % 3)
        ctrl = k.bang(theta - sweep, k.Y(height), sweep, root_a=alpha,
                      vol=.028 + .006 * (i % 2), lift=lift, mid=.47)
        ctrl[0] = k.S(alpha, (theta - sweep) * .5 - sweep * .2, .021)
        parts.append(k.clump(ctrl, width + .004 * (i % 2), depth, root=.6, twist=.27 * math.copysign(1, sweep)))
    return parts


def layered_back(k, short, nape_y, sweep):
    """Close over the ears, then lengthen around the back into a few separate nape tips."""
    k.covers_ears = True
    line = k.scalp_line(front=.47, temple=.18, nape_y=nape_y + .012)
    parts = [k.cap(line, off=.009, bulge=.022, shade=lambda th, f: lerp(.87, .56, f))]
    for i, th in enumerate(_ring(k, 14, .5, .74)):
        azimuth = abs(th)
        rear = smoothstep(1.65, 2.68, azimuth)
        end = lerp(k.Y(.045 if short else -.27), nape_y + .021 * (i % 2), rear)
        temple = smoothstep(.99, 1.29, azimuth) * (1 - smoothstep(1.70, 2.10, azimuth))
        end = lerp(end, line(th) + .007, .74 * temple)
        ctrl = k.strand(th, end, root_a=2.93 - .05 * (i % 3), vol=.019 + .004 * (i % 2),
                        swing=sweep + k.j(.075), lift_end=.009, stop_a=1.16, out=.002, curl=.013)
        parts.append(k.clump(ctrl, .046 if short else .049, .012, taper=.44, root=.63, twist=.21))
    for th in (-2.86, -2.02, 1.88, 2.67):
        ctrl = k.strand(th, k.Y(.20 if short else -.04), root_a=2.99, vol=.027, swing=sweep + .10,
                        lift_end=.009, stop_a=1.20)
        parts.append(k.clump(ctrl, .040, .011, taper=.39, root=.51, twist=.30))
    return parts


def style_short(k):
    """Cloud-shaped tousle with a swept fringe, small temple tips and one crown tuft."""
    parts = layered_back(k, True, k.b.chin + .051, .07)
    parts += sculpted_fringe(k, [(-.96, -.17, -.10), (-.70, .15, .20), (-.48, .07, .22),
                                 (-.22, .09, .26), (.03, .035, .24), (.27, .13, .29),
                                 (.53, .21, .31), (.91, -.15, .26)], .035)
    for th, end in ((-.31, .56), (.34, .50)):
        ctrl = k.bang(th - .32, k.Y(end), .32, root_a=3.02, vol=.035, lift=.023)
        ctrl[0] = k.S(3.02, th * .5 - .224, .021)
        parts.append(k.clump(ctrl, .036, .012, twist=.29))
    base = k.S(2.99, -.62, .020)
    ctrl = [base, add(base, (.004, .039, .003)), add(base, (-.013, .061, .008)),
            add(base, (-.040, .062, .010))]
    parts.append(k.clump(ctrl, .013, .009, taper=.25, root=.91, outward=(0., 0., 1.)))
    return merge(parts)


def style_messy(k):
    """Layered shag with a centre-left part, cheekbone locks and a few skimming nape wisps."""
    parts = layered_back(k, False, k.b.chin + .011, .10)
    parts += sculpted_fringe(k, [(-1.01, -.49, -.23), (-.76, -.29, -.30), (-.49, -.12, -.28),
                                 (-.22, -.035, -.18), (.04, -.10, .22), (.32, -.13, .33),
                                 (.58, -.05, .31), (.86, -.36, .29), (1.04, -.53, .27)], .036, .014)
    for th, end in ((-.45, .28), (.34, .23), (.86, .11)):
        sweep = math.copysign(.31, th)
        ctrl = k.bang(th - sweep, k.Y(end), sweep, root_a=2.97, vol=.034, lift=.022)
        ctrl[0] = k.S(2.97, th * .5 - .7 * sweep, .021)
        parts.append(k.clump(ctrl, .035, .013, twist=.32))
    return merge(parts)


def style_part(k):
    """A 7:3 part with a small temple sweep and three broad locks across the forehead."""
    parts = layered_back(k, True, k.b.chin + .059, .17)
    for theta, height, root_theta, alpha, width in (
            (-.83, .12, -.49, 2.76, .046), (.20, .10, -.42, 2.62, .046),
            (.48, .16, -.46, 2.78, .050), (.82, .22, -.48, 2.97, .052)):
        off = .020
        ctrl = [k.S(alpha, root_theta, .022),
                k.S(lerp(alpha, k.A(k.Y(height), theta, off), .42), lerp(root_theta, theta, .46), .041),
                k.S(k.A(k.Y(height + .13), theta - .11, .025), theta - .11, .025),
                k.S(k.A(k.Y(height), theta, off), theta, off)]
        parts.append(k.clump(ctrl, width, .013, taper=.48, root=.49, twist=.35))
    return merge(parts)


def style_bob(k):
    """Rounded chin bob: full blunt fringe, tips tucked under, ears covered."""
    k.covers_ears = True
    parts = [k.cap(k.hairline(front=.45, temple=.0, sideburn=-.6, ear=-.6, behind=-.8))]
    end_c = k.b.chin + .01
    for layer, (n, vol, width) in enumerate([(18, .02, .074), (15, .034, .07)]):
        for th in _ring(k, n, .5 + .5 * layer, .62):
            a = abs(th)
            front = smoothstep(1.4, .7, a)
            end = end_c - .014 * front + .018 * smoothstep(1.8, PI, a) + .028 * layer * smoothstep(1.9, PI, a) + k.j(.004)
            ctrl = k.strand(th, end, vol=vol, curl=.03, out=.02, stop_a=1.5, swing=k.j(.03))
            parts.append(k.lock(ctrl, width + k.j(.005), .016, taper=.72, root=.85, tip=3.2))
    parts += _fringe(k, 9, .62, lambda i, th: k.Y(.03 + .035 * (i % 2) + k.j(.012) - .05 * smoothstep(.4, .62, abs(th))),
                     sweep=lambda th: th * .05, width=.075, vol=.018, lift=.005, taper=.62, tip=2.4)
    for s in (1, -1):
        ctrl = [k.S(2.4, s * .62, .024), k.S(1.7, s * .8, .026), (s * .15, k.Y(-.55), k.C[2] + .12), (s * .14, end_c - .02, k.C[2] + .1)]
        parts.append(k.lock(ctrl, .06, .014, taper=.62, tip=2.2))
    return merge(parts)


def style_long(k):
    """Long straight hair to mid-back with a soft fringe and face-framing side locks."""
    k.covers_ears = True
    parts = [k.cap(k.hairline(front=.45, temple=.0, sideburn=-.6, ear=-.6, behind=-.8))]
    end_back = k.b.armpit - .07
    for layer, (n, vol, width) in enumerate([(18, .018, .074), (15, .03, .07)]):
        for th in _ring(k, n, .5 + .5 * layer, .62):
            a = abs(th)
            if a < 1.3:
                end, back = k.b.chin - .09 - .06 * smoothstep(.7, 1.3, a), .0
            else:
                end, back = end_back + .025 * math.cos(th * 3) + k.j(.01) - .02 * layer, .55
            ctrl = k.strand(th, end, vol=vol, out=.008, curl=.008, stop_a=1.5, back=back, swing=k.j(.03))
            parts.append(k.lock(ctrl, width + k.j(.005), .016, taper=.76, root=.85, margin=.006, tip=2.8))
    parts += _fringe(k, 9, .62, lambda i, th: k.Y(.02 + .035 * (i % 2) + k.j(.012) - .06 * smoothstep(.4, .62, abs(th))),
                     sweep=lambda th: th * .04, width=.075, vol=.018, lift=.005, taper=.62, tip=2.2)
    for s in (1, -1):
        for d in (0, 1):
            x = .155 + .02 * d
            ctrl = [k.S(2.4, s * (.6 + .12 * d), .024), k.S(1.6, s * (.78 + .1 * d), .024), (s * x, k.Y(-.7), k.C[2] + .1 - .03 * d),
                    (s * (x + .01), k.b.chin - .11 - .04 * d, k.C[2] + .06 - .03 * d)]
            parts.append(k.lock(ctrl, .058, .014, taper=.66, margin=.006, tip=2.)) 
    return merge(parts)


def style_twintails(k):
    """Soft fringe and a smooth back gathered into two high tails with ties."""
    k.covers_ears = True
    parts = [k.cap(k.hairline(front=.45, temple=.05, sideburn=-.45, ear=-.5, behind=-.75))]
    ties = {}
    for s in (1, -1):
        base = k.S(2.25, s * 2.0, .022)
        out = norm(add(norm(sub(base, k.C)), (s * .3, -.1, -.2)))
        ties[s] = (base, out)
    for th in _ring(k, 20, .5, .62):
        a = abs(th)
        s = 1 if th >= 0 else -1
        if a < 1.3:
            ctrl = k.strand(th, k.b.chin + .01 - .012 * smoothstep(1.3, .7, a), vol=.016, curl=.022, out=.01, stop_a=1.5)
            parts.append(k.lock(ctrl, .068, .014, taper=.62, root=.8, tip=2.2))
        else:
            a_end = k.A(k.b.chin + .05, th, .006)
            low = k.S(a_end, th, .007)
            mid = k.S(lerp(a_end, 2.25, .5), lerp(th, s * 2.0, .45), .013)
            parts.append(k.lock([low, mid, k.S(2.27, s * 2.0, .018)], .07, .012, taper=.8, root=.6, tip=2.))
    parts += _fringe(k, 9, .62, lambda i, th: k.Y(.06 + .04 * (i % 2) + k.j(.015) - .05 * smoothstep(.4, .62, abs(th))),
                     sweep=lambda th: th * .08, width=.072, vol=.017, lift=.006, taper=.55, tip=2.)
    for s in (1, -1):
        parts.append(k.lock([k.S(2.4, s * .62, .022), k.S(1.7, s * .8, .024), (s * .155, k.Y(-.6), k.C[2] + .1),
                             (s * .15, k.b.chin - .03, k.C[2] + .085)], .05, .012, taper=.6, tip=2.))
    ties_out = []
    for s, (tie, out) in ties.items():
        e1 = norm(cross(out, (0., 1., 0.)))
        e2 = cross(out, e1)
        for m in range(9):
            ang = 2 * PI * m / 9
            o = add(mul(e1, .014 * math.cos(ang)), mul(e2, .014 * math.sin(ang)))
            start = add(tie, o)
            sp = .022 * math.cos(ang)
            sz = .02 * math.sin(ang)
            ctrl = [start, add(tie, add(mul(out, .05), (s * sp * .5, .03, sz * .5))),
                    add(tie, (s * (.085 + sp), .005, -.03 + sz)),
                    add(tie, (s * (.11 + sp * .8), -.12, -.045 + sz * .8)),
                    add(tie, (s * (.1 + sp * .6), -.27, -.04 + sz * .6)),
                    add(tie, (s * (.08 + sp * .4), -.4 + .02 * math.cos(ang * 2), -.03 + sz * .4))]
            parts.append(k.lock(ctrl, .026, .026, taper=.55, root=1., flat=1., margin=.008, tip=1.8))
        ties_out.append(k.torus(add(tie, mul(out, .03)), out, .022, .012))
    return {'hair': merge(parts), 'tie': merge(ties_out)}


def style_bun(k):
    """High bun: everything combed up to the crown, side-swept fringe and loose face-framing strands."""
    parts = [k.cap(k.hairline(front=.45, temple=.15, sideburn=-.25, ear=-.15, behind=-.55))]
    bun_dir = norm((0., 1., -.5))
    bun = add(k.S(math.acos(-bun_dir[1]), PI, .0), mul(bun_dir, .058))
    low_line = k.hairline(behind=-.5, ear=-.12, sideburn=-.2, temple=.15)
    for th in _ring(k, 24, .5, .6):
        a_low = k.A(low_line(th) + .01, th, .005)
        ctrl = [k.S(a_low, th, .005), k.S(lerp(a_low, 2.3, .5), th * .97, .011), k.S(2.5, lerp(th, PI * (1 if th > 0 else -1), .4), .014),
                add(bun, mul(norm(sub(k.S(2.6, th, .0), bun)), .025))]
        parts.append(k.lock(ctrl, .062, .011, taper=.85, root=.5, flat=.5, tip=2.))
    parts.append(k.blob(bun, (.05, .043, .048)))
    for m in range(7):
        ang = 2 * PI * m / 7
        ctrl = []
        for t in range(7):
            phi = ang + t * .85
            el = .85 * math.sin(t * .55 + m * 1.3)
            d = (math.cos(phi) * math.cos(el), math.sin(el) * .85, math.sin(phi) * math.cos(el))
            ctrl.append(add(bun, (d[0] * .053, d[1] * .046, d[2] * .051)))
        parts.append(k.lock(ctrl, .036, .011, taper=.7, root=.6, margin=.0, tip=2.))
    parts += _fringe(k, 6, .5, lambda i, th: k.Y(.12 + .08 * (i in (2, 3)) + k.j(.03)),
                     sweep=lambda th: -.16 if th < .1 else .12, width=.085, vol=.018, lift=.008, taper=.45, tip=1.6)
    for s in (1, -1):
        ctrl = [k.S(2.3, s * .6, .016), k.S(1.6, s * .78, .018), (s * .155, k.Y(-.55), k.C[2] + .09),
                (s * .16, k.Y(-.95), k.C[2] + .08), (s * .145, k.b.chin - .05, k.C[2] + .09)]
        parts.append(k.lock(ctrl, .028, .009, taper=.55, twist=1.2, tip=1.6))
    return merge(parts)


STYLES = {'short': style_short, 'messy': style_messy, 'part': style_part, 'bob': style_bob, 'long': style_long,
          'twintails': style_twintails, 'bun': style_bun}


def hair_meshes(body):
    """[(mesh name, [(material, surface)])] for every style on this body."""
    out = []
    for name, fn in STYLES.items():
        res = fn(Kit(body, 'hair-' + name))
        hair, tie = (res['hair'], res['tie']) if isinstance(res, dict) else (res, None)
        groups = [('Hair', hair if name in ('short', 'messy', 'part') else legacy_uv(hair))]
        if tie:
            groups.append(('HairTie', tie))
        out.append(('Hair_' + name, groups))
    return out
