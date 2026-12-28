// clima.js: céu fotografado, chuva, neve, brasas, relâmpago, reflexo e acabamento de câmera
import * as THREE from 'three';
import { U, GL, tex, soltaCeu } from './materiais.js';

export const CEUS = { tarde: { u: .6426, alt: 4.2 }, rosa: { u: .6487, alt: 4.2 }, chuva: { u: .5884, alt: 22.6 }, noite: { u: .5994, alt: 17.3 }, azul: { u: .5996, alt: 6 }, neve: { u: .5992, alt: 11.2 }, dia: { u: .6001, alt: 37.8 }, sol: { u: .6372, alt: 12.8 }, cirros: { u: .6392, alt: 5.8 }, nevoa: { u: .4702, alt: 28.7 }, pesado: { u: .4683, alt: 35 }, garoa: { u: .6011, alt: 38.5 }, ouro: { u: .6001, alt: 5.8 } };
const uC = () => { const o = {}; for (const [k, v] of Object.entries(U)) o['u' + k[0].toUpperCase() + k.slice(1)] = v; return o; };
export class Ceu {
  constructor() {
    this.u = { t: { value: null }, rot: { value: 0 }, ganho: { value: 1 }, tom: { value: new THREE.Color('#fff') }, aurora: { value: 0 }, chao: { value: 0 }, corChao: { value: new THREE.Color() }, fechado: { value: 0 }, espaco: { value: 0 }, ...uC() };
    const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: this.u, vertexShader: 'varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }',
      fragmentShader: GL + `uniform sampler2D t; uniform float rot,ganho,aurora,chao,fechado,espaco; uniform vec3 tom,corChao; varying vec3 vD;
      void main(){ vec3 d=normalize(vD); if(espaco>0.) d.y=abs(d.y)+.12; float az=fract(atan(d.z,d.x)/6.2831853+.5+rot); float el=asin(clamp(d.y,-1.,1.))/1.5707963; vec3 c=pow(texture2D(t,vec2(az,max(el,.004))).rgb,vec3(2.6))*14.*ganho*tom;
        c*=1.+uClarao*(1.5+6.*nr2(vec2(az*2.,el)))*smoothstep(-.1,.5,el);
        if(aurora>0.&&d.y>.03){ vec2 q=d.xz/(d.y+.18); float n=nr(q*vec2(.06,.02)+uTempo*.0012),r=smoothstep(.13,.0,abs(n-.5)); float f=.5+.5*sin(q.x*9.+nr2(q*.3)*20.); c+=mix(vec3(.10,1.,.42),vec3(.55,.18,.62),smoothstep(.25,.75,d.y))*r*(.55+.45*f)*smoothstep(.03,.25,d.y)*smoothstep(1.,.45,d.y)*aurora; }
        float h=exp(-max(d.y,0.)*mix(9.,2.2,clamp(uNe.x*55.,0.,1.))); float s=pow(max(dot(d,uSol),0.),7.); vec3 n=(uNeCor+uNeSol*s)*(1.+uClarao*2.5); c=mix(c,n,clamp(h*min(1.,.25+uNe.x*120.),0.,1.)); c=mix(c,n,fechado); if(d.y<0.) c=mix(n,corChao,chao*smoothstep(0.,-.22,d.y));
        gl_FragColor=vec4(c,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
    this.malha = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), m); this.malha.frustumCulled = false; this.malha.renderOrder = 5;
  }
  ajustar(r, { ceu, ganho = 1, tom = '#ffffff', az = 0, el = 14, aurora = 0, chao = '#222', fechado = 0, espaco = 0 }) {
    const c = CEUS[ceu]; soltaCeu(`ceu/${ceu}.webp`); this.u.t.value = tex(`ceu/${ceu}.webp`, { an: 4 }); this.u.t.value.wrapT = THREE.ClampToEdgeWrapping; this.u.ganho.value = ganho; this.u.tom.value.set(tom); this.u.aurora.value = aurora; this.u.corChao.value.set(chao); this.u.fechado.value = fechado; this.u.espaco.value = espaco;
    const a = az * Math.PI / 180, e = el * Math.PI / 180; U.sol.value.set(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)); const u0 = Math.atan2(U.sol.value.z, U.sol.value.x) / (2 * Math.PI) + .5; this.u.rot.value = c.u - u0;
  }
  ambiente(r, size = 256) { const s = new THREE.Scene(), pai = this.malha.parent; this.u.chao.value = 1; s.add(this.malha); const g = new THREE.PMREMGenerator(r), rt = g.fromScene(s, 0, .1, 10, { size }); g.dispose(); this.u.chao.value = 0; if (pai) pai.add(this.malha); return rt; }
}

// Chuva em riscos que respeitam a velocidade do carro; neve e brasas em pontos
export class Precipitacao {
  constructor(tipo, n) {
    this.tipo = tipo; const chuva = tipo === 'chuva', P = [], A = []; const R = Math.random; for (let i = 0; i < n; i++) { const a = [R(), R(), R()], v = R(); if (chuva) { P.push(...a, ...a); A.push(0, v, 1, v); } else { P.push(...a); A.push(0, v); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('a', new THREE.Float32BufferAttribute(A, 2)); const u = this.u = { cx: { value: new THREE.Vector3(30, 20, 30) }, vel: { value: new THREE.Vector3() }, des: { value: new THREE.Vector3() }, cor: { value: new THREE.Color() }, uTempo: U.tempo, esc: { value: 1 } };
    const vs = `attribute vec2 a; uniform vec3 cx,vel,des; uniform float uTempo,esc; varying float vA; void main(){ vec3 p=mod(position*cx-des*(.8+.4*a.y)-cameraPosition,cx)-cx*.5; ${chuva ? 'p+=vel*a.x*(.010+.006*a.y);' : 'p+=vec3(sin(uTempo*1.7+a.y*40.),cos(uTempo*1.3+a.y*70.),sin(uTempo+a.y*90.))*.25;'} vA=(1.-a.x*.9)*smoothstep(.5,.35,length(p)/cx.x)*smoothstep(.6,2.2,length(p)); vec4 q=viewMatrix*vec4(p+cameraPosition,1.); gl_Position=projectionMatrix*q; ${chuva ? '' : 'gl_PointSize=esc*(.5+a.y)/max(-q.z,.5);'} }`;
    const mt = { transparent: true, depthWrite: false, uniforms: u, vertexShader: vs, blending: tipo === 'neve' ? THREE.NormalBlending : THREE.AdditiveBlending, fragmentShader: chuva ? 'uniform vec3 cor; varying float vA; void main(){ gl_FragColor=vec4(cor*vA,1.); }' : `uniform vec3 cor; varying float vA; void main(){ float r=length(gl_PointCoord-.5)*2.; if(r>1.)discard; gl_FragColor=vec4(cor${tipo === 'neve' ? '' : '*vA*(1.-r)'},${tipo === 'neve' ? 'vA*(1.-r)*.9' : '1.'}); }` };
    this.obj = chuva ? new THREE.LineSegments(g, new THREE.ShaderMaterial(mt)) : new THREE.Points(g, new THREE.ShaderMaterial(mt)); this.obj.frustumCulled = false; this.obj.renderOrder = 20; this.q = { chuva: [1.5, -11, .6], neve: [2.2, -1.7, .8], brasa: [1, 2.3, .5], vaga: [.25, .15, .2] }[tipo];
  }
  passo(dt, vc, alt) { this.u.des.value.x += this.q[0] * dt; this.u.des.value.y += this.q[1] * dt; this.u.des.value.z += this.q[2] * dt; this.u.vel.value.set(this.q[0], this.q[1], this.q[2]).sub(vc); for (const k of 'xyz') this.u.des.value[k] = this.u.des.value[k] % 4000; this.u.esc.value = alt * (this.k || 1) * { chuva: 1, neve: .035, brasa: .030, vaga: .055 }[this.tipo]; }
}

// Reflexo: desenha a cena espelhada no plano da pista (ou da água) sob o carro
export class Espelho {
  constructor(w = 640, h = 360) { this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 0 }); this.cam = new THREE.PerspectiveCamera(); this.pl = new THREE.Plane(); this.cp = new THREE.Vector4(); U.refl.value = this.rt.texture; }
  desenhar(r, cena, cam, ponto, n, esconder) {
    const v = cam.position.clone().sub(ponto), d = v.dot(n); if (d < .02) return; const c = this.cam; c.position.copy(cam.position).addScaledVector(n, -2 * d); const fr = new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion), up = new THREE.Vector3(0, 1, 0).applyQuaternion(cam.quaternion); fr.reflect(n); up.reflect(n); c.up.copy(up); c.lookAt(c.position.clone().add(fr)); c.projectionMatrix.copy(cam.projectionMatrix); c.near = cam.near; c.far = cam.far; c.updateMatrixWorld(); c.matrixWorldInverse.copy(c.matrixWorld).invert();
    // imagem espelhada na horizontal: corrige na matriz de textura
    U.reflM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    this.pl.setFromNormalAndCoplanarPoint(n, ponto).applyMatrix4(c.matrixWorldInverse); const p = this.cp.set(this.pl.normal.x, this.pl.normal.y, this.pl.normal.z, this.pl.constant + .02), P = c.projectionMatrix.elements, q = new THREE.Vector4((Math.sign(p.x) + P[8]) / P[0], (Math.sign(p.y) + P[9]) / P[5], -1, (1 + P[10]) / P[14]); p.multiplyScalar(2 / p.dot(q)); P[2] = p.x; P[6] = p.y; P[10] = p.z + 1; P[14] = p.w; c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
    U.refl.value = this.vazio ??= new THREE.DataTexture(new Uint8Array(4), 1, 1); const vis = esconder.map(o => o.visible); esconder.forEach(o => o.visible = false); const f = U.reflF.value; U.reflF.value = 0; const sa = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; r.setRenderTarget(this.rt); r.clear(); r.render(cena, c); r.setRenderTarget(null); U.refl.value = this.rt.texture; r.shadowMap.autoUpdate = sa; U.reflF.value = f; esconder.forEach((o, i) => o.visible = vis[i]);
  }
}

export { Final } from './final.js';
