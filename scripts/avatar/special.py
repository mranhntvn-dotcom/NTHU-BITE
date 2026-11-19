"""Special collection: five original costumes (garments + accessories) on both bodies.

Mesh names are a contract with the catalog (docs/agent-prompts/CODEX-AVATAR-BODY-SETS.md):
Outer_sorcerer, Outer_vessel, Outer_black_coat, Dress_curse_robe, Dress_white_knight,
Acc_blindfold, Acc_black_sword, Acc_rapier. Curse King's markings live in Face_curse_king. Hair lives in special_hair.py.
"""
import math

from garments import (PI, arm_between, arm_loose, blob, disc_ring, hem_tube, level, neckline, patch, skirt, skirt_weights, sleeves,
                      strip, surface, trunk_above, trunk_weights, tube, turned_edges)
from geom import add, cross, lerp, merge, mul, norm, smoothstep, sub, vlerp
from rig import BONES

MATERIALS = {'SpecialCoat': '#1F2433', 'SpecialTrim': '#B8323A', 'SpecialRobe': '#F2EFE8', 'SpecialSash': '#1B1A20',
             'SpecialMetal': '#C9CDD6', 'SpecialCloth': '#F6F4F0'}
COAT_SEGMENTS = 40


def materials(writer):
    for name, color in MATERIALS.items():
        writer.material(name, color, double_sided=True)


# --- helpers ----------------------------------------------------------------------------------------------
def stand_collar(fit, off, height, flare=.004, gap=0., segs=48, turn=0.):
    """Upright collar ring with an optional rounded edge and inner facing."""
    b = fit.b
    y0 = b.neck_y - .016
    w = b.skin((0., b.neck_y - .03, b.pos['neck'][2]))
    profile = [(j / 3, 0.) for j in range(4)]
    if turn:
        profile[-1] = (1. - turn / height, 0.)
        profile += [(1., -turn * .45), (1. - turn * .45 / height, -turn),
                    (.33, -turn)]
    rows = []
    for t, extra in profile:
        row = []
        for i in range(segs + bool(gap)):
            phi = (gap + (2 * PI - 2 * gap) * i / segs) if gap else 2 * PI * i / segs
            r = fit.hull(y0, phi) + off + flare * t + extra
            y = y0 + height * t + (turn * (1 - math.cos(phi)) * t if turn else 0.)
            row.append((r * math.sin(phi), y, fit.center_z(y0) + r * math.cos(phi)))
        rows.append(row)
    if turn:
        return surface(rows, w, closed=not gap, outward=(math.sin(gap), 0., math.cos(gap)))
    return surface(rows, w, closed=not gap, centers=[(0., row[0][1], fit.center_z(y0)) for row in rows])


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
    """A folded hood with a cupped opening and a rounded pouch against the shoulders."""
    b = fit.b
    rows = []
    # The opening is high at the sides. The fold stands proud at the crown and tapers into the back.
    profile = ((-.19, .78, -.005), (-.06, .91, .008), (.05, 1., .018),
               (.17, .99, .032), (.43, .88, .038), (.74, .59, .022),
               (.94, .29, .009), (1., .16, .003), (.96, .13, -.003))
    for t, spread, depth in profile:
        row = []
        for i in range(17):
            u = lerp(-1., 1., i / 16)
            phi = PI + 1.22 * u * spread
            y = b.neck_y - .051 - .103 * t + .023 * abs(u) ** 1.6
            lift = off + .003 + depth * (1 - .78 * u ** 2)
            row.append(fit.at(y, phi, lift))
        rows.append(row)
    weight = trunk_weights(b)
    hood = surface(rows, weight, closed=False, outward=(0., 0., -1.))

    def facing(p):
        x, y, z = p
        zc = fit.center_z(y)
        return fit.at(y, math.atan2(x, z - zc), off + .002)
    lip = tube([add(point, (0., .001, -.0015)) for point in rows[2]], .003, weight, segs=5)
    return merge([turned_edges(hood, facing), lip])


def back_z(fit, y):
    return fit.center_z(y) - fit.hull(y, PI)


