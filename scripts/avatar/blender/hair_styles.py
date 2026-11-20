"""Original hair layouts fitted to both measured heads."""
from math import cos, pi, sin

from geom import add, lerp, mul, norm, smoothstep, sub
from hair import _ring


def fringe(h, tips, width, *, lift=.017):
    for i, (theta, height, sweep) in enumerate(tips):
        alpha = 2.86 - .065 * (i % 3)
        guide = h.bang(theta - sweep, h.Y(height), sweep, root_a=alpha,
                       vol=.037 + .006 * (i % 2), lift=lift + .003 * (i % 3))
        h.lock(guide, width * (1 + .11 * (i % 3 - 1)), .016,
               twist=.14 if sweep >= 0 else -.14)


def layers(h, count, nape, volume, sweep, *, spiky=False):
    for i, theta in enumerate(_ring(h, count, .5, .79)):
        rear = smoothstep(1.03, 2.18, abs(theta))
        height = lerp(h.Y(-.11), h.b.chin + nape + (.0, .025, .014, .034)[i % 4], rear)
        flutter = i % 3 == 0 and spiky
        guide = h.strand(theta, height, root_a=2.97 - .075 * (i % 3),
                         vol=volume + .014 + .006 * (i % 2), stop_a=1.52,
                         swing=sweep + h.j(.09), lift_end=.034 if flutter else .010,
                         out=.024 if flutter else .007, curl=-.015 if flutter else .014)
        h.lock(guide, .052 + .005 * (i % 3), .016, taper=.61 if flutter else .69,
               twist=.13 + sweep * .42)


def flick(h, alpha, theta, flow, size, width):
    root = h.S(alpha, theta, .035)
    direction = norm(flow)
    guide = [root, add(root, mul(direction, size * .33)),
             add(root, add(mul(direction, size * .76), (0, .010, .013))),
             add(root, add(mul(direction, size), (0, -.006, -.003)))]
    h.lock(guide, width * 1.18, width * .56, taper=.60, twist=.29, margin=.010)


def short(h):
    h.scalp(.53, .23, .060, .023)
    layers(h, 19, .049, .015, .12)
    fringe(h, [(-.91, -.15, -.11), (-.70, .23, .13), (-.48, .13, .19),
               (-.23, .22, .27), (.03, .12, .30), (.29, .22, .34),
               (.57, .25, .33), (.86, -.08, .24)], .040)
    flick(h, 3.03, -.70, (-.63, .68, .15), .048, .012)
    flick(h, 2.92, .28, (.75, -.30, .77), .075, .025)


def messy(h):
    h.scalp(.54, .22, .028, .025)
    layers(h, 21, .012, .028, -.10, spiky=True)
    fringe(h, [(-1.00, -.47, -.29), (-.79, -.16, -.32), (-.56, .04, -.39),
               (-.30, .16, -.27), (-.03, .22, .15), (.23, .11, .32),
               (.52, .05, .39), (.77, -.11, .37), (1.03, -.48, .38)], .040)
    for alpha, theta, flow, size in (
        (2.95, -1.6, (-1., .3, -.25), .079), (2.78, 1.16, (1., -.1, .05), .071),
        (2.43, -2.27, (-.9, -.43, -.63), .075), (2.58, 2.08, (.82, -.34, -.49), .084),
        (3.08, .06, (.12, 1., -.58), .044),
    ):
        flick(h, alpha, theta, flow, size, .021)


def bob(h):
    h.scalp(.48, .08, .025, .025)
    for row, (count, lift) in enumerate(((19, .027), (15, .042))):
        for i, theta in enumerate(_ring(h, count, .5 + .5 * row, .73)):
            end = h.b.chin + .024 * smoothstep(.95, 2.1, abs(theta)) + .019 * row + h.j(.012)
            guide = h.strand(theta, end, root_a=2.93 - .075 * (i % 3), vol=lift,
                             stop_a=1.65, curl=.031 - .006 * row, out=.008, swing=h.j(.13))
            h.lock(guide, .053 + .006 * (i % 2), .016, taper=.70,
                   twist=.13 * (-1) ** i, margin=.018)
    fringe(h, [(-.77, -.01, -.12), (-.60, .13, -.05), (-.39, .14, .08),
               (-.17, .12, .07), (.07, .09, .10), (.29, .13, .12),
               (.52, .10, .17), (.76, -.02, .18)], .043)


def side_locks(h, length):
    for sign in (-1, 1):
        for layer in range(2):
            x = .151 + .026 * layer
            guide = [h.S(2.80 - .07 * layer, sign * .42, .041 - .010 * layer),
                     h.S(2.12, sign * (.89 + .18 * layer), .044 - .010 * layer),
                     h.S(1.47, sign * (.94 + .20 * layer), .032),
                     (sign * x, h.b.chin + .019, h.C[2] + .105 - .033 * layer),
                     (sign * (x + .006), h.b.chin - length + .076 * layer,
                      h.C[2] + .052 + .032 * layer)]
            h.lock(guide, .046 - .010 * layer, .015, twist=sign * .15, drape=True)


