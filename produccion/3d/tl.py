"""Timeline library for the El Valle de Wini 3D renderer (r3d.c).

Scene -> per-frame float records -> r3d -> raw frames -> ffmpeg.
"""
import math
import os
import struct
import subprocess
import hashlib
import numpy as np

MAXC, CF, MAXP, PF = 12, 24, 64, 12
FRAME = 26 + MAXC * CF + MAXP * PF
HERE = os.path.dirname(os.path.abspath(__file__))
R3D = os.environ.get('R3D_BIN', 'r3d2')

TYPES = {'wini': 0, 'nubi': 1, 'pipa': 2, 'avellana': 3, 'musgo': 4, 'chispa': 5,
         'lola': 6, 'tito': 7, 'pio': 8, 'dino': 9}
# default resting arm elevation (deg) per type
ARMS = {'wini': (55, -33), 'nubi': (-20, -20), 'avellana': (-50, -50), 'lola': (-55, -55),
        'tito': (-30, -30), 'pio': (-60, -60), 'dino': (-50, -50)}
PROPS = {'egg': 0, 'ball': 1, 'apple': 2, 'balloon': 3, 'gift': 4, 'star': 5, 'house': 6, 'tree': 7,
         'cloud': 8, 'flower': 9, 'rock': 10, 'mushroom': 11, 'puddle': 12, 'rainbow': 13, 'cake': 14,
         'nut': 15, 'bush': 16, 'note': 17, 'carrot': 18, 'moon': 19, 'snowman': 20, 'heart': 21,
         'drop': 22, 'confetti': 23, 'flake': 24, 'leaf': 25, 'bubble': 26, 'castle': 27, 'wave': 28, 'moonref': 29, 'kite': 30, 'dot': 31, 'pine': 32, 'blanket': 33, 'boat': 34, 'bell': 35, 'cookie': 36, 'drum': 37, 'block': 38, 'umbrella': 39, 'map': 40, 'chest': 41, 'brush': 42, 'hat': 43}

ENVS = {
    'day': dict(sun=(-0.55, 0.85, 0.65), skyt=(0.22, 0.52, 0.95), skyh=(0.72, 0.87, 0.99),
                sunc=(1.55, 1.40, 1.18), amb=1.0, fog=0.00035, ground=0),
    'morning': dict(sun=(0.6, 0.6, 0.7), skyt=(0.40, 0.65, 0.95), skyh=(0.95, 0.90, 0.85),
                    sunc=(1.6, 1.35, 1.05), amb=0.95, fog=0.0004, ground=0),
    'sunset': dict(sun=(-0.75, 0.35, 0.55), skyt=(0.38, 0.45, 0.78), skyh=(1.0, 0.70, 0.48),
                   sunc=(1.75, 1.05, 0.62), amb=0.85, fog=0.0004, ground=0),
    'night': dict(sun=(-0.4, 0.8, 0.55), skyt=(0.04, 0.06, 0.17), skyh=(0.14, 0.18, 0.36),
                  sunc=(0.26, 0.32, 0.55), amb=2.2, fog=0.0004, ground=0),
    'snow': dict(sun=(-0.5, 0.75, 0.65), skyt=(0.45, 0.62, 0.90), skyh=(0.88, 0.92, 0.98),
                 sunc=(1.45, 1.40, 1.32), amb=1.0, fog=0.0004, ground=1),
    'cloudy': dict(sun=(-0.5, 0.8, 0.6), skyt=(0.55, 0.62, 0.72), skyh=(0.80, 0.83, 0.88),
                   sunc=(0.75, 0.75, 0.78), amb=1.15, fog=0.0005, ground=0),
    'beach': dict(sun=(-0.5, 0.85, 0.6), skyt=(0.25, 0.60, 0.98), skyh=(0.80, 0.93, 1.0),
                  sunc=(1.6, 1.45, 1.2), amb=1.0, fog=0.0003, ground=2),
}


def ground_h(x, z):
    r = math.hypot(x, z)
    a = math.atan2(z, x)
    def smst(e0, e1, v):
        t = min(max((v - e0) / (e1 - e0), 0.0), 1.0)
        return t * t * (3 - 2 * t)
    return (0.16 * math.sin(0.35 * x) * math.cos(0.3 * z + 0.5)
            + smst(9.0, 26.0, r) * (1.5 + 1.1 * math.sin(3.0 * a + 0.7) + 0.5 * math.sin(7.0 * a)))


