#!/usr/bin/env bash
# Checa a sintaxe do JavaScript embutido em index.html e do sw.js.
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
grep -q 'rel="manifest"' index.html || { echo "FALTA o link do manifest"; exit 1; }
grep -q "serviceWorker" index.html || { echo "FALTA o registro do service worker"; exit 1; }
grep -q 'apple-mobile-web-app-status-bar-style' index.html || { echo "FALTAM as metas apple/mobile"; exit 1; }
rm -rf "$tmp"
echo "Sintaxe e cabeçalho PWA OK"
