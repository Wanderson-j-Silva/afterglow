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
ok('nenhuma função do Treino sumiu',['mutog','mupre','plgo','txwu','txall','txtog','txwadd','txmv','txdel','txaxt','txadd','txaddc','done','pgedit','tcgo','tcweek','tcview','pgopen','actadd','rest','figt','set'].every(function(a){return q('[data-a='+a+']');})&&['sesssel','xsw','wsmin','txq','txg','txall','set'].every(function(a){return q('[data-f='+a+']');}));
var ab=function(){return [].map.call(V.querySelectorAll('.xcard.open [data-a=txtog]'),function(b){return b.dataset.e;});},e1=ab();
ok('só o primeiro exercício vem aberto',e1.length===1);
while(ab()[0]===e1[0]&&q('.xcard.open [data-a=set][aria-pressed=false]'))q('.xcard.open [data-a=set][aria-pressed=false]').click();
ok('terminar as séries abre o próximo exercício',ab().length===1&&ab()[0]!==e1[0]);
q('[data-a=txtog][data-e="'+e1[0]+'"]').click();T.render();
ok('exercício feito pode ser reaberto',ab().indexOf(e1[0])>-1);
q('summary[data-v=plano]').click();T.render();
ok('seção aberta continua aberta ao redesenhar',q('summary[data-v=plano]').parentNode.open);
q('[data-a=txwu]').click();ok('aquecimento do treino aparece',!!q('.wucard'));
q('[data-a=done]').click();ok('concluir sessão funciona',T.workedOut(k));
T.S.days[k]={rest:false};T.render();q('[data-a=rest][data-v="1"]').click();
ok('descanso mostra só o essencial',!q('.xcard')&&!!q('[data-a=rest][data-v="0"]'));
q('[data-a=rest][data-v="0"]').click();ok('treinar mesmo assim traz o treino de volta',!!q('.xcard'));
T.S.days[k]={sid:'',rest:false};T.render();ok('sem treino pronto, o seletor aparece direto',!!q('.focus [data-a=mutog]')&&q('summary[data-v=ativ]').parentNode.open);
q('[data-a=mutog][data-v=pei]').click();ok('marcar músculo monta o treino',V.querySelectorAll('.xcard').length>0);
/* planejar: perguntas dentro do próprio Treino */
var days=function(){return T.S.profile.tp.days;},nd=function(){return Object.keys(days()).length;},tap=function(s){var b=q(s);if(!b)throw new Error('sem '+s);b.click();T.render();};
var hj=T.x("dkey(new Date())"),mais=function(n){return T.x("dkey(addDays(new Date(),"+n+"))");},setF=function(f,v){var e=q('[data-f='+f+']');if(!e)throw new Error('sem campo '+f);e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}));T.render();};
var eff=function(k){return T.x("plEff('"+k+"')");},passo=function(){return q('#wzq').textContent;};
var zera=function(){T.S.days={};T.S.profile.tp={st:'nat',days:{}};T.ui.pl=null;T.ui.sec={};T.ui.wz=null;T.ui.calv='sem';T.ui.cur=hj;T.ui.xo={};T.S.profile.prog=null;T.S.profile.plan='gen';T.render();};
var todos=function(){[0,1,2,3,4,5,6].forEach(function(d){if(q('[data-a=wzwd][data-v="'+d+'"]').getAttribute('aria-pressed')!=='true')tap('[data-a=wzwd][data-v="'+d+'"]');});};
location.hash='#planejar';T.render();zera();
ok('endereço antigo #planejar abre o Treino',T.x('route()')==='treino');
ok('calendário da semana fica à vista no Treino',V.querySelectorAll('.trc [data-a=tcgo]').length===7);
tap('[data-a=plgo]');ok('planejar abre no próprio Treino',T.x('route()')==='treino'&&!!q('.wz')&&!q('.xcard'));
ok('primeira pergunta: dia, semana ou mês',['dia','sem1','mes1'].every(function(v){return q('[data-a=wzesc][data-v='+v+']');}));
/* um dia */
tap('[data-a=wzesc][data-v=dia]');tap('[data-a=wzini][data-v="'+mais(1)+'"]');ok('um dia pergunta o que treinar',/treinar amanhã/.test(passo()));
tap('[data-a=wzday][data-v="0"]');
ok('um toque monta o dia escolhido',nd()===1&&T.ui.cur===mais(1)&&V.querySelectorAll('.xcard').length>0&&!q('.wz'));
ok('o calendário mostra o treino do dia',q('[data-a=tcgo][data-d="'+mais(1)+'"] small').textContent==='Pei+Trí');
/* mudar o dia reflete no calendário */
q('[data-a=mutog][data-v=tri]').click();ok('mudar o treino do dia muda o calendário',q('[data-a=tcgo][data-d="'+mais(1)+'"] small').textContent==='Pei');
tap('[data-a=plgo]');tap('[data-a=wzesc][data-v=dia]');setF('wzini',mais(1));ok('data digitada igual a um atalho também tem botão para seguir',!!q('[data-a=wznext]'));tap('[data-a=wzini][data-v="'+mais(1)+'"]');tap('[data-a=wzmu][data-v=cos]');tap('[data-a=wzday][data-v=mu]');
ok('planejar vale mesmo em dia já mexido à mão',eff(mais(1)).mu.join()==='cos'&&!!q('.xcard'));
tap('[data-a=plgo]');tap('[data-a=wzesc][data-v=dia]');tap('[data-a=wzini][data-v="'+hj+'"]');tap('[data-a=wzday][data-v=sug]');ok('deixar o app escolher monta o treino',!!q('.xcard'));
/* semana e mês */
zera();tap('[data-a=plgo]');tap('[data-a=wzesc][data-v=sem1]');tap('[data-a=wzini][data-v="'+mais(1)+'"]');todos();tap('[data-a=wznext]');
ok('divisões em português, uma recomendada',/Superior e inferior/.test(q('.wz').textContent)&&V.querySelectorAll('.wzo .plrec').length===1&&V.querySelectorAll('[data-a=wzsp]').length===7);
tap('[data-a=wzsp][data-v=abcd]');ok('conferência mostra a semana antes de gravar',V.querySelectorAll('.plprev li').length===7&&nd()===0);
var L=[].map.call(V.querySelectorAll('.plprev li span'),function(x){return x.textContent;});
tap('[data-a=wzok]');ok('semana criada igual à conferência',L.every(function(t,i){return T.x("plText(plEff('"+mais(i+1)+"'))")===t;}));
ok('hoje vira descanso se começa amanhã',eff(hj).r===1&&nd()===8);
ok('abre no primeiro treino',T.ui.cur===mais(1)&&!!q('.xcard')&&!q('.wz'));
var antes=JSON.stringify(days());
tap('[data-a=plgo]');tap('[data-a=wzesc][data-v=mes1]');setF('wzini',mais(3));tap('[data-a=wznext]');todos();tap('[data-a=wznext]');tap('[data-a=wzsp][data-v=ul]');
ok('avisa quantos dias serão trocados, sem trocar ainda',/serão trocados/.test(q('.wz [role=alert]').textContent)&&JSON.stringify(days())===antes);
tap('[data-a=wzto][data-v=dias]');tap('[data-a=wznext]');ok('mudar uma resposta volta para a conferência',!!q('[data-a=wzok]'));
tap('[data-a=wzback]');tap('[data-a=wzback]');ok('voltar anda uma pergunta',/dias você treina/.test(passo()));tap('[data-a=wznext]');tap('[data-a=wzsp][data-v=ul]');
tap('[data-a=wzok]');ok('mês começa no dia escolhido e mantém o que vinha antes',eff(mais(1)).mu.join()==='pei,tri'&&eff(mais(3)).mu.length>=4&&nd()>=30);
/* dia com séries registradas não muda */
zera();T.S.days[mais(2)]={sid:'UA',rest:false,ws:{UA:{sets:{x:[{ok:1}]}}}};
tap('[data-a=plgo]');tap('[data-a=wzesc][data-v=sem2]');tap('[data-a=wzini][data-v="'+hj+'"]');todos();tap('[data-a=wznext]');tap('[data-a=wzsp][data-v=man]');
var o1=T.ui.wz.mo;tap('[data-a=wzmd][data-v=pei]');tap('[data-a=wznext]');tap('[data-a=wzok]');
ok('dia já treinado não muda',T.S.days[mais(2)].sid==='UA');
ok('montar do meu jeito: só o dia marcado tem treino',Object.keys(days()).every(function(k){return (T.x("pkey('"+k+"').getDay()")===o1)===!days()[k].r;}));
/* mês, repetir, limpar */
tap('[data-a=tcview][data-v=mes]');ok('mês abre no mesmo lugar',V.querySelectorAll('.trc [data-a=tcgo]').length>=28&&!!q('[data-a=tcmonth]'));
var d01=T.ui.cur.slice(0,8)+'01';tap('[data-a=tcgo][data-d="'+d01+'"]');ok('tocar num dia do mês abre esse dia',T.ui.cur===d01&&V.querySelectorAll('.trc [data-a=tcgo]').length===7);
zera();T.S.days[hj]={rest:false,sid:T.x("muId('"+hj+"')"),av:{n:'x',mu:['pei'],ex:[],v:0}};T.render();tap('[data-a=plrep]');
ok('repetir a semana copia também o que foi mudado à mão',eff(mais(7)).mu.join()==='pei'&&eff(mais(28)).mu.join()==='pei');
tap('[data-a=plrep]');ok('repetir por cima pede confirmação',!!q('[role=alert]'));
tap('[data-a=plclrall]');ok('limpar pede confirmação',nd()>=4);tap('[data-a=plclrall]');ok('limpar confirmado apaga',nd()===0&&!eff(mais(7)));
ok('recuperação e análise continuam lá',['plst','pgopen'].every(function(a){return q('[data-a='+a+']');})&&['plan','plrepx','como','plexp'].every(function(v){return q('summary[data-v='+v+']');}));
/* meu programa no calendário */
T.S.profile.prog=T.x("cleanProg(genProg(suggestSplit(S.profile),'equil',0,S.profile))");T.render();
tap('[data-a=plgo]');tap('[data-a=wzesc][data-v=sem1]');tap('[data-a=wzini][data-v="'+hj+'"]');todos();tap('[data-a=wznext]');tap('[data-a=wzsp][data-v=prog]');tap('[data-a=wzok]');
ok('meu programa entra com os exercícios da pessoa',T.S.days[hj].sid===T.S.profile.prog.sess[0].id&&V.querySelectorAll('.xcard').length===T.S.profile.prog.sess[0].ex.length);
/* plantão */
zera();T.S.profile.routine.mode='ciclo';T.S.profile.routine.cycle={len:2,work:1};T.S.profile.anchor=hj;
tap('[data-a=plgo]');tap('[data-a=wzesc][data-v=sem1]');tap('[data-a=wzini][data-v="'+hj+'"]');todos();q('[data-f=wzfolga]').click();T.render();tap('[data-a=wznext]');tap('[data-a=wzsp][data-v=ul]');tap('[data-a=wzok]');
ok('dá para não treinar em dia de plantão',eff(hj).r===1&&!eff(mais(1)).r&&eff(mais(2)).r===1);
zera();T.S.profile.routine.mode='semana';
/* Sistema: resumo que leva às telas */
T.S.profile.dp=[];location.hash='#sistema';T.render();
ok('Sistema mostra missões, semana e plano',V.querySelectorAll('.mgo').length>=5&&V.querySelectorAll('.trc [data-a=tcgo]').length===7&&V.querySelectorAll('.prow').length>=4);
T.S.days[hj]={};T.render();q('[data-a=stwater]').click();ok('somar água direto na missão',T.S.days[hj].w===250);
T.S.profile.obj='perder';T.S.profile.def=500;T.S.profile.goal=T.S.profile.w-1;ok('previsão da meta segue o déficit',T.x('goalDays(S.profile.w)')===16);
T.S.profile.dp=[{a:hj,b:mais(9),k:'man',v:0}];ok('previsão conta a pausa da dieta',T.x('goalDays(S.profile.w)')===26);
/* Cuidados */
ok('perfil antigo com a caixinha vira condição',T.x("normProfile({sv:SV,care:true}).cu.h.join()")==='out');
ok('ids da tabela de regiões existem',T.x("Object.keys(CU_M).every(function(i){return EXD[i];})"));
location.hash='#ajustes';T.render();q('[data-a=cua][data-v=ob]').click();
ok('região com dor sai dos treinos montados',T.x("(function(){var a={mu:['pei','omb','tri'],ex:[],v:0};muBuild(a,S.profile);return a.ex.length>3&&a.ex.every(function(e){return !cuHit(e.id).length;});})()"));
ok('só região com dor não limita a dieta',T.S.profile.care===false&&!q('[data-a=cucap]'));
T.S.days[mais(1)]={sid:T.x("muId('"+mais(1)+"')"),rest:false,av:{n:'x',mu:['omb'],ex:[{id:'des',s:3,lo:6,hi:10,u:'rep',man:1}],v:0}};T.ui.cur=mais(1);location.hash='#treino';T.render();
ok('exercício da pessoa fica, com aviso',!!q('.xcard [data-e=des]')&&/Exige ombro/.test(V.textContent));T.ui.cur=hj;
location.hash='#ajustes';T.S.profile.dp=[{a:mais(-5),b:mais(9),k:'def',v:500}];T.render();q('[data-a=cuh][data-v=car]').click();q('[data-a=cucap]').click();
ok('baixar o déficit vale de hoje em diante',T.S.profile.def===300&&T.S.profile.dp.length===2&&T.S.profile.dp[0].v===500&&T.S.profile.dp[0].b===mais(-1)&&T.S.profile.dp[1].v===300&&T.S.profile.dp[1].a===hj);
q('[data-a=cuh][data-v=car]').click();q('[data-a=cua][data-v=ob]').click();ok('desmarcar limpa tudo',T.S.profile.care===false&&!T.S.profile.cu.a.length);T.S.profile.dp=[];
location.hash='#treino';zera();
/* barra e halteres separados, com dica do que anotar */
ok('nenhum exercício mistura barra e halteres',T.x("Object.keys(EXD).every(function(i){return !/barra.*halter|halter.*barra/i.test(EXD[i].n);})"));
ok('todo exercício com carga diz o que anotar',T.x("Object.keys(KG_M).every(function(i){return EXD[i];})&&Object.keys(EXD).every(function(i){var e=EXD[i];return KG_M[i]||e.hid||e.bw||e.u==='s'||i==='barra'||i==='abdsu'||!/halter|com barra|máquina|polia|smith|leg press|cadeira|elástico/i.test(e.n);})"));
ok('dica combina com o equipamento do nome',T.x("Object.keys(EXD).every(function(i){var n=EXD[i].n,k=KG_M[i];return (!/com barra/i.test(n)||k==='b')&&(!/com halteres/i.test(n)||k==='h');})"));
ok('todo exercício tem músculo e figura válidos',T.x("Object.keys(EXD).every(function(i){return EXD[i].hid||(EXM[i]&&(!figKey(i)||FT[figKey(i)]));})"));
ok('na academia o app segue sugerindo os mesmos; em casa, halteres',T.x("(function(){var g=normProfile({sv:SV,equip:'gym',level:'int',sessMin:60}),h=normProfile({sv:SV,equip:'home',level:'int',sessMin:60}),a={mu:['cos','bic'],ex:[],v:0},b={mu:['cos','bic'],ex:[],v:0};muBuild(a,g);muBuild(b,h);var A=a.ex.map(function(e){return e.id;}),B=b.ex.map(function(e){return e.id;});return A.indexOf('rco')>-1&&A.indexOf('ros')>-1&&A.indexOf('rcod')<0&&B.indexOf('rcod')>-1&&B.indexOf('rosd')>-1&&B.indexOf('rco')<0;})()"));
T.S.days[hj]={sid:'UA',rest:false};T.ui.cur=hj;T.render();ok('dica aparece no treino',/barra \+ anilhas/.test(q('#kgt-sup').textContent));zera();
/* adicionar e tirar séries */
[['treino pronto',{sid:'UA',rest:false}],['por músculos',{sid:T.x("muId('"+hj+"')"),rest:false,av:{n:'x',mu:['pei'],ex:[{id:'sup',s:3,lo:6,hi:10,u:'rep',man:1}],v:0}}]].forEach(function(c){
  T.S.days={};T.S.days[hj]=c[1];T.ui.cur=hj;T.ui.xo={sup:true};T.render();
  var ns=function(){return V.querySelectorAll('[data-a=set][data-e=sup]').length;},bt=function(v){q('[data-a=setn][data-e=sup][data-v="'+v+'"]').click();},n0=ns(),sd=function(){return T.S.days[hj].ws[T.S.days[hj].sid].sets.sup;};
  bt(1);bt(1);ok(c[0]+': adicionar séries',ns()===n0+2);T.render();ok(c[0]+': continua ao redesenhar',ns()===n0+2);
  q('[data-f=set][data-e=sup][data-i="'+n0+'"][data-k=kg]').value='60';q('[data-f=set][data-e=sup][data-i="'+n0+'"][data-k=kg]').dispatchEvent(new Event('change',{bubbles:true}));
  q('[data-a=set][data-e=sup][data-i="'+(n0+1)+'"]').click();ok(c[0]+': série a mais repete a carga da anterior',sd()[n0+1].ok&&sd()[n0+1].kg===60);
  bt(-1);ok(c[0]+': série feita pede confirmação',ns()===n0+2&&!!q('.xcard [role=alert]'));bt(-1);ok(c[0]+': segundo toque tira',ns()===n0+1&&sd().length===n0+1);
  bt(-1);bt(-1);ok(c[0]+': dá para ficar abaixo do plano',ns()===n0-1);for(var z=0;z<9;z++){var bb=q('[data-a=setn][data-e=sup][data-v="-1"]');if(!bb.disabled)bb.click();}ok(c[0]+': mínimo de uma série',ns()===1);
});zera();
/* medidas com a fita */
(function(){
T.S.days={};T.ui.medK='';var ant=mais(-28),sv=T.x('medSave');
ok('medidas: recusa data futura, vazio e valor absurdo',!!sv(mais(1),{cm:90})&&!!sv(ant,{cm:''})&&!!sv(ant,{bd:400})&&!T.S.days[ant]);
ok('medidas: salva só o que foi preenchido',sv(ant,{cm:'100',bd:'38',qd:''})===''&&T.S.days[ant].cm===100&&T.S.days[ant].md.bd===38&&!('qd' in T.S.days[ant].md));
location.hash='#evolucao';T.render();q('#md-cm').value='97.5';q('#md-bd').value='38.6';q('[data-a=medsave]').click();
ok('medidas: formulário salva em hoje',T.S.days[hj].cm===97.5&&T.S.days[hj].md.bd===38.6);
var tx=q('#s-med .bio').textContent;ok('medidas: mostra a mudança desde a primeira',tx.indexOf('−2,5')>-1&&tx.indexOf('+0,6')>-1);
var i=q('#md-d');i.value=ant;i.dispatchEvent(new Event('change',{bubbles:true}));T.render();/* no evento de mudança a tela redesenha logo depois */ok('medidas: outra data mostra o que foi anotado',q('#md-cm').value==='100');
T.S.days={};T.ui.medK='';T.ui.medF=false;T.render();
})();
/* bioimpedância */
(function(){
var PP=T.S.profile,g0={w:PP.w,bf:PP.bf,bia:PP.bia,prmin:PP.prmin,prot:PP.prot,water:PP.water};T.S.days={};T.ui.bioK='';var a=mais(-28),sv=function(k,kg,o){return T.x('bioSave')(k,kg,o);};
ok('bio: recusa data futura, peso vazio e valor absurdo',!!sv(mais(1),90,{bf:20})&&!!sv(a,'',{bf:20})&&!!sv(a,90,{bf:20,wt:900})&&!!sv(a,90,{})&&!T.S.days[a]);
ok('bio: salva e atualiza o perfil',sv(a,90,{bf:20,tmb:1800,sm:35})===''&&PP.w===90&&PP.bf===20&&PP.bia===1800);
location.hash='#evolucao';T.render();['d','kg','bf','sm'].forEach(function(i,n){q('#bi-'+i).value=[hj,'88','18','35.5'][n];});q('[data-a=biosave]').click();
ok('bio: formulário salva o exame de hoje',T.S.days[hj].bio.bf===18&&T.S.days[hj].kg===88&&PP.bf===18);
ok('bio: mostra a diferença entre exames',q('#s-bio .res').textContent.indexOf('−2,2')>-1&&q('#s-bio .bio').textContent.indexOf('+0,5')>-1);
sv(mais(-60),95,{bf:25});ok('bio: exame antigo não muda o perfil',PP.w===88&&PP.bf===18);
T.render();q('[data-a=biodel]').click();ok('bio: apagar pede confirmação',!!T.S.days[hj].bio);q('[data-a=biodel]').click();ok('bio: apagar mantém o peso',!T.S.days[hj].bio&&T.S.days[hj].kg===88);
T.doImportPlan(JSON.stringify({app:'afterglow-plano',v:1,exames:[{data:hj,kg:87,bf:17,vf:9}]}));ok('bio: importa exame por arquivo',T.S.days[hj].bio.vf===9&&PP.w===87);
T.S.days={};T.S.days[hj]={m:{0:{d:true,it:[{k:'ovo',g:50}]}}};var ont=mais(-1);
T.doImportPlan(JSON.stringify({app:'afterglow-plano',v:1,treino:[{inicio:ont,ate:hj,ciclo:[{mu:['pei','tri'],n:'A'}]}],cardapio:[{data:hj,r:[[['pao',50]],[['banana',80],['naoexiste',10]]]}]}));
ok('plano: cardápio entra sem mexer no que já foi comido',T.S.days[hj].m[0].it[0].k==='ovo'&&T.S.days[hj].m[1].it.length===1&&!T.S.days[hj].m[1].d);
ok('plano: dia de ontem já vem com o treino montado',T.S.days[ont]&&T.S.days[ont].av&&T.S.days[ont].av.ex.length>1);
var mn0=PP.mealNames,av0=PP.avoid;PP.mealNames=['A','B','C'];
T.doImportPlan(JSON.stringify({app:'afterglow-plano',v:1,refeicoes:['Um','Dois','Três','Quatro'],evitar:'jiló',medidas:[{data:ont,cm:99,bd:37}],cardapio:[{data:ont,r:[[],[],[],[['ovo',100]]]}]}));
ok('plano: refeições, evitar e medidas entram, e a última refeição não se perde',PP.mealNames.length===4&&PP.avoid==='jiló'&&T.S.days[ont].cm===99&&T.S.days[ont].md.bd===37&&T.S.days[ont].m[3].it[0].g===100);
PP.mealNames=mn0;PP.avoid=av0;PP.tp={st:'nat',days:{}};Object.assign(PP,g0);T.S.days={};T.ui.bioK='';T.render();
})();
/* banco de alimentos */
(function(){
var F=T.x('F0'),GN=T.x('FGN'),GG=T.x('FG'),nz=T.x('txNorm'),ids={},nms={},rep=[],ruim=[],sg=[];
F.forEach(function(r){var n=nz(r[1]);if(ids[r[0]]||nms[n])rep.push(r[1]);ids[r[0]]=nms[n]=1;if(!(r[2]>=0&&r[2]<=900&&r[3]>=0&&r[4]>=0&&r[5]>=0&&r[3]+r[4]+r[5]<=101&&r[6]>=0)||(r[6]>0)!==!!r[7])ruim.push(r[1]);if(!GN.some(function(g){return g[0]===GG[r[0]];}))sg.push(r[1]);});
ok('alimentos: lista grande ('+F.length+')',F.length>750);
ok('alimentos: sem repetição: '+rep,!rep.length);ok('alimentos: valores e unidades válidos: '+ruim,!ruim.length);ok('alimentos: todos têm categoria: '+sg,!sg.length);
ok('alimentos: todos os antigos continuam',['arroz','feijao','frango','whey','pizza','maltodex'].every(function(i){return T.x('food')(i);}));
location.hash='#refeicoes';T.ui.cur=hj;T.ui.fq='frango grelhado';T.render();ok('alimentos: quem começa com a busca vem primeiro',q('#flist .frow b').textContent==='Frango grelhado (peito)');
T.ui.fq='';T.render();var sc=q('[data-f=fcat]');sc.value='f';sc.dispatchEvent(new Event('change',{bubbles:true}));ok('alimentos: filtro por categoria',V.querySelectorAll('#flist .frow').length===40&&q('#flist').textContent.indexOf('Abacate')>-1&&q('#flist').textContent.indexOf('Arroz')<0);
q('[data-a=fmore]').click();ok('alimentos: mostrar mais',V.querySelectorAll('#flist .frow').length>40);
T.ui.fg='';T.ui.fmax=0;T.ui.open={0:true};T.S.days={};T.render();q('#af-0').value='Coxinha de frango';q('#ag-0').value='100';q('[data-a=madd][data-i="0"]').click();ok('alimentos: alimento novo entra na refeição',T.x("totals")&&Math.round(T.x("sumItems(mealItems('"+hj+"',0))").k)>=283);
T.S.foods.custom.zz={n:'Coxinha de frango',k:1,p:0,c:0,f:0,u:0,un:''};ok('alimentos: o criado pela pessoa vale mais que o da lista',T.x('findFood')('coxinha de frango').id==='zz');delete T.S.foods.custom.zz;
T.S.days={};T.ui.open={};
/* busca inteligente na refeição */
T.ui.open={0:true};T.render();var dig=function(s){var e=q('#af-0');e.value=s;e.dispatchEvent(new Event('input',{bubbles:true}));return [].map.call(V.querySelectorAll('#as-0 .sug b'),function(x){return x.textContent;});};
ok('busca: duas letras já trazem opções',dig('ar').length>3&&dig('arr')[0]==='Arroz branco cozido'&&dig('feij')[0]==='Feijão carioca cozido');
ok('busca: fora de ordem e sem acento',dig('grelhado fran')[0]==='Frango grelhado (peito)'&&dig('pao fran')[0]==='Pão francês');
ok('busca: apelido regional',dig('aipim').some(function(x){return /Mandioca cozida/.test(x);})&&dig('coca').some(function(x){return /cola/.test(x);}));
ok('busca: erro de digitação',dig('fraango')[0].indexOf('Frango')===0&&dig('bananna')[0].indexOf('Banana')===0);
ok('busca: plural',dig('ovos')[0].indexOf('Ovo')===0);ok('busca: nada encontrado avisa',!dig('xyzw').length&&q('#as-0').textContent.indexOf('Não achei')===0);
dig('pao fran');q('#as-0 .sug').click();ok('busca: tocar escolhe o alimento',q('#af-0').value==='Pão francês'&&q('#as-0').textContent.indexOf('1 un = 50 g')>-1);
q('#au-0').value='2';q('[data-a=madd][data-i="0"]').click();var itz=T.x("mealItems('"+hj+"',0)");ok('busca: adiciona por unidade',itz[itz.length-1].k==='pao'&&itz[itz.length-1].g===100);
q('#af-0').value='queij';q('[data-a=madd][data-i="0"]').click();ok('busca: sem escolher, mantém o texto e mostra opções',q('#af-0').value==='queij'&&V.querySelectorAll('#as-0 .sug').length>3);
T.S.days={};T.ui.open={};T.render();
})();
/* foto do prato */
T.S.days={};T.ui.cur=hj;location.hash='#refeicoes';T.ui.open={0:true};T.ui.fo=null;T.render();
ok('foto: no site sem chave, pede para ativar e mantém copiar e colar',!!q('#s-foto [data-a=iaon]')&&!!q('#s-foto [data-a=focopy]')&&!q('[data-a=focam]'));
q('#ia-k').value='curta';q('[data-a=iaon]').click();ok('foto: chave curta avisa',q('#ia-m').textContent.indexOf('Cole a chave')===0);
localStorage.setItem('ciclo1236.ia','chave-de-teste-000000000');T.render();ok('foto: com chave, mostra abrir câmera e galeria',!!q('[data-a=focam]')&&!!q('[data-a=fopick]')&&!q('[data-a=iaon]'));
ok('foto: a chave não entra nos dados do app',JSON.stringify(T.S).indexOf('chave-de-teste')<0);q('[data-a=iaoff]').click();ok('foto: dá para desativar',!localStorage.getItem('ciclo1236.ia')&&!!q('[data-a=iaon]'));
q('#fo-t').value='não sei';q('[data-a=fopaste]').click();ok('foto: resposta ruim avisa',q('#fo-m').textContent.indexOf('Não reconheci')===0&&!T.ui.fo);
q('#fo-t').value='Claro! {\u201citens\u201d:[{"n":"Feijão","g":100,"kcal":76,"p":5,"c":14,"f":1}],"conf":"alta","obs":""} Bom apetite';q('[data-a=fopaste]').click();
ok('foto: resposta colada vira estimativa',T.ui.fo.its.length===1&&q('.foto .big').textContent.indexOf('76')>-1);
var fm=q('[data-f=fomeal]');fm.value='1';fm.dispatchEvent(new Event('change',{bubbles:true}));T.render();q('[data-a=fosave]').click();ok('foto: vai para a refeição escolhida',T.S.days[hj].m[1].it.some(function(x){return x.n==='Feijão (100 g)';}));T.S.days={};T.ui.foI=null;
T.x('SM={json:function(){}}');T.render();ok('foto: com o Claude, o botão aparece',!!q('[data-a=fopick]')&&q('[data-f=fofile]').accept==='image/*');
T.ui.fo={k:hj,i:0,st:'load',hint:'',its:[]};T.x("foDone({itens:[{n:'<img src=x onerror=1>',g:100,kcal:200,p:10,c:20,f:5},{n:'Arroz',g:'150',p:4,c:42,f:0},{n:'ruim',g:-5,kcal:9},null,{n:'sem peso',kcal:90}],conf:'zzz',obs:'<b>x</b>'})");T.render();
ok('foto: itens inválidos saem e kcal faltando é calculada',T.ui.fo.its.length===2&&T.ui.fo.its[1].kcal===184);
ok('foto: texto da resposta não vira HTML',!q('.foto img')&&!q('.foto .note b b')&&q('.foto .it .in').textContent.indexOf('<img')===0);
var fg=q('[data-f=fog][data-j="0"]');fg.value='200';fg.dispatchEvent(new Event('change',{bubbles:true}));T.render();
ok('foto: mudar os gramas recalcula',q('.foto .fk').textContent.indexOf('400 kcal')===0&&q('.foto .big').textContent.indexOf('584')>-1);
T.S.days[hj]={m:{0:{d:false,it:[{n:'antigo',kcal:1,p:0,c:0,f:0}]}}};T.render();q('[data-a=fosave][data-v=add]').click();
ok('foto: somar mantém os itens',T.S.days[hj].m[0].it.length===3&&!T.ui.fo&&T.S.days[hj].m[0].it[1].kcal===400);
T.ui.fo={k:hj,i:0,st:'load',hint:'',its:[]};T.x("foDone({itens:[{n:'Ovo',g:50,kcal:78,p:6,c:1,f:5}]})");T.render();q('[data-a=fosave][data-v=rep]').click();
ok('foto: usar no lugar troca os itens e não marca como comida',T.S.days[hj].m[0].it.length===1&&T.S.days[hj].m[0].it[0].n==='Ovo (50 g)'&&!T.S.days[hj].m[0].d);
T.ui.fo={k:hj,i:0,st:'load',hint:'',its:[]};T.x("foDone({itens:[]})");T.render();ok('foto: sem comida avisa',!!q('.foto [role=alert]'));
T.ui.fo=null;T.ui.open={};T.x('SM=null');location.hash='#treino';zera();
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
/* botão Importar plano */
T.S.profile.tp={st:'nat',days:{}};T.S.profile.goal=70;document.getElementById('pli-t').value=%s;document.querySelector('[data-a=plimport]').click();
ok('botão Importar plano aplica o plano',Object.keys(T.S.profile.tp.days).length>20&&T.S.profile.goal===80);
d=T.S.profile.tp.days;tx=document.getElementById('imp-t');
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
location.hash='#treino';T.ui.calv='mes';T.ui.tcm='2027-03';T.render();
ok('calendário aparece no Treino',!!document.querySelector('.trc .cal'));
ok('31 células no mês de março',document.querySelectorAll('[data-a=tcgo]').length===31);
ok('pontos de plantão no mês',document.querySelectorAll('.cd .pt').length>=5);
document.querySelector('[data-a=tcgo][data-d="2027-03-05"]').click();
ok('tocar no dia seleciona',T.ui.cur==='2027-03-05');
""" % (json.dumps(plano), json.dumps(plano), json.dumps(plano))
    res = run_page(src, cenario) + run_page(src, CENARIO2)
    falhas = [n for n, c in res if not c]
    for n, c in res:
        print(('PASSOU  ' if c else 'FALHOU  ') + n)
    print('\n%d de %d testes passaram' % (len(res) - len(falhas), len(res)))
    sys.exit(1 if falhas else 0)

if __name__ == '__main__':
    main()
