import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { person, masterji, mat, mesh, ball } from './characters.js';
import lipsEn from './lipsync.en.js';
import lipsHi from './lipsync.hi.js';

const q = new URLSearchParams(location.search), W = +(q.get('w') || 1080), H = Math.round(W * 16 / 9), HI = q.get('lang') === 'hi', lips = HI ? lipsHi : lipsEn;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
const env = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), .04).texture;
const cam = new THREE.PerspectiveCamera(35, 9 / 16, .05, 200);
const out = document.getElementById('c'); out.width = W; out.height = H; const cx = out.getContext('2d');

// ---------- helpers
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = x => { x = cl(x); return x * x * (3 - 2 * x); };
const seg = (t, a, b) => ease((t - a) / (b - a)), mix = (a, b, k) => a + (b - a) * k;
const rnd = i => { const s = Math.sin(i * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
const wob = (t, s = 0) => Math.sin(t * 1.3 + s) * .6 + Math.sin(t * 2.7 + s * 2) * .4;
const lip = (who, t) => lips[who][Math.round(t * 24)] || 0;
const blink = (t, s = 0) => { const p = (t + s) % 2.7; return p < .16 ? Math.abs(p - .08) / .08 : 1; };
function tex(w, h, draw, rx = 1, ry = 1) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 4; return t;
}
const speck = (g, w, h, n, col, r = 2) => { for (let i = 0; i < n; i++) { g.globalAlpha = rnd(i) * .16; g.fillStyle = col[i % col.length]; g.beginPath(); g.ellipse(rnd(i + .3) * w, rnd(i + .6) * h, r + rnd(i + .1) * r * 9, r + rnd(i + .2) * r * 4, rnd(i) * 3, 0, 7); g.fill(); } g.globalAlpha = 1; };
const wood = (base, dark) => tex(256, 512, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); for (let i = 0; i < 90; i++) { g.strokeStyle = dark; g.globalAlpha = .1 + rnd(i) * .3; g.lineWidth = .5 + rnd(i + 5) * 2.5; g.beginPath(); const x = rnd(i + 9) * w; g.moveTo(x, 0); g.bezierCurveTo(x + 14 * rnd(i), h * .3, x - 14 * rnd(i + 1), h * .6, x + 4, h); g.stroke(); } g.globalAlpha = 1; });
const box = (w, h, d, m, p, r) => mesh(new THREE.BoxGeometry(w, h, d), m, p, 1, r);
const glowTex = tex(128, 128, (g, w) => { const a = g.createRadialGradient(64, 64, 0, 64, 64, 64); a.addColorStop(0, 'rgba(255,255,255,1)'); a.addColorStop(.3, 'rgba(255,255,255,.35)'); a.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = a; g.fillRect(0, 0, w, w); });
const glow = (c, s, p, o = 1) => { const k = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: c, transparent: true, opacity: o, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); k.scale.setScalar(s); k.position.set(...p); return k; };
const sky = (a, b, c) => tex(8, 256, (g, w, h) => { const l = g.createLinearGradient(0, 0, 0, h); l.addColorStop(0, a); l.addColorStop(.6, b); l.addColorStop(1, c); g.fillStyle = l; g.fillRect(0, 0, w, h); });
function spot(scene, c, i, p, at, ang = .7, pen = .6) { const l = new THREE.SpotLight(c, i, 0, ang, pen, 1.4); l.position.set(...p); l.target.position.set(...at); l.castShadow = true; l.shadow.mapSize.set(1536, 1536); l.shadow.bias = -.0006; l.shadow.normalBias = .02; l.shadow.radius = 4; l.shadow.camera.near = .3; l.shadow.camera.far = 40; scene.add(l, l.target); return l; }

// ---------- cast
const cast = {
  tara: () => person({ kind: 'tara', skin: '#c98556', blush: '#d9604a', cloth: '#2f8f86', trim: '#f0b73c', legs: '#e9d9b8', hair: '#1c0f0c', iris: '#6b3514' }),
  golu: () => person({ kind: 'golu', skin: '#d08d5c', blush: '#e0664c', cloth: '#f2b51f', trim: '#e2811a', legs: '#3f5f94', hair: '#20120d', iris: '#5b2d12' }),
  dadi: () => person({ kind: 'dadi', skin: '#b87a50', blush: '#c0604a', cloth: '#d08a2c', trim: '#5d3f8f', legs: '#7b2d4c', hair: '#d9d6d2', iris: '#4a2a18' }),
};

