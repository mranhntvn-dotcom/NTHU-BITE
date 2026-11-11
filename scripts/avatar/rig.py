"""One rig for both base bodies: landmarks are measured on each mesh, so the same 20 joints,
skin weights, garment shells and head table fit the boy and the girl.

    body = Body('boy')            # or 'girl'
    body.joints                   # [(name, parent, (x, y, z))] in the shared order
    body.surface()                # skinned Body surface
    body.shell([fields], offset)  # clipped, offset copy of the body surface (a garment that fits)
    body.head_point(alpha, theta, offset)   # point on the head (ears excluded) for hair/face
"""
import json
import math
from pathlib import Path

from geom import (clamp01, clip, dot, drop_islands, length, lerp, norm, normals, smoothstep, sub, vlerp)

DATA = Path(__file__).resolve().parent / 'data'
HEIGHT = 1.25
JOINT_NAMES = ['root', 'hips', 'spine', 'chest', 'neck', 'head']
for _s in ('L', 'R'):
    JOINT_NAMES += [n + _s for n in ('shoulder_', 'upper_arm_', 'lower_arm_', 'hand_', 'upper_leg_', 'lower_leg_', 'foot_')]
PARENTS = {'root': None, 'hips': 'root', 'spine': 'hips', 'chest': 'spine', 'neck': 'chest', 'head': 'neck'}
for _s in ('L', 'R'):
    PARENTS.update({'shoulder_' + _s: 'chest', 'upper_arm_' + _s: 'shoulder_' + _s, 'lower_arm_' + _s: 'upper_arm_' + _s,
                    'hand_' + _s: 'lower_arm_' + _s, 'upper_leg_' + _s: 'hips', 'lower_leg_' + _s: 'upper_leg_' + _s,
                    'foot_' + _s: 'lower_leg_' + _s})
BONES = {name: i for i, name in enumerate(JOINT_NAMES)}
TABLE_A, TABLE_T = 48, 96
HAND_LEN = .068


def _clusters(xs, gap=.018):
    xs = sorted(xs)
    out, start, prev = [], xs[0], xs[0]
    for x in xs[1:]:
        if x - prev > gap:
            out.append((start, prev)); start = x
        prev = x
    out.append((start, prev))
    return out


