"""Special collection: five original costumes (garments + accessories) on both bodies.

Mesh names are a contract with the catalog (docs/agent-prompts/CODEX-AVATAR-BODY-SETS.md):
Outer_sorcerer, Outer_vessel, Outer_black_coat, Dress_curse_robe, Dress_white_knight,
Acc_blindfold, Acc_curse_marks, Acc_black_sword, Acc_rapier. Hair lives in special_hair.py.
"""
import math

from garments import (PI, arm_between, arm_loose, disc_ring, level, neckline, patch, skirt, skirt_weights, sleeves,
                      strip, surface, trunk_above, trunk_weights, tube, v_open)
from geom import add, cross, lerp, merge, mul, norm, sub
from rig import BONES

MATERIALS = {'SpecialCoat': '#1F2433', 'SpecialTrim': '#B8323A', 'SpecialRobe': '#F2EFE8', 'SpecialSash': '#1B1A20',
             'SpecialMetal': '#C9CDD6', 'SpecialCloth': '#F6F4F0'}


def materials(writer):
    for name, color in MATERIALS.items():
        writer.material(name, color, double_sided=True)


# --- helpers ----------------------------------------------------------------------------------------------
def knee_f(body, extra=0.):
    """level() fraction for a hem just above the knee."""
    return (body.knee + .04 + extra - body.crotch) / (body.armpit - body.crotch)


def stand_collar(fit, off, height, flare=.004, gap=0., segs=48):
    """Upright collar ring around the neck (gap > 0 leaves the front open by that angle)."""
    b = fit.b
    y0 = b.neck_y - .016
    w = b.skin((0., b.neck_y - .03, b.pos['neck'][2]))
    rows = []
    for j in range(4):
        t = j / 3
        y = y0 + height * t
        row = []
        for i in range(segs + (0 if gap == 0 else 1)):
            phi = (gap + (2 * PI - 2 * gap) * i / segs) if gap else 2 * PI * i / segs
            r = fit.hull(y0, phi) + off + flare * t
            row.append((r * math.sin(phi), y, fit.center_z(y0) + r * math.cos(phi)))
        rows.append(row)
    return surface(rows, w, closed=gap == 0, centers=[(0., r[0][1], fit.center_z(y0)) for r in rows])


def box(p0, p1, side, half_w, half_t, weights, taper=1.):
    """Flat bar from p0 to p1; side = width direction. taper scales the far end."""
    axis = norm(sub(p1, p0))
    s = norm(sub(side, mul(axis, sum(a * b for a, b in zip(side, axis)))))
    t = norm(cross(axis, s))
    pts = []
    for end, k in ((p0, 1.), (p1, taper)):
        for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            pts.append(add(end, add(mul(s, a * half_w * k), mul(t, b * half_t * k))))
    quads = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1), (4, 5, 6, 7)]
    tris = []
    for a, b, c, d in quads:
        tris += [a, b, c, a, c, d]
    return pts, tris, [(0., 0.)] * len(pts), [weights] * len(pts)


def seg(a, b, n=5):
    return [add(a, mul(sub(b, a), k / (n - 1))) for k in range(n)]


def back_z(fit, y):
    return fit.center_z(y) - fit.hull(y, PI)


def coat(body, fit, hem_f, off=.024, open_front=False, flare=.05):
    """Long-sleeved coat shell + ring-built skirt of the coat down to level(hem_f)."""
    from wardrobe import top_parts
    neck = neckline(body, -.006, .0, .06)
    kw = dict(gap=.2, gap_from=level(body, .1)) if open_front else {}
    kw['env_floor'] = level(body, .06)
    shell, tube_, spec = top_parts(body, fit, neck, body.wrist_d - .004, off, hem_f, flare, arm_loose(body, .012), .03, **kw)
    if open_front:
        shell = body.shell([trunk_above(body, level(body, .42)), neck, sleeves(body, body.wrist_d - .004),
                            v_open(fit, body.neck_y - .03, level(body, .5), .045)], off, arm_loose(body, .012))
    return shell, tube_, spec


def cuffs(body, off, width=.018):
    from wardrobe import cuff
    return cuff(body, body.wrist_d - .004 - width, body.wrist_d - .004, off + .003, arm_loose(body, .015))


# --- garments ---------------------------------------------------------------------------------------------
def outer_sorcerer(body, fit):
    """Dark high-collar school coat to the knee, closed front with a row of metal buttons."""
    from wardrobe import tube_buttons
    shell, tube_, spec = coat(body, fit, knee_f(body), flare=.012)
    collar = stand_collar(fit, .026, .062, .006)
    btn = tube_buttons(fit, spec, [level(body, f) for f in (.86, .62, .38, .14)], .028, .0065)
    return [('SpecialCoat', merge([shell, tube_, collar])), ('SpecialMetal', btn)]


