S=/tmp/claude-0/s/775875998460/scratchpad; cd $S/gp2
A=$S/a2; F=/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf
MUSIC=${MUSIC:-$A/action.mp3}; NATV=${NATV:-0.35}
caps=("GRANDPA IS COMING!" "WAITING FOR GRANDPA..." "GRANDPA!!!" "CN TOWER, TORONTO!" "AIRPLANE MODE: ON!" "SUPER HEROES!" "DANCE PARTY!" "OOPS! THE HAT!" "BEST SUMMER EVER!")
fc=""; for i in 0 1 2 3 4 5 6 7 8; do
 t="${caps[$i]}"
 Z="1+0.14*max(0\,1-2.5*t)"; [ $i = 6 ] && Z="1.04+0.04*abs(sin(PI*2.2*t))"
 X="(iw-1080)/2"; Y="(ih-1920)/2"
 if [ $i = 2 ] || [ $i = 5 ] || [ $i = 7 ]; then X="(iw-1080)/2+14*sin(t*55)*max(0\,1-1.2*t)"; Y="(ih-1920)/2+10*cos(t*47)*max(0\,1-1.2*t)"; fi
 fc+="[$i:v]trim=0:5,setpts=PTS-STARTPTS,fps=30,scale=w=-2:h='trunc(1960*($Z)/2)*2':eval=frame,crop=1080:1920:'$X':'$Y',setsar=1,"
 fc+="drawtext=fontfile=$F:text='$t':fontsize=74:fontcolor=yellow:borderw=7:bordercolor=black:x=(w-text_w)/2:y='230-60*max(0\,1-6*t)':alpha='min(1\,t*6)',"
 fc+="drawtext=fontfile=$F:text='BABY YUYU ADVENTURES':fontsize=44:fontcolor=white:borderw=4:bordercolor=0x1565C0:x=(w-text_w)/2:y=110,"
 fc+="drawbox=c=white@0.75:t=fill:enable='lt(t,0.1)'[v$i];"
 fc+="[$i:a]atrim=0:5,asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo[a$i];"
done
fc+="[v0][a0][v1][a1][v2][a2][v3][a3][v4][a4][v5][a5][v6][a6][v7][a7][v8][a8]concat=n=9:v=1:a=1[vc][ac];[vc]fade=t=out:st=44.3:d=0.7[vout];[ac]volume=$NATV[nat];"
fc+="[9:a]aloop=loop=1:size=2000000,atrim=0:45,afade=t=out:st=43:d=2,volume=0.9[mus];"
W=""; for k in 1 2 3 4 5 6 7 8; do d=$((k*5000-250)); W+="[14:a]adelay=$d|$d[w$k];"; done
fc+="[14:a]asplit=1[x];"; fc=${fc%"[14:a]asplit=1[x];"}
fc+="[14:a]asplit=8[s1][s2][s3][s4][s5][s6][s7][s8];"
for k in 1 2 3 4 5 6 7 8; do d=$((k*5000-250)); fc+="[s$k]adelay=$d|$d[w$k];"; done
fc+="[10:a]adelay=12300|12300,volume=0.8[boom];[11:a]adelay=36300|36300[lau];[12:a]adelay=40800|40800,volume=0.8[chr];[13:a]volume=0.8[dng];[15:a]adelay=20200|20200,volume=0.7[zoom];"
fc+="[mus][nat][boom][lau][chr][dng][zoom][w1][w2][w3][w4][w5][w6][w7][w8]amix=inputs=15:normalize=0,alimiter=limit=0.9,loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
ffmpeg -v error -y $(for i in 0 1 2 3 4 5 6 7 8; do echo -i s$i.mp4; done) -i $MUSIC -i $A/boom.mp3 -i $A/laugh.mp3 -i $A/cheer.mp3 -i $A/ding.mp3 -i whoosh.wav -i $A/ff.mp3 -filter_complex "$fc" -map "[vout]" -map "[aout]" -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 44100 -movflags +faststart -t 45 $OUT
