#!/usr/bin/env python3
"""Testes do Afterglow no Chrome sem interface.
Monta uma página de teste a partir do index.html (pula o carregamento normal, cria um perfil de teste
e expõe funções internas em window.__T), roda os cenários e confere o resultado."""
import html, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
HOOK = 'load();render();initCloud();'
SEED = ("S.profile=normProfile(Object.assign({},P0,{setup:true,user:'T',char:'T',w:90,w0:90,age:30,h:178,level:'int',plan:'gen'}));"
        "window.__T={x:function(c){return eval(c);},S:S,ui:ui,render:render,dkey:dkey,typeOf:typeOf,doImportPlan:doImportPlan,workedOut:workedOut};"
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

CENARIO2 = r"""
var x=T.x,k=T.ui.cur;
function ids(){return Object.values(T.S.days[k].m).reduce(function(a,m){return a.concat(m.it.map(function(i){return i.k;}));},[]);}
/* restrições alimentares */
T.S.profile.diet=['vegano'];
ok('vegano evita frango, ovo, leite e mel',['frango','ovo','leite','mel'].every(function(f){return x("foodWarn(food('"+f+"'))");}));
ok('vegano aceita tofu e arroz',!x("foodWarn(food('tofu'))")&&!x("foodWarn(food('arroz'))"));
x('genMenu(ui.cur)');
ok('cardápio vegano só tem alimento permitido',ids().length>5&&ids().every(function(f){return !x("foodWarn(food('"+f+"'))");}));
T.S.profile.diet=[];T.S.profile.avoid='camarao, ovos';
ok('alergia vale sem acento e no plural',x("foodWarn(food('camarao'))")&&x("foodWarn(food('ovo'))")&&!x("foodWarn(food('arroz'))"));
T.S.profile.avoid='camarões';ok('camarões acha Camarão',x("foodWarn(food('camarao'))"));
T.S.profile.avoid='';
ok('busca de alimento sem acento',(x("findFood('feijao carioca cozido')")||{}).id==='feijao');
/* cópia de refeições */
T.S.days['2026-01-01']={m:{0:{d:true,it:[{n:'Pastel',kcal:300,p:5,c:30,f:15}]}}};
T.S.days['2026-01-02']={m:{1:{d:false,it:[{k:'arroz',g:100}]}}};
T.ui.cur='2026-01-02';location.hash='#refeicoes';T.render();
document.querySelector('[data-a=copyprev]').click();
var m=T.S.days['2026-01-02'].m;
ok('copiar mantém a refeição livre inteira',m[0].it[0].n==='Pastel'&&m[0].it[0].kcal===300);
ok('copiar não marca como comido',m[0].d===false);
ok('origem vazia não apaga refeição montada',m[1].it.length===1);
T.ui.cur=k;
/* ajuste de calorias na recomposição */
T.S.profile.obj='recomp';T.S.profile.def=400;T.S.profile.dp=[];x('pdApplyAdvice(-150)');
ok('ajuste sugerido vale na recomposição',T.S.profile.def===550);
/* última carga */
T.S.days['2026-01-03']={ws:{UA:{sets:{sup:[{kg:50,r:8,ok:true},{r:8,ok:true}]}}}};
T.S.days[k]={sid:'UA'};location.hash='#treino';T.render();
var tx0=document.getElementById('view').textContent;
ok('última carga sem NaN',tx0.indexOf('última vez: 50,0 kg × 8')>-1&&tx0.indexOf('NaN')<0);
/* programa salvo não some sem confirmação */
T.S.profile.plan='gen';T.S.profile.prog=x("cleanProg({sess:[{id:'P1',n:'Meu treino',k:'full',ex:[{id:'sup',s:3,lo:8,hi:12}]}]})");
T.S.days[k]={rest:false};T.render();
function mv(){document.querySelector('[data-a=txmv][data-d="1"]').click();}
mv();ok('programa salvo é mantido no primeiro toque',T.S.profile.prog.sess[0].n==='Meu treino'&&document.body.textContent.indexOf('Repita a ação')>-1);
mv();ok('repetir a ação confirma a troca',T.S.profile.plan==='prog'&&T.S.profile.prog.sess[0].n!=='Meu treino');
/* tela Treino simplificada: tudo continua lá e funciona */
T.S.profile.plan='gen';T.S.profile.prog=null;T.S.days[k]={rest:false};T.ui.xo={};T.ui.sec={};T.render();
var V=document.getElementById('view'),q=function(s){return V.querySelector(s);};
ok('nenhuma função do Treino sumiu',['mutog','mupre','plgo','txwu','txall','txtog','txwadd','txmv','txdel','txaxt','txadd','txaddc','done','pgedit','tcmonth','tcgo','actadd','rest','figt','set'].every(function(a){return q('[data-a='+a+']');})&&['sesssel','xsw','wsmin','txq','txg','txall','set'].every(function(a){return q('[data-f='+a+']');}));
var ab=function(){return [].map.call(V.querySelectorAll('.xcard.open [data-a=txtog]'),function(b){return b.dataset.e;});},e1=ab();
ok('só o primeiro exercício vem aberto',e1.length===1);
while(ab()[0]===e1[0]&&q('.xcard.open [data-a=set][aria-pressed=false]'))q('.xcard.open [data-a=set][aria-pressed=false]').click();
ok('terminar as séries abre o próximo exercício',ab().length===1&&ab()[0]!==e1[0]);
q('[data-a=txtog][data-e="'+e1[0]+'"]').click();T.render();
ok('exercício feito pode ser reaberto',ab().indexOf(e1[0])>-1);
q('summary[data-v=cal]').click();T.render();
ok('seção aberta continua aberta ao redesenhar',q('summary[data-v=cal]').parentNode.open);
q('[data-a=txwu]').click();ok('aquecimento do treino aparece',!!q('.wucard'));
q('[data-a=done]').click();ok('concluir sessão funciona',T.workedOut(k));
T.S.days[k]={rest:false};T.render();q('[data-a=rest][data-v="1"]').click();
ok('descanso mostra só o essencial',!q('.xcard')&&!!q('[data-a=rest][data-v="0"]'));
q('[data-a=rest][data-v="0"]').click();ok('treinar mesmo assim traz o treino de volta',!!q('.xcard'));
T.S.days[k]={sid:'',rest:false};T.render();ok('sem treino pronto, o seletor aparece direto',!!q('.focus [data-a=mutog]')&&q('summary[data-v=ativ]').parentNode.open);
q('[data-a=mutog][data-v=pei]').click();ok('marcar músculo monta o treino',V.querySelectorAll('.xcard').length>0);
/* tela Planejar simplificada */
T.S.days={};T.S.profile.tp={st:'nat',days:{}};T.ui.pl=null;T.ui.sec={};location.hash='#planejar';T.render();
var days=function(){return T.S.profile.tp.days;},nd=function(){return Object.keys(days()).length;},tap=function(s){var b=q(s);if(!b)throw new Error('sem '+s);b.click();T.render();};
ok('planejar vazio começa pelo passo a passo com prévia',!!q('.focus [data-a=plapply]')&&q('.plprev').children.length>0);
var seen={},col=function(){[].forEach.call(V.querySelectorAll('[data-a],[data-f]'),function(b){seen[b.dataset.a||b.dataset.f]=1;});};col();
var prev=q('.plprev').textContent;tap('[data-a=plsp][data-v=ppl6]');ok('trocar a divisão muda a prévia',q('.plprev').textContent!==prev);
tap('[data-a=plapply]');ok('montar cria 4 semanas',nd()===28);ok('depois de montar a semana vem primeiro',V.querySelectorAll('.focus .pld').length===7&&!q('.focus [data-a=plapply]'));
tap('.pld [data-a=plsel]');col();ok('dia abre para editar',!!q('.pld.open [data-a=plmu]'));
tap('[data-a=plvw][data-v=mes]');col();ok('mês continua disponível',!!q('.cal [data-a=plsel]')&&!!q('[data-a=plmonth]'));tap('[data-a=plvw][data-v=sem]');
ok('nenhuma função do Planejar sumiu',['plst','plwd','plsp','plapply','plclrall','pgopen','plmonth','plsel','plmu','plpre','plrest','plclr','plopen','plrep'].every(function(a){return seen[a];}));
var antes=JSON.stringify(days());tap('[data-a=plsp][data-v=fb2]');tap('[data-a=plapply]');ok('montar por cima pede confirmação',JSON.stringify(days())===antes&&!!q('[role=alert]'));
tap('[data-a=plapply]');ok('segundo toque troca o plano',JSON.stringify(days())!==antes);
tap('[data-a=plclrall]');ok('limpar pede confirmação',nd()===28);tap('[data-a=plvw][data-v=sem]');tap('[data-a=plclrall]');ok('outro toque no meio cancela a confirmação',nd()===28);
tap('[data-a=plclrall]');ok('limpar confirmado apaga',nd()===0);
/* dia de início */
var hj=T.x("dkey(new Date())"),mais=function(n){return T.x("dkey(addDays(new Date(),"+n+"))");},setF=function(f,v){var e=q('[data-f='+f+']');e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}));T.render();};
[0,1,2,3,4,5,6].forEach(function(d){var b=q('[data-a=plwd][data-v="'+d+'"]');if(b.getAttribute('aria-pressed')!=='true')tap('[data-a=plwd][data-v="'+d+'"]');});
setF('plini',mais(10));tap('[data-a=plapply]');
ok('plano começa no dia escolhido',!!days()[mais(10)].mu&&nd()===38);
ok('antes do início fica descanso',[0,1,5,9].every(function(n){return days()[mais(n)].r;}));
ok('a tela abre na semana do início',!!q('.pld [data-d="'+mais(10)+'"]'));
tap('[data-a=plini][data-d="'+hj+'"]');tap('[data-a=plapply]');tap('[data-a=plapply]');ok('começar hoje continua funcionando',!!days()[hj].mu);
var velho=JSON.stringify(days()[mais(2)]);setF('plini',mais(5));tap('[data-a=plapply]');tap('[data-a=plapply]');ok('treinos antes do início são mantidos por padrão',JSON.stringify(days()[mais(2)])===velho);
setF('plini',mais(5));setF('plantes','desc');tap('[data-a=plapply]');tap('[data-a=plapply]');ok('ou viram descanso se a pessoa pedir',!!days()[mais(2)].r&&!!days()[mais(5)].mu);
setF('plini','2020-01-01');ok('data passada vira hoje',q('[data-f=plini]').value===hj);
T.S.profile.tp={st:'nat',days:{}};T.ui.pl=null;T.render();
tap('[data-a=plweek][data-v="1"]');tap('.pld [data-a=plsel]');tap('[data-a=plmu][data-v=pei]');
ok('montar à mão não troca a tela de lugar',nd()===1&&!!q('.pld.open')&&!!q('.focus [data-a=plapply]'));
tap('[data-a=plrep]');ok('repetir a semana copia para as próximas',nd()===5);
T.S.profile.tp={st:'nat',days:{}};T.ui.pl=null;location.hash='#treino';T.render();
/* foco volta para o mesmo botão */
location.hash='#sistema';T.render();
var b=document.querySelector('[data-a=water][data-n="3"]');b.focus();b.click();
ok('foco continua no copo de água',document.activeElement.dataset.a==='water'&&document.activeElement.dataset.n==='3');
/* falha ao salvar aparece */
var so=Storage.prototype.setItem;Storage.prototype.setItem=function(){throw new Error('cheio');};x('persist()');
ok('falha ao salvar aparece no topo',/Não consegui salvar/.test(document.getElementById('sync').textContent));
Storage.prototype.setItem=so;x('persist();setSync(syncState)');
ok('aviso some quando volta a salvar',!/Não consegui/.test(document.getElementById('sync').textContent));
/* restaurar cópia no cadastro */
var bk=JSON.stringify({app:'ciclo',schema:3,profile:T.S.profile,days:{'2026-01-04':{kg:88},'2026-01-05':null,lixo:{kg:1}},foods:{}});
x('wipeAll()');var sx=x('S');
ok('cadastro oferece restaurar cópia',!!document.getElementById('imp-t'));
document.getElementById('imp-t').value=bk;document.querySelector('[data-a=import]').click();sx=x('S');
ok('restaura perfil e dias, ignorando entradas inválidas',sx.profile.setup&&Object.keys(sx.days).indexOf('2026-01-04')>-1&&!('2026-01-05' in sx.days)&&!('lixo' in sx.days));
"""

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
    res = run_page(src, cenario) + run_page(src, CENARIO2)
    falhas = [n for n, c in res if not c]
    for n, c in res:
        print(('PASSOU  ' if c else 'FALHOU  ') + n)
    print('\n%d de %d testes passaram' % (len(res) - len(falhas), len(res)))
    sys.exit(1 if falhas else 0)

if __name__ == '__main__':
    main()
