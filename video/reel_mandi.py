"""OnCoal Instagram reel (1080x1920, 30 fps) from real kitchen footage: lamb mandi falling off the bone + shawaya chicken.

Usage:  python3 reel_mandi.py            -> renders oncoal_reel_mandi_nomusic.mp4
        python3 reel_mandi.py 2 9.5 ...  -> saves preview stills to $PREVIEW_DIR (default /tmp)
Then:   VIDEO=oncoal_reel_mandi_nomusic.mp4 ./mux.sh music_pro2.wav oncoal_reel_mandi.mp4
"""
import os, subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

os.chdir(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
ORANGE, GOLD, CREAM = (236, 146, 70), (246, 196, 120), (246, 236, 222)
LAMB, CHICKEN = 'assets/footage/lamb_mandi_trays.mp4', 'assets/footage/shawaya_tray.mp4'

# (source, src_start, src_end, speed, zoom_from, zoom_to, focus_x, focus_y)  focus = 0..1 in source frame
SHOTS = [
    (LAMB, 0.0, 3.0, 1.0, 1.10, 1.20, 0.50, 0.60),     # hook: hands working the lamb
    (LAMB, 3.0, 5.6, 0.5, 1.25, 1.55, 0.45, 0.62),     # slow-mo close-up: meat pulling off the bone
    (LAMB, 6.5, 10.0, 1.0, 1.05, 1.25, 0.45, 0.70),    # full lamb tray
    (CHICKEN, 0.0, 4.5, 1.0, 1.05, 1.15, 0.50, 0.55),  # shawaya placed on the rice
    (CHICKEN, 4.5, 9.4, 0.7, 1.15, 1.45, 0.55, 0.50),  # slow push-in on the grilled chicken
]
OUTRO = 5.0


def font(name, size, var=None):
    f = ImageFont.truetype(f'fonts/{name}.ttf', size, layout_engine=ImageFont.Layout.RAQM)
    if var: f.set_variation_by_name(var)
    return f


def text_img(s, f, fill, rtl=False):
    kw = {'direction': 'rtl', 'language': 'ar'} if rtl else {}
    pad = 50
    l, t, r, b = f.getbbox(s, **kw)
    im = Image.new('RGBA', (r - l + pad * 2, b - t + pad * 2))
    ImageDraw.Draw(im).text((pad - l, pad - t), s, font=f, fill=fill, **kw)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel('A').point(lambda v: v * 0.85))
    out = Image.new('RGBA', im.size)
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (0, 6))
    out.alpha_composite(im)
    return out

ar = lambda s, size, fill=CREAM: text_img(s, font('Cairo', size, 'Black'), fill, rtl=True)
en = lambda s, size, fill=ORANGE: text_img(s, font('Montserrat', size, 'Bold'), fill)
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3


def put(frame, im, cx, cy, alpha=1.0, dy=0):
    if alpha <= 0.01: return
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    frame.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2 + dy)))


def read_shot(src, a, b, speed):
    vf = f"trim={a}:{b},setpts=(PTS-STARTPTS)/{speed},fps={FPS},scale=1080:-2:flags=lanczos"
    if speed < 1: vf = vf.replace(f',fps={FPS}', f',minterpolate=fps={FPS}:mi_mode=blend')
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       capture_output=True, check=True)
    probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height',
                            '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.split(',')
    sw, sh = int(probe[0]), int(probe[1])
    h = round(1080 * sh / sw / 2) * 2
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, 1080, 3)


def frame_from(arr, t, z, fx, fy):
    im = Image.fromarray(arr)
    s = max(W / im.width, H / im.height) * z
    im = im.resize((int(im.width * s), int(im.height * s)), Image.BICUBIC)
    x = min(max(int(im.width * fx - W / 2), 0), im.width - W)
    y = min(max(int(im.height * fy - H / 2), 0), im.height - H)
    im = im.crop((x, y, x + W, y + H))
    im = ImageEnhance.Color(im).enhance(1.18)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    return im.convert('RGBA')


# captions: (start, end, [(image, y)])
def build_captions(starts):
    s = starts
    return [
        (s[0] + 0.2, s[2] - 0.2, [(ar('لحم المندي الأصيل', 104), 320), (ar('عند أهل المندي', 92, GOLD), 450),
                                  (en('AUTHENTIC LAMB MANDI', 48, CREAM), 560)]),
        (s[2] + 0.2, s[3] - 0.1, [(ar('مندي لحم', 120), 330), (en('LAMB MANDI', 60, GOLD), 455)]),
        (s[3] + 0.2, s[5] - 0.2, [(ar('دجاج شواية', 120), 330), (en('SHAWAYA CHICKEN', 60, GOLD), 455)]),
    ]


