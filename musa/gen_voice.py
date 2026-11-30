import json, subprocess, sys, os
VOICE = "XdoLPWNt7ytn6BtU4FBf"
scenes = json.load(open("script.json"))
os.makedirs("audio/vo", exist_ok=True)
for i, s in enumerate(scenes):
    out = f"audio/vo/{s['id']}.mp3"
    if os.path.exists(out): continue
    body = {"text": s["text"], "model_id": "eleven_multilingual_v2",
            "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True}}
    if i > 0: body["previous_text"] = scenes[i-1]["text"][-200:]
    if i < len(scenes)-1: body["next_text"] = scenes[i+1]["text"][:200]
    open("/tmp/claude-0/vo.json", "w").write(json.dumps(body))
    subprocess.run(["curl", "-s", "-f", "-X", "POST", f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_192",
                    "-H", "Content-Type: application/json", "-d", "@/tmp/claude-0/vo.json", "-o", out], check=True)
    print(s["id"], subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out],capture_output=True,text=True).stdout.strip(), flush=True)
