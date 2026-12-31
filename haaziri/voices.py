"""Generate dialogue with the offline Kokoro voice model. Usage: voices.py MODEL_DIR OUT_DIR [en|hi]"""
import sys, os, numpy as np, soundfile as sf
from scipy.signal import resample
from kokoro_onnx import Kokoro
m, out = sys.argv[1:3]; lang = (sys.argv[3:] or ['en'])[0]; os.makedirs(out, exist_ok=True)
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
HI = {
 "narr":   "हमारे गाँव में, मुर्दे हाज़िरी लेते हैं।",
 "dadi1":  "सिर्फ़ अपने नाम पर बोलना। किसी और के लिए, कभी नहीं।",
 "golu1":  "गोलू।", "golu2": "गोलू!",
 "wake":   "गोलू! उठ जा!",
 "present":"हाज़िर!",
 "thanks": "धन्यवाद, तारा।",
 "where":  "दादी, गोलू कहाँ है?",
 "who":    "कौन गोलू?",
 "didi":   "दीदी, हाज़िर।",
}
HI_VOICE = {"golu1":("hm_psi",.85,.80), "golu2":("hm_psi",.75,.76), "thanks":("hm_psi",.80,.76),
            "dadi1":("hf_alpha",1.14,.88), "wake":("hf_beta",1.05,1.10), "present":("hf_beta",.88,1.22)}
for n,(t,v,s,p) in L.items():
    if lang == "hi": t, (v,s,p) = HI[n], HI_VOICE.get(n, (v,s,p))
    a, sr = k.create(t, voice=v, speed=s, lang="hi" if lang == "hi" else "en-us")
    loud = np.flatnonzero(abs(a)>.01); a = a[max(0,loud[0]-1100):loud[-1]+1200].copy()  # keep soft onsets such as 'h'
    a[:120] *= np.linspace(0,1,120); a[-600:] *= np.linspace(1,0,600)
    a = resample(a, int(len(a)/p)); a = a/abs(a).max()*.9
    sf.write(f"{out}/{n}.wav", a, sr); print(n, round(len(a)/sr,2))
