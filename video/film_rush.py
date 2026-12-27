"""OnCoal funny short film (1080x1920, 30 fps): everyone rushes to On Coal, from the desert and from snowy Canada.
AI-generated scenes (vidIQ, MiniMax H3) + comedy music (vidIQ) + on-screen dialogue + real outro card.

Usage:  python3 film_rush.py           -> oncoal_film_rush.mp4
        python3 film_rush.py 2 7 ...   -> preview stills to $PREVIEW_DIR (default /tmp)
"""
import os, subprocess, sys
from PIL import Image
from reel_mandi import W, H, FPS, GOLD, CREAM, ar, en, ease, put, read_shot, frame_from, outro

D = 'assets/footage/film'
# (clip, English subtitle of the spoken line or None, top label lines or None)
SEQ = [('s1', 'Have you heard of On Coal?', None),
       ('n2', 'Yeah! And they just launched kabsa & madghout!', None),
       ('s3', "Let's go, guys!", None),
       ('n4', None, None),
       ('c1', "It's freezing! Wanna go to On Coal for some mandi?", [('en', 'MEANWHILE IN CANADA...', 68, CREAM)]),
       ('c2', 'And they just launched kabsa and madghout too!', None),
       ('c3', "Did you say On Coal? My car's broken down!", None),
       ('c4', 'I was going next week... take me with you!', None),
       ('c5', None, None),
       ('c6', "We're going to On Coal! You coming?", None),
       ('c7', 'The groceries can wait!', None),
       ('s6', None, [('en', 'EVERYONE HEARD!', 84, CREAM)]),
       ('s7', None, [('en', 'FROM EVERYWHERE', 84, CREAM)]),
       ('s8_eat', None, [('en', 'ON COAL', 104, CREAM), ('en', 'MANDI · KABSA · MADGHOUT', 50, GOLD)])]
SCENES = [f'{D}/{c}.mp4' for c, _, _ in SEQ]
TALK = {i: s for i, (_, s, _) in enumerate(SEQ) if s}
LABEL = {i: l for i, (_, _, l) in enumerate(SEQ) if l}
OUTRO = 4.5


def render(preview=None):
    # frame counts first; clips are decoded lazily, one at a time, to keep memory low
    lens, st, t0 = [], [], 0.0
    for p in SCENES:
        d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
        n = len(read_shot(p, max(d - 0.6, 0), 99, 1.0)) + int(max(d - 0.6, 0) * FPS)  # cheap tail decode to get exact count
        lens.append(n); st.append(t0); t0 += n / FPS
    cache = {}
    def shot(i):
        if i not in cache:
            cache.clear(); cache[i] = read_shot(SCENES[i], 0, 99, 1.0)
        return cache[i]
    st.append(t0); total = t0 + OUTRO
    def sub_img(s):  # one or two centred lines
        ws = s.split(); cut = min(range(1, len(ws)), key=lambda k: abs(len(' '.join(ws[:k])) - len(s) / 2)) if len(s) > 28 else len(ws)
        ims = [en(' '.join(p), 58, CREAM) for p in (ws[:cut], ws[cut:]) if p]
        out = Image.new('RGBA', (max(i.width for i in ims), sum(i.height for i in ims) - 30 * (len(ims) - 1)), (0, 0, 0, 0)); y = 0
        for i in ims: out.alpha_composite(i, ((out.width - i.width) // 2, y)); y += i.height - 30
        return out
    subs = {i: sub_img(s) for i, s in TALK.items()}
    labels = {i: [ar(s, z, c) if k == 'ar' else en(s, z, c) for k, s, z, c in v] for i, v in LABEL.items()}
    sub_box = lambda im: Image.new('RGBA', (im.width - 40, im.height - 50), (0, 0, 0, 150))

    out = None
    if not preview:
        out = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                                '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-pix_fmt', 'yuv420p',
                                '-movflags', '+faststart', 'oncoal_film_rush_nomusic.mp4'], stdin=subprocess.PIPE)
    last = None
    for t in (preview or [j / FPS for j in range(int(total * FPS))]):
        if t < st[-1]:
            i = max(j for j in range(len(SCENES)) if st[j] <= t); n = len(shot(i))
            k = min(int((t - st[i]) * FPS), n - 1)
            fr = frame_from(shot(i)[k], 0, 1.0 + 0.04 * k / n, 0.5, 0.5)
            last = fr.copy()
            lt = t - st[i]; dur = st[i + 1] - st[i]
            if i in subs:  # dialogue subtitle, lower third
                a = min(ease((lt - 0.3) / 0.25), ease((dur - lt) / 0.2))
                put(fr, sub_box(subs[i]), W / 2, 1440, a * 0.9); put(fr, subs[i], W / 2, 1440, a)
            if i in labels:
                g = Image.linear_gradient('L').resize((W, 620)).transpose(Image.FLIP_TOP_BOTTOM).point(lambda v: int(v * 0.65))
                sh = Image.new('RGBA', (W, 620), (0, 0, 0, 0)); sh.putalpha(g); fr.alpha_composite(sh)
                ki, ko = ease((lt - 0.15) / 0.35), ease((dur - lt) / 0.25)
                for j, im in enumerate(labels[i]): put(fr, im, W / 2, 230 + 115 * j, min(ki, ko), dy=40 * (1 - ki))
        else:
            if last is None: last = frame_from(shot(len(SCENES) - 1)[-1], 0, 1.04, 0.5, 0.5)
            fr = outro(last.copy(), t - st[-1], english=True)
            if t - st[-1] < 0.3: fr = Image.blend(last, fr, (t - st[-1]) / 0.3)
        fr = fr.convert('RGB')
        if out: out.stdin.write(fr.tobytes())
        else: fr.save(os.path.join(os.environ.get('PREVIEW_DIR', '/tmp'), f'film_{t:05.2f}.jpg'), quality=85)
    if out:
        out.stdin.close(); out.wait()
        ins, flt, tags = ['-i', 'oncoal_film_rush_nomusic.mp4', '-stream_loop', '-1', '-i', f'{D}/music_comedy.mp3'], [], []
        for n, j in enumerate(sorted(TALK)):
            ins += ['-i', SCENES[j]]; ms = int(st[j] * 1000)
            flt.append(f'[{n + 2}:a]atrim=0:{st[j + 1] - st[j]:.3f},asetpts=PTS-STARTPTS,volume=1.4,adelay={ms}|{ms}[d{n}]')
            tags.append(f'[d{n}]')
        duck = '+'.join(f'between(t,{st[j]:.2f},{st[j + 1] - 0.1:.2f})' for j in sorted(TALK))
        flt.append(f"[1:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume='if({duck},0.25,1)':eval=frame,"
                   f"afade=t=out:st={total - 1.5:.2f}:d=1.5[m]")
        flt.append(f"[m]{''.join(tags)}amix=inputs={len(tags) + 1}:duration=first:normalize=0,alimiter=limit=0.95[a]")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(flt), '-map', '0:v', '-map', '[a]',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', 'oncoal_film_rush.mp4'], check=True)
    print(f'duration {total:.2f}s, scene starts {[round(x, 2) for x in st]}')


if __name__ == '__main__':
    render([float(x) for x in sys.argv[1:]] or None)
