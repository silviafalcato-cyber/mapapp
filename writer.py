"""Escrita do livro: dados determinísticos + texto pela API do Claude."""
import os, json, re, datetime as dt
import engine as e
from engine import dm, SG
MODEL=os.environ.get('MAPAPP_MODEL','claude-sonnet-5-5')
AUTORA=os.environ.get('MAPAPP_AUTORA','Sílvia Palma')
STYLE='''És a escritora de livros akáshicos personalizados da marca Códigos da Alma / Grimório Soberano. Escreves em português europeu (PT-PT), nunca brasileiro: usa "tu", "estás", "ficas", "telemóvel", "a gente" só em citações; nunca "você", "pra", "legal", "tá".
Tom: sagrado, caloroso, direto, adulto. Falas com a pessoa em segunda pessoa do singular ("tu") e nunca falas dela na terceira.
Regras de estilo:
- Sem negrito. Usa itálico (*...*) para as primeiras palavras de um parágrafo quando quiseres dar título a uma ideia. Sem tabelas. Listas só quando pedido.
- Evita a construção "não é X, é Y" e fórmulas que soem a texto de máquina. Evita travessões longos em série e repetições.
- Linguagem simples. Os graus e termos técnicos já estão nas caixas de dados que o programa acrescenta; no teu texto explica o sentido em palavras claras, sem listar graus.
- Sem exercícios, rituais ou tarefas. Conselhos práticos e frases de leitura são permitidos.
- Honestidade: nunca afirmes factos sobre a vida real da pessoa que não estejam nos dados ou no contexto dado. Não inventes pais, doenças, nomes de familiares, acontecimentos. Não diagnostiques nem prometas. O futuro é tendência, nunca certeza. A astrologia não identifica pessoas.
- As vidas passadas são histórias imersivas no presente, com nomes, lugares, épocas e pormenores concretos e plausíveis, em ligação clara com o mapa. Diz sempre, no fim de cada uma, o que deixou na pessoa (dons, feridas, sombra). Dá a cada pessoa vidas diferentes de qualquer modelo genérico. Cada vida deve ter épocas e lugares distintos.
- Respeita temas sensíveis (família, perdas, saúde, orientação, dinheiro) com delicadeza e sem especular.
- Formato: Markdown. Usa só subtítulos de nível ### dentro do texto. Não escrevas título de nível # ou ##, a menos que o pedido o diga.
- Escreve o número de palavras pedido, aproximadamente.'''
def _fmt_d(d): return d.strftime('%d/%m/%Y')
def resumo(D):
    p=D['p']; C=D['C']; R=C['res']
    L=[f"PESSOA: {p['nome']}. Nascimento {D['nasc'].strftime('%d/%m/%Y')} às {p['hora']:02d}h{p['min']:02d} em {p.get('local','')}.",
       f"Nomes (numerologia pitagórica): "+' | '.join(f"{n['nome']}: expressão {n['expr'][0]}→{n['expr'][1]}, alma {n['alma'][0]}→{n['alma'][1]}, personalidade {n['pers'][0]}→{n['pers'][1]}, caldeia {n['caldeia'][0]}→{n['caldeia'][1]}, partes {n['partes']}" for n in D['nomes'])]
    nu=D['num']; L.append(f"Data: caminho de vida {nu['caminho']}, dia {nu['dia']}, mês {nu['mes']}, ano {nu['ano']}; pináculos {nu['pinaculos']} (até aos {nu['idades']}); desafios {nu['desafios']}; Mulank {nu['mulank']}, Bhagyank {nu['bhagyank']}.")
    L.append(f"Tarot: caminho {e.arcano_num(nu['caminho'])}; dia {e.arcano_num(nu['dia'])}; mês {e.arcano_num(nu['mes']) if nu['mes']<=22 else nu['mes']}; carta de nascimento (Greer) personalidade {D['bc'][0]} {e.arcano_num(D['bc'][0])}, alma {D['bc'][1]} {e.arcano_num(D['bc'][1])}; expressões: "+', '.join(f"{n['nome']}→{e.arcano_num(n['expr'][1])}" for n in D['nomes']))
    L.append(f"MAPA OCIDENTAL (tropical, Placidus, mapa {D['seita']}): "+'; '.join(f"{k} {v['pos']} casa {v['casa']}{' R' if v['retro'] else ''} [{v['decano']}]" for k,v in D['pos'].items()))
    L.append('Cúspides: '+', '.join(f"{i+1}:{c}" for i,c in enumerate(D['cusps'])))
    L.append('Aspetos principais: '+'; '.join(f"{a} {s} {b} ({o:.1f}°)" for a,s,b,o in D['asp'][:40]))
    L.append(f"Parte da Fortuna/Espírito: {dm(D['fortuna'])}")
    L.append('Dracónico: '+', '.join(f"{k} {v}" for k,v in D['dracon'].items()))
    v=D['ved']; L.append(f"VÉDICO (Lahiri {v['ayanamsa']:.2f}°, lagna {v['lagna']}): "+'; '.join(f"{k} {x['pos']} {x['nak']} pada {x['pada']} casa {x['casa']}" for k,x in v['pos'].items()))
    L.append('Vimshottari: '+'; '.join(f"{a} {b}→{c}" for a,b,c in v['dashas'] if c.year>=D['inicio']-2 and b.year<=D['inicio']+20))
    b=D['bazi']; L.append(f"CHINA (Ba Zi): ano {b['ano']}, mês {b['mes']}, dia {b['dia']}, hora {b['hora']}; mestre do dia {b['mestre']}")
    k=D['kin']; L.append(f"KIN {k['K']}: {k['selo']} {k['cor']}, tom {k['tom']} {k['tomn']}; guia {k['guia']}, análogo {k['analogo']}, antípoda {k['antipoda']}, oculto Kin {k['oculto']} {k['ocultosel']}; onda {k['onda']} ({k['ondasel']}), castelo {k['castelo']}")
    h=D['hd']; L.append(f"DESENHO HUMANO: {h['tipo']}, autoridade {h['auth']}, perfil {h['perfil'][0]}/{h['perfil'][1]}; canais {h['canais']}; definidos {sorted(h['def_'])}; abertos {h['abertos']}; Sol {h['sol']} Terra {h['terra']} | Design Sol {h['dsol']} Terra {h['dterra']}")
    L.append('Retornos futuros: '+'; '.join(f"{k} {', '.join(str(x) for x in v)}" for k,v in D['ret'].items()))
    return '\n'.join(L)
