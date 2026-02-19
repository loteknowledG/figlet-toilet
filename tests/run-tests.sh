#!/usr/bin/env bash
set -euo pipefail

echo "Running smoke tests for figlet and toilet..."

# Ensure binaries are available
command -v figlet >/dev/null 2>&1 || { echo "ERROR: figlet not found in PATH"; exit 1; }
command -v toilet >/dev/null 2>&1 || { echo "ERROR: toilet not found in PATH"; exit 1; }

# Run figlet and ensure it produces multi-line output
out_figlet=$(figlet Test)
lines_figlet=$(echo "$out_figlet" | wc -l)
if [ "$lines_figlet" -lt 2 ]; then
  echo "ERROR: figlet output looks wrong (too few lines)"; exit 1
fi

echo "figlet: OK (lines=$lines_figlet)"

# Run toilet and ensure it produces multi-line output
out_toilet=$(toilet Test)
lines_toilet=$(echo "$out_toilet" | wc -l)
if [ "$lines_toilet" -lt 2 ]; then
  echo "ERROR: toilet output looks wrong (too few lines)"; exit 1
fi

echo "toilet: OK (lines=$lines_toilet)"

# Fonts demo — expected outputs should exist (system or fallback)
if command -v toilet >/dev/null 2>&1; then
  bash examples/toilet-fonts.sh || true
  if [ -s examples/out-toilet-mono12.txt ] && [ -s examples/out-toilet-future.txt ]; then
    echo "toilet fonts demo: OK"
  else
    echo "ERROR: toilet fonts demo missing expected outputs"; exit 1
  fi
else
  # toilet missing — ensure fallback produced at least one fonts output
  if [ -s examples/out-toilet-mono12.txt ] || [ -s examples/out-toilet-future.txt ] || [ -s examples/out-node-toilet.txt ] || [ -s examples/out-pytoilet.txt ]; then
    echo "fonts demo (fallback): OK"
  else
    echo "toilet not found — fonts demo skipped"
  fi
fi

# Node.js fallback tests (if node is available)
if command -v node >/dev/null 2>&1; then
  if [ -f package-lock.json ]; then
    npm ci --no-audit --no-fund
  elif [ -f package.json ]; then
    npm install --no-audit --no-fund
  fi
  node tests/node-test.js
else
  echo "node not found — skipping Node tests"
fi

# Python fallback tests (if python3 is available)
if command -v python3 >/dev/null 2>&1; then
  # ensure pyfiglet is installed locally (install to user site if needed)
  python3 -c "import pkgutil, sys; sys.exit(0 if pkgutil.find_loader('pyfiglet') else 1)" || python3 -m pip install --user -r requirements.txt
  python3 tests/python-test.py
else
  echo "python3 not found — skipping Python tests"
fi

echo "All tests passed ✅"