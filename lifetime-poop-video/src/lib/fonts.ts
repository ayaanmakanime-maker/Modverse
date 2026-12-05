// Local fonts only (no network at render time): Luckiest Guy for titles and big numbers,
// Montserrat for subtitles and labels, JetBrains Mono for digital displays. All SIL OFL.
import "@fontsource/luckiest-guy/400.css";
import "@fontsource/montserrat/600.css";
import "@fontsource/montserrat/800.css";
import "@fontsource/montserrat/900.css";
import "@fontsource/jetbrains-mono/700.css";
import { continueRender, delayRender } from "remotion";

export const DISPLAY = "'Luckiest Guy', 'Montserrat', sans-serif";
export const SANS = "Montserrat, sans-serif";
export const MONO = "'JetBrains Mono', monospace";

const faces = ["400 40px 'Luckiest Guy'", "600 40px Montserrat", "800 40px Montserrat", "900 40px Montserrat", "700 40px 'JetBrains Mono'"];
export const fontsReady: Promise<void> =
  typeof document === "undefined"
    ? Promise.resolve()
    : (() => {
        const h = delayRender("Loading fonts");
        return Promise.all(faces.map((f) => document.fonts.load(f, "Aa1,.%")))
          .catch(() => undefined)
          .then(() => continueRender(h));
      })();
