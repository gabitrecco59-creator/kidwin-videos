"""Production pipeline: render segments, add titles + audio, assemble the daily long video or a Short.

python3 produce.py seg <module> <aspect> <fps>        -> out/<module>_<aspect>.mp4 (with audio + overlays)
python3 produce.py long <name> <mod1> <mod2> ...        -> out/<name>.mp4 (concatenated h segments)
"""
import importlib
import json
import os
import struct
import subprocess
import sys
import time

import tl

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
OUTSIZE = {'h': (1280, 720), 'v': (1080, 1920)}


def text_png(path, lines, W, H, y0, size, sub=None):
    t = ''
    for k, ln in enumerate(lines):
        y = y0 + k * size * 1.12
        fs = size
        t += (f'<text x="{W/2}" y="{y + size*0.07:.0f}" font-family="Fira Sans" font-weight="900" font-size="{fs:.0f}" '
              f'text-anchor="middle" fill="#3b1d5e" opacity="0.35">{ln}</text>'
              f'<text x="{W/2}" y="{y:.0f}" font-family="Fira Sans" font-weight="900" font-size="{fs:.0f}" text-anchor="middle" '
              f'fill="#ffffff" stroke="#5a2a82" stroke-width="{size*0.16:.0f}" stroke-linejoin="round" paint-order="stroke">{ln}</text>')
    if sub:
        t += (f'<text x="{W/2}" y="{y0 + len(lines)*size*1.12 + size*0.1:.0f}" font-family="Fira Sans" font-weight="800" '
              f'font-size="{size*0.42:.0f}" text-anchor="middle" fill="#fff6c8" stroke="#5a2a82" stroke-width="{size*0.1:.0f}" '
              f'stroke-linejoin="round" paint-order="stroke">{sub}</text>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{t}</svg>'
    open(path[:-4] + '.svg', 'w').write(svg)
    subprocess.run(['rsvg-convert', path[:-4] + '.svg', '-o', path], check=True)
    return path


def render_video(scene, dur, fps, base, aspect, nch=6):
    """render scene to base.mp4 (video only) in chunks, resumable."""
    binf = base + '.bin'
    n = scene.write(binf, dur, fps)
    step = (n + nch - 1) // nch
    W, H = OUTSIZE[aspect]
    parts = []
    for k in range(nch):
        out = f'{base}_c{k:02d}.mp4'
        parts.append(out)
        if os.path.exists(out):
            continue
        t0 = time.time()
        ok = tl.render(binf, out, fps, k * step, min(n, (k + 1) * step), fps_out=24 if aspect == 'h' else fps,
                       upscale=(W, H), crf=18)
        print(os.path.basename(base), 'chunk', k, ok, round(time.time() - t0), 's', flush=True)
        if not ok:
            raise SystemExit('render failed')
    lst = base + '_list.txt'
    with open(lst, 'w') as f:
        for p in parts:
            f.write(f"file '{p}'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy',
                    base + '_v.mp4'], check=True)
    return base + '_v.mp4'


def finish(video, wav, overlays, aspect, out, dur, fade=True):
    """overlays: list of (t0, t1, png). Adds audio, titles, fades. Writes out (temp name, renamed)."""
    inputs = ['-i', video, '-i', wav]
    filt = []
    last = '0:v'
    for k, (t0, t1, png) in enumerate(overlays):
        inputs += ['-loop', '1', '-t', f'{dur:.2f}', '-i', png]
        idx = k + 2
        filt.append(f'[{idx}:v]format=rgba,fade=t=in:st={t0:.2f}:d=0.25:alpha=1,fade=t=out:st={t1 - 0.25:.2f}:d=0.25:alpha=1[o{k}]')
        filt.append(f'[{last}][o{k}]overlay=0:0:enable=\'between(t,{t0:.2f},{t1:.2f})\'[v{k}]')
        last = f'v{k}'
    if fade:
        filt.append(f'[{last}]fade=t=in:st=0:d=0.3,fade=t=out:st={dur - 0.35:.2f}:d=0.35[vf]')
        last = 'vf'
    fc = ';'.join(filt) if filt else 'null'
    tmp = out[:-4] + '.part.mp4'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', *inputs, '-filter_complex', fc, '-map', f'[{last}]', '-map', '1:a',
           '-t', f'{dur:.2f}', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
           '-r', '24' if aspect == 'h' else '24', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', tmp]
    subprocess.run(cmd, check=True)
    os.replace(tmp, out)
    return out


