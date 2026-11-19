"""Special collection: five original costumes (garments + accessories) on both bodies.

Mesh names are a contract with the catalog (docs/agent-prompts/CODEX-AVATAR-BODY-SETS.md):
Outer_sorcerer, Outer_vessel, Outer_black_coat, Dress_curse_robe, Dress_white_knight,
Acc_blindfold, Acc_black_sword, Acc_rapier. Curse King's markings live in Face_curse_king. Hair lives in special_hair.py.
"""
import math

from garments import (PI, arm_between, arm_loose, blob, disc_ring, level, neckline, patch, skirt, skirt_weights, sleeves,
                      strip, surface, trunk_above, trunk_weights, tube)
from geom import add, cross, lerp, merge, mul, norm, smoothstep, sub, vlerp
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


def big_hood(fit, off):
    """A full hood lying on the upper back: a rim around the neck and a pouch hanging between the shoulder blades."""
    b = fit.b
    w = trunk_weights(b)
    rim = []
    for k in range(19):
        phi = lerp(PI - 1.65, PI + 1.65, k / 18)
        a = abs(((phi + PI) % (2 * PI)) - PI)
        y = b.neck_y - .033 + .017 * smoothstep(1.4, PI, a)
        r = fit.hull(y - .01, phi) + off + .012 + .02 * smoothstep(1.6, PI, a)
        rim.append((r * math.sin(phi), y, fit.center_z(y) + r * math.cos(phi)))
    roll = tube(rim, lambda t: .012 + .02 * math.sin(PI * t) ** .5, w, segs=10)
    rows = []
    for j in range(7):
        t = j / 6
        y = lerp(b.neck_y - .024, level(b, .65), t)
        half = .085 * math.sin(PI * (.25 + .75 * t)) ** .6 + .02
        row = []
        for i in range(9):
            x = lerp(-half, half, i / 8)
            z = back_z(fit, y) - off - lerp(.018, .027, t) - .022 * math.sin(PI * i / 8) * math.sin(PI * t)
            row.append((x, y, z))
        rows.append(row)
    pouch = surface(rows, w((0., level(b, .8), 0.)), closed=False, outward=(0., 0., -1.))
    return merge([roll, pouch])


def back_z(fit, y):
    return fit.center_z(y) - fit.hull(y, PI)


def coat(body, fit, hem_f, off=.024, open_front=False, flare=.05):
    """Long-sleeved coat shell + ring-built skirt of the coat down to level(hem_f)."""
    from wardrobe import top_parts
    neck = neckline(body, -.006, .0, .06)
    kw = dict(gap=.49) if open_front else {}
    kw['env_floor'] = level(body, .06)
    shell, tube_, spec = top_parts(body, fit, neck, body.wrist_d - .004, off, hem_f, flare, arm_loose(body, .012), .03, **kw)
    if open_front:
        # The shell's front opening follows the tube through their overlapping join.
        shell = body.shell([trunk_above(body, level(body, .42)), neck, sleeves(body, body.wrist_d - .004),
                            lambda p: abs(p[0]) - lerp(.054, .038, smoothstep(level(body, .51), body.neck_y, p[1]))
                            if p[2] >= fit.center_z(p[1]) else 1.], off, arm_loose(body, .012))
    return shell, tube_, spec


def cuffs(body, off, width=.018):
    end = body.wrist_d - .004
    return body.shell([arm_between(body, -.02, body.wrist_d), lambda p: body.arm_s(p) - end + width,
                       lambda p: end - body.arm_s(p)], off + .004, arm_loose(body, .012))


# --- garments ---------------------------------------------------------------------------------------------
def front_seam(body, fit, spec, y_top, y_bot, lift, half=.0035):
    """Thin vertical line down the centre front (hidden zip), following the shell then the hem tube."""
    from wardrobe import on_tube
    left, right = [], []
    for k in range(16):
        y = lerp(y_top, y_bot, k / 15)
        for row, x in ((left, -half), (right, half)):
            if y > spec[0]:
                row.append((x, y, fit.front(x, y) + lift))
            else:
                q = on_tube(fit, spec, y, 0., lift - spec[2] + .002)
                row.append((x, q[1], q[2]))
    return strip(left, right, trunk_weights(body), (0., 0., 1.))


