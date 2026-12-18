// Voitures détaillées faites main (citadine, police britannique). Avance vers +x, conduite à droite (côté -z).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const m = (c, r = 0.8, me = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: me });
function maille(geo, mat, x = 0, y = 0, z = 0, parent) {
  const o = new THREE.Mesh(geo, mat); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; if (parent) parent.add(o); return o;
}
const rb = (w, h, d, r) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2 - 1e-3, h / 2 - 1e-3, d / 2 - 1e-3));

function profil(pts) {   // pts : [x,y] ou ['q',cx,cy,x,y] (courbe)
  const s = new THREE.Shape(); s.moveTo(pts[0][0], pts[0][1]);
  for (const p of pts.slice(1)) p[0] === 'q' ? s.quadraticCurveTo(p[1], p[2], p[3], p[4]) : s.lineTo(p[0], p[1]);
  s.closePath(); return s;
}
function extrude(shape, largeur, bev = 0.12) {
  const g = new THREE.ExtrudeGeometry(shape, { depth: largeur - 2 * bev, bevelEnabled: true, bevelThickness: bev, bevelSize: bev * 0.8, bevelSegments: 6, curveSegments: 18 });
  g.translate(0, 0, -(largeur - 2 * bev) / 2); return g;
}

export function voiture(coul = '#8b9198', type = 'citadine') {
  const g = new THREE.Group(); const police = type === 'police'; const noirTmp = null;
  const L = police ? 4.5 : 3.95, Wd = 1.74, sx = L / 3.95;
  const noir = m('#141414', 0.7), chrome = m('#d6d9dc', 0.2, 0.9);
  const peinture = new THREE.MeshPhysicalMaterial({ color: coul, roughness: 0.32, metalness: 0.45, clearcoat: 1, clearcoatRoughness: 0.12 });
  // caisse basse (jusqu'à la ceinture de caisse) au profil arrondi
  const caisse = profil([[-1.97 * sx, 0.36], [1.92 * sx, 0.36], ['q', 2.03 * sx, 0.38, 2.02 * sx, 0.62], ['q', 2.0 * sx, 0.82, 1.7 * sx, 0.86],
    [0.95 * sx, 0.97], [-1.86 * sx, 0.99], ['q', -2.0 * sx, 0.97, -2.0 * sx, 0.8], ['q', -2.02 * sx, 0.55, -1.97 * sx, 0.36]]);
  maille(extrude(caisse, Wd), peinture, 0, 0, 0, g);
  // habitacle : toit, montants, vitres transparentes (on voit le conducteur)
  const verre = new THREE.MeshPhysicalMaterial({ color: '#b9cad6', roughness: 0.02, metalness: 0.0, transparent: true, opacity: 0.22, clearcoat: 1, side: THREE.DoubleSide, depthWrite: false });
  const ligne = (x0, y0, x1, y1, ep, z, mat, larg) => {          // barre de (x0,y0) à (x1,y1)
    const L2 = Math.hypot(x1 - x0, y1 - y0); const o = maille(new THREE.BoxGeometry(L2, ep, larg), mat, (x0 + x1) / 2, (y0 + y1) / 2, z, g);
    o.rotation.z = Math.atan2(y1 - y0, x1 - x0); return o;
  };
  const xa = 0.93 * sx, xt = 0.12 * sx, xr = -1.3 * sx, xc = -1.84 * sx, yb = 0.98, yt = 1.45;
  const toit = maille(rb((xt - xr) + 0.12, 0.07, Wd - 0.02, 0.035), peinture, (xt + xr) / 2, yt, 0, g);
  ligne(xa, yb, xt, yt, 0.012, 0, verre, Wd - 0.12).renderOrder = 3;                  // pare-brise
  ligne(xr, yt, xc, yb + 0.03, 0.012, 0, verre, Wd - 0.12).renderOrder = 3;           // lunette arrière
  for (const s of [-1, 1]) {
    const z = s * (Wd / 2 - 0.05);
    ligne(xa, yb, xt, yt, 0.07, z, peinture, 0.08);                                     // montant A
    ligne(xr, yt, xc, yb + 0.03, 0.09, z, peinture, 0.08);                              // montant C
    maille(new THREE.BoxGeometry(0.08, yt - yb, 0.06), noir, -0.55 * sx, (yb + yt) / 2, z, g);   // montant B
    const sv = new THREE.Shape(); sv.moveTo(xa - 0.05, yb + 0.01); sv.lineTo(xt + 0.02, yt - 0.03); sv.lineTo(xr - 0.02, yt - 0.03); sv.lineTo(xc + 0.08, yb + 0.04); sv.closePath();
    const vs = new THREE.Mesh(new THREE.ShapeGeometry(sv), verre); vs.position.z = s * (Wd / 2 - 0.04); vs.renderOrder = 3; g.add(vs);
    ligne(xa - 0.05, yb, xc + 0.08, yb + 0.03, 0.03, s * (Wd / 2 - 0.03), chrome, 0.02);  // jonc chromé
  }
  // intérieur sombre : sièges, tableau de bord, volant (à droite = -z)
  const sieges = m('#2a2c30', 0.9);
  for (const z of [-0.4, 0.4]) { maille(rb(0.5, 0.14, 0.5, 0.05), sieges, -0.15, 0.62, z, g); const dos = maille(rb(0.14, 0.62, 0.5, 0.05), sieges, -0.45, 0.95, z, g); dos.rotation.z = 0.18; maille(rb(0.1, 0.18, 0.3, 0.04), sieges, -0.58, 1.33, z, g); }
  maille(rb(0.5, 0.2, Wd - 0.15, 0.05), m('#222326', 0.8), 0.68 * sx, 0.9, 0, g);
  const volant = new THREE.Group(); volant.position.set(0.36 * sx, 1.0, -0.4); volant.rotation.z = -0.95; g.add(volant);
  const vr = maille(new THREE.TorusGeometry(0.17, 0.022, 10, 28), m('#111', 0.6), 0, 0, 0, volant); vr.rotation.y = Math.PI / 2;
  g.userData.volant = volant;
  // pare-chocs, bas de caisse, passages de roue noirs
  maille(rb(0.22, 0.26, Wd + 0.04, 0.08), noir, 1.95 * sx, 0.47, 0, g);
  maille(rb(0.22, 0.26, Wd + 0.04, 0.08), noir, -1.95 * sx, 0.5, 0, g);
  for (const s of [-1, 1]) maille(rb(2.1 * sx, 0.1, 0.06, 0.03), noir, 0, 0.42, s * (Wd / 2 + 0.01), g);
  const roues = [];
  for (const [x, z] of [[-1.28, 1], [1.28, 1], [-1.28, -1], [1.28, -1]]) {
    const arche = maille(new THREE.TorusGeometry(0.44, 0.05, 8, 24, Math.PI), noir, x * sx, 0.36, z * (Wd / 2 + 0.01), g);
    const r = new THREE.Group(); r.position.set(x * sx, 0.35, z * (Wd / 2 - 0.12)); g.add(r);
    const pneu = maille(new THREE.TorusGeometry(0.27, 0.085, 14, 32), m('#161616', 0.85), 0, 0, 0, r);
    const jante = maille(new THREE.CylinderGeometry(0.22, 0.22, 0.16, 32), chrome, 0, 0, 0, r); jante.rotation.x = Math.PI / 2;
    for (let i = 0; i < 5; i++) { const b = maille(new THREE.BoxGeometry(0.05, 0.36, 0.02), m('#8e9399', 0.3, 0.8), 0, 0, z * 0.085, r); b.rotation.z = i * Math.PI * 2 / 5; }
    maille(new THREE.CylinderGeometry(0.05, 0.05, 0.18, 16), m('#5a5d61', 0.4, 0.8), 0, 0, 0, r).rotation.x = Math.PI / 2;
    roues.push(r);
  }
  g.userData.roues = roues;
  // phares avant (forme), calandre, logo neutre, feux arrière, plaques UK
  for (const s of [-1, 1]) {
    const ph = maille(rb(0.1, 0.13, 0.4, 0.05), new THREE.MeshStandardMaterial({ color: '#fdfaf0', emissive: '#fff1c4', emissiveIntensity: 0.6, roughness: 0.05 }), 1.98 * sx, 0.72, s * 0.58, g);
    maille(rb(0.08, 0.16, 0.34, 0.05), new THREE.MeshStandardMaterial({ color: '#a50f18', emissive: '#5a0006', roughness: 0.1 }), -2.0 * sx, 0.86, s * 0.62, g);
    maille(rb(0.14, 0.07, 0.12, 0.03), peinture, 0.62 * sx, 1.03, s * (Wd / 2 + 0.06), g);                // rétros
    maille(new THREE.BoxGeometry(0.15, 0.03, 0.02), chrome, -0.2 * sx, 0.84, s * (Wd / 2 + 0.01), g);       // poignées
    maille(new THREE.BoxGeometry(0.15, 0.03, 0.02), chrome, -1.05 * sx, 0.84, s * (Wd / 2 + 0.01), g);
    maille(new THREE.BoxGeometry(0.005, 0.5, 0.01), m('#2b2b2b', 0.6), -0.62 * sx, 0.68, s * (Wd / 2 + 0.003), g); // jointure de porte
  }
  maille(rb(0.06, 0.14, 0.7, 0.03), m('#1a1a1a', 0.5), 2.0 * sx, 0.58, 0, g);                       // calandre
  maille(new THREE.BoxGeometry(0.02, 0.11, 0.52), m('#f6f6f2', 0.4), 2.07 * sx, 0.43, 0, g);         // plaque avant blanche
  maille(new THREE.BoxGeometry(0.02, 0.11, 0.52), m('#f3c51a', 0.4), -2.07 * sx, 0.5, 0, g);         // plaque arrière jaune
  if (police) {
    for (let i = 0; i < 9; i++) for (const s of [-1, 1]) for (const r of [0, 1]) maille(new THREE.BoxGeometry(0.42, 0.16, 0.012), m((i + r) % 2 ? '#1f4fc4' : '#f4d41b', 0.45), -1.75 * sx + i * 0.44, 0.58 + r * 0.16, s * (Wd / 2 + 0.012), g);
    const rampe = new THREE.Group(); rampe.position.set(-0.6, 1.52, 0); g.add(rampe);
    maille(rb(0.28, 0.08, 1.1, 0.03), m('#222', 0.5), 0, 0, 0, rampe);
    const bleu = new THREE.MeshStandardMaterial({ color: '#2a63ff', emissive: '#1b45ff', emissiveIntensity: 0, roughness: 0.2 });
    const l1 = maille(rb(0.24, 0.1, 0.42, 0.04), bleu, 0, 0.07, -0.27, rampe), l2 = maille(rb(0.24, 0.1, 0.42, 0.04), bleu.clone(), 0, 0.07, 0.27, rampe);
    g.userData.gyros = [l1, l2];
  }
  return g;
}
export function rouler(v, distance) { v.userData.roues.forEach(r => r.rotation.z = -distance / 0.35); }
export function gyrophares(v, t) { (v.userData.gyros || []).forEach((l, i) => { l.material.emissiveIntensity = (Math.sin(t * 18 + i * Math.PI) > 0) ? 3 : 0.1; }); }