SEGS = {
    # module: (builder, audio, duration attr, overlays fn)
}


def seg(module, aspect='h', fps=12, title=True):
    if module == 'seg_io_intro':
        import seg_io as io
        scene, dur, aud, ovs, name = io.build_intro(aspect), io.INTRO_DUR, io.audio_intro, [], 'Intro'
    elif module == 'seg_io_outro':
        import seg_io as io
        scene, dur, aud, ovs, name = io.build_outro(aspect), io.OUTRO_DUR, io.audio_outro, [], 'Cierre'
    else:
        m = importlib.import_module(module)
        scene, dur, aud, name = m.build(aspect), m.DUR, m.audio, m.TITLE
        ovs = m.overlays() if hasattr(m, 'overlays') else []
    base = os.path.join(OUT, f'{module}_{aspect}')
    final = base + '.mp4'
    if os.path.exists(final):
        return final, dur, name
    video = render_video(scene, dur, fps, base, aspect)
    wav = base + '.wav'
    aud(wav)
    W, H = OUTSIZE[aspect]
    pngs = []
    big = 92 if aspect == 'h' else 120
    if aspect == 'v' and hasattr(m, 'HOOK'):
        pngs.append((0.15, 3.0, text_png(base + '_hook.png', m.HOOK, W, H, int(H * 0.15), big)))
        if hasattr(m, 'END'):
            pngs.append((dur - 3.4, dur - 0.1, text_png(base + '_end.png', [m.END], W, H, int(H * 0.15), big)))
        ovs = [o for o in ovs if o[2] and len(o[2]) == 2 and o[2][0].isdigit()]
    elif title and not ovs and module not in ('seg_io_intro', 'seg_io_outro'):
        pngs.append((0.4, 3.4, text_png(base + '_title.png', [name], W, H, int(H * 0.17), big)))
    for k, (t0, t1, lines) in enumerate(ovs):
        if lines is None:
            continue
        sub = None
        if len(lines) == 2 and lines[0].isdigit():
            pngs.append((t0, t1, text_png(f'{base}_ov{k}.png', [lines[0]], W, H, int(H * 0.2), int(big * 1.5), sub=lines[1])))
        else:
            pngs.append((t0, t1, text_png(f'{base}_ov{k}.png', lines, W, H, int(H * 0.17), big)))
    if module == 'seg_io_intro':
        pngs.append((4.6, dur - 0.4, text_png(base + '_title.png', ['El Valle de Wini'], W, H, int(H * 0.16), int(big * 1.1),
                                             sub='¡cuentos y canciones en 3D!')))
    if module == 'seg_io_outro':
        pngs.append((1.0, dur - 0.4, text_png(base + '_title.png', ['¡Hasta mañana!'], W, H, int(H * 0.16), int(big * 1.1),
                                             sub='un cuento nuevo cada día')))
    finish(video, wav, pngs, aspect, final, dur, fade=(aspect == 'h'))
    return final, dur, name


def long_video(name, modules):
    parts, chapters = [], []
    t = 0.0
    for mod in modules:
        f, d, title = seg(mod, 'h', 12)
        parts.append(f)
        chapters.append((t, title))
        t += d
    lst = os.path.join(OUT, name + '_list.txt')
    with open(lst, 'w') as fo:
        for p in parts:
            fo.write(f"file '{p}'\n")
    out = os.path.join(OUT, name + '.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy',
                    '-movflags', '+faststart', out], check=True)
    with open(os.path.join(OUT, name + '_chapters.json'), 'w') as fo:
        json.dump(chapters, fo, ensure_ascii=False)
    return out, chapters


if __name__ == '__main__':
    if sys.argv[1] == 'seg':
        print(seg(sys.argv[2], sys.argv[3], int(sys.argv[4])))
    elif sys.argv[1] == 'long':
        out, ch = long_video(sys.argv[2], sys.argv[3:])
        print(out)
        for t, n in ch:
            print(f'{int(t // 60)}:{int(t % 60):02d} {n}')
