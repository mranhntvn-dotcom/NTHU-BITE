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
    """Sleek waist-length hair: flat crown, blunt fringe, long face-framing locks and a braid over the left shoulder."""
    k.covers_ears = True
    parts = [k.cap(k.hairline(front=.45, temple=.0, sideburn=-.6, ear=-.6, behind=-.8))]
    b = k.b
    waist = lerp(b.crotch, b.armpit, .3)
    for layer, (n, vol, width) in enumerate([(22, .008, .068), (16, .016, .066)]):
        for th in _ring(k, n, .5 + .5 * layer, .7):
            a = abs(th)
            if a < 1.35:
                end, back = b.armpit + .02 - .05 * smoothstep(.8, 1.35, a), .15
            else:
                end, back = waist + .02 * math.cos(th * 4) + k.j(.008) + .02 * layer, .62
            ctrl = k.strand(th, end, vol=vol, out=.0, curl=.004, stop_a=1.5, back=back, swing=k.j(.02))
            parts.append(k.lock(ctrl, width + k.j(.004), .013, taper=.85, root=.85, margin=.005, tip=3., rows=10))
    parts += _fringe(k, 11, .64, lambda i, th: k.Y(.0 + .012 * (i % 2) - .04 * smoothstep(.45, .64, abs(th))),
                     sweep=lambda th: th * .03, width=.068, vol=.012, lift=.004, taper=.8, tip=3.2)
    for s in (1, -1):
        ctrl = [k.S(2.4, s * .62, .018), k.S(1.6, s * .8, .02), (s * .16, k.Y(-.75), k.C[2] + .09),
                (s * .165, b.chin - .08, k.C[2] + .08), (s * .17, b.armpit + .01, k.C[2] + .06)]
        parts.append(k.lock(ctrl, .05, .012, taper=.75, margin=.006, tip=2.6))
    braid, tie = _braid(k, 1)
    return {'hair': merge(parts + [braid]), 'tie': tie}


def _braid(k, s):
    """Three-strand look: alternating overlapping blobs down the front of one shoulder; small band at the end."""
    b = k.b
    top = k.S(1.75, s * 1.05, .02)
    bottom = (s * .16, b.armpit - .015, k.C[2] + .065)
    blobs = []
    n = 9
    for i in range(n):
        t = i / (n - 1)
        c = add(add(top, mul(sub(bottom, top), t)), (s * .006 * (1 if i % 2 else -1), 0., .004))
        c = k.clear(c, .02)
        r = .017 - .005 * t
        blobs.append(k.blob(c, (r, r * 1.25, r * .9), rows=6, segs=10))
    end = add(bottom, (0., -.01, 0.))
    tip = k.lock([end, add(end, (0., -.02, .002)), add(end, (s * .004, -.045, .004))], .02, .01, taper=.4, tip=1.6, margin=.0)
    band = k.torus(end, (0., 1., 0.), .013, .005)
    return merge(blobs + [tip]), band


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