def outer_sorcerer(body, fit):
    """Dark fitted high-collar uniform jacket to mid-thigh with a hidden zip line."""
    shell, tube_, spec = coat(body, fit, -.39, off=.02, flare=.007)
    collar = stand_collar(fit, .021, .058, .004)
    seam = front_seam(body, fit, spec, body.neck_y - .034, level(body, -.39), .028, half=.0022)
    collar_top = stand_collar(fit, .023, .009, .006)
    collar_top = ([(x, y + .047, z) for x, y, z in collar_top[0]], *collar_top[1:])
    return [('SpecialCoat', merge([shell, tube_, collar])),
            ('SpecialSash', merge([seam, collar_top, cuffs(body, .02, .011)]))]


def outer_vessel(body, fit):
    """Short high-collar school jacket with a red hood folded on the back."""
    from wardrobe import tube_buttons
    shell, tube_, spec = coat(body, fit, -.06, off=.022, flare=.009)
    collar = stand_collar(fit, .024, .052, .006)
    bib = patch(fit, -.068, .068, level(body, .91), body.neck_y - .014, .039, trunk_weights(body), nx=10, ny=6,
                shape=lambda u, v: (.5 + (u - .5) * (1 - .35 * v), v * (.47 + .53 * math.sin(PI * u))))
    seam = front_seam(body, fit, spec, level(body, .91), level(body, -.055), .028, half=.0025)
    btn = tube_buttons(fit, spec, [level(body, f) for f in (.79, .55, .31)], .032, .007)
    return [('SpecialCoat', merge([shell, tube_])),
            ('SpecialTrim', merge([big_hood(fit, .027), collar, bib])),
            ('SpecialSash', seam), ('SpecialMetal', btn)]


def outer_black_coat(body, fit):
    """Long open black coat with a raised collar, grey trim on the front edges and cuffs."""
    from wardrobe import on_tube
    hem_f = knee_f(body, -.078)
    shell, tube_, spec = coat(body, fit, hem_f, off=.025, open_front=True, flare=.02)
    collar = stand_collar(fit, .029, .048, .012, gap=.56)
    edges = []
    for s in (1, -1):
        left, right = [], []
        for k in range(29):
            y = lerp(body.neck_y - .028, level(body, hem_f) + .002, k / 28)
            t = smoothstep(spec[0], spec[0] + .033, y)
            hx = s * lerp(.059, .043, smoothstep(level(body, .51), body.neck_y, y))
            for row, phi, x in ((left, .52, hx), (right, .60, hx + s * .008)):
                hem = on_tube(fit, spec, y, s * phi, .006)
                shell_edge = (x, y, fit.front(x, y) + .037) if t else hem
                row.append(vlerp(hem, shell_edge, t))
        edges.append(strip(left, right, trunk_weights(body), (0., 0., 1.)))
    chest_y = level(body, .88)
    buckles = [patch(fit, x - .014, x + .014, chest_y - .008, chest_y + .008, .036, trunk_weights(body),
                     nx=4, ny=3) for x in (-.071, .071)]
    return [('SpecialCoat', merge([shell, tube_, collar])),
            ('SpecialMetal', merge(edges + [cuffs(body, .025, .016), *buckles]))]


def dress_curse_robe(body, fit):
    """Ankle-length white robe: wide sleeves, crossed collar edges and a black sash."""
    y_w = level(body, .3)
    loose = arm_loose(body, .017, .043, start=body.elbow_d * .75)
    top = body.shell([trunk_above(body, y_w - .012), neckline(body, .009, .065, .058),
                      sleeves(body, body.wrist_d - .007)], .017, loose)
    y_h = body.ankle + .045
    lower = skirt(fit, y_w, y_h, flare=.24, off=.020, rows=14, pleats=10, pleat_depth=.010,
                  weight=skirt_weights(body, y_w, y_h))
    edges = []
    for s in (1, -1):
        left, right = [], []
        for k in range(12):
            t = k / 11
            y = lerp(body.neck_y - .015, y_w + .012, t)
            x = s * lerp(.051, -.007 if s == -1 else -.033, t)
            lift = .033 if s == -1 else .037
            left.append((x, y, fit.front(x, y) + lift))
            right.append((x + s * .014, y, fit.front(x + s * .014, y) + lift))
        edges.append(strip(left, right, trunk_weights(body), (0., 0., 1.)))
    sash = disc_ring(fit, y_w - .023, .035, .060, trunk_weights(body))
    scarf = stand_collar(fit, .023, .034, .006, gap=.94)
    knot_y = y_w + .006
    knot_z = fit.front(0., knot_y) + .039
    knot = blob((-.023, knot_y, knot_z), (.027, .016, .010),
                trunk_weights(body)((-.023, knot_y, knot_z)))
    return [('SpecialRobe', merge([top, lower])), ('SpecialSash', merge(edges + [sash, scarf, knot]))]