def coat_weights(body):
    """Blend the left and right leg weights across the centre of a continuous fabric panel."""
    trunk = trunk_weights(body)

    def weight(p):
        x, y, z = p
        if y >= body.crotch + .035:
            return trunk(p)
        left = body.skin((.07, y, z))
        right = body.skin((-.07, y, z))
        t = smoothstep(-.048, .048, x)
        return {bone: (1 - t) * right.get(bone, 0.) + t * left.get(bone, 0.)
                for bone in left.keys() | right.keys()}
    return weight


def coat_spec(body, hem, off, flare):
    return (level(body, .54), hem, off + .004, flare, .011, level(body, .06))


def coat(body, fit, hem, off, flare, gap=0.):
    """A shaped shoulder shell and a turned hem with a continuous fit through the waist."""
    spec = coat_spec(body, hem, off, flare)
    y0 = spec[0]
    waist = level(body, .42)
    loose = arm_loose(body, .016, -.006)
    shell = body.shell([trunk_above(body, y0 - .019), neckline(body, -.001, .0, .06),
                        sleeves(body, body.wrist_d - .007)], off, loose)
    weight = coat_weights(body)
    lower = hem_tube(fit, *spec[:5], env_floor=spec[5], rows=8, segs=COAT_SEGMENTS,
                     gap=gap, gap_from=waist, turn=.006, weight=weight)
    return shell, lower, spec, loose


def cuffs(body, off, loose, width=.023):
    from wardrobe import sleeve_welt
    return sleeve_welt(body, body.wrist_d - .006, width, off, loose)


def front_seam(body, fit, spec, y_top, y_bot, lift, half=.0035):
    """Front placket following the jacket shell into the radial lower panel."""
    from wardrobe import on_tube
    left, right = [], []
    for k in range(19):
        y = lerp(y_top, y_bot, k / 18)
        for row, x in ((left, -half), (right, half)):
            if y > spec[0]:
                z = fit.front(x, y) + lift
            else:
                z = on_tube(fit, spec, y, 0., max(.003, lift - spec[2]))[2]
                if y > spec[0] - .020:
                    z = max(z, fit.front(x, y) + lift)
            row.append((x, y, z))
    return strip(left, right, coat_weights(body), (0., 0., 1.))


def welt_pockets(body, fit, spec, y, angle=.64):
    """Two slanted pocket openings with padded lips."""
    from wardrobe import on_tube
    pockets = []
    for sign in (1, -1):
        rows = []
        for drop, lift in ((.003, .003), (0., .008), (-.005, .006), (-.007, .003)):
            rows.append([on_tube(fit, spec, y + drop + .023 * (i / 6 - .5),
                                sign * (angle + .33 * (i / 6 - .5)), lift) for i in range(7)])
        pockets.append(surface(rows, coat_weights(body), closed=False, outward=(sign * .5, 0., 1.)))
    return merge(pockets)


def side_seams(body, fit, spec, y0, y1):
    from wardrobe import on_tube
    seams = []
    for sign in (-1, 1):
        angle = sign * 1.35
        rows = [[on_tube(fit, spec, lerp(y0, y1, j / 10), angle + a, .0035)
                 for a in (-.012, .018)] for j in range(11)]
        seams.append(surface(rows, coat_weights(body), closed=False, outward=(sign, 0., .23)))
    return merge(seams)


def outer_sorcerer(body, fit):
    """Mid-thigh navy uniform with folded cuffs, inset zip and welt pockets."""
    from wardrobe import tube_band
    hem = lerp(body.crotch, body.knee, .38)
    off = .022
    shell, lower, spec, loose = coat(body, fit, hem, off, .014)
    collar = stand_collar(fit, .021, body.chin - body.neck_y + .012, gap=.08, segs=32, turn=.006)
    band = tube_band(fit, spec, hem + .014, hem + .005, weight=coat_weights(body))
    seam = front_seam(body, fit, spec, body.neck_y - .008, hem + .01, .030, half=.002)
    pockets = welt_pockets(body, fit, spec, level(body, .02))
    return [('SpecialCoat', merge([shell, lower, collar, band, cuffs(body, off, loose)])),
            ('SpecialSash', merge([seam, pockets, side_seams(body, fit, spec, spec[0] - .02, hem + .015)]))]


