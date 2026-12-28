#!/bin/bash
# folha.sh prefixo ids... : folhas de 6 com os que deram certo
P=$1; shift; g=(); i=0; for n in "$@"; do [ -f log/ok2/$n ] || continue; [ -f /tmp/fl/visto/$n ] && continue; g+=($n); if [ ${#g[@]} -eq 6 ]; then N=3 PORTA=8162 flock /tmp/pesado.lock python3 ve.py /tmp/fl/$P$(printf %02d $i).jpg ${g[@]}; for q in ${g[@]}; do touch /tmp/fl/visto/$q; done; i=$((i+1)); g=(); fi; done
[ ${#g[@]} -gt 0 ] && N=3 PORTA=8162 flock /tmp/pesado.lock python3 ve.py /tmp/fl/$P$(printf %02d $i).jpg ${g[@]}; for q in ${g[@]}; do touch /tmp/fl/visto/$q; done; touch /tmp/fl/${P}fim
