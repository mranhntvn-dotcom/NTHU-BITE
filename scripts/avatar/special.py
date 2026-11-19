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
    """Fitted riding coat with separately skinned tails and a centre back vent."""
    from wardrobe import on_tube
    waist = level(body, .27)
    join = level(body, .64)
    hem = body.ankle + .029
    off = .023
    end = body.wrist_d - .008
    loose = arm_loose(body, .008, -.008)
    trunk = trunk_weights(body)
    tee_spec = (level(body, .47), level(body, .06), .014, .02, .006, None)

    def gap(y):
        return (.115 + .24 * smoothstep(waist + .08, body.neck_y, y)
                + .64 * smoothstep(waist + .017, waist - .034, y)
                - .31 * smoothstep(waist - .052, waist - .16, y)
                + .14 * smoothstep(waist - .13, hem, y))

    def opening(p):
        return abs(p[0]) - (p[2] - fit.center_z(p[1])) * math.tan(gap(p[1]))

    def sleeve_offset(p):
        return off - .008 * smoothstep(body.elbow_d, end - .03, body.arm_s(p))

    shell = body.shell([trunk_above(body, join - .036), neckline(body, -.002, .005, .054),
                        sleeves(body, end - .008), opening], sleeve_offset, loose)
    collar = stand_collar(fit, .031, body.chin - body.neck_y + .024,
                          flare=.026, gap=.49, segs=38, turn=.008)
    cuff_trim = body.shell([arm_between(body, end - .008, end)], sleeve_offset, loose)
    spec = (join, hem, off + .006, .063, None, None)

    def panel_point(y, phi, lift=0.):
        if y > join:
            return fit.at(y, phi, off + lift)
        p = on_tube(fit, spec, y, phi, lift - .014 * smoothstep(join - .031, join, y))
        z = fit.center_z(max(y, body.crotch + .04))
        r = math.hypot(p[0], p[2] - z)
        shirt_hem = tee_spec[1]
        # The tee's rolled hem clears the full trouser envelope, including the wide fit.
        if shirt_hem - .077 < y < tee_spec[0]:
            tee_y = max(y, shirt_hem)
            tee = on_tube(fit, tee_spec, tee_y, phi)
            rz = fit.center_z(max(tee_y, body.crotch + .04))
            clearance = math.hypot(tee[0], tee[2] - rz) + .013 + lift
            blend = smoothstep(shirt_hem - .077, shirt_hem - .006, y) * smoothstep(tee_spec[0], waist, y)
            r = lerp(r, max(r, clearance), blend)
        front = max(0., math.cos(phi))
        rear = max(0., -math.cos(phi))
        ease = smoothstep(waist + .027, waist - .035, y)
        kicking = smoothstep(body.crotch - .032, body.knee + .022, y)
        r += ease * (.035 + .054 * front * (1 - kicking) + .064 * rear * kicking)
        return (r * math.sin(phi), y, z + r * math.cos(phi))

    tails, piping = [], [cuff_trim]
    heights = sorted({join, join - .019, waist, waist - .016, body.crotch + .033,
                      body.crotch - .032, body.knee + .037, body.knee, body.knee - .036,
                      hem + .011, hem, *(lerp(waist - .018, hem + .012, i / 12) for i in range(13))},
                     reverse=True)

    def radial(p, distance):
        z = fit.center_z(max(p[1], body.crotch + .04))
        return add(p, mul(norm((p[0], 0., p[2] - z)), distance))

    def tail_weight(p, side):
        x, y, z = p
        center = fit.center_z(max(y, body.crotch + .04))
        direction = norm((x, 0., z - center))[2]
        front = smoothstep(-.15, .65, direction)
        rear = smoothstep(.22, -.62, direction)
        lead = .047 * front * smoothstep(waist + .005, waist - .028, y)
        regular = body.skin((side * .05, y - lead, z))
        # The back stays at the seat and hangs behind the shin as the front rides over the thigh.
        bend = smoothstep(body.knee + .10, body.ankle + .037, y)
        shin = BONES['lower_leg_L' if side > 0 else 'lower_leg_R']
        drape = {BONES['hips']: 1 - bend, shin: bend}
        t = rear * smoothstep(waist + .01, body.crotch - .03, y)
        return {j: lerp(regular.get(j, 0.), drape.get(j, 0.), t) for j in regular.keys() | drape.keys()}

    for side in (1, -1):
        grid = []
        for y in heights:
            vent = .075 * smoothstep(body.crotch + .027, hem + .05, y)
            grid.append([panel_point(y, side * lerp(gap(y), PI - vent, i / 26)) for i in range(27)])
        weight = lambda p: tail_weight(p, side)
        panel = surface(grid, weight, closed=False, outward=(0., 0., 1.))
        tails.append(turned_edges(panel, lambda p: radial(p, -.005), lambda p: p[1] < join - .030))
        y_neck = body.neck_y - .020
        upper = [panel_point(y, side * (gap(y) + .022), .008)
                 for y in (lerp(y_neck, join - .033, i / 18) for i in range(19))]
        tail = [radial(vlerp(row[0], row[1], .16), .006) for row in grid if row[0][1] < join - .033]
        piping.append(tube(upper + tail, .0030, weight, segs=6))
        piping.append(tube([radial(vlerp(row[1], row[2], .22), .006) for row in grid
                            if row[0][1] < waist - .010], .0026, weight, segs=6))
        piping.append(tube([radial(vlerp(a, b, .45), .006) for a, b in zip(grid[-2], grid[-1])],
                           .0030, weight, segs=6))

    belt_y = waist + .017
    belt = surface([[panel_point(belt_y + dy, 2 * PI * i / 48, lift) for i in range(48)]
                    for dy, lift in ((.013, .006), (.008, .011), (-.008, .011), (-.011, .007))], trunk)
    buckle_p = panel_point(belt_y + .001, 0., .019)
    buckle = box(add(buckle_p, (0., -.011, 0.)), add(buckle_p, (0., .011, 0.)),
                 (1., 0., 0.), .021, .004, trunk(buckle_p))

    tabs = []
    for side in (1, -1):
        points = [[panel_point(y, side * (max(angle, gap(y) + .05) + d), .011)
                   for d in (-.078, .078)]
                  for y, angle in ((belt_y + .004, 1.08), (waist - .022, .92),
                                   (waist - .054, .74), (waist - .071, .62))]
        weight = lambda p: tail_weight(p, side)
        tabs.append(surface(points, weight, closed=False, outward=(0., 0., 1.)))
        outline = [row[0] for row in points] + [row[1] for row in reversed(points)]
        piping.append(tube([radial(p, .0055) for p in outline], .0025, weight, segs=6))

    pocket_bottom = body.armpit + .012
    pocket_top = pocket_bottom + .038
    pocket = patch(fit, .057, .114, pocket_bottom, pocket_top, off + .009,
                   trunk, nx=6, ny=4, bulge=.004)
    edge = [(.055, pocket_top), (.057, pocket_bottom + .007), (.064, pocket_bottom),
            (.106, pocket_bottom), (.113, pocket_bottom + .007), (.116, pocket_top)]
    piping.append(tube([(x, y, fit.front(x, y) + off + .016) for x, y in edge], .0026, trunk, segs=6))

    shoulder_seat = add(body.pos['upper_arm_L'], (.026, .045, .021))
    shoulder_normal = norm((.79, .28, .54))
    shoulder_weight = body.skin(shoulder_seat)
    shoulder = add(shoulder_seat, mul(shoulder_normal, .013))
    pauldron = swordsman_plate(shoulder, shoulder_normal, .035, shoulder_weight)
    rim = swordsman_plate(add(shoulder, mul(shoulder_normal, .011)), shoulder_normal, .029, shoulder_weight)
    gloves = body.shell([arm_between(body, end - .014, body.wrist_d + .022)], .006)
    straps, hardware = sword_harness(body, fit, belt_y, panel_point)
    return [('SpecialCoat', merge([shell, collar, *tails, pocket])),
            ('SpecialSash', merge([belt, *tabs, straps])),
            ('DetailDark', merge([gloves, pauldron])),
            ('SpecialTrim', merge(piping)),
            ('SpecialMetal', merge([buckle, rim, hardware]))]


