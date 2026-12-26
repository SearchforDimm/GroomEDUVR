import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { LATIHAN, ADEGAN, AKHIR, BANTU } from './cerita.js';
const $ = i => document.getElementById(i), diam = matchMedia('(prefers-reduced-motion:reduce)').matches;
const gagal = e => { $('galat').hidden = false; $('galatT').textContent = 'Coba buka lagi di browser terbaru. (' + (e?.message || e) + ')'; };

// ---------- mesin gambar ----------
const cv = $('c'); let R;
try { R = new THREE.WebGLRenderer({ canvas: cv, antialias: true }); } catch (e) { gagal(e); throw e; }
R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.0;
const S = new THREE.Scene(); S.background = new THREE.Color('#e9d9b8');
const cam = new THREE.PerspectiveCamera(40, 1, .05, 30), MATA = new THREE.Vector3(0, 1.2, 1.12);

// ---------- muat berkas, dengan kemajuan nyata ----------
const dapat = {};
async function ambil(n) {
  const r = await fetch(n); if (!r.ok) throw new Error(n + ' ' + r.status);
  const rd = r.body.getReader(), a = []; let t = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; a.push(value); t += value.length; dapat[n] = t; const s = Object.values(dapat).reduce((p, c) => p + c, 0); $('muat').firstElementChild.style.width = Math.min(99, s / TOTAL * 100) + '%'; $('muatT').textContent = `Menyiapkan kelas, ${(s / 1e6).toFixed(1)} dari ${(TOTAL / 1e6).toFixed(0)} MB`; }
  return new Blob(a).arrayBuffer();
}
const TOTAL = 11147296;
const urai = b => new Promise((y, n) => new GLTFLoader().parse(b, '', y, n));

// ---------- tekstur mata ----------
function gambarMata() {
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); let s = 9; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  let g = x.createRadialGradient(256, 256, 90, 256, 256, 256); g.addColorStop(0, '#f1ece6'); g.addColorStop(.6, '#e6ddd6'); g.addColorStop(1, '#c99c90'); x.fillStyle = g; x.fillRect(0, 0, 512, 512);
  x.lineWidth = 1; for (let i = 0; i < 46; i++) { const a = rnd() * 6.28; let r = 250; x.strokeStyle = `rgba(178,82,74,${.10 + .14 * rnd()})`; x.beginPath(); let b = a; x.moveTo(256 + r * Math.cos(b), 256 + r * Math.sin(b)); while (r > 160 + 50 * rnd()) { r -= 9; b += (rnd() - .5) * .07; x.lineTo(256 + r * Math.cos(b), 256 + r * Math.sin(b)); } x.stroke(); }
  const I = 122; g = x.createRadialGradient(256, 256, 30, 256, 256, I); g.addColorStop(0, '#2a1409'); g.addColorStop(.45, '#5b3217'); g.addColorStop(.8, '#45240f'); g.addColorStop(.94, '#1c0f08'); g.addColorStop(1, 'rgba(28,15,8,0)'); x.fillStyle = g; x.beginPath(); x.arc(256, 256, I, 0, 7); x.fill();
  for (let i = 0; i < 300; i++) { const a = rnd() * 6.283, r0 = 46 + 12 * rnd(), r1 = 82 + 32 * rnd(); x.strokeStyle = rnd() > .5 ? `rgba(160,98,48,${.10 + .22 * rnd()})` : `rgba(18,9,4,${.12 + .2 * rnd()})`; x.lineWidth = .8 + rnd() * 1.4; x.beginPath(); x.moveTo(256 + r0 * Math.cos(a), 256 + r0 * Math.sin(a)); x.lineTo(256 + r1 * Math.cos(a + .05), 256 + r1 * Math.sin(a + .05)); x.stroke(); }
  g = x.createRadialGradient(256, 256, 36, 256, 256, 54); g.addColorStop(0, '#050302'); g.addColorStop(.8, '#050302'); g.addColorStop(1, 'rgba(5,3,2,0)'); x.fillStyle = g; x.beginPath(); x.arc(256, 256, 54, 0, 7); x.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const mataTex = gambarMata();
