"""Special collection hair (original styles), built on both bodies with the shared hair kit.

Hair_sorcerer        tall white spikes standing up and back, loose locks over a blindfold
Hair_curse_king      short swept-back spikes with a matching fade
Hair_vessel          choppy forward crop with a centre-parted fringe
Hair_black_swordsman layered medium cut, heavy side-swept fringe, locks over the ears, jagged nape
Hair_flash_knight    long flared layers, parted fringe, face-framing locks and a half-up crown braid
"""
import math

from garments import tube
from geom import add, lerp, merge, mul, norm, smoothstep, sub
from hair import PI, Kit, _ring, layered_back, legacy_uv, sculpted_fringe


def spike(k, alpha, theta, size, flow, width, tone):
    """Lift the root away from the skull before sweeping the tip in the style's direction."""
    root = k.S(alpha, theta, .006)
    lift = mul(norm(sub(root, k.C)), size)
    sweep = mul(norm(flow), size)
    ctrl = [k.S(alpha - .23, theta, .004), root,
            add(root, add(mul(lift, .25), mul(sweep, .14))),
            add(root, add(mul(lift, .39), mul(sweep, .55))),
            add(root, add(mul(lift, .39), mul(sweep, .93)))]
    return k.clump(ctrl, width, width * .91, taper=.20, root=.28, twist=.16, tone=tone,
                   outward=k.horizontal(theta), tip_power=.91)


def cropped_base(k, front, temple, tone):
    """Close-cropped hair from the crown to the nape, including the arch above each ear."""
    k.covers_ears = True
    line = k.scalp_line(front, temple, k.b.chin + .027)

    def shade(th, f):
        fade = smoothstep(.64, 1., f) * smoothstep(.65, 1.25, abs(th))
        grain = math.cos(24 * th + 3 * f) * smoothstep(.48, .85, f)
        return lerp(tone[1], tone[0], fade) + .024 * grain

    return k.cap(line, off=.007, bulge=.026, shade=shade, cols=80)


def style_sorcerer(k):
    """A tall cluster of white flame-shaped spikes with shorter locks over the blindfold."""
    pale = (.71, 1.)
    parts = [cropped_base(k, -.07, -.12, (.79, .96))]
    for alpha, th, size, width in (
            (2.87, .09, .268, .061), (2.75, -1.33, .223, .052), (2.70, 1.29, .207, .053),
            (2.63, -2.53, .201, .052), (2.64, 2.53, .194, .052), (2.45, -.60, .203, .053),
            (2.46, .64, .179, .049), (2.45, -1.99, .155, .045), (2.36, 1.99, .142, .045),
            (2.45, 3.08, .161, .045)):
        x, _, z = k.horizontal(th)
        parts.append(spike(k, alpha, th, size, (.17 * x + .10, 1., -.34 + .08 * z), width, pale))
    for th, height, sweep in ((-.76, -.10, -.10), (-.34, -.13, .09), (.13, -.17, .12), (.51, -.096, .10),
                              (.80, -.13, .12)):
        ctrl = k.bang(th - sweep, k.Y(height), sweep, root_a=2.46, vol=.019, lift=.028)
        parts.append(k.clump(ctrl, .040, .014, root=.53, tone=pale))
    for th in (-2.92, -2.24, -1.55, 1.39, 2.04, 2.68):
        end = k.Y(-.17 - .07 * smoothstep(1.65, PI, abs(th)))
        ctrl = k.strand(th, end, root_a=2.40, vol=.017, swing=.11, lift_end=.025, stop_a=1.08)
        parts.append(k.clump(ctrl, .044, .014, root=.53, tone=pale))
    return merge(parts)


