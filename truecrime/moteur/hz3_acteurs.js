// Histozy v3 (Le remplaçant) : distribution. Le héros (tête de heros.js, uniforme anglais), le remplaçant, M. Harris et la classe en uniforme.
import * as THREE from 'three';
import { RealHuman, Acteur, V, fbm, planter, brinDroit, boucle, poil, changer, garder, parPartie, grossir, teinte, lum, mix, ss, estPeau, accrocher } from './moody_acteurs.js';
import { maille, mat, rb, cyl } from './moody_decor.js';
import { Compose, meches } from './pead_acteurs.js';
import { garderPos, remodeler } from './boone_acteurs.js';
import { heros } from './heros.js';
const M = n => './jeu2/models/' + n + '.glb', PI = Math.PI;
const BLEU = [22, 31, 62], GRIS = [70, 72, 80], BORD = [118, 24, 40], OR = [214, 168, 60];
// blason de l'école brodé sur la poche
function blason(g, S, u, v, k) { g.save(); g.translate(u * S, v * S); g.scale(k * S / 100, -k * S / 100); g.beginPath(); g.moveTo(-40, -48); g.lineTo(40, -48); g.lineTo(40, 6); g.quadraticCurveTo(36, 38, 0, 54); g.quadraticCurveTo(-36, 38, -40, 6); g.closePath(); g.fillStyle = '#7a1a2c'; g.fill(); g.lineWidth = 6; g.strokeStyle = '#d8b04a'; g.stroke(); g.fillStyle = '#e2c066'; g.fillRect(-5, -42, 10, 86); g.fillRect(-36, -14, 72, 9); g.beginPath(); for (let i = 0; i < 10; i++) { const a = i / 10 * 2 * PI - PI / 2, r = i % 2 ? 5 : 12; g.lineTo(-20 + Math.cos(a) * r, -29 + Math.sin(a) * r); } g.fill(); g.fillRect(12, -36, 18, 13); g.fillRect(-26, 6, 14, 18); g.beginPath(); g.arc(20, 14, 8, 0, 7); g.fill(); g.restore(); }
const raies = (u, v) => { const f = (((u * 1.1 + v * 1.0) * 34) % 1 + 1) % 1; return f < 0.52 ? BORD : f < 0.60 ? OR : f < 0.92 ? BLEU : OR; };
// zones de la texture qui habillent les bras (d'après les os) : tout ce qui n'est ni poignet de chemise ni main devient manche de veste
function masqueBras(h) { const S = 512, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d', { willReadFrequently: true }); g.fillStyle = g.strokeStyle = '#fff'; g.lineWidth = 3; g.lineJoin = 'round';
  parPartie(h, 'body', (mt, m) => { const a = m.geometry.attributes, I = m.geometry.index, B = m.skeleton.bones.map(b => /UpperArm|Forearm|ForeTwist|Clavicle/.test(b.name)), ok = i => { let w = 0; for (let k = 0; k < 4; k++) if (B[a.skinIndex.getComponent(i, k)]) w += a.skinWeight.getComponent(i, k); return w > 0.55; }; const n = I ? I.count : a.position.count; for (let i = 0; i < n; i += 3) { const T = [0, 1, 2].map(k => I ? I.getX(i + k) : i + k); if (!T.every(ok)) continue; g.beginPath(); T.forEach(j => g.lineTo(a.uv.getX(j) * S, a.uv.getY(j) * S)); g.closePath(); g.fill(); g.stroke(); } });
  const d = g.getImageData(0, 0, S, S).data; return (u, v) => d[((v * S | 0) * S + (u * S | 0)) * 4] > 128; }
