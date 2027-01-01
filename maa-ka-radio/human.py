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
MORPH = {"open": [("mouth-open", 1)], "blinkL": [("eye-left-closure", 1)], "blinkR": [("eye-right-closure", 1)], "wide": [("eye-left-opened-up", 1), ("eye-right-opened-up", 1)], "sad": [("eyebrows-left-inner-up", 1), ("eyebrows-right-inner-up", 1)], "up": [("eyebrows-left-up", 1), ("eyebrows-right-up", 1)], "down": [("eyebrows-left-down", 1), ("eyebrows-right-down", 1)], "frown": [("mouth-depression", 1)], "smile": [("mouth-corner-puller", 1)], "round": [("mouth-pursing", 1)], "part": [("mouth-part-later", 1)]}
MD = {k: sum(target(U + n)*w for n, w in v) for k, v in MORPH.items()}
M = {"lips": mag("mouth/mouth-upperlip-volume-incr", "mouth/mouth-lowerlip-volume-incr"), "bag": mag("eyes/l-eye-bag-incr", "eyes/r-eye-bag-incr"), "cheek": mag("cheek/l-cheek-volume-incr", "cheek/r-cheek-volume-incr")}
def normals(P, tri):
    n = np.zeros_like(P); f = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
    for k in range(3): np.add.at(n, tri[:, k], f)
    return n/np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
quads = lambda fs: np.array([[f[a][0] for a in t] for f in fs for t in ((0, 1, 2), (0, 2, 3))[:len(f) - 2]])
BODY = [f for g, f in F if g == "body"]; TIGHT = [f for g, f in F if g == "helper-tights"]; SKIRT = [f for g, f in F if g == "helper-skirt"]
def group(prefix): return [f for g, f in F if prefix in g]