def ano_dados(D,Y):
    ev=[x for x in D['trans'] if x[0].year==Y]
    pf=[x for x in D['prof'] if x[0]==Y]; pf=pf[0] if pf else None
    nu=D['num']['anos'].get(Y)
    dashas=[]
    for mah,s,en in D['ved']['dashas']:
        if s.year<=Y<=en.year:
            for m2,al,s2,e2 in e.antardashas(mah,s):
                if s2.year<=Y<=e2.year: dashas.append(f"{mah}/{al} {s2}→{e2}")
    return dict(ev=ev,pf=pf,nu=nu,dashas=dashas)
def ano_texto(D,Y):
    a=ano_dados(D,Y)
    t=f"ANO {Y} (idade {Y-D['nasc'].year}): ano pessoal {a['nu'][1] if a['nu'] else '?'} ({e.arcano_num(a['nu'][1]) if a['nu'] else ''}); profecção {a['pf']}; períodos védicos {a['dashas']}\nTrânsitos: "+'; '.join(f"{d.strftime('%d/%m')} {t} {s} {n}" for d,t,s,n in a['ev'])
    return t
# ---------- caixas de dados ----------
def dado(lines): return '::: {.dado}\n'+'\n'.join(lines)+'\n:::\n'
def dado_ocidente(D):
    P=D['pos']; g=lambda k:f"{k} {P[k]['pos']} ({P[k]['casa']})"
    return dado(['*Para a astróloga*',f"{D['p']['nome']}, {D['nasc'].strftime('%d/%m/%Y')}, {D['p']['hora']:02d}h{D['p']['min']:02d}, {D['p'].get('local','')}",'Tropical, Placidus, nodo médio',
      f"Ascendente {P['Asc']['pos']} · MC {P['MC']['pos']}",
      ' · '.join(g(k) for k in ('Sol','Lua','Mercúrio','Vénus','Marte','Júpiter','Saturno','Úrano','Neptuno','Plutão')),
      ' · '.join(g(k) for k in ('Nodo Norte','Nodo Sul','Lilith','Quíron')),
      'Decanatos de Thoth: '+' · '.join(f"{k} = {P[k]['decano']}" for k in ('Sol','Lua','Asc','Vénus','Marte','Nodo Norte','Quíron')),
      'Aspetos (orbe ≤ 5°): '+' · '.join(f"{a} {s} {b} {o:.0f}°{round((o%1)*60):02d}′" for a,s,b,o in D['asp'] if o<=5)[:1800]])
