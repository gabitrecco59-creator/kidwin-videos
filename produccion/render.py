"""Render one time range of the animation to an mp4 by piping PNG frames to ffmpeg."""
import os, subprocess, sys
import importlib, os as _os
mod = importlib.import_module(_os.environ.get("ANIM", "anim"))
frame, FPS = mod.frame, mod.FPS

a, b, name = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]  # frame indices [a, b)
tmp = f"{name}.part.mp4"
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                       "-c:v", "png", "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                       "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
for i in range(a, b):
    svg = frame(i / FPS).encode()
    png = subprocess.run(["rsvg-convert"], input=svg, capture_output=True, check=True).stdout
    ff.stdin.write(png)
ff.stdin.close()
if ff.wait() == 0:
    os.replace(tmp, f"{name}.mp4")
    print("ok", name)
else:
    print("ffmpeg failed", name)
    sys.exit(1)
