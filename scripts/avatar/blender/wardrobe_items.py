"""Original wardrobe meshes built in Blender and skinned to the existing avatar rig."""
from collections import defaultdict
from math import cos, pi, sin

import bmesh
import bpy
from mathutils import Matrix, Vector

from garments import level, trunk_weights
from geom import lerp, smoothstep
from rig import BONES

TAU = 2 * pi


class Cloth:
    def __init__(self):
        self.parts = defaultdict(list)

    def loft(self, material, rows, weight, *, closed=False, cap=False):
        """Loft ordered rings or open strips; caps close solid lofts."""
        width = len(rows[0])
        faces = []
        for row in range(len(rows) - 1):
            for col in range(width if closed else width - 1):
                a = row * width + col
                b = row * width + (col + 1) % width
                faces.append((a, b, b + width, a + width))
        if cap:
            end = (len(rows) - 1) * width
            faces.extend((tuple(reversed(range(width))), tuple(range(end, end + width))))
        self.parts[material].append(([p for row in rows for p in row], faces, weight))

    def ring(self, material, profile, weight, *, segments=48, cap=False):
        rows = [[(cx + rx * sin(a), y, cz + rz * cos(a))
                 for a in (TAU * i / segments for i in range(segments))]
                for cx, y, cz, rx, rz in profile]
        self.loft(material, rows, weight, closed=True, cap=cap)

    def cord(self, material, points, radius, weight, *, depth=None):
        path = [Vector(p) for p in points]
        rows = []
        for i, p in enumerate(path):
            tangent = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            guide = Vector((0, 0, 1) if abs(tangent.z) < .88 else (1, 0, 0))
            side = tangent.cross(guide).normalized()
            up = side.cross(tangent)
            rows.append([p + side * (radius * sin(i * TAU / 8))
                         + up * ((depth or radius) * cos(i * TAU / 8)) for i in range(8)])
        self.loft(material, rows, weight, closed=True, cap=True)

    def ball(self, material, p, radius, weight):
        mesh = bmesh.new()
        transform = Matrix.Translation(p) @ Matrix.Diagonal((*radius, 1))
        bmesh.ops.create_uvsphere(mesh, u_segments=12, v_segments=8, radius=1, matrix=transform)
        mesh.verts.index_update()
        faces = []
        for face in mesh.faces:
            indices = [v.index for v in face.verts]
            start = indices.index(min(indices))
            faces.append(tuple(indices[start:] + indices[:start]))
        # BMesh iteration order can vary for the pole faces between processes.
        self.parts[material].append(([tuple(v.co) for v in mesh.verts], sorted(faces), weight))
        mesh.free()

    def groups(self):
        for material, components in self.parts.items():
            points, faces, weights = [], [], []
            for vertices, polygons, weight in components:
                faces.extend(tuple(i + len(points) for i in face) for face in polygons)
                points.extend(vertices)
                weights.extend(weight(p) for p in vertices)
            mesh = bpy.data.meshes.new(material)
            mesh.from_pydata(points, (), faces, shade_flat=False)
            if mesh.validate():
                raise ValueError(f'{material}: invalid garment geometry')
            mesh.calc_loop_triangles()
            indices = [i for face in mesh.loop_triangles for i in face.vertices]
            result = [tuple(v.co) for v in mesh.vertices], indices, [(0., 0.)] * len(points), weights
            bpy.data.meshes.remove(mesh)
            yield material, result


# Hand-drawn stroke paths for the flat, white chest print. Coordinates are in one glyph square.
TSINGHUA = (
    (((.06,.87),(.23,.77)), ((.03,.57),(.2,.48)), ((.05,.10),(.23,.37)),
     ((.34,.84),(.93,.84)), ((.40,.70),(.85,.70)), ((.33,.56),(.95,.56)),
     ((.62,.96),(.62,.56)), ((.42,.06),(.42,.45),(.85,.45),(.85,.06),(.75,.06)),
     ((.43,.33),(.84,.33)), ((.43,.22),(.84,.22))),
    (((.07,.82),(.93,.82)), ((.34,.96),(.34,.70)), ((.66,.96),(.66,.70)),
     ((.13,.61),(.86,.61)), ((.24,.51),(.24,.27)), ((.76,.51),(.76,.27)),
     ((.08,.44),(.92,.44)), ((.14,.29),(.86,.29)), ((.07,.15),(.93,.15)),
     ((.50,.62),(.50,.03))),
)
BITE = (
    (((.15,.08),(.15,.92),(.65,.92),(.85,.78),(.80,.59),(.20,.50),
      (.76,.50),(.86,.34),(.80,.14),(.15,.08)),),
    (((.18,.92),(.82,.92)), ((.5,.92),(.5,.08)), ((.18,.08),(.82,.08))),
    (((.08,.92),(.92,.92)), ((.5,.92),(.5,.08))),
    (((.86,.92),(.15,.92),(.15,.08),(.86,.08)), ((.15,.51),(.74,.51))),
)


