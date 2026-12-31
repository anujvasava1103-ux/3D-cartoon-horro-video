"""Hindi cast (Supertonic 3). Usage: voices_hi.py WORK_DIR OUT_DIR [line ...]
WORK_DIR/tts must hold the unpacked sherpa-onnx-supertonic-3 model. Approved takes live in takes/hi;
build.sh uses those files, so only run this to re-record a line."""
import sys, os, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from supertonic_say import say
SR = 48000; out = sys.argv[2]; os.makedirs(out, exist_ok=True)
TARA, DADI, MASTERJI, GOLU = (3,1.0,1), (4,.88,1), (9,.78,1), (1,.95,1.22)   # speaker, speed, pitch
L = {"narr":(TARA,"हमारे गाँव में, मुर्दे हाज़िरी लेते हैं।"), "dadi1":(DADI,"सिर्फ़ अपने नाम पर बोलना। किसी और के लिए, कभी नहीं।"),
     "golu1":(MASTERJI,"गोलू..."), "golu2":((9,.66,1),"गोलू..."), "wake":(TARA,"गोलू, जल्दी उठो!"), "present":(TARA,"हाज़िर हूँ!"),
     "thanks":(MASTERJI,"धन्यवाद, तारा।"), "where":(TARA,"दादी, गोलू कहाँ है?"), "who":(DADI,"कौन गोलू, बेटा?"), "didi":(GOLU,"दीदी, मैं हाज़िर हूँ।")}
for n in sys.argv[3:] or L:
    (sid, speed, pitch), text = L[n]; a, sr = say(text, sid, speed, 16); a = resample_poly(a, SR, sr)
    if pitch != 1:
        sf.write(out+"/_.wav", a, SR); subprocess.run(["ffmpeg","-v","error","-y","-i",out+"/_.wav","-af",f"rubberband=pitch={pitch}:formant=shifted:pitchq=quality",out+"/_2.wav"], check=True)
        a = sf.read(out+"/_2.wav")[0]; os.remove(out+"/_.wav"); os.remove(out+"/_2.wav")
    q = np.flatnonzero(abs(a) > .013*abs(a).max()); a = a[max(0,q[0]-1500):q[-1]+3000]
    sf.write(f"{out}/{n}.wav", a/abs(a).max()*.9, SR); print(n, round(len(a)/SR, 2))
