/** Believable fictional content for the Nexus interface. One coherent story: Northwind Studio is launching "Atlas". */
export const TEAM = ["Maya Chen", "Leo Park", "Ava Romero", "Sam Okafor", "Noah Patel", "Priya Nair"];

export const TASKS = [
  { title: "Finalise onboarding screens", who: "Leo Park", due: "Thu", tag: "Design", tagColor: "#AC74FF", done: false, prio: 2 },
  { title: "Ship beta to 200 users", who: "Ava Romero", due: "Fri", tag: "Release", tagColor: "#3FB984", done: false, prio: 1 },
  { title: "Draft launch email", who: "Sam Okafor", due: "Fri", tag: "Marketing", tagColor: "#E2A03F", done: false, prio: 2 },
  { title: "Pricing page copy review", who: "Maya Chen", due: "Today", tag: "Web", tagColor: "#4E7BF2", done: true, prio: 3 },
  { title: "Load test checkout API", who: "Noah Patel", due: "Oct 14", tag: "Eng", tagColor: "#E5564B", done: false, prio: 1 },
];

export const MEETINGS = [
  { time: "10:30", title: "Design review", meta: "42 min · 5 people", live: false, done: true },
  { title: "Beta go / no-go", time: "14:00", meta: "30 min · Atlas core", live: true, done: false },
  { title: "Investor update", time: "16:30", meta: "45 min · Maya, Noah", live: false, done: false },
];

export const VELOCITY = [21, 24, 22, 27, 30, 29, 34, 38];
export const WEEKS = ["Aug 18", "25", "Sep 1", "8", "15", "22", "29", "Oct 6"];

export const TRANSCRIPT = [
  { who: "Maya Chen", t: "02:14", text: ["We need the ", { hl: "onboarding flow finalised" }, " before the beta goes out."] },
  { who: "Leo Park", t: "02:31", text: ["I can have the new screens ready by Thursday."] },
  { who: "Ava Romero", t: "03:05", text: ["Then let's ", { hl: "ship the beta to 200 users" }, " on Friday."] },
  { who: "Sam Okafor", t: "03:22", text: ["I'll ", { hl: "draft the launch email" }, " for Friday morning."] },
] as const;

export const ACTIONS = [
  { title: "Finalise onboarding screens", who: "Leo Park", due: "Thu, Oct 9" },
  { title: "Ship beta to 200 users", who: "Ava Romero", due: "Fri, Oct 10" },
  { title: "Draft launch email", who: "Sam Okafor", due: "Fri, Oct 10" },
];

/** Raw event export (deterministic pseudo data). */
export const RAW_ROWS = Array.from({ length: 13 }, (_, r) => {
  const s = (n: number) => {
    const x = Math.sin((r + 1) * 12.9898 + n * 78.233) * 43758.5453;
    return x - Math.floor(x);
  };
  return [
    `2025-09-${String(8 + Math.floor(r / 2)).padStart(2, "0")}`,
    `acct_${(4810 + r * 37).toString(16)}`,
    ["trial", "team", "business", "trial", "team"][r % 5],
    String(Math.floor(3 + s(1) * 40)),
    (s(2) * 9.9).toFixed(2),
    String(Math.floor(120 + s(3) * 880)),
  ];
});
export const RAW_HEAD = ["date", "account", "plan", "seats", "sessions/d", "events"];
