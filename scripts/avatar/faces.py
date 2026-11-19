"""Face decals: original chibi faces drawn with Pillow into two atlases and mapped onto each head.

Each face is one mesh `Face_<name>` with two primitives sharing the same grid on the front of the
head: `Iris` (greyscale eye shapes, tinted by the Iris material colour = eye colour) under `FaceInk`
(pupils, lids, lashes, shine, brows, mouth, blush). Both use alpha MASK. Cell layout: the atlas holds
COLS x ROWS square cells, one per face, in FACES order.

Face sets: BOY_FACES lean on rounder eyes without lashes, GIRL_FACES on larger lashed eyes; every face
is built on both bodies so the app may offer any face to anyone.
"""
import math

from PIL import Image, ImageChops, ImageDraw

from rig import BONES

CELL, SS = 512, 4
COLS, ROWS = 5, 3
INK = (38, 26, 30, 255)
PUPIL = (24, 16, 20, 255)
WHITE = (255, 255, 255, 255)
BLUSH = (247, 168, 170, 255)
BLUSH_LINE = (232, 120, 128, 255)
MOUTH = (148, 50, 62, 255)
TONGUE = (238, 118, 126, 255)

# eye: kind (open, half, arc, line, wink, chevron), size (rx, ry), lash, shine (dot, star), look (pupil dx)
BOY = dict(rx=.082, ry=.11, lash=False, lid=.017, shine='dot')
GIRL = dict(rx=.092, ry=.126, lash=True, lid=.022, shine='dot')

FACES = {
    # boy set
    'bright':  dict(base=BOY, eyes=('open', 'open'), brow='soft', mouth='smile', blush='oval'),
    'grin':    dict(base=BOY, eyes=('arc', 'arc'), brow='raised', mouth='grin', blush='oval'),
    'cool':    dict(base=BOY, eyes=('half', 'half'), brow='angled', mouth='smirk', blush='none'),
    'wink':    dict(base=BOY, eyes=('open', 'wink'), brow='soft', mouth='tongue', blush='oval'),
    'sleepy':  dict(base=BOY, eyes=('line', 'line'), brow='flat', mouth='o', blush='oval'),
    # girl set
    'sweet':   dict(base=GIRL, eyes=('open', 'open'), brow='soft', mouth='smile', blush='oval'),
    'joy':     dict(base=GIRL, eyes=('arc', 'arc'), brow='raised', mouth='grin', blush='oval'),
    'sparkle': dict(base=dict(GIRL, shine='star'), eyes=('open', 'open'), brow='raised', mouth='o', blush='oval'),
    'cheeky':  dict(base=GIRL, eyes=('open', 'wink'), brow='soft', mouth='cat', blush='oval'),
    'shy':     dict(base=dict(GIRL, look=.018), eyes=('open', 'open'), brow='worried', mouth='wobble', blush='lines'),
    # special collection (one face per costume; extras drawn by _extras)
    'sorcerer':        dict(base=dict(BOY, rx=.088, ry=.119, arch=.193, lid=.015, ink=(90, 88, 110, 255)),
                            eyes=('almond', 'almond'), brow='raised', mouth='smirk',
                            blush='none', brow_col=(214, 217, 228, 255)),
    'curse_king':      dict(base=dict(BOY, rx=.082, ry=.106, arch=.075, lid=.021), eyes=('almond', 'almond'),
                            brow='angled', mouth='fangs', blush='none'),
    'vessel':          dict(base=dict(BOY, rx=.083, ry=.112, arch=.162, lid=.017, ink=(67, 38, 35, 255)),
                            eyes=('almond', 'almond'), brow='raised', mouth='grin', blush='none'),
    'black_swordsman': dict(base=dict(BOY, rx=.085, ry=.108, arch=.133, lid=.017, ink=(38, 36, 48, 255)),
                            eyes=('almond', 'almond'), brow='angled', mouth='calm', blush='none'),
    'flash_knight':    dict(base=dict(GIRL, rx=.085, ry=.125), eyes=('knight', 'knight'), brow='knight', mouth='gentle',
                            blush='none', brow_col=(167, 105, 73, 255)),
}
SPECIAL_FACES = ['sorcerer', 'curse_king', 'vessel', 'black_swordsman', 'flash_knight']
BOY_FACES = ['bright', 'grin', 'cool', 'wink', 'sleepy']
GIRL_FACES = ['sweet', 'joy', 'sparkle', 'cheeky', 'shy']
EYE_X, EYE_Y, MOUTH_Y, BLUSH_Y = .25, .42, .71, .6


