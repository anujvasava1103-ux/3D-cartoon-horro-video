// माँ का रेडियो. window.frame(t) draws one finished frame
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { cl, seg, mix, rnd } from './kit.js';
import { ep1 } from './ep1.js';
import * as d1 from './ep1.data.js';

const q = new URLSearchParams(location.search), W = +(q.get('w') || 1080), H = Math.round(W * 16 / 9), EP = { ep1: { d: d1, make: ep1, part: 'भाग १', q: ['क्या माँ', 'कल रात फिर आएँगी?'], left: 5, nights: 'पाँच रातें बाकी' } }[q.get('lang') || 'ep1'], D = EP.d, F = '"Baloo",sans-serif';
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); renderer.setSize(W, H, false); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;
const env = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), .04).texture, cam = new THREE.PerspectiveCamera(35, 9 / 16, .03, 100), out = document.getElementById('c'); out.width = W; out.height = H; const cx = out.getContext('2d');
const setCam = (f, p, l) => { cam.fov = f; cam.position.set(...p); cam.lookAt(...l); }, shake = (t, k) => { cam.position.x += k * (Math.sin(t * 37) + Math.sin(t * 23.3)) * .5; cam.position.y += k * (Math.sin(t * 41.7) + Math.sin(t * 19.1)) * .5; };
const lip = (who, t) => D.lips[who][Math.round(t * 24)] || 0, fx = {}; let shots;

