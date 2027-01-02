"""Sound tools of this series, on top of ../haaziri/mixkit.py: voices coming through the old radio, tuning, crackle, hum.
A sound_epN.py imports everything from here, places its sounds, then calls end([...gain points])"""
import sys, os, re, json
ME = os.path.dirname(os.path.abspath(__file__)); EP, V, OUT = os.path.basename(sys.argv[0])[6:-3], *sys.argv[1:3]; sys.argv = [sys.argv[0], V, OUT, os.devnull]; sys.path.insert(0, ME + "/../haaziri")
from mixkit import *; import mixkit
D = open(f"{ME}/src/{EP}k.data.js").read(); CAPS = json.loads(re.search(r"caps = (\[.*?\]);\n", D)[1]); AT = {(f"e{EP[2:]}_{i:02}" if i < 11 else "again"): c[0] + .05 for i, c in enumerate(CAPS, 1)}
voice = lambda n: sf.read(f"{V}/{n}.wav")[0]; hiss = np.zeros(N)
def wow(a, k=.0022): i = np.arange(len(a)); return np.interp(i + k*SR*(np.sin(i/SR*2*np.pi*.9) + .25*np.sin(i/SR*2*np.pi*5.3))/5, i, a)
def aired(n, t, g, lo, hi, drive, dry, rev, k=.0022):  # a voice coming through an old radio; `dry` lets the real voice through
    a = voice(n); w = wow(filt(a, lo, hi), k); w = np.tanh(w*drive)/np.tanh(drive)*.9 + .35*filt(np.maximum(0, w)**2, 900, hi); w *= np.sqrt((a**2).mean()/(w**2).mean()); y = (1 - dry)*w + dry*a; put(y, t, g, rev)
    i, m = int((t - .25)*SR), int((len(a)/SR + .6)*SR); e = np.hanning(m)**.25; hiss[i:i + m] += filt(rng.standard_normal(m), lo*2, hi)*e*.010*(1 - dry)
def crackle(t0, t1, g): n = int((t1 - t0)*SR); x = np.zeros(n); k = rng.integers(0, n - 400, int((t1 - t0)*16)); x[k] = rng.standard_normal(len(k))*rng.random(len(k))**2; i = int(t0*SR); hiss[i:i + n] += filt(np.convolve(x, np.exp(-np.arange(300)/28), "same"), 500, 6000)*g
def tuning(t0, d, f0, f1, g):  # a station drifting past
    n = int(d*SR); u = np.arange(n)/n; f = f0 + (f1 - f0)*u + 160*np.sin(u*19); x = np.sin(2*np.pi*np.cumsum(f)/SR)*np.hanning(n)*.25 + filt(rng.standard_normal(n), 500, 3800)*.35*np.hanning(n)**.5; x *= g; i = int(t0*SR); fx[i:i + n] += x[:, None]; fxw[i:i + n] += x[:, None]*.25
def hum(t0, t1, g): n = int((t1 - t0)*SR); q = np.arange(n)/SR; x = (np.sin(2*np.pi*100*q) + .4*np.sin(2*np.pi*200*q) + .2*np.sin(2*np.pi*300*q))*np.minimum(1, np.minimum(q/.3, (t1 - t0 - q)/.05))*g; i = int(t0*SR); fx[i:i + n] += x[:, None]
def end(points):
    global fx
    fx += hiss[:, None]; mixkit.finish(points)
