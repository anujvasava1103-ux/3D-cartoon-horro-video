"""Episode 1 Hindi dialogue. Usage: voices_ep1.py WORK_DIR OUT_DIR [line ...]
Makes several takes per line and keeps the one a speech recognizer understands best."""
import sys, os, re, glob, subprocess, difflib, unicodedata, numpy as np, soundfile as sf, sherpa_onnx as so
from scipy.signal import resample_poly
from supertonic_say import say
S, out = sys.argv[1:3]; SR = 48000; os.makedirs(out, exist_ok=True)
d = glob.glob(S+"/asr/sherpa-onnx-whisper-turbo")[0]+"/turbo-"
R = so.OfflineRecognizer.from_whisper(encoder=d+"encoder.int8.onnx", decoder=d+"decoder.int8.onnx", tokens=d+"tokens.txt", language="hi", num_threads=4)
T, D, M, G, N = 3, 4, 9, 1, 5      # Tara, Dadi, Masterji, Golu, neighbour
# speaker, speeds to try, pitch, text
L = {
 "narr1":  (T,(.92,1.0),1,   "रात के बारह बजे, हमारे गाँव में, मुर्दे हाज़िरी लेते हैं।"),
 "ramesh": (M,(.72,.8),1,    "रमेश..."),
 "ramesh_ans":(N,(1.05,1.15),1,"हाज़िर हूँ!"),
 "narr2":  (T,(.95,1.02),1,  "जिसने जवाब नहीं दिया, वो गायब हो जाता है।"),
 "dadi1":  (D,(.92,1.0),1,   "सिर्फ़ अपने नाम पर बोलना। किसी और के लिए, कभी नहीं!"),
 "tara":   (M,(.7,.78),1,    "तारा..."),
 "tara_ans":(T,(.95,1.05),1.03,"हाज़िर हूँ!"),
 "golu1":  (M,(.7,.78),1,    "गोलू..."),
 "wake":   (T,(1.1,1.2),1.05,"गोलू, जल्दी उठो!"),
 "golu2":  (M,(.62,.7),1,    "गोलू..."),
 "please": (T,(1.0,1.1),1.05,"गोलू, वो आ रहा है!"),
 "last":   (M,(.75,.82),1,   "आख़िरी बार, गोलू।"),
 "present":(T,(.95,1.05),1.16,"हाज़िर हूँ!"),
 "saved":  (T,(.85,.95),1,   "वो चला गया।"),
 "thanks": (M,(.7,.78),1,    "धन्यवाद, तारा।"),
 "where":  (T,(.95,1.05),1,  "दादी, गोलू कहाँ है?"),
 "who":    (D,(.72,.8),1,    "कौन गोलू, बेटा?"),
 "didi":   (G,(.8,.9),1.2,   "दीदी, मैं हाज़िर हूँ।"),
}
norm = lambda s: re.sub(r"[^\u0900-\u097F]", "", unicodedata.normalize("NFD", s).replace("\u093c","")).replace("\u0901","\u0902")
def hear(a):
    x = resample_poly(a, 1, 3); s = R.create_stream(); s.set_option("max_tokens_per_second","40")
    s.accept_waveform(16000, np.r_[np.zeros(6000), x, np.zeros(9000)].astype("float32")); R.decode_stream(s); return s.result.text
for n in sys.argv[3:] or L:
    sid, speeds, pitch, text = L[n]; best = (-1,)
    for sp in speeds:
        for st in (12, 20):
            a, sr = say(text, sid, sp, st); a = resample_poly(a, SR, sr)
            if pitch != 1:
                sf.write(out+"/_.wav", a, SR); subprocess.run(["ffmpeg","-v","error","-y","-i",out+"/_.wav","-af",f"rubberband=pitch={pitch}:formant=shifted:pitchq=quality",out+"/_2.wav"], check=True); a = sf.read(out+"/_2.wav")[0]
            q = np.flatnonzero(abs(a) > .013*abs(a).max()); a = a[max(0,q[0]-1500):q[-1]+3000]; a = a/abs(a).max()*.9
            h = hear(a); sc = difflib.SequenceMatcher(None, norm(text), norm(h)).ratio()
            if sc > best[0]: best = (sc, a, h, sp)
    sf.write(f"{out}/{n}.wav", best[1], SR); print(f"{n:11s}{len(best[1])/SR:.2f}s  {best[0]:.2f}  {best[2]}", flush=True)
for f in ("_.wav","_2.wav"):
    if os.path.exists(out+"/"+f): os.remove(out+"/"+f)
