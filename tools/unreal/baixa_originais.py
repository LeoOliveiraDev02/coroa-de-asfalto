# Baixa os modelos originais (detalhe total, .glb) dos carros e motos do jogo, para importar no Unreal.
# uso: python baixa_originais.py PASTA          -> os 221 veículos do jogo (cerca de 6,2 GB)
#      python baixa_originais.py PASTA tudo     -> também os outros modelos examinados
#      python baixa_originais.py PASTA 936854ba -> só os ids pedidos
# Só usa o Python puro. Pode parar e rodar de novo: pula o que já está inteiro.
import json, os, sys, time, urllib.request
BASE = 'https://huggingface.co/datasets/allenai/objaverse/resolve/main/'
aqui = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(os.path.join(aqui, 'originais.json'), encoding='utf8'))
if len(sys.argv) < 2: sys.exit(__doc__ or 'uso: baixa_originais.py PASTA [tudo | ids]')
pasta, q = sys.argv[1], sys.argv[2:]; os.makedirs(pasta, exist_ok=True)
L = [m for m in L if (m['id'] in q if q and q != ['tudo'] else q == ['tudo'] or m['carro_do_jogo'])]; falhas = []
for i, m in enumerate(L, 1):
    d = os.path.join(pasta, m['id'] + '.glb')
    if os.path.exists(d) and os.path.getsize(d) == m['bytes']: continue
    for t in range(3):
        try:
            urllib.request.urlretrieve(BASE + m['arquivo'], d + '.parte')
            if os.path.getsize(d + '.parte') != m['bytes']: raise IOError('tamanho diferente do registrado')
            os.replace(d + '.parte', d); print(f"{i}/{len(L)} {m['id']} {m['nome'][:40]}", flush=True); break
        except Exception as e: erro = e; time.sleep(3)
    else: falhas.append(m['id']); print('FALHOU', m['id'], erro, flush=True)
print('pronto:', len(L) - len(falhas), 'de', len(L), '| falhas:', falhas)
