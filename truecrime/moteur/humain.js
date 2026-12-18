// Humain réaliste fait main : tête sculptée (sphère déformée + couleurs par sommet),
// yeux avec paupières/iris/pupille/reflet, oreilles, barbe de 3 jours peinte, corps en volumes
// effilés (torse en révolution, bras/jambes coniques, mains avec doigts, baskets à semelle).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const m = (c, r = 0.8, me = 0) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: me });
function maille(geo, mat, x = 0, y = 0, z = 0, parent) {
  const o = new THREE.Mesh(geo, mat); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; if (parent) parent.add(o); return o;
}
const g = (d, s) => Math.exp(-(d * d) / (2 * s * s));
const lisse = (a, b, v) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const cone = (r1, r2, h, seg = 20) => new THREE.CylinderGeometry(r1, r2, h, seg);

// ---------- sculpture de la tête (unités : sphère de rayon 1, face vers +z) ----------
function deforme(x, y, z, o) {
  let X = x * 0.8, Y = y * (1 - 0.05 * lisse(0.2, 0.9, y) + 0.16 * lisse(0.05, -0.45, y)), Z = z * 0.95;
  if (y > 0 && z < 0) Z *= 1 + 0.08 * y;                                  // arrière du crâne
  if (y < -0.12) { const k = Math.min(1, (-y - 0.12) / 0.88); X *= 1 - (o.machoire ?? 0.22) * k * k - 0.08 * k; if (z < 0) Z *= 1 - 0.5 * k; }
  const f = Math.max(0, z);
  Z += 0.075 * g(y - 0.24, 0.07) * g(x, 0.5) * f * (o.arcade ?? 1);       // arcade sourcilière
  for (const s of [-1, 1]) {
    Z -= 0.12 * g(x - s * 0.37, 0.14) * g(y - 0.09, 0.1) * f;              // orbites
    X += s * 0.045 * g(y + 0.02, 0.13) * g(z - 0.55, 0.25) * (s * x > 0 ? 1 : 0); // pommettes
    Z -= 0.04 * g(x - s * 0.42, 0.12) * g(y + 0.28, 0.14) * f * (o.creux ?? 1);   // joues creuses
  }
  Z += 0.14 * g(x, 0.06) * g(y + 0.18, 0.15) * f * (y < 0.1 ? 1 : 0.25) * (o.nez ?? 1);   // arête du nez
  Z += 0.1 * g(x, 0.12) * g(y + 0.3, 0.07) * f * (o.nez ?? 1);            // bout du nez
  for (const s of [-1, 1]) Z += 0.07 * g(x - s * 0.13, 0.06) * g(y + 0.32, 0.045) * f;  // ailes du nez
  Z += 0.075 * g(x, 0.2) * g(y + 0.5, 0.055) * f;                          // lèvres
  Z += 0.07 * g(x, 0.17) * g(y + 0.75, 0.09) * f;                          // menton
  return [X, Y, Z];
}
function teteGeo(o) {
  const geo = new THREE.SphereGeometry(1, 110, 84);
  const p = geo.attributes.position, col = [];
  const peau = new THREE.Color(o.peau), barbe = new THREE.Color(o.barbe || o.peau), levres = new THREE.Color(o.levres || '#9a5a4c');
  const orbite = peau.clone().multiplyScalar(0.72), c = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    let [X, Y, Z] = deforme(x, y, z, o);
    // cou intégré : le bas de la sphère (sous la mâchoire et derrière) s'étire en un cou cylindrique
    const yJ = z < -0.2 ? -0.42 : -0.42 - (Math.min(z, 0.6) + 0.2) * 0.72;   // ligne de la mâchoire (du menton vers l'oreille)
    const w = lisse(yJ, yJ - 0.22, y) * lisse(0.7, 0.45, z);
    if (w > 0) {
      const th = Math.atan2(z + 0.12, x), rn = 0.46 + 0.05 * lisse(-1, -0.6, y);
      const tx = rn * Math.cos(th) * 0.98, tz = -0.12 + rn * Math.sin(th) * 0.9, ty = Math.min(yJ, -0.5) + (y - yJ) * 2.6 - 0.05;
      X += (tx - X) * w; Y += (ty - Y) * w; Z += (tz - Z) * w;
    }
    p.setXYZ(i, X, Y, Z);
    c.copy(peau);
    // ombre légère des orbites
    let oc = 0; for (const s of [-1, 1]) oc = Math.max(oc, g(x - s * 0.33, 0.13) * g(y - 0.09, 0.1) * Math.max(0, z));
    c.lerp(orbite, oc * 1.0);
    for (const s of [-1, 1]) {
      c.lerp(orbite, 0.45 * g(x - s * 0.37, 0.12) * g(y + 0.06, 0.04) * Math.max(0, z));                 // cernes
      const d = Math.abs((x - s * 0.15) * 0.9 + s * (y + 0.32) * 0.45);                                  // sillon nez -> coin de bouche
      if (y < -0.28 && y > -0.56 && s * x > 0.1) c.lerp(orbite, 0.35 * g(d, 0.025) * Math.max(0, z));
    }
    // barbe de 3 jours (joues basses, menton, moustache), pas sur les lèvres
    if (o.barbe) {
      let b = 0;
      if (y < -0.18 && z > -0.35) b = Math.min(1, (-y - 0.18) / 0.2) * Math.min(1, (z + 0.35) / 0.3);
      b = Math.max(b, g(y + 0.41, 0.035) * g(x, 0.2) * (z > 0 ? 1 : 0));    // moustache
      b *= 1 - g(y + 0.5, 0.035) * g(x, 0.16);                            // lèvres sans barbe
      b *= 1 - 0.85 * g(x, 0.12) * g(y + 0.25, 0.08);                     // pas sur le nez
      b *= 1 - lisse(-0.62, -0.85, y) * (z < 0.5 ? 1 : 0);
      c.lerp(barbe, Math.max(0, b) * (o.densiteBarbe ?? 0.85));
    }
    c.lerp(levres, g(y + 0.5, 0.03) * g(x, 0.15) * (z > 0 ? 0.75 : 0));
    // crâne chauve légèrement plus clair et brillant en haut
    col.push(c.r, c.g, c.b);
  }
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.computeVertexNormals();
  return geo;
}
function surface(x, y, o) {   // point de la peau du visage (z>0) pour poser les détails
  const z = Math.sqrt(Math.max(0, 1 - x * x - y * y)); return deforme(x, y, z, o);
}

