// malha.js: junta muitas peças em uma malha só, com cor, rugosidade, metal e luz guardados em cada vértice.
// Um carro inteiro vira poucas chamadas de desenho, o que segura o FPS no celular.
import * as THREE from 'three';
export const LUZ = { nada: 0, farol: 1, lanterna: 2, freio: 3, re: 4, seta: 5, neon: 6, giroA: 7, giroB: 8, painel: 9 };
const cor0 = new THREE.Color();
export class Malha {
  constructor() { this.P = []; this.N = []; this.C = []; this.A = []; this.I = []; this.n = 0; }
  // m: { cor, rug, metal, luz }
  geo(g, m = {}, mat = null) { if (mat) { g = g.clone(); g.applyMatrix4(mat); } if (!g.attributes.normal) g.computeVertexNormals(); const p = g.attributes.position, n = g.attributes.normal, b = this.n; cor0.set(m.cor ?? '#222'); const r = m.rug ?? .5, k = m.metal ?? 0, l = m.luz ?? 0; for (let i = 0; i < p.count; i++) { this.P.push(p.getX(i), p.getY(i), p.getZ(i)); this.N.push(n.getX(i), n.getY(i), n.getZ(i)); this.C.push(cor0.r, cor0.g, cor0.b); this.A.push(r, k, l); } if (g.index) for (const i of g.index.array) this.I.push(b + i); else for (let i = 0; i < p.count; i++) this.I.push(b + i); if (mat && mat.determinant() < 0) { const I = this.I, f = I.length - (g.index ? g.index.count : p.count); for (let i = f; i < I.length; i += 3) { const t = I[i]; I[i] = I[i + 2]; I[i + 2] = t; } } this.n += p.count; return this; }
  par(g, m) { this.geo(g, m); return this.geo(g, m, ESP); } // peça e o espelho dela do outro lado
  caixa(w, h, d, x, y, z, m, rx = 0, ry = 0, rz = 0) { return this.geo(new THREE.BoxGeometry(w, h, d), m, T(x, y, z, rx, ry, rz)); }
  cil(r1, r2, h, x, y, z, m, eixo = 'y', seg = 14, aberto = false) { return this.geo(new THREE.CylinderGeometry(r1, r2, h, seg, 1, aberto), m, T(x, y, z, eixo === 'z' ? Math.PI / 2 : 0, 0, eixo === 'x' ? Math.PI / 2 : 0)); }
  tubo(pts, r, m, seg = 24, rad = 8, fecha = false) { return this.geo(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)), fecha, 'catmullrom', .35), seg, r, rad, fecha), m); }
  fim() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.C, 3)); g.setAttribute('aux', new THREE.Float32BufferAttribute(this.A, 3)); g.setIndex(this.I); return g; }
}
const e = new THREE.Euler(), q = new THREE.Quaternion(), um = new THREE.Vector3(1, 1, 1);
export const T = (x, y, z, rx = 0, ry = 0, rz = 0, s = 1) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), q.setFromEuler(e.set(rx, ry, rz)), Array.isArray(s) ? new THREE.Vector3(...s) : s === 1 ? um : new THREE.Vector3(s, s, s));
export const ESP = new THREE.Matrix4().makeScale(-1, 1, 1);

// material único das peças: lê cor, rugosidade, metal e luz de cada vértice. luzes: intensidade de cada grupo
export function matPecas({ luzes, dano = null, inst = false } = {}) {
  const u = { uL: { value: luzes || new Float32Array(10) }, uNeonCor: { value: new THREE.Color('#ff7a2a') }, uDano: { value: dano || Array.from({ length: 8 }, () => new THREE.Vector4(0, 0, 0, 0)) } };
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 1, side: THREE.DoubleSide }); m.u = u;
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aux; varying vec3 vAux; uniform vec4 uDano[8];').replace('#include <begin_vertex>', '#include <begin_vertex>\nvAux=aux; ' + AMASSA);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vAux; uniform float uL[10]; uniform vec3 uNeonCor;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=vAux.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=vAux.y;').replace('#include <emissivemap_fragment>', 'int gLz=int(vAux.z+.5); if(gLz>0){ float k=uL[gLz]; vec3 c=gLz==6?uNeonCor:diffuseColor.rgb; totalEmissiveRadiance+=c*k; }'); }; m.customProgramCacheKey = () => 'pecas'; return m; }
// amassado: cada batida empurra os vértices próximos para dentro (só visual)
export const AMASSA = 'for(int i=0;i<8;i++){ vec4 q=uDano[i]; if(q.w<=0.) continue; vec3 d=transformed-q.xyz; float l=length(d*vec3(1.,1.15,1.)); float f=smoothstep(.95,.0,l)*q.w; vec3 dir=normalize(vec3(q.x,q.y*.25-.1,q.z)); float am=sin(d.y*23.+d.z*17.)*.28+sin(d.z*31.-d.x*19.)*.22+1.; transformed-=dir*f*.24*am; }';
