// Version history, opened from the version badge in the header.
// changelog.md is a copy of CHANGELOG.md written by scripts/bump_version.py.
(() => {
  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  };

  const parse = (markdown) => markdown.split(/^## /m).slice(1).map((block) => {
    const [heading, ...lines] = block.trim().split('\n');
    const [version, date] = heading.split(' - ');
    return {
      version: version.trim(),
      date: (date || '').trim(),
      notes: lines.filter((l) => l.startsWith('- ')).map((l) => l.slice(2).trim()),
    };
  });

  const style = el('style', '', `
    #versions { width: min(440px, calc(100vw - 32px)); max-height: 80vh; margin: auto; padding: 0; border: 1px solid rgba(255,255,255,.12); border-radius: 20px; background: #15151c; color: #fff; overflow: auto; }
    #versions::backdrop { background: rgba(0,0,0,.7); }
    #versions .v-head { position: sticky; top: 0; display: flex; align-items: center; justify-content: space-between; padding: 12px 12px 12px 20px; background: #15151c; border-bottom: 1px solid rgba(255,255,255,.08); }
    #versions h2 { margin: 0; font-size: 16px; font-weight: 800; }
    #versions button { min-height: 44px; padding: 0 16px; border: 0; border-radius: 12px; background: rgba(255,255,255,.1); color: #fff; font: inherit; font-size: 13px; font-weight: 700; cursor: pointer; }
    #versions section { padding: 16px 20px; border-bottom: 1px solid rgba(255,255,255,.08); }
    #versions section:last-child { border: 0; }
    #versions h3 { margin: 0; font-size: 15px; font-weight: 800; color: #ccff00; }
    #versions .v-date { margin: 2px 0 8px; font-size: 12px; color: #a1a1aa; }
    #versions ul { margin: 0; padding-left: 18px; list-style: disc; font-size: 13px; line-height: 1.6; color: #e4e4e7; }
    #versions .v-msg { padding: 20px; margin: 0; font-size: 13px; color: #d4d4d8; }`);

  window.showVersions = async () => {
    if (document.getElementById('versions')) return;
    const dialog = el('dialog');
    dialog.id = 'versions';
    dialog.setAttribute('aria-labelledby', 'versions-title');
    const head = el('div', 'v-head');
    const title = el('h2', '', 'Version history');
    title.id = 'versions-title';
    const close = el('button', '', 'Close');
    close.type = 'button';
    close.addEventListener('click', () => dialog.close());
    head.append(title, close);
    const body = el('div');
    body.append(el('p', 'v-msg', 'Loading versions…'));
    dialog.append(style, head, body);
    dialog.addEventListener('click', (e) => { if (e.target === dialog) dialog.close(); });
    dialog.addEventListener('close', () => dialog.remove());
    document.body.append(dialog);
    dialog.showModal();

    try {
      const res = await fetch('/changelog.md');
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const versions = parse(await res.text());
      if (!versions.length) throw new Error('No versions found');
      const current = document.querySelector('meta[name="app-version"]')?.content;
      body.replaceChildren(...versions.map((v) => {
        const section = el('section');
        const list = el('ul');
        list.append(...v.notes.map((n) => el('li', '', n)));
        section.append(el('h3', '', v.version + (v.version === current ? ' (current)' : '')), el('p', 'v-date', v.date), list);
        return section;
      }));
    } catch (err) {
      console.warn('Version history failed to load:', err);
      body.replaceChildren(el('p', 'v-msg', 'Could not load the version history. Check your connection and try again.'));
    }
  };
})();
