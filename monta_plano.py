# roda no GitHub: monta os pacotes com arquivos que já existem dentro de um APK publicado
import sys,json,zipfile,hashlib
z=zipfile.ZipFile(sys.argv[1])
for p in json.load(open(sys.argv[2])):
  h=hashlib.sha256()
  with open(f"{sys.argv[3]}/{p['nome']}",'wb') as f:
    for n in p['itens']:b=z.read(n);h.update(b);f.write(b)
  assert h.hexdigest()==p['sha256'],p['nome']
  print(p['nome'],'confere')