def ease(u, kind='io'):
    u = min(max(u, 0.0), 1.0)
    if kind == 'lin':
        return u
    if kind == 'in':
        return u * u
    if kind == 'out':
        return 1 - (1 - u) ** 2
    if kind == 'back':
        s = 1.7
        u -= 1
        return u * u * ((s + 1) * u + s) + 1
    return u * u * (3 - 2 * u)


def win(t, t0, t1, fade=0.2):
    """1 inside [t0,t1] with smooth edges."""
    if t < t0 - fade or t > t1 + fade:
        return 0.0
    a = ease((t - (t0 - fade)) / fade) if fade > 0 else 1.0
    b = ease(((t1 + fade) - t) / fade) if fade > 0 else 1.0
    return min(a, b)


class Track:
    """Keyframed scalar: list of (t, value, ease) - value holds from last key."""

    def __init__(self, v0):
        self.keys = [(-1e9, v0, 'io')]

    def key(self, t, v, kind='io'):
        self.keys.append((t, v, kind))
        self.keys.sort(key=lambda k: k[0])

    def __call__(self, t):
        ks = self.keys
        prev = ks[0]
        for k in ks[1:]:
            if t < k[0]:
                # interpolate from prev to k over [prev.t, k.t] only if k has a 'from' time
                return prev[1]
            prev = k
        return prev[1]


class Move:
    """Tween of several values from t0 to t1."""

    def __init__(self, t0, t1, vals, kind='io'):
        self.t0, self.t1, self.vals, self.kind = t0, t1, vals, kind


