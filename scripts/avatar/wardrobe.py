"""Everything worn on a body: base underwear, hair and clothes.

Fitted garments are offset shells of the body surface cut by height/arm fields expressed in each
body's own landmarks, with pushes for loose fits (sleeves, wide legs, hems). Skirts and dress tiers are
ring-built from the body hull. One definition fits the boy and the girl.

Layer offsets (metres off the skin): legwear .002-.012, bottoms .007, tops .011-.016, outerwear .022+,
shoes .009. Every mesh is hidden by default except Body; the app shows one item per slot.
"""
import math

from PIL import Image, ImageDraw

from garments import (PI, TROUSER_RISE_F, Fit, above, arm_between, arm_loose, below, blob, combine, disc_ring,
                      hem_tube, leg_straight, leg_wide, level, neckline, no_arms, only_arms, patch, shoe_shell,
                      skirt, skirt_weights, sleeves, strip, surface, trouser_radius, trouser_seat, trunk_above,
                      trunk_weights, tube, tube_point, turned_edges, v_open)
from geom import add, lerp, merge, mul, norm, smoothstep, sub
from hair import hair_meshes, shine_texture
import faces
import special
import special_hair
from rig import BONES
import textures


# --- textures (multipliers: white areas take the material colour) -----------------------------------------
def stripe_texture(size=64, bands=((.0, .18), (.5, .68))):
    img = Image.new('RGBA', (8, size), (255, 255, 255, 255))
    d = ImageDraw.Draw(img)
    for a, b in bands:
        d.rectangle((0, round(a * size), 8, round(b * size) - 1), fill=(40, 38, 46, 255))
    return img


def pinstripe_texture(size=64):
    img = Image.new('RGBA', (size, 8), (255, 255, 255, 255))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, round(size * .1), 8), fill=(250, 250, 255, 255))
    d.rectangle((round(size * .45), 0, round(size * .53), 8), fill=(255, 255, 255, 255))
    img2 = Image.new('RGBA', (size, 8), (196, 196, 214, 255))
    img2.paste((255, 255, 255, 255), (round(size * .46), 0, round(size * .54), 8))
    return img2


def star_texture(size=256):
    """Night-sky print: white stars on the material colour, a darker band near the hem."""
    img = Image.new('RGBA', (size, size), (255, 255, 255, 255))
    d = ImageDraw.Draw(img)
    import random
    rng = random.Random(7)
    for k in range(26):
        x, y, r = rng.uniform(0, size), rng.uniform(0, size * .9), rng.uniform(3, 8)
        pts = []
        for i in range(10):
            a = PI / 5 * i - PI / 2
            rr = r if i % 2 == 0 else r * .45
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
        d.polygon(pts, fill=(255, 255, 255, 255))
    base = Image.new('RGBA', (size, size), (150, 150, 165, 255))
    mask = Image.new('L', (size, size), 0)
    md = ImageDraw.Draw(mask)
    rng = random.Random(7)
    for k in range(26):
        x, y, r = rng.uniform(0, size), rng.uniform(0, size * .9), rng.uniform(3, 8)
        pts = []
        for i in range(10):
            a = PI / 5 * i - PI / 2
            rr = r if i % 2 == 0 else r * .45
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
        md.polygon(pts, fill=255)
    for k in range(60):
        x, y = rng.uniform(0, size), rng.uniform(0, size)
        md.ellipse((x - 1, y - 1, x + 1, y + 1), fill=255)
    base.paste((255, 255, 255, 255), mask=mask)
    return base


# --- shared pieces --------------------------------------------------------------------------------------
def underwear(body):
    """(top, shorts): separate meshes so the app can hide the top under any Top/Dress."""
    girl = body.name == 'girl'
    top = body.shell([above(level(body, .55 if girl else .12)), neckline(body, .045, .05), no_arms(body)], .003)
    shorts = body.shell([below(level(body, .22)), above(body.crotch - (.035 if girl else .055)), no_arms(body)], .0035)
    return top, shorts


def with_uv(surf, fn):
    pts, tris, _, ws = surf
    return pts, tris, [fn(p) for p in pts], ws


