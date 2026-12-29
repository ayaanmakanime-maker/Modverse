/** Local Devanagari fonts, all SIL Open Font License 1.1 (see assets/fonts/README.md). */
import { GlobalFonts } from "@napi-rs/canvas";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
const root = join(dirname(fileURLToPath(import.meta.url)), "../../assets/fonts");
const R = (f: string, name: string) => GlobalFonts.registerFromPath(join(root, f), name);
for (const s of ["devanagari", "latin"]) {
  const x = s === "latin" ? "Latin" : "";
  R(`baloo-2-${s}-800-normal.woff2`, `Baloo${x}`);
  R(`baloo-2-${s}-600-normal.woff2`, `BalooSoft${x}`);
  R(`mukta-${s}-800-normal.woff2`, `Mukta${x}`);
  R(`mukta-${s}-600-normal.woff2`, `MuktaSoft${x}`);
  R(`modak-${s}-400-normal.woff2`, `Modak${x}`);
  R(`rozha-one-${s}-400-normal.woff2`, `Rozha${x}`);
  R(`yatra-one-${s}-400-normal.woff2`, `Yatra${x}`);
  R(`kalam-${s}-700-normal.woff2`, `Kalam${x}`);
}
/** Font stack: Devanagari cut first, its Latin partner for punctuation and digits. */
export const ff = (n: string) => `"${n}", "${n}Latin"`;
