# Nirmaan '27 teaser, v3

`teaser3.html` draws every frame, `capture.js` records it, `music_v3.py` builds the soundtrack, `render_v3.sh` does both formats.

Not in git (third-party or large), rebuilt into `assets/v3` and `assets/site`:

| What | Source | Part used |
|---|---|---|
| Sam Altman clip (muted) | Cleo Abram, "Sam Altman Shows Me GPT 5... And What's Next" (Internet Archive item `youtube-hmtuvNfytjM`) | 3:58 to 4:00.2 |
| Dario Amodei clip (muted) | Dwarkesh Podcast, "Dario Amodei" (Feb 2026), video on dwarkesh.com/p/dario-amodei-2 | 1:32:38 to 1:32:40.1 |
| Fonts, SPARC and SheBuilds logos | sparc.nirmaan27.workers.dev | |
| Photo cards, CREATE lettering, music | the edited teaser supplied on 29 Dec (`prep_v3.py`, `music_v3.py`) | |

No reuse licence was found for either podcast clip. Both shows are credited on the last frame.

Order: `node title.js`, `prep_v3.py <edited.mp4>`, `music_v3.py <edited.mp4> assets/v3/audio.wav`, `./render_v3.sh`.
