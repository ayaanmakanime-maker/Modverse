// Chromium used for rendering: the pre-installed headless shell if present, otherwise
// Remotion downloads its own. WebGL runs on SwiftShader ("swangle") without a GPU.
import fs from "node:fs";
const candidates = [
  process.env.REMOTION_BROWSER,
  "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell",
].filter(Boolean);
export const BROWSER = candidates.find((p) => fs.existsSync(p)) ?? null;
export const GL = "swangle";
