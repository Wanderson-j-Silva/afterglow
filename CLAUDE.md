# Afterglow: instruções para o Claude Code

App de dieta e treino em estilo de jogo. Interface em português do Brasil. Um arquivo só (`index.html`, cerca de 430 KB): HTML, CSS e JavaScript puro dentro de uma IIFE. Sem build e sem dependências em tempo de execução.

## Regras do projeto

- O app é de uso pessoal do dono do repositório e de amigos. Os dados de cada pessoa ficam só no aparelho dela (`localStorage`, chave `ciclo1236.v1`). **Nunca** coloque dados pessoais (peso, planos, nomes, exportações) no repositório. Os testes usam `examples/plano-exemplo.json`, que é genérico.
- Textos em português do Brasil, tom direto. Sem travessão longo.
- Acessibilidade importa: botões com `aria-label` quando só têm ícone, foco visível, contraste.
- Mudanças vão para a branch `main` só depois de rodar `bash tools/check.sh` e `python3 tests/run_tests.py` sem falhas.
- Pedidos de mudança do dono costumam vir primeiro como prévia (artifact do Claude). Só publique no GitHub quando ele disser para publicar.

## Estrutura do código (em `index.html`)

- Estado: `S = {profile, days, foods}`. `normProfile` mescla campos novos, então campos extras do perfil persistem (`P.tp` plano de treino por data, `P.dp` fases da dieta, `P.sup` suplementos, `P.routine` rotina de plantão, `P.cu` cuidados: condições, regiões com dor e anotação).
- Dia: `S.days['AAAA-MM-DD']` com `type` (plantão ou folga, se forçado), `rest`, `sid`, `av` (treino por músculos), `ws` (séries registradas; `ws[sessão].ns` guarda o número de séries mudado só naquele dia), `m` (refeições), `s` (suplementos), `kg`, `w` (água), `md` (medidas com a fita, menos a cintura, que é `cm`; campos em `MED`, tela `medCard` na Evolução), `bio` (bioimpedância; campos em `BIO`, tela `bioCard` na Evolução).
- Rotas por hash: `#sistema`, `#refeicoes` (aba "Dieta"), `#treino`, `#evolucao`, `#ajustes`, `#planodieta`, `#suplementos`.
- Ações de clique via `data-a` tratadas em `act()`. Prefixos: `mu`, `tx`, `pl`, `pd`, `sx`, `tc` (calendário do Treino), `wz` (perguntas para montar o plano, dentro do Treino; estado em `ui.wz`), `pg` (meu programa).
- Foto do prato (`foCard` no topo da Dieta, `fotoHTML`, `camOpen`, `foAsk`, ações `fo*`): a câmera abre dentro do app (`getUserMedia`; se falhar, `<input capture>`). Dentro do Claude a análise usa a capacidade `sample` com imagens; no site usa o Gemini (`iaAsk`) com a chave de cada pessoa, guardada só no aparelho (`ciclo1236.ia`, fora de `S` e das cópias). Nunca coloque uma chave no repositório. A foto não é salva. `foManual` é a saída por copiar e colar.
- Alimentos: `F0` (lista antiga) + `FX` por categoria (ids `t…` = número na TACO 4ª ed., `e…` = média estimada), por 100 g. Não mude ids: o histórico usa. `foodSearch` faz a busca (pedaços, apelidos em `FSYN`, erro de digitação).
- Importar plano: `doImportPlan` (veja `docs/formato-do-plano.md`). Aceito também pela caixa "Importar uma cópia".

## Publicar (GitHub Pages)

1. `bash tools/check.sh` e `python3 tests/run_tests.py`.
2. Se mudou algo que o celular precisa recarregar, aumente `APPV` em `index.html` e, se mudou o `sw.js`, o nome do cache (`ciclo-vN`).
3. Confira que `index.html` continua com os 3 `<link>` de PWA, os 4 `<meta>` apple/mobile e o script do service worker.
4. `git push origin main`. O site atualiza em 1 a 3 minutos. Para conferir, baixe `https://wanderson-j-silva.github.io/afterglow/?v=<hora>` e procure um trecho novo, ou veja a linha "versão" no fim de Ajustes.

## Versão para o artifact do Claude

`python3 tools/build_artifact.py` gera `dist/index.html` sem PWA e com a meta `claude:search`. Use `dist/index.html` para atualizar o artifact. Nunca publique `dist/` no GitHub.

## Cuidados conhecidos

- `fetch()` com `await` dentro do `javascript_tool` do Chrome pode voltar vazio. Para checar o site no ar use `XMLHttpRequest` síncrono.
- Os testes dependem da data de hoje só onde o plano usa "hoje". O plano de exemplo usa datas fixas.
