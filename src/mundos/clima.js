// clima.js: céu fotografado, chuva, neve, brasas, relâmpago, reflexo e acabamento de câmera
import * as THREE from 'three';
import { U, GL, tex } from './materiais.js';

export const CEUS = { tarde: { u: .6426, alt: 4.2 }, rosa: { u: .6487, alt: 4.2 }, chuva: { u: .5884, alt: 22.6 }, noite: { u: .5994, alt: 17.3 }, azul: { u: .5996, alt: 6 } };
const uC = () => { const o = {}; for (const [k, v] of Object.entries(U)) o['u' + k[0].toUpperCase() + k.slice(1)] = v; return o; };
export class Ceu {
  constructor() {
    this.u = { t: { value: null }, rot: { value: 0 }, ganho: { value: 1 }, tom: { value: new THREE.Color('#fff') }, aurora: { value: 0 }, chao: { value: 0 }, corChao: { value: new THREE.Color() }, fechado: { value: 0 }, espaco: { value: 0 }, ...uC() };
    const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: this.u, vertexShader: 'varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }',
      fragmentShader: GL + `uniform sampler2D t; uniform float rot,ganho,aurora,chao,fechado,espaco; uniform vec3 tom,corChao; varying vec3 vD;
      void main(){ vec3 d=normalize(vD); if(espaco>0.) d.y=abs(d.y)+.12; float az=fract(atan(d.z,d.x)/6.2831853+.5+rot); float el=asin(clamp(d.y,-1.,1.))/1.5707963; vec3 c=pow(texture2D(t,vec2(az,max(el,.004))).rgb,vec3(2.6))*14.*ganho*tom;
        c*=1.+uClarao*(1.5+6.*nr2(vec2(az*2.,el)))*smoothstep(-.1,.5,el);
        if(aurora>0.&&d.y>.03){ vec2 q=d.xz/(d.y+.18); float n=nr(q*vec2(.06,.02)+uTempo*.0012),r=smoothstep(.13,.0,abs(n-.5)); float f=.5+.5*sin(q.x*9.+nr2(q*.3)*20.); c+=mix(vec3(.10,1.,.42),vec3(.55,.18,.62),smoothstep(.25,.75,d.y))*r*(.55+.45*f)*smoothstep(.03,.25,d.y)*smoothstep(1.,.45,d.y)*aurora; }
        float h=exp(-max(d.y,0.)*mix(9.,2.2,clamp(uNe.x*55.,0.,1.))); float s=pow(max(dot(d,uSol),0.),7.); vec3 n=(uNeCor+uNeSol*s)*(1.+uClarao*2.5); c=mix(c,n,clamp(h*min(1.,.25+uNe.x*120.),0.,1.)); c=mix(c,n,fechado); if(d.y<0.) c=mix(n,corChao,chao*smoothstep(0.,-.22,d.y));
        gl_FragColor=vec4(c,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
    this.malha = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), m); this.malha.frustumCulled = false; this.malha.renderOrder = -10;
  }
  ajustar(r, { ceu, ganho = 1, tom = '#ffffff', az = 0, el = 14, aurora = 0, chao = '#222', fechado = 0, espaco = 0 }) {
    const c = CEUS[ceu]; this.u.t.value = tex(`ceu/${ceu}.webp`, { an: 4 }); this.u.t.value.wrapT = THREE.ClampToEdgeWrapping; this.u.ganho.value = ganho; this.u.tom.value.set(tom); this.u.aurora.value = aurora; this.u.corChao.value.set(chao); this.u.fechado.value = fechado; this.u.espaco.value = espaco;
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
  passo(dt, vc, alt) { this.u.des.value.x += this.q[0] * dt; this.u.des.value.y += this.q[1] * dt; this.u.des.value.z += this.q[2] * dt; this.u.vel.value.set(this.q[0], this.q[1], this.q[2]).sub(vc); for (const k of 'xyz') this.u.des.value[k] = this.u.des.value[k] % 4000; this.u.esc.value = alt * { chuva: 1, neve: .035, brasa: .030, vaga: .055 }[this.tipo]; }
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

// Acabamento: oclusão de contato, raios de sol, brilho das luzes, borrão de velocidade, gotas na lente, filme AgX e cor
const TELA = 'varying vec2 u; void main(){u=uv; gl_Position=vec4(position.xy,0.,1.);}', plano = m => { const c = new THREE.Scene(); c.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m)); return c; };
export class Final {
  constructor(am = 4, fino = true) { this.am = am; this.fino = fino; this.rt = null; this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.sol = new THREE.Vector3(0, 1, 0); const N = fino ? 16 : 12;
    this.u = { t: { value: null }, ta: { value: null }, vel: { value: 0 }, gotas: { value: 0 }, brilho: { value: .1 }, asp: { value: 1 }, sombraCor: { value: new THREE.Color(1, 1, 1) }, luzCor: { value: new THREE.Color(1, 1, 1) }, contraste: { value: 1.26 }, sat: { value: 1.12 }, uTempo: U.tempo, uRuido: U.ruido, foco: { value: new THREE.Vector2(.5, .5) }, raios: { value: 0 }, solP: { value: new THREE.Vector3() } };
    this.cena = plano(new THREE.ShaderMaterial({ depthTest: false, uniforms: this.u, vertexShader: TELA, fragmentShader: `uniform sampler2D t,uRuido,ta; uniform float vel,gotas,brilho,asp,contraste,sat,uTempo,raios; uniform vec3 sombraCor,luzCor,solP; uniform vec2 foco; varying vec2 u;
      float hh(vec2 p){ return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5453); }
      void main(){ vec2 p=u; float gl=0.;
        if(gotas>0.){ for(int k=0;k<2;k++){ float e=k==0?9.:17.; vec2 g=vec2(p.x*asp,p.y)*e; vec2 id=floor(g); float r=hh(id+float(k)*7.); float ph=fract(uTempo*.10*(.5+r)+r*9.); vec2 c=vec2(.25+.5*hh(id+3.),.25+.5*hh(id+5.)); vec2 d=fract(g)-c; d.y*=.82; float R=(.10+.17*r)*smoothstep(0.,.08,ph)*smoothstep(1.,.55,ph)*step(.93,r)*gotas; float l=length(d); if(l<R){ float z=l/R; p-=d/R*z*z*(1.-z*z*z*z)*.034*vec2(1./asp,1.)*(k==0?1.4:1.); gl+=smoothstep(.30,.0,length(d/R-vec2(-.35,.4)))*.05; } } }
        vec2 dir=p-foco; float q=smoothstep(.12,.75,length(dir*vec2(1.,1.15)))*vel; vec3 c=vec3(0.); float j=hh(gl_FragCoord.xy+fract(uTempo)); if(q<.02) c=textureLod(t,p,0.).rgb; else { for(int i=0;i<8;i++){ float f=(float(i)+j)/8.; vec2 s=p-dir*f*q*.050; c+=textureLod(t,s,q*1.2).rgb; } c/=8.; }
        ${fino ? 'float ao=texture2D(ta,p).r; c*=mix(vec3(1.),vec3(ao,ao*.99,ao*.98),1.-.55*smoothstep(.4,2.5,dot(c,vec3(.33))));' : ''}
        vec3 b=vec3(0.); vec2 tx=vec2(.5)/vec2(textureSize(t,0)); for(int l=3;l<8;l++){ float L=float(l); vec2 o=tx*exp2(L); vec3 s=textureLod(t,p+o,L).rgb+textureLod(t,p-o,L).rgb+textureLod(t,p+vec2(o.x,-o.y),L).rgb+textureLod(t,p+vec2(-o.x,o.y),L).rgb; s*=.25; b+=max(s-vec3(.75),0.)*(l<6?1.:1.5); } c+=b*brilho; c+=gl*(.25+c);
        if(raios>0.&&solP.z>0.){ vec2 v=solP.xy-p; float lim=min(1.,.85/max(length(v),.001)); vec3 g=vec3(0.); float w=1.,ji=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))); for(int i=0;i<${N};i++){ vec2 s=p+v*lim*(float(i)+ji)/${N}.; vec3 k=textureLod(t,clamp(s,.002,.998),4.3).rgb; float e=max(k.r,max(k.g,k.b)); g+=k*min(max(e-.8,0.)/max(e,.01),1.)*w; w*=${fino ? '.93' : '.87'}; } g=min(g/${N}.,vec3(2.5)); c+=g*raios*solP.z*smoothstep(1.3,.1,length(v*vec2(asp,1.))); }
        float md=dot(textureLod(t,vec2(.5),9.).rgb,vec3(.3,.59,.11)); c*=clamp(pow(.34/max(md,.01),.18),.86,1.42);
        float lu=dot(c,vec3(.3,.59,.11)); c*=mix(sombraCor,luzCor,smoothstep(.02,.7,lu)); vec2 e=(u-.5)*vec2(1.,.9); c*=1.-dot(e,e)*.75; gl_FragColor=vec4(max(c,0.),1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        vec3 o=gl_FragColor.rgb; o=pow(max(o,0.),vec3(contraste))*1.06; float lo=dot(o,vec3(.2126,.7152,.0722)); o=mix(vec3(lo),o,sat); gl_FragColor.rgb=o+(hh(gl_FragCoord.xy+fract(uTempo*7.))-.5)*.020; }` }));
    if (fino) { this.ua = { z: { value: null }, px: { value: new THREE.Vector2() }, pr: { value: new THREE.Vector4() } }; this.cenaA = plano(new THREE.ShaderMaterial({ depthTest: false, uniforms: this.ua, vertexShader: TELA, fragmentShader: `uniform highp sampler2D z; uniform vec2 px; uniform vec4 pr; varying vec2 u; // pr: tan(fov/2)*aspecto, tan(fov/2), perto, longe
      vec3 P(vec2 p){ ivec2 c=ivec2(clamp(floor(p/px),vec2(0.),1./px-1.)); p=(vec2(c)+.5)*px; float d=texelFetch(z,c,0).r*2.-1.,e=2.*pr.z*pr.w/(pr.w+pr.z-d*(pr.w-pr.z)); return vec3((p*2.-1.)*pr.xy*e,e); }
      void main(){ vec2 u0=(floor(u/px)+.5)*px; vec3 p=P(u0); if(p.z>90.){ gl_FragColor=vec4(1.); return; } vec3 a=P(u0+vec2(px.x,0.))-p,b=p-P(u0-vec2(px.x,0.)),c=P(u0+vec2(0.,px.y))-p,d=p-P(u0-vec2(0.,px.y)); vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(d.z)?c:d)); if(n.z>0.) n=-n;
        vec2 g=mod(gl_FragCoord.xy,4.); float r=fract((g.x+g.y*4.)*.0625*7.+.03),R=clamp(1.1/p.z,0.004,.16),s=0.; for(int i=0;i<12;i++){ float f=(float(i)+.5+r*.9)/12.,t=(float(i)+r*4.)*2.39996; vec2 o=vec2(cos(t),sin(t)*pr.x/pr.y)*f*R; vec2 w=u+o; if(w.x<0.||w.y<0.||w.x>1.||w.y>1.) continue; vec3 v=P(w)-p; float l=dot(v,v); s+=max(0.,dot(v,n)-.012*p.z*.25-.02)/(l+.05)*smoothstep(2.6,.3,l); }
        float o=clamp(1.-s*.20,0.,1.); gl_FragColor=vec4(mix(o*o*(3.-2.*o)*.35+o*.65,1.,smoothstep(45.,90.,p.z))); }` })); this.ub = { a: { value: null } }; this.cenaB = plano(new THREE.ShaderMaterial({ depthTest: false, uniforms: this.ub, vertexShader: TELA, fragmentShader: 'uniform sampler2D a; void main(){ ivec2 c=ivec2(gl_FragCoord.xy),m=textureSize(a,0)-1; float s=0.; for(int y=-2;y<2;y++) for(int x=-2;x<2;x++) s+=texelFetch(a,clamp(c+ivec2(x,y),ivec2(0),m),0).r; gl_FragColor=vec4(s/16.); }' })); } }
  tamanho(w, h) { w = Math.round(w); h = Math.round(h); this.rt?.depthTexture?.dispose(); this.rt?.dispose(); this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: this.am, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); if (this.fino) { const d = this.rt.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); this.ua.z.value = d; this.ra?.dispose(); this.rb?.dispose(); const o = { type: THREE.UnsignedByteType, format: THREE.RedFormat, depthBuffer: false }; this.ra = new THREE.WebGLRenderTarget(w >> 1, h >> 1, o); this.rb = new THREE.WebGLRenderTarget(w >> 1, h >> 1, o); this.ub.a.value = this.ra.texture; this.ua.px.value.set(1 / w, 1 / h); this.u.ta.value = this.rb.texture; } this.u.t.value = this.rt.texture; this.u.asp.value = w / h; }
  desenhar(r, cena, cam) {
    r.setRenderTarget(this.rt); r.clear(); r.render(cena, cam); if (this.fino) { const t = Math.tan(cam.fov * Math.PI / 360); this.ua.pr.value.set(t * cam.aspect, t, cam.near, cam.far); r.setRenderTarget(this.ra); r.render(this.cenaA, this.cam); r.setRenderTarget(this.rb); r.render(this.cenaB, this.cam); }
    const s = this.sp ??= new THREE.Vector3(); s.copy(cam.position).addScaledVector(this.sol, 1000).project(cam); const fr = new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion).dot(this.sol); this.u.solP.value.set(s.x * .5 + .5, s.y * .5 + .5, fr > .05 ? Math.min(1, fr * 1.6) * Math.max(0, 1 - Math.max(0, Math.max(Math.abs(s.x), Math.abs(s.y)) - 1) * 1.4) : 0);
    r.setRenderTarget(null); const tm = r.toneMapping; r.toneMapping = this.tom ?? THREE.AgXToneMapping; r.render(this.cena, this.cam); r.toneMapping = tm; }
}
