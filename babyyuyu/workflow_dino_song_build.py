import subprocess, sys, os
D='/tmp/claude-0/s/775875998460/scratchpad/dsong/'
os.chdir(D)
# (file, start-in-clip, timeline start, timeline end)
S=[('d1.mp4',0,0.0,6.0),
   ('d10.mp4',0,6.0,11.2),
   ('d2.mp4',0,11.2,17.5),
   ('d3.mp4',0,17.5,24.2),
   ('d4.mp4',0,24.2,31.9),
   ('d5.mp4',0,31.9,39.7),
   ('d6.mp4',0,39.7,44.2),
   ('d7.mp4',0.5,44.2,48.0),
   ('d8.mp4',0,48.0,53.6),
   ('d3.mp4',0.3,53.6,59.0),
   ('d2.mp4',0.5,59.0,63.3),
   ('d9.mp4',0,63.3,70.0)]
END=70.0
vf='scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30'
segs=[]
for k,(f,ss,a,b) in enumerate(S):
    need=b-a
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))-ss-0.05
    sp=min(max(need/dur,1.0),1.35) if need>dur else 1.0
    o=f'g{k}.mp4'
    pad=max(0,need-dur*sp)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',f,'-an','-vf',f'{vf},setpts={sp}*PTS,tpad=stop_mode=clone:stop_duration={pad+0.1}','-t',str(need),'-c:v','libx264','-crf','18','-pix_fmt','yuv420p',o],check=True)
    segs.append(o)
open('list.txt','w').write(''.join(f"file '{s}'\n" for s in segs))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list.txt','-c','copy','v.mp4'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','v.mp4','-i','song.mp3','-filter_complex',f'[1:a]atrim=0:{END},afade=t=out:st={END-3}:d=3[a];[0:v]fade=t=out:st={END-0.6}:d=0.6[v]','-map','[v]','-map','[a]','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(END),'out.mp4'],check=True)
print('done')
