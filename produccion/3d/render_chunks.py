import sys, tl, struct, time, os
binf, prefix, nch = sys.argv[1], sys.argv[2], int(sys.argv[3])
fps = float(sys.argv[4]); up = sys.argv[5] if len(sys.argv) > 5 else None
upscale = tuple(int(v) for v in up.split('x')) if up else None
with open(binf, 'rb') as f:
    W, H, n = struct.unpack('<3i', f.read(12))
step = (n + nch - 1) // nch
for k in range(nch):
    out = f'{prefix}_{k:02d}.mp4'
    if os.path.exists(out):
        continue
    t0 = time.time()
    ok = tl.render(binf, out, fps, k * step, min(n, (k + 1) * step), fps_out=fps, upscale=upscale)
    print(k, ok, round(time.time() - t0), 's', flush=True)
print('done', flush=True)
