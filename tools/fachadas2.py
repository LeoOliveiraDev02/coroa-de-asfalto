# as 12 fachadas (4 vãos x 4 andares cada)
from fachadas import *
P=80;W=H=1024;C=256
def cel(): return [(i,j,i*C,j*C) for j in range(4) for i in range(4)]
def vidro(nome,cor,mull,sem,spd,verde):
  t=Tela(W,H,P,foto('concrete_wall_006',3.2,W,H,P)*np.float32(cor),sem);r=t.r
  for i,j,x,y in cel():
    t.R(x,y,x+C,y+C,None,-.10,0);v=np.float32(spd)*r.uniform(.85,1.15);t.R(x,y+196,x+C,y+C,v,-.05,.5);
    for a in range(2):
      X=x+a*128;t.R(X+3,y+6,X+125,y+190,t.quarto(122,184,r.choice(['pers','pers','nada','nada','rolo','nada'])),-.12,1);t.R(X+3,y+44,X+125,y+47,mull,.0,.5)
    for a in range(2): t.R(x+a*128-4,y,x+a*128+4,y+C,mull,.14,.5)
    t.R(x,y+190,x+C,y+197,mull,.10,.5);t.R(x,y+250,x+C,y+C,mull,.10,.5);t.R(x,y,x+C,y+6,mull,.10,.5)
  t.fim(nome,2,suja=.12)
vidro('f00',(.8,.8,.8),(.34,.36,.37),1,(.13,.17,.19),1)
# 1: escritório de concreto com brises verticais
t=Tela(W,H,P,foto('concrete_wall_006',3.4,W,H,P),2)
for i,j,x,y in cel():
  t.R(x+22,y+34,x+234,y+196,None,-.30);t.janela(x+30,y+42,x+226,y+190,4,(.24,.25,.25),-.34,2,0,t.r.choice(['pers','pers','nada','rolo']),False)
  for a in range(5): t.R(x+20+a*52,y+20,x+29+a*52,y+214,None,.30,0)
  t.R(x,y+214,x+C,y+222,None,.16);t.R(x-11,y,x+11,y+C,None,.38,0)
  if t.r.random()<.35: t.ar(x+70+t.r.integers(0,90),y+206,58,36)
t.fim('f01',2,suja=.40)
# 2: residencial com varanda de guarda-corpo
t=Tela(W,H,P,foto('beige_wall_001',2.6,W,H,P),3)
for i,j,x,y in cel():
  r=t.r;t.R(x+14,y+14,x+242,y+236,(.66,.64,.60),-.9,0);t.R(x+14,y+14,x+242,y+30,(.50,.49,.47),-.5,.5)
  t.janela(x+40,y+58,x+216,y+226,4 if r.random()<.5 else 3,(.80,.80,.78) if r.random()<.6 else (.25,.22,.20),-.94,3,0,None,False,-.92)
  if r.random()<.45: # planta, varal ou bicicleta
    for _ in range(26):
      a=x+int(r.integers(24,70));b=y+int(r.integers(140,205));cv2.ellipse(t.c,(a,b),(int(r.integers(4,11)),int(r.integers(3,7))),float(r.uniform(0,180)),0,360,tuple(map(float,np.float32([.16,.30,.10])*r.uniform(.6,1.5))),-1,cv2.LINE_AA);cv2.circle(t.h,(a,b),7,-.35,-1);cv2.circle(t.k,(a,b),7,.5,-1)
  if r.random()<.35:
    a=x+150
    for q in range(4): t.R(a+q*18,y+120,a+q*18+15,y+120+int(r.integers(30,56)),tuple(r.uniform(.25,.9,3)),-.4,.5)
  m=r.integers(3) if False else (i+j*0)%1
  t.R(x+8,y+236,x+248,y+C,(.86,.85,.82),.16,0);t.R(x+8,y+162,x+248,y+168,(.40,.41,.41),.12,.5)
  g=t.c[y+168:y+236,x+10:x+246];t.c[y+168:y+236,x+10:x+246]=g*.45+np.float32([.36,.46,.46])*.40;t.k[y+168:y+236,x+10:x+246]=.5;t.h[y+168:y+236,x+10:x+246]=.05
  for a in range(5): t.R(x+10+a*58,y+168,x+13+a*58,y+236,(.45,.46,.46),.10,.5)
  if r.random()<.3: t.ar(x+176,y+196,54,38)
