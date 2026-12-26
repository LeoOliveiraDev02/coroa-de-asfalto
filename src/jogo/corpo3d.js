// corpo3d.js: carroceria gerada por medidas. O corpo de baixo é uma pele contínua ao longo do carro e a cabine é um anel que sobe
// até o teto. Faróis, grade, lanternas e kits são desenhados sobre a própria pele, então acompanham qualquer formato.
import * as THREE from 'three';
import { clamp, lerp, smooth, pchip } from '../geo.js';
import { Malha, T, ESP, LUZ } from './malha.js';

export const PADRAO = { L: 4.4, W: 1.78, H: 1.38, wb: 2.6, fo: .85, gc: .16, R: .325, lw: .215, yN: .66, yC: .86, yT: .92, yR: .84, yB: .84, a: .62, b: .02, c: -.75, d: -1.35, wr: .72, pf: 3.2, pr: 3.4, tf: .03, tr: .03, incF: .10, incR: .06, tuck: .07, tumb: .05, vinco: .012, vincoY: .66, arq: 1.13, para: .012, bojo: 0, crown: .05, quilha: .02, janela: 1, topo: 'teto' };
// eixo z para a frente, origem no meio do entre-eixos; meia largura W/2; y=0 no chão
export class Pele {
  constructor(p) {
    this.p = p = { ...PADRAO, ...p }; this.zF = p.wb / 2 + p.fo; this.zR = this.zF - p.L; const zF = this.zF, zR = this.zR; this.w = p.W / 2;
    const zs = [zR, zR + .10, p.d, p.c * .4 + p.a * .6 > p.d ? lerp(p.d, p.a, .5) : p.d + .4, p.a, lerp(p.a, zF, .55), zF - .12, zF], ys = [p.yR - .03, p.yR, p.yT, (p.yT + p.yC) / 2, p.yC, lerp(p.yC, p.yN, .42 + (p.capoCurva || 0)), p.yN + .012, p.yN - .035]; const X = [], Y = []; zs.forEach((z, i) => { if (!X.length || z > X[X.length - 1] + .02) { X.push(z); Y.push(ys[i]); } }); this.topo = pchip(X, Y);
    this.rf = p.rf ?? Math.min(.62, p.fo * .8); this.rr = p.rr ?? .5; // onde começam os cantos arredondados da frente e da traseira
    this.capoB = p.capoB || null;
  }
  yTop(z) { return this.topo(clamp(z, this.zR, this.zF)); }
  yOmb(z) { const p = this.p, t = this.yTop(z); const porta = smooth(p.d - .15, p.d + .25, z) * (1 - smooth(p.a - .1, p.a + .5, z)); return t - lerp(p.crown + .015, p.crown * .5, porta); }
  yBaixo(z) { const p = this.p, f = smooth(this.zF - p.fo * .9, this.zF, z), r = 1 - smooth(this.zR, this.zR + (p.L - p.wb - p.fo) * .95, z); return p.gc + f * (p.subF ?? .05) + r * (p.subR ?? .09); }
  meia(z) { const p = this.p; let k = 1; const a = this.zF - this.rf, b = this.zR + this.rr; if (z > a) k = Math.pow(Math.max(0, 1 - Math.pow((z - a) / this.rf, p.pf)), 1 / p.pf); else if (z < b) k = Math.pow(Math.max(0, 1 - Math.pow((b - z) / this.rr, p.pr)), 1 / p.pr); const t = z / (p.L / 2); return this.w * k * (1 - (t > 0 ? p.tf : p.tr) * t * t - (p.cintura || 0) * Math.exp(-((z / .75) ** 2))); }
  lado(yn) { const p = this.p; return 1 - p.tuck * Math.pow(1 - yn, 2.4) - p.tumb * Math.pow(yn, 2.6) + p.vinco * Math.exp(-(((yn - p.vincoY) / .05) ** 2)) - (p.concavo ?? .012) * Math.exp(-(((yn - .36) / .17) ** 2)); }
  // relevo dos para-lamas em volta das rodas (dy, dz a partir do eixo)
  flare(y, z) { const p = this.p; let f = 0; for (const [zc, R, ex] of [[p.wb / 2, p.R, p.larF || 0], [-p.wb / 2, p.RT || p.R, p.larT || 0]]) { const d = Math.hypot(y - p.R, z - zc), Ra = R * p.arq, amp = p.para + ex; f += amp * smooth(Ra * 1.55, Ra * 1.08, d); if (p.bojo) f += p.bojo * smooth(Ra * 1.9, Ra * .8, d) * smooth(this.p.gc, p.R * 1.2, y); } return f; }
  inc(y, z) { const p = this.p, f = smooth(this.zF - this.rf, this.zF, z), r = 1 - smooth(this.zR, this.zR + this.rr, z), yn = y - .5; return -f * p.incF * Math.max(yn + .05, -.12) * 2 - f * (p.bico || 0) * Math.pow(Math.max(0, .34 - y) * 3, 2) * .3 + r * p.incR * Math.max(yn + .05, -.1) * 2; }
  ponto(z, v) { // v: 0 soleira, .56 ombro, 1 centro do capô (lado +x)
    const yb = this.yBaixo(z), yo = this.yOmb(z), yt = this.yTop(z), w = this.meia(z); let x, y; if (v < .56) { const yn = v / .56; y = lerp(yb, yo, yn); x = w * this.lado(yn) + this.flare(y, z) * (w / this.w); } else { const s = (v - .56) / .44, a = s * Math.PI / 2, q = 2.6; const cx = Math.pow(Math.cos(a), 2 / q * 1.15), sy = Math.pow(Math.sin(a), 2 / q); const xo = w * this.lado(1) + this.flare(yo, z) * (w / this.w); x = xo * lerp(1 - s, cx, .55); y = yo + (yt - yo) * sy; if (this.capoB) y += this.capoB(x, z) * smooth(0, .25, s); } return [x, y, z + this.inc(y, z)]; }
  // ponto da lateral na altura y
  naLado(z, y, fora = 0) { const yb = this.yBaixo(z), yo = this.yOmb(z), yn = clamp((y - yb) / (yo - yb)), w = this.meia(z); return [w * this.lado(yn) + this.flare(y, z) * (w / this.w) + fora, y, z + this.inc(y, z)]; }
  // ponto da frente (s=1) ou traseira (s=-1) na posição (x, y)
  naPonta(s, x, y, fora = 0) { const p = this.p, zE = s > 0 ? this.zF : this.zR, r = s > 0 ? this.rf : this.rr, e = s > 0 ? p.pf : p.pr; const yb = this.yBaixo(zE), yo = this.yOmb(zE - s * .02), yn = clamp((y - yb) / Math.max(.1, yo - yb)), W = this.w * this.lado(yn) * (1 - (s > 0 ? p.tf : p.tr)); const k = Math.min(Math.abs(x) / W, .995), z = zE - s * r * (1 - Math.pow(1 - Math.pow(k, e), 1 / e)); return [x, y, z + this.inc(y, z) + s * fora]; }
  noTopo(x, z, fora = 0) { const w = this.meia(z), yo = this.yOmb(z), yt = this.yTop(z), xo = w * this.lado(1), k = clamp(Math.abs(x) / xo); let y = yo + (yt - yo) * Math.pow(1 - Math.pow(k, 2.6), 1 / 2.6); if (this.capoB) y += this.capoB(x, z); return [x, y + fora, z + this.inc(y, z)]; }
}

