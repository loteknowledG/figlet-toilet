#!/usr/bin/env python3
"""Tkinter GUI for previewing Figlet fonts and live-rendering input text.

Controls:
- Select font from the list (click or use arrow keys)
- Type text in the entry and press Enter (or it updates live)
- Prev / Next buttons to navigate fonts
- Save button saves current rendering to examples/view-fonts-output.txt

No external deps beyond `pyfiglet` and the Python standard library (Tkinter).
On Ubuntu you may need `sudo apt install python3-tk` to enable Tkinter.
"""
import os
import sys
import re
import shutil
import subprocess
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, font as tkfont
from pyfiglet import Figlet, FigletFont

HERE = os.path.dirname(__file__)
OUT_FILE = os.path.join(HERE, 'view-fonts-output.txt')
ALL_DIR = os.path.join(HERE, 'all-lotek')

fonts = FigletFont.getFonts()
fonts.sort()

# record the pyfiglet-provided font set so we can mark 'toilet-only' fonts later
PYFIGLET_FONTS = set(fonts)

# helper: list installed WSL distros (normalized)
def _get_wsl_distros() -> list:
    if not shutil.which('wsl'):
        return []
    try:
        q = subprocess.run(['wsl', '-l', '-q'], capture_output=True, text=True)
        out = q.stdout or ''
        if '\x00' in out:
            out = out.replace('\x00', '')
        return [d.strip() for d in out.splitlines() if d.strip()]
    except Exception:
        return []

# If `toilet` is available (local or in WSL) probe common system font locations
# and merge any additional system fonts so they appear in the GUI list (e.g. mono12).
def _probe_system_figlet_fonts() -> list:
    names = set()
    if not TOILET_CMD:
        return []
    try:
        # WSL-aware probe (handles `wsl`, `wsl -d <distro> --`)
        if TOILET_CMD[0] == 'wsl':
            distro = None
            if '-d' in TOILET_CMD:
                try:
                    distro = TOILET_CMD[TOILET_CMD.index('-d') + 1]
                except Exception:
                    distro = None
            cmd = ['wsl']
            if distro:
                cmd += ['-d', distro, '--', 'bash', '-lc']
            else:
                cmd += ['--', 'bash', '-lc']
            probe_cmd = (
                "for d in /usr/share/figlet /usr/local/share/figlet /usr/share/figlet/fonts /usr/share/toilet; "
                "do [ -d \"$d\" ] && ls \"$d\"/*.flf 2>/dev/null || true; done | "
                "sed -E 's#.*/([^/]+)\\.flf#\\1#' | sort -u"
            )
            cmd.append(probe_cmd)
            p = subprocess.run(cmd, capture_output=True, text=True)
            out = p.stdout or ''
            # normalize possible NUL/UTF-16 artefacts from Windows wsl output
            if '\x00' in out:
                out = out.replace('\x00', '')
            for line in out.splitlines():
                if line.strip():
                    names.add(line.strip())
        else:
            # best-effort local probe (Linux/macOS)
            p = subprocess.run(['bash', '-lc', "for d in /usr/share/figlet /usr/local/share/figlet /usr/share/figlet/fonts /usr/share/toilet; do [ -d \"$d\" ] && ls \"$d\"/*.flf 2>/dev/null || true; done | sed -E 's#.*/([^/]+)\\.flf#\\1#' | sort -u"],
                               capture_output=True, text=True)
            out = p.stdout or ''
            for line in out.splitlines():
                if line.strip():
                    names.add(line.strip())
    except Exception:
        pass
    return sorted(names)

# Merge any system toilet/figlet fonts into the main font list (avoid duplicates)
SYSTEM_FONTS = set()
if TOILET_CMD:
    try:
        _sys_fonts = _probe_system_figlet_fonts()
        for sf in _sys_fonts:
            if sf not in fonts:
                fonts.append(sf)
        fonts.sort()
        SYSTEM_FONTS = set(_sys_fonts)
    except Exception:
        pass

# detect `toilet` binary availability (local or via WSL)
TOILET_BIN = shutil.which('toilet')
TOILET_CMD = None
TOILET_DESC = None
if TOILET_BIN:
    TOILET_CMD = [TOILET_BIN]
    TOILET_DESC = 'local'