// ---------- village exterior
const village = (() => {
  const s = new THREE.Scene(); s.background = sky('#050a1f', '#14264d', '#3c5c86'); s.fog = new THREE.FogExp2('#24406a', .034); s.environment = env; s.environmentIntensity = .10;
  s.add(new THREE.HemisphereLight('#4c74b8', '#141a26', .8)); spot(s, '#9fc4ff', 950, [-9, 15, -12], [0, 0, -2], .9);
  const front = new THREE.DirectionalLight('#5f86cc', .55); front.position.set(4, 6, 12); s.add(front);
  s.add(mesh(ball(1.7, 40, 30), new THREE.MeshBasicMaterial({ color: '#fff3d2', fog: false }), [-3.6, 15.5, -46]), glow('#9cc0ff', 16, [-3.6, 15.5, -45], .55));
  const st = new THREE.BufferGeometry(), v = []; for (let i = 0; i < 260; i++) v.push((rnd(i) - .5) * 70, 7 + rnd(i + .5) * 40, -60); st.setAttribute('position', new THREE.Float32BufferAttribute(v, 3));
  s.add(new THREE.Points(st, new THREE.PointsMaterial({ color: '#dfe9ff', size: 1.8, sizeAttenuation: false, fog: false })));
  const gt = tex(512, 512, (g, w, h) => { g.fillStyle = '#4a4038'; g.fillRect(0, 0, w, h); speck(g, w, h, 900, ['#221c18', '#77685a', '#39452c']); }, 8, 8);
  const gr = mesh(new THREE.PlaneGeometry(90, 90), mat('#fff', { map: gt, roughness: .95 }), [0, 0, -20], 1, [-Math.PI / 2, 0, 0]); s.add(gr);
  const windows = [], tile = tex(256, 256, (g, w, h) => { g.fillStyle = '#6b3826'; g.fillRect(0, 0, w, h); for (let y = 0; y < 8; y++) for (let x = 0; x < 9; x++) { g.fillStyle = `hsl(${12 + rnd(x + y * 9) * 10},45%,${20 + rnd(x * 3 + y) * 14}%)`; g.beginPath(); g.arc(x * 32 + (y % 2) * 16, y * 32 + 8, 17, 0, Math.PI); g.fill(); } }, 2, 1.4);
  const wall = ['#a88a68', '#7d94a0', '#a87a5c', '#8b9a78'].map(c => mat('#fff', { map: tex(256, 256, (g, w, h) => { g.fillStyle = c; g.fillRect(0, 0, w, h); speck(g, w, h, 260, ['#30261e', '#d8c6a8'], 3); }) }));
  const wd = mat('#3a2417');
  function house(x, z, w, h, ry, i) {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; s.add(g);
    g.add(box(w, h, 2.4, wall[i % 4], [0, h / 2, 0]), box(w + .3, .22, 2.9, mat('#4c4038'), [0, .11, .1]));
    const sh = new THREE.Shape([new THREE.Vector2(-1.2, 0), new THREE.Vector2(1.2, 0), new THREE.Vector2(0, 1.05)]), gb = mesh(new THREE.ExtrudeGeometry(sh, { depth: w - .02, bevelEnabled: false }), wall[i % 4], [-w / 2 + .01, h, 0], 1, [0, Math.PI / 2, 0]); g.add(gb);
    for (const k of [-1, 1]) g.add(box(w + .7, .1, 1.95, mat('#fff', { map: tile }), [0, h + .42, k * .76], [k * .72, 0, 0]));
    g.add(box(.72, 1.45, .1, wd, [(x < 0 ? -1 : 1) * w * .22, .9, 1.21]));
    for (const wx of [(x < 0 ? 1 : -1) * w * .24]) {
      const m = new THREE.MeshBasicMaterial({ color: '#0b0f18' }), p = mesh(new THREE.PlaneGeometry(.78, .78), m, [wx, h * .58, 1.215]); p.castShadow = false;
      const gl = glow('#ff9a3a', 3.0, [wx, h * .58, 1.5], 0), pool = glow('#ff8a2a', 3.4, [wx, .3, 2.2], 0); g.add(p, gl, pool); windows.push({ m, gl, pool, d: rnd(i + 3) * .5 });
      for (const b of [-.42, 0, .42]) g.add(box(.055, .9, .07, wd, [wx + b, h * .58, 1.24])); for (const b of [-.42, 0, .42]) g.add(box(.9, .055, .07, wd, [wx, h * .58 + b, 1.24]));
    }
  }
  [[-3.1, -1, 3, 2.3, .42], [3.3, -2.5, 3.1, 2.5, -.45], [-4, -7, 3.2, 2.4, .35], [4.1, -8.5, 3, 2.3, -.35], [-4.1, -13, 3, 2.5, .3], [4.2, -14.5, 3.1, 2.3, -.3], [-7.5, -10, 3, 2.6, .5], [7.5, -12, 3, 2.6, -.5]].forEach((a, i) => house(...a, i));
  // school with bell tower on a hill
  const sc = new THREE.Group(); sc.position.set(.3, 1.6, -27); s.add(sc); const sw = mat('#4b5566'); s.add(mesh(ball(9, 40, 20), mat('#2a332c'), [.3, -1.2, -29], [1.6, .32, 1]));
  sc.add(box(9, 3, 3, sw, [0, 1.5, 0]), box(2.4, 6.2, 2.4, sw, [0, 3.1, .3]), box(2.9, .25, 2.9, sw, [0, 6.2, .3])); for (const a of [-1, 1]) for (const b of [-1, 1]) sc.add(box(.3, 2, .3, sw, [a * 1.05, 7.2, .3 + b * 1.05]));
  sc.add(mesh(new THREE.ConeGeometry(2.2, 1.9, 4), mat('#2c3340'), [0, 9.1, .3], 1, [0, Math.PI / 4, 0])); for (const x of [-3.6, -2.3, 2.3, 3.6]) sc.add(box(.75, 1.2, .1, new THREE.MeshBasicMaterial({ color: '#070b14' }), [x, 1.7, 1.52]));
  const bell = new THREE.Group(); bell.position.set(0, 8.1, .3); sc.add(bell); bell.add(mesh(new THREE.LatheGeometry([[0, 0], [.35, -.05], [.45, -.6], [.7, -1.1]].map(p => new THREE.Vector2(...p)), 24), mat('#c98d35', { metalness: .6, roughness: .35, emissive: '#7a4a10', emissiveIntensity: .5, side: 2 })));
  sc.add(glow('#7fb6ff', 9, [0, 7, -2], .35));
  // bare trees
  const bark = mat('#1d1a1c'); const branch = (p, d, l, r, n, sd) => { const e = p.clone().addScaledVector(d, l), k = mesh(new THREE.CylinderGeometry(r * .66, r, l, 7), bark); k.position.copy(p).add(e).multiplyScalar(.5); k.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d); s.add(k); if (n) for (let i = 0; i < 3; i++) branch(e, d.clone().add(new THREE.Vector3(rnd(sd + i) - .5, rnd(sd + i + .4) * .5, rnd(sd + i + .7) - .5).multiplyScalar(1.5)).normalize(), l * .72, r * .62, n - 1, sd * 3 + i + 1); };
  branch(new THREE.Vector3(-1.9, 0, 2.6), new THREE.Vector3(-.12, 1, 0).normalize(), 1.5, .15, 4, 5); branch(new THREE.Vector3(6, 0, -5), new THREE.Vector3(-.2, 1, 0).normalize(), 2, .2, 3, 9);
  const mists = []; for (let i = 0; i < 12; i++) { const m = glow('#86a9dc', 9, [(rnd(i) - .5) * 12, .5, -3 - i * 1.7], .10); m.scale.y = 2.6; s.add(m); mists.push(m); }
  const mj = masterji(); mj.g.position.set(0, .0, -12.5); mj.g.scale.setScalar(1.1); s.add(mj.g);
  return { s, shot(t) {
    windows.forEach(w => { const on = t > .32 + w.d * .5 ? 1 : 0, f = on * (.9 + .1 * Math.sin(t * 17 + w.d * 60)); w.m.color.set('#0b0f18').lerp(new THREE.Color('#ffc15e'), f); w.gl.material.opacity = f * .5; w.pool.material.opacity = f * .28; });
    bell.rotation.z = Math.sin(t * 5.2) * .5 * Math.exp(-t * .15); mists.forEach((m, i) => m.position.x = (rnd(i) - .5) * 12 + t * .25);
    mj.g.visible = t > 1.7; mj.tick(t); mj.g.position.z = -12.5 + t * .3;
    const k = t / 3.6; cam.fov = 44; cam.position.set(mix(.5, .15, k), mix(1.15, 1.9, ease(k)), mix(9.6, 6.2, k)); cam.lookAt(0, mix(4.6, 3.3, ease(k)), -14);
  } };
})();

