# tipos.py: receitas dos prédios. Cada uma monta frente rica, laterais simples e fundo simples
def lado(F,y0,y1,mat,slot,andar=3.1,jan=(1.0,1.1),dens=.5,ini=4.2,peit=1,topo=.9,n=0,ac=.25,prob=None): # lateral: poucas janelas, em colunas
    bur=[];cols=[c for c in divide(F.W,3.4,.8) if R.random()<dens]
    y=ini
    while y+andar*.8<y1-topo+.01:
        for a,b in cols:
            c=(a+b)/2;w,h=jan;bur.append((c-w/2,y+1.05,c+w/2,y+1.05+h))
        y+=andar
    if F.m.lod: F.parede(0,y0,F.W,y1,[],mat,slot,n)
    else: F.parede(0,y0,F.W,y1,bur,mat,slot,n)
    for b in bur:
        janela(F,*b,n=n,prof=.14,mp=mat,ms=slot,peit=peit)
        if R.random()<ac: ar(F,b[0]+.1,b[1]-.95,n)
def sobrado(lod,W=7.4,D=12,pisos=2,mat=REB,var=0,terreo=4.15,andar=3.15,cor2=2,frisos=1):
    H=terreo+andar*(pisos-1)+(1.0 if var!=2 else .7);b=Predio(W,D,H,lod);F=b.F[0];bur=[];nl=1 if W<5.5 else 2 if W<10.5 else 3
    porta=1.05 if W>5 else 0;x=.3;disp=W-.6-(porta+.35 if porta else 0);px=None;lados=R.random()<.5
    if porta: px=(.3,.3+porta) if lados else(W-.3-porta,W-.3);x=.3+(porta+.35 if lados else 0)
    v=disp/nl;tl=var%3==1
    for i in range(nl): bur.append(loja(F,x+i*v+(.18 if i else 0),x+(i+1)*v-(.18 if i<nl-1 else 0),3.05,base=[GRAF,REB,PASB][var%3],tl=tl))
    if px: bur.append((px[0],-1,px[1],2.35));F.vao(px[0],0,px[1],2.35,0,-.22,mat,1);F.ret(px[0],0,px[1],2.35,-.22,PIN,3)
    F.parede(0,0,W,terreo,bur,[mat,PASB,PEDR,mat][var%4],cor2 if var%4 in(0,3) else 1 if var%4==1 else 0)
    if frisos: F.cx(-.04,terreo-.12,W+.04,terreo+.06,0,.12,REB,2)
    bur=[];cs=divide(W,2.7,.35);jt=R.choice([1.25,1.5,1.7]);sac=var in(1,3)
    for p in range(pisos-1):
        y=terreo+p*andar
        for i,(a,c) in enumerate(cs):
            m=(a+c)/2
            if sac and p==0 and i==len(cs)//2: bur.append((m-.75,y+.12,m+.75,y+2.35,'s'))
            else: bur.append((m-jt/2,y+.95,m+jt/2,y+.95+1.45,'j'))
    F.parede(0,terreo,W,H,[] if lod else[q[:4] for q in bur],mat,1)
    for q in bur:
        if q[4]=='s': janela(F,*q[:4],prof=.2,folhas=2,fer=FER,mp=mat,peit=0,guarn=1);sacada(F,q[0]-.55,q[2]+.55,q[1]-.02,.95,'grade')
        else:
            janela(F,*q[:4],folhas=2 if jt<1.6 else 3,fer=[ALU,PIN,FER,ALU][var%4],mp=mat,guarn=var in(0,1),grade=var==2 and R.random()<.6)
            if var==3: persiana(F,*q[:4])
            if R.random()<.35 and var!=3: ar(F,q[2]-.9,q[1]-.85)
    if var in(0,3): cornija(F,0,W,H-.42,((.14,.08),(.14,.18),(.14,.28)))
    elif var==1:
        cornija(F,0,W,H-.95,((.12,.10),(.10,.18)));F.cx(W*.28,H,W*.72,H+.55,-.22,.04,mat,1,'fedc')
        for i in range(7):
            if not lod: x=W*(.08+.14*i);F.cx(x,H-.72,x+.1,H+.02,0,.05,REB,2)
    else: F.cx(0,H-.22,W,H,0,.07,REB,2,'fcb')
    for k in(1,3): lado(b.F[k],0,H,[REB,REBS,REB,REBV][var%4],1 if var%2 else 6,dens=.3,ini=terreo-.6)
    lado(b.F[2],0,H,REBS,6,dens=.8,ini=.6 if pisos<3 else terreo-.5)
    b.topo(W,D,H,.7,REB,1,manta=TELHA if var==3 else MANTA);b.tralha(W,D,H-.7,cheio=1);return b
