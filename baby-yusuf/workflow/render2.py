#!/usr/bin/env python3
"""Baby Yusuf Adventures - Episode 01 (v2: action + songs + comedy).
Usage: render2.py SRC.mp4 AUDIO_DIR OUT.mp4 [--preview t1,t2,...]
Uses ONLY the real footage of Yusuf; everything else is overlays/timing.
"""
from yusuf_lib import *
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf'
HUDG = (80, 255, 140)

# ------------------------------------------------------------- timeline
# kind, out_start, out_end, src mapping: (src_start, rate) or freeze src
SEG = [
    (0.0, 1.2, 'play', dict(s0=10.15, r=1.0)),            # teaser
    (1.2, 2.0, 'freeze', dict(s=11.35, z0=1.0, z1=1.35, cx=0.42, cy=0.6)),  # WAIT FOR IT
    (2.0, 2.6, 'rewind', dict(a=11.35, b=0.0)),
    (2.6, 8.0, 'intro', dict(s0=22.6, r=0.55)),            # theme song + agent card
    (8.0, 13.4, 'mission', dict(s0=0.0, r=1.0)),           # spy HUD
    (13.4, 15.5, 'ff', dict(s0=5.4, r=2.0)),               # fast forward x2
    (15.5, 17.5, 'play', dict(s0=9.6, r=0.7)),             # suspense slow-mo
    (17.5, 19.4, 'play', dict(s0=11.0, r=1.0)),            # the real fall
    (19.4, 20.2, 'freeze', dict(s=12.85, z0=1.25, z1=1.6, cx=0.4, cy=0.62)),  # UH-OH
    (20.2, 24.7, 'replay', dict(a=10.9, b=12.7)),          # 0.4x replay
    (24.7, 26.5, 'triple', dict(a=11.55, b=12.15)),        # x3 replay
    (26.5, 30.0, 'play', dict(s0=12.9, r=1.0)),            # gets up
    (30.0, 36.7, 'score', dict(s0=21.0, r=0.7)),           # scoreboard + award
    (36.7, 37.8, 'freeze', dict(s=25.65, z0=1.0, z1=1.04, cx=0.5, cy=0.5)),
    (37.8, 43.4, 'end', dict(s=25.65)),
]
DUR = 43.4

CAPS = [
    (8.15, 9.4, '{g:AGENT YUSUF}.'), (9.4, 10.25, 'AGE: {p:TINY}.'),
    (10.25, 13.3, 'MISSION: {c:CONQUER} THE {y:WINTER}!'),
    (13.4, 14.6, "HE'S {y:MOVING}!"), (14.6, 15.95, "HE'S {p:GROOVING}!"),
    (16.0, 17.7, 'SLOWLY... {c:CAREFULLY}...'),
    (17.75, 19.4, '{y:HOUSTON}, WE HAVE A {r:PROBLEM}!'),
    (20.25, 21.6, "LET'S SEE THAT {y:AGAIN}!"),
    (24.75, 26.5, '{y:AGAIN}! {p:AGAIN}! {c:AGAIN}!'),
    (26.6, 28.1, "BUT WAIT... HE'S {g:GETTING UP}!"), (28.1, 29.9, 'WHAT A {y:CHAMPION}!'),
    (34.4, 35.7, 'BUT IN {p:CUTENESS}...'), (35.7, 37.8, 'BABY YUSUF {y:WINS}!'),
]
AWARD = 36.1 if AR else 35.65
if AR:
    CAPS = [
        (8.15, 9.6, '{g:العميل يوسف}.'), (9.6, 10.7, 'العمر: {p:صغنون}'),
        (10.7, 13.3, 'المهمة: {c:يهزم} {y:شتاء كندا}!'),
        (13.4, 14.6, '{y:يمشي}!'), (14.6, 15.95, '{p:يتمخطر}! شوفوا الستايل'),
        (16.0, 17.7, 'شوي شوي... {c:على مهلك}'),
        (17.75, 19.4, 'يا جماعة... عندنا {r:مشكلة}!'),
        (20.25, 21.6, 'نعيدها {y:مرة ثانية}!'),
        (24.75, 26.5, '{y:مرة}! {p:مرتين}! {c:ثلاث مرات}!'),
        (26.6, 28.1, 'لحظة لحظة... {g:قام}!'), (28.1, 29.9, 'يا سلام عليك يا {y:بطل}!'),
        (34.4, 35.6, 'بس في {p:الكيوتنس}...'), (35.6, 37.8, 'يوسف هو {y:الفايز}!'),
    ]
