/** Visual identity: palette, typography and Instagram safe zones. Change colours or fonts here only. */
export const COLORS = {
  ink: "#10091F", // deep black violet
  royal: "#321273", // royal purple
  violet: "#773AFF", // electric violet
  orange: "#FF874F", // vibrant orange
  gold: "#FFE0A3", // champagne gold
  white: "#F8F5FF", // off-white
  // derived tones (mixes of the palette) for depth and shading
  inkDeep: "#08040F",
  plum: "#1C0D3D",
  goldDeep: "#C9955A",
  rose: "#F6C9D8",
} as const;

export const FONTS = {
  display: "'Cinzel', 'Times New Roman', serif", // NIRMAAN ’27 and the tagline: the poster's classical serif
  sans: "'Sora', system-ui, sans-serif", // cinematic uppercase copy
  label: "'Montserrat', 'Sora', sans-serif", // small refined labels (SPARC PRESENTS)
  mono: "'Montserrat', monospace",
  devanagari: "'Noto Sans Devanagari', sans-serif", // only if the original title artwork is ever missing
} as const;

/** Conservative critical-content region for Instagram Reels (1080 x 1920). Backgrounds may bleed past it. */
export const SAFE = { left: 80, right: 160, top: 200, bottom: 350, W: 1080, H: 1920 } as const;
/** Centre line for the typography: centred in the frame but kept clear of the right-hand interface column. */
export const CX = 528;
