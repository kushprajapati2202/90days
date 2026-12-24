// "Install app" bar shown at the top of the page on phones until the app is installed.
(() => {
  const ua = navigator.userAgent;
  const isIOS = /iPad|iPhone|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const isMobile = isIOS || /Android/i.test(ua);
  const isInstalledApp = window.matchMedia('(display-mode: standalone)').matches || navigator.standalone;
  if (!isMobile || isInstalledApp) return;

  const KEY = '90days_app_installed';
  const store = {
    get: () => { try { return localStorage.getItem(KEY); } catch { return null; } },
    set: () => { try { localStorage.setItem(KEY, '1'); } catch { /* storage blocked */ } },
    clear: () => { try { localStorage.removeItem(KEY); } catch { /* storage blocked */ } },
  };

  const steps = isIOS
    ? ['Open this page in Safari', 'Tap the Share button', 'Tap "Add to Home Screen", then "Add"']
    : ['Open this page in Chrome', 'Tap the ⋮ menu at the top right', 'Tap "Install app" or "Add to Home screen"'];

  const bar = document.createElement('div');
  bar.id = 'install-bar';
  bar.innerHTML = `
    <style>
      #install-bar { background: #15151c; border-bottom: 1px solid rgba(204,255,0,.3); padding: 10px 12px; padding-top: max(10px, env(safe-area-inset-top)); color: #fff; font-size: 13px; }
      #install-bar[hidden], #install-steps[hidden] { display: none; }
      #install-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; font-weight: 700; }
      #install-btn { min-height: 44px; padding: 0 18px; border: 0; border-radius: 12px; background: #ccff00; color: #09090d; font: inherit; font-weight: 800; white-space: nowrap; cursor: pointer; }
      #install-btn:focus-visible { outline: 2px solid #fff; outline-offset: 2px; }
      #install-steps { margin: 10px 0 2px; padding-left: 20px; list-style: decimal; line-height: 1.8; color: #d4d4d8; }
    </style>
    <div id="install-row">
      <span>Add 90Days to your phone</span>
      <button id="install-btn" type="button" aria-controls="install-steps">Install app</button>
    </div>
    <ol id="install-steps" hidden>${steps.map((s) => `<li>${s}</li>`).join('')}</ol>`;
  bar.hidden = Boolean(store.get());

  const button = bar.querySelector('#install-btn');
  const help = bar.querySelector('#install-steps');
  let installPrompt = null;

  // The browser only fires this when the app is not installed.
  window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    installPrompt = e;
    store.clear();
    help.hidden = true;
    bar.hidden = false;
  });

  window.addEventListener('appinstalled', () => {
    store.set();
    bar.hidden = true;
  });

  button.addEventListener('click', () => {
    if (installPrompt) {
      // A prompt can be used once; the browser sends a new one if it is declined.
      installPrompt.prompt();
      installPrompt = null;
      return;
    }
    help.hidden = !help.hidden;
    button.setAttribute('aria-expanded', String(!help.hidden));
  });

  document.body.prepend(bar);
})();
