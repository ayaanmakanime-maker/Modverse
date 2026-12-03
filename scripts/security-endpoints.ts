/** Rewrites the endpoint table in docs/SECURITY_AUDIT.md from the route sources (npm run security:endpoints). */
import { readFileSync, writeFileSync } from "node:fs";
import { inventory, markdownTable } from "./lib/endpoints";

const file = "docs/SECURITY_AUDIT.md";
const doc = readFileSync(file, "utf8");
const start = "<!-- endpoints:start -->", end = "<!-- endpoints:end -->";
const a = doc.indexOf(start), b = doc.indexOf(end);
if (a < 0 || b < a) throw new Error(`${file} needs ${start} … ${end} markers`);
const eps = inventory();
writeFileSync(file, doc.slice(0, a + start.length) + "\n" + markdownTable(eps) + "\n" + doc.slice(b));
console.log(`${eps.length} endpoints written to ${file}`);
