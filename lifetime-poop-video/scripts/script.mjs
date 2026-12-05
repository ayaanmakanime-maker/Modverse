// The whole film as data: cast (Kokoro voices + processing), every narration and dialogue
// line, the pauses between them, and named "beats" (visual events). Beats are resolved to
// exact times from the generated speech, then drive BOTH the animation (src/scenes/*) and the
// sound effects (audio/build_audio.py), so every effect lands on the frame of its visual event.
//
// Text markup: {Shown|spoken} shows "Shown" in subtitles and speaks "spoken".
// Line fields: who, text, gap (silence before, s), pan (-1..1, dialogue only), punch (subtitle pop).
// Beat syntax: "<line>.start|end[+/-s]", "<line>.w:<word>[+/-s]" (word onset), "<n>" (scene s),
//              "@end[-s]" (scene end), "<beat>[+/-s]" (another beat).

export const CAST = {
  narrator: { voice: "bm_george", speed: 1.3, label: null, color: "#FFFFFF" },
  bob: { voice: "am_puck", speed: 1.14, label: "BOB", color: "#4FC3F7" },
  oldbob: { voice: "am_puck", speed: 1.0, pitch: -2.5, vibrato: true, label: "BOB (AGE 80)", color: "#4FC3F7" },
  prof: { voice: "bm_fable", speed: 1.24, pitch: 1.5, label: "PROF. POOPSTEIN", color: "#B39DDB" },
  manager: { voice: "am_fenrir", speed: 1.3, pitch: 4, label: "FACTORY MANAGER", color: "#FFB74D" },
  worker: { voice: "am_eric", speed: 1.32, pitch: 6, label: "WORKER", color: "#FFD54F" },
  salesman: { voice: "am_michael", speed: 1.2, label: "CAR SALESMAN", color: "#90CAF9" },
  neighbour: { voice: "af_sarah", speed: 1.15, label: "NEIGHBOUR", color: "#F48FB1" },
  lifeguard: { voice: "bf_emma", speed: 1.0, label: "LIFEGUARD", color: "#EF5350" },
};

