#!/usr/bin/env bash
set -euo pipefail

# Dedicated demo: several toilet/font examples (writes out-toilet-*.txt)
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1

echo "=== toilet fonts demo ==="
if command -v toilet >/dev/null 2>&1; then
  toilet -f mono12 "Fonts" > out-toilet-mono12.txt || true
  toilet -f future "Fonts" > out-toilet-future.txt || true
  toilet -f mono12 -F metal "Color" > out-toilet-mono12-metal.txt || true
  echo "Wrote: out-toilet-mono12.txt, out-toilet-future.txt, out-toilet-mono12-metal.txt"
else
  echo "system 'toilet' not found — using fallbacks (pyfiglet/node figlet)"
  if command -v python3 >/dev/null 2>&1; then
    python3 - <<'PY'
from pyfiglet import Figlet
f=Figlet(font='slant')
open('out-toilet-mono12.txt','w',encoding='utf8').write(f.renderText('Fonts'))
open('out-toilet-future.txt','w',encoding='utf8').write(Figlet(font='big').renderText('Fonts'))
print('Wrote pyfiglet fallback files')
PY
  elif command -v node >/dev/null 2>&1; then
    node -e "const fs=require('fs');const figlet=require('figlet');fs.writeFileSync('out-toilet-mono12.txt', figlet.textSync('Fonts','Standard'));fs.writeFileSync('out-toilet-future.txt', figlet.textSync('Fonts','Big'));console.log('Wrote node figlet fallback files')"
  else
    echo "No fallback available: install toilet, node (figlet) or python (pyfiglet)" >&2
    exit 1
  fi
fi
