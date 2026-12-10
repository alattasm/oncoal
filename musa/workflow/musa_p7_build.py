import subprocess, os
os.chdir('/tmp/claude-0/s/775875998460/scratchpad/musa_p7')
R='/tmp/claude-0/s/775875998460/scratchpad/recite/'
# each segment: (clip, in, out, target_len, [(audio, offset_in_seg, kind)], [(overlay, start_in_seg, end_in_seg)])
# kind: v = voice, r = recitation (music muted)
S=[
('s1',0,10.14,13.4,[('n0.mp3',0.5,'v')],[('ov/title7.png',0.3,7.5)]),
('s2',0,7.30,8.0,[('n1.mp3',0.3,'v')],[]),
('s3',0,10.14,15.4,[(R+'min_018060.mp3',0.1,'r')],[('ov/v_18_60.png',1.6,15.4)]),
('s4',0,3.0,3.4,[('n2.mp3',0.3,'v')],[],(0.3,0.0,0.92,0.62)),
('s4',4.2,8.0,5.0,[],[]),
('s5',0,6.59,6.6,[('n3.mp3',0.3,'v')],[]),
('s6',0,10.14,16.3,[(R+'min_018065.mp3',0.15,'r')],[('ov/v_18_65.png',0.6,16.3)]),
('s7',0,2.1,3.2,[('n4f.wav',0.3,'v')],[]),
('s7',2.1,8.0,9.0,[],[],(0.44,0.2,1.0,0.76)),
('s8',0,5.17,5.2,[('fx/d0.wav',0.9,'v')],[]),
('s9',0,7.30,10.2,[('n5.mp3',0.3,'v')],[]),
('s10',0,8.0,10.0,[(R+'min_018071.mp3',0.0,'r')],[('ov/v_18_71.png',0.6,10.0)]),
('s11',0,8.0,9.0,[],[('ov/v_18_71.png',0,9.0)]),
('s12',0,8.0,12.0,[(R+'min_018074.mp3',0.1,'r')],[('ov/v_18_74.png',0.6,12.0)]),
('s12',6.0,8.0,5.5,[],[('ov/v_18_74.png',0,5.5)],(0.2,0.0,0.75,0.55)),
('s13',0,8.0,11.9,[],[('ov/v_18_74.png',0,11.6)],(0.12,0.06,1.0,0.94)),
('s14',0,5.18,4.6,[('n6.mp3',0.3,'v')],[]),
('s15',1.6,5.18,4.9,[('fx/d1.wav',1.5,'v')],[]),
('s16',0,2.6,4.0,[(R+'min_018077b.wav',0.1,'r')],[('ov/v_18_77b.png',0.4,4.0)],(0.4,0.0,1.0,0.6)),
('s16',0,8.0,9.8,[],[('ov/v_18_77b.png',0,9.8)]),
('s17',0,6.58,6.0,[],[('ov/v_18_77b.png',0,5.8)]),
('s18',0,7.30,6.0,[('n7.mp3',0.3,'v')],[]),
('s19',0,6.59,8.9,[],[]),
('s20',0,6.58,9.8,[('n8.mp3',0.3,'v')],[]),
('s21',0,2.6,3.6,[('n9.mp3',0.3,'v')],[]),
('s16',5.0,8.0,4.8,[],[]),
('s22',0,8.0,11.6,[(R+'min_018082b.wav',0.2,'r')],[('ov/v_18_82b.png',0.4,11.4)]),
('s23',0,8.0,13.2,[('n10.mp3',0.3,'v')],[]),
('s24',0,6.59,14.4,[(R+'min_079026.mp3',0.2,'r')],[('ov/v_79_26.png',0.4,9.0),('ov/end7.png',9.4,14.4)]),
]
T=round(sum(s[3] for s in S),3)
inp=[];fc=[];ev=[];ov=[];t0=0;wins=[]
dur=lambda f: float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
for i,seg in enumerate(S):
    src,a,b,d,au,ovl=seg[:6]; cr=seg[6] if len(seg)>6 else None
    inp+=['-i',src+'.mp4']; f=d/(b-a)
    cs=f"crop=iw*{cr[2]-cr[0]}:ih*{cr[3]-cr[1]}:iw*{cr[0]}:ih*{cr[1]}," if cr else ''
    fc.append(f"[{i}:v]{cs}trim={a}:{b},setpts=(PTS-STARTPTS)*{f:.4f},fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
              f"scale=w='1080*(1+0.04*t/{d})':h=-2:eval=frame,crop=1080:1920,setsar=1,trim=0:{d}[v{i}]")
    for (fl,off,k) in au:
        st=t0+off; ev.append((fl,st)); ln=dur(fl)
        if k=='r': wins.append((st-0.4,st+ln+0.4))
        if st+ln>t0+d+0.05 and False: print('WARN overflow',src,fl,round(st+ln-(t0+d),2))
    for (p,x,y) in ovl: ov.append((p,t0+x,t0+y))
    t0+=d
n=len(S)
fc.append(''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0[vc]')
# merge consecutive identical overlays (verse 72 spans three segments)
m=[]
for p,a,b in ov:
    if m and m[-1][0]==p and abs(m[-1][2]-a)<0.6: m[-1]=(p,m[-1][1],b)
    else: m.append((p,a,b))
last='vc'
for j,(p,a,b) in enumerate(m):
    inp+=['-loop','1','-t',str(T),'-i',p]; k=n+j
    fc.append(f"[{k}:v]format=rgba,fade=t=in:st={a}:d=0.6:alpha=1,fade=t=out:st={b-0.6}:d=0.6:alpha=1[o{j}]")
    fc.append(f"[{last}][o{j}]overlay=0:0:enable='between(t,{a},{b})'[w{j}]"); last=f'w{j}'
base=n+len(m); vl=[]
for e,(fl,at) in enumerate(ev):
    inp+=['-i',fl]; idx=base+e
    fc.append(f"[{idx}:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,adelay={int(at*1000)}|{int(at*1000)}[e{e}]"); vl.append(f'[e{e}]')
fc.append(''.join(vl)+f'amix=inputs={len(vl)}:normalize=0:duration=longest,apad=whole_dur={T}[voc]')
fc.append('[voc]asplit=2[voc1][sc]')
# merge recitation windows that touch
w2=[]
for a,b in sorted(wins):
    if w2 and a<=w2[-1][1]+1.0: w2[-1]=(w2[-1][0],max(b,w2[-1][1]))
    else: w2.append((a,b))
mi=base+len(ev); inp+=['-i','music_long.wav']
g='*'.join(f"min(1,max(0,({a:.2f}-t)/1.2)+max(0,(t-{b:.2f})/1.2))" for a,b in w2)
fc.append(f"[{mi}:a]aresample=48000,aformat=channel_layouts=stereo,volume='0.55*{g}':eval=frame,afade=t=out:st={T-4}:d=4,apad=whole_dur={T}[mus]")
fc.append('[mus][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md]')
fc.append(f'[voc1][md]amix=inputs=2:normalize=0:duration=first,atrim=0:{T},alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[aout]')
print('T=',T,'events:',[(os.path.basename(f),round(t,2)) for f,t in ev]); print('mute',[(round(a,1),round(b,1)) for a,b in w2]); print('ov',[(os.path.basename(p),round(a,1),round(b,1)) for p,a,b in m])
cmd=['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(fc),'-map',f'[{last}]','-map','[aout]','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(T),'Musa_Film_Part7.mp4']
subprocess.run(cmd,check=True)
