#!/usr/bin/env bash
set -euo pipefail

# examples/figlet-toilet.sh — prefer system `figlet`/`toilet`, fall back to
# Node (`figlet` npm) or Python (`pyfiglet`) when binaries are not present.
# Writes outputs into the `examples/` directory (canonical names).

cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1

echo "=== figlet / fallback demo ==="

# FIGLET (system -> node -> python)
if command -v figlet >/dev/null 2>&1; then
  echo "Using system figlet"
  figlet "Hello"
  figlet "Hello" > out-figlet.txt
else
  echo "system figlet not found — trying fallbacks"
  if command -v node >/dev/null 2>&1 && [ -f ../examples/node-figlet-toilet.js ] || [ -f node-figlet-toilet.js ]; then
    echo "Using Node fallback"
    (cd .. && node examples/node-figlet-toilet.js)
    # copy node-generated file (if present) to canonical name
    [ -f ../examples/out-node-figlet.txt ] && cp ../examples/out-node-figlet.txt out-figlet.txt || true
  elif command -v python3 >/dev/null 2>&1 && [ -f ../examples/python-figlet-toilet.py ] || [ -f python-figlet-toilet.py ]; then
    echo "Using Python fallback"
    (cd .. && python3 examples/python-figlet-toilet.py)
    [ -f ../examples/out-pyfiglet.txt ] && cp ../examples/out-pyfiglet.txt out-figlet.txt || true
  else
    echo "ERROR: no figlet implementation available" >&2
    exit 1
  fi
fi

echo
# TOILET (system -> node -> python)
if command -v toilet >/dev/null 2>&1; then
  echo "Using system toilet"
  toilet "Hello"
  toilet "Hello" > out-toilet.txt
else
  echo "system toilet not found — trying fallbacks"
  if command -v node >/dev/null 2>&1 && [ -f ../examples/node-figlet-toilet.js ] || [ -f node-figlet-toilet.js ]; then
    echo "Using Node fallback (figlet)"
    (cd .. && node examples/node-figlet-toilet.js)
    [ -f ../examples/out-node-toilet.txt ] && cp ../examples/out-node-toilet.txt out-toilet.txt || true
  elif command -v python3 >/dev/null 2>&1 && [ -f ../examples/python-figlet-toilet.py ] || [ -f python-figlet-toilet.py ]; then
    echo "Using Python fallback (pyfiglet)"
    (cd .. && python3 examples/python-figlet-toilet.py)
    [ -f ../examples/out-pytoilet.txt ] && cp ../examples/out-pytoilet.txt out-toilet.txt || true
  else
    echo "ERROR: no toilet implementation available" >&2
    exit 1
  fi
fi

echo
# Fonts demo — produce additional toilet-style outputs (will use system toilet
# when available; otherwise use pyfiglet/node figlet as a fallback).

echo "=== toilet / fonts demo ==="
if command -v toilet >/dev/null 2>&1; then
  toilet -f mono12 "Fonts" > out-toilet-mono12.txt || true
  toilet -f future "Fonts" > out-toilet-future.txt || true
elif command -v python3 >/dev/null 2>&1; then
  python3 - <<'PY'
from pyfiglet import Figlet
f = Figlet(font='slant')
open('out-toilet-mono12.txt','w',encoding='utf8').write(f.renderText('Fonts'))
f2 = Figlet(font='big')
open('out-toilet-future.txt','w',encoding='utf8').write(f2.renderText('Fonts'))
print(f.renderText('Fonts'))
PY
elif command -v node >/dev/null 2>&1; then
  node -e "const fs=require('fs');const figlet=require('figlet');fs.writeFileSync('out-toilet-mono12.txt', figlet.textSync('Fonts','Standard'));fs.writeFileSync('out-toilet-future.txt', figlet.textSync('Fonts','Big'));"
else
  echo "No implementation available for fonts demo — skipping"
fi

echo
echo "Outputs written to examples/out-*.txt (figlet/toilet/fonts)"