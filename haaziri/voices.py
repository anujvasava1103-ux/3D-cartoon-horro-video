"""Generate dialogue with the offline Kokoro voice model. Usage: voices.py MODEL_DIR OUT_DIR [en|hi]

Kokoro garbles isolated words (it adds a stray vowel at the end), so short words are cut
out of a longer carrier phrase. Pitch/tempo use ffmpeg's rubberband, not resampling.
"""
import sys, os, subprocess, tempfile, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
m, out = sys.argv[1:3]; lang = (sys.argv[3:] or ["en"])[0]; os.makedirs(out, exist_ok=True)
k = Kokoro(f"{m}/kokoro-v1.0.onnx", f"{m}/voices-v1.0.bin"); SR = 24000
NAMES = {"Golu":"ɡˈoːluː", "Tara":"tˈaːɾaː", "Dadi":"dˈaːdiː", "Didi":"dˈiːdiː"}

def say(text, voice, speed, l):
    if l == "hi": return k.create(text, voice=voice, speed=speed, lang="hi")[0]
    ph = k.tokenizer.phonemize(text, "en-us")            # English, but Indian names keep Hindi sounds
    for n, p in NAMES.items():
        if n in text: ph = ph.replace(k.tokenizer.phonemize(n, "en-us").strip(), p)
    return k.create(ph, voice=voice, speed=speed, is_phonemes=True)[0]
def env(a, w=240): return np.array([np.sqrt(np.mean(a[i:i+w]**2)) for i in range(0, len(a)-w, w)])
def words(a, gap=9):
    on = np.flatnonzero(env(a) > env(a).max()*.04); cut = np.flatnonzero(np.diff(on) > gap)
    return [(on[i], on[j]) for i, j in zip(np.r_[0, cut+1], np.r_[cut, len(on)-1]) if on[j]-on[i] > 18]
def clip(a, s, e): 
    x = a[max(0, int(s)):int(e)].copy(); x[:120] *= np.linspace(0,1,120); x[-600:] *= np.linspace(1,0,600); return x
def rb(a, pitch=1, tempo=1, formant="preserved"):
    if pitch == tempo == 1: return a
    with tempfile.TemporaryDirectory() as d:
        sf.write(d+"/a.wav", a, SR)
        subprocess.run(["ffmpeg","-v","error","-i",d+"/a.wav","-af",f"rubberband=pitch={pitch}:tempo={tempo}:formant={formant}:pitchq=quality","-ar",str(SR),d+"/b.wav"], check=True)
        return sf.read(d+"/b.wav")[0]

def line(text, voice, speed, l=lang, pick=None, before=None, drop=0, **fx):
    a = say(text, voice, speed, l); w = words(a)
    if drop:                                                                       # throw away the padding phrase
        assert len(w) > drop, (text, w); w = w[:-drop]
    if pick is not None: s, e = w[pick]; x = clip(a, (s-4)*240, (e+6)*240)       # one word of a list
    elif before:                                                                   # drop the last word: cut at the quietest point
        v = env(a); s, e = w[0][0], w[-1][1]; lo, hi = (int(s+(e-s)*f) for f in before); c = lo+int(np.argmin(v[lo:hi]))
        x = clip(a, (s-5)*240, (c+2)*240)
    else: x = clip(a, (w[0][0]-5)*240, (w[-1][1]+6)*240)
    return rb(x, **fx)
def ghost(x): # deep double, exactly aligned with the voice
    low = rb(x, pitch=.62, formant="shifted"); n = min(len(x), len(low)); return x[:n] + .45*low[:n]

GOLU = lambda tempo, p: ghost(line("गोलू, गोलू, गोलू।", "hm_psi", .75, "hi", pick=1, pitch=p, tempo=tempo))
common = {"golu1": lambda: GOLU(.68, .84), "golu2": lambda: GOLU(.56, .78)}
EN = {
 "narr":   lambda: line("In our village, the dead take attendance.", "hf_beta", .95, pitch=1.06),
 "dadi1":  lambda: line("Say it only for yourself. Never, for anyone else.", "hf_alpha", .92, pitch=.90),
 "wake":   lambda: line("Golu, wake up!", "hf_beta", 1.05, pitch=1.08),
 "present":lambda: line("Present!", "hf_beta", .95, pitch=1.22, formant="shifted"),
 "thanks": lambda: ghost(line("Thank you, Tara. Golu.", "hm_psi", .75, drop=1, pitch=.84, tempo=.80)),
 "where":  lambda: line("Dadi, where is Golu?", "hf_beta", 1.05, pitch=1.06),
 "who":    lambda: line("Who is Golu? Tara.", "hf_alpha", .85, drop=1, pitch=.92),
 "didi":   lambda: line("Didi, I am present.", "hf_beta", .95, pitch=1.25, formant="shifted"),
}
HI = {
 "narr":   lambda: line("हमारे गाँव में, मुर्दे हाज़िरी लेते हैं।", "hf_beta", .95, pitch=1.06),
 "dadi1":  lambda: line("सिर्फ़ अपने नाम पर बोलना। किसी और के लिए, कभी नहीं।", "hf_alpha", 1.0, pitch=.90),
 "wake":   lambda: line("गोलू, उठ जा!", "hf_beta", .88, pitch=1.08),
 "present":lambda: line("हाज़िर गोलू!", "hf_beta", 1.0, before=(.45,.62), pitch=1.12),
 "thanks": lambda: ghost(line("धन्यवाद, तारा।", "hm_psi", .95, pitch=.84, tempo=.82)),
 "where":  lambda: line("दादी, गोलू कहाँ है?", "hf_beta", .98, pitch=1.06),
 "who":    lambda: line("कौन गोलू, बेटा?", "hf_alpha", 1.0, pitch=.92, tempo=.9),
 "didi":   lambda: line("दीदी, मैं हाज़िर हूँ।", "hf_beta", 1.0, pitch=1.22, formant="shifted"),
}
for n, f in {**common, **(HI if lang == "hi" else EN)}.items():
    a = f(); a = a/abs(a).max()*.9; sf.write(f"{out}/{n}.wav", a, SR); print(n, round(len(a)/SR, 2))
