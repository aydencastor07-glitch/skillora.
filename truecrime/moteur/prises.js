// Prises : vraie capture de mouvement (CMU) sur TOUT le corps, avec le vrai déplacement au sol. Une prise = nom du fichier tel_prises.json (outil jeu2/tools/suite.py).
import * as THREE from 'three';
import { RealHuman } from '../../jeu2/js/rig.js';
import { V } from './moody_acteurs.js';
export const TOUT = { pelvis: 1, spineAbs: 1, legs: 1, arms: 1, root: 1, headAbs: 0.35 };
export async function prises(url) { const P = await (await fetch(url + '?' + Math.random())).json(); Object.assign(RealHuman.clips, P); return P; }
const ech = (c, t, k) => { const f = Math.min(c.frames - 1.001, Math.max(0, t * c.fps)), i = Math.floor(f), u = f - i; return c.p[i * 3 + k] * (1 - u) + c.p[i * 3 + 3 + k] * u; };
export const duree = nom => (RealHuman.clips[nom].frames - 1) / RealHuman.clips[nom].fps;
// position du bassin (monde) pour la prise « nom » à l'instant t, partie de P0 avec le cap ry
export function trajet(a, nom, t, P0, ry) { const c = RealHuman.clips[nom], k = a.h.pelvisY * a.root.scale.y, x = ech(c, t, 0) * k, z = ech(c, t, 2) * k, s = Math.sin(ry), q = Math.cos(ry); return V(P0.x + x * q + z * s, P0.y || 0, P0.z - x * s + z * q); }
// hauteur du sol : les prises n'ont pas toutes le même zéro ; on relève le pied à chaque appui et on corrige en douceur entre deux appuis (SOL0 = hauteur de l'os des orteils, pied posé)
const SOL0 = 0.022, SOLS = new Map();
function sol(a, nom, t) { const cle = a.root.uuid + nom; let P = SOLS.get(cle); if (!P) { const c = RealHuman.clips[nom], F = 60, Y = [[], []], n = Math.floor((c.frames - 1) / c.fps * F), p0 = a.root.position.clone(); a.root.position.set(0, 0, 0); for (let i = 0; i <= n; i++) { a.poser({ mo: [{ clip: nom, mode: 'abs', t: i / F, k: 1, w: TOUT }] }, {}, null, i / F); a.root.updateMatrixWorld(true); ['L', 'R'].forEach((s, k) => Y[k].push(a.h.bones['Bip01_' + s + '_Toe0'].getWorldPosition(V(0, 0, 0)).y)); } a.root.position.copy(p0); P = []; for (const y of Y) for (let i = 0; i <= n; i++) { let m = y[i] < 0.075; for (let j = Math.max(0, i - 6); j <= Math.min(n, i + 6); j++) if (y[j] < y[i]) m = false; if (m) P.push([i / F, y[i] - SOL0]); } P.sort((x, y) => x[0] - y[0]); if (!P.length) P.push([0, 0]); SOLS.set(cle, P); }
  if (t <= P[0][0]) return P[0][1]; for (let i = 1; i < P.length; i++) if (t < P[i][0]) { const u = (t - P[i - 1][0]) / (P[i][0] - P[i - 1][0]), v = u * u * (3 - 2 * u); return P[i - 1][1] * (1 - v) + P[i][1] * v; } return P[P.length - 1][1]; }
// pose l'acteur ; o : réglages en plus (mains, tête…), w : poids des parties prises sur l'acteur réel
export function jouer(a, nom, t, P0, ry, o = {}, f = {}, look = null, w = TOUT, T = t) { const p = trajet(a, nom, t, P0, ry); if (o.sol !== 0) { const w0 = o.de && o.de[2] > 0.002 ? Math.min(1, o.de[2]) : 0; p.y -= sol(a, nom, t) * (1 - w0) + (w0 ? sol(a, o.de[0], o.de[1]) * w0 : 0); } a.visible = true; a.root.position.copy(p); a.root.rotation.set(0, ry, 0); a.root.updateMatrixWorld(true); a.poser({ lookW: 0.5, ...o, mo: [{ clip: nom, mode: 'abs', t, k: 1, w }, ...(o.mo || [])] }, f, look, T); return p; }

// ---------- téléphone tenu dans la main droite : prise calculée (1 900 points de peau testés, aucun doigt ne traverse l'appareil) ----------
const XT = [0.1, 1.39, 0.1, -0.0163, 0.0149, 0.5, 0.9, 1, 0.5918, -0.2, -0.1654, -0.2, -0.2, -0.229, 0.25, 0.1805, -0.1735, -0.1752, 0.2311], wp = o => o.getWorldPosition(V(0, 0, 0));
export const PRISE_TEL = { k: 0, doigts: [0, 1, 2, 3].map(i => [XT[0] + XT[9 + i], XT[1] + XT[13 + i], XT[2]]), pouce: [XT[6], XT[7], XT[8]], ecart: 0.015 };
// à appeler une fois par acteur : mémorise la place du téléphone par rapport à l'os de la main ; renvoie la fonction qui le pose à chaque image
export function tenirTel(a, T, w, h) {
  const s = 'r', B = n => a.h.bones['Bip01_R_' + n]; a.root.updateMatrixWorld(true); a.doigts(s, PRISE_TEL); a.root.updateMatrixWorld(true);
  const r = a.repere(s), K1 = V(0, 0, 0), K2 = V(0, 0, 0); for (const n of [1, 2, 3, 4]) { K1.add(wp(B('Finger' + n)).multiplyScalar(0.25)); K2.add(wp(B('Finger' + n + '1')).multiplyScalar(0.25)); }
  const X = K2.clone().sub(K1).normalize(), Y = r.th.clone().addScaledVector(X, -r.th.dot(X)).normalize(), Z = X.clone().cross(Y); if (Z.dot(r.n) < 0) Z.negate();
  const Zt = Z.clone().multiplyScalar(Math.cos(XT[5])).addScaledVector(X, Math.sin(XT[5])), Xt = X.clone().multiplyScalar(Math.cos(XT[5])).addScaledVector(Z, -Math.sin(XT[5])), Yt = Zt.clone().cross(Xt); Zt.applyAxisAngle(Xt, XT[17]); Yt.applyAxisAngle(Xt, XT[17]); Xt.applyAxisAngle(Zt, XT[18]); Yt.applyAxisAngle(Zt, XT[18]);
  const q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(Xt, Yt, Zt)), p = K2.clone().addScaledVector(Xt, XT[3] - w / 2).addScaledVector(Zt, XT[4]).addScaledVector(Yt, Y.dot(Yt) * 0.012), M = B('Hand').matrixWorld.clone().invert().multiply(new THREE.Matrix4().compose(p, q, V(1, 1, 1))), R = new THREE.Matrix4(), e = V(0, 0, 0);
  return () => { a.root.updateMatrixWorld(true); R.multiplyMatrices(B('Hand').matrixWorld, M).decompose(T.position, T.quaternion, e); T.visible = true; T.updateMatrixWorld(true); };
}
