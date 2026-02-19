# figlet + toilet — examples and tests

This repo demonstrates using the system CLIs `figlet` and `toilet` (WSL / Ubuntu). It includes example scripts, tests, and a GitHub Actions workflow that installs the CLIs and runs the tests.

## ✅ Quick start (WSL / Ubuntu)

1. Open WSL (Ubuntu) at the repo root.
2. Install packages:

```bash
sudo apt-get update && sudo apt-get install -y figlet toilet
```

3. Run the example:

```bash
bash examples/figlet-toilet.sh
```

4. Run tests:

```bash
bash tests/run-tests.sh
# or
make test
```

## Node / Python fallback (cross-platform)

If you don't want to install system CLIs, the repo includes Node and Python fallbacks that use `figlet`/`pyfiglet` libraries.

Node quick start:

```bash
npm ci
npm run example        # runs Node example
npm run test-node      # runs Node unit check
```

Python quick start:

```bash
python3 -m pip install -r requirements.txt
python3 examples/python-figlet-toilet.py
python3 tests/python-test.py
```

Use a virtual environment (recommended)

POSIX / WSL:

```bash
# create venv and install deps
bash scripts/venv-setup.sh
# activate
source .venv/bin/activate
# run example or tests
python examples/python-figlet-toilet.py
python tests/python-test.py
```

Windows PowerShell:

```powershell
# create venv and install deps
powershell -ExecutionPolicy Bypass -File scripts/venv-setup.ps1
# activate in this shell
.\.venv\Scripts\Activate.ps1
# run example or tests
python .\\examples\\python-figlet-toilet.py
python .\\tests\\python-test.py
```

Fonts demo & auto-fallback

- `examples/figlet-toilet.sh` now auto-detects the system `figlet`/`toilet` binaries and will fall back to the Node (`figlet` npm) or Python (`pyfiglet`) examples when system CLIs are not available.
- Run the dedicated toilet fonts demo:

```bash
bash examples/toilet-fonts.sh
# or
make example-toilet
```

Generated font outputs are created in `examples/out-toilet-*.txt`.

Interactive viewer

- `examples/view-fonts.py` — interactive terminal viewer. Use Up/Down to change fonts and type text to render it live.

```bash
# start viewer (interactive)
python examples/view-fonts.py
# start at a specific font index (1-based)
python examples/view-fonts.py --index 12
# quick demo (non-interactive)
python examples/view-fonts.py --demo
# Makefile shortcut
make view
```

- `examples/view-fonts-gui.py` — **GUI viewer (Tkinter)**
  - Type text in the input box and select fonts from the list. Use Prev/Next buttons or search to find fonts.
  - **Toilet mode:** enable "Use toilet (ANSI colors)" to render using the system `toilet` binary (shows colored/filtered toilet art inside the GUI). The checkbox will show the origin (example: `Use toilet (WSL:Ubuntu)`).
    - New: a **WSL distro** selector appears when multiple WSL distros are installed so you can pick which distro to run `toilet` from.
    - System/Toilet fonts (e.g. `mono12`) are now merged into the font list and visually marked as `(<font> (toilet-only))` when they're not available to `pyfiglet`.
  - Save the current rendering with the **Save rendering** button (output: `examples/view-fonts-output.txt`).
  - **Export PNG:** use the **Export PNG** button to save the current rendering as a PNG (requires `Pillow`; the button is enabled and will prompt to install Pillow if missing).
  - **Font size:** use the `Size` spinbox (next to the input) to change the preview font size — updates live.
  - **Dark mode:** the GUI includes a "Dark mode (green)" toggle (default ON) — this sets a black background with green ASCII text for an authentic terminal look.

```bash
# start GUI viewer
python examples/view-fonts-gui.py
# start GUI with Toilet mode enabled and a filter
python examples/view-fonts-gui.py --toilet --filter metal
# or use Makefile shortcut
make view-gui
```

The viewers use `pyfiglet` so they work cross-platform without system `figlet`/`toilet` binaries. On some Linux distributions you may need the Tk package (`python3-tk`) to run the GUI. If you enable Toilet mode the GUI will attempt to run the system `toilet` binary and render ANSI colors inside the viewer.


---

## 📋 What I added

- `examples/figlet-toilet.sh` — demo using system `figlet` and `toilet`
- `tests/run-tests.sh` — smoke tests (system + fallbacks)
- `Makefile` — convenience targets for system/Node/Python
- `.github/workflows/ci.yml` — CI that installs CLIs and runs Node/Python fallbacks
- `package.json` + `examples/node-figlet-toilet.js` + `tests/node-test.js` — Node.js fallback
- `requirements.txt` + `examples/python-figlet-toilet.py` + `tests/python-test.py` — Python fallback

## 💡 Notes

- You selected *System CLIs (WSL)* — the repo expects `figlet` and `toilet` to be available on the runner.
- If you prefer a cross-platform library fallback (Node/Python), tell me and I can add that instead.

---
