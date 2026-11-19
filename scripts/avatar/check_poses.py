"""Numeric pose check: CPU-skin every key frame and report floor contact and hand-to-head clearance.

    .venv/bin/python scripts/avatar/check_poses.py

Fails (exit 1) when a foot goes below the floor, a standing/seated pose floats, or a hand enters the head.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from geom import add, q_mul, q_rotate, sub  # noqa: E402
from poses import clips  # noqa: E402
from rig import JOINT_NAMES, PARENTS, Body  # noqa: E402

FLOOR_TOL = .006        # metres below / above the floor allowed for planted feet


def pose_globals(body, rot, trans):
    """{joint: (quaternion, position)} in world space for one key frame."""
    out = {}
    for name in JOINT_NAMES:
        parent = PARENTS[name]
        local_t = trans.get(name) or sub(body.pos[name], body.pos[parent] if parent else (0., 0., 0.))
        local_r = rot.get(name, (0., 0., 0., 1.))
        if parent is None:
            out[name] = (local_r, local_t)
        else:
            pr, pp = out[parent]
            out[name] = (q_mul(pr, local_r), add(pp, q_rotate(pr, local_t)))
    return out


def skin_points(body, g, points):
    res = []
    for p in points:
        acc = [0., 0., 0.]
        for j, w in body.skin(p).items():
            r, t = g[JOINT_NAMES[j]]
            q = add(q_rotate(r, sub(p, body.pos[JOINT_NAMES[j]])), t)
            for i in range(3):
                acc[i] += q[i] * w
        res.append(tuple(acc))
    return res


def check(body):
    problems, report = [], []
    hand_pts = [i for i, p in enumerate(body.points) if p[1] > body.hand_low - .01 and body.arm_field(p) > 0
                and body.arm_s(p) > body.wrist_d]
    for name, times, rot, trans in clips(body):
        for k in range(len(times)):
            r = {j: v[k] for j, v in rot.items()}
            t = {j: v[k] for j, v in trans.items()}
            g = pose_globals(body, r, t)
            posed = skin_points(body, g, body.points)
            low = min(p[1] for p in posed)
            head_r, head_p = g['head']
            centre = add(q_rotate(head_r, sub(body.head_c, body.pos['head'])), head_p)
            clear = min(math.dist(posed[i], centre) for i in hand_pts) - body.head_r
            report.append(f'{body.name:4} {name:5} key {k}: lowest {low:+.3f} m, hand-head clearance {clear:+.3f} m')
            if low < -FLOOR_TOL:
                problems.append(f'{body.name} {name} key {k}: below the floor by {-low:.3f} m')
            if name in ('Idle', 'Sit') and low > FLOOR_TOL:
                problems.append(f'{body.name} {name} key {k}: floats {low:.3f} m above the floor')
            if clear < .01:
                problems.append(f'{body.name} {name} key {k}: a hand is {clear:+.3f} m from the head surface')
    return problems, report


def main():
    problems = []
    for name in ('boy', 'girl'):
        p, report = check(Body(name))
        print('\n'.join(report))
        problems += p
    if problems:
        print('\nFAIL\n  ' + '\n  '.join(problems))
        sys.exit(1)
    print('\nOK: all poses keep the feet on the floor and the hands clear of the head')


if __name__ == '__main__':
    main()
