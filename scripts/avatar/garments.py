"""Garment construction kit: body hull tables, fitted shells with loose pushes, ring-built skirts,
strips (ties, lapels), patches (prints, pockets), small solids (buttons, knots) and their skin weights.

Everything is expressed in each body's own landmarks (crotch, armpit, neck, knee, ankle, arm chain),
so the same definitions fit the boy and the girl.
"""
import math

from geom import add, clamp01, cross, dot, grid, length, lerp, merge, mul, norm, smooth, smoothstep, sub, vlerp
from rig import BONES

PI = math.pi
BINS = 64
STEP = .01


def wrap(a):
    return (a + PI) % (2 * PI) - PI


def orient_caps(surf, main, outs):
    points, tris, uv, weights = surf
    per = (len(tris) - main) // max(1, len(outs))
    out = tris[:main]
    for c, d in enumerate(outs):
        fan = tris[main + c * per: main + (c + 1) * per]
        for k in range(0, len(fan), 3):
            a, b, cc = fan[k:k + 3]
            n = cross(sub(points[b], points[a]), sub(points[cc], points[a]))
            out += [a, b, cc] if dot(n, d(points[a]) if callable(d) else d) >= 0 else [a, cc, b]
    return points, out, uv, weights


class Fit:
    """Measurement tables for one body (arms excluded)."""

    def __init__(self, body):
        self.b = body
        b = body
        samples = list(b.points)
        for k in range(0, len(b.tris), 3):
            a, c, d = (b.points[b.tris[k + j]] for j in range(3))
            samples.append(tuple((a[i] + c[i] + d[i]) / 3 for i in range(3)))
        trunk = [p for p in samples if not (p[1] > b.hand_low - .03 and b.arm_field(p) > -.004)]
        self.ys = [k * STEP for k in range(int((b.neck_y + .03) / STEP) + 1)]
        self.zc, self.table = [], []
        legs = {}
        for y in self.ys:
            pts = [p for p in trunk if abs(p[1] - y) < .008]
            if not pts:
                self.zc.append(self.zc[-1] if self.zc else 0.); self.table.append(self.table[-1] if self.table else [.05] * BINS)
                continue
            zc = (max(p[2] for p in pts) + min(p[2] for p in pts)) / 2
            row = [None] * BINS
            for p in pts:
                d = math.hypot(p[0], p[2] - zc)
                a = math.atan2(p[0], p[2] - zc) % (2 * PI)
                c = round(a / (2 * PI) * BINS)
                for k in range(c - 2, c + 3):            # project onto nearby bin directions (fills seams)
                    e = d * math.cos(2 * PI * k / BINS - a)
                    i = k % BINS
                    row[i] = e if row[i] is None else max(row[i], e)
            filled = [i for i in range(BINS) if row[i] is not None]
            for i in range(BINS):
                if row[i] is None:
                    lo = max((f for f in filled if f < i), default=filled[-1] - BINS)
                    hi = min((f for f in filled if f > i), default=filled[0] + BINS)
                    t = (i - lo) / (hi - lo)
                    row[i] = lerp(row[lo % BINS], row[hi % BINS], t)
            for _ in range(2):
                row = [max(row[i], (row[i - 1] + 2 * row[i] + row[(i + 1) % BINS]) / 4) for i in range(BINS)]
            self.zc.append(zc); self.table.append(row)
            side = [p for p in pts if p[0] > .004]
            if y < b.crotch - .01 and side:
                legs[round(y / STEP)] = (sum(p[0] for p in side) / len(side), (max(p[2] for p in side) + min(p[2] for p in side)) / 2,
                                         max(math.hypot(p[0] - sum(q[0] for q in side) / len(side), 0) for p in side))
        self.legs = legs

    def _row(self, y):
        f = clamp01(y / STEP / (len(self.ys) - 1)) * (len(self.ys) - 1)
        i = min(int(f), len(self.ys) - 2)
        return i, f - i

    def center_z(self, y):
        i, t = self._row(y)
        return lerp(self.zc[i], self.zc[i + 1], t)

    def hull(self, y, phi):
        i, t = self._row(y)
        fb = (phi % (2 * PI)) / (2 * PI) * BINS
        j = int(fb) % BINS
        u = fb - int(fb)
        r0 = lerp(self.table[i][j], self.table[i][(j + 1) % BINS], u)
        r1 = lerp(self.table[i + 1][j], self.table[i + 1][(j + 1) % BINS], u)
        return lerp(r0, r1, t)

    def at(self, y, phi, off=0.):
        r = self.hull(y, phi) + off
        return (r * math.sin(phi), y, self.center_z(y) + r * math.cos(phi))

    def leg(self, y):
        """(x centre, z centre) of the +X leg at height y (below the crotch)."""
        key = round(y / STEP)
        keys = sorted(self.legs)
        key = min(max(key, keys[0]), keys[-1])
        while key not in self.legs:
            key += 1
        return self.legs[key][:2]

    def front(self, x, y):
        z = self.b.front_z(x, y)
        return z if z is not None else self.center_z(y) + self.hull(y, 0.)


