"""Short lamb-mandi reels cut from mandi_closeups_song.mp4 (landscape), framed vertically, on the source video's own song.

Usage:  python3 reel_variants.py           -> renders every variant to oncoal_mandi_<name>.mp4
        python3 reel_variants.py preview   -> preview stills of each variant to $PREVIEW_DIR (default /tmp)
"""
import os, subprocess, sys
from PIL import Image
from reel_mandi import W, H, FPS, GOLD, CREAM, ar, en, ease, put, read_shot, outro
from reel_dan import MANDI, BADGE, frame_fit

OUTRO = 4.0
# name: (shots [(start, end, speed, zoom_from, zoom_to, pan_from, pan_to)], captions [(shot_from, shot_to, lines)], song_start)
VARIANTS = {
    'closeup': ([(0.0, 4.0, 1.0, 1.00, 1.12, 0.50, 0.55), (9.0, 14.0, 1.0, 1.05, 1.15, 0.45, 0.55), (18.0, 21.0, 1.0, 1.00, 1.10, 0.55, 0.45)],
                [(0, 1, [('ar', 'لحم المندي الأصيل', 100, CREAM), ('ar', 'عند أهل المندي', 86, GOLD)]),
                 (2, 2, [('ar', 'مطعم On Coal', 100, CREAM), ('en', 'WATERLOO', 50, GOLD)])], 0.0),
    'platters': ([(36.0, 39.5, 1.0, 1.00, 1.08, 0.40, 0.60), (28.0, 33.5, 1.0, 1.00, 1.10, 0.45, 0.55), (47.0, 50.0, 1.0, 1.00, 1.08, 0.50, 0.50)],
                 [(0, 1, [('ar', 'صواني مندي لحم', 100, CREAM), ('en', 'LAMB MANDI PLATTERS', 48, GOLD)]),
                  (2, 2, [('ar', 'للعائلة والجمعات', 92, CREAM), ('en', 'FOR FAMILY & GATHERINGS', 44, GOLD)])], 20.0),
    'slowmo': ([(0.0, 3.0, 0.5, 1.05, 1.25, 0.50, 0.55), (42.0, 44.5, 0.5, 1.05, 1.25, 0.45, 0.55), (11.0, 13.5, 0.5, 1.05, 1.20, 0.50, 0.50)],
               [(0, 0, [('ar', 'لحم طري', 120, CREAM), ('en', 'TENDER LAMB', 54, GOLD)]),
                (1, 2, [('ar', 'على رز المندي', 104, CREAM), ('en', 'ON FRAGRANT MANDI RICE', 46, GOLD)])], 35.0),
}


def mk(kind, s, size, color):
    return ar(s, size, color) if kind == 'ar' else en(s, size, color)


def render(name, preview=None):
    spec, caps_spec, song_at = VARIANTS[name]
    shots, st, t0 = [], [], 0.0
    for a, b, sp, z0, z1, p0, p1 in spec:
        arr = read_shot(MANDI, a, b, sp); shots.append((arr, z0, z1, p0, p1)); st.append(t0); t0 += len(arr) / FPS
    st.append(t0); total = t0 + OUTRO
    caps = []
    for i0, i1, lines in caps_spec:
        ims = [mk(*l) for l in lines]
        caps.append((st[i0] + 0.3, st[i1 + 1] - 0.2, [(im, 165 + 115 * j) for j, im in enumerate(ims)]))

    def shot_frame(i, k):
        arr, z0, z1, p0, p1 = shots[i]; u = k / max(len(arr) - 1, 1)
        return frame_fit(arr[k], z0 + (z1 - z0) * u, p0 + (p1 - p0) * u)

    nm = f'oncoal_mandi_{name}'
    out = None
    if not preview:
        out = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                                '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p',
                                '-movflags', '+faststart', f'{nm}_nomusic.mp4'], stdin=subprocess.PIPE)
    last = None
    for t in (preview or [j / FPS for j in range(int(total * FPS))]):
        if t < st[-1]:
            i = max(j for j in range(len(shots)) if st[j] <= t)
            k = min(int((t - st[i]) * FPS), len(shots[i][0]) - 1)
            fr = shot_frame(i, k)
            if i > 0 and t - st[i] < 0.3:
                fr = Image.blend(shot_frame(i - 1, len(shots[i - 1][0]) - 1), fr, (t - st[i]) / 0.3)
            put(fr, BADGE, W / 2, 1745, 0.95)
            last = fr.copy()
            for a, b, items in caps:
                if a <= t <= b:
                    ki, ko = ease((t - a) / 0.4), ease((b - t) / 0.3)
                    for im, y in items: put(fr, im, W / 2, y, min(ki, ko), dy=40 * (1 - ki))
        else:
            if last is None: last = shot_frame(len(shots) - 1, len(shots[-1][0]) - 1)
            fr = outro(last.copy(), t - st[-1])
            if t - st[-1] < 0.3: fr = Image.blend(last, fr, (t - st[-1]) / 0.3)
        fr = fr.convert('RGB')
        if out: out.stdin.write(fr.tobytes())
        else: fr.save(os.path.join(os.environ.get('PREVIEW_DIR', '/tmp'), f'{name}_{t:05.2f}.jpg'), quality=85)
    if out:
        out.stdin.close(); out.wait()
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{nm}_nomusic.mp4', '-ss', str(song_at), '-i', MANDI,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-af', f'afade=t=in:d=0.4,afade=t=out:st={total - 1.5:.2f}:d=1.5', '-c:a', 'aac', '-b:a', '192k',
                        '-shortest', '-movflags', '+faststart', f'{nm}.mp4'], check=True)
    print(name, f'{total:.2f}s')


if __name__ == '__main__':
    for n in VARIANTS:
        render(n, [1.5, 8.0, 12.5] if sys.argv[1:] == ['preview'] else None)