def lettering(cloth, glyphs, material, left, bottom, size, front, weight):
    for i, glyph in enumerate(glyphs):
        for stroke in glyph:
            xy = [(left + size * (i * 1.07 + u), bottom + size * v) for u, v in stroke]
            path = [(x, y, front(x, y)) for x, y in xy]
            cloth.cord(material, path, size * .052, weight, depth=.0007)


def puffer(fit):
    b = fit.b
    cloth = Cloth()
    weight = trunk_weights(b)
    hem, belt = level(b, -.074), b.armpit + .008
    split = belt + .030
    collar = b.neck_y + .003

    def radii(y):
        if y > split:
            t = (y - split) / (collar - split)
            return lerp(.177, .060, t ** 3), lerp(.125, .067, t ** 2), lerp(.018, b.pos['neck'][2], t)
        lower = smoothstep(level(b, .70), level(b, .22), y)
        depth = .128 + lower * (.052 if b.name == 'boy' else .019)
        return .168 + .009 * smoothstep(hem, split, y), depth, fit.center_z(y) * .42

    def loft(material, profile):
        rows = []
        for y, lift in profile:
            rx, rz, cz = radii(y)
            ring = []
            for i in range(48):
                a = i * TAU / 48
                # Flatten the quilting around the zipper tape.
                pad = lift * lerp(.14, 1., smoothstep(0., .36, min(a, TAU - a)))
                ring.append(((rx + pad) * sin(a), y, cz + (rz + pad) * cos(a)))
            rows.append(ring)
        cloth.loft(material, rows, weight, closed=True)

    for i in range(5):
        lo, hi = lerp(hem, belt, i / 5), lerp(hem, belt, (i + 1) / 5)
        loft('PufferShell', [(lerp(lo, hi, t), pad)
                             for t, pad in ((0,.001),(.12,.010),(.35,.017),(.65,.017),(.88,.011),(1,.001))])
    loft('PufferShell', [(y, .001 + .014 * sin(pi * i / 12) ** 2)
                         for i in range(13) for y in (lerp(belt, collar, i / 12),)])
    loft('PufferRib', [(hem - .015, -.012), (hem - .011, -.004), (hem + .003, .005),
                       (hem + .010, .002)])
    rx, rz, cz = radii(collar)
    cloth.ring('PufferRib', [(0., collar + y, cz, rx + pad, rz + pad)
                            for y, pad in ((-.004,.006),(.004,.011),(.021,.011),
                                           (.029,.007),(.030,.002),(.022,-.001))],
               weight)

    for suffix in ('L', 'R'):
        shoulder, elbow, wrist = (Vector(b.pos[f'{joint}_{suffix}'])
                                  for joint in ('upper_arm', 'lower_arm', 'hand'))
        direction = (wrist - shoulder).normalized()
        front = Vector((0, 0, 1))
        side = direction.cross(front).normalized()
        front = side.cross(direction)
        length = (wrist - elbow).length + (elbow - shoulder).length

        def sleeve(material, profile):
            rows, skin = [], {}
            for travel, radius in profile:
                c = shoulder + (elbow - shoulder).normalized() * travel
                first = (elbow - shoulder).length
                if travel > first:
                    c = elbow + (wrist - elbow).normalized() * (travel - first)
                row = [tuple(c + radius * (side * sin(a) + front * cos(a)))
                       for a in (TAU * i / 24 for i in range(24))]
                rows.append(row)
                skin.update((p, b.skin(tuple(c if travel > 0 else shoulder))) for p in row)
            cloth.loft(material, rows, skin.__getitem__, closed=True)

        for i in range(5):
            lo, hi = lerp(-.047, length - .027, i / 5), lerp(-.047, length - .027, (i + 1) / 5)
            sleeve('PufferShell', [(lerp(lo, hi, t), lerp(.075, .040, (i + t) / 5) + pad)
                                   for t, pad in ((0,0),(.16,.008),(.44,.012),(.70,.011),(.9,.005),(1,0))])
        sleeve('PufferShell', [(-.072,.053), (-.050,.074), (-.020,.077),
                               (.004,.077), (.028,.071), (.043,.068)])
        sleeve('PufferRib', [(length - .033, .040), (length - .026, .040),
                             (length - .010, .031), (length - .008, .026)])

    def chest_print(x, y):
        rx, rz, cz = radii(min(y, collar))
        return cz + (rz + .018) * max(.03, 1 - (x / (rx + .018)) ** 2) ** .5

    def tape(y):
        _, rz, cz = radii(min(y, collar))
        return cz + rz + (.011 if y >= collar else .006)

    zipper = [(0., lerp(hem - .006, collar + .026, i / 36)) for i in range(37)]
    cloth.cord('PufferRib', [(x, y, tape(y)) for x, y in zipper], .010, weight, depth=.007)
    for i, (x, y) in enumerate(zipper[1:], 1):
        cloth.ball('PufferZip', (x + (-1) ** i * .0025, y, tape(y) + .0065),
                   (.0039,.0020,.0019), weight)
    y = collar - .035
    cloth.ball('PufferZip', (.001, y, tape(y) + .009), (.007,.014,.0038), weight)
    lettering(cloth, TSINGHUA, 'PufferPrint', .045, belt - .016, .028,
              lambda x, y: chest_print(x, y) - .004, weight)
    return cloth


