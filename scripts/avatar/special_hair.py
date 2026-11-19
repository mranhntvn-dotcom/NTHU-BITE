"""Original hair meshes for the Special collection."""

from math import cos, sin

from garments import level
from geom import add, lerp, merge, smoothstep
from hair import PI, Kit, _fringe, _ring
from special import eye_y


def _spikes(k, rows, lift, sweep, width):
    """Overlapping locks that rise off the scalp and lean along the front/back axis."""
    parts = []
    for alpha, angles, scale in rows:
        for theta in angles:
            base = k.S(alpha + k.j(.045), theta, .006)
            rise = scale * lift + k.j(.007)
            drift = sweep * scale
            lean = sin(theta) * .025
            ctrl = [base,
                    add(base, (lean * .25, rise * .36, drift * .26)),
                    add(base, (lean * .65, rise * .72, drift * .63)),
                    add(base, (lean, rise, drift))]
            parts.append(k.lock(ctrl, width * (.65 + .35 * scale), .021 * scale,
                                taper=.17, root=.68, margin=.008, rows=11, tip=1.35))
    return parts


def _sorcerer(k):
    # Keep the entire short hairline above the wraparound band.
    band_clearance = eye_y(k.b) + .026
    hairline = k.hairline(front=.56, temple=.34, sideburn=.15, ear=.14, behind=-.06, nape=k.Y(-.18))
    parts = [k.cap(lambda th: max(hairline(th), band_clearance), off=.021)]
    parts += _spikes(k, [
        (2.19, (-1.21, -.78, -.34, .11, .52, 1.02), .98),
        (2.51, (-1.83, -1.31, -.63, .17, .93, 1.56, 2.02), 1.05),
        (2.49, (2.46, 2.98, -2.76, -2.23), .83),
        (2.00, (1.77, 2.25, 2.76, -2.93, -2.43, -1.93), .67),
    ], lift=.127, sweep=-.088, width=.059)
    for theta, end, sweep in [(-.48, .23, -.07), (-.12, .10, .10), (.32, .28, .14)]:
        parts.append(k.lock(k.bang(theta, k.Y(end), sweep, root_a=2.48, vol=.034, lift=.013),
                            .052, .017, taper=.36, margin=.01))
    return merge(parts)


def _curse_king(k):
    parts = [k.cap(k.hairline(front=.67, temple=.48, sideburn=.25, ear=.16, behind=-.12,
                             nape=k.Y(-.55)), off=.019)]
    parts += _spikes(k, [
        (2.30, (-1.04, -.67, -.27, .15, .56, .96), .88),
        (2.59, (-1.72, -1.22, -.52, .29, 1.21, 1.77), 1.02),
        (2.42, (2.19, 2.72, -3.01, -2.48, -2.01), .84),
        (2.13, (2.03, 2.55, 3.08, -2.65, -2.12), .60),
    ], lift=.076, sweep=-.062, width=.054)
    return merge(parts)


def _vessel(k):
    parts = [k.cap(k.hairline(front=.49, temple=.28, sideburn=.13, ear=.10, behind=-.19,
                             nape=k.Y(-.62)), off=.019)]
    parts += _spikes(k, [
        (2.31, (1.67, 2.12, 2.59, 3.12, -2.62, -2.12, -1.68), .78),
        (2.59, (1.42, 2.08, 2.96, -2.52, -1.87, -1.23), 1.07),
        (2.36, (-1.31, -.84, -.35, .17, .64, 1.11), .85),
    ], lift=.079, sweep=.079, width=.055)
    parts += _fringe(k, 7, .63, lambda i, _th: k.Y(.25 + .12 * (i % 2)),
                     sweep=lambda th: .14 * th + .06, width=.057, vol=.027, lift=.014,
                     taper=.27, tip=1.3, root_a=2.56)
    return merge(parts)


def _fit_ears(k):
    """Center the clearance envelope on the ears below the widest part of the skull."""
    ear = [(abs(x), y, z) for x, y, z in k.b.points
           if abs(x) > k.b.ear_x and k.b.chin < y < k.C[1] + .02]
    k.ear_c = tuple((min(axis) + max(axis)) / 2 for axis in zip(*ear))
    k.covers_ears = True


