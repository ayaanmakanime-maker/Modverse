// Narration script. Each scene is a list of sentences; each sentence is synthesised
// separately (good prosody, controllable pauses) with Kokoro TTS.
//
// Markup: {Shown|spoken words} shows "Shown" in the subtitles while the narrator
// says "spoken words" (e.g. {Δt|delta t}). Timing spans all the spoken words.

export const VOICE = "am_michael"; // deep, calm US male; one of Kokoro's top-graded voices

export const SCENES = [
  {
    id: "hook",
    leadIn: 0.9,
    tail: 1.5, // hold the title reveal
    sentences: [
      "What if you travelled into space for just one year, returned to Earth, and discovered that ten years had passed?",
      "This isn't science fiction.",
      "It's a real consequence of Einstein's theory of relativity.",
    ],
  },
  {
    id: "relative",
    leadIn: 0.5,
    tail: 1.1,
    sentences: [
      "Before Einstein, scientists believed that time flowed at the same rate everywhere.",
      "But special relativity revealed something extraordinary: observers moving relative to each other can measure different amounts of elapsed time.",
    ],
  },
  {
    id: "lightclock",
    leadIn: 0.5,
    tail: 1.6, // let the derivation land
    sentences: [
      "Imagine a clock made from two mirrors, with a photon bouncing between them.",
      "When the clock moves past an observer, the photon appears to travel along a longer, diagonal path.",
      "Since the speed of light remains constant, each tick takes longer from that observer's perspective.",
    ],
  },
  {
    id: "math",
    leadIn: 0.5,
    tail: 2.0,
    sentences: [
      "{Δt|Delta t} is the observer's time, {Δτ|delta tau} the moving clock's proper time.",
      "As velocity approaches the speed of light, the denominator becomes smaller, increasing the difference between the two measured times.",
    ],
  },
  {
    id: "gravity",
    leadIn: 0.5,
    tail: 3.4, // on-screen caveat for the Schwarzschild equation
    sentences: [
      "But speed isn't the only thing that affects time.",
      "Gravity does too.",
      "Near a massive object, clocks can tick more slowly compared with clocks farther away.",
      "Near a black hole, this difference can become enormous.",
    ],
  },
  {
    id: "gps",
    leadIn: 0.5,
    tail: 1.6,
    sentences: [
      "Time dilation isn't just theoretical.",
      "{GPS|G P S} satellites experience both gravitational and velocity-based time dilation.",
      "Without relativistic corrections, {GPS|G P S} navigation would accumulate significant positioning errors.",
    ],
  },
  {
    id: "ending",
    leadIn: 0.6,
    tail: 3.8, // final title card
    sentences: [
      "Time is not a universal clock ticking identically for everyone.",
      "It is woven into the fabric of spacetime.",
      "And depending on how fast you travel, or where you exist in the universe, your journey through time can be completely different.",
    ],
  },
];
