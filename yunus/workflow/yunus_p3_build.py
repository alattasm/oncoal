import subprocess, os
os.chdir('/tmp/claude-0/s/775875998460/scratchpad/yunus_p3')
R='/tmp/claude-0/s/775875998460/scratchpad/recite/'
# each segment: (clip, in, out, target_len, [(audio, offset_in_seg, kind)], [(overlay, start_in_seg, end_in_seg)])
# kind: v = voice, r = recitation (music muted)
S=[
('s1',0,12.25,12.0,[('n0.mp3',0.5,'v')],[('ov/title3.png',0.3,6.5)]),
('s2',1.0,6.58,6.6,[('fx/d0.wav',2.9,'v')],[]),
('s3',0,6.58,7.0,[('fx/d1.wav',3.2,'v')],[]),
('s4',0,8.0,8.0,[('n1.mp3',0.4,'v')],[]),
('s5',0,10.14,10.6,[('n2.mp3',0.4,'v')],[]),
('s6',0,6.58,6.8,[('fx/d2.wav',2.3,'v')],[]),
('s7',0,7.29,7.0,[('n3.mp3',0.4,'v')],[]),
('s8',0,8.0,10.5,[(R+'min_010098.mp3',0.4,'r')],[('ov/v_10_98.png',0.4,10.5)]),
('s9',0,8.0,10.5,[],[('ov/v_10_98.png',0,10.5)]),
('s11',0,8.0,11.6,[],[('ov/v_10_98.png',0,11.3)]),
('s12',0,10.14,12.6,[('n4.mp3',0.4,'v')],[]),
('s13',0,8.0,8.0,[(R+'min_037147.mp3',0.4,'r')],[('ov/v_37_147.png',0.4,7.9)]),
('s14',0,7.29,7.0,[(R+'min_037148.mp3',0.4,'r')],[('ov/v_37_148.png',0.4,6.8)]),
('s15',0,6.57,6.6,[('fx/d3.wav',2.4,'v')],[]),
('s16',0,7.29,7.2,[('n5.mp3',0.4,'v')],[]),
('s17',0,7.29,7.4,[('n6.mp3',0.4,'v')],[]),
('s18',0,13.69,13.0,[('n7.mp3',0.5,'v')],[]),
('s19',0,8.0,8.4,[(R+'min_068050.mp3',0.4,'r')],[('ov/v_68_50.png',0.4,8.4)]),
('s20',0,12.25,12.5,[('n8.mp3',0.4,'v')],[('ov/end3.png',6.0,12.5)]),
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
cmd=['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(fc),'-map',f'[{last}]','-map','[aout]','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(T),'Yunus_Film_Part3.mp4']
subprocess.run(cmd,check=True)
