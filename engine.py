"""Cálculo de todas as camadas do mapa. Não usa IA."""
import swisseph as swe, datetime as dt, unicodedata, math, os
from zoneinfo import ZoneInfo
HERE=os.path.dirname(os.path.abspath(__file__))
swe.set_ephe_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ephe'))
SG=['Carneiro','Touro','Gémeos','Caranguejo','Leão','Virgem','Balança','Escorpião','Sagitário','Capricórnio','Aquário','Peixes']
P={'Sol':0,'Lua':1,'Mercúrio':2,'Vénus':3,'Marte':4,'Júpiter':5,'Saturno':6,'Úrano':7,'Neptuno':8,'Plutão':9,'Nodo Norte':10,'Lilith':12,'Quíron':15}
def dm(x):
    s=x%30; d=int(s); m=round((s-d)*60)
    if m==60: d+=1; m=0
    return f"{SG[int(x//30)]} {d}°{m:02d}′"
def jd_local(y,m,d,h,mi,tz):
    l=dt.datetime(y,m,d,h,mi,tzinfo=ZoneInfo(tz)); u=l.astimezone(dt.timezone.utc)
    return swe.julday(u.year,u.month,u.day,u.hour+u.minute/60),u
def chart(y,m,d,h,mi,lat,lon,tz):
    J,u=jd_local(y,m,d,h,mi,tz); fl=swe.FLG_SWIEPH|swe.FLG_SPEED
    cu,asc=swe.houses(J,lat,lon,b'P'); cu=list(cu)
    def house(x):
        for i in range(12):
            a,b=cu[i],cu[(i+1)%12]
            if (b-a)%360>(x-a)%360: return i+1
    res={};R={}
    for k,v in P.items():
        r=swe.calc_ut(J,v,fl); res[k]=r[0][0]; R[k]=r[0][3]<0
    res['Nodo Sul']=(res['Nodo Norte']+180)%360; res['Asc']=asc[0]; res['MC']=asc[1]
    return dict(J=J,u=u,cu=cu,res=res,R=R,house=house)
ASP=[('conj','☌',0,8),('sext','✶',60,5),('quad','☐',90,7),('trig','△',120,7),('opos','☍',180,8)]
def aspects(R,tight=6):
    ks=[k for k in R if k!='Nodo Sul']; out=[]
    for i,a in enumerate(ks):
        for b in ks[i+1:]:
            d=abs(R[a]-R[b])%360; d=min(d,360-d)
            for n,sym,ang,o in ASP:
                if abs(d-ang)<=min(o,tight): out.append((a,sym,b,abs(d-ang)))
    return sorted(out,key=lambda x:x[3])
# ---------- numerologia ----------
def red(n,keep=(11,22,33)):
    while n>9 and n not in keep: n=sum(map(int,str(n)))
    return n
T={c:i%9+1 for i,c in enumerate('abcdefghijklmnopqrstuvwxyz')}
CH=dict(a=1,b=2,c=3,d=4,e=5,f=8,g=3,h=5,i=1,j=1,k=2,l=3,m=4,n=5,o=7,p=8,q=1,r=2,s=3,t=4,u=6,v=6,w=6,x=5,y=1,z=7)
def strip(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if (c.isalpha() and unicodedata.category(c)!='Mn') or c==' ')
def numero_nome(nome):
    n=strip(nome).replace(' ',''); V='aeiou'
    tot=sum(T[c] for c in n); vo=sum(T[c] for c in n if c in V); co=tot-vo
    cal=sum(CH[c] for c in n)
    partes={p:(sum(T[c] for c in strip(p)),red(sum(T[c] for c in strip(p)))) for p in nome.split()}
    return dict(nome=nome,expr=(tot,red(tot)),alma=(vo,red(vo)),pers=(co,red(co)),caldeia=(cal,red(cal,())),partes=partes)
def numero_data(y,m,d,start,n=20):
    ry=red(sum(map(int,str(y)))); rm=red(m); rd=red(d)
    cam=red(rd+rm+ry)
    p1=red(rm+rd); p2=red(rd+ry); p3=red(p1+p2); p4=red(rm+ry)
    camr=red(rd+rm+ry,()); fim1=36-camr
    desf=[abs(rm-rd),abs(rd-ry)]; desf+= [abs(desf[0]-desf[1]),abs(rm-ry)]
    anos={}
    for Y in range(start,start+n):
        b=rd+rm+red(sum(map(int,str(Y))))
        anos[Y]=(b,red(b),red(b,()))
    return dict(caminho=cam,dia=rd,mes=rm,ano=ry,pinaculos=[p1,p2,p3,p4],idades=[fim1,fim1+9,fim1+18],desafios=desf,anos=anos,
                mulank=red(d,()),bhagyank=red(d+m+sum(map(int,str(y))),()))