def uniform_hood(fit, off):
    """Folded hood with a curved opening, a turned lip and a hollow lining at the nape."""
    body = fit.b
    weight = trunk_weights(body)
    # At the collar the opening reaches around the shoulders. The pouch below is shorter and rounder.
    folds = ((0., 1., .025), (.020, .98, .038), (.046, .90, .045),
             (.075, .73, .035), (.101, .51, .022), (.113, .32, .011), (.117, .19, .005))
    rows = []
    for drop, spread, bulge in folds:
        row = []
        for i in range(25):
            u = lerp(-1., 1., i / 24)
            phi = PI + 1.52 * u * spread
            shoulder = .022 * abs(u) ** 1.6 * (1 - drop / .12)
            y = body.neck_y - .035 + shoulder - drop * (1 - .13 * u * u)
            row.append(fit.at(y, phi, off + .004 + bulge * (1 - .68 * u * u)))
        rows.append(row)
    outer = surface(rows, weight, closed=False, outward=(0., 0., -1.))
    lip = tube(rows[0], lambda t: .004 + .0045 * math.sin(PI * t), weight, segs=8)
    inner = []
    for depth, drop in ((.003, .001), (.017, .008), (.029, .021)):
        row = []
        for i, p in enumerate(rows[0]):
            phi = PI + 1.52 * lerp(-1., 1., i / 24)
            inset = depth * (1 - .62 * abs(lerp(-1., 1., i / 24)))
            row.append(add(p, (-inset * math.sin(phi), -drop, -inset * math.cos(phi))))
        inner.append(row)
    lining = surface(inner, weight, closed=False, outward=(0., 1., 0.))

    def hem_facing(p):
        x, y, z = p
        return fit.at(y, math.atan2(x, z - fit.center_z(y)), off + .002)

    shell = turned_edges(outer, hem_facing, lambda p: p[1] < body.neck_y - .047)
    return merge([shell, lip]), lining


def outer_vessel(body, fit):
    """Waist-length uniform with a red hood, folded cuffs and gold buttons."""
    from wardrobe import tube_band, tube_buttons
    hem = level(body, .10)
    off = .023
    shell, lower, spec, loose = coat(body, fit, hem, off, .006)
    collar = stand_collar(fit, .022, body.chin - body.neck_y + .007, gap=.12, segs=32, turn=.005)
    placket = front_seam(body, fit, spec, body.neck_y - .008, hem + .012, .031, half=.010)
    band = tube_band(fit, spec, hem + .018, hem + .005)
    pockets = welt_pockets(body, fit, spec, hem + .035)
    btn = tube_buttons(fit, spec, [level(body, f) for f in (1.17, .87, .56, .27)], .037, .0074)
    seams = side_seams(body, fit, spec, spec[0] - .023, hem + .015)
    hood, lining = uniform_hood(fit, off)
    return [('SpecialCoat', merge([shell, lower, collar, band, cuffs(body, off, loose)])),
            ('SpecialTrim', hood), ('DetailDark', lining),
            ('SpecialSash', merge([placket, pockets, seams])), ('SpecialMetal', btn)]


def outer_black_coat(body, fit):
    """Knee-length black coat with a swept opening, silver piping and a belt."""
    from wardrobe import on_tube, tube_band
    hem = body.knee + .014
    off, gap = .022, .54
    shell, lower, spec, loose = coat(body, fit, hem, off, .037, gap=gap)
    collar = stand_collar(fit, .020, body.chin - body.neck_y + .011, gap=.33, segs=32, turn=.006)
    w = coat_weights(body)
    waist = level(body, .42)
    width = COAT_SEGMENTS + 1
    panels = lower[0]
    grid = [panels[k:k + width] for k in range(0, len(panels), width)]
    outside = grid[:-3]

    def silver(p):
        zc = fit.center_z(max(p[1], body.crotch + .04))
        return add(p, mul(norm((p[0], 0., p[2] - zc)), .0035))

    front = []
    for sign in (1, -1):
        rows = []
        for k in range(13):
            y = lerp(body.neck_y - .024, spec[0] + .005, k / 12)
            x = sign * lerp(.021, .026, smoothstep(body.neck_y, spec[0], y))
            z = fit.front(x, y) + off + .006
            rows.append([(x, y, z), (x + sign * .004, y, z)])
        for row in outside:
            y = row[0][1]
            edge = max(.002, gap * smoothstep(waist, waist - .03, y))
            step = (2 * PI - 2 * edge) / COAT_SEGMENTS
            offset = max(.012, .19 - edge) / step
            cols = row if sign > 0 else row[::-1]
            piping = []
            for fraction in (offset, offset + .032 / step):
                start = int(fraction)
                piping.append(silver(vlerp(cols[start], cols[start + 1], fraction - start)))
            rows.append(piping)
        front.append(surface(rows, w, closed=False, outward=(0., 0., 1.)))
    # Use the coat's own rings where the hem crosses the leg joints in Sit.
    hem_trim = surface([[silver(vlerp(a, b, t)) for a, b in zip(outside[-2], outside[-1])]
                        for t in (.81, .97)], w, closed=False, outward=(0., 0., 1.))
    belt_y = waist + .001
    belt = tube_band(fit, spec, belt_y + .024, belt_y, extra=.009, weight=w)
    buckle_p = on_tube(fit, spec, belt_y + .013, .085, .012)
    buckle = box(add(buckle_p, (0., -.009, 0.)), add(buckle_p, (0., .009, 0.)),
                 (1., 0., 0.), .014, .003, w(buckle_p))
    cuffs_ = cuffs(body, off, loose)
    return [('SpecialCoat', merge([shell, lower, collar, cuffs_])),
            ('SpecialSash', merge([belt, welt_pockets(body, fit, spec, belt_y - .029, .89)])),
            ('SpecialMetal', merge([*front, hem_trim, buckle]))]


