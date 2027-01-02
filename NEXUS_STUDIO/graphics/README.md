# Graphics: type, colour, interface pieces

Colours: `#08090D` ground, `#E01525` crimson, `#550812` deep red, `#F2F2F2` white, `#8294AA` steel, `#0C1524` navy (in `engine/stage.py`).
Type: Archivo (headlines, numbers) and Inter (labels, captions). Both are in `assets/fonts/` with their open licence.
Headline, label with a pin, source line, progress bar, calendar page, phone feed, chat and chart are functions in `engine/film.py`, `engine/stage.py`, `engine/elements.py` and `engine/episode.py`. They are drawn as vectors at the final size, so text is always sharp.