def _open_front(surf, fit, half, keep_band=None):
    """Drop triangles whose centre lies within +-half radians of the front (an open skirt);
    keep_band=(lo, hi) keeps only triangles with lo <= |phi| <= hi (edge trims)."""
    pts, tris, uv, ws = surf
    out = []
    for i in range(0, len(tris), 3):
        c = [sum(pts[tris[i + k]][d] for k in range(3)) / 3 for d in range(3)]
        phi = abs(math.atan2(c[0], c[2] - fit.center_z(max(c[1], fit.b.crotch + .05))))
        if keep_band:
            if keep_band[0] <= phi <= keep_band[1]:
                out += tris[i:i + 3]
        elif phi > half:
            out += tris[i:i + 3]
    return pts, out, uv, ws


def open_skirt(fit, y_w, y_h, flare, off, rows=14, segs=64, extra=0.):
    """Open skirt with front edges that sweep apart below the belt."""
    from garments import SKIRT_HIP
    b = fit.b
    weight = skirt_weights(b, y_w, y_h)
    grid = []
    for j in range(rows + 1):
        t = j / rows
        y = lerp(y_w, y_h, t)
        half = lerp(.37, .99, smoothstep(0., .57, t))
        row = []
        for i in range(segs + 1):
            phi = half + (2 * PI - 2 * half) * i / segs
            hy = max(y, y_w - SKIRT_HIP, b.crotch + .05)
            r = fit.hull(hy, phi) + off + .003 + max(0., y_w - SKIRT_HIP - y) * flare + extra
            if y < b.crotch + .02:
                r = max(r, fit.hull(y, phi) + off + .006 + extra)
            zc = fit.center_z(hy)
            lift = .052 * smoothstep(.9, PI, min(phi, 2 * PI - phi)) * t ** 3
            row.append((r * math.sin(phi), y + lift, zc + r * math.cos(phi)))
        grid.append(row)
    return surface(grid, weight, closed=False, outward=None), grid


def _leg_front(body, side, y):
    """(x, z) of the front of one leg at height y."""
    near = [p for p in body.points if abs(p[1] - y) < .012 and p[0] * side > .01]
    x = sum(p[0] for p in near) / len(near)
    z = max(p[2] for p in near if abs(p[0] - x) < .02)
    return x, z


def _leg_cross(body, side, y, lift, size=.016):
    w = body.skin((side * .08, y, 0.))
    x, z = _leg_front(body, side, y)
    z = max(z, body.front_z(x, y) or z) + lift
    return merge([box((x, y - size, z), (x, y + size, z), (1., 0., 0.), size * .28, .002, w),
                  box((x - size * .7, y + size * .35, z + .0005), (x + size * .7, y + size * .35, z + .0005), (0., 1., 0.), size * .26, .002, w)])


