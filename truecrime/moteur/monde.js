// Monde 3D « true crime » fait main (Three.js seul) : humains, voitures, rue anglaise.
// Exporte des constructeurs ; les plans (shots) sont écrits dans chaque page de vidéo.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export const W = 1080, H = 1920;

// ---------- moteur de rendu ----------
export function creerRendu() {
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.35;
  scene.background = ciel(); scene.fog = new THREE.Fog('#c9d9e6', 40, 120);
  const hemi = new THREE.HemisphereLight('#eaf3ff', '#6f6a5e', 1.0); scene.add(hemi);
  const soleil = new THREE.DirectionalLight('#fff3df', 2.6);
  soleil.castShadow = true; soleil.shadow.mapSize.set(2048, 2048); soleil.shadow.bias = -0.0004; soleil.shadow.normalBias = 0.02;
  Object.assign(soleil.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, near: 1, far: 80 });
  scene.add(soleil, soleil.target);
  const camera = new THREE.PerspectiveCamera(38, W / H, 0.05, 300);
  // le soleil suit la zone filmée (ombres nettes là où on regarde)
  const suivre = (x, z) => { soleil.position.set(x + 12, 22, z + 14); soleil.target.position.set(x, 0, z); soleil.target.updateMatrixWorld(); };
  return { renderer, scene, camera, soleil, suivre };
}

// ---------- textures procédurales ----------
function tex(w, h, dessin, rx = 1, ry = 1) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; dessin(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
let graine = 7; const rnd = () => { graine = (graine * 16807) % 2147483647; return graine / 2147483647; };
function ciel() {
  return tex(16, 512, (g, w, h) => { const d = g.createLinearGradient(0, 0, 0, h); d.addColorStop(0, '#5f97d6'); d.addColorStop(0.55, '#a9cbec'); d.addColorStop(1, '#e8eef2'); g.fillStyle = d; g.fillRect(0, 0, w, h); });
}
export const TX = {};
function textures() {
  if (TX.brique) return;
  TX.brique = tex(512, 512, (g, w, h) => {
    g.fillStyle = '#cfc6b8'; g.fillRect(0, 0, w, h);
    const bw = 64, bh = 24;
    for (let y = 0, r = 0; y < h; y += bh, r++) for (let x = -(r % 2) * bw / 2; x < w; x += bw) {
      const v = rnd(); const col = v < 0.15 ? '#8e3b2c' : v < 0.35 ? '#a4482f' : v < 0.7 ? '#b4583a' : v < 0.9 ? '#9a4a35' : '#c0694a';
      g.fillStyle = col; g.fillRect(x + 2, y + 2, bw - 4, bh - 4);
      g.fillStyle = 'rgba(0,0,0,' + (rnd() * 0.12) + ')'; g.fillRect(x + 2, y + bh - 7, bw - 4, 5);
    }
  });
  TX.ardoise = tex(256, 256, (g, w, h) => {
    g.fillStyle = '#3d3f44'; g.fillRect(0, 0, w, h);
    for (let y = 0, r = 0; y < h; y += 16, r++) for (let x = -(r % 2) * 16; x < w; x += 32) {
      const l = 52 + rnd() * 18; g.fillStyle = `rgb(${l},${l + 2},${l + 6})`; g.fillRect(x + 1, y + 1, 30, 14);
    }
  });
  TX.bitume = tex(256, 256, (g, w, h) => {
    g.fillStyle = '#45474b'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 5000; i++) { const l = 50 + rnd() * 40; g.fillStyle = `rgba(${l},${l},${l + 3},.6)`; g.fillRect(rnd() * w, rnd() * h, 1.5, 1.5); }
  });
  TX.dalles = tex(256, 256, (g, w, h) => {
    g.fillStyle = '#a9a59d'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) { const l = 160 + rnd() * 25; g.fillStyle = `rgb(${l},${l - 3},${l - 10})`; g.fillRect(x + 2, y + 2, 60, 60); }
  });
  TX.herbe = tex(256, 256, (g, w, h) => {
    g.fillStyle = '#5f8a3f'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 6000; i++) { g.fillStyle = `rgba(${60 + rnd() * 50},${110 + rnd() * 60},${40 + rnd() * 30},.7)`; g.fillRect(rnd() * w, rnd() * h, 1, 3); }
  });
}