def collar(fit, off, back=.03, front=.058, gap=.16, y_drop=.012, stand=.012):
    """Turn-down shirt collar: a stand around the neck, then a fall that ends in two front points."""
    b = fit.b
    y0 = b.neck_y - y_drop
    cols, rows = 40, 6
    out = []
    for j in range(rows + 1):
        t = j / rows
        row = []
        for i in range(cols + 1):
            phi = gap + (2 * PI - 2 * gap) * i / cols
            a = abs(((phi + PI) % (2 * PI)) - PI)
            w = back + (front - back) * smoothstep(1.3, gap, a) ** 1.3
            fall = max(0., t - .25) / .75
            y = y0 + stand * min(t / .25, 1.) - (w + stand) * fall
            r = fit.hull(max(y, y0 - .005), phi) if fall > 0 else fit.hull(y0 - .005, phi)
            r += off + .004 * math.sin(PI * min(1., t / .3)) + .006 * fall
            row.append((r * math.sin(phi), y, fit.center_z(y0 - .005) + r * math.cos(phi)))
        out.append(row)
    return surface(out, trunk_weights(b), closed=False, centers=[(0., r[0][1], fit.center_z(b.neck_y - .02)) for r in out])


def buttons(fit, xs, ys, lift, radius=.0055, flat=.45):
    b = fit.b
    out = []
    for x, y in zip(xs, ys):
        c = (x, y, fit.front(x, y) + lift)
        out.append(blob(c, (radius, radius, radius * flat), b.skin((x * .3, y, c[2] - .05))))
    return merge(out)


def tie(fit, off, y_end_f=.25):
    """Necktie strip (double-sided) with a knot."""
    b = fit.b
    y_top = b.neck_y - .028
    y_end = level(b, y_end_f)
    n = 14
    left, right = [], []
    for k in range(n + 1):
        t = k / n
        y = lerp(y_top, y_end, t)
        w = lerp(.009, .019, smoothstep(0., .85, t))
        z = fit.front(0., y) + off
        dy = .012 * smoothstep(.9, 1., t)
        left.append((-w * (1 - smoothstep(.93, 1., t)), y + dy * 0, z))
        right.append((w * (1 - smoothstep(.93, 1., t)), y + dy * 0, z))
    left[-1] = right[-1] = (0., y_end - .014, fit.front(0., y_end) + off)
    w = trunk_weights(b)
    body_strip = strip(left, right, w, (0., 0., 1.))
    knot = blob((0., y_top + .004, fit.front(0., y_top) + off + .002), (.012, .011, .007), w(( 0., y_top, 0.)))
    return merge([body_strip, knot])


def drawstrings(fit, off):
    b = fit.b
    out = []
    for s in (1, -1):
        x = s * .022
        pts = [(x, b.neck_y - .035 - .021 * k, fit.front(x, b.neck_y - .035 - .021 * k) + off + .004) for k in range(5)]
        out.append(tube(pts, .0028, trunk_weights(b), segs=6))
        out.append(blob(add(pts[-1], (0., -.004, 0.)), (.004, .006, .004), trunk_weights(b)(pts[-1])))
    return merge(out)


def cuff(body, s0, s1, off, push=None):
    return body.shell([arm_between(body, s0, s1)], off, push)


def legs_from(body, y_top, y_bottom):
    return [below(y_top), above(y_bottom), no_arms(body)]


# --- tops -----------------------------------------------------------------------------------------------
SPLIT = .42          # tops: fitted shell above this level, ring-built hem tube below


def top_parts(body, fit, neck, sleeve_len, off, hem_f, flare, arm_push, margin=.006, uv=None, gap=0., gap_from=None, env_floor=None, turn=0.):
    """(shell above SPLIT with sleeves, hem tube from just above SPLIT down to level hem_f, tube spec)."""
    shell = body.shell([trunk_above(body, level(body, SPLIT)), neck, sleeves(body, sleeve_len)], off, arm_push)
    spec = (level(body, SPLIT + .05), level(body, hem_f), off + .001, flare, margin, env_floor)
    tube_ = hem_tube(fit, *spec[:5], env_floor=env_floor, uv=uv, gap=gap, gap_from=gap_from, turn=turn, segs=40 if turn else 72)
    return shell, tube_, spec


def on_tube(fit, spec, y, phi, extra=0.):
    *head, floor = spec if len(spec) == 6 else (*spec, None)
    return tube_point(fit, *head, y, phi, extra, env_floor=floor)


