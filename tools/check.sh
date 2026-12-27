#!/usr/bin/env bash
# Checa a sintaxe do JavaScript embutido em index.html e do sw.js, e nomes declarados duas vezes no nível principal.
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
python3 - "$tmp/all.js" <<'PY'
import re, sys
s = open('index.html', encoding='utf-8').read()
open(sys.argv[1], 'w', encoding='utf-8').write('\n'.join(re.findall(r'<script>(.*?)</script>', s, re.S)))
PY
node --check "$tmp/all.js"
node --check sw.js
# Dois "var X" ou "function X" no nível principal: o segundo apaga o primeiro sem erro nenhum.
dup="$(grep -oE '^(var|function) +[A-Za-z0-9_$]+' "$tmp/all.js" | awk '{print $2}' | sort | uniq -d)"
[ -z "$dup" ] || { echo "NOME DECLARADO DUAS VEZES em index.html: $dup"; exit 1; }
grep -q 'rel="manifest"' index.html || { echo "FALTA o link do manifest"; exit 1; }
grep -q "serviceWorker" index.html || { echo "FALTA o registro do service worker"; exit 1; }
grep -q 'apple-mobile-web-app-status-bar-style' index.html || { echo "FALTAM as metas apple/mobile"; exit 1; }
rm -rf "$tmp"
echo "Sintaxe e cabeçalho PWA OK"
