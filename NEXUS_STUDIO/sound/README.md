# Sound effects and mix

`audio/sfx.py` places and builds the effects, `audio/sfx_list.json` lists the free Mixkit sounds (downloaded by `audio/fetch_sfx.py`), `audio/mix.py` mixes voice, music and effects: music makes room for the voice, -14 LUFS, true peak below -1 dBTP, 48 kHz stereo, checked in mono.
The roar of the Moon rocket is made by synthesis, because the NASA clip has no sound.
