# fotos.py pasta roteiro.js largura altura : cada bloco devolve {n:'nome'} ; salva pasta/nome.jpg
import sys,re
src=open('/home/claude/coroa/tools/joga.py').read()
src=src.replace("def foto(n=None):","def foto(n=None):\n      global UL").replace("F.append(Image.open(io.BytesIO(g.screenshot(type='jpeg',quality=88))))","im=Image.open(io.BytesIO(g.screenshot(type='jpeg',quality=93))); im.save(sys.argv[1]+'/'+str(n)+'.jpg',quality=92); F.append(im.resize((im.width//4,im.height//4)))")
src=src.replace("int(os.environ.get('Q','10'))","NQ")
src=src.replace("if d is not None: print('>',str(d)[:4000])\n      foto()","if d is not None: print('>',str(d)[:600],flush=True)\n      NQ=int(d.get('q',os.environ.get('Q','10'))) if isinstance(d,dict) else int(os.environ.get('Q','10'))\n      if isinstance(d,dict) and d.get('n'): foto(d['n'])")
src=src.replace("o.save(sys.argv[1],quality=88)","pass").replace("j.passo(1/60,true); }'","j.passo(1/60,true); }'")
src=src
exec(compile(src,'/home/claude/coroa/tools/joga.py','exec'))
