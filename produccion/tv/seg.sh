#!/bin/bash
# $1 = input episode, $2 = output name
in="$1"; out="$2"
ffmpeg -y -loglevel error -i "$in" -filter_complex "[0:v]split[a][b];[a]scale=480:854,crop=480:270:0:292,boxblur=8:2,scale=1920:1080,eq=brightness=-0.06[bg];[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0,format=yuv420p[v]" \
  -map "[v]" -map 0:a -c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2 "$out.part.mp4" && mv "$out.part.mp4" "$out.mp4" && echo "ok $out"
