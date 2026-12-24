#!/bin/bash
# a few frames at once: t_hall.sh <out folder> <pct> <spp> f f f ...
cd "$(dirname "$0")/../.."; export FILM=follow; O=/opt/phe/work/ten/follow/$1; rm -rf $O; mkdir -p $O; P=$2; S=$3; shift 3
one() { THREADS=1 /opt/phe/b3d/bin/python -W ignore ten/run.py all $1 $(($1+1)) $P $S $O > $O/$1.log 2>&1; grep -hE "Error" $O/$1.log | grep -v CUEW; }
for f in $*; do while [ $(jobs -rp | wc -l) -ge ${J:-4} ]; do sleep .3; done; one $f & done; wait; /opt/phe/b3d/bin/python tools/sheet.py $O $O.jpg ${CW:-300} ${CC:-6}
