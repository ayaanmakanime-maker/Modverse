/** Visual identity: palette, typography and Instagram safe zones. Change colours or fonts here only. */
export const COLORS = {
  ink: "#10091F", // deep black violet
  royal: "#321273", // royal purple
  violet: "#773AFF", // electric violet
  orange: "#FF874F", // vibrant orange
  gold: "#FFE0A3", // champagne gold
  white: "#F8F5FF", // off-white
  // derived tones (mixes of the palette, used for depth and shading)
  inkDeep: "#08040F",
  plum: "#1C0D3D",
  goldDeep: "#C9955A",
  goldShadow: "#5A3518",
  rose: "#F6C9D8",
} as const;

export const FONTS = {
  display: "'Cinzel', 'Times New Roman', serif", // event identity (poster tagline)
  devanagari: "'Tiro Devanagari Hindi', 'Noto Serif Devanagari', serif", // निर्माण - shaped by Chromium (HarfBuzz)
  devanagariBold: "'Noto Serif Devanagari', serif",
  sans: "'Inter', system-ui, sans-serif", // kinetic copy and information
  mono: "'JetBrains Mono', monospace", // small technical labels
} as const;

/** Conservative critical-content region for Instagram Reels (1080 x 1920). Backgrounds may bleed past it. */
export const SAFE = { left: 80, right: 160, top: 200, bottom: 350, W: 1080, H: 1920 } as const;
export const SAFE_BOX = { x0: SAFE.left, x1: SAFE.W - SAFE.right, y0: SAFE.top, y1: SAFE.H - SAFE.bottom } as const;
/** Centre column used for centred typography: symmetric about x = 540 and inside the safe box. */
export const COLUMN = { cx: 540, maxW: 2 * (SAFE.W - SAFE.right - 540) } as const; // 760 px
