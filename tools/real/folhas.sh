#!/bin/bash
# folhas.sh: espera o lote e monta folhas de 6 carros
i=0; g=(); mkdir -p /tmp/fl
for n in $(cat ${ORD:-/tmp/ordem.txt}); do
  while [ ! -f log/$n.json ] && ! grep -q "FALHOU $n" log/falhas.txt 2>/dev/null; do sleep 2; done
  [ -f log/$n.json ] && g+=($n)
  if [ ${#g[@]} -eq 6 ]; then PORTA=8162 python3 ve.py /tmp/fl/${P:-a}$(printf %02d $i).jpg ${g[@]} > /tmp/fl/${P:-a}$i.txt 2>&1; i=$((i+1)); g=(); fi
done
[ ${#g[@]} -gt 0 ] && PORTA=8162 python3 ve.py /tmp/fl/${P:-a}$(printf %02d $i).jpg ${g[@]}; touch /tmp/fl/${P:-a}fim
