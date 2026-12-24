import React, { useState, useEffect } from 'react';
import { Download, X, Share2, Sparkles } from 'lucide-react';

export default function PWAInstallBanner() {
  const [deferredPrompt, setDeferredPrompt] = useState(null);
  const [showIOSPrompt, setShowIOSPrompt] = useState(false);
  const [isDismissed, setIsDismissed] = useState(false);

  useEffect(() => {
    // Check if already running in standalone mode
    const isStandalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone;
    if (isStandalone) return;

    // Check if user dismissed recently
    const dismissedAt = localStorage.getItem('90days_pwa_dismissed');
    if (dismissedAt && Date.now() - Number(dismissedAt) < 86400000 * 3) {
      setIsDismissed(true);
      return;
    }

    // Android/Chrome beforeinstallprompt listener
    const handleBeforeInstall = (e) => {
      e.preventDefault();
      setDeferredPrompt(e);
    };

    window.addEventListener('beforeinstallprompt', handleBeforeInstall);

    // iOS Safari detection
    const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent) && !window.MSStream;
    if (isIOS && !isStandalone) {
      setShowIOSPrompt(true);
    }

    return () => {
      window.removeEventListener('beforeinstallprompt', handleBeforeInstall);
    };
  }, []);

  const handleInstallClick = async () => {
    if (!deferredPrompt) return;
    deferredPrompt.prompt();
    const { outcome } = await deferredPrompt.userChoice;
    if (outcome === 'accepted') {
      setDeferredPrompt(null);
    }
  };

  const handleDismiss = () => {
    setIsDismissed(true);
    localStorage.setItem('90days_pwa_dismissed', String(Date.now()));
  };

  if (isDismissed) return null;
  if (!deferredPrompt && !showIOSPrompt) return null;

  return (
    <div className="fixed bottom-16 sm:bottom-6 left-3 right-3 sm:left-auto sm:right-6 sm:max-w-sm z-50 animate-in fade-in slide-in-from-bottom-3 duration-300">
      <div className="p-3 sm:p-4 rounded-2xl bg-dark-850/95 border border-volt/30 shadow-2xl backdrop-blur-md flex items-center justify-between gap-3">
        <div className="flex items-center space-x-2.5 min-w-0">
          <div className="w-9 h-9 rounded-xl bg-volt/20 text-volt border border-volt/30 flex items-center justify-center shrink-0 text-base">
            📱
          </div>
          <div className="min-w-0">
            <h4 className="text-xs font-bold text-white font-heading truncate">Install 90Days App</h4>
            <p className="text-[10px] text-zinc-400 truncate">
              {showIOSPrompt ? 'Tap Share ➔ "Add to Home Screen"' : 'Fast, full-screen offline access'}
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-1.5 shrink-0">
          {deferredPrompt && (
            <button
              onClick={handleInstallClick}
              className="px-3 py-1.5 rounded-xl bg-volt text-dark-950 font-black text-xs hover:bg-[#b8e600] active:scale-95 transition flex items-center space-x-1 shadow-md shadow-volt/20"
            >
              <Download className="w-3.5 h-3.5 stroke-[3]" />
              <span>Install</span>
            </button>
          )}
          {showIOSPrompt && (
            <span className="px-2 py-1 rounded-lg bg-white/10 text-volt text-[10px] font-mono font-bold flex items-center space-x-1">
              <Share2 className="w-3 h-3" />
              <span>Share ➔ Add</span>
            </span>
          )}
          <button
            onClick={handleDismiss}
            className="p-1 rounded-lg text-zinc-400 hover:text-white transition"
            title="Dismiss"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
}