const manche = (l, u, v) => { const k = (0.66 + Math.min(l, 90) / 110) * (0.93 + 0.14 * fbm(u * 90, v * 90)); return [BLEU[0] * k, BLEU[1] * k, BLEU[2] * k]; };
// corps « lawyer » : veste, chemise, cravate, pantalon
export const costume = (o = {}) => (r, g, b, u, v) => {
  const a = Math.abs(u - 0.5), l = lum(r, g, b), n = 0.93 + 0.14 * fbm(u * 90, v * 90);
  if (estPeau(r, g, b) && v < 0.19 && a > 0.24) return o.peau ? o.peau(r, g, b) : null;
  if (v < 0.13 && a < 0.12) { if (l < 6) return; const c = o.cravate ? o.cravate(u, v) : [70, 22, 26], k = 0.7 + Math.min(0.6, l / 130); return [c[0] * k, c[1] * k, c[2] * k]; }
  if (l > 92) return teinte(o.chemise || [236, 238, 240], Math.min(l, 215), 200);
  if (v < 0.30 && a > 0.13 && a < 0.33 && !(v > 0.135 && a < 0.19)) return [l * 0.8, l * 0.8, l * 0.82];      // chaussures
  if (l < 5) return; const k = (0.62 + l / 95) * n, c = v > 0.562 && a > 0.2 ? (o.bas || GRIS) : (o.veste || BLEU); return [c[0] * k, c[1] * k, c[2] * k];
};
const tissu = (h, rough = 0.9) => parPartie(h, 'body', m => { m.roughness = rough; m.envMapIntensity = 0.45; });
async function corpsGarcon(taille, o = {}) { const h = await RealHuman.create(M('lawyer'), { heightM: taille, seed: o.seed || 1 }); changer(h, 'body', o.def || 2048, (() => { const f = costume({ cravate: raies, ...o }), M_ = o.veste ? null : masqueBras(h); return (r, g, b, u, v) => { if (M_ && lum(r, g, b) < 60 && M_(u, v)) return manche(lum(r, g, b), u, v); return f(r, g, b, u, v); }; })(), o.sansBlason ? null : (g, S) => blason(g, S, 0.572, 0.425, 0.030)); tissu(h); return h; }
const sansTete = c => { garder(c, 'head', () => false); garder(c, 'opacity', () => false); };
const cou = (t, bas = 0.045) => { const n = t.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)); garderPos(t, 'head', p => p.y > n.y - bas); };
const affine = (t, k = 0.86) => { const n = t.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)); remodeler(t, 'head', q => { if (q.y > n.y + 0.03) return false; const w = 1 - ss(n.y - 0.02, n.y + 0.03, q.y), f = 1 + (k - 1) * w; q.x = n.x + (q.x - n.x) * f; q.z = n.z + 0.008 + (q.z - n.z - 0.008) * f; return true; }); };