# --- fields (keep >= 0) -----------------------------------------------------------------------------------
def above(y): return lambda p: p[1] - y
def below(y): return lambda p: y - p[1]


def no_arms(body):
    return lambda p: -body.arm_field(p) if p[1] > body.hand_low - .03 else 1.


def only_arms(body):
    return lambda p: body.arm_field(p) if p[1] > body.hand_low - .03 else -1.


def sleeves(body, length):
    def field(p):
        if p[1] <= body.hand_low - .03:
            return 1.
        return max(-body.arm_field(p), length - body.arm_s(p))
    return field


def arm_between(body, s0, s1):
    def field(p):
        if p[1] <= body.hand_low - .03:
            return -1.
        return min(body.arm_field(p), body.arm_s(p) - s0, s1 - body.arm_s(p))
    return field


def neckline(body, drop=.03, dip=.03, width=.06):
    """Cut below the neck; dip lowers the front (scoop/V), width sets how far the dip spreads in x."""
    y = body.neck_y - drop
    z0 = body.pos['neck'][2]
    return lambda p: y - p[1] - dip * max(0., p[2] - z0) / .06 * max(0., 1 - (p[0] / width) ** 2)


def v_open(fit, y_top, y_point, half_top, y_open_low=None, half_low=0.):
    """Open front: removes a V from y_point up to y_top (and optionally a split below y_open_low)."""
    def field(p):
        if p[2] < fit.center_z(p[1]):
            return 1.
        y = p[1]
        if y >= y_point:
            half = half_top * smoothstep(y_point, y_top, y) ** .8
        elif y_open_low is not None and y < y_open_low:
            half = half_low * smoothstep(y_open_low, y_open_low - .06, y)
        else:
            half = 0.
        return abs(p[0]) - half if half > 0 else 1.
    return field


def level(body, f):
    return lerp(body.crotch, body.armpit, f)


# --- pushes (loose fit) ---------------------------------------------------------------------------------
def combine(*pushes):
    def push(p, n):
        out = (0., 0., 0.)
        for f in pushes:
            if f:
                out = add(out, f(p, n))
        return out
    return push


def arm_loose(body, base, flare=0., start=None, end=None):
    """Push sleeve points away from the arm chain: base everywhere, + flare toward the cuff (bell)."""
    end = end or body.wrist_d
    start = body.elbow_d * .6 if start is None else start

    def push(p, n):
        if p[1] <= body.hand_low - .03 or body.arm_field(p) < -.006:
            return (0., 0., 0.)
        d, s, c = body._arm_measure(p)
        k = smoothstep(-.02, .03, s)
        e = base * k + flare * smoothstep(start, end, s) ** 1.5
        return mul(norm(sub(p, c)), e)
    return push


def hem_flare(fit, y_start, y_end, amount):
    def push(p, n):
        t = smoothstep(y_start, y_end, p[1])
        if t <= 0:
            return (0., 0., 0.)
        d = norm((p[0], 0., p[2] - fit.center_z(p[1])))
        return mul(d, amount * t)
    return push


SKIRT_WAIST_F, SKIRT_FLARE, SKIRT_HIP = .36, .78, .04


def skirt_envelope(fit, y, phi):
    """Outer radius any catalogue skirt or trouser seat can reach at height y (tops clear it)."""
    b = fit.b
    e = 0.
    R = TROUSER_R.get(b.name)
    if R and y < level(b, TROUSER_RISE_F):
        e = trouser_radius(fit, y, phi, R, .008)[0] + .002
    return max(e, _skirt_only(fit, y, phi))


