"use client";
import { useEffect, useState } from "react";
import { CONSENT_KEY, captureUtm, track } from "@/lib/track";

export function ConsentBanner() {
  const [show, setShow] = useState(false);
  useEffect(() => {
    captureUtm();
    const hasChoice = localStorage.getItem(CONSENT_KEY) !== null;
    // Defer state update to avoid synchronous setState inside the effect body.
    const t = setTimeout(() => setShow(!hasChoice), 0);
    return () => clearTimeout(t);
  }, []);
  const decide = (analytics: boolean) => {
    localStorage.setItem(CONSENT_KEY, JSON.stringify({ analytics, ts: new Date().toISOString() }));
    setShow(false);
    track("consent_update", { analytics_storage: analytics ? "granted" : "denied" });
  };
  if (!show) return null;
  return (
    <div role="dialog" aria-modal="false" aria-labelledby="consent-title" className="fixed inset-x-0 bottom-0 z-50 border-t border-sky bg-white p-4 shadow-2xl">
      <div className="mx-auto flex max-w-5xl flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <div className="text-sm">
          <h2 id="consent-title" className="font-semibold text-navy">Ihre Privatsphäre</h2>
          <p className="text-slate">
            Wir möchten anonyme Nutzungsstatistiken erfassen, um die Website zu verbessern. In dieser Demo bleiben alle Daten in Ihrem Browser.
            Sie können Ihre Wahl jederzeit auf der Seite „Tracking-Demo“ ändern.
          </p>
        </div>
        {/* Equal visual weight for both choices — no dark pattern */}
        <div className="flex shrink-0 gap-2">
          <button onClick={() => decide(false)} className="rounded-lg border-2 border-navy px-4 py-2 font-semibold text-navy">Ablehnen</button>
          <button onClick={() => decide(true)} className="rounded-lg border-2 border-navy bg-navy px-4 py-2 font-semibold text-white">Akzeptieren</button>
        </div>
      </div>
    </div>
  );
}
