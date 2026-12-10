import subprocess, os
os.chdir('/tmp/claude-0/s/775875998460/scratchpad/musa_p4')
R='/tmp/claude-0/s/775875998460/scratchpad/recite/'
# each segment: (clip, in, out, target_len, [(audio, offset_in_seg, kind)], [(overlay, start_in_seg, end_in_seg)])
# kind: v = voice, r = recitation (music muted)
S=[
('s1',0,8,8.4,[('n0.mp3',0.6,'v')],[('ov/title4.png',0.3,7.0)]),
('s2',0,5.16,5.4,[(R+'min_007133.mp3',0.4,'r')],[('ov/v_7_133.png',0.2,5.4)]),
('s3',0,5.18,5.4,[],[('ov/v_7_133.png',0,5.4)]),
('s4',0,5.16,5.4,[],[('ov/v_7_133.png',0,5.4)]),
('s5',0,5.18,5.6,[],[('ov/v_7_133.png',0,5.4)],(0,0.58,0.42,1.0)),
('s6',0,8,9.6,[('n1.mp3',0.3,'v')],[]),
('s7',0,8,8.3,[('fx/d0s.wav',2.0,'v')],[]),
('s8',0,5.16,5.2,[],[]),
('s9',0,7.29,7.3,[('fx/d1.wav',0.7,'v')],[],(0.12,0,0.80,0.68)),
('s10',0,6.59,6.6,[('n2.mp3',0.8,'v')],[]),
('s11',0,6.57,6.6,[('n3.mp3',0.3,'v')],[]),
('s12',0,5.18,5.8,[('fx/d2.wav',0.8,'v')],[]),
('s13',0,8,8.4,[('n4.mp3',0.3,'v')],[]),
('s14',0,8,12.2,[(R+'min_026061.mp3',0.3,'r')],[('ov/v_26_61.png',0.1,12.0)]),
('s15',0,6.59,8.3,[(R+'min_026062.mp3',0.3,'r')],[('ov/v_26_62.png',0.1,8.1)]),
('s15',3.0,6.59,5.0,[(R+'min_026063.mp3',0.2,'r')],[('ov/v_26_63.png',0.1,5.0)]),
('s16',0,5.2,5.0,[],[('ov/v_26_63.png',0,5.0)]),
('s17',2.0,8,6.0,[],[('ov/v_26_63.png',0,5.8)]),
('s18',0,6.57,6.6,[('n5.mp3',0.3,'v')],[]),
('s19',0,5.16,5.2,[('n6.mp3',0.3,'v')],[]),
('s20',0,4.2,6.4,[('n7.mp3',0.5,'v')],[]),
('s21',0,6.58,6.6,[('n8.mp3',0.3,'v')],[]),
('s22',0,8,11.6,[(R+'min_010092.mp3',0.4,'r')],[('ov/v_10_92.png',0.2,11.6)]),
('s23',0,4,8.4,[],[('ov/v_10_92.png',0,8.2)]),
('s23',4,8,5.0,[],[]),
('s24',0,8,11.0,[('n9.mp3',0.5,'v')],[('ov/end4.png',7.3,11.0)]),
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
        if st+ln>t0+d+0.05 and src not in ('s2','s15','s22','s23'): print('WARN overflow',src,fl,round(st+ln-(t0+d),2))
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
cmd=['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(fc),'-map',f'[{last}]','-map','[aout]','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(T),'Musa_Film_Part4.mp4']
subprocess.run(cmd,check=True)
