# Nexus — brand guidelines

Nexus is fictional. Every element below was made for this project. No existing logo or brand was copied.

## 1. Idea

**Many threads become one clear path.** Two upright pillars stand for two separate streams of work, such as two tools or two teams. A single diagonal bridge joins them. The pillars sit at different heights, so the diagonal reads as forward motion, rising from left to right. The letterform is a lowercase-leaning **N**. Read abstractly, it is a connector.

## 2. Symbol

| Property | Value |
|---|---|
| Grid | 100 × 100 units |
| Stroke | 20 units, fully rounded (stadium) ends |
| Left pillar | x 27, y 40 → 79 |
| Right pillar | x 73, y 21 → 60 |
| Diagonal | (27, 40) → (73, 60) |
| Knockout gap | 3.2 units each side, cut in the background colour |
| Overlap order | left pillar, then diagonal, then right pillar (front) |

- **Colour:** pillars are pearl (white → #CDB8FF vertical gradient). The diagonal is violet (#AC74FF → #7638E8). On light backgrounds use the ink version, with pillars #2B1A4A → #170E2A and the same diagonal.
- **3D version:** bevelled extrusion with depth = 0.42 × stroke, pillowed bevel (thickness 0.7 × depth), layered in z by part. Materials: pearl clearcoat (metalness 0.2, roughness 0.28) and violet (metalness 0.35, emissive #4A1CA8). Source: `src/projects/nexus/brand/NexusSymbol3D.tsx`.
- **Clear space:** at least 0.5 × the symbol height on every side.
- **Minimum size:** 16 px (UI), 24 px (video).

Files: `assets/branding/nexus-symbol.svg` (dark), `nexus-symbol-light.svg`, `nexus-symbol-mono-white.svg`, `nexus-symbol-mono-ink.svg`. All are generated from the React source by `npx tsx cli/tools/export-brand.tsx`.

## 3. Wordmark and lockup

- **Wordmark:** "Nexus" set in Manrope 620, tracking −0.045em, sentence case. The heavy weight and tight tracking match the visual mass of the symbol. Files: `nexus-wordmark.svg` and `nexus-wordmark-ink.svg` (live text; outline it for print).
- **Horizontal lockup:** symbol height = 1.3 × wordmark size. The gap is 0.26 × wordmark size. The wordmark is optically centred on the symbol, shifted up by 0.06 em.
- **End card:** the symbol is 3D at about 200 px, the wordmark 152 px, and the tagline sits 150 px below the lockup centre.

## 4. Colour

| Token | Hex | Use |
|---|---|---|
| Near Black | #08070C | Primary background, the "night" world |
| Deep Violet | #211035 | Depth, gradients, UI surfaces |
| Nexus Violet | #7638E8 | Primary accent, the diagonal, active UI states |
| Soft Violet | #AC74FF | Light, highlights, threads, serif emphasis |
| Lavender | #EEE5FF | Text on dark, the "day" lab world |
| White | #FFFFFF | Specular highlights, pure type |
| Ember (support) | #B8472A | Warm counter-light only. Never used for UI or type. |

The ember comes from the reference's warm counter-light. It always stays behind or below the subject, at low opacity.

## 5. Typography

| Role | Face | Setting |
|---|---|---|
| Statements | Manrope Light 300 | −0.045em above 60 px, line-height 1 |
| Emphasis | Instrument Serif Italic | Only the word that carries the meaning ("hard.", "clarity.", "matters.") |
| Interface | Inter Variable | 13–24 px, −0.01em |
| Data | JetBrains Mono | Tabular figures, CSV and timestamps |

Use one emphasis word per line at most. Never set a whole sentence in the serif.

## 6. Motion

- Words arrive from blur to focus on the frame they are spoken (expo-out, 14–22 frames, no bounce).
- Exits track out: the letter spacing opens while the words defocus.
- The camera is always motivated: a push toward what matters next, or a truck with directional motion blur.
- Light carries the meaning. Scattered light means the problem; one source means Nexus.

## 7. Voice

Calm, confident and brief. Nexus never shouts and never uses exclamation marks. The narration voice is `voices/cinematic-baritone.json`.

## 8. Don'ts

Don't recolour the diagonal, rotate the symbol, add drop shadows to the flat logo, outline the wordmark in video, place the symbol on busy imagery without a scrim, or use the ember as a brand colour.
