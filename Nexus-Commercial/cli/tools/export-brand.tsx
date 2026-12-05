/** Exports the Nexus symbol, wordmark and lockup as standalone SVG files from the same React source. */
import fs from "node:fs";
import path from "node:path";
import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { NexusSymbol } from "../../src/projects/nexus/brand/NexusSymbol";
import { ROOT } from "../lib/render";

const out = path.join(ROOT, "assets/branding");
fs.mkdirSync(out, { recursive: true });
const svg = (el: React.ReactElement) => `<?xml version="1.0" encoding="UTF-8"?>\n` + renderToStaticMarkup(el).replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ');

const variants: Array<[string, React.ReactElement]> = [
  ["nexus-symbol.svg", <NexusSymbol size={512} bg="#08070C" idSuffix="a" />],
  ["nexus-symbol-light.svg", <NexusSymbol size={512} bg="#FFFFFF" tone="light" idSuffix="b" />],
  ["nexus-symbol-mono-white.svg", <NexusSymbol size={512} mono="#FFFFFF" idSuffix="c" />],
  ["nexus-symbol-mono-ink.svg", <NexusSymbol size={512} mono="#08070C" idSuffix="d" />],
];
for (const [name, el] of variants) fs.writeFileSync(path.join(out, name), svg(el));

// Wordmark as live text referencing the brand face (Manrope 620, -0.045em); outline in design tools for print.
const wordmark = (fill: string) => `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="240" viewBox="0 0 900 240">
  <text x="0" y="180" font-family="Manrope, sans-serif" font-weight="620" font-size="200" letter-spacing="-9" fill="${fill}">Nexus</text>
</svg>
`;
fs.writeFileSync(path.join(out, "nexus-wordmark.svg"), wordmark("#EEE5FF"));
fs.writeFileSync(path.join(out, "nexus-wordmark-ink.svg"), wordmark("#17121F"));
console.log(fs.readdirSync(out).join("\n"));
