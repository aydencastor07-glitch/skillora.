// Histozy v4 (Le serrurier) : distribution. Le héros (notre roux) en veste de serrurier et en costume, le père, la petite, la ravisseuse, le policier, les mains gantées du palais.
import * as THREE from 'three';
import { RealHuman, Acteur, V, fbm, planter, brinDroit, poil, changer, garder, parPartie, grossir, teinte, lum, mix, ss, estPeau, accrocher } from './moody_acteurs.js';
import { Compose } from './pead_acteurs.js';
import { garderPos, remodeler, centre } from './boone_acteurs.js';
import { costume } from './hz3_acteurs.js';
import { agent } from './hz_acteurs.js';
import { heros } from './heros.js';
import { mat, maille, rb, cyl, toile } from './moody_decor.js';
import { teteTiree, visageJeune, attaches, cilsSourcils, cils, lireTex, nomM, Perso, dents, rubans } from './spray_acteurs.js';
import { lisser, peau } from './peau.js';
const M = n => './jeu2/models/' + n + '.glb', PI = Math.PI, cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

// ---------- le héros au travail : veste de travail bleu nuit à empiècements gris, bandes réfléchissantes, « LOCKSMITH » dans le dos ----------
const MAR = [30, 40, 62], GRI = [78, 82, 88], REF = [198, 202, 200];
const veste = (r, g, b, u, v) => { const a = Math.abs(u - 0.5), l = a < 0.075 && v > 0.255 && v < 0.475 ? 82 + 22 * fbm(u * 14, v * 9) : lum(r, g, b), n = 0.86 + 0.28 * fbm(u * 70, v * 70), toi = 0.94 + 0.12 * fbm(u * 640, v * 300), bras = a > 0.195, k = Math.min(1.3, 0.62 + l / 230) * n * toi, S = c => [c[0] * k, c[1] * k, c[2] * k];
  if (a < 0.18 && v > 0.14) { const av = v < 0.525, y = av ? v : 1.045 - v; if (a < 0.0045 && av) return [128, 130, 134]; if (av && a < 0.012) return [14, 16, 22]; if (y > 0.262 && y < 0.280) return S(REF); if (y < 0.165) return S([24, 28, 40]); if (y > 0.415) return S(GRI); if (av && Math.abs(a - 0.085) < 0.034 && Math.abs(y - 0.372) < 0.0016) return [12, 14, 20]; return S(MAR); }
  if (v < 0.142 && (u < 0.215 || u > 0.785)) return estPeau(r, g, b) ? [r * 1.04, g * 0.97, b * 0.94] : [r, g, b];          // mains nues
  if (v < 0.137 && a < 0.19) { const q = 0.55 + l / 330; return [46 * q, 38 * q, 32 * q]; }
  if (bras && v < 0.565 && (u < 0.31 || u > 0.69)) { if (v < 0.165) return S([24, 28, 40]); if (v > 0.29 && v < 0.306) return S(REF); if (v > 0.46) return S(GRI); return S(MAR); }
  if (bras && v > 0.575) return [l * 0.30 + 8, l * 0.31 + 9, l * 0.33 + 11]; };
