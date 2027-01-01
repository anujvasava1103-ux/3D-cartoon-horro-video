"""Episode 1 soundtrack. sound_ep1.py VOICES_DIR OUT_WAV   (voices from cut_ep1.py; effects are CC0, ../haaziri/sfx/SOURCES.md)"""
import sys, os, re, json
V, OUT = sys.argv[1:3]; ME = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0], V, OUT, os.devnull]; sys.path.insert(0, ME + "/../haaziri")
from mixkit import *; import mixkit
D = open(ME + "/src/ep1k.data.js").read(); CAPS = json.loads(re.search(r"caps = (\[.*?\]);\n", D)[1]); AT = {n: c[0] + .05 for n, c in zip(["e1_%02d" % i for i in range(1, 11)] + ["again"], CAPS)}
voice = lambda n: sf.read(f"{V}/{n}.wav")[0]; hiss = np.zeros(N)
def wow(a, k=.0022): i = np.arange(len(a)); return np.interp(i + k*SR*(np.sin(i/SR*2*np.pi*.9) + .25*np.sin(i/SR*2*np.pi*5.3))/5, i, a)
def aired(n, t, g, lo, hi, drive, dry, rev, k=.0022):  # a voice coming through an old radio; `dry` lets the real voice through
    a = voice(n); w = wow(filt(a, lo, hi), k); w = np.tanh(w*drive)/np.tanh(drive)*.9 + .35*filt(np.maximum(0, w)**2, 900, hi); w *= np.sqrt((a**2).mean()/(w**2).mean()); y = (1 - dry)*w + dry*a; put(y, t, g, rev)
    i, m = int((t - .25)*SR), int((len(a)/SR + .6)*SR); e = np.hanning(m)**.25; hiss[i:i + m] += filt(rng.standard_normal(m), lo*2, hi)*e*.010*(1 - dry)
def crackle(t0, t1, g): n = int((t1 - t0)*SR); x = np.zeros(n); k = rng.integers(0, n - 400, int((t1 - t0)*16)); x[k] = rng.standard_normal(len(k))*rng.random(len(k))**2; i = int(t0*SR); hiss[i:i + n] += filt(np.convolve(x, np.exp(-np.arange(300)/28), "same"), 500, 6000)*g
def tuning(t0, d, f0, f1, g):  # a station drifting past
    n = int(d*SR); u = np.arange(n)/n; f = f0 + (f1 - f0)*u + 160*np.sin(u*19); x = np.sin(2*np.pi*np.cumsum(f)/SR)*np.hanning(n)*.25 + filt(rng.standard_normal(n), 500, 3800)*.35*np.hanning(n)**.5; x *= g; i = int(t0*SR); fx[i:i + n] += x[:, None]; fxw[i:i + n] += x[:, None]*.25