def outro(bg, t, english=False):
    f = bg.filter(ImageFilter.GaussianBlur(28))
    f = ImageEnhance.Brightness(f).enhance(0.35)
    logo = Image.open('assets/logo_ig.jpg').convert('RGBA').resize((520, 520), Image.LANCZOS)
    m = Image.new('L', logo.size, 0); ImageDraw.Draw(m).ellipse((4, 4, 516, 516), fill=255); logo.putalpha(m)
    k = ease(t / 0.6)
    put(f, logo, W / 2, 640, k, dy=40 * (1 - k))
    lines = [(en('ON COAL WELCOMES YOU', 60, CREAM), 990, 0.3) if english else (ar('مطعم On Coal يرحب بزبائنه الكرام', 62), 990, 0.3),
             (en('MANDI · KABSA · MADGHOUT', 62, GOLD), 1100, 0.6) if english else (ar('زيارتكم شرف لنا', 84, GOLD), 1100, 0.6),
             (en('464 ALBERT ST, WATERLOO', 46, CREAM), 1230, 0.9),
             (en('DINE-IN  ·  PICK-UP  ·  DELIVERY', 36, GOLD), 1310, 1.1),
             (en('(548) 288-5555', 46, ORANGE), 1400, 1.3)]
    for im, y, d in lines:
        k = ease((t - d) / 0.5)
        put(f, im, W / 2, y, k, dy=30 * (1 - k))
    return f


def render(preview_times=None):
    shots, starts, t0 = [], [], 0.0
    for src, a, b, sp, z0, z1, fx, fy in SHOTS:
        arr = read_shot(src, a, b, sp)
        shots.append((arr, z0, z1, fx, fy)); starts.append(t0); t0 += len(arr) / FPS
    starts.append(t0)
    total = t0 + OUTRO
    caps = build_captions(starts)
    last = None
    out = None
    if not preview_times:
        out = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                                '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18',
                                '-pix_fmt', 'yuv420p', '-movflags', '+faststart', 'oncoal_reel_mandi_nomusic.mp4'],
                               stdin=subprocess.PIPE)
    times = preview_times or [i / FPS for i in range(int(total * FPS))]
    for t in times:
        i = max(j for j in range(len(shots)) if starts[j] <= t) if t < starts[-1] else None
        if i is not None:
            arr, z0, z1, fx, fy = shots[i]
            n = len(arr); k = min(int((t - starts[i]) * FPS), n - 1)
            fr = frame_from(arr[k], t, z0 + (z1 - z0) * k / max(n - 1, 1), fx, fy)
            # quick crossfade into each new shot
            if i > 0 and t - starts[i] < 0.25:
                pa, pz0, pz1, pfx, pfy = shots[i - 1]
                prev = frame_from(pa[-1], t, pz1, pfx, pfy)
                fr = Image.blend(prev, fr, (t - starts[i]) / 0.25)
            last = fr
            # dark gradient at top for caption legibility
            g = Image.linear_gradient('L').resize((W, 760)).transpose(Image.FLIP_TOP_BOTTOM).point(lambda v: int(v * 0.6))
            shade = Image.new('RGBA', (W, 760), (0, 0, 0, 0)); shade.putalpha(g)
            fr.alpha_composite(shade)
            for a, b, items in caps:
                if a <= t <= b:
                    k_in, k_out = ease((t - a) / 0.4), ease((b - t) / 0.3)
                    for im, y in items:
                        put(fr, im, W / 2, y, min(k_in, k_out), dy=40 * (1 - k_in))
        else:
            if last is None:
                arr, z0, z1, fx, fy = shots[-1]; last = frame_from(arr[-1], t, z1, fx, fy)
            fr = outro(last.copy(), t - starts[-1])
            if t - starts[-1] < 0.3:
                fr = Image.blend(last, fr, (t - starts[-1]) / 0.3)
        fr = fr.convert('RGB')
        if out: out.stdin.write(fr.tobytes())
        else: fr.save(os.path.join(os.environ.get('PREVIEW_DIR', '/tmp'), f'reel_{t:05.2f}.jpg'), quality=88)
    if out:
        out.stdin.close(); out.wait()
    print(f'duration {total:.2f}s')


if __name__ == '__main__':
    render([float(x) for x in sys.argv[1:]] or None)