class Body:
    def __init__(self, name):
        self.name = name
        data = json.loads((DATA / f'base_{name}.json').read_text())
        self.points = [tuple(p) for p in data['positions']]
        self.tris = data['indices']
        self.normals = normals(self.points, self.tris)
        self._measure()
        self._table = None

    # --- landmarks ---------------------------------------------------------------------------------
    def _slice(self, y, half=.0125):
        return [p for p in self.points if abs(p[1] - y) < half]

    def _centroid(self, pts):
        n = len(pts)
        return tuple(sum(p[i] for p in pts) / n for i in range(3))

    def _measure(self):
        ys = [k * .005 for k in range(int(HEIGHT / .005) + 1)]
        # crotch: lowest height where the middle of the body is solid across x = 0
        self.crotch = next(y for y in ys if y > .3 and any(a < -.006 and b > .006 for a, b in _clusters([p[0] for p in self._slice(y)])))
        # arms: the separate outermost cluster on the +X side
        arm = {}
        for y in ys:
            pts = self._slice(y)
            if not pts or y < self.crotch - .08:
                continue
            cl = _clusters([p[0] for p in pts])
            a, b = cl[-1]
            if len(cl) >= 2 and a > .1:
                arm[y] = self._centroid([p for p in pts if a - 1e-9 <= p[0] <= b + 1e-9])
        arm_ys = sorted(arm)
        run = [arm_ys[0]]                                      # one contiguous run from the hand up (ears excluded)
        for y in arm_ys[1:]:
            if y - run[-1] > .011:
                break
            run.append(y)
        arm_ys = run
        self.armpit, self.hand_low = arm_ys[-1] + .0125, arm_ys[0]
        chain = [arm[y] for y in reversed(arm_ys)]            # top -> bottom
        d0 = norm(sub(chain[2], chain[0]))
        upper = tuple(chain[0][i] - d0[i] * .03 for i in range(3))
        d1 = norm(sub(chain[-1], chain[-3]))
        tip = tuple(chain[-1][i] + d1[i] * .012 for i in range(3))
        poly = [upper] + chain + [tip]
        seg = [length(sub(b, a)) for a, b in zip(poly, poly[1:])]
        total = sum(seg)

        def along(dist):
            for k, L in enumerate(seg):
                if dist <= L or k == len(seg) - 1:
                    return vlerp(poly[k], poly[k + 1], clamp01(dist / L))
                dist -= L
        wrist_d = total - HAND_LEN
        self.arm_pts = [upper, along(wrist_d * .5), along(wrist_d), tip]   # shoulder joint, elbow, wrist, tip
        # neck: narrowest silhouette between the shoulders and the head
        best = None
        for y in ys:
            if self.armpit + .05 < y < self.armpit + .26:
                pts = self._slice(y, .006)
                if pts:
                    w = max(abs(p[0]) for p in pts)
                    if best is None or w < best[0]:
                        best = (w, y)
        self.neck_y = best[1]
        self.chin = self.neck_y + .012
        self.head_c = (0., self.chin + .52 * (HEIGHT - self.chin), 0.)
        mid = self._slice(self.head_c[1], .02)
        self.head_c = (0., self.head_c[1], (max(p[2] for p in mid) + min(p[2] for p in mid)) / 2)
        self.ear_x = max(abs(p[0]) for p in self.points if p[1] > self.head_c[1] + .04) * 1.06
        # legs
        knee_ext = None
        self.ankle = .08
        leg = lambda y: [p for p in self._slice(y) if p[0] > 0 and p[0] < .16 and (y < self.crotch - .02 or True)]
        ky = lerp(.1, self.crotch, .5)
        kp = [p for p in self._slice(ky) if 0 < p[0] < .16]
        knee_ext = max(p[2] for p in kp) - min(p[2] for p in kp)
        for y in ys:
            if .03 < y < .25:
                pts = [p for p in self._slice(y) if 0 < p[0] < .2]
                if pts and max(p[2] for p in pts) - min(p[2] for p in pts) < knee_ext * 1.5:
                    self.ankle = y
                    break

        def leg_c(y):
            pts = [p for p in self._slice(y) if 0 < p[0] < .17 and not self._is_arm_raw(p)]
            return self._centroid(pts)
        self.leg_c = leg_c
        hip_c, knee_c, ankle_c = leg_c(self.crotch - .025), leg_c(lerp(self.ankle, self.crotch, .5)), leg_c(self.ankle + .01)
        self.knee = knee_c[1]

        def torso_z(y):
            pts = [p for p in self._slice(y) if abs(p[0]) < .06]
            return (max(p[2] for p in pts) + min(p[2] for p in pts)) / 2
        self.torso_z = torso_z
        c, a, n = self.crotch, self.armpit, self.neck_y
        self.levels = {'hips': c + .035, 'spine': lerp(c, a, .42), 'chest': lerp(c, a, .80), 'neck': n - .022, 'head': n + .006}
        pos = {'root': (0., 0., 0.)}
        for name in ('hips', 'spine', 'chest', 'neck', 'head'):
            y = self.levels[name]
            pos[name] = (0., y, torso_z(min(y, n - .01)))
        up, el, wr, _ = self.arm_pts
        for sfx, s in (('L', 1), ('R', -1)):
            m = lambda p: (s * p[0], p[1], p[2])
            pos['shoulder_' + sfx] = m((up[0] * .45, up[1] + .012, up[2]))
            pos['upper_arm_' + sfx], pos['lower_arm_' + sfx], pos['hand_' + sfx] = m(up), m(el), m(wr)
            pos['upper_leg_' + sfx] = m((hip_c[0], c - .012, hip_c[2]))
            pos['lower_leg_' + sfx] = m(knee_c)
            pos['foot_' + sfx] = m((ankle_c[0], self.ankle, ankle_c[2]))
        self.pos = pos
        self.joints = [(name, PARENTS[name], tuple(round(v, 5) for v in pos[name])) for name in JOINT_NAMES]
        self.elbow_d = length(sub(el, up))
        self.wrist_d = self.elbow_d + length(sub(wr, el))
        # arm thickness for the region test
        self.arm_reach = max(self._arm_measure(p)[0] for y in arm_ys for p in self._slice(y) if p[0] > arm[y][0] - .02 and p[0] > .1 and
                             abs(p[0] - arm[y][0]) < .06) + .014

    def _is_arm_raw(self, p):
        return abs(p[0]) > .1 and p[1] > self.hand_low - .01 and self._arm_measure(p)[0] < .06

    # --- arm region and skinning ---------------------------------------------------------------------
    def _arm_measure(self, p):
        """(distance to the arm chain, distance along it from the shoulder joint, closest point)."""
        s = 1 if p[0] >= 0 else -1
        q = (abs(p[0]), p[1], p[2])
        best, travelled = None, 0.
        pts = self.arm_pts
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            seg = sub(b, a)
            L = length(seg)
            t = dot(sub(q, a), seg) / (L * L)
            tc = clamp01(t)
            c = vlerp(a, b, tc)
            d = length(sub(q, c))
            along = travelled + (t if k == 0 and t < 0 else tc) * L
            if best is None or d < best[0]:
                best = (d, along, (s * c[0], c[1], c[2]))
            travelled += L
        return best

    def arm_field(self, p):
        """> 0 inside the arm region; continuous, so armholes are cut on the real boundary."""
        d, s, _ = self._arm_measure(p)
        return min(self.arm_reach - d, s + .025, abs(p[0]) - self.arm_pts[0][0] + .035, p[1] - self.hand_low + .03)

    def arm_s(self, p):
        return self._arm_measure(p)[1]

    @staticmethod
    def _chain(value, chain):
        for i, (bone, a, b) in enumerate(chain):
            if value <= a or i == len(chain) - 1:
                return {BONES[bone]: 1.}
            if value < b:
                t = smoothstep(a, b, value)
                return {BONES[bone]: 1 - t, BONES[chain[i + 1][0]]: t}
        return {BONES[chain[-1][0]]: 1.}

    def skin(self, p):
        side = 'L' if p[0] >= 0 else 'R'
        if p[1] > self.hand_low - .03 and self.arm_field(p) > -.004:
            s = self.arm_s(p)
            return self._chain(s, [('chest', -.025, .03), ('upper_arm_' + side, self.elbow_d - .028, self.elbow_d + .028),
                                   ('lower_arm_' + side, self.wrist_d - .02, self.wrist_d + .02), ('hand_' + side, 9, 9)])
        y, c, a, n = p[1], self.crotch, self.armpit, self.neck_y
        trunk = self._chain(y, [('hips', lerp(c, a, .22), lerp(c, a, .38)), ('spine', lerp(c, a, .55), lerp(c, a, .72)),
                                ('chest', n - .04, n - .012), ('neck', n - .004, n + .022), ('head', 9, 9)])
        leg_w = smoothstep(c + .035, c - .04, y)
        if leg_w <= 0:
            return trunk
        leg = self._chain(-y, [('upper_leg_' + side, -self.knee - .03, -self.knee + .03),
                               ('lower_leg_' + side, -self.ankle - .03, -self.ankle + .005), ('foot_' + side, 9, 9)])
        w = {k: v * (1 - leg_w) for k, v in trunk.items()}
        for k, v in leg.items():
            w[k] = w.get(k, 0.) + v * leg_w
        return w

    # --- surfaces ------------------------------------------------------------------------------------
    def weighted(self, points, tris, rest=None):
        return list(points), list(tris), [(0., 0.)] * len(points), [self.skin(p) for p in (rest or points)]

    def surface(self):
        return self.weighted(self.points, self.tris)

    def shell(self, fields, offset, push=None):
        """Clip the body by every field (keep >= 0), drop slivers, offset along normals.

        offset: metres or f(p). push(p, n): optional extra displacement (flares, loose hems)."""
        points, tris, nrm = self.points, self.tris, self.normals
        for f in fields:
            points, nrm, tris = clip(points, nrm, tris, f)
            if not tris:
                return [], [], [], []
        points, nrm, tris = drop_islands(points, nrm, tris)
        moved = []
        for p, n in zip(points, nrm):
            o = offset(p) if callable(offset) else offset
            q = (p[0] + n[0] * o, p[1] + n[1] * o, p[2] + n[2] * o)
            if push:
                d = push(p, n)
                q = (q[0] + d[0], q[1] + d[1], q[2] + d[2])
            moved.append(q)
        return self.weighted(moved, tris, points)

    def front_z(self, x, y, back=False):
        """z where a ray parallel to the Z axis at (x, y) first meets the body from the front (or back)."""
        best = None
        pts, tris = self.points, self.tris
        for k in range(0, len(tris), 3):
            a, b, c = pts[tris[k]], pts[tris[k + 1]], pts[tris[k + 2]]
            if min(a[0], b[0], c[0]) > x or max(a[0], b[0], c[0]) < x or min(a[1], b[1], c[1]) > y or max(a[1], b[1], c[1]) < y:
                continue
            d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(d) < 1e-14:
                continue
            u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / d
            v = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / d
            if u < -1e-9 or v < -1e-9 or u + v > 1 + 1e-9:
                continue
            z = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2])
            if best is None or (z < best if back else z > best):
                best = z
        return best

    def half_width(self, y):
        """Half width of the torso/legs (arms excluded) at height y."""
        pts = [abs(p[0]) for p in self._slice(y) if not (p[1] > self.hand_low - .03 and self.arm_field(p) > -.004)]
        return max(pts) if pts else .08

    def depth(self, y):
        pts = [p[2] for p in self._slice(y) if abs(p[0]) < .1]
        return (min(pts), max(pts)) if pts else (-.04, .06)

    # --- head radial table (hair and face) -----------------------------------------------------------
    def _is_ear(self, p):
        return abs(p[0]) > self.ear_x and p[1] < self.head_c[1] + .02

    def table(self):
        if self._table is not None:
            return self._table
        C = self.head_c
        samples = [p for p in self.points if p[1] > self.chin - .01 and not self._is_ear(p)]
        for k in range(0, len(self.tris), 3):
            a, b, c = (self.points[self.tris[k + j]] for j in range(3))
            m = ((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3, (a[2] + b[2] + c[2]) / 3)
            if m[1] > self.chin - .01 and not (self._is_ear(a) or self._is_ear(b) or self._is_ear(c)):
                samples.append(m)
        acc = [[[] for _ in range(TABLE_T)] for _ in range(TABLE_A + 1)]
        for p in samples:
            d = sub(p, C)
            r = length(d)
            alpha = math.acos(max(-1., min(1., -d[1] / r)))
            theta = math.atan2(d[0], d[2]) % (2 * math.pi)
            acc[round(alpha / math.pi * TABLE_A)][round(theta / (2 * math.pi) * TABLE_T) % TABLE_T].append(r)
        t = [[(max(c) if c else None) for c in row] for row in acc]
        for _ in range(60):
            changed = False
            for i in range(TABLE_A + 1):
                for j in range(TABLE_T):
                    if t[i][j] is None:
                        near = [t[ii][jj % TABLE_T] for ii in (i - 1, i, i + 1) for jj in (j - 1, j, j + 1)
                                if 0 <= ii <= TABLE_A and t[ii][jj % TABLE_T] is not None]
                        if near:
                            t[i][j] = sum(near) / len(near); changed = True
            if not changed:
                break
        t = [[v if v is not None else .15 for v in row] for row in t]
        for _ in range(2):
            t = [[(t[i][j] * 4 + t[max(0, i - 1)][j] + t[min(TABLE_A, i + 1)][j] + t[i][(j - 1) % TABLE_T] + t[i][(j + 1) % TABLE_T]) / 8
                  for j in range(TABLE_T)] for i in range(TABLE_A + 1)]
        self._table = t
        return t

    def head_radius(self, alpha, theta):
        t = self.table()
        fa = max(0., min(TABLE_A, alpha / math.pi * TABLE_A))
        ft = (theta % (2 * math.pi)) / (2 * math.pi) * TABLE_T
        i0, j0 = int(fa), int(ft) % TABLE_T
        i1, j1 = min(TABLE_A, i0 + 1), (j0 + 1) % TABLE_T
        da, dt = fa - i0, ft - int(ft)
        return t[i0][j0] * (1 - da) * (1 - dt) + t[i1][j0] * da * (1 - dt) + t[i0][j1] * (1 - da) * dt + t[i1][j1] * da * dt

    def head_point(self, alpha, theta, offset=0.):
        """alpha: 0 = straight down, pi = crown. theta: 0 = front, increasing toward +X."""
        r = self.head_radius(alpha, theta) + offset
        s = math.sin(alpha)
        C = self.head_c
        return (C[0] + r * s * math.sin(theta), C[1] - r * math.cos(alpha), C[2] + r * s * math.cos(theta))

    def alpha_at(self, y, theta=0., offset=0.):
        """alpha whose head point (at theta) sits at height y."""
        lo, hi = .02, math.pi - .02
        for _ in range(40):
            mid = (lo + hi) / 2
            if self.head_point(mid, theta, offset)[1] < y: lo = mid
            else: hi = mid
        return (lo + hi) / 2

    @property
    def head_r(self):
        return self.head_radius(math.pi / 2, math.pi / 2)


if __name__ == '__main__':
    for name in ('boy', 'girl'):
        b = Body(name)
        print(f'== {name}: crotch {b.crotch:.3f} armpit {b.armpit:.3f} hand_low {b.hand_low:.3f} neck {b.neck_y:.3f} chin {b.chin:.3f} '
              f'knee {b.knee:.3f} ankle {b.ankle:.3f} head_c {tuple(round(v, 3) for v in b.head_c)} head_r {b.head_r:.3f} '
              f'ear_x {b.ear_x:.3f} arm_reach {b.arm_reach:.3f}')
        for j in b.joints:
            if not j[0].endswith('_R'):
                print('  ', j[0], j[2])