LYRICS = [(2.6, 4.05, 'BABY {y:YUSUF}!'), (4.05, 5.5, 'BABY {p:YUSUF}!'), (5.5, 8.0, 'LITTLE BOY, {c:BIG ADVENTURES}!')]
CAP_Y = 1440

# ------------------------------------------------------------- new graphics
def speed_lines(canvas, t, cx=W / 2, cy=H / 2, n=46, alpha=150):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rr = random.Random(int(t * 15))
    for _ in range(n):
        a = rr.random() * 6.283; r0 = rr.uniform(420, 620); r1 = r0 + rr.uniform(250, 700)
        w = rr.randint(3, 9)
        d.line([cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)],
               fill=(255, 255, 255, alpha), width=w)
    canvas.alpha_composite(lay)

def agent_card(t):
    w, h = 900, 470
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 20, w - 1, h - 1], radius=36, fill=(18, 26, 64, 238), outline=CYAN, width=7)
    tg = text_img([(T('AGENT PROFILE'), NAVY)], 36, stroke=0, shadow=False)
    tx0 = (w - 80 - tg.width) if AR else 40
    d.rounded_rectangle([tx0, 0, tx0 + tg.width + 40, tg.height + 8], radius=22, fill=CYAN)
    im.alpha_composite(tg, (tx0 + 20, 2))
    nm = text_img([(T('BABY YUSUF'), YEL)], 66, stroke=0, shadow=False)
    im.alpha_composite(nm, ((w - 45 - nm.width) if AR else 45, 66))
    ag = text_img([(T('AGE: TINY  •  HOME: CANADA'), WHITE)], 32, stroke=0, shadow=False, fnt=FONT_B)
    im.alpha_composite(ag, ((w - 48 - ag.width) if AR else 48, 150))
    stats = [(T('CUTENESS'), 1.0, PINK, '100'), (T('BRAVERY'), 1.0, CYAN, '100'), (T('SNOW SKILLS'), 0.04, ORANGE, '3')]
    for i, (lab, v, col, num) in enumerate(stats):
        y = 220 + i * 78
        lt = text_img([(lab, WHITE)], 34, stroke=0, shadow=False)
        im.alpha_composite(lt, ((w - 48 - lt.width) if AR else 48, y))
        x0, x1 = (140, 540) if AR else (360, 760)
        d.rounded_rectangle([x0, y + 6, x1, y + 44], radius=19, fill=(50, 62, 110))
        fill = v * ease_out(clamp((t - 0.35 - i * 0.55) / 0.5))
        if fill > 0.01:
            d.rounded_rectangle([x0, y + 6, x0 + max(38, (x1 - x0) * fill), y + 44], radius=19, fill=col)
        if t > 0.35 + i * 0.55 + 0.4:
            blink = not (i == 2 and int(t * 4) % 2)
            nt = text_img([(num, col if blink else WHITE)], 40, stroke=0, shadow=False)
            im.alpha_composite(nt, (40 if AR else 785, y - 2))
    return im