// ---------- pele em malha ----------
const passosZ = (P, n) => { const { zR, zF } = P, p = P.p, l = [], nas = [0, .004, .014, .035, .07, .12, .19, .28]; for (const a of nas) l.push(zR + a * P.rr * 1.6, zF - a * P.rf * 1.6); const z0 = zR + .28 * P.rr * 1.6, z1 = zF - .28 * P.rf * 1.6; for (let i = 1; i < n; i++) l.push(lerp(z0, z1, i / n)); return l.sort((a, b) => a - b).filter((z, i, A) => !i || z - A[i - 1] > 1e-4); };
export function geoCorpo(P, { nz = 46, nl = 11, nt = 9 } = {}) {
  const Z = passosZ(P, nz), V = []; for (let i = 0; i <= nl; i++) V.push(.56 * i / nl); for (let i = 1; i <= nt; i++) V.push(.56 + .44 * i / nt); const lin = [...V.map(v => [v, 1]), ...V.slice(0, -1).reverse().map(v => [v, -1])], m = lin.length; const pos = [], reg = [], I = []; for (const z of Z) for (const [v, s] of lin) { const [x, y, zz] = P.ponto(z, v); pos.push(x * s, y, zz); reg.push(0, v, z, s); }
  for (let i = 0; i < Z.length - 1; i++) for (let j = 0; j < m - 1; j++) { const a = i * m + j, b = a + m; I.push(a, b, a + 1, b, b + 1, a + 1); }
  const nb = pos.length / 3; return { pos, reg, I, nb };
}
// cabine: anel superelíptico entre a base (na linha da cintura) e o teto
export function geoCabine(P, { na = 60, nh = 9 } = {}) {
  const p = P.p, pos = [], reg = [], I = [], dc = p.cabDobra || 5; if (p.H < .5 || p.semTeto) return { pos, reg, I };
  const anel = j => { const t = j / nh, tt = Math.pow(t, .92), y = lerp(P.yTop(lerp(p.a, p.d, .4)) - .05, p.H - (p.domo ?? .05), t), arco = 1 - Math.pow(t, 2.2) * .10; const zf = lerp(p.a, p.b, Math.pow(tt, p.curvF ?? 1.12)), zr = lerp(p.d, p.c, Math.pow(tt, p.curvR ?? 1.25)), wb = P.w * (p.wbk ?? .885), w = lerp(wb, P.w * p.wr, Math.pow(t, 1.35)); return { y, zf, zr, w, arco }; };
  const q = .5 * dc; for (let j = 0; j <= nh; j++) { const { y, zf, zr, w } = anel(j), cz = (zf + zr) / 2, rz = (zf - zr) / 2; for (let i = 0; i <= na; i++) { const a = i / na * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), k = Math.pow(Math.pow(Math.abs(c), dc) + Math.pow(Math.abs(s), dc), -1 / dc); const x = w * k * s, z = cz + rz * k * c, abaF = p.abaF ?? .10; const curva = c > 0 ? 1 : .8; pos.push(x, y + (j === 0 ? -.05 : 0), z - (Math.abs(x) / w) ** 2 * abaF * curva * Math.sign(c) * Math.pow(Math.abs(c * k), 4)); reg.push(1, a / (Math.PI * 2), j / nh, (z - zr) / (zf - zr)); } }
  const m = na + 1; for (let j = 0; j < nh; j++) for (let i = 0; i < na; i++) { const a = j * m + i, b = a + m; I.push(a, a + 1, b, a + 1, b + 1, b); }
  // teto: fecha para o centro com leve curva
  const u = anel(nh), cz = (u.zf + u.zr) / 2, base = nh * m, nr = 4; let ant = base; for (let r = 1; r <= nr; r++) { const f = 1 - r / nr, ini = pos.length / 3; for (let i = 0; i <= na; i++) { const X = pos[(base + i) * 3], Zp = pos[(base + i) * 3 + 2]; pos.push(X * f, u.y + (p.domo ?? .05) * (1 - Math.pow(f, 2.4)), cz + (Zp - cz) * f); reg.push(2, 0, f, (cz + (Zp - cz) * f - u.zr) / (u.zf - u.zr)); } for (let i = 0; i < na; i++) { const a = ant + i, b = ini + i; I.push(a, a + 1, b, a + 1, b + 1, b); } ant = ini; }
  return { pos, reg, I };
}
export function juntar(...l) { const pos = [], reg = [], I = []; for (const g of l) { const b = pos.length / 3; for (const v of g.pos) pos.push(v); for (const v of g.reg) reg.push(v); for (const i of g.I) I.push(i + b); } const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute('reg', new THREE.Float32BufferAttribute(reg, 4)); G.setIndex(I); G.computeVertexNormals(); return G; }

