# kit.py: prédios montados por peças (parede, janela com moldura, sacada, vitrine, marquise, cornija). A textura vem de fotos 4K que se repetem em metros,
# então a parede é nítida a qualquer distância. Cada modelo sai em dois níveis: 0 perto e 1 meia distância
import numpy as np,json,sys,os,random,math
# materiais: 0 a 24 são camadas de foto (ver materiais.py); os outros são calculados
REB,REBS,REBV,REBE,CON8,CONT,CONC,PLACA,TIJ,TIJM,TIJP,TIJF,PAST,PASB,PEDR,TRAV,GRAF,ARENI,GRANI,ESCU,PORTA,METAL,MAD,TELHA,MANTA=range(25)
VJ,VL,VC,LET,FER,ALU,PIN,PVC,TOL,NEG,LUZ=32,33,34,35,36,37,38,39,40,41,43
class Malha:
    def __init__(s,lod): s.V=[];s.I=[];s.lod=lod;s.n=0
    def quad(s,p,mat,slot=0,uv=((0,0),(1,0),(1,1),(0,1))):
        p=np.asarray(p,float);n=np.cross(p[1]-p[0],p[2]-p[0]);l=np.linalg.norm(n)
        if l<1e-9: n=np.cross(p[2]-p[0],p[3]-p[0]);l=np.linalg.norm(n)
        if l<1e-9: return
        n/=l
        for q,u in zip(p,uv): s.V.append((*q,*n,*u,mat,slot))
        k=s.n;s.I+=[k,k+1,k+2,k,k+2,k+3];s.n+=4
class Face:
    def __init__(s,m,o,e,n,W): s.m,s.o,s.e,s.nn,s.W=m,np.array(o,float),np.array(e,float),np.array(n,float),W
    def p(s,x,y,n=0): return s.o+s.e*x+s.nn*n+np.array([0,y,0])
    def ret(s,x0,y0,x1,y1,n,mat,slot=0,uv=None): s.m.quad([s.p(x0,y0,n),s.p(x1,y0,n),s.p(x1,y1,n),s.p(x0,y1,n)],mat,slot,uv or((0,0),(1,0),(1,1),(0,1)))
    def cx(s,x0,y0,x1,y1,n0,n1,mat,slot=0,f='fedcb'): # f frente, e esquerda, d direita, c cima, b baixo
        p=s.p
        if 'f' in f: s.ret(x0,y0,x1,y1,n1,mat,slot)
        if 'e' in f: s.m.quad([p(x0,y0,n0),p(x0,y0,n1),p(x0,y1,n1),p(x0,y1,n0)],mat,slot)
        if 'd' in f: s.m.quad([p(x1,y0,n1),p(x1,y0,n0),p(x1,y1,n0),p(x1,y1,n1)],mat,slot)
        if 'c' in f: s.m.quad([p(x0,y1,n1),p(x1,y1,n1),p(x1,y1,n0),p(x0,y1,n0)],mat,slot)
        if 'b' in f: s.m.quad([p(x0,y0,n0),p(x1,y0,n0),p(x1,y0,n1),p(x0,y0,n1)],mat,slot)
    def vao(s,x0,y0,x1,y1,n0,n1,mat,slot=0,f='edcb'): # lados de dentro do buraco: n0 na parede, n1 no fundo
        p=s.p
        if 'e' in f: s.m.quad([p(x0,y0,n0),p(x0,y0,n1),p(x0,y1,n1),p(x0,y1,n0)],mat,slot)
        if 'd' in f: s.m.quad([p(x1,y0,n1),p(x1,y0,n0),p(x1,y1,n0),p(x1,y1,n1)],mat,slot)
        if 'c' in f: s.m.quad([p(x0,y1,n1),p(x1,y1,n1),p(x1,y1,n0),p(x0,y1,n0)],mat,slot)
        if 'b' in f: s.m.quad([p(x0,y0,n0),p(x1,y0,n0),p(x1,y0,n1),p(x0,y0,n1)],mat,slot)
    def parede(s,x0,y0,x1,y1,bur,mat,slot=0,n=0):
        X=sorted({x0,x1,*[min(max(a,x0),x1) for b in bur for a in(b[0],b[2])]});Y=sorted({y0,y1,*[min(max(a,y0),y1) for b in bur for a in(b[1],b[3])]})
        for j in range(len(Y)-1):
            c=(Y[j]+Y[j+1])/2;i=0
            while i<len(X)-1:
                cheio=lambda i:not any(b[0]<(X[i]+X[i+1])/2<b[2] and b[1]<c<b[3] for b in bur)
                if not cheio(i): i+=1;continue
                k=i
                while k+1<len(X)-1 and cheio(k+1): k+=1
                s.ret(X[i],Y[j],X[k+1],Y[j+1],n,mat,slot);i=k+1
