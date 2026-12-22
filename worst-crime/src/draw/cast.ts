/** The cast. Saffron yellow belongs to Adam and Eve only; red belongs to the court until the last shot. */
import type { Look } from "./people";
export const ADAM: Look = { skin: "#d98d5f", hair: "#2a1630", hairHi: "#7d3f86", iris: "#7a4a1e", brow: 0.9, jaw: 0.85, style: "quiff", top: "#ffb81c", topIn: "#f3f0ff", outfit: "hoodie", pants: "#2c2a55", shoulders: 208, stubble: true };
export const EVE: Look = { skin: "#d58a62", hair: "#2b1526", hairHi: "#8a3d5c", lip: "#b8405a", iris: "#6b431f", brow: 0.45, lash: true, jaw: 0.12, style: "waves", top: "#ffb81c", topIn: "#e9e4f2", outfit: "cardigan", pants: "#3a3553", shoulders: 164, belly: 1 };
export const JUDGE: Look = { skin: "#f0c3a4", hair: "#f4ead8", hairHi: "#ffffff", lip: "#c4122f", iris: "#5f7f8c", brow: 0.35, lash: true, jaw: 0.35, style: "wig", top: "#1d1428", topIn: "#d3132f", outfit: "robe", pants: "#1d1428", shoulders: 230, age: 1, ear: "#ffd23a" };
export const GIRL: Look = { skin: "#c98056", hair: "#3b1a4a", hairHi: "#c85aa0", lip: "#d8486c", iris: "#4c6b3a", brow: 0.4, lash: true, jaw: 0.15, style: "bob", top: "#ff7fa8", outfit: "dress", pants: "#50306a", shoulders: 156 };
export const WIFE: Look = { skin: "#8d5a3c", hair: "#1f1022", hairHi: "#7a4a9a", lip: "#ff2f6a", iris: "#4a2a14", brow: 0.5, lash: true, jaw: 0.2, style: "afro", top: "#19c8b4", outfit: "dress", pants: "#19c8b4", shoulders: 160, ear: "#ffd23a" };
export const LAW: Look[] = [
  { skin: "#f2c6a2", hair: "#e8b04a", hairHi: "#ffe9a0", lip: "#d8203c", iris: "#3a6d8c", brow: 0.35, lash: true, jaw: 0.2, style: "pony", top: "#c81e4a", topIn: "#fff", outfit: "suit", pants: "#c81e4a", shoulders: 168, ear: "#241433" },
  { skin: "#7c4a30", hair: "#1d1024", hairHi: "#6a3a8a", lip: "#ff3a5e", iris: "#3a2212", brow: 0.5, lash: true, jaw: 0.25, style: "long", top: "#4b2a8c", topIn: "#fff", outfit: "suit", pants: "#4b2a8c", shoulders: 172, ear: "#ffd23a" },
  { skin: "#dba377", hair: "#20162e", hairHi: "#4a5aa8", lip: "#b81840", iris: "#3d2a1a", brow: 0.45, lash: true, jaw: 0.18, style: "bob", top: "#1a7f8c", topIn: "#fff", outfit: "suit", pants: "#1a7f8c", shoulders: 164, ear: "#ff4f7d", glasses: "#241433" },
];
const J = (skin: string, hair: string, hairHi: string, style: string, top: string, outfit: Look["outfit"], lip: string, x: Partial<Look> = {}): Look =>
  ({ skin, hair, hairHi, style, top, outfit, lip, iris: "#4a3424", brow: 0.42, lash: true, jaw: 0.02 + 0.09 * (hair.charCodeAt(2) % 6), pants: "#333333", shoulders: 164, topIn: "#fff", ...x });
export const JURY: Look[] = [
  J("#f0c4a4", "#c9482c", "#ff9a5a", "waves", "#5d2a80", "dress", "#d23a58"), J("#6f4129", "#1b0f1d", "#5a3470", "afro", "#e8a020", "dress", "#ff5074", { ear: "#ffd23a" }),
  J("#e5b48c", "#261a2e", "#5a5ab0", "bun", "#c2224a", "suit", "#a81c3c", { glasses: "#241433" }), J("#f4d2b8", "#e9dfe8", "#ffffff", "bob", "#2f7f92", "cardigan", "#c44a62", { age: 1 }),
  J("#a8683f", "#2b1430", "#8a4a90", "long", "#e85a7a", "dress", "#c8284e"), J("#dc9f74", "#5a2c1a", "#c07a40", "pony", "#30357c", "suit", "#d84060"),
  J("#8a5434", "#1a1020", "#6a4aa0", "bun", "#f0c030", "dress", "#e0405c", { ear: "#ff4f7d" }), J("#f0c6a6", "#e3b25a", "#fff0a8", "long", "#7a2a58", "dress", "#c83050"),
  J("#c98a5e", "#3a1c2c", "#a85a6a", "crop", "#2a8a78", "suit", "#b83a50", { ear: "#ffd23a" }), J("#5f3824", "#17101c", "#4a5a9a", "long", "#d84a30", "dress", "#ff4a6a"),
  J("#ecbd98", "#8c8494", "#ddd6e6", "bun", "#4a3a7a", "cardigan", "#a8485c", { age: 1, glasses: "#5a2a6a" }), J("#d8976c", "#20122a", "#7a4ab0", "waves", "#1f6fa8", "dress", "#cc3054"),
];
const M = (skin: string, hair: string, hairHi: string, style: string, top: string, outfit: Look["outfit"], x: Partial<Look> = {}): Look =>
  ({ skin, hair, hairHi, style, top, outfit, iris: "#4a3424", brow: 0.95, jaw: 0.9, pants: "#2a2a48", shoulders: 214, topIn: "#f7f2ff", stubble: true, ...x });
export const BROS: Look[] = [
  M("#7a4a2e", "#17101c", "#4a3a70", "crop", "#25d0c0", "tank", { shoulders: 236 }), M("#f0bf98", "#b8622a", "#ffb060", "quiff", "#e84a7a", "tank", { shoulders: 222 }),
  M("#c98658", "#1d1226", "#5a4090", "cap", "#7a48e0", "tank", { hairHi: "#ff5a4a", hair: "#b81e3a", shoulders: 230 }), M("#e6ac80", "#2a1a22", "#6a4050", "bald", "#4a8af0", "tank", { shoulders: 240 }),
];
export const COP: Look = M("#c99a7c", "#1d1230", "#24306a", "cap", "#2f3f8f", "uniform", { hair: "#141a40", hairHi: "#2a3a8a", shoulders: 220, stubble: false });
export const CROWD: Look[] = [BROS[1], JURY[4], BROS[0], JURY[7], M("#d8a27a", "#8a8494", "#d8d0e0", "crop", "#5a7a4a", "tee", { age: 1 }), JURY[1], M("#8a5434", "#17101c", "#4a4a90", "afro", "#f07a3a", "tee"), JURY[2]];