const MAT = {};
const m = (c, r = 0.85, me = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: me });
function maille(geo, mat, x = 0, y = 0, z = 0, parent) {
  const o = new THREE.Mesh(geo, mat); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; if (parent) parent.add(o); return o;
}
const rbox = (w, h, d, r = 0.03) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2, h / 2, d / 2));
const caps = (r, l) => new THREE.CapsuleGeometry(r, l, 8, 16);

// ======================================================================
// HUMAIN
// ======================================================================
// o = { peau, haut, bas, chaussures, bandes, cheveux|null (chauve), barbe, taille, corpulence, femme, age }
export function humain(o) {
  o = Object.assign({ peau: '#c99a74', haut: '#1c1c20', bas: '#1c1c20', chaussures: '#f1f1f1', taille: 1.8, corpulence: 1, barbe: null, cheveux: null, bandes: null }, o);
  const k = o.taille / 1.8, cp = o.corpulence;
  const PEAU = m(o.peau, 0.55), HAUT = m(o.haut, 0.8), BAS = m(o.bas, 0.85), CH = m(o.chaussures, 0.6);
  const racine = new THREE.Group(); const corps = new THREE.Group(); corps.scale.setScalar(k); racine.add(corps);
  const hanches = new THREE.Group(); hanches.position.y = 0.95; corps.add(hanches);
  // bassin + torse
  const bassin = maille(caps(0.15 * cp, 0.16), BAS, 0, 0, 0, hanches); bassin.rotation.z = Math.PI / 2; bassin.scale.set(1, 1, 0.75);
  const torse = new THREE.Group(); hanches.add(torse);
  const buste = maille(caps(0.19 * cp, o.femme ? 0.3 : 0.36), HAUT, 0, 0.33, 0, torse); buste.scale.set(o.femme ? 1.0 : 1.12, 1, 0.68);
  if (o.zip) maille(new THREE.BoxGeometry(0.008, 0.48, 0.01), m('#c9c9c9', 0.4, 0.6), 0, 0.32, 0.135 * cp, torse);
  const col = maille(new THREE.CylinderGeometry(0.075, 0.09, 0.08, 16), HAUT, 0, 0.62, 0, torse);
  // cou + tête
  const cou = maille(new THREE.CylinderGeometry(0.05, 0.058, 0.12, 16), PEAU, 0, 0.67, 0, torse);
  const tete = new THREE.Group(); tete.position.y = 0.72; torse.add(tete);
  const crane = maille(new THREE.SphereGeometry(0.112, 32, 24), PEAU, 0, 0.125, 0, tete); crane.scale.set(0.9, 1.1, 1.0);
  const machoire = maille(new THREE.SphereGeometry(0.088, 24, 16), PEAU, 0, 0.06, 0.018, tete); machoire.scale.set(0.95, 0.85, 0.95);
  for (const s of [-1, 1]) { const or = maille(new THREE.SphereGeometry(0.028, 16, 12), PEAU, s * 0.1, 0.12, -0.005, tete); or.scale.set(0.45, 1, 0.75); }
  const nez = maille(new THREE.SphereGeometry(0.02, 16, 12), PEAU, 0, 0.11, 0.108, tete); nez.scale.set(0.85, 1.35, 1.1);
  const yeux = [], iris = [], sourcils = [];
  for (const s of [-1, 1]) {
    const bl = maille(new THREE.SphereGeometry(0.022, 16, 12), m('#f4f1ea', 0.3), s * 0.039, 0.138, 0.087, tete); bl.scale.set(1.15, 0.85, 0.6); yeux.push(bl);
    const ir = maille(new THREE.SphereGeometry(0.012, 12, 10), m('#2a1a12', 0.2), s * 0.039, 0.138, 0.1, tete); iris.push(ir);
    const so = maille(new THREE.BoxGeometry(0.046, 0.011, 0.014), m(o.sourcils || '#1f1612', 0.9), s * 0.04, 0.166, 0.098, tete); sourcils.push(so);
  }
  const bouche = maille(new THREE.BoxGeometry(0.042, 0.008, 0.01), m('#5a2a24', 0.6), 0, 0.062, 0.1, tete);
  const dents = maille(new THREE.BoxGeometry(0.036, 0.008, 0.008), m('#f2efe6', 0.4), 0, 0.068, 0.098, tete); dents.visible = false;
  if (o.barbe) { const b = maille(new THREE.SphereGeometry(0.093, 24, 16, 0, Math.PI * 2, Math.PI * 0.45, Math.PI * 0.55), m(o.barbe, 1), 0, 0.075, 0.016, tete); b.scale.set(0.97, 0.95, 0.97); b.material.transparent = true; b.material.opacity = 0.55; }
  if (o.cheveux) {
    const ch = maille(new THREE.SphereGeometry(0.118, 32, 16, 0, Math.PI * 2, 0, Math.PI * (o.longs ? 0.62 : 0.5)), m(o.cheveux, 0.9), 0, 0.13, -0.006, tete); ch.scale.set(0.93, 1.12, 1.05); ch.rotation.x = -0.35;
    if (o.longs) { const q = maille(new THREE.SphereGeometry(0.11, 24, 16), m(o.cheveux, 0.9), 0, 0.02, -0.06, tete); q.scale.set(1.05, 1.5, 0.6); }
  }
  if (o.casquette) { const c = maille(new THREE.SphereGeometry(0.12, 24, 12, 0, Math.PI * 2, 0, Math.PI * 0.42), m(o.casquette, 0.9), 0, 0.15, 0, tete); c.scale.set(0.95, 0.8, 1.08); maille(new THREE.BoxGeometry(0.17, 0.012, 0.08), m(o.casquette, 0.9), 0, 0.185, 0.1, tete).rotation.x = 0.2; }
  // bras
  const bras = [];
  for (const s of [-1, 1]) {
    const ep = new THREE.Group(); ep.position.set(s * 0.215 * cp, 0.55, 0); torse.add(ep);
    maille(new THREE.SphereGeometry(0.075 * cp, 16, 12), HAUT, 0, 0, 0, ep);
    maille(caps(0.06 * cp, 0.22), HAUT, 0, -0.15, 0, ep);
    if (o.bandes) maille(caps(0.012, 0.26), m(o.bandes, 0.6), s * 0.058 * cp, -0.15, 0, ep);
    const cd = new THREE.Group(); cd.position.y = -0.3; ep.add(cd);
    maille(caps(0.052 * cp, 0.2), HAUT, 0, -0.13, 0, cd);
    if (o.bandes) maille(caps(0.011, 0.22), m(o.bandes, 0.6), s * 0.05 * cp, -0.13, 0, cd);
    const main = maille(new THREE.SphereGeometry(0.048, 16, 12), PEAU, 0, -0.28, 0.005, cd); main.scale.set(0.75, 1.2, 0.5);
    bras.push({ ep, cd });
  }
  // jambes
  const jambes = [];
  for (const s of [-1, 1]) {
    const hp = new THREE.Group(); hp.position.set(s * 0.095 * cp, -0.03, 0); hanches.add(hp);
    maille(caps(0.085 * cp, 0.3), BAS, 0, -0.22, 0, hp);
    const ge = new THREE.Group(); ge.position.y = -0.44; hp.add(ge);
    maille(caps(0.068, 0.32), BAS, 0, -0.21, 0, ge);
    const ch = maille(rbox(0.11, 0.085, 0.28, 0.035), CH, 0, -0.44, 0.055, ge);
    maille(new THREE.BoxGeometry(0.112, 0.02, 0.282), m('#d8d8d8', 0.7), 0, -0.475, 0.055, ge);
    jambes.push({ hp, ge });
  }
  racine.userData = { corps, hanches, torse, tete, bras, jambes, groupesJambes: jambes.map(j => j.hp), bouche, dents, sourcils, iris, k };
  return racine;
}

