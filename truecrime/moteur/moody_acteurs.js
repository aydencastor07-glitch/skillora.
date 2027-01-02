// True crime v5 — les acteurs : personnages Rocketbox (MIT, déjà dans jeu2/models) retouchés à la main :
// textures repeintes (cheveux rasés, tatouage abstrait, vêtements), cheveux et moustache plantés brin par brin,
// mains posées par cinématique inverse (paume, direction des doigts, chaque doigt), visage piloté par morphs ou par os.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RealHuman } from './jeu2/js/rig.js';

export const V = (x, y, z) => new THREE.Vector3(x, y, z);
const Q = () => new THREE.Quaternion();
export const REGLAGE = { fondu: false }; // fondu : pour k < 1, c'est la cible de la main qui se déplace, pas chaque os séparément
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ss = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
let gr = 11; const rnd = () => { gr = (gr * 16807) % 2147483647; return gr / 2147483647; };

// ---------- peinture de textures ----------
const bruit = new Float32Array(256 * 256).map(() => rnd());
const nb = (x, y) => { const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi, g = (a, b) => bruit[((b & 255) << 8) | (a & 255)]; const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy); return (g(xi, yi) * (1 - u) + g(xi + 1, yi) * u) * (1 - v) + (g(xi, yi + 1) * (1 - u) + g(xi + 1, yi + 1) * u) * v; };
export const fbm = (x, y) => 0.5 * nb(x, y) + 0.27 * nb(x * 2.1, y * 2.1) + 0.15 * nb(x * 4.3, y * 4.3) + 0.08 * nb(x * 9, y * 9);
function peindre(tex, S, pixel, dessus) {
  const c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d', { willReadFrequently: true });
  g.imageSmoothingQuality = 'high'; g.drawImage(tex.image, 0, 0, S, S);
  if (pixel) { const id = g.getImageData(0, 0, S, S), d = id.data; for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const i = (y * S + x) * 4; const r = pixel(d[i], d[i + 1], d[i + 2], x / S, y / S); if (r) { d[i] = r[0]; d[i + 1] = r[1]; d[i + 2] = r[2]; } } g.putImageData(id, 0, 0); }
  if (dessus) dessus(g, S);
  const t = new THREE.CanvasTexture(c); t.flipY = tex.flipY; t.colorSpace = tex.colorSpace; t.wrapS = tex.wrapS; t.wrapT = tex.wrapT; t.anisotropy = 8; return t;
}
const rgb = h => { const n = parseInt(h.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255]; };
const lum = (r, g, b) => 0.3 * r + 0.59 * g + 0.11 * b;
const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const teinte = (coul, l, base) => { const k = l / base; return [Math.min(255, coul[0] * k), Math.min(255, coul[1] * k), Math.min(255, coul[2] * k)]; };
const estPeau = (r, g, b) => r > 120 && r > g * 1.12 && g > b * 1.05 && r - b > 38;
// distance normalisée au visage (ellipse en coordonnées de texture)
const visage = (u, v, cx = 0.5, cy = 0.62, rx = 0.2, ry = 0.24) => Math.hypot((u - cx) / rx, (v - cy) / ry);

function parPartie(h, partie, fn) { for (const m of h.meshes) for (const mat of Array.isArray(m.material) ? m.material : [m.material]) if (mat.name.includes(partie)) fn(mat, m); }
function changer(h, partie, S, pixel, dessus) { let t = null; parPartie(h, partie, mat => { if (mat.map) { t = t || peindre(mat.map, S, pixel, dessus); mat.map = t; mat.needsUpdate = true; } }); }

// ---------- corpulence : on gonfle le tronc et les membres le long des normales ----------
function grossir(h, dTronc, dMembre = 0, ventre = 0) {
  const fait = new Set();
  for (const m of h.meshes) {
    const a = m.geometry.attributes.position; if (fait.has(a)) { continue; }
    fait.add(a); const g = m.geometry, n = g.attributes.normal, J = g.attributes.skinIndex, W = g.attributes.skinWeight, noms = m.skeleton.bones.map(b => b.name);
    const p2 = a.clone(); const v = V(0, 0, 0);
    const repos = V(0, 0, 0);
    for (let i = 0; i < a.count; i++) {
      let t = 0, me = 0, bas = 0; for (let c = 0; c < 4; c++) { const w = W.getComponent(i, c), nm = noms[J.getComponent(i, c)]; if (/Spine|Pelvis|Clavicle/.test(nm)) t += w; else if (/UpperArm|Forearm|Thigh/.test(nm)) me += w; if (/Spine$|Pelvis/.test(nm)) bas += w; }
      const d = t * dTronc + me * dMembre; if (d < 1e-4 && !bas) continue;
      v.set(n.getX(i), n.getY(i), n.getZ(i));
      p2.setXYZ(i, a.getX(i) + v.x * d, a.getY(i) + v.y * d * 0.3, a.getZ(i) + v.z * d + (ventre && bas > 0.2 && v.z > 0.2 ? ventre * bas * v.z : 0));
    }
    for (const o of h.meshes) if (o.geometry.attributes.position === a) o.geometry = Object.assign(o.geometry.clone(), {}), o.geometry.setAttribute('position', p2);
    fait.add(p2);
  }
}
// supprime des triangles selon leurs coordonnées de texture
function garder(h, partie, test) {
  for (const m of h.meshes) { if (!(Array.isArray(m.material) ? m.material[0] : m.material).name.includes(partie)) continue;
    const g = m.geometry = m.geometry.clone(), I = g.index.array, uv = g.attributes.uv, k = [];
    for (let i = 0; i < I.length; i += 3) { const a = I[i], b = I[i + 1], c = I[i + 2]; if (test((uv.getX(a) + uv.getX(b) + uv.getX(c)) / 3, (uv.getY(a) + uv.getY(b) + uv.getY(c)) / 3)) k.push(a, b, c); }
    g.setIndex(k); if (!k.length) m.visible = false; }
}

