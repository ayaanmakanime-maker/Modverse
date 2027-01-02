# Environment: the archive of time

The world around NEXUS is real 3D space, drawn by code in metres. Nothing here is a flat background.

| Part | Code |
| --- | --- |
| dark archive with the twelve month panels | `engine/ch6.py` (`where`, `lit_at`, `tiles`) |
| giant clock, glass panels, hanging screens, confetti, solid letters | `engine/elements.py` |
| space, lens, depth of field, reflections on the floor, dust, light beams, glass | `engine/stage.py` |
| Earth, Moon, terrain relief, ships, spacecraft | `engine/mesh.py`, `engine/ch1.py`, `engine/ch2.py`, `engine/ch5.py` |
| map data and satellite pictures | `assets/geo/`, made by `scripts/geo.py` and `scripts/geo_lights.py` |
| lights on NEXUS | `engine/nexus_render.py` (`RIG`: portrait, film, clock, walk, table, moon, quiet, phone, day, close) |
