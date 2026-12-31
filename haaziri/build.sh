#!/usr/bin/env bash
# Rebuild the teaser. Needs: node + playwright (chromium), ffmpeg, python3 with kokoro-onnx soundfile numpy scipy.
# MODELS must hold kokoro-v1.0.onnx and voices-v1.0.bin (github.com/thewh1teagle/kokoro-onnx, release model-files-v1.0).
set -euo pipefail; cd "$(dirname "$0")"
MODELS=${MODELS:-models} PY=${PYTHON:-python3} TMP=${WORK:-work} WIDTH=${WIDTH:-1080} JOBS=${JOBS:-4}
mkdir -p "$TMP" out
"$PY" voices.py "$MODELS" "$TMP/vo"
"$PY" sound.py "$TMP/vo" "$TMP/mix.wav" src/lipsync.js
npx esbuild src/main.js --bundle --minify --outfile=dist/bundle.js --log-level=error
rm -rf "$TMP/frames"; node render.cjs "$TMP/frames" "$WIDTH" all "$JOBS"
ffmpeg -v error -y -framerate 24 -i "$TMP/frames/%04d.jpg" -i "$TMP/mix.wav" -af loudnorm=I=-14:TP=-1.5 -ar 48000 \
  -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart out/haaziri-teaser.mp4