export function humain(o) {
  o = Object.assign({ peau: '#b9875f', haut: '#17171a', bas: '#17171a', chaussures: '#f2f2f2', bandes: null, taille: 1.8, corpulence: 1,
    barbe: null, cheveux: null, iris: '#3a2416', sourcils: '#1b120e', echelleTete: 0.124 }, o);
  const k = o.taille / 1.8, cp = o.corpulence;
  const PEAU = m(o.peau, 0.5), HAUT = m(o.haut, 0.75), BAS = m(o.bas, 0.85), CH = m(o.chaussures, 0.55);
  const racine = new THREE.Group(), corps = new THREE.Group(); corps.scale.setScalar(k); racine.add(corps);
  const hanches = new THREE.Group(); hanches.position.y = 0.95; corps.add(hanches);

  // ---- bassin et torse (révolution ovale : hanches, taille, poitrine, épaules) ----
  const bassin = maille(new THREE.SphereGeometry(0.16, 28, 20), BAS, 0, 0.02, 0, hanches); bassin.scale.set(1.12 * cp, 0.75, 0.78);
  const torse = new THREE.Group(); hanches.add(torse);
  const prof = [[0.0, 0.0], [0.15, 0.02], [0.148, 0.12], [0.142, 0.22], [0.16, 0.34], [0.175, 0.44], [0.17, 0.5], [0.13, 0.56], [0.06, 0.6], [0.0, 0.61]]
    .map(([r, y]) => new THREE.Vector2(r * cp, y));
  const buste = maille(new THREE.LatheGeometry(prof, 40), HAUT, 0, 0.02, 0, torse); buste.scale.set(1.28, 1, 0.74);
  const trap = maille(new THREE.SphereGeometry(0.13, 28, 16), HAUT, 0, 0.53, -0.01, torse); trap.scale.set(1.55, 0.55, 0.8);   // trapèzes
  maille(cone(0.066, 0.08, 0.075, 28), HAUT, 0, 0.6, -0.005, torse);                              // col montant
  if (o.zip) maille(new THREE.BoxGeometry(0.007, 0.5, 0.008), m('#cfcfcf', 0.3, 0.8), 0, 0.33, 0.128 * cp, torse);
  if (o.zip) maille(new THREE.BoxGeometry(0.02, 0.03, 0.01), m('#d8d8d8', 0.3, 0.8), 0, 0.56, 0.115, torse);

  // ---- cou + tête sculptée ----
  const tete = new THREE.Group(); tete.position.set(0, 0.67, 0.02); torse.add(tete);
  const S = o.echelleTete;
  const crane = new THREE.Mesh(teteGeo(o), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.48 }));
  crane.scale.setScalar(S); crane.position.y = 0.125; crane.castShadow = true; tete.add(crane);
  const P = (x, y, dz = 0) => { const [X, Y, Z] = surface(x, y, o); return new THREE.Vector3(X * S, Y * S + 0.125, (Z + dz) * S); };
  // yeux : globe, iris, pupille, reflet, paupière supérieure (peau)
  const iris = [], paupieres = [], sourcils = [];
  for (const s of [-1, 1]) {
    const c = P(s * 0.37, 0.09, -0.09);
    const oeil = new THREE.Group(); oeil.position.copy(c); oeil.scale.set(1.28, 0.8, 1); oeil.rotation.z = s * -0.06; tete.add(oeil);   // œil en amande
    maille(new THREE.SphereGeometry(0.128 * S, 24, 18), m('#e4d9cc', 0.35), 0, 0, 0, oeil);
    const ir = new THREE.Group(); oeil.add(ir);
    maille(new THREE.CircleGeometry(0.074 * S, 32), m(o.iris, 0.35), 0, 0, 0.127 * S, ir);
    maille(new THREE.RingGeometry(0.066 * S, 0.075 * S, 32), m('#160c06', 0.5), 0, 0, 0.12705 * S, ir);   // contour de l'iris
    maille(new THREE.CircleGeometry(0.032 * S, 20), m('#050505', 0.1), 0, 0, 0.1275 * S, ir);
    maille(new THREE.CircleGeometry(0.014 * S, 12), new THREE.MeshBasicMaterial({ color: '#ffffff' }), 0.024 * S, 0.026 * S, 0.128 * S, ir);
    iris.push(ir);
    const pp = new THREE.Mesh(new THREE.SphereGeometry(0.138 * S, 24, 12, 0, Math.PI * 2, 0, Math.PI * 0.42), PEAU);
    pp.rotation.x = 0.22; oeil.add(pp); paupieres.push(pp);
    const pb = new THREE.Mesh(new THREE.SphereGeometry(0.136 * S, 24, 8, 0, Math.PI * 2, Math.PI * 0.76, Math.PI * 0.24), PEAU); pb.rotation.x = -0.2; oeil.add(pb);
    const cils = maille(new THREE.TorusGeometry(0.133 * S, 0.016 * S, 6, 28, Math.PI * 0.9), m('#120b08', 0.9), 0, 0, 0, oeil); cils.rotation.set(-0.22 - 0.0, 0, Math.PI * 0.05);  // ligne de cils
    oeil.userData.cils = cils;
    const pli = maille(new THREE.TorusGeometry(0.13 * S, 0.012 * S, 6, 24, Math.PI * 0.8), m('#7a5440', 0.8), 0, 0.02 * S, 0.02 * S, oeil); pli.rotation.z = Math.PI * 0.1; // pli de paupière
    const sp = P(s * 0.34, 0.235, 0.03);
    const so = maille(new THREE.CapsuleGeometry(0.03 * S, 0.27 * S, 4, 10), m(o.sourcils, 0.95), sp.x, sp.y, sp.z, tete);
    so.rotation.set(0, s * 0.3, Math.PI / 2 + s * 0.1); so.scale.set(1, 1, 0.7); so.userData.y0 = sp.y; sourcils.push(so);
  }
  // oreilles
  for (const s of [-1, 1]) {
    const or = new THREE.Group(); or.position.set(s * 0.76 * S, 0.125 - 0.05 * S, -0.06 * S); or.rotation.y = s * 0.5; tete.add(or);
    const pav = maille(new THREE.SphereGeometry(0.29 * S, 20, 16), PEAU, 0, 0, 0, or); pav.scale.set(0.3, 1, 0.62);
    const bord = maille(new THREE.TorusGeometry(0.2 * S, 0.045 * S, 8, 20, Math.PI * 1.4), PEAU, s * 0.05 * S, 0.03 * S, 0, or); bord.rotation.set(0, s * Math.PI / 2, -0.4);
  }
  // bouche (fente sombre + dents) sur les lèvres
  const bp = P(0, -0.5, 0.012);
  const bouche = maille(new THREE.SphereGeometry(0.19 * S, 20, 10), m('#3a1714', 0.7), bp.x, bp.y, bp.z - 0.035 * S, tete); bouche.scale.set(1, 0.06, 0.35);
  const dents = maille(new RoundedBoxGeometry(0.2 * S, 0.05 * S, 0.04 * S, 2, 0.015 * S), m('#efe9dc', 0.35), bp.x, bp.y + 0.02 * S, bp.z - 0.02 * S, tete); dents.visible = false;
  if (o.longs) { const lc = maille(new THREE.SphereGeometry(1.0 * S, 32, 20), m(o.cheveux || '#3b2618', 0.9), 0, 0.125 - 0.25 * S, -0.22 * S, tete); lc.scale.set(0.95, 1.35, 0.6); }
  if (o.perruque) { for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; const pb = maille(new THREE.SphereGeometry(0.28 * S, 12, 10), m('#f1ede4', 0.95), Math.cos(a) * 0.72 * S, 0.125 + (0.1 + 0.35 * Math.abs(Math.sin(a * 0.5))) * S, Math.sin(a) * 0.72 * S - 0.1 * S, tete); }
    const top = maille(new THREE.SphereGeometry(0.95 * S, 24, 14, 0, Math.PI * 2, 0, Math.PI * 0.5), m('#f1ede4', 0.95), 0, 0.125 + 0.08 * S, -0.04 * S, tete); top.scale.set(0.9, 0.95, 1); }
  if (o.cheveux) { const ch = maille(new THREE.SphereGeometry(1.02 * S, 40, 20, 0, Math.PI * 2, 0, Math.PI * 0.45), m(o.cheveux, 0.95), 0, 0.125 + 0.03 * S, -0.03 * S, tete); ch.scale.set(0.82, 1, 0.96); ch.rotation.x = -0.4; }
  if (o.casquette) { const c = maille(new THREE.SphereGeometry(1.04 * S, 32, 16, 0, Math.PI * 2, 0, Math.PI * 0.4), m(o.casquette, 0.9), 0, 0.125 + 0.05 * S, 0, tete); c.scale.set(0.84, 0.9, 0.98); }

  if (o.gilet) {   // gilet haute visibilité (police)
    const gl = maille(new THREE.LatheGeometry(prof.map(v => new THREE.Vector2(v.x * 1.06, v.y)).slice(1, 8), 40), m('#d7f018', 0.6), 0, 0.02, 0, torse); gl.scale.set(1.28, 1, 0.74);
    for (const y of [0.2, 0.3]) { const b = maille(new THREE.CylinderGeometry(0.162 * cp * 1.08, 0.162 * cp * 1.08, 0.025, 40, 1, true), m('#d9dde2', 0.2, 0.8), 0, y, 0, torse); b.scale.set(1.28, 1, 0.74); }
    maille(new THREE.BoxGeometry(0.11, 0.05, 0.02), m('#1b1b1b', 0.5), 0, 0.42, 0.13, torse);
  }
  if (o.robe) {    // robe de juge / long manteau
    const rb = maille(new THREE.CylinderGeometry(0.2, 0.32, 0.95, 32, 1, true), m(o.robe, 0.85), 0, -0.47, 0, hanches); rb.material.side = THREE.DoubleSide; rb.scale.set(1.15, 1, 0.8);
  }
  // ---- bras (coniques, articulations, mains avec doigts) ----
  const bras = [];
  for (const s of [-1, 1]) {
    const ep = new THREE.Group(); ep.position.set(s * 0.215 * cp, 0.5, -0.005); torse.add(ep);
    maille(new THREE.SphereGeometry(0.072 * cp, 20, 14), HAUT, 0, 0, 0, ep);
    maille(cone(0.064 * cp, 0.05, 0.29), HAUT, 0, -0.15, 0, ep);
    if (o.bandes) { const b = maille(cone(0.012, 0.01, 0.3, 8), m(o.bandes, 0.5), s * 0.058 * cp, -0.15, 0, ep); }
    const cd = new THREE.Group(); cd.position.y = -0.3; ep.add(cd);
    maille(new THREE.SphereGeometry(0.05, 16, 12), HAUT, 0, 0, 0, cd);
    maille(cone(0.05, 0.04, 0.25), HAUT, 0, -0.13, 0, cd);
    if (o.bandes) maille(cone(0.01, 0.009, 0.26, 8), m(o.bandes, 0.5), s * 0.046, -0.13, 0, cd);
    maille(cone(0.043, 0.043, 0.03), HAUT, 0, -0.26, 0, cd);                                  // poignet élastique
    const main = new THREE.Group(); main.position.y = -0.29; cd.add(main);
    maille(new RoundedBoxGeometry(0.075, 0.09, 0.03, 2, 0.012), PEAU, 0, -0.045, 0, main);
    for (let f = 0; f < 4; f++) { const d = maille(new THREE.CapsuleGeometry(0.0085, 0.05 - Math.abs(f - 1.5) * 0.006, 4, 8), PEAU, -0.027 + f * 0.018, -0.115, 0.004, main); d.rotation.x = 0.25; }
    const pouce = maille(new THREE.CapsuleGeometry(0.01, 0.04, 4, 8), PEAU, -s * 0.038, -0.05, 0.015, main); pouce.rotation.z = s * 0.7;
    bras.push({ ep, cd, main });
  }
  // ---- jambes (cuisses/mollets coniques, genoux, baskets avec semelle) ----
  const jambes = [];
  for (const s of [-1, 1]) {
    const hp = new THREE.Group(); hp.position.set(s * 0.092 * cp, -0.02, 0); hanches.add(hp);
    maille(cone(0.088 * cp, 0.062, 0.44), BAS, 0, -0.22, 0, hp);
    const ge = new THREE.Group(); ge.position.y = -0.44; hp.add(ge);
    maille(new THREE.SphereGeometry(0.062, 16, 12), BAS, 0, 0, 0, ge);
    maille(cone(0.06, 0.046, 0.42), BAS, 0, -0.21, 0, ge);
    const pied = new THREE.Group(); pied.position.y = -0.43; ge.add(pied);
    maille(new RoundedBoxGeometry(0.105, 0.075, 0.27, 3, 0.035), CH, 0, -0.01, 0.055, pied);
    maille(new RoundedBoxGeometry(0.11, 0.025, 0.28, 2, 0.01), m('#d9d9d9', 0.8), 0, -0.045, 0.055, pied);
    maille(new THREE.BoxGeometry(0.09, 0.012, 0.1), m('#cfcfcf', 0.6), 0, 0.03, 0.09, pied);   // lacets
    jambes.push({ hp, ge, pied });
  }
  racine.userData = { corps, hanches, torse, tete, bras, jambes, bouche, dents, sourcils, iris, paupieres, k };
  return racine;
}