export const SCENES = [
  {
    id: "hook", room: "outdoor", lead: 0.3, tail: 1.8,
    lines: [
      { id: "h1", who: "narrator", text: "You'll work hard, chase your dreams and try to leave behind a meaningful legacy." },
      { id: "h2", who: "narrator", gap: 0.3, text: "Unfortunately, your body has already chosen it for you." },
      { id: "h3", who: "narrator", gap: 2.0, punch: true, text: "Approximately {4 tonnes|four tonnes} of poop." },
    ],
    beats: {
      carGlint: "h1.w:dreams", freeze: "h2.end+0.15", fall: "freeze+0.5", land: "fall+0.5",
      turn: "land+0.45", zoom: "h3.start-0.35", title: "h3.end+0.2",
    },
  },
  {
    id: "factory", room: "factory", lead: 0.9, tail: 1.2,
    lines: [
      { id: "f1", who: "narrator", text: "Your body is a biological factory, running {24/7.|twenty-four seven.}" },
      { id: "f2", who: "narrator", gap: 0.3, text: "And its waste management department never goes on vacation." },
      { id: "f3", who: "manager", gap: 0.45, pan: 0.25, text: "Sir! We're operating at maximum capacity!" },
      { id: "f4", who: "worker", gap: 0.2, pan: -0.35, punch: true, text: "He just ordered another burger!" },
    ],
    beats: { enter: "0.15", inside: "1.0", vacation: "f2.w:vacation", workerRun: "f4.start-0.5", burger: "f4.end+0.05", alarm: "f4.end+0.25" },
  },
  {
    id: "lab", room: "lab", lead: 0.6, tail: 0.9,
    lines: [
      { id: "d1", who: "narrator", text: "An adult produces roughly {128 grams|one hundred and twenty-eight grams} of poop and {1.4 litres|one point four litres} of urine a day." },
      { id: "d2", who: "narrator", gap: 0.4, text: "Individually? Not very impressive." },
      { id: "d3", who: "narrator", gap: 0.5, text: "But mathematics is about to make this extremely uncomfortable." },
      { id: "d4", who: "prof", gap: 0.45, pan: 0.3, punch: true, text: "Prepare yourself." },
    ],
    beats: {
      profIn: "0.0", drop: "d1.w:grams-0.55", plop: "drop+0.4", scale: "plop+0.2", pour: "d1.w:litres-0.6", full: "pour+1.3",
      shrug: "d2.start+0.2", calc: "d3.w:mathematics-0.15", calcLand: "calc+0.45", symbols: "calcLand+0.05", goggles: "d4.start-0.35",
    },
  },
  {
    id: "lifetime", room: "warehouse", lead: 0.4, tail: 1.6,
    lines: [
      { id: "p1", who: "narrator", text: "Over an {80-year|eighty-year} lifespan, that adds up to roughly {3,738 kilograms|three thousand seven hundred and thirty-eight kilograms} of poop." },
      { id: "p2", who: "narrator", gap: 0.8, text: "Almost {4 metric tonnes.|four metric tonnes.}" },
      { id: "p3", who: "narrator", gap: 0.3, punch: true, text: "And nobody puts this achievement on {LinkedIn.|Linked In.}" },
    ],
    beats: {
      eq1: "0.2", eq2: "p1.w:lifespan", age1: "p1.start+0.2", age2: "p1.w:adds", age3: "p1.w:roughly",
      zoom1: "p1.w:lifespan", zoom2: "p1.w:roughly", zoom3: "p1.w:3,738", eq3: "p1.w:3,738",
      total: "p1.end-0.15", eq4: "p2.start", award: "p3.start+0.2", linkedin: "p3.w:LinkedIn.",
    },
  },
  {
    id: "suvs", room: "outdoor", lead: 0.5, tail: 1.8,
    lines: [
      { id: "v1", who: "narrator", text: "That weighs about as much as two large {SUVs.|S U Vees.}" },
      { id: "v2", who: "salesman", gap: 1.1, pan: 0.35, text: "Would you like to trade in your previous vehicle?" },
      { id: "v3", who: "bob", gap: 0.3, pan: -0.3, punch: true, text: "I have something better." },
    ],
    beats: { car1: "0.2", car2: "car1+0.55", pile: "v1.w:weighs", balance: "v1.end+0.2", salesIn: "v2.start-0.9", walkAway: "v3.end+0.35", rimshot: "walkAway+0.9" },
  },
  {
    id: "burgers", room: "outdoor", lead: 0.4, tail: 2.1,
    lines: [
      { id: "b1", who: "narrator", text: "Or {75|seventy-five} {50-kilogram|fifty-kilogram} cement sacks. Or nearly {25,000|twenty-five thousand} hamburgers." },
      { id: "b2", who: "narrator", gap: 0.7, punch: true, text: "Your body has spent decades running a restaurant in reverse." },
    ],
    beats: {
      sacks: "0.1", lift: "b1.w:cement", fall: "lift+0.9", burgers: "b1.w:nearly-0.35", zoomOut: "b1.w:hamburgers.",
      restaurant: "b2.start-0.2", customers: "b2.w:restaurant", run: "b2.end+0.15", bankrupt: "run+1.1",
    },
  },
  {
    id: "liquid", room: "factory", lead: 0.3, tail: 1.1,
    lines: [
      { id: "l1", who: "narrator", text: "But wait. That's just the solid waste department." },
      { id: "l2", who: "narrator", gap: 0.45, text: "There's also a liquid division." },
      { id: "l3", who: "manager", gap: 0.4, pan: 0.2, text: "Activate the liquid production department!" },
      { id: "l4", who: "narrator", gap: 0.5, text: "At {1.4 litres|one point four litres} a day for {80 years,|eighty years,} that's {40,880 litres|forty thousand eight hundred and eighty litres} of urine." },
      { id: "l5", who: "narrator", gap: 0.5, text: "You're not a person anymore." },
      { id: "l6", who: "narrator", gap: 0.25, punch: true, text: "You're a municipal water supplier." },
    ],
    beats: {
      wait: "l1.w:wait.", dive: "l1.end-0.3", facility: "l2.start-0.1", button: "l3.end-0.2", fill: "l4.start",
      rise: "l4.w:80", reveal: "l4.w:40,880", shake: "l5.start-0.2", sign: "l6.start",
    },
  },
  {
    id: "tankers", room: "outdoor", lead: 0.35, tail: 1.25,
    lines: [
      { id: "t1", who: "narrator", text: "That's more than four tanker loads, {273|two hundred and seventy-three} bathtubs, or over {81,000|eighty-one thousand} half-litre bottles." },
      { id: "t2", who: "neighbour", gap: 0.6, pan: 0.35, text: "Bob, why are there five tanker trucks outside your house?" },
      { id: "t3", who: "bob", gap: 0.3, pan: -0.3, text: "Lifetime achievement." },
      { id: "t4", who: "neighbour", gap: 0.55, pan: 0.35, punch: true, text: "I'm moving." },
    ],
    beats: {
      truck1: "0.25", truck5: "t1.w:tanker", tubs: "t1.w:273-0.25", bottles: "t1.w:or-0.15", street: "t1.end+0.2",
      sale: "t4.end+0.2",
    },
  },
  {
    id: "pool", room: "outdoor", lead: 0.3, tail: 1.4,
    lines: [
      { id: "o1", who: "narrator", text: "It fills a swimming pool {8 metres|eight metres} long, {5 metres|five metres} wide and about {1 metre|one metre} deep." },
      { id: "o2", who: "narrator", gap: 0.6, text: "The worst swimming pool in human history." },
      { id: "o3", who: "lifeguard", gap: 1.8, pan: 0.4, punch: true, text: "Absolutely not." },
      { id: "o4", who: "narrator", gap: 0.4, text: "Please do not attempt this." },
    ],
    beats: {
      len: "o1.w:8", wid: "o1.w:5", dep: "o1.w:1", fill: "o1.w:1+0.5", bob: "o2.start-0.2", notice: "o2.end+0.2",
      horror: "notice+0.5", run: "horror+0.9", warning: "o4.start",
    },
  },
  {
    id: "science", room: "soft", lead: 0.4, tail: 0.7,
    lines: [
      { id: "c1", who: "narrator", text: "Behind the silly numbers is a remarkable system." },
      { id: "c2", who: "narrator", gap: 0.35, text: "Your gut breaks down food and absorbs nutrients and water." },
      { id: "c3", who: "narrator", gap: 0.25, text: "What remains is water, bacteria, undigested material and substances your body releases." },
      { id: "c4", who: "narrator", gap: 0.45, text: "Your kidneys filter your blood, balance water and salts, and remove waste like urea." },
      { id: "c5", who: "narrator", gap: 0.35, text: "Without them, your internal environment would quickly fall apart." },
    ],
    beats: {
      food: "c2.start", nutrients: "c2.w:nutrients", water: "c2.w:water", bacteria: "c3.w:bacteria",
      kidney: "c4.start-0.3", filter: "c4.w:filter", reabsorb: "c4.w:balance", urea: "c4.w:urea", wide: "c5.start",
    },
  },
  {
    id: "sewer", room: "outdoor", lead: 0.35, tail: 1.0,
    lines: [
      { id: "w1", who: "narrator", text: "Fortunately, sanitation stops your lifetime production becoming your neighbour's lifelong problem." },
      { id: "w2", who: "narrator", gap: 0.35, text: "Treatment plants remove contaminants, while microorganisms break down organic waste." },
      { id: "w3", who: "narrator", gap: 0.25, text: "Some even turn sludge into usable energy." },
      { id: "w4", who: "prof", gap: 0.4, pan: 0.3, text: "Technically, you could help generate electricity." },
      { id: "w5", who: "bob", gap: 0.3, pan: -0.3, text: "So I am a renewable energy source?" },
      { id: "w6", who: "prof", gap: 0.35, pan: 0.3, punch: true, text: "Let's not get carried away." },
    ],
    beats: {
      flush: "0.25", pipe: "flush+1.0", plant: "w1.end-0.05", screen: "w2.w:remove", microbes: "w2.w:microorganisms",
      uv: "w2.end", digester: "w3.w:sludge", power: "w3.w:energy.", rimshot: "w6.end+0.15",
    },
  },
  {
    id: "finale", room: "outdoor", lead: 0.4, tail: 3.3,
    lines: [
      { id: "e1", who: "narrator", text: "So: {3.74 tonnes|three point seven four tonnes} of poop, and {40,880 litres|forty thousand eight hundred and eighty litres} of pee." },
      { id: "e2", who: "narrator", gap: 0.7, text: "You may never become a billionaire." },
      { id: "e3", who: "narrator", gap: 0.2, text: "You may never win an Olympic medal." },
      { id: "e4", who: "narrator", gap: 0.3, text: "But inside you is a production system that has never taken a single day off." },
      { id: "e5", who: "oldbob", gap: 0.5, pan: -0.1, text: "I've made my contribution to society." },
      { id: "e6", who: "narrator", gap: 0.6, text: "Humanity." },
      { id: "e7", who: "narrator", gap: 0.35, punch: true, text: "Truly an incredible species." },
    ],
    beats: {
      poop: "e1.w:3.74", pee: "e1.w:40,880", statue: "e2.start", rays: "e4.start", salute: "e4.w:never", fireworks: "e4.end-0.6",
      tear: "e5.start-0.2", subscribe: "e7.end+0.3", flush: "@end-1.6",
    },
  },
];
