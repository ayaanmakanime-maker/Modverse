// Chromium for rendering and the WebGL backend to use.
// macOS (incl. Apple Silicon): Remotion's own Chrome Headless Shell + ANGLE on the real GPU (Metal).
// Linux without a GPU: SwiftShader ("swangle"), using the pre-installed headless shell if present.
import fs from "node:fs";
import os from "node:os";
const candidates = [process.env.REMOTION_BROWSER, "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell"].filter(Boolean);
export const BROWSER = candidates.find((p) => fs.existsSync(p)) ?? null;
export const GL = process.env.REMOTION_GL || (process.platform === "darwin" ? "angle" : "swangle");
/** Parallel browser tabs: bounded by CPU count and memory (~1.3 GB per WebGL tab), so an 8 GB MacBook Air uses 2-3. */
export function concurrency() {
  const memTabs = Math.floor((os.totalmem() / 2 ** 30 - 3) / 1.3);
  return Math.max(1, Math.min(os.cpus().length, 6, memTabs, Number(process.env.RENDER_CONCURRENCY) || 99));
}