def tube_band(fit, spec, y_top, y_bot, extra=.003, gap=0., segs=40, weight=None):
    """Rounded welt following a garment tube, including the turned-back edge."""
    profile = ((y_top, 0.), (lerp(y_top, y_bot, .58), extra), (y_bot, extra * .5), (y_bot + .002, -.001))
    count = segs + bool(gap)
    rows = [[on_tube(fit, spec, y, lerp(gap, 2 * PI - gap, i / segs), lift)
             for i in range(count)] for y, lift in profile]
    return surface(rows, weight or trunk_weights(fit.b), closed=not gap,
                   outward=(math.sin(gap), 0., math.cos(gap)))


def sleeve_welt(body, end, width, off, push):
    band = cuff(body, end - width, end + .001,
                lambda p: off + .003 + .003 * math.sin(PI * smoothstep(end - width, end, body.arm_s(p))), push)

    def inset(p):
        _, _, center = body._arm_measure(p)
        return add(p, mul(norm(sub(center, p)), .006))
    return turned_edges(band, inset, lambda p: body.arm_s(p) > end - width * .58)


def tube_buttons(fit, spec, ys, lift, radius=.0055):
    b = fit.b
    out = []
    for y in ys:
        if y > spec[0]:
            c = (0., y, fit.front(0., y) + lift)
        else:
            c = on_tube(fit, spec, y, 0., lift - spec[2] + .002)
        out.append(blob(c, (radius, radius, radius * .45), b.skin((0., y, c[2] - .05))))
    return merge(out)


def top_tee(body, fit):
    neck = neckline(body, .004, .012, .07)
    end, off = .075, .013
    loose = arm_loose(body, .008)
    shell, tube_, _ = top_parts(body, fit, neck, end, off, .06, .02, loose, turn=.005)
    band = body.shell([below(body.neck_y - .002), above(body.neck_y - .016), neck, no_arms(body)], off + .003)
    return [('Top', merge([shell, tube_, sleeve_welt(body, end, .012, off, loose)])), ('TopAccent', band)]


def top_shirt(body, fit):
    """Oversized school shirt with a turnover collar, sewn placket and welt pocket."""
    end, off = .09, .012
    loose = arm_loose(body, .016, .006)
    shell, tube_, spec = top_parts(body, fit, neckline(body, .006, .045, .045), end, off, .1, .022, loose, .008, turn=.005)
    weight = trunk_weights(body)
    y0, y1 = level(body, .65), level(body, .84)
    pocket = patch(fit, .027, .067, y0, y1, .016, weight, nx=5, ny=5, bulge=.003,
                   shape=lambda u, v: (.5 + (u - .5) * (.76 + .24 * v), v))
    welt = patch(fit, .026, .068, y1 - .008, y1, .020, weight, nx=5, ny=2, bulge=.001)
    placket = special.front_seam(body, fit, spec, body.neck_y - .046, level(body, .135), .019, half=.008)
    btn = tube_buttons(fit, spec, [level(body, f) for f in (.72, .5, .28, .15)], .025)
    return [('Top', merge([shell, tube_, collar(fit, .019), placket, sleeve_welt(body, end, .011, off, loose)])),
            ('TopAccent', merge([pocket, welt])), ('Button', btn)]


def top_hoodie(body, fit):
    """Relaxed hoodie with a folded hood, flat cords, rolled ribs and a kangaroo pocket."""
    loose = arm_loose(body, .022, -.006)
    end, off = body.wrist_d - .017, .016
    shell, tube_, spec = top_parts(body, fit, neckline(body, -.004, .01, .07), end, off, -.06, .02, loose, .006, turn=.005)
    y_hem = level(body, -.06)
    band = tube_band(fit, spec, y_hem + .023, y_hem, .004)
    cuffs = sleeve_welt(body, end + .007, .028, off, loose)
    rows = []
    for j in range(6):
        t = j / 5
        y = level(body, lerp(.36, .055, t))
        half = lerp(.33, .53, smoothstep(0., .78, t))
        rows.append([on_tube(fit, spec, y, half * lerp(-1., 1., i / 10),
                             .005 + .010 * math.sin(PI * i / 10) * math.sin(PI * t)) for i in range(11)])
    weight = trunk_weights(body)
    pocket = surface(rows, weight, closed=False, outward=(0., 0., 1.))
    pocket = turned_edges(pocket, lambda p: add(p, (0., 0., -.005)))
    entries = [tube([row[k] for row in rows[1:5]], .0028, weight, segs=5) for k in (0, -1)]
    print_ = patch(fit, -.068, .068, level(body, .72), level(body, .95), .023,
                   weight, nx=10, ny=4, bulge=.002)
    return [('Top', merge([shell, tube_, special.big_hood(fit, off), pocket])),
            ('TopAccent', merge([band, cuffs, drawstrings(fit, .022), *entries])), ('Print', print_)]


