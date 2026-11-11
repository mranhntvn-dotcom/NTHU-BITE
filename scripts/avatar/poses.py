"""Shared poses as target directions, solved per body.

A key frame names world-space directions for limb bones (figure's left; the right side mirrors x).
Each body's rest directions differ (the boy and girl stand in slightly different A-poses), so the
rotations are computed per body and both end in the same pose.
"""
import math

from geom import norm, q_axis, q_between, q_inv, q_mul, q_rotate, sub

# bone -> the child joint that defines its rest direction
CHILD = {'upper_arm_': 'lower_arm_', 'lower_arm_': 'hand_', 'upper_leg_': 'lower_leg_', 'lower_leg_': 'foot_'}
PARENT_BONE = {'lower_arm_': 'upper_arm_', 'lower_leg_': 'upper_leg_'}

REST_ARMS = {'upper_arm_': (.30, -1., .03), 'lower_arm_': (.20, -1., .12)}          # relaxed at the sides
# Standing keeps each mesh's own leg stance: both bases already stand flat on y = 0, and straightening
# the boy's slightly swept-back thigh would push his feet 7 mm through the floor.
STAND_LEGS = {}


def mirror(d, side):
    return (d[0] * side, d[1], d[2])


def solve(body, frame):
    """frame: {'L': {bone: dir}, 'R': {bone: dir}} -> {joint name: local quaternion}."""
    out = {}
    for sfx, side in (('L', 1), ('R', -1)):
        globals_ = {}
        for bone in ('upper_arm_', 'lower_arm_', 'upper_leg_', 'lower_leg_'):
            target = frame[sfx].get(bone)
            parent = PARENT_BONE.get(bone)
            g_parent = globals_.get(parent, (0., 0., 0., 1.))
            if target is None:
                globals_[bone] = g_parent
                out[bone + sfx] = (0., 0., 0., 1.)
                continue
            rest = norm(sub(body.pos[CHILD[bone] + sfx], body.pos[bone + sfx]))
            carried = q_rotate(g_parent, rest)
            g = q_mul(q_between(carried, mirror(target, side)), g_parent)
            globals_[bone] = g
            out[bone + sfx] = q_mul(q_inv(g_parent), g)
    return out


def both(arms=None, legs=None, right=None, left=None):
    """Build a frame: same limbs on both sides unless a side overrides them."""
    frame = {'L': {}, 'R': {}}
    for sfx in ('L', 'R'):
        frame[sfx].update(arms or REST_ARMS)
        frame[sfx].update(STAND_LEGS if legs is None else legs)
    frame['R'].update(right or {})
    frame['L'].update(left or {})
    return frame


def clips(body):
    """[(name, times, {joint: [quat per key]}, {joint: [translation per key]})]"""
    hips = body.pos['hips']
    chest_local = sub(body.pos['chest'], body.pos['spine'])
    tilt = lambda a: q_axis((0., 0., 1.), a)
    nod = lambda a: q_axis((1., 0., 0.), a)

    def clip(name, times, frames, extra_rot=None, translations=None):
        solved = [solve(body, f) for f in frames]
        rot = {joint: [s[joint] for s in solved] for joint in solved[0]}
        rot.update(extra_rot or {})
        return name, times, rot, translations or {}

    idle = clip('Idle', [0., 1., 2., 3., 4.], [both()] * 5,
                {'head': [tilt(a) for a in (0., .025, 0., -.025, 0.)]},
                {'chest': [(chest_local[0], chest_local[1] + d, chest_local[2]) for d in (0., .0025, 0., -.001, 0.)]})

    wave_a = {'upper_arm_': (.72, .66, .14), 'lower_arm_': (.22, 1., .18)}
    wave_b = {'upper_arm_': (.72, .66, .14), 'lower_arm_': (.88, .62, .18)}
    wave = clip('Wave', [0., .4, .8, 1.2, 1.6], [both(right=w) for w in (wave_a, wave_b, wave_a, wave_b, wave_a)],
                {'head': [tilt(a) for a in (-.05, -.09, -.05, -.09, -.05)]})

    # Wide V: the big head leaves no room for arms straight up, so the hands stay outside the ears.
    up_a = {'upper_arm_': (.86, .50, .10), 'lower_arm_': (.62, .78, .12)}
    up_b = {'upper_arm_': (.90, .40, .10), 'lower_arm_': (.72, .68, .12)}
    cheer = clip('Cheer', [0., .5, 1., 1.5, 2.], [both(arms=a) for a in (up_a, up_b, up_a, up_b, up_a)],
                 {'head': [nod(a) for a in (-.06, -.10, -.06, -.10, -.06)]},
                 {'hips': [(hips[0], hips[1] + d, hips[2]) for d in (0., .012, 0., .012, 0.)]})

    sit_arms = {'upper_arm_': (.16, -.94, .22), 'lower_arm_': (-.10, -.50, .86)}
    sit_legs = {'upper_leg_': (.10, -.04, 1.), 'lower_leg_': (.02, -1., .04)}
    # Seated hips height: the knee must end at its standing height so the shin (kept vertical) puts the
    # feet on the floor. Measured per body, because the girl's legs are longer.
    hip_joint = body.pos['upper_leg_L']
    thigh = math.dist(hip_joint, body.pos['lower_leg_L'])
    drop = thigh * -norm(sit_legs['upper_leg_'])[1]
    seat = body.pos['lower_leg_L'][1] + drop - (hip_joint[1] - hips[1]) + .004
    sit = clip('Sit', [0., 2., 4.], [both(arms=sit_arms, legs=sit_legs)] * 3,
               {'head': [tilt(a) for a in (0., .02, 0.)]},
               {'hips': [(hips[0], seat, hips[2])] * 3})
    return [idle, wave, cheer, sit]