function bolaMata(r) {
  const g = new THREE.SphereGeometry(r, 40, 28), p = g.attributes.position, u = g.attributes.uv;
  for (let i = 0; i < p.count; i++) { const z = p.getZ(i); if (z > r * .86) { const d = (z / r - .86) / .14; p.setZ(i, z + r * .05 * d); } z > 0 ? u.setXY(i, .5 + p.getX(i) / r / 2 * .98, .5 + p.getY(i) / r / 2 * .98) : u.setXY(i, .01, .01); }
  g.computeVertexNormals(); return new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ map: mataTex, roughness: .16, clearcoat: 1, clearcoatRoughness: .03, envMapIntensity: .9, color: '#e9e4e0' }));
}
// kulit: cahaya merembes tipis di batas terang dan gelap
const rembes = m => { m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', THREE.ShaderChunk.lights_physical_pars_fragment.replace('vec3 irradiance = dotNL * directLight.color;', 'vec3 wr = vec3(.32,.20,.15); float dn = dot( geometryNormal, directLight.direction ); vec3 irradiance = pow(clamp((vec3(dn)+wr)/(1.+wr),0.,1.),vec3(1.15)) * directLight.color;')).replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.specularColor *= smoothstep(.03,.20,dot(diffuseColor.rgb,vec3(.33)));'); }; };
function tenun(n = 256) { // normal kain halus
  const d = new Uint8Array(n * n * 4); let s = 5; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = (y * n + x) * 4, a = Math.cos(x * Math.PI / 2) * 16 + (rnd() - .5) * 26, b = Math.cos(y * Math.PI / 2) * 16 + (rnd() - .5) * 26; d[i] = 128 + a; d[i + 1] = 128 + b; d[i + 2] = 245; d[i + 3] = 255; }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(9, 9); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}

// ---------- tokoh ----------
const T = { w: {}, sas: {}, mor: [], gigi: [], bone: {}, mata: [] };
const RASA = {
  datar: { squint: .12 }, senang: { smile: .55, squint: .30, browUp: .15 }, bingung: { browIn: .55, press: .35, frown: .18, squint: .1 },
  takut: { browIn: 1, browUp: .3, frown: .45, part: .12 }, lega: { smile: .34, browIn: .35, squint: .28 },
};
const PANDANG = { kamu: [0, 0, 0], hp: [.30, 0, .55], bawah: [.26, .16, .5], samping: [.06, .34, .12] };
let rasa = 'datar', pandang = 'kamu', bicara = 0, hurufKini = '';
const sasKep = new THREE.Vector3(), kep = new THREE.Vector3();
function siapkanTokoh(g, meta) {
  const kain = tenun();
  g.scene.traverse(o => {
    if (o.isBone) T.bone[o.name] = o;
    if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = o.receiveShadow = true; const m = o.material;
    if (o.morphTargetInfluences) T.mor.push(o);
    if (/^gigi|lidah/.test(o.name)) T.gigi.push(o);
    if (o.name === 'wajah' || o.name === 'tangan') { const p = new THREE.MeshPhysicalMaterial({ map: m.map, normalMap: m.normalMap, roughness: o.name === 'wajah' ? .50 : .58, normalScale: new THREE.Vector2(.55, .55), sheen: .12, sheenRoughness: .5, sheenColor: new THREE.Color('#7a3a28'), specularIntensity: .38, envMapIntensity: .75 }); p.map.anisotropy = 8; rembes(p); o.material = p; }
    else if (/kerudung|pita|kemeja/.test(o.name)) { const b = o.name === 'kemeja'; o.material = new THREE.MeshPhysicalMaterial({ color: b ? '#d3dae4' : '#e6e1d8', vertexColors: o.name !== 'pita', roughness: .92, sheen: .5, sheenRoughness: .6, sheenColor: new THREE.Color('#ffffff').multiplyScalar(.35), normalMap: o.name === 'pita' ? null : kain, normalScale: new THREE.Vector2(.35, .35), side: THREE.DoubleSide, envMapIntensity: .75 }); }
    else if (o.name === 'bulumata') { m.side = THREE.DoubleSide; o.castShadow = false; }
    else o.receiveShadow = true;
  });
  const kpl = T.bone.kepala; g.scene.updateMatrixWorld(true);
  for (const s of 'lr') { const e = meta.eyes[s], b = bolaMata(e.r * .985); b.position.set(...e.c); kpl.worldToLocal(b.position.add(g.scene.getWorldPosition(new THREE.Vector3()))); kpl.add(b); T.mata.push(b); b.receiveShadow = true; }
  return g.scene;
}
function hape() {
  const G = new THREE.Group(), w = .072, h = .15, r = .011, sh = new THREE.Shape(); const x = -w / 2, y = -h / 2;
  sh.moveTo(x + r, y); sh.lineTo(x + w - r, y); sh.quadraticCurveTo(x + w, y, x + w, y + r); sh.lineTo(x + w, y + h - r); sh.quadraticCurveTo(x + w, y + h, x + w - r, y + h); sh.lineTo(x + r, y + h); sh.quadraticCurveTo(x, y + h, x, y + h - r); sh.lineTo(x, y + r); sh.quadraticCurveTo(x, y, x + r, y);
  const g = new THREE.ExtrudeGeometry(sh, { depth: .006, bevelEnabled: true, bevelSize: .0012, bevelThickness: .0012, bevelSegments: 2 }); g.translate(0, 0, -.003);
  const b = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ color: '#28454a', roughness: .35, metalness: .3, clearcoat: .6 })); b.castShadow = true; G.add(b);
  const l = new THREE.Mesh(new THREE.PlaneGeometry(w * .93, h * .95), new THREE.MeshBasicMaterial({ color: '#cfe6ea' })); l.position.z = .0045; G.add(l); G.layar = l;
  const kc = new THREE.MeshPhysicalMaterial({ color: '#0b1416', roughness: .12, clearcoat: 1 }), km = new THREE.Mesh(new THREE.CapsuleGeometry(.0085, .017, 4, 14), kc); km.scale.z = .22; km.position.set(.02, .052, -.0046); G.add(km);
  return G;
}

