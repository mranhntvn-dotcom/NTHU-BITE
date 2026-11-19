"""Special collection hair (original styles), built on both bodies with the shared hair kit.

Hair_sorcerer        tall white spikes standing up and back, loose locks over a blindfold
Hair_curse_king      short spikes swept straight back off an open forehead
Hair_vessel          short spiky crown pointing up and forward, short spiky fringe, tight sides
Hair_black_swordsman layered medium cut, heavy side-swept fringe, locks over the ears, jagged nape
Hair_flash_knight    sleek waist-length hair, blunt fringe, long side locks, braid in front of the shoulder
"""
import math

from geom import add, lerp, merge, mul, norm, smoothstep, sub
from hair import PI, Kit, _fringe, _ring

UP = (0., 1., 0.)
BACK = (0., 0., -1.)


def _radial(k, th):
    return k.horizontal(th)


def _dir(*terms):
    out = (0., 0., 0.)
    for v, w in terms:
        out = add(out, mul(v, w))
    return norm(out)


def spike(k, a, th, length, d, width=.06, thick=.018, off=.006, lift=.012, bend=None):
    """Pointed lock rooted on the scalp at (a, th), shooting along d. bend: extra drift at the tip."""
    root = k.S(a, th, off)
    n = norm(sub(root, k.C))
    mid = add(root, add(mul(n, lift + length * .12), mul(d, length * .45)))
    tip = add(root, add(mul(n, lift * .5), mul(d, length)))
    if bend:
        tip = add(tip, bend)
    ctrl = [root, add(root, mul(n, lift)), mid, tip]
    return k.lock(ctrl, width + k.j(.006), thick, taper=.18, root=.95, flat=.55, margin=.002, tip=1., rows=6)


def eye_y(k):
    return k.C[1] - .3 * k.r


# --- styles -----------------------------------------------------------------------------------------------
def style_sorcerer(k):
    """Tall white spikes: a crown that stands straight up and back, short spiky sides, a few locks over the eyes."""
    parts = [k.cap(k.hairline(front=.58, temple=.3, sideburn=-.12, ear=-.08, behind=-.42))]
    rows = [(3.02, 6, .17, .55), (2.75, 11, .16, .5), (2.45, 15, .14, .4), (2.15, 17, .11, .25)]
    for r_i, (a, n, length, up_bias) in enumerate(rows):
        for i in range(n):
            th = -PI + 2 * PI * (i + .5 * (r_i % 2)) / n + k.j(.05)
            front = smoothstep(1.3, .2, abs(th))
            d = _dir((UP, .55 + up_bias), (_radial(k, th), .45 - .2 * front), (BACK, .25 - .35 * front))
            parts.append(spike(k, a + k.j(.04), th, length * (1 - .25 * smoothstep(2.2, PI, abs(th))) + k.j(.015), d,
                               width=.075 - .01 * r_i, thick=.02))
    for th in _ring(k, 12, .25, .95):
        a = abs(th)
        d = _dir((_radial(k, th), .9), (UP, .35 - .6 * smoothstep(2.2, PI, a)), (BACK, .2))
        parts.append(spike(k, 1.85 + k.j(.05), th, .06 + k.j(.01), d, width=.06, thick=.016))
    for th in (-.32, -.06, .22):
        ctrl = k.bang(th, eye_y(k) + .045 + k.j(.008), sweep=.08 * (1 if th > 0 else -1), root_a=2.45, vol=.02, lift=.012)
        parts.append(k.lock(ctrl, .055, .014, taper=.3, root=.9, tip=1.1))
    return merge(parts)


