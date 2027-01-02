#!/usr/bin/env bash
# One episode, pictures and sound:  ./episode.sh ep1|ep2 . Needs node + playwright (chromium), ffmpeg, python3 with numpy, scipy, soundfile
set -euo pipefail; cd "$(dirname "$0")"; EP=${1:-ep1}; TMP=${WORK:-work}/${EP}k; PY=${PY:-python3}; mkdir -p "$TMP" out; $PY cut.py "$EP" "$TMP/voices"; $PY "sound_$EP.py" "$TMP/voices" "$TMP/mix.wav"
npx esbuild src/board.js --bundle --outfile=dist/board.js --log-level=error; PAGE=board.html node render.cjs "$TMP/frames" "${WIDTH:-1080}" all "${JOBS:-4}" "${EP}k"
G=$(ffmpeg -hide_banner -i "$TMP/mix.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p'); j() { echo "$G" | grep "\"$1\"" | grep -o '[-0-9.]*' | tail -1; }
ffmpeg -v error -y -framerate 24 -i "$TMP/frames/%04d.jpg" -i "$TMP/mix.wav" -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(j input_i):measured_TP=$(j input_tp):measured_LRA=$(j input_lra):measured_thresh=$(j input_thresh):offset=$(j target_offset):linear=true" -ar 48000 -c:a aac -b:a 192k -c:v libx264 -crf "${CRF:-19}" -maxrate 7M -bufsize 14M -pix_fmt yuv420p -movflags +faststart -t 60 "${OUT:-out/maa-ka-radio-$EP-preview.mp4}"
