// True crime v7 (Sarah Boone) : distribution. Corps Rocketbox (MIT) repeints d'après les vraies photos.
import * as THREE from 'three';
import { RealHuman, Acteur, V, fbm, planter, brinDroit, poil, changer, garder, parPartie, grossir, teinte, lum, mix, ss, estPeau, accrocher } from './moody_acteurs.js';
import { Compose, meches } from './pead_acteurs.js';
import { mat, maille, rb } from './moody_decor.js';
const M = n => './jeu2/models/' + n + '.glb', PI = Math.PI;
const PEAU_J = [176, 122, 88];

// enlève des triangles selon leur position (corps au repos)
function garderPos(h, partie, test) {
  h.root.updateMatrixWorld(true); const q = V(0, 0, 0);
  for (const m of h.meshes) { if (!(Array.isArray(m.material) ? m.material[0] : m.material).name.includes(partie)) continue;
    const g = m.geometry = m.geometry.clone(), I = g.index.array, k = [], P = new Map(); const pos = i => { if (!P.has(i)) { m.getVertexPosition(i, q); P.set(i, q.clone().applyMatrix4(m.matrixWorld)); } return P.get(i); };
    for (let i = 0; i < I.length; i += 3) { const c = pos(I[i]).clone().add(pos(I[i + 1])).add(pos(I[i + 2])).multiplyScalar(1 / 3); if (test(c)) k.push(I[i], I[i + 1], I[i + 2]); } g.setIndex(k); if (!k.length) m.visible = false; }
}
// remodèle les sommets de la tête : f(point monde) modifie le point
function remodeler(h, partie, f) {
  h.root.updateMatrixWorld(true); const vu = new Map();
  for (const m of h.meshes) { if (!(Array.isArray(m.material) ? m.material[0] : m.material).name.includes(partie)) continue; const a = m.geometry.attributes.position; if (!vu.has(a)) { const p = a.clone(), q = V(0, 0, 0), inv = m.matrixWorld.clone().invert(); for (let i = 0; i < a.count; i++) { m.getVertexPosition(i, q); q.applyMatrix4(m.matrixWorld); if (f(q)) { q.applyMatrix4(inv); p.setXYZ(i, q.x, q.y, q.z); } } vu.set(a, p); }
    m.geometry = m.geometry.clone(); m.geometry.setAttribute('position', vu.get(a)); }
}

// milieu réel du visage (l'os de la tête n'est pas exactement au centre)
function centre(h) { const e = h.headWorld(V(0, 0, 0)), q = V(0, 0, 0); h.root.updateMatrixWorld(true); let a = 9, b = -9; for (const m of h.meshes) { if (!(Array.isArray(m.material) ? m.material[0] : m.material).name.includes('head')) continue; const p = m.geometry.attributes.position; for (const i of new Set(m.geometry.index.array)) { m.getVertexPosition(i, q); q.applyMatrix4(m.matrixWorld); if (Math.abs(q.y - e.y + 0.035) < 0.02 && q.z > e.z - 0.045) { a = Math.min(a, q.x); b = Math.max(b, q.x); } } } console.log('centre', e.x.toFixed(4), ((a + b) / 2).toFixed(4), a.toFixed(3), b.toFixed(3)); e.x = (a + b) / 2; return e; }

