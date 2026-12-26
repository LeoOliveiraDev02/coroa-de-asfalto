// rodas.js: rodas e pneus gerados. Eixo x para fora. Cada desenho é uma receita curta, então cabem dezenas de modelos.
import * as THREE from 'three';
import { Malha, T } from './malha.js';
import { lerp } from '../geo.js';
const V2 = (x, y) => new THREE.Vector2(x, y);
// torno em volta do eixo x: perfil [[raio, x]...]
const torno = (perf, seg = 36) => new THREE.LatheGeometry(perf.map(([r, x]) => V2(Math.max(r, .0001), x)), seg).rotateZ(-Math.PI / 2);
// raio chato que vai do cubo ao aro, com curva para dentro (concavidade)
function raio(r0, r1, l0, l1, x0, x1, esp, tor = 0, curva = 1.6) { const n = 5, P = [], I = []; for (let i = 0; i <= n; i++) { const t = i / n, r = lerp(r0, r1, t), l = lerp(l0, l1, t) / 2, x = lerp(x0, x1, Math.pow(t, curva)), a = tor * t * t; const c = Math.cos(a), s = Math.sin(a); for (const [w, d] of [[-l, -esp], [-l * .72, 0], [l * .72, 0], [l, -esp]]) P.push(x + d, r * c - w * s, r * s + w * c); } for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) { const a = i * 4 + j, b = a + 4; I.push(a, a + 1, b, a + 1, b + 1, b); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); const f = g.toNonIndexed(); f.computeVertexNormals(); return f; }
// q: { tipo, n raios, larg, conc (concavidade), borda, tor, cor, rug, metal, cor2 }
export function geoRoda(q, R, L, seg = 36) { // R: raio do aro, L: largura
  const M = new Malha(), m = { cor: q.cor || '#b9bbbd', rug: q.rug ?? .28, metal: q.metal ?? .9, luz: 11 }, b = { cor: q.cor2 || q.cor || '#b9bbbd', rug: .16, metal: 1 }, esc = { cor: '#0d0d0e', rug: .7, metal: .3 }, h = L / 2, bd = q.borda ?? .012, X = h - .008, x0 = X - (q.conc ?? .05), rc = .062;
  M.geo(torno([[R * .90, -h], [R * .985, -h], [R * 1.0, -h + .012], [R * .93, -h + .035], [R * .90, 0], [R * .93, h - bd - .03], [R * .945, h - bd - .012], [R * .985, h - .006], [R * 1.0, h - .001], [R * .985, h + .004]], seg), b); M.geo(torno([[R * .9, -h + .02], [.05, -h + .03]], seg), esc);
  // freio atrás dos raios
  M.geo(torno([[.05, x0 - .075], [R * .74, x0 - .075], [R * .74, x0 - .098], [.05, x0 - .098]], seg), { cor: '#6d6c6a', rug: .38, metal: .9, luz: 12 });
  const S = (g, a, mm = m) => M.geo(g, mm, T(0, 0, 0, a)), rI = rc * .8, rE = R * (1 - bd * .6) * .955, xE = X - .012, W = q.larg ?? .05, e = q.esp ?? .022, n = q.n || 5, dp = Math.PI * 2; const add = (n2, fn) => { for (let i = 0; i < n2; i++) fn(i / n2 * dp, i); };
  switch (q.tipo) {
    case 'y': add(n, a => { S(raio(rI, R * .55, W * 1.1, W * .85, x0, lerp(x0, xE, .4), e, 0, 1.4), a); for (const s of [1, -1]) S(raio(R * .50, rE, W * .8, W * .55, lerp(x0, xE, .36), xE, e, s * (q.ab ?? .22), 1.2), a + s * .015); }); break;
    case 'duplo': add(n, a => { for (const s of [1, -1]) S(raio(rI, rE, W * .55, W * .6, x0, xE, e, 0), a + s * (q.ab ?? .13)); }); break;
    case 'malha': add(n, a => { for (const s of [1, -1]) S(raio(rI, rE, W * .42, W * .42, x0, xE, e * .8, s * (q.ab ?? .5), 1.3), a); }); M.geo(torno([[R * .5, lerp(x0, xE, .3)], [R * .53, lerp(x0, xE, .32) + .004], [R * .56, lerp(x0, xE, .36)]], seg), m); break;
    case 'turbina': add(n, a => S(raio(rI, rE, W * .5, W * 1.5, x0, xE, e * 1.6, q.tor ?? .55), a)); break;
    case 'furos': M.geo(torno([[rc, x0], [R * .5, lerp(x0, xE, .35)], [R * .9, xE]], seg), m); add(n, a => M.geo(new THREE.CylinderGeometry(R * (q.furo ?? .1), R * (q.furo ?? .1), .012, 14).rotateZ(Math.PI / 2), esc, T(lerp(x0, xE, .75) + .012, R * .7 * Math.cos(a), R * .7 * Math.sin(a), 0, 0, 0))); break;
    case 'calota': M.geo(torno([[0, X + .018], [R * .22, X + .014], [R * .55, X - .004], [R * .93, X - .012]], seg), m); add(n, a => S(raio(R * .28, R * .86, .012, W * .7, X + .013, X - .008, .004, 0, 1), a, esc)); break;
    case 'prato': M.geo(torno([[rc, x0], [R * .62, x0 + .01], [R * .66, x0 - .01], [R * .68, xE - .02], [R * .94, xE]], seg), m); add(n, a => S(raio(rI, R * .62, W * .9, W * 1.1, x0 + .012, x0 + .014, e, 0, 1), a, b)); break;
    case 'aramada': for (let k = 0; k < 2; k++) add(n, a => S(raio(rc, rE, .005, .005, x0 + (k ? .03 : -.02), xE, .005, (k ? 1 : -1) * .42, 1), a + k * .06, b)); break;
    case 'disco': M.geo(torno([[0, xE + .012], [R * .5, xE + .008], [R * .945, xE]], seg), m); add(n, a => S(raio(R * .30, R * .88, W * .25, W * .5, xE + .012, xE + .003, .003, q.tor ?? 0, 1), a, esc)); break;
    case 'estrela': add(n, a => S(raio(rI, rE, W * 2.0, W * .30, x0, xE, e, 0, 1.8), a)); break;
    case 'inverso': add(n, a => S(raio(rI, rE, W * .45, W * 1.7, x0, xE, e, 0, 1.5), a)); break;
    case 'segmento': add(n, a => { S(raio(rI, rE, W * .7, W * .7, x0, xE, e, 0), a); S(raio(R * .72, rE, W * .25, W * .3, lerp(x0, xE, .62), xE, e * .7, 0, 1), a + dp / n / 2, b); }); break;
    default: add(n, a => S(raio(rI, rE, W, W * (q.fim ?? .8), x0, xE, e, q.tor ?? 0, q.curva ?? 1.6), a)); }
  { const cob = { calota: .86, disco: .84, furos: .80, prato: .72, aramada: .34, malha: .52, turbina: .62 }[q.tipo] ?? Math.min(.62, .30 + n * W * .35), c = new THREE.Color('#0d0d0e').lerp(new THREE.Color(m.cor), cob * .92), pf = []; for (let i = 0; i <= 5; i++) { const t = i / 5; pf.push([lerp(rc, rE, t), lerp(x0, xE, Math.pow(t, 1.5)) + .016]); } M.geo(torno(pf, seg), { cor: c, rug: .34, metal: m.metal * .8, luz: 10 }); } // a mesma roda borrada, para quando ela gira rápido
  M.geo(torno([[0, x0 + .022], [rc * .72, x0 + .020], [rc, x0 + .004], [rc * 1.02, x0 - .04]], 20), m); const np = q.pinos ?? 5; add(np, a => M.geo(new THREE.CylinderGeometry(.0085, .0085, .012, 6).rotateZ(Math.PI / 2), { cor: '#8d8d8f', rug: .3, metal: 1 }, T(x0 + .017, .040 * Math.cos(a), .040 * Math.sin(a), 0, 0, 0)));
  if (q.borda > .025) add(24, a => M.geo(new THREE.CylinderGeometry(.0045, .0045, .008, 6).rotateZ(Math.PI / 2), b, T(X - .004, R * .915 * Math.cos(a), R * .915 * Math.sin(a), 0, 0, 0)));
  M.geo(new THREE.CylinderGeometry(rc * .55, rc * .55, .006, 16).rotateZ(Math.PI / 2), { cor: q.miolo || '#1a1a1c', rug: .3, metal: .6 }, T(x0 + .025, 0, 0)); return M; }