def moderna(lod,W=11,D=14,pisos=1,mat=PLACA,var=0):
    t=4.9;H=t+3.4*(pisos-1)+1.3;b=Predio(W,D,H,lod);F=b.F[0];nl=max(2,round(W/4));v=(W-.5)/nl;bur=[]
    for i in range(nl): bur.append(loja(F,.25+i*v+.1,.25+(i+1)*v-.1,3.7,'vitrine',base=GRAF,let=0,tl=False))
    F.parede(0,0,W,t-.6,bur,[GRAF,TRAV,CON8][var%3],0);y=t-.6;F.cx(-.05,y,W+.05,y+1.7,0,.45,mat if var!=1 else MAD,2 if mat in(METAL,REB) else 0,'fedcb');letreiro(F,W*.5-4.4,y+.24,W*.5+4.4,y+1.46,.45)
    F.parede(0,y,W,H,[],REB,1)
    if pisos>1:
        for a,c in divide(W,3.2,.3): janela(F,a+.08,t+1.35,c-.08,H-.5,.0,.12,folhas=2,fer=FER,mp=REB,peit=0)
    for k in(1,3): lado(b.F[k],0,H,REB,1,dens=.25)
    lado(b.F[2],0,H,REBS,6,dens=.4);b.topo(W,D,H,.8,REB,1,manta=METAL if var==2 else MANTA);b.tralha(W,D,H-.8,cheio=2);return b
def galpao(lod,W=16,D=24,H=8.5,mat=TIJ,var=0):
    b=Predio(W,D,H+2.2,lod);F=b.F[0];cs=divide(W,4.2,.4);bur=[];pil=[]
    for i,(a,c) in enumerate(cs):
        a+=.35;c-=.35
        if i%2==var%2: bur.append(loja(F,a,c,4.1,'garagem' if var else R.choice(['fechada','garagem','aberta']),base=CON8,let=0,tl=False))
        else: bur.append((a+.3,1.3,c-.3,3.6));janela(F,a+.3,1.3,c-.3,3.6,prof=.2,folhas=4,trav=.5,fer=FER,mp=mat,ms=0)
        bur.append((a+.2,5.2,c-.2,7.2));janela(F,a+.2,5.2,c-.2,7.2,prof=.2,folhas=5,trav=.5,fer=FER,mp=mat,ms=0)
    F.parede(0,0,W,H,bur if not lod else[q for q in bur if q[1]<0],mat,0)
    for i in range(len(cs)+1): x=.4+(W-.8)*i/len(cs);F.cx(x-.28,0,x+.28,H,0,.16,mat,0,'fed')
    F.cx(0,H-.3,W,H,0,.22,CON8,0);letreiro(F,W/2-3.1,H*.5+.02,W/2+3.1,H*.5+.9,.17) if not var else None
    p=F.p;m=b.m;h=2.2;m.quad([p(0,H,0),p(W,H,0),p(W/2,H+h,0),p(W/2,H+h,0)],mat,0)
    for k in(1,3):
        G=b.F[k];bu=[(a+.5,5.2,c-.5,7) for a,c in divide(D,4.5,.6)] if not lod else[];G.parede(0,0,D,H,bu,mat,0)
        for q in bu: janela(G,*q,prof=.2,folhas=4,trav=.5,fer=FER,mp=mat,ms=0)
        g=.35;m.quad([G.p(-g,H-.1,g),G.p(D+g,H-.1,g),G.p(D+g,H+h+.05,-W/2),G.p(-g,H+h+.05,-W/2)],METAL,1,((0,0),(D,0),(D,1),(0,1)))
    G=b.F[2];G.parede(0,0,W,H,[],mat,0);q=G.p;m.quad([q(0,H,0),q(W,H,0),q(W/2,H+h,0),q(W/2,H+h,0)],mat,0);return b
