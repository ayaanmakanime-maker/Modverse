import { GlobalFonts } from "@napi-rs/canvas";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
const root = join(dirname(fileURLToPath(import.meta.url)), "../../assets/fonts");
GlobalFonts.registerFromPath(join(root, "lora-latin-700-normal.woff2"), "Lora");
GlobalFonts.registerFromPath(join(root, "lora-latin-600-normal.woff2"), "Lora SemiBold");
GlobalFonts.registerFromPath(join(root, "caveat-brush-latin-400-normal.woff2"), "Caveat Brush");
export const FONT = "Lora";
export const HAND = "Caveat Brush";