// ---------- planter des poils sur la peau de la tête ----------
// zone(u,v,p,n) -> densité 0..1 ; brin(p,n) -> { dir, len, ep } ; geo : brin unité (base en 0, longueur 1 selon +y)
function planter(h, n, geo, mat, zone, brin, coul) {
  h.root.updateMatrixWorld(true);
  const T = []; let aire = 0; const a = V(0, 0, 0), b = V(0, 0, 0), c = V(0, 0, 0);
  for (const m of h.meshes) {
    const nm = (Array.isArray(m.material) ? m.material[0] : m.material).name; if (!/head/.test(nm)) continue;
    const g = m.geometry, I = g.index.array, uv = g.attributes.uv, P = new Map(); const pos = i => { if (!P.has(i)) { const q = V(0, 0, 0); m.getVertexPosition(i, q); q.applyMatrix4(m.matrixWorld); P.set(i, q); } return P.get(i); };
    for (let i = 0; i < I.length; i += 3) { const u = (uv.getX(I[i]) + uv.getX(I[i + 1]) + uv.getX(I[i + 2])) / 3, v = (uv.getY(I[i]) + uv.getY(I[i + 1]) + uv.getY(I[i + 2])) / 3;
      a.copy(pos(I[i])); b.copy(pos(I[i + 1])); c.copy(pos(I[i + 2])); const nn = b.clone().sub(a).cross(c.clone().sub(a)); const A = nn.length() / 2; if (A < 1e-10) continue; nn.normalize();
      const z = zone(u, v, a, nn); if (z <= 0) continue; aire += A * z; T.push([aire, a.clone(), b.clone(), c.clone(), nn]); }
  }
  const im = new THREE.InstancedMesh(geo, mat, n); im.castShadow = im.receiveShadow = true; im.frustumCulled = false;
  const M = new THREE.Matrix4(), X = V(0, 0, 0), Z = V(0, 0, 0), col = new THREE.Color(), base = new THREE.Color(coul[0]), base2 = new THREE.Color(coul[1] || coul[0]);
  for (let i = 0; i < n; i++) {
    const r = rnd() * aire; let lo = 0, hi = T.length - 1; while (lo < hi) { const k = (lo + hi) >> 1; if (T[k][0] < r) lo = k + 1; else hi = k; }
    const [, A, B, C, N] = T[lo]; let s = rnd(), t = rnd(); if (s + t > 1) { s = 1 - s; t = 1 - t; }
    const p = A.clone().addScaledVector(B.clone().sub(A), s).addScaledVector(C.clone().sub(A), t);
    const f = brin(p, N, rnd); const Y = f.dir.normalize(); X.set(rnd() - 0.5, rnd() - 0.5, rnd() - 0.5).addScaledVector(N, f.couche || 0); Z.copy(X).cross(Y).normalize(); X.copy(Y).cross(Z).normalize();
    M.makeBasis(X.clone().multiplyScalar(f.ep), Y.clone().multiplyScalar(f.len), Z.clone().multiplyScalar(f.ep)); M.setPosition(p.addScaledVector(N, f.sort || -0.001)); im.setMatrixAt(i, M);
    col.copy(base).lerp(base2, rnd()).multiplyScalar(0.75 + rnd() * 0.5); im.setColorAt(i, col);
  }
  accrocher(h, im); return im;
}
export function accrocher(h, o, os = 'Bip01_Head') {        // attache un objet (placé dans le monde, au repos) à un os
  h.root.updateMatrixWorld(true); const b = h.bones[os]; const g = new THREE.Group(); g.matrixAutoUpdate = false; g.matrix.copy(b.matrixWorld).invert(); b.add(g); g.add(o); return g;
}
function brinDroit(courbe = 0.25, cotes = 3, segs = 3) {    // poil effilé, légèrement courbé vers +x
  const P = [], I = []; for (let i = 0; i <= segs; i++) { const t = i / segs, r = 1 - t * 0.85; for (let k = 0; k < cotes; k++) { const a = k / cotes * 6.283; P.push(Math.cos(a) * r + 0, t, Math.sin(a) * r); } }
  for (let i = 0; i < segs; i++) for (let k = 0; k < cotes; k++) { const a = i * cotes + k, b = i * cotes + (k + 1) % cotes; I.push(a, a + cotes, b, b, a + cotes, b + cotes); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
function boucle(tours = 2.2, rayon = 0.35, tube = 0.09, segs = 22) {   // bouclette (hélice) : paquet de 3 mèches
  const L = []; for (let j = 0; j < 3; j++) { const ph = j * 0.5; class H extends THREE.Curve { getPoint(t) { const r = rayon * (0.35 + 0.65 * Math.sin(Math.min(1, t * 1.6) * 1.57)) * (1 - 0.35 * t) ; const a = t * tours * 6.283 + ph; return V(Math.cos(a) * r, t + j * 0.05, Math.sin(a) * r); } } L.push(new THREE.TubeGeometry(new H(), segs, tube * (1 - j * 0.2), 4)); }
  return mergeGeometries(L);
}
const poil = (r = 0.55) => new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: r, metalness: 0 });