// ---------- cahaya ----------
const kunci = new THREE.DirectionalLight('#ffeccf', 2.35); kunci.position.set(-1.7, 2.35, 1.5); kunci.target.position.set(0, 1.0, 0); kunci.castShadow = true; kunci.shadow.mapSize.set(innerWidth < 700 ? 1024 : 2048, innerWidth < 700 ? 1024 : 2048); Object.assign(kunci.shadow.camera, { left: -.45, right: .45, top: .5, bottom: -.45, near: .5, far: 5 }); kunci.shadow.bias = -.0006; kunci.shadow.normalBias = .010; kunci.shadow.radius = 6; kunci.shadow.intensity = .72; S.add(kunci, kunci.target);
const tepi = new THREE.DirectionalLight('#ffb469', 2.6); tepi.position.set(-2.2, 1.9, -1.3); tepi.target.position.set(0, 1, 0); S.add(tepi, tepi.target);
const isiL = new THREE.DirectionalLight('#e6e2d8', .5); isiL.position.set(1.8, 1.4, 1.6); S.add(isiL);
const layarL = new THREE.PointLight('#bfe6ff', .02, .8, 2); S.add(layarL);
let tokoh, kelas, hp;

// ---------- ukuran layar ----------
let mode = 'awal', putar = { y: 0, p: 0, ty: 0, tp: 0 }, dekat = 1, vr = false;
const stereo = new THREE.StereoCamera(); stereo.eyeSep = .062;
function ukur() {
  const w = innerWidth, h = innerHeight; R.setSize(w, h, false); cam.aspect = w / h;
  const panel = mode === 'cerita' && !vr ? $('kotak').firstElementChild.offsetHeight + 14 : mode === 'awal' ? $('awal').offsetHeight * .72 : mode === 'tokoh' ? 90 : 0, bebas = Math.max(h - panel, h * .36);
  const potret = w / bebas, f = mode === 'tokoh' ? (potret < .9 ? 34 : 25) / dekat : potret < .8 ? 45 : potret < 1.2 ? 40 : 34; // sudut untuk bagian yang bebas
  cam.fov = THREE.MathUtils.radToDeg(2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(f / 2)) * h / bebas)); cam.clearViewOffset(); if (!vr && panel) cam.setViewOffset(w, h, 0, (h - bebas) / 2, w, h); cam.updateProjectionMatrix();
}
addEventListener('resize', ukur);

