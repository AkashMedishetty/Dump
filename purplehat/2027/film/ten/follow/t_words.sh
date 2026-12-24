#!/bin/bash
# words over the test pictures of a folder: t_words.sh <folder> <out> f f f
cd "$(dirname "$0")/../.."; export FILM=follow; W=/opt/phe/work/ten/follow; rm -rf $W/$2; mkdir -p $W/$2; for f in ${@:3}; do (node ten/type/type.js $W/tw 540 $f $((f+1)) 1 >/dev/null && /opt/phe/b3d/bin/python -W ignore ten/caps.py $W/$1 $W/tw $W/$2 $f-$((f+1)) 1) & while [ $(jobs -rp | wc -l) -ge 4 ]; do sleep .2; done; done; wait; /opt/phe/b3d/bin/python tools/sheet.py $W/$2 $W/$2.jpg 300 ${CC:-8}