// ======================================================================
// ACTEUR : RealHuman + mains précises + visage par os
// ======================================================================
const JOINTS = { index: 1, majeur: 2, annulaire: 3, auriculaire: 4 };
export class Acteur {
  constructor(h) {
    this.h = h; this.root = h.root; this.u = {}; this.repos = {};
    for (const [n, b] of Object.entries(h.bones)) this.repos[n] = b.position.clone();
    this.echelle = 1; const p = h.bones.Bip01_Head; p.parent.updateWorldMatrix(true, false); this.inv = new THREE.Vector3().setFromMatrixScale(p.parent.matrixWorld).x;
  }
  poser(p, f, look, t) {
    this.h.setPose(p, f, look, t);
    if (!this.h.face.length) this.visageOs(f, t);
    for (const s of ['l', 'r']) if (p[s + 'Main']) this.main(s, p[s + 'Main']);
  }
  // visage sans morphs : mâchoire, lèvres, sourcils, paupières déplacés par les os
  visageOs(f, t) {
    const h = this.h, u = 1 / this.inv * 0.01;              // 1 cm dans l'espace de l'os parent
    const Ri = h.R.Bip01_Head.clone().invert();
    const dep = (n, x, y, z) => { const b = h.bones['Bip01_' + n]; if (!b) return; const pn = b.parent.name, R = (h.R[pn] || h.R.Bip01_Head).clone().invert(); b.position.copy(this.repos['Bip01_' + n]).add(V(x, y, z).multiplyScalar(u).applyQuaternion(R)); };
    const ph = (t + (h.o.seed || 0) * 1.37) % 3.1, cl = Math.max(ph < 0.16 ? Math.sin(ph / 0.16 * Math.PI) : 0, f.closed || 0);
    const w = f.raw || {}, ouv = Math.max(f.open || 0, (w.JawOpen || 0) * 1.15), rond = Math.max(w.MouthFunnel || 0, w.MouthPucker || 0), tire = (w.MouthStretchLeft || 0) - 1.5 * rond, haute = w.MouthUpperUpLeft || 0, large = f.wide || 0, triste = f.sad || 0, haut = f.browUp || 0, col = f.angry || 0, sou = f.smile || 0;
    h.setBone('Bip01_MJaw', new THREE.Quaternion().setFromEuler(new THREE.Euler(ouv * 0.32, 0, 0)));
    for (const s of ['L', 'R']) { const k = s === 'L' ? 1 : -1;
      dep(s + 'EyeBlinkTop', 0, -1.05 * cl + 0.28 * large * (1 - cl), 0.1 * cl); dep(s + 'EyeBlinkBottom', 0, 0.22 * cl - 0.14 * large, 0);
      dep(s + 'InnerEyebrow', -k * 0.25 * col, 0.75 * triste + 0.65 * haut - 0.5 * col, 0); dep(s + 'OuterEyebrow', 0, 0.55 * haut - 0.1 * triste, 0);
      dep(s + 'MouthCorner', k * (0.45 * sou - 0.1 * ouv + 0.25 * (f.mwide || 0) + 0.4 * tire), 0.45 * sou - 0.45 * triste - 0.25 * ouv, -0.2 * sou); dep(s + 'Cheek', 0, 0.25 * sou, 0.1 * sou);
    }
    dep('MMiddleEyebrow', 0, 0.55 * triste + 0.6 * haut - 0.45 * col, 0); dep('MUpperLip', 0, 0.15 * ouv + 0.15 * (f.mwide || 0) + 0.5 * haute, 0.25 * rond);
    this.root.updateMatrixWorld(true);
  }
  // main : o = { p: paume (monde), f: direction des doigts, n: direction de la paume, doigts: .., pouce: .., coude: direction du coude, k: poids }
  main(s, o) {
    const h = this.h, B = h.B, side = s === 'l' ? 1 : -1; let k = o.k ?? 1; if (k <= 0.001) { this.doigts(s, o); return; }
    const up = h.bones[B[s + 'Up']], fo = h.bones[B[s + 'Fore']], ha = h.bones[B[s + 'Hand']];
    if (REGLAGE.fondu && k < 1) { // repère actuel → repère visé
      const r = this.repere(s), rep = (f, n) => { const F = f.clone().normalize(), N = n.clone().addScaledVector(F, -n.dot(F)).normalize(); return Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(F, N, F.clone().cross(N))); };
      const q = rep(r.f, r.n).slerp(rep(o.f, o.n), k), S0 = up.getWorldPosition(V(0, 0, 0)), co = fo.getWorldPosition(V(0, 0, 0)).sub(S0), d = r.p.clone().sub(S0).normalize(); co.addScaledVector(d, -co.dot(d)); if (co.lengthSq() < 1e-6) co.copy(o.coude || V(0, -1, 0)); co.normalize();
      const vise = (o.coude ? o.coude.clone() : V(side * 0.35, -1, -0.4).applyQuaternion(this.root.quaternion)).normalize();
      o = { ...o, p: r.p.clone().lerp(o.p, k), f: V(1, 0, 0).applyQuaternion(q), n: V(0, 1, 0).applyQuaternion(q), coude: co.lerp(vise, k).addScaledVector(d, -0.001) }; k = Math.min(1, k / 0.25);
    }
    const S = up.getWorldPosition(V(0, 0, 0)), W0 = ha.getWorldPosition(V(0, 0, 0)), E0 = fo.getWorldPosition(V(0, 0, 0));
    const f = o.f.clone().normalize(), n = o.n.clone().addScaledVector(f, -o.n.dot(f)).normalize();
    const W = o.p.clone().addScaledVector(f, -0.085 * h.k).addScaledVector(n, -0.02 * h.k);
    const Lh = S.distanceTo(E0), Lb = E0.distanceTo(W0);
    const q0 = [up, fo, ha].map(b => b.quaternion.clone()), cor = V(0, 0, 0);
    for (let it = 0; it < 5; it++) {                       // l'os de repos n'est pas parfaitement droit : on corrige la cible jusqu'à ce que la paume tombe juste
    [up, fo, ha].forEach((b, i) => b.quaternion.copy(q0[i])); up.updateWorldMatrix(false, true);
    let d = W.clone().add(cor).sub(S), dist = d.length(); const dm = Lh + Lb - 0.004;
    const manque = Math.max(0, dist - dm); dist = clamp(dist, Math.abs(Lh - Lb) + 0.02, dm); d.normalize(); this.manque = manque; (this.mq = this.mq || {})[s] = manque;
    const pole = (o.coude ? o.coude.clone() : V(side * 0.35, -1, -0.4).applyQuaternion(this.root.quaternion)); pole.addScaledVector(d, -pole.dot(d)).normalize();
    const ca = clamp((Lh * Lh + dist * dist - Lb * Lb) / (2 * Lh * dist), -1, 1), sa = Math.sqrt(1 - ca * ca);
    const E = S.clone().addScaledVector(d, Lh * ca).addScaledVector(pole, Lh * sa), Wr = S.clone().addScaledVector(d, dist);
    const base = (dir, zref) => { const Y = dir.clone().negate(), Z = zref.clone().addScaledVector(Y, -zref.dot(Y)).normalize(), X = Y.clone().cross(Z); return Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z)); };
    const met = (os, q, K) => { const w = q.multiply(h.adj[s]).multiply(h.R[os.name]); const pq = os.parent.getWorldQuaternion(Q()); const l = pq.invert().multiply(w); os.quaternion.slerp(l, K); os.updateWorldMatrix(false, true); };
    // repère aligné de la main : Y = -doigts, X = -side * paume, Z = pouce
    const Xh = n.clone().multiplyScalar(-side), Yh = f.clone().negate(), Zh = Xh.clone().cross(Yh);
    const uE = E.clone().sub(S).normalize(), uW = Wr.clone().sub(E).normalize();
    met(up, base(uE, uW.clone().addScaledVector(uE, -0.0).add(uE.clone().multiplyScalar(0.001))), k);
    const zAv = uE.clone().negate().addScaledVector(uW, uE.dot(uW)).negate().normalize();       // avant-bras : à mi-chemin entre le coude et la main
    const zMain = Zh.clone().addScaledVector(uW, -Zh.dot(uW)); if (zMain.lengthSq() < 0.01) zMain.copy(zAv); zMain.normalize();
    met(fo, base(uW, zMain.clone().multiplyScalar(0.8).add(zAv.clone().multiplyScalar(0.35))), k);
    met(ha, Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(Xh, Yh, Zh)), k);
    if (k < 1 || manque > 0.006) break; cor.add(W.clone().sub(ha.getWorldPosition(V(0, 0, 0)))); if (cor.length() > 0.2) cor.setLength(0.2); }
    this.doigts(s, o);
  }
  // doigts : [index, majeur, annulaire, auriculaire], chacun = pli (ou [pli1,pli2,pli3]) ; pouce = [écart, pli]
  doigts(s, o) {
    const h = this.h, side = s === 'l' ? 1 : -1, S = s.toUpperCase(), adj = h.adj[s], ai = adj.clone().invert();
    const R = (x, y, z) => ai.clone().multiply(Q().setFromEuler(new THREE.Euler(x, y, z, 'ZYX'))).multiply(adj);
    const D = o.doigts || [0.35, 0.35, 0.4, 0.45], ec = o.ecart ?? 0;
    for (let i = 0; i < 4; i++) { const d = Array.isArray(D[i]) ? D[i] : [D[i], D[i] * 1.15, D[i] * 0.8]; const N = 'Bip01_' + S + '_Finger' + (i + 1);
      h.setBone(N, R((1.5 - i) * -ec, 0, -side * d[0])); h.setBone(N + '1', R(0, 0, -side * d[1])); h.setBone(N + '2', R(0, 0, -side * d[2])); }
    const P = o.pouce || [0.15, 0.2]; const N = 'Bip01_' + S + '_Finger0';
    h.setBone(N, R(P[0], -side * (P[2] || 0), -side * P[0] * 0.6)); h.setBone(N + '1', R(P[1], 0, -side * P[1] * 0.4)); h.setBone(N + '2', R(P[1], 0, -side * P[1] * 0.4));
    h.bones[h.B[s + 'Hand']].updateWorldMatrix(false, true);
  }
  // repère de la main dans le monde (pour y poser un objet) : position paume, axes doigts / paume / pouce
  repere(s) {
    const h = this.h, side = s === 'l' ? 1 : -1, q = h.handQuat(s, Q()), f = V(0, -1, 0).applyQuaternion(q), n = V(-side, 0, 0).applyQuaternion(q), th = V(0, 0, 1).applyQuaternion(q);
    const w = h.bones[h.B[s + 'Hand']].getWorldPosition(V(0, 0, 0)); return { q, f, n, th, p: w.addScaledVector(f, 0.085 * h.k).addScaledVector(n, 0.02 * h.k) };
  }
  tenirArme(arme, s = 'r') { const r = this.repere(s), Z = r.f, Y = r.th, X = Y.clone().cross(Z); arme.visible = true; arme.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z)); arme.position.copy(r.p).addScaledVector(r.n, 0.012).addScaledVector(r.f, 0.004).addScaledVector(r.th, 0.012); }
  tete() { return this.h.headWorld(V(0, 0, 0)); }
  set visible(v) { this.root.visible = v; } get visible() { return this.root.visible; }
}

