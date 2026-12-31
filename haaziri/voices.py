"""Generate dialogue with the offline Kokoro voice model. Usage: voices.py MODEL_DIR OUT_DIR"""
import sys, os, numpy as np, soundfile as sf
from scipy.signal import resample
from kokoro_onnx import Kokoro
m, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
k = Kokoro(f"{m}/kokoro-v1.0.onnx", f"{m}/voices-v1.0.bin")
# name: text, voice, speed, pitch factor (>1 = higher and shorter)
L = {
 "narr":   ("In our village, the dead take attendance.", "hf_beta", .98, 1.10),
 "dadi1":  ("Say it only for yourself. Never... for anyone else.", "hf_alpha", 1.0, .88),
 "golu1":  ("Go-loo.", "hm_omega", .75, .74),
 "golu2":  ("Go-loo!", "hm_omega", .70, .68),
 "wake":   ("Golu, wake up!", "hf_beta", 1.15, 1.12),
 "present":("Present!", "hf_beta", .95, 1.30),
 "thanks": ("Thank you, Tara.", "hm_omega", .72, .72),
 "where":  ("Dadi, where's Golu?", "hf_beta", 1.0, 1.12),
 "who":    ("Who is Golu?", "hf_alpha", .85, .90),
 "didi":   ("Didi... present.", "hf_beta", .85, 1.38),
}
for n,(t,v,s,p) in L.items():
    a, sr = k.create(t, voice=v, speed=s, lang="en-us")
    a = a[np.flatnonzero(abs(a)>.01)[0]:np.flatnonzero(abs(a)>.01)[-1]+1200]
    a = resample(a, int(len(a)/p)); a = a/abs(a).max()*.9
    sf.write(f"{out}/{n}.wav", a, sr); print(n, round(len(a)/sr,2))
