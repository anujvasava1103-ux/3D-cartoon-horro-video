"""Hindi dialogue (Episode 1; EP=2, EP=3 for the later episodes), Indic Parler-TTS cast. Run voices_dadi.py afterwards for Dadi (dadi1, who).
  voices_ep1.py record MODEL_DIR RAW_DIR PART PARTS [seeds] [line ...]    several takes per line
  voices_ep1.py pick ASR_DIR RAW_DIR OUT_DIR                  keep the take a recognizer understands best"""
import sys, os, re, glob, subprocess, difflib, unicodedata, numpy as np, soundfile as sf
Q = " The recording is very high quality, very close up, with no background noise."
# Asking for a "quiet" or "hushed" voice drops Divya into a man's range; naming a high pitch keeps her a girl
TARA = lambda mood: f"Divya speaks with a high pitch in a {mood} tone at a moderate pace. Her voice is clear, young and natural."
DADI = "Rani speaks in a slow, natural, elderly "
SIR = "Rohit speaks slowly in a deep, calm, natural and cold voice."; TELL = TARA("fearful, expressive")
# text, longest allowed seconds, pitch, direction.  Pitch stays at 1 where possible: shifted voices sound artificial
L = {
 "narr1":  ("रात के बारह बजे, हमारे गाँव में, मुर्दे हाज़िरी लेते हैं।",4.4,1,TELL),
 "raju": ("राजू।",1.2,.93,SIR), "raju_ans":("हाज़िर हूँ!",1.1,1,"Aman speaks in a natural, frightened voice."),
 "narr2":  ("जिसने जवाब नहीं दिया, वो गायब हो जाता है।",3.0,1,TELL),
 "dadi1":  ("सिर्फ़ अपने नाम पर बोलना। किसी और के लिए, कभी नहीं!",3.9,1,DADI+"and worried voice, giving a serious warning."),
 "tara":   ("तारा।",1.2,.93,SIR), "tara_ans":("हाज़िर हूँ!",1.0,1,TARA("nervous, fearful")),
 "golu1":  ("गोलू।",1.3,.93,SIR), "wake":("गोलू, जल्दी उठो!",1.9,1,TARA("frightened, urgent")),
 "golu2":  ("गोलू।",1.5,.90,SIR), "please":("गोलू, वो आ रहा है!",1.9,1,TARA("terrified, crying")),
 "last":   ("आख़िरी बार, गोलू।",2.2,.92,SIR), "present":("हाज़िर हूँ!",1.0,1,TARA("scared, expressive")),
 "saved":  ("वो चला गया।",1.6,1,TARA("relieved, happy")),
 "thanks": ("धन्यवाद, तारा।",2.0,.92,SIR), "where":("दादी, गोलू कहाँ है?",1.9,1,TARA("worried, questioning")),
 "who":    ("कौन गोलू, बेटा?",2.0,1,DADI+"and sweet, smiling voice, asking a question."),
 "didi":   ("दीदी, मैं हाज़िर हूँ।",2.0,1.1,"Divya speaks with a very high pitch in a sad, childlike tone at a slow pace. Her voice is clear, tiny and young."),
}
if os.environ.get("EP"): import importlib; L = importlib.import_module("lines_ep"+os.environ["EP"]).lines(TARA, TELL, SIR)
GIRL = {n for n,v in L.items() if v[3].startswith("Divya")}
def f0(a, sr=48000):
    w = int(.045*sr); fr = [a[i:i+w] for i in range(0,len(a)-w,w//2)]; e = [np.sqrt(np.mean(x**2)) for x in fr]; out = []; lo, hi = sr//500, sr//90
    for x,q in zip(fr,e):
        if q < .2*max(e): continue
        r = np.fft.irfft(abs(np.fft.rfft((x-x.mean())*np.hanning(w),2*w))**2)[:w]; c = r[lo:hi]/r[0]; k = [i for i in range(1,len(c)-1) if c[i] > .88*c.max() > .35 and c[i-1] <= c[i] >= c[i+1]]
        if k: out.append(sr/(lo+k[0]))
    return float(np.median(out)) if out else 0.
if sys.argv[1] == "record":
    from indic_parler import Voice
    model, raw, part, parts, seeds = sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]); os.makedirs(raw, exist_ok=True); v = Voice(model, 4//parts)
    for seed in range(seeds):
        for n in (sys.argv[7:] or list(L))[part::parts]:
            f = f"{raw}/{n}_{seed}.wav"
            if os.path.exists(f): continue
            a, sr = v.say(L[n][0], L[n][3]+Q, seed=seed*101+7, max_s=max(2.5, L[n][1]*1.6))
            if len(a) > 4000: sf.write(f, a/abs(a).max()*.9, sr)
    print("recorded", part)
else:
    import sherpa_onnx as so; from scipy.signal import resample_poly
    d, raw, out = glob.glob(sys.argv[2]+"/sherpa-onnx-whisper-turbo")[0]+"/turbo-", sys.argv[3], sys.argv[4]; os.makedirs(out, exist_ok=True); SR = 48000
    R = so.OfflineRecognizer.from_whisper(encoder=d+"encoder.int8.onnx", decoder=d+"decoder.int8.onnx", tokens=d+"tokens.txt", language="hi", num_threads=2)
    norm = lambda s: re.sub(r"[^\u0900-\u097F]", "", unicodedata.normalize("NFD", s).replace("\u093c","")).replace("\u0901","\u0902").replace("।","")
    def hear(a):
        s = R.create_stream(); s.set_option("max_tokens_per_second","40"); s.accept_waveform(16000, np.r_[np.zeros(6000), resample_poly(a,1,3), np.zeros(9000)].astype("float32")); R.decode_stream(s); return s.result.text
    for n in sys.argv[5:] or L:
        text, most, pitch, _ = L[n]; best = None
        for f in sorted(glob.glob(f"{raw}/{n}_*[0-9].wav")):
            a, sr = sf.read(f); a = resample_poly(a, 160, 147); w = 480; e = np.array([np.sqrt(np.mean(a[i:i+w]**2)) for i in range(0,len(a)-w,w)]); on = np.flatnonzero(e > e.max()*.03)
            a = a[max(0,on[0]-4)*w:(on[-1]+7)*w]; t = max(.90 if L[n][3] == SIR else 1, len(a)/SR/most)   # Masterji is stretched, long lines are tightened
            sf.write(out+"/_.wav", a, SR); subprocess.run(["ffmpeg","-v","error","-y","-i",out+"/_.wav","-af",f"rubberband=pitch={pitch}:tempo={t}:formant=shifted:pitchq=quality",out+"/_2.wav"], check=True); a = sf.read(out+"/_2.wav")[0]
            h = hear(a); s = difflib.SequenceMatcher(None, norm(text), norm(h)).ratio() - max(0, t-1.05); p = f0(a); s -= .6*max(0, (225-p)/100) if n in GIRL else 0
            if best is None or s > best[0]: best = (s, a, h, t, p)
        a = best[1]; k = min(len(a), 300); a[:k] *= np.linspace(0,1,k); a[-1200:] *= np.linspace(1,0,1200); sf.write(f"{out}/{n}.wav", a/abs(a).max()*.9, SR)
        print(f"{n:11s}{len(a)/SR:.2f}s score {best[0]:.2f} speed-up {best[3]:.2f} pitch {best[4]:.0f}  {best[2]}", flush=True)
    for f in ("_.wav","_2.wav"): os.path.exists(out+"/"+f) and os.remove(out+"/"+f)
