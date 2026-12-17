import subprocess, os
D='/tmp/claude-0/s/775875998460/scratchpad/fdance/'
os.chdir(D)
# (file, ss, src_len, timeline_start, move_end, freeze_end)  freeze_end>move_end => hold last frame (FREEZE)
S=[('n7.mp4',0,5.2, 0.0, 7.1, 7.1),
   ('n1.mp4',0,6.0, 7.1,15.4,15.4),
   ('n2.mp4',0.2,5.8,15.4,21.2,23.0),
   ('n3.mp4',0.2,5.8,23.0,28.8,30.3),
   ('n4.mp4',0.0,6.0,30.3,36.7,38.0),
   ('n5.mp4',0.0,6.0,38.0,44.2,45.8),
   ('n6.mp4',0.0,6.0,45.8,52.2,53.3),
   ('n7.mp4',0.3,3.0,53.3,56.5,56.5),
   ('n7.mp4',3.0,3.0,56.5,62.0,62.0)]
END=62.0
vf='scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30'
segs=[]
for k,(f,ss,L,a,m,e) in enumerate(S):
    mv=m-a; sp=min(max(mv/L,1.0),1.35)
    if mv<L: L=mv; sp=1.0
    hold=(e-m)+max(0,mv-L*sp)
    o=f'g{k}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t',str(L),'-i',f,'-an','-vf',f'{vf},setpts={sp}*PTS,tpad=stop_mode=clone:stop_duration={hold+0.1}','-t',str(e-a),'-c:v','libx264','-crf','18','-pix_fmt','yuv420p',o],check=True)
    segs.append(o)
open('list.txt','w').write(''.join(f"file '{s}'\n" for s in segs))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list.txt','-c','copy','v.mp4'],check=True)
# music dips right after each sung "Freeze!" so the freeze feels real
dips=[(21.6,22.7),(29.2,30.1),(37.0,37.9),(44.6,45.6),(52.6,53.2)]
vol='+'.join(f"between(t,{x},{y})" for x,y in dips)
af=f"volume='if({vol},0.12,1)':eval=frame,atrim=0:{END},afade=t=out:st={END-2.5}:d=2.5"
subprocess.run(['ffmpeg','-v','error','-y','-i','v.mp4','-i','song.mp3','-filter_complex',f'[1:a]{af}[a];[0:v]fade=t=out:st={END-0.5}:d=0.5[v]','-map','[v]','-map','[a]','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(END),'-movflags','+faststart','out.mp4'],check=True)
print('done')
