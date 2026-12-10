import subprocess, os
os.chdir('/tmp/claude-0/s/775875998460/scratchpad/musa_p2')
R='/tmp/claude-0/s/775875998460/scratchpad/recite/'
# (src, in, out, target)
segs=[('s1',0,6,8),('s2',0,6,6),('s3',1.4,6.5,7),('g4',0,6,9),('s5',0,6,8.5),('g6',0,6,9),('g7',0,6,8.5),('g8',0,6,11.5),
('g9',0,6,9.5),('s10',0,6,8.3),('s11',0,6,5.3),('s12',0,6,10.8),('s13',0,6,4.6),('s14',0,6,8),('s15',0,6,6),('s16',0,4.6,7.3),
('s17',0,6,6),('s18',0,6,9.6),('s19',0,6,11),('s14',3,6.4,9),('s20',0,6,14)]
T=sum(s[3] for s in segs)
inp=[];fc=[]
for i,(src,a,b,d) in enumerate(segs):
    inp+=['-i',src+'.mp4']; f=d/(b-a)
    fc.append(f"[{i}:v]trim={a}:{b},setpts=(PTS-STARTPTS)*{f:.4f},fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
              f"scale=w='1080*(1+0.04*t/{d})':h=-2:eval=frame,crop=1080:1920,setsar=1,trim=0:{d}[v{i}]")
fc.append(''.join(f'[v{i}]' for i in range(len(segs)))+f'concat=n={len(segs)}:v=1:a=0[vc]')
n=len(segs)
ov=[('ov/title2.png',0.3,5.8),('ov/v_28_24.png',30.4,47.3),('ov/v_20_12.png',106.4,119.8),('ov/v_20_25-28.png',150.2,165.8),('ov/end2.png',172.5,T)]
last='vc'
for j,(p,a,b) in enumerate(ov):
    inp+=['-loop','1','-t',str(T),'-i',p]; k=n+j
    fc.append(f"[{k}:v]format=rgba,fade=t=in:st={a}:d=0.6:alpha=1,fade=t=out:st={b-0.6}:d=0.6:alpha=1[o{j}]")
    fc.append(f"[{last}][o{j}]overlay=0:0:enable='between(t,{a},{b})'[w{j}]"); last=f'w{j}'
base=n+len(ov)
# audio events: (file, in, out, at, vol, kind)
ev=[('n0.mp3',0,None,1.5,1,'v'),('n1.mp3',0,None,8.5,1,'v'),('n2.mp3',0,None,14.4,1,'v'),('n3.mp3',0,None,21.4,1,'v'),
(R+'min_028024.mp3',0,None,30.6,1,'r'),('n4.mp3',0,None,47.9,1,'v'),('n5.mp3',0,None,56.3,1,'v'),('n6.mp3',0,None,67.8,1,'v'),
('n7.mp3',0,None,77.3,1,'v'),('n8.mp3',0,None,85.6,1,'v'),('n9.mp3',0,None,90.8,1,'v'),('n10.mp3',0,None,101.7,1,'v'),
(R+'min_020012.mp3',0,None,106.6,1,'r'),('n11.mp3',0,None,120.3,1,'v'),('n12.mp3',0,None,127.6,1,'v'),('n13.mp3',0,None,133.5,1,'v'),
('n14.mp3',0,None,143.2,1,'v'),('r20_25_28.mp3',0,None,150.4,1,'r'),('n15.mp3',0,None,165.8,1,'v')]
vl=[]
for e,(f,a,b,at,vol,k) in enumerate(ev):
    inp+=['-i',f]; idx=base+e
    tr=f"atrim={a}:{b}," if b else f"atrim=start={a},"
    fc.append(f"[{idx}:a]{tr}asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={int(at*1000)}|{int(at*1000)}[e{e}]"); vl.append(f'[e{e}]')
fc.append(''.join(vl)+f'amix=inputs={len(vl)}:normalize=0:duration=longest,apad=whole_dur={T}[voc]')
fc.append('[voc]asplit=2[voc1][sc]')
mi=base+len(ev); inp+=['-i','music.mp3']
wins=[(30.0,47.5),(106.0,120.0),(150.0,166.0)]
g='*'.join(f"min(1,max(0,({a}-t)/1.2)+max(0,(t-{b})/1.2))" for a,b in wins)
fc.append(f"[{mi}:a]aresample=48000,aformat=channel_layouts=stereo,volume='0.55*{g}':eval=frame,afade=t=out:st={T-4}:d=4,apad=whole_dur={T}[mus]")
fc.append('[mus][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md]')
fc.append(f'[voc1][md]amix=inputs=2:normalize=0:duration=first,atrim=0:{T},alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[aout]')
cmd=['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(fc),'-map',f'[{last}]','-map','[aout]','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(T),'Musa_Film_Part2.mp4']
print('T=',T); subprocess.run(cmd,check=True)
