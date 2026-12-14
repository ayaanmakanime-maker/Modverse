/**
 * Official event information for NIRMAAN '27. Every date, rule and reward shown in the reel and written in the
 * caption comes from here. Do not invent figures: there are deliberately no prize amounts.
 */
export const EVENT = {
  name: "NIRMAAN ’27",
  nameDevanagari: "निर्माण",
  year: "’27",
  tagline: "BUILD BEYOND BOUNDARIES",
  type: "National-level AI & Workflow Automation Hackathon",
  organizer: { short: "SPARC", full: "Smart Process Automation & Research Club" },
  institution: { school: "Mukesh Patel School of Technology Management & Engineering", short: "MPSTME", university: "NMIMS", city: "Mumbai" },
  collaborator: "SheBuilds",
  dates: {
    round1: { label: "ROUND 1 — ONLINE QUALIFIER", when: "1–23 JANUARY 2027" },
    deadline: { label: "REGISTRATION DEADLINE", when: "21 JANUARY 2027" },
    results: { label: "ROUND 1 RESULTS", when: "24 JANUARY 2027" },
    finale: { label: "ROUND 2 — ON-CAMPUS GRAND FINALE", when: "30 JANUARY 2027", time: "10:00 AM ONWARDS" },
  },
  team: { size: "1–3 MEMBERS", solo: "SOLO PARTICIPATION ALLOWED", crossCollege: "CROSS-COLLEGE TEAMS ALLOWED", eligibility: "ALL COLLEGES ACROSS INDIA", skill: "ALL SKILL LEVELS WELCOME" },
  rewards: ["CASH PRIZES", "IN-KIND PRIZES", "INTERNSHIP OPPORTUNITIES", "SWAG FROM NOTION & UNSTOP"],
  registrationUrl:
    "https://unstop.com/p/nirmaan-27-mukesh-patel-school-of-technology-management-and-engineering-nmims-mumbai-1844726?lb=L6XnlXkV&utm_medium=Share&utm_source=adityran9600&utm_campaign=Online_coding_challenge",
  whatsapp: "https://chat.whatsapp.com/JUhBayMIVYO00mb2YuXuA7",
  email: "sparc.mpstme@outlook.com",
  partners: {
    platform: "Unstop",
    documentation: "Notion",
    others: ["Dr. Rashel", "I-Foc"],
  },
} as const;

/** Logo files (cut from the supplied poster by scripts/prepare-assets.py; never redrawn). Width/height in px. */
export const LOGOS = {
  // official NMIMS | MPSTME lockup (vector art from MPSTME's brochure) on a white plate: sharp at every size
  nmimsMpstme: { src: "logos/nmims_mpstme_plate.png", w: 1800, h: 328 },
  nmims: { src: "logos/nmims.png", w: 339, h: 128 },
  mpstme: { src: "logos/mpstme.png", w: 636, h: 150 },
  sparc: { src: "logos/sparc_white_hd.png", w: 2578, h: 1655 }, // white treatment (as on the poster), built from the official full-res art
  sparcOfficial: { src: "logos/sparc_official.png", w: 1295, h: 837 }, // official navy/red art, shown on a light plate
  shebuilds: { src: "logos/shebuilds_hd.png", w: 994, h: 607 }, // poster cut-out, upscaled + edge-tightened (no larger official file exists)
  unstop: { src: "logos/unstop_hd.png", w: 1400, h: 557 }, // official vector, reversed as on the poster
  notion: { src: "logos/notion_hd.png", w: 1832, h: 556 }, // official sticker cube + official wordmark in white
  notionNote: { src: "logos/notion_docpartner.png", w: 394, h: 42 },
  drrashel: { src: "logos/drrashel_hd.png", w: 1431, h: 315 }, // poster cut-out, upscaled + edge-tightened
  ifoc: { src: "logos/ifoc_hd.png", w: 1090, h: 335 }, // poster cut-out, upscaled + edge-tightened
} as const;
