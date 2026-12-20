/** The cast: original designs (see analysis/character_analysis.md). Ari appears at five ages with the same face. */
import type { Spec } from "./char2d";

const ariBase: Spec = {
  stubble: "#2A1C18", lids: 0.9, id: "ari", height: 176, headScale: 1, build: 0.96, skin: "#B07A58", hair: "#1B1513", hairHi: "#3B2C26", iris: "#7C98A8",
  lip: "#7A4A3C", hairStyle: "messy", outfit: "hoodie", top: "#5C6E7E", inner: "#E8E3D8", bottom: "#2E3440", shoes: "#3A3330",
  age: 27, seed: 17, breathRate: 0.21, jaw: 1,
};
export const ARI = ariBase;
export const ARI_SHIRT: Spec = { ...ariBase, id: "ari_work", outfit: "shirt", top: "#C9CDD0", bottom: "#2B2F38", tie: "#3D4A63" };
export const ARI_BED: Spec = { ...ariBase, id: "ari_bed", outfit: "tee", top: "#D9D4C8", bottom: "#4A5260" };
export const ARI_BLACK: Spec = { ...ariBase, id: "ari_photo", outfit: "shirt", top: "#E7E2D6", bottom: "#202227" };
export const ARI_BABY: Spec = { ...ariBase, id: "ari_baby", stubble: undefined, age: 1, height: 68, headScale: 2.05, build: 1.05, hairStyle: "baby", outfit: "onesie", top: "#D8CFB8", bottom: "#D8CFB8", shoes: "#D8CFB8", eyeScale: 1.05 };
export const ARI_CHILD: Spec = { ...ariBase, id: "ari_child", stubble: undefined, age: 8, height: 124, headScale: 1.42, build: 0.95, outfit: "tee", top: "#C8553D", bottom: "#3D4F6B", shoes: "#E2DED4", hairVol: 1.1 };
export const ARI_TEEN: Spec = { ...ariBase, id: "ari_teen", stubble: undefined, age: 15, height: 166, headScale: 1.1, build: 0.9, outfit: "hoodie", top: "#3F4B5A", inner: "#D9D4C8", hairVol: 1.15 };
export const ARI_OLD: Spec = { ...ariBase, id: "ari_old", stubble: "#8A847C", age: 78, height: 170, build: 0.94, hair: "#A9A49C", hairHi: "#D2CEC6", hairStyle: "short", outfit: "cardigan", top: "#6B5E52", inner: "#CFC8B8", bottom: "#3B3A3A", belly: 1.08 };

// afterlife beings (gold irises, warm robes, soft self-light)
export const NOOR: Spec = {
  id: "noor", height: 182, headScale: 0.98, build: 0.9, hipW: 1.05, skin: "#8A5A40", hair: "#D9D4CB", hairHi: "#F2EFE8", iris: "#C9A04A",
  lip: "#6A3C30", hairStyle: "bun", outfit: "robe", top: "#B98A3E", trim: "#E9DFC8", bottom: "#B98A3E", shoes: "#6B4A2E", age: 60,
  seed: 41, female: true, breathRate: 0.17, jaw: 0.85,
};
export const OMA: Spec = {
  id: "oma", height: 172, headScale: 1.04, build: 1.08, belly: 1.25, hipW: 1.1, skin: "#C69C7A", hair: "#8E8A84", hairHi: "#BEB9B0", iris: "#C9A04A",
  lip: "#8A5A4A", hairStyle: "short", beard: "#9C978E", outfit: "robe", top: "#E6DCC6", trim: "#C9A45C", bottom: "#E6DCC6", shoes: "#7A6A55",
  age: 55, seed: 53, breathRate: 0.19, jaw: 0.75,
};
export const SELA: Spec = {
  id: "sela", height: 166, headScale: 1, build: 0.84, skin: "#D3A383", hair: "#2A1E1A", hairHi: "#4B3A30", iris: "#C9A04A",
  lip: "#9A5048", hairStyle: "wavy", outfit: "robe", top: "#EDE3CF", trim: "#3E7BD6", bottom: "#EDE3CF", shoes: "#8A7A66",
  scarf: "#3E7BD6", age: 24, seed: 67, female: true, breathRate: 0.25, jaw: 0.8,
};

