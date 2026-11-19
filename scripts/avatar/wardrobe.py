"""Everything worn on a body: base underwear, hair and clothes.

Fitted garments are offset shells of the body surface cut by height/arm fields expressed in each
body's own landmarks, with pushes for loose fits (sleeves, wide legs, hems). Skirts and dress tiers are
ring-built from the body hull. One definition fits the boy and the girl.

Layer offsets (metres off the skin): legwear .002-.012, bottoms .007, tops .011-.016, outerwear .022+,
shoes .009. Every mesh is hidden by default except Body; the app shows one item per slot.
"""
import math

from PIL import Image, ImageDraw

from garments import (PI, Fit, TROUSER_RISE_F, leg_straight, trouser_seat, hem_tube, over_skirt, trunk_above, tube_point, above, arm_between, arm_loose, below, blob, combine, disc_ring, foot_sole, hem_flare,
                      leg_wide, level, neckline, no_arms, only_arms, patch, skirt, skirt_weights, sleeves, strip,
                      surface, trunk_weights, tube, v_open)
from geom import add, lerp, merge, mul, smoothstep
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


def hood(fit, off):
    """Hood lying folded behind the neck, open toward the front."""
    b = fit.b
    path = []
    n = 16
    for k in range(n + 1):
        phi = lerp(PI - 1.5, PI + 1.5, k / n)
        a = abs(((phi + PI) % (2 * PI)) - PI)
        y = b.neck_y - .034 + .026 * smoothstep(1.6, PI, a)
        r = fit.hull(y - .01, phi) + off + .006 + .016 * smoothstep(1.6, PI, a)
        path.append((r * math.sin(phi), y, fit.center_z(y) + r * math.cos(phi)))
    w = trunk_weights(b)
    return tube(path, lambda t: .005 + .026 * math.sin(PI * t) ** .6, w, segs=10)


def drawstrings(fit, off):
    b = fit.b
    out = []
    for s in (1, -1):
        x = s * .022
        pts = [(x, b.neck_y - .03 - .02 * k, fit.front(x, b.neck_y - .03 - .02 * k) + off + .004) for k in range(5)]
        out.append(tube(pts, .0028, trunk_weights(b), segs=6))
        out.append(blob(add(pts[-1], (0., -.004, 0.)), (.004, .006, .004), trunk_weights(b)(pts[-1])))
    return merge(out)


def cuff(body, s0, s1, off, push=None):
    return body.shell([arm_between(body, s0, s1)], off, push)


def legs_from(body, y_top, y_bottom):
    return [below(y_top), above(y_bottom), no_arms(body)]


# --- tops -----------------------------------------------------------------------------------------------
SPLIT = .42          # tops: fitted shell above this level, ring-built hem tube below


def top_parts(body, fit, neck, sleeve_len, off, hem_f, flare, arm_push, margin=.006, uv=None, gap=0., gap_from=None, env_floor=None):
    """(shell above SPLIT with sleeves, hem tube from just above SPLIT down to level hem_f, tube spec)."""
    shell = body.shell([trunk_above(body, level(body, SPLIT)), neck, sleeves(body, sleeve_len)], off, arm_push)
    spec = (level(body, SPLIT + .05), level(body, hem_f), off + .001, flare, margin, env_floor)
    tube_ = hem_tube(fit, *spec[:5], env_floor=env_floor, uv=uv, gap=gap, gap_from=gap_from)
    return shell, tube_, spec


def on_tube(fit, spec, y, phi, extra=0.):
    *head, floor = spec if len(spec) == 6 else (*spec, None)
    return tube_point(fit, *head, y, phi, extra, env_floor=floor)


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
    shell, tube_, _ = top_parts(body, fit, neck, .075, .013, .06, .02, arm_loose(body, .008))
    band = body.shell([below(body.neck_y - .002), above(body.neck_y - .016), neck, no_arms(body)], .0135)
    return [('Top', merge([shell, tube_])), ('TopAccent', band)]


def top_shirt(body, fit):
    """Oversized short-sleeve school shirt with a turn-down collar, placket buttons and a chest pocket."""
    shell, tube_, spec = top_parts(body, fit, neckline(body, .006, .045, .045), .09, .012, .1, .022, arm_loose(body, .016, .006), .008)
    pocket = patch(fit, .022, .062, level(body, .66), level(body, .86), .016, trunk_weights(body)((0., level(body, .75), 0.)), nx=5, ny=5,
                   bulge=.002)
    btn = tube_buttons(fit, spec, [level(body, f) for f in (.72, .5, .28, .12)], .016)
    return [('Top', merge([shell, tube_, collar(fit, .014)])), ('TopAccent', pocket), ('Button', btn)]


