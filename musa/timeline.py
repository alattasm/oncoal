import json, subprocess
S = json.load(open("script.json"))
dur = lambda f: float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
LEAD = {"s04_fight":2.0, "s11_sea":2.0, "s09_magicians":1.5}
TAIL = {"s09_magicians":3.0, "s11_sea":6.0, "s12_drown":4.0, "s13_tablets":1.0, "s04_fight":2.0, "s07_staff":2.0}
t = 8.0
tl = [{"id":"intro","start":0,"end":t}]
for s in S:
    d = dur(f"audio/vo/{s['id']}.mp3")
    st = t; vo = st + LEAD.get(s["id"],1.5); en = vo + d + TAIL.get(s["id"],1.5)
    tl.append({"id":s["id"],"title":s["title"],"start":round(st,3),"vo":round(vo,3),"vo_dur":round(d,3),"end":round(en,3)})
    t = en
tl.append({"id":"outro","start":round(t,3),"end":round(t+10,3)})
json.dump(tl, open("timeline.json","w"), ensure_ascii=False, indent=1)
for x in tl: print(x["id"], x["start"], x["end"], round(x["end"]-x["start"],1))