def base_centro(b,F,W,t,mat,slot,marq=1,entrada=1,lateral=0):
    lod=b.lod;cs=divide(W,4.1,.35);bur=[];e=len(cs)//2
    for i,(a,c) in enumerate(cs):
        a+=.22;c-=.22
        if i==e and entrada and not lateral: # portaria
            bur.append((a,-1,c,3.4));F.vao(a,0,c,3.4,0,-.8,mat,slot);F.ret(a,0,c,3.4,-.8,VL,17,((.02,.02),(.98,.02),(.98,.96),(.02,.96)))
            if not lod: [F.cx(x-.03,0,x+.03,3.4,-.8,-.72,ALU,0,'fed') for x in np.linspace(a+.03,c-.03,4)];F.cx(a,2.5,c,2.56,-.8,-.72,ALU,0,'fcb')
        else: bur.append(loja(F,a,c,3.25,base=mat,let=1,tl=False if marq else None))
    F.parede(0,0,W,t,bur,mat,slot)
    if marq: F.cx(-.05,t-.28,W+.05,t,0,1.7,CON8,0);[F.ret(0,0,0,0,0,NEG) for _ in()]
def centro(lod,W=16,D=16,pisos=8,mat=REBS,base=ARENI,var=0,andar=3.3,slot=1):
    t=4.6;corpo=t+andar*pisos;H=corpo+1.3;b=Predio(W,D,H,lod);F=b.F[0];base_centro(b,F,W,t,base,0,marq=var%2==0)
    vaos=divide(W,2.9 if var!=2 else 3.6,.45);pl=var in(0,3)
    def fach(F,rico):
        vs=divide(F.W,2.9 if var!=2 else 3.6,.45);bur=[];jw=1.35 if var!=2 else 2.3
        for p in range(pisos):
            y=t+p*andar
            for i,(a,c) in enumerate(vs):
                m=(a+c)/2
                if not rico and i%2: continue
                if var==1 and rico and i in(0,len(vs)-1) and p>0 and p<pisos-1: bur.append((m-.7,y+.1,m+.7,y+2.35,'s'))
                else: bur.append((m-jw/2,y+.85,m+jw/2,y+.85+(1.75 if var!=2 else 1.5),'j'))
        F.parede(0,t,F.W,corpo,[] if lod else[q[:4] for q in bur],mat,slot)
        for q in bur:
            if q[4]=='s': janela(F,*q[:4],prof=.22,fer=FER,mp=mat,ms=slot,peit=0);sacada(F,q[0]-.5,q[2]+.5,q[1]-.02,.9,'grade' if var!=3 else 'muro')
            else:
                janela(F,*q[:4],prof=.22,folhas=2 if jw<2 else 3,trav=.68 if var in(0,3) else 0,fer=[FER,PIN,ALU,FER][var%4],mp=mat,ms=slot,guarn=var==1,peit=CON8)
                if R.random()<.28: ar(F,q[0]+.2,q[1]-.7)
        if pl and rico:
            for i in range(len(vs)+1): x=.45+(F.W-.9)*i/len(vs);F.cx(x-.24,t,x+.24,corpo,0,.17,mat,slot,'fed')
        if var==2:
            for p in range(pisos): F.cx(0,t+p*andar+.1,F.W,t+p*andar+.62,0,.06,PASB,2,'fcb')
        if rico: F.cx(-.03,t+andar-.08,F.W+.03,t+andar+.10,0,.24 if pl else .12,mat,2 if mat in(REB,REBS) else slot)
    fach(F,1)
    for k in(1,3): b.F[k].parede(0,0,D,t,[],base,0);fach(b.F[k],0)
    G=b.F[2];G.parede(0,0,W,t,[],REBS,6);lado(G,t,corpo,REBS,6,andar=andar,ini=t,topo=0,dens=.7)
    for k in range(4): cornija(b.F[k],0,b.F[k].W,corpo-.05,((.22,.14),(.18,.30),(.16,.46)) if var!=2 else((.3,.1),),mat if var!=2 else CON8,2 if var!=2 else 0);b.F[k].parede(0,corpo,b.F[k].W,H,[],mat,slot)
    if var==0: b.bloco(-W*.32,-D*.3,W*.32,D*.36,H-1,H+3.4,mat,slot);b.topo(W*.64,D*.66,H+4.0,.6,mat,slot,cx=0,cz=D*.03);cornija(b.faces(W*.64,D*.66,0,D*.03)[0],0,W*.64,H+3.0,((.2,.12),(.2,.26)),mat,2)
    b.topo(W,D,H,1.0,mat,slot);b.tralha(W,D,H-1.0) if var else None;b.H=H;return b
