#!/bin/bash
set -eu
cd "$(dirname "$0")"
export D="${D:-$PWD/../../docs/6g}"
export FF="${FF:-ffmpeg}"
mkdir -p clips "$D"
python3 fonts.py
python3 render.py {0..31} 34 35 33
python3 assemble.py
"$FF" -v error -y -ss 3 -i "$D/6G.mp4" -frames:v 1 -q:v 1 "$D/Cover.jpg"
python3 guide.py
