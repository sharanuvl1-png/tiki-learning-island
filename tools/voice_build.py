"""Record every line Tiki says with Kokoro (natural neural TTS, Apache-2.0).

voice/lines.json lists the lines ("en|text" or "hi|text"). Each line is split into sentences
exactly like index.html does, and each sentence becomes voice/<lang>/<hash>.mp3 (FNV-1a hash,
same as vkey() in index.html). Clips that already exist are kept, so only new lines are recorded.
voice/index.json tells the app which clips exist.
"""
import json, os, re, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from kokoro import KPipeline

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
VOICE = {"en": ("a", "af_heart"), "hi": ("h", "hf_alpha")}
SPEED = 0.95

def norm(t): return re.sub(r"\s+", " ", t).strip()
def split(t): return [x for x in re.split(r"(?<=[.!?])\s+", norm(t)) if x]
def key(t):
    h = 2166136261
    for ch in t:
        h ^= ord(ch); h = (h * 16777619) & 0xFFFFFFFF
    d = "0123456789abcdefghijklmnopqrstuvwxyz"; s = ""
    while True:
        h, r = divmod(h, 36); s = d[r] + s
        if not h: return s

# Spellings that Kokoro's dictionary knows. "ay", "ee", "jee" and "ar" are not in it and came out wrong ("ay" sounded like "I").
NAMES = dict(A="eh", B="bee", C="see", D="dee", E="e", F="eff", G="gee", H="aitch", I="eye", J="jay", K="kay", L="ell",
             M="em", N="en", O="oh", P="pee", Q="cue", R="are", S="ess", T="tee", U="you", V="vee", W="double you", X="ex", Y="why", Z="zee")

def speakable(t):
    """What Kokoro reads. The file name still comes from the original text."""
    # spelled words: "S U N" -> "ess, you, en"
    t = re.sub(r"\b([A-Z])(?: ([A-Z]))+\b", lambda m: ", ".join(NAMES[c] for c in m.group(0).split()), t)
    # a lone capital letter used as a letter name ("B for ball", "Find the letter X.", "A.")
    t = re.sub(r"\b([B-HJ-Z])\b", lambda m: NAMES[m.group(1)], t)
    t = re.sub(r"\bA\b(?=\s*(?:[.,!?:]|for\b|is\b|$))", "eh", t)
    t = re.sub(r"\b(letter|big|small|capital|Letter|Big|Small|Capital) A\b", r"\1 eh", t)
    # SHOUTED words read as words
    t = re.sub(r"\b[A-Z]{2,}\b", lambda m: m.group(0).lower(), t)
    return t

lines = json.load(open(f"{ROOT}/voice/lines.json", encoding="utf8"))
todo = {"en": {}, "hi": {}}
for ln in lines:
    lang, _, text = ln.partition("|")
    for part in split(text):
        todo[lang][key(part)] = part

pipes = {}
made = 0
for lang, items in todo.items():
    os.makedirs(f"{ROOT}/voice/{lang}", exist_ok=True)
    code, voice = VOICE[lang]
    for k, part in items.items():
        out = f"{ROOT}/voice/{lang}/{k}.mp3"
        if os.path.exists(out):
            continue
        p = pipes.setdefault(code, KPipeline(lang_code=code))
        said = speakable(part) if lang == "en" else part
        chunks = [a.numpy() if hasattr(a, "numpy") else a for _, _, a in p(said, voice=voice, speed=SPEED)]
        if not chunks:
            print("no audio:", part); continue
        with tempfile.NamedTemporaryFile(suffix=".wav") as w:
            sf.write(w.name, np.concatenate(chunks), 24000)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w.name, "-ac", "1", "-b:a", "40k", out], check=True)
        made += 1
        if made % 100 == 0:
            print("recorded", made, flush=True)

index = {"voice": "kokoro af_heart / hf_alpha",
         "en": sorted(k for k in todo["en"] if os.path.exists(f"{ROOT}/voice/en/{k}.mp3")),
         "hi": sorted(k for k in todo["hi"] if os.path.exists(f"{ROOT}/voice/hi/{k}.mp3"))}
json.dump(index, open(f"{ROOT}/voice/index.json", "w"), separators=(",", ":"))
print("new clips:", made, "| en:", len(index["en"]), "hi:", len(index["hi"]))
