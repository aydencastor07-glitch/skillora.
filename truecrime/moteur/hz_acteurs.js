// Histozy v1 : distribution. Le héros (heros.js), le pilote (combinaison orange, casque blanc), le policier (gilet jaune, plaque « PC HAYES »), la petite fille.
import * as THREE from 'three';
import { RealHuman, Acteur, V, fbm, planter, brinDroit, poil, changer, parPartie, grossir, lum, mix, ss, estPeau, accrocher } from './moody_acteurs.js';
import { maille, mat, rb, toile } from './moody_decor.js';
import { policier } from './pead_acteurs.js';
import { heros } from './heros.js';
import { casque, poserCasque, casquette } from './hz_decor.js';
import { usure } from './hz_photo.js';
const PI = Math.PI;
async function pilote() {
  const h = await RealHuman.create('./jeu2/models/plaintiff.glb', { heightM: 1.78, seed: 9 });
  changer(h, 'body', 2048, (r, g, b, u, v) => { const l = lum(r, g, b), a = Math.abs(u - 0.5), n = 0.86 + 0.28 * fbm(u * 40, v * 40); if (v < 0.17 && a > 0.3) { const k = 0.6 + l / 400; return [44 * k, 46 * k, 48 * k]; } const k = (0.62 + l / 210) * n, s = ss(0.5, 0.72, fbm(u * 9 + 3, v * 9)); if (a < 0.165 && ((v > 0.33 && v < 0.352) || (v > 0.83 && v < 0.85))) return [214 * n, 216 * n, 208 * n]; if (a < 0.006 && v < 0.5) return [60, 60, 60]; return mix([222 * k, 92 * k, 22 * k], [60, 48, 40], s * 0.55); });
  changer(h, 'head', 1024, (r, g, b, u, v) => { if (v < 0.3) return; const s = ss(0.5, 0.7, fbm(u * 14 + 2, v * 14 + 8)); return mix([r, g, b], [52, 44, 40], s * 0.62); });
  parPartie(h, 'body', m => { m.roughness = 0.85; }); const a = new Acteur(h); a.casque = casque(h, accrocher, { fond: '#e9e9e4', bande: '#20457c', releve: true, taille: 0.95, dz: 0.012, dy: -0.012 }); return a;
}
async function agent() {
  const a = await policier(0), h = a.h; h.root.updateMatrixWorld(true); const o = h.bones.Bip01_Spine2.getWorldPosition(V(0, 0, 0)), e = h.headWorld(V(0, 0, 0));
  // plaque nominative : on cherche la surface du gilet devant la poitrine
  const rc = new THREE.Raycaster(V(-0.085, e.y - 0.355, 1), V(0, 0, -1)); let z = 0.17, n = V(0, 0.15, 1); for (const m of h.meshes) { m.updateMatrixWorld(true); const p = V(0, 0, 0), g = m.geometry, I = g.index.array, T = [V(0, 0, 0), V(0, 0, 0), V(0, 0, 0)], hit = V(0, 0, 0); for (let i = 0; i < I.length; i += 3) { for (let k = 0; k < 3; k++) { m.getVertexPosition(I[i + k], T[k]); T[k].applyMatrix4(m.matrixWorld); } if (rc.ray.intersectTriangle(T[0], T[1], T[2], false, hit) && hit.z > z - 0.09) { z = Math.max(z === 0.17 ? -1 : z, hit.z); } } }
  const t = toile(900, 300, (g, w, hh) => { g.fillStyle = '#0d1016'; g.fillRect(0, 0, w, hh); g.strokeStyle = '#cfd4da'; g.lineWidth = 12; g.strokeRect(10, 10, w - 20, hh - 20); g.fillStyle = '#fff'; g.font = '900 150px Titre'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('PC HAYES', w / 2, hh / 2 + 8); });
  const G = new THREE.Group(); G.position.set(-0.085, e.y - 0.355, z + 0.008); G.rotation.set(-0.06, -0.22, 0); maille(rb(0.124, 0.043, 0.008, 0.003), mat('#0d1016', 0.4), 0, 0, 0, G); const p = maille(new THREE.PlaneGeometry(0.12, 0.04), new THREE.MeshStandardMaterial({ map: t, roughness: 0.4 }), 0, 0, 0.0045, G); p.castShadow = false; accrocher(h, G, 'Bip01_Spine2'); a.plaque = p; const C = casquette(); C.position.copy(e); accrocher(h, C); return a;
}
async function fille() {   // la petite Emily : longs cheveux bruns, chemise d'hôpital
  const h = await RealHuman.create('./jeu2/models/kid.glb', { heightM: 1.24, seed: 5 });
  changer(h, 'body', 1024, (r, g, b, u, v) => { if (estPeau(r, g, b) && r > b * 1.15) return; const l = lum(r, g, b), k = 0.75 + l / 420, pois = Math.hypot((u * 34) % 1 - 0.5, (v * 34) % 1 - 0.5) < 0.17; return pois ? [150 * k, 190 * k, 214 * k] : [226 * k, 232 * k, 236 * k]; });
  h.root.updateMatrixWorld(true); const e = h.headWorld(V(0, 0, 0)), tete = (p) => p.y > e.y + 0.052 || p.z < e.z - 0.062;
  planter(h, 22000, brinDroit(0.5, 3, 5), poil(0.42), (u, v, p) => p.z < e.z - 0.055 && p.y > e.y - 0.05 || p.y > e.y + 0.092 ? 1 : 0, (p, N, r) => { const s = Math.sign(p.x - e.x + 0.004) || 1, n = fbm(p.x * 40 + 3, p.z * 40); return { dir: V(s * (0.34 + 0.35 * n), -0.95, 0.02 + (n - 0.5) * 0.34).addScaledVector(N, 0.42), len: 0.10 + 0.05 * r() + 0.1 * Math.max(0, e.y + 0.05 - p.y) * 8, ep: 0.0007, sort: 0.002 }; }, ['#2c1a10', '#5a3822']);
  return new Acteur(h);
}
export async function troupe(scene) {
  await RealHuman.loadClips(['idle', 'walk2', 'slowwalk', 'run2', 'run'], './jeu2/mocap/');
  const [h, p, f, k] = await Promise.all([heros(), pilote(), agent(), fille()]); h.casque = poserCasque(h.h, accrocher); h.casque.visible = false; for (const [a, o] of [[h, { ech: 9, sale: 0.35, bas: 0.12, grain: 0.4 }], [p, { ech: 9, sale: 0.3, bas: 0.2, grain: 0.25 }], [f, { ech: 9, sale: 0.3, bas: 0.08, grain: 0.2 }]]) for (const m of a.h.meshes) if (/body/i.test(m.material.name || m.name)) usure(m.material, o);
  for (const a of [h, p, f, k]) { scene.add(a.root); a.visible = false; } return { heros: h, pilote: p, agent: f, fille: k };
}
export { agent, fille };