def dress_curse_robe(body, fit):
    """Crossed ivory wrap robe with turned sleeves and a narrow tied obi."""
    from wardrobe import on_tube, sleeve_welt, tube_band
    y_w, y_h = level(body, .27), body.ankle + .028
    off = .019
    end = body.wrist_d - .014
    eased = arm_loose(body, .0084, .0096, start=body.elbow_d * .74, end=end)
    v = neckline(body, .012, .073, .069)

    def kimono_fold(p, n):
        push = eased(p, n)
        if body.arm_field(p) <= 0.:
            return push
        _, along, center = body._arm_measure(p)
        underside = smoothstep(.008, .016, center[1] - p[1])
        hanging = underside * smoothstep(body.elbow_d, end - .012, along)
        return add(push, (0., -.017 * hanging, 0.))

    top = body.shell([trunk_above(body, y_w - .012), v, sleeves(body, end)], off, kimono_fold)
    cuffs_ = sleeve_welt(body, end, .014, off, kimono_fold)
    # The lower wrap opens only in the last few centimetres, leaving the upper overlap closed.
    w = coat_weights(body)
    spec = (y_w + .009, y_h, .024, .082, None, None)
    lower = hem_tube(fit, *spec[:5], rows=14, segs=44, gap=.10, gap_from=y_h + .075, turn=.006, weight=w)
    y0, y1 = y_w + .032, y_w - .007
    edges, facings = [], []
    for sign in (-1, 1):
        rows, piping = [], []
        for k in range(16):
            t = k / 15
            y = lerp(body.neck_y - .024, y0 - .004, t)
            x = sign * lerp(.050, -.016 if sign > 0 else -.004, t)
            # The wearer's left lapel crosses over the right one.
            lift = .024 + (.005 if sign > 0 else 0.)
            row = [(xx, y, fit.front(xx, y) + lift) for xx in (x, x + sign * .009, x + sign * .025)]
            rows.append(row)
            piping.append([(xx, y, fit.front(xx, y) + lift + .0035) for xx in (x, x + sign * .006)])
        lapel = surface(rows, w, closed=False, outward=(0., 0., 1.))
        facings.append(turned_edges(lapel, lambda p: add(p, (0., 0., -.006))))
        edges.append(surface(piping, w, closed=False, outward=(0., 0., 1.)))
    sash = tube_band(fit, spec, y0, y1, .014, weight=w)
    knot_y = lerp(y0, y1, .40)
    angle = -.53
    knot_p = on_tube(fit, spec, knot_y, angle, .030)
    knot_w = w(knot_p)
    knots = [blob(knot_p, (.015, .012, .012), knot_w, rows=5, segs=9)]
    for dx, dy in ((-.016, .002), (.015, -.001)):
        knots.append(blob(add(knot_p, (dx, dy, -.005)), (.015, .009, .010), knot_w, rows=5, segs=9))
    ties = []
    for end_angle, drop in ((angle - .19, .042), (angle + .13, .035)):
        tip = on_tube(fit, spec, knot_y - drop, end_angle, .011)
        tuck = add(knot_p, (0., -.004, -.002))
        ties.append(box(tuck, tip, (1., 0., 0.), .009, .003, knot_w, .82))
    hem_trim = tube_band(fit, spec, y_h + .023, y_h + .006, .004, gap=.10, segs=44, weight=w)
    return [('SpecialRobe', merge([top, lower, cuffs_])),
            ('SpecialTrim', merge([*facings, hem_trim])),
            ('SpecialSash', merge([*edges, sash])), ('DetailDark', merge([*knots, *ties]))]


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
    """Thirty-millimetre cloth band with turned edges and a small tie at the nape."""
    y = eye_y(body) + .003
    w = {BONES['head']: 1.}
    rows = []
    for dy, lift in ((.015, .001), (.012, .004), (-.012, .004), (-.015, .001), (-.013, 0.)):
        row = []
        for i in range(64):
            th = -PI + 2 * PI * i / 64
            angle = abs(th)
            eye = 1 - smoothstep(.50, 1.02, angle)
            coverage = 1 + (.74 if dy < 0. else .49) * eye
            yy = y + .006 * math.sin(th) ** 2 + dy * coverage
            off = .005 + .008 * math.sin(th) ** 6 + lift
            row.append(body.head_point(body.alpha_at(yy, th, off), th, off))
        rows.append(row)
    band = surface(rows, w, closed=True, outward=(0., 0., -1.))
    back = body.head_point(body.alpha_at(y - .003, PI, .017), PI, .017)
    knot = merge([blob(back, (.012, .008, .009), w, rows=5, segs=9),
                  box(back, add(back, (-.015, -.022, -.008)), (1., 0., 0.), .006, .0025, w, .7),
                  box(back, add(back, (.014, -.018, -.009)), (1., 0., 0.), .0055, .0025, w, .7)])
    return [('DetailDark', merge([band, knot]))]


