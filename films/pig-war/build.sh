#!/bin/sh
# THE PIG WAR: rebuild the whole film from source.
#   sh build.sh            voice timeline -> score -> shots -> mix -> master -> mux
# Needs: rsvg-convert, ffmpeg, and the Lemo-Opuscar library venv (core + voice tiers).
# To regenerate the voice from scratch: python audio/tts_gentle.py audio/lines.json audio/voice
#   then: python $LIB/core/tts/asr_check.py audio/lines.json audio/voice --lang en
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$(cd "$HERE/../.." && pwd)}
export LIB
PY="$LIB/.venv/bin/python"
[ -x "$PY" ] || { echo "set LIB to the Lemo-Opuscar library folder (with its .venv)"; exit 1; }
command -v rsvg-convert >/dev/null || { echo "rsvg-convert missing (apt-get install librsvg2-bin)"; exit 1; }
cd "$HERE"
"$PY" timeline.py                      # lines, words, caption chunks, narration.wav
"$PY" audio/score.py                   # music.wav
"$PY" render.py shots all --jobs "${JOBS:-4}"   # one mp4 per shot (CRF 17), whips inside the shot files
"$PY" render.py concat                 # concat demuxer -> out/video.mp4
"$PY" audio/mix.py                     # effects, ambience, ducking, reel character -> mix.wav
"$PY" audio/master.py                  # two-pass loudnorm -14 LUFS -> master.wav
ffmpeg -y -loglevel error -i out/video.mp4 -i audio/master.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k \
  -shortest -movflags +faststart pig-war.mp4
ffmpeg -y -loglevel error -ss 2.3 -i pig-war.mp4 -frames:v 1 -q:v 2 poster.jpg
echo "pig-war.mp4"