R=random.Random(1)
def sala(): return R.randrange(256)
# janela: moldura, folhas, peitoril. uv = pedaço da sala que aparece; slot = sorte da sala
def janela(F,x0,y0,x1,y1,n=0,prof=.16,folhas=2,trav=0,fer=ALU,mp=REB,ms=1,peit=1,grade=0,guarn=0,sl=None):
    L=F.m.lod;s=sala() if sl is None else sl;w=x1-x0;h=y1-y0;uv=((.08,.30),(.92,.30),(.92,.88),(.08,.88)) if h<2 else((.08,.02),(.92,.02),(.92,.84),(.08,.84))
    if L: F.ret(x0,y0,x1,y1,n+.012,VJ,s,uv);return
    F.vao(x0,y0,x1,y1,n,n-prof,mp,ms);f=n-prof;F.ret(x0,y0,x1,y1,f+.015,VJ,s,uv);b=.05
    F.cx(x0,y0,x1,y0+b,f,f+.05,fer,0,'fc');F.cx(x0,y1-b,x1,y1,f,f+.05,fer,0,'fb');F.cx(x0,y0+b,x0+b,y1-b,f,f+.05,fer,0,'fd');F.cx(x1-b,y0+b,x1,y1-b,f,f+.05,fer,0,'fe')
    for i in range(1,folhas): x=x0+w*i/folhas;F.cx(x-.03,y0+b,x+.03,y1-b,f,f+.045,fer,0,'fed')
    if trav: y=y0+h*trav;F.cx(x0+b,y-.025,x1-b,y+.025,f,f+.045,fer,0,'fcb')
    if peit: F.cx(x0-.08,y0-.07,x1+.08,y0,n,n+.07,CON8 if peit==1 else peit,0)
    if guarn:
        g=.13;F.cx(x0-g,y0,x0,y1+g,n,n+.045,REB,2,'fedc');F.cx(x1,y0,x1+g,y1+g,n,n+.045,REB,2,'fedc');F.cx(x0,y1,x1,y1+g,n,n+.045,REB,2,'fcb')
    if grade:
        k=max(3,int(w/.13))
        for i in range(k+1): x=x0+w*i/k;F.ret(x-.009,y0,x+.009,y1,n+.03,FER)
        for y in(y0+.04,y0+h*.5,y1-.04): F.ret(x0,y-.012,x1,y+.012,n+.034,FER)
def ar(F,x,y,n=0): # condensadora com suporte
    if F.m.lod: return
    F.cx(x,y,x+.82,y+.56,n+.06,n+.36,PVC,0);F.ret(x+.07,y+.06,x+.55,y+.50,n+.364,NEG,1);F.cx(x+.1,y-.05,x+.14,y,n,n+.36,FER,0);F.cx(x+.68,y-.05,x+.72,y,n,n+.36,FER,0)
def persiana(F,x0,y0,x1,y1,n=0): # veneziana de madeira aberta dos dois lados
    if F.m.lod: return
    w=(x1-x0)/2;F.cx(x0-w-.03,y0,x0-.03,y1,n,n+.05,PIN,3);F.cx(x1+.03,y0,x1+w+.03,y1,n,n+.05,PIN,3)
