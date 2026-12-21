"""Shared sets and helpers for El Valle de Wini 3D stories."""
import math
import tl

SIZES = {'v': (720, 1280), 'h': (960, 540)}
FLOWER_COLS = [(1, .55, .7), (1, 1, 1), (1, .9, .35)]


def scene(env='day', aspect='h'):
    W, H = SIZES[aspect]
    return tl.Scene(env, W, H)


def meadow(s, variant=0, flowers=True, house=True, clouds=True):
    trees = [(-4.5, -6, 0), (4.8, -8, 1), (-1.5, -12, 2), (6.5, -13, 0), (-7, -11, 1), (2.5, -16, 2),
             (-9, -4, 2), (9, -5, 1)]
    if variant == 1:
        trees = [(-5.5, -5, 1), (5.5, -6, 0), (0.5, -13, 2), (-4, -14, 0), (8, -12, 2), (-8.5, -9, 2), (9.5, -2, 1)]
    if variant == 2:
        trees = [(-6, -7, 3), (5, -7, 3), (0, -14, 2), (-9, -12, 2), (8.5, -12, 3)]
    for (x, z, v) in trees:
        s.prop('tree', x=x, z=z, p1=v)
    if house:
        s.prop('house', x=3.8 if variant != 1 else -4.0, z=-3.8, rot=-0.5 if variant != 1 else 0.5)
    s.prop('bush', x=-3.6 if variant != 1 else 3.6, z=-2.6)
    if clouds:
        s.prop('cloud', x=-4, z=-26, y=9.5, scale=2.0)
        s.prop('cloud', x=5, z=-30, y=12, scale=2.4)
    if flowers:
        for k, (x, z) in enumerate([(-2.4, 2.0), (2.2, 2.6), (-1.0, 3.2), (1.2, 1.9), (-3.4, 0.6), (3.5, 0.9)]):
            s.prop('flower', x=x, z=z, col=FLOWER_COLS[k % 3])


def face(x0, z0, x1, z1, cheat=0.5):
    return math.atan2(x1 - x0, z1 - z0) * cheat


def cams(s, aspect, shots):
    """shots: list of (t, kind, h_args, v_args) kind 'cut' or 'move' (move also needs kind tween)."""
    for sh in shots:
        t = sh[0]
        kind = sh[1]
        args = sh[2] if aspect == 'h' else sh[3]
        if args is None:
            continue
        if kind == 'cut':
            s.shot(t, *args)
        else:
            t1 = sh[4]
            s.move(t, t1, *args)


class BallPath:
    """piecewise parabolic arcs between landing points: keys = [(t, x, z, h_to_next)]"""

    def __init__(self, keys, radius=0.27, y_extra=None):
        self.keys = keys
        self.r = radius
        self.y_extra = y_extra or {}

    def at(self, t):
        ks = self.keys
        if t <= ks[0][0]:
            k = ks[0]
            return k[1], k[2], tl.ground_h(k[1], k[2]) + self.y_extra.get(0, 0.0), 0.0
        for i in range(len(ks) - 1):
            t0, x0, z0, hh = ks[i]
            t1, x1, z1, _ = ks[i + 1]
            if t0 <= t < t1:
                u = (t - t0) / (t1 - t0)
                x = x0 + (x1 - x0) * u
                z = z0 + (z1 - z0) * u
                y0 = tl.ground_h(x0, z0) + self.y_extra.get(i, 0.0)
                y1 = tl.ground_h(x1, z1) + self.y_extra.get(i + 1, 0.0)
                y = y0 + (y1 - y0) * u + hh * 4 * u * (1 - u)
                dist = math.hypot(x1 - x0, z1 - z0)
                return x, z, y, dist * u
        k = ks[-1]
        return k[1], k[2], tl.ground_h(k[1], k[2]) + self.y_extra.get(len(ks) - 1, 0.0), 0.0

    def attach(self, prop):
        acc = [0.0]
        def f(t):
            x, z, y, d = self.at(t)
            return {}
        prop.dyn = True
        path = self
        orig_state = prop.state
        def state(t):
            st = orig_state(t)
            x, z, y, d = path.at(t)
            st['x'], st['z'], st['y'] = x, z, y
            st['p1'] = t * 6.0
            return st
        prop.state = state
        return prop


