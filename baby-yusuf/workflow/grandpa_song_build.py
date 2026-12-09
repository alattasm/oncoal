import subprocess, sys
S='/tmp/claude-0/s/775875998460/scratchpad'; G=S+'/gp2'; A=S+'/a2'
F='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
OUT=sys.argv[1]
INTRO=1.45
# clip, clip_start, out_dur, song_start, song_end, caption, lyric, fx
sc=[('s0',0.0,INTRO+3.55,None,None,'GRANDPA IS COMING!','Buckle up, YuYu, here we go!','punch'),
    ('s1',0.0,3.60,3.55,7.15,'WAITING FOR GRANDPA...',"Grandpa's coming, yes I know!",'punch'),
    ('s2',1.2,3.80,7.15,10.95,'GRANDPA!!!','Grandpa! Grandpa! Big hug for you!','shake'),
    ('s3',0.0,3.60,10.95,14.55,'CN TOWER, TORONTO!','Up the CN Tower, what a view!','punch'),
    ('s4',1.0,3.70,18.05,21.75,'AIRPLANE MODE ON!','Spin me like an airplane, zoom zoom zoom!','punch'),
    ('s5',0.0,7.30,21.75,29.05,'SUPER HEROES!','Super YuYu, Super Grandpa, boom boom boom!','shake'),
    ('s6',1.0,3.70,36.25,39.95,'DANCE PARTY!','Dance, dance, Grandpa, shake it all day!','pulse'),
    ('s7',1.0,3.65,39.95,43.60,'OOPS! THE HAT!','Oops! There goes your hat, hooray!','shake'),
    ('s8',0.6,4.45,54.55,59.00,'BEST SUMMER EVER!','Best summer ever! Bye bye!','punch')]
inp=[]; fc=[]
for i,(c,ss,d,_,_,cap,lyr,fx) in enumerate(sc):
    inp+=['-i',f'{G}/{c}.mp4']
    avail=5.1-ss; sp=min(1.0,avail/d)  # slow down if clip too short
    Z={'punch':'1+0.14*max(0\\,1-2.5*t)','shake':'1+0.10*max(0\\,1-2.5*t)','pulse':'1.04+0.04*abs(sin(PI*2.2*t))'}[fx]
    X="(iw-1080)/2"; Y="(ih-1920)/2"
    if fx=='shake': X+="+14*sin(t*55)*max(0\\,1-1.2*t)"; Y+="+10*cos(t*47)*max(0\\,1-1.2*t)"
    lyr_t = INTRO if i==0 else 0
    fc.append(f"[{i}:v]trim={ss}:{ss+avail},setpts=(PTS-STARTPTS)/{sp},fps=30,trim=0:{d},setpts=PTS-STARTPTS,"
      f"scale=w=-2:h='trunc(1960*({Z})/2)*2':eval=frame,crop=1080:1920:'{X}':'{Y}',setsar=1,"
      f"drawtext=fontfile={F}:text='{cap}':fontsize=74:fontcolor=yellow:borderw=7:bordercolor=black:x=(w-text_w)/2:y='230-60*max(0\\,1-6*t)':alpha='min(1\\,t*6)',"
      f"drawtext=fontfile={F}:text='BABY YUYU ADVENTURES':fontsize=44:fontcolor=white:borderw=4:bordercolor=0x1565C0:x=(w-text_w)/2:y=110,"
      +(f"drawtext=fontfile={F}:text='Baba! Baba!':fontsize=80:fontcolor=0x7CFC00:borderw=7:bordercolor=black:x=(w-text_w)/2:y=1580:enable='between(t,0.1,{INTRO})'," if i==0 else "")+
      f"drawtext=fontfile={F}:text='{lyr.replace(chr(39),chr(8217))}':fontsize=46:fontcolor=white:borderw=6:bordercolor=0xD81B60:x=(w-text_w)/2:y=1600:enable='gte(t,{lyr_t})',"
      f"drawbox=c=white@0.75:t=fill:enable='lt(t,0.1)'[v{i}]")
n=len(sc)
fc.append(''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0[vc]')
starts=[]; t=0
for s in sc: starts.append(t); t+=s[2]
TOT=t
fc.append(f"[vc]fade=t=out:st={TOT-0.7}:d=0.7[vout]")
k=n; inp+=['-i',G+'/song.mp3']; si=k; k+=1
# song pieces
segs=[(3.55*0,3.55)]+[(s[3],s[4]) for s in sc[1:]]
segs[0]=(0.0,3.55)
for j,(a,b) in enumerate(segs):
    fc.append(f"[{si}:a]atrim={a}:{b+0.03},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a}:d=0.03[g{j}]")
fc.append(''.join(f'[g{j}]' for j in range(len(segs)))+f"concat=n={len(segs)}:v=0:a=1,adelay={int(INTRO*1000)}|{int(INTRO*1000)},afade=t=out:st={TOT-1.5}:d=1.5[song]")
def add(path,at,vol):
    global k
    inp.extend(['-i',path]); lab=f'x{k}'
    fc.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={int(at*1000)}|{int(at*1000)},volume={vol}[{lab}]"); k+=1; return lab
labs=['song']
labs.append(add(G+'/baba.mp3',0.05,1.4))
for i in range(1,n): labs.append(add(G+'/whoosh.wav',starts[i]-0.25,0.6))
labs.append(add(A+'/boom.mp3',starts[2]+2.6,0.6))
labs.append(add(A+'/laugh.mp3',starts[7]+0.8,0.5))
labs.append(add(A+'/cheer.mp3',starts[8]+1.0,0.6))
fc.append(''.join(f'[{l}]' for l in labs)+f"amix=inputs={len(labs)}:normalize=0,alimiter=limit=0.9,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
cmd=['ffmpeg','-v','error','-y']+inp+['-filter_complex',';'.join(fc),'-map','[vout]','-map','[aout]','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','44100','-movflags','+faststart','-t',str(TOT),OUT]
subprocess.run(cmd,check=True); print('total',TOT)
