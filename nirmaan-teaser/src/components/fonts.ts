/** Loads the OFL fonts from public/fonts before any frame is rendered (delayRender), so text never reflows mid-render. */
import { continueRender, delayRender, staticFile } from "remotion";

const FACES: [string, string, string][] = [
  ["Cinzel", "cinzel-latin-500-normal", "500"],
  ["Cinzel", "cinzel-latin-600-normal", "600"],
  ["Cinzel", "cinzel-latin-700-normal", "700"],
  ["Sora", "sora-latin-300-normal", "300"],
  ["Sora", "sora-latin-400-normal", "400"],
  ["Sora", "sora-latin-500-normal", "500"],
  ["Sora", "sora-latin-600-normal", "600"],
  ["Sora", "sora-latin-700-normal", "700"],
  ["Montserrat", "montserrat-latin-500-normal", "500"],
  ["Montserrat", "montserrat-latin-600-normal", "600"],
  ["Noto Sans Devanagari", "noto-sans-devanagari-devanagari-700-normal", "700"],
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