// pose : valeurs en radians ; tout est optionnel
export function poser(h, p) {
  const u = h.userData; p = Object.assign({ y: 0, penche: 0, tourneTorse: 0, hoche: 0, tourneTete: 0, incline: 0,
    bras: [[0.05, 0.08, 0.15], [0.05, 0.08, 0.15]], jambes: [[0, 0], [0, 0]], bouche: 0, colere: 0, regard: 0, sansJambes: false }, p);
  u.groupesJambes.forEach(g => g.visible = !p.sansJambes);
  u.hanches.position.y = 0.95 + p.y;
  u.torse.rotation.set(p.penche, p.tourneTorse, 0);
  u.tete.rotation.set(p.hoche, p.tourneTete, p.incline);
  p.bras.forEach(([avant, ecart, coude], i) => { const s = i ? 1 : -1; u.bras[i].ep.rotation.set(-avant, 0, s * ecart); u.bras[i].cd.rotation.set(-coude, 0, 0); });
  p.jambes.forEach(([avant, genou], i) => { u.jambes[i].hp.rotation.set(-avant, 0, 0); u.jambes[i].ge.rotation.set(genou, 0, 0); });
  u.bouche.scale.set(1 - 0.25 * p.bouche, 1 + 5 * p.bouche, 1); u.bouche.position.y = 0.062 - 0.008 * p.bouche; u.dents.visible = p.bouche > 0.3;
  u.sourcils.forEach((s, i) => { s.rotation.z = (i ? -1 : 1) * p.colere * 0.45; s.position.y = 0.165 - 0.006 * p.colere; });
  u.iris.forEach((ir, i) => { ir.position.x = (i ? 1 : -1) * 0.038 + p.regard * 0.006; });
}
// course / marche : fonction pure du temps
export function cycle(t, vitesse = 1, course = true) {
  const f = (course ? 8.5 : 5.2) * vitesse, c = t * f, s = Math.sin(c), a = course ? 1 : 0.55;
  return {
    y: (course ? 0.05 : 0.02) * Math.abs(Math.cos(c)) - (course ? 0.04 : 0), penche: course ? 0.22 : 0.05,
    jambes: [[0.75 * a * s, (0.35 + 1.1 * Math.max(0, -s)) * a + 0.1], [-0.75 * a * s, (0.35 + 1.1 * Math.max(0, s)) * a + 0.1]],
    bras: [[-0.8 * a * s, 0.12, 1.4 * a + 0.2], [0.8 * a * s, 0.12, 1.4 * a + 0.2]], hoche: course ? -0.12 : 0,
  };
}
export const ASSIS = { y: -0.42, jambes: [[1.45, 1.45], [1.45, 1.45]], sansJambes: true };

