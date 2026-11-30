import json, re, subprocess
tl = {x["id"]: x for x in json.load(open("timeline.json"))}
cue = json.loads(re.search(r"const CUE=(.*);", open("data.js").read()).group(1))
T = tl["outro"]["end"]
st = lambda k: tl[k]["start"]; en = lambda k: tl[k]["end"]
# (file, start, vol, duration or None, fade_in, fade_out)
E = [
 ("boom", 0.6, 0.9, None, 0, 1.5),
 ("wind", st("s01_egypt"), 0.35, en("s01_egypt") - st("s01_egypt"), 1.5, 2),
 ("chariots", st("s01_egypt") + 13, 0.25, 8, 2, 2),
 ("river", st("s02_nile"), 0.55, en("s02_nile") - st("s02_nile"), 1.5, 2),
 ("river", st("s03_palace"), 0.3, 10, 1, 3),
 ("punch", cue["fight_hit"], 1.0, None, 0, 0.3),
 ("run", cue["fight_hit"] + 3.2, 0.6, None, 0.2, 0.5),
 ("wind", cue["fight_run"], 0.5, en("s04_fight") - cue["fight_run"], 1, 1.5),
 ("sheep", st("s05_madyan") + 1, 0.4, None, 1, 2),
 ("sheep", cue["madyan_water"], 0.5, None, 0.5, 2),
 ("wind", cue["madyan_years"], 0.3, en("s05_madyan") - cue["madyan_years"], 1, 1),
 ("wind", st("s06_fire"), 0.45, en("s06_fire") - st("s06_fire"), 1, 2),
 ("fire", cue["fire_seen"], 0.6, en("s06_fire") - cue["fire_seen"], 1.5, 2),
 ("boom", cue["fire_call"], 0.6, None, 0, 1.5),
 ("staff", cue["staff_throw"] + 0.5, 0.9, None, 0, 0.5),
 ("whoosh", cue["staff_throw"] + 0.4, 0.8, None, 0, 0.5),
 ("hiss", cue["staff_throw"] + 0.9, 0.8, None, 0, 0.6),
 ("whoosh", cue["staff_take"] + 0.3, 0.6, None, 0, 0.5),
 ("whoosh", cue["hand"] + 0.8, 0.8, None, 0, 0.8),
 ("palace", st("s08_pharaoh"), 0.5, cue["pharaoh_gather"] - st("s08_pharaoh"), 1, 1),
 ("thunder", cue["pharaoh_claim"], 0.8, None, 0, 1.5),
 ("boom", cue["pharaoh_claim"], 0.7, None, 0, 1),
 ("crowd", cue["mag_throw"] + 0.6, 0.6, None, 0.3, 1),
 ("hiss", cue["mag_throw"] + 0.8, 0.7, None, 0, 0.6),
 ("staff", cue["staff2"] + 0.3, 0.9, None, 0, 0.5),
 ("whoosh", cue["staff2"] + 0.35, 0.8, None, 0, 0.5),
 ("hiss", cue["staff2"] + 1.0, 0.9, None, 0, 0.6),
 ("crowd", cue["staff2"] + 2.0, 0.7, None, 0.3, 1),
 ("thunder", cue["p_flood"] - 0.2, 0.7, None, 0, 0.5),
 ("locust", cue["p_locust"], 0.6, 2.5, 0.1, 0.8),
 ("wind", cue["night"] - 0.5, 0.25, cue["chase"] - cue["night"], 1, 1),
 ("chariots", cue["chase"] - 0.2, 0.8, en("s10_exodus") - cue["chase"] + 0.2, 0.3, 0.8),
 ("chariots", st("s11_sea"), 0.35, cue["sea_strike"] - st("s11_sea"), 1, 0.5),
 ("staff", cue["sea_strike"] - 0.3, 1.0, None, 0, 0.5),
 ("thunder", cue["sea_strike"] - 0.2, 0.9, None, 0, 1),
 ("boom", cue["sea_strike"] - 0.2, 0.9, None, 0, 1.5),
 ("split", cue["sea_strike"], 0.7, None, 0, 2),
 ("crowd", cue["sea_cross"] - 1, 0.35, None, 0.5, 1),
 ("chariots", st("s12_drown"), 0.6, cue["drown_close"] - st("s12_drown") + 0.5, 0.5, 0.5),
 ("crash", cue["drown_close"], 1.0, None, 0, 1.5),
 ("boom", cue["drown_close"], 0.8, None, 0, 1),
 ("thunder", st("s13_tablets") + 0.5, 0.5, None, 0.5, 1.5),
 ("fire", cue["tablets_calf"] + 6, 0.5, 6, 1, 2),
 ("boom", tl["outro"]["start"] + 0.3, 0.6, None, 0, 2),
]
args, fl, mix = ["ffmpeg", "-y", "-loglevel", "error"], [], []
n = 0
def inp(path, loop=False):
    global n
    if loop: args.extend(["-stream_loop", "-1"])
    args.extend(["-i", path]); n += 1; return n - 1
# voice
vo = []
for k, x in tl.items():
    if "vo" not in x: continue
    i = inp(f"audio/vo/{k}.mp3"); d = int(x["vo"] * 1000)
    fl.append(f"[{i}:a]aresample=48000,volume=1.6,adelay={d}|{d}[v{i}]"); vo.append(f"[v{i}]")
fl.append(f"{''.join(vo)}amix=inputs={len(vo)}:normalize=0,apad,atrim=0:{T},asplit=3[vo][vosc][vosc2]")
# music
a = inp("audio/cueA.mp3"); b = inp("audio/cueB.mp3"); cb = st("s08_pharaoh")
fl.append(f"[{a}:a]aresample=48000,atrim=0:{cb + 1.5},afade=t=out:st={cb - 0.5}:d=2[ma]")
fl.append(f"[{b}:a]aresample=48000,afade=t=in:d=1.2,afade=t=out:st={T - cb - 4}:d=4,adelay={int(cb * 1000)}|{int(cb * 1000)}[mb]")
fl.append(f"[ma][mb]amix=inputs=2:normalize=0,volume=0.55[mus]")
fl.append("[mus][vosc]sidechaincompress=threshold=0.04:ratio=5:attack=40:release=500[musd]")
# sfx
sx = []
for j, (f, t0, vol, dur, fi, fo) in enumerate(E):
    loop = dur is not None
    i = inp(f"audio/sfx/{f}.mp3", loop)
    if dur is None: dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"audio/sfx/{f}.mp3"], capture_output=True, text=True).stdout)
    d = int(max(0, t0) * 1000)
    fl.append(f"[{i}:a]aresample=48000,atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,afade=t=in:d={max(fi, 0.01)},afade=t=out:st={max(0, dur - fo):.3f}:d={max(fo, 0.01)},volume={vol},adelay={d}|{d}[s{j}]"); sx.append(f"[s{j}]")
fl.append(f"{''.join(sx)}amix=inputs={len(sx)}:normalize=0,volume=0.6[sfx0]")
fl.append("[sfx0][vosc2]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=400[sfx]")
fl.append(f"[vo][musd][sfx]amix=inputs=3:normalize=0,atrim=0:{T},alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5:LRA=11[out]")
args += ["-filter_complex", ";".join(fl), "-map", "[out]", "-ar", "48000", "-c:a", "pcm_s16le", "build/mix.wav"]
subprocess.run(args, check=True)
print("mix ok", T)