def _black_swordsman(k):
    _fit_ears(k)
    parts = [k.cap(k.hairline(front=.46, temple=.20, sideburn=.12, ear=.08, behind=-.39,
                             nape=k.b.chin + .055), off=.015)]
    for n, phase, vol, reach, width in [(16, .5, .021, 1., .069), (13, .8, .037, .68, .064)]:
        for th in _ring(k, n, phase, .63):
            end = lerp(k.Y(-.59), k.b.chin - .075, smoothstep(1.35, 2.9, abs(th)))
            end = lerp(k.Y(.25), end, reach) + k.j(.015)
            ctrl = k.strand(th, end, vol=vol, out=.018 * reach, curl=-.02 * reach,
                            swing=.11 + k.j(.15), lift_end=.016)
            parts.append(k.lock(ctrl, width, .017, taper=.44, margin=.034, rows=12, tip=1.4))
    parts += _fringe(k, 8, .61, lambda i, th: k.Y(-.09 + .04 * (i % 3) + .12 * max(0., -th)),
                     sweep=.33, width=.079, vol=.025, lift=.011, taper=.54, root_a=2.73)
    return merge(parts)


def _side_braid(k):
    """Three alternating strands follow a figure eight down the side lock."""
    x, z = k.C[0] + .184, k.C[2] + .125
    start, end = k.Y(-.56), k.b.armpit - .027
    join = (x, start, z)
    tie = (x + .019, end, z - .018)
    parts = [k.lock([k.S(2.5, .75, .027), k.S(1.84, .89, .038), join,
                     add(join, (.007, -.034, -.005))], .038, .017, taper=.72, margin=.013)]
    for strand in range(3):
        ctrl = []
        for step in range(31):
            t = step / 30
            angle = 6 * PI * t + 2 * PI * strand / 3
            spread = lerp(1., .54, smoothstep(.75, 1., t))
            ctrl.append((lerp(x, tie[0], t) + .015 * spread * cos(angle),
                         lerp(start + .013, end - .007, t),
                         lerp(z, tie[2], t) + .012 * spread * sin(2 * angle)))
        parts.append(k.lock(ctrl, .012, .011, taper=.97, flat=1., root=1.,
                            margin=.012, rows=31, dense=1.))
    parts.append(k.lock([add(tie, (0., .009, 0.)), add(tie, (.006, -.017, .004)),
                         add(tie, (.015, -.047, .005))], .015, .012, taper=.6, flat=.8, rows=9))
    return parts, k.torus(tie, (0., 1., 0.), .015, .005, segs=16, around=6)


def _flash_knight(k):
    _fit_ears(k)
    waist = level(k.b, .57)
    parts = [k.cap(k.hairline(front=.44, temple=.15, sideburn=.11, ear=.07, behind=-.38,
                             nape=k.b.chin + .04), off=.016, rows=10, cols=48)]
    for n, phase, vol, width in [(16, .5, .024, .078), (11, .75, .04, .073)]:
        for th in _ring(k, n, phase, 1.08):
            # Draw the side panels behind the shoulders into one straight curtain.
            end = waist + .043 * smoothstep(PI, 1.08, abs(th)) + k.j(.012)
            ctrl = k.strand(th, end, vol=vol, out=.021, stop_a=1.56, back=.64,
                            swing=k.j(.04))
            # Wide panels need extra space before they turn in behind the ears.
            spread = .28 * smoothstep(1.85, 1.3, abs(th))
            ctrl = [(x * (1 + spread * smoothstep(k.Y(.44), k.Y(-.24), y)
                          * smoothstep(k.b.chin - .07, k.b.chin + .06, y)), y, z) for x, y, z in ctrl]
            parts.append(k.lock(ctrl, width, .018, taper=.89, margin=.034, rows=11, tip=3.2))
    parts += _fringe(k, 9, .61, lambda i, _th: k.Y(.02 + .022 * (i % 2)),
                     width=.067, vol=.024, lift=.009, taper=.87, tip=3.4, root_a=2.64)
    for side in (-1, 1):
        ctrl = [k.S(2.62, side * .57, .035), k.S(1.78, side * .8, .033),
                (side * .163, k.Y(-.65), k.C[2] + .131),
                (side * .164, k.b.chin - .11, k.C[2] + .112)]
        parts.append(k.lock(ctrl, .051, .017, taper=.74, margin=.013, tip=2.5))
    braid, band = _side_braid(k)
    return merge(parts + braid), band


def hair_meshes(body):
    """Return the same named hair meshes and materials on both base bodies."""
    out = []
    for name, style in [('sorcerer', _sorcerer), ('curse_king', _curse_king),
                        ('vessel', _vessel), ('black_swordsman', _black_swordsman)]:
        out.append(('Hair_' + name, [('Hair', style(Kit(body, 'special-' + name)))]))
    hair, band = _flash_knight(Kit(body, 'special-flash_knight'))
    out.append(('Hair_flash_knight', [('Hair', hair), ('HairTie', band)]))
    return out
