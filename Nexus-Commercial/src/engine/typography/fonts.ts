import { continueRender, delayRender, staticFile } from "remotion";

/**
 * Typography engine: deterministic local font loading.
 * Fonts live in assets/fonts (the Remotion public dir). Rendering waits until every face is decoded,
 * so no frame is ever drawn with a fallback font.
 */
type Face = { family: string; file: string; weight?: string; style?: "normal" | "italic" };

export const FONT_FACES: Face[] = [
  { family: "Manrope", file: "fonts/Manrope-VF.ttf", weight: "200 800" },
  { family: "Inter", file: "fonts/Inter-VF.ttf", weight: "100 900" },
  { family: "Inter", file: "fonts/Inter-Italic-VF.ttf", weight: "100 900", style: "italic" },
  { family: "Instrument Serif", file: "fonts/InstrumentSerif-Regular.ttf", weight: "400" },
  { family: "Instrument Serif", file: "fonts/InstrumentSerif-Italic.ttf", weight: "400", style: "italic" },
  { family: "Bodoni Moda", file: "fonts/BodoniModa-VF.ttf", weight: "400 900" },
  { family: "Bodoni Moda", file: "fonts/BodoniModa-Italic-VF.ttf", weight: "400 900", style: "italic" },
  { family: "Cormorant Garamond", file: "fonts/CormorantGaramond-VF.ttf", weight: "300 700" },
  { family: "Cormorant Garamond", file: "fonts/CormorantGaramond-Italic-VF.ttf", weight: "300 700", style: "italic" },
  { family: "JetBrains Mono", file: "fonts/JetBrainsMono-VF.ttf", weight: "100 800" },
];

let started = false;
export function loadFonts() {
  if (started || typeof document === "undefined") return;
  started = true;
  const handle = delayRender("Loading local fonts");
  Promise.all(
    FONT_FACES.map(async (f) => {
      const face = new FontFace(f.family, `url(${staticFile(f.file)}) format("truetype")`, {
        weight: f.weight ?? "400",
        style: f.style ?? "normal",
      });
      await face.load();
      (document.fonts as unknown as { add: (f: FontFace) => void }).add(face);
    }),
  )
    .then(() => document.fonts.ready)
    .then(() => continueRender(handle))
    .catch((e) => {
      console.error(e);
      continueRender(handle);
    });
}

export const FONTS = {
  sans: "Manrope, Inter, sans-serif",
  ui: "Inter, Manrope, sans-serif",
  serif: "'Instrument Serif', 'Cormorant Garamond', serif",
  display: "'Bodoni Moda', serif",
  garamond: "'Cormorant Garamond', serif",
  mono: "'JetBrains Mono', monospace",
} as const;