// Jorge Torres : peau brune, cheveux noirs très courts, moustache fine et bouc, t-shirt blanc, jean
async function jorge() {
  const [c, t] = await Promise.all([RealHuman.create(M('g_Male_Adult_09'), { heightM: 1.76, seed: 3 }), RealHuman.create(M('g_Male_Adult_04'), { heightM: 1.76, seed: 3 })]);
  changer(c, 'body', 2048, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5), n = 0.93 + 0.12 * fbm(u * 60, v * 60);
    if ((a < 0.2 && v > 0.1) || (a > 0.2 && v > 0.415 && v < 0.565)) { const pli = 0.8 + 0.2 * Math.min(1, l / 44), cote = 0.985 + 0.015 * Math.sin(u * 2048 * 0.9); const q = a < 0.12 && v > 0.32 && v < 0.47 ? 0.97 : pli; return [228 * n * q * cote, 227 * n * q * cote, 221 * n * q * cote]; }
    if (a > 0.2 && v < 0.42 && r > b * 1.12 && l > 40 && !(a < 0.28 && v < 0.3 && l < 120) || (u > 0.09 && u < 0.13 && v > 0.16 && v < 0.27)) return teinte(PEAU_J, Math.max(l, 120) * n, 178);
    if (v >= 0.565) return [r * 0.55, g * 0.6, b * 0.7]; });
  garder(c, 'head', () => false); garder(c, 'opacity', () => false); garder(t, 'body', () => false); garder(t, 'opacity', () => false);
  return { c, t, e: centre(t) };
}
async function finirJorge({ c, t, e }) {
  const ctr = V(e.x, e.y + 0.028, e.z - 0.088);
  // coupe afro aplatie : crâne normal, cheveux ras
  remodeler(t, 'head', q => { if (q.y < e.y - 0.06) return false; const d = q.clone().sub(ctr), r = d.length(), visage = q.z > e.z - 0.045 && q.y < e.y + 0.062 && Math.abs(q.x - e.x) < 0.071; if (visage) return false; const w = d.clone().normalize(), R = 1 / Math.sqrt((w.x / 0.0795) ** 2 + (w.y / 0.094) ** 2 + (w.z / 0.104) ** 2); if (r <= R) return false; if (Math.abs(q.x - e.x) < 0.096 && Math.abs(q.x - e.x) > 0.06 && q.y < e.y + 0.012 && q.z > e.z - 0.125 && q.z < e.z - 0.04) return false; q.copy(ctr).addScaledVector(w, R + (r - R) * 0.03); return true; });
  changer(t, 'head', 1536, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5); if (a < 0.2 && v > 0.42 && v < 0.75 && l < 70) return [r * 0.8, g * 0.78, b * 0.78]; if (a > 0.055 && a < 0.21 && v > 0.33 && v < 0.65) { const k = ss(0.055, 0.085, a) * ss(0.33, 0.42, v) * (1 - ss(0.58, 0.65, v)) * (1 - ss(0.17, 0.21, a)); return mix([r * 1.04, g, b], teinte([188, 126, 90], 150 * (0.94 + 0.1 * fbm(u * 60, v * 60)), 150), k * 0.72); } if (l < 60 && (v > 0.7 || a > 0.2)) return [30, 23, 20]; return [Math.min(255, r * 1.06), g * 1.0, b * 0.99]; });
  planter(t, 26000, brinDroit(0.2, 3, 2), poil(0.55), (u, v, p) => { const f = p.z > e.z - 0.03; if (p.y < e.y - 0.05) return 0; if (f && p.y < e.y + 0.062) return 0; if (Math.abs(p.x - e.x) > 0.066 && p.y < e.y + 0.03 && p.z > e.z - 0.13 && p.z < e.z - 0.045) return 0; return p.y > e.y + 0.03 || p.z < e.z - 0.1 ? 1 : 0.6; }, (p, N, r) => ({ dir: N.clone().add(V((r() - 0.5) * 0.9, -0.3 + (r() - 0.5) * 0.6, 0.35)), len: 0.0055 + 0.004 * r(), ep: 0.0005 }), ['#0c0908', '#241b17']);
  planter(t, 3000, brinDroit(), poil(0.6), (u, v) => { const a = Math.abs(u - 0.5); return (Math.abs(v - 0.62) < 0.011 && a < 0.066 && a > 0.004) || (v > 0.475 && v < 0.572 && a < 0.05) ? 1 : 0; }, (p, N, r) => ({ dir: V((p.x - e.x) * 12, -1, 0.25).addScaledVector(N, 0.4), len: 0.0045 + 0.003 * r(), ep: 0.00036 }), ['#120d0b', '#2b201a']);
  { const n = t.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)); remodeler(t, 'head', q => { if (q.y > n.y + 0.01) return false; const k = 1 - ss(n.y - 0.05, n.y + 0.01, q.y); q.x = n.x + (q.x - n.x) * (1 + 0.2 * k); q.z = n.z + 0.01 + (q.z - n.z - 0.01) * (1 + 0.17 * k); return true; }); }
  return new Compose(c, t);
}

