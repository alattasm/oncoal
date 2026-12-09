"""Zoom Zoom Zoom moon Short (1080x1920): 9 AI scenes fitted to the traditional-melody song take, lyric captions
synced to word timings, big countdown numbers / BLAST OFF! / HELLO MOON!, space SFX.

Usage: python3 moon_short.py WORKDIR [preview_t ...]
WORKDIR holds scenes/s1..s9.mp4, song.mp3 and sfx/*.mp3
"""
import math, os, subprocess, sys
import numpy as np, librosa, soundfile as sf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import render as R

WD = sys.argv[1]; PREV = [float(a) for a in sys.argv[2:]]
W, H, FPS, SR = 1080, 1920, 24, 44100
DUR = 46.0
# (scene, start, end) on the song timeline; each clip is time-stretched to fill its slot
SLOTS = [(1, 0.0, 9.0), (2, 9.0, 15.2), (3, 15.2, 19.6), (4, 19.6, 25.0), (5, 25.0, 29.0),
         (6, 29.0, 33.0), (7, 33.0, 37.0), (8, 37.0, 41.1), (9, 41.1, DUR)]
LYR = [(0.0, "Zoom, zoom, zoom, we're going to the moon!"), (5.7, "Zoom, zoom, zoom, we'll be there very soon!"),
       (9.9, 'If you want to take a trip,'), (12.7, 'climb aboard my rocket ship!'),
       (15.2, "Zoom, zoom, zoom, we're going to the moon!"), (19.7, ''), (25.0, "We're going to the moon!"),
       (27.5, "Zoom, zoom, zoom, we'll be there very soon!"), (31.7, 'If you want to take a trip,'),
       (34.7, 'climb aboard my rocket ship!'), (37.0, "Zoom, zoom, zoom, we're going to the moon!"), (41.0, ''), (47.0, '')]
COUNT = [(19.78, '5'), (20.42, '4'), (20.88, '3'), (21.14, '2'), (21.8, '1'), (21.95, 'BLAST OFF!'),
         (22.48, '5'), (23.38, '4'), (23.94, '3'), (24.4, '2'), (24.75, '1'), (24.9, None)]
COLS = [(238, 48, 62), (255, 150, 30), (255, 208, 30), (58, 196, 78), (38, 140, 245), (160, 72, 222), (255, 110, 190)]
ZOOMS = [0.0, 1.34, 1.74, 5.76, 6.66, 7.16, 15.28, 16.26, 16.8, 27.62, 28.52, 28.9, 37.12, 38.36, 38.8]


