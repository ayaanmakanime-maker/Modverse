# Research notes

What was actually consulted, and what was taken from it. **No reference video was watched**: the search tool returns pages of text, so nothing here claims to be a frame-by-frame study of anybody's edit. Only general techniques were used; no sequence, frame or design was copied.

| Topic | Read | Used in this film |
|---|---|---|
| Match cuts | schoolofmotion.com/tutorials/match-cuts | Every circle (planet, dial, eye, eclipse) sits on the same centre and has the same radius, so the eye never has to search after a cut. |
| Cut-out / mask transitions | higgsfield.ai blog on automated mask transitions | The next world is visible through the shape (letters, ring, torn paper) a few frames before the old one has gone. |
| Live action to drawing | pluralsight.com, "Transitioning from live-action footage to cell-shaded drawings" | Comic and cel versions are redrawn from the same rendered frame, not from different artwork. |
| Halftone | borisfx.com, "Create an After Effects halftone" | Dot size follows tone; colour plate slightly out of register with the ink plate. |
| Title pacing | creativebloq.com, lafilm.edu, artofthetitle.com | One word per accent; the largest word gets the longest hold. |
| Trailer sound | violetrecording.com, ableton.com, krotosaudio.com, morphic.com | Hits are built from transient, body and sub; the bed ducks just before a blow; silence comes before the biggest one. |

## The song
"ALL CAPS" was not supplied, so it was neither downloaded nor rebuilt. The only tempo figure found (94 BPM, on an AI-generated listing page) could not be verified, so the film uses a **provisional grid of 100 BPM** that is labelled as such in `data/beat_map.json`. `src/beats.py` replaces it with a real analysis as soon as the audio file is there.