def _bezier(a, c, b, n=40):
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0],
             (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]) for t in (i / n for i in range(n + 1))]


class Canvas:
    def __init__(self):
        self.side = CELL * SS
        self.ink = Image.new('RGBA', (self.side, self.side))
        self.iris = Image.new('RGBA', (self.side, self.side))
        self.di = ImageDraw.Draw(self.ink)

    def P(self, pts):
        return [(x * self.side, y * self.side) for x, y in pts]

    def stroke(self, pts, w, col=INK, draw=None):
        d = draw or self.di
        pts = self.P(pts)
        t = max(1, round(w * self.side))
        d.line(pts, fill=col, width=t, joint='curve')
        r = t / 2
        for x, y in (pts[0], pts[-1]):
            d.ellipse((x - r, y - r, x + r, y + r), fill=col)

    def ellipse(self, cx, cy, rx, ry, col, draw=None):
        (draw or self.di).ellipse(tuple(v * self.side for v in (cx - rx, cy - ry, cx + rx, cy + ry)), fill=col)

    def poly(self, pts, col, draw=None):
        (draw or self.di).polygon(self.P(pts), fill=col)

    def star(self, cx, cy, r, col):
        pts = []
        for i in range(8):
            a = math.pi / 4 * i - math.pi / 2
            rr = r if i % 2 == 0 else r * .32
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        self.poly(pts, col)


def _iris(cv, cx, cy, rx, ry, cut=None, opening=None):
    """Greyscale eye oval (dark top, lighter bottom, darker rim); cut: hide everything above y."""
    side = cv.side
    mask = Image.new('L', (side, side))
    md = ImageDraw.Draw(mask)
    md.ellipse(tuple(v * side for v in (cx - rx, cy - ry, cx + rx, cy + ry)), fill=255)
    if cut is not None:
        md.rectangle((0, 0, side, cut * side), fill=0)
    if opening is not None:
        aperture = Image.new('L', (side, side))
        ImageDraw.Draw(aperture).polygon(cv.P(opening), fill=255)
        mask = ImageChops.multiply(mask, aperture)
    x0, x1 = int((cx - rx) * side), int((cx + rx) * side) + 1
    y0, y1 = int((cy - ry) * side), int((cy + ry) * side) + 1
    shade = Image.new('L', (x1 - x0, y1 - y0))
    px = []
    for y in range(y0, y1):
        for x in range(x0, x1):
            u, v = (x / side - cx) / rx, (y / side - cy) / ry
            rr = math.sqrt(u * u + v * v)
            g = 70 + 150 * max(0., min(1., (v + .9) / 1.8)) ** 1.4
            if opening is not None:
                g += 95 * math.exp(-4 * u * u - 10 * (v - .68) ** 2)
            g *= .62 + .38 * (1 - max(0., (rr - .78) / .22))
            px.append(int(max(0, min(255, g))))
    shade.putdata(px)
    grey = Image.new('L', (side, side), 0)
    grey.paste(shade, (x0, y0))
    layer = Image.merge('RGBA', (grey, grey, grey, mask))
    cv.iris = Image.alpha_composite(cv.iris, layer)