def curtain(h, length, straight):
    def fall(theta, lift, shortened, shift=0.):
        side = sin(theta)
        x = (.174 + .27 * lift) * side
        back = h.C[2] - .158 - lift + .022 * side ** 2
        y = h.b.armpit - length + shortened + .053 * side ** 4
        return [
            h.S(2.91, theta - .13, .020 + lift),
            h.S(2.26, theta + shift, .023 + lift),
            h.S(1.58, lerp(theta, pi, .12) + shift, .025 + lift),
            (x, h.b.neck_y + .028, back),
            (x * 1.035, lerp(h.b.neck_y, y, .65), back - .019),
            (x * (.93 if straight else .83), y, back - .020 + .012 * side ** 2),
        ]

    h.mantle(lambda theta: fall(theta, .005, .038 + .014 * cos(theta * 14)))
    for layer, (count, lift, shortened) in enumerate(((12, .010, 0.),
                                                     (10, .027, .031),
                                                     (9, .043, .075))):
        for i in range(count):
            theta = lerp(1.46, 2 * pi - 1.46, (i + .5 + .22 * (layer % 2)) / count)
            guide = fall(theta, lift, shortened + (.017, 0., .024, .009)[i % 4] + h.j(.008),
                         shift=h.j(.048))
            h.lock(guide, .048 + .005 * (i % 3), .016 + .002 * layer,
                   taper=.71 if straight else .67, twist=.16 * sin(theta), drape=True)


def long(h):
    h.scalp(.51, .18, .026, .027)
    curtain(h, .071, False)
    side_locks(h, .117)
    fringe(h, [(-.77, -.02, -.22), (-.52, .15, -.26), (-.29, .23, -.24),
               (-.04, .12, -.10), (.21, .31, .19), (.47, .18, .22), (.76, .01, .26)], .046)


def twintails(h):
    h.scalp(.53, .17, .031, .026)
    layers(h, 19, .029, .018, .015)
    fringe(h, [(-.75, .04, -.12), (-.51, .15, -.11), (-.28, .10, -.04),
               (-.06, .17, -.02), (.18, .13, .06), (.42, .17, .09), (.69, .06, .16)], .043)
    for sign in (-1, 1):
        # Tie roots use the existing HairTie primitive's positions.
        base = h.S(2.25, sign * 2.0, .022)
        direction = norm(add(norm(sub(base, h.C)), (sign * .3, -.1, -.2)))
        def tail(sx, sz, tip_y):
            return [add(base, (sign * sx * .24, 0, sz * .24)),
                    add(add(base, mul(direction, .055)), (sign * sx * .62, .018, sz * .59)),
                    add(base, (sign * (.086 + sx), .014, -.048 + sz)),
                    add(base, (sign * (.103 + sx), -.10, -.080 + sz)),
                    add(base, (sign * (.110 + sx * .75), -.233, -.103 + sz)),
                    add(base, (sign * (.087 + sx * .68), tip_y, -.112 + sz))]
        h.lock(tail(0., 0., -.332), .056, .048, root=.28, taper=.71,
               drape=True, outward=(sign * .75, 0, 1.))
        for i in range(9):
            theta = i / 9 * 2 * pi
            sx, sz = .034 * cos(theta), .031 * sin(theta)
            h.lock(tail(sx, sz, -.362 + .047 * cos(theta * 2)), .031 + .005 * (i % 2), .017,
                   root=.36, twist=sign * .23, drape=True, outward=(sign * .75, 0, 1.))


def black_swordsman(h):
    h.scalp(.50, .21, .040, .029)
    layers(h, 20, .027, .026, .17, spiky=True)
    fringe(h, [(-1.10, -.75, -.17), (-.81, -.37, -.27), (-.55, .03, -.29),
               (-.28, -.18, -.30), (.08, -.38, .30), (.36, .03, .34),
               (.61, -.26, .35), (.84, -.43, .30), (1.09, -.72, .21)],
           .046, lift=.020)
    for alpha, theta, flow, size in (
        (3.00, -.71, (-1, .29, .05), .078), (2.74, 1.28, (1, -.25, -.26), .081),
        (2.41, -1.84, (-1, -.43, -.44), .064), (2.34, 2.09, (1, -.54, -.43), .069),
    ):
        flick(h, alpha, theta, flow, size, .025)


def knight_long(h):
    h.scalp(.56, .23, .030, .027)
    curtain(h, .154, True)
    side_locks(h, .159)
    fringe(h, [(-.88, -.13, -.27), (-.63, .13, -.36), (-.35, .20, -.29),
               (-.09, .34, -.15), (.25, .24, .24), (.55, .17, .35), (.87, -.10, .31)], .045)
    for strand in range(3):
        guide = []
        for i in range(73):
            t = i / 72
            theta = lerp(.60, 2 * pi - .60, t)
            phase = 2 * pi * (7 * t + strand / 3)
            y = h.Y(.60 + .21 * abs(1 - 2 * t)) + .014 * sin(phase)
            off = .044 + .014 * cos(phase) + .053 * smoothstep(0., .24, min(t, 1 - t))
            guide.append(h.S(h.A(y, theta, off), theta, off))
        h.lock(guide, .013, .011, taper=.88, root=.40, twist=.10, rows=144, shade=False)


def swept_spiky(h):
    h.scalp(.55, .29, .063, .027)
    layers(h, 19, .065, .022, .26, spiky=True)
    fringe(h, [(-.88, .01, .08), (-.62, .20, .32), (-.36, .24, .47),
               (-.07, .17, .53), (.20, .13, .62), (.48, .20, .66),
               (.75, .11, .68), (1.10, -.29, .65)], .046, lift=.024)
    for alpha, theta, flow, size in (
        (3.02, -.73, (.95, .38, .13), .059), (2.99, .47, (1., .46, .14), .080),
        (2.80, 1.42, (.94, .26, -.03), .078), (2.58, 1.93, (.90, .14, -.29), .077),
        (2.61, -2.29, (.33, .31, -.91), .052),
    ):
        flick(h, alpha, theta, flow, size, .031)


STYLES = {style.__name__: style for style in (
    short, messy, bob, long, twintails, black_swordsman, knight_long, swept_spiky,
)}
