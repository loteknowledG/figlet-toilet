#!/usr/bin/env python3
import re, html, os
from pathlib import Path

IN = Path(__file__).resolve().parents[1] / 'examples' / 'out-toilet-emergency.txt'
OUT = Path(__file__).resolve().parents[1] / 'examples' / 'out-toilet-emergency-view.html'

ANSI_RE = re.compile(r'\x1b\[([0-9;]*)m')

ANSI_FG = {
    30: '#000000',31:'#800000',32:'#008000',33:'#808000',34:'#000080',35:'#800080',36:'#008080',37:'#c0c0c0',
    90:'#808080',91:'#ff0000',92:'#00ff00',93:'#ffff00',94:'#0000ff',95:'#ff00ff',96:'#00ffff',97:'#ffffff'
}
ANSI_BG = {k+10:v for k,v in ANSI_FG.items()}

if not IN.exists():
    print('input file not found:', IN)
    raise SystemExit(1)

raw = IN.read_text(encoding='utf8', errors='replace')
parts = ANSI_RE.split(raw)
# parts: [text, sgr, text, sgr, ...]
html_parts = []
fg = None
bg = None
bold = False
for i,seg in enumerate(parts):
    if i % 2 == 0:
        # plain text
        if seg:
            esc = html.escape(seg)
            # preserve spaces
            esc = esc.replace(' ', '&nbsp;')
            esc = esc.replace('\n', '<br>')
            if fg or bg:
                style = ''
                if fg: style += f'color:{fg};'
                if bg: style += f'background-color:{bg};'
                html_parts.append(f"<span style=\"{style}\">{esc}</span>")
            else:
                html_parts.append(f"<span>{esc}</span>")
    else:
        # SGR codes
        codes = [c for c in seg.split(';') if c!='']
        if not codes:
            # reset
            fg=None; bg=None; bold=False
            continue
        for c in codes:
            try:
                n=int(c)
            except:
                continue
            if n==0:
                fg=None; bg=None; bold=False
            elif n==1:
                bold=True
            elif 30<=n<=37 or 90<=n<=97:
                fg = ANSI_FG.get(n, fg)
            elif 40<=n<=47 or 100<=n<=107:
                bg = ANSI_BG.get(n, bg)
            elif n==39:
                fg=None
            elif n==49:
                bg=None
# wrap and write
body = ''.join(html_parts)
html_doc = f'''<!doctype html>
<html><head><meta charset="utf-8"><title>toilet preview</title>
<style>body{{background:black;color:#0f0;font-family:monospace;white-space:pre;}}</style>
</head><body><pre style="font-family:monospace;">{body}</pre></body></html>'''
OUT.write_text(html_doc, encoding='utf8')
print('Wrote HTML preview to', OUT)
