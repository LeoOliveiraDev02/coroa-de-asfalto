// estudio.js: iluminação de estúdio (caixas de luz) feita em código e piso com reflexo
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';

export function ambienteEstudio(renderer, { tom = '#d9d2c6', size = 512 } = {}) {
  const c = new THREE.Scene(), box = new THREE.BoxGeometry(1, 1, 1);
  const cx = (cor, i, p, s, r = [0, 0, 0]) => { const k = s.indexOf(Math.min(...s)), ab = ['yz', 'xz', 'xy'][k]; // caixa difusora: brilho cai suavemente nas bordas
    const m = new THREE.Mesh(box, new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, uniforms: { c: { value: new THREE.Color(cor).multiplyScalar(i * .5) } }, vertexShader: 'varying vec3 p; void main(){p=position*2.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader: `uniform vec3 c; varying vec3 p; void main(){ vec2 a=abs(p.${ab}); vec2 e=1.-smoothstep(vec2(${s[ab === 'yz' ? 1 : 0] < 2 ? '.05' : '.45'},${s[ab === 'xy' ? 1 : 2] < 2 ? '.05' : '.45'}),vec2(1.),a); gl_FragColor=vec4(c*e.x*e.y,1.);} ` })); m.position.set(...p); m.scale.set(...s); m.rotation.set(...r); c.add(m); };
  const sala = new THREE.Mesh(new THREE.SphereGeometry(30, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 p; void main(){p=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'varying vec3 p; void main(){ float h=p.y; vec3 a=mix(vec3(.050,.047,.044),vec3(.13,.125,.12),smoothstep(-.05,.35,h)); a=mix(a,vec3(.030,.030,.032),smoothstep(.35,1.,h)); a=mix(vec3(.10,.095,.088),a,smoothstep(-.12,.0,h)); gl_FragColor=vec4(a,1.);} ' })); c.add(sala);
  // teto: três faixas longas paralelas ao carro
  cx('#fff6ea', 15, [0, 7, 0], [2.0, .05, 18]); cx('#fff6ea', 9, [-4.4, 5.8, 0], [1.3, .05, 17], [0, 0, .5]); cx('#fff6ea', 9, [4.4, 5.8, 0], [1.3, .05, 17], [0, 0, -.5]);
  // paredes de luz laterais (horizonte do reflexo)
  cx('#ffe9d2', 5.0, [9, 2.7, 1], [.05, 2.4, 15]); cx('#e6ecfa', 3.8, [-9, 2.7, -1], [.05, 2.4, 15]);
  cx('#ffffff', 6, [2.5, 3.2, 11], [7, 2.4, .05]); cx('#ffd9b0', 7, [-3, 3, -11], [6, 2.6, .05]);
  const g = new THREE.PMREMGenerator(renderer), rt = g.fromScene(c, 0, .1, 60, { size, position: new THREE.Vector3(0, .5, 0) }); g.dispose(); return rt.texture;
}

export function pisoEstudio(sombraURL, { res = 1024 } = {}) {
  const sh = new THREE.TextureLoader().load(sombraURL); sh.colorSpace = THREE.NoColorSpace;
  const r = new Reflector(new THREE.CircleGeometry(26, 64), { textureWidth: res, textureHeight: res, clipBias: .002, multisample: 0, shader: {
    name: 'PisoEstudio', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, tSombra: { value: sh }, px: { value: 1 / res }, carro: { value: new THREE.Vector4(0, 0, 0, 1) } },
    vertexShader: 'uniform mat4 textureMatrix; varying vec4 vUv; varying vec3 vW; void main(){ vUv=textureMatrix*vec4(position,1.); vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `uniform sampler2D tDiffuse,tSombra; uniform float px; varying vec4 vUv; varying vec3 vW;
      float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
      float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
      void main(){ vec2 u=vUv.xy/vUv.w; vec3 V=normalize(cameraPosition-vW); float d=length(vW.xz);
        float m=n(vW.xz*3.)*.5+n(vW.xz*11.)*.3+n(vW.xz*47.)*.2; vec3 s=vec3(0.); float tw=0.; float j=h(gl_FragCoord.xy)*6.283;
        for(int i=0;i<14;i++){ float a=j+float(i)*2.4, q=sqrt((float(i)+.5)/14.); float w=1.-.5*q; s+=min(texture2D(tDiffuse,u+vec2(cos(a),sin(a)*1.7)*q*(.0035+.006*m)).rgb,vec3(4.))*w; tw+=w; } s/=tw;
        vec2 su=vec2(.5-vW.x/3.2,.5+vW.z/6.4); float sb=1.; if(all(greaterThan(su,vec2(0.)))&&all(lessThan(su,vec2(1.)))) sb=texture2D(tSombra,su).r;
        float F=.045+.75*pow(1.-max(V.y,0.),4.2);
        vec3 base=vec3(.150,.143,.135)*(.86+.28*m); base*=mix(.22,1.,smoothstep(12.,1.5,d)); base*=mix(.03,1.,sb*sb);
        vec3 c=base+s*F*(1.15-.5*m); vec3 fundo=vec3(.034,.031,.028); c=mix(c,fundo,smoothstep(5.,19.,d)); gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` } });
  r.rotation.x = -Math.PI / 2;
  // ciclorama: fundo infinito com luz rasante, na mesma cor em que o piso termina
  const f = new THREE.Mesh(new THREE.SphereGeometry(26, 48, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, vertexShader: 'varying vec3 p; void main(){p=position/26.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 p; void main(){ float y=max(p.y,0.); vec3 c=mix(vec3(.034,.031,.028),vec3(.0075,.007,.0068),smoothstep(0.,.42,y)); float g=fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.23)))*43758.5)-.5; gl_FragColor=vec4(c*(1.+g*.06),1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' }));
  f.rotation.x = Math.PI / 2; f.renderOrder = -2; r.add(f); return r;
}
