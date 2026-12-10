import subprocess, os
os.chdir('/tmp/claude-0/s/775875998460/scratchpad/musa_p5')
R='/tmp/claude-0/s/775875998460/scratchpad/recite/'
# each segment: (clip, in, out, target_len, [(audio, offset_in_seg, kind)], [(overlay, start_in_seg, end_in_seg)])
# kind: v = voice, r = recitation (music muted)
S=[
('s1',0,8,8.4,[('n0.mp3',0.6,'v')],[('ov/title5.png',0.3,7.0)]),
('s2',0,6.59,5.4,[(R+'min_002057.mp3',0.4,'r')],[('ov/v_2_57.png',0.2,5.4)]),
('s3',0,3.3,4.2,[],[('ov/v_2_57.png',0,4.2)]),
('s4',0,6.58,6.6,[],[('ov/v_2_57.png',0,6.6)],(0.2,0,0.78,0.59)),
('s3',3.3,6.58,4.4,[],[('ov/v_2_57.png',0,4.4)]),
('s1',3.5,8,6.6,[],[('ov/v_2_57.png',0,6.3)],(0.1,0.19,0.9,1.0)),
('s5',0,5.18,7.0,[('n1.mp3',0.3,'v'),(R+'min_002060.mp3',5.0,'r')],[('ov/v_2_60.png',6.2,7.0)],(0,0.1,0.64,0.77)),
('s6',0,6.59,7.2,[],[('ov/v_2_60.png',0,7.2)],(0,0.05,0.52,0.57)),
('s7',0,6.59,6.9,[],[('ov/v_2_60.png',0,6.9)]),
('s8',0,5.18,5.6,[],[('ov/v_2_60.png',0,5.6)]),
('s9',1.5,6.59,8.6,[],[('ov/v_2_60.png',0,8.4)],(0.2,0,0.8,0.6)),
('s10',0,7.29,11.6,[('n2.mp3',0.3,'v'),('n3.mp3',8.5,'v')],[]),
('s11',0,6.59,8.0,[(R+'min_007143.mp3',2.6,'r')],[('ov/v_7_143_0.png',3.6,8.0)]),
('s12',0,6.58,9.6,[],[('ov/v_7_143_0.png',0,9.2)]),
('s13',0,6.59,12.6,[],[('ov/v_7_143_1.png',1.2,12.6)]),
('s14',0,6.59,11.4,[],[('ov/v_7_143_2.png',0.6,11.4)]),
('s15',0,6.59,10.8,[],[('ov/v_7_143_3.png',0.1,10.4)]),
('s16',0,7.29,7.3,[('n4.mp3',0.3,'v')],[]),
('s17',0,6.59,6.6,[('n5.mp3',0.4,'v')],[]),
('s18',0,6.59,7.0,[(R+'min_020088.mp3',0.3,'r')],[('ov/v_20_88.png',0.2,7.0)]),
('s19',0,6.57,7.4,[],[('ov/v_20_88.png',0,7.2)]),
('s20',0,8,9.2,[('n6.mp3',0.3,'v')],[]),
('s21',0,5.16,5.4,[('fx/d0.wav',0.9,'v')],[]),
('s22',0,6.59,6.4,[('n7.mp3',0.4,'v')],[]),
('s23g',0,6.29,9.0,[('n8.mp3',0.3,'v')],[]),
('s24',0,9.44,9.6,[('fx/d1.wav',1.2,'v')],[]),
('s25',0,8,9.2,[('n9.mp3',0.3,'v')],[]),
('s26',0,8,16.0,[(R+'min_007154t.wav',0.3,'r')],[('ov/v_7_154.png',0.4,16.0)]),
('s2',1.5,6.59,5.4,[],[('ov/end5.png',0.4,5.4)],(0.2,0,0.8,0.55)),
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
mi=base+len(ev); inp+=['-i','music.mp3']
g='*'.join(f"min(1,max(0,({a:.2f}-t)/1.2)+max(0,(t-{b:.2f})/1.2))" for a,b in w2)
fc.append(f"[{mi}:a]aresample=48000,aformat=channel_layouts=stereo,volume='0.55*{g}':eval=frame,afade=t=out:st={T-4}:d=4,apad=whole_dur={T}[mus]")
fc.append('[mus][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md]')
fc.append(f'[voc1][md]amix=inputs=2:normalize=0:duration=first,atrim=0:{T},alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[aout]')
print('T=',T,'events:',[(os.path.basename(f),round(t,2)) for f,t in ev]); print('mute',[(round(a,1),round(b,1)) for a,b in w2]); print('ov',[(os.path.basename(p),round(a,1),round(b,1)) for p,a,b in m])
cmd=['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(fc),'-map',f'[{last}]','-map','[aout]','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(T),'Musa_Film_Part5.mp4']
subprocess.run(cmd,check=True)
