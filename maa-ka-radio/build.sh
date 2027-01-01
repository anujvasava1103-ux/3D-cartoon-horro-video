#!/usr/bin/env bash
# Build one episode: build.sh ep1 [TAKES_DIR]. Needs node + playwright (chromium), ffmpeg, python3. WIDTH=540 gives a quick preview.
set -euo pipefail; cd "$(dirname "$0")"; L=${1:-ep1}; T=${2:-}; TMP=${WORK:-work}/$L; W=${WIDTH:-1080}; mkdir -p "$TMP" out; [ -d node_modules ] || npm ci
python3 timeline.py "$L" $T; npx esbuild src/main.js --bundle --minify --outfile=dist/bundle.js --log-level=error; rm -rf "$TMP/frames"; node render.cjs "$TMP/frames" "$W" all "${JOBS:-4}" "$L"
ffmpeg -v error -y -framerate 24 -i "$TMP/frames/%04d.jpg" -c:v libx264 -crf "${CRF:-20}" -maxrate 6M -bufsize 12M -pix_fmt yuv420p -movflags +faststart "${OUT:-out/maa-ka-radio-$L-preview.mp4}"