def dress_white_knight(body, fit):
    """Knight dress after the team's reference sheet: sleeveless white top with a high red-edged collar,
    silver chest plate and belt, detached white sleeves with red bands, a short red pleated skirt with a
    white hem, and a long white over-skirt open at the front with red edges."""
    from wardrobe import _rim
    from garments import no_arms
    tw = trunk_weights(body)
    y_w = level(body, .47)
    top = body.shell([trunk_above(body, y_w - .015), neckline(body, -.004, .0, .06), no_arms(body),
                      lambda p: .115 - abs(p[0]) - .6 * max(0., p[1] - body.armpit - .025)], .012)
    collar = stand_collar(fit, .014, .04, .003)
    collar_edge = stand_collar(fit, .016, .01, .004)
    collar_edge = ([(p[0], p[1] + .03, p[2]) for p in collar_edge[0]],) + collar_edge[1:]
    s0, s1 = body.elbow_d * .23, body.wrist_d - .004
    loose = arm_loose(body, .005, .005, start=s0)

    def arm_layer(start, end, offset):
        return body.shell([arm_between(body, -.02, body.wrist_d), lambda p: body.arm_s(p) - start,
                           lambda p: end - body.arm_s(p)], offset, loose)

    sleeve = arm_layer(s0, s1, .012)
    sleeve_top = arm_layer(s0, s0 + .013, .016)
    sleeve_cuff = arm_layer(s1 - .007, s1, .016)
    plate = patch(fit, -.071, .071, level(body, 1.08), body.neck_y - .048, .034, tw,
                  nx=12, ny=6, bulge=.012, shape=lambda u, v: (.5 + (u - .5) * (.76 + .24 * math.sin(PI * v)),
                                                               v + .09 * math.cos(4 * PI * u) * v))
    medal_y = body.neck_y - .039
    from garments import blob
    medal = blob((0., medal_y, fit.front(0., medal_y) + .029), (.021, .014, .008), tw((0., medal_y, 0.)))
    belt_y = y_w - .004
    belt = disc_ring(fit, belt_y, .047, .02, tw)
    buckle_x = .038
    buckle_z = fit.front(buckle_x, belt_y) + .054
    buckle = box((buckle_x, belt_y - .006, buckle_z), (buckle_x, belt_y + .024, buckle_z),
                 (1., 0., 0.), .013, .006, tw((buckle_x, belt_y, buckle_z)))
    seams = [patch(fit, x - .003, x + .003, y_w + .02, level(body, 1.1), .019, tw, nx=1) for x in (-.037, .037)]
    y_mini = body.crotch - .045
    mw = skirt_weights(body, y_w, y_mini)
    mini = skirt(fit, y_w, y_mini, flare=.42, pleats=16, pleat_depth=.012, off=.008, rows=8, weight=mw)
    mini_hem = skirt(fit, y_mini + .011, y_mini + .006, flare=.42, rows=2,
                     start_r=[r - .001 for r in _rim(mini, 96, fit)], weight=mw)
    y_long = body.knee - .12
    over_open, _ = open_skirt(fit, y_w, y_long, .28, .032)
    _, grid = open_skirt(fit, y_w, y_long, .28, .032, extra=.0025)
    sw = skirt_weights(body, y_w, y_long)
    edges = []
    for col in (0, -1):
        step = 1 if col == 0 else -1
        line = [vlerp(row[col], row[col + step], .72) for row in grid]
        edges.append(surface([[p, vlerp(p, row[col + 2 * step], .27)] for p, row in zip(line, grid)], sw, closed=False))
        for row in (grid[5], grid[-2]):
            p = add(vlerp(row[col], row[col + step], .9), (0., 0., .003))
            tangent = norm(sub(row[col + step], row[col]))
            up = (0., 1., 0.)
            edges.extend([box(add(p, mul(up, -.009)), add(p, mul(up, .012)), tangent, .0022, .0018, sw(p)),
                          box(add(p, mul(tangent, -.009)), add(p, mul(tangent, .009)), up, .0022, .0018, sw(p))])
    hem = surface([[vlerp(a, b, t) for a, b in zip(grid[-2], grid[-1])] for t in (.84, .92, 1.)], sw, closed=False)
    tab = patch(fit, -.031, .031, y_w - .057, y_w + .007, .052, sw, nx=8, ny=5,
                shape=lambda u, v: (.5 + (u - .5) * (1 - .36 * v), v * (.69 + .31 * math.sin(PI * u))))
    return [('SpecialCloth', merge([top, collar, sleeve, over_open, mini_hem, tab])),
            ('SpecialTrim', merge([collar_edge, sleeve_top, sleeve_cuff, mini, hem, *edges, *seams])),
            ('SpecialMetal', merge([plate, medal, belt, buckle]))]


def legs_knight_socks(body, fit):
    """White thigh-high socks with angled red bands and a cross on each thigh."""
    from wardrobe import legs_from
    y_top = body.crotch - .06
    sock = body.shell(legs_from(body, y_top, body.ankle - .03), .0024)
    cx, _ = fit.leg(y_top - .02)
    bands = []
    for drop in (.01, .024):
        def distance(p):
            return p[1] - (y_top - drop + .16 * (abs(p[0]) - cx))
        bands.append(body.shell(legs_from(body, y_top, y_top - .05) +
                                [lambda p: .0035 - distance(p), lambda p: .0035 + distance(p)], .0055))
    crosses = [_leg_cross(body, s, y_top - .053, .008) for s in (1, -1)]
    return [('SpecialCloth', sock), ('SpecialTrim', merge(bands + crosses))]


def shoes_knight_boots(body, fit):
    """White ankle boots with a red cross on the front of each shaft."""
    from wardrobe import shoes_boots
    parts = shoes_boots(body, fit)
    y = lerp(body.ankle, body.knee, .32)
    crosses = merge([_leg_cross(body, s, y, .023, .02) for s in (1, -1)])
    return [('SpecialCloth', merge([g for _, g in parts]))] + [('SpecialTrim', crosses)]


