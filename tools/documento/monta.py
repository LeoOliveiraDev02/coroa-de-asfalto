import sys,re,base64; sys.path.insert(0,'/home/claude/doc/g'); from base import *
import p1,p2,p3,p4
F='/home/claude/android-kit/'
css=''.join(f"@font-face{{font-family:'{n}';font-weight:{w};src:url(file://{F}{a}/package/files/{b}-latin-{w}-normal.woff2)}}" for n,a,b,W in (('Saira','f1','saira',(400,500,600,700)),('Saira Extra Condensed','f2','saira-extra-condensed',(600,700,800,900))) for w in W)
css+='''
@page{size:A4;margin:19mm 17mm 20mm;@bottom-left{content:"Coroa de Asfalto, versão 0.14";font:400 8.5pt "Saira";color:#8a7a66}@bottom-right{content:counter(page);font:700 10pt "Saira Extra Condensed";color:#1a1612}}
@page capa{margin:0;@bottom-left{content:none}@bottom-right{content:none}}
*{box-sizing:border-box}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}body{margin:0;font:400 10.8pt/1.48 Saira,sans-serif;color:#221d17}
.capa{page:capa;width:210mm;height:296.6mm;background:#14110f;color:#f2ead9;position:relative;overflow:hidden;break-after:page}.capa .f{position:absolute;left:0;right:0;top:0;height:176mm;background-size:cover;background-position:50% 60%}.capa .f:after{content:"";position:absolute;inset:0;background:linear-gradient(#14110f00 55%,#14110f)}
.capa .t{position:absolute;left:17mm;right:17mm;top:158mm}.capa h1{font:800 76pt/.86 "Saira Extra Condensed";margin:0;text-transform:uppercase;background:none;padding:0;color:#f2ead9}.capa .s{font:600 15pt Saira;color:#eba53a;margin:0 0 4mm}.capa .x{width:62mm;height:3.4mm;margin:7mm 0 8mm}.capa p{font-size:12pt;max-width:140mm;margin:0 0 3mm;color:#cfc4b0}.capa .d{position:absolute;left:17mm;bottom:15mm;font-size:10pt;color:#9d907c}
.xadrez,.capa .x{background:repeating-conic-gradient(#e9a63a 0 25%,#14110f 0 50%) 0 0/2.4mm 2.4mm}.xadrez{height:2.4mm;margin:0 0 6mm}
.cap{break-before:page}.faixa{background:#14110f;color:#f2ead9;padding:9mm 7mm 6mm;display:flex;gap:7mm;align-items:baseline}.faixa .num{font:800 40pt/1 "Saira Extra Condensed";color:#e9a63a}.faixa h1{font:800 30pt/1 "Saira Extra Condensed";margin:0}
.intro{font-size:13pt;line-height:1.45;color:#3b3128;margin:0 0 5mm}
h2{font:700 18pt/1.15 "Saira Extra Condensed";margin:7mm 0 2.5mm;padding-bottom:1.2mm;border-bottom:.5mm solid #d9572b;break-after:avoid}h3{font:700 13.5pt/1.2 "Saira Extra Condensed";margin:4mm 0 1.2mm;break-after:avoid}h4{font:700 11.5pt/1.2 "Saira Extra Condensed";margin:2.4mm 0 .6mm;color:#a8431f;break-after:avoid}
p{margin:0 0 2.8mm;orphans:3;widows:3}ul,ol{margin:0 0 3.4mm;padding-left:5.5mm}li{margin:0 0 1.4mm;break-inside:avoid}li::marker{color:#d9572b;font-weight:700}
code{font:500 .9em "DejaVu Sans Mono",monospace;font-size:.82em;background:#f3ecdd;padding:.1em .3em;overflow-wrap:anywhere}pre{font:400 8.4pt/1.5 "DejaVu Sans Mono",monospace;background:#1b1714;color:#efe6d4;padding:4mm;white-space:pre-wrap;break-inside:avoid;margin:0 0 4mm}
table{width:100%;border-collapse:collapse;margin:0 0 4.5mm;font-size:9.6pt;line-height:1.36}th{text-align:left;font:700 10.5pt/1.2 "Saira Extra Condensed";background:#14110f;color:#f2ead9;padding:1.5mm 2mm}td{padding:1.4mm 2mm;border-bottom:.25mm solid #dccfb8;vertical-align:top}tr{break-inside:avoid}thead{display:table-header-group}tbody tr:nth-child(even) td{background:#faf5ea}table.peq{font-size:8.7pt}table.arq td:first-child code{background:none;padding:0}
figure{margin:0 0 5mm;break-inside:avoid}figure img{width:100%;display:block}figure.peqf img{width:62%;margin:0 auto}figcaption{font-size:9pt;line-height:1.4;color:#5d5042;margin-top:1.6mm}.g{display:grid;gap:2mm}.g div{position:relative}.g span{display:block;font-size:8.8pt;margin:.7mm 0 .6mm;font-weight:600}
.nota{border:.4mm solid #d9572b;background:#fdf3ea;padding:3mm 4mm;margin:0 0 5mm;break-inside:avoid}.nota b:first-child{font:700 12pt "Saira Extra Condensed";color:#a8431f}.nota p{margin:.8mm 0 0;font-size:10.2pt}.nota p b{font:700 10.2pt Saira!important;color:inherit!important}
.mapa svg,.dia{width:100%;display:block}.mapa svg{height:168mm}.linha{display:grid;grid-template-columns:repeat(4,1fr);gap:2mm}.et{background:#faf5ea;border-top:.8mm solid #14110f;padding:2mm}.et b{font:800 17pt/1 "Saira Extra Condensed";color:#d9572b;display:block}.et span{font-weight:700;font-size:10pt;display:block}.et small{font-size:8.6pt;line-height:1.3;display:block;color:#5d5042}
.portal{display:grid;grid-template-columns:1fr 1fr;gap:2mm;margin-bottom:4.5mm;break-inside:avoid;border-top:.8mm solid #14110f;padding-top:2mm}.portal .pt{padding-right:3mm}.portal h3{margin:0 0 1mm;font-size:16pt}.portal p{margin:0 0 .6mm;font-size:9.6pt;line-height:1.35}.portal .mini{font-size:8.7pt;color:#4c4136}.portal .pp svg{height:25mm;display:block;margin:0 auto}.portal img{width:100%;display:block;aspect-ratio:2/1;object-fit:cover;object-position:50% 60%}
.cat{display:grid;grid-template-columns:repeat(4,1fr);gap:2.6mm 2.4mm;margin-bottom:5mm}.cat div{break-inside:avoid}.cat img{width:100%;display:block}.cat b{display:block;font:700 9.8pt/1.15 "Saira Extra Condensed";margin-top:.8mm}.cat small{font-size:7.6pt;color:#5d5042;display:block;line-height:1.3}
.lst{columns:2;column-gap:7mm}.lst p{margin:0 0 .5mm;font-size:8.8pt;line-height:1.25;font-weight:600;break-inside:avoid}.lst span{display:block;font-weight:400;font-size:7.9pt;color:#5d5042}
.pec div{break-inside:avoid}.pec p{font-size:9.6pt}.cred{columns:2;column-gap:7mm}.cred p{font-size:8pt;line-height:1.3;margin:0 0 1.3mm;break-inside:avoid;overflow-wrap:anywhere}.cred a{color:#8a4a2a;text-decoration:none}
.sum{break-after:page}.sum h1{font:800 32pt/1 "Saira Extra Condensed";margin:0 0 3mm}.sum a{display:flex;gap:4mm;align-items:baseline;color:inherit;text-decoration:none;padding:.88mm 0;border-bottom:.25mm solid #dccfb8;font-size:10.2pt}.sum a b{font:800 14pt/1 "Saira Extra Condensed";color:#d9572b;width:8mm}.sum a i{margin-left:auto;font:700 12pt "Saira Extra Condensed"}
'''
PG=json.load(open(D+'pg.json')) if os.path.exists(D+'pg.json') else {}
corpo='\n'.join(H);n=[0]
def idc(m): n[0]+=1;return f'<section class="cap" id="c{n[0]}">'
corpo=re.sub(r'<section class="cap">',idc,corpo);T=re.findall(r'<span class="num">(.*?)</span><h1>(.*?)</h1>',corpo)
capa=f'''<div class="capa"><div class="f" style="background-image:url({img('f/clima-por.jpg',1900,86,nome='capa')})"></div><div class="t"><p class="s">Dossiê completo do jogo</p><h1>Coroa<br>de Asfalto</h1><div class="x"></div><p>O que é, como se joga e como cada parte foi montada: cidade, carros, texturas, som, código, ferramentas e publicação.</p></div><div class="d">Versão 0.14 · 28 de dezembro de 2026 · Projeto de Leonardo Oliveira, montado com o Claude</div></div>'''
sm='<div class="sum"><h1>Sumário</h1><div class="xadrez"></div>'+''.join(f'<a href="#c{i+1}"><b>{a}</b><span>{b}</span><i>{PG.get(str(i+1),"")}</i></a>' for i,(a,b) in enumerate(T))+'</div>'
open(D+'doc.html','w').write(f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Coroa de Asfalto: dossiê completo do jogo</title><style>{css}</style></head><body>{capa}{sm}{corpo}</body></html>')
from playwright.sync_api import sync_playwright
def pdf():
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome');g=b.new_page();g.on('requestfailed',lambda r:print('FALHOU',r.url[:120]));g.goto('file://'+D+'doc.html');g.wait_for_timeout(1500);g.pdf(path=D+'saida.pdf',prefer_css_page_size=True,print_background=True,outline=True,tagged=True);b.close()
pdf()
from pypdf import PdfReader
r=PdfReader(D+'saida.pdf');pg={};
def anda(o,niv=0):
    for x in o:
        if isinstance(x,list): anda(x,niv+1)
        else:
            t=x.title.strip()
            for i,(a,b) in enumerate(T):
                if html.unescape(b)==t and str(i+1) not in pg: pg[str(i+1)]=r.get_destination_page_number(x)+1
anda(r.outline);print(len(r.pages),'páginas',os.path.getsize(D+'saida.pdf')/1e6,'MB',len(pg),'de',len(T))
if pg!=PG: json.dump(pg,open(D+'pg.json','w'));print('sumário mudou: rode de novo')