// ---------- geser & cubit ----------
const jari = new Map(); let cubit = 0;
cv.addEventListener('pointerdown', e => { jari.set(e.pointerId, [e.clientX, e.clientY]); cv.setPointerCapture(e.pointerId); });
cv.addEventListener('pointermove', e => {
  const a = jari.get(e.pointerId); if (!a) return; const dx = e.clientX - a[0], dy = e.clientY - a[1]; jari.set(e.pointerId, [e.clientX, e.clientY]);
  if (jari.size === 2) { const [p, q] = [...jari.values()], d = Math.hypot(p[0] - q[0], p[1] - q[1]); if (cubit && mode === 'tokoh') { dekat = THREE.MathUtils.clamp(dekat * d / cubit, .7, 2.2); ukur(); } cubit = d; return; }
  const k = mode === 'tokoh' ? .006 : .0032; putar.ty = THREE.MathUtils.clamp(putar.ty + dx * k, mode === 'tokoh' ? -1.25 : -.75, mode === 'tokoh' ? 1.25 : .75); putar.tp = THREE.MathUtils.clamp(putar.tp + dy * k, -.3, .42);
});
for (const n of ['pointerup', 'pointercancel']) cv.addEventListener(n, e => { jari.delete(e.pointerId); cubit = 0; });
cv.addEventListener('wheel', e => { if (mode === 'tokoh') { dekat = THREE.MathUtils.clamp(dekat * (1 - e.deltaY * .001), .7, 2.2); ukur(); } }, { passive: true });
addEventListener('keydown', e => { const k = { ArrowLeft: [.09, 0], ArrowRight: [-.09, 0], ArrowUp: [0, .06], ArrowDown: [0, -.06] }[e.key]; if (k && !/BUTTON/.test(document.activeElement?.tagName)) { putar.ty = THREE.MathUtils.clamp(putar.ty + k[0], -.75, .75); putar.tp = THREE.MathUtils.clamp(putar.tp + k[1], -.3, .42); } });

