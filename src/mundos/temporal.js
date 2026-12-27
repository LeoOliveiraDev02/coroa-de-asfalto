// temporal.js: imagem na resolução cheia da tela, montada com vários quadros seguidos.
// Cada quadro é desenhado menor e deslocado uma fração de ponto; aqui os pontos dos quadros anteriores são levados para o lugar certo e somados.
// Pesos e caixa de cor seguem o Snapdragon Game Super Resolution 2 (Qualcomm, BSD de 3 cláusulas, texto em SGSR-LICENCA.txt);
// amostra do histórico em Catmull-Rom; realce final no estilo do RCAS do FidelityFX FSR 1 (AMD, licença MIT).
import * as THREE from 'three'; import { U } from './materiais.js';
const NC = 12, TELA = 'varying vec2 u; void main(){u=uv; gl_Position=vec4(position.xy,0.,1.);}', plano = (uniforms, fragmentShader) => { const c = new THREE.Scene(); c.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, toneMapped: false, uniforms, vertexShader: TELA, fragmentShader }))); return c; };
const halton = (i, b) => { let f = 1, r = 0; for (; i > 0; i = Math.floor(i / b)) { f /= b; r += f * (i % b); } return r; };
export class Temporal {
  constructor() { this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.n = 0; this.j = [0, 0]; this.corpos = new Map(); this.vez = 0; this.pv = new THREE.Matrix4(); this.pvA = new THREE.Matrix4(); this.valido = false; const M = () => new THREE.Matrix4(), V = v => ({ value: v });
    // 1) para cada ponto: de onde ele veio no quadro anterior (câmera, e carros que andam por conta própria)
    this.um = { z: V(null), tam: V(new THREE.Vector2()), jit: V(new THREE.Vector2()), inv: V(M()), ant: V(M()), nc: V(0), A: V(Array.from({ length: NC }, M)), B: V(Array.from({ length: NC }, M)) };
    this.cM = plano(this.um, `uniform highp sampler2D z; uniform vec2 tam,jit; uniform mat4 inv,ant; uniform int nc; uniform mat4 A[${NC}],B[${NC}]; varying vec2 u;
      void main(){ ivec2 c=ivec2(gl_FragCoord.xy),m=ivec2(tam)-1,k=c; float d=texelFetch(z,c,0).r; for(int i=0;i<4;i++){ ivec2 q=clamp(c+ivec2((i&1)*2-1,(i>>1)*2-1),ivec2(0),m); float e=texelFetch(z,q,0).r; if(e<d){ d=e; k=q; } }
        vec2 n=(vec2(k)+.5-jit)/tam*2.-1.; vec4 v=inv*vec4(n,d*2.-1.,1.); v/=v.w; vec4 p=ant*v; for(int i=0;i<nc;i++){ vec4 l=A[i]*v; if(all(lessThan(abs(l.xyz),vec3(1.)))){ p=B[i]*vec4(l.xyz,1.); break; } }
        vec2 a=p.xy/max(p.w,1e-4); gl_FragColor=vec4((n-a)*.5,p.w<=0.?1.:0.,d); }`);
    // 2) soma o quadro novo ao histórico, já no tamanho da tela
    this.ur = { t: V(null), h: V(null), mv: V(null), tam: V(new THREE.Vector2()), sai: V(new THREE.Vector2()), jit: V(new THREE.Vector2()), novo: V(1), esc: V(1) };
    this.cR = plano(this.ur, `uniform sampler2D t,h,mv; uniform vec2 tam,sai,jit; uniform float novo,esc; varying vec2 u;
      vec3 Y(vec3 c){ return vec3(dot(c,vec3(.25,.5,.25)),dot(c,vec3(.5,0.,-.5)),dot(c,vec3(-.25,.5,-.25))); } vec3 X(vec3 c){ float a=c.x-c.z; return vec3(a+c.y,c.x+c.z,a-c.y); }
      vec3 hist(vec2 q){ vec2 s=q*sai,c=floor(s-.5)+.5,f=s-c,w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),w=w1+w2,a=(c-1.)/sai,b=(c+w2/w)/sai,d=(c+2.)/sai;
        vec4 r=vec4(texture(h,vec2(b.x,a.y)).rgb,1.)*w.x*w0.y+vec4(texture(h,vec2(a.x,b.y)).rgb,1.)*w0.x*w.y+vec4(texture(h,b).rgb,1.)*w.x*w.y+vec4(texture(h,vec2(d.x,b.y)).rgb,1.)*w3.x*w.y+vec4(texture(h,vec2(b.x,d.y)).rgb,1.)*w.x*w3.y; return max(r.rgb/r.w,0.); }
      void main(){ vec2 p=u*tam+jit; ivec2 c=ivec2(floor(p)),m=ivec2(tam)-1; vec2 f=p-vec2(c)-.5; vec3 s=vec3(0.),m1=vec3(0.),m2=vec3(0.); float W=0.,w2=0.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec3 q=Y(texelFetch(t,clamp(c+ivec2(x,y),ivec2(0),m),0).rgb); vec2 d=vec2(x,y)-f; float e=dot(d,d),w=exp(-e*2.6),b=exp(-e*.8); s+=q*w; W+=w; m1+=q*b; m2+=q*q*b; w2+=b; }
        s/=W; m1/=w2; m2=sqrt(max(m2/w2-m1*m1,0.)); vec4 v=texelFetch(mv,clamp(c,ivec2(0),m),0); vec2 a=u-v.xy; float px=length(v.xy*sai);
        if(novo>.5||v.z>.5||a.x<0.||a.y<0.||a.x>1.||a.y>1.){ gl_FragColor=vec4(X(s),1.); return; }
        vec3 o=Y(hist(a)),ex=m2*mix(1.6,1.15,smoothstep(1.,40.,px))+.002,k=(o-m1)/ex; float mk=max(abs(k.x),max(abs(k.y),abs(k.z))); if(mk>1.) o=m1+(o-m1)/mk;
        float perto=exp(-dot(f,f)*esc*2.2),al=mix(.025,.16,perto); al=mix(al,max(al,.16),smoothstep(30.,160.,px)); gl_FragColor=vec4(clamp(X(mix(o,s,al)),0.,1.),1.); }`);
    // 3) realce fino, gotas na lente e grão, na resolução da tela
    this.us = { t: V(null), gotas: V(0), asp: V(1), forca: V(.8), uTempo: U.tempo };
    this.cS = plano(this.us, `uniform sampler2D t; uniform float gotas,asp,forca,uTempo; varying vec2 u; float hh(vec2 p){ return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5453); }
      void main(){ vec2 q=u,px=1./vec2(textureSize(t,0)); float gl=0.; if(gotas>0.) for(int k=0;k<2;k++){ float e=k==0?9.:17.; vec2 g=vec2(q.x*asp,q.y)*e,id=floor(g); float r=hh(id+float(k)*7.),ph=fract(uTempo*.10*(.5+r)+r*9.); vec2 c=vec2(.25+.5*hh(id+3.),.25+.5*hh(id+5.)),d=fract(g)-c; d.y*=.82; float R=(.10+.17*r)*smoothstep(0.,.08,ph)*smoothstep(1.,.55,ph)*step(.93,r)*gotas,l=length(d); if(l<R){ float z=l/R; q-=d/R*z*z*(1.-z*z*z*z)*.034*vec2(1./asp,1.)*(k==0?1.4:1.); gl+=smoothstep(.30,.0,length(d/R-vec2(-.35,.4)))*.05; } }
        vec3 e=texture(t,q).rgb,b=texture(t,q+vec2(0.,px.y)).rgb,d=texture(t,q-vec2(px.x,0.)).rgb,f=texture(t,q+vec2(px.x,0.)).rgb,h=texture(t,q-vec2(0.,px.y)).rgb; vec3 mn=min(min(b,d),min(f,h)),mx=max(max(b,d),max(f,h));
        vec3 A=min(mn,e)/max(4.*mx,1e-3),B=(1.-max(mx,e))/min(4.*mn-4.,-1e-3),L=max(-A,B); float l=max(-.1875,min(max(L.r,max(L.g,L.b)),0.))*forca; vec3 c=(l*(b+d+f+h)+e)/(4.*l+1.); c+=gl*(.35+c);
        gl_FragColor=vec4(c+(hh(gl_FragCoord.xy+fract(uTempo*7.))-.5)*.012,1.); }`); }
  // registra um objeto que anda sozinho: matriz dele e meia caixa (largura, altura, comprimento)
  corpo(k, m, L, W, H) { let c = this.corpos.get(k); if (!c) { c = { a: new THREE.Matrix4(), b: new THREE.Matrix4(), p: new THREE.Vector3(), n: 0 }; this.corpos.set(k, c); } const t = c.a; c.a = c.b; c.b = t; const K = this.K ??= new THREE.Matrix4(); K.set(W * .56, 0, 0, 0, 0, H * .53, 0, H * .53 + .035, 0, 0, L * .53, 0, 0, 0, 0, 1); c.b.multiplyMatrices(m, K); c.p.setFromMatrixPosition(m); if (c.vez !== this.vez) c.a.copy(c.b); c.vez = this.vez + 1; }
  // desloca a câmera uma fração de ponto; depois do desenho tem de voltar
  entorta(cam, w, h, W) { const f = Math.max(8, Math.min(32, Math.round(8 * (W / w) ** 2))); this.n = (this.n + 1) % f; const x = halton(this.n + 1, 2) - .5, y = halton(this.n + 1, 3) - .5; this.j = [x, y]; this.P0 = (this.P0 ??= new THREE.Matrix4()).copy(cam.projectionMatrix); cam.projectionMatrix.elements[8] -= 2 * x / w; cam.projectionMatrix.elements[9] -= 2 * y / h; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); }
  volta(cam) { cam.projectionMatrix.copy(this.P0); cam.projectionMatrixInverse.copy(this.P0).invert(); }
  tamanho(w, h, W, H, z, t) { if (this.w !== w || this.h !== h) { this.w = w; this.h = h; this.rv?.dispose(); this.rv = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); } if (this.W !== W || this.H !== H) { this.W = W; this.H = H; this.H2?.forEach(x => x.dispose()); this.H2 = [0, 1].map(() => new THREE.WebGLRenderTarget(W, H, { type: 'UNSIGNED_INT_2_10_10_10_REV', internalFormat: 'RGB10_A2', format: THREE.RGBAFormat, depthBuffer: false })); this.valido = false; }
    this.um.z.value = z; this.um.tam.value.set(w, h); this.ur.tam.value.set(w, h); this.ur.sai.value.set(W, H); this.ur.t.value = t; this.ur.mv.value = this.rv.texture; this.ur.esc.value = Math.min(4, (W / w) ** 2); this.us.asp.value = W / H; }
  desenhar(r, cam) { const m = this.um, P = (rt, c) => { r.setRenderTarget(rt); r.render(c, this.cam); }; m.jit.value.set(...this.j); this.ur.jit.value.set(...this.j); this.pv.multiplyMatrices(this.P0, cam.matrixWorldInverse); if (!this.valido) this.pvA.copy(this.pv);
    m.inv.value.copy(this.P0).invert(); m.ant.value.multiplyMatrices(this.pvA, cam.matrixWorld); let l = []; for (const [k, c] of this.corpos) { if (c.vez !== this.vez + 1) this.corpos.delete(k); else { c.d = c.p.distanceToSquared(cam.position); if (c.d < 14400) l.push(c); } } l.sort((a, b) => a.d - b.d); l = l.slice(0, NC); m.nc.value = l.length; l.forEach((c, i) => { m.A.value[i].copy(c.b).invert().multiply(cam.matrixWorld); m.B.value[i].multiplyMatrices(this.pvA, c.a); }); this.vez++;
    P(this.rv, this.cM); const [a, b] = this.H2; this.ur.h.value = a.texture; this.ur.novo.value = this.valido ? 0 : 1; P(b, this.cR); this.us.t.value = b.texture; P(null, this.cS); this.H2 = [b, a]; this.pvA.copy(this.pv); this.valido = true; }
}
// textura um degrau mais fina: com vários quadros somados ela não cintila, e a imagem ganha o detalhe que a ampliação perderia
export const LOD = { v: 0 }; export function finura(gl) { const f = gl.shaderSource.bind(gl); gl.shaderSource = (s, t) => f(s, LOD.v && gl.getShaderParameter(s, gl.SHADER_TYPE) === gl.FRAGMENT_SHADER ? t.replace('#define texture2D texture\n', `#define texture2D(a,b) texture(a,b,${LOD.v.toFixed(2)})\n`) : t); }
