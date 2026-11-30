import json, re
tl = json.load(open("timeline.json"))
strip = lambda w: re.sub(r'[ً-ْٰ]', '', w)
subs, cues = [], {}
CUE_WORDS = {  # cue name: (scene, word without harakat, occurrence)
 "fight_hit": ("s04_fight","فوكزه",1), "fight_run": ("s04_fight","فخرج",1),
 "madyan_water": ("s05_madyan","فسقى",1), "madyan_years": ("s05_madyan","فزوجه",1),
 "fire_seen": ("s06_fire","فرأى",1), "fire_call": ("s06_fire","نودي",1),
 "staff_throw": ("s07_staff","فألقاها",1), "staff_take": ("s07_staff","خذها",1), "hand": ("s07_staff","واضمم",1), "go": ("s07_staff","اذهب",1), "pray": ("s07_staff","فقال",1),
 "pharaoh_claim": ("s08_pharaoh","أنا",1), "pharaoh_gather": ("s08_pharaoh","وجمع",1),
 "mag_throw": ("s09_magicians","فألقى",1), "mag_fear": ("s09_magicians","فأوجس",1), "staff2": ("s09_magicians","فألقى",2), "mag_bow": ("s09_magicians","وخر",1),
 "plagues": ("s10_exodus","فأرسل",1), "p_flood": ("s10_exodus","الطوفان",1), "p_locust": ("s10_exodus","والجراد",1), "p_lice": ("s10_exodus","والقمل",1), "p_frog": ("s10_exodus","والضفادع",1), "p_blood": ("s10_exodus","والدم",1), "p_end": ("s10_exodus","فاستكبروا",1), "night": ("s10_exodus","فأوحى",1), "chase": ("s10_exodus","وأتبعهم",1),
 "sea_strike": ("s11_sea","فانفلق",1), "sea_cross": ("s11_sea","وعبر",1),
 "drown_close": ("s12_drown","انطبق",1), "drown_calm": ("s12_drown","آلآن",1),
 "tablets_calf": ("s13_tablets","وفي",1), "tablets_end": ("s13_tablets","تلك",1),
}
for sc in tl:
    if "vo" not in sc: continue
    words = [w for w in json.load(open(f"audio/align/{sc['id']}.json")) if w["text"].strip()]
    seen = {}
    for w in words:
        k = strip(re.sub(r'[،.:!؟?\s]', '', w["text"]))
        seen[k] = seen.get(k, 0) + 1
        for name, (s, word, occ) in CUE_WORDS.items():
            if s == sc["id"] and k == word and seen[k] == occ: cues[name] = round(sc["vo"] + w["start"], 3)
    line = []
    for i, w in enumerate(words):
        line.append(w)
        brk = re.search(r'[،.:!؟?]$', w["text"]) or len(line) >= 7 or i == len(words)-1
        if len(line) >= 4 and re.search(r'[،]$', w["text"]) is None and len(line) < 7 and not re.search(r'[.:!؟?]$', w["text"]) and i != len(words)-1: brk = False
        if brk:
            subs.append({"t0": round(sc["vo"] + line[0]["start"], 3), "t1": round(sc["vo"] + line[-1]["end"] + 0.25, 3),
                         "text": " ".join(x["text"].strip() for x in line).rstrip("،")})
            line = []
for name in CUE_WORDS:
    if name not in cues: print("MISSING CUE", name)
open("data.js", "w").write("const TL=" + json.dumps(tl, ensure_ascii=False) + ";\nconst SUBS=" + json.dumps(subs, ensure_ascii=False) + ";\nconst CUE=" + json.dumps(cues) + ";\n")
print(len(subs), "subs"); print(json.dumps(cues, indent=0))