class Actor:
    def __init__(self, kind, x=0.0, z=0.0, rot=0.0, scale=1.0, fly=0.0, name=None):
        self.kind = kind
        self.type = TYPES[kind]
        self.name = name or kind
        aL, aR = ARMS.get(kind, (-50, -50))
        self.base = dict(x=x, z=z, rot=rot, scale=scale, fly=fly, armL=aL, armR=aR, lookx=0.0, looky=0.0,
                         happy=0.0, mouth=0.0, ex2=0.0, tilt=0.0, sy=1.0, visible=1.0, y=0.0, sil=0.0, sad=0.0)
        self.moves = []   # list of Move (absolute target values)
        self.adds = []    # functions t -> dict of additive offsets
        self.blinks = []
        self.seed = hash(self.name) % 1000 / 100.0
        self.auto_blink = True
        self.bob = 0.0 if fly == 0 else 0.12

    # ---- low level ----
    def to(self, t0, t1, kind='io', **vals):
        self.moves.append(Move(t0, t1, vals, kind))
        return self

    def set(self, t, **vals):
        self.moves.append(Move(t, t, vals, 'lin'))
        return self

    def add(self, fn):
        self.adds.append(fn)
        return self

    def value(self, t, name):
        v = self.base[name]
        for m in self.moves:
            if name not in m.vals:
                continue
            if t >= m.t1:
                v = m.vals[name]
            elif t > m.t0:
                u = ease((t - m.t0) / (m.t1 - m.t0), m.kind)
                v = v + (m.vals[name] - v) * u
        return v

    # ---- actions ----
    def walk(self, t0, t1, x, z, face=True, speed=9.0):
        if face:
            x0, z0 = self.value(t0, 'x'), self.value(t0, 'z')
            ang = math.atan2(x - x0, z - z0)
            self.to(t0, t0 + 0.25, rot=ang)
        self.to(t0, t1, 'io', x=x, z=z)
        def f(t, t0=t0, t1=t1, speed=speed):
            if t < t0 or t > t1:
                return {}
            w = win(t, t0, t1, 0.15)
            ph = (t - t0) * speed
            return {'walk': ph if w > 0.01 else 0.0, 'hop': abs(math.sin(ph)) * 0.06 * w,
                    'tilt': math.sin(ph) * 0.06 * w}
        return self.add(f)

    def face(self, t, ang, dur=0.3):
        return self.to(t, t + dur, rot=ang)

    def hop(self, t0, x=None, z=None, height=0.6, dur=0.45, face=False):
        """single hop; anticipation squash before t0, landing squash after."""
        if x is not None:
            if face:
                x0, z0 = self.value(t0, 'x'), self.value(t0, 'z')
                self.to(t0 - 0.15, t0, rot=math.atan2(x - x0, z - z0))
            self.to(t0, t0 + dur, 'io', x=x, z=z)
        def f(t, t0=t0, dur=dur, height=height):
            u = t - t0
            if u < -0.14 or u > dur + 0.5:
                return {}
            if u < 0:
                k = (u + 0.14) / 0.14
                return {'sy': -0.15 * math.sin(k * 1.5708)}
            if u < dur:
                k = u / dur
                return {'hop': height * 4 * k * (1 - k), 'sy': 0.12 * math.sin(math.pi * k) - 0.15 * (1 - k) ** 6,
                        'air': math.sin(math.pi * k)}
            v = u - dur
            return {'sy': -0.2 * math.exp(-v * 10) * math.cos(v * 24), 'land': v}
        return self.add(f)

    def hops(self, t0, pts, gap=0.75, height=0.55, dur=0.42):
        t = t0
        for (x, z) in pts:
            self.hop(t, x, z, height, dur, face=True)
            t += gap
        return t

    def jump_joy(self, t0, height=0.9):
        self.hop(t0, height=height, dur=0.55)
        def f(t, t0=t0):
            w = win(t, t0 - 0.1, t0 + 0.6, 0.1)
            return {'armL': 70 * w, 'armR': 100 * w, 'happy': 0.8 * w, 'mouth': 0.7 * w}
        return self.add(f)

    def wave(self, t0, t1, arm='L', rate=2.2):
        def f(t, t0=t0, t1=t1, arm=arm):
            w = win(t, t0, t1, 0.25)
            if w <= 0:
                return {}
            a = (85 + 28 * math.sin((t - t0) * 2 * math.pi * rate)) * w
            base = self.base['armL' if arm == 'L' else 'armR']
            return {('armL' if arm == 'L' else 'armR'): (a - base * w)}
        return self.add(f)

    def talk(self, t0, t1, rate=7.0, amt=0.7):
        def f(t, t0=t0, t1=t1):
            if t < t0 or t > t1:
                return {}
            w = win(t, t0, t1, 0.08)
            m = abs(math.sin((t - t0) * rate)) * (0.6 + 0.4 * math.sin((t - t0) * 2.3 + 1)) * amt * w
            return {'mouth': m, 'hop': 0.02 * math.sin((t - t0) * rate * 2) * w}
        return self.add(f)

    def express(self, t0, t1, fade=0.25, **vals):
        """temporary additive expression, e.g. happy=1, mouth=0.6, ex2=1 (sad/grey)."""
        def f(t, t0=t0, t1=t1, vals=vals):
            w = win(t, t0, t1, fade)
            return {k: v * w for k, v in vals.items()} if w > 0 else {}
        return self.add(f)

    def look(self, t0, t1, x=0.0, y=0.0):
        return self.express(t0, t1, 0.15, lookx=x, looky=y)

    def dance(self, t0, t1, bpm=120, style=0):
        def f(t, t0=t0, t1=t1, bpm=bpm, style=style):
            w = win(t, t0, t1, 0.3)
            if w <= 0:
                return {}
            b = (t - t0) * bpm / 60.0
            ph = b * math.pi
            if style == 0:   # bounce + arms up/down alternating
                return {'hop': abs(math.sin(ph)) * 0.25 * w, 'sy': -0.08 * math.cos(2 * ph) * w,
                        'armL': (60 * math.sin(ph)) * w + 30 * w, 'armR': (60 * math.sin(ph + math.pi)) * w + 30 * w,
                        'tilt': 0.12 * math.sin(ph) * w, 'happy': 0.6 * w, 'mouth': 0.4 * w}
            if style == 1:   # side sway + spin every 4 beats
                spin = (2 * math.pi * ease((b % 8 - 6) / 2)) if b % 8 > 6 else 0
                return {'tilt': 0.22 * math.sin(ph) * w, 'rotadd': spin * w, 'armL': 80 * w, 'armR': 80 * w,
                        'hop': abs(math.sin(ph)) * 0.12 * w, 'happy': 0.6 * w, 'mouth': 0.5 * w}
            # style 2: jumping jacks
            return {'hop': abs(math.sin(ph)) * 0.45 * w, 'armL': (40 + 60 * abs(math.sin(ph))) * w,
                    'armR': (40 + 60 * abs(math.sin(ph))) * w, 'sy': 0.06 * math.sin(2 * ph) * w,
                    'happy': 0.5 * w, 'mouth': 0.6 * w}
        return self.add(f)

    def spin(self, t0, dur=0.8, turns=1):
        def f(t, t0=t0, dur=dur):
            if t < t0:
                return {}
            return {'rotadd': 2 * math.pi * turns * ease((t - t0) / dur)}
        return self.add(f)

    def shake(self, t0, t1, amt=0.15):
        def f(t, t0=t0, t1=t1):
            w = win(t, t0, t1, 0.1)
            return {'tilt': amt * math.sin(t * 40) * w} if w > 0 else {}
        return self.add(f)

    def sleep(self, t0, t1):
        def f(t, t0=t0, t1=t1):
            w = win(t, t0, t1, 0.6)
            return {'blink': w, 'sy': -0.03 * math.sin(t * 2.2) * w, 'tilt': 0.08 * w} if w > 0 else {}
        return self.add(f)

    def blink_at(self, *ts):
        self.blinks.extend(ts)
        return self

    # ---- evaluate ----
    def state(self, t):
        names = ['x', 'z', 'rot', 'scale', 'fly', 'armL', 'armR', 'lookx', 'looky', 'happy', 'mouth', 'ex2',
                 'tilt', 'sy', 'visible', 'y', 'sil', 'sad']
        s = {n: self.value(t, n) for n in names}
        acc = {}
        for fn in self.adds:
            for k, v in fn(t).items():
                if k == 'land':
                    acc['land'] = min(acc.get('land', 99), v)
                elif k == 'walk':
                    acc['walk'] = v
                else:
                    acc[k] = acc.get(k, 0.0) + v
        blink = 0.0
        if self.auto_blink:
            period = 3.1 + (self.seed % 1.3)
            u = (t + self.seed) % period
            if u < 0.15:
                blink = math.sin(math.pi * u / 0.15)
        for b in self.blinks:
            if b <= t < b + 0.15:
                blink = max(blink, math.sin(math.pi * (t - b) / 0.15))
        blink = min(1.0, blink + acc.get('blink', 0.0))
        wob = 0.03 * math.sin(t * 3 + self.seed)
        if 'land' in acc:
            v = acc['land']
            wob += 0.13 * math.sin(v * 17) * math.exp(-v * 4.5)
        air = acc.get('air', 0.0)
        hop = acc.get('hop', 0.0) + s['fly'] + self.bob * math.sin(t * 2.0 + self.seed) + s['y']
        rec = dict(type=self.type, x=s['x'] + acc.get('dx', 0.0), z=s['z'] + acc.get('dz', 0.0), rot=s['rot'] + acc.get('rotadd', 0.0), scale=s['scale'],
                   hop=hop, sy=max(0.5, s['sy'] + acc.get('sy', 0.0)),
                   armL=s['armL'] + acc.get('armL', 0.0) + 40 * air, armR=s['armR'] + acc.get('armR', 0.0) + 40 * air,
                   blink=blink, mouth=min(1.0, max(0.0, s['mouth'] + acc.get('mouth', 0.0))),
                   happy=min(1.0, s['happy'] + acc.get('happy', 0.0)), lookx=s['lookx'] + acc.get('lookx', 0.0),
                   looky=s['looky'] + acc.get('looky', 0.0), wob=wob + acc.get('wob', 0.0), walk=acc.get('walk', 0.0),
                   ex1=acc.get('ex1', 0.0) + (t * 9.0 if self.kind in ('chispa',) else 0.0) +
                       (math.sin(t * 2.5 + self.seed) if self.kind in ('avellana', 'dino') else 0.0),
                   ex2=s['ex2'] + acc.get('ex2', 0.0), tilt=s['tilt'] + acc.get('tilt', 0.0), visible=s['visible'],
                   sil=s['sil'], sad=min(1.0, s['sad'] + acc.get('sad', 0.0)))
        if self.kind == 'chispa':
            rec['ex2'] += 0.3 + 0.3 * math.sin(t * 4)
        return rec