# --- accessories -----------------------------------------------------------------------------------------
def eye_y(body):
    return body.head_c[1] - .3 * body.head_r


def acc_blindfold(body, fit):
    """A contoured cloth band that covers the eyes and ties at the nape."""
    y = eye_y(body) + .004
    w = {BONES['head']: 1.}
    rows = []
    for j in range(6):
        t = j / 5
        row = []
        for i in range(56):
            th = -PI + 2 * PI * i / 56
            front = max(0., math.cos(th))
            yy = y + .010 * abs(math.sin(th)) + lerp(1., -1., t) * lerp(.026, .038, front)
            yy += t ** 3 * .009 * front ** 14
            off = .012 + .010 * math.sin(th) ** 4 + .003 * math.sin(PI * t)
            row.append(body.head_point(body.alpha_at(yy, th, off), th, off))
        rows.append(row)
    band = surface(rows, w, closed=True, centers=[(body.head_c[0], r[0][1], body.head_c[2]) for r in rows])
    back = body.head_point(body.alpha_at(y, PI, .020), PI, .020)
    knot = merge([blob(back, (.016, .012, .012), w),
                  box(back, add(back, (-.028, -.051, -.011)), (1., 0., 0.), .009, .003, w, .6),
                  box(back, add(back, (.019, -.038, -.016)), (1., 0., 0.), .009, .003, w, .7)])
    return [('SpecialCloth', band), ('SpecialSash', knot)]


def acc_black_sword(body, fit):
    """Dark blade with a contrasting bevel and hilt carried across the back."""
    w = {BONES['chest']: 1.}
    y0, y1 = (body.knee + body.crotch) / 2, body.neck_y - .015
    z0, z1 = back_z(fit, level(body, .1)) - .079, back_z(fit, level(body, .9)) - .069
    tip, guard = (.159, y0, z0), (-.153, y1, z1)
    side = (0., 0., 1.)
    axis = norm(sub(guard, tip))
    cross_dir = norm(cross(axis, side))
    blade_base = add(guard, mul(axis, -.017))
    blade = box(blade_base, tip, cross_dir, .026, .004, w, .065)
    bevel = box(add(blade_base, (0., 0., -.005)), add(tip, (0., 0., -.005)),
                cross_dir, .011, .002, w, .04)
    g = box(add(guard, mul(cross_dir, .053)), add(guard, mul(cross_dir, -.049)), side, .009, .010, w, .8)
    hilt_end = add(guard, mul(axis, .128))
    hilt = tube(seg(guard, hilt_end), .012, lambda p: w, segs=9)
    pommel = box(hilt_end, add(hilt_end, mul(axis, .024)), cross_dir, .016, .012, w, .76)
    return [('SpecialCoat', blade), ('SpecialSash', hilt), ('SpecialMetal', merge([bevel, g, pommel]))]


def acc_rapier(body, fit):
    """Slim rapier on the left hip with a red scabbard and silver guard."""
    w = {BONES['hips']: 1.}
    y = level(body, .35)
    x = fit.hull(y, PI / 2) + .067
    top = (x, y, fit.center_z(y) + .103)
    low = (x + .083, body.knee - .03, fit.center_z(y) + .047)
    scab = tube(seg(top, low, 8), lambda t: .011 - .004 * t, lambda p: w, segs=8)
    axis = norm(sub(top, low))
    guard_c = add(top, mul(axis, .01))
    from garments import blob
    guard = blob(guard_c, (.02, .02, .025), w)
    grip_end = add(guard_c, mul(axis, .085))
    grip = tube(seg(guard_c, grip_end), .007, lambda p: w, segs=8)
    pommel = blob(grip_end, (.008, .008, .008), w)
    return [('SpecialTrim', scab), ('SpecialMetal', merge([guard, grip, pommel]))]


GARMENTS = {
    'Outer_sorcerer': outer_sorcerer, 'Outer_vessel': outer_vessel, 'Outer_black_coat': outer_black_coat,
    'Dress_curse_robe': dress_curse_robe, 'Dress_white_knight': dress_white_knight,
    'Legs_knight_socks': legs_knight_socks, 'Shoes_knight_boots': shoes_knight_boots,
    'Acc_blindfold': acc_blindfold, 'Acc_black_sword': acc_black_sword,
    'Acc_rapier': acc_rapier,
}


def meshes(body, fit):
    return [(name, fn(body, fit)) for name, fn in GARMENTS.items()]