def swordsman_plate(center, normal, radius, weight):
    across = norm(cross((0., 1., 0.), normal))
    up = cross(normal, across)
    points, tris, uv, weights = blob((0., 0., 0.), (radius, radius, .008), weight, rows=6, segs=20)
    return [add(center, add(add(mul(across, x), mul(up, y)), mul(normal, z)))
            for x, y, z in points], tris, uv, weights


def shoes_swordsman_boots(body, fit):
    """Rounded mid-calf riding boots with two raised bands and a rolled sole."""
    from garments import above, below, shoe_shell
    top = lerp(body.ankle, body.knee, .55)

    def shape(p, n):
        x, y, z = p
        cx, cz = fit.leg(y)
        radial = (x - math.copysign(cx, x), 0., z - cz)
        distance = math.hypot(radial[0], radial[2])
        # Keep the shaft outside the straight trouser leg where they overlap.
        grow = max(.002, .064 - .016 - distance) * smoothstep(body.ankle - .034, body.ankle + .018, y)
        return mul(radial, grow / max(distance, .001))

    upper, sole = shoe_shell(body, top, .034, .016, .024, shape)
    bands = []
    for y, width in ((top - .003, .031), (body.ankle + .027, .023)):
        def band_offset(p):
            return .023 + .003 * math.sin(PI * smoothstep(y - width, y, p[1]))

        def keep_gap(p, n):
            shift = shape(p, n)
            x = p[0] + n[0] * band_offset(p) + shift[0]
            return (shift[0] + math.copysign(max(0., .007 - x * math.copysign(1., p[0])), p[0]),
                    shift[1], shift[2])
        bands.append(body.shell([above(y - width), below(y)], band_offset, keep_gap))
    return [('Shoes', upper), ('ShoesAccent', sole), ('SpecialMetal', merge(bands))]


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
    """One-handed sword carried fully inside its tapered scabbard."""
    w = {BONES['chest']: 1.}
    guard = (-.146, body.neck_y + .004, back_z(fit, level(body, 1.05)) - .070)
    tip = (.171, body.crotch - .063, back_z(fit, level(body, .07)) - .077)
    axis = norm(sub(guard, tip))
    side = (0., 0., 1.)
    cross_dir = norm(cross(axis, side))
    mouth = add(guard, mul(axis, -.008))
    sheath_end = add(tip, mul(axis, .027))
    sheath = box(mouth, sheath_end, cross_dir, .023, .011, w, .73)
    chape = box(sheath_end, tip, cross_dir, .017, .009, w, .59)
    throat = box(add(mouth, mul(axis, -.035)), mouth, cross_dir, .027, .014, w)
    g = box(add(guard, mul(cross_dir, -.046)), add(guard, mul(cross_dir, .046)),
            side, .013, .010, w, .81)
    hilt_end = add(guard, mul(axis, .124))
    grip = tube(seg(guard, hilt_end, 13), lambda t: .01275 - .0014 * (round(t * 12) % 2),
                lambda p: w, segs=10)
    pommel = box(hilt_end, add(hilt_end, mul(axis, .022)), cross_dir, .015, .012, w, .71)
    hanger_start = vlerp(mouth, tip, .26)
    hanger_end = add(hanger_start, mul(axis, -.038))
    hanger = box(add(hanger_start, (0., 0., .016)), add(hanger_end, (0., 0., .016)),
                 cross_dir, .025, .020, w)
    return [('SpecialCoat', sheath), ('SpecialSash', grip), ('DetailDark', merge([throat, chape, hanger])),
            ('SpecialMetal', merge([g, pommel]))]


