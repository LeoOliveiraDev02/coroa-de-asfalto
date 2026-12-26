# divide o pacote HD em 4 zips (o segundo comprimido, para ficar abaixo do limite de envio de 400 MiB) e marca a parte de cada textura (campo "p") em lista.json: divide.py <pasta do pacote> <pasta de saída>
import json, os, sys, zipfile
H, S = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/'
L = json.load(open(H + 'lista.json'))
tam = lambda k: sum(os.path.getsize(H + f) for f in L[k]['f'])
FORA = ('tx/asphalt_04', 'tx/aerial_grass_rock', 'tx/forest_leaves_02', 'tx/clay_roof_tiles_02')  # o jogo não usa em HD
for k in [k for k in L if k.startswith(FORA) or k == 'tx/leafy_grass_n.webp']: del L[k]
P1 = ('dentro', 'fachada_', 'loja_')
P2 = ('vidro_', 'pred/', 'tx/asphalt_02_', 'tx/concrete_wall_008_', 'tx/leafy_grass_', 'tx/forrest_ground_01_')
soma = {3: 0, 4: 0}
for k in sorted(L, key=tam, reverse=True):  # partes 3 e 4: portais e céus, com o mesmo peso
    q = 1 if k.startswith(P1) else 2 if k.startswith(P2) else min(soma, key=soma.get)
    if q in soma: soma[q] += tam(k)
    L[k]['p'] = q
json.dump(L, open(H + 'lista.json', 'w'))
for q in (1, 2, 3, 4):
    n = f'{S}coroa-hd-{q}.zip'
    with zipfile.ZipFile(n, 'w', zipfile.ZIP_DEFLATED if q == 2 else zipfile.ZIP_STORED, compresslevel=6) as z:
        for v in L.values():
            if v['p'] == q:
                for f in v['f']: z.write(H + f, f)
        z.write(H + 'lista.json', 'lista.json')
    print(n, os.path.getsize(n) >> 20, 'MiB')
