import math
from engine import *
import engine
GS=['♈','♉','♊','♋','♌','♍','♎','♏','♐','♑','♒','♓']
PG={'Sol':'☉','Lua':'☽','Mercúrio':'☿','Vénus':'♀','Marte':'♂','Júpiter':'♃','Saturno':'♄','Úrano':'♅','Neptuno':'♆','Plutão':'♇','Nodo Norte':'☊','Lilith':'⚸','Quíron':'⚷'}
INK='#2b2540'; GOLD='#b8923a'; cx=cy=300
def wheel(C,out):
    R=C['res']; asc=R['Asc']; cu=C['cu']
    def pt(r,lon):
        a=math.radians(180-(lon-asc)); return cx+r*math.cos(a), cy-r*math.sin(a)
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" font-family="DejaVu Sans, sans-serif">','<rect width="600" height="600" fill="#fbf7ee"/>']
    for r,w in ((285,1.6),(240,1),(180,1),(95,1)): s.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GOLD}" stroke-width="{w}"/>')
    for i in range(12):
        x1,y1=pt(285,i*30); x2,y2=pt(240,i*30); s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GOLD}"/>')
        x,y=pt(262,i*30+15); s.append(f'<text x="{x:.1f}" y="{y+7:.1f}" text-anchor="middle" font-size="20" fill="{INK}">{GS[i]}&#xFE0E;</text>')
    for i,c in enumerate(cu):
        x1,y1=pt(240,c); x2,y2=pt(95,c)
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{"#7a2f4f" if i in(0,6) else "#cdb98a"}" stroke-width="{1.8 if i in (0,6,3,9) else .8}"/>')
        n=(cu[(i+1)%12]-c)%360; x,y=pt(110,c+n/2); s.append(f'<text x="{x:.1f}" y="{y+4:.1f}" text-anchor="middle" font-size="11" fill="#8a7e66">{i+1}</text>')
    names=list(PG)
    for i,a in enumerate(names):
        for b in names[i+1:]:
            d=abs(R[a]-R[b])%360; d=min(d,360-d)
            for ang,col,o in ((60,'#4a8a6a',4),(90,'#b0413e',5),(120,'#3d6fa8',5),(180,'#b0413e',5)):
                if abs(d-ang)<=o:
                    x1,y1=pt(95,R[a]); x2,y2=pt(95,R[b]); s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width=".9" opacity=".7"/>')
    placed=[]
    for k in names:
        lon=R[k]; rr=212
        for q in placed:
            if abs(((lon-q[0]+180)%360)-180)<9 and abs(q[1]-rr)<14: rr-=22
        placed.append((lon,rr)); x,y=pt(rr,lon)
        s.append(f'<text x="{x:.1f}" y="{y+7:.1f}" text-anchor="middle" font-size="21" fill="#3a2f6b" font-weight="bold">{PG[k]}&#xFE0E;</text>')
    for lab,lon in (('AC',asc),('MC',R['MC'])):
        x,y=pt(292,lon); x=max(x,10) if lab=='AC' else x; s.append(f'<text x="{x:.1f}" y="{y+4:.1f}" text-anchor="middle" font-size="11" font-weight="bold" fill="#7a2f4f">{lab}</text>')
    s.append('</svg>'); open(out,'w').write('\n'.join(s))
CEN={'Cabeça':(200,50,'tri_up'),'Ajna':(200,130,'tri_dn'),'Garganta':(200,215,'sq'),'G':(200,330,'dia'),'Coração':(312,290,'tri_r'),'Baço':(80,440,'tri_l'),'Plexo Solar':(320,440,'tri_r2'),'Sacral':(200,450,'sq'),'Raiz':(200,540,'sq')}
def shape(x,y,k,fill):
    st=f'fill="{fill}" stroke="{INK}" stroke-width="1.6"'
    return {'sq':f'<rect x="{x-34}" y="{y-26}" width="68" height="52" rx="4" {st}/>','dia':f'<polygon points="{x},{y-40} {x+40},{y} {x},{y+40} {x-40},{y}" {st}/>','tri_up':f'<polygon points="{x},{y-30} {x+36},{y+26} {x-36},{y+26}" {st}/>','tri_dn':f'<polygon points="{x-36},{y-26} {x+36},{y-26} {x},{y+30}" {st}/>','tri_r':f'<polygon points="{x-26},{y-24} {x+26},{y+2} {x-26},{y+28}" {st}/>','tri_l':f'<polygon points="{x+30},{y-30} {x+30},{y+30} {x-30},{y+2}" {st}/>','tri_r2':f'<polygon points="{x-30},{y-30} {x-30},{y+30} {x+30},{y+2}" {st}/>'}[k]
def bodygraph(DEF,lines,labels,out):
    h=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 600" font-family="DejaVu Sans, sans-serif"><rect width="400" height="600" fill="#fbf7ee"/>']
    for (a,b) in lines:
        (x1,y1,_),(x2,y2,_)=CEN[a],CEN[b]; h.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#b8923a" stroke-width="7" stroke-linecap="round"/>')
    for k,(x,y,sh) in CEN.items():
        h.append(shape(x,y,sh,'#e7c76a' if k in DEF else '#ffffff'))
        ty=y+4 if sh in('sq','dia') else y+(48 if sh!='tri_dn' else 50)
        if k=='Coração': ty=y+46
        h.append(f'<text x="{x}" y="{ty}" text-anchor="middle" font-size="10.5" fill="{INK}">{k}</text>')
    for lab,x,y in labels: h.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="10" font-weight="bold" fill="#7a2f4f">{lab}</text>')
    h.append('</svg>'); open(out,'w').write('\n'.join(h))

POS={k:(x,y) for k,(x,y,_) in CEN.items()}
def hd_fig(H,out):
    lines=[];labels=[]
    for a,b in H['canais']:
        ca,cb=H['cen'](a),H['cen'](b)
        if ca==cb: continue
        if (ca,cb) in lines or (cb,ca) in lines: continue
        lines.append((ca,cb)); (x1,y1),(x2,y2)=POS[ca],POS[cb]
        labels.append((f'{a}–{b}',(x1+x2)/2+(0 if abs(x1-x2)>20 else 14),(y1+y2)/2))
    bodygraph(H['def_'],lines,labels,out)