else:
    # try WSL (check default distro first, then probe installed distros)
    if shutil.which('wsl'):
        try:
            # check default WSL (works if toilet is installed in the default distro)
            p = subprocess.run(['wsl', 'which', 'toilet'], capture_output=True, text=True)
            if p.returncode == 0 and p.stdout.strip():
                TOILET_CMD = ['wsl', 'toilet']
                TOILET_DESC = 'WSL (default)'
            else:
                # enumerate distros and probe each one (handles non-default distro installs)
                q = subprocess.run(['wsl', '-l', '-q'], capture_output=True, text=True)
                if q.returncode == 0 and q.stdout:
                    out = q.stdout
                    # some Windows `wsl -l -q` output contains NUL bytes (UTF-16-like) — normalize
                    if '\x00' in out:
                        out = out.replace('\x00', '')
                    for distro in [d.strip() for d in out.splitlines() if d.strip()]:
                        r = subprocess.run(['wsl', '-d', distro, '--', 'which', 'toilet'], capture_output=True, text=True)
                        if r.returncode == 0 and r.stdout.strip():
                            TOILET_CMD = ['wsl', '-d', distro, '--', 'toilet']
                            TOILET_DESC = f'WSL:{distro}'
                            break
        except Exception:
            TOILET_CMD = None
            TOILET_DESC = None

TOILET_FILTERS = ['none', 'metal', 'gay', 'mirror', 'border']

# basic ANSI SGR -> Tk color map (foreground)
ANSI_FG = {
    30: '#000000', 31: '#ff0000', 32: '#00ff00', 33: '#ffff00', 34: '#0000ff', 35: '#ff00ff', 36: '#00ffff', 37: '#ffffff',
    90: '#555555', 91: '#ff5555', 92: '#55ff55', 93: '#ffff55', 94: '#5555ff', 95: '#ff55ff', 96: '#55ffff', 97: '#ffffff',
}
ANSI_BG = {k: v for k, v in ANSI_FG.items()}

