import tl, struct, sys
s = tl.Scene('day', 640, 360)
a = s.actor(sys.argv[1], x=0, z=0)
a.base['y'] = 0.7
s.shot(0, (2.5, 3.5, 5.5), (0.8, 0.3, -0.8), 45)
with open('f.bin','wb') as f:
    f.write(struct.pack('<5i', 640, 360, 1, tl.MAXC, tl.MAXP)); f.write(s.frame(0.5, 1/30).tobytes())