async function eleveHeros() {
  const [c, a] = await Promise.all([corpsGarcon(1.77, { seed: 3, peau: (r, g, b) => [Math.min(255, r * 1.06), g * 1.0, b * 1.02] }), heros({ dense: 1, barbe: 0.12 })]); const t = a.h;
  sansTete(c); garder(t, 'body', () => false); t.root.updateMatrixWorld(true); affine(t, 0.8); cou(t, 0.05); t.root.scale.setScalar(0.965);
  { const L = []; t.root.traverse(q => { if (q.isInstancedMesh && q.count > 4000 && q.count < 12000) L.push(q); }); for (const q of L) q.visible = false; }   // 17 ans : pas encore de barbe
  // le col du blouson de moto (posé par heros.js) disparaît
  for (const n of ['Bip01_Spine2', 'Bip01_Spine1', 'Bip01_Spine', 'Bip01_L_Clavicle', 'Bip01_R_Clavicle', 'Bip01_L_UpperArm', 'Bip01_R_UpperArm']) { const b = t.bones[n]; if (b) for (const q of [...b.children]) if (!q.isBone && !q.matrixAutoUpdate) q.visible = false; }
  return new Compose(c, t);
}
// le remplaçant : visage dur, cheveux ras et noirs, barbe de deux jours, costume anthracite, cravate noire
async function remplacant() {
  const [c, t] = await Promise.all([RealHuman.create(M('lawyer'), { heightM: 1.86, seed: 6 }), RealHuman.create(M('police'), { heightM: 1.86, seed: 6 })]);
  changer(c, 'body', 2048, costume({ veste: [50, 50, 54], bas: [46, 46, 50], chemise: [206, 212, 222], cravate: () => [22, 22, 27], peau: (r, g, b) => [r, g * 0.95, b * 0.94] })); tissu(c);
  sansTete(c); garder(t, 'body', () => false); for (const p of ['equp', 'pistol', 'opacity']) garder(t, p, () => false);
  garder(t, 'head', (u, v) => { const a = Math.abs(u - 0.5); if (u < 0.36 && v < 0.16) return true; if (u < 0.24 && v < 0.335 || u < 0.10 && v < 0.40) return true; return v > 0.30 + 0.45 * a; });
  changer(t, 'head', 1536, (r, g, b, u, v) => { if (u < 0.36 && v < 0.2) return; if (v < 0.3) return; const a = Math.abs(u - 0.5), l = lum(r, g, b); const gl = 0.16; let o = [(r * (1 - gl) + l * gl) * 0.97, (g * (1 - gl) + l * gl) * 0.95, (b * (1 - gl) + l * gl) * 0.97]; if (l < 78 && v > 0.55 && a > 0.12) return [l * 0.7 + 14, l * 0.62 + 11, l * 0.55 + 10];
    const barbe = ss(0.43, 0.5, v) * (1 - ss(0.60, 0.66, v)) * (1 - ss(0.17, 0.23, a)), n = fbm(u * 420, v * 420); { const lv = ss(0.75, 1.15, Math.hypot(a / 0.056, (v - 0.593) / 0.0135)); o = mix(o, [84, 72, 66], Math.min(0.62, barbe * 0.52 * (0.45 + n)) * lv); }
    const cerne = Math.max(0, 1 - Math.hypot((a - 0.072) / 0.045, (v - 0.672) / 0.02)); o = mix(o, [108, 66, 62], cerne * 0.42);
    const sil = Math.pow(Math.max(0, 1 - Math.abs(a - 0.06 - (0.64 - v) * 0.5) / 0.007), 2) * (v > 0.55 && v < 0.645 ? 0.4 : 0); return mix(o, [108, 64, 54], sil); });
  t.root.updateMatrixWorld(true); const e = t.headWorld(V(0, 0, 0)); affine(t, 0.92); cou(t, 0.05);
  const haut = V(e.x, e.y + 0.1, e.z - 0.09); planter(t, 15000, brinDroit(0.5, 3, 3), poil(0.5), (u, v) => { const a = Math.abs(u - 0.5); if (v < 0.56) return 0; if (Math.hypot((a - 0.25) / 0.055, (v - 0.645) / 0.085) < 1) return 0; const f = Math.hypot((u - 0.5) / 0.205, (v - 0.62) / 0.225); return f < 1 ? 0 : v < 0.62 ? 0.55 : 1; }, (p, N, r) => { const d = p.clone().sub(haut), top = p.y > e.y + 0.05; d.y = Math.min(d.y, 0) - 0.04; d.normalize(); if (top) d.add(V(0.55, 0, 0.1)); d.addScaledVector(N, -d.dot(N)).normalize().addScaledVector(N, top ? 0.5 : 0.18).add(V(r() - 0.5, r() - 0.5, r() - 0.5).multiplyScalar(0.25)); return { dir: d, len: (top ? 0.0075 : 0.004) + 0.003 * r(), ep: 0.00055, sort: 0.0003 }; }, ['#0e0b0a', '#2c2320']);
  const a = new Compose(c, t); return a;
}
// M. Harris : la cinquantaine, couronne de cheveux gris, moustache, gilet marron, manches de chemise
async function harris() {
  const h = await RealHuman.create(M('judge'), { heightM: 1.76, seed: 2 });
  changer(h, 'head', 1536, (r, g, b, u, v) => { const a = Math.abs(u - 0.5); if (v < 0.24) return; let o = [Math.min(255, r * 1.03), g * 0.98, b * 0.95]; const rides = v > 0.735 && v < 0.82 && a < 0.12 ? Math.pow(Math.abs(Math.sin((v + 0.004 * Math.sin(u * 60)) * 190)), 10) * 0.26 : 0; o = mix(o, [118, 72, 56], rides); const joue = Math.max(0, 1 - Math.hypot((a - 0.1) / 0.06, (v - 0.655) / 0.05)); o = mix(o, [206, 116, 98], joue * 0.25); const barbe = ss(0.4, 0.46, v) * (1 - ss(0.56, 0.63, v)) * (1 - ss(0.15, 0.22, a)); return mix(o, [160, 150, 144], barbe * 0.35 * (0.5 + fbm(u * 420, v * 420))); });
  changer(h, 'body', 2048, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5), n = 0.9 + 0.2 * fbm(u * 60, v * 60); if (v < 0.17 && a > 0.24 && r > g * 1.05) return; if (l < 4) return; if (v > 0.565 && a > 0.2) return teinte([92, 82, 70], l * n, 40);
    if ((v > 0.15 && v < 0.565 && a > 0.24) || (l > 74 && v > 0.1)) { const x = (u * 60) % 1, y = (v * 60) % 1, q = x < 0.12 || y < 0.12 ? [150, 170, 204] : [226, 230, 236]; return teinte(q, 92 + l * 0.5, 140); }
    if (v > 0.14) { const m = 0.86 + 0.28 * Math.abs(Math.sin(u * 420)) * (0.7 + 0.3 * Math.sin(v * 700)); return teinte([84, 52, 36], (22 + l) * n * m, 74); } });
  grossir(h, 1.6, 0.5, 3.6); tissu(h, 0.92);
  const e = h.headWorld(V(0, 0, 0)), cy = e.y, g3 = brinDroit();
  planter(h, 15000, g3, poil(0.5), (u, v, p) => { const a = Math.abs(u - 0.5), f = Math.hypot((u - 0.5) / 0.235, (v - 0.55) / 0.31); if (v < 0.5 || f < 1) return 0; if (Math.hypot((a - 0.255) / 0.05, (v - 0.635) / 0.085) < 1) return 0; if (p.y < cy - 0.055 || (p.z > e.z - 0.045 && p.y < cy + 0.02)) return 0; return ss(1, 1.08, f) * (p.y > cy + 0.085 ? 0.85 : 1); }, (p, N, r) => { const d = V(N.x * 0.2, -0.8, -0.55); d.lerp(V(p.x * 2.2, 0, -1), ss(cy + 0.05, cy + 0.1, p.y)); d.addScaledVector(N, -d.dot(N) + 0.2).add(V(r() - 0.5, r() - 0.5, r() - 0.5).multiplyScalar(0.4)); return { dir: d, len: 0.02 + 0.014 * r(), ep: 0.0006 }; }, ['#7c7872', '#d6d2ca']);
  planter(h, 2600, g3, poil(0.55), (u, v) => { const a = Math.abs(u - 0.5); return v > 0.609 - a * 0.42 && v < 0.6375 - a * 0.5 && a < 0.064 ? 1 : 0; }, (p, N, r) => ({ dir: V((p.x - e.x) * 26 + (r() - 0.5) * 0.4, -1, 0.25).addScaledVector(N, 0.5), len: 0.0085 + 0.0045 * r(), ep: 0.0006 }), ['#8a857e', '#dcd8d0']);
  planter(h, 520, g3, poil(0.6), (u, v) => { const a = Math.abs(u - 0.5); return a > 0.03 && a < 0.115 && Math.abs(v - (0.752 - Math.abs(a - 0.075) * 0.16)) < 0.008 ? 1 : 0; }, (p, N, r) => ({ dir: V(Math.sign(p.x - e.x), 0.15 + r() * 0.3, 0.2).addScaledVector(N, 0.25), len: 0.0045 + 0.002 * r(), ep: 0.0004 }), ['#77726b', '#b9b4aa']);
  return new Acteur(h);
}
// ---------- la classe : 9 types d'élèves, réutilisés (textures partagées) avec d'autres tailles et d'autres places ----------
const copier = (src, n) => { n.meshes.forEach((m, i) => { m.geometry = src.meshes[i].geometry; m.material = src.meshes[i].material; m.visible = src.meshes[i].visible; }); return n; };
const brun = [58, 40, 28]; export const TYPES = {
  A: { corps: 'lawyer', tete: 'kid', ht: 1.78, ts: 0.94, col: null },
  B: { corps: 'lawyer', tete: 'kid', ht: 1.78, ts: 0.95, col: [168, 136, 92] },
  C: { corps: 'lawyer', tete: 'plaintiff', ht: 1.78, ts: 0.955, peau: (r, g, b) => [r * 0.52, g * 0.42, b * 0.38] },
  D: { corps: 'lawyer', tete: 'g_Male_Adult_09', ht: 1.76, ts: 0.955, mec: [34, 28, 26] },
  E: { corps: 'lawyer', tete: 'g_Male_Adult_01', ht: 1.78, ts: 0.955, mec: [96, 66, 42] },
  F: { corps: 'lawyer', tete: 'g_Male_Adult_04', ht: 1.78, ts: 0.955, mec: [38, 30, 26], peau: (r, g, b) => [r * 0.72, g * 0.62, b * 0.56] },
  G: { fille: 1, tete: 'g_Female_Adult_08', ts: 0.97, mec: [104, 70, 44] },
  H: { fille: 1, tete: null, mec: [46, 34, 30] },
  I: { fille: 1, tete: 'g_Female_Adult_08', ts: 0.97, col: [196, 150, 88], mec: [206, 160, 98] },
  K: { fille: 1, tete: 'g_Female_Adult_08', ts: 0.97, col: [150, 74, 38], mec: [160, 82, 44] } };
