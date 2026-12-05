/** Nexus brand tokens (see projects/nexus/BRAND_GUIDELINES.md). */
export const C = {
  nearBlack: "#08070C",
  ink: "#0E0B16",
  deepViolet: "#211035",
  primary: "#7638E8",
  primaryDeep: "#5B25C9",
  soft: "#AC74FF",
  lavender: "#EEE5FF",
  white: "#FFFFFF",
  ember: "#B8472A",
  // interface (dark)
  appBg: "#0D0B14",
  appSurface: "#14111D",
  appSurface2: "#1A1626",
  appLine: "rgba(238,229,255,0.07)",
  appLine2: "rgba(238,229,255,0.11)",
  appText: "#ECE6F7",
  appMuted: "#9A92AD",
  appFaint: "#6E6782",
  // interface (light)
  lBg: "#FBFAFE",
  lSurface: "#FFFFFF",
  lLine: "#ECE7F4",
  lText: "#17121F",
  lMuted: "#6F6880",
  lFaint: "#A39CB3",
  green: "#3FB984",
  amber: "#E2A03F",
  red: "#E5564B",
  blue: "#4E7BF2",
} as const;

/** Symbol geometry (viewBox 0 0 100 100). Shared by the SVG mark and the 3D extrusion. */
export const SYMBOL = {
  stroke: 20,
  left: { x: 27, y1: 40, y2: 79 },
  right: { x: 73, y1: 21, y2: 60 },
  diag: { x1: 27, y1: 40, x2: 73, y2: 60 },
  gap: 3.2,
} as const;