def outer_vessel(body, fit):
    """Short high-collar school jacket with a red hood folded on the back."""
    from wardrobe import hood, tube_buttons
    shell, tube_, spec = coat(body, fit, -.05, flare=.02)
    collar = stand_collar(fit, .026, .05, .004)
    btn = tube_buttons(fit, spec, [level(body, f) for f in (.8, .5, .2)], .028, .0065)
    return [('SpecialCoat', merge([shell, tube_, collar])), ('SpecialTrim', hood(fit, .034)), ('SpecialMetal', btn)]


def outer_black_coat(body, fit):
    """Long open black coat with a raised collar, grey trim on the front edges and cuffs."""
    shell, tube_, spec = coat(body, fit, knee_f(body, -.04), off=.026, open_front=True, flare=.02)
    collar = stand_collar(fit, .03, .05, .014, gap=.45)
    edges = []
    for s in (1, -1):
        left, right = [], []
        for k in range(12):
            y = lerp(body.neck_y - .03, level(body, .5), k / 11)
            hx = s * lerp(.03, .045 * .2, k / 11)
            left.append((hx, y, fit.front(hx, y) + .03))
            right.append((hx + s * .012, y, fit.front(hx + s * .012, y) + .031))
        edges.append(strip(left, right, trunk_weights(body), (0., 0., 1.)))
    return [('SpecialCoat', merge([shell, tube_, collar])), ('SpecialTrim', merge(edges + [cuffs(body, .026)]))]


def dress_curse_robe(body, fit):
    """Ankle-length white robe: wide sleeves, crossed collar edges and a black sash."""
    y_w = level(body, .3)
    loose = arm_loose(body, .018, .07, start=body.elbow_d * .8)
    top = body.shell([trunk_above(body, y_w - .02), neckline(body, .0, .1, .05), sleeves(body, body.wrist_d)], .015, loose)
    y_h = body.ankle + .045
    lower = skirt(fit, y_w, y_h, flare=.28, off=.016, rows=14, weight=skirt_weights(body, y_w, y_h))
    edges = []
    for s in (1, -1):
        left, right = [], []
        for k in range(12):
            t = k / 11
            y = lerp(body.neck_y - .01, y_w + .01, t)
            x = s * lerp(.045, -.01, t)
            left.append((x, y, fit.front(x, y) + .018))
            right.append((x + s * .016, y, fit.front(x + s * .016, y) + .019))
        edges.append(strip(left, right, trunk_weights(body), (0., 0., 1.)))
    sash = disc_ring(fit, y_w - .03, .022, .055, trunk_weights(body))
    return [('SpecialRobe', merge([top, lower])), ('SpecialSash', merge(edges + [sash]))]


def dress_white_knight(body, fit):
    """White knight dress: long sleeves, knee skirt with a red hem band, red trim and a metal chest plate."""
    from wardrobe import _rim
    y_w = level(body, .38)
    bodice = body.shell([trunk_above(body, y_w - .02), neckline(body, .0, .03, .06), sleeves(body, body.wrist_d - .004)],
                        .012, arm_loose(body, .006, .012))
    y_h = body.knee + .02
    main = skirt(fit, y_w, y_h + .03, flare=.62, off=.012, rows=10, weight=skirt_weights(body, y_w, y_h))
    hem = skirt(fit, y_h + .032, y_h, flare=.0, off=.0, rows=3, start_r=_rim(main, 96, fit),
                weight=skirt_weights(body, y_w, y_h))
    trim = []
    left, right = [], []
    for k in range(10):
        y = lerp(body.neck_y - .03, y_w, k / 9)
        left.append((-.008, y, fit.front(-.008, y) + .015))
        right.append((.008, y, fit.front(.008, y) + .015))
    trim.append(strip(left, right, trunk_weights(body), (0., 0., 1.)))
    trim.append(cuffs(body, .012, .022))
    trim.append(disc_ring(fit, y_w - .012, .014, .022, trunk_weights(body)))
    plate = patch(fit, -.07, .07, level(body, .6), level(body, .86), .022, trunk_weights(body)((0., level(body, .72), 0.)),
                  nx=10, ny=5, bulge=.008)
    return [('SpecialCloth', merge([bodice, main])), ('SpecialTrim', merge([hem] + trim)), ('SpecialMetal', plate)]


# --- accessories -----------------------------------------------------------------------------------------
def eye_y(body):
    return body.head_c[1] - .3 * body.head_r


