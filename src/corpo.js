// corpo.js: superfícies da carroceria. Eixos: +Z frente, +Y cima, +X esquerda. Unidade: metro.
import { stations, grid, clamp, smooth, lerp } from './geo.js';

export const EIXO_F = 1.7, EIXO_T = -1.7;            // entre-eixos 3,40 m
export const Z0 = 2.74, ZC = 0.36, ZM = -0.5, ZT = -2.12;  // bico, entrada dos sidepods, emenda, traseira

//            z      larg   topo   base   nTopo nBase
export const chassis = stations([
  [2.74, .078, .232, .158, 2.2, 2.2], [2.60, .092, .268, .152, 2.3, 2.3], [2.30, .112, .345, .168, 2.5, 2.4],
  [2.00, .132, .425, .198, 2.7, 2.5], [1.70, .152, .497, .232, 3.0, 2.7], [1.40, .176, .553, .240, 3.3, 3.0],
  [1.00, .212, .604, .215, 3.6, 3.2], [0.70, .246, .630, .165, 3.7, 3.4], [0.45, .282, .643, .110, 3.6, 3.6],
  [0.10, .322, .652, .070, 3.4, 4.0], [-.30, .338, .655, .065, 3.2, 4.0], [-.66, .325, .640, .065, 3.0, 4.0]]);
//            z      larg  topo  base  recorte  n
const pod = stations([
  [0.50, .640, .592, .385, .12, 4.2], [0.36, .668, .592, .345, .22, 4.2], [0.15, .708, .592, .225, .36, 3.9], [-.20, .722, .577, .100, .40, 3.6],
  [-.60, .690, .532, .070, .38, 3.3], [-1.0, .590, .462, .070, .32, 3.0], [-1.35, .425, .392, .072, .22, 2.8],
  [-1.70, .255, .340, .085, .10, 2.6], [-2.12, .150, .300, .130, .0, 2.4]]);
//            z     larg  topo   afinamento
const motor = stations([
  [-.40, .310, .690, .50], [-.52, .305, .815, .72], [-.66, .290, .912, .74], [-.85, .262, .938, .70], [-1.20, .215, .872, .66],
  [-1.60, .165, .725, .62], [-1.90, .135, .600, .52], [-2.12, .118, .505, .42]]);

const se = (x, y, a, b, n) => (Math.pow(Math.pow(x / a, n) + Math.pow(Math.abs(y) / b, n), 1 / n) - 1) * Math.min(a, b);
const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * h * k / 6; };

export function Fchassis(x, y, z, s = chassis(z)) {
  const [w, t, b, nt, nb] = s, m = lerp(b, t, .52);
  return y > m ? se(Math.abs(x), y - m, w, t - m, nt) : se(Math.abs(x), y - m, w, m - b, nb);
}
let _z = NaN, _S; // guarda a última seção (várias amostras por z)
export function secCover(z) { if (z !== _z) { _z = z; _S = [pod(z), motor(z), chassis(z)]; } return _S; }
export function Fcover(x, y, z, S = secCover(z)) {
  x = Math.abs(x);
  const [W, t, b, uc, n] = S[0], m = (t + b) / 2;
  const wy = W * (1 - uc * (1 - smooth(b, b + (t - b) * .78, y)));
  // topo cai para fora ("rampa")
  const yy = y + .055 * smooth(.25, .72, x) * smooth(.2, -.4, z);
  let f = se(x, yy - m, wy, m - b, n);
  let g = 0, gc = 0; const mist = smooth(ZM, ZM - .17, z); // transição chassi -> cobertura do motor
  if (mist < 1) { const [w, ct, cb, nt, nb] = S[2]; gc = Fchassis(x, y, z, [w - .004, ct - .004, cb, nt, nb]); }
  if (mist > 0) {
    const [w, et, k] = S[1], q = clamp((y - .3) / (et - .3)), wq = w * (1 - k * q * q * (1.6 - .6 * q)), mm = (et + .12) / 2;
    g = se(x, y - mm, wq, et - mm, 2.7);
  }
  g = lerp(gc, g, mist);
  return smin(f, g, z > ZM ? .13 : lerp(.13, .22, smooth(ZM, -1.0, z) * 1));
}

// Raio até a superfície a partir do centro (0, y0) na direção phi (-90° baixo, +90° cima)
export function rayCover(z, phi, y0) {
  const S = secCover(z), c = Math.cos(phi), s = Math.sin(phi), F = r => Fcover(Math.max(r * c, 1e-5), y0 + r * s, z, S);
  let r = 1.05; const st = .012;
  while (r > st && F(r) > 0) r -= st;
  let a = r, b = r + st;
  for (let i = 0; i < 14; i++) { const m = (a + b) / 2; F(m) > 0 ? b = m : a = m; }
  return (a + b) / 2;
}
export const y0Cover = z => lerp(.300, .478, smooth(-.35, .36, z));

