/** Loads the OFL fonts (Inter incl. latin-ext for the ₹ sign, Cormorant Garamond) before rendering any frame. */
import { continueRender, delayRender, staticFile } from "remotion";

const LATIN = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD";
const LATIN_EXT = "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1E00-1E9F,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF";
const FACES: { family: string; file: string; weight: string; style?: string; range: string }[] = [
  ...["400", "500", "600", "700", "800"].flatMap((w) => [
    { family: "Inter", file: `inter-latin-${w}-normal`, weight: w, range: LATIN },
    { family: "Inter", file: `inter-latin-ext-${w}-normal`, weight: w, range: LATIN_EXT },
  ]),
  ...["400", "500", "600"].flatMap((w) => [
    { family: "Cormorant Garamond", file: `cormorant-garamond-latin-${w}-normal`, weight: w, range: LATIN },
    { family: "Cormorant Garamond", file: `cormorant-garamond-latin-${w}-italic`, weight: w, style: "italic", range: LATIN },
  ]),
];

let started = false;
export function loadFonts() {
  if (started || typeof document === "undefined") return;
  started = true;
  const handle = delayRender("fonts");
  Promise.all(
    FACES.map(async (f) => {
      const face = new FontFace(f.family, `url(${staticFile(`fonts/${f.file}.woff2`)}) format('woff2')`, { weight: f.weight, style: f.style ?? "normal", unicodeRange: f.range });
      await face.load();
      (document.fonts as unknown as { add: (x: FontFace) => void }).add(face);
    }),
  )
    .then(() => continueRender(handle))
    .catch((e) => {
      console.error(e);
      continueRender(handle);
    });
}

/** Images used inside canvas textures (logos, wordmark) preloaded once. */
const cache = new Map<string, HTMLImageElement>();
export function img(src: string): HTMLImageElement | null {
  const i = cache.get(src);
  return i && i.complete && i.naturalWidth > 0 ? i : null;
}
let imgStarted = false;
export function loadImages(srcs: string[]) {
  if (imgStarted || typeof document === "undefined") return;
  imgStarted = true;
  const handle = delayRender("images");
  Promise.all(
    srcs.map(
      (s) =>
        new Promise<void>((res) => {
          const i = new Image();
          i.onload = () => res();
          i.onerror = () => { console.error("image failed", s); res(); };
          i.src = staticFile(s);
          cache.set(s, i);
        }),
    ),
  ).then(() => continueRender(handle));
}
