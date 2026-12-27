# Afterglow

App pessoal de dieta e treino em estilo de jogo (personagem, XP, missões), feito para qualquer rotina, inclusive plantão 12x36. Funciona no celular como PWA e guarda os dados só no aparelho de cada pessoa (localStorage).

Site: https://wanderson-j-silva.github.io/afterglow/

## Como o projeto é organizado

| Arquivo | Para que serve |
|---|---|
| `index.html` | O app inteiro (HTML, CSS e JavaScript em um arquivo só). É a fonte da verdade e o que o GitHub Pages serve. |
| `sw.js` | Service worker: tenta a rede primeiro e usa a cópia guardada sem internet, com erro do servidor ou rede lenta. |
| `manifest.webmanifest`, `icon-*.png` | Instalação como app no celular. |
| `tests/run_tests.py` | Testes no Chrome sem interface (importação de plano, calendário, férias, restrições alimentares, cópia de refeições, restauração). |
| `tools/check.sh` | Checagem de sintaxe do JavaScript e de nomes declarados duas vezes. |
| `tools/build_artifact.py` | Gera a versão para o artifact do Claude (sem PWA). |
| `docs/formato-do-plano.md` | Formato do arquivo JSON de "Importar plano". |
| `examples/plano-exemplo.json` | Plano genérico usado nos testes. |
| `CLAUDE.md` | Instruções para o Claude Code trabalhar neste projeto. |

## Rodar os testes

```bash
bash tools/check.sh
python3 tests/run_tests.py
```

Precisa de Node e de Google Chrome (ou Chromium) instalados.

## Publicar

O GitHub Pages serve a branch `main`. Depois de `git push origin main` o site atualiza em 1 a 3 minutos. Veja `CLAUDE.md` para a lista de conferência antes de publicar.

## Privacidade

Nenhum dado pessoal vai para o repositório. Planos e backups de cada pessoa ficam fora dele.
