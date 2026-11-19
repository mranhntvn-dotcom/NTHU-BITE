"""Special collection hair (original styles), built on both bodies with the shared hair kit.

Hair_sorcerer        tall white spikes standing up and back, loose locks over a blindfold
Hair_curse_king      short swept-back spikes over a dark cropped base
Hair_vessel          choppy forward crop with a two-tone undercut
Hair_black_swordsman layered medium cut, heavy side-swept fringe, locks over the ears, jagged nape
Hair_flash_knight    long flared layers, parted fringe, face-framing locks and a half-up crown braid
"""
import math

from garments import tube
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
    return k.lock(ctrl, width + k.j(.004), thick, taper=.24, root=.65, flat=.55, margin=.003, tip=1.2, rows=8)


# --- styles -----------------------------------------------------------------------------------------------
def style_sorcerer(k):
    """An irregular crown of white spikes with smaller locks above the blindfold."""
    parts = [k.cap(k.hairline(front=.43, temple=.29, sideburn=-.10, ear=-.03, behind=-.38))]
    for r_i, (a, n, height) in enumerate(((2.91, 6, .148), (2.60, 10, .131), (2.19, 12, .099))):
        for i in range(n):
            th = -PI + 2 * PI * (i + .5 * (r_i % 2)) / n + k.j(.095)
            back = smoothstep(1.5, PI, abs(th))
            d = _dir((UP, 1.1 - r_i * .18), (_radial(k, th), .23 + .16 * r_i), (BACK, .17 + .24 * back))
            parts.append(spike(k, a + k.j(.09), th, height + k.j(.031) - .026 * back, d,
                               width=.045 + k.j(.01), thick=.017, bend=(.019, .006, -.008)))
    for th, length in ((-.62, .014), (-.35, -.024), (-.06, .01), (.26, -.013), (.60, -.007)):
        ctrl = k.bang(th, k.Y(.26) + length, sweep=.13, root_a=2.72, vol=.016, lift=.01)
        parts.append(k.lock(ctrl, .037, .014, taper=.37, root=.63, tip=1.25, rows=14))
    return merge(parts)


def style_curse_king(k):
    """Low swept-back locks that leave the forehead sigil clear."""
    root = k.cap(k.hairline(front=.50, temple=.22, sideburn=-.07, ear=-.10, behind=-.39))
    parts = [k.cap(k.hairline(front=.53, temple=.41, sideburn=.25, ear=.23, behind=.23, nape=k.Y(.075)), off=.012)]
    for ring, (a, count, span, length) in enumerate(((2.28, 9, 1.62, .091), (2.57, 9, 2.20, .103), (2.84, 7, PI, .093))):
        for i in range(count):
            th = lerp(-span, span, (i + .25 * (ring % 2)) / count) + k.j(.065)
            d = _dir((BACK, 1.), (UP, .58 - .12 * ring), (_radial(k, th), .23))
            parts.append(spike(k, a + k.j(.07), th, length + k.j(.018), d, width=.050,
                               thick=.023, lift=.014, bend=(.016, -.013, -.022)))
    return {'hair': merge(parts), 'root': root}


def style_vessel(k):
    """A cropped rose crown leaning forward, with a short dark fade."""
    root = k.cap(k.hairline(front=.43, temple=.30, sideburn=-.04, ear=-.05, behind=-.38))
    parts = [k.cap(k.hairline(front=.46, temple=.35, sideburn=.23, ear=.24, behind=.28, nape=k.Y(.16)), off=.011)]
    for r_i, (a, n, length) in enumerate(((2.92, 5, .084), (2.65, 9, .076), (2.35, 12, .068))):
        for i in range(n):
            th = -PI + 2 * PI * (i + .5 * (r_i % 2)) / n + k.j(.09)
            d = _dir((UP, .66), (BACK, -.46), (_radial(k, th), .24 + .10 * r_i))
            parts.append(spike(k, a + k.j(.07), th, length + k.j(.018), d,
                               width=.044, thick=.018, lift=.009, bend=(-.009, -.013, .007)))
    parts += _fringe(k, 7, .70, lambda i, th: k.Y(.22 + .07 * (i % 3) + k.j(.03)),
                     sweep=lambda th: -.17 + .1 * th, width=.039, vol=.018, lift=.010, taper=.4, tip=1.1)
    return {'hair': merge(parts), 'root': root}


def style_black_swordsman(k):
    """Layered dark hair with a swept fringe and a short tapered nape."""
    k.covers_ears = True
    parts = [k.cap(k.hairline(front=.54, temple=.16, sideburn=-.25, ear=-.33, behind=-.52), off=.009)]
    for layer, (n, vol, scale, width) in enumerate(((17, .012, 1., .051), (13, .023, .73, .049))):
        for th in _ring(k, n, .5 + .33 * layer, .62):
            a = abs(th)
            end = k.Y(lerp(-.32, -.69, (a - .6) / .7)) if a < 1.3 else lerp(k.Y(-.69), k.b.chin - .012, smoothstep(1.3, PI, a))
            end = lerp(k.Y(.3), end, scale) + k.j(.018)
            ctrl = k.strand(th, end, vol=vol + k.j(.004), swing=k.j(.12), out=.012 * scale, curl=-.014 * scale,
                            stop_a=1.5, lift_end=.012)
            parts.append(k.lock(ctrl, width + k.j(.006), .013, taper=.38, tip=1.18, rows=12))
    for th, end, sweep in ((-.77, -.35, -.18), (-.55, -.20, -.17), (-.34, -.08, -.13),
                           (-.06, -.24, .22), (.17, -.16, .28), (.39, -.29, .24), (.64, -.43, .20)):
        ctrl = k.bang(th, k.Y(end), sweep=sweep, root_a=2.79, vol=.016, lift=.013)
        parts.append(k.lock(ctrl, .046, .014, taper=.46, root=.65, tip=1.32, rows=15))
    return merge(parts)