def sacada(F,x0,x1,y,pr=1.2,tipo='grade',alt=1.05,slot=2,sup=0): # laje e guarda-corpo
    L=F.m.lod;F.cx(x0,y-.16,x1,y,0,pr,REB,slot)
    if tipo=='muro' or L: F.cx(x0,y,x1,y+alt,pr-.12,pr,REB if tipo!='vidro' else VC,slot if tipo=='muro' else 2 if tipo=='grade' else 7,'fc' if L else 'fc');F.cx(x0,y,x0+.12,y+alt,0,pr-.12,REB if tipo!='vidro' else VC,slot,'ec');F.cx(x1-.12,y,x1,y+alt,0,pr-.12,REB if tipo!='vidro' else VC,slot,'dc'); 
    if L: return
    if tipo=='muro':
        F.m.quad([F.p(x1-.12,y,pr-.12),F.p(x0+.12,y,pr-.12),F.p(x0+.12,y+alt,pr-.12),F.p(x1-.12,y+alt,pr-.12)],REB,slot);return
    if tipo=='vidro':
        F.cx(x0,y+.06,x1,y+alt-.05,pr-.03,pr-.01,VC,7,'f');F.cx(x0,y+alt-.05,x1,y+alt,pr-.05,pr+.01,ALU,0);F.cx(x0,y+.06,x0+.02,y+alt,0,pr,VC,7,'e');F.cx(x1-.02,y+.06,x1,y+alt,0,pr,VC,7,'d');return
    k=int((x1-x0)/.14)
    for i in range(k+1): x=x0+.01+(x1-x0-.02)*i/k;F.ret(x-.009,y,x+.009,y+alt,pr-.02,FER)
    for sx,q in((x0+.012,'e'),(x1-.012,'d')):
        for i in range(int(pr/.14)): a=.05+i*.14;(F.m.quad([F.p(sx,y,a),F.p(sx,y,a+.018),F.p(sx,y+alt,a+.018),F.p(sx,y+alt,a)],FER) if q=='e' else F.m.quad([F.p(sx,y,a+.018),F.p(sx,y,a),F.p(sx,y+alt,a),F.p(sx,y+alt,a+.018)],FER))
        F.cx(sx-.02,y+alt-.03,sx+.02,y+alt+.02,0,pr,FER,0)
    F.cx(x0,y+alt-.03,x1,y+alt+.02,pr-.045,pr+.005,FER,0)
def letreiro(F,x0,y0,x1,y1,n,q=None,luz=0): # 60 letreiros, cada um 7:1
    q=R.randrange(60) if q is None else q;w,h=x1-x0,y1-y0;a,b,c,d=0,0,1,1

    F.cx(x0,y0,x1,y1,n,n+.16,FER,0,'edcb');F.ret(x0,y0,x1,y1,n+.162,LET,q,((a,b),(c,b),(c,d),(a,d)))
def toldo(F,x0,x1,y,pr=1.1,cai=.55,slot=4):
    p=F.p;F.m.quad([p(x0,y-cai,pr),p(x1,y-cai,pr),p(x1,y,0),p(x0,y,0)],TOL,slot,((x0,0),(x1,0),(x1,1),(x0,1)));F.m.quad([p(x0,y-cai-.2,pr),p(x1,y-cai-.2,pr),p(x1,y-cai,pr),p(x0,y-cai,pr)],TOL,slot,((x0,0),(x1,0),(x1,1),(x0,1)))
    if F.m.lod: return
    F.m.quad([p(x1,y-.02,0),p(x0,y-.02,0),p(x0,y-cai-.02,pr),p(x1,y-cai-.02,pr)],TOL,slot,((x1,0),(x0,0),(x0,1),(x1,1)));F.m.quad([p(x0,y-cai,0),p(x0,y-cai,pr),p(x0,y,0),p(x0,y,0)],TOL,slot);F.m.quad([p(x1,y-cai,pr),p(x1,y-cai,0),p(x1,y,0),p(x1,y,0)],TOL,slot)
