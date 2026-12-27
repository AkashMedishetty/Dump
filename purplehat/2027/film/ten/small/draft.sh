#!/bin/bash
# draft.sh <folder with frames> <out.mp4> [width of the words, 720] [sound]: words and sound over the frames that are there (a missing frame is replaced by the one before)
cd "$(dirname "$0")/../.."; F=$1; O=$2; W=${3:-720}; S=${4:-ten/small/look/sound.m4a}; T=${F%/}-film; PY="/opt/phe/b3d/bin/python -W ignore"; export FILM=small; rm -rf $T; mkdir -p $T/jpg/m $T/words
E=$($PY -c "
import os, shutil, sys; sys.path.insert(0,'.'); from ten.small.edit import END
L=None; miss=0
for f in range(END):
    p='$F/%04d.jpg'%f
    if os.path.exists(p): L=f
    else: miss+=1
    if L is None: L=next(g for g in range(END) if os.path.exists('$F/%04d.jpg'%g))
    os.symlink(os.path.abspath('$F/%04d.jpg'%L),'$T/jpg/%04d.jpg'%f); m='$F/m/%04d.png'%L
    if os.path.exists(m): os.symlink(os.path.abspath(m),'$T/jpg/m/%04d.png'%f)
print('missing',miss,file=sys.stderr); print(END)")
H=$((E/2)); if [ -d "$WORDS" ]; then rm -rf $T/words; ln -s "$WORDS" $T/words; else node ten/type/type.js $T/words $W 0 $H & node ten/type/type.js $T/words $W $H $E & wait; fi        # WORDS=<folder>: words that exist already
MATTE=$T/jpg/m $PY ten/caps.py $T/jpg $T/words $T/out 0-$H & MATTE=$T/jpg/m $PY ten/caps.py $T/jpg $T/words $T/out $H-$E & wait
ffmpeg -v error -y -framerate 24 -i $T/out/%04d.jpg -i $S -vf "scale=in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p" -c:v libx264 -preset medium -crf ${CRF:-20} -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart "$O" < /dev/null; $PY tools/flicker.py $T/out $E | tail -4; ls -la "$O"
