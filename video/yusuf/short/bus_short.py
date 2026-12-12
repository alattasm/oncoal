"""Yellow Bus Short (1080x1920): 10 AI scenes of one bus fitted to the bus song on the traditional folk tune (vidIQ music),
lyric captions synced to word timings, bus parts on top, pop-in sound words (ROUND! SWISH! BEEP! OPEN! SHUT! UP! DOWN!),
sparkle/cheer SFX.

Usage: python3 bus_short.py WORKDIR [preview_t ...]
WORKDIR holds scenes/s1..s10.mp4, song.mp3 and sfx/{sparkle,cheer}.mp3
"""
import math, os, subprocess, sys
import numpy as np, librosa, soundfile as sf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import render as R

WD = sys.argv[1]; PREV = [float(a) for a in sys.argv[2:]]
W, H, FPS, SR = 1080, 1920, 24, 44100
DUR = 62.0
CUTS = []
# (scene, source offset, source length or None for the rest, slot start, slot end)
SLOTS = [(1, 0.0, None, 0.0, 4.0), (2, 0.0, None, 4.0, 8.3), (3, 0.0, None, 8.3, 12.6),
         (5, 0.0, None, 12.6, 17.5), (4, 0.0, None, 17.5, 21.6), (5, 1.0, None, 21.6, 24.3),
         (6, 0.0, None, 24.3, 28.8), (2, 0.5, None, 28.8, 32.3), (9, 0.0, None, 32.3, 36.4),
         (7, 0.0, None, 36.4, 41.0), (4, 1.0, None, 41.0, 44.4), (9, 1.0, None, 44.4, 48.0),
         (8, 0.0, None, 48.0, 52.6), (8, 0.5, None, 52.6, 56.0), (10, 0.0, None, 56.0, DUR)]
LYR = [(0.0, "Yuyu's bus wheels roll round and round,"), (3.88, 'Round and round, round and round!'),
       (6.42, "Yuyu's bus wheels roll round and round,"), (9.92, 'Rolling through the town!'), (11.6, ''),
       (13.08, 'Rainy wipers swish, swish, swish,'), (15.8, 'Swish, swish, swish, swish, swish, swish!'),
       (18.8, 'Rainy wipers swish, swish, swish,'), (22.2, 'Rolling through the town!'), (23.6, ''),
       (24.46, 'Happy horn goes beep, beep, beep,'), (27.6, 'Beep, beep, beep, beep, beep, beep!'),
       (30.6, 'Happy horn goes beep, beep, beep,'), (33.6, 'Rolling through the town!'), (35.6, ''),
       (37.0, 'Bus doors open, bus doors shut,'), (40.22, 'Open, shut, open, shut!'),
       (43.0, 'Bus doors open, bus doors shut,'), (45.96, 'Rolling through the town!'), (47.5, ''),
       (49.06, 'Yuyu bounces up and down,'), (51.84, 'Up and down, up and down!'),
       (55.02, 'Yuyu bounces up and down,'), (57.84, 'Rolling through the town! Yay!'), (60.0, ''), (90.0, '')]
RED, YEL, BLU, ORG, GRN, PUR = (238, 48, 62), (255, 205, 30), (38, 140, 245), (255, 140, 30), (58, 196, 78), (160, 72, 222)
BRN = (150, 95, 50)
FRUITS = [(4.0, 11.6, 'WHEELS', ORG), (13.08, 23.6, 'WIPERS', BLU), (24.46, 35.6, 'HORN', RED),
          (37.0, 47.5, 'DOORS', GRN), (49.06, 60.0, 'UP & DOWN', PUR)]
WORDS = [(1.8, 'ROUND!', ORG), (3.88, 'ROUND!', ORG), (4.84, 'ROUND!', ORG),
         (13.86, 'SWISH!', BLU), (14.82, 'SWISH!', BLU), (15.8, 'SWISH!', BLU), (17.24, 'SWISH!', BLU),
         (25.8, 'BEEP!', RED), (26.74, 'BEEP!', YEL), (27.88, 'BEEP!', RED), (28.52, 'BEEP!', YEL),
         (37.74, 'OPEN!', GRN), (39.2, 'SHUT!', RED), (40.22, 'OPEN!', GRN), (40.94, 'SHUT!', RED),
         (50.24, 'UP!', PUR), (50.96, 'DOWN!', ORG), (51.84, 'UP!', PUR), (52.92, 'DOWN!', ORG), (59.5, 'YAY!', PUR)]
COLS = [(238, 48, 62), (255, 150, 30), (255, 208, 30), (58, 196, 78), (38, 140, 245), (160, 72, 222), (255, 110, 190)]


