#!/usr/bin/env python3
"""Interactive Figlet font viewer

- Up / Down arrows: move through available fonts
- Type text: updates the rendered text live
- Backspace: remove character
- s: save current rendering to examples/view-fonts-output.txt
- q or Ctrl-C: quit

Works cross-platform (uses msvcrt on Windows and termios+tty on POSIX).
Requires `pyfiglet` (already in this repo's requirements).
"""
from __future__ import annotations
import sys
import os
import argparse
from pyfiglet import Figlet, FigletFont

OUT_FILE = os.path.join(os.path.dirname(__file__), 'view-fonts-output.txt')

# --- cross-platform single-key reader -------------------------------------------------
if os.name == 'nt':
    import msvcrt

    def getkey() -> str:
        ch = msvcrt.getwch()
        if ch in ('\x00', '\xe0'):
            ch2 = msvcrt.getwch()
            codes = {'H': 'UP', 'P': 'DOWN', 'K': 'LEFT', 'M': 'RIGHT', 'S': 'DELETE'}
            return codes.get(ch2, '')
        return ch

else:
    import tty
    import termios

    def getkey() -> str:
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
            if ch == '\x1b':
                # possible escape sequence
                nxt = sys.stdin.read(1)
                if nxt == '[':
                    code = sys.stdin.read(1)
                    codes = {'A': 'UP', 'B': 'DOWN', 'C': 'RIGHT', 'D': 'LEFT'}
                    return codes.get(code, '')
                return ch
            return ch
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)

# --- helpers ---------------------------------------------------------------------------
CLEAR = '\x1b[2J\x1b[H'


def clear_screen() -> None:
    sys.stdout.write(CLEAR)
    sys.stdout.flush()


def render_text(font_name: str, text: str) -> str:
    try:
        f = Figlet(font=font_name)
        return f.renderText(text)
    except Exception as e:
        return f"[error rendering font {font_name}: {e}]\n"


def save_output(text: str) -> None:
    with open(OUT_FILE, 'w', encoding='utf8') as fh:
        fh.write(text)


# --- main UI loop ---------------------------------------------------------------------

def run_interactive(start_text: str = 'lotek', start_index: int | None = None) -> None:
    fonts = FigletFont.getFonts()
    fonts.sort()
    idx = 0 if start_index is None else max(0, min(start_index, len(fonts) - 1))
    text = start_text

    try:
        while True:
            font_name = fonts[idx]
            output = render_text(font_name, text if text else ' ')
            clear_screen()
            # header
            print(f"Font {idx+1}/{len(fonts)}: {font_name}    (type to change text, Backspace to delete)")
            print('-' * 80)
            print(output)
            print('-' * 80)
            print("Controls: Up/Down=next/prev font | s=save | q=quit")
            # read key
            key = getkey()
            if not key:
                continue
            # printable
            if key in ('\r', '\n'):
                # ignore enter
                continue
            if key == '\x03':  # Ctrl-C
                raise KeyboardInterrupt
            if key in ('q', 'Q'):
                break
            if key in ('s', 'S'):
                save_output(output)
                print(f"Saved current rendering to: {OUT_FILE}")
                continue
            if key in ('\x7f', '\x08'):
                # backspace (unix \x7f, windows \x08)
                text = text[:-1]
                continue
            if key == 'UP':
                idx = (idx - 1) % len(fonts)
                continue
            if key == 'DOWN':
                idx = (idx + 1) % len(fonts)
                continue
            # other control sequences ignored
            if len(key) == 1 and key.isprintable():
                text += key
                continue
            # ignore unknown
    except KeyboardInterrupt:
        print('\nExiting viewer')


def run_demo(sample_fonts: int = 5) -> None:
    fonts = FigletFont.getFonts()
    fonts.sort()
    text = 'lotek'
    for i, font in enumerate(fonts[:sample_fonts]):
        print(f"=== {i+1}. {font} ===")
        print(render_text(font, text))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--demo', action='store_true', help='Print a short demo and exit')
    ap.add_argument('--text', '-t', default='lotek', help='Initial text to render')
    ap.add_argument('--index', '-i', type=int, help='Start at font index (1-based)')
    args = ap.parse_args()
    if args.demo:
        run_demo()
        sys.exit(0)
    run_interactive(start_text=args.text, start_index=(args.index - 1) if args.index else None)
