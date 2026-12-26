# lojas.py: 16 térreos de 6 m x 4,1 m (1024x700 -> 1024x512). Tipo 1 = parte acesa por dentro
from fachadas import *
P=170;W,H=1024,697
def prat(t,x0,y0,x1,y1,n,pal,prof=.0,cheio=.92):
  r=t.r;hh=(y1-y0)/n
  for a in range(n):
    yb=y0+(a+1)*hh;x=x0
    t.R(x0,yb-hh,x1,yb,np.float32(t.c[int(y0)+2,int(x0)+2])*.75,None,None)
    while x<x1-4:
      w=int(r.integers(7,20));rep=int(r.integers(2,7));c=np.float32(pal[r.integers(len(pal))])*r.uniform(.75,1.1);hp=hh*r.uniform(.5,.84)
      for _ in range(rep):
        if x+w>x1-2:break
        if r.random()<cheio:
          t.R(x,yb-hp,x+w-1,yb-5,c,None,None);t.R(x+1,yb-hp*.72,x+w-2,yb-hp*.42,np.clip(c*1.6+.12,0,1),None,None);t.R(x+w-3,yb-hp,x+w-1,yb-5,c*.6,None,None)
        x+=w
      x+=int(r.integers(0,5))
    t.R(x0,yb-5,x1,yb,(.80,.79,.76),None,None);t.R(x0,yb,x1,yb+4,(.16,.14,.12),None,None)
VIVO=[(.85,.12,.10),(.95,.72,.10),(.10,.40,.72),(.10,.52,.25),(.92,.90,.85),(.90,.42,.08),(.55,.12,.40),(.25,.65,.72)]
def base(sem,par=('beige_wall_001',2.4),cor=(1,1,1)):
  t=Tela(W,H,P,foto(par[0],par[1],W,H,P)*np.float32(cor),sem);t.R(0,H-60,W,H,foto('concrete_wall_006',2.,W,H,P)[:60]*.55,.04,.5) # rodapé
  t.R(30,58,W-30,196,(.10,.10,.10),.22,.5);t.R(22,50,W-22,58,(.30,.30,.30),.30,.5);t.R(22,196,W-22,204,(.22,.22,.22),.30,.5);return t
def salao(t,x0,y0,x1,y1,par,piso,teto=(.95,.95,.92)):
  y0,y1,x0,x1=map(int,(y0,y1,x0,x1));Y,X=np.mgrid[0:y1-y0,0:x1-x0].astype(np.float32);v=Y/(y1-y0);u=X/(x1-x0);im=np.float32(par)*(1.02-.42*v)[...,None];lu=sum(np.exp(-((u-a)**2*60+(v-.05)**2*50)) for a in(.2,.5,.8));im+=lu[...,None]*.5
  f=int((y1-y0)*.80);im[f:]=np.float32(piso)*(.55+.45*(v[f:]-.8)/.2)[...,None]
  t.R(x0,y0,x1,y1,np.clip(im,0,1),-.35,1);[t.R(x0+(x1-x0)*a-46,y0+10,x0+(x1-x0)*a+46,y0+20,(1,1,1)) for a in(.2,.5,.8)]
def vitrine(t,x0,y0,x1,y1,n,c=(.20,.20,.21),e=7):
  t.R(x0-e,y0-e,x1+e,y0,c,.04,.5);t.R(x0-e,y1,x1+e,y1+e,c,.04,.5)
  for i in range(n+1): x=x0+(x1-x0)*i/n;t.R(x-e/2,y0,x+e/2,y1,c,.04,.5)
def gente(t,x,y,h,c,cl=(.20,.16,.14)):
  c=tuple(float(k)*.42 for k in c);cl=tuple(float(k)*.45 for k in cl);h=int(h*.92)
  x,y=int(x),int(y);q=h//14;pele=tuple(map(float,np.float32([.40,.27,.20])*t.r.uniform(.5,1.15)));cv2.ellipse(t.c,(x,y+q*5),(int(q*1.7),int(q*3.4)),0,0,360,c,-1,cv2.LINE_AA);t.R(x-q*1.4,y+q*7,x-q*.1,y+h,cl);t.R(x+q*.1,y+q*7,x+q*1.4,y+h,cl);cv2.circle(t.c,(x,y),q,pele,-1,cv2.LINE_AA);cv2.ellipse(t.c,(x,y-q//3),(q,int(q*.8)),0,180,360,(.10,.07,.05),-1,cv2.LINE_AA)
