"""Builds the cast from MakeHuman's CC0 base mesh, shape targets, rig and eye (assets only, none of its program code).
human.py PATH_TO/makehuman/data OUT_DIR  ->  one .bin + .json per person, hair strands included."""
import sys, os, json, numpy as np
from scipy.spatial import cKDTree
D, OUT = sys.argv[1], sys.argv[2]; rng = np.random.default_rng(7)
V, VT, F, grp = [], [], [], None
for l in open(f"{D}/3dobjs/base.obj"):
    p = l.split()
    if not p: continue
    if p[0] == "v": V.append([float(x) for x in p[1:4]])
    elif p[0] == "vt": VT.append([float(x) for x in p[1:3]])
    elif p[0] == "g": grp = p[1]
    elif p[0] == "f": F.append((grp, [[int(x) - 1 for x in q.split("/")[:2]] for q in p[1:]]))
V, VT = np.array(V), np.array(VT); N = len(V)
def target(rel):
    d = np.zeros((N, 3))
    for l in open(f"{D}/targets/{rel}.target"):
        if l[0] != "#" and l.strip(): a = l.split(); d[int(a[0])] = [float(x) for x in a[1:4]]
    return d
def eyes():
    rows, scale, on = [], {}, False
    for l in open(f"{D}/eyes/high-poly/high-poly.mhclo"):
        a = l.split()
        if not a: continue
        if a[0].endswith("_scale"): scale["xyz".index(a[0][0])] = (int(a[1]), int(a[2]), float(a[3]))
        elif a[0] == "verts": on = True
        elif on and len(a) == 9: rows.append([float(x) for x in a])
        elif on and len(a) == 1: rows.append([float(a[0]), 0, 0, 1, 0, 0, 0, 0, 0])
        elif on: break
    vt, f = [], []
    for l in open(f"{D}/eyes/high-poly/high-poly.obj"):
        p = l.split()
        if p and p[0] == "vt": vt.append([float(x) for x in p[1:3]])
        elif p and p[0] == "f": f.append([[int(x) - 1 for x in q.split("/")[:2]] for q in p[1:]])
    return np.array(rows), scale, np.array(vt), f
EYE = eyes()
RIG = json.load(open(f"{D}/rigs/default.mhskel")); W = json.load(open(f"{D}/rigs/default_weights.mhw"))["weights"]
KEEP = [b for b in RIG["bones"] if b.split(".")[0] in ("root","spine01","spine02","spine03","spine04","spine05","neck01","neck02","neck03","head","jaw","eye","clavicle","shoulder01","upperarm01","upperarm02","lowerarm01","lowerarm02","wrist","pelvis","upperleg01","upperleg02","lowerleg01","lowerleg02","foot") or b.startswith("finger") or b.startswith("metacarpal")]
def up(b):
    while b not in KEEP: b = RIG["bones"][b]["parent"]
    return b
order = []
def walk(b):
    order.append(b)
    for c in KEEP:
        p = RIG["bones"][c]["parent"]
        if p and up(p) == b: walk(c)
walk("root"); BI = {b: i for i, b in enumerate(order)}; WM = np.zeros((N, len(order)))
for b, l in W.items():
    for i, w in l: WM[int(i), BI[up(b)]] += w
