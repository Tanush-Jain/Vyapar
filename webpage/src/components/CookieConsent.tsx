"use client"
import { useState, useEffect } from 'react';

export function CookieConsent() {
  const [show, setShow] = useState(false);
  const [accepted, setAccepted] = useState(false);

  useEffect(() => {
    if (!localStorage.getItem('vyapar_cookie_consent')) setShow(true);
  }, []);

  if (!show) return null;

  const handleAccept = () => {
    setAccepted(true);
    localStorage.setItem('vyapar_cookie_consent', 'accepted');
    setTimeout(() => setShow(false), 500);
  };
  const handleReject = () => {
    localStorage.setItem('vyapar_cookie_consent', 'rejected');
    setShow(false);
  };

  return (
    <div className="fixed bottom-4 inset-x-4 sm:inset-x-auto sm:left-1/2 sm:-translate-x-1/2 z-50 w-auto max-w-xl animate-float-in">
      <div className="glass-nav rounded-2xl px-6 py-4 flex flex-col sm:flex-row items-center gap-4 shadow-high">
        <p className="text-sm text-text-muted flex-1 text-center sm:text-left">
          We use cookies. View our <a href="/privacy" className="text-primary hover:underline">Privacy Policy</a>.
        </p>
        <div className="flex gap-2 shrink-0">
          <button onClick={handleReject} className="px-4 py-2 border border-border rounded-full text-sm text-text-muted hover:bg-bg transition-colors">Reject</button>
          <button onClick={handleAccept} className="px-4 py-2 bg-primary hover:bg-primary-hover text-white rounded-full text-sm font-semibold transition-colors shadow-medium">
            {accepted ? "✓ Accepted" : "Accept"}
          </button>
        </div>
      </div>
    </div>
  );
}