def acc_blindfold(body, fit):
    """Black cloth band over the eyes, around the head, with a small knot at the back."""
    y = eye_y(body) - .014
    w = {BONES['head']: 1.}
    rows = []
    for j in range(4):
        yy = y + .03 - .06 * j / 3
        row = []
        for i in range(56):
            th = -PI + 2 * PI * i / 56
            off = .008 + .004 * math.cos(th) ** 2
            row.append(body.head_point(body.alpha_at(yy, th, off), th, off))
        rows.append(row)
    band = surface(rows, w, closed=True, centers=[(body.head_c[0], r[0][1], body.head_c[2]) for r in rows])
    back = body.head_point(body.alpha_at(y, PI, .012), PI, .012)
    from garments import blob
    knot = merge([blob(back, (.014, .012, .01), w)] +
                 [box(back, add(back, (s * .02, -.06, -.012)), (1., 0., 0.), .009, .002, w, .7) for s in (1, -1)])
    return [('SpecialCloth', merge([band, knot]))]


def acc_curse_marks(body, fit):
    """Dark face markings: two stripes under each eye and a short line on the forehead."""
    w = {BONES['head']: 1.}
    r = body.head_r
    parts = []

    def mark(x0, x1, yc, h, lift=.0034):
        top, bot = [], []
        for k in range(8):
            x = lerp(x0, x1, k / 7)
            for row, dy in ((top, h / 2), (bot, -h / 2)):
                z = body.front_z(x, yc + dy)
                row.append((x, yc + dy, (z if z is not None else body.head_c[2] + r * .8) + lift))
        return strip(top, bot, w, (0., 0., 1.))
    ey = eye_y(body)
    for s in (1, -1):
        for dy in (-.05, -.068):
            parts.append(mark(s * .03 * r / .1, s * .075 * r / .1, ey + dy * r / .1, .006))
    parts.append(mark(-.012, .012, ey + .13 * r / .1, .005))
    return [('SpecialSash', merge(parts))]


def acc_black_sword(body, fit):
    """Black longsword worn across the back: hilt over the right shoulder, guard and dark blade."""
    w = body.skin((0., level(body, .7), 0.))
    w = {BONES['chest']: 1.} if not w else w
    y0, y1 = level(body, -.1), body.neck_y + .01
    z0, z1 = back_z(fit, level(body, .1)) - .055, back_z(fit, level(body, .9)) - .06
    tip, guard = (.1, y0, z0), (-.115, y1, z1)
    side = (0., 0., 1.)
    blade = box(tip, guard, (1., 1., 0.), .02, .0045, w, 1.1)
    axis = norm(sub(guard, tip))
    cross_dir = norm(cross(axis, side))
    g = box(add(guard, mul(cross_dir, .045)), add(guard, mul(cross_dir, -.045)), side, .008, .009, w)
    hilt_end = add(guard, mul(axis, .11))
    hilt = tube(seg(guard, hilt_end), .011, lambda p: w, segs=8)
    pommel = box(hilt_end, add(hilt_end, mul(axis, .014)), side, .012, .012, w)
    return [('SpecialSash', merge([blade, hilt])), ('SpecialMetal', merge([g, pommel]))]


def acc_rapier(body, fit):
    """Slim rapier on the left hip: white scabbard angled back, metal guard and grip toward the front."""
    w = {BONES['hips']: 1.}
    y = level(body, .12)
    x = fit.hull(y, PI / 2) + .045
    top = (x, y, fit.center_z(y) + .05)
    low = (x + .035, body.knee - .02, fit.center_z(y) - .2)
    scab = tube(seg(top, low, 8), .011, lambda p: w, segs=8)
    axis = norm(sub(top, low))
    guard_c = add(top, mul(axis, .01))
    from garments import blob
    guard = blob(guard_c, (.02, .02, .025), w)
    grip_end = add(guard_c, mul(axis, .085))
    grip = tube(seg(guard_c, grip_end), .007, lambda p: w, segs=8)
    pommel = blob(grip_end, (.008, .008, .008), w)
    return [('SpecialCloth', scab), ('SpecialMetal', merge([guard, grip, pommel]))]


GARMENTS = {
    'Outer_sorcerer': outer_sorcerer, 'Outer_vessel': outer_vessel, 'Outer_black_coat': outer_black_coat,
    'Dress_curse_robe': dress_curse_robe, 'Dress_white_knight': dress_white_knight,
    'Acc_blindfold': acc_blindfold, 'Acc_curse_marks': acc_curse_marks, 'Acc_black_sword': acc_black_sword,
    'Acc_rapier': acc_rapier,
}


def meshes(body, fit):
    return [(name, fn(body, fit)) for name, fn in GARMENTS.items()]