MARS=['Louco','Mago','Sacerdotisa','Imperatriz','Imperador','Papa','Enamorados','Carro','Justiça','Eremita','Roda da Fortuna','Força','Enforcado','Morte','Temperança','Diabo','Torre','Estrela','Lua','Sol','Julgamento','Mundo']
def arcano(n):
    n=n if n<=22 else red(n,(22,)); return MARS[0 if n==22 else n] if n!=11 and n!=8 else ('Força' if n==11 else 'Justiça')
def arcano_num(n):
    if n==22: return 'Louco'
    if n==11: return 'Força'
    if n==8: return 'Justiça'
    if n==33: return 'Imperatriz (3+3)'
    return MARS[n] if n<22 else MARS[red(n,(22,))]
def birthcard(y,m,d):
    s=d+m+y
    while s>22: s=sum(map(int,str(s)))
    pers=s; alma=red(s,()) if s>9 else s
    if s>9: alma=sum(map(int,str(s)))
    return s,alma
THOTH=[('Dois de Paus','Domínio'),('Três de Paus','Virtude'),('Quatro de Paus','Conclusão'),('Cinco de Ouros','Preocupação'),('Seis de Ouros','Sucesso'),('Sete de Ouros','Fracasso'),('Oito de Espadas','Interferência'),('Nove de Espadas','Crueldade'),('Dez de Espadas','Ruína'),('Dois de Taças','Amor'),('Três de Taças','Abundância'),('Quatro de Taças','Luxúria'),('Cinco de Paus','Luta'),('Seis de Paus','Vitória'),('Sete de Paus','Valor'),('Oito de Ouros','Prudência'),('Nove de Ouros','Ganho'),('Dez de Ouros','Riqueza'),('Dois de Espadas','Paz'),('Três de Espadas','Tristeza'),('Quatro de Espadas','Trégua'),('Cinco de Taças','Desilusão'),('Seis de Taças','Prazer'),('Sete de Taças','Devassidão'),('Oito de Paus','Rapidez'),('Nove de Paus','Força'),('Dez de Paus','Opressão'),('Dois de Ouros','Mudança'),('Três de Ouros','Trabalho'),('Quatro de Ouros','Poder'),('Cinco de Espadas','Derrota'),('Seis de Espadas','Ciência'),('Sete de Espadas','Futilidade'),('Oito de Taças','Indolência'),('Nove de Taças','Felicidade'),('Dez de Taças','Saciedade')]
def decano(x): c=THOTH[int(x//10)]; return f"{c[0]} ({c[1]})"
# ---------- Kin ----------
SEL=['Dragão','Vento','Noite','Semente','Serpente','Enlaçador de Mundos','Mão','Estrela','Lua','Cão','Macaco','Humano','Caminhante do Céu','Mago','Águia','Guerreiro','Terra','Espelho','Tempestade','Sol']
COR=['Vermelho','Branco','Azul','Amarelo']
TOM=['Magnético','Lunar','Elétrico','Auto-Existente','Entoado','Rítmico','Ressonante','Galáctico','Solar','Planetário','Espectral','Cristal','Cósmico']
CASTELO=['Vermelho do Este da Rotação','Branco do Norte do Cruzamento','Azul do Oeste da Queima','Amarelo do Sul do Dar','Verde Central do Encantamento']
def kin(y,m,d):
    a=dt.date(1980,12,7); b=dt.date(y,m,d); days=(b-a).days
    lo,hi=sorted((a,b)); c=sum(1 for yy in range(lo.year,hi.year+1) if lo<dt.date(yy,2,29 if (yy%4==0 and (yy%100!=0 or yy%400==0)) else 28)<=hi and (yy%4==0 and (yy%100!=0 or yy%400==0)))
    c=c if days>=0 else -c
    K=(213+days-c-1)%260+1; s=(K-1)%20; t=(K-1)%13+1
    g=({1:0,6:0,11:0,2:12,7:12,12:12,3:4,8:4,13:4,4:16,9:16,5:8,10:8}[t]+s)%20
    return dict(K=K,selo=SEL[s],cor=COR[s%4],tom=t,tomn=TOM[t-1],guia=SEL[g],analogo=SEL[(19-s)%20],antipoda=SEL[(s+10)%20],oculto=261-K,ocultosel=SEL[(261-K-1)%20],onda=(K-1)//13+1,ondasel=SEL[((K-1)//13*13)%20],castelo=CASTELO[(K-1)//52])
# ---------- Desenho Humano ----------
GATES=[41,19,13,49,30,55,37,63,22,36,25,17,21,51,42,3,27,24,2,23,8,20,16,35,45,12,15,52,39,53,62,56,31,33,7,4,29,59,40,64,47,6,46,18,48,57,32,50,28,44,1,43,14,34,9,5,26,11,10,58,38,54,61,60]
def gate(x): x=(x-302)%360; return GATES[int(x//5.625)],int((x%5.625)//0.9375)+1
CEN={'Cabeça':[64,61,63],'Ajna':[47,24,4,17,43,11],'Garganta':[62,23,56,35,12,45,33,8,31,20,16],'G':[1,13,25,46,2,15,10,7],'Coração':[21,40,26,51],'Baço':[48,57,44,50,32,28,18],'Plexo Solar':[36,22,37,6,49,55,30],'Sacral':[5,14,29,59,9,3,42,27,34],'Raiz':[53,60,52,19,39,41,58,38,54]}
CHAN=[(64,47),(61,24),(63,4),(17,62),(43,23),(11,56),(35,36),(12,22),(45,21),(8,1),(31,7),(33,13),(20,57),(20,34),(20,10),(16,48),(25,51),(46,29),(2,14),(15,5),(10,57),(10,34),(21,45),(40,37),(26,44),(50,27),(32,54),(28,38),(18,58),(5,15),(14,2),(29,46),(59,6),(9,52),(3,60),(42,53),(27,50),(34,57),(34,10),(34,20),(10,20),(57,20),(19,49),(39,55),(41,30),(53,42),(60,3),(52,9),(22,12),(36,35),(37,40),(6,59),(49,19),(55,39),(30,41),(48,16),(57,34),(44,26),(32,54),(38,28),(58,18),(54,32),(18,58),(51,25),(7,31),(13,33),(1,8),(21,45),(62,17),(23,43),(56,11),(24,61),(47,64),(4,63),(35,36),(12,22),(45,21)]
CHSET=set(tuple(sorted(c)) for c in CHAN)
def hd(y,m,d,h,mi,tz):
    J,u=jd_local(y,m,d,h,mi,tz)
    ids={'Sol':0,'Lua':1,'Mercúrio':2,'Vénus':3,'Marte':4,'Júpiter':5,'Saturno':6,'Úrano':7,'Neptuno':8,'Plutão':9,'Nodo Norte':11}
    def hp(J):
        r={k:swe.calc_ut(J,v,swe.FLG_MOSEPH)[0][0] for k,v in ids.items()}
        r['Terra']=(r['Sol']+180)%360; r['Nodo Sul']=(r['Nodo Norte']+180)%360; return r
    pers=hp(J); tgt=(pers['Sol']-88)%360; Jd=J-88
    for _ in range(60):
        x=swe.calc_ut(Jd,0,swe.FLG_MOSEPH)[0][0]; diff=((x-tgt+180)%360)-180; Jd-=diff/0.9856
    des=hp(Jd); G={}
    for nm,p in (('P',pers),('D',des)):
        for k,x in p.items(): G[(nm,k)]=gate(x)
    act={g for g,l in G.values()}
    ch=sorted({tuple(sorted(c)) for c in CHSET if c[0] in act and c[1] in act})
    cen=lambda g:[k for k,v in CEN.items() if g in v][0]
    defd=set()
    for a,b in ch: defd.add(cen(a)); defd.add(cen(b))
    tipo=hdtipo(defd,ch,cen); auth=hdauth(defd)
    return dict(G=G,canais=ch,def_=defd,abertos=sorted(set(CEN)-defd),perfil=(G[('P','Sol')][1],G[('D','Sol')][1]),tipo=tipo,auth=auth,cen=cen,
                sol=G[('P','Sol')],terra=G[('P','Terra')],dsol=G[('D','Sol')],dterra=G[('D','Terra')])
def hdtipo(d,ch,cen):
    if not d: return 'Refletor'
    adj={}
    for a,b in ch:
        ca,cb=cen(a),cen(b); adj.setdefault(ca,set()).add(cb); adj.setdefault(cb,set()).add(ca)
    def reach(s,t):
        seen={s};st=[s]
        while st:
            x=st.pop()
            for y in adj.get(x,()):
                if y not in seen: seen.add(y);st.append(y)
        return t in seen
    mot=any(reach(m,'Garganta') for m in ('Sacral','Coração','Plexo Solar','Raiz') if m in d) if 'Garganta' in d else False
    if 'Sacral' in d: return 'Gerador Manifestador' if mot else 'Gerador'
    return 'Manifestador' if mot else 'Projetor'
def hdauth(d):
    for k,n in (('Plexo Solar','Emocional (Plexo Solar)'),('Sacral','Sacral'),('Baço','Espontânea (Baço)'),('Coração','Do Ego (Coração)'),('G','Do Eu (G)')):
        if k in d: return n
    return 'Lunar (ciclo de 28 dias)' if not d else 'Mental/ambiente'
# ---------- védico ----------
NAK=['Ashwini','Bharani','Krittika','Rohini','Mrigashira','Ardra','Punarvasu','Pushya','Ashlesha','Magha','Purva Phalguni','Uttara Phalguni','Hasta','Chitra','Swati','Vishakha','Anuradha','Jyeshtha','Mula','Purva Ashadha','Uttara Ashadha','Shravana','Dhanishta','Shatabhisha','Purva Bhadrapada','Uttara Bhadrapada','Revati']
LORD=['Ketu','Vénus','Sol','Lua','Marte','Rahu','Júpiter','Saturno','Mercúrio']
YRS={'Ketu':7,'Vénus':20,'Sol':6,'Lua':10,'Marte':7,'Rahu':18,'Júpiter':16,'Saturno':19,'Mercúrio':17}
def vedic(C):
    swe.set_sid_mode(swe.SIDM_LAHIRI); J=C['J']; ay=swe.get_ayanamsa_ut(J); R=C['res']
    S={k:(v-ay)%360 for k,v in R.items() if k!='Nodo Sul'}
    S['Rahu']=S.pop('Nodo Norte'); S['Ketu']=(S['Rahu']+180)%360
    asc=S['Asc']; lag=int(asc//30)
    out={}
    for k,x in S.items():
        i=int(x//(360/27)); pd=int((x%(360/27))//(360/108))+1
        out[k]=dict(pos=dm(x),nak=NAK[i],pada=pd,casa=(int(x//30)-lag)%12+1)
    m=S['Lua']; i=int(m//(360/27)); frac=(m%(360/27))/(360/27); L=i%9
    add=lambda d,y:d+dt.timedelta(days=y*365.2425)
    birth=C['u'].date(); seq=[]; end=add(birth,YRS[LORD[L]]*(1-frac)); seq.append((LORD[L],birth,end)); cur=end; li=L
    for k in range(12): li=(li+1)%9; e=add(cur,YRS[LORD[li]]); seq.append((LORD[li],cur,e)); cur=e
    return dict(ayanamsa=ay,pos=out,dashas=seq,lagna=SG[lag])
def antardashas(maha,start):
    add=lambda d,y:d+dt.timedelta(days=y*365.2425)
    li=LORD.index(maha); st=start; out=[]
    for k in range(9):
        al=LORD[(li+k)%9]; en=add(st,YRS[maha]*YRS[al]/120); out.append((maha,al,st,en)); st=en
    return out
# ---------- China ----------
S10=['Jia','Yi','Bing','Ding','Wu','Ji','Geng','Xin','Ren','Gui']; B12=['Rato','Boi','Tigre','Coelho','Dragão','Serpente','Cavalo','Cabra','Macaco','Galo','Cão','Porco']
EL=['Madeira','Madeira','Fogo','Fogo','Terra','Terra','Metal','Metal','Água','Água']
def bazi(y,m,d,h,mi,C):
    sun=C['res']['Sol']; yy=y-1 if (m<=2 and sun<315) else y
    ys,yb=(yy-4)%10,(yy-4)%12
    mm=int(((sun-315)%360)//30); mb=(2+mm)%12; ms=(((ys%5)*2+2)+mm)%10
    jdn=int(swe.julday(y,m,d,12)+0.5); idx=(jdn+49)%60; ds,db=idx%10,idx%12
    hb=((h+1)//2)%12; hs=((ds%5)*2+hb)%10
    f=lambda s,b:f"{EL[s]} {B12[b]} ({S10[s]} {B12[b]})"
    return dict(ano=f(ys,yb),mes=f(ms,mb),dia=f(ds,db),hora=f(hs,hb),mestre=f"{S10[ds]} ({EL[ds]} {'Yang' if ds%2==0 else 'Yin'})")
# ---------- profecções e trânsitos ----------
RUL=['Marte','Vénus','Mercúrio','Lua','Sol','Mercúrio','Vénus','Marte','Júpiter','Saturno','Saturno','Júpiter']
def profeccoes(C,nasc,start,n=20):
    asc=int(C['res']['Asc']//30); out=[]
    for Y in range(start,start+n):
        age=Y-nasc.year-(0 if (nasc.month,nasc.day)<=(12,31) else 0)
        a=Y-nasc.year; h=a%12; sg=(asc+h)%12; out.append((Y,a,h+1,SG[sg],RUL[sg]))
    return out
def transitos(C,start,n=20):
    N=C['res']; hs=C['house']
    TT={'Nodo Norte':10,'Júpiter':5,'Saturno':6,'Úrano':7,'Neptuno':8,'Plutão':9,'Quíron':15}
    NAT=['Sol','Lua','Mercúrio','Vénus','Marte','Júpiter','Saturno','Nodo Norte','Asc','MC','Quíron']
    AS=[('☌',0),('✶',60),('☐',90),('△',120),('☍',180)]
    ev=[];prev={};lh={};ls={}
    d=dt.date(start,1,1); end=dt.date(start+n-1,12,31)
    while d<=end:
        j=swe.julday(d.year,d.month,d.day,12)
        for tn,tp in TT.items():
            x=swe.calc_ut(j,tp,swe.FLG_SWIEPH|swe.FLG_SPEED)[0][0]; h=hs(x); s=int(x//30)
            if tn in lh and lh[tn]!=h: ev.append((d,tn,'entra na casa',str(h)))
            if tn in ls and ls[tn]!=s: ev.append((d,tn,'entra em',SG[s]))
            lh[tn]=h; ls[tn]=s
            for nn in NAT:
                if tn==nn: continue
                for sym,ang in AS:
                    if tn in('Júpiter','Saturno') and sym=='✶': continue
                    if tn=='Nodo Norte' and sym not in('☌','☍'): continue
                    diff=((x-N[nn]-ang+180)%360)-180; key=(tn,nn,sym)
                    if key in prev and prev[key]*diff<0 and abs(diff)<5 and abs(prev[key])<5: ev.append((d,tn,sym,nn))
                    prev[key]=diff
        d+=dt.timedelta(days=1)
    return sorted(ev,key=lambda e:e[0])
def retornos(C,start,n=20):
    N=C['res']; out={}
    for nm,p in (('Júpiter',5),('Saturno',6),('Quíron',15),('Nodo Norte',10)):
        d=dt.date(start,1,1); prev=None; L=[]
        while d<=dt.date(start+n-1,12,31):
            x=swe.calc_ut(swe.julday(d.year,d.month,d.day,12),p,swe.FLG_SWIEPH)[0][0]; diff=((x-N[nm]+180)%360)-180
            if prev is not None and prev*diff<0 and abs(diff)<10: L.append(d)
            prev=diff; d+=dt.timedelta(days=3)
        out[nm]=L
    return out
# ---------- tudo ----------
def tudo(p):
    swe.set_ephe_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ephe'))  # por thread
    """p: dict(nome, nomes_anteriores[list], dia,mes,ano,hora,min, lat,lon,tz, inicio)"""
    y,m,d,h,mi=p['ano'],p['mes'],p['dia'],p['hora'],p['min']
    C=chart(y,m,d,h,mi,p['lat'],p['lon'],p['tz']); R=C['res']
    inicio=p.get('inicio') or dt.date.today().year+1
    nasc=dt.date(y,m,d)
    D=dict(p=p,C=C,nasc=nasc,inicio=inicio)
    D['pos']={k:dict(pos=dm(v),casa=(1 if k=='Asc' else 10 if k=='MC' else C['house'](v)),retro=C['R'].get(k,False),decano=decano(v)) for k,v in R.items()}
    D['cusps']=[dm(c) for c in C['cu']]
    D['asp']=aspects(R)
    sun_h=C['house'](R['Sol']); D['seita']='diurno' if sun_h>=7 else 'noturno'
    D['fortuna']=(R['Asc']+R['Lua']-R['Sol'])%360 if D['seita']=='diurno' else (R['Asc']+R['Sol']-R['Lua'])%360
    D['dracon']={k:dm((R[k]-R['Nodo Norte'])%360) for k in ('Sol','Lua','Mercúrio','Vénus','Marte','Júpiter','Saturno','Asc','MC')}
    D['ved']=vedic(C); D['bazi']=bazi(y,m,d,h,mi,C)
    nomes=[p['nome']]+list(p.get('nomes_anteriores') or [])
    D['nomes']=[numero_nome(n) for n in nomes if n.strip()]
    D['num']=numero_data(y,m,d,inicio)
    D['bc']=birthcard(y,m,d)
    D['kin']=kin(y,m,d); D['hd']=hd(y,m,d,h,mi,p['tz'])
    D['prof']=profeccoes(C,nasc,inicio); D['ret']=retornos(C,inicio); D['trans']=transitos(C,inicio)
    return D
