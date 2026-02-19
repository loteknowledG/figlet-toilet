document.addEventListener('DOMContentLoaded', () => {
  const textEl = document.getElementById('text');
  const fontEl = document.getElementById('font');
  const programEl = document.getElementById('program');
  const renderBtn = document.getElementById('render');
  const outputEl = document.getElementById('output');
  const downloadBtn = document.getElementById('download');
  const fontHint = document.getElementById('font-hint');

  // allow figlet.js to lazy-load fonts from CDN when a font is missing in the bundle
  figlet.defaults({
    fontPath: 'https://cdn.jsdelivr.net/npm/figlet@1.10.0/fonts',
    fetchFontIfMissing: true,
  });

  const clientFonts = ['Standard','Slant','Big','Block','Bubble','Doh','Isometric1','3x5'];
  let lastResponse = null; 

  async function populateFonts(list) {
    fontEl.innerHTML = '';
    list.forEach(f => {
      const opt = document.createElement('option');
      opt.value = f;
      opt.textContent = f;
      fontEl.appendChild(opt);
    });
    fontEl.value = list.includes('Standard') ? 'Standard' : list[0];
  }

  async function detectServer() {
    try {
      const res = await fetch('/api/fonts', { cache: 'no-store' });
      if (!res.ok) throw new Error('no server');
      const json = await res.json();
      // server available -> enable server option and use server fonts
      const serverOpt = document.querySelector('option[value="figlet-server"]');
      if (serverOpt) { serverOpt.disabled = false; serverOpt.textContent = 'figlet (server)'; }
      populateFonts(json.fonts);
      fontHint.textContent = 'Server-side fonts available';
      return true;
    } catch (err) {
      // no server — try to use the fonts bundled with figlet.js in the browser
      const serverOpt = document.querySelector('option[value="figlet-server"]');
      if (serverOpt) { serverOpt.disabled = true; serverOpt.textContent = 'figlet (server — not available)'; }

      try {
        const fonts = await new Promise((resolve, reject) => figlet.fonts((e, f) => (e ? reject(e) : resolve(f))));
        populateFonts(fonts);
        fontHint.textContent = 'Client-side fonts (from figlet.js; missing fonts will be fetched from CDN)';
      } catch (e) {
        // fallback to a small set if bundled-font listing fails
        populateFonts(clientFonts);
        fontHint.textContent = 'Client-side fonts (limited)';
      }

      return false;
    }
  }

  async function render() {
    const program = programEl.value;
    const text = textEl.value || '';
    const font = fontEl.value || 'Standard';
    if (!text) { outputEl.textContent = ''; lastResponse = null; return; }

    outputEl.textContent = 'Rendering…';

    if (program === 'figlet-server') {
      try {
        const res = await fetch('/api/render', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ text, font, program: 'figlet' }),
        });
        const json = await res.json();
        if (json.error) { outputEl.textContent = 'Error: ' + (json.error || 'unknown'); lastResponse = null; return; }
        lastResponse = json;
        if (json.type === 'ansi') {
          const ansi_up = new AnsiUp();
          outputEl.innerHTML = ansi_up.ansi_to_html(json.content);
          outputEl.classList.add('ansi');
        } else {
          outputEl.textContent = json.content;
          outputEl.classList.remove('ansi');
        }
        return;
      } catch (err) {
        outputEl.textContent = 'Request failed: ' + err.message; lastResponse = null; return;
      }
    }

    // client-side figlet rendering (works offline / in Electron)
    try {
      await new Promise((resolve, reject) => {
        // figlet.text may throw if font isn't available in the browser build — fallback handled below
        figlet.text(text, { font }, (err, data) => {
          if (err) return reject(err);
          lastResponse = { type: 'text', content: data };
          outputEl.textContent = data;
          outputEl.classList.remove('ansi');
          resolve();
        });
      });
    } catch (err) {
      // fallback to Standard if chosen font isn't present in browser bundle
      try {
        const fallback = await new Promise((resolve, reject) => {
          figlet.text(text, { font: 'Standard' }, (e, d) => (e ? reject(e) : resolve(d)));
        });
        lastResponse = { type: 'text', content: fallback };
        outputEl.textContent = fallback;
        outputEl.classList.remove('ansi');
      } catch (e) {
        outputEl.textContent = 'Render failed: ' + (e && e.message ? e.message : String(e));
        lastResponse = null;
      }
    }
  }

  function download() {
    if (!lastResponse) { alert('Render something first'); return; }
    const blob = new Blob([lastResponse.content], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'figlet-toilet.txt';
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  renderBtn.addEventListener('click', render);
  downloadBtn.addEventListener('click', download);
  programEl.addEventListener('change', () => { render(); });
  textEl.addEventListener('input', debounce(render, 300));
  fontEl.addEventListener('change', debounce(render, 200));

  detectServer().then(render);

  function debounce(fn, wait) { let t = null; return function(...args) { clearTimeout(t); t = setTimeout(() => fn.apply(this, args), wait); }; }
});