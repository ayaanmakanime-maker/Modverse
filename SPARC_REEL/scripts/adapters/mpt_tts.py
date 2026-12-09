"""Adapter: MoneyPrinterTurbo's own TTS + subtitle services, called as a library.

Run with MoneyPrinterTurbo's interpreter from its checkout (it reads its config.toml):
  repositories/MoneyPrinterTurbo/.venv/bin/python scripts/adapters/mpt_tts.py \
      --voice en-US-AndrewMultilingualNeural-Male --rate 1.0 --text-file t.txt --out take.mp3
Writes <out> (MP3 from Edge TTS via app.services.voice.tts) and <out>.srt
(app.services.voice.create_subtitle, MoneyPrinterTurbo's sentence-level subtitle builder).
"""
import argparse, json, os, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--mpt", default=str(Path(__file__).resolve().parents[2] / "repositories/MoneyPrinterTurbo"))
ap.add_argument("--voice", required=True)
ap.add_argument("--rate", type=float, default=1.0)
ap.add_argument("--text-file", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
text = Path(a.text_file).read_text().strip()
out = str(Path(a.out).resolve())
os.chdir(a.mpt)
sys.path.insert(0, a.mpt)
# The session's HTTPS goes through an agent proxy whose CA lives in a bundle;
# edge_tts builds its SSL context from certifi, so point certifi there (no verification is disabled).
_bundle = os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"
if os.path.exists(_bundle):
    import certifi
    certifi.where = lambda: _bundle
from app.services import voice  # noqa: E402

sub = voice.tts(text=text, voice_name=a.voice, voice_rate=a.rate, voice_file=out)
if sub is None:
    sys.exit("MoneyPrinterTurbo TTS returned nothing")
srt = out + ".srt"
voice.create_subtitle(sub_maker=sub, text=text, subtitle_file=srt)
words = []
for cue in getattr(sub, "cues", []) or []:
    words.append({"text": cue.content, "start": cue.start.total_seconds(), "end": cue.end.total_seconds()})
Path(out + ".words.json").write_text(json.dumps(words, indent=1))
print(json.dumps({"audio": out, "srt": srt, "boundaries": len(words), "duration": voice.get_audio_duration(sub)}))
