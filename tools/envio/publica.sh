#!/bin/bash
# põe no GitHub os pacotes de dados e, depois, o aplicativo. O envio direto ao Release não passa daqui, então vai por um ramo temporário (envio) e o GitHub Actions publica
#   publica.sh dados <pasta feita por pacotes.py> [endereço do APK usado no plano.json]
#   publica.sh app <coroa.apk> <etiqueta, ex.: v0.10> <nota.md>
set -e
AQUI=$(cd "$(dirname "$0")" && pwd); URL=$(git -C "$AQUI" remote get-url origin); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
O=$1; A=$(realpath "$2"); [ "$O" = app ] && N=$(realpath "$4")
cd "$T"; git init -q -b envio .; git remote add origin "$URL"; git config core.compression 0; git config push.negotiate false
git config user.name Leonardo; git config user.email LeoOliveiraDev02@users.noreply.github.com
mkdir -p .github/workflows; cp "$AQUI/publica.yml" .github/workflows/; cp "$AQUI/monta_plano.py" .
if [ "$O" = dados ]; then
  [ -f "$A/plano.json" ] && { cp "$A/plano.json" .; echo "$3" > base.txt; }
  (cd "$A" && ls *.bin >/dev/null 2>&1 && sha256sum *.bin) > somas.txt || rm -f somas.txt
else mkdir app; cp "$A" app/coroa-de-asfalto-completo.apk; echo "$3" > app/versao.txt; cp "$N" app/nota.md; fi
git add .; git commit -qm "Preparo"; git push -q -f origin envio
if [ "$O" = dados ]; then mkdir -p partes; for p in "$A"/*.bin; do [ -f "$p" ] || continue; cp "$p" partes/; git add partes; git commit -qm "$(basename "$p")"; git push -q origin envio; done; fi
date > pronto.txt; git add pronto.txt; git commit -qm "Publicar"; git push -q origin envio
echo "Enviado. O GitHub publica em alguns minutos."
