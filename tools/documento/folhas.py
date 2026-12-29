import os,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/coroa/recursos/';S='/home/claude/doc/s/'
F=lambda z:ImageFont.truetype('/tmp/saira.ttf',z)
def grade(nome,itens,c,w,h,z=26,g=10,fundo=(246,241,230),tinta=(28,24,20),q=88,leg=True):
    lh=int(z*1.5) if leg else 0;n=len(itens);L=(n+c-1)//c;o=Image.new('RGB',(c*w+(c-1)*g,L*(h+lh)+(L-1)*g),fundo);d=ImageDraw.Draw(o)
    for i,(im,t) in enumerate(itens):
        x=i%c*(w+g);y=i//c*(h+lh+g);im=im.convert('RGBA');e=max(w/im.width,h/im.height);im=im.resize((max(w,round(im.width*e)),max(h,round(im.height*e))),Image.LANCZOS);a=(im.width-w)//2;b=(im.height-h)//2;im=im.crop((a,b,a+w,b+h));bg=Image.new('RGBA',(w,h),(120,124,120,255));bg.alpha_composite(im);o.paste(bg.convert('RGB'),(x,y))
        if leg:d.text((x+1,y+h+3),t,font=F(z),fill=tinta)
    o.save(S+nome+'.jpg',quality=q);print(nome,o.size)
A=lambda p:Image.open(R+p)
K=['reboco pintado','reboco liso','reboco grosso','reboco gasto','concreto 008','concreto em camadas','concreto 009','placa de concreto','tijolo vermelho','tijolo antigo','tijolo caiado','revestimento','pastilha','pastilha branca','pedra em placas','travertino','granito fosco','arenito','granito polido','ardósia escura','porta de enrolar','chapa ondulada','madeira','telha de barro','manta asfáltica']
grade('paredes',[(A(f'kit/d{i:02d}.webp'),f'{i}  {t}') for i,t in enumerate(K)],5,370,370,27)
P=['aerial_rocks_02','asphalt_02','bark_brown_02','burned_ground_01','cliff_side','coast_sand_rocks_02','concrete_wall_008','dark_rock','forrest_ground_01','gravel_ground_01','large_sandstone_blocks_01','metal_plate_02','mossy_cobblestone','mud_forest','red_dirt_mud_01','rock_face_03','rocks_ground_08','rusty_corrugated_iron','snow_02','rali_pista']
N=['rocha aérea','asfalto','casca de árvore','terra queimada','paredão','areia e pedra','concreto','rocha escura','chão de floresta','cascalho','blocos de arenito','chapa de metal','pedra com musgo','lama de floresta','terra vermelha','face de rocha','pedregulho','ferro ondulado','neve','estrada de rali']
it=[]
for p,n in zip(P,N):
    a=A(f'tx/{p}_d.webp').convert('RGB').resize((512,512));b=A(f'tx/{p}_n.webp').convert('RGB').resize((512,512));m=Image.new('RGB',(512,512));m.paste(a.crop((0,0,256,512)),(0,0));m.paste(b.crop((256,0,512,512)),(256,0));it.append((m,n))
grade('chaos',it,5,370,300,27)
C=['dia','sol','ouro','tarde','noite','garoa','pesado','cirros','nevoa','azul','rosa','chuva','neve']
CN=['dia: dia claro','sol: fim de tarde','ouro: pôr do sol','tarde: anoitecer, Charco','noite: noite','garoa: noite de garoa','pesado: garoa de dia, tempestade','cirros: amanhecer','nevoa: neblina','azul: Mar de Pedra, Penhasco','rosa: Fornalha, Metrópole, Conduto','chuva: portais com chuva','neve: Serra Branca']
def ceu(k):
    a=np.asarray(A(f'ceu/{k}.webp').convert('RGB')).astype('f4');return Image.fromarray(a.clip(0,255).astype('u1'))
for k in C[:2]: print(k,ceu(k).size)
grade('ceus',[(ceu(k),t) for k,t in zip(C,CN)],3,620,155,26)
grade('salas',[(A(f'kit/s{i:02d}.webp'),'') for i in range(48)],6,310,97,10,6,leg=False)
grade('calcadas',[(A(f'pred/calc{i}_d.webp'),t) for i,t in enumerate(['pedra portuguesa','placa de concreto','sextavado','bloquete','granito','ardósia','cimento gasto','pedra de placa'])],4,460,300,28)
grade('letreiros',[(A('pred/letreiros.webp'),'')],1,1800,1688,10,leg=False)
V=['pinheiro','nevado','copada','torta','muda','samambaia','capim','mato'];grade('veg',[(A(f'veg/{k}_d.webp'),k) for k in V]+[(A('veg/folhas.webp'),'folhas das árvores 3D'),(A('veg/casca.webp'),'casca'),(A('veg/galho_neve.webp'),'galho com neve'),(A('veg/musgo.webp'),'musgo')],4,460,300,28)
grade('hq',[(A('hq/'+f),'') for f in sorted(os.listdir(R+'hq'))[:48]],8,232,174,10,6,leg=False)
# anatomia: cor, relevo x, relevo y, aspereza
n=A('kit/n08.webp').convert('RGB');r,g,b=n.split();z=lambda i:i.crop((0,0,600,600));cinza=lambda c:Image.merge('RGB',(c,c,c))
grade('anatomia',[(z(A('kit/d08.webp')),'cor (d)'),(z(n),'relevo + aspereza (n)'),(z(cinza(r)),'canal R: inclinação x'),(z(cinza(g)),'canal G: inclinação y'),(z(cinza(b)),'canal B: aspereza')],5,370,370,27)
print(sorted(os.listdir(R+'hq'))[:60])
