#!/bin/sh
set -e; cd "$(dirname "$0")"
ffmpeg -y -loglevel error -f concat -safe 0 -i build/list.txt -i build/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest musa_film.mp4