// Superfície total para projetar adesivos
const Fall = (x, y, z) => {
  let f = 9;
  if (z > -.51 && z <= Z0) f = Fchassis(x, y, z);
  if (z < ZC - .02 && z > ZT) f = Math.min(f, Fcover(x, y, z));
  return f;
};
export function hitSide(z, y) { let x = .8; const s = .006; while (x > 0 && Fall(x, y, z) > 0) x -= s; let a = x, b = x + s; for (let i = 0; i < 12; i++) { const m = (a + b) / 2; Fall(m, y, z) > 0 ? b = m : a = m; } return Math.max(a, 0); }
export function hitTop(z, x) { let y = 1.05; const s = .006; while (y > 0 && Fall(x + 1e-5, y, z) > 0) y -= s; let a = y, b = y + s; for (let i = 0; i < 12; i++) { const m = (a + b) / 2; Fall(x + 1e-5, m, z) > 0 ? b = m : a = m; } return a; }

// Abertura do cockpit (meia-largura em função de z)
export const CK = [0.60, -0.46];
export const abertura = z => { const t = clamp((CK[0] - z) / (CK[0] - CK[1])); return .238 * Math.pow(Math.max(Math.sin(Math.PI * Math.pow(t, .78)), 0), .5); };

// Ponto da seção do chassi por ângulo
export function secPt(s, th) {
  const [w, t, b, nt, nb] = s, m = lerp(b, t, .52), c = Math.cos(th), q = Math.sin(th), n = q > 0 ? nt : nb, h = q > 0 ? t - m : m - b;
  return [w * Math.pow(Math.max(c, 0), 2 / n), m + Math.sign(q) * h * Math.pow(Math.abs(q), 2 / n)];
}
export function chassisOuter(nu, nv) {
  const zs = []; const cap = 8;
  for (let i = 0; i <= cap; i++) zs.push([Z0 - .05 * (1 - Math.cos(i / cap * Math.PI / 2)), Math.sin(i / cap * Math.PI / 2)]);
  const zc = CK, nose = Math.round(nu * .42), ck = Math.round(nu * .52), re = nu - nose - ck, zn = Z0 - .05;
  for (let i = 1; i <= nose; i++) zs.push([lerp(zn, zc[0], i / nose), 1]);
  for (let i = 1; i <= ck; i++) zs.push([lerp(zc[0], zc[1], .5 - .5 * Math.cos(Math.PI * i / ck)), 1]);
  for (let i = 1; i <= re; i++) zs.push([lerp(zc[1], -.515, i / re), 1]);
  return grid(zs.length - 1, nv, (u, v, i) => {
    const [z, k] = zs[i], s = chassis(z), o = z <= zc[0] + 1e-6 && z >= zc[1] - 1e-6 ? abertura(z) : 0;
    const lim = Math.acos(Math.pow(clamp(o / s[0]), s[3] / 2));
    // concentra vértices perto da borda superior e distribui por arco
    const th = lerp(-Math.PI / 2, lim, v), p = secPt(s, th), m = lerp(s[2], s[1], .5);
    return [p[0] * k, m + (p[1] - m) * k, z];
  });
}
export const bordaCockpit = z => { const o = abertura(z), s = chassis(z); return [o, secPt(s, Math.acos(Math.pow(clamp(o / s[0]), s[3] / 2)))[1]]; };

export function coverA(nu, nv) { // sidepods + entrada de ar (ZC -> ZM)
  const cache = new Map();
  const limite = (z, y0) => { if (cache.has(z)) return cache.get(z);
    let hi = Math.PI / 2; { // limite: some dentro do chassi
      let a = 0, b = Math.PI / 2; for (let i = 0; i < 16; i++) { const m = (a + b) / 2, r = rayCover(z, m, y0); r * Math.cos(m) > .262 ? a = m : b = m; } hi = a;
    }
    cache.set(z, hi); return hi; };
  return grid(nu, nv, (u, v) => {
    const z = lerp(ZC, ZM, u), y0 = y0Cover(z), hi = limite(z, y0), lo = -Math.PI / 2;
    const ph = lerp(lo, hi, v), r = rayCover(z, ph, y0), x = r * Math.cos(ph), y = y0 + r * Math.sin(ph);
    return [x, y, z + labio(x, y, u)];
  });
}
// Lábio da entrada de ar: aresta superior avançada e recuo para fora
export const labio = (x, y, u) => { const w = Math.pow(1 - u, 4); return w * (.15 * smooth(.40, .60, y) - .13 * smooth(.35, .70, x)); };
export function coverB(nu, nv) {
  return grid(nu, nv, (u, v) => {
    const z = lerp(ZM, ZT, u), y0 = y0Cover(z), ph = lerp(-Math.PI / 2, Math.PI / 2, v), r = rayCover(z, ph, y0);
    return [r * Math.cos(ph), y0 + r * Math.sin(ph), z];
  });
}
