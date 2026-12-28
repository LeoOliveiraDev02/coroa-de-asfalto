#!/bin/bash
# lote.sh ids... : roda auto.py em cada um (um trabalho pesado por vez), pula os já feitos nesta rodada
for n in "$@"; do [ -f log/ok2/$n ] && continue; flock /tmp/pesado.lock timeout 400 python3 auto.py $n > log/$n.txt 2>&1 && touch log/ok2/$n || { grep -q "FALHOU $n" log/falhas.txt || echo "FALHOU $n: $(grep -v '^  ilha' log/$n.txt | tail -1 | cut -c1-160)" >> log/falhas.txt; }; done
