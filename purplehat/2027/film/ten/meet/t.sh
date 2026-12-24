#!/bin/bash
# test pictures: t.sh <new folder> <pct> <spp> <frame> ...      four at a time; frames that are there already are skipped, so take a new folder each time
cd "$(dirname "$0")/../.."; export FILM=meet; W=/opt/phe/work/ten/meet/${1:?folder}; mkdir -p $W; pct=$2; spp=$3; shift 3
printf '%s\n' "$@" | THREADS=1 xargs -P 4 -I{} sh -c "/opt/phe/b3d/bin/python -W ignore ten/run.py all {} \$(({}+1)) $pct $spp $W 2>&1 | grep -vE 'Fra:|CUEW|^\$' | tail -4"
