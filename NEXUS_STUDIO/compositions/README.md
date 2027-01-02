# Compositions

Every scene is one function with `@shot("name", from, to)`. Film 001 has 52 of them in `engine/ch0.py` to `engine/ch6.py`; `docs/STORYBOARD.md` lists them all with time, picture and camera.
`engine/make.py` renders and joins them, `engine/join.py` adds captions. Other episodes use the scene library in `engine/episode.py`.
