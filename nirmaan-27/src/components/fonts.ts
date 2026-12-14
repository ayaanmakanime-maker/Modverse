/** Loads the OFL fonts from public/fonts before any frame is rendered (delayRender), so text never reflows mid-render. */
import { continueRender, delayRender, staticFile } from "remotion";

const FACES: [string, string, string][] = [
  ["Cinzel", "cinzel-latin-500-normal", "500"],
  ["Cinzel", "cinzel-latin-600-normal", "600"],
  ["Cinzel", "cinzel-latin-700-normal", "700"],
  ["Inter", "inter-latin-400-normal", "400"],
  ["Inter", "inter-latin-500-normal", "500"],
  ["Inter", "inter-latin-600-normal", "600"],
  ["Inter", "inter-latin-700-normal", "700"],
  ["Inter", "inter-latin-800-normal", "800"],
  ["Inter", "inter-latin-900-normal", "900"],
  ["Tiro Devanagari Hindi", "tiro-devanagari-hindi-devanagari-400-normal", "400"],
  ["Noto Serif Devanagari", "noto-serif-devanagari-devanagari-700-normal", "700"],
  ["JetBrains Mono", "jetbrains-mono-latin-500-normal", "500"],
  ["JetBrains Mono", "jetbrains-mono-latin-700-normal", "700"],
];

let started = false;
export function loadFonts() {
  if (started || typeof document === "undefined") return;
  started = true;
  const handle = delayRender("fonts");
  Promise.all(
    FACES.map(async ([family, file, weight]) => {
      const face = new FontFace(family, `url(${staticFile(`fonts/${file}.woff2`)}) format('woff2')`, { weight });
      await face.load();
      (document.fonts as unknown as { add: (f: FontFace) => void }).add(face);
    }),
  )
    .then(() => continueRender(handle))
    .catch((e) => {
      console.error(e);
      continueRender(handle);
    });
}