def top_stripe(body, fit):
    """Fitted long-sleeve knit with bold horizontal stripes."""
    shell, tube_, _ = top_parts(body, fit, neckline(body, .0, .02, .07), body.wrist_d - .005, .012, .08, .018, arm_loose(body, .004),
                                uv=lambda p, u, v: (.5, -p[1] / .055))
    shell = with_uv(shell, lambda p: (.5, -p[1] / .055))
    return [('TopStripe', merge([shell, tube_]))]


def top_cardigan(body, fit):
    """V-neck pinstripe cardigan: bell sleeves, button front and a soft peplum hem."""
    loose = arm_loose(body, .01, .03, start=body.elbow_d * .9)
    shell, tube_, spec = top_parts(body, fit, neckline(body, .0, .12, .055), body.wrist_d + .005, .013, -.04, .03, loose,
                                   uv=lambda p, u, v: (u * 30, .5))

    def uv(p):
        if p[1] > body.hand_low - .03 and body.arm_field(p) > -.006:
            d, s, c = body._arm_measure(p)
            a = math.atan2(p[2] - c[2], abs(p[0]) - abs(c[0]))
            return (a / (2 * PI) * 8 + .5, .5)
        return (math.atan2(p[0], p[2] - fit.center_z(p[1])) / (2 * PI) * 30 % 30, .5)
    shell = with_uv(shell, uv)
    btn = tube_buttons(fit, spec, [level(body, f) for f in (.55, .38, .2, .03)], .016, .006)
    return [('TopKnit', merge([shell, tube_])), ('Button', btn)]


# --- outerwear ------------------------------------------------------------------------------------------
def lapels(fit, off, y_top, y_point, half_top):
    b = fit.b
    out = []
    for s in (1, -1):
        inner, outer = [], []
        n = 10
        for k in range(n + 1):
            t = k / n
            y = lerp(y_top - .004, y_point, t)
            hx = half_top * smoothstep(y_point, y_top, y) ** .8
            wl = .03 * math.sin(PI * min(1., t * 1.15)) ** .7 + .006
            notch = .012 * smoothstep(.12, .18, t) * (1 - smoothstep(.18, .26, t))
            x0, x1 = s * hx, s * (hx + wl - notch)
            inner.append((x0, y, fit.front(x0, y) + off + .002))
            outer.append((x1, y, fit.front(x1, y) + off + .011))
        lapel = strip(inner, outer, trunk_weights(b), (0., 0., 1.))
        out.append(turned_edges(lapel, lambda p: add(p, (0., 0., -.006))))
    return merge(out)


def outer_blazer(body, fit):
    """Single-breasted blazer: open V front with notched lapels, long sleeves, accent cuff lines."""
    y_top, y_point = body.neck_y - .025, level(body, .40)
    half = .041
    shell, tube_, spec = top_parts(body, fit, neckline(body, -.008, .0, .07), body.wrist_d - .006, .029, -.2, .022,
                                   arm_loose(body, .01), .03, gap=.16, gap_from=level(body, .06), env_floor=level(body, .06), turn=.006)
    shell = body.shell([trunk_above(body, level(body, SPLIT)), neckline(body, -.008, .0, .07), sleeves(body, body.wrist_d - .006),
                        v_open(fit, y_top, y_point, half)], .029, arm_loose(body, .01))
    end = body.wrist_d - .006
    cuff_line = sleeve_welt(body, end, .018, .029, arm_loose(body, .01))
    weight = trunk_weights(body)
    flaps = []
    for s in (1, -1):
        profile = ((.14, .003), (.095, .010), (.055, .007), (.064, .002))
        rows = [[on_tube(fit, spec, level(body, y), s * a, lift)
                 for a in (.53, .64, .75, .86, .97)] for y, lift in profile]
        flaps.append(surface(rows, weight, closed=False, outward=(s * .5, 0., 1.)))
    btn = tube_buttons(fit, spec, [level(body, .29)], .035, .006)
    return [('Outer', merge([shell, tube_, lapels(fit, .031, y_top, y_point, half), *flaps])),
            ('OuterTrim', cuff_line), ('DetailDark', btn)]