def style_curse_king(k):
    """Short spikes combed straight back from an open forehead, close sides, spiky nape."""
    parts = [k.cap(k.hairline(front=.5, temple=.22, sideburn=-.05, ear=.0, behind=-.4))]
    for r_i, (a, n, length) in enumerate([(2.25, 8, .14), (2.5, 10, .15), (2.75, 10, .14), (2.98, 6, .12)]):
        for i in range(n):
            th = (-1.25 + 2.5 * (i + .5 * (r_i % 2)) / n) + k.j(.04)
            d = _dir((BACK, .75), (UP, .85 - .12 * r_i), (_radial(k, th), .3 * abs(math.sin(th))))
            parts.append(spike(k, a + k.j(.03), th, length + k.j(.015), d, width=.078, thick=.02, lift=.022))
    for th in _ring(k, 16, .5, 1.25):
        a = abs(th)
        d = _dir((BACK, .8), (_radial(k, th), .45), (UP, .15 - .5 * smoothstep(2.3, PI, a)))
        parts.append(spike(k, 2.0 - .2 * smoothstep(2.2, PI, a) + k.j(.04), th, .055 + k.j(.01), d, width=.06, thick=.014,
                           lift=.006))
    for th in (-.28, .28):
        d = _dir((UP, .8), (BACK, .5))
        parts.append(spike(k, 2.15, th, .09, d, width=.06, thick=.018, lift=.02))
    return merge(parts)


def style_vessel(k):
    """Short spiky crown pointing up and forward, a short spiky fringe and tight sides."""
    parts = [k.cap(k.hairline(front=.5, temple=.22, sideburn=-.05, ear=.02, behind=-.38))]
    fwd = (0., 0., 1.)
    for r_i, (a, n, length) in enumerate([(3.0, 6, .1), (2.72, 10, .1), (2.42, 13, .085)]):
        for i in range(n):
            th = -PI + 2 * PI * (i + .5 * (r_i % 2)) / n + k.j(.06)
            back = smoothstep(1.2, PI, abs(th))
            d = _dir((UP, .8), (fwd, .45 * (1 - back)), (_radial(k, th), .35), (BACK, .3 * back))
            parts.append(spike(k, a + k.j(.04), th, length * (1 - .3 * back) + k.j(.012), d, width=.072, thick=.02))
    parts += _fringe(k, 7, .58, lambda i, th: k.Y(.16 + .06 * (i % 2) + k.j(.02)),
                     sweep=lambda th: th * .12, width=.07, vol=.024, lift=.012, taper=.25, tip=1.)
    for th in _ring(k, 14, .5, 1.0):
        d = _dir((_radial(k, th), .6), (BACK, .4), (UP, .1))
        parts.append(spike(k, 1.95 + k.j(.04), th, .035, d, width=.055, thick=.012, lift=.004))
    return merge(parts)


def style_black_swordsman(k):
    """Layered medium cut: heavy fringe swept to one side over the brows, locks over the ears, jagged nape."""
    k.covers_ears = True
    parts = [k.cap(k.hairline(front=.45, temple=.12, sideburn=-.35, ear=-.4, behind=-.62))]
    for layer, (n, vol, scale, width) in enumerate([(18, .02, 1., .068), (14, .032, .72, .064), (10, .044, .45, .06)]):
        for th in _ring(k, n, .5 + .33 * layer, .62):
            a = abs(th)
            end = k.Y(lerp(-.5, -.85, (a - .6) / .7)) if a < 1.3 else lerp(k.Y(-.85), k.b.chin - .05, smoothstep(1.3, PI, a))
            end = lerp(k.Y(.3), end, scale) + k.j(.018)
            ctrl = k.strand(th, end, vol=vol + k.j(.004), swing=k.j(.12), out=.012 * scale, curl=-.014 * scale,
                            stop_a=1.5, lift_end=.012)
            parts.append(k.lock(ctrl, width + k.j(.006), .015, taper=.3, tip=1.15, rows=9))
    parts += _fringe(k, 9, .66, lambda i, th: k.Y(-.22 + .06 * (i % 3 == 1) + k.j(.03) + .1 * smoothstep(.45, .66, abs(th))),
                     sweep=lambda th: .3 - .08 * abs(th) + k.j(.04), width=.078, vol=.022, lift=.01, taper=.3, tip=1.15)
    return merge(parts)


