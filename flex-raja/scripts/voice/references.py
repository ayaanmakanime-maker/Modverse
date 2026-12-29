"""Build one synthetic reference voice per character.
Source: Kokoro-82M Hindi voices (Apache 2.0). Pitch, pitch range, vocal-tract size and speed are changed in Praat, so every
character has a voice of their own. No recording of a real person is used anywhere in this pipeline.
usage: ../Nexus-Commercial/.venv/bin/python scripts/voice/references.py raw   (needs kokoro)
       .venv/bin/python scripts/voice/references.py shape                       (needs praat-parselmouth)"""
import sys, os, numpy as np, soundfile as sf
R = os.path.join(os.path.dirname(__file__), "../../audio/refs")
TEXT = {
 "raghu": ("hm_omega", 1.06, "अरे भाई साहब, ज़रा इधर देखो! हाँ, बस ऐसे ही। दूल्हा थोड़ा हँसे, दुल्हन थोड़ा रोए, और फूफा जी, आप फ़्रेम से बाहर निकलिए! क्या बात है, एकदम हीरो लग रहे हो।"),
 "aai": ("hf_beta", 0.84, "रुक ज़रा। पहले पान ख़त्म करने दे। इतनी जल्दी किस बात की है तुझे? तीस साल से प्रेस चला रही हूँ, मुझे मत सिखा कि स्याही कितनी देर में सूखती है।"),
 "bhau": ("hm_psi", 0.92, "भाइयों और बहनों! मेरे प्यारे नागरिकों! आज मेरा दिल बहुत भारी है। लेकिन मैं आपको वचन देता हूँ, जब तक मैं हूँ, आपका एक भी रुपया कहीं नहीं जाएगा!"),
}
SHAPE = {  # formant shift, new pitch median (Hz), pitch range factor, duration factor
 "raghu": (1.05, 168, 1.55, 0.97), "raghu_low": (1.04, 142, 1.15, 1.04), "raghu_high": (1.12, 235, 1.9, 0.95), "raghu_nose": (1.10, 190, 1.7, 0.95), "aai": (0.93, 172, 1.25, 1.06), "bhau": (0.90, 122, 1.6, 1.03),
}
if sys.argv[1] == "raw":
    import warnings; warnings.filterwarnings("ignore")
    from kokoro import KPipeline
    p = KPipeline(lang_code="h", repo_id="hexgrad/Kokoro-82M")
    for k, (v, s, t) in TEXT.items():
        a = np.concatenate([np.asarray(r.audio) for r in p(t, voice=v, speed=s)])
        sf.write(f"{R}/{k}_raw.wav", a, 24000); print(k, round(len(a)/24000, 2))
else:
    import parselmouth
    from parselmouth.praat import call
    for k, (f, med, rng, dur) in SHAPE.items():
        s = parselmouth.Sound(f"{R}/{k.split('_')[0]}_raw.wav")
        o = call(s, "Change gender", 75, 500, f, med, rng, dur)
        x = o.values[0]; x = x / np.abs(x).max() * 0.8
        sf.write(f"{R}/{k}.wav", x, int(o.sampling_frequency)); print(k, round(len(x)/o.sampling_frequency, 2))
