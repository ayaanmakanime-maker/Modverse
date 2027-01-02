# From the brief to the result

`docs/BRIEF_V2.md` holds the brief word for word. This list says what was done for every point and where it can be seen.

| Point of the brief | What was done | Where |
|---|---|---|
| 1 Opening | The first chapter starts after 12.1 seconds (before: about 20). One title, no repeats. He grips the second hand of a real 3D clock with both hands; the hand pulls against him. Confetti and sparks stop in the air and hang still, then everything runs backwards through the twelve months | S01 to S04b |
| 2 Empty backgrounds | 17 rooms made for the film: clock hall, corridor of months, map room, assembly hall, Moon, cathedral of numbers, server hall, two stadiums, concert stage, vault, globe rooms, launch pad, laboratory, deep space. Haze with light beams that he cuts into, dust in the air, wet floors that mirror him, his true shadows on every surface | all 3D shots |
| 3 Animation | Same character, same clothes, legs kept. The body is led by recorded human movement; hands reach what they touch; standing feet keep their place (measured: 8.4 mm or less in 32 of 37 performances, up to 39 mm where he shifts his weight or takes a step); hoodie, hood and cords are simulated as cloth; breathing, blinking, small eye movements, looks to the thing he talks about. Between the rendered pictures the film draws the true surface of his clothes and hands again for every moment, so movement stays smooth and fast hands blur like in a camera | 37 performances, `engine/acts2.py`; in-between pictures `engine/inbetween.py` |
| 4 Motion graphics | Type stands in the rooms, in front of and behind things; numbers count and settle; he starts, holds, pushes or catches the graphics with his hands; fast pans in four directions, push in, pull out, flash, dip to black and glitch carry the movement over a cut | all chapters |
| 5 Cameras | Orbits, low angles, views over his shoulder, close-ups, moves through windows and out of a screen; focus is pulled between him and the thing; motion blur from the true movement; focal length and height change with the meaning of the line | `engine/acts2.py` (`@camera`) |
| 6 Geopolitics | The Strait of Hormuz and the coast of Caracas as relief models from satellite heights and pictures, with moving ships and flight routes | S05 to S07 |
| 6 Mathematics | A walk along the real landscape of the zeta function; every note is a zero; 17 million lines of proof as falling light | S10, S10b |
| 6 AI network | A wall of messages with depth that arrive, get typed and get likes; he reads over a shoulder and has no comment | S15, S15b |
| 6 Cricket | Floodlit stadium with crowd, a modelled batsman with pads, helmet and a real swing, a six with tracked flight and distance, a catch; marked on the screen as a reconstruction | S18 to S18c |
| 6 India and Europe | Globe from NASA pictures, correct coast lines, routes by sea and air, two billion people as points of light | S17, S20 to S20c |
| 6 Medicine | The measured 3D structure of the drug with its target (PDB 9AX6); survival of two groups of 500 patients as two fields of people | S23, S23b |
| 6 Time | Earth inside a clock: turning, tides, the atomic clock and the vote | S25 |
| 7 Real footage | US Navy film of the blockade, NASA films of the lift-off and of Earth setting behind the Moon, the crew's own photograph, the first picture of Voyager 1 on its way, the champions, the Eurovision winner, a river in India, a runner; always full screen or as part of a room, never as a box on black | S05b to S07, S09, S09b, S13b, S14, S17, S22, S24 |
| 8 Pace | 171.5 seconds (before: 176.7). Something new happens every 2 to 5 seconds. Quiet moments before the proof, the vault, the medicine and the release of the clock. Goa joke kept | whole film |
| 9 Voice and sound | Same voice, every line recorded again with its own mood; new music in ten parts; steps, cloth and touches are heard where they happen; silence before "no human fully understands it" and before the clock is released; -14 LUFS, peak below -1 dBTP | `audio/` |
| 10 Captions | Larger source lines, captions in the middle third, clear of the buttons of Instagram and YouTube; word for word with the voice; red for the one important word | all shots |
| 11 Facts | Every statement checked a second time with another source; invented messages, schematic routes and reconstructions are named on the screen | `docs/SOURCES_AND_LICENCES.md` |
| 12 Ending | "You can have your second back" kept. The clock is released with a pressure wave, fireworks and confetti with real fall and air drag, the year changes from 2026 to 2027, a last close-up, and the last picture runs into the first countdown | S27 to S30 |
| 13 Quality | Rendered from the project at 1080 × 1920, nothing enlarged from the old video; the whole film was looked at after the render, see `docs/QUALITY_V2.md` | |