def top_hoodie(body, fit):
    """Relaxed hoodie: dropped long sleeves with ribbed cuffs, folded hood, strings, pocket and NTHU print."""
    loose = arm_loose(body, .02, .004)
    shell, tube_, spec = top_parts(body, fit, neckline(body, -.004, .01, .07), body.wrist_d - .012, .016, -.06, .02, loose, .006)
    y_hem = level(body, -.06)
    band = hem_tube(fit, lerp(y_hem, level(body, SPLIT), .14), y_hem, .0, 0., 0., rows=2)
    band = (([on_tube(fit, spec, p[1], math.atan2(p[0], p[2] - fit.center_z(max(p[1], body.crotch + .04))), .004) for p in band[0]],) + band[1:])
    cuffs = cuff(body, body.wrist_d - .04, body.wrist_d - .01, .018, arm_loose(body, .012))
    y0, y1 = level(body, .08), level(body, .36)
    rows = []
    for j in range(5):
        y = lerp(y1, y0, j / 4)
        half = lerp(.05, .075, j / 4)
        rows.append([on_tube(fit, spec, y, math.asin(max(-.95, min(.95, x / .16))), .004 + .002 * math.sin(PI * j / 4))
                     for x in (lerp(-half, half, i / 8) for i in range(9))])
    pocket = surface(rows, trunk_weights(body)((0., level(body, .2), 0.)), closed=False, outward=(0., 0., 1.))
    print_ = patch(fit, -.068, .068, level(body, .54), level(body, .76), .035,
                   trunk_weights(body)((0., level(body, .6), 0.)), nx=10, ny=4, bulge=.003)
    return [('Top', merge([shell, tube_, hood(fit, .02), pocket])), ('TopAccent', merge([band, cuffs, drawstrings(fit, .03)])),
            ('Print', print_)]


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
            outer.append((x1, y, fit.front(x1, y) + off + .006))
        out.append(strip(inner, outer, trunk_weights(b), (0., 0., 1.)))
    return merge(out)


def outer_blazer(body, fit):
    """Single-breasted blazer: open V front with notched lapels, long sleeves, accent cuff lines."""
    y_top, y_point = body.neck_y - .02, level(body, .38)
    half = .05
    shell, tube_, spec = top_parts(body, fit, neckline(body, -.008, .0, .07), body.wrist_d - .006, .024, -.2, .022,
                                   arm_loose(body, .01), .03, gap=.16, gap_from=level(body, .06), env_floor=level(body, .06))
    shell = body.shell([trunk_above(body, level(body, SPLIT)), neckline(body, -.008, .0, .07), sleeves(body, body.wrist_d - .006),
                        v_open(fit, y_top, y_point, half)], .024, arm_loose(body, .01))
    cuff_line = cuff(body, body.wrist_d - .022, body.wrist_d - .013, .024, arm_loose(body, .016))
    flaps = []
    for s in (1, -1):
        rows = [[on_tube(fit, spec, y, s * a, .003) for a in (.5, .62, .74, .86, .98)] for y in (level(body, .1), level(body, .05))]
        flaps.append(surface(rows, trunk_weights(body)((0., level(body, .08), 0.)), closed=False, outward=(s * .5, 0., 1.)))
    btn = tube_buttons(fit, spec, [level(body, .28)], .026, .006)
    return [('Outer', merge([shell, tube_, lapels(fit, .024, y_top, y_point, half)] + flaps)), ('OuterTrim', cuff_line), ('DetailDark', btn)]


def outer_varsity(body, fit):
    """Varsity jacket: body and contrast sleeves, striped rib collar, cuffs and hem, snap front."""
    loose = arm_loose(body, .014, .004)
    neck = neckline(body, -.006, .03, .05)
    y_hem = level(body, -.02)
    trunk = body.shell([trunk_above(body, level(body, SPLIT)), neck, no_arms(body), v_open(fit, body.neck_y, level(body, .82), .03)],
                       .024, loose)
    spec = (level(body, SPLIT + .05), y_hem, .025, .02, .02, level(body, .06))
    tube_ = hem_tube(fit, *spec[:5], env_floor=spec[5])
    arms = body.shell([only_arms(body), sleeves(body, body.wrist_d - .03)], .024, loose)

    def band(y0, y1, extra, rows=2):
        surf = hem_tube(fit, y0, y1, 0., 0., 0., rows=rows)
        pts = [on_tube(fit, spec, p[1], math.atan2(p[0], p[2] - fit.center_z(max(p[1], body.crotch + .04))), extra) for p in surf[0]]
        return (pts,) + surf[1:]
    h = level(body, .06) - y_hem
    rib = merge([band(y_hem + h, y_hem, .005), cuff(body, body.wrist_d - .034, body.wrist_d - .006, .02, arm_loose(body, .008)),
                 body.shell([below(body.neck_y + .006), above(body.neck_y - .018), v_open(fit, body.neck_y + .01, level(body, .82), .03)], .02)])
    stripe = merge([band(y_hem + h * .62, y_hem + h * .38, .0075),
                    cuff(body, body.wrist_d - .025, body.wrist_d - .019, .0215, arm_loose(body, .008))])
    snaps = tube_buttons(fit, spec, [level(body, f) for f in (.72, .52, .32, .12)], .028, .0055)
    return [('Outer', merge([trunk, tube_])), ('OuterAccent', merge([arms, stripe])), ('OuterRib', rib), ('DetailWhite', snaps)]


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
        seat = trouser_seat(fit, straight, off)
        legs = body.shell(legs_from(body, body.crotch + .03, hem_y), off, combine(leg_straight(fit, straight), extra))
        band = body.shell([below(rise + .002), above(rise - .016), no_arms(body)], off + .003)
        return merge([seat, legs, band]), None
    y_top = level(body, top_f)
    shell = body.shell(legs_from(body, y_top, hem_y), off, combine(leg_wide(fit, wide), extra))
    return shell, y_top