// ======================================================================
// DISTRIBUTION
// ======================================================================
const M = n => './jeu2/models/' + n + '.glb';
const detail = (x, y, a) => 1 + (bruit[((y * 1.0 | 0) & 255) * 256 + ((x | 0) & 255)] - 0.5) * a;

async function jeremy() {
  const h = await RealHuman.create(M('dad'), { heightM: 1.79, seed: 1 });
  changer(h, 'head', 1536, (r, g, b, u, v) => {
    const d = visage(u, v, 0.5, 0.6, 0.275, 0.34); const l = lum(r, g, b); const X = u * 1536, Y = v * 1536;
    let out = [r, g, b];
    const crane = Math.max(ss(0.62, 0.72, v) * ss(0.80, 1.0, Math.hypot((u - 0.5) / 0.235, (v - 0.58) / 0.262)), ss(0.18, 0.225, Math.abs(u - 0.5)) * ss(0.6, 0.64, v), ss(0.31, 0.34, Math.abs(u - 0.5)) * ss(0.44, 0.52, v) * (1 - ss(0.6, 0.66, v) * 0));
    const oreille = Math.min(Math.hypot((u - 0.245) / 0.045, (v - 0.625) / 0.075), Math.hypot((u - 0.755) / 0.045, (v - 0.625) / 0.075));
    const k = crane * ss(0.85, 1.15, oreille);
    if (k > 0 && v > 0.42) { const n = 0.86 + 0.18 * fbm(u * 30, v * 30), ch = detail(X * 0.9, Y * 0.9, 0.5) * detail(X * 0.41 + 9, Y * 0.37, 0.4); const p = mix([196 * n, 146 * n, 118 * n], [70, 56, 48], Math.min(0.8, 0.62 * ch * (0.7 + 0.5 * fbm(u * 9, v * 9)))); out = mix(out, p, k); }
    else if (v < 0.6 && v > 0.36 && Math.abs(u - 0.5) < 0.2) { const b2 = ss(0.36, 0.44, v) * (1 - ss(0.52, 0.58, v)) * (1 - ss(0.12, 0.2, Math.abs(u - 0.5))); out = mix(out, [104, 80, 66], b2 * 0.5 * detail(X * 0.8, Y * 0.8, 1.2)); }   // barbe de trois jours
    return out;
  }, (g, S) => {                                   // tatouage de cou abstrait : volutes et pointes, aucun symbole
    g.save(); g.globalAlpha = 0.72; g.strokeStyle = '#26333b'; g.fillStyle = '#26333b'; g.lineCap = 'round';
    for (const s of [-1, 1]) { g.save(); g.translate(S * (0.5 + s * 0.215), S * 0.405); g.scale(s, 1);
      const lame = (x, y, a, L, w, c) => { g.save(); g.translate(x * S, y * S); g.rotate(a); g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(L * S * 0.3, -w * S * 1.6, L * S * 0.7, c * S - w * S, L * S, c * S); g.bezierCurveTo(L * S * 0.65, c * S * 0.6 + w * S * 0.4, L * S * 0.3, w * S * 0.9, 0, 0); g.fill(); g.restore(); };
      for (const [x, y, a, L, w, c] of [[-0.07, 0.02, -0.5, 0.11, 0.012, -0.02], [-0.06, 0.035, -0.1, 0.13, 0.013, 0.02], [-0.02, 0.0, -1.3, 0.06, 0.01, 0.02], [0.0, 0.01, 0.7, 0.08, 0.011, 0.018], [0.02, -0.01, -0.9, 0.075, 0.01, -0.016], [-0.045, 0.0, 2.6, 0.05, 0.009, 0.012], [0.03, 0.03, 0.15, 0.07, 0.01, -0.02], [-0.08, -0.01, -1.0, 0.05, 0.008, 0.012]]) lame(x, y, a, L, w, c);
      g.restore(); } g.restore();
  });
  changer(h, 'body', 2048, (r, g, b, u, v) => {
    const l = lum(r, g, b), jean = v > 0.575 && (u < 0.32 || u > 0.68), print = Math.abs(u - 0.5) < 0.085 && v > 0.25 && v < 0.47;
    if (b > r * 1.12 && !jean && v > 0.12 || (print)) { const n = 0.9 + 0.2 * fbm(u * 60, v * 60); const bord = ss(0.085, 0.07, Math.abs(u - 0.5)) * ss(0.25, 0.275, v) * (1 - ss(0.445, 0.47, v)); const L = l + (88 - l) * bord; return teinte([30, 31, 34], L * n, 88); }
    if (jean) return [r * 0.62, g * 0.6, b * 0.6];
    if (estPeau(r, g, b)) { const d = detail(u * 2048 * 0.7, v * 2048 * 0.7, 0.08); return [r * d, g * d * 0.98, b * d * 0.96]; }
  });
  let nm = null; parPartie(h, 'head', mat => { mat.roughness = 0.5; if (mat.normalMap) { nm = nm || peindre(mat.normalMap, 1024, (r, g, b, u, v) => v > 0.8 - 0.35 * Math.abs(u - 0.5) || (Math.abs(u - 0.5) > 0.31 && v > 0.45) ? mix([r, g, b], [128, 128, 255], 0.8) : null); mat.normalMap = nm; } });
  grossir(h, 2.4, 1.1, 2.2); return new Acteur(h);
}