class PropT:
    def __init__(self, kind, x=0.0, z=0.0, y=None, rot=0.0, scale=1.0, p1=0.0, p2=0.0, col=(1, 0.4, 0.4), dyn=False):
        self.kind = kind
        self.base = dict(x=x, z=z, y=y, rot=rot, scale=scale, p1=p1, p2=p2, visible=1.0)
        self.col = col
        self.dyn = dyn
        self.moves = []
        self.adds = []

    def to(self, t0, t1, kind='io', **vals):
        self.dyn = True
        self.moves.append(Move(t0, t1, vals, kind))
        return self

    def set(self, t, **vals):
        self.dyn = True
        self.moves.append(Move(t, t, vals, 'lin'))
        return self

    def add(self, fn):
        self.dyn = True
        self.adds.append(fn)
        return self

    def value(self, t, name):
        v = self.base[name]
        for m in self.moves:
            if name not in m.vals:
                continue
            if t >= m.t1:
                v = m.vals[name]
            elif t > m.t0:
                u = ease((t - m.t0) / (m.t1 - m.t0), m.kind)
                v0 = v if v is not None else ground_h(self.value(t, 'x'), self.value(t, 'z'))
                v = v0 + (m.vals[name] - v0) * u
        return v

    def state(self, t):
        s = {n: self.value(t, n) for n in ['x', 'z', 'y', 'rot', 'scale', 'p1', 'p2', 'visible']}
        for fn in self.adds:
            for k, v in fn(t).items():
                if k == 'y' and s['y'] is None:
                    s['y'] = ground_h(s['x'], s['z'])
                s[k] = (s[k] or 0.0) + v
        if s['y'] is None:
            s['y'] = ground_h(s['x'], s['z'])
        return s


