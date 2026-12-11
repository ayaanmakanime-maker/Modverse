# ClipFarm x Dune: Awakening — Wave 2 clips (Dec 11 – Dec 31)

Rendered with `python -m clipper.dune render --set wave2` from `clips.json` (videos land in `output/`, not in git).
Footage is **only** from the brief's ClipFarm "GAME" Dropbox folder (official Funcom videos), as Wave 2 requires.
No film footage is used. Nothing here has been posted or submitted.

| Clip | Source file (GAME folder) | Length | On-screen hook | Opens on |
|---|---|---|---|---|
| `w2_01_sandworm` | 7-min console gameplay, 1:52–2:01, 2:32–2:54, 6:31–6:44 | 44.1 s | One Wrong Move and the Sandworm Finds You | the worm bursting out of the sand |
| `w2_02_storm_thopter` | 7-min console gameplay, 3:31–3:43, 5:14–5:28, 6:16–6:29 | 37.4 s | The Sandstorm Is Coming… Get to Your Ornithopter | the storm wall rolling in |
| `w2_03_shield_combat` | Sandbox Combat video, 0:07–0:17, 1:25–1:50, 2:29–2:41 | 47.9 s | Bullets Can't Break This Shield… A Slow Blade Can | a desert firefight |

## Layout and sound
- 1080x1920, 30 fps, -14 LUFS. Same layout as Wave 1: the whole game screen full width and uncropped,
  the label, a short topic chip and the hook above it, subtitles below.
- Audio is the official video's own score and narration. No extra music (it would clash with the score).
- Subtitles are the official narrator's words only. Two words were checked with two separate recognisers:
  - "Dune" in "Combat in Dune Awakening": the first pass heard "June". Both models hear "Dune" when given
    the game's vocabulary, so it was corrected.
  - "kindjals": the models disagree, so it's left out of the subtitles.
- The sandworm clip starts its last part just after "Though in Dune", because the recognisers disagreed on that word.

## Before you post (from the Wave 2 brief)
- Captions are in `captions/<clip>_<platform>.txt` and pass `python -m clipper.dune check FILE --platform P
  --campaign campaigns/dune_awakening_wave2.json`. **From Dec 16 to Dec 31 add #DunePartThree.**
- Never say "free to play"/"free to try"; no links; no film spoilers; the offer stays in the caption, never in the opening.
- Likes visible; keep each post up 30 days; 50%+ of viewers from US/UK/CA/AU; at least 0.50% engagement.
- Submit the post link on Whop, then send video demographics when the clip reaches the minimum payout.
- Don't repost the same clip, hook and caption (spam rule). Never on the TJR Vault, The Cut or Lauren pages.
