"""Snowman Friend Short (1080x1920): 11 AI scenes fitted to the snowman song (vidIQ music), lyric captions synced to
word timings, pop-in action words (ROLL! BIG! HELLO! WHEEE! NICE!), sparkle/cheer SFX.

Usage: python3 snow_short.py WORKDIR [preview_t ...]
WORKDIR holds scenes/s1..s11.mp4, song.mp3 and sfx/{sparkle,cheer}.mp3
"""
import math, os, subprocess, sys
import numpy as np, librosa, soundfile as sf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import render as R

WD = sys.argv[1]; PREV = [float(a) for a in sys.argv[2:]]
W, H, FPS, SR = 1080, 1920, 24, 44100
DUR = 40.0
SLOTS = [(1, 0.0, 5.7), (2, 5.7, 9.35), (3, 9.35, 12.6), (4, 12.6, 15.85), (5, 15.85, 18.9), (6, 18.9, 22.25),
         (7, 22.25, 24.25), (8, 24.25, 27.15), (9, 27.15, 32.1), (10, 32.1, 34.85), (11, 34.85, DUR)]
LYR = [(0.0, "Brrr! It's snowing! Baby Yuyu, let's go!"), (5.7, 'Roll, roll, roll the snow, make a snowball, here we go!'),
       (9.35, 'Big ball, middle ball, little ball on top!'), (12.6, 'Carrot nose, button eyes, one, two, three!'),
       (15.85, 'A happy snowman, look at me!'), (20.35, 'Wake up, wake up, snowman friend!'),
       (22.25, "Let's dance together, round again!"), (24.25, 'Slide, slide, slide on the ice! Wheee!'),
       (27.15, 'Throw a snowball, nice, nice, nice!'), (32.1, 'Snowy day, hip hip hooray!'),
       (34.85, 'Dance with snowman every day! Yay!'), (39.5, ''), (60.0, '')]
RED, YEL, BLU, ORG, GRN, PUR = (238, 48, 62), (255, 205, 30), (38, 140, 245), (255, 140, 30), (58, 196, 78), (160, 72, 222)
FRUITS = []
WORDS = [(5.72, 'ROLL!', BLU), (6.26, 'ROLL!', BLU), (6.58, 'ROLL!', BLU), (9.36, 'BIG!', RED), (10.38, 'MIDDLE!', GRN),
         (11.44, 'LITTLE!', PUR), (14.52, '1', RED), (15.06, '2', YEL), (15.44, '3', GRN), (21.82, 'HELLO!', BLU),
         (26.66, 'WHEEE!', PUR), (28.88, 'NICE!', ORG), (29.2, 'NICE!', ORG), (29.66, 'NICE!', ORG), (38.6, 'YAY!', RED)]
COLS = [(238, 48, 62), (255, 150, 30), (255, 208, 30), (58, 196, 78), (38, 140, 245), (160, 72, 222), (255, 110, 190)]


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
    put('sparkle', 20.3, 0.3); put('cheer', 33.9, 0.35)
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
        R.put(fr, R.plain(ln, 68, (255, 255, 255), (40, 110, 230), 10), W / 2, y, 1, R.back(k))


def big(fr, t):
    for i, (z, txt, col) in enumerate(WORDS):
        if 0 <= t - z < 0.55:
            k = (t - z) / 0.55
            x = W / 2 + (-230, 0, 230)[i % 3]
            R.put(fr, R.plain(txt, 120, col, (255, 255, 255), 12), x, 1330 + 30 * math.cos(z * 5),
                  1 - R.clamp((k - 0.6) / 0.4), R.back(k / 0.45), (-10, 6, 12)[i % 3])
    for i, (s0, name, col) in enumerate(FRUITS):
        e = FRUITS[i + 1][0] if i + 1 < len(FRUITS) else 31.3
        if s0 <= t < e:
            size = 118 if len(name) > 9 else (150 if len(name) > 7 else 175)
            R.word(fr, name, W / 2, 330, size, [col], s0, t, 0.04, alpha=1 - R.clamp((t - (e - 0.15)) / 0.15),
                   pulse=0.12 * math.exp(-max(0, t - s0) * 5))
    if 34.0 <= t < 35.0:
        R.word(fr, 'HOORAY!', W / 2, 1450, 170, COLS, 34.0, t, 0.05, alpha=1 - R.clamp((t - 34.8) / 0.2))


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
        a = 1 - R.clamp((t - 3.5) / 0.5)
        R.word(fr, 'BABY YUYU', W / 2, 190, 120, COLS, 0.2, t, 0.05, alpha=a)
        R.put(fr, R.plain('Snowman Friend', 70, (255, 255, 255), (40, 110, 230), 10), W / 2, 330, a, R.back((t - 0.8) / 0.5))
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
                if abs(i / FPS - t) < 0.5 / FPS: compose(b, i / FPS).save(f'{od}/snow_{t}.png'); print('saved', t)
        sys.exit()
    build_audio('mix_snow.wav')
    os.makedirs('snow', exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', 'mix_snow.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'snow/baby_yuyu_snowman.mp4'], stdin=subprocess.PIPE)
    for i, b in enumerate(frames(base)):
        ff.stdin.write(compose(b, i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print('done -> snow/baby_yuyu_snowman.mp4')