// ---------- desenho sobre a pele: um contorno 2D vira peça colada na superfície ----------
export function colar(M, contorno, fn, m, { grosso = 0, div = 0, espelho = true, aro = null } = {}) { // contorno: [[a, b]...]; fn(a, b, fora) → [x, y, z]
  const s = new THREE.Shape(contorno.map(c => new THREE.Vector2(c[0], c[1]))), g0 = new THREE.ShapeGeometry(s, 6); let pts = [], idx = Array.from(g0.index.array); const pa = g0.attributes.position; for (let i = 0; i < pa.count; i++) pts.push([pa.getX(i), pa.getY(i)]);
  for (let d = 0; d < div; d++) { const n = [], mid = new Map(), M2 = (a, b) => { const k = a < b ? a + '_' + b : b + '_' + a; if (!mid.has(k)) { mid.set(k, pts.length); pts.push([(pts[a][0] + pts[b][0]) / 2, (pts[a][1] + pts[b][1]) / 2]); } return mid.get(k); }; for (let i = 0; i < idx.length; i += 3) { const [a, b, c] = [idx[i], idx[i + 1], idx[i + 2]], ab = M2(a, b), bc = M2(b, c), ca = M2(c, a); n.push(a, ab, ca, ab, b, bc, ca, bc, c, ab, bc, ca); } idx = n; }
  const P = pts.flatMap(([a, b]) => fn(a, b, .004 + grosso)); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(idx); g.computeVertexNormals(); const lados = espelho ? [null, ESP] : [null]; for (const e of lados) M.geo(g, m, e);
  if (grosso || aro) { const n = contorno.length, Q = [], J = [], esc = aro ? 1 : 0; contorno.forEach(([a, b]) => { Q.push(...fn(a, b, .004 + grosso + (aro ? .004 : 0)), ...fn(a, b, -.02)); }); for (let i = 0; i < n; i++) { const a = i * 2, b = ((i + 1) % n) * 2; J.push(a, a + 1, b, b, a + 1, b + 1); } const h = new THREE.BufferGeometry(); h.setAttribute('position', new THREE.Float32BufferAttribute(Q, 3)); h.setIndex(J); h.computeVertexNormals(); for (const e of lados) M.geo(h, aro || m, e); } return M; }
export const elipse = (cx, cy, rx, ry, n = 20) => Array.from({ length: n }, (_, i) => { const a = i / n * Math.PI * 2; return [cx + rx * Math.cos(a), cy + ry * Math.sin(a)]; });
export const ret = (x0, y0, x1, y1, c = 0, n = 3) => { if (!c) return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]; const l = []; for (const [X, Y, a0] of [[x1 - c, y0 + c, -Math.PI / 2], [x1 - c, y1 - c, 0], [x0 + c, y1 - c, Math.PI / 2], [x0 + c, y0 + c, Math.PI]]) for (let i = 0; i <= n; i++) { const a = a0 + i / n * Math.PI / 2; l.push([X + c * Math.cos(a), Y + c * Math.sin(a)]); } return l; };
export const subdivide = (c, passo = .05) => { const o = []; for (let i = 0; i < c.length; i++) { const a = c[i], b = c[(i + 1) % c.length], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / passo)); for (let k = 0; k < n; k++) o.push([lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n)]); } return o; };
