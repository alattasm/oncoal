import subprocess, sys
D='/tmp/claude-0/s/775875998460/scratchpad/musa'; OUT=sys.argv[1]
# (clip, out_dur, speed-stretch)
V=[('m0',6.0),('m1',9.0),('m2',8.0),('m3',8.0),('m4',8.0),('m5',7.0),('m6',7.0),('m7',7.0),('m8',9.0)]
inp=[]; fc=[]
for i,(c,d) in enumerate(V):
    inp+=['-i',f'{D}/{c}.mp4']
    src=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{D}/{c}.mp4']))-0.05
    sp=min(1.0,src/d) if c!='m8' else 1.0
    z="1.0+0.04*t/%s"%d   # slow push-in
    fc.append(f"[{i}:v]setpts=(PTS-STARTPTS)/{sp},fps=30,tpad=stop_mode=clone:stop_duration=3,trim=0:{d},setpts=PTS-STARTPTS,"
              f"scale=w=-2:h='trunc(1920*({z})/2)*2':eval=frame,crop=1080:1920,setsar=1[v{i}]")
n=len(V)
fc.append(''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0[vc]')
TOT=sum(d for _,d in V)
k=n
inp+=['-loop','1','-i',f'{D}/title.png']; ti=k; k+=1
inp+=['-loop','1','-i',f'{D}/endcard.png']; ei=k; k+=1
fc.append(f"[{ti}:v]format=rgba,fade=t=in:st=0.3:d=0.8:alpha=1,fade=t=out:st=5.0:d=0.8:alpha=1[tt]")
fc.append(f"[{ei}:v]format=rgba,fade=t=in:st=0:d=0.8:alpha=1,setpts=PTS+{TOT-4.5}/TB[ee]")
fc.append(f"[vc][tt]overlay=0:0:enable='lt(t,6)':shortest=0[v1];[v1][ee]overlay=0:0:enable='gte(t,{TOT-4.5})'[v2];[v2]fade=t=in:d=0.8,fade=t=out:st={TOT-1}:d=1[vout]")
inp+=['-i',f'{D}/narr.mp3']; ni=k; k+=1
inp+=['-i',f'{D}/lines.mp3']; li=k; k+=1
inp+=['-i',f'{D}/music.mp3']; mi=k; k+=1
NS=9.0  # narration start
fc.append(f"[{ni}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={int(NS*1000)}|{int(NS*1000)},volume=1.15[nar]")
fc.append(f"[{li}:a]aresample=44100,aformat=channel_layouts=stereo,asplit=2[la][lb]")
fc.append(f"[la]atrim=0:3.12,asetpts=PTS-STARTPTS,adelay=2000|2000,volume=1.2[ph]")
fc.append(f"[lb]atrim=3.12:5.8,asetpts=PTS-STARTPTS,adelay=6600|6600,volume=1.1,aecho=0.6:0.4:40:0.2[so]")
fc.append(f"[nar][ph][so]amix=inputs=3:normalize=0[voice]")
fc.append(f"[voice]asplit=2[vk][vm]")
fc.append(f"[{mi}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{TOT},afade=t=in:d=1.5,afade=t=out:st={TOT-3}:d=3,volume=0.55[mus]")
fc.append(f"[mus][vk]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck]")
fc.append(f"[duck][vm]amix=inputs=2:normalize=0,alimiter=limit=0.9,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
cmd=['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(fc),'-map','[vout]','-map','[aout]','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','44100','-movflags','+faststart','-t',str(TOT),OUT]
subprocess.run(cmd,check=True); print('total',TOT)
