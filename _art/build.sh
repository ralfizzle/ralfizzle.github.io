#!/bin/sh
# Redraws the site's art. Needs Google Chrome and python3 with numpy, scipy and pillow.
set -e
cd "$(dirname "$0")"
A="$PWD"; I="$A/../images"; PY="${PYTHON:-python3}"
"$PY" textures.py "$I/ward"
"$PY" scene.py "$I/ds_512.png" "$A/scene.html"
"$PY" render.py "$A/scene.html" "$A/drawing.png" 2400x1200
"$PY" paint.py drawing.png scene.png 6 "$I/ds_512.png" scene.html.json
"$PY" render.py "file://$A/promo.html#cover" "$A/cover.png" 1920x1080 "file://$A/promo.html#banner" "$A/banner.png" 1360x480 "file://$A/promo.html#share" "$A/share.png" 1200x675
"$PY" -c "
from PIL import Image
for a,b,q in (('scene.png','ward/ward.jpg',84),('cover.png','ds_cover.jpg',92),('banner.png','ds_banner.jpg',92),('share.png','ds_share.jpg',90)):
    Image.open(a).convert('RGB').save('../images/'+b,quality=q)"
