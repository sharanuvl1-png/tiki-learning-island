"""Make short voice samples with Kokoro (open-source neural TTS, Apache-2.0) so the
family can pick Tiki's voice. Runs in GitHub Actions (the model downloads from Hugging Face)."""
import subprocess, sys, numpy as np, soundfile as sf
from kokoro import KPipeline

EN = ("Hello! I am Tiki the turtle. Let's learn together! "
      "A is for apple. Can you count to five? One, two, three, four, five. "
      "Great job, superstar! Tap the picture that starts with B.")
HI = "नमस्ते! मैं टिकी हूँ। चलो साथ में सीखें। क से कबूतर। शाबाश!"
VOICES = [  # (file, lang_code, voice, text)
    ("1-us-heart", "a", "af_heart", EN),
    ("2-us-bella", "a", "af_bella", EN),
    ("3-uk-emma", "b", "bf_emma", EN),
    ("4-uk-isabella", "b", "bf_isabella", EN),
    ("5-us-michael", "a", "am_michael", EN),
    ("6-hindi-alpha", "h", "hf_alpha", HI),
]
# Kid-like voices: an adult voice shifted up in pitch and formants with rubberband.
# (file, lang, voice, semitones, formant shift)
KIDS = [
    ("7-kid-girl-a", "a", "af_heart", 4.0),
    ("8-kid-girl-b", "a", "af_bella", 5.0),
    ("9-kid-boy-a", "a", "am_puck", 6.0),
    ("10-kid-boy-b", "a", "am_echo", 7.0),
    ("11-kid-girl-uk", "b", "bf_emma", 4.5),
]
out = sys.argv[1]
pipes = {}
for name, lang, voice, text in VOICES:
    p = pipes.setdefault(lang, KPipeline(lang_code=lang))
    audio = np.concatenate([a for _, _, a in p(text, voice=voice, speed=0.95)])
    sf.write(f"{out}/{name}.wav", audio, 24000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{out}/{name}.wav", "-b:a", "96k", f"{out}/{name}.mp3"], check=True)
    print("made", name)
for name, lang, voice, semi in KIDS:
    p = pipes.setdefault(lang, KPipeline(lang_code=lang))
    audio = np.concatenate([a for _, _, a in p(EN, voice=voice, speed=1.02)])
    sf.write(f"{out}/{name}-raw.wav", audio, 24000)
    # -p: pitch in semitones; --formant off would keep the adult throat, so shift formants too (default rubberband moves them with pitch)
    subprocess.run(["rubberband", "-q", "-p", str(semi), "-c", "6", f"{out}/{name}-raw.wav", f"{out}/{name}.wav"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{out}/{name}.wav", "-b:a", "96k", f"{out}/{name}.mp3"], check=True)
    print("made", name)
