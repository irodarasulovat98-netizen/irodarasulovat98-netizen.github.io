#!/usr/bin/env bash
# Build every video in videos.json: voiceover -> vertical Short -> horizontal version,
# then the weekly long videos from longs.json, stitched from the horizontal versions.
# Every finished MP4 is then copied into the repo (studio/videos/...), added to
# studio/videos/manifest.json, committed and pushed by publish.py. Nothing is posted to YouTube.
# Usage: bash build_all.sh WORK_DIR        (set NO_PUBLISH=1 to only render)
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$1"; OUT="$WORK/out"
PUB="python3 $HERE/publish.py"
mkdir -p "$WORK/audio" "$WORK/h" "$OUT/shorts" "$OUT/long"
python3 -I "$HERE/tts.py" "$WORK/audio"
for id in $(python3 -c "import json;[print(v['id']) for v in json.load(open('$HERE/videos.json'))]"); do
  [ -f "$WORK/audio/$id.words.json" ] || { echo "no audio: $id"; continue; }
  if [ "$(python3 -c "import json;print(next(v.get('format','short') for v in json.load(open('$HERE/videos.json')) if v['id']=='$id'))")" = tutorial ]; then
    $PUB has long "$id" || [ -f "$OUT/long/$id.mp4" ] || node "$HERE/render.js" "$id" "$WORK/audio" "$OUT/long/$id.mp4" 1920x1080
    continue
  fi
  if ! $PUB has short "$id" && [ ! -f "$OUT/shorts/$id.mp4" ]; then
    node "$HERE/render.js" "$id" "$WORK/audio" "$OUT/shorts/$id.mp4" 1080x1920
  fi
  [ -f "$WORK/h/$id.mp4" ] || node "$HERE/render.js" "$id" "$WORK/audio" "$WORK/h/$id.mp4" 1920x1080
done
for name in $(python3 -c "import json;[print(v['id']) for v in json.load(open('$HERE/longs.json'))]"); do
  $PUB has long "$name" && continue
  list="$WORK/$name.txt"; : > "$list"
  for id in $(python3 -c "import json;[print(' '.join(v['parts'])) for v in json.load(open('$HERE/longs.json')) if v['id']=='$name']"); do
    [ -f "$WORK/h/$id.mp4" ] && echo "file '$WORK/h/$id.mp4'" >> "$list"
  done
  ffmpeg -v error -y -f concat -safe 0 -i "$list" -c copy -movflags +faststart "$OUT/long/$name.mp4" && echo "long: $name"
done
[ "${NO_PUBLISH:-0}" = 1 ] && exit 0
for f in "$OUT"/shorts/*.mp4; do [ -f "$f" ] && $PUB add --kind short "$f"; done
for f in "$OUT"/long/*.mp4; do [ -f "$f" ] && $PUB add --kind long "$f"; done
$PUB push
