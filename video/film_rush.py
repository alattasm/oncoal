"""OnCoal funny short film (1080x1920, 30 fps): everyone rushes to On Coal, from the desert and from snowy Canada.
AI-generated scenes (vidIQ, MiniMax H3) + comedy music (vidIQ) + on-screen dialogue + real outro card.

Usage:  python3 film_rush.py           -> oncoal_film_rush.mp4
        python3 film_rush.py 2 7 ...   -> preview stills to $PREVIEW_DIR (default /tmp)
"""
import os, subprocess, sys
from PIL import Image
from reel_mandi import W, H, FPS, GOLD, CREAM, ar, en, ease, put, read_shot, frame_from, outro

D = 'assets/footage/film'
SCENES = [f'{D}/s{i}.mp4' for i in range(1, 9)]
TALK = {0: 'Have you heard of On Coal?', 1: 'Yeah, we heard about it!', 2: "Let's go, guys!"}   # subtitles of the spoken lines
LABEL = {4: [('en', 'EVEN IN CANADA...', 84, CREAM)],
         5: [('en', 'EVERYONE HEARD!', 84, CREAM)],
         6: [('en', 'FROM EVERYWHERE', 84, CREAM)],
         7: [('en', 'ON COAL', 104, CREAM), ('en', 'LAMB MANDI', 54, GOLD)]}
OUTRO = 4.5


def render(preview=None):
    shots, st, t0 = [], [], 0.0
    for p in SCENES:
        a = read_shot(p, 0, 99, 1.0); shots.append(a); st.append(t0); t0 += len(a) / FPS
    st.append(t0); total = t0 + OUTRO
    subs = {i: en(s, 64, CREAM) for i, s in TALK.items()}
    labels = {i: [ar(s, z, c) if k == 'ar' else en(s, z, c) for k, s, z, c in v] for i, v in LABEL.items()}
    sub_box = lambda im: Image.new('RGBA', (im.width - 40, im.height - 50), (0, 0, 0, 150))

    out = None
    if not preview:
        out = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                                '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p',
                                '-movflags', '+faststart', 'oncoal_film_rush_nomusic.mp4'], stdin=subprocess.PIPE)
    last = None
    for t in (preview or [j / FPS for j in range(int(total * FPS))]):
        if t < st[-1]:
            i = max(j for j in range(len(shots)) if st[j] <= t); n = len(shots[i])
            k = min(int((t - st[i]) * FPS), n - 1)
            fr = frame_from(shots[i][k], 0, 1.0 + 0.04 * k / n, 0.5, 0.5)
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
            if last is None: last = frame_from(shots[-1][-1], 0, 1.04, 0.5, 0.5)
            fr = outro(last.copy(), t - st[-1], english=True)
            if t - st[-1] < 0.3: fr = Image.blend(last, fr, (t - st[-1]) / 0.3)
        fr = fr.convert('RGB')
        if out: out.stdin.write(fr.tobytes())
        else: fr.save(os.path.join(os.environ.get('PREVIEW_DIR', '/tmp'), f'film_{t:05.2f}.jpg'), quality=85)
    if out:
        out.stdin.close(); out.wait()
        # dialogue = native audio of scenes 1-3 placed at their start times; music ducked under it, full for the chase
        talk_end = st[3]
        ins, flt = ['-i', 'oncoal_film_rush_nomusic.mp4', '-i', f'{D}/music_comedy.mp3'], []
        for j in range(3):
            ins += ['-i', SCENES[j]]
            ms = int(st[j] * 1000)
            flt.append(f'[{j + 2}:a]atrim=0:{st[j + 1] - st[j]:.3f},asetpts=PTS-STARTPTS,volume=1.4,adelay={ms}|{ms}[d{j}]')
        flt.append(f"[1:a]atrim=0:{total:.3f},volume='if(lt(t,{talk_end - 0.3:.2f}),0.28,1)':eval=frame,"
                   f"afade=t=out:st={total - 1.5:.2f}:d=1.5[m]")
        flt.append('[m][d0][d1][d2]amix=inputs=4:duration=first:normalize=0,alimiter=limit=0.95[a]')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(flt), '-map', '0:v', '-map', '[a]',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', 'oncoal_film_rush.mp4'], check=True)
    print(f'duration {total:.2f}s, scene starts {[round(x, 2) for x in st]}')


if __name__ == '__main__':
    render([float(x) for x in sys.argv[1:]] or None)