def grafite(t,x0,y0,x1,y1,n=3):
  r=t.r
  for _ in range(n):
    c=tuple(map(float,[(.05,.05,.06),(.75,.10,.12),(.10,.30,.65),(.85,.80,.75),(.10,.45,.25)][r.integers(5)]));x=r.uniform(x0+30,x1-160);y=r.uniform(y0+60,y1-50);p=[]
    for k in range(int(r.integers(14,26))): p.append((x+k*9+r.uniform(-9,9),y+np.sin(k*r.uniform(1.2,2.6))*r.uniform(18,48)))
    q=np.int32([[np.interp(a,range(len(p)),[z[0] for z in p]),np.interp(a,range(len(p)),[z[1] for z in p])] for a in np.linspace(0,len(p)-1,120)]);m=np.zeros(t.k.shape,np.float32);cv2.polylines(m,[q],False,1.,int(r.integers(4,9)),cv2.LINE_AA);t.c[:]=t.c*(1-m[...,None]*.85)+np.float32(c)*m[...,None]*.85
def porta(t,x0,y0,x1,y1,n,cor,m=2.0):
  x0,y0,x1,y1=map(int,(x0,y0,x1,y1));a=foto(n,m,x1-x0,y1-y0,P,False);a=a/a.mean()*np.float32(cor);t.R(x0-14,y0,x0,y1,(.30,.30,.29),.0,.5);t.R(x1,y0,x1+14,y1,(.30,.30,.29),.0,.5);t.R(x0,y0,x1,y1,np.clip(a,0,1),-.12,.5);d=cv2.imread(f'{S}/ph/{n}__Displacement.jpg',0).astype(np.float32)/255;k=int(m*P);d=cv2.resize(d,(k,k));t.h[y0:y1,x0:x1]=-.12+np.tile(d,(3,5))[:y1-y0,:x1-x0]*.03;t.R(x0,y1-10,x1,y1,(.18,.18,.18),-.08,.5)
A,B=212,H-10
def fim(t,n,s=.25):
  m=(t.k>.9).astype(np.float32);b=cv2.GaussianBlur(t.c*m[...,None],(0,0),1.5)/np.maximum(cv2.GaussianBlur(m,(0,0),1.5),.05)[...,None];t.c=np.where(m[...,None]>0,b,t.c);t.fim(n,2,suja=s,ch=60)
