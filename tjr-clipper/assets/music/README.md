# Background music

The clips use mood-matched CC0 tracks from OpenGameArt.org (public domain dedication: free for
commercial use, no credit or licence fee needed). `tracks.json` lists each one with its source
page, author, checksum and where its groove starts.

    python assets/music/fetch_music.py      # downloads them into chill/ hype/ tense/ inspiring/

The pipeline picks the mood from what TJR says in the clip:
- tense: losses, liquidations, risky trades
- hype: wins and big moves
- inspiring: discipline and mindset
- chill: stories, lifestyle, everything else

It rotates tracks within a mood so consecutive Reels don't all sound the same. The music comes in
after a cold-open teaser, sits about 10 dB under his voice, and ducks further whenever he speaks.

To use your own tracks, drop them into a mood folder (or set "music_track" in config.json).
Only use music you're licensed to post on Instagram, and never AI-generated music: the TJR
campaign bans AI-generated content.
