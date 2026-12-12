import React, { useEffect, useState } from "react";
import { continueRender, delayRender } from "remotion";
import { INTER_WOFF2 } from "./fonts/inter";

/**
 * Inter, loaded from a local data URL. The tarang-reel work volume is the
 * public-dir for footage, so the font cannot live there; embedding the woff2
 * keeps the render self-contained and offline.
 *
 * The same "FontFace" constructor that @remotion/fonts wraps is used here so the
 * render waits for document.fonts.ready before frame 0.
 */
export const INTER = "Inter";

let loadPromise: Promise<void> | null = null;

export const loadInter = (): Promise<void> => {
  if (loadPromise) return loadPromise;
  loadPromise = (async () => {
    if (typeof document === "undefined") return;
    const face = new FontFace(INTER, `url(${INTER_WOFF2}) format("woff2")`, {
      style: "normal",
      weight: "100 900",
      display: "block",
    });
    await face.load();
    document.fonts.add(face);
    await document.fonts.ready;
  })();
  return loadPromise;
};

/** Mount once at the root of the composition. Delays the render until Inter is ready. */
export const FontGate: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [handle] = useState(() => delayRender("Loading Inter"));
  const [ready, setReady] = useState(false);

  useEffect(() => {
    let cancelled = false;
    loadInter()
      .catch((err) => {
        // A font failure must not deadlock the render; fall back to system sans.
        console.warn("Inter failed to load", err);
      })
      .finally(() => {
        if (cancelled) return;
        setReady(true);
        continueRender(handle);
      });
    return () => {
      cancelled = true;
    };
  }, [handle]);

  return ready ? <>{children}</> : null;
};

export const FONT_FAMILY = `"${INTER}", "Helvetica Neue", Arial, sans-serif`;
