#!/bin/bash
# One part of a film's final render, on a machine of its own. Parts end on cuts, so nothing is lost at the seams.
#   FILM=call bash tools/part.sh 0 234        needs ten/<film>/plan.json (from "film.sh plan"); makes ten/<film>/parts/0000.mp4, picture only, with words
#   FILM=call bash tools/part.sh all          on the director's machine: puts the parts and the sound together -> <work>/final.mp4
cd "$(dirname "$0")/.."; : ${FILM:?which film?}; export FILM PCT=${PCT:-75}; P="/opt/phe/b3d/bin/python -W ignore"; W=${W:-/opt/phe/work/ten/$FILM}; N=$(nproc); A=$1; B=$2; CRF=${CRF:-21}; mkdir -p $W/f1 ten/$FILM/parts
LIM="aresample=192000,alimiter=limit=0.70:level=false:attack=2:release=60:latency=1,aresample=48000"
if [ "$A" = all ]; then
  $P ten/$FILM/sound.py $W/final.wav > /dev/null 2>&1; for f in $(ls ten/$FILM/parts/*.mp4 | sort); do echo "file '$PWD/$f'"; done > $W/parts.txt; cat $W/parts.txt
  ffmpeg -v error -y -f concat -safe 0 -i $W/parts.txt -i $W/final.wav -map 0:v -map 1:a -c:v copy -af "$LIM" -c:a aac -b:a 320k -aac_tns 0 -shortest -movflags +faststart $W/final.mp4
  ffmpeg -hide_banner -nostats -i $W/final.mp4 -map 0:a -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|Peak:"; ffprobe -v error -select_streams v -count_packets -show_entries stream=width,height,nb_read_packets,pix_fmt -show_entries format=duration,size -of default=nw=1 $W/final.mp4; exit; fi
python3 -c "import json; p=json.load(open('ten/$FILM/plan.json')); p['spp']={k: v for k, v in p['spp'].items() if $A <= int(k) < $B}; json.dump(p, open('$W/f1/plan.json', 'w')); print(len(p['spp']), 'frames to render')"
date +%T; for k in $(seq 1 $N); do BLOCK=6 THREADS=1 HOURS=9 $P reels/quick.py render series $W/f1 > $W/f1/r$k.log 2>&1 & sleep .3; done; wait; date +%T; grep -hE "Error|Traceback" $W/f1/r*.log | grep -v CUEW | head -3; echo "$(ls $W/f1/exr/*.json | wc -l) rendered"
part() { for k in $(seq 0 $((N-1))); do "$@" $((A+(B-A)*k/N))-$((A+(B-A)*(k+1)/N)) & done; wait; }
part $P reels/quick.py join series $W/f1; node ten/type/type.js $W/fw 1080 $A $B; part $P ten/caps.py $W/f1/jpg $W/fw $W/fc; echo "$(ls $W/fc | wc -l) finished"
ffmpeg -v error -y -framerate 24 -start_number $A -i "$W/fc/%04d.jpg" -frames:v $((B-A)) -vf "scale=in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p" -c:v libx264 -crf $CRF -preset slow -g 48 -bf 2 -x264-params open-gop=0 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 12288 ten/$FILM/parts/$(printf %04d $A).mp4
$P tools/sheet.py $W/fc $W/part.jpg 190 12 8 $A-$B; ls -la ten/$FILM/parts; date +%T
