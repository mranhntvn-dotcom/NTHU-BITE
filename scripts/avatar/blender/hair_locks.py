"""Sweep tapered lens sections along head-relative guide curves and bake them in Blender."""
from math import atan2, cos, pi, sin

import bpy
from geom import grid, lerp, merge, smoothstep
from hair import Kit, _catmull, _resample, shade_uv
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from rig import BONES


class Hair(Kit):
    def __init__(self, body, style):
        super().__init__(body, style)
        self.surfaces = []
        tris = list(zip(body.tris[::3], body.tris[1::3], body.tris[2::3], strict=True))
        head = [tri for tri in tris if min(body.points[i][1] for i in tri) > body.chin - .02]
        self.head_surface = BVHTree.FromPolygons(body.points, head, all_triangles=True)

    def clear(self, point, margin):
        p = Vector(super().clear(point, margin))
        if abs(p.x) > .12 and abs(p.y - self.ear_c[1]) < .09 and abs(p.z - self.ear_c[2]) < .09:
            # Preserve the lock's downward flow while clearing the ears, including their rear folds.
            sign = 1 if p.x > 0 else -1
            padding = ((0., 0.), (-.008, 0.), (.008, 0.), (0., -.006), (0., .006))
            for dy, dz in padding:
                origin = (sign * .32, p.y + dy, p.z + dz)
                hit, _, _, _ = self.head_surface.ray_cast(origin, (-sign, 0, 0), .21)
                if hit is not None and abs(hit.x) + margin > abs(p.x):
                    p.x = hit.x + sign * margin
        elif p.y > self.b.chin - .014:
            nearest, normal, _, _ = self.head_surface.find_nearest(p, .055)
            if nearest is not None:
                gap = (p - nearest).dot(normal)
                if gap < margin:
                    p += normal * (margin - gap)
        return tuple(p)

    def skin(self, point, drape):
        if not drape:
            return {BONES['head']: 1.}
        y = point[1]
        neck = self.b.neck_y
        head = smoothstep(neck - .038, neck + .074, y)
        upper = smoothstep(neck - .125, neck - .025, y)
        spine = 1 - smoothstep(self.b.armpit - .09, self.b.armpit + .04, y)
        return {BONES[bone]: weight for bone, weight in (
            ('head', head), ('neck', (1 - head) * upper),
            ('chest', (1 - head) * (1 - upper) * (1 - spine)),
            ('spine', (1 - head) * (1 - upper) * spine)) if weight > 0}

    def tone(self, point, dome=1., across=0.):
        x, y, z = point
        theta = atan2(x - self.C[0], z - self.C[2])
        height = (y - self.C[1]) / self.r
        # A shared ring follows the head, with a small bend across individual locks.
        ring = .69 + .075 * cos(theta) + .048 * sin(3 * theta) + .047 * across
        distance = height - ring
        shine = smoothstep(-.121, -.060, distance) * (1 - smoothstep(.061, .122, distance))
        root = smoothstep(.83, 1.2, height)
        ends = smoothstep(.52, -.95, height)
        lit = .765 - .22 * root - .11 * ends
        edge = smoothstep(-.28, .91, dome)
        return shade_uv(lerp(lit - .235 * (1 - edge), .998, shine * (.47 + .53 * edge)))

    def scalp(self, forehead, temple, nape, lift):
        line = self.scalp_line(forehead, temple, self.b.chin + nape)
        points, faces, _, _ = self.cap(line, off=.022, bulge=lift, rows=23, cols=80)
        points = [self.clear(p, .014) for p in points]
        self.surfaces.append((points, faces, [self.tone(p, .56) for p in points],
                              [self.skin(p, False) for p in points]))

    def mantle(self, guide):
        """Continuous draped underlayer, with a recessed inside face and closed hem."""
        columns = 33
        sections = []
        for col in range(columns):
            theta = lerp(1.46, 2 * pi - 1.46, col / (columns - 1))
            sections.append(_resample(_catmull(guide(theta)), 31))
        rings = []
        for row in zip(*sections, strict=True):
            inside = [(x * .96, y, z + .021) for x, y, z in reversed(row)]
            points = [self.clear(p, .014) for p in (*row, *inside)]
            rings.append([(p, self.skin(p, True)) for p in points])
        centers = [tuple((a + b) / 2 for a, b in zip(row[columns // 2][0],
                                                    row[-columns // 2][0], strict=True))
                   for row in rings]
        points, faces, _, weights = grid(rings, centers, cap_start=True, cap_end=True)
        self.surfaces.append((points, faces, [self.tone(p, .49) for p in points], weights))

    def lock(self, guide, width, depth, *, taper=.67, twist=.18, root=.87,
             drape=False, outward=None, rows=48, margin=.008, shade=True):
        """Transport the section along the guide, then roll it toward the tip."""
        centers = [Vector(self.clear(p, margin)) for p in _resample(_catmull(guide), rows + 1)]
        tangents = [(centers[min(i + 1, rows)] - centers[max(i - 1, 0)]).normalized()
                    for i in range(rows + 1)]
        middle = rows // 2
        radial = Vector(outward) if outward else centers[middle] - Vector(self.C)
        axes = [None] * rows
        tangent = tangents[middle]
        axes[middle] = (radial - tangent * radial.dot(tangent)).normalized()
        for start, stop, step in ((middle - 1, -1, -1), (middle + 1, rows, 1)):
            for i in range(start, stop, step):
                axes[i] = tangents[i - step].rotation_difference(tangents[i]) @ axes[i - step]

        sides = 12
        points, faces, uv, weights = [], [], [], []
        sections = zip(centers[:-1], tangents[:-1], axes, strict=True)
        for i, (center, tangent, normal) in enumerate(sections):
            s = i / rows
            across = normal.cross(tangent)
            roll = twist * s
            across, normal = (across * cos(roll) + normal * sin(roll),
                              normal * cos(roll) - across * sin(roll))
            crown = lerp(root, 1., smoothstep(0., .22, s))
            profile = crown * (1 - max(0., (s - taper) / (1 - taper)) ** 1.45) ** .71
            for j in range(sides + 1):
                a = 2 * pi * (j % sides) / sides
                x, dome = cos(a), sin(a)
                thickness = depth if dome >= 0 else depth * .62
                p = center + profile * (across * width * x + normal * thickness * dome)
                p = self.clear(p, margin)
                points.append(p)
                weights.append(self.skin(p, drape))
                uv.append(self.tone(p, dome, x) if shade else shade_uv(.52 + .30 * max(0, dome)))

        pitch = sides + 1
        for row in range(rows - 1):
            for j in range(sides):
                a = row * pitch + j
                faces.extend((a, a + 1, a + pitch, a + 1, a + pitch + 1, a + pitch))
        ends = ((centers[0], 0), (centers[-1], rows - 1))
        for i, (point, ring) in enumerate(ends):
            tip = len(points)
            points.append(tuple(point))
            uv.append(self.tone(point, .44))
            weights.append(self.skin(point, drape))
            for j in range(sides):
                a = ring * pitch + j
                faces.extend((tip, a, a + 1) if i else (tip, a + 1, a))
        self.surfaces.append((points, faces, uv, weights))

    def bake(self, name):
        points, indices, texcoords, weights = merge(self.surfaces)
        faces = list(zip(indices[::3], indices[1::3], indices[2::3], strict=True))
        mesh = bpy.data.meshes.new(name)
        try:
            mesh.from_pydata(points, [], faces, shade_flat=False)
            uv = mesh.uv_layers.new(name='Lock strips').uv
            uv.foreach_set('vector', [v for i in indices for v in texcoords[i]])
            if mesh.validate():
                raise ValueError(f'{name}: Blender corrected invalid hair topology')
            mesh.calc_loop_triangles()
            for loop in mesh.loops:
                texcoords[loop.vertex_index] = tuple(uv[loop.index].vector)
            return ([tuple(v.co) for v in mesh.vertices],
                    [i for tri in mesh.loop_triangles for i in tri.vertices], texcoords, weights)
        finally:
            bpy.data.meshes.remove(mesh)
