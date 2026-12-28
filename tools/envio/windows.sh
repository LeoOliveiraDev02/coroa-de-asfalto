#!/bin/bash
# monta a versão de Windows no GitHub Actions a partir do ramo main: windows.sh <sim|nao publica> <nota.md>. A foto e a memória medidas voltam no ramo janela, pasta prova
set -e
AQUI=$(cd "$(dirname "$0")" && pwd); URL=$(git -C "$AQUI" remote get-url origin); N=$(realpath "$2"); T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
cd "$T"; git init -q -b janela .; git remote add origin "$URL"; git config user.name Leonardo; git config user.email LeoOliveiraDev02@users.noreply.github.com
mkdir -p .github/workflows; cp "$AQUI/windows.yml" .github/workflows/; echo "$1" > publica.txt; echo "${ELECTRON:-44.13.3}" > electron.txt; cp "$N" nota.md;
git add .; git commit -qm "Preparo"; git push -q -f origin janela; date > pronto.txt; git add pronto.txt; git commit -qm "Montar a versão de Windows"; git push -q origin janela; echo "Enviado."