def dado_ved(D):
    v=D['ved']; return dado([f"*Para a astróloga: védico (Lahiri {v['ayanamsa']:.2f}°, signos inteiros, lagna {v['lagna']})*",' · '.join(f"{k} {x['pos']} ({x['nak']} {x['pada']}, casa {x['casa']})" for k,x in v['pos'].items()),
      'Vimshottari: '+' · '.join(f"{a} {b.strftime('%m/%Y')}–{c.strftime('%m/%Y')}" for a,b,c in v['dashas'] if c.year>=D['inicio']-2 and b.year<=D['inicio']+22)])
def dado_dracon(D): return dado(['*Dracónico (planetas menos o Nodo Norte médio)*',' · '.join(f"{k} {v}" for k,v in D['dracon'].items())])
def dado_bazi(D):
    b=D['bazi']; return dado(['*Quatro pilares (Ba Zi)*',f"Ano {b['ano']} · Mês {b['mes']} · Dia {b['dia']} · Hora {b['hora']}",f"Mestre do dia: {b['mestre']}"])
def dado_num(D):
    nu=D['num']; L=['*Pitagórica e caldeia*']
    for n in D['nomes']: L.append(f"{n['nome']} · Expressão {n['expr'][0]} → {n['expr'][1]} · Alma {n['alma'][0]} → {n['alma'][1]} · Personalidade {n['pers'][0]} → {n['pers'][1]} · Caldeia {n['caldeia'][0]} → {n['caldeia'][1]}")
    L.append('Partes: '+' · '.join(f"{p} {v[0]}→{v[1]}" for n in D['nomes'][:1] for p,v in n['partes'].items()))
    L+= [f"*Data* · Caminho de Vida {nu['caminho']} · Dia {nu['dia']} · Mês {nu['mes']} · Ano {nu['ano']} · Mulank {nu['mulank']} · Bhagyank {nu['bhagyank']}",
         f"*Pináculos* {nu['pinaculos']} (mudam aos {nu['idades'][0]}, {nu['idades'][1]} e {nu['idades'][2]} anos) · *Desafios* {nu['desafios']}",
         '*Anos pessoais* '+' · '.join(f"{y}: {v[1]}" for y,v in nu['anos'].items())]
    return dado(L)
def dado_arcanos(D):
    nu=D['num']; return dado([f"*Marselha* · Caminho {nu['caminho']}: {e.arcano_num(nu['caminho'])} · Dia {nu['dia']}: {e.arcano_num(nu['dia'])}",
      f"*Carta de nascimento (Greer)* · {D['bc'][0]}: {e.arcano_num(D['bc'][0])} (personalidade) e {D['bc'][1]}: {e.arcano_num(D['bc'][1])} (alma)",
      '*Expressões* · '+' · '.join(f"{n['nome']}: {n['expr'][1]} {e.arcano_num(n['expr'][1])}" for n in D['nomes'])])
def dado_kin(D):
    k=D['kin']; return dado([f"*Dreamspell* · Kin {k['K']} · {k['selo']} {k['cor']} · Tom {k['tom']} {k['tomn']}",f"Guia: {k['guia']} · Análogo: {k['analogo']} · Antípoda: {k['antipoda']} · Oculto: Kin {k['oculto']}, {k['ocultosel']}",f"Onda {k['onda']} ({k['ondasel']}) · Castelo {k['castelo']}"])
def dado_hd(D):
    h=D['hd']; G=h['G']; return dado([f"*Tipo* {h['tipo']} · *Autoridade* {h['auth']} · *Perfil* {h['perfil'][0]}/{h['perfil'][1]}",
      f"*Centros definidos* {', '.join(sorted(h['def_'])) or 'nenhum'} · *Abertos* {', '.join(h['abertos'])}",
      '*Canais* '+' · '.join(f"{a}–{b}" for a,b in h['canais']),
      f"*Sol* {h['sol'][0]}.{h['sol'][1]} / Terra {h['terra'][0]}.{h['terra'][1]} · *Design* Sol {h['dsol'][0]}.{h['dsol'][1]} / Terra {h['dterra'][0]}.{h['dterra'][1]}"])
