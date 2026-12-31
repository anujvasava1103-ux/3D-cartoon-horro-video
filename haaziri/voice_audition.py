import sys,os,json,subprocess,numpy as np,soundfile as sf
sys.argv=sys.argv[:2]; S=sys.argv[1]
from supertonic_say import say
from scipy.signal import resample_poly,fftconvolve
SR=48000; o=S+"/aud"; os.makedirs(o,exist_ok=True)
D=[("tara","तारा","हमारे गाँव में, मुर्दे हाज़िरी लेते हैं।","narr"),("dadi","दादी","सिर्फ़ अपने नाम पर बोलना। किसी और के लिए, कभी नहीं।","dadi1"),("ghost","मास्टरजी","गोलू...","golu1"),("tara","तारा","गोलू, जल्दी उठो!","wake"),("tara","तारा","हाज़िर हूँ!","present"),("ghost","मास्टरजी","धन्यवाद, तारा।","thanks"),("tara","तारा","दादी, गोलू कहाँ है?","where"),("dadi","दादी","कौन गोलू, बेटा?","who")]
OLD={"wake":"गोलू! उठ जा!","present":"हाज़िर!"}
# speaker, speed, pitch
C={"B":{"tara":(1,1.05,1.14),"dadi":(2,.92,1),"ghost":(6,.80,.92)},"C":{"tara":(3,1.0,1),"dadi":(4,.88,1),"ghost":(9,.78,1)}}
rng=np.random.default_rng(1); t=np.arange(int(1.4*SR))/SR; ir=rng.standard_normal(len(t))*np.exp(-t*4.5); ir/=np.sqrt((ir**2).sum())
def rb(a,p):
    if p==1: return a
    sf.write(o+"/x.wav",a,SR); subprocess.run(["ffmpeg","-v","error","-y","-i",o+"/x.wav","-af",f"rubberband=pitch={p}:formant=shifted:pitchq=quality",o+"/y.wav"],check=True); return sf.read(o+"/y.wav")[0]
def trim(a): q=np.flatnonzero(abs(a)>.012*abs(a).max()/.9); return a[max(0,q[0]-1500):q[-1]+3000]
track=[]; cards=[]; T=0
def push(a,card):
    global T
    track.append(a); cards.append({**card,"d":len(a)/SR}); T+=len(a)/SR
for L in "ABC":
    push(np.zeros(int(1.1*SR)),{"L":L,"who":"","text":""})
    for ch,nm,tx,f in D:
        if L=="A": a,sr=sf.read(f"{S}/n_hi/{f}.wav"); tx=OLD.get(f,tx)
        else: s,v,p=C[L][ch]; a,sr=say(tx,s,v,16)
        a=trim(rb(resample_poly(a,SR,sr),1 if L=="A" else C[L][ch][2])); a=a/np.sqrt((a**2).mean())*.11; a=np.clip(a,-.95,.95)
        if L!="A": sf.write(f"{o}/{L}_{f}.wav",a,SR)
        a=np.r_[a,np.zeros(int(.4*SR))]
        if ch=="ghost": a=a+.22*fftconvolve(a,ir)[:len(a)]
        push(a,{"L":L,"who":nm,"text":tx.replace("...","…")})
sf.write(o+"/all.wav",np.concatenate(track),SR); json.dump(cards,open(o+"/cards.json","w"),ensure_ascii=False); print(round(T,1),"s")
