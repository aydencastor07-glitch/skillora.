// True crime v6 (Kevin Pead) : distribution. Mêmes corps Rocketbox (MIT) que la v5, textures repeintes d'après la vraie vidéo.
import * as THREE from 'three';
import { RealHuman, Acteur, V, fbm, planter, boucle, brinDroit, poil, changer, garder, parPartie, grossir, teinte, lum, mix, ss, estPeau, accrocher } from './moody_acteurs.js';
const M = n => './jeu2/models/' + n + '.glb', PI = Math.PI;

// les mèches (« opacity ») sont livrées sur fond noir : on fabrique leur transparence à partir de la luminosité
export function meches(h, coul, k = 1, seuil = 0.32) {
  let t = null;
  parPartie(h, 'opacity', (mat, m) => {
    if (!t) { const im = mat.map.image, c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high'; g.drawImage(im, 0, 0, 1024, 1024); const id = g.getImageData(0, 0, 1024, 1024), d = id.data;
      for (let i = 0; i < d.length; i += 4) { const l = lum(d[i], d[i + 1], d[i + 2]); d[i + 3] = Math.min(255, Math.max(0, (l - 9) * 16)); const q = Math.max(l, 34) / 48 * k; d[i] = Math.min(255, coul[0] * q); d[i + 1] = Math.min(255, coul[1] * q); d[i + 2] = Math.min(255, coul[2] * q); } g.putImageData(id, 0, 0);
      t = new THREE.CanvasTexture(c); t.flipY = mat.map.flipY; t.colorSpace = mat.map.colorSpace; t.anisotropy = 8; }
    mat.map = t; mat.alphaMap = null; mat.transparent = false; mat.alphaTest = seuil; mat.side = THREE.DoubleSide; mat.roughness = 0.7; mat.depthWrite = true; mat.needsUpdate = true; m.castShadow = false;
  });
}
const rayures = (v, n = 1) => { const f = ((v * 62) % 1 + 1) % 1, i = Math.floor(v * 62); const c = [[24, 26, 48], [226, 224, 220], [24, 26, 48], [112, 26, 48]][((i % 4) + 4) % 4]; const b = f < 0.06 ? 0.75 : 1; return [c[0] * n * b, c[1] * n * b, c[2] * n * b]; };