def build_video(out):
    parts, labels = [], []
    for i, (s, off, ln, a, b) in enumerate(SLOTS):
        src = os.path.join(WD, 'scenes', f's{s}.mp4')
        d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                                 capture_output=True, text=True).stdout)
        ln = ln or (d - off)
        k = (b - a) / ln
        parts += ['-i', src]
        labels.append(f'[{i}:v]trim={off:.3f}:{off + ln:.3f},setpts=PTS-STARTPTS,setpts=PTS*{k:.4f},fps={FPS},'
                      f'scale={W}:{H}:force_original_aspect_ratio=increase,'
                      f'crop={W}:{H},setsar=1,format=yuv420p,trim=0:{b - a:.3f},setpts=PTS-STARTPTS[v{i}]')
    fc = ';'.join(labels) + ';' + ''.join(f'[v{i}]' for i in range(len(SLOTS))) + f'concat=n={len(SLOTS)}:v=1:a=0[v]'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + parts + ['-filter_complex', fc, '-map', '[v]', '-c:v', 'libx264',
                                                                      '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], check=True)


def build_audio(out):
    n = int(DUR * SR)
    song, _ = librosa.load(os.path.join(WD, 'song.mp3'), sr=SR, mono=False)
    xf = int(0.04 * SR)
    for c0, c1 in reversed(CUTS):
        a0, b0 = int(c0 * SR), int(c1 * SR)
        head, tail = song[:, :a0 + xf].copy(), song[:, b0:].copy()
        head[:, -xf:] = head[:, -xf:] * np.linspace(1, 0, xf) + tail[:, :xf] * np.linspace(0, 1, xf)
        song = np.concatenate([head, tail[:, xf:]], axis=1)
    mix = np.zeros((2, n)); mix[:, :min(n, song.shape[1])] = song[:, :n]
    peak = np.abs(mix).max()

    def put(name, t, g):
        y, _ = librosa.load(os.path.join(WD, 'sfx', name + '.mp3'), sr=SR, mono=True)
        y = y / (np.abs(y).max() + 1e-9)
        a = int(t * SR); b = min(n, a + len(y)); k = min((b - a) // 4, int(0.15 * SR))
        y = y.copy(); y[b - a - k:b - a] *= np.linspace(1, 0, k)
        mix[:, a:b] += g * peak * y[:b - a]
    put('sparkle', 36.8, 0.2); put('cheer', 59.3, 0.35)
    fo = int(2.0 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo)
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
        R.put(fr, R.plain(ln, 68, (255, 255, 255), (40, 110, 230), 10), W / 2, y, 1, R.back(k))


def big(fr, t):
    for i, (z, txt, col) in enumerate(WORDS):
        if 0 <= t - z < 0.55:
            k = (t - z) / 0.55
            x = W / 2 + (-230, 0, 230)[i % 3]
            R.put(fr, R.plain(txt, 120, col, (255, 255, 255), 12), x, 1330 + 30 * math.cos(z * 5),
                  1 - R.clamp((k - 0.6) / 0.4), R.back(k / 0.45), (-10, 6, 12)[i % 3])
    for s0, e, name, col in FRUITS:
        if s0 <= t < e:
            size = 118 if len(name) > 9 else (150 if len(name) > 7 else 175)
            R.word(fr, name, W / 2, 330, size, [col], s0, t, 0.04, alpha=1 - R.clamp((t - (e - 0.15)) / 0.15),
                   pulse=0.12 * math.exp(-max(0, t - s0) * 5))
    if 60.0 <= t < DUR:
        R.word(fr, 'BYE BYE!', W / 2, 1400, 160, COLS, 60.0, t, 0.05)


def frames(src):
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    sz = W * H * 3
    while True:
        b = p.stdout.read(sz)
        if len(b) < sz: break
        yield b


def compose(b, t):
    fr = Image.frombytes('RGB', (W, H), b).convert('RGBA')
    if t < 3.9:
        a = 1 - R.clamp((t - 3.5) / 0.4)
        R.word(fr, 'BABY YUYU', W / 2, 190, 120, COLS, 0.2, t, 0.05, alpha=a)
        R.put(fr, R.plain('Yellow Bus', 70, (255, 255, 255), (40, 110, 230), 10), W / 2, 330, a, R.back((t - 0.8) / 0.5))
    big(fr, t); caption(fr, t)
    out = fr.convert('RGB')
    f = min(1.0, t / 0.3, max(0.0, (DUR - t) / 1.5))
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
                if abs(i / FPS - t) < 0.5 / FPS: compose(b, i / FPS).save(f'{od}/bus_{t}.png'); print('saved', t)
        sys.exit()
    build_audio('mix_bus.wav')
    os.makedirs('bus', exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', 'mix_bus.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'bus/baby_yuyu_yellow_bus.mp4'], stdin=subprocess.PIPE)
    for i, b in enumerate(frames(base)):
        ff.stdin.write(compose(b, i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print('done -> bus/baby_yuyu_yellow_bus.mp4')