def style_flash_knight(k):
    """After the team's reference sheet: very long straight hair to mid-thigh, centre-parted fringe with long
    face-framing strands, a braid running around the back of the head and a small half-up tail under it."""
    k.covers_ears = True
    b = k.b
    parts = [k.cap(k.hairline(front=.66, temple=.32, sideburn=-.07, ear=-.3, behind=-.67), off=.010)]
    for layer, n in enumerate((18, 13)):
        for th in _ring(k, n, .5 + .5 * layer, 1.33):
            end = b.crotch - .104 + .052 * abs(math.sin(th)) + .026 * layer + k.j(.014)
            ctrl = k.strand(th, end, root_a=3.06, vol=.002 + .009 * layer, stop_a=1.64, back=.11)
            # Pull hair in at the neck and let it fan over the back of the skirt.
            for i, (x, y, z) in enumerate(ctrl[5:], start=5):
                t = (i - 4) / 4
                spread = (lerp(.76, 1.56, smoothstep(.23, .81, t)) - .18 * smoothstep(.79, 1., t))
                ctrl[i] = (x * spread, y, z - .075 * smoothstep(.32, .83, t) + .022 * smoothstep(.84, 1., t))
            parts.append(k.lock(ctrl, .052 + k.j(.006), .010, taper=.66, root=.22, margin=.005, tip=1.4, rows=13))
    def forehead(y, theta, offset):
        return k.S(k.A(k.Y(y), theta, offset), theta, offset)

    # Overlapping, curved locks frame a slightly off-centre part.
    for s, ends in ((1, ((.08, -.16), (.31, -.17), (.53, -.22), (.77, -.51))),
                    (-1, ((.19, .04), (.41, -.04), (.62, -.20), (.85, -.44)))):
        for theta, end in ends:
            ctrl = [k.S(2.99 - theta * .26, .09 + s * theta * .26, .012),
                    forehead(.70 - theta * .22, s * (theta + .13), .024),
                    forehead(.25 - theta * .32, s * (theta + .17), .021),
                    forehead(end, s * theta, .017)]
            parts.append(k.lock(ctrl, .032 + .019 * theta, .014, taper=.43, root=.56, tip=1.2, rows=17))
        for e in (0, 1):
            x = .145 + .019 * e
            ctrl = [k.S(2.70, s * (.76 + .14 * e), .012), k.S(1.77, s * (1.04 + .10 * e), .017),
                    (s * (x + .017), k.Y(-.71), k.C[2] + .084), (s * (x + .009), b.chin - .105, k.C[2] + .089),
                    (s * (x - .007), b.armpit - .105 + .034 * e, k.C[2] + .082)]
            parts.append(k.lock(ctrl, .024 - .006 * e, .009, taper=.49, root=.33, margin=.006, tip=1.45, rows=15))
    braid, tie = _crown_braid(k)
    points, tris, uv, weights = merge(parts + [braid])
    points = [(x * (1 + .04 * smoothstep(k.Y(.47), k.Y(.87), y)),
               y - .007 * smoothstep(k.Y(.88), k.top_y + .024, y), z) for x, y, z in points]
    return {'hair': (points, tris, uv, weights), 'tie': tie}


def _crown_braid(k):
    """A braid running from one temple around the back of the head to the other, plus a small half-up tail."""
    y_b = k.Y(.16)
    cords = []
    for strand in range(3):
        path = []
        for i in range(81):
            t = i / 80
            theta = lerp(1.04, 2 * PI - 1.04, t)
            wave = 2 * PI * (6 * t + strand / 3)
            y = y_b + .025 * abs(2 * t - 1) + .011 * math.sin(wave)
            off = .025 + .008 * math.cos(wave) - .012 * (1 - smoothstep(0., .07, min(t, 1 - t)))
            path.append(k.S(k.A(y, theta, off), theta, off))
        cords.append(tube(path, lambda t: .001 + .010 * smoothstep(0., .08, min(t, 1 - t)), k.weights, segs=8))
    knot = k.S(k.A(y_b - .012, PI, .034), PI, .034)
    tail = []
    for m in range(6):
        ang = 2 * PI * m / 6
        o = (.016 * math.cos(ang), 0., .008 * math.sin(ang))
        start = add(knot, o)
        ctrl = [start, add(start, (o[0] * .66, -.03, -.029)), add(start, (o[0] * 1.4, -.079, -.035)),
                add(start, (o[0] * .74, -.127 + .015 * math.sin(ang), -.023))]
        tail.append(k.lock(ctrl, .020, .011, taper=.42, root=.64, flat=.65, margin=.006, tip=1.4, rows=10))
    band = k.torus(add(knot, (0., -.012, -.008)), (0., 1., -.2), .018, .004)
    return merge(cords + tail), band


STYLES = {'sorcerer': style_sorcerer, 'curse_king': style_curse_king, 'vessel': style_vessel,
          'black_swordsman': style_black_swordsman, 'flash_knight': style_flash_knight}


def hair_meshes(body):
    out = []
    for name, fn in STYLES.items():
        res = fn(Kit(body, 'special-hair-' + name))
        hair, tie = (res['hair'], res.get('tie')) if isinstance(res, dict) else (res, None)
        groups = [('Hair', hair)] + ([('HairTie', tie)] if tie else [])
        if isinstance(res, dict) and 'root' in res:
            groups.append(('SpecialSash', res['root']))
        out.append(('Hair_' + name, groups))
    return out