# loja no térreo: vitrine, aberta, fechada ou garagem. ocupa x0..x1 e 0..alt; devolve o buraco
def loja(F,x0,x1,alt=3.3,tipo=None,base=GRAF,let=1,tl=None,n=0,q=None,cob=None):
    L=F.m.lod;tipo=tipo or R.choice(['vitrine','vitrine','aberta','aberta','fechada']);s=sala();w=x1-x0;pf=.42 if tipo=='vitrine' else .30;f=n-pf
    F.vao(x0,.0,x1,alt,n,f,base,0,'edc')
    if tipo=='fechada': F.ret(x0,.0,x1,alt,f,PORTA,5);F.cx(x0,alt-.38,x1,alt,f,f+.16,PORTA,5,'fb')
    elif tipo=='garagem': F.ret(x0,0,x1,alt,f,METAL,5);[F.cx(x0+w*i/4-.03,0,x0+w*i/4+.03,alt,f,f+.05,FER,0,'fed') for i in range(5) if not L]
    elif tipo=='aberta':
        F.ret(x0,.0,x1,alt-.35,f,VL,128+s%128,((.02,.0),(.98,.0),(.98,.86),(.02,.86)));F.cx(x0,alt-.42,x1,alt,f,f+.2,PORTA,5,'fb')
        if not L: F.cx(x0,0,x0+.06,alt-.42,f,f+.08,FER,0,'fd');F.cx(x1-.06,0,x1,alt-.42,f,f+.08,FER,0,'fe')
    else:
        F.ret(x0,.12,x1,alt,f,VL,s%128,((.02,.03),(.98,.03),(.98,.97),(.02,.97)));F.cx(x0,0,x1,.12,f,f+.06,base,0,'fc')
        if not L:
            fe=R.choice([FER,ALU,FER]);y=2.35
            for a in(x0+.025,x1-.025): F.cx(a-.03,.12,a+.03,alt,f,f+.06,fe,0,'fed')
            F.cx(x0,y-.03,x1,y+.03,f,f+.06,fe,0,'fcb');F.cx(x0,alt-.06,x1,alt,f,f+.06,fe,0,'fb');px=x0+w*R.choice([.32,.5,.68]);k=max(2,round(w/1.5))
            for i in range(1,k):
                x=x0+w*i/k
                if abs(x-px)>.6: F.cx(x-.025,.12,x+.025,alt,f,f+.05,fe,0,'fed')
            for a in(px-.5,px+.5): F.cx(a-.04,.02,a+.04,y,f,f+.08,fe,0,'fed')
            F.cx(px+.34,.85,px+.38,1.45,f+.05,f+.12,ALU,0)
    if let: lw=min(w,5.2);h=max(lw/6.6,.5);c=(x0+x1)/2;letreiro(F,c-lw/2,alt+.12,c+lw/2,alt+.12+h,n,q)
    tl=R.random()<.3 if tl is None else tl
    if tl: toldo(F,x0-.05,x1+.05,alt+.06,1.15,.5)
    return(x0,-1,x1,alt)
def cornija(F,x0,x1,y,pas=((.18,.10),(.16,.22),(.10,.34)),mat=REB,slot=2,n=0):
    if F.m.lod: h=sum(a for a,_ in pas);F.cx(x0-pas[-1][1],y,x1+pas[-1][1],y+h,n,n+pas[-1][1],mat,slot);return
    for h,e in pas: F.cx(x0-e,y,x1+e,y+h,n,n+e,mat,slot);y+=h
