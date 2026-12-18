#!/usr/bin/env bash
# Dựng lại toàn bộ video: căn thời gian → vẽ khung hình → ghép.
# Chạy từ thư mục video/:  bash build/build.sh
set -euo pipefail
cd "$(dirname "$0")/.."
python3 build/plan.py
node build/render_frames.js
python3 build/assemble.py