async function serrurier() {
  const a = await heros({ peindre: veste, col: ['#1c2538', '#4e525a'], fin: true }), h = a.h; h.root.updateMatrixWorld(true);
  // inscription cousue dans le dos : on épouse la surface de la veste
  parPartie(h, 'body', m => { m.roughness = 0.97; m.envMapIntensity = 0.3; }); const e = h.headWorld(V(0, 0, 0)), t = toile(1024, 400, (g, w, H) => { g.fillStyle = '#e6e8e4'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 172px Titre'; g.fillText('LOCKSMITH', w / 2, H * 0.36, w * 0.96); g.font = '900 96px Titre'; g.fillText('24 HOURS', w / 2, H * 0.76); });
  colle(h, 0.30, 0.118, V(e.x, e.y - 0.30, -1), V(0, 0, 1), t); colle(h, 0.085, 0.033, V(0.088, e.y - 0.335, 1), V(0, 0, -1), t); return a;
}
// étiquette plaquée sur la surface du corps (projection point par point), attachée au buste
function colle(h, w, H, centreP, dir, tex, os = 'Bip01_Spine2') {
  const g = new THREE.PlaneGeometry(w, H, 14, 6), p = g.attributes.position, T = [], q = [V(0, 0, 0), V(0, 0, 0), V(0, 0, 0)]; h.root.updateMatrixWorld(true);
  for (const m of h.meshes) { if (!/body/.test(nomM(m)) || !m.visible) continue; const I = m.geometry.index.array; for (let i = 0; i < I.length; i += 3) { const A = [0, 1, 2].map(k => m.getVertexPosition(I[i + k], V(0, 0, 0)).applyMatrix4(m.matrixWorld)); if (A.some(z => Math.abs(z.x - centreP.x) < w && Math.abs(z.y - centreP.y) < H * 1.6 + 0.05)) T.push(A); } }
  const s = dir.z > 0 ? -1 : 1, ray = new THREE.Ray(), hit = V(0, 0, 0); for (let i = 0; i < p.count; i++) { ray.set(V(centreP.x + s * p.getX(i), centreP.y + p.getY(i), centreP.z), dir); let best = null; for (const A of T) if (ray.intersectTriangle(A[0], A[1], A[2], false, hit)) { const d = Math.abs(hit.z - centreP.z); if (best === null || d < best[0]) best = [d, hit.z]; } p.setXYZ(i, centreP.x + s * p.getX(i), centreP.y + p.getY(i), (best ? best[1] : 0) - dir.z * 0.0035); }
  g.computeVertexNormals(); const o = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.75, polygonOffset: true, polygonOffsetFactor: -2, side: THREE.DoubleSide })); o.receiveShadow = true; accrocher(h, o, os); return o;
}
const cou = (t, bas = 0.045) => { const n = t.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)); garderPos(t, 'head', p => p.y > n.y - bas); };
const affine = (t, k = 0.86) => { const n = t.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)); remodeler(t, 'head', q => { if (q.y > n.y + 0.03) return false; const w = 1 - ss(n.y - 0.02, n.y + 0.03, q.y), f = 1 + (k - 1) * w; q.x = n.x + (q.x - n.x) * f; q.z = n.z + 0.008 + (q.z - n.z - 0.008) * f; return true; }); };
// ---------- le héros au palais : costume bleu marine, cravate bordeaux ----------
async function laureat() {
  const [c, a] = await Promise.all([RealHuman.create(M('lawyer'), { heightM: 1.80, seed: 3 }), heros({ fin: true, corps: false })]), t = a.h;
  changer(c, 'body', 2048, costume({ veste: [28, 34, 56], bas: [26, 32, 52], chemise: [238, 240, 243], cravate: (u, v) => { const f = (((u * 1.1 + v) * 30) % 1 + 1) % 1; return f < 0.12 ? [196, 170, 120] : [108, 26, 38]; }, peau: (r, g, b) => [Math.min(255, r * 1.06), g, b * 1.02] })); parPartie(c, 'body', m => { m.roughness = 0.9; m.envMapIntensity = 0.45; });
  garder(c, 'head', () => false); garder(c, 'opacity', () => false); garder(t, 'body', () => false); t.root.updateMatrixWorld(true); affine(t, 0.86); cou(t, 0.05); lisser(c, 'body', 1); const p = new Compose(c, t); p.peau = a.peau; return p;
}
// ---------- le père : la quarantaine, usé ; cheveux bruns en bataille, barbe fournie un peu grise, cernes ; parka kaki, jean ----------
async function pere() {
  const [c, t] = await Promise.all([RealHuman.create(M('g_Male_Adult_04'), { heightM: 1.80, seed: 7 }), RealHuman.create(M('judge'), { heightM: 1.80, seed: 7 })]); garder(c, 'opacity', () => false); garder(c, 'head', () => false); garder(t, 'body', () => false); garder(t, 'opacity', () => false); const e = t.headWorld(V(0, 0, 0)), oe = centre(t);
  remodeler(t, 'head', q => { const y = q.y - oe.y, x = q.x - oe.x; if (y > 0.05 || y < -0.13 || q.z < oe.z - 0.13) return false; const m = ss(-0.015, -0.05, y) * (1 - ss(-0.08, -0.115, y)), jo = Math.exp(-(((Math.abs(x) - 0.045) / 0.016) ** 2)) * Math.exp(-(((y + 0.045) / 0.022) ** 2)); q.x = oe.x + x * (1 - 0.035 * m); q.z -= 0.004 * jo; return true; });   // joues creusées
  const cheveux = (u, v) => { const a = Math.abs(u - 0.5); if (v < 0.525) return 0; const f = Math.hypot((u - 0.5) / 0.205, (v - 0.62) / 0.212); if (f < 1) return 0; if (Math.hypot((a - 0.258) / 0.040, (v - 0.628) / 0.066) < 1) return 0; return v < 0.6 ? 0.7 : 1; };
  const barbe = (u, v) => { const a = Math.abs(u - 0.5); if (a < 0.050 && Math.abs(v - 0.593) < 0.0125) return 0; const menton = ss(0.45, 0.50, v) * (1 - ss(0.572, 0.588, v)) * (1 - ss(0.09, 0.13, a)), mous = Math.exp(-(((v - 0.617) / 0.0105) ** 2)) * (1 - ss(0.052, 0.075, a)), joue = ss(0.45, 0.49, v) * (1 - ss(0.600 + 0.30 * Math.max(0, a - 0.09), 0.632 + 0.40 * Math.max(0, a - 0.09), v)) * (1 - ss(0.185, 0.205, a)) * ss(0.045, 0.06, a); return Math.min(1, Math.max(menton, mous, joue * 0.85)); };
  changer(t, 'head', 2048, (r, g, b, u, v) => { const de = dents(r, g, b, u, v); if (de) return de; if (u < 0.36 && v < 0.2) { if (u > 0.2) { const l = lum(r, g, b), d = Math.hypot(u - 0.2625, v - 0.0675); if (d < 0.0205 && l > 34 && l < 200) return [l * 0.52, l * 0.72, l * 0.86]; } return; } if (v < 0.24) return; const a = Math.abs(u - 0.5), n = fbm(u * 420, v * 420), k = fbm(u * 26, v * 26); let p = [Math.min(255, r * 1.01), g * 1.0, b * 0.99]; p = mix(p, [196, 134, 114], 0.12 * k); const cer = cl(1 - Math.hypot((a - 0.074) / 0.044, (v - 0.688) / 0.017)); p = mix(p, [126, 78, 82], cer * 0.58);
    const front = v > 0.762 && v < 0.835 && a < 0.12 ? Math.pow(Math.abs(Math.sin((v + 0.004 * Math.sin(u * 50)) * 175)), 12) * 0.30 : 0; p = mix(p, [120, 76, 60], front); const sil = Math.pow(cl(1 - Math.abs(a - 0.056 - (0.64 - v) * 0.5) / 0.007), 2) * (v > 0.555 && v < 0.645 ? 0.42 : 0); p = mix(p, [112, 66, 54], sil); p = mix(p, [70, 54, 44], barbe(u, v) * (0.5 + 0.5 * (n - 0.4))); const c = cheveux(u, v); return c > 0 ? mix(p, [44, 32, 24], 0.92) : p; });
  // parka : la veste sombre du modèle devient kaki, la capuche garde sa doublure claire
  changer(c, 'body', 2048, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5), bras = u < 0.285 || u > 0.715, n = 0.88 + 0.24 * fbm(u * 60, v * 60), mail = 0.95 + 0.1 * fbm(u * 600, v * 260); if (v < 0.17 && a > 0.25) return [Math.min(255, r * 1.42), g * 1.36, b * 1.36]; if (v > 0.565 && bras) { const q = 0.55 + l / 125; return [40 * q * n, 47 * q * n, 62 * q * n]; } if (v < 0.33 && l > 80 && a > 0.14) return [92 * l / 160, 78 * l / 160, 62 * l / 160];
    if (b > r * 1.2 && b > 50 || (a < 0.075 && v > 0.30 && v < 0.62 && l > 78)) { const q = 0.6 + l / 300; return [70 * q, 72 * q, 80 * q]; } if (l > 95) return teinte([150, 138, 116], l * mail, 165); const q = (0.66 + l / 92) * n * mail; return [58 * q, 60 * q, 42 * q]; });
  parPartie(c, 'body', m => { m.metalness = 0; }); const nk = c.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)); garderPos(t, 'head', p => p.y > nk.y - 0.05 && (p.y > nk.y + 0.02 || Math.abs(p.x - nk.x) < 0.075)); lisser(t, 'head', 2); lisser(c, 'body', 1);
  const g3 = brinDroit(0.9, 3, 4), haut = V(oe.x + 0.02, e.y + 0.105, e.z - 0.10);
  const meche = (long, fou) => (p, N, r) => { const d = p.clone().sub(haut), n1 = fbm(p.x * 46 + 9, p.z * 46 + p.y * 30), n2 = fbm(p.z * 52 + 40, p.y * 48 + p.x * 20), hh = ss(e.y + 0.01, e.y + 0.08, p.y); d.y = Math.min(d.y, 0) - 0.035; if (p.z > e.z - 0.09 && p.y > e.y + 0.03) { d.z += 0.04; d.x -= 0.045; } d.normalize(); d.x += (n1 - 0.5) * 1.5 * fou; d.z += (n2 - 0.5) * 1.3 * fou; d.addScaledVector(N, -d.dot(N)).normalize().addScaledVector(N, 0.10 + 0.30 * n1 * hh); d.add(V(r() - 0.5, r() - 0.5, r() - 0.5).multiplyScalar(0.20)); return { dir: d, len: long * (0.55 + 0.45 * hh) * (0.7 + 0.6 * r()), ep: 0.00034 + 0.0001 * r(), sort: 0.0006 }; };
  planter(t, 30000, g3, poil(0.5), cheveux, meche(0.040, 1), ['#140d09', '#3f2c1e']); planter(t, 9000, g3, poil(0.45), cheveux, meche(0.050, 1.25), ['#2a1c13', '#5b432f']); planter(t, 900, g3, poil(0.5), cheveux, meche(0.036, 1.3), ['#8d867e', '#b9b3aa']);
  planter(t, 850, brinDroit(0.4, 3, 3), poil(0.5), (u, v) => { const a = Math.abs(u - 0.5); if (a < 0.024 || a > 0.116) return 0; const x = (a - 0.024) / 0.092, m = 0.7495 + 0.011 * Math.sin(x * 2.3) - 0.008 * x; return Math.abs(v - m) < 0.0070 * (1 - 0.7 * x * x) ? 1 : 0; }, (p, N, r) => ({ dir: V(Math.sign(p.x - oe.x), 0.15 + (r() - 0.5) * 0.4, -0.1).addScaledVector(N, 0.12), len: 0.0052 + 0.003 * r(), ep: 0.0003 }), ['#160f0b', '#3a291d']);
  const poilB = (p, N, r) => ({ dir: V((r() - 0.5) * 0.8 + (p.x - oe.x) * 7, -1, 0.25).addScaledVector(N, 0.55), len: 0.0038 + 0.0045 * r(), ep: 0.00025 }); planter(t, 16000, brinDroit(0.6, 3, 3), poil(0.6), barbe, poilB, ['#1a110c', '#4a3424']); planter(t, 1100, brinDroit(0.6, 3, 3), poil(0.6), (u, v) => barbe(u, v) * (Math.abs(u - 0.5) < 0.07 ? 1 : 0.25), poilB, ['#8b847b', '#c4bdb2']);
  const p = peau(t); peau(c); const a = new Perso(c, t); a.e0 = e; a.peau = p; return a;
}
// visage d'enfant : joues rondes, menton fin et court, nez petit
function joues(h, e) { remodeler(h, 'head', q => { const y = q.y - e.y, x = q.x - e.x; if (y > 0.03 || y < -0.105 || q.z < e.z - 0.10) return false; const j = Math.exp(-(((Math.abs(x) - 0.040) / 0.020) ** 2)) * Math.exp(-(((y + 0.040) / 0.022) ** 2)), n = Math.exp(-((x / 0.013) ** 2)) * ss(0.004, -0.014, y) * (1 - ss(-0.034, -0.046, y)), m = ss(-0.050, -0.075, y); q.x += Math.sign(x) * 0.0035 * j - x * 0.10 * m; q.z += 0.0035 * j - 0.0045 * n; q.y += 0.006 * m; return true; }); }
// cheveux longs : raie au milieu ; chaque mèche glisse sur le crâne puis tombe, en contournant la tête, le cou et les épaules
function longs(h, e, lon = 1) {
  h.root.updateMatrixWorld(true); let gr = 91; const rnd = () => { gr = (gr * 16807) % 2147483647; return gr / 2147483647; }; const R = rubans(), q = V(0, 0, 0), T = []; let aire = 0, top = -9;
  const C = V(e.x, e.y + 0.020, e.z - 0.078); for (const m of h.meshes) { if (!/head/.test(nomM(m)) || !m.visible) continue; const g = m.geometry, I = g.index.array, uv = g.attributes.uv; for (let i = 0; i < I.length; i += 3) { const P = [0, 1, 2].map(k => m.getVertexPosition(I[i + k], q).applyMatrix4(m.matrixWorld).clone()), v = uv.getY(I[i]); if (v < 0.45) continue; const c = P[0].clone().add(P[1]).add(P[2]).divideScalar(3); top = Math.max(top, c.y); T.push([c, P]); } }
  // rayon du crâne par direction (gonflé d'un volume de cheveux)
  const NA = 48, NB = 26, H = new Float32Array(NA * NB); const ij = d => [((Math.atan2(d.x, d.z) / 6.2832 + 1) % 1) * NA, Math.acos(cl(d.y, -1, 1)) / PI * (NB - 1)]; for (const [c, P] of T) for (const p of [c, ...P]) { const d = p.clone().sub(C), r = d.length(), [a, b] = ij(d.normalize()), k = Math.round(b) * NA + Math.round(a) % NA; H[k] = Math.max(H[k], r); }
  for (let it = 0; it < 14; it++) for (let b = 0; b < NB; b++) for (let a = 0; a < NA; a++) if (!H[b * NA + a]) { let s = 0, n = 0; for (const [x, y] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const w = H[cl(b + y, 0, NB - 1) * NA + (a + x + NA) % NA]; if (w) { s += w; n++; } } if (n) H[b * NA + a] = s / n; }
  const ra = d => { const [a, b] = ij(d), i = Math.floor(a), j = Math.floor(b), fa = a - i, fb = b - j, g = (x, y) => H[Math.min(NB - 1, y) * NA + (x + NA) % NA]; return (g(i, j) * (1 - fa) + g(i + 1, j) * fa) * (1 - fb) + (g(i, j + 1) * (1 - fa) + g(i + 1, j + 1) * fa) * fb; };
  const racine = p => { const x = Math.abs(p.x - e.x), y = p.y - e.y, z = p.z - e.z; if (y > 0.060 + 0.10 * Math.max(0, x - 0.02)) return true; if (z > -0.052 - 0.25 * Math.max(0, 0.03 - y)) return false; return y > -0.045; };
  const L = T.filter(([c]) => racine(c)); const cum = []; for (const [, P] of L) { aire += P[1].clone().sub(P[0]).cross(P[2].clone().sub(P[0])).length(); cum.push(aire); }
  const CO = ['#3b2717', '#553922', '#6d4b2e', '#8a6440'].map(c => new THREE.Color(c)), c = new THREE.Color(), S = h.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0));
  for (let k = 0; k < 26000; k++) { const r = rnd() * aire; let lo = 0, hi = cum.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; cum[m] < r ? lo = m + 1 : hi = m; } const P = L[lo][1]; let s = rnd(), t = rnd(); if (s + t > 1) { s = 1 - s; t = 1 - t; } const p = P[0].clone().multiplyScalar(1 - s - t).addScaledVector(P[1], s).addScaledVector(P[2], t);
    const cote = Math.sign(p.x - e.x + 0.004 * Math.sin(p.z * 60)) || 1, me = fbm(p.x * 40 + 7, p.z * 40 + p.y * 18), ep = 0.002 + 0.011 * Math.pow(rnd(), 0.8), lg = (0.215 + 0.03 * me + 0.03 * rnd()) * lon + Math.max(0, p.y - e.y) * 1.1, N = 16, pas = lg / N, pts = [p.clone()], av = p.z > e.z - 0.055; let x = p.clone(), v = V(cote * (av ? 0.95 : 0.75), -0.1, av ? -0.45 : -0.45).normalize();
    for (let i = 1; i <= N; i++) { const nr = x.clone().sub(C).normalize(); v.y -= 0.85; if (x.y > e.y - 0.05) v.addScaledVector(nr, -v.dot(nr) - 0.06); else { v.x *= 0.55; v.z *= 0.6; } v.x += cote * 0.004 + 0.05 * (me - 0.5) * Math.sin(i * 0.9 + me * 20); v.z += 0.04 * (fbm(me * 9, i * 0.3) - 0.5) - (av && x.y > e.y - 0.05 ? 0.05 : 0); v.normalize(); x.addScaledVector(v, pas); const d = x.clone().sub(C), l = d.length(); d.normalize(); const rr = ra(d) + ep * Math.min(1, i / 3); if (x.y > e.y - 0.075 && l < rr) x.copy(C).addScaledVector(d, rr);
      if (x.y < e.y - 0.02) { const dx = x.x - S.x, dz = x.z - S.z + 0.004, bas = ss(S.y + 0.035, S.y - 0.045, x.y), rx = 0.050 + 0.075 * bas + ep, rz = 0.046 + 0.030 * bas + ep, w = Math.hypot(dx / rx, dz / rz); if (w < 1) { x.x = S.x + dx / w; x.z = S.z - 0.004 + dz / w; } }
      if (x.z > e.z - 0.040 && x.y < e.y + 0.035 && x.y > e.y - 0.10) { const mx = 0.060; if (Math.abs(x.x - e.x) < mx) x.x = e.x + cote * mx; x.z = Math.min(x.z, e.z - 0.028); }
      v.copy(x).sub(pts[pts.length - 1]).normalize(); pts.push(x.clone()); }
    c.copy(CO[Math.floor(rnd() * 4)]).lerp(CO[1], 0.45).multiplyScalar(0.8 + 0.4 * me); R.ajoute(pts, 0.00035 + 0.0004 * rnd(), c, V(C.x, x.y > S.y ? C.y : S.y, C.z), 0.2); }
  accrocher(h, R.fini());
}
// ---------- la petite : 6 ans, longs cheveux châtains ; tenue = 'pyjama' (rose à étoiles) ou 'jour' (manteau jaune) ----------
async function petite(tenue) {
  const jour = tenue === 'jour', h = await RealHuman.create(M('kid'), { heightM: jour ? 1.02 : 1.16, seed: 5 });
  changer(h, 'body', 2048, (r, g, b, u, v) => { if (estPeau(r, g, b) && r > b * 1.15) return [Math.min(255, r * 1.04), g, b * 0.99]; const l = lum(r, g, b), a = Math.abs(u - 0.5), n = 0.92 + 0.16 * fbm(u * 90, v * 90); const print = a < 0.17 && v > 0.2; let k = print ? 0.94 + 0.1 * fbm(u * 12, v * 9) : 0.72 + Math.min(0.42, l / 260);
    if (jour) { if (v > 0.565 && a > 0.19) return [58 * k, 62 * k, 92 * k]; return [214 * k * n, 160 * k * n, 34 * k * n]; }
    const x = (u * 22) % 1 - 0.5, y = (v * 22) % 1 - 0.5, an = Math.atan2(y, x), et = Math.hypot(x, y) < 0.15 * (0.72 + 0.28 * Math.cos(an * 5)); return et ? [250 * k, 240 * k, 214 * k] : [214 * k * n, 142 * k * n, 158 * k * n]; });
  h.root.updateMatrixWorld(true); const e = centre(h);
  changer(h, 'head', 1536, (r, g, b, u, v) => { if (v < 0.24) return; const l = lum(r, g, b), a = Math.abs(u - 0.5); if (l < 96 && v > 0.5 && (a > 0.14 || v > 0.78)) return teinte([98, 66, 42], l + 34, 78); const jo = cl(1 - Math.hypot((a - 0.1) / 0.06, (v - 0.655) / 0.05)); return mix([Math.min(255, r * 1.05), g * 1.01, b * 1.0], [232, 142, 128], jo * 0.32); });
  joues(h, e); lisser(h, 'head', 2); lisser(h, 'body', 1);
  longs(h, e, jour ? 0.8 : 1);
  h.bones.Bip01_Head.scale.setScalar(1.10); const p = peau(h, { pore: 0.35 }), a = new Acteur(h); a.peau = p; return a;
}
// ---------- la ravisseuse : la cinquantaine, air de voisine tranquille ; chignon blond cendré, gilet de laine vert-de-gris, jupe ----------
async function ravisseuse() {
  const [c, o] = await Promise.all([RealHuman.create(M('g_Female_Adult_02'), { heightM: 1.67, seed: 9 }), teteTiree('g_Female_Adult_02', 1.67, 9, 0)]), { t, e } = o; garder(c, 'opacity', () => false);
  garder(c, 'head', () => false); changer(c, 'body', 2048, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5), n = 0.9 + 0.2 * fbm(u * 60, v * 60), m = 0.90 + 0.12 * Math.abs(Math.sin(u * 700)) * (0.7 + 0.3 * Math.sin(v * 900)); if (estPeau(r, g, b) && !(v > 0.2 && v < 0.95 && a < 0.17)) return [r, g * 0.98, b * 0.97]; if (b > r * 1.02 && l > 70) return teinte([226, 222, 212], l, 190); if (l > 92 && v > 0.12) return teinte([96, 112, 100], l * n * m, 175); });
  const lt = lireTex(t, 'head'); visageJeune(o, { cheveux: [150, 130, 100], fonce: 0.62, force: 0, collier: 1, iris: (r, g, b, d) => d < 0.0205 && lum(r, g, b) > 34 ? [r * 0.62, g * 0.86, b * 1.12] : undefined, peau: (p, u, v, a) => { const k = fbm(u * 30, v * 30); let q = [Math.min(255, p[0] * 1.05), p[1] * 1.0, p[2] * 1.0]; const pl = Math.pow(cl(1 - Math.abs(a - 0.055 - (0.62 - v) * 0.42) / 0.007), 2) * (v > 0.52 && v < 0.635 ? 0.34 : 0); q = mix(q, [140, 86, 70], pl); const pt = v > 0.655 && v < 0.69 && a > 0.045 && a < 0.12 ? 0.26 * (1 - Math.abs(v - 0.67) / 0.02) : 0; q = mix(q, [146, 98, 88], Math.max(0, pt)); return mix(q, [206, 140, 120], 0.10 * k); } });
  const nk = t.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)); garderPos(t, 'head', p => p.y > nk.y - 0.055); lisser(t, 'head', 2); lisser(c, 'body', 1); cils(t, e, 0.0050, 80); cilsSourcils(t, e, ['#6d5a44', '#93805f'], 0.75); attaches(t, e, [[128, 108, 80], [156, 136, 104], [178, 160, 128], [194, 182, 158]], { haut: 0.34, seed: 91, lt });
  const p = peau(t); peau(c); const a = new Perso(c, t); a.e0 = e; a.peau = p; return a;
}
// ---------- le palais : habit noir et gants blancs ; on ne montre jamais son visage ----------
async function officiel() {
  const c = await RealHuman.create(M('lawyer'), { heightM: 1.80, seed: 2 }); changer(c, 'body', 2048, costume({ veste: [20, 20, 24], bas: [52, 54, 60], chemise: [240, 241, 243], cravate: () => [120, 122, 130], peau: () => [236, 236, 232] })); garder(c, 'head', () => false); garder(c, 'opacity', () => false); lisser(c, 'body', 1); parPartie(c, 'body', m => { m.roughness = 0.88; m.envMapIntensity = 0.45; }); return new Acteur(c);
}
export async function troupe(scene, qui) {
  await document.fonts.load('900 60px Titre'); await RealHuman.loadClips(['idle', 'walk', 'walk2', 'slowwalk', 'run2', 'run'], './jeu2/mocap/'); const F = { serrurier, laureat, pere, petite: () => petite('pyjama'), petiteJ: () => petite('jour'), ravisseuse, agent, officiel }, R = {}; qui.forEach(n => R[n] = null);
  await Promise.all(qui.map(async n => { const a = await F[n](); a.root.traverse(o => { if (o.isInstancedMesh) o.receiveShadow = true; }); scene.add(a.root); a.visible = false; R[n] = a; })); return R;
}
export { colle, joues, longs };