def thermometer(t):
    im = Image.new('RGBA', (170, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([55, 10, 115, 320], radius=30, fill=WHITE, outline=NAVY, width=7)
    d.ellipse([30, 280, 140, 390], fill=CYAN, outline=NAVY, width=7)
    d.rounded_rectangle([72, 250, 98, 320], radius=12, fill=CYAN)
    for y in range(50, 260, 40): d.line([95, y, 112, y], fill=NAVY, width=4)
    lab = text_img([('-25°C', CYAN)], 46)
    out = Image.new('RGBA', (260, 500), (0, 0, 0, 0))
    out.alpha_composite(im, (45, 0)); out.alpha_composite(lab, (130 - lab.width // 2, 395))
    return out

def hud(canvas, t):
    u = t - 8.0
    d = ImageDraw.Draw(canvas)
    L, m, c = 80, 50, HUDG + (230,)
    for (x, y, sx, sy) in [(m, 290, 1, 1), (W - m, 290, -1, 1), (m, H - 380, 1, -1), (W - m, H - 380, -1, -1)]:
        d.line([x, y, x + sx * L, y], fill=c, width=7); d.line([x, y, x, y + sy * L], fill=c, width=7)
    lines = ['> MISSION: CONQUER WINTER', '> AGENT:   BABY YUSUF', '> TEMP:    -25°C  BRRR!', '> STATUS:  SUPER BRAVE']
    if AR: lines = ['- المهمة: هزيمة الشتاء', '- العميل: بيبي يوسف', '- الحرارة: 25 تحت الصفر!', '- الحالة: شجاع جداً']
    f = font(32, KUFI) if AR else font(38, MONO); budget = int(u * 28)
    box = Image.new('RGBA', (700, 250), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
    bd.rounded_rectangle([0, 0, 699, 249], radius=18, fill=(0, 20, 10, 170), outline=HUDG + (200,), width=3)
    for i, ln in enumerate(lines):
        shown = ln[:max(0, budget)]; budget -= len(ln) + 4
        if shown:
            cur = '█' if (budget < 0 and int(t * 3) % 2 == 0) else ''
            if AR: bd.text((678, 12 + i * 58), shown, font=f, fill=HUDG + (255,), anchor='ra', direction='rtl')
            else: bd.text((22, 18 + i * 56), shown + cur, font=f, fill=HUDG + (255,))
    canvas.alpha_composite(box, (70, 330))
    if int(t * 2) % 2 == 0:
        d.ellipse([W - 250, 322, W - 222, 350], fill=(255, 40, 40, 255))
    d.text((W - 210, 315 - (8 if AR else 0)), T('LIVE'), font=font(34, KUFI) if AR else font(40, MONO), fill=(255, 255, 255, 255))
    th = thermometer(t)
    jit = 4 * math.sin(t * 60)
    paste_scaled(canvas, th, W - 160 + jit, 760, 0.85 * pop_scale(u - 0.6), 0)

def ff_badge(t):
    im = Image.new('RGBA', (300, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 299, 119], radius=30, fill=(255, 214, 10, 240), outline=NAVY, width=6)
    for ox in (30, 85):
        d.polygon([(ox, 25), (ox + 55, 60), (ox, 95)], fill=NAVY)
    tx = text_img([('x2', NAVY)], 64, stroke=0, shadow=False)
    im.alpha_composite(tx, (165, 60 - tx.height // 2 - 6))
    return im

def big_wobble(text, t, col=YEL, size=150):
    im = text_img([(text, col)], size, stroke=14)
    return im

def medal(t):
    w = 760; im = Image.new('RGBA', (w, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = w // 2
    d.polygon([(cx - 120, 0), (cx - 30, 0), (cx + 40, 220), (cx - 50, 220)], fill=RED)
    d.polygon([(cx + 120, 0), (cx + 30, 0), (cx - 40, 220), (cx + 50, 220)], fill=(40, 90, 230))
    # rotating rays
    rays = Image.new('RGBA', (w, 720), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays)
    for i in range(16):
        a = i * math.pi / 8 + t * 0.8
        rd.polygon([(cx, 330), (cx + 380 * math.cos(a - 0.09), 330 + 380 * math.sin(a - 0.09)),
                    (cx + 380 * math.cos(a + 0.09), 330 + 380 * math.sin(a + 0.09))], fill=(255, 240, 150, 90))
    im = Image.alpha_composite(rays, im); d = ImageDraw.Draw(im)
    d.ellipse([cx - 150, 180, cx + 150, 480], fill=(255, 200, 30), outline=(200, 130, 0), width=12)
    d.ellipse([cx - 115, 215, cx + 115, 445], outline=(255, 235, 140), width=6)
    # star
    pts = []
    for i in range(10):
        r = 80 if i % 2 == 0 else 34; a = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + r * math.cos(a), 330 + r * math.sin(a)))
    d.polygon(pts, fill=(255, 245, 200), outline=(200, 130, 0))
    t1 = text_img([(TR_CUTE if AR else 'CUTENESS', PINK)], 74); t2 = text_img([(T('CHAMPION!'), YEL)], 86)
    im.alpha_composite(t1, (cx - t1.width // 2, 470)); im.alpha_composite(t2, (cx - t2.width // 2, 545 if not AR else 555))
    return im

CONF_RNG = random.Random(3)
CONF = [dict(x=CONF_RNG.uniform(0, W), vy=CONF_RNG.uniform(350, 750), vx=CONF_RNG.uniform(-120, 120),
             c=CONF_RNG.choice([YEL, PINK, CYAN, GREEN, ORANGE, RED, WHITE]), s=CONF_RNG.uniform(14, 28),
             sp=CONF_RNG.uniform(3, 9), y0=CONF_RNG.uniform(-900, -50)) for _ in range(140)]
def confetti(canvas, u):
    if u < 0: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for p in CONF:
        y = p['y0'] + p['vy'] * u; x = p['x'] + p['vx'] * u + 30 * math.sin(u * p['sp'])
        if -40 < y < H + 40:
            s = p['s']; sq = abs(math.cos(u * p['sp'])) * s * 0.6 + 3
            d.rectangle([x - s / 2, y - sq / 2, x + s / 2, y + sq / 2], fill=p['c'] + (255,))
    canvas.alpha_composite(lay)

def subscribe_btn(u):
    im = Image.new('RGBA', (640, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 10, 639, 140], radius=65, fill=RED, outline=WHITE, width=6)
    tx = text_img([(T('SUBSCRIBE'), WHITE)], 64, stroke=0, shadow=False)
    im.alpha_composite(tx, (120, 75 - tx.height // 2 - 6))
    # bell
    rot = 22 * math.sin(u * 14) * math.exp(-max(0, u - 0.3) * 1.5)
    bell = Image.new('RGBA', (90, 90), (0, 0, 0, 0)); bdr = ImageDraw.Draw(bell)
    bdr.pieslice([12, 8, 78, 80], 180, 360, fill=YEL); bdr.rectangle([12, 44, 78, 64], fill=YEL)
    bdr.polygon([(4, 70), (86, 70), (78, 58), (12, 58)], fill=YEL); bdr.ellipse([36, 68, 54, 86], fill=YEL)
    bell = bell.rotate(rot, Image.BICUBIC, center=(45, 10))
    im.alpha_composite(bell, (22, 30))
    return im

# ------------------------------------------------------------- render
def seg_at(t):
    for s in SEG:
        if s[0] <= t < s[1]: return s
    return SEG[-1]

def render(t):
    o0, o1, kind, p = seg_at(t); u = t - o0; D = o1 - o0
    sat = 1.0
    if kind in ('play', 'mission', 'ff', 'score', 'intro'):
        st = p['s0'] + u * p['r']
        zoom, cx, cy = 1.0, 0.5, 0.5
        if kind == 'intro':   # beat pulse at 125 bpm
            bt = (u % 0.48)
            zoom = 1.22 + 0.05 * math.exp(-bt * 9); cy = 0.6
        if kind == 'play' and o0 == 15.5:   # slow push-in during suspense
            zoom = 1.0 + 0.18 * smooth(u / D); cx, cy = 0.45, 0.55
        if kind == 'play' and o0 == 17.5:
            z = smooth((st - 11.0) / 0.6)
            zoom, cx, cy = 1.18 + 0.12 * z, 0.45 - 0.05 * z, 0.55 + 0.07 * z
        if kind == 'score':
            zoom = 1.0 + 0.12 * smooth(u / D)
        dx, dy = shake(t, [18.3], 20)
        img = place(src_frame(st), zoom, cx, cy, dx, dy)
    elif kind == 'freeze':
        z = p['z0'] + (p['z1'] - p['z0']) * ease_out(clamp(u / 0.3))
        dx, dy = shake(t, [19.4], 14, 0.3)
        img = place(src_frame(p['s']), z, p['cx'], p['cy'], dx, dy)
        if o0 in (1.2, 19.4): sat = 0.7
    elif kind == 'rewind':
        st = p['a'] + (p['b'] - p['a']) * (u / D)
        a = np.array(place(src_frame(st), 1.0)); rr = random.Random(int(t * 1000))
        for _ in range(10):
            y = rr.randrange(0, H - 40); hh = rr.randrange(6, 28); sh = rr.randrange(-60, 60)
            a[y:y + hh] = np.roll(a[y:y + hh], sh, axis=1)
            a[y:y + 3] = np.clip(a[y:y + 3].astype(int) + 70, 0, 255)
        img = Image.fromarray(a); sat = 0.5
    elif kind == 'replay':
        st = p['a'] + (p['b'] - p['a']) * (u / D)
        z = 1.55 + 0.15 * smooth(u / D)
        cx = 0.42 - 0.08 * smooth((st - 11.0) / 1.2); cy = 0.52 + 0.12 * smooth((st - 11.0) / 1.2)
        dx, dy = shake(t, [22.7], 16)
        img = place(src_frame(st), z, cx, cy, dx, dy)
    elif kind == 'triple':
        k = min(2, int(u / 0.6)); v = (u - k * 0.6) / 0.6
        st = p['a'] + (p['b'] - p['a']) * v
        z = [1.3, 1.65, 2.0][k]
        img = place(src_frame(st), z, 0.38, 0.62)
    else:  # end
        z = 1.04 + 0.04 * smooth(u / D)
        img = place(src_frame(p['s']), z)
        g = img.convert('L').convert('RGB')
        sepia = Image.merge('RGB', [c.point(lambda v_, m=m: min(255, int(v_ * m))) for c, m in zip(g.split(), (1.08, 0.92, 0.72))])
        img = Image.blend(img, sepia, 0.7 * clamp(u / 0.4))
    if sat != 1.0: img = ImageEnhance.Color(img).enhance(sat)
    cv = img.convert('RGBA')

    draw_snow(cv, t, 0.5 if kind in ('replay', 'triple', 'end') else 1.0)

    # ---- speed lines on action beats
    if kind in ('ff', 'triple') or (19.4 <= t < 19.9) or (1.2 <= t < 1.5):
        speed_lines(cv, t, alpha=120 if kind == 'ff' else 170)

    # ---- teaser
    if 1.2 <= t < 2.0:
        paste_scaled(cv, fit_lines(T('WAIT FOR IT...'), 120, 900), W / 2, 560, pop_scale(t - 1.2, 0.25), -4)
    if 2.0 <= t < 2.6:
        paste_scaled(cv, REW, W / 2, 470, 1.0, 0, 1.0 if int(t * 8) % 2 == 0 else 0.6)

    # ---- intro: theme song + agent card
    if kind == 'intro':
        for (a_, b_, txt) in LYRICS:
            if a_ <= t < b_:
                k = pop_scale(t - a_, 0.22)
                bounce = 1 + 0.05 * math.exp(-(u % 0.48) * 9)
                paste_scaled(cv, fit_lines(txt, 100), W / 2, 430, k * bounce, -3 + 6 * ((int(u / 0.48)) % 2))
        if t >= 4.4:
            card = agent_card(t - 4.4)
            k = ease_out_back(clamp((t - 4.4) / 0.45))
            card = card.resize((int(card.width * 0.86), int(card.height * 0.86)), Image.LANCZOS)
            cv.alpha_composite(card, (int(W / 2 - card.width / 2), int(H + 50 - (H + 50 - 1420) * k)))

    # ---- mission HUD
    if kind == 'mission': hud(cv, t)

    # ---- fast forward + dancing penguin
    if kind == 'ff':
        paste_scaled(cv, ff_badge(t), 200, 360, pop_scale(u, 0.2), -6)
    if 13.6 <= t < 17.6:
        u2 = t - 13.6
        enter = ease_out_back(clamp(u2 / 0.4)); leave = clamp((17.6 - t) / 0.3)
        hop = abs(math.sin(u2 * 8)) * 40
        pg = draw_penguin(u2 * 1.6).rotate(14 * math.sin(u2 * 8), Image.BICUBIC, expand=True)
        x = W + 160 - (W + 160 - 870) * enter
        y = 1590 - hop + (1 - leave) * 420
        cv.alpha_composite(pg, (int(x - pg.width / 2), int(y - pg.height / 2)))
        if 13.9 <= t < 15.6:
            paste_scaled(cv, bubble(T('DANCE MOVES!')), 760, 1300 - hop * 0.3, pop_scale(t - 13.9), 3)

    # ---- fall
    if 17.95 <= t < 18.8:
        paste_scaled(cv, starburst('BOING!', 160, CYAN), 820, 600, pop_scale(t - 17.95, 0.2), 10)
    if 19.4 <= t < 20.2:
        paste_scaled(cv, starburst(T('UH-OH!')), W / 2, 560, pop_scale(t - 19.4, 0.22), -6)

    # ---- replay
    if kind == 'replay':
        viewfinder(cv)
        paste_scaled(cv, replay_badge(t), W / 2, 430, pop_scale(u), -2)
        if 21.85 <= t < 23.2:
            w_ = 1 + 0.06 * math.sin((t - 21.85) * 30)
            paste_scaled(cv, big_wobble(T('NOOOOO!'), t, RED, 150), W / 2, 760, pop_scale(t - 21.85, 0.25) * w_, 4 * math.sin(t * 20))
        if 22.65 <= t < 23.5:
            paste_scaled(cv, starburst('POOF!', 170, WHITE), 780, 1050, pop_scale(t - 22.65, 0.2), -8)
        if 22.9 <= t < 24.7:   # laughing penguin
            u2 = t - 22.9
            pg = draw_penguin(u2 * 3, wave=True).rotate(10 * math.sin(u2 * 25), Image.BICUBIC, expand=True)
            k = ease_out_back(clamp(u2 / 0.35))
            cv.alpha_composite(pg, (int(W + 150 - (W + 150 - 870) * k - pg.width / 2), int(1600 - pg.height / 2 - abs(math.sin(u2 * 18)) * 18)))
            paste_scaled(cv, bubble(T('HA HA HA!')), 770, 1320, pop_scale(u2 - 0.15), 4)

    # ---- triple replay
    if kind == 'triple':
        k = min(2, int(u / 0.6)); v = (u - k * 0.6)
        badge = text_img([(T(f'REPLAY x{k + 1}'), WHITE)], 70, stroke=8)
        paste_scaled(cv, badge, W / 2, 420, pop_scale(v, 0.15), [-6, 5, -3][k])
        if 0.1 < v < 0.55:
            paste_scaled(cv, starburst('BOING!', 150, [CYAN, PINK, YEL][k]), [780, 300, 760][k], [700, 760, 640][k], pop_scale(v - 0.1, 0.15), [10, -8, 6][k])

    if 26.5 <= t < 30.0 and t > 28.1:
        paste_scaled(cv, text_img([(T('CHAMPION'), YEL)], 96, stroke=10), W / 2, 520, pop_scale(t - 28.1), -4)

    # ---- scoreboard & award
    if kind == 'score':
        if u < 4.4:
            drop = ease_out_back(clamp(u / 0.5))
            a = 1.0 if u < 4.15 else clamp((4.4 - u) / 0.25)
            paste_scaled(cv, SCORE, W / 2, -250 + (540 + 250) * drop, 1.0, 0, a)
        if t >= AWARD:
            md = medal(t)
            paste_scaled(cv, md, W / 2, 560, 0.66 * pop_scale(t - AWARD, 0.35), 0)
            confetti(cv, t - AWARD)
    if 36.7 <= t < 37.8:
        md = medal(t); paste_scaled(cv, md, W / 2, 560, 0.66, 0, clamp((37.8 - t) / 0.3))
        confetti(cv, t - AWARD)

    # ---- end card
    if kind == 'end':
        u4 = u
        paste_scaled(cv, text_img(parse(T("HE'LL BE {y:BACK}!")), 120), W / 2, 420, pop_scale(u4 - 0.05, 0.35), -3)
        if u4 > 0.9:
            x = -TBC.width / 2 + (TBC.width / 2 + 40) * ease_out(clamp((u4 - 0.9) / 0.4))
            cv.alpha_composite(TBC, (int(x), 1120))
        if u4 > 1.5:
            tg = text_img(parse(T('Little Boy, {y:Big Adventures!}')), 60, fnt=FONT_B)
            paste_scaled(cv, tg, W / 2, 1320, pop_scale(u4 - 1.5), 0)
        if u4 > 2.1:
            pulse = 1 + 0.04 * math.sin(u4 * 7)
            paste_scaled(cv, subscribe_btn(u4 - 2.1), W / 2, 1470, pop_scale(u4 - 2.1) * pulse, 0)
        if u4 > 2.6:
            paste_scaled(cv, text_img([(T('EPISODE 2 COMING SOON'), WHITE)], 44), W / 2, 1600, pop_scale(u4 - 2.6), 0)
        confetti(cv, u4 - 0.2)

    # ---- captions
    for (a_, b_, txt) in CAPS:
        if a_ <= t < b_:
            k = pop_scale(t - a_, 0.22)
            if k > 0: paste_scaled(cv, fit_lines(txt, 84), W / 2, CAP_Y, 0.85 + 0.15 * k)

    cv.alpha_composite(BRAND, (0, 120))
    out = cv.convert('RGB')
    # white flash on hard hits
    for hit in (1.2, 19.4, 24.7, 25.3, 25.9):
        if 0 <= t - hit < 0.08: out = Image.blend(out, Image.new('RGB', out.size, WHITE), 0.55)
    if t < 0.2: out = ImageEnhance.Brightness(out).enhance(t / 0.2)
    if t > DUR - 0.4: out = ImageEnhance.Brightness(out).enhance(max(0, (DUR - t) / 0.4))
    return out

def shake(t, events, amp=18, dur=0.35):
    dx = dy = 0
    for e in events:
        u = t - e
        if 0 <= u < dur:
            k = (1 - u / dur) * amp; dx += k * math.sin(u * 90); dy += k * math.cos(u * 77)
    return dx, dy

if PREVIEW:
    for tt in PREVIEW: render(tt).save(f'{OUT}_{tt:05.2f}.jpg', quality=88)
    sys.exit()

N = int(DUR * FPS)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                        '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                        '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
for i in range(N):
    enc.stdin.write(render(i / FPS).tobytes())
    if i % 150 == 0: print(f'frame {i}/{N}', flush=True)
enc.stdin.close(); enc.wait(); print('done video')