def outer_varsity(body, fit):
    """Varsity jacket: body and contrast sleeves, striped rib collar, cuffs and hem, snap front."""
    loose = arm_loose(body, .017, -.006)
    neck = neckline(body, -.006, .03, .05)
    y_hem = level(body, -.02)
    trunk = body.shell([trunk_above(body, level(body, SPLIT)), neck, no_arms(body), v_open(fit, body.neck_y, level(body, 1.00), .023)],
                       .024, loose)
    spec = (level(body, SPLIT + .05), y_hem, .025, .02, .02, level(body, .06))
    tube_ = hem_tube(fit, *spec[:5], env_floor=spec[5], turn=.005, segs=48)
    arms = body.shell([only_arms(body), sleeves(body, body.wrist_d - .03)], .024, loose)

    h = level(body, .06) - y_hem
    end = body.wrist_d - .008
    rib = merge([tube_band(fit, spec, y_hem + h, y_hem, .004),
                 sleeve_welt(body, end, .033, .025, loose),
                 special.stand_collar(fit, .026, .023, gap=.72, segs=26, turn=.005)])
    stripe = tube_band(fit, spec, y_hem + h * .62, y_hem + h * .38, .008)
    placket = special.front_seam(body, fit, spec, level(body, .98), y_hem + h, .031, half=.009)
    pockets = special.welt_pockets(body, fit, spec, y_hem + .068)
    snaps = tube_buttons(fit, spec, [level(body, f) for f in (.72, .52, .32, .12)], .036, .0055)
    return [('Outer', merge([trunk, tube_, placket])), ('OuterAccent', merge([arms, stripe])), ('OuterRib', merge([rib, pockets])), ('DetailWhite', snaps)]


# --- bottoms --------------------------------------------------------------------------------------------
def waistband(body, fit, y, off, h=.018):
    return disc_ring(fit, y - h, min(off, .009), h, trunk_weights(body))


def bottom_pleated(body, fit):
    y_w, y_h = level(body, .36), body.crotch - .085
    sk = skirt(fit, y_w, y_h, flare=.72, pleats=20, pleat_depth=.02, off=.009)
    return [('Bottom', merge([sk, waistband(body, fit, y_w + .004, .011)]))]


def bottom_ruffle(body, fit):
    """Two-tier ruffled mini skirt."""
    y_w, y_m, y_h = level(body, .36), body.crotch - .01, body.crotch - .085
    t1 = skirt(fit, y_w, y_m, flare=.72, off=.009, rows=8)
    r1 = _rim(t1, 96, fit)
    t2 = skirt(fit, y_m + .012, y_h, flare=.9, off=.009, ruffle=22, ruffle_amp=.007, start_r=r1, rows=8, wave=.004)
    return [('Bottom', merge([t1, t2, waistband(body, fit, y_w + .004, .011)]))]


def pants(body, fit, wide, hem_y, top_f=.3, off=.008, extra=None, straight=None):
    """straight: leg radius for a straight-falling cut (used on the boy); else `wide` flares the leg."""
    if straight:
        # high-rise seat (ring-built, no pinch) + straight legs from the crotch down; the returned y_top
        # is None so callers skip the old ring waistband and use the fitted band below instead
        rise = level(body, TROUSER_RISE_F)
        seat = trouser_seat(fit, straight, off, rows=7, segs=44)
        legs = body.shell(legs_from(body, body.crotch + .03, hem_y), off, combine(leg_straight(fit, straight), extra))
        band = body.shell([below(rise + .002), above(rise - .016), no_arms(body)], off + .003)
        return merge([seat, legs, band]), None
    y_top = level(body, top_f)
    shell = body.shell(legs_from(body, y_top, hem_y), off, combine(leg_wide(fit, wide), extra))
    return shell, y_top


def trouser_welt(body, top, bottom, push):
    return body.shell(legs_from(body, top, bottom),
                      lambda p: .011 + .002 * math.sin(PI * smoothstep(bottom, top, p[1])), push)


def bottom_wide(body, fit):
    """Wide-leg trousers with a high waistband and a broad stitched hem."""
    amount = lambda y: lerp(.014, .05, smoothstep(body.crotch, body.ankle, y))
    hem = body.ankle + .004
    boy = body.name == 'boy'
    shell, y_top = pants(body, fit, amount, hem, straight=.066 if boy else None)
    welt = trouser_welt(body, hem + .017, hem - .001,
                        leg_straight(fit, .066) if boy else leg_wide(fit, amount))
    band = [waistband(body, fit, y_top + .003, .01)] if y_top else []
    return [('Bottom', merge([shell, welt, *band]))]


