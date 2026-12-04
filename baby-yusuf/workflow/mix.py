#!/usr/bin/env python3
"""Mix: original audio remapped to the edit + narration + SFX + ducked music."""
import sys, subprocess, numpy as np
SRC, AD, OUT = sys.argv[1:4]
SR = 44100; DUR = 29.8; N = int(DUR * SR)
def load(path):
    raw = subprocess.run(['ffmpeg','-v','error','-i',path,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
def put(buf, clip, t, g=1.0):
    i = int(t * SR); clip = clip[:max(0, len(buf) - i)]
    buf[i:i + len(clip)] += clip * g
def rms_db(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
def norm(x, db): return x * 10 ** ((db - rms_db(x[np.abs(x).max(1) > 1e-3] if (np.abs(x).max(1)>1e-3).any() else x)) / 20)

orig = load(SRC)
o = np.zeros((N, 2), np.float32)
def seg(a, b, out_t):  # copy source a..b to out_t with 30ms fades
    c = orig[int(a*SR):int(b*SR)].copy(); f = int(0.03*SR)
    c[:f] *= np.linspace(0,1,f)[:,None]; c[-f:] *= np.linspace(1,0,f)[:,None]
    put(o, c, out_t)
seg(0.0, 12.8, 0.0); seg(12.8, 16.5, 18.3); seg(21.0, 25.7, 22.0)
o = norm(o, -24)           # natural sound/voice clearly audible

voice = np.zeros((N, 2), np.float32)
NAR = [('n1',0.45),('n2',4.85),('n3',8.3),('n4',9.95),('n4b',14.35),('n5',16.55),('n6',22.3),('n7',26.85)]
for n, t in NAR:
    put(voice, norm(load(f'{AD}/{n}.mp3'), -16), t)

fx = np.zeros((N, 2), np.float32)
steps = load(f'{AD}/steps.mp3')
SFX = [('whoosh',0.0,-22),('steps',3.0,-24),('steps',7.0,-27),('penguin',7.35,-20),('penguin',9.4,-23),
       ('boing',11.55,-19),('thud',11.9,-20),('scratch',12.78,-17),('rewind',13.5,-20),
       ('whoosh',14.25,-22),('boing',15.95,-19),('thud',16.45,-20),('drum',19.55,-21),
       ('whoosh',26.6,-22),('tada',27.15,-19)]
for n, t, db in SFX:
    c = load(f'{AD}/{n}.mp3')
    if n == 'steps': c = c[:int(4.0*SR)]
    put(fx, norm(c, db), t)

mus = load(f'{AD}/music.mp3')[:N]
m = np.zeros((N, 2), np.float32); m[:len(mus)] = mus
m = norm(m, -21)
# record-scratch stop: music cuts at 12.8, returns at 14.3 (replay)
env = np.ones(N, np.float32)
def ramp(a, b, v0, v1):
    i, j = int(a*SR), int(b*SR); env[i:j] = np.linspace(v0, v1, j-i)
env[int(12.85*SR):int(14.3*SR)] = 0.0; ramp(12.75,12.85,1,0); ramp(14.3,14.6,0,1)
# ducking under narration
act = np.abs(voice).max(1)
win = int(0.15*SR); k = np.convolve(act > 0.01, np.ones(win), 'same') > 0
duck = np.where(k, 0.38, 1.0).astype(np.float32)
sm = int(0.12*SR); duck = np.convolve(duck, np.ones(sm)/sm, 'same')
env *= duck
ramp_end = int((DUR-1.5)*SR); env[ramp_end:] *= np.linspace(1,0,N-ramp_end)
m *= env[:, None]

mix = o + voice + fx + m
f = int(0.25*SR); mix[:f] *= np.linspace(0,1,f)[:,None]
peak = np.abs(mix).max(); mix *= min(1.0, 0.89/peak)
# soft limiter
mix = np.tanh(mix*1.1)/np.tanh(1.1)
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-', OUT], input=mix.astype(np.float32).tobytes(), check=True)
print('audio ok', rms_db(mix))
