#!/bin/bash
# One film of the series of ten, step by step. Always with FILM=<folder>. Work goes to /opt/phe/work/ten/<film>.
#   test <folder> [scene|all] [step] [pct] [spp]     test pictures and a sheet            (default: all 8 30 5)
#   draft <n>                                        every second frame, words, sound, <film>/draft<n>.mp4 and sheets
#   words <frames folder> <n>                        only words and frame effects over frames that exist, then the draft film again
#   plan <draft folder> | render | finish            the final: which frames, render them (hours: start it with nohup), then join, words, encode, checks
cd "$(dirname "$0")/.."; : ${FILM:?which film?}; export FILM; P="/opt/phe/b3d/bin/python -W ignore"; W=${W:-/opt/phe/work/ten/$FILM}; N=${N:-$(nproc)}; mkdir -p $W; END=$(python3 -c "import sys; sys.path.insert(0,'.'); from ten.$FILM.edit import END; print(END)"); LAST=$(python3 -c "import sys; sys.path.insert(0,'.'); import ten.$FILM.edit as E; print(getattr(E,'LAST',E.END))")
run() { mkdir -p $1; for k in $(seq 0 $((N-1))); do THREADS=1 $P ten/run.py $2 0 $LAST $4 $5 $1 $3 $k/$N > $1.$k.log 2>&1 & done; wait; grep -hE "Error|error:|Traceback" $1.*.log | grep -v CUEW | sort | uniq -c | head -5; }
parts() { for k in $(seq 0 $((N-1))); do "${@:2}" $(($1*k/N))-$(($1*(k+1)/N)) & done; wait; }
half() { node ten/type/type.js $W/w$2 540 0 $END 2 && $P ten/caps.py $1 $W/w$2 $W/c$2 0-$END 2; [ -f ten/$FILM/sound.py ] && $P ten/$FILM/sound.py $W/s$2.wav > $W/s$2.log 2>&1; S=$W/s$2.wav; [ -f $S ] || { S=$W/none.wav; ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=stereo -t 40 $S; }
  ffmpeg -v error -y -framerate 12 -pattern_type glob -i "$W/c$2/*.jpg" -i $S -vf "scale=720:1280:flags=lanczos,format=yuv420p" -c:v libx264 -preset medium -crf 23 -r 24 -af "aresample=192000,alimiter=limit=0.70:level=false:attack=2:release=60:latency=1,aresample=48000" -c:a aac -b:a 192k -aac_tns 0 -shortest -movflags +faststart $W/draft$2.mp4; $P tools/sheet.py $W/c$2 $W/draft$2-a.jpg 190 12 6 0-$((END/2)); $P tools/sheet.py $W/c$2 $W/draft$2-b.jpg 190 12 6 $((END/2))-$END
  mkdir -p $W/dbl$2; for i in $(seq 0 2 $((END-2))); do for j in $i $((i+1)); do ln -sf $(printf ../c$2/%04d.jpg $i) $W/dbl$2/$(printf %04d.jpg $j); done; done; $P tools/flicker.py $W/dbl$2 $END; sound $W/draft$2.mp4; ls -la $W/draft$2.mp4; }
# SOFT = ((74, 110, .5),) in edit.py: (first, last, strength) where the picture would flash more than three times a second; the light is evened out there, the words stay
soft() { R=$($P -c "from ten import film as F; S=getattr(F.E,'SOFT',()); print(','.join('%d-%d' % s[:2] for s in S), max([s[2] for s in S] or [0]))" | tail -1); [ "${R%% *}" = 0 ] || [ -z "${R%% *}" ] || { WORDS=$W/fw $P line/calm.py $W/fc $W/fcs ${R% *} ${R#* }; mv $W/fc $W/fc-raw$(date +%s); mv $W/fcs $W/fc; }; }
sound() { ffmpeg -hide_banner -nostats -i $1 -map 0:a -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|Peak:"; }
case $1 in
test) run $W/$2 ${3:-all} ${4:-8} ${5:-30} ${6:-5}; $P tools/sheet.py $W/$2 $W/$2.jpg 190 10; echo "look at $W/$2.jpg";;
draft) run $W/d$2 all 2 33 6; ls $W/d$2 | wc -l; half $W/d$2 $2;;
words) half $2 $3;;
plan) $P reels/quick.py half series $2 $W/f1 | head -1;;
render) for k in $(seq 1 $N); do BLOCK=8 THREADS=1 HOURS=9 $P reels/quick.py render series $W/f1 > $W/f1/r$k.log 2>&1 & sleep .3; done; wait; echo rendered;;
finish) parts $LAST $P reels/quick.py join series $W/f1; node ten/type/type.js $W/fw 1080 0 $END; parts $END $P ten/caps.py $W/f1/jpg $W/fw $W/fc; ls $W/fc | wc -l; soft; $P tools/flicker.py $W/fc $END; $P ten/$FILM/sound.py $W/final.wav > /dev/null 2>&1
  C=${CRF:-21}; bash tools/enc.sh $W/fc $W/final.wav $W/final.mp4 $C; while [ $(stat -c %s $W/final.mp4) -gt ${MAX:-27000000} ] && [ $C -lt 25 ]; do C=$((C+1)); bash tools/enc.sh $W/fc $W/final.wav $W/final.mp4 $C; done; echo "crf $C"; sound $W/final.mp4; ffprobe -v error -select_streams v -count_packets -show_entries stream=width,height,nb_read_packets,pix_fmt -show_entries format=duration,size -of default=nw=1 $W/final.mp4; $P tools/sheet.py $W/fc $W/final-a.jpg 190 12 12;;
esac