def bottom_straight(body, fit):
    """Straight trousers with a slim self-fabric turn-up and a back pocket welt."""
    amount = lambda y: .008
    boy = body.name == 'boy'
    hem = body.ankle + .020
    shell, y_top = pants(body, fit, amount, hem, straight=.052 if boy else None)
    welt = trouser_welt(body, hem + .011, hem - .001,
                        leg_straight(fit, .052) if boy else leg_wide(fit, amount))
    band = [waistband(body, fit, y_top + .003, .01)] if y_top else []
    y = level(body, .23)
    rows = []
    for dy, offset in ((.005, .004), (.002, .007), (-.005, .004)):
        row = []
        for i in range(7):
            phi = lerp(2.53, 2.91, i / 6)
            if boy:
                r, z = trouser_radius(fit, y + dy, phi, .052, .008)
                row.append(((r + offset) * math.sin(phi), y + dy, z + (r + offset) * math.cos(phi)))
            else:
                row.append(fit.at(y + dy, phi, .008 + offset))
        rows.append(row)
    pocket = surface(rows, trunk_weights(body), closed=False, outward=(.4, 0., -1.))
    return [('Bottom', merge([shell, welt, *band])), ('BottomAccent', pocket)]


def bottom_cargo(body, fit):
    """Baggy cargo trousers with sewn-on side pockets, flaps and gathered hems."""
    amount = lambda y: .018 + .008 * math.sin(PI * smoothstep(body.crotch, body.ankle, y))
    boy = body.name == 'boy'
    hem = body.ankle + .012
    shell, y_top = pants(body, fit, amount, hem, straight=.062 if boy else None)
    push = leg_straight(fit, .062) if boy else leg_wide(fit, amount)
    welt = trouser_welt(body, hem + .021, hem - .002, push)
    y0, y1 = lerp(body.knee, body.crotch, .22), lerp(body.knee, body.crotch, .64)

    def side(p):
        cx, cz = fit.leg(p[1])
        return abs(p[0]) - cx - .016 - .40 * abs(p[2] - cz)

    pocket = body.shell([below(y1), above(y0), side, no_arms(body)],
                        lambda p: .012 + .006 * math.sin(PI * smoothstep(y0, y1, p[1])), push)
    def flap_tip(p):
        _, cz = fit.leg(p[1])
        return p[1] - (y1 - .023 + .009 * smoothstep(.023, .053, abs(p[2] - cz)))

    flap = body.shell([below(y1 + .003), flap_tip, lambda p: side(p) + .003, no_arms(body)],
                      .021, push)
    flap = turned_edges(flap, lambda p: (p[0] - math.copysign(.020, p[0]), p[1], p[2]))
    band = [waistband(body, fit, y_top + .003, .01)] if y_top else []
    return [('Bottom', merge([shell, welt, *band])), ('BottomAccent', merge([pocket, flap]))]


def bottom_shorts(body, fit):
    shell, y_top = pants(body, fit, lambda y: .012, lerp(body.knee, body.crotch, .45))
    return [('Bottom', merge([shell, waistband(body, fit, y_top + .003, .01)] if y_top else [shell]))]


# --- dress ----------------------------------------------------------------------------------------------
def dress_starry(body, fit):
    """Starry tiered party dress: sweetheart bodice, puff sleeves, three ruffled tiers and a chest bow."""
    y_w = level(body, .42)
    sweet = lambda p: (body.armpit + .02 - p[1]) - .012 * math.cos(p[0] / .045 * PI) * (p[2] > fit.center_z(p[1]))
    bodice = body.shell([sweet, above(y_w - .02), no_arms(body)], .011)
    bodice = with_uv(bodice, lambda p: (p[0] * 4, -p[1] * 4))
    tiers = []
    ys = [y_w, body.crotch + .02, body.crotch - .05, body.crotch - .12]
    start = None
    for k in range(3):
        flare = (.5, .75, .95)[k]
        sk = skirt(fit, ys[k] + (.012 if k else 0.), ys[k + 1], flare=flare, off=.01 + .006 * k, ruffle=(18, 22, 26)[k],
                   ruffle_amp=.008, rows=7, start_r=start, wave=.005, weight=skirt_weights(body, y_w, ys[-1]))
        start = _rim(sk, 96, fit)
        tiers.append(sk)
    puff = []
    for s0, s1 in ((.0, .085),):
        puff.append(body.shell([arm_between(body, s0, s1)], .012,
                               lambda p, n: _puff(body, p, s0, s1)))
    bow = _bow(fit, (0., body.armpit + .004, fit.front(0., body.armpit + .004) + .016))
    return [('Dress', merge([bodice] + tiers)), ('DressAccent', merge(puff)), ('DressBow', bow)]