def style_flash_knight(k):
    """After the team's reference sheet: very long straight hair to mid-thigh, centre-parted fringe with long
    face-framing strands, a braid running around the back of the head and a small half-up tail under it."""
    k.covers_ears = True
    b = k.b
    parts = [k.cap(k.hairline(front=.5, temple=.05, sideburn=-.55, ear=-.6, behind=-.8))]
    end_back = b.crotch - .1
    for layer, (n, vol, width) in enumerate([(22, .01, .07), (16, .02, .068)]):
        for th in _ring(k, n, .5 + .5 * layer, .75):
            a = abs(th)
            if a < 1.4:
                end, back = b.armpit - .01 - .04 * smoothstep(.9, 1.4, a), .2
            else:
                end, back = end_back + .025 * math.cos(th * 5) + k.j(.01) + .03 * layer, .62
            ctrl = k.strand(th, end, vol=vol, out=.006, curl=.006, stop_a=1.5, back=back, swing=k.j(.02))
            parts.append(k.lock(ctrl, width + k.j(.004), .014, taper=.85, root=.85, margin=.005, tip=2.8, rows=10))
    # centre parting: curtain locks sweeping from the part out over the forehead to the cheeks
    for s in (1, -1):
        for d, (th, tip) in enumerate([(.08, .02), (.22, -.12), (.38, -.3), (.55, -.45)]):
            ctrl = [k.S(2.85, s * .02, .03), k.S(2.45, s * th * .7, .026),
                    k.S(k.A(k.Y(.22), s * th, .02), s * (th + .1), .02),
                    k.S(k.A(k.Y(tip), s * (th + .22), .012), s * (th + .25), .012)]
            parts.append(k.lock(ctrl, .07, .014, taper=.55, root=.95, tip=1.8))
        # long strands in front of the shoulders
        for e in (0, 1):
            x = .15 + .025 * e
            ctrl = [k.S(2.3, s * (.66 + .1 * e), .022), k.S(1.55, s * (.82 + .08 * e), .022), (s * x, k.Y(-.75), k.C[2] + .09),
                    (s * (x + .01), b.chin - .07, k.C[2] + .085), (s * (x + .02), b.armpit - .03 - .04 * e, k.C[2] + .07)]
            parts.append(k.lock(ctrl, .048, .012, taper=.75, margin=.006, tip=2.4))
    braid, tie = _crown_braid(k)
    return {'hair': merge(parts + [braid]), 'tie': tie}


def _crown_braid(k):
    """A braid running from one temple around the back of the head to the other, plus a small half-up tail."""
    y_b = k.Y(.2)
    blobs = []
    n = 22
    for i in range(n):
        t = i / (n - 1)
        th = lerp(1.25, 2 * PI - 1.25, t)
        th = th if th <= PI else th - 2 * PI
        a = k.A(y_b + .012 * (1 if i % 2 else -1), th, .03)
        c = k.S(a, th, .03)
        r = .021
        blobs.append(k.blob(c, (r * 1.1, r * .85, r), rows=6, segs=10))
    knot = k.S(k.A(y_b - .03, PI, .03), PI, .034)
    tail = []
    for m in range(6):
        ang = 2 * PI * m / 6
        o = (.012 * math.cos(ang), 0., .006 * math.sin(ang))
        start = add(knot, o)
        ctrl = [start, add(start, (o[0] * .6, -.03, -.022)), add(start, (o[0] * 1.6, -.08, -.03)),
                add(start, (o[0] * 1.2, -.12, -.026))]
        tail.append(k.lock(ctrl, .03, .014, taper=.5, root=1., flat=.8, margin=.006, tip=1.8, rows=8))
    band = k.torus(add(knot, (0., -.012, -.008)), (0., 1., -.2), .016, .006)
    return merge(blobs + tail), band


STYLES = {'sorcerer': style_sorcerer, 'curse_king': style_curse_king, 'vessel': style_vessel,
          'black_swordsman': style_black_swordsman, 'flash_knight': style_flash_knight}


def hair_meshes(body):
    out = []
    for name, fn in STYLES.items():
        res = fn(Kit(body, 'special-hair-' + name))
        hair, tie = (res['hair'], res['tie']) if isinstance(res, dict) else (res, None)
        groups = [('Hair', hair)] + ([('HairTie', tie)] if tie else [])
        out.append(('Hair_' + name, groups))
    return out