def style_curse_king(k):
    """Gelled pink spikes sweep backward over a short fade, leaving the sigil clear."""
    parts = [cropped_base(k, .52, .31, (.65, .94))]
    for alpha, th, size, width in (
            (2.43, -.21, .123, .052), (2.62, .38, .120, .047), (2.82, -1.19, .106, .045),
            (2.72, 1.30, .095, .046), (2.28, -.89, .088, .044), (2.27, .85, .080, .044),
            (2.36, -1.75, .080, .042), (2.33, 1.68, .074, .041), (2.51, -2.46, .078, .042),
            (2.47, 2.41, .074, .042), (2.61, 3.02, .077, .042)):
        x, _, z = k.horizontal(th)
        flow = (.20 * x + .08, .82 + .10 * z, -1.)
        parts.append(spike(k, alpha, th, size, flow, width, (.53, 1.)))
    return merge(parts)


def style_vessel(k):
    """A shorter forward-pitched crown with two centre-parted bangs and a faded nape."""
    parts = [cropped_base(k, .44, .25, (.65, .94))]
    for alpha, th, size, width in (
            (2.84, -.45, .082, .044), (2.73, .78, .080, .044), (2.72, -1.70, .077, .043),
            (2.57, .23, .071, .043), (2.44, -1.10, .077, .041), (2.40, 1.34, .072, .043),
            (2.38, -2.20, .070, .041), (2.56, 2.05, .074, .045), (2.40, 2.80, .067, .041),
            (2.41, -2.93, .069, .041)):
        x, _, z = k.horizontal(th)
        flow = (.20 * x - .05, 1. - .08 * z, .59)
        parts.append(spike(k, alpha, th, size, flow, width, (.49, 1.)))
    parts += sculpted_fringe(k, [(-.33, .16, -.21), (.29, .115, .20)], .033, .013)
    return merge(parts)


def style_black_swordsman(k):
    """Tousled crown, staggered fringe and pointed cheek and nape locks."""
    k.covers_ears = True
    line = k.scalp_line(.49, .31, k.b.chin + .038)
    parts = [k.cap(line, off=.008, bulge=.014, shade=lambda th, f: lerp(.82, .55, f))]
    for theta, height, sweep, width in (
            (-1.09, -.86, -.16, .030), (-.78, -.53, -.26, .033),
            (-.53, -.15, -.37, .036), (-.25, -.29, -.26, .034),
            (.075, -.53, .34, .034), (.31, -.09, .34, .031),
            (.63, -.43, .33, .034), (.87, -.67, .31, .029),
            (1.16, -.89, .26, .032)):
        ctrl = k.bang(theta - sweep, k.Y(height), sweep, root_a=2.84,
                      vol=.021, lift=.013, mid=.53)
        parts.append(k.clump(ctrl, width, .015, taper=.31, root=.68,
                             twist=.24 * math.copysign(1, sweep), tip_power=.77))
    for i, theta in enumerate((-2.96, -2.62, -2.23, -1.89, -1.57, -1.29,
                               1.35, 1.71, 2.02, 2.38, 2.77, 3.10)):
        end = k.b.chin + (.016, .051, .032, .071)[i % 4]
        if abs(theta) < 1.6:
            end += .048
        ctrl = k.strand(theta, end, root_a=2.95 - .12 * (i % 3), vol=.017 + .004 * (i % 2),
                        swing=.19 - .10 * (i % 3), lift_end=.014, stop_a=1.19,
                        out=.005, curl=.006 - .017 * (i % 3 == 1))
        parts.append(k.clump(ctrl, .041 + .004 * (i % 3), .015, taper=.37, root=.62,
                             twist=.23, tip_power=.74))
    for alpha, theta, size, flow, width in (
            (2.94, -.89, .065, (-1., .37, -.12), .028),
            (2.78, 1.31, .067, (1., -.30, -.27), .030),
            (2.48, -1.82, .052, (-1., -.54, -.28), .026),
            (2.36, 2.04, .065, (1., -.64, -.39), .028)):
        parts.append(spike(k, alpha, theta, size, flow, width, (.23, .99)))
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
        groups = [('Hair', legacy_uv(hair) if name == 'flash_knight' else hair)]
        if tie:
            groups.append(('HairTie', tie))
        out.append(('Hair_' + name, groups))
    return out