def _rim(sk, segs, fit):
    """Hem radii of a ring-built skirt (start radii for the next tier)."""
    last = sk[0][-(segs + 1):]
    zc = fit.center_z(max(last[0][1], fit.b.crotch + .05))
    return [math.hypot(p[0], p[2] - zc) + .004 for p in last[:segs]]


def _puff(body, p, s0, s1):
    d, s, c = body._arm_measure(p)
    t = (s - s0) / (s1 - s0)
    e = .016 * math.sin(PI * max(0., min(1., t))) ** .7
    from geom import norm, sub, mul
    return mul(norm(sub(p, c)), e)


def _bow(fit, c):
    b = fit.b
    w = trunk_weights(b)(c)
    out = [blob(c, (.011, .01, .008), w)]
    for s in (1, -1):
        out.append(blob(add(c, (s * .026, .004, -.002)), (.022, .014, .007), w))
        out.append(blob(add(c, (s * .014, -.026, -.001)), (.007, .022, .005), w))
    return merge(out)


# --- legwear ----------------------------------------------------------------------------------------------
def legs_tights(body, fit):
    return [('Legwear', body.shell(legs_from(body, level(body, .28), body.ankle - .03), .0022))]


def legs_warmers(body, fit):
    """Slouchy leg warmers gathered in soft rolls above the shoes."""
    y0, y1 = body.ankle + .012, lerp(body.ankle, body.knee, .62)

    def ripple(p, n):
        t = (p[1] - y0) / (y1 - y0)
        bump = .006 * (.5 + .5 * math.sin(t * 2 * PI * 4.5)) * (1 - .5 * t) + .004
        return (n[0] * bump, 0., n[2] * bump)
    return [('Legwear2', body.shell(legs_from(body, y1, y0), .009, ripple))]


# --- shoes ----------------------------------------------------------------------------------------------
def laces(fit, y_lo, y_hi, n, lift):
    b = fit.b
    out = []
    for s in (1, -1):
        w = {BONES['foot_L' if s > 0 else 'foot_R']: 1.}
        pts = [p for p in b.points if p[1] < b.ankle + .09 and p[0] * s > 0]
        cx = sum(p[0] for p in pts) / len(pts)
        for k in range(n):
            y = lerp(y_lo, y_hi, k / max(1, n - 1))
            z = fit.front(cx, y - .004) + lift
            half = lerp(.019, .014, k / max(1, n - 1))
            out.append(tube([(cx - half, y - .002, z - .006), (cx, y + .001, z),
                             (cx + half, y - .002, z - .006)], .0026, lambda p, w=w: w, segs=6))
    return merge(out)


def shoes_sneakers(body, fit):
    up, sole = shoe_shell(body, body.ankle + .022, .020, .010, .016)
    return [('Shoes', up), ('ShoesAccent', sole), ('DetailWhite', laces(fit, body.ankle - .022, body.ankle + .003, 3, .014))]


def shoes_hightops(body, fit):
    up, sole = shoe_shell(body, body.ankle + .065, .022, .011, .017)
    collar_ = body.shell([below(body.ankle + .07), above(body.ankle + .052), no_arms(body)], .014)
    return [('Shoes', merge([up, collar_])), ('ShoesAccent', sole), ('DetailWhite', laces(fit, body.ankle - .021, body.ankle + .04, 5, .016))]


def shoes_boots(body, fit):
    y_top = lerp(body.ankle, body.knee, .55)

    def flare(p, n):
        t = smoothstep(body.ankle + .02, y_top, p[1])
        return (n[0] * .008 * t, 0., n[2] * .008 * t)
    up, sole = shoe_shell(body, y_top, .030, .013, .018, flare)
    rim = body.shell([below(y_top + .002), above(y_top - .011)],
                     lambda p: .017 + .003 * smoothstep(y_top - .011, y_top, p[1]), flare)
    return [('Shoes', merge([up, rim])), ('ShoesAccent', sole)]


