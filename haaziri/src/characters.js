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
const CLOTH = {
  kamla: () => { const t = CLOTH.tara(), c = document.createElement('canvas'); c.width = t.image.width; c.height = t.image.height; const g = c.getContext('2d'); g.filter = 'hue-rotate(118deg) saturate(1.25) brightness(.92)'; g.drawImage(t.image, 0, 0); const k = t.clone(); k.image = c; k.needsUpdate = true; return k; },
  tara: () => canvasTex(1024, 512, (g, w, h) => { g.fillStyle = '#23857e'; g.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) for (let j = 0; j < 7; j++) { const x = (i + (j % 2) / 2) * 64, y = 20 + j * 58; g.fillStyle = '#f3c457'; for (let k = 0; k < 6; k++) { g.beginPath(); g.ellipse(x + 8 * Math.cos(k * 1.047), y + 8 * Math.sin(k * 1.047), 5, 3, k * 1.047, 0, 7); g.fill(); } g.fillStyle = '#e4453f'; g.beginPath(); g.arc(x, y, 3.5, 0, 7); g.fill(); } g.fillStyle = '#c8302f'; g.fillRect(0, h - 74, w, 74); g.fillStyle = '#f6c84e'; g.fillRect(0, h - 80, w, 7); g.fillRect(0, h - 12, w, 7); for (let i = 0; i < 32; i++) { g.beginPath(); g.moveTo(i * 32, h - 18); g.lineTo(i * 32 + 16, h - 66); g.lineTo(i * 32 + 32, h - 18); g.fill(); } }),
  golu: () => canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#f2b51f'; g.fillRect(0, 0, w, h); for (let y = 0; y < 512; y += 8) { g.fillStyle = y % 16 ? 'rgba(120,60,0,.18)' : 'rgba(255,240,170,.18)'; g.fillRect(0, y, w, 3); } g.fillStyle = '#d8462f'; g.fillRect(0, 210, w, 34); g.fillRect(0, 300, w, 34); g.fillStyle = '#fff4d6'; g.fillRect(0, 250, w, 44); }),
  dadi: () => canvasTex(1024, 512, (g, w, h) => { g.fillStyle = '#c98429'; g.fillRect(0, 0, w, h); g.fillStyle = '#7a2b1c'; for (let i = 0; i < 24; i++) for (let j = 0; j < 10; j++) { g.beginPath(); g.arc((i + (j % 2) / 2) * 43, 14 + j * 46, 5, 0, 7); g.fill(); } g.fillStyle = '#6a2140'; g.fillRect(0, h - 60, w, 60); g.fillStyle = '#ffd766'; g.fillRect(0, h - 66, w, 6); }),
};
const sari = () => canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#5a3c92'; g.fillRect(0, 0, w, h); g.fillStyle = '#e8c35a'; for (let i = 0; i < 12; i++) for (let j = 0; j < 12; j++) { g.beginPath(); g.arc((i + (j % 2) / 2) * 43, j * 43 + 10, 4, 0, 7); g.fill(); } g.fillStyle = '#f0c654'; g.fillRect(0, h - 34, w, 26); g.fillRect(0, 8, w, 22); });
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
  if (o.kind === 'tara' || o.kind === 'kamla') {
    fringe(head, hair, .16, [[-.12, .66], [-.36, .56], [-.60, .47], [-.84, .33], [-1.08, .10], [-1.30, -.28, .045], [.42, .64], [.66, .52], [.90, .34], [1.12, .06], [1.32, -.30, .045]], .062);
    for (const s of [-1, 1]) head.add(mesh(ball(.021), mat('#ffd45e', { metalness: .9, roughness: .2 }), [s * .378, -.095, .02]), mesh(new THREE.ConeGeometry(.02, .04, 10), mat('#ffd45e', { metalness: .9, roughness: .2 }), [s * .378, -.128, .02]));
    head.add(mesh(capsule(.008, .1), hair, [.05, .4, 0], 1, [0, 0, -.7]), mesh(capsule(.007, .09), hair, [-.09, .39, -.02], 1, [0, 0, .8]));
    head.add(mesh(ball(.013), mat('#c3122e'), [0, .115, .347], [1, 1, .4]));
    o.braid = new THREE.Group(); o.braid.position.set(.27, -.16, -.02); head.add(o.braid);
    for (let i = 0; i < 6; i++) o.braid.add(mesh(ball(.062 - i * .005), hair, [.02 + (i % 2) * .018, -i * .075, .02 + i * .022], [1, .8, .9]));
    o.braid.add(mesh(new THREE.TorusGeometry(.034, .016, 8, 18), mat('#e02235'), [.03, -.44, .14], 1, [1.4, 0, 0]), mesh(ball(.04), hair, [.03, -.5, .15], [.8, 1.4, .8]));
    const sc = mat('#d3182b', { roughness: .95 });
    if (o.kind === 'tara') g.add(mesh(new THREE.TorusGeometry(.135, .055, 14, 32), sc, [0, .87, .01], [1.1, 1, 1.1], [Math.PI / 2 + .1, 0, 0]), mesh(capsule(.05, .22), sc, [-.09, .69, .18], [1, 1, .4], [-.2, 0, -.1]));
  }
  if (o.kind === 'kamla') { // round gold glasses, and a second braid
    const gl = mat('#a88436', { metalness: .8, roughness: .3 }); for (const s of [-1, 1]) head.add(mesh(new THREE.TorusGeometry(.123, .0085, 10, 44), gl, [s * .14, .0, .368], 1, [0, s * .12, 0]), mesh(capsule(.006, .3), gl, [s * .315, .01, .21], 1, [Math.PI / 2, 0, s * .1])); head.add(mesh(capsule(.007, .03), gl, [0, .01, .385], 1, [0, 0, Math.PI / 2])); const b2 = o.braid.clone(); b2.position.x = -.31; head.add(b2);
  }
  if (o.kind === 'golu') {
    for (let i = 0; i < 9; i++) { const u = i / 8 * 2 - 1; head.add(mesh(new THREE.ConeGeometry(.062, .17, 10), hair, [u * .27, .225 - Math.abs(u) * .05, .325 - u * u * .15], [1, 1, .5], [2.75, 0, u * .7 + (i % 2) * .3])); }
    for (let i = 0; i < 4; i++) head.add(mesh(new THREE.ConeGeometry(.045, .15, 8), hair, [-.06 + i * .04, .4, -.03], 1, [0, 0, .5 - i * .33]));
  }
  if (o.kind === 'dadi') {
    head.add(mesh(ball(.15), hair, [0, .2, -.24]));
    for (const s of [-1, 1]) {
      for (const [y, w] of [[-.125, .05], [-.148, .035]]) head.add(mesh(new THREE.TorusGeometry(w, .0035, 6, 16, 1.6), mat('#8f5338'), [s * .14, y + .05, .335], 1, [0, s * .35, Math.PI + .77]));
      const gl = mat('#8a6a24', { metalness: .8, roughness: .3 });
      head.add(mesh(new THREE.TorusGeometry(.123, .0095, 10, 44), gl, [s * .14, .0, .368], 1, [0, s * .12, 0]), mesh(capsule(.006, .3), gl, [s * .315, .01, .21], 1, [Math.PI / 2, 0, s * .1]));
      head.add(mesh(capsule(.005, .07), mat('#8f5338'), [s * .165, -.155, .325], 1, [0, 0, s * .55])); // laugh lines
      head.add(mesh(ball(.018), mat('#d9a520', { metalness: .9, roughness: .25 }), [s * .365, -.1, .01]));
    }
    head.add(mesh(capsule(.007, .03), mat('#8a6a24', { metalness: .8 }), [0, .01, .385], 1, [0, 0, Math.PI / 2]), mesh(ball(.021), mat('#a80f22'), [0, .125, .345], [1, 1, .4]));
    for (const y of [.185, .205]) head.add(mesh(capsule(.0032, .13), mat('#8f5338'), [0, y, .318], 1, [0, 0, Math.PI / 2]));
    fringe(head, hair, 0, [[-.30, .74], [-.56, .62], [-.82, .46], [-1.06, .22], [.30, .74], [.56, .62], [.82, .46], [1.06, .22]], .058);
    // saree: drape over the back of the head and across the chest
    const sariM = mat('#fff', { roughness: .85, side: THREE.DoubleSide, map: sari() });
    head.add(mesh(new THREE.SphereGeometry(R * 1.2, 44, 26, 0, Math.PI * 2, 0, 1.55), sariM, [0, .0, -.05], [1, 1.02, 1], [-1.12, 0, 0]));
    g.add(mesh(new THREE.TorusGeometry(.2, .075, 12, 36), sariM, [0, .69, .0], [.95, 1.5, .8], [Math.PI / 2 - .25, .5, 0]));
    g.add(mesh(lathe([[.13, .9], [.23, .8], [.27, .6], [.3, .3]]), sariM, [0, -.02, -.045], [1, 1, .9]));
  }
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