def splash(s, t0, x, z, n=10, col=(0.5, 0.75, 1.0), seed=1, scale=1.0, kind='drop'):
    import random
    rnd = random.Random(seed)
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        sp = rnd.uniform(0.8, 1.8) * scale
        vy = rnd.uniform(2.5, 4.0) * scale
        p = s.prop(kind, x=x, z=z, y=tl.ground_h(x, z), scale=rnd.uniform(0.8, 1.4) * scale * (1.6 if kind == 'flake' else 1.0), col=col)
        p.base['visible'] = 0.0
        p.set(t0, visible=1.0)
        p.set(t0 + 0.9, visible=0.0)
        g = tl.ground_h(x, z)
        def st(t, a=a, sp=sp, vy=vy, p=p, orig=p.state):
            s0 = orig(t)
            u = max(0.0, t - t0)
            s0['x'] = x + math.cos(a) * sp * u
            s0['z'] = z + math.sin(a) * sp * u
            s0['y'] = g + max(0.0, vy * u - 4.9 * u * u)
            return s0
        p.state = st


def confetti(s, t0, x, z, y=2.5, n=16, seed=2, dur=1.9):
    import random
    rnd = random.Random(seed)
    cols = [(1, .4, .5), (1, .85, .2), (.4, .7, 1), (.5, .9, .4), (.9, .5, 1), (1, .6, .2)]
    for k in range(n):
        dx, dz = rnd.uniform(-2.2, 2.2), rnd.uniform(-1.2, 1.2)
        vy = rnd.uniform(1.0, 2.0)
        c = s.prop('confetti', x=x, z=z, y=y, scale=1.2, col=cols[k % len(cols)])
        c.base['visible'] = 0.0
        c.set(t0, visible=1.0)
        c.set(t0 + dur, visible=0.0)
        def st(t, dx=dx, dz=dz, vy=vy, k=k, orig=c.state):
            s0 = orig(t)
            u = max(0.0, t - t0)
            s0['x'] = x + dx * (1 - math.exp(-u * 2.5))
            s0['z'] = z + dz * (1 - math.exp(-u * 2.5))
            s0['y'] = y + vy * u - 1.2 * u * u + 0.05 * math.sin(u * 9 + k)
            s0['p1'] = u * 8 + k
            s0['rot'] = u * 3 + k
            return s0
        c.state = st


def follow(prop, actor, off=(0.0, 1.0, 0.5)):
    """keep a prop at an offset in the actor's local frame (x right, y up, z forward)."""
    prop.dyn = True
    orig = prop.state
    def st(t):
        s0 = orig(t)
        a = actor.state(t)
        r, sc = a['rot'], a['scale']
        ox, oy, oz = off
        wx = (math.cos(r) * ox + math.sin(r) * oz) * sc
        wz = (-math.sin(r) * ox + math.cos(r) * oz) * sc
        s0['x'] = a['x'] + wx
        s0['z'] = a['z'] + wz
        s0['y'] = tl.ground_h(a['x'], a['z']) + (a['hop'] + oy) * sc
        return s0
    prop.state = st
    return prop


def rain(s, actor, t0, t1, n=14, seed=5, spread=0.8, top=0.9, fall=2.6, kind='drop', col=(0.5, 0.7, 1.0)):
    import random
    rnd = random.Random(seed)
    for k in range(n):
        ox, oz = rnd.uniform(-spread, spread), rnd.uniform(-spread * 0.6, spread * 0.6)
        ph = rnd.random()
        d = s.prop(kind, scale=1.0 if kind == 'drop' else 1.5, col=col)
        d.base['visible'] = 0.0
        d.set(t0 + ph * 0.6, visible=1.0)
        d.set(t1, visible=0.0)
        orig = d.state
        def st(t, ox=ox, oz=oz, ph=ph, orig=orig):
            s0 = orig(t)
            a = actor.state(t)
            g = tl.ground_h(a['x'], a['z'])
            base_y = g + (a['hop'] + top) * a['scale']
            u = ((t * 1.6 + ph) % 1.0)
            s0['x'] = a['x'] + ox
            s0['z'] = a['z'] + oz
            s0['y'] = base_y - u * (base_y - g)
            return s0
        d.state = st


def hearts(s, t0, x, z, n=5, seed=7, y=1.5, dur=3.0):
    import random
    rnd = random.Random(seed)
    for k in range(n):
        dx, dz = rnd.uniform(-1.5, 1.5), rnd.uniform(-0.8, 0.8)
        h = s.prop('heart', x=x + dx, z=z + dz, y=y, scale=rnd.uniform(0.6, 0.9), col=(1.0, 0.4, 0.55))
        h.base['visible'] = 0.0
        ts = t0 + k * 0.25
        h.set(ts, visible=1.0)
        h.set(ts + dur, visible=0.0)
        h.add(lambda t, ts=ts, k=k: {'y': max(0.0, t - ts) * 0.9, 'rot': 0.4 * math.sin(t * 3 + k)})
