import json,os,re,html,subprocess
D='/home/claude/doc/';J='/home/claude/coroa/'
from PIL import Image
os.makedirs(D+'i',exist_ok=True)
H=[];NF=[0]
def add(*x): H.extend(x)
def md(t): # **negrito** e `codigo`
    t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t);return re.sub(r'`(.+?)`',lambda m:'<code>'+m.group(1).replace('<','&lt;').replace('>','&gt;')+'</code>',t)
CN=[0]
def cap(t,intro='',ap=None):
    CN[0]+=0 if ap else 1;n=ap or str(CN[0]);add(f'<section class="cap"><div class="faixa"><span class="num">{n}</span><h1>{t}</h1></div><div class="xadrez"></div>'+(f'<p class="intro">{md(intro)}</p>' if intro else ''))
def fim(): add('</section>')
def h2(t): add(f'<h2>{md(t)}</h2>')
def h3(t): add(f'<h3>{t}</h3>')
def p(*t): add(*[f'<p>{md(x)}</p>' for x in t])
def ul(*t): add('<ul>'+''.join(f'<li>{md(x)}</li>' for x in t)+'</ul>')
def ol(*t): add('<ol>'+''.join(f'<li>{md(x)}</li>' for x in t)+'</ol>')
def nota(t,k='Atenção'): add(f'<div class="nota"><b>{k}</b><p>{md(t)}</p></div>')
def cod(t): add('<pre>'+html.escape(t.strip('\n'))+'</pre>')
def tab(cab,lin,cl='',larg=None):
    c=''.join(f'<col style="width:{w}%">' for w in larg) if larg else ''
    add(f'<table class="{cl}"><colgroup>{c}</colgroup><thead><tr>'+''.join(f'<th>{x}</th>' for x in cab)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{md(str(x))}</td>' for x in l)+'</tr>' for l in lin)+'</tbody></table>')
def img(src,w=1500,q=80,crop=None,nome=None):
    f=src if src.startswith('/') else D+src;b=(nome or re.sub(r'[^a-z0-9]+','-',src.replace(D,'').lower()))+(f'-{abs(hash((w,q,tuple(crop or ()))))%99991}')+'.jpg';o=D+'i/'+b
    if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(f):
        i=Image.open(f).convert('RGB')
        if crop: i=i.crop([int(a*b) for a,b in zip(crop,(i.width,i.height)*2)])
        if i.width>w: i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS)
        i.save(o,quality=q,optimize=True)
    return 'i/'+b
def leg(t): NF[0]+=1;return f'<figcaption><b>Figura {NF[0]}.</b> {md(t)}</figcaption>'
def fig(src,t,w=1500,q=80,crop=None,cl='',nome=None): add(f'<figure class="{cl}"><img src="{img(src,w,q,crop,nome)}">{leg(t)}</figure>')
def grade(itens,t,c=2,w=900,q=78,crop=None,cl=''): # itens: (src, rótulo)
    add(f'<figure class="gr {cl}"><div class="g" style="grid-template-columns:repeat({c},1fr)">'+''.join(f'<div><img src="{img(s,w,q,crop,None if not crop else re.sub("[^a-z0-9]+","-",s.lower())+"-c")}">'+(f'<span>{r}</span>' if r else '')+'</div>' for s,r in itens)+f'</div>{leg(t)}</figure>')
def cru(x,t=None,cl=''): add(f'<figure class="{cl}">{x}'+(leg(t) if t else '')+'</figure>')
