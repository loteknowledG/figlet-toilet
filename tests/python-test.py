#!/usr/bin/env python3
import sys
from pyfiglet import Figlet

f = Figlet()
out = f.renderText('Test')
if len(out.splitlines()) < 2:
    print("ERROR: pyfiglet output looks wrong (too few lines)")
    sys.exit(1)
print(f"pyfiglet: OK (lines={len(out.splitlines())})")

f2 = Figlet(font='slant')
out2 = f2.renderText('Test')
if len(out2.splitlines()) < 2:
    print("ERROR: pytoilet fallback output looks wrong")
    sys.exit(1)
print(f"pytoilet-fallback: OK (lines={len(out2.splitlines())})")

print("All python tests passed ✅")
