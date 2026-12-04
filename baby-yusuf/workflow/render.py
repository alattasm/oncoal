#!/usr/bin/env python3
"""Baby Yusuf Adventures - Episode 01 renderer.
Composites the ORIGINAL footage (unaltered child) with overlays, timing remap,
slow-motion replay, captions, penguin, snowflakes, scoreboard and end card.
Usage: render.py SRC.mp4 AUDIO_DIR OUT.mp4 [--preview t1,t2,...]
"""
import sys, math, subprocess, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

SRC, ADIR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PREVIEW = None
if len(sys.argv) > 5 and sys.argv[4] == '--preview':
    PREVIEW = [float(x) for x in sys.argv[5].split(',')]

W, H, FPS = 1080, 1920, 30
SW, SH = 720, 1280
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
FONT_B = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
_fc = {}
def font(sz, f=FONT):
    k = (sz, f)
    if k not in _fc: _fc[k] = ImageFont.truetype(f, sz)
    return _fc[k]

NAVY = (20, 30, 70)
YEL = (255, 214, 10); CYAN = (60, 220, 255); PINK = (255, 90, 160)
RED = (230, 30, 45); WHITE = (255, 255, 255); ORANGE = (255, 150, 30); GREEN = (90, 230, 120)

# ---------------------------------------------------------------- source frames
def load_frames():
    cmd = ['ffmpeg', '-v', 'error', '-i', SRC, '-vf',
           'eq=contrast=1.06:saturation=1.18:brightness=0.01:gamma=1.02,unsharp=5:5:0.4',
           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (SW * SH * 3)
    fr = np.frombuffer(raw, np.uint8)[: n * SW * SH * 3].reshape(n, SH, SW, 3).copy()
    # remove the old burned-in caption band (source y~95-140) by heavy blur
    y0, y1 = 80, 155
    for i in range(n):
        band = Image.fromarray(fr[i, y0 - 20:y1 + 20])
        band = band.filter(ImageFilter.GaussianBlur(18))
        fr[i, y0:y1] = np.array(band)[20:20 + (y1 - y0)]
    return fr

FR = load_frames()
NF = len(FR)

def src_frame(t):
    """frame at source time t with linear blending (smooth slow-mo)."""
    x = max(0.0, min(t * FPS, NF - 1.001))
    i = int(x); a = x - i
    if a < 0.05: return FR[i]
    return (FR[i].astype(np.float32) * (1 - a) + FR[i + 1].astype(np.float32) * a).astype(np.uint8)

def place(arr, zoom=1.0, cx=0.5, cy=0.5, dx=0, dy=0):
    """crop/zoom source (720x1280) around (cx,cy) normalized and scale to 1080x1920."""
    img = Image.fromarray(arr)
    if dx or dy: zoom = max(zoom, 1.06)
    cw, ch = SW / zoom, SH / zoom
    x0 = min(max(cx * SW - cw / 2, 0), SW - cw)
    y0 = min(max(cy * SH - ch / 2, 0), SH - ch)
    x0 = min(max(x0 + dx / 1.5 / zoom, 0), SW - cw); y0 = min(max(y0 + dy / 1.5 / zoom, 0), SH - ch)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))

