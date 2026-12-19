import subprocess
# (file, ss, src_len, start, end, extra_filter)
# retake of scene 3 has no text; old blur kept unused
B='delogo=x=2:y=555:w=95:h=72,delogo=x=243:y=598:w=155:h=70'  # blur "THREE" text on train cars (768x1344 source)
S=[('t1.mp4',0,10,0.0,11.0,''),('t2.mp4',0,5,11.0,16.5,''),('t2.mp4',5,5,16.5,22.5,''),('t1.mp4',5,4.5,22.5,27.0,''),
   ('t3.mp4',0,4.5,27.0,31.5,''),('t3.mp4',4.5,5.5,31.5,36.0,''),('t4.mp4',0,3.5,36.0,38.8,''),('t4.mp4',4,4.5,38.8,42.5,''),
   ('t5.mp4',0,10,42.5,50.5,''),('t6.mp4',0,10,50.5,60.7,'')]
T=60.7
inp=[];fl=[]
for i,(f,ss,ln,st,en,x) in enumerate(S):
    inp+=['-ss',str(ss),'-t',str(ln),'-i',f]
    out=en-st
    pre=(x+',') if x else ''
    fl.append(f'[{i}:v]{pre}scale=720:1280,fps=30,setsar=1,setpts={out/ln:.4f}*(PTS-STARTPTS),trim=duration={out:.3f}[v{i}]')
n=len(S)
fl.append(''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0,fade=t=in:d=0.4,fade=t=out:st={T-0.8}:d=0.8[v]')
fl.append(f'[{n}:a]atrim=0:{T},afade=t=out:st={T-1}:d=1[a]')
subprocess.run(['ffmpeg','-v','error','-y']+inp+['-i','song.mp3','-filter_complex',';'.join(fl),'-map','[v]','-map','[a]','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(T),'DinoTrain.mp4'],check=True)
