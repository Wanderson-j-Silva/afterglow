# Formato do plano (Ajustes, Importar plano)

Arquivo JSON. Soma ao que a pessoa já tem: não apaga dias registrados, peso nem alimentos. Importar de novo reaplica o plano.

```json
{
  "app": "afterglow-plano",
  "v": 1,
  "perfil": { "w": 100, "goal": 85, "obj": "perder", "def": 600, "prmin": 140, "prot": 1.8, "fat": 0.7, "water": 3000, "level": "int", "equip": "gym", "sessMin": 60 },
  "rotina": {
    "ancora": "2027-03-01",
    "ciclo": { "len": 2, "work": 1 },
    "nomes": { "plantao": "Plantão", "folga": "Folga" },
    "ferias": [ { "de": "2027-03-10", "ate": "2027-03-14" } ]
  },
  "treino": [
    {
      "inicio": "2027-03-01", "ate": "2027-03-28", "st": "nat", "pularFimDeSemanaPlantao": true,
      "ciclo": [
        { "mu": ["pei", "omb", "tri"], "n": "Push" },
        { "mu": ["cos", "ombp", "bic", "abd"], "n": "Pull" },
        { "r": 1, "n": "Corrida leve de 30 min" }
      ]
    }
  ],
  "dieta": [ { "de": 0, "ate": 83, "tipo": "def", "kcal": 600 } ],
  "refeicoes": ["Café da manhã", "Almoço", "Lanche", "Jantar"],
  "evitar": "camarão",
  "medidas": [ { "data": "2027-03-01", "cm": 100, "bd": 38 } ],
  "cardapio": [ { "data": "2027-03-01", "r": [ [["ovo", 100], ["pao", 50]], [["banana", 80]] ] } ],
  "suplementos": [ { "c": "cre", "d": 5, "u": "g", "t": "Qualquer hora" } ],
  "exames": [ { "data": "2027-03-01", "kg": 100, "bf": 28, "sm": 36, "mm": 68, "wt": 52, "vf": 14, "tmb": 1950, "ob": 30, "bn": 3.3, "pt": 16, "ma": 35 } ]
}
```

## Campos

- `perfil`: só campos conhecidos, com limites (`w`, `w0`, `goal`, `def`, `prmin`, `prot`, `fat`, `water`, `sessMin`, `age`, `h`, `bf`, `af`, `obj`, `level`, `equip`). Valores fora do limite são ignorados.
- `rotina`: plantão em ciclo (`len` dias, `work` de trabalho) a partir da `ancora`. `ferias` marca dias como folga.
- `treino`: um bloco ou uma lista de blocos. Cada bloco repete o `ciclo` de `inicio` até `ate` (ou por `semanas`). Entrada com `mu` é treino (códigos de músculo do app: `pei cos omb ombp bic tri qua pos glu pan abd`), entrada com `r` é descanso ou dia ativo. `n` é um texto curto mostrado no calendário. `pularFimDeSemanaPlantao` deixa sábado e domingo de plantão sem treino, sem gastar uma posição do ciclo. `descansos` lista datas extras sem treino. Dias já treinados são mantidos.
- `dieta`: fases por data. `de` e `ate` aceitam data `AAAA-MM-DD`, número de dias a partir de hoje, ou `"hoje"`. `tipo`: `def` (déficit), `man` (manutenção), `sup` (superávit). `kcal` é o déficit ou superávit em kcal por dia (não usado em `man`).
- `refeicoes`: nomes das refeições do dia, de 3 a 6. Vem antes do `cardapio`, que só preenche as refeições que existem.
- `evitar`: alimentos que a pessoa evita, separados por vírgula.
- `medidas`: medidas com a fita por data, em cm: `cm` cintura, `qd` quadril, `px` peito, `pc` pescoço, `bd` e `be` braços, `cd` e `ce` coxas, `pd` e `pe` panturrilhas.
- `cardapio`: refeições por dia. `r` tem uma lista por refeição, na ordem do app, com pares `[id do alimento, gramas]` (ids em `F0` e `FX`, no `index.html`). Entra como planejado: a pessoa marca quando comer. Refeição já marcada não muda.
- `suplementos`: `c` é o id do catálogo (`cre`, `whey`, `caf`, `bal`, `cit`, `om3`, `d3`, `mag`, `zn`). `d` dose, `u` unidade, `t` horário. `substituirSuplementos: true` troca a lista atual em vez de somar.
- `exames`: bioimpedância por data. Obrigatórios: `data`, `kg` e `bf` (gordura em %). Opcionais: `sm` músculo esquelético (kg), `mm` massa muscular (kg), `wt` água (%), `vf` gordura visceral, `tmb` metabolismo (kcal), `ob` obesidade (%), `bn` ossos (kg), `pt` proteína (%), `ma` idade metabólica. Exame com valor fora do limite ou data futura é ignorado. O mais recente atualiza peso, gordura e TMB do exame no perfil.

O app nunca sugere dose nem protocolo de hormônio.
