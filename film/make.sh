#!/bin/bash
# ./make.sh video1|video2 [samples] [scale]     full quality is 72 samples at scale 1. Safe to stop and run again
set -e; cd "$(dirname "$0")"; v=$1; spp=${2:-72}; sc=${3:-1}; PY=${PY:-../.venv/bin/python}; BL=${BL:-.blender/bin/python}; W=${WORKERS:-4}; B=build; F=$B/frames_$v; O=$B/words_$v
[ -n "$v" ] || { echo "usage: ./make.sh video1|video2 [samples] [scale]"; exit 1; }
$PY prep.py $v; N=$($PY -c "import sys; sys.path.insert(0,\"timeline\"); import $v; print($v.N)" | tail -1); mkdir -p $F
for j in $(seq 0 $((W-1))); do $BL render.py $v "$(seq -s, $j $W $((N-1)))," $spp $sc $F > $B/log_${v}_$j.txt 2>&1 & done; wait
[ "$(ls $F | grep -c json)" -eq "$N" ] || { echo "some frames are missing, see $B/log_${v}_*.txt, then run this again"; exit 1; }
rm -rf $O; seq 0 50 $((N-1)) | xargs -P 8 -I{} sh -c 'e=$(({}+50)); [ $e -gt '$N' ] && e='$N'; '$PY' words.py '$v' '$F' '$O' {} $e 1 '$sc' > /dev/null'
ffmpeg -y -loglevel error -framerate 60 -i $O/%05d.png -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -movflags +faststart $B/$v.mp4; echo "$B/$v.mp4"
