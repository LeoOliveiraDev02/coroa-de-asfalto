import re,glob,random
from playwright.sync_api import sync_playwright
src=open('/home/claude/coroa/tools/letreiros-nomes.txt').read();N=re.search(r"const N = '([^']+)'\.split",src).group(1).split(';');random.seed(7);print(len(N))
F={'anton':'Anton','bebas-neue':'Bebas','lobster':'Lobster','archivo-black':'ArchivoB','bangers':'Bangers','titan-one':'Titan','oswald':'Oswald','pacifico':'Pacifico','righteous':'Righteous','alfa-slab-one':'Alfa','permanent-marker':'Marker','staatliches':'Staat'}
R='/home/claude/tx-fonte/fontes/';css=''
for k,v in F.items():
  c=[x for x in glob.glob(f'{R}{k}/package/files/{k}-latin-*-normal.woff2') if 'ext' not in x];c.sort(key=lambda x:('700' not in x,'400' not in x));css+=f"@font-face{{font-family:{v};src:url('file://{c[0]}')}}"
P=[('#c8201c','#fff','#f6c21a'),('#f4c319','#1c1a18','#c8201c'),('#0f5a3c','#f6ead0','#f4c319'),('#12356f','#fff','#ffcf3a'),('#efe8d8','#a81c18','#23201c'),('#1b1917','#f2b13c','#f2b13c'),('#e86a1a','#fff','#1b1917'),('#6d1f4f','#ffe2ef','#f7a8c8'),('#0d7f8c','#fff','#ffe37a'),('#f7f4ec','#12356f','#c8201c'),('#3a2415','#f0d9a8','#d8903a'),('#2a6b2a','#fff','#f4c319')]
SUB=['DESDE 1978','ABERTO 24 H','ACEITA FICHA','ENTREGA GRÁTIS','PRIMEIRO ANDAR','PROMOÇÃO TODO DIA','SOB NOVA DIREÇÃO','CONSULTE O PREÇO','DELIVERY','ATACADO E VAREJO']
f=list(F.values());h=''
for i,n in enumerate(N):
  a,b,c=P[(i*5+i//12)%12];ft=f[(i*7+i//5)%12];e=i%5;sz={'Anton':50,'Bebas':60,'Lobster':52,'ArchivoB':42,'Bangers':54,'Titan':44,'Oswald':48,'Pacifico':40,'Righteous':46,'Alfa':40,'Marker':42,'Staat':56}[ft];t=n if ft not in('Lobster','Pacifico') else n.title()
  bg=[f'background:{a}',f'background:linear-gradient({a},{a} 82%,{c} 82%)',f'background:linear-gradient(105deg,{c} 0 74px,{a} 74px)',f'background:{a};box-shadow:inset 0 0 0 5px {c}',f'background:linear-gradient(180deg,{c} 0 7px,{a} 7px 65px,{c} 65px)'][e]
  ic=f'<i style="width:44px;height:44px;border-radius:{["50%","4px","50% 0"][i%3]};background:{b if e==2 else c};flex:none;transform:rotate({[0,45,0][i%3]*.0}deg)"></i>' if e in(2,3) else ''
  sub=f'<s style="color:{b}">{SUB[i%10]}</s>' if e in(0,2,4) else '';sh=f'text-shadow:2px 2px 0 rgba(0,0,0,.35)' if i%3 else f'-webkit-text-stroke:0'
  h+=f'<div class="p" style="{bg};color:{b}">{ic}<b style="font-family:{ft};font-size:{sz}px;{sh}">{t}</b>{sub}</div>'
V=['HOTEL','BAR','CINE','PIZZA','24 H','TATTOO','BILHAR','DROGARIA','LANCHES','SAMBA','PENSÃO','KARAOKÊ','CHAVES','NEON','ESFIHA','ROCK'];g=''
for i,n in enumerate(V):
  a,b,c=P[(i*5+3)%12];ft=['Bebas','Anton','Righteous','Staat'][i%4];ne=i%2;col=['#ff4d6d','#4de1ff','#ffc34d','#7dff8a','#ff7a2f','#c98bff','#fff1c4','#ff5a3c'][i//2]
  k=min(86,430/len(n)/(.92));s=f'background:#100e0d;color:{col};box-shadow:inset 0 0 0 4px {col},inset 0 0 18px {col}' if ne else f'background:{a};color:{b};box-shadow:inset 0 0 0 7px {c}'
  g+=f'<div class="v" style="{s}"><p style="font-family:{ft};font-size:{k:.0f}px;{"text-shadow:0 0 12px "+col if ne else ""}">'+'<br>'.join(n)+'</p></div>'
H=f'<style>{css}*{{margin:0;box-sizing:border-box}}body{{width:1536px;background:#000}}.p{{float:left;width:512px;height:72px;overflow:hidden;display:flex;align-items:center;justify-content:center;gap:12px;padding:0 14px}}b{{font-weight:400;white-space:nowrap;line-height:1}}s{{text-decoration:none;font:600 13px/1.1 Oswald;letter-spacing:.06em;max-width:78px;flex:none}}.v{{float:left;width:128px;height:512px;display:flex;align-items:center;justify-content:center;text-align:center}}.v p{{line-height:.92}}</style>'
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for nome,x,w,al in(('letreiros',h,1536,1440),('laminas',g,1024,1024)):
    open('/tmp/w/l.html','w').write('<meta charset=utf8>'+H.replace('width:1536px',f'width:{w}px')+x);q=b.new_page(viewport={'width':w,'height':al});q.goto('file:///tmp/w/l.html');q.evaluate('document.fonts.ready');q.evaluate("document.querySelectorAll('.p').forEach(d=>{const b=d.querySelector('b');let s=parseFloat(b.style.fontSize);while(d.scrollWidth>512&&s>18)b.style.fontSize=--s+'px'})");q.wait_for_timeout(300);q.screenshot(path=f'/home/claude/tx-fonte/saida/{nome}.png')