class Scene:
    def __init__(self, env='day', W=1280, H=720):
        self.env = dict(ENVS[env]) if isinstance(env, str) else env
        self.env_name = env
        self.W, self.H = W, H
        self.actors = []
        self.props = []
        self.cam = []   # list of (t0, t1, pos0, tgt0, pos1, tgt1, fov0, fov1, kind)
        self.cam_static = ((0, 2, 8), (0, 1.2, 0), 40.0)
        self.envs = []  # (t, envdict) switches

    def actor(self, *a, **k):
        x = Actor(*a, **k)
        self.actors.append(x)
        return x

    def prop(self, *a, **k):
        p = PropT(*a, **k)
        self.props.append(p)
        return p

    def shot(self, t, pos, tgt, fov=40.0):
        """hard cut to a static camera at time t"""
        self.cam.append((t, t, pos, tgt, pos, tgt, fov, fov, 'cut'))

    def move(self, t0, t1, pos, tgt, fov=None, kind='io'):
        p0, g0, f0 = self.cam_at(t0)
        self.cam.append((t0, t1, p0, g0, pos, tgt, f0, fov if fov else f0, kind))

    def cam_at(self, t):
        pos, tgt, fov = self.cam_static
        for (t0, t1, p0, g0, p1, g1, f0, f1, kind) in sorted(self.cam, key=lambda c: c[0]):
            if t < t0:
                break
            if t >= t1:
                pos, tgt, fov = p1, g1, f1
            else:
                u = ease((t - t0) / (t1 - t0), kind)
                pos = tuple(a + (b - a) * u for a, b in zip(p0, p1))
                tgt = tuple(a + (b - a) * u for a, b in zip(g0, g1))
                fov = f0 + (f1 - f0) * u
        return pos, tgt, fov

    def env_at(self, t):
        e = self.env
        for (t0, ee) in self.envs:
            if t >= t0:
                e = ee
        return e

    def frame(self, t, dt):
        F = np.zeros(FRAME, np.float32)
        pos, tgt, fov = self.cam_at(t)
        F[0:3] = pos
        F[3:6] = tgt
        F[6] = fov
        e = self.env_at(t)
        F[8:11] = e['sun']
        F[11:14] = e['skyt']
        F[14:17] = e['skyh']
        F[17:20] = e['sunc']
        F[20] = e['amb']
        F[21] = e['fog']
        F[22] = e['ground']
        # static props (+ cache key)
        statics = [p for p in self.props if not p.dyn]
        dyns = [p for p in self.props if p.dyn]
        plist = statics + dyns
        sig = []
        nP = 0
        for p in plist:
            s = p.state(t)
            if s['visible'] < 0.5:
                continue
            if nP >= MAXP:
                break
            o = 26 + MAXC * CF + nP * PF
            F[o:o + PF] = [PROPS[p.kind], s['x'], s['y'], s['z'], s['rot'], s['scale'], s['p1'], s['p2'],
                           p.col[0], p.col[1], p.col[2], 1.0 if p.dyn else 0.0]
            if not p.dyn:
                sig.append(tuple(np.round(F[o:o + PF], 4)))
            nP += 1
        nC = 0
        for a in self.actors:
            s = a.state(t)
            if s['visible'] < 0.5:
                continue
            o = 26 + nC * CF
            y = ground_h(s['x'], s['z'])
            F[o:o + 22] = [s['type'], s['x'], y, s['z'], s['rot'], s['scale'], s['hop'], s['sy'], s['armL'], s['armR'],
                           s['blink'], s['mouth'], s['happy'], s['lookx'], s['looky'], s['wob'], s['walk'], s['ex1'],
                           s['ex2'], s['tilt'], s['sil'], s['sad']]
            nC += 1
            if nC >= MAXC:
                break
        F[24] = nC
        F[25] = nP
        # cache key: static camera + env + static props
        p_prev = self.cam_at(t - dt)
        p_next = self.cam_at(t + dt)
        cur = (pos, tgt, fov)
        if p_prev != cur and p_next != cur:
            F[23] = -1
        else:
            h = hashlib.md5(repr((np.round(F[0:23], 4).tolist(), sig)).encode()).hexdigest()
            F[23] = int(h[:6], 16)
        return F

    def write(self, path, duration, fps):
        n = int(round(duration * fps))
        with open(path, 'wb') as f:
            f.write(struct.pack('<5i', self.W, self.H, n, MAXC, MAXP))
            for i in range(n):
                f.write(self.frame(i / fps, 1.0 / fps).tobytes())
        return n


