"""Generic sing-along Short builder (1080x1920): 10 AI scenes fitted to a vidIQ song, lyric captions synced to
word timings, top labels, pop-in words, rainbow overlays and SFX. One small config module per video.

Usage: python3 song_short.py CONFIG.py WORKDIR [preview_t ...]
WORKDIR holds scenes/s1..s10.mp4, song.mp3 and sfx/{sparkle,cheer}.mp3

Config module defines: NAME, SUBTITLE, OUT, DUR, CUTS, SLOTS, LYR, FRUITS, WORDS, OVERLAYS, SFX
  SLOTS    (scene, source offset, source length or None, slot start, slot end)
  LYR      (start, caption text)  -- '' clears
  FRUITS   (start, end, top label, colour)
  WORDS    (time, pop word, colour)
  OVERLAYS (start, end, rainbow text, y, size)
  SFX      (name, time, gain)
"""
import importlib.util, math, os, subprocess, sys
import numpy as np, librosa, soundfile as sf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import render as R

spec = importlib.util.spec_from_file_location('cfg', os.path.abspath(sys.argv[1]))
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
WD = sys.argv[2]; PREV = [float(a) for a in sys.argv[3:]]
W, H, FPS, SR = 1080, 1920, 24, 44100
DUR = C.DUR
COLS = [(238, 48, 62), (255, 150, 30), (255, 208, 30), (58, 196, 78), (38, 140, 245), (160, 72, 222), (255, 110, 190)]


def build_video(out):
    parts, labels = [], []
    for i, (s, off, ln, a, b) in enumerate(C.SLOTS):
        src = os.path.join(WD, 'scenes', f's{s}.mp4')
        d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                                 capture_output=True, text=True).stdout)
        ln = ln or (d - off)
        k = (b - a) / ln
        parts += ['-i', src]
        labels.append(f'[{i}:v]trim={off:.3f}:{off + ln:.3f},setpts=PTS-STARTPTS,setpts=PTS*{k:.4f},fps={FPS},'
                      f'scale={W}:{H}:force_original_aspect_ratio=increase,'
                      f'crop={W}:{H},setsar=1,format=yuv420p,trim=0:{b - a:.3f},setpts=PTS-STARTPTS[v{i}]')
    n = len(C.SLOTS)
    fc = ';'.join(labels) + ';' + ''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0[v]'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + parts + ['-filter_complex', fc, '-map', '[v]', '-c:v', 'libx264',
                                                                      '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], check=True)


def build_audio(out):
    n = int(DUR * SR)
    song, _ = librosa.load(os.path.join(WD, 'song.mp3'), sr=SR, mono=False)
    xf = int(0.04 * SR)
    for c0, c1 in reversed(C.CUTS):
        a0, b0 = int(c0 * SR), int(c1 * SR)
        head, tail = song[:, :a0 + xf].copy(), song[:, b0:].copy()
        head[:, -xf:] = head[:, -xf:] * np.linspace(1, 0, xf) + tail[:, :xf] * np.linspace(0, 1, xf)
        song = np.concatenate([head, tail[:, xf:]], axis=1)
    mix = np.zeros((2, n)); mix[:, :min(n, song.shape[1])] = song[:, :n]
    peak = np.abs(mix).max()
    for name, t, g in C.SFX:
        y, _ = librosa.load(os.path.join(WD, 'sfx', name + '.mp3'), sr=SR, mono=True)
        y = y / (np.abs(y).max() + 1e-9)
        a = int(t * SR); b = min(n, a + len(y)); k = min((b - a) // 4, int(0.15 * SR))
        y = y.copy(); y[b - a - k:b - a] *= np.linspace(1, 0, k)
        mix[:, a:b] += g * peak * y[:b - a]
    fo = int(2.2 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo)
    mix = mix / np.abs(mix).max() * 0.95
    sf.write(out, mix.T, SR)


def caption(fr, t):
    idx = max(i for i, (s, _) in enumerate(C.LYR) if s <= t)
    s, text = C.LYR[idx]
    if not text: return
    k = (t - s) / 0.3
    f = R.font(66); words, lines, cur = text.split(), [], ''
    for w_ in words:
        tt = (cur + ' ' + w_).strip()
        if f.getlength(tt) > 960 and cur: lines.append(cur); cur = w_
        else: cur = tt
    lines.append(cur)
    for j, ln in enumerate(lines):
        y = 1660 - (len(lines) - 1) * 46 + j * 92
        R.put(fr, R.plain(ln, 66, (255, 255, 255), (40, 110, 230), 10), W / 2, y, 1, R.back(k))


def big(fr, t):
    for i, (z, txt, col) in enumerate(C.WORDS):
        if 0 <= t - z < 0.55:
            k = (t - z) / 0.55
            x = W / 2 + (-230, 0, 230)[i % 3]
            R.put(fr, R.plain(txt, 120, col, (255, 255, 255), 12), x, 1330 + 30 * math.cos(z * 5),
                  1 - R.clamp((k - 0.6) / 0.4), R.back(k / 0.45), (-10, 6, 12)[i % 3])
    for s0, e, name, col in C.FRUITS:
        if s0 <= t < e:
            size = 118 if len(name) > 9 else (150 if len(name) > 7 else 175)
            R.word(fr, name, W / 2, 330, size, [col], s0, t, 0.04, alpha=1 - R.clamp((t - (e - 0.15)) / 0.15),
                   pulse=0.12 * math.exp(-max(0, t - s0) * 5))
    for s0, e, txt, y, size in C.OVERLAYS:
        if s0 <= t < e:
            R.word(fr, txt, W / 2, y, size, COLS, s0, t, 0.05, alpha=1 - R.clamp((t - (e - 0.25)) / 0.25))


def frames(src):
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    sz = W * H * 3
    while True:
        b = p.stdout.read(sz)
        if len(b) < sz: break
        yield b


def compose(b, t):
    fr = Image.frombytes('RGB', (W, H), b).convert('RGBA')
    t0 = getattr(C, 'TITLE_END', 4.6)
    if t < t0:
        a = 1 - R.clamp((t - (t0 - 0.4)) / 0.4)
        R.word(fr, 'BABY YUYU', W / 2, 190, 120, COLS, 0.2, t, 0.05, alpha=a)
        R.put(fr, R.plain(C.SUBTITLE, 70, (255, 255, 255), (40, 110, 230), 10), W / 2, 330, a, R.back((t - 0.8) / 0.5))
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
                if abs(i / FPS - t) < 0.5 / FPS: compose(b, i / FPS).save(f'{od}/{C.NAME}_{t}.png'); print('saved', t)
        sys.exit()
    mixf = f'mix_{C.NAME}.wav'
    build_audio(mixf)
    os.makedirs(os.path.dirname(C.OUT), exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', mixf, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', C.OUT], stdin=subprocess.PIPE)
    for i, b in enumerate(frames(base)):
        ff.stdin.write(compose(b, i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print('done ->', C.OUT)