def comercial(lod,W=20,D=18,pisos=10,mat=PASB,base=GRAF,var=0,andar=3.4):
    t=5.2;corpo=t+andar*pisos;H=corpo+1.4;b=Predio(W,D,H,lod);F=b.F[0];base_centro(b,F,W,t,base,0,marq=1)
    def fach(F,rico):
        vs=divide(F.W,3.4,.3)
        for p in range(pisos):
            y=t+p*andar;F.parede(0,y,F.W,y+1.05,[],mat,1);F.parede(0,y+2.9,F.W,y+andar,[],mat,1);F.ret(0,y+1.05,.3,y+2.9,0,mat,1);F.ret(F.W-.3,y+1.05,F.W,y+2.9,0,mat,1)
            pr=.35 if not lod else 0
            if not lod: F.vao(.3,y+1.05,F.W-.3,y+2.9,0,-pr,mat,1)
            for a,c in vs: F.ret(a,y+1.05,c,y+2.9,-pr+.01,VJ,sala(),((.03,.3),(.97,.3),(.97,.9),(.03,.9)))
            if not lod:
                for a,c in vs: F.cx(a-.03,y+1.05,a+.03,y+2.9,-pr,-pr+.06,ALU,0,'fed');F.cx((a+c)/2-.02,y+1.05,(a+c)/2+.02,y+2.9,-pr,-pr+.05,ALU,0,'fed')
                F.cx(.3,y+2.2,F.W-.3,y+2.24,-pr,-pr+.05,ALU,0,'fcb')
                if R.random()<.5: a,c=R.choice(vs);ar(F,a+.2,y+.3)
            if var==1 and rico: # brises horizontais
                for q in((1.75,2.35,2.9) if not lod else(2.3,)): F.cx(.1,y+q,F.W-.1,y+q+.05,.02 if lod else 0,.55,ALU if var else CON8,0,'fcb')
        if var==0 and rico: # brises verticais
            k=len(vs)*(3 if not lod else 1)
            for i in range(k+1): x=.3+(F.W-.6)*i/k;F.cx(x-.05,t+.1,x+.05,corpo-.1,0,.55,CON8 if var else PIN,7,'fed')
    fach(F,1)
    for k in(1,3): b.F[k].parede(0,0,D,t,[],base,0);fach(b.F[k],0) if k==1 or var==1 else b.F[k].parede(0,t,D,corpo,[],mat,1)
    b.F[2].parede(0,0,W,t,[],REBS,6);lado(b.F[2],t,corpo,REBS,6,andar=andar,ini=t,topo=0,dens=.7)
    for k in range(4): b.F[k].parede(0,corpo,b.F[k].W,H,[],mat,1)
    if var==1: letreiro(F,W*.5-5,H-1.15,W*.5+5,H+.25,0)
    b.topo(W,D,H,1.1,REB,1);b.tralha(W,D,H-1.1,cheio=3);return b
