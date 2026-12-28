#!/bin/bash
# põe o APK completo na página de downloads do GitHub: envia.sh <apk completo> <etiqueta, ex.: v0.7>
# o envio direto não passa daqui, então vai em pedaços por um ramo temporário (envio) e o GitHub Actions junta, confere a soma e cria o Release
set -e
AQUI=$(cd "$(dirname "$0")" && pwd); APK=$(realpath "$1"); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; URL=$(git -C "$AQUI" remote get-url origin)
cd "$T"; git init -q -b envio .; git remote add origin "$URL"; git config core.compression 0; git config push.negotiate false
git config user.name Leonardo; git config user.email LeoOliveiraDev02@users.noreply.github.com
mkdir -p .github/workflows partes; cp "$AQUI/juntar.yml" .github/workflows/; split -b 95000000 -d -a 2 "$APK" partes/p
echo "$(sha256sum "$APK" | cut -d' ' -f1)  coroa-de-asfalto-completo.apk" > soma.txt
git add .github soma.txt; git commit -qm "Junta os pedaços do aplicativo"; git push -q -f origin envio
for p in partes/p*; do git add "$p"; git commit -qm "$p"; git push -q origin envio; done
echo "$2" > pronto.txt; git add pronto.txt; git commit -qm "Juntar $2"; git push -q origin envio
echo "Enviado. O GitHub leva uns 5 minutos para juntar. Depois: git push origin --delete envio"
