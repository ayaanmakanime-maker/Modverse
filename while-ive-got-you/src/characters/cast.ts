/** The cast. All four designs are original to this film (none of the reference's characters is used). */
import type { Design } from "./rig";

/** Sam: "you" in the story, early thirties. Brown curly mop, mustard corduroy jacket over a cream tee, charcoal trousers. */
export const SON: Design = {
  name: "Sam", skin: "#d89a6c", hair: "#3a2420", hairHi: "#6e4636", brow: "#2c1c1a", hairStyle: "curly",
  outfit: "jacket", top: "#e3a63b", top2: "#f3ead8", trim: "#c98b2a", pants: "#3c3d52", shoes: "#f2ede2", sole: "#d2553d",
};
/** Dad: retired aircraft engineer. Bald crown with grey sides, big grey moustache, square glasses, green cardigan over a pale-blue shirt. */
export const DAD: Design = {
  name: "Dad", skin: "#d4936a", hair: "#c9cad3", hairHi: "#f1f1f5", brow: "#c9cad3", hairStyle: "bald",
  outfit: "cardigan", top: "#4f7d5c", top2: "#a9c8e6", trim: "#f1e4c4", pants: "#a07a52", shoes: "#6b3f2c", sole: "#3d2620",
  glasses: true, moustache: "#c9cad3", wrinkles: true,
};
/** Dad thirty years earlier, at the hangar: dark parted hair, dark moustache, orange boiler suit. */
export const DAD_YOUNG: Design = {
  name: "Dad (young)", skin: "#d4936a", hair: "#3b2a25", hairHi: "#6a4a3e", brow: "#2e201c", hairStyle: "parted",
  outfit: "overalls", top: "#e8743b", top2: "#f4efe2", trim: "#2f6fb0", pants: "#e8743b", shoes: "#3d2a24", sole: "#24181a",
  moustache: "#3b2a25",
};
/** Robbie: the little brother, mid-twenties. Rust beanie with a cream band, sandy hair, freckles, purple hoodie. */
export const BRO: Design = {
  name: "Robbie", skin: "#dca276", hair: "#c58a4e", hairHi: "#e3b27a", brow: "#8a5a32", hairStyle: "beanie",
  outfit: "hoodie", top: "#7a5aa6", top2: "#f4efe2", trim: "#5e4486", pants: "#5d6276", shoes: "#2c2f44", sole: "#f2ede2",
  beanie: "#cc5a36", beanie2: "#f1e2c2", freckles: true,
};