// carré raie au milieu : des milliers de mèches plates qui suivent le crâne puis tombent jusqu'à la mâchoire
function carre(e, opt = {}) {
  let gr = 77; const rnd = () => { gr = (gr * 16807) % 2147483647; return gr / 2147483647; };
  const C = V(e.x, e.y + 0.024, e.z - 0.088), P = [], N = [], K = [], I = [], coul = (opt.coul || [[62, 43, 28], [92, 66, 44], [120, 90, 60], [158, 124, 84]]).map(c => new THREE.Color().setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace)), c = new THREE.Color();
  const brin = (couche, n) => { for (let k = 0; k < n; k++) {
    const f0 = 0.64, ph = PI / 2 + f0 + rnd() * (2 * PI - 2 * f0), av = Math.max(0, Math.sin(ph)), dos = Math.max(0, -Math.sin(ph)), s = Math.cos(ph) >= 0 ? 1 : -1, r = couche + rnd() * 0.006 + 0.004 * fbm(ph * 5, 3);
    const a = 0.0815 + r, b = 0.093 + r, cc = 0.104 + r, rz = (rnd() - 0.42) * 0.10 * (1 - dos), bas = e.y - 0.098 - (opt.long || 0) - 0.018 * dos + 0.03 * (fbm(ph * 7, couche * 300) - 0.5) + (rnd() - 0.5) * 0.02, pts = [], M = 13, tm = 1.62;
    for (let i = 0; i <= M; i++) { const u = i / M, th = Math.min(1, u / 0.55) * tm, q = V(Math.cos(ph) * Math.sin(th) * a + s * 0.0015, Math.cos(th) * b, Math.sin(ph) * Math.sin(th) * cc + rz * (1 - Math.sin(th))); if (u > 0.55) { const w = (u - 0.55) / 0.45, y0 = q.y, y1 = bas - C.y; q.y = y0 + (y1 - y0) * w; const rentre = 1 + 0.06 * Math.sin(w * 2.2) - 0.2 * w * w; q.x *= rentre; q.z = q.z * (1 + 0.03 * w - 0.10 * w * w * dos) + 0.012 * w * av; } q.x += 0.003 * Math.sin(u * 7 + ph * 20); q.add(C); pts.push(q); }
    const l = (0.0011 + 0.0015 * rnd()) * (opt.fin || 1), m = Math.floor(rnd() * 3.35), base = P.length / 3; c.copy(coul[Math.min(3, m)]).lerp(coul[1], 0.35).multiplyScalar(0.75 + 0.45 * rnd());
    for (let i = 0; i <= M; i++) { const t = pts[Math.min(M, i + 1)].clone().sub(pts[Math.max(0, i - 1)]).normalize(), o = pts[i].clone().sub(C).setY(Math.max(0, pts[i].y - C.y)).normalize(), w = t.clone().cross(o).normalize(), nn = w.clone().cross(t).normalize(), L = l * (i === M ? 0.25 : 1), f = 0.72 + 0.28 * Math.min(1, i / M * 3); if (nn.dot(o) < 0) nn.negate(); for (const g of [-1, 1]) { const p = pts[i].clone().addScaledVector(w, g * L), n2 = nn.clone().addScaledVector(w, g * 0.55).normalize(); P.push(p.x, p.y, p.z); N.push(n2.x, n2.y, n2.z); K.push(c.r * f, c.g * f, c.b * f); } if (i < M) { const j = base + i * 2; I.push(j, j + 1, j + 2, j + 1, j + 3, j + 2); } } } };
  // frange : mèches balayées de la raie vers les deux tempes
  const frange = n => { for (let k = 0; k < n; k++) { const s = rnd() < 0.68 ? -1 : 1, t0 = 0.05 + 1.06 * Math.pow(rnd(), 0.8), r = 0.015 + rnd() * 0.011, a = 0.0815 + r * 0.8, b = 0.093 + r, cc = 0.104 + r, d0 = V(0.24 + 0.05 * rnd(), Math.cos(t0), Math.sin(t0)).normalize(), ph = 0.66 + 0.5 * rnd() + (1.1 - t0) * 0.9, d1 = V(s * Math.sin(ph) * 0.998, 0.10 + 0.05 * rnd(), Math.cos(ph) * 0.998).normalize(), bas = e.y - 0.098 - (opt.long || 0) + (rnd() - 0.5) * 0.02, pts = [], M = 13; for (let i = 0; i <= M; i++) { const u = i / M, w = Math.min(1, u / 0.5), d = d0.clone().lerp(d1, w).normalize(), q = V(d.x * a, d.y * b, d.z * cc); if (u > 0.5) { const g = (u - 0.5) / 0.5; q.y += (bas - C.y - q.y) * g; q.x *= 1 + 0.06 * Math.sin(g * 2.2) - 0.2 * g * g; q.z += 0.012 * g; } pts.push(q.add(C)); }
    const l = (0.0011 + 0.0015 * rnd()) * (opt.fin || 1), base = P.length / 3; c.copy(coul[Math.min(3, Math.floor(rnd() * 3.35))]).lerp(coul[1], 0.35).multiplyScalar(0.8 + 0.4 * rnd());
    for (let i = 0; i <= M; i++) { const t = pts[Math.min(M, i + 1)].clone().sub(pts[Math.max(0, i - 1)]).normalize(), o = pts[i].clone().sub(C).setY(Math.max(0, pts[i].y - C.y)).normalize(), w = t.clone().cross(o).normalize(), nn = w.clone().cross(t).normalize(), L = l * (i === M ? 0.25 : 1), f = 0.72 + 0.28 * Math.min(1, i / M * 3); if (nn.dot(o) < 0) nn.negate(); for (const g of [-1, 1]) { const p = pts[i].clone().addScaledVector(w, g * L), n2 = nn.clone().addScaledVector(w, g * 0.55).normalize(); P.push(p.x, p.y, p.z); N.push(n2.x, n2.y, n2.z); K.push(c.r * f, c.g * f, c.b * f); } if (i < M) { const j = base + i * 2; I.push(j, j + 1, j + 2, j + 1, j + 3, j + 2); } } } };
  if (opt.frange) frange(opt.frange);
  { const k = opt.dense || 1; brin(0.0, 2600 * k); brin(0.006, 2600 * k); brin(0.0115, 2200 * k); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); g.setIndex(I);
  const o = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.46, side: THREE.DoubleSide })); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; return o;
}

