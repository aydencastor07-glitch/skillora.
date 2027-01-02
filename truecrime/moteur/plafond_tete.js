// Histozy v10 (Le plafond) : mise en place commune (décors, personnages, lumières, caméra, outils de jeu).
import { REGLAGE } from './moody_acteurs.js';
import * as THREE from 'three';
import { V, PI, sin, cos, abs, clamp, L, E, LV, seg, renderer, scene, camera, image, pt, so, he, sp, grade, flou, pFin, local, dl, spot } from './noyau.js';
import { textures, maille, mat, box } from './moody_decor.js';
import { photos, PH } from './hz_photo.js';
import { prises, jouer, trajet, duree, TOUT } from './prises.js';
import { couloir, C } from './tel_decor.js';
import * as D from './plafond_decor.js';
import { troupe as troupeS, eleve } from './hz3_acteurs.js';
import { troupe as troupeC } from './cantine_acteurs.js';
import { troupe as troupeP } from './plafond_acteurs.js';
import { vie } from './vie.js';
import { levres } from './levres.js';
export { THREE, V, PI, sin, cos, abs, clamp, L, E, LV, seg, renderer, scene, camera, image, pt, so, he, sp, grade, flou, pFin, local, dl, maille, mat, box, PH, jouer, trajet, duree, TOUT, C, D, vie };
const Q = new URLSearchParams(location.search), veut = n => !Q.get('s') || Q.get('s').split(',').includes(n);          // ?s=couloir,bureau,cour : ne charger que l'utile
await document.fonts.load('900 40px Titre'); textures(); await photos(renderer); document.body.appendChild(renderer.domElement);
await prises('./plafond_prises.json');
export const A = {}, ACT = [];
const besoin = []; A.EL = [];
const C2 = troupeC(scene, ['heros', 'directeur']);
{ const r = await C2; A.heros = r.heros; A.dir = r.directeur; }
if (veut('couloir')) { const PL = ['A', 'G', 'C', 'F', 'I', 'D', 'H', 'B'].map((type, i) => ({ type, taille: ('GHIK'.includes(type) ? 1.62 : 1.70) + 0.03 * sin(i * 3) })); const S3 = await troupeS(scene, PL); S3.heros.visible = false; A.prof = S3.harris; A.sup = S3.sup; A.EL = S3.classe; }
if (veut('cour')) { const r = await troupeP(scene, ['mere', 'journaliste']); A.mere = r.mere; A.jour = r.journaliste; const { troupe } = await import('./ayala_acteurs.js'); A.cam = (await troupe(scene, ['conducteur'])).conducteur; } else if (veut('mere')) A.mere = (await troupeP(scene, ['mere'])).mere;
[['heros', 1], ['dir', 4.7], ['prof', 8.4], ['sup', 12.1], ['mere', 15.8], ['jour', 19.5], ['cam', 23.2]].forEach(([n, g]) => { if (A[n]) ACT.push([A[n], g]); }); A.EL.forEach((a, i) => ACT.push([a, 27 + i * 3.7]));
for (const [a, g] of ACT) { const po = a.poser.bind(a); a.gr = g; a.poser = (p, f = {}, look, t) => { const [q, r] = vie(t, g, p, f, 1); if (!a.h.face.length) { r.closed = r.raw.EyeBlinkLeft; r.squint = f.squint; } po(q, r, look, t); }; }
export const cacher = () => ACT.forEach(([a]) => { a.visible = false; });
// ---------- décors ----------
export const SET = {};
if (veut('couloir') || veut('mere')) { const CO = SET.couloir = couloir(scene, { platre: 1 }); SET.fis = D.fissure(CO.G); SET.eff = D.effondrement(CO, scene); SET.hor = [-2.6, 5.9, 14.9, 23.9, 32.9, 39.0].map(z => { const h = D.horloge(); h.G.position.set(-0.95, C.h - 0.42, z); CO.G.add(h.G); return h; }); SET.son = D.sonnerie(); SET.son.G.position.set(-C.l + 0.005, 2.48, 41.45); CO.G.add(SET.son.G); SET.arm = D.armoire(CO); SET.seau = D.seau(); SET.seau.position.set(0.9, 0, 11.2); SET.seau.rotation.y = 0.4; SET.pan = D.panneauSol(); CO.G.add(SET.seau, SET.pan); SET.bal = D.balai(); scene.add(SET.bal); }
SET.pou = D.poussiere(scene); SET.nu = D.nuages(scene); SET.cles = D.trousseau(); scene.add(SET.cles.G);
if (veut('bureau')) { SET.bureau = D.bureauDir(scene); SET.photo = D.photo(); SET.rap = D.rapport(); SET.bureau.G.add(SET.photo, SET.rap); }
if (veut('cour')) { const { cour, X0 } = await import('./arrestation_decor.js'); SET.cour = cour(scene); SET.X0 = X0; SET.mic = D.micro(); SET.tv = D.cameraTV(); scene.add(SET.mic, SET.tv); }
if (veut('foule')) { const { cour, X0 } = await import('./arrestation_decor.js'); if (!SET.cour) { SET.cour = cour(scene); SET.X0 = X0; } const { foule } = await import('./gymnase_foule.js'); SET.foule = await foule(scene, 300); }
export function lieu(n) { if (SET.couloir) SET.couloir.G.visible = n === 'couloir'; if (SET.bureau) SET.bureau.G.visible = n === 'bureau'; if (SET.cour) SET.cour.G.visible = n === 'cour'; if (SET.foule) SET.foule.G.visible = false; for (const o of [SET.bal, SET.mic, SET.tv]) if (o) o.visible = false; SET.cles.G.visible = false; SET.pou.m.visible = false; SET.nu.o.visible = false; scene.fog = null; }
// ---------- lumières ----------
const PL_ = (c, d, o) => pt(3, o.fc || '#fff6ee', o.f ?? 0.9, camera.position.x + (o.fx ?? 0), camera.position.y + 0.25, camera.position.z, d);
export function lumC(c, o = {}) { scene.background = PH.fond; scene.backgroundIntensity = 1.15; scene.environment = PH.envInt; const k = o.k ?? 1; scene.environmentIntensity = 0.42 * k; so(o.soc || '#fff1d8', (o.so ?? 3.6) * k, V(1, o.sy ?? 0.72, -0.28), V(0, 0.8, c.z), 9); he('#e2edfa', '#8fa3b8', 0.55 * k); [-3.4, 0, 3.4].forEach((d, i) => pt(i, '#eef5ff', 2.6 * k, -0.3, 2.62, c.z + d, 9)); PL_(c, 4, o); grade({ e: o.e ?? 0.98, s: o.s ?? 1.06, o: [0.95, 0.99, 1.06], l: [1.0, 1, 1.0], v: o.v ?? 0.26, h: 0.14, g: 0.02, n: 0.5 }); }
export function lumB(o = {}) { scene.background = PH.fond; scene.backgroundIntensity = 1.3; scene.environment = PH.envInt; scene.environmentIntensity = 0.34; so('#ffe3b8', 5.2, V(0.35, 0.62, -1), V(D.BX, 0.6, -0.5), 5); he('#d9e2ee', '#6a4a40', 0.50); pt(0, '#ffd9a0', 1.4, D.BX - 0.68, 1.02, -0.80, 4); pt(1, '#fff0dc', 3.2, D.BX + 0.6, 2.6, 0.6, 7); pt(2, '#fff0dc', 2.2, D.BX - 1.3, 2.5, 0.9, 7); PL_(0, 4, o); grade({ e: o.e ?? 1.0, s: 1.04, o: [0.97, 0.98, 1.04], l: [1.02, 1, 0.97], v: 0.34, h: 0.18, g: 0.02, n: 0.5 }); }
export function lumD(c, o = {}) { scene.background = PH.fond; scene.backgroundIntensity = 1; scene.environment = PH.env; scene.environmentIntensity = o.env ?? 0.62; so('#ffe9c8', o.so ?? 4.0, V(o.dx ?? -0.55, 0.72, o.dz ?? 0.62), V(c.x, 0.8, c.z), o.r ?? 9); he('#cfe0f2', '#8a8478', 0.72); pt(0, '#fff', 0, 0, 0, 0); pt(1, '#fff', 0, 0, 0, 0); pt(2, '#fff', 0, 0, 0, 0); PL_(0, 5, o); grade({ e: o.e ?? 1.0, s: o.s ?? 1.05, o: [0.97, 0.99, 1.03], l: [1.02, 1, 0.98], v: 0.28, h: 0.2, g: 0.02, n: 0.48 }); }
// ---------- caméra et outils ----------
const UP = V(0, 1, 0);
export function vue(p, c, fov = 42, roul = 0, ouv = 0.0045, foc = null) { camera.position.copy(p); camera.up.copy(UP); camera.lookAt(c); camera.rotateZ(roul); camera.fov = fov; camera.near = 0.04; camera.updateProjectionMatrix(); camera.updateMatrixWorld(true); pFin.uniforms.ouv.value = ouv; pFin.uniforms.foc.value = foc ?? p.distanceTo(c); }
// trajectoire de caméra : clés [t, position, cible, fov, roulis, mise au point (point)] reliées par des courbes douces ; aucune coupure
export function rail(t, K) { let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++; const a = K[Math.max(0, i - 1)], b = K[i], c = K[i + 1], d = K[Math.min(K.length - 1, i + 2)], h = c[0] - b[0], u = clamp((t - b[0]) / h); const H = (x0, x1, x2, x3) => { const s1 = x2 - x1, s0 = a === b ? 0 : (x1 - x0) / (b[0] - a[0]) * h, s2 = c === d ? 0 : (x3 - x2) / (d[0] - c[0]) * h, mm = (p, q) => p * q <= 0 ? 0 : Math.sign(p) * Math.min(Math.abs(p + q) / 2, 2.2 * Math.abs(p), 2.2 * Math.abs(q)), m1 = mm(s0, s1), m2 = mm(s1, s2), u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * x1 + (u3 - 2 * u2 + u) * m1 + (-2 * u3 + 3 * u2) * x2 + (u3 - u2) * m2; }, W = k => V(H(a[k].x, b[k].x, c[k].x, d[k].x), H(a[k].y, b[k].y, c[k].y, d[k].y), H(a[k].z, b[k].z, c[k].z, d[k].z)), N = (k, df) => H(a[k] ?? df, b[k] ?? df, c[k] ?? df, d[k] ?? df); const p = W(1), q = W(2); return [p, q, N(3, 42), N(4, 0)]; }
export const main = (p, f, n, doigts = [0.2, 0.24, 0.3, 0.35], pouce = [0.3, 0.2], coude = V(0, -1, 0), o = {}) => ({ p, f, n, doigts, pouce, coude, ...o });
export const POING = [[1.3, 1.5, 0.9], [1.35, 1.5, 0.9], [1.4, 1.5, 0.9], [1.4, 1.5, 0.9]], INDEX = [[-0.15, -0.75, -0.45], [1.2, 1.4, 0.8], [1.3, 1.4, 0.8], [1.3, 1.4, 0.8]];
export const os = (a, n) => a.h.bones['Bip01_' + n].getWorldPosition(V(0, 0, 0));
export const DIT = await (await fetch('plafond_levres.json?' + Math.random())).json(), dire = (q, t, f = {}, force = 1.2) => ({ ...f, raw: levres(DIT[q], t, { force }) }), parle = (q, t) => { const m = DIT[q].mots; return t > m[0][1] - 0.05 && t < m[m.length - 1][2] + 0.10; };
export const jeu = (a, nom, t, P, ry, o, f, look, T, w) => jouer(a, nom, t, P, ry, { lookW: 0.6, ...o, mo: [...(o.de && o.de[2] > 0.002 ? [{ clip: o.de[0], mode: 'abs', t: o.de[1], k: Math.min(1, o.de[2]), w: w || TOUT, hipMix: 1 }] : []), ...(o.mo || [])] }, f, look, w || TOUT, T); // o.de = [prise d'avant, son temps, poids] : fondu entre deux prises
REGLAGE.fondu = true; // une main qui part ou arrive glisse en ligne continue (pas de saut)
// distance entre p et le vêtement d'un acteur dans la direction d
const RC = new THREE.Raycaster();
export function surface(a, p, d, def = 0.3) { const L_ = []; a.root.updateMatrixWorld(true); a.root.traverse(o => { if (o.isSkinnedMesh && o.visible && /body/i.test((Array.isArray(o.material) ? o.material[0] : o.material).name || 'body')) { o.boundingSphere = null; o.boundingBox = null; o.computeBoundingSphere(); L_.push(o); } }); RC.set(p, d.clone().normalize()); RC.near = 0; RC.far = 0.9; const h = RC.intersectObjects(L_, false)[0]; return h ? h.distance : def; }
// clé pincée entre le pouce et l'index : pose le trousseau dans la main ; renvoie la position de la clé
export const PINCE = { doigts: [[0.75, 0.85, 0.35], [1.15, 1.25, 0.7], [1.25, 1.35, 0.8], [1.3, 1.4, 0.8]], pouce: [0.35, 0.35] };
export function tenirCles(a, s, t, f = 1, dir = null) { a.root.updateMatrixWorld(true); const S = s.toUpperCase(), r = a.repere(s), w = n => os(a, S + '_' + n), i2 = w('Finger12'), p2 = w('Finger02'), G = SET.cles.G; G.visible = true; G.position.copy(i2).lerp(p2, 0.5).addScaledVector(r.f, 0.004); const Z = (dir || r.f).clone().normalize(), Y = V(0, 1, 0).addScaledVector(Z, -Z.y).normalize(), X = Y.clone().cross(Z); G.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z)); SET.cles.bouge(t, f); G.updateMatrixWorld(true); return G.position; }
// image finale avec flou de mouvement ; etape(t) pose tout ; coupes : instants où l'image saute (pas de flou à cheval)
export function monter(etape, coupes = []) { window.etape = etape; window.frame = t => { const h = 1 / 60, t0 = coupes.some(c => t - h < c && t >= c) ? t : Math.max(0, t - h); etape(t0); flou.vp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); const M0 = ACT.map(([a]) => a.visible ? a.root.matrixWorld.clone() : null); etape(t); const M = ACT.map(([a], i) => [a, M0[i]]).filter(([a, m]) => a.visible && m).sort((x, y) => camera.position.distanceTo(x[0].root.position) - camera.position.distanceTo(y[0].root.position)).slice(0, 10); flou.on = !window.NET; flou.force = 0.9; flou.objets = M.map(([a, m]) => ({ inv: a.root.matrixWorld.clone().invert(), prev: m, min: V(-0.6, -0.02, -0.75).divideScalar(a.root.scale.x), max: V(0.6, 2.05, 0.75).divideScalar(a.root.scale.x) })); image(t); return renderer.domElement.toDataURL('image/jpeg', 0.95).split(',')[1]; }; }