def _knight_eye(cv, cx, cy, side, rx, ry):
    """Almond opening with warm tapered lashes and a separate tintable iris."""
    ink = (67, 39, 36, 255)
    inner = (cx - side * .114, cy + .026)
    outer = (cx + side * .122, cy - .032)
    upper = _bezier(inner, (cx - side * .011, cy - .192), outer)
    lower = _bezier(outer, (cx + side * .015, cy + .226), inner)
    cv.poly(upper + lower, (255, 247, 243, 255))
    cv.ellipse(cx, cy + .014, rx, ry, (0, 0, 0, 0))
    _iris(cv, cx, cy + .014, rx, ry, opening=upper + lower)
    cv.ellipse(cx, cy - .005, rx * .42, ry * .53, (73, 41, 32, 255))
    cv.ellipse(cx - .029, cy - .047, .019, .025, WHITE)
    cv.ellipse(cx + .039, cy + .033, .009, .013, (255, 241, 202, 255))
    cv.poly(upper + [(x, y - .026 * math.sin(math.pi * i / 40) ** .6) for i, (x, y) in reversed(list(enumerate(upper)))], ink)
    _band(cv, upper[-5], (outer[0] + .030 * side, outer[1] - .022), .012, .001, ink)
    _band(cv, outer, (outer[0] + .019 * side, outer[1] + .011), .008, .001, ink)
    cv.stroke(lower[3:28], .005, (154, 102, 84, 255))


def _almond_eye(cv, cx, cy, side, o):
    rx, ry, lid = o['rx'], o['ry'], o['lid']
    ink = o.get('ink', INK)
    inner, outer = (cx - side * .109, cy + .018), (cx + side * .113, cy - .024)
    upper = _bezier(inner, (cx - side * .018, cy - o['arch']), outer)
    lower = _bezier(outer, (cx + side * .009, cy + .173), inner)
    aperture = upper + lower
    cv.poly(aperture, (253, 248, 246, 255))
    cv.ellipse(cx, cy + .012, rx, ry, (0, 0, 0, 0))
    _iris(cv, cx, cy + .012, rx, ry, opening=aperture)
    cv.ellipse(cx, cy + .015, rx * .41, ry * (.32 if o['arch'] < .1 else .50), PUPIL)
    cv.ellipse(cx - .024, cy - (.023 if o['arch'] < .1 else .043), .017, .019, WHITE)
    cv.ellipse(cx + .029, cy + .050, .008, .009, (241, 223, 216, 255))
    cv.poly(upper + [(x, y - lid * math.sin(math.pi * i / 40) ** .65)
                     for i, (x, y) in reversed(list(enumerate(upper)))], ink)
    _band(cv, upper[-5], (outer[0] + side * .016, outer[1] - .007), lid * .48, .001, ink)
    cv.stroke(lower[8:28], .004, ink)


def _eye(cv, side_sign, kind, o):
    """side_sign: -1 viewer-left eye, +1 viewer-right eye."""
    cx, cy = .5 + side_sign * EYE_X, EYE_Y
    rx, ry, lid = o['rx'], o['ry'], o['lid']
    outer = side_sign          # outer corner direction
    look = o.get('look', 0.)
    if kind == 'knight':
        _knight_eye(cv, cx, cy, outer, rx, ry)
    elif kind == 'almond':
        _almond_eye(cv, cx, cy, outer, o)
    elif kind in ('open', 'half'):
        cut = cy - ry * .2 if kind == 'half' else None
        _iris(cv, cx, cy, rx, ry, cut)
        # pupil and shine (ink); clipped under a half lid by drawing the lid after
        cv.ellipse(cx + look, cy + ry * .12, rx * .46, ry * .5, PUPIL)
        if o['shine'] == 'star':
            cv.star(cx - rx * .3 + look, cy - ry * .32, rx * .52, WHITE)
            cv.star(cx + rx * .38 + look, cy + ry * .5, rx * .22, WHITE)
        else:
            cv.ellipse(cx - rx * .34 + look, cy - ry * .36, rx * .36, ry * .27, WHITE)
            cv.ellipse(cx + rx * .4 + look, cy + ry * .46, rx * .13, ry * .1, WHITE)
        if kind == 'half':
            # erase ink above the lid line, then draw a heavy, slightly sloped lid
            erase = Image.new('L', cv.ink.size, 0)
            ImageDraw.Draw(erase).rectangle((0, 0, cv.side, cut * cv.side), fill=255)
            cv.ink.paste((0, 0, 0, 0), mask=erase)
            cv.di = ImageDraw.Draw(cv.ink)
            cv.stroke(_bezier((cx - rx * 1.08 * outer, cut + .006), (cx, cut - .012), (cx + rx * 1.12 * outer, cut - .002)), lid * 1.25)
        else:
            top = _bezier((cx - rx * 1.02 * outer, cy - ry * .2), (cx - rx * .1 * outer, cy - ry * 1.32), (cx + rx * 1.06 * outer, cy - ry * .32))
            cv.stroke(top, lid)
            if o['lash']:
                ex, ey = top[-1]
                cv.stroke([(ex, ey), (ex + .026 * outer, ey - .022)], lid * .8)
                cv.stroke([(ex - .006 * outer, ey + .018), (ex + .022 * outer, ey + .008)], lid * .65)
                cv.stroke(_bezier((cx + rx * .35 * outer, cy + ry * .98), (cx + rx * .7 * outer, cy + ry * .9), (cx + rx * .92 * outer, cy + ry * .66)), lid * .45)
    elif kind == 'arc':
        pts = _bezier((cx - rx, cy + ry * .25), (cx, cy - ry * 1.05), (cx + rx, cy + ry * .25))
        cv.stroke(pts, lid * 1.15)
        if o['lash']:
            e = pts[-1] if outer > 0 else pts[0]
            cv.stroke([e, (e[0] + .024 * outer, e[1] - .012)], lid * .75)
    elif kind == 'line':
        cv.stroke(_bezier((cx - rx, cy + ry * .1), (cx, cy + ry * .5), (cx + rx, cy + ry * .1)), lid * 1.1)
    elif kind == 'wink':
        pts = [(cx + rx * .8 * outer, cy - ry * .45), (cx - rx * .6 * outer, cy + ry * .05), (cx + rx * .8 * outer, cy + ry * .5)]
        cv.stroke(pts, lid * 1.15)
        if o['lash']:
            cv.stroke([pts[0], (pts[0][0] + .02 * outer, pts[0][1] - .016)], lid * .7)