# 0 padaria
t=base(21,cor=(.95,.86,.70));salao(t,60,A,964,B,(.93,.80,.58),(.62,.44,.28));prat(t,90,A+50,700,A+210,3,[(.80,.52,.22),(.68,.38,.14),(.88,.66,.34),(.55,.28,.10)]);t.R(730,A+50,940,A+190,(.12,.14,.13));[t.R(746,A+62+k*20,746+int(t.r.integers(90,170)),A+68+k*20,(.92,.90,.80)) for k in range(6)];gente(t,470,A+150,300,(.94,.94,.92));gente(t,620,A+160,290,(.70,.16,.14));t.R(80,A+300,940,B-14,(.50,.26,.12));t.R(80,A+240,940,A+300,(.96,.88,.70));prat(t,90,A+244,930,A+298,1,[(.82,.55,.24),(.92,.80,.55),(.72,.40,.16),(.86,.30,.30)]);t.R(80,A+296,940,A+304,(.75,.74,.70));gente(t,250,A+130,330,(.25,.35,.55));vitrine(t,60,A,964,B,3);fim(t,'l00')
# 1 mercado
t=base(22,cor=(.80,.90,.80));salao(t,50,A,974,B,(.95,.96,.92),(.70,.70,.66));prat(t,66,A+36,430,B-40,5,VIVO);prat(t,560,A+36,960,B-40,5,VIVO);gente(t,492,A+120,350,(.15,.45,.25));t.R(66,B-60,300,B,(.30,.55,.20));[cv2.circle(t.c,(76+k*17,B-62+int(t.r.integers(-6,6))),10,tuple(map(float,VIVO[k%3])),-1,cv2.LINE_AA) for k in range(14)];vitrine(t,50,A,974,B,4,(.14,.40,.24));fim(t,'l01')
# 2 roupas
t=base(23,cor=(.92,.88,.90));salao(t,50,A,974,B,(.96,.92,.90),(.76,.68,.58))
for k in range(5): gente(t,130+k*190,A+105,360,tuple(map(float,np.float32(VIVO[(k*3+1)%8])*.9)),tuple(map(float,np.float32(VIVO[(k*5+2)%8])*.45)))
[t.R(90+k*11,A+60,99+k*11,A+60+int(t.r.integers(70,110)),tuple(t.r.uniform(.2,.95,3))) for k in range(78) if k%19>4];t.R(80,A+54,950,A+59,(.7,.7,.7));vitrine(t,50,A,974,B,3,(.75,.74,.72));fim(t,'l02',.15)
# 3 farmácia
t=base(24,cor=(.95,.97,1));salao(t,46,A,978,B,(.97,.99,1),(.84,.86,.86));prat(t,60,A+34,964,A+250,5,[(.92,.94,.96),(.20,.45,.80),(.85,.20,.22),(.20,.65,.45),(.95,.80,.30)]);t.R(60,A+300,964,B-10,(.95,.96,.97));t.R(60,A+296,964,A+306,(.80,.10,.14));gente(t,330,A+170,290,(.97,.97,.97));gente(t,690,A+160,300,(.97,.97,.97));vitrine(t,46,A,978,B,3,(.86,.87,.88));fim(t,'l03',.12)
# 4 bar
t=base(25,cor=(.92,.80,.60));salao(t,40,A,984,B,(.78,.62,.36),(.42,.24,.16));[t.R(44+a*22,A+180+b*22,64+a*22,A+200+b*22,(.88,.90,.88) if (a+b)%2 else (.30,.50,.62)) for a in range(42) for b in range(8)];prat(t,60,A+30,640,A+170,3,[(.35,.20,.06),(.12,.35,.14),(.80,.60,.20),(.90,.88,.80),(.60,.10,.08)]);t.R(690,A+40,820,B-80,(.80,.12,.10));prat(t,704,A+64,806,B-110,5,[(.80,.60,.10),(.10,.30,.60),(.15,.45,.15)]);t.R(850,A+50,970,A+120,(.20,.55,.90));t.R(46,A+300,640,A+312,(.55,.53,.50));t.R(46,A+312,640,B-14,(.40,.18,.10));[gente(t,x,A+140,320,c) for x,c in((140,(.85,.85,.80)),(330,(.16,.30,.18)),(520,(.75,.55,.12)),(900,(.30,.32,.40)))];t.R(26,A-6,40,B,(.5,.5,.48),0,.5);t.R(984,A-6,998,B,(.5,.5,.48),0,.5);fim(t,'l04',.45)
# 5 eletrônicos
t=base(26,cor=(.70,.76,.85));salao(t,50,A,974,B,(.62,.74,.92),(.30,.32,.36))
for a in range(6):
  for b_ in range(3):
    X,Y_=70+a*149,A+40+b_*108;t.R(X,Y_,X+138,Y_+88,(.03,.03,.04));q=t.r.uniform(.15,.7,(4,6,3)).astype(np.float32);t.R(X+5,Y_+5,X+133,Y_+80,np.clip(cv2.resize(q,(128,75),interpolation=cv2.INTER_CUBIC)*1.1,0,1))