t.fim('f02',2,suja=.30)
# 3: residencial de pastilha, janela de correr e ar-condicionado
t=Tela(W,H,P,foto('beige_wall_001',2.4,W,H,P),4)
Y,X=np.mgrid[0:H,0:W];q=np.minimum(X%8,Y%8);rn=np.random.default_rng(5).uniform(.86,1.08,(H//8,W//8)).astype(np.float32);t.c*=(np.repeat(np.repeat(rn,8,0),8,1)*np.where(q<1,.74,1))[...,None]
for i,j,x,y in cel():
  r=t.r;l=100 if i%2 else 146;x0=x+128-l//2;t.R(x,y+242,x+C,y+C,(.62,.60,.56),.05,0);t.janela(x0,y+66,x0+l,y+168,2 if i%2 else 4,(.78,.78,.76),-.14,4)
  if r.random()<.5: t.R(x0-4,y+44,x0+l+4,y+64,(.74,.72,.68),.06,.5)
  if r.random()<.42: t.ar(x0+10+r.integers(0,40),y+182,60,42)
  if r.random()<.3: t.grade(x0,y+66,x0+l,y+168,12,2,(.88,.88,.86),.05,(y+100,y+134))
  t.escorre(x0-4,y+176,4,70,.35);t.escorre(x0+l+4,y+176,4,80,.38)
for a in(8,520): t.R(a,0,a+9,H,(.55,.54,.51),.14,.5)
t.fim('f03',2,suja=.42)
# 4: centro antigo com pilastras, cornija e porta-balcão
t=Tela(W,H,P,foto('grey_plaster_02',2.8,W,H,P),6)
for i,j,x,y in cel():
  r=t.r;t.R(x-20,y,x+20,y+C,(1.06,)*3,.16,0,True);t.R(x-14,y,x-9,y+C,(.82,)*3,-.03,0,True);t.R(x+9,y,x+14,y+C,(.82,)*3,-.03,0,True)
  for a,b,h in((0,8,.34),(8,14,.24),(14,24,.14)): t.R(x,y+a,x+C,y+b,None,h,0)
  x0,x1=x+72,x+184;t.R(x0-14,y+52,x1+14,y+216,(1.07,)*3,.08,0,True);t.R(x0-20,y+44,x1+20,y+54,None,.24,0);cv2.fillPoly(t.h,[np.int32([[x0-20,y+44],[x1+20,y+44],[(x0+x1)//2,y+28]])],.20)
  t.janela(x0,y+62,x1,y+212,2,(.30,.24,.18) if r.random()<.7 else (.66,.64,.58),-.26,3,.30,None,False,.02)
  if r.random()<.55: # venezianas abertas
    c=np.float32([[.16,.26,.22],[.30,.20,.13],[.20,.27,.34]][r.integers(3)])
    for a,b in((x0-2,x0+26),(x1-26,x1+2)):
      t.R(a,y+62,b,y+212,c,.0,.5)
      for k in range(y+68,y+208,6): t.R(a+3,k,b-3,k+2,c*.45,-.03,.5)
  t.R(x0-26,y+212,x1+26,y+222,None,.42,0)
  if r.random()<.7: t.grade(x0-22,y+160,x1+20,y+212,9,2,(.07,.07,.07),.40,(y+160,y+206))
  pass
t.fim('f04',2,suja=.55)
# 5: sobrado de reboco pintado
t=Tela(W,H,P,foto('grey_plaster_02',2.2,W,H,P),7)
for i,j,x,y in cel():
  r=t.r;l=112;x0=x+72;t.R(x,y+238,x+C,y+248,(.80,)*3,.07,0,True);t.R(x0-12,y+78,x0+l+12,y+194,(1.12,)*3,.05,0,True);t.janela(x0,y+90,x0+l,y+182,2,(.70,.69,.66) if r.random()<.5 else (.36,.22,.12),-.12,4)
  if r.random()<.65: t.grade(x0-2,y+88,x0+l,y+182,14,3,(.14,.14,.14) if r.random()<.6 else (.85,.85,.83),.08,(y+88,y+134,y+180))
  if r.random()<.3: t.ar(x0+l-20,y+36,58,40)
  if r.random()<.4: t.R(x0-20,y+66,x0+l+20,y+74,(.42,.20,.12),.34,.5)
  t.escorre(x0,y+196,5,60,.4);t.escorre(x0+l,y+196,5,60,.4)
t.fim('f05',2,suja=.55)
# 6: tijolo aparente com pilar e viga de concreto
b=foto('brick_wall_09',2.2,W,H,P,False);b=b/b.mean((0,1))*np.float32([.60,.31,.19]);co=foto('concrete_wall_006',2.4,W,H,P)*.62
t=Tela(W,H,P,b,8);t.k[:]=.5
for i,j,x,y in cel():
  r=t.r;t.R(x,y,x+C,y+20,co[y:y+20,x:x+C],.05,.5)
  if i%2==0: t.R(x-12 if x else 0,y,x+12,y+C,co[y:y+C,x:x+24],.05,.5)
  if r.random()<.80:
    l=int(r.choice([74,96,116]));x0=x+int(r.integers(44,206-l+40-0)) if l<100 else x+70;t.R(x0-9,y+76,x0+l+9,y+182,co[0:106,0:l+18]*1.05,.02,.5);t.janela(x0,y+84,x0+l,y+172,2,(.74,.74,.73),-.12,3)
    if r.random()<.4: t.grade(x0,y+84,x0+l,y+172,13,2,(.12,.12,.12),.06,(y+126,))
  elif r.random()<.5: t.R(x+50,y+40,x+206,y+236,foto('grey_plaster_02',2.2,196,156,P)[:196,:156]*.8,.01,.5) if False else t.ar(x+96,y+120)
  if r.random()<.25: t.R(x+214,y,x+219,y+C,(.60,.58,.54),.12,.5)
t.fim('f06',2,suja=.38)
# 7: comercial baixo, janelão e ar-condicionado
t=Tela(W,H,P,foto('beige_wall_001',2.6,W,H,P),9)
for i,j,x,y in cel():
  r=t.r;t.R(x,y+6,x+C,y+26,None,.22,0);t.janela(x+18,y+52,x+238,y+180,4,(.42,.42,.41) if r.random()<.7 else (.80,.79,.76),-.12,4,.28,r.choice(['pers','nada','cort','rolo']))
  if r.random()<.5: t.ar(x+24+r.integers(0,140),y+196,62,42)
  if r.random()<.3:
    c=np.float32(r.uniform(.25,.75,3))
    for a in range(18,238,20): t.R(x+a,y+40,x+a+20,y+74,c if (a//20)%2 else c*.6+.3,.30,.5)
  t.R(x-8 if x else 0,y,x+8,y+C,None,.10,0)
t.fim('f07',2,suja=.50)
# 8: galpão de chapa
g=foto('corrugated_iron_02',1.9,W,H,P,False);g=.78*(.3*g/g.mean((0,1))+.7*(g.mean(2,keepdims=True)/g.mean()))
t=Tela(W,H,P,g,10);dd=cv2.imread(f'{S}/ph/corrugated_iron_02__Displacement.jpg',0).astype(np.float32)/255;dd=cv2.resize(dd,(152,152));t.h=np.tile(dd,(7,7))[:H,:W]*.07
for i,j,x,y in cel():
  t.R(x-5 if x else 0,y,x+5,y+C,(.36,.37,.37),.14,.5);t.R(x,y,x+C,y+8,(.40,.40,.39),.12,.5)
  if t.r.random()<.8: t.janela(x+22,y+40,x+234,y+92,6,(.35,.36,.36),-.06,3,.5,'nada',False)
  if t.r.random()<.3: cv2.circle(t.c,(x+128,y+170),26,(.10,.10,.10),-1,cv2.LINE_AA);[t.R(x+104,y+148+k*9,x+152,y+151+k*9,(.45,.45,.44),.05,.5) for k in range(6)]
t.fim('f08',2,suja=.60)
# 9: casa boa, reboco liso e madeira
t=Tela(W,H,P,foto('beige_wall_001',3.2,W,H,P),11)
for i,j,x,y in cel():
  r=t.r;x0=x+58;l=140;t.R(x0-16,y+48,x0+l+16,y+212,(1.12,)*3,.06,0,True);t.janela(x0,y+62,x0+l,y+198,2,(.40,.24,.12),-.18,5,.26,r.choice(['cort','cort','meia']))
  for a,b in((x0-44,x0-10),(x0+l+10,x0+l+44)):
    t.R(a,y+60,b,y+202,(.36,.21,.11),.06,.5)
    for k in range(y+68,y+196,7): t.R(a+4,k,b-4,k+2,(.15,.08,.04),.03,.5)
  t.R(x0-6,y+200,x0+l+6,y+222,(.46,.22,.12),.26,.5)
  for _ in range(60): cv2.circle(t.c,(x0+int(r.integers(0,l)),y+int(r.integers(184,206))),int(r.integers(2,5)),tuple(map(float,np.float32([[.18,.32,.10],[.12,.24,.08],[.75,.20,.28]][r.integers(3)]))),-1,cv2.LINE_AA)
t.fim('f09',2,suja=.18)
# 10: cobogó e faixas
t=Tela(W,H,P,foto('concrete_wall_006',3.0,W,H,P)*1.1,12)
for i,j,x,y in cel():
  r=t.r
  if i==1:
    t.R(x+10,y+14,x+246,y+242,(.16,.14,.12),-.3,.5)
    for a in range(8):
      for b_ in range(8):
        X=x+12+a*29;Y_=y+16+b_*28;cv2.rectangle(t.c,(X,Y_),(X+27,Y_+26),(.74,.70,.62),4);cv2.rectangle(t.h,(X,Y_),(X+27,Y_+26),.04,4);cv2.circle(t.c,(X+13,Y_+13),9,(.70,.66,.58),3,cv2.LINE_AA);cv2.circle(t.h,(X+13,Y_+13),9,.02,3)
  else:
    t.janela(x+6,y+70,x+250,y+178,4,(.30,.31,.31),-.16,2,0,None)
    t.R(x,y+196,x+C,y+238,(.93,)*3,.08,0,True)
    if r.random()<.35: t.ar(x+30+r.integers(0,130),y+190,60,40)
  t.R(x,y,x+C,y+10,None,.12,0)
t.fim('f10',2,suja=.42)
# 11: residencial novo, faixas e janela grande
t=Tela(W,H,P,foto('beige_wall_001',3.4,W,H,P),13)
for i,j,x,y in cel():
  r=t.r
  if i%2: t.R(x,y,x+C,y+C,(.42,.42,.43),-.03,0,True)
  t.janela(x+44,y+46,x+212,y+214,3,(.16,.16,.17),-.16,4,.72);t.R(x+44,y+164,x+212,y+214,(.30,.38,.38),-.02,.5)
  for a in range(4): t.R(x+44+a*55,y+164,x+47+a*55,y+214,(.55,.55,.55),.02,.5)
  t.R(x+40,y+160,x+216,y+165,(.60,.60,.60),.04,.5);t.R(x,y+244,x+C,y+C,(.88,)*3,.05,0,True)
t.fim('f11',2,suja=.16)