// Kevin Pead = tête g_Male_Adult_01 (cheveux bruns en bataille, bouc) + corps g_Male_Adult_04 (veste sombre, capuche claire)
export class Compose extends Acteur {
  constructor(corps, tete) { super(corps); this.t = tete; this.vt = new Acteur(tete); corps.root.add(tete.root); }
  poser(p, f, look, t) {
    const { lMain, rMain, ...q } = p; this.t.root.position.set(0, 0, 0); this.t.root.rotation.set(0, 0, 0); super.poser(p, {}, look, t);
    this.root.updateMatrixWorld(true); this.vt.poser(q, f, look, t);
    this.root.updateMatrixWorld(true); const a = this.h.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)), b = this.t.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0));
    this.t.root.position.copy(this.root.worldToLocal(a)).sub(this.root.worldToLocal(b)); this.t.root.position.y += 0.006; this.root.updateMatrixWorld(true);
  }
  tete() { return this.t.headWorld(V(0, 0, 0)); }
}
function visagePead(h) {
  changer(h, 'head', 1536, (r, g, b, u, v) => {
    if (v < 0.19) return; const a = Math.abs(u - 0.5), l = lum(r, g, b); let o = [r, g, b];
    const cheveu = l < 92 && (a > 0.2 || v > 0.86) && v > 0.5; if (cheveu) return teinte([104, 78, 52], l + 12, 62);
    o = [r * 0.95, g * 0.87, b * 0.82];                                       // peau plus marquée
    const bouc = ss(0.44, 0.5, v) * (1 - ss(0.56, 0.6, v)) * (1 - ss(0.07, 0.13, a)), mous = Math.max(0, 1 - Math.abs(v - 0.617) / 0.014) * (1 - ss(0.05, 0.075, a)), joue = ss(0.42, 0.5, v) * (1 - ss(0.6, 0.67, v)) * (1 - ss(0.19, 0.25, a));
    const n = fbm(u * 420, v * 420); const levre = a < 0.05 && Math.abs(v - 0.594) < 0.013; if (!levre) o = mix(o, [96, 74, 58], Math.min(0.75, (bouc * 0.75 + mous * 0.6 + joue * 0.3) * (0.45 + n * 1.1)));
    const cerne = Math.max(0, 1 - Math.hypot((a - 0.075) / 0.045, (v - 0.69) / 0.018)); o = mix(o, [122, 74, 66], cerne * 0.42);
    const sil = Math.pow(Math.max(0, 1 - Math.abs(a - 0.058 - (0.64 - v) * 0.5) / 0.007), 2) * (v > 0.55 && v < 0.645 ? 0.45 : 0); o = mix(o, [112, 68, 54], sil);
    const front = v > 0.765 && v < 0.84 && a < 0.12 ? Math.pow(Math.abs(Math.sin((v + 0.004 * Math.sin(u * 50)) * 170)), 12) * 0.3 : 0; return mix(o, [118, 74, 58], front);
  });
  garder(h, 'opacity', () => false);
  const g3 = brinDroit(), e = h.headWorld(V(0, 0, 0)), haut = V(e.x + 0.012, e.y + 0.1, e.z - 0.115);
  // coiffure de la photo de police : châtain, mi-courte, ébouriffée, mèches sur le front et les oreilles
  const zone = (u, v) => { const a = Math.abs(u - 0.5); if (v < 0.525) return 0; const f = Math.hypot((u - 0.5) / 0.212, (v - 0.62) / 0.232); if (f < 1) return 0; if (Math.hypot((a - 0.258) / 0.036, (v - 0.618) / 0.048) < 1) return 0; return v < 0.6 ? 0.6 : 1; };
  const meche = (p, N, r) => { const d = p.clone().sub(haut); const n1 = fbm(p.x * 46 + 9, p.z * 46 + p.y * 30), n2 = fbm(p.z * 52 + 40, p.y * 48 + p.x * 20); d.y = Math.min(d.y, 0) - 0.025; if (p.z > e.z - 0.1 && p.y > e.y + 0.03) { d.z += 0.05; d.x += 0.03 * Math.sign(p.x - e.x + 0.02); } d.normalize(); d.x += (n1 - 0.5) * 1.8; d.z += (n2 - 0.5) * 1.6; d.addScaledVector(N, -d.dot(N)).normalize(); d.addScaledVector(N, p.y > e.y + 0.05 ? 0.1 + 0.3 * n1 : 0.04 + 0.1 * n1); d.add(V(r() - 0.5, r() - 0.5, r() - 0.5).multiplyScalar(0.22)); return { dir: d, len: (p.y > e.y + 0.03 ? 0.032 : 0.019) + 0.014 * r(), ep: 0.0008 + 0.0004 * r(), sort: 0.0015 }; };
  planter(h, 15000, brinDroit(0.9, 3, 4), poil(0.5), zone, meche, ['#1c120b', '#5f4329']);
  planter(h, 2600, brinDroit(0.9, 3, 4), poil(0.45), zone, meche, ['#4a321e', '#866440']);
  planter(h, 4200, g3, poil(0.6), (u, v) => { const a = Math.abs(u - 0.5); if (a < 0.047 && Math.abs(v - 0.592) < 0.014) return 0; const m = Math.abs(v - 0.62) < 0.012 && a < 0.066 ? 1 : 0, b = v > 0.44 && v < 0.576 && a < 0.115 - (0.56 - v) * 0.25 ? 0.95 : 0, j = v > 0.44 && v < 0.62 && a > 0.1 && a < 0.17 ? 0.08 : 0; return Math.max(m, b, j); }, (p, N, r) => ({ dir: V((p.x - e.x) * 8 + (r() - 0.5) * 0.5, -1, 0.3).addScaledVector(N, 0.5), len: 0.0042 + 0.0034 * r(), ep: 0.00036 }), ['#3c2b1d', '#8f7f6a']);
}
async function pead() {
  const [c, t] = await Promise.all([RealHuman.create(M('g_Male_Adult_04'), { heightM: 1.8, seed: 1 }), RealHuman.create(M('g_Male_Adult_01'), { heightM: 1.79, seed: 1 })]);
  changer(c, 'body', 2048, (r, g, b, u, v) => {
    const l = lum(r, g, b), a = Math.abs(u - 0.5), bras = u < 0.285 || u > 0.715, n = 0.9 + 0.2 * fbm(u * 50, v * 50);
    if (v < 0.17 && (u < 0.2 || u > 0.8)) return [Math.min(255, r * 1.06), g * 1.03, b * 1.1];                                        // mains claires
    if (b > r * 1.35 && b > 60 || (r > g * 1.4 && b > g * 1.2 && r > 70 && v > 0.36 && v < 0.62) || (a < 0.075 && v > 0.36 && v < 0.62 && l > 90 && b > g)) return rayures(v * 0.62 + 0.1, 0.55 + 0.5 * Math.min(1, l / 110));
    if (v > 0.565 && bras) return [l * 0.36 + 4, l * 0.36 + 4, l * 0.38 + 5];                                                        // pantalon noir
    if (v < 0.33 && l > 80 && a > 0.14) return [l * 0.95, l * 0.94, l * 0.9];                                                       // baskets claires
    if (l > 95) return teinte([206, 208, 214], l, 165);                                                                             // capuche et doublure
    return teinte([26, 31, 50], l * n, 42);                                                                                         // veste bleu nuit
  }, (g, S) => {                                                          // veste ouverte : le polo rayé apparaît au milieu
    const y0 = 0.205, y1 = 0.42, N = 200; for (let i = 0; i < N; i++) { const v = y0 + (y1 - y0) * i / N, w = 0.052 + 0.012 * Math.sin(i * 0.05); for (let k = 0; k < 24; k++) { const f = k / 23 * 2 - 1, om = 1 - 0.45 * Math.pow(Math.abs(f), 3), c2 = rayures(v * 0.62 + 0.1, om * (0.86 + 0.16 * fbm(k * 0.5, i * 0.12))); g.fillStyle = `rgb(${c2.map(x => x | 0).join()})`; g.fillRect(S * (0.5 + f * w), S * v, S * w / 11, S * (y1 - y0) / N + 1); } g.fillStyle = 'rgba(8,9,16,.9)'; g.fillRect(S * (0.5 - w) - 7, S * v, 8, 4); g.fillRect(S * (0.5 + w) + 2, S * v, 8, 4); }
  });
  garder(c, 'head', () => false); garder(c, 'opacity', () => false); garder(t, 'body', () => false); visagePead(t);
  t.root.scale.set(0.95, 1.015, 0.98);
  c.root.updateMatrixWorld(true); { const n = c.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)), m = new THREE.MeshStandardMaterial({ color: '#1b1e36', roughness: 0.9, side: THREE.DoubleSide }), g = new THREE.Group(); const c1 = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.125, 0.06, 40, 1, true), m), c2 = new THREE.Mesh(new THREE.CylinderGeometry(0.069, 0.092, 0.034, 40, 1, true, 0.42, 5.44), m); c1.position.copy(n).add(V(0, -0.062, 0.016)); c2.position.copy(n).add(V(0, -0.03, 0.016)); c1.scale.z = 1.0; g.add(c1, c2); g.traverse(o => o.castShadow = o.receiveShadow = true); accrocher(c, g, 'Bip01_Spine2'); } return new Compose(c, t);
}
// Pead au tribunal / en cellule : sweat gris (comme sur la photo de police)
async function peadGris() {
  const h = await RealHuman.create(M('g_Male_Adult_01'), { heightM: 1.79, seed: 1 });
  changer(h, 'body', 1536, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5), tronc = a < 0.18 && v > 0.08, manche = a > 0.18 && v > 0.15 && v < 0.74, n = 0.9 + 0.22 * fbm(u * 60, v * 60);
    if (tronc && Math.hypot(u - 0.497, (v - 0.53)) < 0.045) return [92, 94, 98]; if (tronc || manche) return [116 * n, 118 * n, 122 * n]; if (a > 0.18 && v >= 0.74) return [70 * n, 72 * n, 78 * n]; return [r * 0.95, g * 0.9, b * 0.87]; });
  parPartie(h, 'body', m => { m.normalMap = null; m.needsUpdate = true; }); visagePead(h); return new Acteur(h);
}
const estVisage = (u, v) => Math.hypot((u - 0.5) / 0.19, (v - 0.6) / 0.24) < 1 || v < 0.5;
async function lisa() {
  const h = await RealHuman.create(M('g_Female_Adult_08'), { heightM: 1.66, seed: 4 });
  changer(h, 'head', 1536, (r, g, b, u, v) => { if (u < 0.33 && v < 0.2 && !(u > 0.24 && r + g + b < 330 && v > 0.17)) return; const l = lum(r, g, b), a = Math.abs(u - 0.5), peau = estPeau(r, g, b) && l > 112;
    const frange = v > 0.775 + 0.012 * Math.sin(u * 90) && a < 0.2; if (frange) { const n = 0.6 + 0.9 * fbm(u * 200, v * 9); return [30 * n, 25 * n, 25 * n]; }
    if (!peau || (a > 0.17 && v > 0.62)) { if (l > 118 && a < 0.17) return; const q = l / 62; return [32 * q + 3, 26 * q + 3, 26 * q + 3]; }
    if (Math.hypot(a / 0.058, (v - 0.594) / 0.022) < 1 && r > g * 1.35) return [198, 44, 104];                                        // rouge à lèvres rose
    const fard = Math.max(0, 1 - Math.hypot((a - 0.075) / 0.042, (v - 0.722) / 0.02)); return mix([r * 1.02, g * 0.99, b * 0.98], [92, 60, 58], fard * 0.35); });
  changer(h, 'body', 2048, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5), n = 0.88 + 0.24 * fbm(u * 45, v * 45); if (v > 0.47 && v < 0.735 && a > 0.165) { if (a > 0.455) return; return [128 * n, 62 * n, 34 * n]; }   // blouson camel
    if (a < 0.165 && v > 0.2) { const bord = ss(0.075, 0.1, a) ; const c = bord > 0.5 ? [126, 60, 34] : [196, 122, 78]; const f = v > 0.72 ? [126, 60, 34] : c; const k = Math.min(1.25, 0.55 + l / 260); return [f[0] * k * n, f[1] * k * n, f[2] * k * n]; }
    if (b > r) return [r * 0.42, g * 0.42, b * 0.5]; }, (g, S) => { g.save(); g.translate(S * 0.5, S * 0.468); for (let i = 0; i < 9; i++) { g.fillStyle = 'rgba(206,132,86,.4)'; const q = 1 - i * 0.045; g.fillRect(-S * 0.075 * q, -S * 0.085 * q, S * 0.15 * q, S * 0.13 * q); } g.fillStyle = '#f2ece2'; g.strokeStyle = '#2a1c14'; g.lineWidth = 10; g.font = '900 118px Titre'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.scale(1, -1); g.strokeText('LOVE', 0, 0); g.fillText('LOVE', 0, 0); g.restore(); });
  parPartie(h, 'body', m => { m.roughness = 0.75; });
  meches(h, [36, 30, 30], 1.1, 0.3);
  // cils : bande de l'atlas en haut à droite, trop épaisse une fois rendue opaque
  garder(h, 'opacity', (u, v) => !(u > 0.66 && u < 0.86 && v < 0.4));
  const e = h.headWorld(V(0, 0, 0));
  planter(h, 5200, brinDroit(0.25, 3, 3), poil(0.38), (u, v, p) => { const a = Math.abs(u - 0.5); return v > 0.8 && v < 0.93 && a < 0.19 && p.z > e.z - 0.05 ? 1 : 0; }, (p, N, r) => ({ dir: V((p.x - e.x) * 1.2 + (r() - 0.5) * 0.12, -1, 0.12).addScaledVector(N, 0.18), len: 0.03 + 0.016 * r(), ep: 0.0006, sort: 0.002 }), ['#0f0b0c', '#2c2223']);
  planter(h, 5200, brinDroit(1.6, 3, 5), poil(0.35), (u, v, p) => (p.y > e.y - 0.17 && (p.z < e.z - 0.055 || Math.abs(p.x - e.x) > 0.068) && !estVisage(u, v) ? 1 : 0), (p, N, r) => { const n = fbm(p.x * 30 + 7, p.y * 22 + p.z * 26); return { dir: V((p.x - e.x) * 1.5 + (n - 0.5) * 1.1, -1, (n - 0.5) * 0.9).addScaledVector(N, 0.1 + 0.16 * n), len: 0.05 + 0.03 * r(), ep: 0.0008, sort: 0.003 }; }, ['#0d0a0b', '#2a2122']);
  { const n = h.bones.Bip01_Neck.getWorldPosition(V(0, 0, 0)), o = new THREE.Mesh(new THREE.TorusGeometry(0.0555, 0.0026, 8, 60), new THREE.MeshStandardMaterial({ color: '#a8205f', roughness: 0.6 })); o.position.copy(n).add(V(0, 0.032, 0.012)); o.rotation.x = PI / 2 + 0.28; o.scale.set(1, 1.08, 1.6); accrocher(h, o, 'Bip01_Neck'); }
  return new Acteur(h);
}
async function policier(i) {
  const h = await RealHuman.create(M('police'), { heightM: 1.84 - i * 0.05, seed: 6 + i });
  const jaune = [212, 232, 28];
  changer(h, 'body', 2048, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5); if (estPeau(r, g, b) && v < 0.2) return i ? [r * 0.7, g * 0.62, b * 0.56] : null;
    const gilet = a < 0.2 && v > 0.17 && v < 0.985; const col = l > 90 && v < 0.24;
    if (gilet && !col) { const k = 0.72 + Math.min(0.5, l / 90), dam = (y, h2) => { const w = (v - y) / h2; if (w < 0 || w > 1) return null; const q = (Math.floor(u * 34) + (w > 0.5 ? 1 : 0)) % 2; return q ? [22, 52, 150] : [232, 236, 240]; }; const band = dam(0.3, 0.03) || dam(0.62, 0.034) || dam(0.9, 0.034); const gris2 = (v > 0.4 && v < 0.418) || (v > 0.52 && v < 0.535 ) || (v > 0.955 && v < 0.972); const c = band || (gris2 ? [205, 208, 212] : jaune); return [c[0] * k * 0.86, c[1] * k * 0.86, c[2] * k * 0.86]; }
    if (l > 90 && v > 0.17) return [30, 31, 35]; return [l * 1.05 + 9, l * 1.05 + 10, l * 1.1 + 13]; },
    (g, S) => { g.fillStyle = '#16379a'; g.fillRect(S * 0.385, S * 0.745, S * 0.23, S * 0.066); g.save(); g.translate(S * 0.5, S * 0.78); g.scale(-1, 1); g.fillStyle = '#fff'; g.font = '900 112px Titre'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('POLICE', 0, 0); g.restore(); });
  changer(h, 'head', 1024, (r, g, b, u, v) => { if (u > 0.37 && v > 0.045 && v < 0.105 && u < 0.99) { const q = (Math.floor(u * 60) + Math.floor(v * 45)) % 2; return q ? [235, 237, 240] : [14, 15, 18]; } if (v < 0.33) return; if (i && r > 60 && r > b * 1.1) return [r * 0.66, g * 0.57, b * 0.52]; });
  parPartie(h, 'body', m => { m.roughness = 0.7; }); return new Acteur(h);
}
async function ambulancier() {
  const h = await RealHuman.create(M('plaintiff'), { heightM: 1.77, seed: 9 });
  changer(h, 'body', 1536, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5); if (v < 0.17 && a > 0.3) return; if (v < 0.4 && l > 120 && a > 0.12) return [40, 41, 44]; const n = 0.88 + 0.24 * fbm(u * 40, v * 40); if (a < 0.165 && v > 0.12 && ((v > 0.33 && v < 0.352) || (v > 0.83 && v < 0.85))) return [212, 216, 218]; const k = (0.62 + l / 190) * n; return [22 * k, 74 * k, 54 * k]; });
  parPartie(h, 'body', m => { m.roughness = 0.85; }); return new Acteur(h);
}
async function avocat() {
  const h = await RealHuman.create(M('lawyer'), { heightM: 1.8, seed: 10 });
  changer(h, 'body', 1024, (r, g, b, u, v) => { const l = lum(r, g, b); if (estPeau(r, g, b) || l > 135) return; return [l * 0.42 + 6, l * 0.42 + 6, l * 0.46 + 8]; });
  changer(h, 'head', 1024, (r, g, b, u, v) => { if (v > 0.5 && lum(r, g, b) < 95 && !(Math.abs(u - 0.5) < 0.14 && v < 0.78)) return [186, 180, 166]; });
  const e = h.headWorld(V(0, 0, 0));                                        // perruque d'avocat anglais
  garder(h, 'opacity', () => false);
  planter(h, 2600, boucle(1.6, 0.42, 0.08, 10), poil(0.75), (u, v, p) => { const a = Math.abs(u - 0.5); if (v < 0.5) return 0; const f = Math.hypot((u - 0.5) / 0.235, (v - 0.56) / 0.29); if (f < 1 || p.y < e.y - 0.05) return 0; if (p.z > e.z - 0.05 && p.y < e.y + 0.05) return 0; return 1; }, (p, N, r) => ({ dir: N.clone().multiplyScalar(0.1).add(V((r() - 0.5) * 0.4, -1, -0.5)), len: 0.03, ep: 0.014, sort: 0.008 }), ['#b9b2a2', '#e6e0d2']);
  return new Acteur(h);
}
async function mere() {
  const h = await RealHuman.create(M('g_Female_Adult_02'), { heightM: 1.62, seed: 12 });
  changer(h, 'head', 1024, (r, g, b, u, v) => { if (u < 0.33 && v < 0.2) return; const l = lum(r, g, b); if (l < 100 && r < 150 && !(Math.abs(u - 0.5) < 0.14 && v > 0.45 && v < 0.75)) return teinte([128, 118, 108], l + 14, 62); });
  changer(h, 'body', 1024, (r, g, b, u, v) => { const l = lum(r, g, b); if (estPeau(r, g, b) && l > 110) return; const k = 0.5 + l / 260; return [44 * k, 42 * k, 48 * k]; });
  garder(h, 'opacity', () => false); return new Acteur(h);
}
export async function distribution(scene) {
  await RealHuman.loadClips(['idle', 'walk2', 'slowwalk', 'run2', 'run'], './jeu2/mocap/');
  const n = ['pead', 'gris', 'lisa', 'flic1', 'flic2', 'ambu', 'avocat', 'mere'], L = await Promise.all([pead(), peadGris(), lisa(), policier(0), policier(1), ambulancier(), avocat(), mere()]);
  const A = {}; n.forEach((k, i) => { A[k] = L[i]; scene.add(L[i].root); L[i].visible = false; }); return A;
}
export { policier };
