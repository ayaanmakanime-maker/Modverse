import { useVideoConfig } from "remotion";

/**
 * Output format awareness. Scenes are authored once and re-compose for the delivery format:
 * landscape 16:9 masters and vertical 9:16 social cuts (Reels / Shorts / TikTok).
 * `safe` is the area not covered by platform UI (Instagram Reels: caption + action buttons).
 */
export function useFormat() {
  const { width: W, height: H } = useVideoConfig();
  const portrait = H > W;
  const safe = portrait ? { top: 250, bottom: H - 420, left: 70, right: W - 140 } : { top: 60, bottom: H - 60, left: 100, right: W - 100 };
  return { W, H, portrait, cx: W / 2, cy: portrait ? (safe.top + safe.bottom) / 2 : H / 2, safe };
}

/** Pick a value per format. */
export const pf = <T,>(portrait: boolean, landscapeValue: T, portraitValue: T): T => (portrait ? portraitValue : landscapeValue);
