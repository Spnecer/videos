#!/bin/bash
set -eu
cd "$(dirname "$0")"
export D="${D:-$PWD/../../../docs/6g}"
mkdir -p "$D"
node_modules/.bin/esbuild main.js --bundle --minify --outfile="$D/harbour.js"
for f in Harbour.blend Harbour.glb; do
  if [ -f "$f" ]; then cp "$f" "$D/"; fi
done
cp node_modules/three/LICENSE "$D/Three-LICENSE.txt"
python3 - <<'PY'
from pathlib import Path
import base64,os
def enc(f):return base64.b64encode(Path(f).read_bytes()).decode()
p=Path("live.in").read_text().replace('__GUIDE__',Path('../guide.json').read_text()).replace('__TRACK__',Path('track.json').read_text()).replace('__FONT__',enc('../fonts/reg.ttf')).replace('__GLB__',enc(Path(os.environ['D'])/'Harbour.glb'))
(Path(os.environ["D"])/'live.html').write_text(p)
PY
