import tl, time, subprocess, struct, os
s = tl.Scene('day', 960, 540)
xs = [-4.4, -2.2, 0, 2.2, 4.4]
for n, x in zip(['wini','lola','tito','pio','dino'], xs):
    a = s.actor(n, x=x, z=0); a.dance(0, 10, style=0)
s.prop('tree', x=-6, z=-7, p1=0); s.prop('tree', x=5, z=-9, p1=1); s.prop('tree', x=0, z=-14, p1=2)
s.prop('cloud', x=-6, z=-30, y=7.5, scale=2.2); s.prop('cloud', x=8, z=-34, y=9, scale=2.6)
s.prop('flower', x=-3, z=2.5, col=(1, .55, .7)); s.prop('flower', x=3.2, z=2.2, col=(1, 1, 1))
s.prop('house', x=3.5, z=-4)
s.shot(0, (0, 2.2, 10.5), (0, 1.1, 0), 38)
n = s.write('bench.bin', 0.8, 15)
t0=time.time()
r=subprocess.run(['./r3d','bench.bin','0',str(n)],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
print(n,'frames',time.time()-t0,'s', r.stderr.decode().strip())
t0=time.time()
r=subprocess.run(['./r3d','bench.bin','0','1'],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,env=dict(os.environ,R3D_NOCACHE='1'))
print('1 full frame',time.time()-t0)
