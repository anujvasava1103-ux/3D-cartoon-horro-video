"""Dadi's lines with Chatterbox.  voices_dadi.py MODEL_DIR OUT_DIR [1|2|3|4|5|6]   (Episode 1 lines replace the Indic Parler takes)
takes/dadi_reference.wav is computer-generated (Indic Parler "Rani", pitched down), not a real person's voice."""
import sys, os, numpy as np, soundfile as sf; from scipy.signal import resample_poly; from chatterbox_hi import Voice
v = Voice(sys.argv[1]); ref = os.path.dirname(os.path.abspath(__file__))+"/takes/dadi_reference.wav"
LINES = {"1": (("dadi1","सिर्फ़ अपने नाम पर बोलना। किसी और के लिए, कभी नहीं!",13,.84), ("who","कौन गोलू, बेटा?",2,.5)),
 "2": (("d_only","इस घर में, तुम अकेली बच्ची हो।",2,.5), ("d_mirror","शीशे में मत देखना! वो अंदर से गिनता है।",21,.84), ("d_who","अरे बेटा, तुम कौन हो?",2,.5)),
 "3": (("d_home","अरे बेटा, तुम अपने घर जाओ।",34,.5), ("d_who","अरे बेटा, ये तारा कौन है?",2,.5)),
 "4": (("d_sleep","हाँ मास्टर जी, मैं हाज़िर हूँ।",2,.5), ("d_no","अरे मास्टर जी, कमला यहाँ नहीं है।",21,.84), ("d_bed","अरे बेटा, अब तुम सो जाओ।",21,.5)),
 "5": (("d_awake","अरे बेटा, तुम अभी तक जाग रहे हो?",21,.5),),
 "6": (("d_yes","हाँ बेटा, मैं ही कमला हूँ।",2,.5), ("d_key","अरे बेटा, पचास साल से ये चाबी मेरे पास है।",2,.5), ("d_here","हाँ मास्टर जी, कमला हाज़िर है।",2,.6))}
for n,text,seed,x in LINES[sys.argv[3] if len(sys.argv) > 3 else "1"]:
    a, sr = v.say(text, ref, seed=seed, exaggeration=x, max_s=7 if n == "who" else 5); a = resample_poly(a, 2, 1); on = np.flatnonzero(abs(a) > .02*abs(a).max()); a = a[max(0,on[0]-1500):on[-1]+4000]
    a[:300] *= np.linspace(0,1,300); a[-1500:] *= np.linspace(1,0,1500); sf.write(f"{sys.argv[2]}/{n}.wav", a/abs(a).max()*.9, 48000); print(n, round(len(a)/48000,2))
