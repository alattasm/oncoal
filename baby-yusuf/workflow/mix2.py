#!/usr/bin/env python3
import sys, os, subprocess, numpy as np
SRC, AD, OUT = sys.argv[1:4]
AR = os.environ.get('YLANG') == 'ar'
SR = 44100; DUR = 43.4; N = int(DUR * SR)
def load(path, af=None, ss=None, t=None):
    cmd = ['ffmpeg','-v','error']
    if ss is not None: cmd += ['-ss', str(ss)]
    if t is not None: cmd += ['-t', str(t)]
    cmd += ['-i', path]
    if af: cmd += ['-af', af]
    cmd += ['-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout, np.float32).reshape(-1,2).copy()
def put(buf, clip, t, g=1.0):
    i = int(t*SR); clip = clip[:max(0, len(buf)-i)]; buf[i:i+len(clip)] += clip*g
def rms_db(x):
    m = np.abs(x).max(1) > 1e-3
    x = x[m] if m.any() else x
    return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
def norm(x, db): return x * 10**((db - rms_db(x))/20)
def fade(c, f=0.03):
    n = int(f*SR); c[:n] *= np.linspace(0,1,n)[:,None]; c[-n:] *= np.linspace(1,0,n)[:,None]; return c

# original sound remapped (atempo keeps pitch natural)
o = np.zeros((N,2), np.float32)
for out_t, s0, dur, rate in [(0.0,10.15,1.2,1),(8.0,0.0,5.4,1),(13.4,5.4,4.2,2.0),(15.5,9.6,1.4,0.7),
                             (17.5,11.0,1.9,1),(26.5,12.9,3.5,1),(30.0,21.0,4.69,0.7)]:
    af = f'atempo={rate}' if rate != 1 else None
    put(o, fade(load(SRC, af, s0, dur)), out_t)
o = norm(o, -24)

v = np.zeros((N,2), np.float32)
SPEED = {'w2': 1.1, 'w10': 1.12, 'w8': 1.15} if AR else {}
TIMES = [('w1',1.25),('w2',8.15),('w3',13.4),('w4',16.0),('w5',17.75),('w6',20.25),('w8',24.75),
            ('w9',26.6),('w10',30.1 if AR else 30.2),('w11',34.4),('w12',37.85)]
for n,t in TIMES:
    af = f'atempo={SPEED[n]}' if n in SPEED else None
    put(v, norm(load(f'{AD}/{n}.mp3', af), -16), t)
nooo = load(f'{AD}/w7.mp3', 'asetrate=44100*0.62,aresample=44100,atempo=0.7')   # deep slow-mo NOOO
put(v, norm(nooo, -15), 21.85)

fx = np.zeros((N,2), np.float32)
A1 = 'audio'; A2 = 'a2'
AR = os.environ.get('YLANG') == 'ar'  # episode-1 sfx folder (boing, thud, scratch, ...)
import os
def sf(n):
    for d_ in (AD, A2, A1):
        if os.path.exists(f'{d_}/{n}.mp3'): return f'{d_}/{n}.mp3'
AWD = 36.1 if AR else 35.65
SFX = [('suspense',0.0,-27),('boom',1.2,-17),('scratch',1.18,-19),('rewind',2.0,-20),('whoosh',2.55,-21),
       ('ding',4.75,-21),('ding',5.3,-22),('ding',5.85,-21),
       ('whoosh',7.95,-22),('type',8.1,-25),('type',9.8,-27),('whoosh',13.35,-21),('ff',13.4,-20),
       ('penguin',13.7,-22),('suspense',15.6,-23),('boing',17.95,-18),('thud',18.3,-19),('ooh',18.55,-20),
       ('scratch',19.38,-16),('whoosh',20.15,-22),('boing',22.0,-19),('thud',22.65,-19),
       ('penglaugh',23.0,-20),('laugh',23.2,-22),
       ('boing',24.75,-18),('boing',25.35,-18),('boing',25.95,-18),('laugh',26.0,-23),
       ('cheer',28.1,-22),('drum',27.6,-22),('whoosh',30.0,-21),
       ('ding',AWD-0.05,-19),('tada',AWD+0.05,-18),('cheer',AWD+0.15,-19),('whoosh',37.75,-22),('penguin',40.6,-23)]
for n,t,db in SFX:
    put(fx, norm(load(sf(n)), db), t)

m = np.zeros((N,2), np.float32)
th = load(sf('theme'))
intro = th[:int(5.45*SR)].copy(); intro[-int(0.25*SR):] *= np.linspace(1,0,int(0.25*SR))[:,None]
put(m, norm(intro,-17), 2.6)
outro = th[int(5.2*SR):].copy(); outro[:int(0.1*SR)] *= np.linspace(0,1,int(0.1*SR))[:,None]
put(m, norm(outro,-17)*1.0, 37.8)
act = norm(load(sf('action')), -21)
a1 = act[:int(11.4*SR)].copy(); a1[-int(0.08*SR):] *= np.linspace(1,0,int(0.08*SR))[:,None]   # stops at record scratch
am = np.zeros((N,2), np.float32); put(am, a1, 8.0)
a2 = act[int(11.4*SR):].copy(); a2[:int(0.3*SR)] *= np.linspace(0,1,int(0.3*SR))[:,None]
put(am, a2, 20.2)
end_i = int(37.9*SR); fl = int(1.2*SR)
am[end_i-fl:end_i] *= np.linspace(1,0,fl)[:,None]; am[end_i:] = 0
# duck action music & theme under voice
actv = np.abs(v).max(1) > 0.01
k = np.convolve(actv, np.ones(int(0.15*SR)), 'same') > 0
duck = np.convolve(np.where(k, 0.4, 1.0), np.ones(int(0.12*SR))/int(0.12*SR), 'same').astype(np.float32)
am *= duck[:,None]
outro_duck = np.ones(N, np.float32); outro_duck[int(37.8*SR):int(38.7*SR)] = 0.45
m = m * (duck[:,None]*0.5+0.5) * outro_duck[:,None] + am

mix = o + v + fx + m
mix *= min(1.0, 0.95/np.abs(mix).max())
mix = np.tanh(mix*1.3)/np.tanh(1.3)
f = int(0.4*SR); mix[-f:] *= np.linspace(1,0,f)[:,None]
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-',OUT], input=mix.astype(np.float32).tobytes(), check=True)
print('audio ok', rms_db(mix))