// ---------- gerak ----------
const VIS = { a: { open: .85 }, e: { open: .42, smile: .2 }, i: { open: .22, smile: .35, part: .3 }, o: { oo: .75, open: .3 }, u: { oo: 1 }, m: { press: .5 }, b: { press: .5 }, p: { press: .5 } };
let kedip = 1.5, fase = 0, wk = 0, liukM = [0, 0], sakade = 0;
function gerak(dt) {
  wk += dt; const L = (a, b, k) => a + (b - a) * (1 - Math.exp(-k * dt));
  kedip -= dt; if (kedip < -.16) kedip = 1.6 + Math.random() * 3.4; const kd = kedip < 0 ? Math.sin(Math.min(1, -kedip / .16) * Math.PI) : 0;
  const s = { ...RASA[rasa] }; const v = bicara > 0 ? VIS[hurufKini] || { open: .16 } : null; if (v) for (const k in v) s[k] = (s[k] || 0) * .7 + v[k] * .55; bicara -= dt;
  const [px, py, mt] = PANDANG[pandang]; for (const m of T.mor) { const d = m.morphTargetDictionary; for (const k in d) { T.w[k] ??= 0; } break; }
  for (const k in T.w) if (k !== 'blink') T.w[k] = L(T.w[k], s[k] || 0, /open|oo|press|part/.test(k) ? 17 : 5); T.w.blink = Math.max(kd, L(T.w.lid || 0, mt * .55, 9)); T.w.lid = L(T.w.lid || 0, mt * .55, 9);
  for (const m of T.mor) for (const k in m.morphTargetDictionary) m.morphTargetInfluences[m.morphTargetDictionary[k]] = T.w[k];
  for (const m of T.gigi) m.visible = T.w.open > .10;
  const g = diam ? 0 : 1; sasKep.set(px + g * (.018 * Math.sin(wk * .9) + (bicara > 0 ? .022 * Math.sin(wk * 5.1) : 0)), py + g * .03 * Math.sin(wk * .47 + 1), g * .022 * Math.sin(wk * .61) + (rasa === 'bingung' ? .055 : rasa === 'takut' ? -.03 : 0)); kep.lerp(sasKep, 1 - Math.exp(-4.5 * dt));
  const b = T.bone; b.kepala.rotation.set(kep.x * .7, kep.y * .7, kep.z * .8); b.leher.rotation.set(kep.x * .3, kep.y * .3, kep.z * .2); b.badan.rotation.x = g * .005 * Math.sin(wk * 1.35);
  sakade -= dt; if (sakade < 0) { sakade = .5 + Math.random() * 1.6; liukM = [(Math.random() - .5) * .05, (Math.random() - .5) * .08]; }
  const ex = pandang === 'hp' ? .34 : pandang === 'bawah' ? .30 : pandang === 'samping' ? .1 : -kep.x * .9, ey = pandang === 'samping' ? .34 : pandang === 'bawah' ? .14 : -kep.y * .9 + (pandang === 'kamu' ? cam.position.x * .5 : 0);
  T.mata.forEach((m, i) => { m.rotation.x = L(m.rotation.x, ex + liukM[0] * g, 16); m.rotation.y = L(m.rotation.y, ey + liukM[1] * g + (i ? 1 : -1) * .035, 16); });
  putar.y = L(putar.y, putar.ty, 10); putar.p = L(putar.p, putar.tp, 10);
  if (mode === 'tokoh') { const r = .78, a = -putar.y, c = new THREE.Vector3(0, 1.10, .04); cam.position.set(c.x + r * Math.sin(a) * Math.cos(putar.p), c.y + .02 + r * Math.sin(putar.p), c.z + r * Math.cos(a) * Math.cos(putar.p)); cam.lookAt(c); }
  else { cam.position.copy(MATA); cam.position.x += g * .004 * Math.sin(wk * .5); cam.rotation.set(-.115 + putar.p, putar.y, 0, 'YXZ'); if (mode === 'awal') { cam.position.z -= .10; } }
}
let akhirT = performance.now();
function bingkai(t) {
  const dt = Math.min(.05, (t - akhirT) / 1000); akhirT = t; gerak(dt);
  if (vr) { tatap(dt); cam.updateMatrixWorld(); cam.aspect = innerWidth / innerHeight; stereo.aspect = .5; stereo.update(cam); const w = innerWidth, h = innerHeight; R.setScissorTest(true); for (const [c, x] of [[stereo.cameraL, 0], [stereo.cameraR, w / 2]]) { R.setScissor(x, 0, w / 2, h); R.setViewport(x, 0, w / 2, h); R.render(S, c); } R.setScissorTest(false); R.setViewport(0, 0, w, h); }
  else R.render(S, cam);
}

