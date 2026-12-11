/**
 * Local GA4-style event tracking demo.
 * - Pushes events to window.dataLayer (GTM-compatible shape) ONLY after analytics consent.
 * - Mirrors every event to localStorage so /tracking-demo can display them.
 * - No data leaves the browser: no GA4/GTM container is loaded in this demo.
 */
export type TrackParams = Record<string, string | number | boolean | undefined>;

declare global {
  interface Window {
    dataLayer?: Record<string, unknown>[];
  }
}

const LOG_KEY = "ew_event_log";
export const CONSENT_KEY = "ew_consent";

export function hasAnalyticsConsent(): boolean {
  if (typeof window === "undefined") return false;
  try {
    return JSON.parse(localStorage.getItem(CONSENT_KEY) ?? "{}").analytics === true;
  } catch {
    return false;
  }
}

function utmParams(): TrackParams {
  if (typeof window === "undefined") return {};
  const stored = sessionStorage.getItem("ew_utm");
  return stored ? JSON.parse(stored) : {};
}

export function captureUtm() {
  if (typeof window === "undefined") return;
  const p = new URLSearchParams(window.location.search);
  const utm: TrackParams = {};
  ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"].forEach((k) => {
    const v = p.get(k);
    if (v) utm[k] = v;
  });
  if (Object.keys(utm).length) sessionStorage.setItem("ew_utm", JSON.stringify(utm));
}

export function track(event: string, params: TrackParams = {}) {
  if (typeof window === "undefined") return;
  const consented = hasAnalyticsConsent();
  const payload = { event, ...utmParams(), ...params, page_path: window.location.pathname };
  if (consented) {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(payload);
  }
  try {
    const log = JSON.parse(localStorage.getItem(LOG_KEY) ?? "[]");
    log.unshift({ ts: new Date().toISOString(), consented, ...payload });
    localStorage.setItem(LOG_KEY, JSON.stringify(log.slice(0, 100)));
    window.dispatchEvent(new Event("ew-track"));
  } catch {
    /* storage unavailable – ignore */
  }
}

export function readEventLog(): Record<string, unknown>[] {
  try {
    return JSON.parse(localStorage.getItem(LOG_KEY) ?? "[]");
  } catch {
    return [];
  }
}
export function clearEventLog() {
  localStorage.removeItem(LOG_KEY);
  window.dispatchEvent(new Event("ew-track"));
}
