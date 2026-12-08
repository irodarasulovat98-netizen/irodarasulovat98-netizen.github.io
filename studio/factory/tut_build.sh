#!/usr/bin/env bash
# Build one weekly tutorial in parallel parts, then join and add the voiceover.
# Usage: bash tut_build.sh ID AUDIO_DIR BROLL_DIR OUT_DIR [PARTS=2]
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"; ID=$1; AUD=$2; BR=$3; OUT=$4; N=${5:-2}
mkdir -p "$OUT"
python3 -B "$HERE/align.py" "$ID" "$AUD"
node "$HERE/tut_render.js" "$ID" "$AUD" "$BR" "$OUT/prep_$ID" --stills 0 >/dev/null; rm -rf "$OUT/prep_$ID"  # cut b-roll frames once
pids=(); for k in $(seq 0 $((N-1))); do node "$HERE/tut_render.js" "$ID" "$AUD" "$BR" "$OUT/$ID.part$k.mp4" --part $k $N > "$OUT/$ID.part$k.log" 2>&1 & pids+=($!); done
for p in "${pids[@]}"; do wait $p; done
: > "$OUT/$ID.parts.txt"; for k in $(seq 0 $((N-1))); do echo "file '$OUT/$ID.part$k.mp4'" >> "$OUT/$ID.parts.txt"; done
ffmpeg -v error -y -f concat -safe 0 -i "$OUT/$ID.parts.txt" -i "$AUD/$ID.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k \
  -af loudnorm=I=-14:TP=-1.5 -shortest -movflags +faststart "$OUT/$ID.mp4"
rm -f "$OUT"/$ID.part*.mp4 "$OUT/$ID.parts.txt"
echo "built $OUT/$ID.mp4 $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/$ID.mp4")s"
