#!/bin/bash
# words and frame effects over test pictures: c.sh <folder> <frame> ...      writes <folder>-c and one picture of all
cd "$(dirname "$0")/../.."; export FILM=meet; W=/opt/phe/work/ten/meet; d=${1:?folder}; shift
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c "node ten/type/type.js $W/$d-w 540 {} \$(({}+1)) 1 >/dev/null 2>&1; /opt/phe/b3d/bin/python -W ignore ten/caps.py $W/$d $W/$d-w $W/$d-c {}-\$(({}+1))"
/opt/phe/b3d/bin/python ten/meet/row.py $W/$d-c.jpg ${H:-620} $W/$d-c/*.jpg