# ---------------------------------------------------------------- easing
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease_out_back(x):
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ease_out(x): return 1 - (1 - x) ** 3
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- text helpers
_tc = {}
def text_img(parts, size, stroke=None, fnt=FONT, shadow=True):
    """parts: list of (text, color). Returns RGBA image of one line."""
    key = (tuple(parts), size, stroke, fnt, shadow)
    if key in _tc: return _tc[key]
    f = font(size, fnt)
    sw = stroke if stroke is not None else max(4, size // 9)
    widths = [f.getbbox(t)[2] - f.getbbox(t)[0] if t.strip() else f.getlength(t) for t, _ in parts]
    widths = [f.getlength(t) for t, _ in parts]
    tw = int(sum(widths)) + sw * 2 + 16
    asc, desc = f.getmetrics()
    th = asc + desc + sw * 2 + 16
    im = Image.new('RGBA', (tw, th + 10), (0, 0, 0, 0))
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
        x = sw + 8
        for (t, c), w_ in zip(parts, widths):
            d.text((x + 5, sw + 8 + 7), t, font=f, fill=(0, 0, 0, 140), stroke_width=sw, stroke_fill=(0, 0, 0, 140))
            x += w_
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(im); x = sw + 8
    for (t, c), w_ in zip(parts, widths):
        d.text((x, sw + 8), t, font=f, fill=c, stroke_width=sw, stroke_fill=NAVY)
        x += w_
    _tc[key] = im
    return im

def parse(s, base=WHITE, hi=YEL):
    """'*word*' -> highlighted. supports {c:word} with c in y,c,p,r,g,o."""
    cmap = {'y': YEL, 'c': CYAN, 'p': PINK, 'r': RED, 'g': GREEN, 'o': ORANGE}
    out = []; i = 0; buf = ''
    while i < len(s):
        if s[i] == '{':
            j = s.index('}', i); c, w_ = s[i + 1:j].split(':', 1)
            if buf: out.append((buf, base)); buf = ''
            out.append((w_, cmap[c])); i = j + 1
        else:
            buf += s[i]; i += 1
    if buf: out.append((buf, base))
    return out

def paste_scaled(canvas, im, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01: return
    if abs(scale - 1) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.getchannel('A').point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def pop_scale(t, dur=0.28):
    if t < 0: return 0
    if t >= dur: return 1.0
    return ease_out_back(t / dur)

def fit_lines(text, size, maxw=980):
    parts = parse(text)
    im = text_img(parts, size)
    while im.width > maxw and size > 40:
        size -= 4; im = text_img(parts, size)
    return im

# ---------------------------------------------------------------- penguin
def draw_penguin(phase, wave=True, s=1.0):
    S = 2  # supersample
    w, h = int(260 * S * s), int(320 * S * s)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    k = S * s
    def E(x0, y0, x1, y1, fill, ol=None, ow=0):
        d.ellipse([x0 * k, y0 * k, x1 * k, y1 * k], fill=fill, outline=ol, width=int(ow * k))
    # flippers (rotated ellipses)
    for side in (-1, 1):
        ang = (35 + 40 * math.sin(phase * 9 + (0 if side < 0 else math.pi))) if wave else 20
        fl = Image.new('RGBA', (int(60 * k), int(130 * k)), (0, 0, 0, 0))
        ImageDraw.Draw(fl).ellipse([0, 0, 60 * k, 130 * k], fill=(25, 30, 45))
        fl = fl.rotate(side * ang, Image.BICUBIC, expand=True, center=(30 * k, 10 * k))
        px = 130 + side * 78
        im.alpha_composite(fl, (int(px * k - fl.width / 2), int(135 * k)))
    E(50, 70, 210, 290, (25, 30, 45))           # body
    E(78, 120, 182, 285, (250, 250, 255))       # belly
    E(70, 20, 190, 140, (25, 30, 45))           # head
    E(90, 55, 170, 135, (250, 250, 255))        # face
    # scarf (red, Canadian)
    d.rounded_rectangle([72 * k, 128 * k, 188 * k, 152 * k], radius=int(12 * k), fill=RED)
    d.rounded_rectangle([150 * k, 140 * k, 172 * k, 200 * k], radius=int(8 * k), fill=(200, 20, 35))
    # eyes
    blink = (math.sin(phase * 2.1) > 0.97)
    for ex in (108, 152):
        if blink:
            d.line([(ex - 10) * k, 85 * k, (ex + 10) * k, 85 * k], fill=(20, 20, 30), width=int(5 * k))
        else:
            E(ex - 12, 72, ex + 12, 98, (20, 20, 30)); E(ex - 5, 76, ex + 2, 84, WHITE)
    E(92, 98, 108, 110, (255, 160, 180)); E(152, 98, 168, 110, (255, 160, 180))  # cheeks
    d.polygon([(118 * k, 100 * k), (142 * k, 100 * k), (130 * k, 120 * k)], fill=ORANGE)  # beak
    E(80, 278, 125, 300, ORANGE); E(135, 278, 180, 300, ORANGE)  # feet
    return im.resize((w // S, h // S), Image.LANCZOS)

def bubble(text, size=46):
    t = text_img([(text, NAVY)], size, stroke=0, shadow=False)
    pad = 26
    im = Image.new('RGBA', (t.width + pad * 2, t.height + pad * 2 + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, t.height + pad * 2], radius=40, fill=WHITE, outline=NAVY, width=6)
    d.polygon([(im.width * 0.55, t.height + pad * 2 - 6), (im.width * 0.72, t.height + pad * 2 - 6),
               (im.width * 0.78, im.height - 2)], fill=WHITE, outline=NAVY)
    d.line([(im.width * 0.56, t.height + pad * 2 - 3), (im.width * 0.71, t.height + pad * 2 - 3)], fill=WHITE, width=8)
    im.alpha_composite(t, (pad, pad - 4))
    return im

# ---------------------------------------------------------------- snow
rng = random.Random(7)
FLAKES = [dict(x=rng.random() * W, y=rng.random() * H, r=rng.uniform(3, 10), v=rng.uniform(70, 190),
               ph=rng.random() * 6.28, a=rng.uniform(140, 235)) for _ in range(85)]
def draw_snow(canvas, t, intensity=1.0):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, f in enumerate(FLAKES):
        if i > len(FLAKES) * intensity: break
        y = (f['y'] + f['v'] * t) % (H + 40) - 20
        x = (f['x'] + 40 * math.sin(t * 1.3 + f['ph'])) % W
        r = f['r']
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(f['a'])))
        if r > 7:  # sparkle cross on big flakes
            d.line([x - r * 1.6, y, x + r * 1.6, y], fill=(255, 255, 255, 160), width=2)
            d.line([x, y - r * 1.6, x, y + r * 1.6], fill=(255, 255, 255, 160), width=2)
    canvas.alpha_composite(lay)

# ---------------------------------------------------------------- brand bar
def brand_bar():
    im = Image.new('RGBA', (W, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([150, 22, W - 150, 112], radius=45, fill=(20, 30, 70, 225), outline=(255, 255, 255, 230), width=4)
    t = text_img([('BABY YUSUF ', WHITE), ('ADVENTURES', YEL)], 44, stroke=0, shadow=False)
    im.alpha_composite(t, ((W - t.width) // 2, 67 - t.height // 2 - 4))
    # tiny snowflake marks
    for cx in (195, W - 195):
        for a in range(3):
            ang = a * math.pi / 3
            d.line([cx - 16 * math.cos(ang), 67 - 16 * math.sin(ang), cx + 16 * math.cos(ang), 67 + 16 * math.sin(ang)], fill=CYAN, width=5)
    ep = text_img([('EPISODE 1', NAVY)], 30, stroke=0, shadow=False)
    pill = Image.new('RGBA', (ep.width + 30, ep.height + 6), (0, 0, 0, 0))
    ImageDraw.Draw(pill).rounded_rectangle([0, 0, pill.width - 1, pill.height - 1], radius=22, fill=YEL)
    pill.alpha_composite(ep, (15, 0))
    im.alpha_composite(pill, ((W - pill.width) // 2, 104))
    return im
BRAND = brand_bar()

# ---------------------------------------------------------------- graphics pieces
def starburst(text, r=210, col=YEL):
    im = Image.new('RGBA', (r * 2 + 40, r * 2 + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = r + 20; pts = []
    for i in range(28):
        rr = r if i % 2 == 0 else r * 0.72
        a = i * math.pi * 2 / 28
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a) * 0.75))
    d.polygon(pts, fill=col, outline=RED); d.line(pts + [pts[0]], fill=RED, width=10)
    t = text_img([(text, RED)], 92, stroke=8)
    im.alpha_composite(t, (c - t.width // 2, c - t.height // 2 - 6))
    return im

def replay_badge(t):
    im = Image.new('RGBA', (560, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 559, 100], radius=26, fill=(220, 25, 40, 240), outline=WHITE, width=5)
    if int(t * 2.5) % 2 == 0: d.ellipse([28, 34, 60, 66], fill=WHITE)
    tx = text_img([('INSTANT REPLAY', WHITE)], 52, stroke=0, shadow=False)
    im.alpha_composite(tx, (80, 50 - tx.height // 2 - 4))
    sm = text_img([('SLOW-MO  0.5x', NAVY)], 30, stroke=0, shadow=False)
    pw = sm.width + 30
    d.rounded_rectangle([(560 - pw) // 2, 108, (560 + pw) // 2, 108 + sm.height + 4], radius=20, fill=YEL)
    im.alpha_composite(sm, ((560 - sm.width) // 2, 108))
    return im

def viewfinder(canvas):
    d = ImageDraw.Draw(canvas); L = 90; m = 60; c = (255, 255, 255, 230)
    for (x, y, sx, sy) in [(m, 300, 1, 1), (W - m, 300, -1, 1), (m, H - 420, 1, -1), (W - m, H - 420, -1, -1)]:
        d.line([x, y, x + sx * L, y], fill=c, width=8); d.line([x, y, x, y + sy * L], fill=c, width=8)

def scoreboard():
    w, h = 900, 330
    im = Image.new('RGBA', (w, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 14, w - 6, h + 14], radius=38, fill=(0, 0, 0, 90))
    d.rounded_rectangle([0, 0, w - 8, h], radius=38, fill=(18, 26, 64, 245), outline=YEL, width=8)
    hd = text_img([('FINAL SCORE', NAVY)], 36, stroke=0, shadow=False)
    pw = hd.width + 50
    d.rounded_rectangle([(w - pw) // 2, -2, (w + pw) // 2, hd.height + 6], radius=24, fill=YEL)
    im.alpha_composite(hd, ((w - hd.width) // 2, 0))
    rows = [('CANADIAN WINTER', '1', CYAN), ('BABY YUSUF', '0', PINK)]
    for i, (name, sc, col) in enumerate(rows):
        y = 85 + i * 115
        d.rounded_rectangle([30, y, w - 40, y + 95], radius=22, fill=(40, 55, 110))
        nm = text_img([(name, WHITE)], 56, stroke=0, shadow=False)
        im.alpha_composite(nm, (60, y + 47 - nm.height // 2 - 4))
        d.rounded_rectangle([w - 170, y + 8, w - 52, y + 87], radius=18, fill=col)
        s = text_img([(sc, NAVY)], 70, stroke=0, shadow=False)
        im.alpha_composite(s, (w - 111 - s.width // 2, y + 47 - s.height // 2 - 4))
    return im
SCORE = scoreboard()

def tbc_arrow():
    t = text_img([('TO BE CONTINUED...', NAVY)], 58, stroke=0, shadow=False)
    w = t.width + 170; h = 130
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 18), (w - 70, 18), (w - 2, h // 2), (w - 70, h - 18), (0, h - 18)], fill=YEL, outline=NAVY)
    d.line([(0, 18), (w - 70, 18), (w - 2, h // 2), (w - 70, h - 18), (0, h - 18)], fill=NAVY, width=7)
    im.alpha_composite(t, (40, h // 2 - t.height // 2 - 4))
    return im
TBC = tbc_arrow()

def rewind_icon():
    t = text_img([('REWIND', WHITE)], 64)
    im = Image.new('RGBA', (t.width + 170, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for ox in (20, 80):
        d.polygon([(ox + 60, 25), (ox, 70), (ox + 60, 115)], fill=WHITE, outline=NAVY)
    im.alpha_composite(t, (150, 70 - t.height // 2))
    return im
REW = rewind_icon()

# ---------------------------------------------------------------- timeline
# (out_start, out_end, kind, params)
SEG = [
    (0.0, 12.8, 'normal', dict(s0=0.0)),
    (12.8, 13.5, 'freeze', dict(s=12.8)),
    (13.5, 14.3, 'rewind', dict(a=12.8, b=10.8)),
    (14.3, 18.3, 'replay', dict(a=10.8, b=12.8)),
    (18.3, 22.0, 'normal', dict(s0=12.8)),
    (22.0, 26.7, 'normal', dict(s0=21.0)),
    (26.7, 29.8, 'end', dict(s=25.65)),
]
DUR = 29.8

# captions: (start, end, text, y)
CAPS = [
    (0.45, 1.9, 'MEET {y:BABY YUSUF}!'),
    (1.9, 3.15, "CANADA'S {c:SMALLEST}"),
    (3.15, 4.75, 'AND {p:BRAVEST} EXPLORER!'),
    (4.85, 6.15, "TODAY'S {y:MISSION}..."),
    (6.15, 8.15, '{c:CONQUER} THE {y:WINTER}!'),
    (8.3, 9.85, 'LOOKING GOOD, {g:BUDDY}!'),
    (9.95, 11.05, 'WAIT A MINUTE...'),
    (11.05, 12.8, '{y:HOUSTON}, WE HAVE A {r:PROBLEM}!'),
    (16.55, 18.3, 'OH NO! THE {c:SNOW WINS}!'),
    (18.55, 21.6, "DON'T WORRY, HE'S {g:TOTALLY FINE}!"),
]
CAP_Y = 1430

def shake(t, events, amp=18, dur=0.35):
    dx = dy = 0
    for e in events:
        u = t - e
        if 0 <= u < dur:
            k = (1 - u / dur) * amp
            dx += k * math.sin(u * 90); dy += k * math.cos(u * 77)
    return dx, dy

def render(t):
    seg = next(s for s in SEG if s[0] <= t < s[1]) if t < DUR else SEG[-1]
    o0, o1, kind, p = seg; u = t - o0
    if kind == 'normal':
        st = p['s0'] + u
        zoom, cx, cy = 1.0, 0.5, 0.5
        if o0 == 0.0 and 11.0 <= st < 12.8:   # punch-in during the real fall
            z = smooth((st - 11.0) / 0.5)
            zoom, cx, cy = 1.0 + 0.25 * z, 0.5 - 0.1 * z, 0.5 + 0.12 * z
        if o0 == 22.0:                         # gentle push on the smiling face
            zoom = 1.0 + 0.10 * smooth(u / 4.7)
            cy = 0.5
        dx, dy = shake(t, [11.95])
        img = place(src_frame(st), zoom, cx, cy, dx, dy)
    elif kind == 'freeze':
        z = 1.25 + 0.3 * ease_out(clamp(u / 0.25))
        dx, dy = shake(t, [12.8], amp=14, dur=0.3)
        img = place(src_frame(p['s']), z, 0.4, 0.62, dx, dy)
        img = ImageEnhance.Color(img).enhance(0.75)
    elif kind == 'rewind':
        st = p['a'] + (p['b'] - p['a']) * (u / (o1 - o0))
        img = place(src_frame(st), 1.0)
        a = np.array(img)
        rr = random.Random(int(t * 1000))
        for _ in range(9):   # VHS tracking lines
            y = rr.randrange(0, H - 40); hh = rr.randrange(6, 28); sh = rr.randrange(-60, 60)
            a[y:y + hh] = np.roll(a[y:y + hh], sh, axis=1)
            a[y:y + 3] = np.clip(a[y:y + 3].astype(int) + 70, 0, 255)
        img = Image.fromarray(a)
        img = ImageEnhance.Color(img).enhance(0.55)
    elif kind == 'replay':
        st = p['a'] + (p['b'] - p['a']) * (u / (o1 - o0))
        z = 1.55 + 0.15 * smooth(u / 4.0)
        # follow Yusuf as he tips forward (left & down in frame)
        cx = 0.42 - 0.08 * smooth((st - 11.0) / 1.2)
        cy = 0.52 + 0.12 * smooth((st - 11.0) / 1.2)
        dx, dy = shake(t, [16.5], amp=16)
        img = place(src_frame(st), z, cx, cy, dx, dy)
    else:  # end card
        z = 1.0 + 0.05 * smooth(u / 3)
        img = place(src_frame(p['s']), z)
        sep = clamp(u / 0.5)
        g = img.convert('L').convert('RGB')
        sepia = Image.merge('RGB', [c.point(lambda v, m=m: min(255, int(v * m))) for c, m in zip(g.split(), (1.08, 0.92, 0.72))])
        img = Image.blend(img, sepia, 0.75 * sep)

    cv = img.convert('RGBA')

    # vignette-ish top gradient for brand bar legibility
    if kind != 'end':
        draw_snow(cv, t, 1.0 if kind != 'replay' else 0.6)
    else:
        draw_snow(cv, t, 0.5)

    if kind == 'replay': viewfinder(cv)

    # ---- hook title 0..4.7
    if t < 4.75:
        a = 1.0 if t < 4.45 else clamp((4.75 - t) / 0.3)
        l1 = text_img([('MISSION:', YEL)], 96)
        if t > 0: pass
        l2 = fit_lines('CONQUER', 150)
        l3 = fit_lines('{c:CANADIAN} WINTER!', 104, 1000)
        bob = 6 * math.sin(t * 5)
        paste_scaled(cv, l1, W / 2, 360 + bob, pop_scale(t - 0.05), -3, a)
        paste_scaled(cv, l2, W / 2, 485 + bob, pop_scale(t - 0.25), 2, a)
        paste_scaled(cv, l3, W / 2, 620 + bob, pop_scale(t - 0.45), -2, a)

    # ---- penguin 7.2..11.0 (bottom-right, away from Yusuf's face)
    if 7.2 <= t < 11.1:
        u2 = t - 7.2
        enter = ease_out_back(clamp(u2 / 0.45)); leave = clamp((11.1 - t) / 0.35)
        hop = abs(math.sin(u2 * 7)) * 34
        x = W + 160 - (W + 160 - 860) * enter
        y = 1560 - hop + (1 - leave) * 400
        pg = draw_penguin(u2)
        cv.alpha_composite(pg, (int(x - pg.width / 2), int(y - pg.height / 2)))
        if 7.7 <= t < 10.9:
            b = bubble('GO YUSUF, GO!')
            paste_scaled(cv, b, 760, 1300 - hop * 0.3, pop_scale(t - 7.7), 3)

    # ---- UH-OH burst on freeze
    if 12.8 <= t < 13.55:
        paste_scaled(cv, starburst('UH-OH!'), W / 2, 520, pop_scale(t - 12.8, 0.22), -6)

    if 13.5 <= t < 14.3:
        paste_scaled(cv, REW, W / 2, 440, 1.0, 0, 1.0 if int(t * 6) % 2 == 0 else 0.6)

    if 14.3 <= t < 18.3:
        paste_scaled(cv, replay_badge(t), W / 2, 420, pop_scale(t - 14.3), -2)
        if 15.95 <= t < 16.9:
            paste_scaled(cv, starburst('BOING!', 170, CYAN), 300, 640, pop_scale(t - 15.95, 0.2), 8)
        if 16.45 <= t < 17.4:
            paste_scaled(cv, starburst('POOF!', 170, WHITE), 780, 720, pop_scale(t - 16.45, 0.2), -8)

    # ---- real-time fall sound word (first pass)
    if 11.6 <= t < 12.5:
        paste_scaled(cv, starburst('BOING!', 150, CYAN), 820, 560, pop_scale(t - 11.6, 0.2), 10)

    # ---- scoreboard 22.0..26.7
    if 22.0 <= t < 26.7:
        u3 = t - 22.0
        drop = ease_out_back(clamp(u3 / 0.5))
        y = -250 + (530 + 250) * drop
        sc = SCORE
        if u3 > 1.6:  # "0" pulse
            pass
        paste_scaled(cv, sc, W / 2, y, 1.0, 0, 1.0 if t < 26.45 else clamp((26.7 - t) / 0.25))

    # ---- end card
    if kind == 'end':
        u4 = t - 26.7
        paste_scaled(cv, text_img(parse("HE'LL BE {y:BACK}!"), 120), W / 2, 420, pop_scale(u4 - 0.1, 0.35), -3)
        x = -TBC.width / 2 + (TBC.width / 2 + 40) * ease_out(clamp((u4 - 0.6) / 0.4))
        cv.alpha_composite(TBC, (int(x), 1270)) if u4 > 0.6 else None
        if u4 > 1.1:
            tg = text_img(parse('Little Boy, {y:Big Adventures!}'), 60, fnt=FONT_B)
            paste_scaled(cv, tg, W / 2, 1480, pop_scale(u4 - 1.1), 0)
        if u4 > 1.6:
            sb = text_img([('EPISODE 2 COMING SOON', WHITE)], 44)
            paste_scaled(cv, sb, W / 2, 1580, pop_scale(u4 - 1.6), 0)

    # ---- captions
    for (a_, b_, txt) in CAPS:
        if a_ <= t < b_:
            im = fit_lines(txt, 84)
            k = pop_scale(t - a_, 0.22)
            paste_scaled(cv, im, W / 2, CAP_Y, 0.85 + 0.15 * k if k > 0 else 0)

    # ---- brand bar (always) – also hides the old caption area
    cv.alpha_composite(BRAND, (0, 120))

    # fade from/to black
    out = cv.convert('RGB')
    if t < 0.25: out = ImageEnhance.Brightness(out).enhance(t / 0.25)
    if t > DUR - 0.4: out = ImageEnhance.Brightness(out).enhance(max(0, (DUR - t) / 0.4))
    return out

if PREVIEW:
    for tt in PREVIEW:
        render(tt).save(f'{OUT}_{tt:05.2f}.jpg', quality=88)
    sys.exit()

N = int(DUR * FPS)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                        '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                        '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
for i in range(N):
    enc.stdin.write(render(i / FPS).tobytes())
    if i % 90 == 0: print(f'frame {i}/{N}', flush=True)
enc.stdin.close(); enc.wait()
print('done video')