def sword_harness(body, fit, waist, panel_point):
    """Three-lobed chest clasp with a strap returning across the back."""
    weight = trunk_weights(body)
    y_chest, theta_chest = body.neck_y - .128, -.59
    center = panel_point(y_chest, theta_chest, .017)
    normal = (0., 0., 1.)
    rings = []
    for inside, lift in ((False, 0.), (False, .005), (True, .005), (True, 0.)):
        row = []
        for i in range(36):
            angle = 2 * PI * i / 36
            r = .014 if inside else .035 + .006 * math.cos(3 * angle)
            row.append(add(center, (r * math.sin(angle), r * math.cos(angle), lift)))
        rings.append(row)
    clasp = surface(rings + rings[:1], weight)
    fasteners = [swordsman_plate(add(center, (.026 * math.sin(a), .026 * math.cos(a), .009)),
                                normal, .009, weight(center)) for a in (0., 2 * PI / 3, 4 * PI / 3)]

    def ribbon(path):
        rows = []
        for i, (theta, y) in enumerate(path):
            ta, ya = path[max(0, i - 1)]
            tb, yb = path[min(len(path) - 1, i + 1)]
            d = norm(((tb - ta) * .135, yb - ya, 0.))
            width = .011
            rows.append([panel_point(y + side * width * d[0], theta - side * width * d[1] / .135, .012)
                         for side in (-1, 1)])
        strap = surface(rows, weight, closed=False, outward=normal)
        return turned_edges(strap, lambda p: add(p, (0., 0., -.004 if p[2] > fit.center_z(p[1]) else .004)))

    across = ribbon([(lerp(theta_chest, 1.12, t), lerp(y_chest, waist, t))
                     for t in (i / 16 for i in range(17))])
    over = ribbon([(theta_chest, y_chest), (-.65, y_chest + .045), (-.88, body.neck_y - .035),
                   (-1.25, body.neck_y - .029), (-1.55, body.neck_y - .027),
                   (-1.87, body.neck_y - .033), (-2.22, body.neck_y - .078)])
    back = ribbon([(lerp(-2.22, -5.16, t), lerp(body.neck_y - .078, waist, t))
                   for t in (i / 16 for i in range(17))])
    return merge([across, over, back]), merge([clasp, *fasteners])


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