// words light up as they are spoken. Maa and the radio glow
function caption(t) {
  const c = D.caps.find(c => t >= c[0] && t < c[1]); if (!c) return; const air = c[3], px = W * .074, sp = px * .28, words = c[2].split(' '), lines = [[]], bare = w => w.replace(/[*“”….।,!?]/g, '').length + 1, tot = words.reduce((a, b) => a + (b === '|' ? 0 : bare(b)), 0); let w = 0, hot = false, n = 0; cx.save(); cx.font = `bold ${px}px ${F}`; cx.lineJoin = 'round';
  for (const r of words) { if (r === '|') { lines.push([]); w = 0; continue; } if (r.startsWith('*')) hot = true; const s = r.replaceAll('*', ''), ww = cx.measureText(s).width; if (w + ww > W * .86) { lines.push([]); w = 0; } lines.at(-1).push({ s, ww, hot, at: c[0] + n / tot * c[4] }); n += bare(r); w += ww + sp; if (/\*[.,!?…”।]*$/.test(r)) hot = false; }
  cx.translate(W / 2, H * (fx.low || .79)); lines.forEach((l, i) => { let x = -(l.reduce((a, b) => a + b.ww, 0) + sp * (l.length - 1)) / 2; const y = (i - (lines.length - 1) / 2) * px * 1.22; for (const o of l) { const k = t - o.at + .05, pop = k > 0 ? 1 + .18 * Math.max(0, 1 - k / .16) : 1; cx.save(); cx.translate(x + o.ww / 2, y); cx.scale(pop, pop); cx.globalAlpha = k > 0 ? 1 : .36; if (air) { cx.shadowColor = '#ff9a3c'; cx.shadowBlur = px * .45; } cx.strokeStyle = air ? 'rgba(48,18,4,.95)' : 'rgba(4,8,16,.95)'; cx.lineWidth = px * .22; cx.strokeText(o.s, -o.ww / 2, 0); cx.shadowBlur = 0; cx.fillStyle = o.hot ? '#ffd23f' : air ? '#ffe9c4' : '#fff'; cx.fillText(o.s, -o.ww / 2, 0); cx.restore(); x += o.ww + sp; } }); cx.restore();
}
function card(u) {
  const g = cx.createRadialGradient(W / 2, H * .36, 0, W / 2, H * .40, H * .6); g.addColorStop(0, '#3a1d0b'); g.addColorStop(.6, '#120803'); g.addColorStop(1, '#050201'); cx.globalAlpha = 1; cx.fillStyle = g; cx.fillRect(0, 0, W, H); cx.textAlign = 'center'; const f = (px, s, y, col, a, blur = 0) => { cx.globalAlpha = a; cx.font = `bold ${W * px}px ${F}`; cx.shadowColor = '#ff8a2c'; cx.shadowBlur = blur; cx.fillStyle = col; cx.fillText(s, W / 2, H * y); cx.shadowBlur = 0; };
  const a = cl(u / .35); f(.115, 'माँ का', .25, '#ffe3b0', a, W * .05); f(.205, 'रेडियो', .368, '#ffc55c', a, W * .07); f(.055, EP.part, .425, '#fff', cl((u - .3) / .3)); f(.066, EP.q[0], .525, '#fff', cl((u - .6) / .3)); f(.080, EP.q[1], .578, '#ffd23f', cl((u - .6) / .3)); const z = cl((u - 1.1) / .3);
  for (let i = 0; i < 6; i++) { const on = i < EP.left || (i === EP.left && u < 1.9 && Math.sin(u * 40) > 0), x = W * (.5 + (i - 2.5) * .105), y = H * .69; cx.globalAlpha = z; cx.shadowColor = '#ff9a3c'; cx.shadowBlur = on ? W * .04 : 0; cx.fillStyle = on ? '#ffbe5a' : '#2c1a0e'; cx.beginPath(); cx.arc(x, y, W * .030, 0, 7); cx.fill(); cx.shadowBlur = 0; cx.strokeStyle = '#a87632'; cx.lineWidth = W * .006; cx.stroke(); } f(.052, EP.nights, .752, '#ffb765', cl((u - 2.0) / .3)); cx.textAlign = 'left'; cx.globalAlpha = 1;
}
const small = document.createElement('canvas'); small.width = 180; small.height = 320; const sx = small.getContext('2d');
const grain = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'), d = g.createImageData(256, 256); for (let i = 0; i < 65536; i++) { const v = rnd(i) * 255; d.data.set([v, v, v, 255], i * 4); } g.putImageData(d, 0, 0); return cx.createPattern(c, 'repeat'); })();
window.frame = t => {
  const sh = D.shots.find(s => t >= s[1] && t < s[2]), done = () => out.toDataURL('image/jpeg', .95); cx.globalCompositeOperation = 'source-over'; cx.globalAlpha = 1; if (!sh) { card(t - D.shots.at(-1)[2]); return done(); }
  for (const k in fx) delete fx[k]; const S = shots[sh[0]], u = t - sh[1]; S.f(t, u, sh[2] - sh[1]); cam.updateProjectionMatrix(); renderer.render(S.s, cam); cx.drawImage(renderer.domElement, 0, 0);
  sx.filter = 'brightness(.85) contrast(2.0) blur(5px)'; sx.drawImage(renderer.domElement, 0, 0, 180, 320); sx.filter = 'none'; cx.globalCompositeOperation = 'screen'; cx.globalAlpha = fx.warm ? .30 : .28; cx.imageSmoothingQuality = 'high'; cx.drawImage(small, 0, 0, W, H); cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over';
  const v = cx.createRadialGradient(W / 2, H * .46, W * .35, W / 2, H * .5, H * .62); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, fx.warm ? 'rgba(40,14,2,.62)' : 'rgba(2,4,14,.66)'); cx.fillStyle = v; cx.fillRect(0, 0, W, H);
  if (fx.warm) { // heard, not seen: the kitchen arrives on a radio wave
    cx.globalAlpha = .05; cx.fillStyle = '#fff'; for (let i = 0; i < 90; i++) cx.fillRect(0, (i / 90 + (t * .05) % (1 / 90)) * H, W, H / 360); cx.globalAlpha = 1; const n = Math.max(fx.noise || 0, 0); if (n > 0) { cx.globalAlpha = n; cx.fillStyle = '#1a0c04'; cx.fillRect(0, 0, W, H); for (let i = 0; i < 260; i++) { const k = Math.floor(t * 24) * 7.3 + i; cx.fillStyle = i % 2 ? '#ffd9a0' : '#5a3214'; cx.fillRect(rnd(k) * W, rnd(k + .4) * H, W * (.02 + rnd(k + .7) * .14), H * .0022); } cx.globalAlpha = 1; } }
  cx.globalAlpha = .06; cx.globalCompositeOperation = 'overlay'; const gx = Math.floor(rnd(Math.floor(t * 24)) * 200), gy = Math.floor(rnd(Math.floor(t * 24) + .5) * 200); cx.fillStyle = grain; cx.save(); cx.translate(-gx, -gy); cx.fillRect(0, 0, W + 256, H + 256); cx.restore(); cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over';
  if (fx.black) { cx.fillStyle = `rgba(0,0,0,${fx.black})`; cx.fillRect(0, 0, W, H); } caption(t); return done();
};
const ff = ['devanagari', 'latin'].map((s, i) => new FontFace('Baloo', `url(node_modules/@fontsource/baloo-2/files/baloo-2-${s}-800-normal.woff2)`, { weight: '800', unicodeRange: i ? 'U+0000-08FF,U+2000-206F' : 'U+0900-097F,U+200C-200D,U+25CC' }));
Promise.all(ff.map(f => f.load())).then(a => { a.forEach(f => document.fonts.add(f)); shots = EP.make({ env, renderer, W, H, F, setCam, shake, lip, fx, cues: D.cues }); window.ready = true; });
