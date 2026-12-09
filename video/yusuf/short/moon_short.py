"""Zoom Zoom Zoom moon Short (1080x1920): 9 AI scenes fitted to the energetic traditional-melody song (vidIQ music), lyric captions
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
DUR = 36.8
# (scene, start, end) on the song timeline; each clip is time-stretched to fill its slot
SLOTS = [(1, 0.0, 7.3), (2, 7.3, 11.3), (3, 11.3, 15.0), (4, 15.0, 19.6), (5, 19.6, 22.4),
         (6, 22.4, 25.4), (7, 25.4, 29.0), (8, 29.0, 32.9), (9, 32.9, DUR)]
LYR = [(0.0, "Zoom, zoom, zoom, we're going to the moon!"), (4.0, "Zoom, zoom, zoom, we'll be there very soon!"),
       (7.3, 'If you want to take a trip,'), (9.15, 'climb aboard my rocket ship!'),
       (11.3, "Zoom, zoom, zoom, we're going to the moon!"), (15.0, ''),
       (18.95, "Zoom, zoom, zoom, we're going to the moon!"), (22.45, "Zoom, zoom, zoom, we'll be there very soon!"),
       (25.6, 'If you want to take a trip,'), (27.4, 'climb aboard my rocket ship!'),
       (29.1, "Zoom, zoom, zoom, we're going to the moon!"), (33.0, ''), (40.0, '')]
COUNT = [(15.1, '5'), (15.78, '4'), (16.5, '3'), (17.44, '2'), (17.94, '1'), (18.44, 'BLAST OFF!'), (19.9, None)]
COLS = [(238, 48, 62), (255, 150, 30), (255, 208, 30), (58, 196, 78), (38, 140, 245), (160, 72, 222), (255, 110, 190)]
ZOOMS = [0.0, 0.94, 1.42, 4.04, 4.72, 5.16, 11.38, 12.02, 12.48, 19.0, 19.38, 19.82, 22.52, 23.02, 23.5, 29.12, 30.58, 30.84]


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
    put('beep', 11.4, 0.18); put('launch', 18.45, 0.45); put('zoom', 19.6, 0.3); put('zoom', 22.4, 0.25)
    put('twinkle', 25.5, 0.25); put('zoom', 29.0, 0.25); put('boing', 33.4, 0.3); put('boing', 34.2, 0.3); put('cheer', 34.6, 0.35)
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
    if cur and cur[2] and t < 19.9:
        i, s, txt = cur
        e = COUNT[i + 1][0] if i + 1 < len(COUNT) else s + 0.5
        a = 1 - R.clamp((t - (e - 0.06)) / 0.06)
        if txt == 'BLAST OFF!':
            R.word(fr, 'BLAST', W / 2, 760, 190, COLS, s, t, 0.015, alpha=a); R.word(fr, 'OFF!', W / 2, 960, 190, COLS[3:], s + 0.05, t, 0.015, alpha=a)
        else:
            R.put(fr, R.glyph(txt, 380, COLS[int(txt) % len(COLS)]), W / 2, 860, a, R.back((t - s) / 0.18) * 1.0)
    # bouncing ZOOM! on each zoom
    for z in ZOOMS:
        if 0 <= t - z < 0.5:
            k = (t - z) / 0.5
            R.put(fr, R.plain('ZOOM!', 110, (255, 230, 70), (238, 48, 62), 12), W / 2 + 230 * math.sin(z * 7), 620 + 40 * math.cos(z * 5),
                  1 - R.clamp((k - 0.6) / 0.4), R.back(k / 0.5), -12 + 24 * ((z * 10) % 2 > 1))
    if t >= 33.0:
        R.word(fr, 'HELLO', W / 2, 1420, 170, COLS, 33.0, t, 0.05); R.word(fr, 'MOON!', W / 2, 1620, 170, COLS[2:], 33.3, t, 0.05)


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