// people in Ari's life
export const SAM: Spec = {
  id: "sam", height: 180, headScale: 1, build: 1.02, skin: "#6E4630", hair: "#151010", hairHi: "#33261F", iris: "#4A3428",
  lip: "#4E2E26", hairStyle: "curly", outfit: "jacket", top: "#4E6B4A", inner: "#D8D2C4", bottom: "#33363D", shoes: "#2B2725",
  age: 28, seed: 83, breathRate: 0.24, jaw: 1.1,
};
export const SAM_CHILD: Spec = { ...SAM, id: "sam_child", age: 8, height: 126, headScale: 1.42, outfit: "tee", top: "#E0B33C", bottom: "#4B5A3E", shoes: "#D8D2C4" };
export const MUM: Spec = {
  id: "mum", height: 163, headScale: 1, build: 0.86, hipW: 1.08, skin: "#B5805E", hair: "#2B211D", hairHi: "#55463C", iris: "#5A6E78",
  lip: "#7C463C", hairStyle: "bun", outfit: "cardigan", top: "#7A5A42", inner: "#E3D9C6", bottom: "#4B4442", shoes: "#3A302B",
  age: 56, seed: 97, female: true, breathRate: 0.22, jaw: 0.82,
};
export const DAD: Spec = {
  id: "dad", height: 178, headScale: 1, build: 1.02, belly: 1.15, skin: "#A06E50", hair: "#3A3533", hairHi: "#6C6560", iris: "#6E8290",
  lip: "#6A3E34", hairStyle: "balding", outfit: "shirt", top: "#7E8790", bottom: "#3A3C40", shoes: "#2A2624", glasses: true,
  moustache: "#2C2523", age: 60, seed: 101, breathRate: 0.18, jaw: 1.05,
};
export const MAYA: Spec = {
  id: "maya", height: 168, headScale: 0.99, build: 0.84, hipW: 1.05, skin: "#C48B68", hair: "#1E1513", hairHi: "#45342B", iris: "#5B4636",
  lip: "#8E4A44", hairStyle: "long", outfit: "jumper", top: "#7A2E35", bottom: "#2F3036", shoes: "#2A2424", age: 27, seed: 113,
  female: true, breathRate: 0.24, jaw: 0.8,
};
export const KELL: Spec = {
  id: "kell", height: 180, headScale: 1.02, build: 1.08, belly: 1.2, skin: "#C9A086", hair: "#5A4C44", hairHi: "#7D6D62", iris: "#4E6270",
  lip: "#8A5A4C", hairStyle: "balding", outfit: "suit", top: "#2F3540", inner: "#E5E2DA", bottom: "#2F3540", shoes: "#1E1C1C", tie: "#B0262B",
  age: 50, seed: 131, breathRate: 0.2, jaw: 1.2,
};
// extras (school kids, colleagues, mourners) are variations generated from a seed
export function extra(seed: number, base: Partial<Spec> = {}): Spec {
  const skins = ["#C69C7A", "#8A5A40", "#B5805E", "#6E4630", "#D3A383", "#A06E50", "#B07A58"];
  const hairs = ["#151010", "#2B211D", "#3A3533", "#5A4C44", "#8E8A84", "#1E1513"];
  const styles: Spec["hairStyle"][] = ["short", "curly", "bun", "long", "short", "wavy", "balding"];
  const h = (k: number) => {
    const x = Math.sin(seed * 91.7 + k * 13.1) * 43758.5453;
    return x - Math.floor(x);
  };
  const female = h(1) > 0.5;
  return {
    id: `extra${seed}`, height: female ? 160 + 10 * h(2) : 170 + 12 * h(2), headScale: 1, build: female ? 0.86 : 0.98 + 0.1 * h(3),
    skin: skins[Math.floor(h(4) * skins.length)], hair: hairs[Math.floor(h(5) * hairs.length)], iris: "#4E5A60",
    hairStyle: female ? (["bun", "long", "wavy"] as const)[Math.floor(h(6) * 3)] : styles[Math.floor(h(6) * styles.length)],
    outfit: (["coat", "shirt", "jumper", "suit"] as const)[Math.floor(h(7) * 4)], top: "#24262B", inner: "#D6D2CA", bottom: "#202227", shoes: "#151414",
    age: 25 + Math.floor(h(8) * 45), seed: 200 + seed, female, breathRate: 0.18 + 0.08 * h(9), belly: 1 + 0.2 * h(10),
    ...base,
  };
}