def dado_ano(D,Y):
    a=ano_dados(D,Y); L=[f"*Idade* {Y-D['nasc'].year}"+(f" · *Ano pessoal* {a['nu'][1]} · {e.arcano_num(a['nu'][1])}" if a['nu'] else '')+(f" · *Profecção* casa {a['pf'][2]}, {a['pf'][3]}, {a['pf'][4]}" if a['pf'] else '')]
    if a['dashas']: L.append('*Védico* '+' · '.join(a['dashas']))
    L.append('*Trânsitos* '+(' · '.join(f"{d.strftime('%d/%m')} {t} {s} {n}" for d,t,s,n in a['ev'] if t!='entra na casa')[:1500] or 'sem passagens exatas de relevo'))
    return dado(L)
# ---------- chamadas ao modelo ----------
class Escritor:
    def __init__(s,dry=False):
        s.dry=dry; s.cli=None; s.usage=[0,0]
        if not dry:
            import anthropic; s.cli=anthropic.Anthropic()
    def __call__(s,prompt,palavras=600,tag=''):
        if s.dry and '=== ANO ===' in prompt:
            ys=re.findall(r'^ANO (\d{4})',prompt,flags=re.M); return '\n'.join(f'=== {y} ===\nTÍTULO: Ano de teste\n\nTexto de teste. '*1+'\n\n*Amor: a. Trabalho: b. Saúde: c. Dinheiro: d.*' for y in ys)
        if s.dry: return f"*Texto de teste ({tag}).* "+'Lorem ipsum dolor sit amet, texto de teste. '*max(2,palavras//40)
        for tentativa in range(3):
            try:
                with s.cli.messages.stream(model=MODEL,max_tokens=min(16000,int(palavras*3.2)+500),system=STYLE,messages=[{'role':'user','content':prompt}]) as st:
                    m=st.get_final_message()
                s.usage[0]+=m.usage.input_tokens; s.usage[1]+=m.usage.output_tokens
                return ''.join(b.text for b in m.content if getattr(b,'type','')=='text').strip()
            except Exception as ex:
                if tentativa==2: raise
                import time; time.sleep(3*(tentativa+1))
def livro(D,ctx,aud,esc,progress=lambda *a:None):
    """devolve lista ordenada de (nome_ficheiro, markdown)"""
    p=D['p']; nome1=p['nome'].split()[0]; nomefull=p['nome']
    R=resumo(D); base=f"DADOS CALCULADOS (não os inventes nem os alteres):\n{R}\n\nCONTEXTO DADO PELA PESSOA (usa com delicadeza, só o que estiver aqui):\n{ctx or '(nenhum)'}\n\nLEITORA/LEITOR: {'é astrólogo(a); podes ser mais técnico no texto' if aud=='astro' else 'não conhece astrologia; explica tudo em linguagem simples'}.\n"
    F=[]; n=[0]; total=22
    def W(prompt,palavras,tag):
        n[0]+=1; progress(n[0],total,tag); return esc(base+'\nTAREFA: '+prompt,palavras,tag)
    ano0=D['inicio']; anos=list(range(ano0,ano0+20))
    # abertura
    carta=W(f"Escreve a 'Carta a {nome1}', uma carta pessoal sobre o livro que a pessoa vai ler: o que contém (todas as camadas: ocidente, védico, dracónico, China, números, tarot, Kin, Desenho Humano, mitos, raízes, vidas passadas, vinte anos de {ano0} a {ano0+19}), que foi feito com respeito pela história dela (usa o contexto, sem inventar), que os futuros são tendências. Começa com '{nome1},'. Fecha com 'Com todo o carinho,' e a assinatura '{AUTORA}'. Sem título.",450,'carta')
    F.append(('00_abertura.md',f"## Invocação\n\n*Abre-se o livro à hora em que o dia acaba e a noite ainda não começou.*\n\n*Que a tua memória seja lida com respeito, sem pressa e sem medo.*\n*Que o que foi vivido antes de aqui chegares ilumine o que vives agora, sem pesar sobre o teu passo.*\n*Que tudo o que és caiba inteiro neste livro.*\n\n*Assim seja, e assim se abra.*\n\n## Carta a {nome1}\n\n{carta}\n\n## As Camadas deste livro\n\n| A camada | O que lê |\n|---|---|\n| O Céu do Ocidente | Mapa de nascimento: Sol, Lua, Ascendente, planetas, casas, aspetos |\n| O Céu da Índia | Mapa védico, nakshatras e períodos de vida |\n| O Céu da Alma | Mapa dracónico, a partir do Nodo Norte |\n| O Céu da China | Os quatro pilares |\n| Os Números | Numerologia pitagórica, caldeia e indiana |\n| Os Arcanos | Tarot de Marselha, Thoth e terapêutico |\n| O Selo Maia | Kin, selo, tom, onda e castelo |\n| O Desenho | Desenho Humano |\n| Os Mitos | As histórias antigas do teu céu e dos teus nomes |\n| As Raízes | Constelações familiares |\n| As Vidas | Vidas passadas contadas como história |\n| Os Vinte Anos | Trânsitos, profecções e progressões |\n\n"))
    # Parte I
    fr=W("Escreve 'O teu mapa em dez frases': uma lista numerada de 10 frases curtas (1 a 2 linhas) que resumem o mais importante do mapa (Ascendente, Sol, Lua, concentrações de planetas, nodos, Quíron, Meio do Céu, aspeto mais forte), sem graus. Antes da lista, um parágrafo de abertura em itálico sobre o momento do nascimento (usa a hora e se foi ao nascer/pôr do sol, Lua nova ou cheia, se os dados o mostrarem).",500,'dez frases')
    oc=W("Escreve a leitura do céu ocidental em subsecções ###: O Ascendente; O Sol e a Lua; as casas mais carregadas; Vénus e Marte (amor e ação); Júpiter e Saturno; os planetas geracionais (Úrano, Neptuno, Plutão); Os Nodos; Quíron; O Meio do Céu e o Fundo do Céu. Usa os decanatos de Thoth que estão nos dados (cartas) quando enriquecerem. Cerca de 2600 palavras.",2600,'ocidente')
    F.append(('01a_ocidente.md',f"# Primeira Parte {{.parte}}\n\n## De onde vens, {nome1}\n\n{fr}\n\n![O teu mapa de nascimento.](img/roda.svg)\n\n{dado_ocidente(D)}\n\n## O céu do Ocidente\n\n{oc}\n"))
    ved=W("Escreve em subsecções ###: O mapa védico (lagna, Lua e Sol em nakshatra, casa 9 e 5, o que cada nakshatra principal diz, o ciclo atual de Vimshottari e os próximos); O mapa da alma (dracónico); A China (quatro pilares, choques, combinações, elemento que falta). Cerca de 1500 palavras.",1500,'védico/dracónico/China')
    nu=W("Escreve em subsecções ###: Os números (para cada nome da lista: expressão, alma, personalidade, mestres e dívidas cármicas presentes; caminho de vida, dia, pináculos com as idades, desafios, anos pessoais dos próximos anos); Os arcanos (Marselha, carta de nascimento, Thoth, leitura terapêutica e preditiva ligadas aos números). Se houver mais de um nome, conta as duas fases e o que mudou. Cerca de 1700 palavras.",1700,'números/arcanos')
    ki=W("Escreve em subsecções ###: O selo maia (Kin, selo, tom, guia, análogo, antípoda, oculto, onda, castelo, o que significam para esta pessoa); O Desenho Humano (tipo, estratégia, autoridade, perfil, canais, centros abertos, o que cansa e o que serve). Cerca de 1400 palavras.",1400,'Kin/Desenho Humano')
    mi=W("Escreve em subsecções ###: Os mitos (3 a 5 mitos ou lendas do céu desta pessoa e dos significados dos seus nomes, só os que sejam verdadeiros e reconhecíveis); As Raízes (leitura de constelações familiares de Bert Hellinger: pertença, ordem, equilíbrio entre dar e receber, aplicados ao mapa e ao contexto; se o contexto falar de lugares vazios ou segredos na família, trata-o com respeito, sem inventar pessoas nem culpados). Cerca de 1500 palavras.",1500,'mitos/raízes')
    F.append(('01b_camadas.md',f"## O céu da Índia, da alma e da China\n\n{dado_ved(D)}\n{dado_dracon(D)}\n{dado_bazi(D)}\n{ved}\n\n## Os números e os arcanos\n\n{dado_num(D)}\n{dado_arcanos(D)}\n{nu}\n\n## O selo maia e o Desenho Humano\n\n{dado_kin(D)}\n![O teu Desenho Humano.](img/hd.svg)\n\n{dado_hd(D)}\n{ki}\n\n## Os mitos e as raízes\n\n{mi}\n"))
    # Parte II vidas
    vids=[]
    for i,(foco) in enumerate(["a mais antiga e a mais distante no tempo (antes do ano 1000 ou em civilização antiga), ligada ao Nodo Sul e à casa 12/9 do mapa",
                              "uma vida de época intermédia (entre os anos 1000 e 1800), ligada à Lua, a Saturno e à casa 4/5 do mapa",
                              "a mais recente (séculos XVIII a XX), ligada ao Sol, à casa com mais planetas e ao Nodo Norte do que a pessoa veio aprender"]):
        vids.append(W(f"Escreve a vida passada nº {i+1} de 3, {foco}. Começa com uma linha em itálico com lugar, anos e o nome da personagem (ex.: *Lugar, anos. A mulher chama-se X, e és tu.* — adapta ao género que o contexto indicar; se não houver, usa a forma neutra ou alterna). Conta uma história imersiva no presente, com infância, trabalho, amor, perda, um momento decisivo e morte serena ou dura, cerca de 1500 palavras. Depois, em subtítulo ### 'O que essa vida deixou em ti', 4 parágrafos curtos com itálico inicial: uma herança/dom, uma ferida, uma ligação direta ao mapa (planeta, casa, nodo), e a sombra. Épocas e lugares distintos das outras duas vidas: {'(nenhuma ainda)' if not vids else ' | '.join(v[:150] for v in vids)}.",2000,f'vida {i+1}'))
    fio=W("Escreve 'O fio das três vidas': 1 a 2 parágrafos que ligam as três vidas à tarefa desta vida e aos Nodos. Depois uma frase final curta em itálico.",250,'fio das vidas')
    F.append(('02_vidas.md',"# Segunda Parte {.parte}\n\n## As vidas que te trouxeram\n\n*Lê-as devagar, como quem lê um sonho verdadeiro. Foram desenhadas a partir do teu mapa e a tua alma reconhece-as.*\n\n"+'\n\n'.join(f"## Vida {i+1}\n\n{v}" for i,v in enumerate(vids))+f"\n\n## O fio das três vidas\n\n{fio}\n"))
    # Parte III opcional
    if (ctx or '').strip():
        rz=W("Escreve a parte 'O nome e o lugar vazio' (ou título equivalente que o contexto justifique; começa com a linha '### título'): trata com respeito os temas de família, nome e origem que o contexto menciona, ligando aos sinais do mapa (Saturno e Sol/IC/casa 4 e 9, Nodos, Quíron, Lua), sem inventar factos e sem identificar pessoas. Se o contexto pedir saber 'quem é' alguém, diz com clareza que nenhuma técnica astrológica o identifica e indica as janelas de tempo em que o tema tende a mexer-se (usa os trânsitos dados) e vias práticas (registos, família, testes genealógicos) com cuidado. Cerca de 1500 palavras.",1500,'raízes/contexto')
        F.append(('03_contexto.md',f"# Terceira Parte {{.parte}}\n\n## O que a tua história pede\n\n{rz}\n"))
    # Parte IV
    po=W("Escreve em subsecções ###: Os teus poderes (6 poderes, cada um com os sinais do mapa em palavras simples); A tua luz; As tuas sombras (7 a 8 sombras, honestas e sem dureza gratuita, com ligação ao mapa e ao que cura). Cerca de 2000 palavras.",2000,'poderes/sombras')
    am=W("Escreve em subsecções ###: O amor (Vénus, Marte, casas 5, 7 e 8, Descendente, nodos, Desenho Humano e números: como amas, o que procuras, o que corre mal, o que cura; sem assumir parceiro nem orientação, a menos que o contexto o diga). Cerca de 1000 palavras.",1000,'amor')
    tr=W("Escreve em subsecções ###: O trabalho (Meio do Céu, casas 6 e 10, Marte, Saturno, caminho de vida, Desenho Humano: o que serve e o que não serve, fase atual pelos pináculos); A saúde (pontos de atenção por signos/casas, sem diagnósticos, e conselhos práticos de dia a dia; diz que o médico vem primeiro); O dinheiro (casa 2, 8, Parte da Fortuna, pináculo, anos melhores e mais atentos dentro dos próximos vinte). Cerca de 1700 palavras.",1700,'trabalho/saúde/dinheiro')
    mis=W("Escreve em subsecções ###: O sucesso e a missão (frase-missão em itálico; sinais do mapa, números, Kin e Desenho Humano que a confirmam); Quem te tornas (a pessoa daqui a 10 a 20 anos, como desenho e não como promessa). Cerca de 800 palavras.",800,'missão')
    F.append(('04_poderes.md',f"# Quarta Parte {{.parte}}\n\n## O que trazes\n\n*O bom, o difícil e o que pode ser trabalhado, camada a camada.*\n\n{po}\n\n## O amor\n\n{am}\n\n## O trabalho, a saúde e o dinheiro\n\n{tr}\n\n## O sucesso e a missão\n\n{mis}\n"))
    # Parte V anos
    intro=W(f"Escreve a abertura de 'Para onde vais: os vinte anos' ({ano0} a {ano0+19}): um parágrafo de enquadramento e, depois, 'Os grandes tempos, de relance' (8 a 10 linhas, por períodos de anos, com o que mais pesa nos trânsitos, retornos e profecções dados). Sem título.",500,'vinte anos intro')
    blocos=[]
    for i in range(0,20,5):
        ys=anos[i:i+5]
        dados='\n'.join(ano_texto(D,Y) for Y in ys)
        blocos.append(W(f"Para cada um destes anos escreve a leitura. Formato exato: uma linha '=== ANO ===' (com o ano, ex.: === 2031 ===), uma linha 'TÍTULO: ...' (3 a 6 palavras), 2 parágrafos (cerca de 170 palavras no total) e uma linha final em itálico '*Amor: ... Trabalho: ... Saúde: ... Dinheiro: ...*' (cada item 2 a 5 palavras). Usa só os trânsitos e dados de cada ano:\n{dados}\nOs trânsitos em listas são os da pessoa (natais: Sol, Lua, Asc, MC, etc.). Não repitas as listas de datas no texto; explica o que significam. Os anos mais fortes merecem mais profundidade, os calmos dizem-no.",950,f'anos {ys[0]}-{ys[-1]}'))
    ytxt=[]
    for bl in blocos:
        for part in re.split(r'===\s*(\d{4})\s*===',bl)[1:]:
            ytxt.append(part)
    anos_md=''
    for j in range(0,len(ytxt)-1,2):
        Y=int(ytxt[j]); body=ytxt[j+1].strip(); m=re.match(r'TÍTULO:\s*(.+)',body); tit=m.group(1).strip() if m else ''; body=body[m.end():].strip() if m else body
        anos_md+=f"## {Y}{': '+tit if tit else ''}\n\n{dado_ano(D,Y)}\n{body}\n\n"
    tab='| Ano | Ano pessoal | Profecção |\n|---|---|---|\n'+'\n'.join(f"| {Y} | {D['num']['anos'][Y][1]} · {e.arcano_num(D['num']['anos'][Y][1])} | casa {x[2]}, {x[3]} ({x[4]}) |" for Y in anos for x in D['prof'] if x[0]==Y)
    F.append(('05_anos.md',f"# Quinta Parte {{.parte}}\n\n## Para onde vais: os vinte anos\n\n{intro}\n\n{anos_md}\n## Os vinte anos numa página\n\n{tab}\n\n"))
    # final
    fin=W("Escreve a parte final: '## Onde tudo coincide' (1 a 2 parágrafos que mostrem três ou quatro sinais de camadas diferentes a dizer a mesma frase, e a frase-síntese em itálico); depois '## Para ti' (3 parágrafos curtos, calorosos, ligados à história e ao contexto, sem inventar); depois '## Bênção' (6 versos em itálico, um por linha, terminando em *Assim seja.*). Cerca de 600 palavras.",600,'final')
    F.append(('06_final.md',f"# Sexta Parte {{.parte}}\n\n{fin}\n"))
    return F