def hum(t0, t1, g): n = int((t1 - t0)*SR); q = np.arange(n)/SR; x = (np.sin(2*np.pi*100*q) + .4*np.sin(2*np.pi*200*q) + .2*np.sin(2*np.pi*300*q))*np.minimum(1, np.minimum(q/.3, (t1 - t0 - q)/.05))*g; i = int(t0*SR); fx[i:i + n] += x[:, None]
# ---- voices
aired("e1_01", AT["e1_01"], 1.35, 260, 4200, 2.2, .18, .30); put(voice("e1_02"), AT["e1_02"], 1.30, .06); aired("e1_03", AT["e1_03"], 1.30, 320, 3600, 3.0, .08, .10); aired("e1_04", AT["e1_04"], 1.35, 200, 5200, 1.6, .50, .34)
put(voice("e1_05"), AT["e1_05"], 1.30, .08); aired("e1_06", AT["e1_06"], 1.55, 120, 8000, 1.2, .82, .16, .0008); put(voice("e1_07"), AT["e1_07"], 1.60, .07); put(voice("e1_08"), AT["e1_08"], 1.35, .22); put(voice("e1_09"), AT["e1_09"], 1.35, .05); put(voice("e1_10"), AT["e1_10"], 1.35, .07); aired("again", AT["again"], 1.5, 380, 3200, 3.6, .0, .5, .006)
# ---- the radio itself
hum(.95, 33.4, .0035); crackle(.62, 33.4, .16); tuning(.55, .75, 2600, 700, .16); tuning(10.45, .45, 900, 1900, .09); tuning(32.45, .95, 1500, 260, .22); hum(48.6, 53.75, .006); crackle(48.5, 53.75, .24); tuning(48.5, .7, 2400, 800, .20)
for t in (.60, 48.50): sfx("latch", t, .55, .1, a=0, d=.16, rate=1.3)
sfx("kick_soft", 33.38, .7, .3, hi=300); sfx("latch", 33.38, .4, .2, d=.16)
# ---- the night
bed("rain", 0, 54.65, .20, [(0, 1.2), (1, .75), (5, .55), (16.5, .55), (21, .6), (33.4, .7), (33.9, 1.2), (34.7, .55), (47.6, .45), (48.4, .35), (53.6, .5), (54.5, .5), (54.65, 0)]); bed("rain_roof", 0, 54.5, .07); bed("rain", 54.9, 60, .11); bed("wind", 32.5, 41, .07, [(32.5, 0), (33.4, 1), (36, .5), (41, 0)], lo=120)
sfx("thunder_crack", .10, .85, .15); sfx("thunder_roll", .35, .45, .2); sfx("thunder_roll", 24.6, .28, .2); sfx("thunder_crack", 33.95, .35, .2)
# ---- people
sfx("cloth", 5.0, .2, .05, d=.7); gasp(7.0, .0001, 0, .1); sfx("cloth", 30.45, .16, .05, d=.6)
for i, t in enumerate((34.25, 34.85, 35.5)): step(t, .26, i, .1, .85, 0)
sfx("creak", 33.92, .9, .35, a=.1, d=1.3, rate=.95); sfx("cloth", 41.6, .25, .05, d=.8); gasp(51.35, .0001, 0, .1); sfx("gasps", 51.25, .5, .15, a=0, d=.7, rate=.72, lo=150)
# ---- Maa: water, glass and a cold breath
for t0, t1 in ((16.85, 21.35), (23.95, 30.5), (50.7, 53.75)): bed("drops", t0, t1, .11, rev=.6); bed("wine_glass", t0, t1, .035, bus=mu, rev=.6)
sfx("crystal_2", 2.28, .22, .6, bus=mu); sfx("timp_hit", 2.28, .40, .35, bus=mu)
for t in (8.0, 16.85, 23.97, 50.72): sfx("timp_hit", t, .62, .35, bus=mu); sfx("crystal_1", t + .03, .24, .6, bus=mu); sfx("squelch", t + .25, .28, .4, a=1.0, d=.35, rate=.8)
for t in (15.15, 22.7): sfx("cymbal_swell", t, .22, .4, bus=mu, d=1.5)
sfx("squelch", 26.55, .40, .3, .3, a=1.6, d=.4, rate=.75); sfx("cloth", 26.45, .30, .2, .3, d=.7, rate=.8)
# ---- music
bed("cello_trem_E", 0, 4.95, .17, [(0, 1.2), (1.1, .5), (4.6, .7), (4.95, .2)], **M); sfx("timp_hit", .10, .75, .3, bus=mu); bed("cello_D", 4.9, 16.6, .13, [(4.9, 0), (5.6, .8), (10.3, 1), (11, .55), (15.5, .7), (16.6, 1.1)], **M); sfx("harp_D2", 7.3, .25, .5, bus=mu)
# her lullaby: four notes that come back whenever she is kind
for t, n, g in ((17.35, "harp_D4", .15), (18.5, "harp_A4", .14), (19.55, "harp_C5", .12), (20.5, "harp_A4", .14), (26.9, "harp_D4", .14), (28.0, "harp_A4", .13), (29.1, "harp_C5", .11), (30.0, "harp_A4", .10), (39.0, "harp_D4", .13), (40.0, "harp_A4", .13), (40.9, "harp_E5", .10), (55.3, "harp_D4", .20), (56.0, "harp_A4", .19), (56.7, "harp_C5", .17), (57.5, "harp_A4", .17), (58.4, "harp_D4", .15)): sfx(n, t, g, .6, bus=mu)
bed("viola_D", 16.6, 30.5, .07, **M); bed("cello_C", 21.3, 30.6, .14, [(21.3, .2), (23.9, .7), (24.2, 1.2), (26.3, .8), (30.2, 1.1), (30.6, .3)], **M); heart(24.2, 30.4, .78, .32); bed("cello_trem_F", 30.5, 33.45, .19, [(30.5, .25), (32.6, .45), (33.3, 1.6), (33.4, 0), (33.45, 0)], **M)
bed("cello_D", 38.4, 48.0, .11, [(38.4, 0), (39.4, .8), (44, .8), (46.5, 1.1), (47.9, .1), (48, 0)], **M); bed("cello_trem_D", 48.5, 53.7, .25, [(48.5, .2), (50.6, .7), (52.6, 1.1), (53.5, 1.6), (53.55, 0), (53.7, 0)], **M); bed("violins_trem_B", 51.3, 53.6, .11, [(51.3, .1), (53.4, 1.5), (53.5, 0), (53.6, 0)], **M); heart(50.9, 53.3, .52, .5)
for n, g, k in (("scream", 1.25, {}), ("scream_high", .8, {}), ("scream", .8, dict(rate=.70))): sfx(n, 53.76, g, .1, d=.86, **k)
sfx("timp_hit", 53.76, .95, .1, bus=mu, d=.88); sfx("gong", 53.76, .5, .1, bus=mu, d=.86); tuning(53.76, .85, 3000, 500, .25)
sfx("gong_soft", 55.05, .45, .5, bus=mu); bed("cello_D", 55.0, 60, .18, [(55, 0), (55.6, 1), (59, .8), (60, 0)], **M)
fx += hiss[:, None]
mixkit.fx, mixkit.fxw, mixkit.mu = fx, fxw, mu
mixkit.finish([(0, 1), (33.42, 1), (33.50, .12), (33.86, .12), (33.92, 1), (47.6, 1), (47.95, .35), (48.45, .35), (48.5, 1), (53.52, 1), (53.58, .06), (53.74, .06), (53.76, 1), (54.62, 1), (54.66, 0), (54.98, 0), (55.04, 1), (60, 1)])
