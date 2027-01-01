// helpers shared by every set
import * as THREE from 'three';
import { mat, mesh, ball } from './characters.js';
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = x => { x = cl(x); return x * x * (3 - 2 * x); };
export const seg = (t, a, b) => ease((t - a) / (b - a)), mix = (a, b, k) => a + (b - a) * k;
export const rnd = i => { const s = Math.sin(i * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
export const wob = (t, s = 0) => Math.sin(t * 1.3 + s) * .6 + Math.sin(t * 2.7 + s * 2) * .4;
export const blink = (t, s = 0) => { const p = (t + s) % 2.7; return p < .16 ? Math.abs(p - .08) / .08 : 1; };
export function tex(w, h, draw, rx = 1, ry = 1) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 4; return t;
}
export const speck = (g, w, h, n, col, r = 2) => { for (let i = 0; i < n; i++) { g.globalAlpha = rnd(i) * .16; g.fillStyle = col[i % col.length]; g.beginPath(); g.ellipse(rnd(i + .3) * w, rnd(i + .6) * h, r + rnd(i + .1) * r * 9, r + rnd(i + .2) * r * 4, rnd(i) * 3, 0, 7); g.fill(); } g.globalAlpha = 1; };
export const wood = (base, dark) => tex(256, 512, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); for (let i = 0; i < 90; i++) { g.strokeStyle = dark; g.globalAlpha = .1 + rnd(i) * .3; g.lineWidth = .5 + rnd(i + 5) * 2.5; g.beginPath(); const x = rnd(i + 9) * w; g.moveTo(x, 0); g.bezierCurveTo(x + 14 * rnd(i), h * .3, x - 14 * rnd(i + 1), h * .6, x + 4, h); g.stroke(); } g.globalAlpha = 1; });
export const box = (w, h, d, m, p, r) => mesh(new THREE.BoxGeometry(w, h, d), m, p, 1, r);
export const glowTex = tex(128, 128, (g, w) => { const a = g.createRadialGradient(64, 64, 0, 64, 64, 64); a.addColorStop(0, 'rgba(255,255,255,1)'); a.addColorStop(.3, 'rgba(255,255,255,.35)'); a.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = a; g.fillRect(0, 0, w, w); });
export const glow = (c, s, p, o = 1) => { const k = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: c, transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); k.scale.setScalar(s); k.position.set(...p); return k; };
export const sky = (a, b, c) => tex(8, 256, (g, w, h) => { const l = g.createLinearGradient(0, 0, 0, h); l.addColorStop(0, a); l.addColorStop(.6, b); l.addColorStop(1, c); g.fillStyle = l; g.fillRect(0, 0, w, h); });
export function spot(scene, c, i, p, at, ang = .7, pen = .6) { const l = new THREE.SpotLight(c, i, 0, ang, pen, 1.4); l.position.set(...p); l.target.position.set(...at); l.castShadow = true; l.shadow.mapSize.set(1536, 1536); l.shadow.bias = -.0006; l.shadow.normalBias = .02; l.shadow.radius = 4; l.shadow.camera.near = .3; l.shadow.camera.far = 40; scene.add(l, l.target); return l; }

export function rain(scene, [x0, x1, y1, z0, z1], n, op = .4) {
  const g = new THREE.BufferGeometry(), a = new Float32Array(n * 6); g.setAttribute('position', new THREE.BufferAttribute(a, 3)); const l = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: '#b9d8ff', transparent: true, opacity: op, depthWrite: false })); l.frustumCulled = false; scene.add(l);
  return { l, tick(t) { for (let i = 0; i < n; i++) { const x = x0 + rnd(i) * (x1 - x0), z = z0 + rnd(i + .5) * (z1 - z0), y = y1 - ((rnd(i + .25) + t * (1.5 + rnd(i + .7) * .5)) % 1) * (y1 + .2), h = .16 + rnd(i + .9) * .16; a.set([x, y, z, x + h * .10, y + h, z], i * 6); } g.attributes.position.needsUpdate = true; } };
}
// inner ends of brows and lids go up: worried instead of angry
export const sad = (p, k = -.50) => p.brows.forEach((b, i) => { b.rotation.z = Math.PI / 2 + (i ? 1 : -1) * k; p.eyes[i].lid.rotation.z = (i ? 1 : -1) * k * .7; });
export const rest = p => { p.g.visible = true; p.g.rotation.set(0, 0, 0); p.g.scale.setScalar(p.g.userData.size || 1); p.head.rotation.set(0, 0, 0); p.L.g.rotation.set(0, 0, -.16); p.R.g.rotation.set(0, 0, .16); p.L.e.rotation.set(-.2, 0, 0); p.R.e.rotation.set(-.2, 0, 0); p.eyes.forEach(e => { e.lid.rotation.z = 0; }); };