def smooth(x, a, b): t = np.clip((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t)
def mag(*names): d = sum(np.linalg.norm(target(n), axis=1) for n in names); return np.clip(d/np.percentile(d[d > 0], 92), 0, 1)
U = "expression/units/caucasian/"
MORPH = {"open": [("mouth-open", 1)], "blinkL": [("eye-left-closure", 1)], "blinkR": [("eye-right-closure", 1)], "wide": [("eye-left-opened-up", 1), ("eye-right-opened-up", 1)], "sad": [("eyebrows-left-inner-up", 1), ("eyebrows-right-inner-up", 1)], "up": [("eyebrows-left-up", 1), ("eyebrows-right-up", 1)], "down": [("eyebrows-left-down", 1), ("eyebrows-right-down", 1)], "frown": [("mouth-depression", 1)], "smile": [("mouth-corner-puller", 1)], "round": [("mouth-pursing", 1)], "part": [("mouth-part-later", 1)], "squint": [("eye-left-slit", 1), ("eye-right-slit", 1)], "grim": [("mouth-retraction", .7), ("mouth-depression-retraction", .8)], "sneer": [("nose-left-elevation", 1), ("nose-right-elevation", 1), ("mouth-upward-retraction", .7)], "press": [("mouth-compression", 1)]}
MD = {k: sum(target(U + n)*w for n, w in v) for k, v in MORPH.items()}
M = {"lips": mag("mouth/mouth-upperlip-volume-incr", "mouth/mouth-lowerlip-volume-incr"), "bag": mag("eyes/l-eye-bag-incr", "eyes/r-eye-bag-incr"), "cheek": mag("cheek/l-cheek-volume-incr", "cheek/r-cheek-volume-incr")}
def normals(P, tri):
    n = np.zeros_like(P); f = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
    for k in range(3): np.add.at(n, tri[:, k], f)
    return n/np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
quads = lambda fs: np.array([[f[a][0] for a in t] for f in fs for t in ((0, 1, 2), (0, 2, 3))[:len(f) - 2]])
BODY = [f for g, f in F if g == "body"]; TIGHT = [f for g, f in F if g == "helper-tights"]; SKIRT = [f for g, f in F if g == "helper-skirt"]
def group(prefix): return [f for g, f in F if prefix in g and "joint" not in g]

def strands(P, tri, hp, sc, spec, name):
    """Hair: roots scattered over the scalp, combed along it, pushed out of the skull, pulled down by gravity."""
    nn = normals(P, tri); tree = cKDTree(P[:13380]); out = []
    a = np.linalg.norm(np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]), axis=1)
    def scatter(mask, n):
        w = a*mask[tri].mean(1); t = rng.choice(len(tri), n, p=w/w.sum()); r = np.sort(rng.random((n, 2)), axis=1); b = np.c_[r[:, 0], r[:, 1] - r[:, 0], 1 - r[:, 1]]
        return (P[tri[t]]*b[:, :, None]).sum(1), (nn[tri[t]]*b[:, :, None]).sum(1)
    def grow(root, nor, comb, length, seg, lift, grav, width, clump=.35, limp=.0, keep=0.):
        n = len(root); p = root - nor*.01*sc; d = comb(root, nor)*1. + nor*lift; d /= np.linalg.norm(d, axis=1, keepdims=True); L = length*(.72 + .5*rng.random(n)); pts = [p]; lead = rng.choice(n, max(1, n//28), replace=False); _, c = cKDTree(root[lead]).query(root); ph = rng.random((n, 3))*6.28
        for s in range(seg):
            u = (s + 1)/seg; g = np.array([0, -1., 0])*grav*(u**limp if limp else 1); q = comb(p, None); d = d*.62 + .38*q*(1 - min(1, grav)*u) + g*u*.8 + .05*np.sin(ph + u*5); d /= np.linalg.norm(d, axis=1, keepdims=True); p = p + d*(L/seg)[:, None]
            dist, i = tree.query(p); o = ((p - P[i])*nn[i]).sum(1); push = np.clip(.055*sc*(.5 + .8*rng.random(n)) + .13*(1 - smooth(p[:, 1], hp[1] - 2.3*sc, hp[1] - 1.7*sc)) - o, 0, None)*(dist < 1.2*sc); p = p + nn[i]*push[:, None]; pts.append(p)
        A = np.stack(pts, 1); k = (np.linspace(0, 1, seg + 1)**1.3*clump)[None, :, None]; A = A*(1 - k) + A[lead][c]*k + 0
        if keep:  # long hair stays on its own side and hangs beside the throat
            sg = np.where(root[:, 0] >= 0, 1., -1.)[:, None]; lo = keep*sc*(.80 + .45*rng.random(n))[:, None]*(1 - smooth(A[:, :, 1], hp[1] - 2.1*sc, hp[1] - .7*sc)); x = A[:, :, 0]*sg; A[:, :, 0] = sg*(lo + np.logaddexp(0, (x - lo)/(.08*sc))*.08*sc)*(lo > 1e-6) + A[:, :, 0]*(lo <= 1e-6)
        return A, np.full(n, width)
    for s in spec: out.append(grow(*scatter(s["mask"], s["n"]), s["comb"], s["len"]*sc, s["seg"], s["lift"], s["grav"], s["w"]*sc, s.get("clump", .35), 0., s.get("keep", 0.)))
    return out

def noseB_(P, eye, mouth): k = (np.abs(P[:13380, 0]) < .2) & (P[:13380, 1] < eye[1]) & (P[:13380, 1] > mouth[1]); i = np.where(k)[0]; return i[P[i, 2].argmax()]
V_nose = lambda P, i: P - P[i]
def mouth_inside(tri, n=14):
    """Skin inside the mouth and nostrils: points from which no ray gets out into the open (measured on the plain base face)."""
    nn = normals(V, tri).astype("f4"); v = V.astype("f4"); ids = np.where((np.abs(v[:13380, 0]) < .55) & (v[:13380, 1] > 6.0) & (v[:13380, 1] < 7.2) & (v[:13380, 2] > .3))[0]; c = v[tri].mean(1); T = v[tri[(np.abs(c[:, 0]) < 1.1) & (c[:, 1] > 5.5) & (c[:, 1] < 7.9) & (c[:, 2] > -.6)]]
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; k = np.arange(n) + .5; ph = np.pi*(1 + 5**.5)*k; zz = 1 - k/n*.85; loc = np.c_[np.sqrt(1 - zz**2)*np.cos(ph), np.sqrt(1 - zz**2)*np.sin(ph), zz].astype("f4"); free = np.zeros(len(ids))
    for m, i in enumerate(ids):
        w = nn[i]; a = np.cross([0, 1., 0] if abs(w[1]) < .9 else [1., 0, 0], w); a /= np.linalg.norm(a); D = (loc @ np.stack([a, np.cross(w, a), w])).astype("f4"); o = v[i] + w*.012 - T[:, 0]; q = np.cross(o, e1); tt = (e2*q).sum(1)
        pv = np.cross(D[:, None], e2[None]); det = (pv*e1).sum(2); det = np.where(np.abs(det) < 1e-9, 1e-9, det); u = (pv*o).sum(2)/det; w_ = (D @ q.T)/det; t = tt/det; free[m] = (~((u >= 0) & (w_ >= 0) & (u + w_ <= 1) & (t > 1e-4)).any(1)).mean()
    return ids[free < .10]

def build(name, gender, ages, race=(.34, .22, .44), body="averagemuscle-averageweight", extra=(), height=None, hair="boy", cloth="kurta", prop=.5, toon=None):
    if toon: extra = list(extra) + [(U + f"eye-{s}-opened-up", toon["open"]) for s in ("left", "right")]
    P = V.copy(); sex = {"m": "male", "f": "female"}[gender]
    for age, w in ages.items():
        for r, rw in zip(("caucasian", "african", "asian"), race): P += target(f"macrodetails/{r}-{sex}-{age}")*w*rw
        P += target(f"macrodetails/universal-{sex}-{age}-{body}")*w
        if prop: P += target(f"macrodetails/proportions/{sex}-{age}-{body}-idealproportions")*w*prop
        if height: P += target(f"macrodetails/height/{sex}-{age}-{body}-{height[0]}height")*w*height[1]
    for n, w in extra: P += target(n)*w
    tri = quads(BODY); nb = normals(P, tri); joint = {k: P[v].mean(0) for k, v in RIG["joints"].items()}; eL, eR = joint["eye.L____head"], joint["eye.R____head"]; eye = (eL + eR)/2; top = P[:13380, 1].max(); sc = (top - eye[1])/1.12
    solid = bool(toon and toon.get("sculpt")); fine = toon is None; deco = fine or solid
    hc = np.array([0, eye[1] + .28*sc, joint["head____head"][2] + .15*sc]); q = (P - hc)/sc; az = np.arctan2(q[:, 0], q[:, 2]); rr = np.hypot(q[:, 0], q[:, 2]); el = np.arctan2(q[:, 1], rr); aa = np.abs(az)
    # hairline: forehead, temple, over the ear, nape
    line = np.interp(aa, [0, .45, .75, 1.05, 1.30, 1.62, 1.9, 2.3, 3.15], [.42, .42, .36, .18, -.05, -.02, -.42, -.80, -.86] if not solid else [.46, .44, .30, .02, -.20, -.10, -.45, -.80, -.86]); nz = .03*np.sin(az*23) + .02*np.sin(az*51 + 1); scalp = smooth(el + nz, line - .03, line + .10)*(P[:, 1] > eye[1] - 1.3*sc); scalp[13380:] = 0
    ear = np.zeros(N)
    for s in "lr": ear = np.maximum(ear, mag(f"ears/{s}-ear-scale-incr"))
    scalp *= 1 - (smooth(ear, .45, .7) if solid else smooth(ear, .12, .3))
    brow = np.zeros(N)
    for s, e in (("L", eL), ("R", eR)):
        x = np.abs(P[:, 0] - 0)/abs(e[0]); y = (P[:, 1] - e[1])/sc; side = np.sign(P[:, 0]) == np.sign(e[0]); c = np.interp(x, [.35, .75, 1.25, 1.75], [.265, .315, .325, .265]); brow = np.maximum(brow, side*(smooth(x, .36, .55)*(1 - smooth(x, 1.42, 1.62)))*(1 - smooth(np.abs(y - c), .005, .055 if gender == "m" else .035))*(P[:, 2] > eye[2] - .3*sc))
    brow[13380:] = 0; mouth = P[M["lips"] > .6].mean(0); lipT = P[M["lips"] > .6][:, 1].max(); noseB = P[:13380][np.abs(P[:13380, 0]) < .1][:, 2].argmax()
    mus = smooth(P[:, 1], lipT - .02*sc, lipT + .05*sc)*(1 - smooth(P[:, 1], lipT + .12*sc, lipT + .18*sc))*(1 - smooth(np.abs(P[:, 0])/sc, .30, .44))*(P[:, 2] > mouth[2] - .35*sc)*(1 - smooth(M["lips"], .25, .5)); mus[13380:] = 0
    stub = smooth(-(P[:, 1] - lipT)/sc, -.25, .05)*(P[:, 1] > joint["jaw____tail"][1] - .5*sc)*(aa < 1.4)*(1 - smooth(M["lips"], .2, .5)); stub[13380:] = 0
    rows, es, evt, ef = EYE; vi = rows[:, :3].astype(int); b = rows[:, 3:6]; o = rows[:, 6:9]; s = np.array([abs(P[es[k][0]][k] - P[es[k][1]][k])/es[k][2] for k in range(3)]); E = (P[vi]*b[:, :, None]).sum(1) + o*s; D_ = MD
    if toon:  # cartoon proportions: one smooth warp moves skin, eyes, bones and expressions together
        T, nk, er = toon, joint["neck02____head"].copy(), np.ptp(E[E[:, 0] > 0][:, 1])/2; cL, cR = E[E[:, 0] > 0].mean(0), E[E[:, 0] <= 0].mean(0); chin = P[:13380][(np.abs(P[:13380, 0]) < .15) & (P[:13380, 1] < mouth[1]) & (P[:13380, 2] > mouth[2] - .35*sc)][:, 1]; ch = max(chin[chin > mouth[1] - .9*sc].min(), mouth[1] - .8*sc); nose = P[:13380][noseB_(P, eye, mouth)]
        def warp(p):
            p = p.copy()
            def ball(c, r0, r1, k, ax=(1, 1, 1)): d = np.linalg.norm(p - c, axis=1); f = 1 - smooth(d, r0, r1); return (p - c)*(f*k)[:, None]*np.array(ax)
            p += ball(nose, .10*sc, .42*sc, T["nose"]); p += ball(mouth, .25*sc, .75*sc, T["mouth"], (.55, 1.5, .4))
            sh = np.array([T["apart"]*er, .10*er, .06*er]); g = np.zeros_like(p)
            for c, sd in ((cL, 1), (cR, -1)): d = np.linalg.norm((p - c)*[1, 1, .8], axis=1); f = (1 - smooth(d, 1.02*er, 3.5*er))*smooth(p[:, 0]*sd, -.15*er, .95*er); g += ((p - c)*T["eye"] + sh*[sd, 1, 1])*f[:, None]
            p += g; low = 1 - smooth(p[:, 1], ch - .1*sc, eye[1] - .1*sc); hd = smooth(p[:, 1], nk[1], ch + .1*sc); p[:, 0] *= 1 + hd*(T["jaw"]*low + T["skull"]*smooth(p[:, 1], eye[1] - .2*sc, eye[1] + .6*sc))
            f = smooth(p[:, 1], nk[1] - .25*sc, nk[1] + .55*sc); thin = smooth(p[:, 1], nk[1] - .9*sc, nk[1])*(1 - smooth(p[:, 1], ch - .35*sc, ch + .05*sc)); near = np.hypot(p[:, 0], p[:, 2] - nk[2]) < 1.2*sc
            q = nk + (p - nk)*(1 + T["head"]*f)[:, None]; q[:, 0] = np.where(near, q[:, 0]*(1 - .22*thin), q[:, 0]); return q
        W0 = warp(P); D_ = {k: (warp(P + d) - W0)*T.get("expr", 1.0) for k, d in MD.items()}; D_ = {k: d*T.get("boost", {}).get(k, 1.) for k, d in D_.items()}; E = warp(E); joint = {k: warp(v[None])[0] for k, v in joint.items()}; joint["eye.L____head"], joint["eye.R____head"] = E[E[:, 0] > 0].mean(0), E[E[:, 0] <= 0].mean(0); P = W0; k_ = (1 + T["head"])
        dd = np.minimum(np.linalg.norm(P - joint["eye.L____head"], axis=1), np.linalg.norm(P - joint["eye.R____head"], axis=1))/(er*k_); wgt = smooth(dd, *T.get("relax", (1.9, 2.6)))*(1 - smooth(dd, 4.2, 5.5))*(1 - smooth(M["lips"], .05, .3))*(P[:, 2] > joint["head____head"][2] + .3*sc)*(1 - smooth(-np.linalg.norm(V_nose(P, noseB_(P, E.mean(0), warp(mouth[None])[0])), axis=1)/sc, -.55, -.35))*T.get("soft", .6); wgt[13380:] = 0
        ea, eb = np.r_[tri[:, 0], tri[:, 1], tri[:, 2]], np.r_[tri[:, 1], tri[:, 2], tri[:, 0]]; cnt = np.maximum(np.bincount(ea, minlength=N), 1)[:, None]
        for _ in range(T.get("passes", 40)): av = np.zeros_like(P); np.add.at(av, ea, P[eb]); P = P + (av/cnt - P)*(wgt*.6)[:, None]
        eL, eR = joint["eye.L____head"], joint["eye.R____head"]; eye = (eL + eR)/2; top = P[:13380, 1].max(); sc = (top - eye[1])/1.12; hc = np.array([0, eye[1] + .28*sc, joint["head____head"][2] + .15*sc])
    nb = normals(P, tri)
    def tang(v, p):
        r = p - hc; r = r/np.linalg.norm(r, axis=1, keepdims=True); v = v - r*(v*r).sum(1, keepdims=True); return v/np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6)
    side = lambda p: np.where(p[:, 0] > 0, 1., -1.)
    def boy(p, n):  # crown whorl, fringe falling forward and across
        r = (p - hc)/sc; v = np.c_[r[:, 0]*1.0 - .45*(r[:, 2] > 0), -.25 - .5*(r[:, 2] < 0), r[:, 2] + .55]; return tang(v, p)
    def back(p, n): r = (p - hc)/sc; return tang(np.c_[.25*r[:, 0] + .10, -.15 + 0*r[:, 0], -np.ones(len(p))], p)
    def part(p, n): r = (p - hc)/sc; return tang(np.c_[side(p)*(1.2 - .5*np.abs(r[:, 0])), -1.5 - 0*r[:, 0], -.75 + 0*r[:, 0]], p)
    def browc(p, n): return np.c_[side(p)*1., .25 - .55*np.abs(p[:, 0])/abs(eL[0]) + 0*p[:, 1], -.25*np.abs(p[:, 0])/abs(eL[0])]
    def down(p, n): return np.c_[side(p)*.45, -1. + 0*p[:, 1], .12 + 0*p[:, 0]]
    def down2(p, n): r = (p - hc)/sc; return tang(np.c_[r[:, 0]*.9 + .15*side(p), -.9 - 0*r[:, 0], r[:, 2]*.9 + .1], p)
    mouthN = P[M["lips"] > .6].mean(0); lipN = P[M["lips"] > .6][:, 1].max()
    spec = {"boy": [dict(mask=scalp, n=9000, comb=boy, len=.62, seg=7, lift=.55, grav=.35, w=.0125, clump=.5)], "man": [dict(mask=scalp, n=8500, comb=back, len=.60, seg=6, lift=.10, grav=.16, w=.012, clump=.35)], "long": [dict(mask=scalp, n=9000, comb=part, len=4.6, seg=18, lift=.05, grav=2.6, w=.015, clump=.55)], "old": [dict(mask=scalp*smooth(aa, .7, 1.2), n=4200, comb=back, len=.35, seg=5, lift=.3, grav=.2, w=.011)]}[hair]
    spec.append(dict(mask=brow, n=430 if gender == "m" else 380, comb=browc, len=.070, seg=3, lift=.12, grav=0., w=.0060, clump=.1))
    if fine:
        m_ = {"boy": (1.9, .72, .42), "man": (1.9, .72, .28), "long": (1.7, .70, .72), "old": (1.6, .75, .3)}[hair]; spec[0]["n"] = int(spec[0]["n"]*m_[0]); spec[0]["w"] *= m_[1]; spec[0]["clump"] = m_[2]
        if hair == "long": spec[0]["keep"] = .62
        if hair != "old": spec.insert(1, dict(spec[0], n=420, lift=spec[0]["lift"] + .35, clump=.0, len=spec[0]["len"]*.8, w=spec[0]["w"]*.7))  # flyaways
    if toon:  # thick painted locks instead of fine strands
        for q_, k_ in zip(spec, (.30, 1.25)): q_["n"] = int(q_["n"]*k_); q_["w"] *= 2.7 if q_ is spec[0] else 1.7; q_["clump"] = .78 if q_ is spec[0] else .1; q_["len"] *= 1.05
    if hair in ("man", "old"): spec.append(dict(mask=mus, n=1300, comb=down, len=.075, seg=3, lift=.15, grav=.35, w=.0065, clump=.15))
    extra_parts = []
    if toon and toon.get("bald"): yy_ = (P[:, 1] - hc[1])/sc; print("scalp height", np.percentile(yy_[scalp > .5], [0, 25, 50, 75, 100]).round(2)); scalp = scalp*(1 - smooth(yy_, .45, .62))
    if toon and toon.get("sculpt"):
        L_ = {"boy": dict(n=620, len=.66, seg=9, lift=.36, grav=.32, w=.105), "man": dict(n=620, len=.50, seg=8, lift=.16, grav=.10, w=.095), "long": dict(n=420, len=4.4, seg=20, lift=.05, grav=2.6, w=.115), "old": dict(n=90, len=.35, seg=6, lift=.3, grav=.2, w=.1)}[hair] | toon.get("locks", {}); H = []
        for s_ in strands(P, tri, hc, sc, [dict(mask=scalp, comb=toon.get("comb") and {"up": lambda p, n: tang(np.c_[(p[:, 0]/sc)*.8, 1.0 + 0*p[:, 1], -.35 + 0*p[:, 0]], p) + np.array([0, .8, -.1]), "bun": lambda p, n: tang(np.c_[-.2*p[:, 0]/sc, .25 + 0*p[:, 1], -1. + 0*p[:, 0]], p), "fall": down2}[toon["comb"]] or spec[0]["comb"], clump=0., **L_)], name): H.append((s_[0], s_[1], 1))
        if toon.get("wet"):  # thin wet strands across the face
            fm = scalp*(P[:, 2] > hc[2] + .2*sc)*(np.abs(P[:, 0]) < .8*sc); H += [(s_[0], s_[1], 1) for s_ in strands(P, tri, hc, sc, [dict(mask=fm, comb=down2, n=30, len=2.7, seg=20, lift=.02, grav=1.5, w=.034, clump=0.)], name)]
        front = np.where((P[:13380, 2] > hc[2] + .1*sc) & (P[:13380, 1] > mouthN[1] - 1.2*sc))[0]; nb2 = normals(P, tri); ftree = cKDTree(P[front])
        def proj(x, y):
            r2 = (P[front, 0] - x)**2 + (P[front, 1] - y)**2; zm = P[front, 2][r2 < max((.10*sc)**2, np.sort(r2)[4])].max(); w = np.exp(-r2/(2*(.05*sc)**2))*np.exp(-np.clip(zm - P[front, 2], 0, None)/(.05*sc)); w /= max(w.sum(), 1e-12); n = (nb2[front]*w[:, None]).sum(0); return np.array([x, y, (P[front, 2]*w).sum()]), n/np.linalg.norm(n)
        def sausage(nm, path, width, thick, lift):  # a soft tapered shape lying on the face
            pn = [proj(*q_) for q_ in path]; C_ = np.array([a for a, _ in pn]); Nn = np.array([b_ for _, b_ in pn]); Tn = np.gradient(C_, axis=0); Tn /= np.linalg.norm(Tn, axis=1, keepdims=True); B_ = np.cross(Nn, Tn); m, r_ = len(path), 10; Q, fs = [], []
            for i in range(m):
                for j in range(r_): a = j/r_*2*np.pi; Q.append(C_[i] + Nn[i]*(lift + thick[i]*np.sin(a)) + B_[i]*width[i]*np.cos(a))
            for i in range(m - 1):
                for j in range(r_): a, b_, c_, d = i*r_ + j, i*r_ + (j + 1) % r_, (i + 1)*r_ + (j + 1) % r_, (i + 1)*r_ + j; fs.append([(a, a), (d, d), (c_, c_), (b_, b_)])
            extra_parts.append((nm, np.array(Q), fs))
        eR_ = er*(1 + toon["eye"])*(1 + toon["head"]); bt = toon.get("brow", 1.); u = np.linspace(0, 1, 14); tp = np.sqrt(np.clip(np.sin(np.pi*np.clip(u*.96 + .03, 0, 1)), 0, 1))*(1 - .45*u)
        for s_ in (1, -1):
            cx = abs(eL[0]); x = s_*(cx + eR_*(-.95 + 2.05*u)); y = eL[1] + eR_*(toon.get("browy", 1.42) + toon.get("arch", .30)*np.sin(np.pi*np.clip(u*.9 + .08, 0, 1)) + toon.get("tilt", -.10)*(u - .3)); sausage("brow", np.c_[x, y], .085*sc*bt*tp, .035*sc*bt*tp, .02*sc)
        if toon.get("crop"):  # keep the fringe above the eyebrows, so that they can be seen
            lim = eL[1] + eR_*(toon.get("browy", 1.42) + toon["crop"]); rg = np.random.default_rng(5)
            def crop(a):
                a = a.copy(); tip, root = a[:, -1], a[:, 0]; fr_ = (tip[:, 2] > hc[2] + .25*sc) & (np.abs(tip[:, 0]) < .58*sc) & (tip[:, 1] < lim); l_ = lim + rg.uniform(-.10, .22, len(a))*eR_; k_2 = np.where(fr_, np.clip((root[:, 1] - l_)/np.maximum(root[:, 1] - tip[:, 1], 1e-6), .38, 1), 1.); a = root[:, None] + (a - root[:, None])*k_2[:, None, None]; return a[k_2 > .52]
            H = [(crop(a), w_, h_) for a, w_, h_ in H]
        if toon.get("tidy"):  # nothing hangs over the face
            H = [(a[~(((a[:, :, 2] > hc[2] + .35*sc) & (np.abs(a[:, :, 0]) < toon["tidy"]*sc) & (a[:, :, 1] < eL[1] + 1.6*eR_)).any(1))], w_, h_) for a, w_, h_ in H]
        if hair in ("man", "old"):
            mw = toon.get("stache", 1.)
            for s_ in (1, -1): x = s_*sc*(.015 + .36*u*mw); y = lipN + sc*(.10 - .15*u**2*mw + .22*toon.get("curl", 0)*u**4); sausage("stache", np.c_[x, y], .085*sc*tp*mw, .075*sc*tp, .045*sc)
    else: H = [(a, w, 0) for a, w in strands(P, tri, hc, sc, spec, name)]
    # clothes: the offset hull, loosened, smoothed, with gathered folds
    def garment(faces, keep, off, it, fold):
        t = quads(faces); ids = np.unique(t); n = normals(P, t); Q = P + n*off; nb_ = [[] for _ in range(N)]
        for f in t:
            for a in range(3): nb_[f[a]].append(f[(a + 1) % 3]); nb_[f[(a + 1) % 3]].append(f[a])
        for _ in range(it): R = Q.copy(); R[ids] = [Q[nb_[i]].mean(0)*.6 + Q[i]*.4 for i in ids]; Q = R
        back_ = P + n*off*.55; o = ((Q - back_)*n).sum(1, keepdims=True); Q = Q + n*np.clip(-o, 0, None)
        Q += n*fold*(np.sin(Q[:, :1]*5 + Q[:, 1:2]*2.2) + .7*np.sin(Q[:, 1:2]*7 - Q[:, :1]*3) + .5*np.sin(Q[:, 2:3]*9 + Q[:, 1:2]*4))
        k = keep(P); return Q, [f for f in faces if all(k[i[0]] for i in f)]
    wr = np.minimum(np.linalg.norm(P - joint["wrist.L____head"], axis=1), np.linalg.norm(P - joint["wrist.R____head"], axis=1)); el_ = {s: joint[f"lowerarm01.{s}____head"] for s in "LR"}; ux = abs(el_["L"][0]); hip = joint["root____head"][1]; neck = joint["neck01____head"]
    collar = lambda Q: np.linalg.norm((Q - neck - np.array([0, .25, .25])*sc)*[1, 1.0, .9], axis=1) > .62*sc
    shirt, sf = garment(TIGHT, lambda Q: collar(Q) & (Q[:, 1] > hip - (.1 if cloth != "blouse" else .2)) & (np.abs(Q[:, 0]) < (ux*.72 if cloth == "blouse" else abs(joint["wrist.L____head"][0])*.965)), .10 if cloth == "blouse" else .17, 3, .012 if cloth == "blouse" else .03)
    pant, pf = garment(TIGHT, lambda Q: (Q[:, 1] < hip + .6) & (np.abs(Q[:, 0]) < 2.6), .12, 3, .02); skirt, kf = garment(SKIRT, lambda Q: Q[:, 1] < hip + 1.2, .10, 2, .04)
    piping = []
    par = {}
    def root_(a):
        while par.setdefault(a, a) != a: a = par[a]
        return a
    for f in sf:
        for i in f[1:]: par[root_(i[0])] = root_(f[0][0])
    sz = {}
    for f in sf: r_ = root_(f[0][0]); sz[r_] = sz.get(r_, 0) + 1
    big = max(sz, key=sz.get); sf = [f for f in sf if root_(f[0][0]) == big]
    neckloop = None; SW = WM.copy()
    if deco:  # cloth bends more softly than skin
        e_ = np.array([(f[j][0], f[(j + 1) % len(f)][0]) for f in sf for j in range(len(f))]); deg = np.maximum(np.bincount(e_.ravel(), minlength=len(SW)), 1)[:, None]; on = np.unique(e_)
        if cloth == "blouse": k_ = smooth(np.abs(shirt[:, 0]), 1.3, 1.8)[:, None]*.75; shirt = shirt*(1 - k_) + P[:len(shirt)]*k_ if len(shirt) <= len(P) else shirt
        for _ in range(45): acc = np.zeros_like(SW); np.add.at(acc, e_[:, 0], SW[e_[:, 1]]); np.add.at(acc, e_[:, 1], SW[e_[:, 0]]); SW[on] = (.4*SW + .6*acc/deg)[on]
    if deco:  # clean, piped edges on neck, cuffs and hem
        cnt_ = {}
        for f in sf:
            ids = [i[0] for i in f]
            for a, b_ in zip(ids, ids[1:] + ids[:1]): k = (min(a, b_), max(a, b_)); cnt_[k] = cnt_.get(k, 0) + 1
        moved = []; nxt = {}
        for (a, b_), c_ in cnt_.items():
            if c_ == 1: nxt.setdefault(a, []).append(b_); nxt.setdefault(b_, []).append(a)
        seen = set()
        for st in nxt:
            if st in seen or len(nxt[st]) != 2: continue
            loop = [st]; seen.add(st); cur = nxt[st][0]
            while cur not in seen: seen.add(cur); loop.append(cur); cur = next((x for x in nxt[cur] if x not in seen), cur)
            if len(loop) < 16: continue
            q_ = shirt[loop].copy()
            for _ in range(36): q_ = .5*q_ + .25*np.roll(q_, 1, 0) + .25*np.roll(q_, -1, 0)
            _, ci = cKDTree(P[:13380]).query(q_, k=5); out_ = ((q_[:, None] - P[ci])*nb[ci]).sum(2).min(1); push_ = np.clip(.13 - out_, 0, None)
            for _ in range(6): push_ = np.maximum(push_, .5*push_ + .25*np.roll(push_, 1) + .25*np.roll(push_, -1))
            q_ = q_ + nb[ci].mean(1)*push_[:, None]
            if neckloop is None or q_[:, 1].mean() > neckloop[0][:, 1].mean(): neckloop = (q_, loop)
            shirt[loop] = q_; moved += loop; rr_, m = .055 if cloth != "blouse" else .04, len(loop); t_ = np.roll(q_, -1, 0) - np.roll(q_, 1, 0); t_ /= np.maximum(np.linalg.norm(t_, axis=1, keepdims=True), 1e-9); o_ = q_ - q_.mean(0); o_ -= t_*(o_*t_).sum(1, keepdims=True); o_ /= np.maximum(np.linalg.norm(o_, axis=1, keepdims=True), 1e-9); b3 = np.cross(t_, o_); Q = np.concatenate([q_ + rr_*(np.cos(a)*o_ + np.sin(a)*b3) for a in np.arange(8)/8*2*np.pi]); fs = [[(j*m + i, 0), (j*m + (i + 1) % m, 0), (((j + 1) % 8)*m + (i + 1) % m, 0), (((j + 1) % 8)*m + i, 0)] for j in range(8) for i in range(m)]; (fine and cloth != "blouse" and q_[:, 1].mean() > neck[1] - 1.5 and np.abs(q_[:, 0].mean()) < .3) or piping.append((Q, fs, np.tile(SW[loop], (8, 1))))
    if deco and moved:  # ease the cloth into its new edges
        d_ = cKDTree(shirt[moved]).query(shirt)[0]; k_ = (1 - smooth(d_, .5, 1.6))[:, None]; k_[moved] = 0
        for _ in range(20): acc = np.zeros_like(shirt); np.add.at(acc, e_[:, 0], shirt[e_[:, 1]]); np.add.at(acc, e_[:, 1], shirt[e_[:, 0]]); shirt = np.where(k_ > 0, shirt*(1 - .5*k_) + .5*k_*acc/deg, shirt)
        _, ci = cKDTree(P[:13380]).query(shirt, k=4); o4 = ((shirt[:, None] - P[ci])*nb[ci]).sum(2).min(1); on_ = np.zeros(len(shirt), bool); on_[on] = True; on_[moved] = False; shirt = shirt + nb[ci[:, 0]]*(np.clip(.07 - o4, 0, .2)*on_)[:, None]
    parts, verts, off = {}, {k: [] for k in "pos uv rest sw si mask".split()} | {"m": {k: [] for k in MD}}, 0; idx = []
    def add(nm, Q, faces, uvs, skin, morph=None, mask=None):
        nonlocal off
        key, fl = {}, []
        for f in faces:
            r = [key.setdefault(tuple(v), len(key)) for v in f]; fl += [[r[a] for a in t] for t in ((0, 1, 2), (0, 2, 3))[:len(r) - 2]]
        vi = np.array([k[0] for k in key]); ti = np.array([k[1] for k in key]); w = skin[vi]; o = np.argsort(-w, 1)[:, :4]; s = np.take_along_axis(w, o, 1); s /= np.maximum(s.sum(1, keepdims=True), 1e-9)
        verts["pos"].append(Q[vi]); verts["uv"].append(uvs[ti]); verts["sw"].append(s); verts["si"].append(o); verts["mask"].append(mask[vi] if mask is not None else np.zeros((len(vi), 4)))
        for k in MD: verts["m"][k].append(morph[k][vi] if morph else np.zeros((len(vi), 3)))
        fl = np.array(fl) + off; parts[nm] = [int(sum(len(i) for i in idx))*3, len(fl)*3]; idx.append(fl); off += len(vi)
    mk = np.c_[M["lips"], np.clip(M["bag"], 0, 1), np.maximum(scalp, 0), np.clip(stub*.8 if gender == "m" and hair != "boy" else brow*.0, 0, 1)]; cheek = M["cheek"]
    if deco:  # the inside of the mouth: skin lying well behind the face in front of it
        in_ = mouth_inside(tri); in_ = in_[M["lips"][in_] < .22]; mk[in_, 0] = 2
    cover = np.zeros(N, bool)  # body parts under cloth are dropped
    used = np.unique([i[0] for f in sf for i in f]); tr = cKDTree(P[used]); dd, _ = tr.query(P[:13380]); cover[:13380] = dd < .30; under = lambda f: all(cover[i[0]] for i in f) and np.mean([P[i[0]][1] for i in f]) < neck[1] - .5
    if solid:
        d2 = np.minimum(np.linalg.norm((P - eL)*[.9, 1, 1], axis=1), np.linalg.norm((P - eR)*[.9, 1, 1], axis=1))/(er*(1 + toon["eye"])*(1 + toon["head"])); mk[:, 1] = (1 - smooth(d2, 1.0, 1.75))*(.55 + .45*(P[:, 1] < eye[1])); mk[13380:, 1] = 0
        cap = P + nb*(.045*sc*smooth(scalp, .2, .8))[:, None]
    if solid:  # the big cartoon eyeballs must not show through the temples
        for e_ in (eL, eR):
            Re = np.ptp(E[np.sign(E[:, 0]) == np.sign(e_[0])][:, 1])/2; d_ = P[:13380] - e_; l_ = np.linalg.norm(d_, axis=1); dr = d_/np.maximum(l_, 1e-6)[:, None]; f_ = (1 - smooth(dr[:, 2], .28, .50))*smooth(dr[:, 0]*np.sign(e_[0]), .35, .60)*(l_ > .45*Re)*(l_ < 1.16*Re); P = P.copy(); P[:13380] += dr*(f_*(1.16*Re - l_))[:, None]
    if solid:  # tuck the skin in where cloth covers it, so that it never shows through
        su_ = np.unique([i[0] for f in sf for i in f]); d1, i1 = cKDTree(shirt[su_]).query(P[:13380]); mv = np.array(sorted(set(moved))); ed_, ei = cKDTree(shirt[mv]).query(P[:13380]); out1 = ((shirt[su_][i1] - P[:13380])*nb[:13380]).sum(1); near_neck = np.isin(mv, neckloop[1])[ei]; cov = np.where(near_neck, smooth(shirt[mv][ei][:, 1] - P[:13380, 1], -.03, .12), smooth(ed_, .22, .55)*(out1 > .02)); P = P.copy(); P[:13380] -= nb[:13380]*((d1 < .7)*cov*(.04 + np.clip(.20 - out1, 0, .45)))[:, None]
        cv_ = in_[in_ < 13380]; lp = np.where(M["lips"][:13380] > .3)[0]; kk = smooth(cKDTree(P[lp]).query(P[cv_])[0]/sc, .06, .30)[:, None]; cc = P[cv_].mean(0); P[cv_] = P[cv_] + (cc - P[cv_])*kk*[.42, .25, .10]
    deep = np.full(N, -9.)
    if solid: nl = shirt[np.array(sorted(neckloop[1]))]; dp_ = (nl[cKDTree(nl[:, [0, 2]]).query(P[:13380][:, [0, 2]])[1]][:, 1] - P[:13380, 1]); deep[:13380] = np.where(d1 < 1.1, dp_, -9.)  # skin well below the collar is never seen
    add("skin", P, [f for f in BODY if not under(f) and not (min(deep[i[0]] for i in f) > -.01 and np.mean([deep[i[0]] for i in f]) > .07)], VT, WM, D_, mk)
    ew = np.zeros((len(E), len(order))); ew[E[:, 0] > 0, BI["eye.L"]] = 1; ew[E[:, 0] <= 0, BI["eye.R"]] = 1; add("eyes", E, ef, evt, ew)
    add("lash", P, group("eyelashes"), VT, WM, D_); deco or add("teeth", P, group("teeth"), VT, WM, D_); add("tongue", P, group("tongue"), VT, WM, D_); add("shirt", shirt, sf, VT, SW); tail, tf = garment(SKIRT, lambda Q: (Q[:, 1] < hip + .9) & (Q[:, 1] > hip - (3.4 if cloth == "kurta" else 1.5)), .22, 2, .05); add("tail", tail, tf if cloth != "blouse" else kf[:1], VT, WM); add("pant", skirt if cloth == "blouse" else pant, kf if cloth == "blouse" else pf, VT, WM)
    if deco:  # lashes, jewellery, collar, buttons: everything small that makes a person
        zu = np.zeros((60000, 2)); allP = np.concatenate([P[:13380]]); skt = cKDTree(allP); items = []
        # single lashes, grown across the lash cards so that they blink with the lid
        QL, FL, WL, ML = [], [], [], {k: [] for k in D_}; lf = group("eyelashes"); sd_ = skt.query(P)[0]
        for f in lf:
            v_ = [i[0] for i in f]
            if len(v_) != 4: continue
            e_ = [(v_[j], v_[(j + 1) % 4]) for j in range(4)]; j0 = min(range(4), key=lambda j: sd_[e_[j][0]] + sd_[e_[j][1]]); a, b_ = e_[j0]; c_, d_ = e_[(j0 + 2) % 4]  # a-b on the lid, c-d free: b~c, a~d
            for _ in range(5):
                u = rng.random(); u2 = np.clip(u + rng.normal(0, .18), 0, 1); ln = .65 + .5*rng.random(); base_i = len(QL); wd = .011*sc; side_ = (P[b_] - P[a])/max(np.linalg.norm(P[b_] - P[a]), 1e-9)*wd
                mixv = lambda A, t: (A[a]*(1 - u) + A[b_]*u)*(1 - t) + (A[d_]*(1 - u2) + A[c_]*u2)*t
                for t, w_ in ((0, 1.), (.45*ln, .7), (ln, .08)):
                    for s_ in (-1, 1): QL.append(mixv(P, t) + side_*s_*w_*.5); WL.append(mixv(WM, min(t, 1))); [ML[k].append(mixv(D_[k], t)) for k in D_]
                FL += [[(base_i, 0), (base_i + 1, 0), (base_i + 3, 0), (base_i + 2, 0)], [(base_i + 2, 0), (base_i + 3, 0), (base_i + 5, 0), (base_i + 4, 0)]]
        solid or add("lashes", np.array(QL), FL, zu, np.array(WL), {k: np.array(v) for k, v in ML.items()})
        def tube(path, r, closed=False, m=8):
            C_ = np.array(path); n_ = len(C_); T_ = (np.roll(C_, -1, 0) - np.roll(C_, 1, 0)) if closed else np.gradient(C_, axis=0); T_ /= np.maximum(np.linalg.norm(T_, axis=1, keepdims=True), 1e-9); up_ = np.where(np.abs(T_[:, 1:2]) > .9, [[1., 0, 0]], [[0, 1., 0]]); A_ = np.cross(T_, up_); A_ /= np.linalg.norm(A_, axis=1, keepdims=True); B2 = np.cross(T_, A_); r = np.broadcast_to(r, n_)
            Q = np.concatenate([C_ + (r*np.cos(a))[:, None]*A_ + (r*np.sin(a))[:, None]*B2 for a in np.arange(m)/m*2*np.pi]); return Q, [[(j*n_ + i, 0), (((j + 1) % m)*n_ + i, 0), (((j + 1) % m)*n_ + (i + 1) % n_, 0), (j*n_ + (i + 1) % n_, 0)] for j in range(m) for i in range(n_ if closed else n_ - 1)]
        def blob(c, r, nrm=None, flat=1., k=10):
            Q, fs = [], []; n_ = np.array([0, 0, 1.]) if nrm is None else nrm; x_ = np.cross([0, 1., 0], n_); x_ /= np.linalg.norm(x_); y_ = np.cross(n_, x_)
            for i in range(k//2 + 1):
                th = i/(k//2)*np.pi
                for j in range(k): ph = j/k*2*np.pi; Q.append(c + r*(np.sin(th)*np.cos(ph)*x_ + np.sin(th)*np.sin(ph)*y_ + np.cos(th)*n_*flat))
            return np.array(Q), [[(i*k + j, 0), ((i + 1)*k + j, 0), ((i + 1)*k + (j + 1) % k, 0), (i*k + (j + 1) % k, 0)] for i in range(k//2) for j in range(k)]
        tf_ = group("teeth"); tid = np.unique([i[0] for f in tf_ for i in f]); D2 = {k: v.copy() for k, v in D_.items()}; GP = P.copy(); TQ, TF, TW, TM = [], [], [], {k: [] for k in D_}
        for ids, dn in ((tid[:len(tid)//2], -1), (tid[len(tid)//2:], 1)):  # a row of single teeth on each gum
            A_ = P[ids]; y0, y1 = A_[:, 1].min(), A_[:, 1].max(); zb = A_[:, 2].min(); gu = toon.get("gumup", 0)*sc if solid and dn < 0 else 0; hw = np.abs(A_[:, 0]).max(); dp = A_[:, 2].max() - zb; GP[ids] = (A_ - [0, 0, zb])*([.84, 1, .88] if fine else [.60, .6, .62]) + [0, (y1 if dn < 0 else y0)*.4 - dn*.03 + (.12*sc + gu if dn < 0 else -.07*sc) if solid else -dn*.03, zb]
            hw, zb = (hw, zb) if fine else (hw*.74, zb - .07*sc); th = np.linspace(0, np.pi/2, 200); cur = np.c_[hw*.94*np.sin(th)**.9, zb + dp*.95*np.cos(th)**.75]; sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cur, axis=0), axis=1))]; at = 0.
            for wd_, ht in (((.125, 1.), (.098, .88), (.108, .96), (.10, .84), (.10, .80), (.12, .72))[:None if fine else 3] if dn < 0 else ((.080, .80), (.088, .82), (.100, .80))):
                wd_ = wd_*hw/(.31 if fine else .26); m_ = at + wd_/2; at += wd_*1.02; x_, z_ = np.interp(m_, sl, cur[:, 0]), np.interp(m_, sl, cur[:, 1]); x2, z2 = np.interp(m_ + .01, sl, cur[:, 0]), np.interp(m_ + .01, sl, cur[:, 1]); tg = np.array([x2 - x_, 0, z2 - z_]); tg /= np.linalg.norm(tg)
                for s_ in (1, -1):
                    t3 = tg*[s_, 1, 1]; n3_ = np.cross(t3, [0, 1., 0]); H_ = (y1 - y0)*(.62 if fine else .52)*ht; top_ = (y1 - .05 if dn < 0 else y0 + .05) + (0 if fine else toon.get("gumline", .12)*sc if dn < 0 else -.07*sc); c_ = np.array([x_*s_, top_ + dn*H_*.5, z_]); base_i = len(TQ); se = lambda a, e: np.sign(a)*np.abs(a)**e
                    for i in range(7):
                        ph_ = (i/6 - .5)*np.pi
                        for j in range(12): a = j/12*2*np.pi; TQ.append(c_ + t3*wd_*.5*se(np.cos(a), .55)*se(np.cos(ph_), .35)*(1 + .07*dn*np.sin(ph_)) + n3_*.045*se(np.sin(a), .7)*se(np.cos(ph_), .5) + np.array([0, H_*.56*se(np.sin(ph_), .8), 0]))
                    TF += [[(base_i + i*12 + j, 0), (base_i + i*12 + (j + 1) % 12, 0), (base_i + (i + 1)*12 + (j + 1) % 12, 0), (base_i + (i + 1)*12 + j, 0)] for i in range(6) for j in range(12)]; TW += [WM[ids].mean(0)]*84; [TM[k].extend([D_[k][ids].mean(0)]*84) for k in D_]
        add("teeth", np.array(TQ), TF, zu, np.array(TW), {k: np.array(v) for k, v in TM.items()}); add("gum", GP, tf_, VT, WM, D_)
        def projector(X, nx):
            def f(x, y): r2 = (X[:, 0] - x)**2 + (X[:, 1] - y)**2; zm = X[:, 2][r2 < max((.10*sc)**2, np.sort(r2)[5])].max(); w = np.exp(-r2/(2*(.05*sc)**2) - np.clip(zm - X[:, 2], 0, None)/(.05*sc)); w /= w.sum(); n_ = (nx*w[:, None]).sum(0); return np.array([x, y, (X[:, 2]*w).sum()]), n_/np.linalg.norm(n_)
            return f
        nbN = normals(P, tri)[:13380]; fk = (P[:13380, 2] > hc[2] + .1*sc) & (P[:13380, 1] > neck[1] - 1.); pf = projector(P[:13380][fk], nbN[fk]); su = np.unique([i[0] for f in sf for i in f]); sn = normals(shirt, quads(sf)); sk_ = su[shirt[su][:, 2] > neck[2]]; ps = projector(shirt[sk_], sn[sk_]); faceb = []
        def neckring(y0, drop, off_, m=72):
            ph = np.linspace(-np.pi, np.pi, m, endpoint=False); R_ = []; B_ = np.concatenate([P[:13380], shirt[su]])
            yy = y0 - drop*np.clip(np.cos(ph), 0, 1)**2.2
            for a, y in zip(ph, yy):
                d = B_ - [0, y, neck[2]]; an = np.arctan2(d[:, 0], d[:, 2]); k = (np.abs(d[:, 1]) < .22) & (np.abs((an - a + np.pi) % (2*np.pi) - np.pi) < .2) & (np.hypot(d[:, 0], d[:, 2]) < 2.2*sc); R_.append(np.percentile(np.hypot(d[k, 0], d[k, 2]), 92) if k.sum() > 2 else np.nan)
            R_ = np.array(R_); ok_ = ~np.isnan(R_); R_ = np.interp(ph, ph[ok_], R_[ok_], period=2*np.pi)
            for _ in range(5 if fine else 16): R_ = .5*R_ + .25*np.roll(R_, 1) + .25*np.roll(R_, -1)
            return np.c_[np.sin(ph)*(R_ + off_), yy, neck[2] + np.cos(ph)*(R_ + off_)]
        ly = shirt[su][np.abs(shirt[su][:, 0]) < .15]; ly = ly[ly[:, 2] > neck[2]]; front_y = ly[:, 1].max()
        def placket(y0, y1, w_, lift):
            rows_ = np.linspace(y0, y1, 22); Q, fs = [], []
            for y in rows_:
                c, n_ = ps(0, y)
                for x_, h in ((-w_, 0), (-w_*.92, lift), (w_*.92, lift), (w_, 0)): a, _ = ps(x_, y); Q.append(a + n_*h)
            return np.array(Q), [[(i*4 + j, 0), ((i + 1)*4 + j, 0), ((i + 1)*4 + j + 1, 0), (i*4 + j + 1, 0)] for i in range(21) for j in range(3)]
        buttons = lambda ys: [blob(ps(0, y)[0] + ps(0, y)[1]*.055, .065, ps(0, y)[1], .35) for y in ys]
        ear_i = lambda s_: (lambda k: k[P[k, 1].argmin()])(np.where((ear[:13380] > .55)*(P[:13380, 0]*s_ > 0))[0])
        if name.endswith("aarav"):
            ring = neckring(front_y + .55, .62 if fine else 1.15, .02 if fine else .07); items.append(("thread", *tube(ring, .022, True))); c = ring[len(ring)//2]; items.append(("silver", *tube([c + [-.16, -.10, .05], c + [-.13, -.10, .05], c + [.13, -.10, .05], c + [.16, -.10, .05]], [.05, .075, .075, .05], m=14)))
            items.append(("placket", *placket(front_y - .06, front_y - 2.0, .17, .045))); items += [("button", *b_) for b_ in buttons(front_y - .25 - .5*np.arange(4))]
            cx, cy = eR[0]*1.18, eye[1] - .46*sc; g_ = []; u_ = np.array([.94, .34, 0]); v_ = np.array([-.34, .94, 0])  # a plaster on the cheekbone
            for i in range(9):
                for j in range(5): a = (i/8 - .5)*.46*sc*u_ + (j/4 - .5)*.15*sc*v_; q_, n_ = pf(cx + a[0], cy + a[1]); g_.append(q_ + n_*((.018 if fine else .07)*sc + (.012*sc if 3 <= i <= 5 and 0 < j < 4 else 0)))
            faceb.append(("plaster", np.array(g_), [[(i*5 + j, 0), ((i + 1)*5 + j, 0), ((i + 1)*5 + j + 1, 0), (i*5 + j + 1, 0)] for i in range(8) for j in range(4)]))
        if name.endswith("papa"):
            q_, loop = neckloop; i0 = q_[:, 2].argmax(); m = len(q_); o_ = q_ - q_.mean(0); o_[:, 1] = 0; o_ /= np.linalg.norm(o_, axis=1, keepdims=True); al = np.abs(((np.arange(m) - i0 + m/2) % m) - m/2)/(m/2); Y = np.array([0, 1., 0]); tip = np.exp(-(al/.16)**2)[:, None]
            Rw = [q_ + o_*.01, q_ + Y*.20 - o_*.10, q_ + Y*.24 - o_*.04, q_ + Y*.17 + o_*.09, q_ - Y*.03 + o_*.18 - Y*.30*tip + o_*.10*tip]; Q = np.concatenate(Rw); fs = [[(r_*m + i, 0), (r_*m + (i + 1) % m, 0), ((r_ + 1)*m + (i + 1) % m, 0), ((r_ + 1)*m + i, 0)] for r_ in range(4) for i in range(m) if al[i] > .035 and al[(i + 1) % m] > .035]; items.append(("collar", Q, fs))
            items.append(("collar", *placket(front_y - .10, hip - .2, .15, .035))); items += [("button", *b_) for b_ in buttons(front_y - .45 - .75*np.arange(6))]
            px, py = .88, front_y - 1.15; pk, pfs = [], []  # breast pocket with a pen
            for i in range(9):
                for j in range(9): a, n_ = ps(px + (i/8 - .5)*.95, py - j/8*1.05); pk.append(a + n_*(.05 if 0 < i < 8 and j < 8 else .0) + n_*(.03 if j == 0 else 0))
            pfs = [[(i*9 + j, 0), (i*9 + j + 1, 0), ((i + 1)*9 + j + 1, 0), ((i + 1)*9 + j, 0)] for i in range(8) for j in range(8)]; items.append(("collar", np.array(pk), pfs)); a, n_ = ps(px + .22, py + .05); b_, n2 = ps(px + .22, py - .4); items.append(("thread", *tube([a + n_*.06 + [0, .26, 0], a + n_*.07, b_ + n2*.05], .05))); items.append(("silver", *tube([a + n_*.14 + [0, .22, 0], a + n_*.14, a + n_*.13 - [0, .25, 0]], .022)))
        if name.endswith(("maa", "sudha")):
            q_, n_ = pf(0, eye[1] + .44*sc); faceb.append(("red", *blob(q_, .075*sc, n_, .18, 20)))
            tipN = P[noseB_(P, eye, mouth)]; q_, n_ = pf(-.155*sc, tipN[1] + .02*sc); rg = [q_ + n_*.012*sc + .068*sc*(np.cos(a)*np.array([-.35, 0, .94]) + np.sin(a)*np.array([0, 1., 0])) + np.array([0, -.03*sc, .0]) for a in np.linspace(.6, 5.7, 26)]; faceb.append(("gold", *tube(rg, .009*sc)))
            for s_ in (1, -1):
                c = P[ear_i(s_)] + [0, -.05*sc, .02*sc]; faceb.append(("gold", *blob(c, .055*sc))); faceb.append(("gold", *tube([c + [0, -.03*sc, 0], c + [0, -.09*sc, 0], c + [0, -.17*sc, 0], c + [0, -.21*sc, 0], c + [0, -.215*sc, 0]], np.array([.015, .05, .085, .10, .01])*sc, m=18))); [faceb.append(("gold", *blob(c + np.array([np.cos(a)*.085*sc, -.235*sc, np.sin(a)*.085*sc]), .016*sc, k=6))) for a in np.arange(9)/9*6.283]
            ring = neckring(front_y + .40, .95, .05); [items.append(("bead", *blob(p_, .040 if i % 2 else .030, k=6))) for i, p_ in enumerate(ring)]; c = ring[len(ring)//2]; items += [("gold", *blob(c + [x_, -.10, .04], .085, flat=.5)) for x_ in (-.09, .09)]; items.append(("red", *blob(c + [0, -.04, .06], .04)))
        grouped = {}
        src_ = np.concatenate([P[:13380], shirt[su]]); wsrc = np.concatenate([WM[:13380], SW[su]]); ts = cKDTree(src_)
        rigid = []
        if solid and toon.get("glasses"):  # spectacles
            er_ = er*(1 + toon["eye"])*(1 + toon["head"]); zf = E[:, 2].max() + .16*sc; rr = er_*1.62; fr = .032*sc
            for s_, c0 in ((1, eL), (-1, eR)):
                a_ = np.arange(40)/40*2*np.pi; ring = np.c_[c0[0] + s_*.10*er_ + rr*1.06*np.sign(np.cos(a_))*np.abs(np.cos(a_))**.82, c0[1] - .10*er_ + rr*.88*np.sign(np.sin(a_))*np.abs(np.sin(a_))**.82, np.full(40, zf)]; ring[:, 2] -= np.clip((ring[:, 0] - c0[0])*s_, 0, None)*.28; rigid.append(("frame", *tube(ring, fr, True)))
                rigid.append(("lens", np.r_[[ring.mean(0)], ring], [[(0, 0), (1 + i, 0), (1 + (i + 1) % 40, 0), (1 + (i + 1) % 40, 0)] for i in range(40)]))
                e3 = np.where((ear[:13380] > .5)*(P[:13380, 0]*s_ > 0))[0]; et = P[e3[P[e3, 1].argmax()]]; o3 = ring[np.argmax(ring[:, 0]*s_)]; rigid.append(("frame", *tube([o3 + [0, .12*sc, 0], [et[0] + s_*.02*sc, o3[1] + .16*sc, (o3[2] + et[2])/2 + .2*sc], [et[0] + s_*.02*sc, et[1] - .02*sc, et[2] + .1*sc], [et[0], et[1] - .2*sc, et[2] - .12*sc]], fr*.85)))
            xi = abs(eL[0]) + .10*er_ - rr*1.04; rigid.append(("frame", *tube([[-xi, eye[1] + .1*er_, zf], [-xi*.4, eye[1] + .28*er_, zf + .05*sc], [xi*.4, eye[1] + .28*er_, zf + .05*sc], [xi, eye[1] + .1*er_, zf]], fr*.9)))
        for lst, face_ in ((items, 0), (faceb, 1), (rigid, 2)):
            for nm, Q, fs in lst: a = grouped.setdefault(nm, [[], [], [], []]); wi = wsrc[ts.query(Q, k=8)[1]].mean(1); a[3].append(np.tile(wi.mean(0), (len(Q), 1)) if nm in ("silver", "gold", "bead", "red", "button") else wi); b0 = sum(len(x) for x in a[0]); a[0].append(Q); a[1] += [[(i + b0, 0) for i, _ in f] for f in fs]; a[2].append(np.full(len(Q), face_))
        for nm, (Qs, fs, fl_, ws) in grouped.items():
            Q = np.concatenate(Qs); fl_ = np.concatenate(fl_)[:, None]; mo_ = (fl_ == 1)*1.; fl_ = np.minimum(fl_, 1); w = np.concatenate(ws); ni = skt.query(Q, k=8)[1]; hw_ = np.zeros_like(w); hw_[:, BI["head"]] = 1; add(nm, Q, fs, zu, w*(1 - fl_) + hw_*fl_, {k: D_[k][ni].mean(1)*mo_ for k in D_})
    if solid: add("cap", cap, [f for f in BODY if np.mean([scalp[i[0]] for i in f]) > .75], VT, WM, D_)
    if extra_parts or piping:
        zu = np.zeros((20000, 2)); grouped = {}
        for nm, Q, fs in extra_parts: a = grouped.setdefault(nm, [[], []]); b_ = sum(len(x) for x in a[0]); a[0].append(Q); a[1] += [[(i + b_, 0) for i, _ in f] for f in fs]
        skt = cKDTree(P[:13380])
        for nm, (Qs, fs) in grouped.items():
            Q = np.concatenate(Qs); _, ni = skt.query(Q, k=6); w = np.zeros((len(Q), len(order))); w[:, BI["head"]] = 1; DQ = {k: D_[k][ni].mean(1) for k in D_}
            if nm == "brow" and toon.get("boost"):  # eyebrows act on their own, bigger than the skin under them
                sg = np.sign(Q[:, 0]); tb = (np.abs(Q[:, 0]) - abs(eL[0]))/eR_; i_, o_ = 1 - smooth(tb, -.95, .35), smooth(tb, -.1, 1.1)
                for k, (dx, dy) in {"sad": (.06*i_, .46*i_ - .08*o_), "up": (0*i_, .44 + 0*i_), "down": (-.20*i_, -.44*i_ + .10*o_ - .10), "wide": (0*i_, .16 + 0*i_), "smile": (0*i_, .10 + 0*i_), "sneer": (-.05*i_, -.12*i_), "squint": (0*i_, -.10 + 0*i_)}.items():
                    v = np.c_[sg*dx, dy, 0*dx]*eR_; v[:, 2] = np.clip([proj(a + c, b + d)[0][2] - proj(a, b)[0][2] for a, b, c, d in np.c_[Q[:, :2], v[:, :2]]], -.14*eR_, .06*eR_)*(1 - .8*o_); DQ[k] = v
            add(nm, Q, fs, zu, w, DQ)
        if piping:
            Q = np.concatenate([p_[0] for p_ in piping]); w = np.concatenate([p_[2] for p_ in piping]); fs, b_ = [], 0
            for p_ in piping: fs += [[(i + b_, 0) for i, _ in f] for f in p_[1]]; b_ += len(p_[0])
            add("trim", Q, fs, zu, w)
    if cloth == "blouse":  # the end of the saree, drawn over the head and hanging like a shroud
        nr, na = 70, 96; A0 = np.linspace(-np.pi, np.pi, na, endpoint=False) + np.pi/na; ys = np.concatenate([top + (.42 if solid else .20) - .42*np.linspace(0, 1, 10)**2, np.linspace(top - .32, hip - 3.2, nr - 10)]); ax = np.array([0, hc[2] - .15*sc]); pts = np.concatenate([P[:13380], H[0][0][:, ::1 if solid else 3].reshape(-1, 3)]); pts = pts[np.abs(pts[:, 0]) < ux*.62]
        pa = np.arctan2(pts[:, 0] - ax[0], pts[:, 2] - ax[1]); pr = np.hypot(pts[:, 0] - ax[0], pts[:, 2] - ax[1]); Rr = np.zeros((nr, na)); ai = ((pa + np.pi)/(2*np.pi)*na).astype(int) % na
        for i, y in enumerate(ys):
            k = np.abs(pts[:, 1] - y) < .14
            if k.any(): np.maximum.at(Rr[i], ai[k], pr[k])
        for i in range(1, nr): Rr[i] = np.maximum(Rr[i], Rr[i - 1] - .045)
        for _ in range(7): Rr = np.maximum(Rr, .25*(np.roll(Rr, 1, 1) + np.roll(Rr, -1, 1)) + .5*Rr); Rr[1:-1] = .25*Rr[:-2] + .5*Rr[1:-1] + .25*Rr[2:]
        d = np.clip((top - ys)/(top - hip), 0, 1.4)[:, None]; Rr = Rr + (.20 if solid else .10) + .16*np.clip(d*2.2, 0, 1) + d*(.10*np.sin(A0*17) + .07*np.sin(A0*29 + 2*d) + .05*np.sin(A0*7 + 5*d)); dome = np.sqrt(1 - (1 - np.clip((top + (.42 if solid else .20) - ys)/1.15, 0, 1))**2); lim = Rr[np.argmin(np.abs(ys - (top - 1.0)))]; Rr = np.where(dome[:, None] < 1, lim*dome[:, None] + .005, Rr)
        if solid:
            for _ in range(10): R3 = Rr.copy(); R3[1:-1] = .25*Rr[:-2] + .5*Rr[1:-1] + .25*Rr[2:]; Rr = np.where((ys < top + .15)[:, None] & (ys > top - 3.)[:, None], R3, Rr)
        gap = np.interp((ys - eye[1])/sc, [-9, -3.2, -1.6, -.9, 0, .55, .95, 1.1] if not solid else [-9, -3.2, -1.6, -.9, 0, .60, 1.08, 1.27], [.10, .25, .62, .74, .74, .66, .35, 0]); Ag = np.stack([np.interp(A0, [-np.pi, np.pi], [-np.pi + 0, np.pi]) for _ in ys]); sg = np.sign(Ag); Ag = sg*(gap[:, None] + (np.abs(Ag))*(np.pi - gap[:, None])/np.pi)
        src = np.stack([np.interp(a, A0, r, period=2*np.pi) for a, r in zip(Ag, Rr)]); Q = np.stack([ax[0] + np.sin(Ag)*src, np.repeat(ys[:, None], na, 1), ax[1] + np.cos(Ag)*src], -1).reshape(-1, 3); uvv = np.stack([np.broadcast_to(np.abs(Ag)*3, src.shape), np.repeat(ys[:, None], na, 1)], -1).reshape(-1, 2)
        sw = np.zeros((nr*na, len(order))); h_ = np.repeat(smooth(ys, neck[1] - .6, neck[1] + 1.0)[:, None], na, 1).ravel(); sw[:, BI["head"]] = h_; sw[:, BI["spine01"]] = 1 - h_; edge = np.exp(-(np.abs(A0)/.16)**2); mk2 = np.zeros((nr*na, 4)); mk2[:, 0] = np.broadcast_to(edge, src.shape).ravel()
        half = na//2; fs = [[(i*na + j, i*na + j), (i*na + (j + 1) % na, i*na + (j + 1) % na), ((i + 1)*na + (j + 1) % na, (i + 1)*na + (j + 1) % na), ((i + 1)*na + j, (i + 1)*na + j)] for i in range(nr - 1) for j in range(na) if j != half - 1 or gap[i] < .02]
        add("veil", Q, fs, uvv, sw, None, mk2)
    pos = np.concatenate(verts["pos"]); g0 = P[:13380, 1].min(); z = lambda a: (a - [0, g0, 0])*.1
    # strands follow the head
    A = [z(a) for a, _, _ in H]; hw = [w*.1 for _, w, _ in H]; rootn = [a.shape for a in A]; buf = []; meta = {"parts": parts, "bones": [[b, BI.get(up(RIG["bones"][b]["parent"])) if RIG["bones"][b]["parent"] else -1, z(joint[RIG["bones"][b]["head"]]).round(5).tolist()] for b in order], "hair": [[int(a.shape[0]), int(a.shape[1]), float(w[0]), int(h_t[2])] for a, w, h_t in zip(A, hw, H)], "eye": z(eye).tolist(), "size": float(sc*.1), "mouth": z(P[:13380][M["lips"][:13380] > .6].mean(0)).tolist(), "head": z(hc).tolist(), "views": {}}; n = 0
    def put(k, a, t):
        nonlocal n
        a = np.ascontiguousarray(a, t); raw = a.tobytes(); raw += b"\0"*(-len(raw) % 4); meta["views"][k] = [n, a.size, str(a.dtype)]; buf.append(raw); n += len(raw)
    put("pos", z(pos), "f4"); put("uv", np.concatenate(verts["uv"]), "f4"); put("sw", np.concatenate(verts["sw"]), "f4"); put("si", np.concatenate(verts["si"]), "u2"); put("mask", np.concatenate(verts["mask"]), "f4"); put("idx", np.concatenate(idx), "u4")
    for k in MD: put("m_" + k, np.concatenate(verts["m"][k])*.1, "f4")
    for i, a in enumerate(A): put(f"h{i}", a, "f4")
    open(f"{OUT}/{name}.bin", "wb").write(b"".join(buf)); json.dump(meta, open(f"{OUT}/{name}.json", "w")); print(name, "height %.2f m" % (z(P[:13380])[:, 1].max()), "verts", len(pos), "%.1f MB" % (n/1e6), {k: v[1]//3 for k, v in parts.items()})
both = lambda n, w: [(f"{n.replace('?', s)}", w) for s in "lr"]
CAST = {
 "aarav": lambda: build("aarav", "m", {"child": .92, "young": .08}, body="averagemuscle-minweight", extra=both("cheek/?-cheek-volume-incr", .55), hair="boy", toon=dict(soft=1.,head=.52, eye=.52, apart=.40, open=.9, nose=-.25, mouth=-.22, jaw=-.05, skull=.05)),
 "maa": lambda: build("maa", "f", {"young": .88, "old": .12}, body="averagemuscle-minweight", extra=both("eyes/?-eye-bag-incr", .5) + both("cheek/?-cheek-bones-incr", .4) + both("cheek/?-cheek-volume-decr", .45), hair="long", cloth="blouse", toon=dict(head=.36, eye=.46, apart=.34, open=.7, nose=-.2, mouth=-.08, jaw=-.20, skull=.04)),
 "papa": lambda: build("papa", "m", {"young": .74, "old": .26}, extra=both("eyes/?-eye-bag-incr", .8) + both("cheek/?-cheek-volume-decr", .4), hair="man", cloth="shirt", toon=dict(head=.34, eye=.32, apart=.22, open=.35, nose=.25, mouth=.0, jaw=.10, skull=-.02)),
}
# three alternative casts. sculpt = solid locks, brows and moustache
LIP = [("mouth/mouth-upperlip-volume-decr", .7), ("mouth/mouth-lowerlip-volume-decr", .7)]
FAT, THIN, AVG = "averagemuscle-maxweight", "minmuscle-minweight", "averagemuscle-averageweight"
OPT = {
 "s1/aarav": lambda: build("s1/aarav", "m", {"child": .96, "young": .04}, body=AVG, extra=LIP + both("cheek/?-cheek-volume-incr", .7), hair="boy", toon=dict(sculpt=1, soft=1., head=.62, eye=.50, apart=.34, open=.8, nose=-.38, mouth=-.20, jaw=-.06, skull=.08, brow=.85, tilt=-.15)),
 "s1/maa": lambda: build("s1/maa", "f", {"young": 1.}, body="averagemuscle-minweight", extra=LIP, hair="long", cloth="blouse", toon=dict(sculpt=1, soft=1., head=.46, eye=.48, apart=.32, open=.7, nose=-.34, mouth=-.08, jaw=-.16, skull=.05, brow=.55, tilt=-.25)),
 "s1/papa": lambda: build("s1/papa", "m", {"young": .80, "old": .20}, body=AVG, extra=LIP, hair="man", cloth="shirt", toon=dict(sculpt=1, soft=1., head=.42, eye=.38, apart=.26, open=.5, nose=.12, mouth=-.05, jaw=.06, skull=.0, brow=1.1, stache=.95)),
 "s2/aarav": lambda: build("s2/aarav", "m", {"child": .8, "young": .2}, body=THIN, extra=LIP + both("cheek/?-cheek-volume-decr", .5), hair="boy", toon=dict(sculpt=1, soft=1., head=.80, eye=.66, apart=.46, open=1.25, nose=-.30, mouth=-.28, jaw=-.26, skull=.14, brow=.5, browy=1.5, tilt=-.45, comb="up", locks=dict(n=520, len=.60, lift=.9, grav=-.35, w=.115))),
 "s2/maa": lambda: build("s2/maa", "f", {"young": .8, "old": .2}, body=THIN, extra=LIP + both("cheek/?-cheek-volume-decr", 1.) + both("cheek/?-cheek-bones-incr", .8), hair="long", cloth="blouse", toon=dict(sculpt=1, soft=.9, head=.60, eye=.66, apart=.44, open=1.2, nose=-.25, mouth=.10, jaw=-.34, skull=.08, brow=.35, browy=1.5, tilt=-.5)),
 "s2/papa": lambda: build("s2/papa", "m", {"young": .6, "old": .4}, body=THIN, extra=LIP + both("cheek/?-cheek-volume-decr", .9), hair="man", cloth="shirt", toon=dict(sculpt=1, soft=.9, head=.60, eye=.42, apart=.30, open=.8, nose=.42, mouth=-.05, jaw=-.20, skull=.04, brow=.8, tilt=-.4, stache=1.25, comb="bun", locks=dict(len=.45))),
 "s3/aarav": lambda: build("s3/aarav", "m", {"child": 1.}, body=FAT, extra=LIP + both("cheek/?-cheek-volume-incr", 1.1), hair="boy", toon=dict(sculpt=1, soft=1., head=.66, eye=.40, apart=.30, open=.9, nose=-.15, mouth=-.22, jaw=.12, skull=.02, brow=1.2, arch=.2, comb="fall", locks=dict(len=.58, lift=.28, grav=.5, w=.12))),
 "s3/maa": lambda: build("s3/maa", "f", {"young": 1.}, body=AVG, extra=LIP + both("cheek/?-cheek-volume-incr", .6), hair="long", cloth="blouse", toon=dict(sculpt=1, soft=1., head=.56, eye=.52, apart=.36, open=1.1, nose=-.30, mouth=-.10, jaw=-.02, skull=.05, brow=.8, arch=.2, comb="bun", locks=dict(n=420, len=.9, seg=9, grav=.1, lift=.08, w=.10))),
 "s3/papa": lambda: build("s3/papa", "m", {"young": .8, "old": .2}, body=FAT, extra=LIP + both("cheek/?-cheek-volume-incr", .6), hair="man", cloth="shirt", toon=dict(sculpt=1, soft=1., head=.44, eye=.28, apart=.18, open=.5, nose=.50, mouth=.0, jaw=.22, skull=-.03, brow=1.5, arch=.15, stache=1.35, curl=1)),
}; CAST |= OPT
# the chosen cartoon cast: soft film faces with all the small things on them
BAG = [("eyes/?-eye-bag-decr", 1.), ("eyes/?-eye-bag-in", .6)]
bags = lambda k=1.: [x for n, w in BAG for x in both(n, w*k)]
OPT["hero/aarav"] = lambda: build("hero/aarav", "m", {"child": 1.}, body=AVG, extra=LIP + bags() + both("cheek/?-cheek-volume-incr", .7) + [("head/head-round", .5), ("chin/chin-height-decr", .6)], hair="boy", toon=dict(boost=dict(sad=2.0, up=1.7, down=1.9, frown=1.5, smile=1.35, sneer=1.5, grim=1.2, squint=1.6), crop=.66, sculpt=1, soft=1., relax=(1.80, 2.25), passes=70, head=.64, eye=.56, apart=.36, open=.75, nose=-.45, mouth=-.22, jaw=-.10, skull=.04, brow=.8, browy=1.04, arch=.30, tilt=-.30, locks=dict(len=.50, lift=.42)))
OPT["hero/maa"] = lambda: build("hero/maa", "f", {"young": .9, "old": .1}, body=THIN, extra=LIP + bags(.5) + both("cheek/?-cheek-volume-decr", .9) + both("cheek/?-cheek-bones-incr", .7) + [("head/head-oval", .5)], hair="long", cloth="blouse", toon=dict(boost=dict(sad=2.0, up=1.7, down=1.9, frown=1.5, smile=1.35, sneer=1.5, grim=1.2, squint=.9), sculpt=1, soft=1., wet=1, relax=(1.55, 2.1), passes=60, head=.50, eye=.50, apart=.33, open=.9, nose=-.30, mouth=.12, jaw=-.20, skull=.05, brow=.45, browy=1.30, tilt=-.45))
OPT["hero/papa"] = lambda: build("hero/papa", "m", {"young": .70, "old": .30}, body=AVG, extra=LIP + bags(.3) + [("head/head-square", .35), ("chin/chin-width-incr", .4), ("chin/chin-height-decr", .4)], hair="man", cloth="shirt", toon=dict(boost=dict(sad=2.0, up=1.7, down=1.9, frown=1.5, smile=1.35, sneer=1.5, grim=1.2, squint=.9), sculpt=1, soft=1., glasses=1, gumline=.42, gumup=.42, relax=(1.62, 2.1), passes=70, head=.46, eye=.36, apart=.24, open=.6, nose=.18, mouth=-.06, jaw=.10, skull=.0, brow=1.1, browy=1.55, tilt=-.20, stache=.95))
# Maa as she was: the same face, dry and tidy hair
OPT["hero/sudha"] = lambda: build("hero/sudha", "f", {"young": .9, "old": .1}, body=THIN, extra=LIP + bags(.5) + both("cheek/?-cheek-volume-decr", .9) + both("cheek/?-cheek-bones-incr", .7) + [("head/head-oval", .5)], hair="long", cloth="blouse", toon=dict(boost=dict(sad=2.0, up=1.7, down=1.9, frown=1.5, smile=1.35, sneer=1.5, grim=1.2, squint=.9), sculpt=1, soft=1., tidy=.62, relax=(1.55, 2.1), passes=60, head=.50, eye=.50, apart=.33, open=.9, nose=-.30, mouth=.12, jaw=-.20, skull=.05, brow=.45, browy=1.30, tilt=-.45))
# the radio repairman: round and bald, white tufts at the sides, curled moustache
OPT["hero/kaka"] = lambda: build("hero/kaka", "m", {"young": .25, "old": .75}, body=FAT, extra=LIP + both("cheek/?-cheek-volume-incr", .5) + [("head/head-round", .6), ("chin/chin-height-decr", .5)], hair="old", cloth="shirt", toon=dict(boost=dict(sad=2.0, up=1.7, down=1.9, frown=1.5, smile=1.35, sneer=1.5, grim=1.2, squint=.9), sculpt=1, soft=1., bald=1, glasses=1, gumline=.42, gumup=.42, relax=(1.62, 2.1), passes=70, head=.48, eye=.30, apart=.20, open=.55, nose=.55, mouth=-.04, jaw=.16, skull=.0, brow=1.5, browy=1.5, tilt=-.15, stache=1.25, curl=1, locks=dict(n=420, len=.40, seg=8, lift=.34, grav=.14, w=.10)))
CAST |= OPT
REAL = "--real" in sys.argv; sys.argv = [a for a in sys.argv if a != "--real"]  # look B: true proportions, every fine detail
if REAL: build_ = build; build = lambda *a, **k: build_(*a, **{**k, "toon": None})
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n in (sys.argv[3].split(",") if len(sys.argv) > 3 else [c for c in CAST if "/" not in c]): CAST[n]()
