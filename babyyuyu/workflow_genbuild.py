import subprocess,json,sys
cfg=json.load(open(sys.argv[1]))
D=cfg['dir'].rstrip('/')+'/'
starts=cfg['starts']; durs=cfg['durs']; files=cfg['files']
subprocess.run(['curl','-fsSL','-o',D+'vo.mp3',cfg['vo']],check=True)
def L(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
segs=[];vo=[];t=0.0;n=len(files)
for i,f in enumerate(files):
    tr=None; ss=0
    if isinstance(f,list):
        tr=f[1]
        if len(f)>2: ss=f[2]
        f=f[0]
    cl=L(D+f) if tr is None else tr
    tgt=max(min(cl,durs[i]+1.0), durs[i]+0.35) if i<n-1 else max(cl,durs[i]+1.2)
    sp=min(tgt/cl,1.35)
    out=f'{D}seg{i+1}.mp4'
    vf=f'setpts={sp:.4f}*PTS,fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,tpad=stop_mode=clone:stop_duration=4,trim=0:{tgt:.3f},setsar=1'
    subprocess.run(['ffmpeg','-v','error','-y']+['-ss',str(ss)]+([] if tr is None else ['-t',str(tr)])+['-i',D+f,'-vf',vf,'-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',out],check=True)
    segs.append(out); vo.append((t+0.15,starts[i],durs[i])); t+=tgt
open(D+'list.txt','w').write(''.join(f"file '{s}'\n" for s in segs))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',D+'list.txt','-c','copy',D+'v.mp4'],check=True)
fc=[]
for k,(at,st,du) in enumerate(vo):
    fc.append(f'[1:a]atrim={st}:{st+du},asetpts=PTS-STARTPTS,adelay={int(at*1000)}|{int(at*1000)}[a{k}]')
F=max(0,t-2.9)
fc.append(f'[2:a]volume=0.22,aloop=loop=-1:size=2e9,atrim=0:{t},afade=t=out:st={F}:d=2.9[m]')
fc.append(''.join(f'[a{k}]' for k in range(n))+f'[m]amix=inputs={n+1}:duration=longest:normalize=0,atrim=0:{t},alimiter=limit=0.95[a]')
subprocess.run(['ffmpeg','-v','error','-y','-i',D+'v.mp4','-i',D+'vo.mp3','-i',S_MUSIC if False else '/tmp/claude-0/s/775875998460/scratchpad/hero1/music.mp3','-filter_complex',';'.join(fc),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',cfg['out']],check=True)
from PIL import Image
ims=[]
for k in range(30):
    tt=0.3+k*(t-0.6)/29
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{tt:.2f}','-i',cfg['out'],'-frames:v','1','-vf','scale=180:320',D+'_c.png']); ims.append(Image.open(D+'_c.png').copy())
c=Image.new('RGB',(180*6,320*5))
for k,im in enumerate(ims): c.paste(im,((k%6)*180,(k//6)*320))
c.save(D+'final.jpg')
print(round(t,1))
