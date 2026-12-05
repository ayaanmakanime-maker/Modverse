// Computes every number shown in the film from the model assumptions, checks each against
// the expected values (and dimensional sanity: mass vs mass, volume vs volume), and writes
// src/data/facts.json, which the scenes import, so on-screen numbers cannot drift.
//   node scripts/verify-facts.mjs
import fs from "node:fs";
import path from "node:path";

const ROOT = path.resolve(import.meta.dirname, "..");
// Rose, Parker, Jefferson & Cartmell (2015), Crit. Rev. Environ. Sci. Technol. 45(17):1827-1879,
// doi:10.1080/10643389.2014.1000761. Medians: faeces 128 g wet mass/cap/day; urine 1.42 L/cap/day
// (the film rounds urine to 1.4 L/day, as in the paper's summary table).
const A = { fecesGPerDay: 128, urineLPerDay: 1.4, urineMedianLPerDay: 1.42, days: 365, years: 80,
  suvKg: 1870, sackKg: 50, burgerG: 150, tankerL: 10000, bathtubL: 150, bottleL: 0.5, poolLengthM: 8, poolWidthM: 5 };

const fecesG = A.fecesGPerDay * A.days * A.years;               // mass
const fecesKg = fecesG / 1000, fecesT = fecesKg / 1000;
const urineL = A.urineLPerDay * A.days * A.years;               // volume
const poolDepthM = urineL / 1000 / (A.poolLengthM * A.poolWidthM);
const F = {
  assumptions: A,
  fecesG, fecesKg: +fecesKg.toFixed(1), fecesTonnes: +fecesT.toFixed(2),
  urineL: Math.round(urineL), urineM3: +(urineL / 1000).toFixed(2),
  suvs: +(fecesKg / A.suvKg).toFixed(3),            // mass / mass
  sacks: +(fecesKg / A.sackKg).toFixed(2),          // mass / mass
  burgers: +(fecesG / A.burgerG).toFixed(1),        // mass / mass
  tankers: +(urineL / A.tankerL).toFixed(3),        // volume / volume
  tankerRemainderL: Math.round(urineL - Math.floor(urineL / A.tankerL) * A.tankerL),
  bathtubs: +(urineL / A.bathtubL).toFixed(2),      // volume / volume
  bottles: Math.round(urineL / A.bottleL),          // volume / volume
  poolDepthM: +poolDepthM.toFixed(3),
};
const expect = [
  ["fecesG", 3737600, 0], ["fecesKg", 3737.6, 0.05], ["fecesTonnes", 3.74, 0.005], ["urineL", 40880, 0],
  ["suvs", 2, 0.01], ["sacks", 75, 0.5], ["burgers", 24917, 1], ["bathtubs", 273, 0.5], ["bottles", 81760, 0],
  ["tankers", 4.088, 0.0005], ["tankerRemainderL", 880, 0], ["poolDepthM", 1.022, 0.0005],
];
let bad = 0;
for (const [k, v, tol] of expect) {
  const ok = Math.abs(F[k] - v) <= tol;
  if (!ok) bad++;
  console.log(`${ok ? "ok  " : "FAIL"} ${k.padEnd(17)} ${String(F[k]).padStart(10)}  (expected ${v})`);
}
// the narration's spoken roundings must stay honest
const spoken = [["'approximately four tonnes' / 'almost four metric tonnes'", F.fecesTonnes > 3.5 && F.fecesTonnes < 4],
  ["'3,738 kilograms'", Math.round(F.fecesKg) === 3738], ["'two large SUVs'", Math.round(F.suvs) === 2],
  ["'seventy-five cement sacks'", Math.round(F.sacks) === 75], ["'nearly twenty-five thousand hamburgers'", F.burgers < 25000 && F.burgers > 24000],
  ["'more than four tanker loads'", F.tankers > 4], ["'five tanker trucks' (4 full + 880 L)", Math.ceil(F.tankers) === 5],
  ["'approximately 273 bathtubs'", Math.round(F.bathtubs) === 273], ["'over eighty-one thousand bottles'", F.bottles > 81000],
  ["'approximately one metre deep'", Math.abs(F.poolDepthM - 1) < 0.05]];
for (const [label, ok] of spoken) { if (!ok) bad++; console.log(`${ok ? "ok  " : "FAIL"} ${label}`); }
fs.mkdirSync(path.join(ROOT, "src/data"), { recursive: true });
fs.writeFileSync(path.join(ROOT, "src/data/facts.json"), JSON.stringify(F, null, 2));
if (bad) { console.error(`${bad} fact check(s) failed`); process.exit(1); }
console.log("All figures verified.");
