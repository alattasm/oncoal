"""Animal Train Short (1080x1920): 10 AI scenes fitted (stretched or trimmed) to the animal train song (vidIQ music),
lyric captions synced to word timings, animal names on top, pop-in animal sounds (MOO! ROAR! QUACK! MEOW!),
sparkle/cheer SFX.

Usage: python3 train_short.py WORKDIR [preview_t ...]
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
DUR = 45.6
CUT = (40.0, 42.2)   # silent break in the song, spliced out so the ending flows
# (scene, source offset, source length or None for the rest, slot start, slot end)
SLOTS = [(1, 0.0, None, 0.0, 6.0), (2, 0.0, None, 6.0, 12.6), (3, 0.0, None, 12.6, 17.3), (4, 0.0, None, 17.3, 21.3),
         (7, 0.0, None, 21.3, 25.0), (8, 0.0, None, 25.0, 29.6), (9, 0.0, None, 29.6, 33.6), (10, 1.4, None, 33.6, 36.6),
         (5, 1.6, 2.6, 36.6, 38.6), (6, 0.0, 2.6, 38.6, 41.2), (10, 0.0, None, 41.2, DUR)]
LYR = [(0.0, 'Choo choo! Baby Yuyu! All aboard!'), (6.06, 'Choo choo, choo choo, here comes my train!'),
       (9.74, "Who's at the station? Say their name!"), (13.72, 'Cow, cow, moo, moo, moo!'),
       (17.46, 'Lion, lion, roar, roar, roar!'), (21.4, 'Animal train, animal train, ride with me!'),
       (24.96, 'Choo choo, choo choo, one, two, three!'), (29.74, 'Animal party, hip hip hooray!'),
       (33.04, 'Ride the train every day! Yay!'), (36.78, 'Duck, duck, quack, quack, quack!'),
       (38.68, 'Cat, cat, meow, meow, meow!'), (41.2, 'Bye bye, animal train! See you soon!'), (44.8, ''), (60.0, '')]
RED, YEL, BLU, ORG, GRN, PUR = (238, 48, 62), (255, 205, 30), (38, 140, 245), (255, 140, 30), (58, 196, 78), (160, 72, 222)
BRN = (150, 95, 50)
FRUITS = [(13.72, 17.3, 'COW', BRN), (17.46, 21.3, 'LION', ORG), (36.6, 38.6, 'DUCK', YEL), (38.6, 41.2, 'CAT', ORG)]
WORDS = [(6.06, 'CHOO!', RED), (6.94, 'CHOO!', RED), (14.72, 'MOO!', BRN), (15.12, 'MOO!', BRN), (15.68, 'MOO!', BRN),
         (18.7, 'ROAR!', ORG), (19.08, 'ROAR!', ORG), (19.78, 'ROAR!', ORG), (24.96, 'CHOO!', RED), (25.68, 'CHOO!', RED),
         (27.14, '1', RED), (27.58, '2', YEL), (28.0, '3', GRN), (35.82, 'YAY!', PUR),
         (37.22, 'QUACK!', YEL), (37.48, 'QUACK!', YEL), (37.72, 'QUACK!', YEL),
         (39.16, 'MEOW!', ORG), (39.38, 'MEOW!', ORG), (40.46, 'MEOW!', ORG)]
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
    a0, b0 = int(CUT[0] * SR), int(CUT[1] * SR)
    song = np.concatenate([song[:, :a0], song[:, b0:int(46.3 * SR)]], axis=1)
    mix = np.zeros((2, n)); mix[:, :min(n, song.shape[1])] = song[:, :n]
    peak = np.abs(mix).max()

    def put(name, t, g):
        y, _ = librosa.load(os.path.join(WD, 'sfx', name + '.mp3'), sr=SR, mono=True)
        y = y / (np.abs(y).max() + 1e-9)
        a = int(t * SR); b = min(n, a + len(y)); k = min((b - a) // 4, int(0.15 * SR))
        y = y.copy(); y[b - a - k:b - a] *= np.linspace(1, 0, k)
        mix[:, a:b] += g * peak * y[:b - a]
    put('sparkle', 12.4, 0.3); put('cheer', 31.3, 0.35); put('sparkle', 41.2, 0.3); put('cheer', 42.4, 0.4)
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
    for s0, e, name, col in FRUITS:
        if s0 <= t < e:
            size = 118 if len(name) > 9 else (150 if len(name) > 7 else 175)
            R.word(fr, name, W / 2, 330, size, [col], s0, t, 0.04, alpha=1 - R.clamp((t - (e - 0.15)) / 0.15),
                   pulse=0.12 * math.exp(-max(0, t - s0) * 5))
    if 42.0 <= t < 44.6:
        R.word(fr, 'BYE BYE!', W / 2, 1400, 160, COLS, 42.0, t, 0.05, alpha=1 - R.clamp((t - 44.3) / 0.3))
    if 31.44 <= t < 32.44:
        R.word(fr, 'HOORAY!', W / 2, 1450, 170, COLS, 31.44, t, 0.05, alpha=1 - R.clamp((t - 32.24) / 0.2))


def frames(src):
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    sz = W * H * 3
    while True:
        b = p.stdout.read(sz)
        if len(b) < sz: break
        yield b


def compose(b, t):
    fr = Image.frombytes('RGB', (W, H), b).convert('RGBA')
    if t < 5.9:
        a = 1 - R.clamp((t - 5.4) / 0.5)
        R.word(fr, 'BABY YUYU', W / 2, 190, 120, COLS, 0.2, t, 0.05, alpha=a)
        R.put(fr, R.plain('Animal Train', 70, (255, 255, 255), (40, 110, 230), 10), W / 2, 330, a, R.back((t - 0.8) / 0.5))
    big(fr, t); caption(fr, t)
    out = fr.convert('RGB')
    f = min(1.0, t / 0.3, max(0.0, (DUR - t) / 1.2))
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
                if abs(i / FPS - t) < 0.5 / FPS: compose(b, i / FPS).save(f'{od}/train_{t}.png'); print('saved', t)
        sys.exit()
    build_audio('mix_train.wav')
    os.makedirs('train', exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', 'mix_train.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'train/baby_yuyu_animal_train.mp4'], stdin=subprocess.PIPE)
    for i, b in enumerate(frames(base)):
        ff.stdin.write(compose(b, i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print('done -> train/baby_yuyu_animal_train.mp4')
