#!/usr/bin/env python3
from pyfiglet import Figlet

print("=== pyfiglet (Hello) ===")
f = Figlet()
out = f.renderText('Hello')
print(out)
with open('examples/out-pyfiglet.txt', 'w', encoding='utf-8') as fh:
    fh.write(out)

print("\n=== python toilet (fallback using pyfiglet) ===")
f2 = Figlet(font='slant')
out2 = f2.renderText('Hello')
print(out2)
with open('examples/out-pytoilet.txt', 'w', encoding='utf-8') as fh:
    fh.write(out2)
