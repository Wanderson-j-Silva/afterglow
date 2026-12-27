#!/usr/bin/env python3
"""Gera dist/index.html: a versão para o artifact do Claude (sem PWA, com a meta claude:search)."""
import os, re, sys
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
s = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
meta = ('<meta name="claude:search" content="Painel pessoal escuro para calcular a dieta (TMB, gasto, déficit e macros) '
        'e marcar refeições, água, suplementos e treinos de quem trabalha em plantão 12x36. Registra séries e cargas, '
        'peso, cintura e as marcas do TAF de PM e PC. Visual preto com asteriscos laranja, parecido com um app de rastreio de hábitos.">')
a = re.sub(r'<link rel="manifest"[^>]*>\n<link rel="icon"[^>]*>\n<link rel="apple-touch-icon"[^>]*>\n(<meta name="(?:apple-)?mobile-web-app[^>]*>\n)+?(?=<style)',
           lambda m: meta + '\n', s, count=1)
a = re.sub(r"\n<script>if\('serviceWorker'[\s\S]*?</script>", '', a)
if 'serviceWorker' in a or 'claude:search' not in a:
    sys.exit('Não consegui montar a versão do artifact: o cabeçalho do index.html mudou.')
os.makedirs(os.path.join(root, 'dist'), exist_ok=True)
open(os.path.join(root, 'dist', 'index.html'), 'w', encoding='utf-8').write(a)
print('dist/index.html gerado,', len(a), 'caracteres')