prat(t,60,B-110,964,B-20,1,[(.10,.10,.12),(.80,.82,.85),(.20,.35,.70)]);gente(t,500,A+150,320,(.80,.12,.10));vitrine(t,50,A,974,B,4,(.12,.13,.15));fim(t,'l05',.15)
# 6,7,8 portas de enrolar
t=base(27,('grey_plaster_02',2.2));porta(t,50,A-4,974,B,'painted_metal_shutter',(.62,.63,.64));grafite(t,50,A,974,B,4);fim(t,'l06',.5)
t=base(28,('concrete_wall_006',2.6),(.95,.92,.86));porta(t,60,A-4,500,B,'rusty_metal_shutter',(.60,.50,.38));porta(t,540,A-4,964,B,'rusty_metal_shutter',(.24,.40,.46));grafite(t,60,A,964,B,3);fim(t,'l07',.6)
t=base(29,('grey_plaster_02',2.0),(.95,.90,.80));porta(t,46,A-4,978,B,'worn_shutter',(.42,.20,.16),2.4);grafite(t,46,A,978,B,5);fim(t,'l08',.5)
# 9 banco
t=base(30,cor=(.80,.86,.92));salao(t,30,A,994,B,(.86,.92,.98),(.62,.64,.66));[(t.R(90+k*150,A+130,200+k*150,B-20,(.14,.30,.52)),t.R(104+k*150,A+160,186+k*150,A+220,(.60,.85,1.)),t.R(110+k*150,A+240,180+k*150,A+262,(.10,.12,.14))) for k in range(5)];gente(t,860,A+120,350,(.12,.14,.20));vitrine(t,30,A,994,B,5,(.62,.64,.66),6);t.R(30,A+190,994,A+206,(.80,.62,.10),.0,.5);fim(t,'l09',.10)
# 10 oficina
t=base(31,('grey_plaster_02',2.2),(.80,.84,.86));salao(t,40,A,984,B,(.52,.50,.44),(.20,.19,.18));[(cv2.circle(t.c,(90+(k%8)*62+(k//8)*20,B-40-(k//8)*56),30,(.05,.05,.05),-1,cv2.LINE_AA),cv2.circle(t.c,(90+(k%8)*62+(k//8)*20,B-40-(k//8)*56),13,(.34,.33,.30),-1,cv2.LINE_AA)) for k in range(20)];prat(t,640,A+40,960,A+170,2,[(.80,.12,.10),(.90,.70,.10),(.15,.15,.16),(.10,.30,.60)]);t.R(660,A+260,940,B-60,(.55,.12,.10));t.R(700,A+205,900,A+262,(.10,.13,.16));[cv2.circle(t.c,(x,B-58),34,(.04,.04,.04),-1,cv2.LINE_AA) for x in(712,890)];gente(t,600,A+130,330,(.14,.22,.42),(.10,.14,.24));fim(t,'l10',.6)
# 11 sebo
t=base(32,cor=(.78,.62,.46));salao(t,60,A,964,B,(.80,.62,.38),(.34,.20,.12));L=[(.45,.12,.10),(.16,.24,.38),(.72,.62,.42),(.18,.32,.20),(.85,.80,.66),(.30,.18,.10)];prat(t,74,A+30,480,B-30,6,L);prat(t,580,A+30,950,B-30,6,L);gente(t,530,A+130,330,(.45,.34,.20));vitrine(t,60,A,964,B,4,(.26,.15,.08));fim(t,'l11',.3)
# 12 portaria
t=Tela(W,H,P,foto('concrete_wall_006',2.8,W,H,P),33);salao(t,360,150,680,B,(.90,.84,.72),(.62,.58,.52));t.R(400,300,640,520,(.35,.22,.12));gente(t,520,A+110,300,(.12,.14,.20));vitrine(t,360,150,680,B,2,(.30,.30,.30));t.R(330,120,710,146,(.42,.41,.39),.7,.5)
for a,b in((10,330),(710,1014)):
  t.R(a,240,b,B,(.10,.12,.09),-.5,.5);[cv2.ellipse(t.c,(int(t.r.integers(a,b)),int(t.r.integers(330,B))),(int(t.r.integers(8,22)),int(t.r.integers(4,10))),float(t.r.uniform(0,180)),0,360,tuple(map(float,np.float32([.14,.27,.09])*t.r.uniform(.4,1.6))),-1,cv2.LINE_AA) for _ in range(420)];t.grade(a,240,b,B,20,5,(.16,.16,.16),.05,(246,B-40))
fim(t,'l12',.3)
# 13 garagem
t=Tela(W,H,P,foto('grey_plaster_02',2.4,W,H,P),34);porta(t,90,170,640,B,'corrugated_iron_02',(.40,.42,.42),1.6);t.R(700,250,880,B,(.24,.15,.10),-.1,.5);[t.R(712,270+k*104,868,356+k*104,(.30,.19,.12),-.07,.5) for k in range(4)];t.R(900,300,940,360,(.75,.75,.72),.1,.5);grafite(t,0,200,1000,B,2);t.R(300,96,430,130,(.9,.9,.86),.1,.5);fim(t,'l13',.6)
# 14 salão de beleza
t=base(35,cor=(.92,.78,.82));salao(t,50,A,974,B,(.96,.84,.86),(.80,.78,.76));[(t.R(96+k*180,A+60,226+k*180,A+230,(.70,.82,.88)),t.R(92+k*180,A+56,230+k*180,A+62,(1.,.95,.80)),t.R(120+k*180,A+300,205+k*180,B-60,(.12,.10,.12)),t.R(110+k*180,A+230,215+k*180,A+310,(.55,.10,.22))) for k in range(5)];gente(t,250,A+110,350,(.12,.12,.13));gente(t,620,A+120,340,(.85,.40,.55));vitrine(t,50,A,974,B,3,(.86,.85,.84));fim(t,'l14',.2)
# 15 meia-porta
t=base(36,('beige_wall_001',2.4),(.88,.84,.74));salao(t,50,A,974,B,(.80,.68,.44),(.40,.30,.22));prat(t,70,A+140,500,B-30,3,VIVO);gente(t,640,A+130,330,(.70,.68,.60));gente(t,800,A+140,320,(.20,.28,.40));t.R(50,A-4,974,A+118,foto('painted_metal_shutter',2.,924,122,P)*np.float32([.55,.62,.66]),-.12,.5);t.R(50,A+112,974,A+122,(.2,.2,.2),-.08,.5);fim(t,'l15',.4)
