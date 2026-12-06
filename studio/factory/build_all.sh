#!/usr/bin/env bash
# Build every video in videos.json: voiceover -> vertical Short -> horizontal version,
# then the two weekly long videos stitched from the horizontal versions.
# Usage: bash build_all.sh WORK_DIR OUT_DIR
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$1"; OUT="$2"
mkdir -p "$WORK/audio" "$WORK/h" "$OUT/shorts" "$OUT/long"
python3 -I "$HERE/tts.py" "$WORK/audio"
for id in $(python3 -c "import json;[print(v['id']) for v in json.load(open('$HERE/videos.json'))]"); do
  [ -f "$WORK/audio/$id.words.json" ] || { echo "no audio: $id"; continue; }
  [ -f "$OUT/shorts/$id.mp4" ] || node "$HERE/render.js" "$id" "$WORK/audio" "$OUT/shorts/$id.mp4" 1080x1920
  [ -f "$WORK/h/$id.mp4" ] || node "$HERE/render.js" "$id" "$WORK/audio" "$WORK/h/$id.mp4" 1920x1080
done
stitch () {  # name id...
  local name="$1"; shift; local list="$WORK/$name.txt"; : > "$list"
  for id in "$@"; do [ -f "$WORK/h/$id.mp4" ] && echo "file '$WORK/h/$id.mp4'" >> "$list"; done
  ffmpeg -v error -y -f concat -safe 0 -i "$list" -c copy -movflags +faststart "$OUT/long/$name.mp4" && echo "long: $name"
}
stitch ai_6_settings_to_turn_off ai01_chatgpt_training_off ai03_gemini_humans_read ai04_linkedin_trains_ai ai05_x_grok_optout ai06_chatgpt_shared_links ai07_claude_copilot_switch
stitch ml_money_leaks_draining_your_paycheck ml02_48_hour_rule ml03_pay_yourself_first ml04_sinking_funds ml06_retention_call ml08_unit_price ml09_pay_in_4_trap ml10_starter_emergency_fund