def beanie(fit):
    b = fit.b
    cloth = Cloth()
    x_scale = 1.025 if b.name == 'girl' else 1.
    zc = b.head_c[2] - .012
    cuff = 1.172 if b.name == 'boy' else 1.166

    def weight(_):
        return {BONES['head']: 1.}

    def rings(material, profile, cap=False):
        cloth.ring(material, [(0., cuff + y, zc, x * x_scale, z) for y, x, z in profile],
                   weight, segments=64, cap=cap)

    rings('TeaKnit', [(.028,.221,.221), (.049,.224,.224), (.068,.216,.216),
                      (.088,.204,.203), (.113,.181,.180), (.136,.143,.148),
                      (.154,.104,.109), (.166,.060,.071), (.170,.016,.019)], cap=True)
    rings('TeaCuff', [(-.026,.194,.190), (-.025,.211,.207), (-.017,.226,.223),
                      (.000,.230,.227), (.022,.229,.227), (.035,.222,.220),
                      (.039,.206,.203), (.026,.205,.203)], cap=True)

    for i in range(48):
        a = TAU * i / 48
        path = [(.229 * x_scale * sin(a + da), cuff + y, zc + .228 * cos(a + da))
                for da, y in ((-.018,-.015),(.013,-.005),(-.013,.005),(.018,.017),(.0,.031))]
        cloth.cord('TeaCuff', path, .0028, weight)
    for j, (height, r) in enumerate(((.058,.220),(.076,.211),(.094,.200),(.111,.184),(.130,.156),(.146,.126))):
        for i in range(36):
            a = TAU * (i + .5 * (j % 2)) / 36
            path = [((r + dr) * x_scale * sin(a + da), cuff + height + dy,
                     zc + (r + dr) * cos(a + da))
                    for da, dy, dr in ((-.041,.006,-.003),(0.,-.005,.003),(.041,.006,-.003))]
            cloth.cord('TeaKnit', path, .0031, weight)
    for i in range(14):
        a = TAU * i / 14
        cloth.ball('TeaPearl', (.228 * x_scale * sin(a), cuff - .002 + (i % 2) * .009,
                              zc + .228 * cos(a)), (.014,.012,.013), weight)

    base = Vector((.030, cuff + .162, zc - .013))
    tip = base + Vector((.033,.110,.013))
    cloth.cord('TeaStraw', [base, tip], .015, weight)
    axis = (tip - base).normalized()
    u = axis.cross(Vector((0, 0, 1))).normalized()
    v = axis.cross(u)
    helix = [base.lerp(tip, t) + .0147 * (u * cos(2.7 * TAU * t) + v * sin(2.7 * TAU * t))
             for i in range(35) for t in (lerp(.06, .95, i / 34),)]
    cloth.cord('TeaStripe', helix, .0032, weight)
    cloth.ball('TeaStripe', tip, (.014,.008,.014), weight)
    cloth.ball('TeaStraw', tip + axis * .006, (.008,.004,.008), weight)
    return cloth