async function charles() {
  const h = await RealHuman.create(M('judge'), { heightM: 1.76, seed: 2 });
  changer(h, 'head', 1536, (r, g, b, u, v) => {
    // peau de 59 ans : rides, taches, rougeurs, barbe grise
    const a = Math.abs(u - 0.5); let o = [r, g, b]; const n = fbm(u * 26, v * 26);
    o = mix(o, [o[0] * 1.03, o[1] * 0.9, o[2] * 0.86], 0.5 * ss(0.5, 0.75, n));
    const rides = v > 0.735 && v < 0.82 && a < 0.12 ? Math.pow(Math.abs(Math.sin((v + 0.004 * Math.sin(u * 60)) * 190)), 10) * 0.28 * (1 - ss(0.08, 0.12, a)) : 0; o = mix(o, [110, 66, 50], rides);
    const sil = Math.pow(1 - clamp(Math.abs((a - 0.055) * 1.0 - (0.64 - v) * 0.5) / 0.006), 2) * (v > 0.555 && v < 0.64 ? 0.35 : 0); o = mix(o, [116, 70, 56], sil);
    const barbe = ss(0.4, 0.46, v) * (1 - ss(0.56, 0.63, v)) * (1 - ss(0.15, 0.22, a)); o = mix(o, [150, 140, 134], barbe * 0.38 * detail(u * 1300, v * 1300, 1.4));
    return o;
  });
  changer(h, 'body', 2048, (r, g, b, u, v) => {
    const l = lum(r, g, b); if (v < 0.1 && estPeau(r, g, b)) return; if (l < 4) return;
    const usure = 0.86 + 0.3 * fbm(u * 14, v * 14), tache = ss(0.66, 0.74, fbm(u * 9 + 5, v * 9 + 3));
    if (v > 0.565 && (u < 0.29 || u > 0.71)) return mix(teinte([64, 74, 92], l * usure, 52), [40, 34, 28], tache * 0.5);              // jean de travail
    if (v > 0.12 && v < 0.56 && (u < 0.29 || u > 0.71) || (Math.abs(u - 0.5) > 0.2 && v > 0.42) || (l > 74 && v > 0.1)) return mix(teinte([146, 148, 138], l * usure, 118), [70, 62, 52], tache * 0.4); // chemise claire
    if (v > 0.1) return mix(teinte([104, 78, 48], l * usure, 62), [44, 34, 24], tache * 0.5);                                         // gilet de travail brun
  });
  grossir(h, 1.4, 0.4, 3.4);
  // couronne de cheveux gris + dessus clairsemé
  const g3 = brinDroit(); const C0 = h.headWorld(V(0, 0, 0)); const cy = C0.y;
  const couche = (p, N, r) => { const d = V(N.x * 0.2, -0.8, -0.55); const haut = ss(cy + 0.05, cy + 0.1, p.y); d.lerp(V(p.x * 2.2, 0, -1), haut); d.addScaledVector(N, -d.dot(N) + 0.16).add(V(r() - 0.5, r() - 0.5, r() - 0.5).multiplyScalar(0.35)); return { dir: d, len: 0.017 + 0.013 * r(), ep: 0.0005 }; };
  planter(h, 15000, g3, poil(0.5), (u, v, p) => { const a = Math.abs(u - 0.5), face = Math.hypot((u - 0.5) / 0.235, (v - 0.55) / 0.31); if (v < 0.5 || face < 1) return 0; const or = Math.hypot((a - 0.255) / 0.05, (v - 0.635) / 0.085); if (or < 1) return 0; if (p.y < cy - 0.055 || (p.z > C0.z - 0.045 && p.y < cy + 0.02)) return 0; return ss(1, 1.08, face) * (p.y > cy + 0.085 ? 0.85 : 1); }, couche, ['#4e4b48', '#a3a09b']);
  // moustache grise fournie
  planter(h, 2600, g3, poil(0.55), (u, v) => { const a = Math.abs(u - 0.5); return v > 0.609 - a * 0.42 && v < 0.6375 - a * 0.5 && a < 0.064 ? 1 : 0; },
    (p, N, r) => ({ dir: V((p.x - C0.x) * 26 + (r() - 0.5) * 0.4, -1, 0.25).addScaledVector(N, 0.5), len: 0.0085 + 0.0045 * r(), ep: 0.0006 }), ['#5a5652', '#aaa6a0']);
  planter(h, 900, g3, poil(0.6), (u, v) => { const a = Math.abs(u - 0.5); return a > 0.03 && a < 0.115 && Math.abs(v - (0.752 - Math.abs(a - 0.075) * 0.16)) < 0.011 ? 1 : 0; }, (p, N, r) => ({ dir: V(Math.sign(p.x) * 1, 0.25 + r() * 0.3, 0.2).addScaledVector(N, 0.25), len: 0.006 + 0.003 * r(), ep: 0.0005 }), ['#4a4643', '#8d8984']);
  return new Acteur(h);
}