// ======================================================================
// VOITURE (berline / citadine), avance vers +x
// ======================================================================
export function voiture(coul = '#8d939a', type = 'citadine') {
  const g = new THREE.Group();
  const L = type === 'police' ? 4.4 : 3.9, Hh = 1.45;
  const profil = new THREE.Shape();
  const P = type === 'police'
    ? [[-2.2, 0.32], [2.2, 0.32], [2.22, 0.72], [1.95, 0.85], [1.1, 0.92], [0.55, 1.42], [-1.0, 1.45], [-1.9, 1.1], [-2.2, 0.95]]
    : [[-1.95, 0.32], [1.95, 0.32], [1.97, 0.7], [1.7, 0.84], [0.95, 0.92], [0.35, 1.42], [-1.35, 1.46], [-1.85, 1.2], [-1.97, 0.9]];
  profil.moveTo(...P[0]); P.slice(1).forEach(q => profil.lineTo(...q)); profil.closePath();
  const geo = new THREE.ExtrudeGeometry(profil, { depth: 1.5, bevelEnabled: true, bevelThickness: 0.12, bevelSize: 0.1, bevelSegments: 4, curveSegments: 6 });
  geo.translate(0, 0, -0.75);
  const carros = maille(geo, m(coul, 0.35, 0.3), 0, 0, 0, g);
  if (type === 'police') { // bandes jaunes/bleues (damier « Battenburg ») sur les flancs
    for (let i = 0; i < 8; i++) for (const s of [-1, 1]) maille(new THREE.BoxGeometry(0.5, 0.22, 0.02), m(i % 2 ? '#1e4fbf' : '#f2d21a', 0.5), -1.8 + i * 0.5, 0.6, s * 0.87, g);
    const gyro = maille(rbox(0.9, 0.12, 0.3, 0.04), m('#2a6cff', 0.3), -0.3, 1.52, 0, g); gyro.userData.gyro = true; g.userData.gyro = gyro;
  }
  // vitres teintées (latérales + pare-brise)
  const vitre = new THREE.MeshStandardMaterial({ color: '#55697d', roughness: 0.05, metalness: 0.3, transparent: true, opacity: 0.32 });
  const pv = new THREE.Shape(); const V = type === 'police' ? [[0.55, 0.95], [1.0, 0.95], [0.52, 1.37], [-0.95, 1.39], [-1.75, 1.08], [-1.75, 0.95]] : [[0.4, 0.95], [0.85, 0.95], [0.32, 1.37], [-1.3, 1.4], [-1.72, 1.15], [-1.72, 0.95]];
  pv.moveTo(...V[0]); V.slice(1).forEach(q => pv.lineTo(...q)); pv.closePath();
  const gv = new THREE.ExtrudeGeometry(pv, { depth: 1.78, bevelEnabled: false }); gv.translate(0, 0, -0.89);
  const vit = new THREE.Mesh(gv, vitre); g.add(vit); g.userData.vitres = vit;
  // roues
  const roues = [];
  for (const [x, z] of [[-1.3, 0.82], [1.3, 0.82], [-1.3, -0.82], [1.3, -0.82]]) {
    const r = new THREE.Group(); r.position.set(x * (L / 3.9), 0.34, z); g.add(r);
    const pneu = maille(new THREE.CylinderGeometry(0.34, 0.34, 0.24, 28), m('#151515', 0.9), 0, 0, 0, r); pneu.rotation.x = Math.PI / 2;
    const jante = maille(new THREE.CylinderGeometry(0.21, 0.21, 0.25, 20), m('#bfc3c8', 0.25, 0.8), 0, 0, 0, r); jante.rotation.x = Math.PI / 2;
    roues.push(r);
  }
  g.userData.roues = roues;
  // phares, feux, plaques
  for (const s of [-1, 1]) {
    maille(rbox(0.06, 0.12, 0.3, 0.02), m('#fffbe8', 0.1), L / 2 + 0.04, 0.72, s * 0.55, g).material.emissive = new THREE.Color('#fff4c8');
    maille(rbox(0.06, 0.14, 0.26, 0.02), m('#b3101a', 0.2), -L / 2 - 0.02, 0.8, s * 0.58, g);
  }
  maille(new THREE.BoxGeometry(0.02, 0.11, 0.5), m('#f4f4f0', 0.4), L / 2 + 0.08, 0.5, 0, g);
  maille(new THREE.BoxGeometry(0.02, 0.11, 0.5), m('#f2c81a', 0.4), -L / 2 - 0.08, 0.55, 0, g);
  for (const s of [-1, 1]) maille(rbox(0.12, 0.08, 0.06, 0.02), m(coul, 0.35, 0.3), 0.55, 1.0, s * 0.92, g); // rétros
  g.traverse(o => { if (o.isMesh && o !== vit) o.castShadow = true; });
  return g;
}
export function rouler(v, distance) { v.userData.roues.forEach(r => r.rotation.z = -distance / 0.34); }

