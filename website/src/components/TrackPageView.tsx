"use client";
import { useEffect } from "react";
import { track, TrackParams } from "@/lib/track";

/** Fires a custom page-level event once (e.g. landing_page_view with segment). */
export function TrackPageView({ event = "page_view_custom", params = {} }: { event?: string; params?: TrackParams }) {
  useEffect(() => {
    track(event, params);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  return null;
}
