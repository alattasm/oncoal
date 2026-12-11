# Join the three Thamud parts into one film, cutting the "to be continued" endings of parts 1 and 2.
S=${1:-/tmp/claude-0/s/775875998460/scratchpad}
P=($S/thamud_p1/Thamud_Film_Part1.mp4 $S/thamud_p2/Thamud_Film_Part2.mp4 $S/thamud_p3/Thamud_Film_Part3.mp4)
E=(171.2 163.6 196.0)
in=(); fc=""; cat=""
for i in 0 1 2; do
  in+=(-i ${P[$i]}); e=${E[$i]}; fo=$(echo "$e-0.5" | bc); ao=$(echo "$e-0.8" | bc)
  vf="trim=0:$e,setpts=PTS-STARTPTS,fade=t=out:st=$fo:d=0.5"; af="atrim=0:$e,asetpts=PTS-STARTPTS,aresample=48000,afade=t=out:st=$ao:d=0.8"
  [ $i -gt 0 ] && vf="$vf,fade=t=in:st=0:d=0.4" && af="$af,afade=t=in:st=0:d=0.3"
  fc+="[$i:v]$vf[v$i];[$i:a]$af[a$i];"; cat+="[v$i][a$i]"
done
fc+="${cat}concat=n=3:v=1:a=1[v][a]"
ffmpeg -v error -y "${in[@]}" -filter_complex "$fc" -map "[v]" -map "[a]" -c:v libx264 -preset medium -b:v 4000k -maxrate 5000k -bufsize 8000k -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart /home/user/oncoal/thamud/Thamud_Full_Film.mp4
