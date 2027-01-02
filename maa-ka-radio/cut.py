"""The edit: trims the recorded voices, sets every shot and line time, and reads the mouth shapes from the voices.
cut.py ep1|ep2 OUT_DIR  ->  OUT_DIR/*.wav (48 kHz, trimmed) and src/<episode>k.data.js"""
import sys, os, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
EP, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); SR, FPS = 48000, 24
# start time, who, caption ( | = new phrase, *word* = important ). CUT: scene number in src/board.js and when it starts
EPS = {
"ep1": dict(LINES={ "e1_01": (1.10, "maa",   "आरव... बेटा, | *सुन रहा है?*"),
 "e1_02": (5.20, "aarav", "ये तो *माँ की आवाज़* है! | पर माँ को गए तो | *एक साल* हो गया।"),
 "e1_03": (10.85, "radio", "रात के नौ बजे हैं। | बैटरी, *छह रातें* बाकी।"),
 "e1_04": (17.30, "maa",   "बेटा, खाना ठंडा हो रहा है। | *जल्दी घर आ जा।*"),
 "e1_05": (21.65, "aarav", "माँ, मैं तो | *घर पर ही हूँ!*"),
 "e1_06": (26.65, "maa",   "और सुन, बाहर बारिश है। | *स्वेटर* पहन लेना।"),
 "e1_07": (30.75, "aarav", "नहीं माँ, | *मत जाओ!*"),
 "e1_08": (34.85, "papa",  "आरव, इतनी रात को | *किससे* बात कर रहे हो?"),
 "e1_09": (38.85, "aarav", "पापा, रेडियो में | *माँ* थीं।"),
 "e1_10": (42.25, "papa",  "बेटा, ये रेडियो तो | *एक साल से बंद* पड़ा है।"),
 "again": (49.15, "maa",   "*आरव...*"),
}, CUT=[(0, 0), (1, 4.95), (2, 7.25), (3, 10.55), (4, 16.55), (5, 21.35), (6, 25.95), (17, 30.55), (7, 32.40), (8, 33.90), (18, 35.90), (9, 38.50), (10, 41.45), (15, 48.00), (11, 50.15), (14, 53.75), (16, 54.65)]),
"ep2": dict(LINES={
 "e2_01": (3.15, "aarav", "काका, | इस रेडियो में | *मेरी माँ* बोलती हैं।"),
 "e2_02": (7.35, "kaka",  "अरे बेटा, | रेडियो में तो | *सब बोलते हैं!*"),
 "e2_03": (12.75, "kaka", "रुको... | ऐसी बैटरी तो अब | *कहीं बनती ही नहीं।*"),
 "e2_04": (18.55, "kaka", "ये *ख़त्म* हुई, | तो रेडियो *हमेशा* | के लिए *चुप।*"),
 "e2_05": (26.35, "radio", "रात के नौ बजे हैं। | बैटरी, *पाँच रातें* बाकी।"),
 "e2_06": (32.35, "maa",  "आरव, | आज तेरी पसंद की | *खीर* बनाई है।"),
 "e2_07": (36.45, "aarav", "*माँ!* मैं आरव! | क्या आप मुझे | *सुन सकती हो?*"),
 "e2_08": (44.35, "maa",  "आरव? | ये... ये सच में | *तेरी आवाज़* है?"),
}, CUT=[(30, 0), (31, 2.95), (32, 7.15), (33, 12.15), (34, 14.65), (35, 18.30), (36, 24.35), (37, 26.05), (38, 28.55), (39, 31.95), (40, 36.05), (41, 40.15), (42, 43.55), (43, 48.15), (44, 50.25), (45, 52.35), (16, 55.05)]),
}
LINES, CUT = EPS[EP]["LINES"], EPS[EP]["CUT"]
def env(a, w=.02): k = int(w*SR); return np.sqrt(np.maximum(0, np.convolve(a**2, np.ones(k)/k, "same")))
caps, mouth = [], {w: np.zeros((1441, 2)) for w in ("aarav", "maa", "papa", "kaka")}
for n, (t, who, txt) in LINES.items():
    src = "e1_01" if n == "again" else n
    a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", f"takes/{EP}/{src}.flac", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]), np.float32).astype(float)
    if n == "again": a = a[:int(1.02*SR)]
    e = env(a); on = np.flatnonzero(e > .012); a = a[max(0, on[0] - int(.02*SR)):on[-1] + int(.10*SR)]; e = env(a)
    if who == "radio":  # the announcer's long pauses are shortened
        q = np.r_[0, e < .010, 0].astype(int); ed = np.flatnonzero(np.diff(q)); cut = np.ones(len(a), bool)
        for x, y in zip(ed[::2], ed[1::2]):
            if (y - x)/SR > .42: m = (x + y)//2; h = ((y - x) - int(.36*SR))//2; cut[m - h:m + h] = False
        a = a[cut]; e = env(a)
    a = sosfiltfilt(butter(2, 70, "high", fs=SR, output="sos"), a); loud = e[:len(a)][e[:len(a)] > .03]; a *= .13/np.sqrt((loud**2).mean()); f = int(.008*SR); a[:f] *= np.linspace(0, 1, f); a[-f*3:] *= np.linspace(1, 0, f*3); a = np.tanh(a*1.1)/1.1
    sf.write(f"{out}/{n}.wav", a, SR, subtype="PCM_24"); d = len(a)/SR; e = env(a, .03)
    # a word lights up when it is heard: speech time is counted, pauses are not
    talk = np.cumsum(e > .018)/SR; words = [w for w in txt.split() if w != "|"]; size = np.array([len([c for c in w if c not in "*.,!?।…"]) + 1 for w in words]); at = np.r_[0, np.cumsum(size)[:-1]]/size.sum()*talk[-1]; at = [round(t + float(np.searchsorted(talk, x + .01)/SR), 2) for x in at]
    caps.append([round(t - .05, 2), round(t + d + .25, 2), who, txt, at])
    if who in mouth:
        low = env(sosfiltfilt(butter(2, [250, 900], "band", fs=SR, output="sos"), a), .04); high = env(sosfiltfilt(butter(2, [1700, 4200], "band", fs=SR, output="sos"), a), .04); top = np.percentile(e, 92)
        for fr in range(1441):
            i = int((fr/FPS + .03 - t)*SR)
            if 0 <= i < len(a): v = min(1, (e[i]/top))**.75 if e[i] > .012 else 0; b = high[i]/(low[i] + high[i] + 1e-6); mouth[who][fr] = np.maximum(mouth[who][fr], [v, b])
    print(f"{n} {who:6} {t:6.2f} - {t + d:6.2f}")
for a, b in zip(caps, caps[1:]): a[1] = min(a[1], b[0]); assert a[1] > a[0] + .4
for (sc, a), (_, b) in zip(CUT, CUT[1:] + [(0, 60)]): print(f"scene {sc:2}: {a:5.2f} - {b:5.2f} ({b - a:.2f})")
for w, m in mouth.items(): k = np.array([.2, .6, .2]); mouth[w] = np.stack([np.convolve(m[:, c], k, "same") for c in (0, 1)], 1)
open(f"src/{EP}k.data.js", "w").write("// generated by cut.py\nexport const cut = " + json.dumps(CUT) + ";\nexport const caps = " + json.dumps(caps, ensure_ascii=False) + ";\nexport const mouth = " + json.dumps({w: [[round(float(x), 2) for x in r] for r in m] for w, m in mouth.items()}).replace(" ", "") + ";\n")