def strands(P, tri, hp, sc, spec, name):
    """Hair: roots scattered over the scalp, combed along it, pushed out of the skull, pulled down by gravity."""
    nn = normals(P, tri); tree = cKDTree(P[:13380]); out = []
    a = np.linalg.norm(np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]), axis=1)
    def scatter(mask, n):
        w = a*mask[tri].mean(1); t = rng.choice(len(tri), n, p=w/w.sum()); r = np.sort(rng.random((n, 2)), axis=1); b = np.c_[r[:, 0], r[:, 1] - r[:, 0], 1 - r[:, 1]]
        return (P[tri[t]]*b[:, :, None]).sum(1), (nn[tri[t]]*b[:, :, None]).sum(1)
    def grow(root, nor, comb, length, seg, lift, grav, width, clump=.35, limp=.0):
        n = len(root); p = root - nor*.01*sc; d = comb(root, nor)*1. + nor*lift; d /= np.linalg.norm(d, axis=1, keepdims=True); L = length*(.72 + .5*rng.random(n)); pts = [p]; lead = rng.choice(n, max(1, n//28), replace=False); _, c = cKDTree(root[lead]).query(root); ph = rng.random((n, 3))*6.28
        for s in range(seg):
            u = (s + 1)/seg; g = np.array([0, -1., 0])*grav*(u**limp if limp else 1); q = comb(p, None); d = d*.62 + .38*q*(1 - min(1, grav)*u) + g*u*.8 + .05*np.sin(ph + u*5); d /= np.linalg.norm(d, axis=1, keepdims=True); p = p + d*(L/seg)[:, None]
            dist, i = tree.query(p); o = ((p - P[i])*nn[i]).sum(1); push = np.clip(.055*sc*(.5 + .8*rng.random(n)) - o, 0, None)*(dist < 1.2*sc); p = p + nn[i]*push[:, None]; pts.append(p)
        A = np.stack(pts, 1); k = (np.linspace(0, 1, seg + 1)**1.3*clump)[None, :, None]; A = A*(1 - k) + A[lead][c]*k + 0; return A, np.full(n, width)
    for s in spec: out.append(grow(*scatter(s["mask"], s["n"]), s["comb"], s["len"]*sc, s["seg"], s["lift"], s["grav"], s["w"]*sc, s.get("clump", .35)))
    return out

def noseB_(P, eye, mouth): k = (np.abs(P[:13380, 0]) < .2) & (P[:13380, 1] < eye[1]) & (P[:13380, 1] > mouth[1]); i = np.where(k)[0]; return i[P[i, 2].argmax()]
V_nose = lambda P, i: P - P[i]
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
    hc = np.array([0, eye[1] + .28*sc, joint["head____head"][2] + .15*sc]); q = (P - hc)/sc; az = np.arctan2(q[:, 0], q[:, 2]); rr = np.hypot(q[:, 0], q[:, 2]); el = np.arctan2(q[:, 1], rr); aa = np.abs(az)
    # hairline: forehead, temple, over the ear, nape
    line = np.interp(aa, [0, .45, .75, 1.05, 1.30, 1.62, 1.9, 2.3, 3.15], [.42, .42, .36, .18, -.05, -.02, -.42, -.80, -.86]); nz = .03*np.sin(az*23) + .02*np.sin(az*51 + 1); scalp = smooth(el + nz, line - .03, line + .10)*(P[:, 1] > eye[1] - 1.3*sc); scalp[13380:] = 0
    ear = np.zeros(N)
    for s in "lr": ear = np.maximum(ear, mag(f"ears/{s}-ear-scale-incr"))
    scalp *= 1 - smooth(ear, .12, .3)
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
        W0 = warp(P); D_ = {k: (warp(P + d) - W0)*T.get("expr", 1.0) for k, d in MD.items()}; E = warp(E); joint = {k: warp(v[None])[0] for k, v in joint.items()}; joint["eye.L____head"], joint["eye.R____head"] = E[E[:, 0] > 0].mean(0), E[E[:, 0] <= 0].mean(0); P = W0; k_ = (1 + T["head"])
        dd = np.minimum(np.linalg.norm(P - joint["eye.L____head"], axis=1), np.linalg.norm(P - joint["eye.R____head"], axis=1))/(er*k_); wgt = smooth(dd, 1.9, 2.6)*(1 - smooth(dd, 4.2, 5.5))*(1 - smooth(M["lips"], .05, .3))*(P[:, 2] > joint["head____head"][2] + .3*sc)*(1 - smooth(-np.linalg.norm(V_nose(P, noseB_(P, E.mean(0), warp(mouth[None])[0])), axis=1)/sc, -.55, -.35))*T.get("soft", .6); wgt[13380:] = 0
        ea, eb = np.r_[tri[:, 0], tri[:, 1], tri[:, 2]], np.r_[tri[:, 1], tri[:, 2], tri[:, 0]]; cnt = np.maximum(np.bincount(ea, minlength=N), 1)[:, None]
        for _ in range(40): av = np.zeros_like(P); np.add.at(av, ea, P[eb]); P = P + (av/cnt - P)*(wgt*.6)[:, None]
        eL, eR = joint["eye.L____head"], joint["eye.R____head"]; eye = (eL + eR)/2; top = P[:13380, 1].max(); sc = (top - eye[1])/1.12; hc = np.array([0, eye[1] + .28*sc, joint["head____head"][2] + .15*sc])
    def tang(v, p):
        r = p - hc; r = r/np.linalg.norm(r, axis=1, keepdims=True); v = v - r*(v*r).sum(1, keepdims=True); return v/np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6)
    side = lambda p: np.where(p[:, 0] > 0, 1., -1.)
    def boy(p, n):  # crown whorl, fringe falling forward and across
        r = (p - hc)/sc; v = np.c_[r[:, 0]*1.0 - .45*(r[:, 2] > 0), -.25 - .5*(r[:, 2] < 0), r[:, 2] + .55]; return tang(v, p)
    def back(p, n): r = (p - hc)/sc; return tang(np.c_[.25*r[:, 0] + .10, -.15 + 0*r[:, 0], -np.ones(len(p))], p)
    def part(p, n): r = (p - hc)/sc; return tang(np.c_[side(p)*(1.2 - .5*np.abs(r[:, 0])), -1.5 - 0*r[:, 0], -.75 + 0*r[:, 0]], p)
    def browc(p, n): return np.c_[side(p)*1., .25 - .55*np.abs(p[:, 0])/abs(eL[0]) + 0*p[:, 1], -.25*np.abs(p[:, 0])/abs(eL[0])]
    def down(p, n): return np.c_[side(p)*.45, -1. + 0*p[:, 1], .12 + 0*p[:, 0]]
    spec = {"boy": [dict(mask=scalp, n=9000, comb=boy, len=.62, seg=7, lift=.55, grav=.35, w=.0125, clump=.5)], "man": [dict(mask=scalp, n=8500, comb=back, len=.60, seg=6, lift=.10, grav=.16, w=.012, clump=.35)], "long": [dict(mask=scalp, n=9000, comb=part, len=4.6, seg=18, lift=.05, grav=2.6, w=.015, clump=.55)], "old": [dict(mask=scalp*smooth(aa, .7, 1.2), n=4200, comb=back, len=.35, seg=5, lift=.3, grav=.2, w=.011)]}[hair]
    spec.append(dict(mask=brow, n=430 if gender == "m" else 380, comb=browc, len=.070, seg=3, lift=.12, grav=0., w=.0060, clump=.1))
    if toon:  # thick painted locks instead of fine strands
        for q_, k_ in zip(spec, (.30, 1.25)): q_["n"] = int(q_["n"]*k_); q_["w"] *= 2.7 if q_ is spec[0] else 1.7; q_["clump"] = .78 if q_ is spec[0] else .1; q_["len"] *= 1.05
    if hair in ("man", "old"): spec.append(dict(mask=mus, n=1300, comb=down, len=.075, seg=3, lift=.15, grav=.35, w=.0065, clump=.15))
    H = strands(P, tri, hc, sc, spec, name)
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
    cover = np.zeros(N, bool)  # body parts under cloth are dropped
    used = np.unique([i[0] for f in sf for i in f]); tr = cKDTree(P[used]); dd, _ = tr.query(P[:13380]); cover[:13380] = dd < .30; under = lambda f: all(cover[i[0]] for i in f) and np.mean([P[i[0]][1] for i in f]) < neck[1] - .5
    add("skin", P, [f for f in BODY if not under(f)], VT, WM, D_, mk)
    ew = np.zeros((len(E), len(order))); ew[E[:, 0] > 0, BI["eye.L"]] = 1; ew[E[:, 0] <= 0, BI["eye.R"]] = 1; add("eyes", E, ef, evt, ew)
    add("lash", P, group("eyelashes"), VT, WM, D_); add("teeth", P, group("teeth"), VT, WM, D_); add("tongue", P, group("tongue"), VT, WM, D_); add("shirt", shirt, sf, VT, WM); tail, tf = garment(SKIRT, lambda Q: (Q[:, 1] < hip + .9) & (Q[:, 1] > hip - (3.4 if cloth == "kurta" else 1.5)), .22, 2, .05); add("tail", tail, tf if cloth != "blouse" else kf[:1], VT, WM); add("pant", skirt if cloth == "blouse" else pant, kf if cloth == "blouse" else pf, VT, WM)
    if cloth == "blouse":  # the end of the saree, drawn over the head and hanging like a shroud
        nr, na = 70, 96; A0 = np.linspace(-np.pi, np.pi, na, endpoint=False) + np.pi/na; ys = np.concatenate([top + .20 - .42*np.linspace(0, 1, 10)**2, np.linspace(top - .32, hip - 3.2, nr - 10)]); ax = np.array([0, hc[2] - .15*sc]); pts = np.concatenate([P[:13380], H[0][0][:, ::3].reshape(-1, 3)]); pts = pts[np.abs(pts[:, 0]) < ux*.62]
        pa = np.arctan2(pts[:, 0] - ax[0], pts[:, 2] - ax[1]); pr = np.hypot(pts[:, 0] - ax[0], pts[:, 2] - ax[1]); Rr = np.zeros((nr, na)); ai = ((pa + np.pi)/(2*np.pi)*na).astype(int) % na
        for i, y in enumerate(ys):
            k = np.abs(pts[:, 1] - y) < .14
            if k.any(): np.maximum.at(Rr[i], ai[k], pr[k])
        for i in range(1, nr): Rr[i] = np.maximum(Rr[i], Rr[i - 1] - .045)
        for _ in range(7): Rr = np.maximum(Rr, .25*(np.roll(Rr, 1, 1) + np.roll(Rr, -1, 1)) + .5*Rr); Rr[1:-1] = .25*Rr[:-2] + .5*Rr[1:-1] + .25*Rr[2:]
        d = np.clip((top - ys)/(top - hip), 0, 1.4)[:, None]; Rr = Rr + .10 + .16*np.clip(d*2.2, 0, 1) + d*(.10*np.sin(A0*17) + .07*np.sin(A0*29 + 2*d) + .05*np.sin(A0*7 + 5*d)); dome = np.sqrt(1 - (1 - np.clip((top + .20 - ys)/1.15, 0, 1))**2); lim = Rr[np.argmin(np.abs(ys - (top - 1.0)))]; Rr = np.where(dome[:, None] < 1, lim*dome[:, None] + .005, Rr)
        gap = np.interp((ys - eye[1])/sc, [-9, -3.2, -1.6, -.9, 0, .55, .95, 1.1], [.10, .25, .62, .74, .74, .66, .35, 0]); Ag = np.stack([np.interp(A0, [-np.pi, np.pi], [-np.pi + 0, np.pi]) for _ in ys]); sg = np.sign(Ag); Ag = sg*(gap[:, None] + (np.abs(Ag))*(np.pi - gap[:, None])/np.pi)
        src = np.stack([np.interp(a, A0, r, period=2*np.pi) for a, r in zip(Ag, Rr)]); Q = np.stack([ax[0] + np.sin(Ag)*src, np.repeat(ys[:, None], na, 1), ax[1] + np.cos(Ag)*src], -1).reshape(-1, 3); uvv = np.stack([np.broadcast_to(np.abs(Ag)*3, src.shape), np.repeat(ys[:, None], na, 1)], -1).reshape(-1, 2)
        sw = np.zeros((nr*na, len(order))); h_ = np.repeat(smooth(ys, neck[1] - .6, neck[1] + 1.0)[:, None], na, 1).ravel(); sw[:, BI["head"]] = h_; sw[:, BI["spine01"]] = 1 - h_; edge = np.exp(-(np.abs(A0)/.16)**2); mk2 = np.zeros((nr*na, 4)); mk2[:, 0] = np.broadcast_to(edge, src.shape).ravel()
        half = na//2; fs = [[(i*na + j, i*na + j), (i*na + (j + 1) % na, i*na + (j + 1) % na), ((i + 1)*na + (j + 1) % na, (i + 1)*na + (j + 1) % na), ((i + 1)*na + j, (i + 1)*na + j)] for i in range(nr - 1) for j in range(na) if j != half - 1 or gap[i] < .02]
        add("veil", Q, fs, uvv, sw, None, mk2)
    pos = np.concatenate(verts["pos"]); g0 = P[:13380, 1].min(); z = lambda a: (a - [0, g0, 0])*.1
    # strands follow the head
    A = [z(a) for a, _ in H]; hw = [w*.1 for _, w in H]; rootn = [a.shape for a in A]; buf = []; meta = {"parts": parts, "bones": [[b, BI.get(up(RIG["bones"][b]["parent"])) if RIG["bones"][b]["parent"] else -1, z(joint[RIG["bones"][b]["head"]]).round(5).tolist()] for b in order], "hair": [[int(a.shape[0]), int(a.shape[1]), float(w[0])] for a, w in zip(A, hw)], "eye": z(eye).tolist(), "size": float(sc*.1), "head": z(hc).tolist(), "views": {}}; n = 0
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
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n in (sys.argv[3].split(",") if len(sys.argv) > 3 else CAST): CAST[n]()