def apron(fit):
    b = fit.b
    cloth = Cloth()
    weight = trunk_weights(b)
    hem, waist, bib = b.crotch - .108, level(b, .31), b.neck_y - .111
    pocket = waist - .055

    def apron_weight(p):
        x, y, z = p
        if y < waist:
            y = lerp(waist, max(b.crotch + .010, y), .48)
        return weight((x, y, z))

    def front(x, y):
        torso = fit.front(x * .76, max(y, b.crotch + .060))
        drape = .076 + .037 * smoothstep(waist, hem, y) + .030 * smoothstep(bib, waist, y)
        return torso + drape - .11 * abs(x)

    def panel(material, profile, z):
        rows = [[(x, y, z(x, y)) for i in range(17) for x in (lerp(-wide, wide, i / 16),)]
                for y, wide in profile]
        cloth.loft(material, rows, apron_weight)
        return rows

    profile = [(lerp(hem, waist, i / 10), lerp(.145,.120,i / 10)) for i in range(11)]
    profile += [(lerp(waist, bib, i / 11),
                 lerp(.120,.076,smoothstep(.08,.72,i / 11))) for i in range(1, 12)]
    rows = panel('ApronCanvas', profile, front)
    for side in (0, -1):
        cloth.cord('ApronBinding', [row[side] for row in rows], .0034, apron_weight)
    for edge in (rows[0], rows[-1]):
        cloth.cord('ApronBinding', edge, .0034, apron_weight)

    neck = b.neck_y - .008
    path = [(-.060,bib,front(-.060,bib)), (-.047,neck - .039,.069),
            (-.052,neck - .008,.024), (-.046,neck + .008,-.031),
            (-.029,neck + .015,-.057), (0.,neck + .015,-.060),
            (.029,neck + .015,-.057), (.046,neck + .008,-.031),
            (.052,neck - .008,.024), (.047,neck - .039,.069), (.060,bib,front(.060,bib))]
    cloth.cord('ApronBinding', path, .008, weight, depth=.0039)

    for y in (waist - .008, waist + .006):
        cloth.cord('ApronBinding', [(x, y, front(x, y) + .005)
                                   for x in (-.122,-.085,-.044,0,.044,.085,.122)], .004, apron_weight)
    belt = [(-.122,waist,front(-.122,waist)), (-.133,waist,.042),
            (-.128,waist,-.023), (-.095,waist,-.072), (0.,waist,-.090),
            (.095,waist,-.072), (.128,waist,-.023), (.133,waist,.042),
            (.122,waist,front(.122,waist))]
    cloth.cord('ApronBinding', belt, .0085, apron_weight, depth=.0038)

    def pocket_z(x, y):
        bulge = .025 * (1 - (abs(x) / .097) ** 2)
        return front(x, y) + .006 + bulge * smoothstep(pocket - .078, pocket - .004, y)
    rows = panel('ApronCanvas', [(lerp(pocket - .083, pocket, i / 8),
                                  lerp(.081,.098,i / 8)) for i in range(9)], pocket_z)
    for edge in (rows[0], rows[-1], [r[0] for r in rows], [r[-1] for r in rows]):
        cloth.cord('ApronBinding', edge, .004, apron_weight)

    def utensil(material, start, end, width):
        points = []
        for i in range(9):
            x, y = (lerp(a, b, i / 8) for a, b in zip(start, end, strict=True))
            depth = lerp(.005, .021, smoothstep(pocket - .032, pocket + .017, y))
            points.append((x, y, front(x, y) + depth))
        cloth.cord(material, points, width, apron_weight)
        return points[-1]

    tip = utensil('ApronSpoon', (-.047,pocket - .040), (-.063,pocket + .066), .0049)
    cloth.ball('ApronSpoon', tuple(v + d for v, d in zip(tip, (-.003,.016,.002), strict=True)),
               (.014,.023,.006), apron_weight)
    for x, lean, length in ((.029,.016,.101),(.048,.025,.085)):
        utensil('ApronChopsticks', (x,pocket - .040), (x + lean,pocket + length), .0037)

    label = bib - .049
    rows = [[(x,y,front(x,y) + .003) for x in (-.041,0.,.041)]
            for y in (label, label + .032)]
    cloth.loft('ApronPatch', rows, weight)
    lettering(cloth, BITE, 'ApronInk', -.036, label + .006, .016,
              lambda x, y: front(x,y) + .004, weight)
    return cloth