def render(scene_bin, out_mp4, fps_in, f0=0, f1=None, fps_out=30, upscale=None, crf=18):
    """render frames [f0,f1) of a written scene to an mp4 (temp name, renamed on success)."""
    with open(scene_bin, 'rb') as f:
        W, H, n = struct.unpack('<3i', f.read(12))
    if f1 is None:
        f1 = n
    vf = []
    if upscale:
        vf = ['-vf', f'scale={upscale[0]}:{upscale[1]}:flags=lanczos']
    tmp = out_mp4[:-4] + '.part.mp4'
    r = subprocess.Popen([os.path.join(HERE, R3D), scene_bin, str(f0), str(f1)], stdout=subprocess.PIPE)
    ff = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                         '-r', str(fps_in), '-i', '-', *vf, '-c:v', 'libx264', '-crf', str(crf), '-preset', 'veryfast',
                         '-pix_fmt', 'yuv420p', '-r', str(fps_out), tmp], stdin=r.stdout)
    r.wait()
    if ff.returncode == 0 and r.returncode == 0:
        os.replace(tmp, out_mp4)
        return True
    return False


def still(scene, t, path, W=None, H=None):
    W0, H0 = scene.W, scene.H
    if W:
        scene.W, scene.H = W, H
    tmpbin = path + '.bin'
    with open(tmpbin, 'wb') as f:
        f.write(struct.pack('<5i', scene.W, scene.H, 1, MAXC, MAXP))
        f.write(scene.frame(t, 1 / 30).tobytes())
    raw = subprocess.run([os.path.join(HERE, R3D), tmpbin, '0', '1'], capture_output=True).stdout
    img = np.frombuffer(raw, np.uint8).reshape(scene.H, scene.W, 3)
    import cv2
    cv2.imwrite(path, img[:, :, ::-1])
    os.remove(tmpbin)
    scene.W, scene.H = W0, H0
    return path
