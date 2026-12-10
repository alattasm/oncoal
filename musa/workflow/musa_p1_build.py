import subprocess, os
os.chdir('/tmp/claude-0/s/775875998460/scratchpad/musa_p1')
R='/tmp/claude-0/s/775875998460/scratchpad/recite/'
# (src, in, out, target)
segs=[('s1',0,6,8),('s2',0,6,8),('m0',0,6.55,10),('s3',0,6,12),('m1',4.9,6.55,4),('s4',0,6,6.5),
('s5',0,6,10),('s6',0,6,10),('s7',0,6,10),('s8',0,6,9),('s9',0,6,12.5),('s10',0,6,6.5),('s11',0,6,7.7),
('s12',0,6,7.3),('s13',0,6,7),('s14',2.1,6.5,11.5),('s15',0,6,12),('s16',0,6,10),('s17',0,6.55,10),('s18',0,6,8.5),
('s19',0,6,7),('s20',0,6,11)]
T=sum(s[3] for s in segs)
inp=[];fc=[]
for i,(src,a,b,d) in enumerate(segs):
    inp+=['-i',src+'.mp4']; f=d/(b-a)
    fc.append(f"[{i}:v]trim={a}:{b},setpts=(PTS-STARTPTS)*{f:.4f},fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
              f"scale=w='1080*(1+0.04*t/{d})':h=-2:eval=frame,crop=1080:1920,setsar=1,trim=0:{d}[v{i}]")
fc.append(''.join(f'[v{i}]' for i in range(len(segs)))+f'concat=n={len(segs)}:v=1:a=0[vc]')
n=len(segs)
ov=[('ov/title1.png',0.3,5.8),('ov/v_28_4.png',1.0,26.0),('ov/v_28_7.png',49.0,78.3),('ov/v_28_13.png',129.0,151.5),('ov/end1.png',194.0,T)]
last='vc'
for j,(p,a,b) in enumerate(ov):
    inp+=['-loop','1','-t',str(T),'-i',p]; k=n+j
    fc.append(f"[{k}:v]format=rgba,fade=t=in:st={a}:d=0.6:alpha=1,fade=t=out:st={b-0.6}:d=0.6:alpha=1[o{j}]")
    fc.append(f"[{last}][o{j}]overlay=0:0:enable='between(t,{a},{b})'[w{j}]"); last=f'w{j}'
base=n+len(ov)
# audio events: (file, in, out, at, vol, kind)
ev=[(R+'min_028004.mp3',0,None,1.0,1.0,'r'),
('n0.mp3',0,None,26.3,1,'v'),('lines.mp3',0,3.12,34.8,1,'v'),('lines.mp3',3.12,5.76,38.5,1,'v'),('n1.mp3',0,None,42.4,1,'v'),
(R+'min_028007.mp3',0,None,49.2,1,'r'),('n2.mp3',0,None,78.9,1,'v'),('n3.mp3',0,None,87.8,1,'v'),('n4.mp3',0,None,95.1,1,'v'),
('n5.mp3',0,None,100.4,1,'v'),('n6.mp3',0,None,106.8,1,'v'),('n7.mp3',0,None,114.4,1,'v'),('dlg.mp3',0,2.96,118.2,1,'v'),
('n8.mp3',0,None,121.8,1,'v'),(R+'min_028013.mp3',0,None,129.2,1,'r'),('n9.mp3',0,None,152.6,1,'v'),('n10.mp3',0,None,160.8,1,'v'),
('n11.mp3',0,None,175.0,1,'v'),('dlg.mp3',2.96,9.36,180.9,1,'v'),('n12.mp3',0,None,188.2,1,'v')]
vl=[]
for e,(f,a,b,at,vol,k) in enumerate(ev):
    inp+=['-i',f]; idx=base+e
    tr=f"atrim={a}:{b}," if b else f"atrim=start={a},"
    fc.append(f"[{idx}:a]{tr}asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={int(at*1000)}|{int(at*1000)}[e{e}]"); vl.append(f'[e{e}]')
fc.append(''.join(vl)+f'amix=inputs={len(vl)}:normalize=0:duration=longest,apad=whole_dur={T}[voc]')
fc.append('[voc]asplit=2[voc1][sc]')
mi=base+len(ev); inp+=['-i','music.mp3']
wins=[(0.0,26.6),(48.6,78.8),(128.6,152.0)]
g='*'.join(f"min(1,max(0,({a}-t)/1.2)+max(0,(t-{b})/1.2))" for a,b in wins)
fc.append(f"[{mi}:a]aresample=48000,aformat=channel_layouts=stereo,adelay=23000|23000,volume='0.55*{g}':eval=frame,afade=t=out:st={T-4}:d=4,apad=whole_dur={T}[mus]")
fc.append('[mus][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md]')
fc.append(f'[voc1][md]amix=inputs=2:normalize=0:duration=first,atrim=0:{T},alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[aout]')
cmd=['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(fc),'-map',f'[{last}]','-map','[aout]','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(T),'Musa_Film_Part1.mp4']
print('T=',T); subprocess.run(cmd,check=True)
