"""OnCoal reel (1080x1920, 30 fps): lamb mandi close-ups (landscape source, framed vertically) + Hadrami dan dance clip, on the source video's own song.

Usage:  python3 reel_dan.py            -> renders oncoal_reel_dan_nomusic.mp4, then muxes oncoal_reel_dan.mp4 with the song
        python3 reel_dan.py 3 20 ...   -> saves preview stills to $PREVIEW_DIR (default /tmp)
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from reel_mandi import W, H, FPS, GOLD, CREAM, ar, en, ease, put, read_shot, frame_from, outro

MANDI = 'assets/footage/mandi_closeups_song.mp4'   # 1078x640, has the song
DAN = 'assets/footage/hadrami_dan_ai.mp4'          # 9:16, AI-generated (vidIQ)
OUTRO = 6.0
# (source, start, end, mode, zoom_from, zoom_to, pan_from, pan_to)
SHOTS = [
    (MANDI, 0.0, 14.0, 'fit', 1.00, 1.10, 0.50, 0.55),
    (DAN, 0.0, 8.0, 'fill', 1.00, 1.06, 0.50, 0.50),
    (MANDI, 28.0, 33.5, 'fit', 1.00, 1.08, 0.45, 0.55),
    (MANDI, 39.0, 45.0, 'fit', 1.00, 1.08, 0.55, 0.45),
]
FG_H = 1040  # height of the sharp landscape band


def logo_badge(size):
    logo = Image.open('assets/logo_ig.jpg').convert('RGBA').resize((size, size), Image.LANCZOS)
    m = Image.new('L', logo.size, 0); ImageDraw.Draw(m).ellipse((2, 2, size - 2, size - 2), fill=255); logo.putalpha(m)
    return logo

BADGE = logo_badge(200)


def frame_fit(arr, z, pan):
    src = Image.fromarray(arr)
    s = max(W / src.width, H / src.height)
    bg = src.resize((int(src.width * s), int(src.height * s)), Image.BILINEAR)
    x = (bg.width - W) // 2; bg = bg.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(30))
    bg = ImageEnhance.Brightness(bg).enhance(0.45).convert('RGBA')
    s = FG_H / src.height * z
    fg = src.resize((int(src.width * s), int(src.height * s)), Image.BICUBIC)
    x = min(max(int(fg.width * pan - W / 2), 0), fg.width - W); y = (fg.height - FG_H) // 2
    fg = fg.crop((x, y, x + W, y + FG_H))
    fg = ImageEnhance.Contrast(ImageEnhance.Color(fg).enhance(1.15)).enhance(1.05)
    bg.paste(fg, (0, (H - FG_H) // 2))
    return bg


def captions(st):
    return [
        (st[0] + 0.3, st[0] + 7.0, [(ar('لحم المندي الأصيل', 96), 150), (ar('عند أهل المندي', 84, GOLD), 265)]),
        (st[0] + 7.4, st[1] - 0.2, [(ar('مندي لحم', 104), 170), (en('LAMB MANDI', 54, GOLD), 285)]),
        (st[1] + 0.3, st[2] - 0.2, [(ar('حيّاكم الله', 110), 300), (en('WELCOME', 54, GOLD), 420)]),
        (st[2] + 0.3, st[4] - 0.2, [(ar('مطعم On Coal', 100), 160), (en('MIDDLE EASTERN KITCHEN & GRILL', 38, GOLD), 275)]),
    ]


def render(preview=None):
    shots, st, t0 = [], [], 0.0
    for src, a, b, mode, z0, z1, p0, p1 in SHOTS:
        arr = read_shot(src, a, b, 1.0)
        shots.append((arr, mode, z0, z1, p0, p1)); st.append(t0); t0 += len(arr) / FPS
    st.append(t0); total = t0 + OUTRO
    caps = captions(st)

    def shot_frame(i, k):
        arr, mode, z0, z1, p0, p1 = shots[i]; n = len(arr); u = k / max(n - 1, 1)
        if mode == 'fit': return frame_fit(arr[k], z0 + (z1 - z0) * u, p0 + (p1 - p0) * u)
        return frame_from(arr[k], 0, z0 + (z1 - z0) * u, p0, 0.5)

    out = None
    if not preview:
        out = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                                '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p',
                                '-movflags', '+faststart', 'oncoal_reel_dan_nomusic.mp4'], stdin=subprocess.PIPE)
    last = None
    for t in (preview or [j / FPS for j in range(int(total * FPS))]):
        if t < st[-1]:
            i = max(j for j in range(len(shots)) if st[j] <= t)
            k = min(int((t - st[i]) * FPS), len(shots[i][0]) - 1)
            fr = shot_frame(i, k)
            if i > 0 and t - st[i] < 0.3:
                fr = Image.blend(shot_frame(i - 1, len(shots[i - 1][0]) - 1), fr, (t - st[i]) / 0.3)
            if shots[i][1] == 'fill':  # shade top of the full-bleed dance clip for the caption
                g = Image.linear_gradient('L').resize((W, 700)).transpose(Image.FLIP_TOP_BOTTOM).point(lambda v: int(v * 0.6))
                sh = Image.new('RGBA', (W, 700), (0, 0, 0, 0)); sh.putalpha(g); fr.alpha_composite(sh)
            else:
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
        else: fr.save(os.path.join(os.environ.get('PREVIEW_DIR', '/tmp'), f'dan_{t:05.2f}.jpg'), quality=88)
    if out:
        out.stdin.close(); out.wait()
        # the source video's own song, from its start, faded out at the end
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'oncoal_reel_dan_nomusic.mp4', '-i', MANDI, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', f'afade=t=out:st={total - 2:.2f}:d=2', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                        '-movflags', '+faststart', 'oncoal_reel_dan.mp4'], check=True)
    print(f'duration {total:.2f}s')


if __name__ == '__main__':
    render([float(x) for x in sys.argv[1:]] or None)
