.PHONY: deps deps-node deps-py venv venv-win example example-node example-py example-toilet test test-node test-py test-py-venv

deps:
	@echo "Install system deps (WSL/Ubuntu): sudo apt-get update && sudo apt-get install -y figlet toilet"

deps-node:
	@echo "Install Node deps: npm ci"
	npm ci

deps-py:
	@echo "Install Python deps: python3 -m pip install -r requirements.txt"
	python3 -m pip install -r requirements.txt

# Create a POSIX venv and install Python deps
venv:
	@echo "Creating .venv (POSIX/WSL) and installing Python deps..."
	bash scripts/venv-setup.sh

# Create a Windows venv using PowerShell
venv-win:
	@echo "Creating .venv (Windows PowerShell) and installing Python deps..."
	powershell -ExecutionPolicy Bypass -File scripts/venv-setup.ps1

example:
	bash examples/figlet-toilet.sh

example-node:
	node examples/node-figlet-toilet.js

example-py:
	python3 examples/python-figlet-toilet.py

example-toilet:
	bash examples/toilet-fonts.sh

view:
	python3 examples/view-fonts.py

view-gui:
	@echo "Start the GUI font viewer (Tkinter)"
	python3 examples/view-fonts-gui.py

view-lotek:
	@echo "Open interactive viewer for examples/all-lotek/ (Up/Down, k/j, q to quit)"
	python examples/view-lotek.py

# Run all tests (system + fallbacks)
test:
	bash tests/run-tests.sh

test-node:
	node tests/node-test.js

test-py:
	python3 tests/python-test.py

# Run python tests using the .venv python
test-py-venv:
	@echo "Running python tests using .venv/.venv\\Scripts or .venv/bin/python"
	@if [ -f .venv/bin/python ]; then \
		.venv/bin/python tests/python-test.py; \
	elif [ -f .venv\\Scripts\\python.exe ]; then \
		.venv\\Scripts\\python.exe tests/python-test.py; \
	else \
		echo ".venv not found — run 'make venv' or 'bash scripts/venv-setup.sh' first"; exit 1; \
	fi