// ---------- bedroom
const room = (() => {
  const s = new THREE.Scene(); s.environment = env; const bgNight = sky('#0b1838', '#2a4d86', '#6d9bd0'), bgDay = sky('#8fd0ff', '#ffe9b8', '#ffd08a');
  const outside = mesh(new THREE.PlaneGeometry(12, 8), new THREE.MeshBasicMaterial({ map: bgNight, fog: false, toneMapped: false }), [-.8, 2, -8]); outside.castShadow = outside.receiveShadow = false; s.add(outside);
  const plaster = tex(512, 512, (g, w, h) => { g.fillStyle = '#6f9d9b'; g.fillRect(0, 0, w, h); speck(g, w, h, 420, ['#2d4a4c', '#b4d2c4', '#57817f'], 3); g.fillStyle = '#8c4a38'; g.fillRect(0, h * .70, w, h * .3); g.fillStyle = '#e8c98a'; g.fillRect(0, h * .69, w, 6); g.save(); g.beginPath(); g.rect(0, h * .7, w, h); g.clip(); speck(g, w, h, 300, ['#3d1a14', '#b46a50'], 3); g.restore(); });
  const wm = mat('#fff', { map: plaster, roughness: .92 });
  const uvBox = (w, h, p, d = .14) => { const g = new THREE.BoxGeometry(w, h, d), u = g.attributes.uv, a = g.attributes.position; for (let i = 0; i < u.count; i++) u.setXY(i, (a.getX(i) + p[0]) / 3, (a.getY(i) + p[1]) / 3.2); return mesh(g, wm, p); };
  // back wall z=-2.4 with a window hole (x -1.5..-.3, y 1.05..2.35) and a door hole (x 1.05..2.05, y .06..2.1)
  const z = -2.4; [[1.5, 3.2, -2.25, 1.6], [1.2, 1.05, -.9, .525], [1.2, .85, -.9, 2.775], [1.35, 3.2, .375, 1.6], [1.0, 1.1, 1.55, 2.65], [1.2, 3.2, 2.65, 1.6]].forEach(([w, h, x, y]) => s.add(uvBox(w, h, [x, y, z])));
  const side = x => { const m = mesh(new THREE.PlaneGeometry(6, 3.2), mat('#fff', { map: plaster, roughness: .92 }), [x, 1.6, .6], 1, [0, x < 0 ? Math.PI / 2 : -Math.PI / 2, 0]); s.add(m); }; side(-3); side(3.2);
  const fl = tex(512, 512, (g, w, h) => { for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.fillStyle = `hsl(${18 + rnd(i * 4 + j) * 8},38%,${27 + rnd(i + j * 7) * 7}%)`; g.fillRect(i * 128, j * 128, 128, 128); g.strokeStyle = '#1d100b'; g.lineWidth = 4; g.strokeRect(i * 128, j * 128, 128, 128); } speck(g, w, h, 300, ['#170c08', '#8a5a42'], 2); }, 3, 3);
  s.add(mesh(new THREE.PlaneGeometry(7, 7), mat('#fff', { map: fl, roughness: .42 }), [0, 0, .5], 1, [-Math.PI / 2, 0, 0]));
  const wt = mat('#fff', { map: wood('#6a3f22', '#231008'), roughness: .6 }), dk = mat('#fff', { map: wood('#4a2a18', '#150a05'), roughness: .6 }), iron = mat('#20242a', { metalness: .7, roughness: .4 });
  for (const [w, h, x, y] of [[1.4, .1, -.9, 2.38], [1.45, .1, -.9, 1.02], [.1, 1.4, -1.53, 1.7], [.1, 1.4, -.27, 1.7]]) s.add(box(w, h, .26, wt, [x, y, z]));
  for (let i = 1; i < 6; i++) s.add(mesh(new THREE.CylinderGeometry(.014, .014, 1.3, 8), iron, [-1.5 + i * .2, 1.7, z]));
  const cur = mat('#b8433f', { side: 2, roughness: .9 }); const curtains = [-1.62, -.18].map((x, k) => { const g = new THREE.PlaneGeometry(.42, 1.65, 24, 8), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 42) * .035); g.computeVertexNormals(); const c = mesh(g, cur, [x, 1.72, z + .2]); s.add(c); return c; }); s.add(mesh(new THREE.CylinderGeometry(.02, .02, 2, 10), iron, [-.9, 2.56, z + .2], 1, [0, 0, Math.PI / 2]));
  // door, glow under it
  for (const [w, h, x, y] of [[1.2, .12, 1.55, 2.14], [.11, 2.1, 1.02, 1.05], [.11, 2.1, 2.08, 1.05]]) s.add(box(w, h, .28, wt, [x, y, z]));
  const door = new THREE.Group(); door.position.set(2.03, 0, z); s.add(door); door.add(box(.96, 1.98, .07, dk, [-.48, 1.09, 0]));
  for (const y of [.5, 1.12, 1.74]) for (const x of [-.25, -.71]) door.add(box(.34, .44, .05, wt, [x, y, .03]));
  const br = mat('#d39a3c', { metalness: .8, roughness: .28 }); door.add(box(.09, .26, .03, br, [-.86, 1.08, .065])); const handle = new THREE.Group(); handle.position.set(-.86, 1.1, .1); door.add(handle); handle.add(mesh(ball(.03), br), mesh(new THREE.CapsuleGeometry(.018, .16, 6, 12), br, [.09, 0, .02], 1, [0, 0, Math.PI / 2]));
  const under = mesh(new THREE.PlaneGeometry(1.4, .8), new THREE.MeshBasicMaterial({ color: '#7cc4ff', fog: false }), [1.55, .3, z - .5]); under.castShadow = false; s.add(under);
  const feet = [1.38, 1.68].map(x => { const f = box(.17, .3, .1, new THREE.MeshBasicMaterial({ color: '#000' }), [x, .12, z - .3]); s.add(f); return f; });
  const doorL = new THREE.PointLight('#6cbcff', 0, 4, 1.6); doorL.position.set(1.55, .12, z + .35); s.add(doorL);
  // cot and Golu
  const cot = new THREE.Group(); cot.position.set(-.75, 0, -1.35); s.add(cot);
  cot.add(box(2, .1, .95, wt, [0, .42, 0]), box(1.96, .16, .9, mat('#e9dcc4'), [0, .54, 0])); for (const x of [-.95, .95]) for (const y of [-.42, .42]) cot.add(mesh(new THREE.CylinderGeometry(.05, .035, x < 0 ? 1 : .7, 14), wt, [x, x < 0 ? .5 : .35, y]));
  cot.add(box(.05, .3, .84, wt, [-.95, .78, 0]), mesh(ball(.3), mat('#f3ead9', { roughness: .95 }), [-.6, .68, .03], [.95, .4, 1.35]));
  const golu = cast.golu(); golu.g.rotation.set(-.55, 0, Math.PI / 2 - .12, 'XYZ'); golu.g.position.set(.62, .82, .12); cot.add(golu.g);
  const quilt = tex(512, 512, (g, w) => { const c = ['#b3363a', '#e4a63a', '#2f6d7c', '#ead9b5', '#7a3560']; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { g.fillStyle = c[(i * 2 + j * 3) % 5]; g.fillRect(i * 64, j * 64, 64, 64); g.strokeStyle = 'rgba(255,245,220,.6)'; g.setLineDash([6, 5]); g.lineWidth = 2; g.strokeRect(i * 64 + 6, j * 64 + 6, 52, 52); } }, 1.6, 1);
  const bg = new THREE.PlaneGeometry(1.35, 1.3, 60, 50), bp = bg.attributes.position; for (let i = 0; i < bp.count; i++) { const x = bp.getX(i), y = bp.getY(i), e = Math.max(0, 1 - (y / .46) ** 2); let h = .28 * Math.pow(e, .6) * (1 - .25 * (x + .6)) + .02 * Math.sin(x * 17 + y * 8) + .015 * Math.sin(y * 23 - x * 5); if (Math.abs(y) > .46) h = -(Math.abs(y) - .46) * 1.7; bp.setXYZ(i, x, cl(y, -.47 - Math.abs(y) * .03, .47 + Math.abs(y) * .03), h); } bg.computeVertexNormals();
  const blanket = mesh(bg, mat('#fff', { map: quilt, side: 2, roughness: .95 }), [.32, .66, .02], 1, [-Math.PI / 2, 0, 0]); cot.add(blanket);
  const bubble = mesh(ball(.09), new THREE.MeshPhysicalMaterial({ color: '#cfeaff', transparent: true, opacity: .4, roughness: .05 }), [0, 0, 0]); bubble.castShadow = false; golu.head.add(bubble);
  // props
  for (const [x, y, w, h, c] of [[.42, 2.0, .42, .52, '#c98d4a'], [.62, 1.42, .3, .36, '#7d8f6a'], [.16, 1.45, .28, .34, '#a86a58']]) { s.add(box(w + .07, h + .07, .04, dk, [x, y, z + .09]), box(w, h, .045, mat(c), [x, y, z + .093]), mesh(ball(.07), mat('#4a2c1e'), [x, y + .05, z + .115], [1, 1.2, .15]), mesh(ball(.12), mat('#e8dcc4'), [x, y - .12, z + .112], [1, .7, .15])); }
  const lamp = new THREE.Group(); s.add(lamp); lamp.add(mesh(new THREE.CylinderGeometry(.09, .11, .05, 20), br), mesh(new THREE.CylinderGeometry(.075, .075, .2, 20, 1, true), new THREE.MeshBasicMaterial({ color: '#ffc05a', transparent: true, opacity: .45, side: 2 }), [0, .13, 0]), mesh(new THREE.ConeGeometry(.1, .09, 20), br, [0, .27, 0]), mesh(ball(.03), new THREE.MeshBasicMaterial({ color: '#fff0b8' }), [0, .11, 0], [1, 1.8, 1]));
  const lampG = glow('#ff9d3c', 1.4, [0, .12, 0], .6); lamp.add(lampG); lamp.traverse(o => o.castShadow = false);
  const lampL = new THREE.PointLight('#ff9a48', 5, 9, 1.5); lampL.position.y = .15; lamp.add(lampL);
  // breakfast table (morning only)
  const table = new THREE.Group(); s.add(table); table.add(mesh(new THREE.CylinderGeometry(.62, .6, .07, 44), wt, [0, .5, 0]), mesh(new THREE.CylinderGeometry(.12, .3, .48, 20), dk, [0, .24, 0]));
  const steel = mat('#cfd6da', { metalness: .85, roughness: .25 }); for (const x of [-.29, .29]) { const p = mesh(new THREE.LatheGeometry([[0, 0], [.2, 0], [.24, .035], [.25, .035]].map(a => new THREE.Vector2(...a)), 40), steel.clone(), [x, .545, .08]); p.material.side = 2; table.add(p); for (let i = 0; i < 3; i++) table.add(mesh(new THREE.CylinderGeometry(.115, .115, .012, 28), mat('#d9a662'), [x - .03, .56 + i * .013, .08 + i * .006])); table.add(mesh(ball(.05), mat('#e8971f'), [x + .12, .57, .14], [1, .6, 1])); }
  const step = box(.8, .53, .6, wt, [-.29, .265, -.25]); s.add(step);
  // water and footprints
  const ws = new THREE.Shape(); for (let i = 0; i <= 60; i++) { const a = i / 60 * Math.PI * 2, r = 1 + .13 * Math.sin(a * 3 + 1) + .08 * Math.sin(a * 7) + .05 * Math.sin(a * 11 + 2); ws[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); }
  const wet = new THREE.MeshPhysicalMaterial({ color: '#1b4a68', roughness: .06, metalness: .35, transparent: true, opacity: .85, emissive: '#0c3a58', emissiveIntensity: .6, clearcoat: 1 });
  const water = mesh(new THREE.ShapeGeometry(ws), wet, [1.55, .006, z + .1], 1, [-Math.PI / 2, 0, 0]); water.castShadow = false; s.add(water);
  const prints = []; const pm = () => new THREE.MeshPhysicalMaterial({ color: '#06121c', roughness: .04, metalness: .4, transparent: true, opacity: .88, clearcoat: 1, depthWrite: false }); for (let i = 0; i < 7; i++) { const g = new THREE.Group(), m = pm(), sd = i % 2 ? 1 : -1; const add = (x, y, a, b) => { const k = mesh(new THREE.CircleGeometry(1, 26), m, [x, 0, y], [a, b, 1], [-Math.PI / 2, 0, 0]); k.castShadow = false; g.add(k); }; add(0, -.055, .058, .075); add(sd * .008, .07, .044, .055); for (let j = 0; j < 5; j++) add(-sd * (.05 - j * .025), -.155 + j * .012 * (j > 1 ? 1.2 : .3), .017 - j * .0018, .02 - j * .002); g.position.set(-.35 + sd * .13 + i * .03, .008 + i * .0004, -.75 + i * .42); g.rotation.y = Math.PI + sd * -.12; s.add(g); prints.push(g); }
  const tara = cast.tara(), dadi = cast.dadi(), mj = masterji(); s.add(tara.g, dadi.g, mj.g);
  const hemi = new THREE.HemisphereLight('#6f94d8', '#2a1a14', .5); s.add(hemi);
  const moon = spot(s, '#8db8ff', 150, [-2.6, 4.6, -7.4], [-.2, .2, .2], .5), key = spot(s, '#ffd0a0', 20, [2, 3, 3], [0, 1, 0], .7, 1), rim = new THREE.PointLight('#5e9dff', 0, 6, 1.5); s.add(rim);
  s.fog = new THREE.FogExp2('#16243c', .05);

  function base(t) {
    outside.material.map = bgNight; s.fog.color.set('#16243c'); s.environmentIntensity = .12; hemi.intensity = .55; hemi.color.set('#6f94d8'); moon.color.set('#8db8ff'); moon.intensity = 170; key.color.set('#ffb070'); key.intensity = 0; rim.intensity = 0; doorL.intensity = 0;
    lampL.intensity = 5 * (1 + .1 * wob(t * 7)); lampG.material.opacity = .55 + .08 * wob(t * 7); lamp.visible = true; lamp.position.set(-1.9, .9, -1.9);
    cot.visible = true; step.visible = table.visible = water.visible = tara.g.visible = dadi.g.visible = mj.g.visible = false; prints.forEach(p => p.visible = false); feet.forEach(p => p.visible = false); under.material.color.set('#1c3a5c');
    curtains.forEach((c, i) => c.rotation.y = wob(t * .8, i) * .05); golu.g.visible = true; golu.head.rotation.set(0, 0, 0); golu.face({ open: 0, mood: 1, talk: .12 + .16 * (.5 + .5 * Math.sin(t * 2.2)) }); bubble.position.set(.05, -.09, .4); bubble.scale.setScalar(.5 + .65 * (.5 + .5 * Math.sin(t * 2.2))); bubble.position.z = .37 + .09 * bubble.scale.x; blanket.scale.z = 1 + .05 * Math.sin(t * 2.2);
    for (const p of [tara, dadi]) { p.g.rotation.set(0, 0, 0); p.g.scale.setScalar(1); p.head.rotation.set(0, 0, 0); p.L.g.rotation.set(0, 0, -.16); p.R.g.rotation.set(0, 0, .16); p.L.e.rotation.set(-.2, 0, 0); p.R.e.rotation.set(-.2, 0, 0); if (p.braid) p.braid.rotation.z = wob(t) * .04; }
  }
  const setCam = (f, p, l) => { cam.fov = f; cam.position.set(...p); cam.lookAt(...l); };
  return { s,
    warn(t, u) { base(t); // Dadi warns Tara
      cot.visible = false; step.visible = tara.g.visible = dadi.g.visible = true; lamp.position.set(-1.15, .75, -.55); lampL.intensity *= 1.1; key.intensity = 32; key.position.set(1.8, 2.6, 3.4); key.target.position.set(0, 1.1, 0); rim.intensity = 5; rim.position.set(1.2, 2.2, -1.2);
      const sh = wob(t * 9) * .006, say = lip('dadi', t);
      dadi.g.position.set(-.27, .50, -.25); dadi.g.scale.setScalar(1.12); dadi.g.rotation.y = .16; dadi.head.rotation.set(.22 - say * .05, .16 + wob(t) * .04, .10); dadi.face({ talk: say, open: blink(t, .3) * .92, look: [.18, -.22], wide: .15 });
      dadi.R.g.rotation.set(-1.02, 0, .22); dadi.R.e.rotation.set(-.35, 0, -.2); dadi.L.g.rotation.set(-.75, 0, .12); dadi.L.e.rotation.set(-.95, 0, .3);
      tara.g.position.set(.27 + sh, -.02, .12); tara.g.rotation.y = -.12; tara.head.rotation.set(-.10, -.26 + .22 * seg(u, 2.3, 3), -.09); tara.face({ open: blink(t, 1.2), wide: .45 + .4 * seg(u, 2.4, 3), look: [mix(-.3, .32, seg(u, 2.5, 3)), mix(.28, 0, seg(u, 2.5, 3))] });
      tara.L.g.rotation.set(-.75, 0, .22); tara.L.e.rotation.set(-1.45, 0, .45); tara.R.g.rotation.set(-.75, 0, -.22); tara.R.e.rotation.set(-1.45, 0, -.45);
      const k = u / 4.4; setCam(33, [mix(.3, .12, k), 1.55, mix(4.3, 3.75, ease(k))], [0, mix(1.38, 1.42, k), 0]);
    },
    passing(t, u) { base(t); // the shadow outside the window
      mj.g.visible = tara.g.visible = dadi.g.visible = true; mj.tick(t); golu.g.visible = false; cot.visible = false; lamp.position.set(-2.4, .5, -1.6); lampL.intensity *= .45; moon.intensity = 260; hemi.intensity = .35; under.material.color.set('#355f8c');
      const k = seg(u, 0, 1.7); mj.g.position.set(mix(-2.7, -.93, k), -.72 + Math.abs(Math.sin(u * 4)) * .03 * (1 - k), -3.75); mj.g.rotation.y = mix(1.35, 0, seg(u, 1.45, 2.05)); mj.head.rotation.z = .3 * seg(u, 1.9, 2.4);
      rim.intensity = 3; rim.position.set(-.9, 2.2, -3);
      tara.g.position.set(-.55, -.42, -.55); tara.g.rotation.y = Math.PI - .15; dadi.g.position.set(-1.27, -.27, -.65); dadi.g.rotation.y = Math.PI + .15; tara.head.rotation.y = .12 * k; tara.g.position.y -= .12 * seg(u, 1.6, 2);
      setCam(33, [-.88, 1.5, mix(2.6, 1.9, ease(u / 2.6))], [-.9, 1.52, -2.4]);
    },
    asleep(t, u) { base(t); // Tara shakes Golu
      tara.g.visible = true; const a = seg(u, 0, .3) * (1 - seg(u, 1.3, 1.6)), j = Math.sin(u * 24) * a; lamp.position.set(-2.05, 1.0, -1.7); key.intensity = 30; key.position.set(1, 2.7, 3); key.target.position.set(-.9, .8, -1.3); rim.intensity = 5; rim.position.set(.2, 2.1, -2.1);
      const e = seg(u, 1.65, 2.1); tara.g.position.set(-.70, .36, -1.95); tara.g.rotation.x = .22 - .14 * e; tara.head.rotation.set(mix(.34, .0, e), mix(-.18, .62, e), 0); tara.face({ talk: lip('tara', t), open: blink(t, .5), wide: .25 + .6 * e, look: [mix(-.15, .45, e), mix(-.45, 0, e)] });
      tara.L.g.rotation.set(-1.0 + j * .10, 0, .1); tara.R.g.rotation.set(-1.0 + j * .1, 0, -.1); tara.L.e.rotation.set(-.35, 0, 0); tara.R.e.rotation.set(-.35, 0, 0);
      golu.head.rotation.z = j * .05; golu.head.rotation.y = j * .04; bubble.visible = u > 1.4 || u < .3;
      const k = ease(u / 3.4); setCam(36, [mix(-.75, -1.0, k), mix(1.85, 1.7, k), mix(2.3, 1.85, k)], [-1.02, mix(1.08, 1.14, k), -1.5]);
      hemi.intensity = mix(.55, .3, e); lampL.intensity *= mix(1, .5 + .3 * (Math.sin(t * 31) > 0), e);
    },
    door(t, u) { base(t); // handle turns, water comes in
      cot.visible = false; lamp.visible = false; moon.intensity = 40; hemi.intensity = .5; under.material.color.set('#8fd0ff'); doorL.intensity = 5 * (1 + .15 * wob(t * 5)); feet.forEach(p => p.visible = true); water.visible = true; key.intensity = 16; key.color.set('#8fb4ff'); key.position.set(-.6, 2.6, 1.6); key.target.position.set(1.5, .9, -2.4);
      const h = u < .8 ? Math.max(0, Math.sin(u * 22)) * .18 : .75 * seg(u, .95, 1.6); handle.rotation.z = -h; const g = seg(u, .1, 2.9); water.scale.set(.3 + g * 1.0, .1 + g * 1.35, 1);
      const k = ease(u / 2.2); setCam(38, [mix(1.15, 1.2, k), mix(1.0, 1.15, k), mix(.6, .9, k)], [mix(1.42, 1.5, k), mix(.95, .5, k), -2.3]); door.rotation.y = .10 * seg(u, 1.7, 2.3); handle.updateMatrix();
    },
    present(t, u) { base(t); door.rotation.y = 0; // Tara answers for him; it is already behind her
      const a = seg(u, 1.5, 2.0), lk = seg(u, 2.4, 2.9); tara.g.visible = true; cot.visible = false; lamp.visible = false; moon.intensity = 30; hemi.intensity = mix(.55, .3, a); key.intensity = mix(34, 22, a); key.color.set('#ffba85').lerp(new THREE.Color('#8fc0ff'), a); key.position.set(-1.3, 2.3, 3.2); key.target.position.set(0, 1.1, .3); rim.intensity = mix(4, 9, a); rim.position.set(.75, 1.9, -.7);
      const sh = wob(t * 14) * .006 * (1 + a); tara.g.position.set(sh, 0, .5); tara.head.rotation.set(.02, .07 * lk, wob(t) * .02); const op = u < .25 ? 1 - seg(u, 0, .15) * .9 : u < .5 ? .1 : u < 1.05 ? .75 : 1; tara.face({ talk: lip('tara', t), open: op, wide: a * .95, look: [.55 * lk, .12 * lk], brow: a });
      tara.L.g.rotation.set(-.95, 0, .3); tara.R.g.rotation.set(-.95, 0, -.3); tara.L.e.rotation.set(-1.5, 0, .45); tara.R.e.rotation.set(-1.5, 0, -.45);
      mj.g.visible = u > 1.5; mj.tick(t); mj.g.position.set(.12, mix(-.9, -.42, a), mix(-1.0, -.62, seg(u, 1.5, 4))); mj.g.rotation.y = 0; mj.head.rotation.set(.3, 0, mix(0, -.35, seg(u, 2, 3.6)));
      const k = ease(u / 4); setCam(34, [wob(t * 10) * .006 * a, mix(1.35, 1.42, k), mix(3.35, 2.75, k)], [0, mix(1.22, 1.58, a), 0]);
    },
    day(t) { base(t); door.rotation.y = 0; outside.material.map = bgDay; s.fog.color.set('#e8c79a'); s.environmentIntensity = .35; hemi.intensity = 1.1; hemi.color.set('#ffe9cf'); moon.color.set('#ffd694'); moon.intensity = 330; lamp.visible = false; under.material.color.set('#ffe2b0'); golu.g.visible = false; cot.visible = false; tara.g.visible = dadi.g.visible = true; key.color.set('#ffe0b8'); key.position.set(1.6, 2.8, 3.6); key.target.position.set(0, 1, 0); key.intensity = 42; },
    where(t, u) { this.day(t); dadi.g.visible = false; tara.g.position.set(.12, 0, .1); tara.g.rotation.y = .1; tara.head.rotation.set(-.08, .2 - .3 * seg(u, 0, .4), .05); tara.face({ talk: lip('tara', t), open: blink(t, .1), wide: .3, look: [.2, .15] }); tara.L.g.rotation.x = -.5 * seg(u, 0, .3); tara.L.e.rotation.x = -.7;
      setCam(33, [.5, 1.35, mix(3.2, 2.95, u / 1.7)], [0, 1.2, 0]); },
    who(t, u) { this.day(t); tara.g.visible = false; table.visible = true; table.position.set(0, .12, .75); dadi.g.position.set(0, .2, 0); const dead = seg(u, 1.6, 2.1); key.intensity = mix(42, 20, dead); hemi.intensity = mix(1.1, .55, dead); moon.intensity = mix(330, 120, dead);
      dadi.head.rotation.set(.06 - .04 * dead, -.12 * (1 - dead), mix(0, .24, seg(u, .3, 1.5))); dadi.face({ talk: lip('dadi', t), open: dead > .1 ? 1 : blink(t, .2), wide: dead * .8, mood: 1, look: [0, 0] }); dadi.L.g.rotation.set(-.8, 0, -.1); dadi.R.g.rotation.set(-.8, 0, .1); dadi.L.e.rotation.set(-.5, 0, 0); dadi.R.e.rotation.set(-.5, 0, 0);
      setCam(33, [0, mix(1.62, 1.5, ease(u / 2.6)), mix(3.5, 2.35, ease(u / 2.6))], [0, mix(1.15, 1.4, ease(u / 2.6)), 0]); },
    steps(t, u) { base(t); door.rotation.y = 0; lamp.visible = false; cot.visible = false; golu.g.visible = false; moon.intensity = 330; hemi.intensity = .5; key.intensity = 14; key.color.set('#8fb4ff'); key.position.set(-1.4, 2.4, -1.9); key.target.position.set(0, 0, .6);
      prints.forEach((p, i) => { p.visible = u > .12 + i * .25; }); setCam(40, [.25, mix(1.25, 1.05, u / 1.8), 2.75], [-.18, .12, -.2]); },
  };
})();

