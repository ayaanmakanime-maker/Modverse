import { GlobalFonts } from "@napi-rs/canvas";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
const root = join(dirname(fileURLToPath(import.meta.url)), "../../assets/fonts");
GlobalFonts.registerFromPath(join(root, "bangers-latin-400-normal.woff2"), "Bangers");
GlobalFonts.registerFromPath(join(root, "anton-latin-400-normal.woff2"), "Anton");
GlobalFonts.registerFromPath(join(root, "permanent-marker-latin-400-normal.woff2"), "Marker");
GlobalFonts.registerFromPath(join(root, "special-elite-latin-400-normal.woff2"), "Typewriter");
export const UI = "Anton";
