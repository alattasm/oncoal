import subprocess,json
D='/tmp/claude-0/s/775875998460/scratchpad/ep2tw/'
starts=[0,6.60898,10.814694,15.333878,19.121633,22.360816,27.350204,30.82449,35.186939,38.347755]
durs=[6.60898,4.205714,4.519184,3.787755,3.239184,4.989388,3.474286,4.362449,3.160816,7.549388]
def L(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
segs=[];vo=[]
t=0.0
for i in range(10):
    f=f'{D}s{i+1}.mp4'; cl=L(f)
    tgt=max(cl, durs[i]+0.35) if i<9 else max(cl,durs[i]+1.2)
    sp=min(tgt/cl,1.35)
    out=f'{D}seg{i+1}.mp4'
    vf=f'setpts={sp:.4f}*PTS,fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,tpad=stop_mode=clone:stop_duration=3,trim=0:{tgt:.3f},setsar=1'
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-vf',vf,'-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',out],check=True)
    segs.append(out); vo.append((t+0.15,starts[i],durs[i])); t+=tgt
open(D+'list.txt','w').write(''.join(f"file '{s}'\n" for s in segs))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',D+'list.txt','-c','copy',D+'v.mp4'],check=True)
fc=[];ins=[]
for k,(at,st,du) in enumerate(vo):
    fc.append(f'[1:a]atrim={st}:{st+du},asetpts=PTS-STARTPTS,adelay={int(at*1000)}|{int(at*1000)}[a{k}]')
F=max(0,t-2.9)
fc.append(f'[2:a]volume=0.22,atrim=0:{t},afade=t=out:st={F}:d=2.9[m]')
fc.append(''.join(f'[a{k}]' for k in range(10))+f'[m]amix=inputs=11:duration=longest:normalize=0,atrim=0:{t},alimiter=limit=0.95[a]')
subprocess.run(['ffmpeg','-v','error','-y','-i',D+'v.mp4','-i',D+'vo.mp3','-i','/tmp/claude-0/s/775875998460/scratchpad/hero1/music.mp3','-filter_complex',';'.join(fc),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',D+'out.mp4'],check=True)
print(t)