def _band(cv, a, b, w0, w1, col=INK):
    """Filled tapered band from a to b, half-widths w0 at a and w1 at b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.
    nx, ny = -dy / L, dx / L
    pts = [(a[0] + nx * w0, a[1] + ny * w0), (b[0] + nx * w1, b[1] + ny * w1),
           (b[0] - nx * w1, b[1] - ny * w1), (a[0] - nx * w0, a[1] - ny * w0)]
    cv.poly(pts, col)
    cv.ellipse(a[0], a[1], w0, w0, col)
    cv.ellipse(b[0], b[1], max(w1, .002), max(w1, .002), col)


def _extras(cv, name, o):
    """Character details drawn into the ink layer of special faces."""
    if name == 'sorcerer':
        for s in (-1, 1):  # long pale lashes
            cx, cy = .5 + s * EYE_X, EYE_Y
            for k, (ang, ln) in enumerate([(-.2, .05), (.15, .055), (.5, .045)]):
                x0 = cx + s * o['rx'] * (.3 + .3 * k)
                y0 = cy - o['ry'] * (1.05 - .2 * k)
                cv.stroke([(x0, y0), (x0 + s * ln * math.sin(ang + .6), y0 - ln * math.cos(ang + .6))], .007, (214, 217, 228, 255))
    elif name == 'curse_king':
        cv.poly([(.50, .108), (.534, .155), (.50, .204), (.466, .155)], INK)
        cv.poly([(.5, .139), (.512, .155), (.5, .174), (.488, .155)], (157, 61, 63, 255))
        for s in (-1, 1):
            cx = .5 + s * EYE_X
            ey = EYE_Y + .151
            a, b = (cx - s * .080, ey + .012), (cx + s * .081, ey - .015)
            cv.poly(_bezier(a, (cx, ey - .042), b) + _bezier(b, (cx, ey + .038), a), INK)
            cv.ellipse(cx + s * .006, ey, .019, .017, (167, 39, 50, 255))
            cv.ellipse(cx + s * .002, ey - .007, .006, .005, (255, 173, 154, 255))
            _band(cv, (.5 + s * .19, .643), (.5 + s * .40, .604), .019, .008)
            _band(cv, (.5 + s * .21, .715), (.5 + s * .41, .682), .016, .006)
            _band(cv, (.5 + s * .085, .201), (.5 + s * .25, .171), .010, .003)
        _band(cv, (.50, .80), (.50, .855), .007, .004)
    elif name == 'vessel':
        for s in (-1, 1):  # small marks under the eyes
            cx = .5 + s * EYE_X
            for k in range(2):
                x = cx + s * (.02 + .03 * k)
                cv.stroke([(x, EYE_Y + .126), (x - s * .008, EYE_Y + .152)], .006, (165, 90, 74, 255))


def _brow(cv, side_sign, kind, o):
    cx, cy = .5 + side_sign * EYE_X, EYE_Y - o['ry'] - .07
    w = o['rx'] * .8
    inner, outer = cx - side_sign * w, cx + side_sign * w
    if kind == 'knight':
        col = o['brow_col']
        curve = _bezier((inner, cy + .015), (cx, cy - .022), (outer + .015 * side_sign, cy + .003))
        cv.poly(curve + [(x, y + .012 * (1 - i / 40)) for i, (x, y) in reversed(list(enumerate(curve)))], col)
        return
    if kind == 'soft':
        pts = _bezier((inner, cy + .004), (cx, cy - .014), (outer, cy + .006))
    elif kind == 'raised':
        pts = _bezier((inner, cy - .004), (cx, cy - .03), (outer, cy - .002))
    elif kind == 'angled':
        pts = _bezier((inner, cy + .018), (cx, cy + .002), (outer, cy - .012))
    elif kind == 'worried':
        pts = _bezier((inner, cy - .016), (cx, cy - .01), (outer, cy + .01))
    else:
        pts = _bezier((inner, cy + .004), (cx, cy), (outer, cy + .004))
    cv.stroke(pts, .011, o.get('brow_col', INK))


def _mouth(cv, kind):
    cx, cy = .5, MOUTH_Y
    if kind in ('smile', 'grin'):
        w, d = (.056, .066) if kind == 'smile' else (.08, .09)
        outline = _bezier((cx - w, cy), (cx, cy + .012), (cx + w, cy)) + _bezier((cx + w, cy), (cx, cy + d * 1.6), (cx - w, cy))
        cv.poly(outline, MOUTH)
        cv.ellipse(cx, cy + d * .62, w * .55, d * .3, TONGUE)
        if kind == 'grin':
            cv.poly(_bezier((cx - w * .8, cy + .004), (cx, cy + .016), (cx + w * .8, cy + .004)) + [(cx + w * .7, cy + .014), (cx - w * .7, cy + .014)], WHITE)
    elif kind == 'smirk':
        cv.stroke(_bezier((cx - .03, cy + .008), (cx + .01, cy + .02), (cx + .04, cy - .006)), .011, MOUTH)
    elif kind == 'o':
        cv.ellipse(cx, cy + .012, .02, .024, MOUTH)
        cv.ellipse(cx, cy + .02, .011, .01, TONGUE)
    elif kind == 'cat':
        cv.stroke(_bezier((cx - .045, cy), (cx - .024, cy + .03), (cx, cy + .006)) + _bezier((cx, cy + .006), (cx + .024, cy + .03), (cx + .045, cy)), .011, MOUTH)
    elif kind == 'tongue':
        cv.ellipse(cx + .012, cy + .03, .016, .02, TONGUE)
        cv.stroke(_bezier((cx - .045, cy + .004), (cx, cy + .03), (cx + .045, cy + .004)), .011, MOUTH)
    elif kind == 'gentle':
        cv.stroke(_bezier((cx - .041, cy + .002), (cx, cy + .027), (cx + .041, cy - .002)), .008, (165, 96, 79, 255))
    elif kind == 'calm':
        cv.stroke(_bezier((cx - .043, cy + .002), (cx - .007, cy + .017), (cx + .046, cy - .004)), .009, (139, 77, 73, 255))
    elif kind == 'fangs':
        w = .085
        outline = _bezier((cx - w, cy - .006), (cx, cy + .02), (cx + w, cy - .006)) + _bezier((cx + w, cy - .006), (cx, cy + .085), (cx - w, cy - .006))
        cv.poly(outline, MOUTH)
        teeth = []
        for i in range(9):
            x = cx - w * .85 + w * 1.7 * i / 8
            teeth += [(x, cy + .004), (x + w * .1, cy + .03 if i in (1, 7) else cy + .018)]
        cv.poly([(cx - w * .9, cy - .002)] + teeth + [(cx + w * .9, cy - .002)], WHITE)
    elif kind == 'wobble':
        pts = [(cx - .04 + .08 * i / 24, cy + .012 + .008 * math.sin(i / 24 * 3 * math.pi)) for i in range(25)]
        cv.stroke(pts, .01, MOUTH)


def _blush(cv, kind):
    for s in (-1, 1):
        cx = .5 + s * .34
        if kind == 'oval':
            cv.ellipse(cx, BLUSH_Y, .075, .036, BLUSH)
        elif kind == 'lines':
            cv.ellipse(cx, BLUSH_Y, .07, .032, BLUSH)
            for k in range(3):
                x = cx - .035 + .03 * k
                cv.stroke([(x + .012, BLUSH_Y - .018), (x - .008, BLUSH_Y + .016)], .008, BLUSH_LINE)


def draw_face(name):
    spec = FACES[name]
    o = dict(spec['base'])
    cv = Canvas()
    _blush(cv, spec['blush'])
    if 'brow_col' in spec:
        o['brow_col'] = spec['brow_col']
    for s, kind in zip((-1, 1), spec['eyes']):
        _eye(cv, s, kind, o)
        _brow(cv, s, spec['brow'], o)
    _mouth(cv, spec['mouth'])
    _extras(cv, name, o)

    def finish(img):
        img = img.resize((CELL, CELL), Image.Resampling.LANCZOS)
        img.putalpha(img.getchannel('A').point(lambda a: 255 if a > 110 else 0))
        return img
    return finish(cv.ink), finish(cv.iris)


def atlases():
    ink = Image.new('RGBA', (CELL * COLS, CELL * ROWS))
    iris = Image.new('RGBA', (CELL * COLS, CELL * ROWS))
    for k, name in enumerate(FACES):
        a, b = draw_face(name)
        x, y = (k % COLS) * CELL, (k // COLS) * CELL
        ink.paste(a, (x, y)); iris.paste(b, (x, y))
    return ink, iris


def face_meshes(body, n=16):
    """[(mesh name, [(material, surface)])] mapping each atlas cell onto the head front."""
    C, r = body.head_c, body.head_r
    half = .76 * r
    top = C[1] + (.42 * 2 * .76 - .3) * r        # eye line stays .3 head radii below the centre
    w = {BONES['head']: 1.}
    grid_pts = []
    for j in range(n + 1):
        row = []
        for i in range(n + 1):
            x = -half + 2 * half * i / n
            y = top - 2 * half * j / n
            z = body.front_z(x, y)
            row.append((x, y, z if z is not None else C[2] + r * .8))
        grid_pts.append(row)
    tris = []
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            tris += [a, a + n + 2, a + 1, a, a + n + 1, a + n + 2]   # counter-clockwise seen from +Z

    def layer(off, cell):
        cu, cv_ = (cell % COLS) / COLS, (cell // COLS) / ROWS
        pts, uv = [], []
        for j, row in enumerate(grid_pts):
            for i, p in enumerate(row):
                pts.append((p[0], p[1], p[2] + off))
                uv.append((cu + i / n / COLS, cv_ + j / n / ROWS))
        return pts, list(tris), uv, [w] * len(pts)
    out = []
    for k, name in enumerate(FACES):
        out.append(('Face_' + name, [('Iris', layer(.0016, k)), ('FaceInk', layer(.003, k))]))
    return out


if __name__ == '__main__':
    import sys
    ink, iris = atlases()
    out = sys.argv[1] if len(sys.argv) > 1 else 'faces'
    ink.save(out + '-ink.png'); iris.save(out + '-iris.png')
    prev = Image.new('RGBA', ink.size, (255, 224, 204, 255))
    tint = Image.new('RGBA', ink.size, (90, 60, 50, 255))
    prev = Image.alpha_composite(prev, ImageChops.multiply(iris, tint))
    prev = Image.alpha_composite(prev, ink)
    prev.save(out + '-preview.png')
