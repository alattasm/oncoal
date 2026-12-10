"""Dino Party Short (1080x1920): 10 AI scenes fitted to the dino song (vidIQ music), lyric captions synced to
word timings, dinosaur colour names on top, pop-in action words (STOMP! ROAR! SWISH! JUMP!), sparkle/cheer SFX.

Usage: python3 dino_short.py WORKDIR [preview_t ...]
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
DUR = 39.85
SLOTS = [(1, 0.0, 3.9), (2, 3.9, 7.9), (3, 7.9, 11.9), (4, 11.9, 15.6), (5, 15.6, 20.15), (6, 20.15, 23.55),
         (7, 23.55, 27.6), (8, 27.6, 31.95), (9, 31.95, 35.9), (10, 35.9, DUR)]
LYR = [(0.0, "Hey! Baby Yuyu! Let's go!"), (3.9, "Crack, crack, crack, what's inside the egg?"),
       (8.4, 'Baby dinosaurs, shake your little legs!'), (11.9, 'Green dinosaur, stomp, stomp, stomp!'),
       (15.6, 'Blue dinosaur, roar, roar, roar!'), (20.15, 'Purple dinosaur, swish, swish, swish!'),
       (23.55, 'Yellow dinosaur, jump, jump, jump!'), (27.6, 'Dino dance, dino dance, dance with me!'),
       (31.95, 'Stomp and roar, one, two, three!'), (33.9, 'Dino party, hip hip hooray!'),
       (35.9, 'Dance with dinos every day! Yay!'), (39.3, ''), (60.0, '')]
RED, YEL, BLU, ORG, GRN, PUR = (238, 48, 62), (255, 205, 30), (38, 140, 245), (255, 140, 30), (58, 196, 78), (160, 72, 222)
FRUITS = [(11.9, 'GREEN', GRN), (15.6, 'BLUE', BLU), (20.15, 'PURPLE', PUR), (23.55, 'YELLOW', YEL)]
WORDS = [(3.9, 'CRACK!', ORG), (4.48, 'CRACK!', ORG), (5.04, 'CRACK!', ORG),
         (14.0, 'STOMP!', GRN), (14.56, 'STOMP!', GRN), (15.06, 'STOMP!', GRN),
         (18.15, 'ROAR!', BLU), (18.66, 'ROAR!', BLU), (19.14, 'ROAR!', BLU),
         (22.0, 'SWISH!', PUR), (22.56, 'SWISH!', PUR), (23.06, 'SWISH!', PUR),
         (25.94, 'JUMP!', YEL), (26.58, 'JUMP!', YEL), (27.14, 'JUMP!', YEL),
         (32.07, 'STOMP!', GRN), (32.75, 'ROAR!', BLU), (38.4, 'YAY!', RED)]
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
    put('sparkle', 9.4, 0.3); put('cheer', 34.9, 0.35)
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
        e = FRUITS[i + 1][0] if i + 1 < len(FRUITS) else 27.6
        if s0 <= t < e:
            size = 118 if len(name) > 9 else (150 if len(name) > 7 else 175)
            R.word(fr, name, W / 2, 330, size, [col], s0, t, 0.04, alpha=1 - R.clamp((t - (e - 0.15)) / 0.15),
                   pulse=0.12 * math.exp(-max(0, t - s0) * 5))
    if 35.0 <= t < 36.0:
        R.word(fr, 'HOORAY!', W / 2, 1450, 170, COLS, 35.0, t, 0.05, alpha=1 - R.clamp((t - 35.8) / 0.2))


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
        a = 1 - R.clamp((t - 3.4) / 0.5)
        R.word(fr, 'BABY YUYU', W / 2, 190, 120, COLS, 0.2, t, 0.05, alpha=a)
        R.put(fr, R.plain('Dino Party', 70, (255, 255, 255), (40, 110, 230), 10), W / 2, 330, a, R.back((t - 0.8) / 0.5))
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
                if abs(i / FPS - t) < 0.5 / FPS: compose(b, i / FPS).save(f'{od}/dino_{t}.png'); print('saved', t)
        sys.exit()
    build_audio('mix_dino.wav')
    os.makedirs('dino', exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', 'mix_dino.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'dino/baby_yuyu_dino_party.mp4'], stdin=subprocess.PIPE)
    for i, b in enumerate(frames(base)):
        ff.stdin.write(compose(b, i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print('done -> dino/baby_yuyu_dino_party.mp4')