class Predio:
    def __init__(s,W,D,H,lod): s.W,s.D,s.H=W,D,H;s.m=Malha(lod);s.lod=lod;s.F=s.faces(W,D)
    def faces(s,W,D,cx=0,cz=0,y=0): a,b=W/2,D/2;return[Face(s.m,(cx-a,y,cz+b),(1,0,0),(0,0,1),W),Face(s.m,(cx+a,y,cz+b),(0,0,-1),(1,0,0),D),Face(s.m,(cx+a,y,cz-b),(-1,0,0),(0,0,-1),W),Face(s.m,(cx-a,y,cz-b),(0,0,1),(-1,0,0),D)]
    def topo(s,W,D,y,par=1.0,mat=REB,slot=1,esp=.22,cx=0,cz=0,cap=2,manta=MANTA): # laje com mureta
        m=s.m;a,b=W/2,D/2;q=lambda x0,z0,x1,z1,y,mt,sl:m.quad([(cx+x0,y,cz+z1),(cx+x1,y,cz+z1),(cx+x1,y,cz+z0),(cx+x0,y,cz+z0)],mt,sl);q(-a,-b,a,b,y-par,manta,0)
        for f in s.faces(W-2*esp,D-2*esp,cx,cz): w=f.W;m.quad([f.p(w,y-par,0),f.p(0,y-par,0),f.p(0,y,0),f.p(w,y,0)],mat,slot)
        e=.04
        for x0,z0,x1,z1 in((-a-e,b-esp,a+e,b+e),(-a-e,-b-e,a+e,-b+esp),(-a-e,-b+esp,-a+esp,b-esp),(a-esp,-b+esp,a+e,b-esp)): q(x0,z0,x1,z1,y+.05,CON8 if cap==2 else mat,0 if cap==2 else slot)
        for f in s.faces(W+2*e,D+2*e,cx,cz): f.ret(0,y-.03,f.W,y+.05,0,CON8 if cap==2 else mat,0 if cap==2 else slot)
    def bloco(s,x0,z0,x1,z1,y0,y1,mat,slot=0,teto=1):
        for f in s.faces(x1-x0,z1-z0,(x0+x1)/2,(z0+z1)/2): f.ret(0,y0,f.W,y1,0,mat,slot)
        if teto: s.m.quad([(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],mat,slot)
    def tralha(s,W,D,y,cx=0,cz=0,cheio=1): # caixa d'água, casa de máquinas, condensadoras, antena
        a,b=W/2-1,D/2-1
        if a>1.5 and b>1.5:
            w,d=min(W*.34,4.2),min(D*.34,4.5);x,z=cx+R.uniform(-a+w/2,a-w/2)*.6,cz-R.uniform(0,.5)*(b-d/2);s.bloco(x-w/2,z-d/2,x+w/2,z+d/2,y,y+2.7,REB,1)
            if not s.lod: f=s.faces(w,d,x,z)[0];f.ret(w*.3,y+.02,w*.3+.9,y+2.1,.02,PIN,3)
            s.bloco(x-w*.36,z-d*.36,x+w*.36,z+d*.3,y+2.7,y+4.3,REB,2)
        if s.lod: return
        for _ in range(cheio*R.randrange(2,6)):
            x,z=cx+R.uniform(-a,a),cz+R.uniform(-b,b);f=s.faces(.95,.4,x,z);[g.ret(0,y+.12,g.W,y+.85,0,PVC,0) for g in f];s.m.quad([(x-.475,y+.85,z+.2),(x+.475,y+.85,z+.2),(x+.475,y+.85,z-.2),(x-.475,y+.85,z-.2)],PVC);f[0].ret(.08,y+.18,.6,y+.78,.004,NEG,1)
        for _ in range(R.randrange(1,3)): x,z=cx+R.uniform(-a,a),cz+R.uniform(-b,b);h=R.uniform(2,4);[g.ret(0,y,g.W,y+h,0,FER) for g in s.faces(.04,.04,x,z)];[[g.ret(0,y+h-.25*k-.02,g.W,y+h-.25*k+.02,0,FER) for g in s.faces(1.1-.15*k,.03,x,z)] for k in range(4)]
def divide(W,larg,mg=0): # quantos vãos cabem
    k=max(1,int(round((W-2*mg)/larg)));v=(W-2*mg)/k;return[(mg+i*v,mg+(i+1)*v) for i in range(k)]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tipos.py')).read())
if __name__=='__main__':
    O=sys.argv[1];so=sys.argv[2:];os.makedirs(O,exist_ok=True);L=[]
    for i,(nome,t,fn,a) in enumerate(LISTA):
        r=[]
        for lod in(0,1):
            R.seed(nome+'7');b=fn(lod,**a);V=np.array(b.m.V,'f8');I=np.array(b.m.I,'i4').reshape(-1,3);r.append((V,I))
        if not so or nome in so: np.savez_compressed(f'{O}/{nome}.npz',V0=r[0][0].astype('f4'),I0=r[0][1],V1=r[1][0].astype('f4'),I1=r[1][1])
        L.append(dict(u=nome,t=t,w=b.W,d=b.D,h=round(b.H,2)));print(i,nome,t,b.W,b.D,round(b.H,1),'tri',len(r[0][1]),len(r[1][1]))
    json.dump(L,open(O+'/kit.json','w'))