// ---------- panel di dalam ruang (mode VR) ----------
const PC = document.createElement('canvas'); PC.width = 1024; PC.height = 1024; const px = PC.getContext('2d'), PT = new THREE.CanvasTexture(PC); PT.colorSpace = THREE.SRGBColorSpace; PT.anisotropy = 4;
const panel = new THREE.Mesh(new THREE.PlaneGeometry(.52, .52), new THREE.MeshBasicMaterial({ map: PT, transparent: true, toneMapped: false })); panel.position.set(.40, 1.13, .22); panel.rotation.y = -.36; panel.visible = false; S.add(panel);
const titik = new THREE.Group(); { const m = c => new THREE.MeshBasicMaterial({ color: c, depthTest: false, transparent: true, toneMapped: false }); const d = new THREE.Mesh(new THREE.CircleGeometry(.0035, 20), m('#fff')); d.renderOrder = 9; titik.add(d); titik.cin = new THREE.Mesh(new THREE.BufferGeometry(), m('#f4b04a')); titik.cin.renderOrder = 9; titik.add(titik.cin); titik.visible = false; titik.position.z = -.62; cam.add(titik); S.add(cam); }
let tombol = [], kena = null, tahan = 0;
function lipat(s, x, y, w, lh) { let b = ''; for (const k of s.split(' ')) { if (px.measureText(b + k).width > w && b) { px.fillText(b.trim(), x, y); y += lh; b = ''; } b += k + ' '; } if (b) { px.fillText(b.trim(), x, y); y += lh; } return y; }
function lukis() {
  if (!vr) return; tombol = []; px.clearRect(0, 0, 1024, 1024); px.fillStyle = '#0e2726f0'; px.beginPath(); px.roundRect(8, 8, 1008, 1008, 54); px.fill(); let y = 92; const F = '"Plus Jakarta Sans",sans-serif';
  for (const e of $('isi').querySelectorAll('h2,h3,p,li,button')) {
    const b = e.tagName === 'BUTTON', s = e.textContent.trim(); if (!s || (e.closest('.riwayat') && e.tagName !== 'LI')) continue;
    if (b) { const on = e.getAttribute('aria-pressed') === 'true', h = 96; if (y > 1000 - h) break; px.globalAlpha = e.disabled && !e.closest('.pilih') ? .35 : 1; px.fillStyle = e.classList.contains('utama') ? '#f4b04a' : on ? '#f6ecd8' : '#f6ecd82a'; px.beginPath(); px.roundRect(48, y - 36, 928, h - 10, 26); px.fill(); px.fillStyle = e.classList.contains('utama') || on ? '#17302f' : '#f6ecd8'; px.font = `600 ${s.length > 52 ? 26 : 34}px ${F}`; px.fillText(s, 84, y + 18, 860); px.globalAlpha = 1; if (!e.disabled) tombol.push([48, y - 36, 976, y + h - 46, e]); y += h; }
    else { px.fillStyle = e.id === 'siapa' ? '#f4b04a' : '#f6ecd8'; const z = e.tagName === 'H2' ? 48 : e.tagName === 'LI' ? 28 : 38; px.font = `${e.tagName === 'P' ? 500 : 700} ${z}px ${F}`; y = lipat(s, 56, y, 910, z * 1.35) + 14; if (y > 940) break; }
  } PT.needsUpdate = true;
}
const sinar = new THREE.Raycaster();
function tatap(dt) {
  sinar.setFromCamera({ x: 0, y: 0 }, cam); const h = sinar.intersectObject(panel)[0]; let k = null; if (h) { const x = h.uv.x * 1024, y = (1 - h.uv.y) * 1024; k = tombol.find(b => x > b[0] && x < b[2] && y > b[1] && y < b[3])?.[4] || null; }
  if (k !== kena) { kena = k; tahan = 0; } if (k) { tahan += dt; if (tahan >= 2) { tahan = -.8; kena = null; k.click(); } }
  titik.cin.geometry.dispose(); titik.cin.geometry = new THREE.RingGeometry(.009, .0125, 40, 1, Math.PI / 2, -Math.PI * 2 * Math.max(0, Math.min(1, tahan / 2)) - .001);
}