def _skirt_only(fit, y, phi):
    b = fit.b
    y_w = level(b, SKIRT_WAIST_F)
    if y >= y_w:
        return 0.
    y_f = y_w - SKIRT_HIP
    opened = max(0., y_f - y)
    return fit.hull(max(y, y_f, b.crotch + .05), phi) + .014 + opened * SKIRT_FLARE + .011 * smoothstep(0., .03, opened)


def over_skirt(fit, off, margin=.006, base=None):
    """Wrap a shell push so the hem stays outside every skirt below the skirt waist."""
    b = fit.b
    y_w = level(b, SKIRT_WAIST_F)

    def push(p, n):
        d = base(p, n) if base else (0., 0., 0.)
        if p[1] >= y_w + .01:
            return d
        q = (p[0] + n[0] * off + d[0], p[1], p[2] + n[2] * off + d[2])
        zc = fit.center_z(p[1])
        phi = math.atan2(q[0], q[2] - zc)
        r = math.hypot(q[0], q[2] - zc)
        need = skirt_envelope(fit, p[1], phi) + margin
        k = smoothstep(y_w + .01, y_w - .015, p[1])
        if r < need:
            extra = (need - r) * k
            return (d[0] + math.sin(phi) * extra, d[1], d[2] + math.cos(phi) * extra)
        return d
    return push


def trunk_above(body, y):
    """Keep the trunk above y and the whole arms (sleeve length is cut separately)."""
    return lambda p: max(p[1] - y, body.arm_field(p) if p[1] > body.hand_low - .03 else -1.)


def tube_point(fit, y_top, y_bot, off, flare, margin, y, phi, extra=0., env_floor=None):
    """A point on the surface hem_tube(...) builds (for buttons, pockets and bands placed on it)."""
    b = fit.b
    t = clamp01((y - y_top) / (y_bot - y_top))
    hy = max(y, b.crotch + .04)
    r = fit.hull(hy, phi) + off + flare * t ** 1.3
    if margin is not None:
        r = max(r, skirt_envelope(fit, y if env_floor is None else max(y, env_floor), phi) + margin)
    r += extra
    return (r * math.sin(phi), y, fit.center_z(hy) + r * math.cos(phi))


def hem_tube(fit, y_top, y_bot, off, flare=0., margin=.006, env_floor=None, rows=7, segs=72, gap=0., gap_from=None, uv=None):
    """Lower body of a top, ring-built around the trunk hull from y_top down to the hem at y_bot.

    Radius = max(hull + off + flare toward the hem, skirt envelope + margin), so a top always hangs
    cleanly over any skirt and never catches the crotch. gap: half-angle of a front opening below
    gap_from (open jackets)."""
    b = fit.b
    out, centers = [], []
    opened = gap > 0
    for j in range(rows + 1):
        t = j / rows
        y = lerp(y_top, y_bot, t)
        g = gap * (smoothstep(gap_from, gap_from - .03, y) if gap_from is not None else 1.) if opened else 0.
        row = []
        n = segs if not opened else segs + 1
        for i in range(n):
            phi = (2 * PI * i / segs) if not opened else lerp(max(g, .002), 2 * PI - max(g, .002), i / segs)
            row.append(tube_point(fit, y_top, y_bot, off, flare, margin, y, phi, env_floor=env_floor))
        out.append(row)
        centers.append((0., y, fit.center_z(max(y, b.crotch + .04))))
    w = trunk_weights(b)
    width = (segs if not opened else segs + 1) + (0 if opened else 1)
    uvf = None
    if uv:
        uvf = lambda i, j, p: uv(p, i / (width - 1), j / rows)
    return surface(out, w, closed=not opened, centers=centers, uv=uvf)


def leg_straight(fit, radius, gap=.007):
    """Straight-falling trouser legs: push each leg out to a constant radius around its own axis
    (no flare), easing in from the hips; the inner side stops `gap` short of the centre line."""
    b = fit.b

    def push(p, n):
        if p[1] > b.crotch + .05:
            return (0., 0., 0.)
        blend = smoothstep(b.crotch + .045, b.crotch + .0, p[1])
        s = 1 if p[0] >= 0 else -1
        cx, cz = fit.leg(min(p[1], b.crotch - .02))
        v = (p[0] - s * cx, 0., p[2] - cz)
        d = math.hypot(v[0], v[2])
        if d < 1e-6:
            return (0., 0., 0.)
        u = (v[0] / d, 0., v[2] / d)
        target = radius
        if u[0] * s < -.2:                       # inner side: keep the legs apart
            target = min(target, (cx - gap) / max(.2, -u[0] * s))
        e = max(0., target - d) * blend
        return mul(u, e)
    return push


