import type React from "react";
import { FONTS } from "../../engine/typography/fonts";

/** Nexus typographic system (derived from styles/reference-style.json). */
export const sans = (size: number, weight = 300, color = "#EEE5FF"): React.CSSProperties => ({
  fontFamily: FONTS.sans,
  fontSize: size,
  fontWeight: weight,
  letterSpacing: size > 60 ? "-0.045em" : "-0.03em",
  lineHeight: 1,
  color,
});

export const serif = (size: number, color = "#F3EDFF"): React.CSSProperties => ({
  fontFamily: FONTS.serif,
  fontStyle: "italic",
  fontWeight: 400,
  fontSize: size,
  letterSpacing: "-0.012em",
  lineHeight: 0.9,
  color,
});

/** Lavender type with a faint vertical light falloff (type lit from below, like the reference). */
export const litText = (top = "#FFFFFF", bottom = "#CDB8FF"): React.CSSProperties => ({
  backgroundImage: `linear-gradient(180deg, ${top} 18%, ${bottom} 80%)`,
  WebkitBackgroundClip: "text",
  backgroundClip: "text",
  color: "transparent",
  // background-clip:text only paints inside the element's box. With line-height 1 the descenders
  // (g, y, p) hang ~0.2em below it and were sliced off, so the box is extended downward and the
  // extension cancelled with a negative margin: glyphs are fully painted, layout is unchanged.
  paddingBottom: "0.3em",
  marginBottom: "-0.22em",
});

export const MARGIN_X = 150;
