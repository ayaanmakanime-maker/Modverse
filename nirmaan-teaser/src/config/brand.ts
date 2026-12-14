/**
 * Brand: every piece of on-screen text, the logo files and the final-layout positions. Edit here only.
 * NIRMAAN ’27 is the hero; SPARC is the organiser; NMIMS | MPSTME the institution; SheBuilds the collaborator.
 */
export const TEXT = {
  teaser: ["SOMETHING BIG", "IS COMING."],
  presents: "SPARC PRESENTS",
  titleTick: "’27", // set beside the original Devanagari title artwork
  nameEn: "NIRMAAN ’27",
  tagline: "BUILD BEYOND BOUNDARIES",
  coming: "COMING THIS",
  month: "JANUARY",
  year: "2027",
} as const;

/** The poster's original metallic title, cut out by scripts/prepare-assets.py (never redrawn). */
export const TITLE_ART = { src: "title/nirmaan_title_original.png", mask: "title/nirmaan_title_mask.png", w: 1965, h: 665 };

/** Logo files (public/) and their pixel sizes; only ever scaled uniformly. */
export const LOGOS = {
  nmimsMpstme: { src: "logos/nmims_mpstme_plate.png", w: 1800, h: 328 }, // official vector lockup on a white plate
  sparc: { src: "logos/sparc_white_hd.png", w: 2578, h: 1655 }, // official art, white treatment as on the poster
  shebuilds: { src: "logos/shebuilds_hd.png", w: 994, h: 607 },
  unstop: { src: "logos/unstop_hd.png", w: 1400, h: 557 },
  notion: { src: "logos/notion_hd.png", w: 1832, h: 556 },
  drrashel: { src: "logos/drrashel_hd.png", w: 1431, h: 315 },
  ifoc: { src: "logos/ifoc_hd.png", w: 1090, h: 335 },
} as const;
export type LogoId = keyof typeof LOGOS;

/** Final poster layout (px, 1080 x 1920). */
export const LAYOUT = {
  institution: { top: 212, height: 86 },
  organiser: { top: 330, height: 96 }, // SPARC × SheBuilds
  title: { width: 680, revealTop: 845, top: 500 }, // title art width; top of the art during the reveal and on the poster
  partners: { top: 1410, height: 50, gap: 46 },
  announce: { top: 944 },
} as const;