// pinça de freio: fica parada enquanto a roda gira
export function geoPinca(q, R, L, cor) { const M = new Malha(), h = L / 2, x = h - .008 - (q.conc ?? .05) - .086, g = (r0, r1, a, e) => new THREE.LatheGeometry([[r0, -e], [r1, -e], [r1, e], [r0, e], [r0, -e]].map(c => V2(...c)), 10, a, .95).rotateZ(-Math.PI / 2); M.geo(g(R * .46, R * .80, Math.PI / 2 - .475 + Math.PI, .034), { cor, rug: .32 }, T(x, 0, 0)); return M.fim(); }
// pneu: flanco com friso e letras por blocos, banda com sulcos
export function geoPneu(M, q, R, r, L, seg = 40) { const h = L / 2, bo = Math.min(.03, L * .12), pr = { cor: q.cor || '#111112', rug: .9, metal: 0 }, pf = [[r * .985, -h * .92], [lerp(r, R, .35), -h * 1.02], [lerp(r, R, .75), -h * 1.0], [R - .010, -h * .93], [R, -h * .82]]; const nS = q.sulcos ?? 3; for (let i = 0; i < nS; i++) { const c = lerp(-h * .55, h * .55, nS === 1 ? .5 : i / (nS - 1)), w = .0045 * (q.lama ? 1.8 : 1); pf.push([R, c - w], [R - .008, c - w * .7], [R - .008, c + w * .7], [R, c + w]); } pf.push([R, h * .82], [R - .010, h * .93], [lerp(r, R, .75), h * 1.0], [lerp(r, R, .35), h * 1.02], [r * .985, h * .92]); M.geo(torno(pf, seg), pr);
  if (q.blocos) for (let i = 0; i < seg; i++) { const a = i / seg * Math.PI * 2, s = i % 2 ? 1 : -1; M.geo(new THREE.BoxGeometry(L * .36, .012, R * Math.PI * 2 / seg * .55), pr, T(s * h * .56, R * Math.cos(a), R * Math.sin(a), a, 0, 0)); }
  if (q.faixa) { const x = h * 1.022; M.geo(torno([[lerp(r, R, .40), x], [lerp(r, R, .40) + (q.faixaL || .018), x - .001]], seg), { cor: q.faixa, rug: .8 }); if (q.dupla) M.geo(torno([[lerp(r, R, .66), h * 1.018], [lerp(r, R, .66) + .006, h * 1.016]], seg), { cor: q.faixa, rug: .8 }); }
  if (q.letras) for (const c0 of [0, Math.PI]) for (let i = 0; i < 8; i++) { if (i === 3 && q.vao) continue; const a = c0 + (i - 3.5) * .115, rr = lerp(r, R, .56); M.geo(new THREE.BoxGeometry(.003, .026, .021), { cor: q.letras, rug: .75, luz: 11 }, T(h * 1.018, rr * Math.cos(a), rr * Math.sin(a), a, 0, 0)); } return M; }