// ---------- pose (radians) ----------
export function poser(h, p) {
  const u = h.userData; p = Object.assign({ y: 0, penche: 0, tourneTorse: 0, hoche: 0, tourneTete: 0, incline: 0,
    bras: [[0.05, 0.1, 0.15], [0.05, 0.1, 0.15]], jambes: [[0, 0], [0, 0]], bouche: 0, colere: 0, regard: [0, 0], cligne: 0, sansJambes: false }, p);
  u.hanches.position.y = 0.95 + p.y;
  u.torse.rotation.set(p.penche, p.tourneTorse, 0);
  u.tete.rotation.set(p.hoche, p.tourneTete, p.incline);
  p.bras.forEach(([avant, ecart, coude], i) => { const s = i ? 1 : -1; u.bras[i].ep.rotation.set(-avant, 0, s * ecart); u.bras[i].cd.rotation.set(-coude, 0, 0); });
  p.jambes.forEach(([avant, genou], i) => { u.jambes[i].hp.rotation.set(-avant, 0, 0); u.jambes[i].ge.rotation.set(genou, 0, 0); u.jambes[i].hp.visible = !p.sansJambes; });
  u.bouche.scale.set(1 - 0.2 * p.bouche, 0.06 + 0.55 * p.bouche, 0.35 + 0.2 * p.bouche); u.dents.visible = p.bouche > 0.25;
  u.sourcils.forEach((s, i) => { const sg = i ? 1 : -1; s.rotation.z = Math.PI / 2 + sg * 0.1 + sg * p.colere * 0.32; s.position.y = s.userData.y0 - 0.004 * p.colere; });
  u.paupieres.forEach(pp => { pp.rotation.x = 0.22 + 0.9 * p.cligne - 0.12 * p.colere; });
  u.iris.forEach(ir => { ir.rotation.set(-p.regard[1] * 0.4, p.regard[0] * 0.5, 0); });
}
export function cycle(t, vitesse = 1, course = true) {
  const f = (course ? 8.5 : 5.2) * vitesse, c = t * f, s = Math.sin(c), a = course ? 1 : 0.55;
  return {
    y: (course ? 0.05 : 0.02) * Math.abs(Math.cos(c)) - (course ? 0.04 : 0), penche: course ? 0.2 : 0.05, hoche: course ? -0.1 : 0,
    jambes: [[0.75 * a * s, (0.35 + 1.1 * Math.max(0, -s)) * a + 0.1], [-0.75 * a * s, (0.35 + 1.1 * Math.max(0, s)) * a + 0.1]],
    bras: [[-0.8 * a * s, 0.12, 1.4 * a + 0.2], [0.8 * a * s, 0.12, 1.4 * a + 0.2]],
  };
}
export const ASSIS = { y: -0.42, jambes: [[1.45, 1.45], [1.45, 1.45]], sansJambes: true };
