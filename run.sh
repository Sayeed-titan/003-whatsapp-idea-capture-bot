#!/usr/bin/env bash
# Local run helper (macOS / Linux):  ./run.sh
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
  echo "Creating virtualenv..."
  python3 -m venv .venv
  ./.venv/bin/python -m pip install --upgrade pip
  ./.venv/bin/python -m pip install -r requirements.txt
fi

if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "Created .env from .env.example — fill in your keys, then re-run."
  exit 0
fi

echo "Starting bot on http://localhost:8000 ..."
./.venv/bin/python main.py
