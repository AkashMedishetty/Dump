#!/bin/bash
# auto.sh <folder> <percent> <samples> [step] [workers]: the whole film, several workers side by side; can be started again at any time, finished frames stay
cd "$(dirname "$0")/../.."; O=$1; P=$2; Q=$3; S=${4:-1}; W=${5:-2}; PY=/opt/phe/b3d/bin/python; mkdir -p $O; export NUMBA_NUM_THREADS=2
rmdir $O/.[0-9][0-9][0-9][0-9] 2>/dev/null
$PY -c "
import sys; sys.path.insert(0,'.'); from ten.small.edit import CUTS
B=int('${BLOCK:-20}')*$S
for s,a,b in CUTS:
    for i in range(a,b,B): print(s,i,min(b,i+B))" > $O/jobs.txt
grep -E "${ONLY_SHOTS:-.}" $O/jobs.txt | xargs -P $W -L 1 bash -c 'n=$(ls '$O' | grep -cE "^[0-9]+\.jpg$"); THREADS=${THREADS:-2} BLOCK=999 '$PY' -W ignore ten/small/run.py $0 $1 $2 '$P' '$Q' '$O' '$S' > '$O'/$0-$1.log 2>&1 || echo "failed $0 $1" >> '$O'/failed.txt'
