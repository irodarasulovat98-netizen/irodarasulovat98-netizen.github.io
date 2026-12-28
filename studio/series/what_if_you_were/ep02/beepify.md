Beep replacement (after gvoice.py → vo_beep.wav, atempo=1.12 → vo_fast.wav):
whisper word timings → every word "beep/peep/boop" is muted (start-0.02..end+0.04) and replaced by a tone:
Beep = 1320 Hz + 1760 Hz square-ish blips (0.09 s each); Boop = 700→420 Hz down-chirp 0.16 s; "happy beep" = two rising chirps, spoken "happy" muted too.
Never touch similar words (sleep, keep). Verify with whisper that no "beep" word remains.
