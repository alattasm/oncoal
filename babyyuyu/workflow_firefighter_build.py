import subprocess
# (file, ss, src_len, start, end)
S=[('f1.mp4',0,10,0.0,11.6),('f2.mp4',0,6,11.6,18.6),('f2.mp4',6,4,18.6,24.0),('f3.mp4',6,4,24.0,27.8),('f1.mp4',6,4,27.8,31.6),('f3.mp4',0,10,31.6,39.5),('f4.mp4',0,10,39.5,46.6),('f6.mp4',0,5.5,46.6,52.1),('f5.mp4',4,6,52.1,56.1),('f6.mp4',5.5,4.5,56.1,62.0)]
T=62.0
inp=[];fl=[]
for i,(f,ss,ln,st,en) in enumerate(S):
    inp+=['-ss',str(ss),'-t',str(ln),'-i',f]
    out=en-st
    fl.append(f'[{i}:v]scale=720:1280,fps=30,setsar=1,setpts={out/ln:.4f}*(PTS-STARTPTS),trim=duration={out:.3f}[v{i}]')
n=len(S)
fl.append(''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0,fade=t=in:d=0.4,fade=t=out:st={T-0.8}:d=0.8[v]')
fl.append(f'[{n}:a]atrim=0:{T},afade=t=out:st={T-1}:d=1[a]')
subprocess.run(['ffmpeg','-v','error','-y']+inp+['-i','song.mp3','-filter_complex',';'.join(fl),'-map','[v]','-map','[a]','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(T),'Fire.mp4'],check=True)
