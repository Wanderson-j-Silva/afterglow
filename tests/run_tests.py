#!/usr/bin/env python3
"""Testes do Afterglow no Chrome sem interface.
Monta uma página de teste a partir do index.html (pula o carregamento normal, cria um perfil de teste
e expõe funções internas em window.__T), roda os cenários e confere o resultado."""
import html, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
HOOK = 'load();render();initCloud();'
SEED = ("S.profile=normProfile(Object.assign({},P0,{setup:true,user:'T',char:'T',w:90,w0:90,age:30,h:178,level:'int',plan:'gen'}));"
        "window.__T={S:S,ui:ui,render:render,dkey:dkey,typeOf:typeOf,doImportPlan:doImportPlan,workedOut:workedOut};"
        "location.hash='#ajustes';render();")

def chrome():
    for n in ('google-chrome', 'chromium', 'chromium-browser', 'chrome'):
        p = shutil.which(n)
        if p:
            return p
    sys.exit('Chrome ou Chromium não encontrado.')

def run_page(src, scenario_js):
    assert src.count(HOOK) == 1, 'não achei o gancho de carregamento no index.html'
    page = src.replace(HOOK, SEED)
    runner = ("<pre id=\"out\"></pre><script>setTimeout(function(){var R=[];"
              "function ok(n,c){R.push([n,!!c]);}"
              "try{var T=window.__T;" + scenario_js + "}catch(e){R.push(['ERRO: '+e.message,false]);}"
              "document.getElementById('out').textContent=JSON.stringify(R);},800);</script>")
    page = page[:page.rindex('</body>')] + runner + page[page.rindex('</body>'):]
    d = tempfile.mkdtemp(prefix='afterglow-test-')
    f = os.path.join(d, 't.html')
    open(f, 'w', encoding='utf-8').write(page)
    out = subprocess.run([chrome(), '--headless=new', '--no-sandbox', '--disable-gpu', '--virtual-time-budget=8000',
                          '--dump-dom', f], capture_output=True, text=True, timeout=120).stdout
    shutil.rmtree(d, ignore_errors=True)
    m = re.search(r'<pre id="out">(.*?)</pre>', out, re.S)
    if not m:
        return [['A página de teste não gerou resultado', False]]
    return json.loads(html.unescape(m.group(1)))

def main():
    src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    plano = open(os.path.join(ROOT, 'examples', 'plano-exemplo.json'), encoding='utf-8').read()
    cenario = """
var tx=document.getElementById('imp-t');
ok('caixa de importação existe',!!tx);
tx.value=%s;
document.querySelector('[data-a=import]').click();
var P=T.S.profile,d=(P.tp&&P.tp.days)||{};
ok('plano entrou pela caixa Importar uma cópia',Object.keys(d).length>20);
ok('meta de peso aplicada',P.goal===80);
ok('rotina em ciclo',P.routine.mode==='ciclo'&&P.anchor==='2027-03-01');
ok('01/03 é plantão e 02/03 é folga',T.typeOf('2027-03-01')==='plantao'&&T.typeOf('2027-03-02')==='folga');
ok('férias viram folga',T.typeOf('2027-03-11')==='folga'&&T.typeOf('2027-03-12')==='folga');
ok('primeiro dia do ciclo é Push',d['2027-03-01']&&d['2027-03-01'].mu&&d['2027-03-01'].mu.indexOf('pei')>-1);
var dom=d['2027-03-07'];
ok('domingo de plantão fica sem treino',dom&&dom.r&&/fim de semana/i.test(dom.n||''));
ok('dieta ganhou fase',P.dp&&P.dp.length===1&&P.dp[0].k==='def');
ok('suplemento entrou',P.sup&&P.sup.some(function(x){return x.c==='cre';}));
/* importar de novo não duplica */
var nSup=P.sup.length,nDp=P.dp.length;
tx.value=%s;document.querySelector('[data-a=import]').click();
ok('reimportar não duplica suplemento',T.S.profile.sup.length===nSup);
/* JSON inválido */
tx.value='{ isto não é json';document.querySelector('[data-a=import]').click();
ok('JSON inválido gera aviso',!!T.ui.impMsg||document.body.innerText.indexOf('não')>-1);
/* férias pela tela */
document.getElementById('fe-a').value='2027-05-03';document.getElementById('fe-b').value='2027-05-04';
document.querySelector('[data-a=feriasset]').click();
ok('férias pela tela marcam folga',T.typeOf('2027-05-03')==='folga'&&T.typeOf('2027-05-04')==='folga');
document.getElementById('fe-a').value='2027-05-03';document.getElementById('fe-b').value='2027-05-04';
document.querySelector('[data-a=feriasclr]').click();
ok('voltar à rotina restaura o ciclo',T.typeOf('2027-05-03')==='plantao'||T.typeOf('2027-05-04')==='plantao');
/* calendário do Treino */
location.hash='#treino';T.ui.tcm='2027-03';T.render();
ok('calendário aparece no Treino',document.body.innerHTML.indexOf('Calendário de treino')>-1);
ok('31 células no mês de março',document.querySelectorAll('[data-a=tcgo]').length===31);
ok('pontos de plantão no mês',document.querySelectorAll('.cd .pt').length>=5);
document.querySelector('[data-a=tcgo][data-d="2027-03-05"]').click();
ok('tocar no dia seleciona',T.ui.cur==='2027-03-05');
""" % (json.dumps(plano), json.dumps(plano))
    res = run_page(src, cenario)
    falhas = [n for n, c in res if not c]
    for n, c in res:
        print(('PASSOU  ' if c else 'FALHOU  ') + n)
    print('\n%d de %d testes passaram' % (len(res) - len(falhas), len(res)))
    sys.exit(1 if falhas else 0)

if __name__ == '__main__':
    main()
