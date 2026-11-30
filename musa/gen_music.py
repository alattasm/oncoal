import json, subprocess, os
tl = {x["id"]: x for x in json.load(open("timeline.json"))}
STY = {
 "intro":       (["epic opening", "deep taiko hit", "low brass swell", "mysterious ney flute"], "Opening Titles"),
 "s01_egypt":   (["dark majestic", "ancient Egypt", "heavy low strings", "slow war drums", "oppressive tyranny"], "Pharaoh's Egypt"),
 "s02_nile":    (["tender", "night river", "solo ney flute", "soft harp", "gentle strings", "mother's lullaby", "hopeful"], "The Basket on the Nile"),
 "s03_palace":  (["warm", "golden palace", "oud melody", "lush strings", "relief and love"], "The Palace"),
 "s04_fight":   (["tense action", "fast frame drums", "staccato strings", "sudden hit", "chase", "fear"], "The Fight and Escape"),
 "s05_madyan":  (["peaceful desert", "sunset", "oud and qanun", "light percussion", "gratitude", "pastoral"], "Madyan"),
 "s06_fire":    (["sacred awe", "dark night", "shimmering high strings", "wordless soft choir pad", "holy light", "slow build"], "The Holy Valley"),
 "s07_staff":   (["wonder", "miracle", "rising choir pad", "strings crescendo", "determination", "heroic resolve"], "The Staff and the Mission"),
 "s08_pharaoh": (["menacing", "throne room", "low brass", "war drums", "arrogance", "dark"], "Before Pharaoh"),
 "s09_magicians":(["suspense", "magical", "snake charmer mizmar motif", "building percussion", "then triumphant brass climax"], "The Magicians"),
 "s10_exodus":  (["ominous", "plagues", "dissonant strings", "then hushed night march", "hope"], "The Exodus"),
 "s11_sea":     (["massive epic climax", "full orchestra", "huge taiko", "soaring strings", "wordless epic choir", "the sea parting", "triumph"], "Parting of the Sea"),
 "s12_drown":   (["catastrophic", "crashing orchestra", "then sudden silence", "solemn lament", "ney flute"], "The Drowning"),
 "s13_tablets": (["serene", "spiritual", "warm strings", "soft wordless choir", "peaceful resolution"], "The Tablets"),
 "outro":       (["grand finale", "noble", "warm full orchestra", "gentle fade out"], "Finale"),
}
def plan(ids, extra=0):
    secs = []
    for i, k in enumerate(ids):
        d = tl[k]["end"] - tl[k]["start"] + (extra if i == len(ids)-1 else 0)
        secs.append({"section_name": STY[k][1], "positive_local_styles": STY[k][0],
                     "negative_local_styles": ["vocals", "lyrics"], "duration_ms": int(round(d*1000)), "lines": []})
    return {"positive_global_styles": ["instrumental cinematic film score", "Middle Eastern orchestral", "epic cinematic orchestral", "ney", "oud", "strings", "frame drums"],
            "negative_global_styles": ["vocals", "singing", "lyrics", "electronic beats", "pop", "rock guitar"], "sections": secs}
CUES = {"cueA": ["intro","s01_egypt","s02_nile","s03_palace","s04_fight","s05_madyan","s06_fire","s07_staff"],
        "cueB": ["s08_pharaoh","s09_magicians","s10_exodus","s11_sea","s12_drown","s13_tablets","outro"]}
for name, ids in CUES.items():
    out = f"audio/{name}.mp3"
    if os.path.exists(out): continue
    open(f"/tmp/claude-0/{name}.json","w").write(json.dumps({"composition_plan": plan(ids, 2), "respect_sections_durations": True}))
    r = subprocess.run(["curl","-s","-w","%{http_code}","-X","POST","https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192",
        "-H","Content-Type: application/json","-d",f"@/tmp/claude-0/{name}.json","-o",out],capture_output=True,text=True)
    print(name, r.stdout, subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out],capture_output=True,text=True).stdout.strip(), flush=True)