const cravate3D = c => { // petite cravate rayée, portée desserrée
  c.root.updateMatrixWorld(true); const n = c.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)), G = new THREE.Group(), cv = document.createElement('canvas'); cv.width = 64; cv.height = 256; const g = cv.getContext('2d'); for (let y = 0; y < 256; y++) for (let x = 0; x < 64; x += 2) { const c = raies(x / 640, y / 560); g.fillStyle = `rgb(${c})`; g.fillRect(x, y, 2, 1); } const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.7, side: THREE.DoubleSide });
  const s = new THREE.Shape(); s.moveTo(-0.012, 0); s.lineTo(0.012, 0); s.lineTo(0.026, -0.21); s.lineTo(0, -0.24); s.lineTo(-0.026, -0.21); s.closePath(); const ge = new THREE.ExtrudeGeometry(s, { depth: 0.004, bevelEnabled: true, bevelSize: 0.001, bevelThickness: 0.001, bevelSegments: 1 }), U = ge.attributes.uv; for (let i = 0; i < U.count; i++) U.setXY(i, U.getX(i) * 16 + 0.5, U.getY(i) * 4 + 1); G.add(new THREE.Mesh(ge, m)); const k = new THREE.Mesh(rb(0.03, 0.028, 0.018, 0.007), m); k.position.set(0, 0.008, 0.002); G.add(k); G.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); G.position.copy(n).add(V(0, -0.088, 0.128)); G.rotation.x = -0.20; accrocher(c, G, 'Bip01_Spine2'); return G; };