TROUSER_RISE_F = .52      # high-rise waistband of the straight-cut trousers (fraction crotch -> armpit)
TROUSER_R = {'boy': .066}  # widest straight leg radius per body (tops clear this outline)


def trouser_radius(fit, y, phi, radius, off):
    """Seat of the straight-cut trousers: hugs the body at the high waistband, eases out over the lower
    belly to the outline of the two leg tubes, then stays there down to the crotch (no pinch)."""
    b = fit.b
    rise = level(b, TROUSER_RISE_F)
    hy = max(y, b.crotch - .03)
    zc = fit.center_z(hy)
    body_r = fit.hull(hy, phi) + off
    cx, cz = fit.leg(b.crotch - .03)
    outline = abs(cx * math.sin(phi)) + (cz - zc) * math.cos(phi) + radius + off
    k = smoothstep(rise - .01, rise - .08, y)
    tuck = (.005 + .014 * math.cos(phi) ** 2) * smoothstep(b.crotch + .04, b.crotch - .02, y)   # tuck the seat hem inside the legs
    return max(body_r, lerp(body_r, outline, k) - tuck), zc


def trouser_seat(fit, radius, off, rows=10, segs=72):
    b = fit.b
    rise = level(b, TROUSER_RISE_F)
    y_bot = b.crotch - .035
    out, centers = [], []
    for j in range(rows + 1):
        y = lerp(rise, y_bot, (j / rows) ** .8)
        row = []
        for i in range(segs):
            phi = 2 * PI * i / segs
            r, zc = trouser_radius(fit, y, phi, radius, off)
            row.append((r * math.sin(phi), y, zc + r * math.cos(phi)))
        out.append(row)
        centers.append((0., y, fit.center_z(max(y, b.crotch - .03))))
    weight = lambda p: b.skin((p[0] * .6, max(p[1], b.crotch + .03), p[2]))
    return surface(out, weight, centers=centers)


def leg_wide(fit, amount, inner=.4, top=None):
    b = fit.b
    top = b.crotch + .02 if top is None else top

    def push(p, n):
        if p[1] > top:
            return (0., 0., 0.)
        t = smoothstep(top, b.crotch - .1, p[1]) * (amount(p[1]) if callable(amount) else amount)
        s = 1 if p[0] >= 0 else -1
        cx, cz = fit.leg(min(p[1], b.crotch - .02))
        d = norm((p[0] - s * cx, 0., p[2] - cz))
        if d[0] * s < 0:
            t *= lerp(1., inner, min(1., -d[0] * s * 1.4))
        return mul(d, t)
    return push


# --- weights ---------------------------------------------------------------------------------------------
def skirt_weights(body, y_w, y_h, legs=.65):
    def w(p):
        front = smoothstep(-.35, .5, (p[2] - body.pos['hips'][2]) / max(.03, math.hypot(p[0], p[2] - body.pos['hips'][2])))
        t = smoothstep(y_w - .03, y_h, p[1]) * legs * (.25 + .75 * front)
        sx = max(-1., min(1., p[0] / .07))
        out = {BONES['hips']: 1 - t}
        if t > 0:
            out[BONES['upper_leg_L']] = t * (.5 + .5 * sx)
            out[BONES['upper_leg_R']] = t * (.5 - .5 * sx)
        return {k: v for k, v in out.items() if v > 1e-6}
    return w


def trunk_weights(body):
    return lambda p: body.skin((p[0] * .3, p[1], p[2]))


