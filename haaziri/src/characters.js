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
  cap(r * 1.008, .66, mat('#1d0d06', { roughness: .15 })); cap(r * 1.016, .59, mat(iris, { roughness: .12, emissive: iris, emissiveIntensity: .25 }));
  const pupil = cap(r * 1.026, .34, mat('#050304', { roughness: .08 }));
  const hl = new THREE.MeshBasicMaterial({ color: '#fff' });
  const h1 = mesh(ball(.021, 12, 8), hl, [.032, .043, .098]), h2 = mesh(ball(.010, 10, 8), hl, [-.032, -.03, .102]); h1.castShadow = h2.castShadow = false;
  const lid = new THREE.Group(); lid.add(mesh(new THREE.SphereGeometry(r * 1.09, 32, 14, 0, 7, 0, Math.PI / 2), skinMat));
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
  const cloth = mat(o.cloth, { roughness: .9, map: o.clothMap || null }), trim = mat(o.trim, { roughness: .6 }), hair = mat(o.hair, { roughness: .42 });
  g.add(mesh(lathe([[.001, .3], [.27, .3], [.255, .42], [.2, .62], [.175, .76], [.13, .845], [.07, .87]]), cloth));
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
  for (let i = 0; i < cp.count; i++) { const x = cp.getX(i), y = cp.getY(i), z = cp.getZ(i), th = Math.acos(y / (R * 1.055)), ph = Math.atan2(z, x), k = 1 + Math.min(1, th * 1.6) * (.016 * Math.sin(ph * 23 + Math.sin(ph * 3) * 2) + .008 * Math.sin(ph * 51)) + .05 * Math.exp(-((th - 1.45) ** 2) / .05); cp.setXYZ(i, x * k, y * k, z * k); }
  cg.computeVertexNormals();
  const cap = mesh(cg, hair, [0, .012, -.012], [1.02, 1, 1], [-.6, 0, 0]); head.add(cap);
  if (o.kind === 'tara') {
    for (const s of [-1, 1]) head.add(mesh(capsule(.026, .16), hair, [s * .325, .02, .135], 1, [0, 0, s * .12]));
    head.add(mesh(capsule(.008, .1), hair, [.05, .4, 0], 1, [0, 0, -.7]), mesh(capsule(.007, .09), hair, [-.09, .39, -.02], 1, [0, 0, .8]));
    head.add(mesh(ball(.013), mat('#c3122e'), [0, .115, .347], [1, 1, .4]));
    o.braid = new THREE.Group(); o.braid.position.set(.27, -.16, -.02); head.add(o.braid);
    for (let i = 0; i < 6; i++) o.braid.add(mesh(ball(.062 - i * .005), hair, [.02 + (i % 2) * .018, -i * .075, .02 + i * .022], [1, .8, .9]));
    o.braid.add(mesh(new THREE.TorusGeometry(.034, .016, 8, 18), mat('#e02235'), [.03, -.44, .14], 1, [1.4, 0, 0]), mesh(ball(.04), hair, [.03, -.5, .15], [.8, 1.4, .8]));
    const sc = mat('#d3182b', { roughness: .95 });
    g.add(mesh(new THREE.TorusGeometry(.135, .055, 14, 32), sc, [0, .87, .01], [1.1, 1, 1.1], [Math.PI / 2 + .1, 0, 0]), mesh(capsule(.05, .22), sc, [-.09, .69, .18], [1, 1, .4], [-.2, 0, -.1]));
  }
  if (o.kind === 'golu') {
    for (let i = 0; i < 9; i++) { const u = i / 8 * 2 - 1; head.add(mesh(new THREE.ConeGeometry(.062, .17, 10), hair, [u * .27, .225 - Math.abs(u) * .05, .325 - u * u * .15], [1, 1, .5], [2.75, 0, u * .7 + (i % 2) * .3])); }
    for (let i = 0; i < 4; i++) head.add(mesh(new THREE.ConeGeometry(.045, .15, 8), hair, [-.06 + i * .04, .4, -.03], 1, [0, 0, .5 - i * .33]));
  }
  if (o.kind === 'dadi') {
    head.add(mesh(ball(.15), hair, [0, .2, -.24]));
    for (const s of [-1, 1]) {
      head.add(mesh(ball(.13), hair, [s * .16, .275, .16], [1.15, .5, .7], [.3, s * .4, -s * .5]));
      const gl = mat('#8a6a24', { metalness: .8, roughness: .3 });
      head.add(mesh(new THREE.TorusGeometry(.123, .0095, 10, 44), gl, [s * .14, .0, .368], 1, [0, s * .12, 0]), mesh(capsule(.006, .3), gl, [s * .315, .01, .21], 1, [Math.PI / 2, 0, s * .1]));
      head.add(mesh(capsule(.005, .07), mat('#8f5338'), [s * .165, -.155, .325], 1, [0, 0, s * .55])); // laugh lines
      head.add(mesh(ball(.018), mat('#d9a520', { metalness: .9, roughness: .25 }), [s * .365, -.1, .01]));
    }
    head.add(mesh(capsule(.007, .03), mat('#8a6a24', { metalness: .8 }), [0, .01, .385], 1, [0, 0, Math.PI / 2]), mesh(ball(.021), mat('#a80f22'), [0, .125, .345], [1, 1, .4]));
    // saree: drape over the back of the head and across the chest
    const sari = mat(o.trim, { roughness: .85, side: THREE.DoubleSide });
    head.add(mesh(new THREE.SphereGeometry(R * 1.2, 44, 26, 0, 7, 0, 1.55), sari, [0, .0, -.05], [1, 1.02, 1], [-1.12, 0, 0]));
    g.add(mesh(new THREE.TorusGeometry(.2, .075, 12, 36), sari, [0, .69, .0], [.95, 1.5, .8], [Math.PI / 2 - .25, .5, 0]));
    g.add(mesh(lathe([[.13, .9], [.23, .8], [.27, .6], [.3, .3]]), sari, [0, -.02, -.045], [1, 1, .9]));
  }
  const api = { g, head, L, R: Rr, brows, braid: o.braid,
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
  g.add(mesh(lathe([[.001, 0], [.42, 0], [.33, .5], [.25, 1.2], [.27, 1.75], [.23, 2.02], [.1, 2.14], [.07, 2.3]]), coat));
  const head = new THREE.Group(); head.position.y = 2.46; g.add(head);
  head.add(mesh(ball(.2), dark, [0, 0, 0], [.85, 1.25, .9]));
  const glow = new THREE.MeshBasicMaterial({ color: '#a8e4ff', fog: false });
  for (const s of [-1, 1]) { const r = mesh(new THREE.TorusGeometry(.058, .0085, 8, 30), glow, [s * .075, .03, .185]); r.castShadow = false; head.add(r); }
  const nk = mesh(capsule(.008, .02), glow, [0, .035, .19], 1, [0, 0, Math.PI / 2]); nk.castShadow = false; head.add(nk);
  const limb = (a, b, r, m) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), k = mesh(capsule(r, A.distanceTo(B)), m); k.position.copy(A).add(B).multiplyScalar(.5); k.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.sub(A).normalize()); g.add(k); };
  limb([.24, 1.93, 0], [.46, 1.45, .1], .06, coat); limb([.46, 1.45, .1], [.4, 1.9, .3], .05, coat);
  limb([-.24, 1.93, 0], [-.42, 1.35, .05], .06, coat); limb([-.42, 1.35, .05], [-.2, 1.1, .3], .05, coat);
  const bone = mat('#5f7480', { roughness: .4 }); g.add(mesh(ball(.06), bone, [.4, 1.93, .3]), mesh(ball(.06), bone, [-.18, 1.08, .32]));
  for (let i = 0; i < 4; i++) limb([-.2 + i * .03, 1.07, .36], [-.14 + i * .035, .93, .39], .012, bone);
  g.add(mesh(new THREE.BoxGeometry(.34, .44, .05), mat('#5b1518'), [-.12, 1.08, .37], 1, [0, 0, .1]), mesh(new THREE.BoxGeometry(.32, .42, .035), mat('#c9b98f'), [-.11, 1.085, .372], 1, [0, 0, .1]));
  limb([.4, 1.7, .3], [.12, 2.98, .1], .014, mat('#3b2a1c'));
  // umbrella canopy with sagging panels
  const u = new THREE.SphereGeometry(.95, 64, 16, 0, Math.PI * 2, 0, 1.12), p = u.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), d = Math.hypot(x, z), k = Math.abs(Math.sin(Math.atan2(z, x) * 4)); p.setY(i, p.getY(i) * .75 + k * d * d * .16); }
  u.computeVertexNormals(); g.add(mesh(u, mat('#0a0d14', { side: THREE.DoubleSide, roughness: .3 }), [.1, 2.28, .1]), mesh(capsule(.012, .1), dark, [.1, 3.03, .1]));
  const drops = []; const dm = mat('#9fd4ee', { roughness: .1, emissive: '#3d7d9c', emissiveIntensity: .5 });
  for (let i = 0; i < 24; i++) { const d = mesh(ball(.013, 8, 6), dm, [0, 0, 0], [1, 2.4, 1]); d.castShadow = false; g.add(d); drops.push(d); }
  return { g, head, tick(t) { drops.forEach((d, i) => { const a = Math.floor(i % 8) * Math.PI / 4, q = (t * .9 + i * .377) % 1; d.position.set(.1 + Math.cos(a) * .86, 2.62 - q * q * 2.6, .1 + Math.sin(a) * .86); }); } };
}