// ---------- edit
const SHOTS = [[0, 3.6, village.s, t => village.shot(t)], [3.6, 8.0, room.s, (t, u) => room.warn(t, u)], [8.0, 10.6, room.s, (t, u) => room.passing(t, u)], [10.6, 14.0, room.s, (t, u) => room.asleep(t, u)], [14.0, 16.5, room.s, (t, u) => room.door(t, u)], [16.5, 20.6, room.s, (t, u) => room.present(t, u)], [20.6, 22.3, room.s, (t, u) => room.where(t, u)], [22.3, 24.95, room.s, (t, u) => room.who(t, u)], [24.95, 26.75, room.s, (t, u) => room.steps(t, u)]];
const CAPS = HI ? [[1.0, 3.45, 'हमारे गाँव में, | *मुर्दे* हाज़िरी लेते हैं।'], [3.68, 5.6, 'सिर्फ़ *अपने* नाम पर बोलना।'], [5.6, 7.95, 'किसी और के लिए *कभी नहीं।*'], [8.7, 10.4, '“गोलू…”', 1], [11.0, 12.0, 'गोलू, *जल्दी उठो!*'], [12.2, 13.95, '“गोलू…”', 1], [16.75, 17.6, '“हाज़िर *हूँ!*”'], [18.25, 20.5, '“धन्यवाद… *तारा।*”', 1, .9], [20.9, 22.25, 'दादी, *गोलू* कहाँ है?'], [22.8, 24.6, '*कौन* गोलू, बेटा?'], [25.3, 26.74, '“दीदी… मैं *हाज़िर* हूँ।”', 1]] : [[1.0, 3.3, 'In our village, the *dead* take attendance.'], [3.9, 5.5, 'Say it only for *yourself*.'], [5.5, 7.8, '*Never* for anyone else.'], [8.7, 10.4, '“Golu…”', 1], [11.0, 11.95, 'Golu, *wake up!*'], [12.2, 13.95, '“GOLU…”', 1], [16.75, 17.6, '“Present!”'], [18.25, 20.5, '“Thank you… *TARA*.”', 1, .9], [20.9, 22.2, 'Dadi, where is *Golu?*'], [22.8, 24.6, '*Who* is Golu?'], [25.3, 26.74, '“Didi… I am *present*.”', 1]];
const F = HI ? '"Baloo",sans-serif' : '"FreeSans","DejaVu Sans",sans-serif';
function caption(t) {
  const c = CAPS.find(c => t >= c[0] && t < c[1]); if (!c) return; const px = W * .066, k = 1 + .12 * (1 - cl((t - c[0]) / .12)); cx.save(); cx.font = `bold ${px}px ${F}`; cx.lineJoin = 'round';
  const words = c[2].split(' '); const lines = [[]]; let w = 0, hot = false; const sp = px * .3;
  for (const r of words) { if (r === '|') { lines.push([]); w = 0; continue; } const st = r.replace(/[“”"]/g, '').startsWith('*'); if (st) hot = true; const s = r.replaceAll('*', ''), ww = cx.measureText(s).width; if (w + ww > W * .78) { lines.push([]); w = 0; } lines.at(-1).push({ s, ww, hot }); w += ww + sp; if (/\*[.,!?…”।]*$/.test(r)) hot = false; }
  cx.translate(W / 2, H * (c[4] || .765)); cx.scale(k, k); lines.forEach((l, i) => { let x = -(l.reduce((a, b) => a + b.ww, 0) + sp * (l.length - 1)) / 2; const y = (i - (lines.length - 1) / 2) * px * 1.2; for (const o of l) { cx.strokeStyle = 'rgba(4,8,16,.92)'; cx.lineWidth = px * .2; cx.strokeText(o.s, x, y); cx.fillStyle = c[3] ? '#a9e2ff' : o.hot ? '#ffd23f' : '#fff'; cx.fillText(o.s, x, y); x += o.ww + sp; } }); cx.restore();
}
function title(t) {
  const u = t - 26.75, a = cl(u / .1); cx.fillStyle = '#020409'; cx.fillRect(0, 0, W, H); cx.globalAlpha = a; cx.textAlign = 'center'; const j = u < .3 ? (rnd(Math.floor(t * 24)) - .5) * W * .02 : 0;
  cx.shadowColor = '#4fb4ff'; cx.shadowBlur = W * .05; cx.fillStyle = '#eaf7ff'; cx.font = `bold ${W * .165}px ${F}`; cx.fillText(HI ? 'हाज़िरी' : 'HAAZIRI', W / 2 + j, H * .47); cx.shadowBlur = 0; cx.fillStyle = '#ffd23f'; cx.font = `bold ${W * .075}px ${F}`; cx.fillText(HI ? 'HAAZIRI' : 'हाज़िरी', W / 2, H * .535); cx.fillStyle = '#c4d6e4'; cx.font = `bold ${W * .043}px ${F}`; cx.fillText(HI ? 'अगर रात को तुम्हारा नाम पुकारा जाए…' : 'If your name was called…', W / 2, H * .60); cx.fillText(HI ? 'क्या तुम जवाब दोगे?' : 'would you answer?', W / 2, H * .63); cx.textAlign = 'left'; cx.globalAlpha = 1;
}
const small = document.createElement('canvas'); small.width = 180; small.height = 320; const sx = small.getContext('2d');
window.frame = t => {
  const sh = SHOTS.find(s => t >= s[0] && t < s[1]); if (!sh) { title(t); return out.toDataURL('image/jpeg', .95); }
  bubbleReset(); sh[3](t, t - sh[0]); cam.updateProjectionMatrix(); renderer.toneMappingExposure = 1.15; renderer.render(sh[2], cam);
  cx.globalCompositeOperation = 'source-over'; cx.drawImage(renderer.domElement, 0, 0);
  sx.filter = 'brightness(.85) contrast(2.1) blur(5px)'; sx.drawImage(renderer.domElement, 0, 0, 180, 320); sx.filter = 'none'; // bloom
  cx.globalCompositeOperation = 'screen'; cx.globalAlpha = .32; cx.imageSmoothingQuality = 'high'; cx.drawImage(small, 0, 0, W, H); cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over';
  const day = t > 20.6 && t < 24.95, v = cx.createRadialGradient(W / 2, H * .47, W * .35, W / 2, H * .5, H * .62); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(2,4,14,${day ? .4 : .78})`); cx.fillStyle = v; cx.fillRect(0, 0, W, H);
  const cut = t - 17.45; if (cut > 0 && cut < .5) { cx.fillStyle = `rgba(0,0,0,${.55 * Math.sin(cut / .5 * Math.PI)})`; cx.fillRect(0, 0, W, H); }
  if (t > 20.6 && t < 20.8) { cx.fillStyle = `rgba(255,244,220,${1 - (t - 20.6) / .2})`; cx.fillRect(0, 0, W, H); }
  caption(t); return out.toDataURL('image/jpeg', .95);
};
function bubbleReset() { room.s.traverse(o => { if (o.material?.isMeshPhysicalMaterial && o.material.opacity === .4) o.visible = true; }); }
const ff = ['devanagari', 'latin'].map((s, i) => new FontFace('Baloo', `url(node_modules/@fontsource/baloo-2/files/baloo-2-${s}-800-normal.woff2)`, { weight: '800', unicodeRange: i ? 'U+0000-08FF,U+2000-206F' : 'U+0900-097F,U+200C-200D,U+25CC' }));
if (HI) Promise.all(ff.map(f => f.load())).then(a => { a.forEach(f => document.fonts.add(f)); window.ready = true; }); else window.ready = true;
