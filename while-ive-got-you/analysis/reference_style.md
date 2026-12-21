# Reference analysis: `Afterlife_Mobile.mp4`

The reference is the uploaded `Afterlife_Mobile.mp4`: a different studio's animation of the "Afterlife" poem.
- 720×1280, 24 fps, 2637 frames, 109.89 s, H.264 at about 975 kb/s with AAC audio.

I inspected it in full:
- 1 fps contact sheets (0–55 s and 56–109 s)
- 8 full-resolution stills
- a frame-difference pass over every frame

**None of its footage, characters or audio is reused.** This new film matches its *type* only: format, drawing style, cadence, shot rhythm and storytelling devices. Its characters, story and every drawing are new.

## Measured (verified)

| Trait | Measurement | How |
|---|---|---|
| Format | 9:16 vertical, 24 fps | ffprobe |
| Cadence | **On twos throughout**. 12 of 24 frames change in almost every second, with the camera moves included. A few held seconds show 0–4 changes. | Mean absolute frame difference at 180×320 (more than 0.35 counts as a change), per second, over all 2637 frames |
| Cuts | About 30 hard cuts in 110 s, roughly one every 3–4 s. The shortest is about 1 s; the longest single set-up is about 7 s. There are no dissolves. The only burst is at 27.7–29.6 s, which is falling money, not cuts. | Frame-difference spikes above 18 |
| Outline colour | Very dark navy, about `#0c0c24`. It is the largest single colour in most frames. | Quantised palette count |
| Outline weight | Scales with the drawing: about 3–4 px in wide shots, 6 px in medium shots and 8 px in close-ups (at 720 wide) | Full-resolution stills |
| Palette (example) | Sweater `#cc3c30`/`#d83c30`; skin `#e4a878` with a pink-brown shade; cream clouds `#fcf0cc`; night sky `#181830`→`#302448`→`#483c54`; foliage `#c0d878`/`#90c054`/`#24786c`; curtains `#84303c` | Quantised palette count |

## Observed (from the stills)

**Line and colour**
- Clean, even outlines with round joins.
- Flat fills.
- **One hard-edged cel shade per form**: a darker tone of the fill, cut by a single diagonal or curved edge. Examples are the face's left cheek and the sweater's left side.

**Characters**
- Chibi proportions: about 3.3 heads tall, big round heads, tubular sleeves and small rounded hands with finger lines.
- Eyes: almond shapes with big dark irises, a large white highlight and a small blue reflection dot, under a thick upper lid line with an outer flick.
- Brows are thick rounded bars; the nose is a small angled line.
- Blush is drawn as pink ovals with three hatch strokes.

**Skies and settings**
- Skies are vertical gradients (navy → purple → peach) sprinkled with tiny star dots and a few four-point sparkles.
- Clouds are cream blobs.
- Distant cities are flat silhouettes with no outlines and lit window dots.
- Foliage is overlapping flat discs in two or three greens. The tree trunk is a solid ink silhouette.

**Text and texture**
- Text appears only as hand-lettered props (a ribbon banner). There are no subtitles.
- A faint grain texture covers the frame.

**Motion and staging**
- Motion is simple and limited: blinks, small head tilts, arm gestures, drifting props, slow push-ins and gentle pans.
- There are no camera shakes or 3D moves. Depth comes from overlapping flat layers.
- One small recurring motif drifts through the shots: a blue leaf.
- The opening and closing use a matching close-up.

## How this film follows the type

| Reference trait | In *While I've Got You* |
|---|---|
| Flat vector, thick navy ink, one cel shade | Same rules, applied by the engine (`src/draw/flat.ts`) |
| Chibi cast of 3.3 heads with shiny eyes and hatched blush | A new cast: Sam (the son), Dad, young Dad and Robbie (the little brother). The designs, outfits and colours are all different (see `storyboard/character_sheets`). |
| On twos, camera included | Every scene is evaluated on the 12 Hz grid (`src/scenes/base.ts`) |
| Cut every 3–4 s, hard cuts | 36 shots in 101 s, all hard cuts snapped to the drawing grid |
| Gradient night skies with stars | Dad's sky: an armchair on a cloud. Also the night road. |
| Recurring drifting motif (a leaf) | **A white paper aeroplane**. Dad repaired aeroplanes for 30 years. |
| Hand-lettered text props only | The phone screens, the aisle sign and the calendar, with no on-screen subtitles in the main cut. A separate subtitled version is supplied. |
| Matching bookends | It opens on Dad's empty armchair in his dark front room and ends in a hall lit warm: the bulb from the first line comes on over both brothers |