// ======================================================================
// RUE ANGLAISE : maisons mitoyennes en brique, trottoirs, haies, lampadaires, arbres
// ======================================================================
export function rue(scene, { de = -60, a = 60, cote2 = true } = {}) {
  textures();
  const R = new THREE.Group(); scene.add(R);
  const L = a - de, cx = (a + de) / 2;
  const bit = TX.bitume.clone(); bit.needsUpdate = true; bit.repeat.set(L / 4, 2);
  maille(new THREE.BoxGeometry(L, 0.1, 8), new THREE.MeshStandardMaterial({ map: bit, roughness: 0.95 }), cx, -0.05, 0, R).castShadow = false;
  for (let x = de; x < a; x += 4) maille(new THREE.BoxGeometry(2, 0.012, 0.13), m('#efeee6', 0.6), x, 0.006, 0, R);
  for (const s of [-1, 1]) {
    maille(new THREE.BoxGeometry(L, 0.012, 0.1), m('#e6c21f', 0.6), cx, 0.006, s * 3.7, R);           // double ligne jaune
    maille(new THREE.BoxGeometry(L, 0.012, 0.1), m('#e6c21f', 0.6), cx, 0.006, s * 3.52, R);
    maille(new THREE.BoxGeometry(L, 0.16, 0.25), m('#9c9890', 0.9), cx, 0.08, s * 4.1, R);              // bordure
    const d = TX.dalles.clone(); d.needsUpdate = true; d.repeat.set(L / 1.2, 3 / 1.2);
    maille(new THREE.BoxGeometry(L, 0.14, 3), new THREE.MeshStandardMaterial({ map: d, roughness: 0.95 }), cx, 0.07, s * 5.7, R);
    if (s === -1 || cote2) {
      for (let x = de + 2; x < a - 3; x += 5.4) maison(R, x, s, ((x - de) / 5.4) | 0);
      for (let x = de + 6; x < a; x += 22) lampadaire(R, x, s * 4.5, s);
      for (let x = de + 15; x < a; x += 31) arbre(R, x, s * 6.6);
    }
  }
  const h = TX.herbe.clone(); h.needsUpdate = true; h.repeat.set(L / 3, 6);
  maille(new THREE.BoxGeometry(L, 0.05, 40), new THREE.MeshStandardMaterial({ map: h, roughness: 1 }), cx, -0.03, -27, R);
  maille(new THREE.BoxGeometry(L, 0.05, 40), new THREE.MeshStandardMaterial({ map: h, roughness: 1 }), cx, -0.03, 27, R);
  return R;
}
const PORTES = ['#1d3b6b', '#7a1f2b', '#22352a', '#f2efe6', '#2b2b2b', '#4a6d8c'];
function maison(R, x, s, i) {
  const g = new THREE.Group(); g.position.set(x, 0, s * 12.2); g.rotation.y = s < 0 ? 0 : Math.PI; R.add(g);
  const w = 5.4, d = 7, hm = 5.6;
  const b = TX.brique.clone(); b.needsUpdate = true; b.repeat.set(w / 1.6, hm / 1.6);
  maille(new THREE.BoxGeometry(w, hm, d), new THREE.MeshStandardMaterial({ map: b, roughness: 0.92 }), 0, hm / 2, 0, g);
  // toit en ardoise (prisme)
  const tr = new THREE.Shape(); tr.moveTo(-d / 2 - 0.3, 0); tr.lineTo(d / 2 + 0.3, 0); tr.lineTo(0, 2.3); tr.closePath();
  const tg = new THREE.ExtrudeGeometry(tr, { depth: w + 0.02, bevelEnabled: false }); tg.translate(0, 0, -w / 2 - 0.01);
  const ar = TX.ardoise.clone(); ar.needsUpdate = true; ar.repeat.set(0.35, 0.35);
  const toit = maille(tg, new THREE.MeshStandardMaterial({ map: ar, roughness: 0.75 }), 0, hm, 0, g); toit.rotation.y = Math.PI / 2;
  // cheminée
  const ch = maille(new THREE.BoxGeometry(0.9, 1.4, 0.7), new THREE.MeshStandardMaterial({ map: b, roughness: 0.92 }), -w / 2 + 0.2, hm + 1.9, -0.4, g);
  for (const dx of [-0.2, 0.2]) maille(new THREE.CylinderGeometry(0.1, 0.12, 0.35, 12), m('#9a5b3c', 0.8), -w / 2 + 0.2 + dx, hm + 2.75, -0.4, g);
  // façade : fenêtres blanches, porte, linteaux
  const verre = new THREE.MeshStandardMaterial({ color: '#2d3d4f', roughness: 0.05, metalness: 0.7 });
  const fen = (fx, fy, fw, fh) => {
    maille(new THREE.BoxGeometry(fw + 0.16, fh + 0.16, 0.12), m('#f4f4f0', 0.5), fx, fy, d / 2 + 0.03, g);
    maille(new THREE.BoxGeometry(fw, fh, 0.12), verre, fx, fy, d / 2 + 0.05, g);
    maille(new THREE.BoxGeometry(0.05, fh, 0.14), m('#f4f4f0', 0.5), fx, fy, d / 2 + 0.06, g);
    maille(new THREE.BoxGeometry(fw + 0.3, 0.1, 0.25), m('#d9d3c6', 0.8), fx, fy - fh / 2 - 0.1, d / 2 + 0.1, g);   // appui
    maille(new THREE.BoxGeometry(fw + 0.3, 0.16, 0.06), m('#cfc7b6', 0.8), fx, fy + fh / 2 + 0.14, d / 2 + 0.03, g); // linteau
  };
  const sens = i % 2 ? 1 : -1;
  fen(sens * 1.1, 1.55, 1.7, 1.45); fen(sens * 1.1, 4.1, 1.5, 1.2); fen(-sens * 1.55, 4.1, 0.9, 1.2);
  maille(new THREE.BoxGeometry(1.05, 2.15, 0.1), m(PORTES[i % PORTES.length], 0.5), -sens * 1.55, 1.15, d / 2 + 0.04, g);
  maille(new THREE.BoxGeometry(1.25, 0.1, 0.35), m('#f4f4f0', 0.5), -sens * 1.55, 2.32, d / 2 + 0.12, g);
  maille(new THREE.BoxGeometry(0.06, 0.06, 0.06), m('#c9a227', 0.3, 0.8), -sens * 1.55 + 0.35, 1.1, d / 2 + 0.11, g);
  maille(new THREE.BoxGeometry(1.4, 0.15, 0.6), m('#bdb7ab', 0.9), -sens * 1.55, 0.07, d / 2 + 0.3, g);  // marche
  // muret + haie devant
  const mb = TX.brique.clone(); mb.needsUpdate = true; mb.repeat.set(2, 0.4);
  maille(new THREE.BoxGeometry(w - 1.6, 0.7, 0.3), new THREE.MeshStandardMaterial({ map: mb, roughness: 0.92 }), sens * 0.7, 0.35, d / 2 + 1.65, g);
  const haie = maille(rbox(w - 1.7, 0.6, 0.55, 0.2), m(i % 3 ? '#3f6b2f' : '#4c7a35', 1), sens * 0.7, 0.95, d / 2 + 1.35, g);
  maille(new THREE.BoxGeometry(w, 0.05, 1.9), m('#7a9a55', 1), 0, 0.01, d / 2 + 0.95, g);
  // poubelle à roulettes
  if (i % 2 === 0) maille(rbox(0.55, 1.05, 0.6, 0.05), m(['#2d2d2d', '#3c6e3a', '#2f4f8a'][i % 3], 0.6), -sens * 2.5, 0.53, d / 2 + 0.7, g);
}
function lampadaire(R, x, z, s) {
  const g = new THREE.Group(); g.position.set(x, 0, z); R.add(g);
  maille(new THREE.CylinderGeometry(0.07, 0.09, 6, 12), m('#5d6165', 0.5, 0.4), 0, 3, 0, g);
  const bras = maille(new THREE.BoxGeometry(0.08, 0.08, 1.1), m('#5d6165', 0.5, 0.4), 0, 5.95, -s * 0.5, g);
  maille(rbox(0.35, 0.12, 0.55, 0.04), m('#e8e8e0', 0.3), 0, 5.88, -s * 1.0, g);
}
function arbre(R, x, z) {
  const g = new THREE.Group(); g.position.set(x, 0, z); R.add(g);
  maille(new THREE.CylinderGeometry(0.14, 0.22, 3.2, 10), m('#5a4332', 1), 0, 1.6, 0, g);
  const f = m('#4f7d33', 1);
  for (let i = 0; i < 7; i++) { const r = 0.9 + rnd() * 0.6; maille(new THREE.IcosahedronGeometry(r, 1), f, (rnd() - 0.5) * 1.6, 3.6 + rnd() * 1.4, (rnd() - 0.5) * 1.6, g); }
}

