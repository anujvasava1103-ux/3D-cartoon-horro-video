import * as THREE from 'three';
export const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: .7, ...o });
export function mesh(geo, m, p = [0, 0, 0], s, r) {
  const x = new THREE.Mesh(geo, m); x.position.set(...p);
  if (s) x.scale.set(...(Array.isArray(s) ? s : [s, s, s])); if (r) x.rotation.set(...r);
  x.castShadow = x.receiveShadow = true; return x;
}
export const ball = (r, w = 28, h = 20) => new THREE.SphereGeometry(r, w, h);
const capsule = (r, l) => new THREE.CapsuleGeometry(r, l, 6, 14);
const lathe = pts => new THREE.LatheGeometry(new THREE.SplineCurve(pts.map(p => new THREE.Vector2(...p))).getPoints(28), 36);
const R = .36;
function canvasTex(w, h, draw, rx = 1, ry = 1) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); return t; }
// clothes: u runs around the body, v from hem (0) to neck (1)
const weave = (g, w, h, a = .10) => { for (let y = 0; y < h; y += 6) { g.fillStyle = y % 12 ? `rgba(0,0,0,${a})` : `rgba(255,255,255,${a})`; g.fillRect(0, y, w, 2); } };
export const knit = () => canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#c3262e'; g.fillRect(0, 0, w, h); for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) { g.strokeStyle = (x + y) % 2 ? '#e0474a' : '#96161f'; g.lineWidth = 3; g.beginPath(); g.moveTo(x * 16 + 2, y * 16); g.lineTo(x * 16 + 8, y * 16 + 11); g.lineTo(x * 16 + 14, y * 16); g.stroke(); } });
const CLOTH = {
  aarav: () => canvasTex(1024, 512, (g, w, h) => { g.fillStyle = '#5f8fc9'; g.fillRect(0, 0, w, h); for (let i = 0; i < 32; i++) { g.fillStyle = i % 2 ? '#dce9f6' : '#3f6aa6'; g.fillRect(i * 32, 0, i % 2 ? 7 : 4, h); } g.fillStyle = '#f4f8fc'; g.fillRect(w * .25 - 9, 0, 18, h); g.fillStyle = '#28466f'; for (let j = 0; j < 4; j++) { g.beginPath(); g.arc(w * .25, 90 + j * 95, 9, 0, 7); g.fill(); } weave(g, w, h, .05); }),
  maa: () => canvasTex(1024, 512, (g, w, h) => { g.fillStyle = '#a92a4e'; g.fillRect(0, 0, w, h); g.fillStyle = '#f0bd58'; for (let i = 0; i < 26; i++) for (let j = 0; j < 10; j++) { const x = (i + (j % 2) / 2) * 40, y = 16 + j * 44; g.beginPath(); g.ellipse(x, y, 4, 8, .6, 0, 7); g.fill(); g.beginPath(); g.ellipse(x + 7, y + 2, 4, 8, -.6, 0, 7); g.fill(); } g.fillStyle = '#e6a63a'; g.fillRect(0, h - 58, w, 50); g.fillStyle = '#7c1634'; for (let i = 0; i < 40; i++) { g.beginPath(); g.arc(i * 26, h - 33, 8, 0, 7); g.fill(); } weave(g, w, h, .04); }),
  papa: () => canvasTex(1024, 512, (g, w, h) => { g.fillStyle = '#8b9a86'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(50,66,56,.55)'; g.lineWidth = 3; for (let i = 0; i < 26; i++) { g.beginPath(); g.moveTo(i * 40, 0); g.lineTo(i * 40, h); g.stroke(); } for (let i = 0; i < 13; i++) { g.beginPath(); g.moveTo(0, i * 40); g.lineTo(w, i * 40); g.stroke(); } g.fillStyle = 'rgba(40,52,44,.6)'; g.fillRect(w * .25 - 2, 0, 4, h); g.fillStyle = '#e8e4d4'; for (let j = 0; j < 5; j++) { g.beginPath(); g.arc(w * .25 + 8, 60 + j * 84, 8, 0, 7); g.fill(); } weave(g, w, h, .05); }),
};
const sari = () => canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#d8577a'; g.fillRect(0, 0, w, h); g.fillStyle = '#f7d684'; for (let i = 0; i < 12; i++) for (let j = 0; j < 12; j++) { g.beginPath(); g.arc((i + (j % 2) / 2) * 43, j * 43 + 10, 3.5, 0, 7); g.fill(); } g.fillStyle = '#f0bd58'; g.fillRect(0, h - 34, w, 26); g.fillRect(0, 8, w, 20); });
const sp = (az, el, r = .388) => new THREE.Vector3(r * Math.sin(az) * Math.cos(el) * 1.02, r * Math.sin(el) + .012, r * Math.cos(az) * Math.cos(el) - .008);
// tapered lock of hair following the skull
function lock(pts, r, m) { const c = new THREE.CatmullRomCurve3(pts), n = 22, k = 9, g = new THREE.TubeGeometry(c, n, r, k), p = g.attributes.position; for (let i = 0; i <= n; i++) { const o = c.getPointAt(i / n), f = Math.sin(Math.PI * Math.min(1, .28 + .72 * i / n)) ** .7 + .04; for (let j = 0; j <= k; j++) { const q = i * (k + 1) + j; p.setXYZ(q, o.x + (p.getX(q) - o.x) * f, o.y + (p.getY(q) - o.y) * f, o.z + (p.getZ(q) - o.z) * f); } } g.computeVertexNormals(); return mesh(g, m); }
function fringe(head, m, part, ends, r) { for (const [az, el, rr] of ends) { const a0 = part + Math.sign(az - part) * .10, e0 = 1.22; head.add(lock([sp(a0, e0, .372), sp(a0 + (az - a0) * .35, e0 + (el - e0) * .38, .402), sp(a0 + (az - a0) * .75, e0 + (el - e0) * .75, .404), sp(az, el, .378)], rr || r, m)); } }

function headGeo(skin, blush) {
  const g = ball(R, 72, 54), p = g.attributes.position, col = [], a = new THREE.Color(skin), b = new THREE.Color(blush), c = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    let x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const low = Math.max(0, -y / R), ck = Math.exp(-((Math.abs(x) - .19) ** 2 + (y + .12) ** 2) / .009) * (z > 0 ? 1 : 0);
    x *= 1 + .10 * Math.sin(Math.min(1, low * 1.6) * Math.PI) - .18 * low * low; y *= .97; z *= .94 + .03 * low;
    z += ck * .018; p.setXYZ(i, x, y, z);
    c.copy(a).lerp(b, Math.min(1, ck * .75)); col.push(c.r, c.g, c.b);
  }
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
}

function eye(side, skinMat, iris) {
  const g = new THREE.Group(), r = .108, ball0 = new THREE.Group(); g.position.set(side * .137, .01, .245);
  ball0.add(mesh(ball(r), mat('#fffaf2', { roughness: .15 })));
  const cap = (rr, th, m) => { const k = mesh(new THREE.SphereGeometry(rr, 32, 10, 0, 7, 0, th), m); k.rotation.x = Math.PI / 2; k.castShadow = false; ball0.add(k); return k; };
  cap(r * 1.008, .66, mat('#150804', { roughness: .15 })); cap(r * 1.016, .59, mat(iris, { roughness: .12, emissive: iris, emissiveIntensity: .25 }));
  const pupil = cap(r * 1.026, .34, mat('#050304', { roughness: .08 }));
  const hl = new THREE.MeshBasicMaterial({ color: '#fff' });
  const h1 = mesh(ball(.021, 12, 8), hl, [.032, .043, .098]), h2 = mesh(ball(.010, 10, 8), hl, [-.032, -.03, .102]); h1.castShadow = h2.castShadow = false;
  const ring = mesh(new THREE.TorusGeometry(.047, .011, 8, 30, 2.2), new THREE.MeshBasicMaterial({ color: '#e0924e', transparent: true, opacity: .55 }), [0, 0, r * .955], [1, 1, .4], [0, 0, Math.PI + .47]); ring.castShadow = false; ball0.add(ring);
  const lid = new THREE.Group();
  for (let i = 0; i < 4; i++) { const a = side * (.35 + i * .24), k = mesh(new THREE.ConeGeometry(.0085, .05 + i * .006, 6), mat('#140a08'), [Math.sin(a) * r * 1.2, .012, Math.cos(a) * r * 1.2], 1, [Math.PI / 2 - .5, 0, 0]); k.rotation.set(Math.PI / 2 - .55, a, 0, 'YXZ'); lid.add(k); } lid.add(mesh(new THREE.SphereGeometry(r * 1.09, 32, 14, 0, 7, 0, Math.PI / 2), skinMat));
  lid.add(mesh(new THREE.TorusGeometry(r * 1.10, .0085, 8, 40), mat('#140a08'), [0, 0, 0], 1, [Math.PI / 2, 0, 0]));
  g.add(ball0, h1, h2, lid); return { g, ball0, lid, pupil, hl: [h1, h2] };
}

function arm(side, sleeve, skinMat, y, w) {
  const g = new THREE.Group(); g.position.set(side * w, y, 0);
  g.add(mesh(ball(.075), sleeve), mesh(capsule(.062, .15), sleeve, [0, -.11, 0]));
  const e = new THREE.Group(); e.position.y = -.23; g.add(e);
  e.add(mesh(capsule(.046, .15), skinMat, [0, -.09, 0]), mesh(ball(.062), skinMat, [0, -.225, 0], [1, 1.1, .8]));
  for (let i = -1; i < 2; i++) e.add(mesh(capsule(.018, .045), skinMat, [i * .032, -.285, .008]));
  e.add(mesh(capsule(.019, .035), skinMat, [-side * .062, -.225, .025], 1, [0, 0, -side * .6]));
  return { g, e };
}

export function person(o) {
  const g = new THREE.Group(), head = new THREE.Group(), skinMat = mat(o.skin, { roughness: .52, emissive: '#5a1c0a', emissiveIntensity: .10 });
  const cloth = mat(o.cloth, { roughness: .9, map: null }), trim = mat(o.trim, { roughness: .6 }), hair = mat(o.hair, { roughness: .42 });
  g.add(mesh(lathe([[.001, .3], [.27, .3], [.255, .42], [.2, .62], [.175, .76], [.13, .845], [.07, .87]]), mat('#fff', { roughness: .92, map: CLOTH[o.kind]() })));
  head.scale.setScalar(.93);
  g.add(mesh(new THREE.TorusGeometry(.265, .018, 8, 40), trim, [0, .315, 0], 1, [Math.PI / 2, 0, 0]));
  g.add(mesh(capsule(.075, .1), skinMat, [0, .87, 0]));
  for (const s of [-1, 1]) g.add(mesh(capsule(.07, .2), mat(o.legs), [s * .1, .2, 0]), mesh(ball(.09), skinMat, [s * .1, .045, .05], [.85, .55, 1.4]));
  const L = arm(-1, cloth, skinMat, .77, .19), Rr = arm(1, cloth, skinMat, .77, .19); g.add(L.g, Rr.g);
  head.position.y = 1.2; g.add(head);
  head.add(mesh(headGeo(o.skin, o.blush), mat('#fff', { vertexColors: true, roughness: .5, emissive: '#5a1c0a', emissiveIntensity: .10 })));
  head.add(mesh(ball(.043), skinMat, [0, -.065, .352], [1.05, .85, .9]));
  for (const s of [-1, 1]) head.add(mesh(ball(.072), skinMat, [s * .352, -.02, 0], [.5, 1, .8]));
  const eyes = [eye(-1, skinMat, o.iris), eye(1, skinMat, o.iris)]; eyes.forEach(e => head.add(e.g));
  const brows = [-1, 1].map(s => { const b = mesh(capsule(.0135, .085), hair, [s * .14, .152, .322], 1, [0, s * .35, Math.PI / 2]); head.add(b); return b; });
  // mouth
  const mouth = new THREE.Group(); mouth.position.set(0, -.185, .305); mouth.rotation.x = .22; head.add(mouth);
  const inner = mesh(ball(.07), mat('#3a0508', { roughness: .4 }), [0, 0, 0], [1, 1, .35]), tongue = mesh(ball(.04), mat('#c2424a'), [0, -.02, .012], [1, .5, .35]);
  const teeth = mesh(capsule(.012, .05), mat('#fff8ec', { roughness: .3 }), [0, .03, .016], 1, [0, 0, Math.PI / 2]);
  const mk = (rad, arc) => mesh(new THREE.TorusGeometry(rad, .0085, 8, 30, arc), mat('#5d1a16'), [0, 0, 0]);
  const smile = mk(.085, 1.7); smile.rotation.z = -Math.PI / 2 - .85; smile.position.set(0, .07, .022);
  const frown = mk(.07, 1.5); frown.rotation.z = Math.PI / 2 - .75; frown.position.set(0, -.065, .022);
  mouth.add(inner, tongue, teeth, smile, frown);
  // hair
  // strand grooves radiating from the crown
  const cg = new THREE.SphereGeometry(R * 1.055, 220, 40, 0, Math.PI * 2, 0, 1.72), cp = cg.attributes.position;
  for (let i = 0; i < cp.count; i++) { const x = cp.getX(i), y = cp.getY(i), z = cp.getZ(i), th = Math.acos(y / (R * 1.055)), ph = Math.atan2(z, x), k = 1 + Math.min(1, th * 1.6) * (.016 * Math.sin(ph * 23 + Math.sin(ph * 3) * 2) + .008 * Math.sin(ph * 51)) + .012 * Math.exp(-((th - 1.45) ** 2) / .05); cp.setXYZ(i, x * k, y * k, z * k); }
  cg.computeVertexNormals();
  const cap = mesh(cg, hair, [0, .012, -.012], [1.02, 1, 1], [-.6, 0, 0]); head.add(cap);
  const gold = mat('#ffd45e', { metalness: .9, roughness: .2 });
  if (o.kind === 'aarav') { // soft hair swept to one side, one stubborn tuft
    fringe(head, hair, -.42, [[-.62, .58], [-.86, .44], [-1.10, .20], [-1.32, -.06, .05], [-.16, .50], [.10, .46], [.36, .44], [.62, .40], [.88, .30], [1.12, .10], [1.32, -.10, .05]], .068);
    for (const [x, r] of [[-.05, .5], [.02, .1], [.08, -.35]]) head.add(mesh(new THREE.ConeGeometry(.034, .15, 10), hair, [x, .425, -.06], 1, [-.25, 0, r]));
  }
  if (o.kind === 'maa') { // centre parting, heavy braid over the shoulder, saree across the chest
    fringe(head, hair, 0, [[-.34, .72], [-.62, .58], [-.90, .36], [-1.14, .04], [-1.34, -.34, .05], [.34, .72], [.62, .58], [.90, .36], [1.14, .04], [1.34, -.34, .05]], .064);
    head.add(mesh(capsule(.011, .15), mat('#c3122e'), [0, .372, .145], [1, 1, .6], [.95, 0, 0]), mesh(ball(.021), mat('#c3122e'), [0, .118, .347], [1, 1, .4]), mesh(new THREE.TorusGeometry(.012, .0035, 8, 16), gold, [.036, -.082, .372]));
    for (const s of [-1, 1]) head.add(mesh(ball(.022), gold, [s * .378, -.095, .02]), mesh(new THREE.SphereGeometry(.034, 16, 10, 0, 7, 0, 1.6), gold, [s * .378, -.155, .02]));
    o.braid = new THREE.Group(); o.braid.position.set(-.25, -.20, .02); head.add(o.braid); for (let i = 0; i < 9; i++) o.braid.add(mesh(ball(.080 - i * .0045), hair, [-.01 + (i % 2) * .024, -i * .076, .05 + Math.min(i, 3) * .045], [1, .8, .85])); o.braid.add(mesh(new THREE.TorusGeometry(.040, .016, 8, 18), mat('#f0bd58'), [0, -.68, .18], 1, [1.5, 0, 0]), mesh(ball(.045), hair, [0, -.75, .18], [.8, 1.5, .8]));
    const sm = mat('#fff', { roughness: .8, side: THREE.DoubleSide, map: sari() }); g.add(mesh(new THREE.TorusGeometry(.2, .068, 12, 36), sm, [0, .69, 0], [.95, 1.5, .8], [Math.PI / 2 - .25, -.5, 0]), mesh(lathe([[.15, .86], [.22, .74], [.26, .55], [.29, .3]]), sm, [0, -.02, -.05], [1, 1, .9]));
    for (const a of [L, Rr]) for (let i = 0; i < 3; i++) a.e.add(mesh(new THREE.TorusGeometry(.052, .009, 8, 22), i === 1 ? mat('#c3122e', { roughness: .3 }) : gold, [0, -.135 - i * .022, 0], 1, [Math.PI / 2, 0, 0]));
  }
  if (o.kind === 'papa') { // combed back, a moustache, a collar, tired creases
    fringe(head, hair, -.5, [[-.72, .66], [-.96, .46], [-1.18, .18], [-1.36, -.10, .05], [-.22, .74], [.10, .72], [.42, .68], [.72, .56], [.98, .36], [1.20, .10], [1.36, -.10, .05]], .060);
    for (const s of [-1, 1]) { head.add(mesh(capsule(.022, .085), hair, [s * .052, -.126, .352], [1, 1, .7], [0, s * .25, Math.PI / 2 - s * .30]), mesh(capsule(.005, .05), mat('#8a5236'), [s * .15, -.115, .330], 1, [0, 0, Math.PI / 2 - s * .25])); g.add(mesh(new THREE.ConeGeometry(.075, .13, 4), cloth, [s * .075, .845, .115], [1, 1, .4], [.5, 0, Math.PI + s * .5])); }
  }
  if (o.adult) { head.scale.setScalar(o.kind === 'papa' ? .80 : .79); head.position.y = 1.165; g.scale.setScalar(o.adult); g.userData.size = o.adult; }
  const api = { g, head, L, R: Rr, brows, eyes, braid: o.braid,
    // mood: 0 worried .. 1 happy; open: eyelids; wide: shrink pupils; look: [x,y]
    face({ talk = 0, open = 1, wide = 0, look = [0, 0], mood = 0, brow = 0 }) {
      eyes.forEach((e, i) => { e.ball0.rotation.set(-look[1], look[0], 0); e.lid.rotation.x = .85 - 1.5 * open - wide * .2; e.g.scale.setScalar(1 + wide * .13); e.pupil.scale.set(1 - wide * .3, 1, 1 - wide * .3); e.hl.forEach(h => h.visible = open > .4); });
      brows.forEach((b, i) => { const s = i ? 1 : -1; b.position.y = .150 + wide * .045 + brow * .02; b.rotation.z = Math.PI / 2 + s * (mood > .5 ? -.12 : -.38); });
      const op = talk > .07; inner.visible = op; tongue.visible = teeth.visible = talk > .3; smile.visible = !op && mood > .5; frown.visible = !op && mood <= .5;
      inner.scale.set(.75 + .25 * mood + .12 * talk, .15 + .8 * talk, .35); teeth.position.y = .045 * talk; tongue.position.y = -.035 * talk;
    } };
  api.face({}); return api;
}
