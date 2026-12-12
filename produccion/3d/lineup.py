import tl, sys
def lineup(names, path):
    s = tl.Scene('day', 1280, 720)
    xs = [-4.4, -2.2, 0, 2.2, 4.4]
    for n, x in zip(names, xs):
        a = s.actor(n, x=x, z=0, rot=0)
        if n in ('nubi', 'chispa'): a.base['fly'] = 0.5 if n == 'nubi' else 0.6
    s.prop('tree', x=-6, z=-7, p1=0); s.prop('tree', x=5, z=-9, p1=1); s.prop('tree', x=0, z=-14, p1=2)
    s.prop('cloud', x=-6, z=-30, y=7.5, scale=2.2); s.prop('cloud', x=8, z=-34, y=9, scale=2.6)
    s.prop('flower', x=-3, z=2.5, col=(1, .55, .7)); s.prop('flower', x=3.2, z=2.2, col=(1, 1, 1))
    s.shot(0, (0, 2.2, 10.5), (0, 1.1, 0), 38)
    tl.still(s, 0.0, path)
lineup(['wini', 'nubi', 'pipa', 'avellana', 'musgo'], 'line1.png')
lineup(['chispa', 'lola', 'tito', 'pio', 'dino'], 'line2.png')