const MOD = {};
async function modele(k) { // premier exemplaire peint
  const T = TYPES[k]; let c, t = null;
  if (T.fille) { c = await RealHuman.create(M('g_Female_Adult_05'), { heightM: 1.66 });
    const Mb = masqueBras(c); changer(c, 'body', 1024, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5); if (Mb(u, v) && (r > b * 1.12 || l < 60)) return manche(34, u, v); const n = 0.92 + 0.16 * fbm(u * 80, v * 80); if (v < 0.45 && a > 0.19) { if (l < 4) return; const q = (0.6 + l / 200) * n; return [44 * q, 46 * q, 54 * q]; } if (v > 0.68 && a > 0.2) return; if (b > r * 1.02 && l > 60) return teinte([238, 240, 243], l + 40, 190); if (v > 0.2) { const q = (0.62 + l / 420) * n; return [BLEU[0] * q * 1.15, BLEU[1] * q * 1.15, BLEU[2] * q * 1.15]; } }, (g, S) => blason(g, S, 0.565, 0.425, 0.034)); tissu(c);
    if (!T.tete) { if (T.mec) meches(c, T.mec); } } else c = await corpsGarcon(T.ht, { peau: T.peau, def: 1024 });
  if (T.tete) { t = await RealHuman.create(M(T.tete), { heightM: T.fille ? 1.66 : 1.78 }); sansTete(c); garder(t, 'body', () => false); t.root.updateMatrixWorld(true);
    if (T.col) changer(t, 'head', 1024, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5); if (T.fille) { if (u < 0.31 && v < 0.15 && u > 0.2) return; if (u < 0.2 && v < 0.38 && r > b * 1.6) return; const cheveu = (l < 88 && r < 130 && !(a < 0.16 && v > 0.55 && v < 0.78) && !(estPeau(r, g, b))) ; if (cheveu) return teinte(T.col, l + 16, 74); return; } if (v < 0.24) return; if (l < 100 && v > 0.5 && (a > 0.13 || v > 0.79)) return teinte(T.col, l + 14, 78); if (a > 0.03 && a < 0.12 && Math.abs(v - 0.745) < 0.02 && l < 120) return teinte(T.col, l, 100); });
    if (T.mec) meches(t, T.mec); if (!T.fille) { affine(t, T.tete === 'kid' ? 0.72 : 0.8); cou(t, 0.05); } else cou(t, 0.075); }
  return { T, c, t };
}
export async function eleve(k, taille, seed) {
  MOD[k] = MOD[k] || modele(k); const m = await MOD[k], T = m.T; const c = copier(m.c, await RealHuman.create(M(T.fille ? 'g_Female_Adult_05' : 'lawyer'), { heightM: T.fille ? 1.66 : T.ht, seed })); const crav = T.fille ? cravate3D(c) : null; let a;
  if (m.t) { const t = copier(m.t, await RealHuman.create(M(T.tete), { heightM: T.fille ? 1.66 : 1.78, seed })); t.root.scale.setScalar(T.ts); a = new Compose(c, t); } else a = new Acteur(c);
  if (k === 'F') { const t = a.t; for (const q of t.meshes) if (/opacity/.test(q.material.name)) q.visible = false; t.root.scale.setScalar(1); t.root.updateMatrixWorld(true); const e = t.headWorld(V(0, 0, 0)); planter(t, 2600, boucle(1.7, 0.42, 0.06, 9), poil(0.6), (u, v, p) => { const f = Math.hypot((u - 0.5) / 0.215, (v - 0.58) / 0.27); if (v < 0.52 || f < 1 || p.y < e.y - 0.03) return 0; if (p.z > e.z - 0.03 && p.y < e.y + 0.05) return 0; return 1; }, (p, N, r) => ({ dir: N.clone().multiplyScalar(0.9).add(V(r() - 0.5, r() - 0.3, r() - 0.5).multiplyScalar(0.9)), len: 0.026 + 0.014 * r(), ep: 0.013, sort: -0.002 }), ['#0d0a09', '#2a211d']); t.root.scale.setScalar(T.ts); }
  if (k === 'C') { const t = a.t; t.root.scale.setScalar(1); t.root.updateMatrixWorld(true); planter(t, 3000, boucle(1.2, 0.5, 0.09, 6), poil(0.7), (u, v) => { const f = Math.hypot((u - 0.5) / 0.215, (v - 0.60) / 0.245), a = Math.abs(u - 0.5); if (v < 0.55 || f < 1 || Math.hypot((a - 0.255) / 0.055, (v - 0.635) / 0.085) < 1) return 0; return 1; }, (p, N, r) => ({ dir: N.clone().add(V(r() - 0.5, r() - 0.5, r() - 0.5)), len: 0.007 + 0.003 * r(), ep: 0.006, sort: -0.001 }), ['#0a0807', '#1d1714']); t.root.scale.setScalar(T.ts); }
  a.type = k; a.taille = taille; a.cravate = crav; a.root.scale.setScalar(taille / (T.fille ? 1.66 : T.ht)); return a;
}
export async function troupe(scene, places) {
  await RealHuman.loadClips(['idle', 'walk2', 'slowwalk', 'run2', 'run'], './jeu2/mocap/');
  const [h, s, m, ...E] = await Promise.all([eleveHeros(), remplacant(), harris(), ...places.map((p, i) => eleve(p.type, p.taille, i * 1.7 + 1))]);
  for (const a of [h, s, m, ...E]) { scene.add(a.root); a.visible = false; } return { heros: h, sup: s, harris: m, classe: E };
}
export { masqueBras, eleveHeros, corpsGarcon, sansTete, affine, cou, blason, tissu };