// Sarah Boone : carré châtain clair raie au milieu, t-shirt gris chiné et jean (nuit), tenue bleu marine (tribunal)
async function sarah(tenue) {
  const h = await RealHuman.create(M('g_Female_Adult_08'), { heightM: 1.68, seed: 4 }), e0 = centre(h), marine = tenue === 'marine', noire = tenue === 'noire';
  changer(h, 'body', 2048, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5), n = 0.88 + 0.24 * fbm(u * 70, v * 70);
    if (estPeau(r, g, b) || (r > 135 && r > b * 1.22 && r > g * 1.08)) return [r * 1.02, g * 0.97, b * 0.97];
    const haut = a < 0.17 && v > 0.2, jean = a > 0.165 && v < 0.42; if (noire) { const k = (0.55 + Math.min(0.7, l / 190)) * n; return haut ? [21 * k, 21 * k, 24 * k] : jean ? [20 * k, 19 * k, 22 * k] : [16, 16, 18]; } if (haut) { const pr = a < 0.075 && v > 0.37 && v < 0.53, q = pr ? 0.96 : 0.66 + 0.34 * Math.min(1.15, l / 158), f = 0.95 + 0.1 * fbm(u * 420, v * 420); return marine ? [25 * q * n, 33 * q * n, 62 * q * n] : [156 * q * n * f, 157 * q * n * f, 161 * q * n * f]; }
    if (jean) { if (marine) { const k = (0.6 + Math.min(0.8, l / 180)) * n; return [24 * k, 32 * k, 60 * k]; } if (l > 118) return [70 * n, 84 * n, 104 * n]; return [r * 0.72, g * 0.78, b * 0.86]; } return marine && v < 0.2 ? [30, 30, 32] : null; });
  if (marine) parPartie(h, 'body', m => { m.normalScale && m.normalScale.set(0.7, 0.7); m.roughness = 0.92; });
  // visage : plus de maquillage noir, peau claire et rosée
  changer(h, 'head', 1536, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5); if (u < 0.33 && v < 0.2) return; const oeil = Math.hypot((a - 0.078) / 0.05, (v - 0.697) / 0.028);
    if (a < 0.17 && v > 0.42 && v < 0.79 && l > 95) { const n = fbm(u * 26, v * 26), rose = Math.max(0, 1 - Math.hypot((a - 0.1) / 0.06, (v - 0.62) / 0.05)); return mix([r * 1.01, g * 0.965, b * 0.95], [206, 140, 124], 0.12 * n + 0.22 * rose); }
    if (oeil < 1.6 && l < 95 && oeil > 0.62) return mix([r, g, b], [176, 128, 108], 0.72 * ss(0.6, 0.95, oeil));
    if (l < 100 && !(a < 0.15 && v > 0.45 && v < 0.77)) { const m = fbm(u * 150, v * 9); if (noire) { const f = fbm(u * 520, v * 20) * 0.6 + fbm((u + v * 0.6) * 900, v * 30) * 0.4; return mix([158, 118, 70], [226, 190, 134], ss(0.25, 0.75, f)).map(x => x * (0.84 + l / 600)); } return mix([84, 60, 40], [138, 106, 72], m).map(x => x * (0.42 + l / 170)); } });
  garder(h, 'opacity', () => false);
  // la longue chevelure du modèle : le bas du dos devient du t-shirt, le reste est remplacé par un carré
  { h.root.updateMatrixWorld(true); const src = h.meshes.find(m => (Array.isArray(m.material) ? m.material[0] : m.material).name.includes('head')), g = src.geometry, I = g.index.array, q = V(0, 0, 0), P = new Map(), pos = i => { if (!P.has(i)) P.set(i, src.getVertexPosition(i, q).applyMatrix4(src.matrixWorld).clone()); return P.get(i); }, inv = src.matrixWorld.clone().invert(), T = [[], []];
    for (let i = 0; i < I.length; i += 3) { const p = pos(I[i]).clone().add(pos(I[i + 1])).add(pos(I[i + 2])).multiplyScalar(1 / 3); if (p.z < e0.z - 0.1 && p.y < e0.y - 0.02 && p.y > e0.y - 0.5) T[p.y < e0.y - 0.155 ? 0 : 1].push(I[i], I[i + 1], I[i + 2]); }
    const a = g.attributes.position.clone(); for (const [i, p] of P) { const w = p.clone(); w.z += 0.018 + 0.03 * ss(e0.y - 0.16, e0.y - 0.08, w.y); if (w.y > e0.y - 0.155) w.x = e0.x + (w.x - e0.x) * 0.62; w.applyMatrix4(inv); a.setXYZ(i, w.x, w.y, w.z); }
    T.forEach((k, j) => { if (!k.length) return; const d = src.clone(); d.geometry = g.clone(); d.geometry.setIndex(k); d.geometry.setAttribute('position', a); d.material = new THREE.MeshStandardMaterial({ color: j ? '#d9a88c' : noire ? '#17171a' : marine ? '#1a2342' : '#8f9095', roughness: 0.95, side: THREE.DoubleSide }); d.bind(src.skeleton, src.bindMatrix); src.parent.add(d); }); }
  garderPos(h, 'head', p => { const dx = Math.abs(p.x - e0.x); if (p.y < e0.y - 0.2 && p.z < e0.z - 0.1) return false; if (p.y < e0.y - 0.03 && p.z < e0.z - 0.135) return false; if (p.y < e0.y - 0.015 && p.y > e0.y - 0.3 && dx > 0.064) return dx < 0.2 && p.y < e0.y - 0.15 && p.z > e0.z - 0.1; return true; });
  return { h, e: e0, marine };
}
async function finirSarah({ h, e, marine }, coiffure) {
  grossir(h, 1.9, 0.9, 1.3);
  accrocher(h, carre(e, coiffure));
  if (marine) { const G = new THREE.Group(), p = h.bones.Bip01_Spine2.getWorldPosition(V(0, 0, 0)); maille(rb(0.062, 0.042, 0.003, 0.002), mat('#e8d9c4', 0.35), 0, 0, 0, G); maille(rb(0.06, 0.008, 0.0034, 0.001), mat('#d0672a', 0.4), 0, 0.016, 0.0004, G); maille(rb(0.017, 0.022, 0.0036, 0.001), mat('#6d5140', 0.5), -0.018, -0.006, 0.0004, G); for (let i = 0; i < 3; i++) maille(rb(0.026, 0.0022, 0.0036, 0.0005), mat('#333', 0.5), 0.011, 0.004 - i * 0.007, 0.0004, G); G.position.copy(p).add(V(0.075, -0.02, 0.125)); G.rotation.set(-0.12, 0.22, -0.06); accrocher(h, G, 'Bip01_Spine2'); h.badge = G; }
  return new Acteur(h);
}
async function adjoint(i) { // shérif adjoint du comté d'Orange : uniforme vert foncé, étoile dorée
  const h = await RealHuman.create(M('police'), { heightM: 1.83 - i * 0.05, seed: 6 + i });
  changer(h, 'body', 1536, (r, g, b, u, v) => { const l = lum(r, g, b); if (estPeau(r, g, b)) return i ? [r * 0.66, g * 0.56, b * 0.5] : null; if (v > 0.82 && v < 0.9 && Math.abs(u - 0.5) < 0.08) return [22, 24, 24]; const n = 0.9 + 0.2 * fbm(u * 50, v * 50); if (l > 95 && v < 0.24) return [20, 40, 32]; return [(l * 0.4 + 14) * n, (l * 0.62 + 31) * n, (l * 0.5 + 24) * n]; });
  changer(h, 'head', 1024, (r, g, b, u, v) => { if (v < 0.33) { const l = lum(r, g, b); if (u < 0.37 && v < 0.33 && l > 34) return; if (l > 80) return u > 0.37 && v > 0.045 && v < 0.105 ? [16, 34, 27] : null; return [l * 0.4 + 9, l * 0.55 + 20, l * 0.46 + 15]; } if (i && r > 60 && r > b * 1.1) return [r * 0.62, g * 0.52, b * 0.46]; });
  const p = h.bones.Bip01_Spine2.getWorldPosition(V(0, 0, 0)), s = new THREE.Shape(); for (let k = 0; k < 10; k++) { const a = k / 10 * 2 * PI + PI / 2, q = k % 2 ? 0.0135 : 0.031; s[k ? 'lineTo' : 'moveTo'](Math.cos(a) * q, Math.sin(a) * q); } const et = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.003, bevelEnabled: true, bevelSize: 0.0015, bevelThickness: 0.0015 }), mat('#e2b13c', 0.28, 0.9)); et.castShadow = true; et.position.copy(p).add(V(0.09, 0.0, 0.17)); et.rotation.set(-0.2, 0.25, 0); accrocher(h, et, 'Bip01_Spine2'); h.etoile = et; return new Acteur(h);
}
async function detective() { // enquêteur en civil : veste sombre, chemise blanche
  const h = await RealHuman.create(M('plaintiff'), { heightM: 1.8, seed: 9 });
  changer(h, 'body', 1536, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5); if (v < 0.17 && a > 0.3) return; const pant = v > 0.56 && a > 0.21, k = 0.62 + Math.min(0.5, l / 260), n = 0.92 + 0.16 * fbm(u * 60, v * 60); if (pant) return [62 * k * n, 58 * k * n, 52 * k * n]; if (a < 0.17 && v > 0.9) return; if (l < 4) return; if (a < 0.17 || v > 0.17) return a < 0.28 && a > 0.17 && v < 0.4 ? null : [46 * k * n, 48 * k * n, 54 * k * n]; }); return new Acteur(h);
}
async function avocat() { const h = await RealHuman.create(M('lawyer'), { heightM: 1.79, seed: 10 }); changer(h, 'body', 1024, (r, g, b, u, v) => { const l = lum(r, g, b); if (estPeau(r, g, b) || l > 135) return; return [l * 0.75 + 10, l * 0.75 + 12, l * 0.82 + 18]; }); return new Acteur(h); }

export async function distribution(scene, qui) {
  await RealHuman.loadClips(['idle', 'walk2', 'slowwalk'], './jeu2/mocap/');
  const F = { jorge: async () => finirJorge(await jorge()), sarah: async () => finirSarah(await sarah('grise')), marine: async () => finirSarah(await sarah('marine')), flic1: () => adjoint(0), flic2: () => adjoint(1), inspecteur: detective, avocat };
  const n = qui || Object.keys(F), L = await Promise.all(n.map(k => F[k]())); const A = {}; n.forEach((k, i) => { A[k] = L[i]; scene.add(L[i].root); L[i].visible = false; }); return A;
}
export { garderPos, remodeler, centre, carre, sarah, finirSarah };