// ---------- cerita ----------
const catat = []; let tunda = 0;
const el = (t, p = {}, ...a) => { const e = Object.assign(document.createElement(t), p); e.append(...a); return e; };
const isi = $('isi'); const pasang = (...a) => { isi.replaceChildren(...a); $('kotak').scrollTop = 0; ukur(); lukis(); };
const jalur = n => [...$('jalur').children].forEach((i, k) => i.className = k === n ? 'kini' : k < n ? 'lewat' : '');
const suasana = (e, l) => { rasa = e; pandang = l; };
function ucapkan(d) { return new Promise(ok => {
  suasana(d.e, d.l); const t = el('p', { id: 'ucap' }), b = el('button', { className: 'utama', textContent: 'Lanjut' }); pasang(el('p', { id: 'siapa', textContent: 'Rara' }), t, el('div', { className: 'kanan' }, b));
  let i = 0; clearInterval(tunda); const penuh = () => { clearInterval(tunda); t.textContent = d.t; bicara = 0; i = 1e3; lukis(); };
  tunda = setInterval(() => { i++; t.textContent = d.t.slice(0, i); hurufKini = (d.t[i] || '').toLowerCase(); bicara = .12; if (i % 6 === 0) lukis(); if (i >= d.t.length) penuh(); }, diam ? 5 : 38);
  b.onclick = () => { if (i < d.t.length) return penuh(); clearInterval(tunda); ok(); }; if (!vr) b.focus({ preventScroll: true });
}); }
function lanjut(...a) { return new Promise(ok => { const b = el('button', { className: 'utama', textContent: 'Lanjut', onclick: () => ok() }); pasang(...a, el('div', { className: 'kanan' }, b)); if (!vr) b.focus({ preventScroll: true }); }); }
function cariTanda(A) { return new Promise(ok => {
  const pil = new Set(), g = el('div', { className: 'pilih dua' }), n = el('span', { textContent: 'Pilih 2' }), b = el('button', { className: 'utama', textContent: 'Cek', disabled: true });
  A.tanda.forEach(([t], i) => { const k = el('button', { textContent: t }); k.setAttribute('aria-pressed', false); k.onclick = () => { pil.has(i) ? pil.delete(i) : pil.size < 2 && pil.add(i); [...g.children].forEach((c, j) => c.setAttribute('aria-pressed', pil.has(j))); n.textContent = pil.size < 2 ? `Pilih ${2 - pil.size} lagi` : 'Siap dicek'; b.disabled = pil.size !== 2; lukis(); }; g.append(k); });
  b.onclick = () => { const benar = [...pil].filter(i => A.tanda[i][1]).length; [...g.children].forEach((c, j) => { c.disabled = true; c.className = A.tanda[j][1] ? 'ya' : 'bukan'; }); n.textContent = benar === 2 ? 'Tepat, dua-duanya tanda bahaya.' : `${benar} dari 2 benar. Tanda bahaya diberi centang.`; b.textContent = 'Lanjut'; b.onclick = () => ok(benar); ukur(); lukis(); };
  pasang(el('h2', { textContent: 'Mana yang mencurigakan?' }), el('p', { textContent: 'Ada dua tanda bahaya di cerita Rara.' }), g, el('div', { className: 'kanan' }, n, b));
}); }
function pilihSaran(A) { return new Promise(ok => { const g = el('div', { className: 'pilih' }); A.saran.forEach(s => g.append(el('button', { textContent: s.t, onclick: () => ok(s) }))); pasang(el('h2', { textContent: 'Kamu mau bilang apa ke Rara?' }), g); }); }
async function cerita() {
  catat.length = 0; mode = 'cerita'; $('awal').hidden = $('tokoh').hidden = true; $('kotak').hidden = $('atas').hidden = false; putar.ty = putar.tp = 0; jalur(-1);
  for (const u of LATIHAN.ucap) await ucapkan(u);
  await new Promise(ok => { const g = el('div', { className: 'pilih' }); LATIHAN.pilih.forEach(t => g.append(el('button', { textContent: t, onclick: ok }))); pasang(el('h2', { textContent: LATIHAN.tanya }), g); });
  let k = '1'; while (ADEGAN[k]) {
    const A = ADEGAN[k]; jalur(A.no - 1); for (const u of A.ucap) await ucapkan(u); suasana('bingung', 'kamu');
    const benar = await cariTanda(A), s = await pilihSaran(A); catat.push({ k, judul: A.judul, benar, s }); await ucapkan(s.r);
    await lanjut(el('h2', { textContent: s.a ? 'Saranmu membantu Rara' : 'Saran ini berisiko' }), el('p', { textContent: s.x })); k = A.lanjut[s.a ? 0 : 1];
  }
  const E = AKHIR[k]; jalur(3); await ucapkan({ t: E.ucap, e: E.e, l: E.l }); await lanjut(el('h2', { textContent: E.judul }), el('p', { textContent: E.t }));
  suasana(k === 'E3' ? 'datar' : 'senang', 'kamu'); const r = el('ul', { className: 'riwayat' }); for (const c of catat) r.append(el('li', {}, el('b', { className: c.s.a ? 'a' : 'r', textContent: `${c.judul}: saran ${c.s.a ? 'aman' : 'berisiko'}, ${c.benar} dari 2 tanda` }), c.s.t));
  const o = el('ol'); BANTU.forEach(t => o.append(el('li', { textContent: t }))); $('kotak').dataset.akhir = k;
  pasang(el('h2', { textContent: 'Pilihan kamu tadi' }), r, el('h3', { textContent: 'Kalau temanmu mengalaminya' }), o, el('h3', { textContent: 'Kalau kamu yang mengalaminya' }), el('p', { textContent: 'Itu bukan salahmu. Lakukan hal yang sama, dan cerita ke orang dewasa yang kamu percaya.' }), el('div', { className: 'kanan' }, el('button', { className: 'kedua', textContent: 'Main lagi', onclick: () => cerita() }), el('button', { className: 'utama', textContent: 'Selesai', onclick: pulang })));
}
function setVR(v) { vr = v; $('tVR').textContent = v ? 'Mode layar' : 'Mode VR'; $('vr').hidden = !v; $('kotak').style.visibility = v ? 'hidden' : ''; panel.visible = titik.visible = v; putar.ty = v ? -.2 : 0; putar.tp = 0; ukur(); lukis(); }
function pulang() { clearInterval(tunda); if (vr) setVR(false); mode = 'awal'; $('kotak').hidden = $('atas').hidden = $('tokoh').hidden = true; $('awal').hidden = false; suasana('senang', 'kamu'); putar.ty = putar.tp = 0; ukur(); }
$('bMulai').onclick = () => cerita(); $('tStop').onclick = pulang; $('tVR').onclick = () => setVR(!vr); $('bKembali').onclick = pulang;
$('bTokoh').onclick = () => { mode = 'tokoh'; dekat = 1; $('awal').hidden = true; $('tokoh').hidden = false; putar.ty = .3; putar.tp = .03; pilihRasa('senang'); ukur(); };
function pilihRasa(k) { suasana(k, k === 'takut' ? 'samping' : 'kamu'); [...$('rasa').children].forEach(b => b.setAttribute('aria-pressed', b.dataset.k === k)); }
for (const [k, t] of [['datar', 'Datar'], ['senang', 'Senang'], ['bingung', 'Bingung'], ['takut', 'Takut'], ['lega', 'Lega']]) { const b = el('button', { textContent: t, onclick: () => pilihRasa(k) }); b.dataset.k = k; $('rasa').append(b); }