def build_video(out):
    parts, labels = [], []
    for i, (s, a, b) in enumerate(SLOTS):
        src = os.path.join(WD, 'scenes', f's{s}.mp4')
        d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                                 capture_output=True, text=True).stdout)
        k = (b - a) / d
        parts += ['-i', src]
        labels.append(f'[{i}:v]setpts=PTS*{k:.4f},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,'
                      f'crop={W}:{H},setsar=1,format=yuv420p,trim=0:{b - a:.3f},setpts=PTS-STARTPTS[v{i}]')
    fc = ';'.join(labels) + ';' + ''.join(f'[v{i}]' for i in range(len(SLOTS))) + f'concat=n={len(SLOTS)}:v=1:a=0[v]'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + parts + ['-filter_complex', fc, '-map', '[v]', '-c:v', 'libx264',
                                                                      '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], check=True)


def build_audio(out):
    n = int(DUR * SR)
    song, _ = librosa.load(os.path.join(WD, 'song.mp3'), sr=SR, mono=False)
    mix = np.zeros((2, n)); mix[:, :min(n, song.shape[1])] = song[:, :n]
    peak = np.abs(mix).max()

    def put(name, t, g):
        y, _ = librosa.load(os.path.join(WD, 'sfx', name + '.mp3'), sr=SR, mono=True)
        y = y / (np.abs(y).max() + 1e-9)
        a = int(t * SR); b = min(n, a + len(y)); k = min((b - a) // 4, int(0.15 * SR))
        y = y.copy(); y[b - a - k:b - a] *= np.linspace(1, 0, k)
        mix[:, a:b] += g * peak * y[:b - a]
    put('beep', 15.4, 0.18); put('launch', 21.85, 0.45); put('zoom', 25.1, 0.3); put('zoom', 29.1, 0.25)
    put('twinkle', 33.1, 0.25); put('zoom', 37.1, 0.25); put('boing', 41.4, 0.3); put('boing', 42.3, 0.3); put('cheer', 42.9, 0.35)
    fo = int(1.2 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo)
    mix = mix / np.abs(mix).max() * 0.95
    sf.write(out, mix.T, SR)


def caption(fr, t):
    idx = max(i for i, (s, _) in enumerate(LYR) if s <= t)
    s, text = LYR[idx]
    if not text: return
    k = (t - s) / 0.3
    f = R.font(68); words, lines, cur = text.split(), [], ''
    for w_ in words:
        tt = (cur + ' ' + w_).strip()
        if f.getlength(tt) > 960 and cur: lines.append(cur); cur = w_
        else: cur = tt
    lines.append(cur)
    for j, ln in enumerate(lines):
        y = 1660 - (len(lines) - 1) * 46 + j * 92
        R.put(fr, R.plain(ln, 68, (255, 255, 255), (60, 40, 160), 10), W / 2, y, 1, R.back(k))


def big(fr, t):
    # countdown numbers + BLAST OFF!
    cur = None
    for i, (s, txt) in enumerate(COUNT):
        if t >= s: cur = (i, s, txt)
    if cur and cur[2] and t < 25.0:
        i, s, txt = cur
        e = COUNT[i + 1][0] if i + 1 < len(COUNT) else s + 0.5
        a = 1 - R.clamp((t - (e - 0.06)) / 0.06)
        if txt == 'BLAST OFF!':
            R.word(fr, 'BLAST', W / 2, 760, 190, COLS, s, t, 0.04, alpha=a); R.word(fr, 'OFF!', W / 2, 960, 190, COLS[3:], s + 0.12, t, 0.04, alpha=a)
        else:
            R.put(fr, R.glyph(txt, 380, COLS[int(txt) % len(COLS)]), W / 2, 860, a, R.back((t - s) / 0.18) * 1.0)
    # bouncing ZOOM! on each zoom
    for z in ZOOMS:
        if 0 <= t - z < 0.5:
            k = (t - z) / 0.5
            R.put(fr, R.plain('ZOOM!', 110, (255, 230, 70), (238, 48, 62), 12), W / 2 + 230 * math.sin(z * 7), 620 + 40 * math.cos(z * 5),
                  1 - R.clamp((k - 0.6) / 0.4), R.back(k / 0.5), -12 + 24 * ((z * 10) % 2 > 1))
    if t >= 41.1:
        R.word(fr, 'HELLO', W / 2, 1420, 170, COLS, 41.1, t, 0.05); R.word(fr, 'MOON!', W / 2, 1620, 170, COLS[2:], 41.5, t, 0.05)


def frames(src):
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    sz = W * H * 3
    while True:
        b = p.stdout.read(sz)
        if len(b) < sz: break
        yield b


def compose(b, t):
    fr = Image.frombytes('RGB', (W, H), b).convert('RGBA')
    if t < 4.0:
        R.word(fr, 'BABY YUYU', W / 2, 200, 120, COLS, 0.2, t, 0.05, alpha=1 - R.clamp((t - 3.5) / 0.5))
    big(fr, t); caption(fr, t)
    out = fr.convert('RGB')
    f = min(1.0, t / 0.3, max(0.0, (DUR - t) / 0.8))
    if f < 1: out = Image.blend(Image.new('RGB', (W, H), (0, 0, 0)), out, f)
    return out


if __name__ == '__main__':
    os.chdir(HERE)
    base = os.path.join(WD, 'base.mp4')
    if not os.path.exists(base): build_video(base)
    if PREV:
        od = os.environ.get('PREVIEW_DIR', '/tmp')
        for i, b in enumerate(frames(base)):
            for t in PREV:
                if abs(i / FPS - t) < 0.5 / FPS: compose(b, i / FPS).save(f'{od}/moon_{t}.png'); print('saved', t)
        sys.exit()
    build_audio('mix_moon.wav')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', 'mix_moon.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'moon/baby_yuyu_zoom_moon.mp4'], stdin=subprocess.PIPE)
    for i, b in enumerate(frames(base)):
        ff.stdin.write(compose(b, i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print('done -> moon/baby_yuyu_zoom_moon.mp4')
