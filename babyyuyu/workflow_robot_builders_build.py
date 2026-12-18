import subprocess
S=[('r1.mp4',0,8.0, 0.0, 8.0),('n2.mp4',0,10,8.0,20.4),('c1.mp4',0,10,20.4,31.9),('r3.mp4',0,5,31.9,36.0),('r3.mp4',5,5,36.0,42.75),('n4.mp4',1.5,8.5,44.1,50.2),('n5.mp4',3,5,50.2,54.1),('n6.mp4',0,10,54.1,61.4)]
# segment 5 freezes until 44.1
inp=[];fl=[];k=0
for i,(f,ss,ln,st,en) in enumerate(S):
    inp+=['-ss',str(ss),'-t',str(ln),'-i',f]
    out=en-st; fac=out/ln
    pad=''
    if i==4: pad=f',tpad=stop_mode=clone:stop_duration={44.1-en:.3f}'
    fl.append(f'[{i}:v]scale=1280:720,fps=30,setsar=1,setpts={fac:.4f}*(PTS-STARTPTS){pad},trim=duration={(44.1-st) if i==4 else out:.3f}[v{i}]')
n=len(S)
fl.append(''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0,fade=t=in:d=0.4,fade=t=out:st=60.6:d=0.8[v]')
fl.append(f'[{n}:a]atrim=0:61.4,afade=t=out:st=60.4:d=1[a]')
cmd=['ffmpeg','-v','error','-y']+inp+['-i','song.mp3','-filter_complex',';'.join(fl),'-map','[v]','-map','[a]','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t','61.4','Robots.mp4']
subprocess.run(cmd,check=True)
