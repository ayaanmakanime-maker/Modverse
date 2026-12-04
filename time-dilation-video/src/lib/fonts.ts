// Local fonts (no network at render time) and KaTeX's math fonts.
import "@fontsource/montserrat/300.css";
import "@fontsource/montserrat/600.css";
import "@fontsource/montserrat/700.css";
import "@fontsource/montserrat/800.css";
import "@fontsource-variable/inter";
import "@fontsource/jetbrains-mono/500.css";
import "katex/dist/katex.min.css";
import { continueRender, delayRender } from "remotion";

const handle = typeof document !== "undefined" ? delayRender("Loading fonts") : null;
if (typeof document !== "undefined") {
  const faces = [
    "300 40px Montserrat",
    "600 40px Montserrat",
    "700 40px Montserrat",
    "800 40px Montserrat",
    "500 40px 'Inter Variable'",
    "650 40px 'Inter Variable'",
    "500 40px 'JetBrains Mono'",
    "40px KaTeX_Main",
    "italic 40px KaTeX_Math",
    "40px KaTeX_Size1",
    "40px KaTeX_Size2",
    "40px KaTeX_Size3",
    "40px KaTeX_Size4",
  ];
  Promise.all(faces.map((f) => document.fonts.load(f, "ΔτAa1√")))
    .catch(() => undefined)
    .then(() => handle !== null && continueRender(handle));
}