def acc_black_sword(body, fit):
    """Dark blade with a contrasting bevel and hilt carried across the back."""
    w = {BONES['chest']: 1.}
    y0, y1 = (body.knee + body.crotch) / 2, body.neck_y - .015
    z0, z1 = back_z(fit, level(body, .1)) - .079, back_z(fit, level(body, .9)) - .069
    tip, guard = (.143, y0, z0), (-.153, y1, z1)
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
    strap, buckle = sword_harness(body, fit)
    return [('SpecialCoat', blade), ('SpecialSash', hilt), ('DetailDark', strap),
            ('SpecialMetal', merge([bevel, g, pommel, buckle]))]


def sword_harness(body, fit):
    """A continuous harness from the right shoulder over the chest and back to the left hip."""
    from wardrobe import on_tube
    spec = coat_spec(body, body.knee + .014, .022, .037)
    weight = trunk_weights(body)

    def panel(back):
        rows = []
        for i in range(17):
            t = i / 16
            center = lerp(-PI / 2, PI / 2, t)
            spread = .115 * math.sin(PI * t)
            y = lerp(body.neck_y - .041, level(body, .37), t)
            row = []
            for u in (-1., 0., 1.):
                phi = center + u * spread
                phi = PI - phi if back else phi
                yy = y + u * .011
                raise_ = .003 if not u else 0.
                p = (fit.at(yy, phi, .032 + raise_) if yy >= spec[0]
                     else on_tube(fit, spec, yy, phi, .008 + raise_))
                row.append(p)
            rows.append(row)
        return rows

    front, back = panel(False), panel(True)
    # Join both sloping panels at the side seams of the coat.
    strap = surface(front + back[-2:0:-1] + front[:1], weight, closed=False, outward=(0., 0., 1.))
    strap = turned_edges(strap, lambda p: add(p, mul(norm((p[0], 0., p[2] - fit.center_z(p[1]))), -.004)))
    center = add(front[6][1], (0., 0., .004))
    along = norm(sub(front[7][1], front[5][1]))
    crosswise = norm(sub(front[6][2], front[6][0]))
    corners = [add(center, add(mul(along, dy), mul(crosswise, dx)))
               for dy, dx in ((-.009, -.014), (-.009, .014), (.009, .014), (.009, -.014))]
    buckle = merge([box(a, b, (0., 0., 1.), .0019, .0021, weight(center))
                    for a, b in zip(corners, corners[1:] + corners[:1])])
    return strap, buckle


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