function lunettes(h, coul = '#2a1a16') {
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: coul, roughness: 0.3 }), verre = new THREE.MeshPhysicalMaterial({ color: '#ffffff', transparent: true, opacity: 0.13, roughness: 0.02, metalness: 0.1, depthWrite: false });
  const add = (geo, mat, x, y, z) => { const o = new THREE.Mesh(geo, mat); o.position.set(x, y, z); g.add(o); return o; };
  const l = h.bones.Bip01_LEye.getWorldPosition(V(0, 0, 0)), r = h.bones.Bip01_REye.getWorldPosition(V(0, 0, 0)), c = l.clone().add(r).multiplyScalar(0.5), e = l.distanceTo(r) / 2;
  const forme = (R, H, k = 4) => { const s = new THREE.Shape(); for (let i = 0; i <= 40; i++) { const a = i / 40 * 6.2832, ca = Math.cos(a), sa = Math.sin(a), q = Math.pow(Math.pow(Math.abs(ca), k) + Math.pow(Math.abs(sa), k), -1 / k); s[i ? 'lineTo' : 'moveTo'](ca * q * R, sa * q * H); } return s; };
  for (const s of [-1, 1]) { const S = forme(0.0265, 0.0185, 3.2); S.holes.push(new THREE.Path(forme(0.0238, 0.0158, 3.2).getPoints(1))); const f = add(new THREE.ExtrudeGeometry(S, { depth: 0.0026, bevelEnabled: true, bevelSize: 0.0005, bevelThickness: 0.0005, bevelSegments: 2 }), m, s * (e + 0.001), 0, 0); f.rotation.y = s * 0.09; f.castShadow = true;
    const v = add(new THREE.ShapeGeometry(forme(0.0245, 0.0165, 3.2)), verre, s * (e + 0.001), 0, 0.0013); v.rotation.y = s * 0.09;
    const b = add(new THREE.BoxGeometry(0.0028, 0.005, 0.1), m, s * (e + 0.0315), 0.007, -0.05); b.rotation.y = s * -0.1; }
  add(new THREE.BoxGeometry(e * 2 - 0.047, 0.004, 0.003), m, 0, 0.004, 0.002);
  g.position.copy(c).add(V(0, -0.003, 0.031)); accrocher(h, g); return g;
}

async function christine() {
  const h = await RealHuman.create(M('g_Female_Adult_05'), { heightM: 1.64, seed: 3 });
  changer(h, 'head', 1024, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5); if (v < 0.22) return; if (l < 84 && !(a < 0.13 && v > 0.42 && v < 0.75)) return teinte([66, 34, 22], l + 10, 62); const n = fbm(u * 30, v * 30); return [r * 1.05, g * (1.0 - 0.06 * n), b * 0.99]; });
  changer(h, 'body', 1536, (r, g, b, u, v) => { const l = lum(r, g, b); const a = Math.abs(u - 0.5), jean = a > 0.17 && v < 0.445, mains = a > 0.27 && v > 0.69; if (v > 0.225 && v < 0.95 && !jean && !mains && !(b > r) && l > 40) { const n = 0.86 + 0.28 * fbm(u * 40, v * 40); return teinte([70, 44, 56], 170 * n * (0.8 + 0.2 * l / 180), 175); } if (l > 105 && b > r && (Math.abs(u - 0.5) < 0.17 || v > 0.445)) return teinte([58, 56, 62], l, 165); });
  garder(h, 'opacity', () => false);
  grossir(h, 3.2, 1.6, 2.4);
  const e = h.headWorld(V(0, 0, 0)), cy = e.y;
  // cheveux courts bouclés, brun-roux
  planter(h, 6200, boucle(1.7, 0.42, 0.055, 12), poil(0.42), (u, v, p) => { const a = Math.abs(u - 0.5); if (v < 0.3) return 0; const face = Math.hypot((u - 0.5) / 0.245, (v - 0.56) / 0.275); if (face < 1.0) return 0; if (p.y < cy - 0.06) return 0; if (p.z > e.z - 0.03 && p.y < cy + 0.045) return 0; return 1; },
    (p, N, r) => { const d = N.clone().multiplyScalar(0.12).add(V((r() - 0.5) * 1.3, -0.75 + (r() - 0.5) * 1.0, (r() - 0.5) * 1.3)); return { dir: d, len: 0.022 + 0.016 * r(), ep: 0.011 + 0.006 * r(), sort: -0.004 + 0.014 * r() }; }, ['#34170d', '#6e3a22']);
  lunettes(h); return new Acteur(h);
}

