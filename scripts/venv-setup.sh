#!/usr/bin/env bash
set -euo pipefail

# Create a .venv and install Python requirements (POSIX / WSL)
if command -v python3 >/dev/null 2>&1; then
  PY=python3
elif command -v python >/dev/null 2>&1; then
  PY=python
else
  echo "ERROR: python not found in PATH" >&2
  exit 1
fi

$PY -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo "Virtual environment created at .venv"
echo "Activate with: source .venv/bin/activate"