"""Bath Time Short (1080x1920): 10 AI scenes fitted to the bath-time song (vidIQ music), lyric captions synced to word
timings, pop-in action words (SPLASH! SCRUB! RUB! QUACK! POP! HOORAY!), bubble/cheer SFX.

Usage: python3 bath_short.py WORKDIR [preview_t ...]
WORKDIR holds scenes/s1..s10.mp4, song.mp3 and sfx/{pops,sparkle,cheer}.mp3
"""
import math, os, subprocess, sys
import numpy as np, librosa, soundfile as sf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import render as R

WD = sys.argv[1]; PREV = [float(a) for a in sys.argv[2:]]
W, H, FPS, SR = 1080, 1920, 24, 44100
DUR = 53.0
SLOTS = [(1, 0.0, 7.9), (2, 7.9, 11.85), (3, 11.85, 15.8), (4, 15.8, 19.8), (5, 19.8, 23.95), (6, 23.95, 27.9),
         (7, 27.9, 31.9), (8, 31.9, 35.8), (9, 35.8, 43.9), (10, 43.9, DUR)]
LYR = [(0.0, "Splash, splash, splash, it's time to take a bath!"), (3.9, 'Bubbles, bubbles everywhere, I giggle and I laugh!'),
       (7.9, 'Wash my hands, scrub, scrub, scrub!'), (11.85, 'Wash my face, rub, rub, rub!'),
       (15.8, 'Wash my tummy, wash my toes,'), (19.8, 'Wash my ears and wash my nose!'),
       (23.95, 'Rubber ducky, quack, quack, quack!'), (27.9, 'Swimming front and swimming back!'),
       (31.9, 'Rinse the bubbles, pop, pop, pop!'), (35.8, "Now I'm clean from toe to top!"), (40.2, ''),
       (43.9, "Splash, splash, splash, I'm squeaky clean!"), (47.6, "Splash, splash, splash, I'm squeaky clean!"), (51.6, ''), (60.0, '')]
BLUE, YEL, PINK, GRN, ORG = (38, 140, 245), (255, 205, 30), (255, 110, 190), (58, 196, 78), (255, 150, 30)
WORDS = [(0.0, 'SPLASH!', BLUE), (1.38, 'SPLASH!', BLUE), (10.44, 'SCRUB!', GRN), (10.84, 'SCRUB!', GRN), (11.32, 'SCRUB!', GRN),
         (14.5, 'RUB!', PINK), (14.9, 'RUB!', PINK), (15.32, 'RUB!', PINK), (26.38, 'QUACK!', YEL), (26.88, 'QUACK!', YEL),
         (27.32, 'QUACK!', YEL), (34.46, 'POP!', ORG), (34.9, 'POP!', ORG), (35.28, 'POP!', ORG),
         (44.02, 'SPLASH!', BLUE), (45.3, 'SPLASH!', BLUE), (47.72, 'SPLASH!', BLUE), (48.96, 'SPLASH!', BLUE)]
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
    put('pops', 34.3, 0.25); put('sparkle', 35.8, 0.25); put('cheer', 51.5, 0.35)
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
    if t >= 51.6:
        R.word(fr, 'HOORAY!', W / 2, 1500, 170, COLS, 51.6, t, 0.05)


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
        R.put(fr, R.plain('Bath Time', 70, (255, 255, 255), (40, 110, 230), 10), W / 2, 330, a, R.back((t - 0.8) / 0.5))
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
                if abs(i / FPS - t) < 0.5 / FPS: compose(b, i / FPS).save(f'{od}/bath_{t}.png'); print('saved', t)
        sys.exit()
    build_audio('mix_bath.wav')
    os.makedirs('bath', exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', 'mix_bath.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'bath/baby_yuyu_bath_time.mp4'], stdin=subprocess.PIPE)
    for i, b in enumerate(frames(base)):
        ff.stdin.write(compose(b, i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print('done -> bath/baby_yuyu_bath_time.mp4')
