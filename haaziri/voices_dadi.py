"""Dadi's two Episode 1 lines with Chatterbox (they replace the Indic Parler takes).  voices_dadi.py MODEL_DIR OUT_DIR
takes/dadi_reference.wav is computer-generated (Indic Parler "Rani", pitched down), not a real person's voice."""
import sys, os, numpy as np, soundfile as sf; from scipy.signal import resample_poly; from chatterbox_hi import Voice
v = Voice(sys.argv[1]); ref = os.path.dirname(os.path.abspath(__file__))+"/takes/dadi_reference.wav"
for n,text,seed,x in (("dadi1","सिर्फ़ अपने नाम पर बोलना। किसी और के लिए, कभी नहीं!",13,.84), ("who","कौन गोलू, बेटा?",2,.5)):
    a, sr = v.say(text, ref, seed=seed, exaggeration=x, max_s=5 if n == "dadi1" else 7); a = resample_poly(a, 2, 1); on = np.flatnonzero(abs(a) > .02*abs(a).max()); a = a[max(0,on[0]-1500):on[-1]+4000]
    a[:300] *= np.linspace(0,1,300); a[-1500:] *= np.linspace(1,0,1500); sf.write(f"{sys.argv[2]}/{n}.wav", a/abs(a).max()*.9, 48000); print(n, round(len(a)/48000,2))
