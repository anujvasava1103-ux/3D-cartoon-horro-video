#!/usr/bin/env bash
# Rebuild the teaser: build.sh [en|hi|ep1|ep2]. Needs: node + playwright (chromium), ffmpeg, python3 with kokoro-onnx soundfile numpy scipy.
# MODELS must hold kokoro-v1.0.onnx and voices-v1.0.bin (github.com/thewh1teagle/kokoro-onnx, release model-files-v1.0).
set -euo pipefail; cd "$(dirname "$0")"
L=${1:-en}; OUT=out/haaziri-teaser.mp4; [ "$L" = hi ] && OUT=out/haaziri-teaser-hindi.mp4; [[ "$L" = ep? ]] && OUT=out/haaziri-$L-hindi.mp4
MODELS=${MODELS:-models} PY=${PYTHON:-python3} TMP=${WORK:-work}/$L WIDTH=${WIDTH:-1080} JOBS=${JOBS:-4}
mkdir -p "$TMP" out
if [[ "$L" = ep? ]]; then "$PY" "sound_$L.py" "takes/$L" "$TMP/mix.wav" "src/$L.data.js"
else
if [ "$L" = hi ]; then rm -rf "$TMP/vo"; cp -r takes/hi "$TMP/vo"; else "$PY" voices.py "$MODELS" "$TMP/vo"; fi
"$PY" sound.py "$TMP/vo" "$TMP/mix.wav" "src/lipsync.$L.js" "$L"
fi
npx esbuild src/main.js --bundle --minify --outfile=dist/bundle.js --log-level=error
rm -rf "$TMP/frames"; node render.cjs "$TMP/frames" "$WIDTH" all "$JOBS" "$L"
ffmpeg -v error -y -framerate 24 -i "$TMP/frames/%04d.jpg" -i "$TMP/mix.wav" -af loudnorm=I=-14:TP=-1.5 -ar 48000 \
  -c:v libx264 -crf 20 -maxrate 6M -bufsize 12M -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
