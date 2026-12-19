import subprocess
# (file, ss, src_len, start, end)
S=[('w1.mp4',0,10,0.0,11.9),('w2.mp4',1,9,11.9,18.1),('w3.mp4',0,10,18.1,31.8),('w4.mp4',0,10,31.8,39.8),('w5.mp4',0,8,39.8,46.0),('w3.mp4',5,5,46.0,50.2),('w4.mp4',6,4,50.2,54.3),('w6.mp4',0,10,54.3,62.0)]
T=62.0
inp=[];fl=[]
for i,(f,ss,ln,st,en) in enumerate(S):
    inp+=['-ss',str(ss),'-t',str(ln),'-i',f]
    out=en-st
    fl.append(f'[{i}:v]scale=720:1280,fps=30,setsar=1,setpts={out/ln:.4f}*(PTS-STARTPTS),trim=duration={out:.3f}[v{i}]')
n=len(S)
fl.append(''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0,fade=t=in:d=0.4,fade=t=out:st={T-0.8}:d=0.8[v]')
fl.append(f'[{n}:a]atrim=0:{T},afade=t=out:st={T-1}:d=1[a]')
subprocess.run(['ffmpeg','-v','error','-y']+inp+['-i','song.mp3','-filter_complex',';'.join(fl),'-map','[v]','-map','[a]','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(T),'CarWash.mp4'],check=True)