// ======================================================================
// BULLE « vraie photo » + ligne vers la tête (dessinée en 2D par-dessus)
// ======================================================================
const _v = new THREE.Vector3();
export function teteEcran(h, camera) {
  h.userData.tete.getWorldPosition(_v); _v.y += 0.27 * h.userData.k;
  _v.project(camera); return { x: (_v.x + 1) / 2 * W, y: (1 - _v.y) / 2 * H, devant: _v.z < 1 };
}
export function bulle(cx, hx, hy, img, nom, app, ecart = 340) {
  if (app <= 0) return;
  const a = Math.min(1, app), s = 0.7 + 0.3 * a + 0.07 * Math.sin(a * Math.PI);
  const d = 240 * s, ring = 11 * s, MIN_Y = 330;
  let bx = hx + 90, by = hy - ecart;
  if (by < MIN_Y) { by = MIN_Y; const reste = ecart - (hy - MIN_Y); bx = hx + Math.max(90, Math.min(330, reste + 150)); if (bx > W - d / 2 - 30) bx = hx - Math.max(90, Math.min(330, reste + 150)); }
  bx = Math.max(d / 2 + 30, Math.min(W - d / 2 - 30, bx));
  const tx = hx, ty = hy - 18, ang = Math.atan2(ty - by, tx - bx);
  const sx = bx + Math.cos(ang) * (d / 2 + ring), sy = by + Math.sin(ang) * (d / 2 + ring);
  cx.save(); cx.globalAlpha = a; cx.lineCap = 'round';
  cx.strokeStyle = 'rgba(0,0,0,.45)'; cx.lineWidth = 12; cx.beginPath(); cx.moveTo(sx, sy); cx.lineTo(tx, ty); cx.stroke();
  cx.strokeStyle = '#fff'; cx.lineWidth = 6; cx.beginPath(); cx.moveTo(sx, sy); cx.lineTo(tx, ty); cx.stroke();
  cx.fillStyle = '#fff'; cx.beginPath(); cx.arc(tx, ty, 8, 0, 7); cx.fill();
  cx.fillStyle = 'rgba(0,0,0,.35)'; cx.beginPath(); cx.arc(bx, by + 6, d / 2 + ring + 3, 0, 7); cx.fill();
  cx.fillStyle = '#fff'; cx.beginPath(); cx.arc(bx, by, d / 2 + ring, 0, 7); cx.fill();
  if (img) { cx.save(); cx.beginPath(); cx.arc(bx, by, d / 2, 0, 7); cx.clip(); cx.drawImage(img, bx - d / 2, by - d / 2, d, d); cx.restore(); }
  if (nom) {
    cx.font = `900 ${Math.round(40 * s)}px Titre`; const tw = cx.measureText(nom).width, ly = by - d / 2 - ring - 62 * s;
    cx.fillStyle = '#e01e2b'; cx.beginPath(); cx.roundRect(bx - tw / 2 - 18, ly, tw + 36, 54 * s, 14); cx.fill();
    cx.fillStyle = '#fff'; cx.textBaseline = 'top'; cx.fillText(nom, bx - tw / 2, ly + 8 * s);
  }
  cx.restore();
}
