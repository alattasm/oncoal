cd /home/user/oncoal/musa
P=(Musa_Film_Part1.mp4 Musa_Film_Part2.mp4 Musa_Film_Part3.mp4 Musa_Film_Part4.mp4 Musa_Film_Part5.mp4 Musa_Film_Part6.mp4 Musa_Film_Part7.mp4)
E=(194.0 172.5 180.8 181.6 228.4 181.7 245.7)
in=(); fc=""; cat=""
for i in 0 1 2 3 4 5 6; do
  in+=(-i ${P[$i]}); e=${E[$i]}; fo=$(echo "$e-0.5" | bc); ao=$(echo "$e-0.8" | bc)
  vf="trim=0:$e,setpts=PTS-STARTPTS,fade=t=out:st=$fo:d=0.5"; af="atrim=0:$e,asetpts=PTS-STARTPTS,aresample=48000,afade=t=out:st=$ao:d=0.8"
  [ $i -gt 0 ] && vf="$vf,fade=t=in:st=0:d=0.4" && af="$af,afade=t=in:st=0:d=0.3"
  fc+="[$i:v]$vf[v$i];[$i:a]$af[a$i];"; cat+="[v$i][a$i]"
done
fc+="${cat}concat=n=7:v=1:a=1[v][a]"
ffmpeg -v error -y "${in[@]}" -filter_complex "$fc" -map "[v]" -map "[a]" -c:v libx264 -preset faster -b:v 1250k -maxrate 1800k -bufsize 3600k -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart Musa_Full_Film.mp4
ls -la Musa_Full_Film.mp4; ffprobe -v error -show_entries format=duration -of csv=p=0 Musa_Full_Film.mp4