async function gretchen() {
  const h = await RealHuman.create(M('g_Female_Adult_02'), { heightM: 1.63, seed: 4 });
  changer(h, 'head', 1024, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5); if (u < 0.23 && v < 0.34) return; if (u > 0.2 && u < 0.32 && v < 0.12) return;
    if (l < 100 && r < 150 && !(a < 0.14 && v > 0.45 && v < 0.75)) { const gris = ss(0.35, 0.7, fbm(u * 170, v * 26)) * 0.6; const lh = Math.min(58, l * 0.6 + 16); return mix(teinte([112, 88, 70], lh, 60), teinte([160, 154, 146], lh, 60), gris); }
    let o = [r, g, b]; const pl = Math.pow(1 - clamp(Math.abs(a - 0.055 - (0.62 - v) * 0.42) / 0.007), 2) * (v > 0.52 && v < 0.62 ? 0.3 : 0); o = mix(o, [130, 78, 62], pl);
    const pt = v > 0.655 && v < 0.69 && a > 0.045 && a < 0.12 ? 0.22 * (1 - Math.abs(v - 0.67) / 0.02) : 0; return mix(o, [140, 92, 80], pt); });
  const bras = (u, v) => (v > 0.49 && v < 0.725 && (u < 0.205 || u > 0.795));
  changer(h, 'body', 1536, (r, g, b, u, v) => { const l = lum(r, g, b); const col = v > 0.12 && v < 0.21 && Math.abs(u - 0.5) < 0.22, trou = Math.hypot((u - 0.5) / 0.07, (v - 0.56) / 0.11) < 1;
    if (bras(u, v)) { const n = 0.94 + 0.12 * fbm(u * 25, v * 25); return [224 * n, 168 * n, 140 * n]; }
    if (col || trou) return teinte([48, 94, 62], l, 185); if (Math.abs(r - g) < 20 && l > 70 && v > 0.2 && !estPeau(r, g, b) && !(v < 0.485 && Math.abs(u - 0.5) > 0.17)) return teinte([52, 104, 66], 140 + l * 0.3, 190); });
  parPartie(h, 'body', mat => { if (mat.normalMap && !mat.userData.f) { mat.userData.f = 1; mat.normalMap = h._nm || (h._nm = peindre(mat.normalMap, 1024, (r, g, b, u, v) => bras(u, v) ? [128, 128, 255] : null)); } });
  garder(h, 'opacity', () => false);
  grossir(h, 1.6, 0.4, 1.4);
  // natte dans le dos + petits cheveux autour du visage
  const e = h.headWorld(V(0, 0, 0)), hb = h.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)); const natte = new THREE.Group();
  const mh = [new THREE.MeshStandardMaterial({ color: '#7d6450', roughness: 0.6 }), new THREE.MeshStandardMaterial({ color: '#978473', roughness: 0.6 }), new THREE.MeshStandardMaterial({ color: '#8a735f', roughness: 0.6 })];
  const axe = new THREE.CatmullRomCurve3([V(0, e.y + 0.0, e.z - 0.155), V(0.012, e.y - 0.075, e.z - 0.165), V(0.02, e.y - 0.16, e.z - 0.168), V(0.028, e.y - 0.27, e.z - 0.185), V(0.03, e.y - 0.38, e.z - 0.178)]);
  for (let j = 0; j < 3; j++) for (let k = 0; k < 4; k++) { class B extends THREE.Curve { getPoint(t) { const a = t * 6.5 * 6.283 + j * 2.094, w = 0.017 * (1 - 0.45 * t), p = axe.getPoint(t); return p.add(V(Math.sin(a) * w + (k % 2 - 0.5) * 0.006, (k > 1 ? 0.003 : -0.003), Math.sin(2 * a) * w * 0.42 + (k > 1 ? 0.004 : -0.003))); } } const o = new THREE.Mesh(new THREE.TubeGeometry(new B(), 130, 0.0072 - 0.0008 * k, 6), mh[(j + k) % 3]); o.castShadow = true; natte.add(o); }
  const el = new THREE.Mesh(new THREE.TorusGeometry(0.0105, 0.004, 8, 20), new THREE.MeshStandardMaterial({ color: '#2e4d38' })); el.position.copy(axe.getPoint(0.95)); el.rotation.x = 1.5; natte.add(el);
  const pin = new THREE.Mesh(new THREE.SphereGeometry(0.012, 10, 8), mh[0]); pin.position.copy(axe.getPoint(1)); pin.scale.set(0.8, 2.2, 0.8); natte.add(pin);
  accrocher(h, natte, 'Bip01_Neck');
  planter(h, 9000, brinDroit(), poil(0.5), (u, v, p) => { const face = Math.hypot((u - 0.5) / 0.225, (v - 0.56) / 0.3); if (v < 0.5 || face < 1.02 || p.y < e.y - 0.03) return 0; const a = Math.abs(u - 0.5); if (Math.hypot((a - 0.255) / 0.05, (v - 0.62) / 0.08) < 1) return 0; return 1; }, (p, N, r) => ({ dir: (d => d.addScaledVector(N, -d.dot(N) - 0.12))(V(-p.x * 5, -0.25, p.z > e.z - 0.12 ? -1 : -0.15)).add(V(r() - 0.5, r() - 0.5, r() - 0.5).multiplyScalar(0.1)), len: 0.024 + 0.01 * r(), sort: 0.002, ep: 0.0005 }), ['#4f3c2e', '#8f8478']);
  return new Acteur(h);
}

