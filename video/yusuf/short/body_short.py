"""Body Dance Short (1080x1920): 10 AI scenes in one playroom fitted to the body-parts action song (vidIQ music),
lyric captions synced to word timings, body part names on top, pop-in action words (CLAP! STOMP! BOOP! WIGGLE! SHAKE! JUMP!),
sparkle/cheer SFX.

Usage: python3 body_short.py WORKDIR [preview_t ...]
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
DUR = 36.3
CUTS = [(22.15, 28.77)]   # quiet instrumental break, spliced out on the beat grid (keeps the build-up into the chorus)
# (scene, source offset, source length or None for the rest, slot start, slot end)
SLOTS = [(1, 0.0, None, 0.0, 4.24), (2, 0.0, None, 4.24, 7.98), (3, 1.0, 2.4, 7.98, 9.88), (4, 0.5, 2.6, 9.88, 11.82),
         (5, 0.0, None, 11.82, 15.36), (6, 0.3, 2.6, 15.36, 17.34), (7, 0.6, 2.6, 17.34, 19.44), (8, 0.0, None, 19.44, 23.0),
         (1, 1.2, None, 23.0, 25.62), (9, 0.0, None, 25.62, 29.74), (2, 0.8, None, 29.74, 33.34), (10, 0.0, None, 33.34, DUR)]
LYR = [(0.0, "Hey! Baby Yuyu! Let's dance, let's go!"), (3.4, ''), (4.24, 'Clap, clap, clap your hands!'),
       (7.98, 'Stomp, stomp, stomp your feet!'), (9.88, 'Touch your nose, boop, boop!'),
       (11.82, 'Wiggle, wiggle, wiggle your ears!'), (15.36, 'Shake, shake, shake your tummy!'),
       (17.34, 'Hands up high, touch the sky!'), (19.44, 'Spin around, around, around!'), (22.0, ''),
       (25.62, 'Jump, jump, jump so high!'), (27.88, 'Dance with me, one, two, three!'),
       (29.74, 'Body dance, hip hip hooray!'), (33.34, "Let's all dance every day! Yay!"), (35.3, ''), (90.0, '')]
RED, YEL, BLU, ORG, GRN, PUR = (238, 48, 62), (255, 205, 30), (38, 140, 245), (255, 140, 30), (58, 196, 78), (160, 72, 222)
BRN = (150, 95, 50)
FRUITS = [(4.24, 7.98, 'HANDS', RED), (7.98, 9.88, 'FEET', BLU), (9.88, 11.82, 'NOSE', ORG), (11.82, 15.36, 'EARS', PUR),
          (15.36, 17.34, 'TUMMY', GRN), (17.34, 19.44, 'UP HIGH', YEL), (19.44, 22.15, 'SPIN AROUND', BLU)]
WORDS = [(4.24, 'CLAP!', RED), (4.72, 'CLAP!', RED), (5.18, 'CLAP!', RED), (6.18, 'CLAP!', RED),
         (7.98, 'STOMP!', BLU), (8.56, 'STOMP!', BLU), (8.88, 'STOMP!', BLU), (11.0, 'BOOP!', ORG), (11.36, 'BOOP!', ORG),
         (12.36, 'WIGGLE!', PUR), (12.66, 'WIGGLE!', PUR), (14.2, 'WIGGLE!', PUR),
         (15.36, 'SHAKE!', GRN), (15.98, 'SHAKE!', GRN), (17.1, 'SHAKE!', GRN), (21.34, 'SPIN!', BLU),
         (25.62, 'JUMP!', ORG), (26.42, 'JUMP!', RED), (26.82, 'JUMP!', PUR),
         (28.7, '1', RED), (28.94, '2', YEL), (29.16, '3', GRN), (34.9, 'YAY!', PUR)]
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
    put('sparkle', 25.6, 0.25); put('cheer', 31.1, 0.3); put('cheer', 34.9, 0.35)
    fo = int(1.4 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo)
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
    if 35.15 <= t < DUR:
        R.word(fr, 'BYE BYE!', W / 2, 1400, 160, COLS, 35.15, t, 0.05)
    if 31.12 <= t < 33.3:
        R.word(fr, 'HOORAY!', W / 2, 1450, 170, COLS, 31.12, t, 0.05, alpha=1 - R.clamp((t - 33.0) / 0.25))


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
        a = 1 - R.clamp((t - 3.6) / 0.4)
        R.word(fr, 'BABY YUYU', W / 2, 190, 120, COLS, 0.2, t, 0.05, alpha=a)
        R.put(fr, R.plain('Body Dance', 70, (255, 255, 255), (40, 110, 230), 10), W / 2, 330, a, R.back((t - 0.8) / 0.5))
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
                if abs(i / FPS - t) < 0.5 / FPS: compose(b, i / FPS).save(f'{od}/body_{t}.png'); print('saved', t)
        sys.exit()
    build_audio('mix_body.wav')
    os.makedirs('body', exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', 'mix_body.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'body/baby_yuyu_body_dance.mp4'], stdin=subprocess.PIPE)
    for i, b in enumerate(frames(base)):
        ff.stdin.write(compose(b, i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print('done -> body/baby_yuyu_body_dance.mp4')