def shoes_loafers(body, fit):
    y_top = body.ankle - .012
    up, sole = shoe_shell(body, y_top, .016, .009, .013)
    vamp = body.shell([above(y_top - .018), below(y_top - .008),
                       lambda p: p[2] - fit.leg(p[1])[1] - .018], .013)
    return [('Shoes', merge([up, vamp])), ('ShoesAccent', sole)]


# --- catalogue --------------------------------------------------------------------------------------------
GARMENTS = {
    'Top_tee': top_tee, 'Top_shirt': top_shirt, 'Top_hoodie': top_hoodie, 'Top_stripe': top_stripe, 'Top_cardigan': top_cardigan,
    'Neck_tie': lambda b, f: [('Tie', tie(f, .02))],
    'Outer_blazer': outer_blazer, 'Outer_varsity': outer_varsity,
    'Bottom_pleated': bottom_pleated, 'Bottom_ruffle': bottom_ruffle, 'Bottom_wide': bottom_wide,
    'Bottom_straight': bottom_straight, 'Bottom_cargo': bottom_cargo, 'Bottom_shorts': bottom_shorts,
    'Dress_starry': dress_starry,
    'Legs_tights': legs_tights, 'Legs_warmers': legs_warmers,
    'Shoes_sneakers': shoes_sneakers, 'Shoes_hightops': shoes_hightops, 'Shoes_boots': shoes_boots, 'Shoes_loafers': shoes_loafers,
}

COLORS = {'Top': '#FFFFFF', 'TopAccent': '#F1EEF4', 'TopStripe': '#FFFFFF', 'TopKnit': '#8C83D6', 'Print': '#6B2C91',
          'Button': '#F2EFE8', 'Tie': '#8E2B3E', 'Outer': '#2A2730', 'OuterAccent': '#F4F1EA', 'OuterRib': '#6B2C91', 'OuterTrim': '#5468B0',
          'Bottom': '#2B2A33', 'BottomAccent': '#3E3C46', 'Dress': '#27306B', 'DressAccent': '#E9ECF8', 'DressBow': '#1E2558',
          'Legwear': '#2C2830', 'Legwear2': '#F7F4EE', 'Shoes': '#F7F7F9', 'ShoesAccent': '#E2E0E6',
          'DetailWhite': '#FFFFFF', 'DetailDark': '#2B2630'}
TEXTURED = {'TopStripe': ('stripe', lambda: stripe_texture(), True), 'TopKnit': ('pinstripe', lambda: pinstripe_texture(), True),
            'Dress': ('stars', lambda: star_texture(), True), 'Tie': ('tie', lambda: textures.tie_texture(), False),
            'Print': ('print', lambda: textures.print_image(), False)}
DOUBLE = {'Top', 'TopStripe', 'TopKnit', 'Outer', 'OuterAccent', 'Bottom', 'Dress', 'DressAccent', 'Tie', 'Legwear2'}


def materials(writer):
    writer.material('Hair', '#3A2A26', writer.texture('hair', shine_texture(512), repeat_u=True))
    writer.material('HairTie', '#8A6BC8')
    ink, iris = faces.atlases()
    writer.material('Iris', '#4A2E26', writer.texture('face-iris', iris), mask=True)
    writer.material('FaceInk', '#FFFFFF', writer.texture('face-ink', ink), mask=True)
    for name, color in COLORS.items():
        tex = None
        if name in TEXTURED:
            label, make, repeat = TEXTURED[name]
            tex = writer.texture(label, make(), repeat=repeat)
        writer.material(name, color, tex, mask=name == 'Print', double_sided=name in DOUBLE)
    special.materials(writer)


def attachments(writer, body):
    pass


def meshes(body):
    fit = Fit(body)
    top, shorts = underwear(body)
    out = [('Body', [('Skin', body.surface())]), ('Under_top', [('Underwear', top)]), ('Under_shorts', [('Underwear', shorts)])]
    out += faces.face_meshes(body)
    out += hair_meshes(body)
    out += special_hair.hair_meshes(body)
    for name, fn in GARMENTS.items():
        out.append((name, fn(body, fit)))
    out += special.meshes(body, fit)
    out.append(('Shoes_swordsman_boots', special.shoes_swordsman_boots(body, fit)))
    return out
