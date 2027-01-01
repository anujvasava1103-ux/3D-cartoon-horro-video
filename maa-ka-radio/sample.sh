#!/usr/bin/env bash
# 17.5 second silent sample of Episode 1 with the cartoon cast (timing and acting: CUT and ACT in src/board.js)
set -euo pipefail; cd "$(dirname "$0")"; TMP=${WORK:-work}/sample; mkdir -p out; npx esbuild src/board.js --bundle --outfile=dist/board.js --log-level=error; rm -rf "$TMP"
PAGE=board.html node render.cjs "$TMP" "${WIDTH:-1080}" "$(python3 -c "print(','.join(f'{i/24:.5f}' for i in range(420)))")" "${JOBS:-4}" K1
ffmpeg -v error -y -framerate 24 -i "$TMP/%04d.jpg" -c:v libx264 -crf 19 -maxrate 8M -bufsize 16M -pix_fmt yuv420p -movflags +faststart out/maa-ka-radio-sample-preview.mp4
