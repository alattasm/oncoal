# usage: python3 workflow_synced_build.py <workdir> <out.mp4> <T> "file,ss,len,start,end;..."
import subprocess,sys,os
D,OUT,T,SPEC=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4]
S=[(a,float(b),float(c),float(d),float(e)) for a,b,c,d,e in (x.split(',') for x in SPEC.split(';'))]
inp=[];fl=[]
for i,(f,ss,ln,st,en) in enumerate(S):
    inp+=['-ss',str(ss),'-t',str(ln),'-i',os.path.join(D,f)]
    out=en-st
    fl.append(f'[{i}:v]scale=720:1280,fps=30,setsar=1,setpts={out/ln:.4f}*(PTS-STARTPTS),trim=duration={out:.3f}[v{i}]')
n=len(S)
fl.append(''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0,fade=t=in:d=0.4,fade=t=out:st={T-0.8}:d=0.8[v]')
fl.append(f'[{n}:a]atrim=0:{T},afade=t=out:st={T-1}:d=1[a]')
subprocess.run(['ffmpeg','-v','error','-y']+inp+['-i',os.path.join(D,'song.mp3'),'-filter_complex',';'.join(fl),'-map','[v]','-map','[a]','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(T),OUT],check=True)
