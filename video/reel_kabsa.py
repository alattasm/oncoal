"""OnCoal lamb kabsa reel (1080x1920, 30 fps) from the kitchen clip + three tray photos. English on-screen text.

Usage:  python3 reel_kabsa.py           -> oncoal_reel_kabsa.mp4
        python3 reel_kabsa.py 2 7 ...   -> preview stills to $PREVIEW_DIR (default /tmp)
"""
import os, subprocess, sys
import numpy as np
from PIL import Image
from reel_mandi import W, H, FPS, GOLD, CREAM, en, ease, put, read_shot, frame_from, outro
from reel_dan import BADGE

K = 'assets/footage/kabsa'
CLIP = f'{K}/kabsa_kitchen.mp4'
MUSIC = 'music_action_vidiq.mp3'
OUTRO = 4.5
# (source, start/seconds, end, zoom from, zoom to, focus x, focus y, caption lines)
SHOTS = [(CLIP, 0.0, 3.5, 1.00, 1.08, .5, .5, [('NEW AT ON COAL', 58, GOLD), ('LAMB KABSA', 112, CREAM)]),
         (f'{K}/photo1_clean.jpg', 0, 3.0, 1.10, 1.22, .5, .45, [('SLOW-COOKED LAMB', 84, CREAM)]),
         (CLIP, 8.0, 11.0, 1.00, 1.10, .5, .5, None),
         (f'{K}/photo3_clean.jpg', 0, 3.0, 1.30, 1.18, .44, .55, [('ON SPICED KABSA RICE', 76, CREAM)]),
         (CLIP, 12.0, 15.0, 1.00, 1.06, .5, .5, [('FALL-OFF-THE-BONE', 80, CREAM), ('TENDER', 64, GOLD)]),
         (f'{K}/photo2_clean.jpg', 0, 2.5, 1.12, 1.22, .40, .52, None),
         (CLIP, 20.0, 22.9, 1.12, 1.18, .5, .42, [('FOR FAMILY & GATHERINGS', 66, CREAM)])]


def load(i):
    src, a, b = SHOTS[i][:3]
    if src.endswith('.jpg'):
        im = np.asarray(Image.open(src).convert('RGB')); return [im] * int(b * FPS)
    return read_shot(src, a, b, 1.0)


def render(preview=None):
    lens, st, t0 = [], [], 0.0
    for s in SHOTS:
        n = int((s[2] - s[1]) * FPS) if not s[0].endswith('.jpg') else int(s[2] * FPS)
        lens.append(n); st.append(t0); t0 += n / FPS
    st.append(t0); total = t0 + OUTRO
    caps = {i: [en(txt, z, c) for txt, z, c in s[7]] for i, s in enumerate(SHOTS) if s[7]}
    g = Image.linear_gradient('L').resize((W, 640)).transpose(Image.FLIP_TOP_BOTTOM).point(lambda v: int(v * 0.7))
    shade = Image.new('RGBA', (W, 640), (0, 0, 0, 0)); shade.putalpha(g)
    cache = {}
    # soft vignette: darkens the counter / edges around the trays so the eye stays on the food
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.48) / (H * 0.6)) ** 2)
    VIG = Image.new('RGBA', (W, H), (0, 0, 0, 0)); VIG.putalpha(Image.fromarray((np.clip((d - 0.55) / 0.5, 0, 1) ** 1.6 * 200).astype(np.uint8)))

    def frame(i, k):
        if i not in cache: cache.clear(); cache[i] = load(i)
        arr = cache[i]; k = min(k, len(arr) - 1); u = k / max(len(arr) - 1, 1)
        _, _, _, z0, z1, fx, fy, _ = SHOTS[i]
        fr = frame_from(arr[k], 0, z0 + (z1 - z0) * u, fx, fy); fr.alpha_composite(VIG); return fr

    out = None
    if not preview:
        out = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                                '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p',
                                '-movflags', '+faststart', 'oncoal_reel_kabsa_nomusic.mp4'], stdin=subprocess.PIPE)
    last = None
    for t in (preview or [j / FPS for j in range(int(total * FPS))]):
        if t < st[-1]:
            i = max(j for j in range(len(SHOTS)) if st[j] <= t); lt = t - st[i]; dur = st[i + 1] - st[i]
            fr = frame(i, int(lt * FPS))
            if i > 0 and lt < 0.25:
                prev = last if last is not None else fr
                fr = Image.blend(prev, fr, lt / 0.25)
            else:
                last = fr.copy()
            put(fr, BADGE, W / 2, 1745, 0.95)
            if i in caps:
                fr.alpha_composite(shade)
                ki, ko = ease((lt - 0.2) / 0.4), ease((dur - lt) / 0.3)
                y = 230
                for im in caps[i]:
                    put(fr, im, W / 2, y + im.height / 2, min(ki, ko), dy=40 * (1 - ki)); y += im.height - 10
        else:
            if last is None: last = frame(len(SHOTS) - 1, lens[-1] - 1)
            fr = outro(last.copy(), t - st[-1], english=True)
            if t - st[-1] < 0.3: fr = Image.blend(last, fr, (t - st[-1]) / 0.3)
        fr = fr.convert('RGB')
        if out: out.stdin.write(fr.tobytes())
        else: fr.save(os.path.join(os.environ.get('PREVIEW_DIR', '/tmp'), f'kabsa_{t:05.2f}.jpg'), quality=85)
    if out:
        out.stdin.close(); out.wait()
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'oncoal_reel_kabsa_nomusic.mp4', '-i', MUSIC, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', f'atrim=0:{total:.2f},afade=t=out:st={total - 1.5:.2f}:d=1.5', '-c:a', 'aac', '-b:a', '192k',
                        '-shortest', '-movflags', '+faststart', 'oncoal_reel_kabsa.mp4'], check=True)
        os.remove('oncoal_reel_kabsa_nomusic.mp4')
    print(f'duration {total:.2f}s')


if __name__ == '__main__':
    render([float(x) for x in sys.argv[1:]] or None)