export function masterji() {
  const g = new THREE.Group(), coat = mat('#0b0f16', { roughness: .45 }), dark = mat('#030406', { roughness: .8 });
  const cg = lathe([[.44, .02], [.36, .5], [.25, 1.2], [.27, 1.75], [.23, 2.02], [.1, 2.14], [.062, 2.34]]), cv = cg.attributes.position; coat.side = THREE.DoubleSide;
  for (let i = 0; i < cv.count; i++) { const y = cv.getY(i), a = Math.atan2(cv.getZ(i), cv.getX(i)), low = Math.max(0, 1 - y / .9), f = 1 + low * .10 * Math.sin(a * 9); cv.setXYZ(i, cv.getX(i) * f, y + low * low * .16 * (Math.sin(a * 7) + Math.sin(a * 13 + 1)), cv.getZ(i) * f); } cg.computeVertexNormals(); g.add(mesh(cg, coat));
  const head = new THREE.Group(); head.position.y = 2.5; g.add(head);
  head.add(mesh(ball(.2), dark, [0, 0, 0], [.80, 1.32, .88]));
  for (let i = 0; i < 9; i++) { const a = -1.3 + i * .325; head.add(lock([[Math.sin(a) * .06, .27, .04], [Math.sin(a) * .15, .20, Math.cos(a) * .14], [Math.sin(a) * .185, .07 - Math.abs(a) * .1, Math.cos(a) * .175], [Math.sin(a) * .18, -.02 - Math.abs(a) * .13, Math.cos(a) * .17]].map(p => new THREE.Vector3(...p)), .022, dark)); }
  const glow = new THREE.MeshBasicMaterial({ color: '#a8e4ff', fog: false });
  for (const s of [-1, 1]) { const r = mesh(new THREE.TorusGeometry(.058, .0085, 8, 30), glow, [s * .075, .03, .185]); r.castShadow = false; head.add(r); }
  const pin = new THREE.MeshBasicMaterial({ color: '#fff', fog: false }), pins = [-1, 1].map(s => { const k = mesh(ball(.012, 12, 8), pin, [s * .075, .03, .176]); k.castShadow = false; head.add(k); return k; });
  // the mouth nobody should see: a black gap with teeth of broken chalk
  const maw = new THREE.Group(); maw.position.set(0, -.13, .150); maw.visible = false; head.add(maw); const chalk = new THREE.MeshBasicMaterial({ color: '#cfe6ef', fog: false }), teeth = []; const hole = mesh(ball(.09), new THREE.MeshBasicMaterial({ color: '#000', fog: false }), [0, 0, 0], [1, 1, .3]); maw.add(hole);
  for (let i = 0; i < 14; i++) { const u = (i % 7) / 6 * 2 - 1, k = mesh(new THREE.CylinderGeometry(.007, .0085, .036 + .02 * Math.abs(Math.sin(i * 5.3)), 8), chalk, [0, 0, .03]); maw.add(k); teeth.push([k, u, i < 7 ? 1 : -1, Math.sin(i * 7.7) * .12]); }
  const nk = mesh(capsule(.008, .02), glow, [0, .035, .19], 1, [0, 0, Math.PI / 2]); nk.castShadow = false; head.add(nk);
  const limb = (a, b, r, m) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), k = mesh(capsule(r, A.distanceTo(B)), m); k.position.copy(A).add(B).multiplyScalar(.5); k.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.sub(A).normalize()); g.add(k); };
  limb([.24, 1.93, 0], [.46, 1.45, .1], .06, coat); limb([.46, 1.45, .1], [.4, 1.9, .3], .05, coat);
  limb([-.24, 1.93, 0], [-.42, 1.35, .05], .06, coat); limb([-.42, 1.35, .05], [-.2, 1.1, .3], .05, coat);
  const bone = mat('#9fb4bd', { roughness: .4, emissive: '#23343d', emissiveIntensity: .5 }); g.add(mesh(ball(.06), bone, [.4, 1.93, .3]), mesh(ball(.06), bone, [-.18, 1.08, .32]));
  for (let i = 0; i < 4; i++) { limb([-.2 + i * .035, 1.07, .37], [-.17 + i * .05, .95, .43], .011, bone); limb([-.17 + i * .05, .95, .43], [-.13 + i * .055, .79, .41], .008, bone); limb([.36 + i * .025, 1.95, .34], [.34 + i * .02, 1.84, .38], .011, bone); }
  g.add(mesh(new THREE.BoxGeometry(.34, .44, .05), mat('#5b1518'), [-.12, 1.08, .37], 1, [0, 0, .1]), mesh(new THREE.BoxGeometry(.32, .42, .035), mat('#c9b98f'), [-.11, 1.085, .372], 1, [0, 0, .1]));
  limb([.4, 1.7, .3], [.12, 2.98, .1], .014, mat('#3b2a1c'));
  // umbrella canopy with sagging panels
  const u = new THREE.SphereGeometry(.95, 64, 16, 0, Math.PI * 2, 0, 1.12), p = u.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), d = Math.hypot(x, z), k = Math.abs(Math.sin(Math.atan2(z, x) * 4)); p.setY(i, p.getY(i) * .75 + k * d * d * .16); }
  u.computeVertexNormals(); g.add(mesh(u, mat('#0a0d14', { side: THREE.DoubleSide, roughness: .3 }), [.1, 2.28, .1]), mesh(capsule(.012, .1), dark, [.1, 3.03, .1]));
  const drops = []; const dm = mat('#9fd4ee', { roughness: .1, emissive: '#3d7d9c', emissiveIntensity: .5 });
  for (let i = 0; i < 24; i++) { const d = mesh(ball(.013, 8, 6), dm, [0, 0, 0], [1, 2.4, 1]); d.castShadow = false; g.add(d); drops.push(d); }
  return { g, head, pins, scream(k) { maw.visible = k > .02; hole.scale.set(.75 + .35 * k, .2 + 1.35 * k, .3); maw.position.y = -.11 - .05 * k; for (const [m, u, s, z] of teeth) { m.position.set(u * (.055 + .03 * k), s * (.012 + .105 * k) * Math.sqrt(1.12 - u * u), .028 - u * u * .012); m.rotation.z = z; } pins.forEach(p => p.scale.setScalar(1 + .4 * k)); }, tick(t) { drops.forEach((d, i) => { const a = Math.floor(i % 8) * Math.PI / 4, q = (t * .9 + i * .377) % 1; d.position.set(.1 + Math.cos(a) * .86, 2.62 - q * q * 2.6, .1 + Math.sin(a) * .86); }); } };
}
