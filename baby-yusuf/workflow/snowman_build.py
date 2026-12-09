import subprocess, sys
S='/tmp/claude-0/s/775875998460/scratchpad'; O=S+'/snow_sc'; N=S+'/snow_new'; A=S+'/a2'; G=S+'/gp2'
F='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
OUT=sys.argv[1]; SONG=S+'/snow_music/m59.mp3'
# clip, clip_start, song_a, song_b, caption, lyric, fx
sc=[(N+'/n1.mp4',0,0.0,3.85,'SNOW DAY!',"Brr, it's snowing! Baby YuYu, let's go!",'punch'),
    (O+'/c2.mp4',0,3.85,7.6,'ROLL IT!','Roll, roll, roll the snow! Make a snowball!','punch'),
    (O+'/c3.mp4',0,7.6,11.4,'BIG, MIDDLE, LITTLE!','Big ball, middle ball, little ball on top!','punch'),
    (N+'/n2.mp4',0,11.4,15.0,'CARROT NOSE!','Carrot nose, button eyes, one, two, three!','punch'),
    (N+'/n3.mp4',0,15.0,19.0,'TA-DA!','A happy snowman, look at me!','punch'),
    (N+'/n4.mp4',0,22.8,26.4,'IT’S ALIVE!','Wake up, wake up, snowman friend! Hello!','shake'),
    (N+'/n5.mp4',0,26.4,30.5,'DANCE PARTY!',"Let's dance together, round again!",'pulse'),
    (N+'/n6.mp4',0,30.5,34.3,'WHEEE!','Slide, slide, slide on the ice! Whee!','punch'),
    (O+'/c9.mp4',0,34.3,38.1,'SNOWBALL FIGHT!','Throw a snowball! Nice, nice, nice!','shake'),
    (N+'/n7.mp4',0,38.1,42.0,'HIP HIP HOORAY!','Snowy day, hip hip hooray!','punch'),
    (N+'/n8.mp4',0,53.4,59.2,'BYE BYE!','Dance with snowman every day! Yay!','punch')]
inp=[]; fc=[]
def dur(p): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
for i,(c,ss,a,b,cap,lyr,fx) in enumerate(sc):
    inp+=['-i',c]; d=b-a; avail=dur(c)-ss-0.05; sp=min(1.0,avail/d)
    Z={'punch':'1+0.14*max(0\\,1-2.5*t)','shake':'1+0.10*max(0\\,1-2.5*t)','pulse':'1.04+0.04*abs(sin(PI*2.2*t))'}[fx]
    X="(iw-1080)/2"; Y="(ih-1920)/2"
    if fx=='shake': X+="+14*sin(t*55)*max(0\\,1-1.2*t)"; Y+="+10*cos(t*47)*max(0\\,1-1.2*t)"
    fc.append(f"[{i}:v]trim={ss}:{ss+avail},setpts=(PTS-STARTPTS)/{sp},fps=30,trim=0:{d},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=1,trim=0:{d},"
      f"scale=w=-2:h='trunc(1960*({Z})/2)*2':eval=frame,crop=1080:1920:'{X}':'{Y}',setsar=1,"
      f"drawtext=fontfile={F}:text='{cap}':fontsize=80:fontcolor=yellow:borderw=7:bordercolor=black:x=(w-text_w)/2:y='230-60*max(0\\,1-6*t)':alpha='min(1\\,t*6)',"
      f"drawtext=fontfile={F}:text='BABY YUYU ADVENTURES':fontsize=44:fontcolor=white:borderw=4:bordercolor=0x1565C0:x=(w-text_w)/2:y=110,"
      f"drawtext=fontfile={F}:text='{lyr.replace(chr(39),chr(8217))}':fontsize=44:fontcolor=white:borderw=6:bordercolor=0x1565C0:x=(w-text_w)/2:y=1600,"
      f"drawbox=c=white@0.75:t=fill:enable='lt(t,0.1)'[v{i}]")
n=len(sc)
fc.append(''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0[vc]')
starts=[]; t=0
for s in sc: starts.append(t); t+=s[3]-s[2]
TOT=t; fc.append(f"[vc]fade=t=out:st={TOT-0.7}:d=0.7[vout]")
k=n; inp+=['-i',SONG]; si=k; k+=1
for j,s in enumerate(sc):
    a,b=s[2],s[3]; fc.append(f"[{si}:a]atrim={a}:{b+0.03},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a}:d=0.03[g{j}]")
fc.append(''.join(f'[g{j}]' for j in range(n))+f"concat=n={n}:v=0:a=1,afade=t=out:st={TOT-1.2}:d=1.2[song]")
def add(path,at,vol):
    global k
    inp.extend(['-i',path]); lab=f'x{k}'
    fc.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={int(at*1000)}|{int(at*1000)},volume={vol}[{lab}]"); k+=1; return lab
labs=['song']
for i in range(1,n): labs.append(add(G+'/whoosh.wav',starts[i]-0.25,0.5))
labs.append(add(A+'/boom.mp3',starts[5]+0.3,0.5))
labs.append(add(A+'/laugh.mp3',starts[8]+1.0,0.45))
labs.append(add(A+'/cheer.mp3',starts[9]+0.5,0.55))
fc.append(''.join(f'[{l}]' for l in labs)+f"amix=inputs={len(labs)}:normalize=0,alimiter=limit=0.9,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
cmd=['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(fc),'-map','[vout]','-map','[aout]','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','44100','-movflags','+faststart','-t',str(TOT),OUT]
subprocess.run(cmd,check=True); print('total',TOT)