ANSI_RE = re.compile(r'\x1b\[([0-9;]*)m')


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Figlet Font Viewer (GUI)')
        self.geometry('1000x640')
        self._create_widgets()
        self._bind_events()
        self.current_index = 0
        self.render_text()

    def _create_widgets(self):
        frm = ttk.Frame(self)
        frm.pack(fill='both', expand=True, padx=8, pady=8)

        left = ttk.Frame(frm, width=260)
        left.pack(side='left', fill='y')

        ttk.Label(left, text='Fonts').pack(anchor='w')
        self.search_var = tk.StringVar()
        # use tk.Entry so we can theme background/foreground
        search = tk.Entry(left, textvariable=self.search_var)
        search.pack(fill='x', pady=(0,6))
        search.bind('<KeyRelease>', lambda e: self.filter_fonts())

        # Dark mode toggle (default ON)
        self.dark_var = tk.BooleanVar(value=True)
        dark_cb = ttk.Checkbutton(left, text='Dark mode (green)', variable=self.dark_var, command=lambda: self.apply_theme(self.dark_var.get()))
        dark_cb.pack(fill='x', pady=(0,6))

        self.lst = tk.Listbox(left, height=30, exportselection=False)
        self.lst.pack(fill='y', expand=True)
        # populate listbox with display labels (mark toilet-only fonts)
        self.sys_fonts = SYSTEM_FONTS
        for f in fonts:
            label = f + (' (toilet-only)' if (f in self.sys_fonts and f not in PYFIGLET_FONTS) else '')
            self.lst.insert('end', label)
        scl = ttk.Scrollbar(left, orient='vertical', command=self.lst.yview)
        scl.pack(side='right', fill='y')
        self.lst.config(yscrollcommand=scl.set)

        btn_frame = ttk.Frame(left)
        btn_frame.pack(fill='x', pady=6)
        ttk.Button(btn_frame, text='Prev', command=self.prev_font).pack(side='left', expand=True, fill='x')
        ttk.Button(btn_frame, text='Next', command=self.next_font).pack(side='left', expand=True, fill='x')

        save_btn = ttk.Button(left, text='Save rendering', command=self.save_rendering)
        save_btn.pack(fill='x', pady=(6,0))

        # PNG export (requires Pillow)
        export_btn = ttk.Button(left, text='Export PNG', command=self.export_png)
        export_btn.pack(fill='x', pady=(6,0))

        # Clear button (clears input + output)
        clear_btn = ttk.Button(left, text='Clear output', command=self.clear_output)
        clear_btn.pack(fill='x', pady=(6,0))

        right = ttk.Frame(frm)
        right.pack(side='right', fill='both', expand=True)

        top = ttk.Frame(right)
        top.pack(fill='x')
        ttk.Label(top, text='Text to render:').pack(side='left')
        self.input_var = tk.StringVar(value='lotek')
        # use tk.Entry so we can theme background/foreground reliably
        self.input = tk.Entry(top, textvariable=self.input_var)
        self.input.pack(side='left', fill='x', expand=True, padx=6)
        self.input.bind('<KeyRelease>', lambda e: self.render_text())

        # Font size control (live update)
        self.font_size = tk.IntVar(value=10)
        ttk.Label(top, text='Size:').pack(side='left', padx=(6,0))
        self.size_spin = tk.Spinbox(top, from_=6, to=72, textvariable=self.font_size, width=3, command=lambda: self._on_font_size_change())
        self.size_spin.pack(side='left', padx=(2,6))
        # also update when variable is edited directly
        try:
            self.font_size.trace_add('write', lambda *a: self._on_font_size_change())
        except Exception:
            pass

        # Toilet mode toggle + filter selector
        self.toilet_var = tk.BooleanVar(value=False)
        # show availability / origin (local vs WSL distro) in the checkbox label
        toilet_label = 'Use toilet (ANSI colors)'
        if TOILET_CMD:
            toilet_label = f'Use toilet ({TOILET_DESC})' if TOILET_DESC else 'Use toilet (available)'
        else:
            toilet_label = 'Use toilet (not available)'
        self.toilet_cb = ttk.Checkbutton(top, text=toilet_label, variable=self.toilet_var, command=self.render_text)
        self.toilet_cb.pack(side='left', padx=8)
        self.filter_var = tk.StringVar(value='none')
        self.filter_combo = ttk.Combobox(top, values=TOILET_FILTERS, textvariable=self.filter_var, width=8, state='readonly')
        self.filter_combo.pack(side='left')

        # WSL distro selector (only show when WSL is present)
        self.wsl_combo = None
        if shutil.which('wsl'):
            distros = _get_wsl_distros()
            if distros:
                # select the distro currently used by TOILET_CMD when possible
                default_distro = None
                if TOILET_DESC and TOILET_DESC.startswith('WSL:'):
                    default_distro = TOILET_DESC.split(':', 1)[1]
                elif TOILET_DESC and 'default' in str(TOILET_DESC).lower():
                    default_distro = distros[0]
                self.wsl_var = tk.StringVar(value=default_distro or distros[0])
                ttk.Label(top, text='WSL:').pack(side='left', padx=(6,0))
                self.wsl_combo = ttk.Combobox(top, values=distros, textvariable=self.wsl_var, width=12, state='readonly')
                self.wsl_combo.pack(side='left')
                self.wsl_combo.bind('<<ComboboxSelected>>', lambda e: self._on_wsl_distro_change())

        if not TOILET_CMD:
            self.toilet_cb.state(['disabled'])
            self.filter_combo.state(['disabled'])

        # create a named monospace tkfont so we can change size at runtime
        if 'TkFixedFont' in tkfont.names():
            base_font = tkfont.nametofont('TkFixedFont')
            self.mono_font = tkfont.Font(font=base_font)
        else:
            self.mono_font = tkfont.Font(family='Courier', size=self.font_size.get())
        # ensure initial size is applied
        try:
            self.mono_font.configure(size=self.font_size.get())
        except Exception:
            pass

        self.output = tk.Text(right, wrap='none', font=self.mono_font)
        self.output.pack(fill='both', expand=True)
        self.output.config(state='disabled')

        # horizontal + vertical scrollbars for output
        sbv = ttk.Scrollbar(self.output.master, orient='vertical', command=self.output.yview)
        sbv.pack(side='right', fill='y')
        sbh = ttk.Scrollbar(self.output.master, orient='horizontal', command=self.output.xview)
        sbh.pack(side='bottom', fill='x')
        self.output.config(yscrollcommand=sbv.set, xscrollcommand=sbh.set)

        # apply initial theme
        self.apply_theme(self.dark_var.get())

    def _display_to_font_name(self, label: str) -> str:
        if label.endswith(' (toilet-only)'):
            return label[: -len(' (toilet-only)')]
        return label

    def _repopulate_listbox(self):
        q = self.search_var.get().lower()
        self.lst.delete(0, 'end')
        for f in fonts:
            if q in f.lower():
                label = f + (' (toilet-only)' if (f in getattr(self, 'sys_fonts', set()) and f not in PYFIGLET_FONTS) else '')
                self.lst.insert('end', label)
        # reset selection
        if self.lst.size() > 0:
            self.lst.selection_set(0)
            first_font = self._display_to_font_name(self.lst.get(0))
            try:
                self.current_index = fonts.index(first_font)
            except ValueError:
                self.current_index = 0
            self.render_text()

    def filter_fonts(self):
        self._repopulate_listbox()

    def prev_font(self):
        self.current_index = (self.current_index - 1) % len(fonts)
        self.select_index()
        self.render_text()

    def next_font(self):
        self.current_index = (self.current_index + 1) % len(fonts)
        self.select_index()
        self.render_text()

    def select_index(self):
        # try to find the font in the filtered listbox and select it
        f = fonts[self.current_index]
        for i in range(self.lst.size()):
            if self._display_to_font_name(self.lst.get(i)) == f:
                self.lst.selection_clear(0, 'end')
                self.lst.selection_set(i)
                self.lst.see(i)
                break

    def _bind_events(self):
        # Listbox selection -> render
        self.lst.bind('<<ListboxSelect>>', lambda e: self.render_text())
        # Keyboard navigation
        self.bind('<Up>', lambda e: (self.prev_font(), 'break'))
        self.bind('<Down>', lambda e: (self.next_font(), 'break'))
        # Enter in input -> render
        self.input.bind('<Return>', lambda e: self.render_text())
        # Double-click font -> render
        self.lst.bind('<Double-Button-1>', lambda e: self.render_text())
        # Clear (input + output)
        self.bind('<Control-l>', lambda e: (self.clear_output(), 'break'))
        # Allow focusing input with Ctrl+F
        self.bind('<Control-f>', lambda e: (self.input.focus_set(), 'break'))

    def save_rendering(self):
        txt = self._rendered
        with open(OUT_FILE, 'w', encoding='utf8') as fh:
            fh.write(txt)
        messagebox.showinfo('Saved', f'Saved current rendering to:\n{OUT_FILE}')

    def clear_output(self):
        """Clear the input field and the output area."""
        try:
            self.input_var.set('')
            self._rendered = ''
            self.output.config(state='normal')
            self.output.delete('1.0', 'end')
            self.output.config(state='disabled')
        except Exception as e:
            messagebox.showerror('Error', f'Could not clear output: {e}')

    def render_text(self):
        text = self.input_var.get() or ' '
        # determine selected font from listbox if possible
        sel = None
        if self.lst.curselection():
            sel_display = self.lst.get(self.lst.curselection()[0])
            sel = self._display_to_font_name(sel_display)
            try:
                idx = fonts.index(sel)
                self.current_index = idx
            except ValueError:
                pass
        font_name = fonts[self.current_index]
        # If toilet mode is enabled and available, invoke toilet and render ANSI colors inside Text
        if getattr(self, 'toilet_var', tk.BooleanVar(value=False)).get() and TOILET_CMD:
            filt = (self.filter_var.get() or 'none').strip()
            # build command using TOILET_CMD (may be ['toilet'] or ['wsl','toilet'])
            cmd = list(TOILET_CMD)
            # attempt to pass font name directly; toilet will ignore if not available
            if font_name:
                cmd += ['-f', font_name]
            if filt and filt != 'none':
                cmd += ['-F', filt]
            cmd += [text]
            try:
                proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
                out = proc.stdout if proc.returncode == 0 else proc.stdout + '\n' + proc.stderr
            except Exception as e:
                out = f'[error running toilet: {e}]\n'
            self._rendered = out
            # display ANSI-coded output inside the Text widget
            self.output.config(state='normal')
            self.output.delete('1.0', 'end')
            self._insert_ansi_to_text(out)
            self.output.config(state='disabled')
            return
        # default: pyfiglet rendering
        try:
            f = Figlet(font=font_name)
            out = f.renderText(text)
        except Exception as e:
            out = f'[error rendering font {font_name}: {e}]\n'
        self._rendered = out
        self.output.config(state='normal')
        self.output.delete('1.0', 'end')
        self.output.insert('1.0', out)
        self.output.config(state='disabled')

    def apply_theme(self, dark: bool | None = None):
        """Apply dark/light theme. When dark=True use black background + green text."""
        if dark is None:
            dark = getattr(self, 'dark_var', tk.BooleanVar(value=False)).get()
        if dark:
            bg = '#000000'
            fg = '#00ff00'
            list_bg = '#0b0b0b'
            sel_bg = '#003300'
        else:
            bg = '#ffffff'
            fg = '#000000'
            list_bg = '#ffffff'
            sel_bg = '#cce6ff'
        try:
            self.configure(bg=bg)
        except Exception:
            pass
        # Listbox
        try:
            self.lst.configure(bg=list_bg, fg=fg, selectbackground=sel_bg, selectforeground=fg)
        except Exception:
            pass
        # Text output
        try:
            self.output.configure(background=bg, foreground=fg, insertbackground=fg)
        except Exception:
            pass
        # Entries (tk.Entry)
        try:
            self.input.configure(background=list_bg, fg=fg, insertbackground=fg)
            # search is a local var in _create_widgets, attempt to find and set if present
            # (best-effort; if not found, ignore)
            if hasattr(self, 'search_var'):
                for child in self.winfo_children():
                    pass
        except Exception:
            pass

    def _on_font_size_change(self, *args):
        """Update monospace font size used by output (and listbox)."""
        try:
            size = int(self.font_size.get())
        except Exception:
            return
        try:
            self.mono_font.configure(size=size)
        except Exception:
            pass
        try:
            # also increase/decrease listbox font so items remain readable
            self.lst.configure(font=self.mono_font)
        except Exception:
            pass

    def _on_wsl_distro_change(self):
        """User changed the WSL distro combobox — update TOILET_CMD and refresh fonts."""
        sel = getattr(self, 'wsl_var', tk.StringVar()).get()
        global TOILET_CMD, TOILET_DESC, SYSTEM_FONTS
        if not sel:
            TOILET_CMD = ['wsl', 'toilet']
            TOILET_DESC = 'WSL (default)'
        else:
            TOILET_CMD = ['wsl', '-d', sel, '--', 'toilet']
            TOILET_DESC = f'WSL:{sel}'
        # update UI label and enable controls
        try:
            self.toilet_cb.config(text=f'Use toilet ({TOILET_DESC})')
            self.toilet_cb.state(['!disabled'])
            self.filter_combo.state(['!disabled'])
        except Exception:
            pass
        # re-probe system fonts for the selected distro and update list
        try:
            new_sys = set(_probe_system_figlet_fonts())
            SYSTEM_FONTS = new_sys
            self.sys_fonts = new_sys
            for sf in sorted(new_sys):
                if sf not in fonts:
                    fonts.append(sf)
            fonts.sort()
            self._repopulate_listbox()
        except Exception:
            pass

    def _render_text_into_image(self, text: str, size: int, dark: bool = True):
        """Render the ASCII output (supports basic ANSI SGR foreground colors) into a PIL image and return it.
        Falls back to a default font if monospace TTF is not available.
        """
        try:
            from PIL import Image, ImageDraw, ImageFont
        except Exception:
            raise
        # colors
        bg = '#000000' if dark else '#ffffff'
        default_fg = '#00ff00' if dark else '#000000'
        # choose a monospace TTF where possible
        pil_font = None
        for candidate in ('DejaVuSansMono.ttf', 'Courier_New.ttf', 'Consolas.ttf'):
            try:
                pil_font = ImageFont.truetype(candidate, size=size)
                break
            except Exception:
                pil_font = None
        if pil_font is None:
            pil_font = ImageFont.load_default()
        # prepare drawing to measure size
        lines = text.splitlines() or ['']
        # measure
        dummy = Image.new('RGB', (1, 1), color=bg)
        draw = ImageDraw.Draw(dummy)
        max_w = 0
        line_heights = []
        for ln in lines:
            bbox = draw.multiline_textbbox((0, 0), ln or ' ', font=pil_font)
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
            max_w = max(max_w, w)
            line_heights.append(h)
        pad = 8
        img_h = sum(line_heights) + pad * 2 + (len(lines) - 1) * 0
        img_w = max_w + pad * 2
        img = Image.new('RGB', (max(1, img_w), max(1, img_h)), color=bg)
        draw = ImageDraw.Draw(img)
        y = pad
        # draw each line, honoring simple ANSI SGR FG colors
        for idx, ln in enumerate(lines):
            x = pad
            parts = ANSI_RE.split(ln)
            it = iter(parts)
            cur_fg = default_fg
            for segment in it:
                if segment:
                    if segment.strip():
                        draw.text((x, y), segment, fill=cur_fg, font=pil_font)
                    w = draw.textbbox((0, 0), segment or ' ', font=pil_font)[2]
                    x += w
                try:
                    codes = next(it)
                except StopIteration:
                    break
                if not codes:
                    continue
                for code_str in codes.split(';'):
                    if not code_str:
                        continue
                    try:
                        c = int(code_str)
                    except Exception:
                        continue
                    if c == 0:
                        cur_fg = default_fg
                    elif 30 <= c <= 37:
                        cur_fg = ANSI_FG.get(c, cur_fg)
                    elif 90 <= c <= 97:
                        cur_fg = ANSI_FG.get(c, cur_fg)
                    # ignore background codes for now
            y += line_heights[idx]
        return img

    def export_png(self):
        """Export the current rendering to a PNG (uses Pillow)."""
        if not getattr(self, '_rendered', None):
            messagebox.showwarning('Nothing to save', 'No rendering available to export.')
            return
        try:
            from PIL import Image
        except Exception:
            messagebox.showerror('Pillow required', 'Install Pillow to enable PNG export:\npython -m pip install pillow')
            return
        size = max(6, int(self.font_size.get() or 10))
        dark = bool(self.dark_var.get())
        try:
            img = self._render_text_into_image(self._rendered, size=size, dark=dark)
        except Exception as e:
            messagebox.showerror('Export failed', f'Could not render PNG: {e}')
            return
        fn = filedialog.asksaveasfilename(defaultextension='.png', filetypes=[('PNG image', '*.png')], initialfile='figlet-render.png')
        if not fn:
            return
        try:
            img.save(fn)
            messagebox.showinfo('Saved', f'Exported PNG to:\n{fn}')
        except Exception as e:
            messagebox.showerror('Save failed', f'Could not save PNG: {e}')

        parts = ANSI_RE.split(text)
        # ANSI_RE splits into [text, sgr_codes, text, sgr_codes, ...]
        it = iter(parts)
        for segment in it:
            # segment is plain text
            if segment:
                tag_name = None
                if fg or bg:
                    fname = fg.lstrip('#') if fg else 'None'
                    bname = bg.lstrip('#') if bg else 'None'
                    tag_name = f'fg_{fname}_bg_{bname}'
                    if tag_name not in self.output.tag_names():
                        cfg = {}
                        if fg:
                            cfg['foreground'] = fg
                        if bg:
                            cfg['background'] = bg
                        self.output.tag_configure(tag_name, **cfg)
                # insert plain text with tag if any
                self.output.insert('end', segment, (tag_name,) if tag_name else ())
            try:
                codes = next(it)
            except StopIteration:
                break
            if not codes:
                continue
            # parse codes string like '0;31'
            for code_str in codes.split(';'):
                if not code_str:
                    continue
                try:
                    c = int(code_str)
                except ValueError:
                    continue
                if c == 0:
                    fg = None; bg = None; bold = False
                elif c == 1:
                    bold = True
                elif c == 39:
                    fg = None
                elif c == 49:
                    bg = None
                elif 30 <= c <= 37:
                    fg = ANSI_FG.get(c, fg)
                elif 90 <= c <= 97:
                    fg = ANSI_FG.get(c, fg)
                elif 40 <= c <= 47:
                    bg = ANSI_BG.get(c-10, bg)
                elif 100 <= c <= 107:
                    bg = ANSI_BG.get(c-10, bg)
                # ignore other codes


def main():
    import argparse
    ap = argparse.ArgumentParser(description='Figlet GUI viewer')
    ap.add_argument('--toilet', action='store_true', help='Start with Toilet mode enabled')
    ap.add_argument('--filter', '-f', default=None, help='Toilet filter to select (metal, gay, mirror, border)')
    ap.add_argument('--text', '-t', default=None, help='Initial text to render')
    args = ap.parse_args()

    app = App()
    # apply CLI options if provided
    if args.text:
        app.input_var.set(args.text)
    if args.toilet and getattr(app, 'toilet_var', None) is not None:
        app.toilet_var.set(True)
        if args.filter:
            app.filter_var.set(args.filter)
    app.render_text()
    app.mainloop()

if __name__ == '__main__':
    main()