def bottom_wide(body, fit):
    """Wide-leg trousers breaking over the shoes."""
    amount = lambda y: lerp(.014, .05, smoothstep(body.crotch, body.ankle, y))
    shell, y_top = pants(body, fit, amount, body.ankle + .004, straight=.066 if body.name == 'boy' else None)
    return [('Bottom', merge([shell, waistband(body, fit, y_top + .003, .01)] if y_top else [shell]))]


def bottom_straight(body, fit):
    """Straight trousers with turned-up cuffs."""
    amount = lambda y: .008
    boy = body.name == 'boy'
    shell, y_top = pants(body, fit, amount, body.ankle + .03, straight=.052 if boy else None)
    cuffs = body.shell(legs_from(body, body.ankle + .055, body.ankle + .024), .013,
                       leg_straight(fit, .056) if boy else leg_wide(fit, lambda y: .009))
    return [('Bottom', merge([shell, waistband(body, fit, y_top + .003, .01)] if y_top else [shell])), ('BottomAccent', cuffs)]


def bottom_cargo(body, fit):
    """Baggy cargo trousers with thigh pockets and gathered hems."""
    amount = lambda y: .018 + .008 * math.sin(PI * smoothstep(body.crotch, body.ankle, y))
    boy = body.name == 'boy'
    shell, y_top = pants(body, fit, amount, body.ankle + .01, straight=.062 if boy else None)
    y0, y1 = lerp(body.knee, body.crotch, .2), lerp(body.knee, body.crotch, .68)

    def outer_side(p):
        cx, cz = fit.leg(min(p[1], body.crotch - .02))
        return abs(p[0]) - cx - .02 - .25 * abs(p[2] - cz)
    flap = lambda p, n: (0., 0., 0.)
    pockets = body.shell([below(y1), above(y0), outer_side, no_arms(body)], .008,
                         leg_straight(fit, .069) if boy else leg_wide(fit, lambda y: amount(y) + .007))
    return [('Bottom', merge([shell, waistband(body, fit, y_top + .003, .01)] if y_top else [shell])), ('BottomAccent', pockets)]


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
def foot_w(body):
    return lambda s: {BONES['foot_L' if s > 0 else 'foot_R']: 1.}


def upper(body, y_top, off, push=None):
    return body.shell([below(y_top), no_arms(body)], off, push)


def laces(fit, y_lo, y_hi, n, lift):
    b = fit.b
    out = []
    for s in (1, -1):
        w = {BONES['foot_L' if s > 0 else 'foot_R']: 1.}
        pts = [p for p in b.points if p[1] < b.ankle + .09 and p[0] * s > 0]
        cx = sum(p[0] for p in pts) / len(pts)
        for k in range(n):
            y = lerp(y_lo, y_hi, k / max(1, n - 1))
            z = max(p[2] for p in pts if abs(p[1] - y) < .006 and abs(p[0] - cx) < .02) + lift
            out.append(tube([(cx - .013, y - .002, z - .004), (cx, y + .001, z), (cx + .013, y - .002, z - .004)], .0022, lambda p, w=w: w, segs=5))
    return merge(out)


def shoes_sneakers(body, fit):
    up = upper(body, body.ankle + .022, .009)
    sole = foot_sole(fit, .02, .007, foot_w(body))
    return [('Shoes', up), ('ShoesAccent', sole), ('DetailWhite', laces(fit, body.ankle - .028, body.ankle - .004, 3, .011))]


def shoes_hightops(body, fit):
    up = upper(body, body.ankle + .065, .01)
    collar_ = body.shell([below(body.ankle + .07), above(body.ankle + .052), no_arms(body)], .014)
    sole = foot_sole(fit, .022, .008, foot_w(body))
    return [('Shoes', merge([up, collar_])), ('ShoesAccent', sole), ('DetailWhite', laces(fit, body.ankle - .026, body.ankle + .04, 5, .013))]


def shoes_boots(body, fit):
    y_top = lerp(body.ankle, body.knee, .55)

    def flare(p, n):
        t = smoothstep(body.ankle + .02, y_top, p[1])
        return (n[0] * .008 * t, 0., n[2] * .008 * t)
    up = upper(body, y_top, .013, flare)
    rim = body.shell([below(y_top + .002), above(y_top - .014), no_arms(body)], .02)
    sole = foot_sole(fit, .03, .012, foot_w(body))
    return [('Shoes', merge([up, rim])), ('ShoesAccent', sole)]


def shoes_loafers(body, fit):
    up = upper(body, body.ankle - .012, .009)
    sole = foot_sole(fit, .016, .005, foot_w(body))
    return [('Shoes', up), ('ShoesAccent', sole)]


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
    return out
