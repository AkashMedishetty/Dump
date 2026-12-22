#!/bin/bash
# ./export.sh <folder with sting.wav and sting-name.wav> <out folder> [threads]     every size and colour of the sting, with sound; and four with a clear background
cd "$(dirname "$0")"; S=$1; O=$2; J=${3:-2}; T=$(mktemp -d); mkdir -p "$O"
one() { IFS=, read -r size w h name tone floor <<< "$1"; n=phe-sting$([ $name = 1 ] && echo -name)-$tone-$size; len=$([ $name = 1 ] && echo 4.5 || echo 3); wav="$S/sting$([ $name = 1 ] && echo -name).wav"
  node film.js "$T/$n" $w $h $name $tone $floor 60 > /dev/null; A="-framerate 60 -i $T/$n/%04d.png -i $wav -vf tpad=stop_mode=clone:stop_duration=5"
  if [ $tone = colour ] || [ $tone = light ]; then ffmpeg -v error -y $A -t $len -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le -qscale:v 12 -c:a pcm_s16le "$O/$n.mov"
  else ffmpeg -v error -y $A,scale=out_color_matrix=bt709:out_range=tv -t $len -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart "$O/$n.mp4"; fi; rm -rf "$T/$n"; echo $n; }
export -f one; export S O T
{ for s in 9x16,1080,1920 1x1,1080,1080 16x9,1920,1080; do for t in white blue; do for n in 0 1; do echo $s,$n,$t,1; done; done; done; for s in 9x16,1080,1920 16x9,1920,1080; do for t in colour light; do echo $s,0,$t,0; done; done; } | xargs -P $J -I{} bash -c 'one {}'; rm -rf "$T"