async function client() {
  const h = await RealHuman.create(M('g_Male_Adult_01'), { heightM: 1.81, seed: 5 });
  changer(h, 'body', 1536, (r, g, b, u, v) => { const tr = v > 0.12 && v < 0.98 && Math.abs(u - 0.5) < 0.215 && !(v > 0.98), ma = v > 0.33 && v < 0.565 && Math.abs(u - 0.5) > 0.19; if ((tr && !(estPeau(r, g, b))) || (ma && !(estPeau(r, g, b) && lum(r, g, b) < 190 && r - b > 50))) {
      if (lum(r, g, b) < 3) return; const n = 0.85 + 0.25 * fbm(u * 50, v * 50), f = 0.8 + 0.4 * (fbm(u * 8, v * 8)), P = 0.046, x = ((u / P) % 1 + 1) % 1, y = ((v / P) % 1 + 1) % 1; const A = x < 0.46 ? 1 : 0, B = y < 0.46 ? 1 : 0; let c = [150, 44, 38]; if (A && B) c = [34, 26, 28]; else if (A || B) c = [92, 34, 34]; if (Math.abs(x - 0.73) < 0.03 || Math.abs(y - 0.73) < 0.03) c = [214, 196, 160]; return [c[0] * n * f, c[1] * n * f, c[2] * n * f]; }
    if (v > 0.74 && (u < 0.31 || u > 0.69)) return teinte([112, 100, 76], lum(r, g, b), 150); });
  const e = h.headWorld(V(0, 0, 0)); garder(h, 'opacity', () => false);
  { const m = h.meshes.find(m => /head/.test(m.material.name)), a = m.geometry.attributes.position, p2 = a.clone(), q = V(0, 0, 0), inv = m.matrixWorld.clone().invert(); h.root.updateMatrixWorld(true);   // cheveux aplatis sous la casquette
    for (let i = 0; i < a.count; i++) { m.getVertexPosition(i, q); q.applyMatrix4(m.matrixWorld); if (q.y < e.y + 0.012) continue; const k = 1 - 0.3 * ss(e.y + 0.012, e.y + 0.045, q.y); const cz = e.z - 0.085; if (q.z - cz > 0.075 && q.y < e.y + 0.05) continue; q.x *= k; q.z = cz + (q.z - cz) * k; q.y = Math.min(q.y, e.y + 0.095); q.applyMatrix4(inv); p2.setXYZ(i, q.x, q.y, q.z); }
    for (const o of h.meshes) if (/head/.test(o.material.name)) { o.geometry = o.geometry.clone(); o.geometry.setAttribute('position', p2); } }
  const c = new THREE.Group(), mc = new THREE.MeshStandardMaterial({ color: '#31507a', roughness: 0.9 }), mb = new THREE.MeshStandardMaterial({ color: '#d8d2c0', roughness: 0.95 });
  const cal = new THREE.Mesh(new THREE.SphereGeometry(0.13, 40, 20, 0, Math.PI * 2, 0, Math.PI * 0.5), mc); const cal2 = new THREE.Mesh(new THREE.SphereGeometry(0.1306, 24, 14, Math.PI * 0.27, Math.PI * 0.46, 0.12, Math.PI * 0.42), mb);
  for (const o of [cal, cal2]) { o.scale.set(0.82, 0.82, 1.0); o.castShadow = true; }  c.add(cal, cal2);
  const vs = new THREE.Shape(); vs.absellipse(0, 0, 0.09, 0.105, 0, Math.PI, false); vs.lineTo(0.09, 0); const vis = new THREE.Mesh(new THREE.ExtrudeGeometry(vs, { depth: 0.003, bevelEnabled: true, bevelSize: 0.002, bevelThickness: 0.0015 }), mc); vis.rotation.x = Math.PI / 2 + 0.14; vis.position.set(0, 0.006, 0.098); vis.castShadow = true; c.add(vis);
  const bt = new THREE.Mesh(new THREE.SphereGeometry(0.008, 10, 8), mc); bt.position.y = 0.104; c.add(bt); c.rotation.x = -0.06; c.position.copy(e).add(V(0, 0.022, -0.085)); accrocher(h, c);
  return new Acteur(h);
}

function pistolet(h) {
  h.root.updateMatrixWorld(true); const m = h.meshes.find(m => /pistol/.test(m.material.name)); const I = m.geometry.index.array, uv = m.geometry.attributes.uv, id = new Map(), P = [], U = [], K = []; const v = V(0, 0, 0);
  for (const i of I) { if (!id.has(i)) { id.set(i, P.length / 3); m.getVertexPosition(i, v); v.applyMatrix4(m.matrixWorld); P.push(v.x, v.y, v.z); U.push(uv.getX(i), uv.getY(i)); } K.push(id.get(i)); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(K); g.computeVertexNormals(); g.computeBoundingBox(); const c = g.boundingBox.getCenter(V(0, 0, 0)); g.translate(-c.x, -c.y, -c.z);
  const mat = m.material.clone(); mat.visible = true; mat.roughness = 0.38; mat.metalness = 0.55; mat.color.set('#c8ccd4'); const o = new THREE.Mesh(g, mat); o.castShadow = o.receiveShadow = true; const Zc = V(0, -0.974, -0.226), Yc = V(0, -0.226, 0.974).normalize(), Xc = Yc.clone().cross(Zc); const G = new THREE.Group(); o.applyMatrix4(new THREE.Matrix4().makeBasis(Xc, Yc, Zc).invert()); o.position.set(0, 0.041, 0.052); G.add(o);   // origine = milieu de la crosse, canon vers +z, haut +y
   G.userData.maille = o; return G;
}

async function agent(i) {
  const h = await RealHuman.create(M('police'), { heightM: 1.83 - i * 0.03, seed: 6 + i });
  const T = [[232, 1, 1], [170, 0.72, 0.62]][i];
  changer(h, 'body', 1024, (r, g, b, u, v) => { const l = lum(r, g, b); if (i && v < 0.115 && (u < 0.3 || u > 0.7) && estPeau(r, g, b)) return teinte([44, 92, 158], l, 170); if (v > 0.82 && v < 0.9 && Math.abs(u - 0.5) < 0.08) return [26, 28, 34]; if (Math.abs(u - 0.98 + 0.0) < 0 ) return; if (estPeau(r, g, b)) return i ? [r * 0.72, g * 0.66, b * 0.62] : null; if (l < 130 && v > 0.1) { const bas = v > 0.46 && (u < 0.33 || u > 0.67); return bas ? [l * 0.95 + 16, l * 0.93 + 16, l * 0.88 + 16] : [l * 1.25 + 22, l * 1.18 + 20, l * 0.92 + 14]; } });
  changer(h, 'head', 1024, (r, g, b, u, v) => { if (v < 0.33) return; if (i && r > 60 && r > b * 1.1) return [r * 0.7, g * 0.62, b * 0.58]; });
  return new Acteur(h);
}

export async function distribution(scene, clips = ['idle', 'walk', 'walk2', 'slowwalk', 'explain', 'backaway', 'stumble', 'angry', 'getup']) {
  await RealHuman.loadClips(clips, './jeu2/mocap/');
  const [je, ch, cr, gt, cl, p1, p2] = await Promise.all([jeremy(), charles(), christine(), gretchen(), client(), agent(0), agent(1)]);
  const A = { jeremy: je, charles: ch, christine: cr, gretchen: gt, client: cl, agent1: p1, agent2: p2 };
  // pistolet détaillé : maillage du modèle de police, sorti de son étui et recentré
  A.arme = pistolet(p1.h);
  for (const a of Object.values(A)) { if (!a.root) continue; scene.add(a.root); a.visible = false; }
  return A;
}
export { RealHuman, planter, boucle, brinDroit, poil, changer, garder, parPartie, grossir, teinte, lum, mix, ss, estPeau, peindre };