def residencial(lod,W=18,D=16,pisos=14,mat=REB,var=0,andar=3.0,base=GRAF):
    t=4.4;corpo=t+andar*pisos;H=corpo+1.3;b=Predio(W,D,H,lod);F=b.F[0]
    # térreo recuado com portaria e garagem
    e=W/2;bur=[(e-2.2,-1,e+2.2,3.2),(.8,-1,4.3,2.7)];F.parede(0,0,W,t,bur,base,0);F.vao(e-2.2,0,e+2.2,3.2,0,-1.3,TRAV,0);F.ret(e-2.2,0,e+2.2,3.2,-1.3,VL,17+var,((.02,.02),(.98,.02),(.98,.95),(.02,.95)));F.vao(.8,0,4.3,2.7,0,-.3,base,0);F.ret(.8,0,4.3,2.7,-.3,METAL,5)
    if not lod: [F.cx(x-.03,0,x+.03,3.2,-1.3,-1.22,ALU,0,'fed') for x in np.linspace(e-2.17,e+2.17,5)]
    F.cx(e-3,3.35,e+3,3.6,0,2.4,CON8,0);[F.cx(e+q-.14,0,e+q+.14,3.35,1.9,2.2,REB,2,'fed') for q in(-2.7,2.7)]
    tp=['muro','vidro','grade','muro'][var%4]
    def fach(F,rico):
        vs=divide(F.W,3.7,.4);k=len(vs);bur=[]
        cs=[i for i in range(k) if(i%3==1 if var in(0,3) else i in(0,k-1) if var==1 else i%2==0)] if rico else([k//2] if k>2 else[])
        for p in range(pisos):
            y=t+p*andar
            for i,(a,c) in enumerate(vs):
                m=(a+c)/2
                if i in cs and rico: bur.append((m-1.35,y+.08,m+1.35,y+2.35,'s',m))
                elif i in cs: bur.append((m-.35,y+1.4,m+.35,y+2.1,'b',m))
                else: bur.append((m-.85,y+.95,m+.85,y+2.3,'j',m))
        F.parede(0,t,F.W,corpo,[] if lod else[q[:4] for q in bur],mat,1)
        for q in bur:
            if q[4]=='s':
                janela(F,*q[:4],prof=.12,folhas=3,fer=ALU,mp=mat,peit=0);w=1.8;sacada(F,q[5]-w,q[5]+w,q[1]-.02,1.35 if var!=3 else 1.1,tp,slot=2)
            else:
                janela(F,*q[:4],folhas=2,fer=ALU,mp=mat)
                if q[4]=='j' and R.random()<.3: ar(F,q[0]+.35,q[1]-.8)
        if rico and var in(0,3): # faixas de outra cor
            for i in cs: a,c=vs[i];F.cx(a-.12,t,a+.12,corpo,0,.09,REB,2,'fed');F.cx(c-.12,t,c+.12,corpo,0,.09,REB,2,'fed')
        for p in range(0,pisos,1 if var==2 else 99): F.cx(0,t+p*andar-.09,F.W,t+p*andar+.09,0,.04,REB,2,'fcb')
    fach(F,1);fach(b.F[2],var%2)
    for k in(1,3): b.F[k].parede(0,0,D,t,[],REB,1);fach(b.F[k],0)
    b.F[2].parede(0,0,W,t,[],REB,1)
    for k in range(4): b.F[k].parede(0,corpo,b.F[k].W,H,[],REB,2);b.F[k].cx(0,H-.18,b.F[k].W,H,0,.08,REB,1,'fcb')
    b.topo(W,D,H,1.1,REB,2);b.tralha(W,D,H-1.1);return b
def vidro(lod,W=30,D=28,pisos=26,base=GRANI,var=0,andar=3.8):
    t=7.5;corpo=t+andar*pisos;H=corpo+(3.2 if var!=2 else 1.6);b=Predio(W,D,H,lod);larg=[1.55,3.0,2.2][var%3]
    def fach(F,rico):
        vs=divide(F.W,larg*2,0);y=0
        # térreo de pé-direito duplo
        for i,(a,c) in enumerate(vs):
            F.ret(a,0,c,t-.9,-.6,VL,(17,24,9,3)[(i//2+var)%4],((.02,.0),(.98,.0),(.98,.98),(.02,.98)))
            if not lod: F.cx(a-.04,0,a+.04,t-.9,-.6,-.5,ALU,0,'fed')
        F.ret(0,t-.9,F.W,t,0,base,0);F.m.quad([F.p(0,t-.9,-.6),F.p(F.W,t-.9,-.6),F.p(F.W,t-.9,0),F.p(0,t-.9,0)],CON8,0)
        for i in range(0,len(vs)+1,2): x=min(max(F.W*i/len(vs),.45),F.W-.45);F.cx(x-.45,0,x+.45,t-.9,-.6,.02,base,0,'fed')
        for p in range(pisos):
            y=t+p*andar
            if var!=1: F.ret(0,y,F.W,y+.95,0,VC,6,((0,0),(F.W,0),(F.W,1),(0,1)))
            else: F.cx(0,y,F.W,y+.7,0,.22,REB,1,'fcb' if not lod else 'f')
            for a,c in vs: F.ret(a,y+(.95 if var!=1 else .7),c,y+andar,0,VC,8+sala()%240,((.0,.22),(1,.22),(1,1),(0,1)))
            if not lod: F.cx(0,y+.92,F.W,y+.98,0,.07,ALU if var else FER,0,'fcb')
        k=len(vs)*(2 if not lod else 1)
        for i in range(k+1): x=min(max(F.W*i/k,.04),F.W-.04);F.cx(x-.04,t,x+.04,corpo,0,[.16,.10,.34][var%3],[FER,ALU,PIN][var%3],7,'fed')
        F.ret(0,corpo,F.W,H,0,PLACA if var==1 else VC,6,((0,0),(F.W,0),(F.W,1),(0,1)));F.cx(0,H-.4,F.W,H,0,.2,ALU,0,'fcb')
    for f in b.F: fach(f,1)
    F=b.F[0];e=W/2;F.cx(e-4,4.3,e+4,4.62,-.6,3.2,ALU if var else FER,0)
    if var==0: letreiro(F,W-12,H-2.4,W-1.2,H-.88,.0)
    b.topo(W,D,H,2.2 if var!=2 else 1.2,PLACA if var==1 else CON8,0,cap=1);b.tralha(W,D,H-(2.2 if var!=2 else 1.2),cheio=3);return b
def brutal(lod,W=24,D=20,pisos=12,var=0,andar=3.5):
    t=6;corpo=t+andar*pisos;H=corpo+1.5;b=Predio(W,D,H,lod);mt=[CON8,CONT,CONC][var%3]
    def fach(F,rico):
        vs=divide(F.W,3.8 if var!=1 else 2.6,0);pr=1.0 if rico else .5
        if lod: pr=.25
        for i,(a,c) in enumerate(vs):
            x=(a+c)/2
        F.ret(0,0,F.W,t-.8,-1.6,VL,14,((0,0),(F.W/6,0),(F.W/6,1),(0,1)));F.ret(0,t-.8,F.W,t,0,mt,0);F.m.quad([F.p(0,t-.8,-1.6),F.p(F.W,t-.8,-1.6),F.p(F.W,t-.8,0),F.p(0,t-.8,0)],mt,0)
        for i in range(0,len(vs)+1,2 if var==1 else 1): x=min(max(F.W*i/len(vs),.35),F.W-.35);F.cx(x-.35,0,x+.35,t-.8,-1.6,0,mt,0,'fed')
        if lod:
            F.ret(0,t,F.W,corpo,0,mt,0)
            for p in range(pisos):
                for a,c in vs: F.ret(a+.2,t+p*andar+1.35,c-.2,t+p*andar+andar-.06,.02,VJ,sala(),((.05,.3),(.95,.3),(.95,.97),(.05,.97)))
        for p in range(0 if lod else pisos):
            y=t+p*andar;F.ret(0,y,F.W,y+.55,0,mt,0)
            for a,c in vs:
                a1,c1=a+.2,c-.2;F.vao(a1,y+.55,c1,y+andar,0,-pr,mt,0,'edcb');F.ret(a1,y+.55,c1,y+1.35,-pr,mt,0);F.ret(a1,y+1.35,c1,y+andar,-pr,VJ,sala(),((.05,.3),(.95,.3),(.95,.97),(.05,.97)));F.ret(a,y+.55,a1,y+andar,0,mt,0);F.ret(c1,y+.55,c,y+andar,0,mt,0)
                if not lod: F.cx((a+c)/2-.03,y+1.35,(a+c)/2+.03,y+andar,-pr,-pr+.06,FER,0,'fed');F.cx(a1,y+1.33,c1,y+1.40,-pr,-pr+.06,FER,0,'fc')
        F.ret(0,corpo,F.W,H,0,mt,0)
    for k,f in enumerate(b.F): fach(f,k==0)
    b.topo(W,D,H,1.2,mt,0,cap=1);b.tralha(W,D,H-1.2,cheio=3);return b
LISTA=[('sobA','b',sobrado,dict(W=7.4,D=12,pisos=2,var=0)),('sobB','b',sobrado,dict(W=8.6,D=13,pisos=2,mat=REBV,var=1)),('sobC','b',sobrado,dict(W=10.8,D=14,pisos=3,mat=REB,var=2)),('sobD','b',sobrado,dict(W=6.2,D=11,pisos=2,mat=REBE,var=3)),('sobE','b',sobrado,dict(W=12.6,D=13,pisos=3,mat=TIJP,var=0)),('sobF','b',sobrado,dict(W=9.4,D=12,pisos=4,mat=REBS,var=1)),
('modA','b',moderna,dict(W=12,D=15,pisos=1,var=0)),('modB','b',moderna,dict(W=15,D=16,pisos=2,mat=METAL,var=1)),('galA','b',galpao,dict(W=17,D=24,mat=TIJ,var=0)),('galB','b',galpao,dict(W=22,D=26,mat=TIJP,var=1,H=9)),
('cenA','c',centro,dict(W=17,D=17,pisos=9,mat=REBS,var=0)),('cenB','c',centro,dict(W=14,D=16,pisos=7,mat=REB,base=GRANI,var=1)),('cenC','c',centro,dict(W=19,D=16,pisos=8,mat=PAST,base=GRAF,var=2,slot=0)),('cenD','c',centro,dict(W=15,D=15,pisos=6,mat=ARENI,var=3,slot=0)),('cenE','c',centro,dict(W=12,D=14,pisos=5,mat=TIJ,base=ARENI,var=1,slot=0)),('cenF','c',centro,dict(W=22,D=18,pisos=5,mat=TRAV,base=GRAF,var=0,slot=0)),
('comA','c',comercial,dict(W=20,D=18,pisos=9,mat=PASB,var=0)),('comB','c',comercial,dict(W=24,D=18,pisos=7,mat=CONC,var=1)),('comC','t',comercial,dict(W=26,D=22,pisos=16,mat=PEDR,base=TRAV,var=1)),
('resA','e',residencial,dict(W=18,D=16,pisos=14,var=0)),('resB','e',residencial,dict(W=22,D=18,pisos=20,var=1)),('resC','e',residencial,dict(W=16,D=15,pisos=9,mat=REBS,var=2)),('resD','e',residencial,dict(W=20,D=17,pisos=11,mat=TIJF,var=3)),('resE','e',residencial,dict(W=19,D=17,pisos=7,mat=PASB,var=1)),
('briA','e',brutal,dict(W=24,D=20,pisos=10,var=0)),('briB','t',brutal,dict(W=26,D=24,pisos=17,var=1)),
('vidA','t',vidro,dict(W=31,D=28,pisos=27,var=0)),('vidB','t',vidro,dict(W=28,D=26,pisos=20,var=1)),('vidC','t',vidro,dict(W=34,D=30,pisos=31,var=2)),
('sobG','b',sobrado,dict(W=21,D=10,pisos=2,mat=REB,var=2)),('sobH','b',sobrado,dict(W=27,D=13,pisos=3,mat=TIJP,var=0)),('sobI','b',sobrado,dict(W=33,D=24,pisos=2,mat=REBV,var=1)),('modC','b',moderna,dict(W=38,D=40,pisos=1,var=2)),('galC','b',galpao,dict(W=44,D=46,mat=METAL,var=1,H=10)),('galD','b',galpao,dict(W=54,D=48,mat=TIJ,var=0,H=9.5)),('galE','b',galpao,dict(W=100,D=100,mat=METAL,var=0,H=14)),
('cenG','c',centro,dict(W=46,D=44,pisos=8,mat=ARENI,var=0,slot=0)),('cenH','c',centro,dict(W=50,D=46,pisos=11,mat=REBS,var=3)),('cenI','c',centro,dict(W=33,D=23,pisos=5,mat=REB,var=2)),('comD','c',comercial,dict(W=44,D=42,pisos=6,mat=PASB,var=1)),('comE','c',comercial,dict(W=31,D=40,pisos=4,mat=PLACA,var=0)),
('resF','e',residencial,dict(W=30,D=18,pisos=18,var=3)),('resG','e',residencial,dict(W=24,D=19,pisos=13,mat=TIJF,var=0)),('resH','e',residencial,dict(W=32,D=26,pisos=10,mat=REB,var=1)),
('comF','t',comercial,dict(W=44,D=42,pisos=20,mat=GRAF,var=0)),('briC','t',brutal,dict(W=50,D=46,pisos=15,var=2)),('vidD','t',vidro,dict(W=48,D=46,pisos=19,var=1))]