# --- builders --------------------------------------------------------------------------------------------
def surface(rows, weight, closed=True, centers=None, uv=None, outward=None):
    """rows: list of lists of points. weight(p) -> dict. uv(i, j, p) -> (u, v) optional."""
    wf = weight if callable(weight) else (lambda p: weight)
    rings = [[(p, wf(p)) for p in row] for row in rows]
    if centers is None:
        centers = [tuple(sum(p[i] for p in row) / len(row) for i in range(3)) for row in rows]
    pts, tris, uvs, ws = grid(rings, centers if outward is None else None, closed=closed)
    if outward is not None:
        a, b_, c = pts[0], pts[1], pts[(len(rows[0]) + (1 if closed else 0))]
        if dot(cross(sub(b_, a), sub(c, a)), outward) < 0:
            tris = [tris[k + o] for k in range(0, len(tris), 3) for o in (0, 2, 1)]
    if uv:
        width = len(rows[0]) + (1 if closed else 0)
        uvs = [uv(i % width, i // width, pts[i]) for i in range(len(pts))]
    return pts, tris, uvs, ws


def blob(center, radii, weights, rows=6, segs=10):
    rings, centers = [], []
    for r in range(1, rows):
        a = PI * r / rows
        y = center[1] - radii[1] * math.cos(a)
        rings.append([((center[0] + radii[0] * math.sin(a) * math.cos(t), y, center[2] + radii[2] * math.sin(a) * math.sin(t)), weights)
                      for t in (2 * PI * i / segs for i in range(segs))])
        centers.append((center[0], y, center[2]))
    return orient_caps(grid(rings, centers, cap_start=True, cap_end=True), (rows - 2) * segs * 6, [(0., -1., 0.), (0., 1., 0.)])


def tube(path, radius, weight, segs=8):
    """Round tube along a polyline; weight(p) -> dict. Open ends (thin details)."""
    rings, centers = [], []
    ref = None
    for k, p in enumerate(path):
        d = norm(sub(path[min(k + 1, len(path) - 1)], path[max(k - 1, 0)]))
        if ref is None:
            ref = (0., 0., 1.) if abs(d[2]) < .9 else (1., 0., 0.)
        n1 = norm(sub(ref, mul(d, dot(ref, d)))); n2 = cross(d, n1); ref = n1
        r = radius(k / (len(path) - 1)) if callable(radius) else radius
        rings.append([add(p, add(mul(n1, r * math.cos(a)), mul(n2, r * math.sin(a)))) for a in (2 * PI * i / segs for i in range(segs))])
        centers.append(p)
    return surface(rings, weight, centers=centers)


def disc_ring(fit, y, off, height, weight, segs=48, phi0=0., phi1=2 * PI, closed=True):
    """A band hugging the trunk hull between y and y + height (waistbands, hems, cuffs on the trunk)."""
    rows = []
    for j in range(3):
        yy = y + height * j / 2
        rows.append([fit.at(yy, phi0 + (phi1 - phi0) * i / (segs if closed else segs - 1), off + .002 * (j == 1)) for i in range(segs)])
    return surface(rows, weight, closed=closed)


def patch(fit, x0, x1, y0, y1, lift, weight, nx=8, ny=6, bulge=0., shape=None):
    """A front-facing patch on the body (prints, pockets). shape(u, v) -> (du, dv) optional warp."""
    rows = []
    for j in range(ny + 1):
        v = j / ny
        row = []
        for i in range(nx + 1):
            u = i / nx
            uu, vv = (u, v) if shape is None else shape(u, v)
            x = lerp(x0, x1, uu); y = lerp(y1, y0, vv)
            z = fit.front(x, y) + lift + bulge * math.sin(PI * u) * math.sin(PI * v)
            row.append((x, y, z))
        rows.append(row)
    pts, tris, _, ws = surface(rows, weight, closed=False, outward=(0., 0., 1.))
    uv = [((k % (nx + 1)) / nx, (k // (nx + 1)) / ny) for k in range(len(pts))]
    return pts, tris, uv, ws


def strip(points_l, points_r, weight, outward, uv=True):
    """Two-row ribbon between matching left/right polylines (top to bottom)."""
    rows = [[a, b] for a, b in zip(points_l, points_r)]
    wf = weight if callable(weight) else (lambda p: weight)
    rings = [[(p, wf(p)) for p in row] for row in rows]
    pts, tris, _, ws = grid(rings, None, closed=False)
    a, b_, c = pts[0], pts[1], pts[2]
    if dot(cross(sub(b_, a), sub(c, a)), outward) < 0:
        tris = [tris[k + o] for k in range(0, len(tris), 3) for o in (0, 2, 1)]
    n = len(rows)
    uvs = [(k % 2, (k // 2) / max(1, n - 1)) for k in range(len(pts))]
    return pts, tris, uvs, ws


def skirt(fit, y_w, y_h, flare=.55, pleats=0, pleat_depth=.0, ruffle=0, ruffle_amp=0., off=.008, rows=12, segs=96,
          start_r=None, weight=None, wave=0.):
    """A ring-built skirt from the waist (y_w) to the hem (y_h). Returns surface with u around, v down."""
    b = fit.b
    weight = weight or skirt_weights(b, y_w, y_h)
    waist = [fit.hull(y_w, 2 * PI * i / segs) + off for i in range(segs)] if start_r is None else start_r
    out = []
    for j in range(rows + 1):
        t = j / rows
        y = lerp(y_w, y_h, t)
        row = []
        for i in range(segs):
            phi = 2 * PI * i / segs
            y_f = y_w - SKIRT_HIP
            opened = max(0., y_f - y)
            hy = max(y, y_f, b.crotch + .05)
            if start_r is None:
                r = fit.hull(hy, phi) + off + .003 + opened * flare
            else:
                r = start_r[i] + (y_w - y) * flare
            if y < b.crotch + .02:
                r = max(r, fit.hull(y, phi) + off + .006)
            if pleats:
                tri = abs(((phi * pleats / (2 * PI)) % 1.) - .5) * 2
                r += pleat_depth * smoothstep(0., .03, opened) * (tri - .5)
            if ruffle:
                r += ruffle_amp * smoothstep(.55, 1., t) * math.sin(phi * ruffle)
            yy = y + (wave * math.sin(phi * ruffle) * smoothstep(.7, 1., t) if ruffle else 0.)
            zc = fit.center_z(max(y, b.crotch + .05))
            row.append((r * math.sin(phi), yy, zc + r * math.cos(phi)))
        out.append(row)
    return surface(out, weight, uv=lambda i, j, p: (i / segs, j / rows))


def foot_sole(fit, height, grow, weight_side, thickness=None):
    """A rounded slab under each foot following its footprint outline."""
    b = fit.b
    out = []
    for s in (1, -1):
        pts = [p for p in b.points if p[1] < .03 and p[0] * s > 0]
        cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[2] for p in pts) / len(pts)
        segs = 28
        rim = []
        for i in range(segs):
            a = 2 * PI * i / segs
            best = max((math.hypot(p[0] - cx, p[2] - cz) for p in pts if abs(wrap(math.atan2(p[0] - cx, p[2] - cz) - a)) < PI / segs * 1.6),
                       default=.03)
            rim.append(best)
        rim = [(rim[i - 1] + 2 * rim[i] + rim[(i + 1) % segs]) / 4 for i in range(segs)]
        rows = []
        for j, (y, g) in enumerate([(-.001, grow * .7), (height * .5, grow), (height, grow * .9)]):
            rows.append([(cx + (rim[i] + g) * math.sin(2 * PI * i / segs), y, cz + (rim[i] + g) * math.cos(2 * PI * i / segs))
                         for i in range(segs)])
        w = weight_side(s)
        surf = surface(rows, lambda p: w)
        # caps: bottom and top
        pts_, tris, uv, ws = surf
        base = len(pts_)
        pts_ = list(pts_) + [(cx, -.001, cz), (cx, height, cz)]
        ws = list(ws) + [w, w]; uv = list(uv) + [(.5, .5), (.5, .5)]
        width = segs + 1
        for i in range(segs):
            a, c = i, i + 1
            tris += [base, c, a] if True else []
            ta, tc = 2 * width + i, 2 * width + i + 1
            tris += [base + 1, ta, tc]
        surf = (pts_, tris, uv, ws)
        # fix orientation of the caps
        fixed = list(tris[:len(tris) - segs * 6])
        cap = tris[len(tris) - segs * 6:]
        for k in range(0, len(cap), 3):
            a, b2, c = cap[k:k + 3]
            nrm = cross(sub(pts_[b2], pts_[a]), sub(pts_[c], pts_[a]))
            want = -1 if a == base else 1
            fixed += [a, b2, c] if nrm[1] * want >= 0 else [a, c, b2]
        out.append((pts_, fixed, uv, ws))
    return merge(out)