// ---------- mulai ----------
try {
  const [bk, bt] = await Promise.all([ambil('../../aset-3d/kelas.glb'), ambil('../../aset-3d/teman.glb')]), [gk, gt] = await Promise.all([urai(bk), urai(bt)]);
  kelas = gk.scene; kelas.traverse(o => { if (o.isMesh) { o.material.toneMapped = false; o.material.map.anisotropy = 8; } }); S.add(kelas);
  const pm = new THREE.PMREMGenerator(R), se = new THREE.Scene(); se.add(kelas); const jl = new THREE.Mesh(new THREE.PlaneGeometry(6, 1.5), new THREE.MeshBasicMaterial({ color: new THREE.Color(6, 6.2, 6.6) })); jl.position.set(-3.25, 1.72, -.4); jl.rotation.y = Math.PI / 2; se.add(jl); S.environment = pm.fromScene(se, .02, .1, 20, { position: new THREE.Vector3(0, 1.15, .25) }).texture; S.environmentIntensity = .46; S.add(kelas);
  const lgt = new THREE.Mesh(new THREE.PlaneGeometry(14, 6), new THREE.MeshBasicMaterial({ color: '#ffe9bd', toneMapped: false })); lgt.position.set(-4.4, 2, -1); lgt.rotation.y = Math.PI / 2; S.add(lgt);
  tokoh = siapkanTokoh(gt, gt.parser.json.scenes[0].extras); tokoh.position.y = .67; S.add(tokoh);
  hp = hape(); hp.position.set(0, .748, .292); hp.rotation.set(-2.28, 0, Math.PI); hp.rotation.order = 'YXZ'; S.add(hp); layarL.position.set(0, .83, .24);
  suasana('senang', 'kamu'); $('tunggu').hidden = true; $('siap').hidden = false; ukur(); R.setAnimationLoop(bingkai);
} catch (e) { gagal(e); }
