#!/bin/sh
# The container's start (deploy/Dockerfile): set up the demo, then serve the page.
set -u
# A key pasted into a host's settings can pick up spaces or an arrow key (ESC [ A): drop them.
GEMINI_API_KEY="$(python -c 'import os, re; print(re.sub(r"\x1b\[[A-D]|\s", "", os.environ.get("GEMINI_API_KEY", "")), end="")')"
export GEMINI_API_KEY
python deploy/seed_demo.py || echo "start.sh: seed_demo.py failed (see above); the page starts anyway"
if [ -n "${GEMINI_API_KEY:-}" ]; then
  LLM="--llm"
else
  LLM=""
  echo "start.sh: GEMINI_API_KEY is not set, so the page runs without the LLM"
fi
exec python -m matheasy.ui $LLM --public --host 0.0.0.0 --port "${PORT:-7860}"
