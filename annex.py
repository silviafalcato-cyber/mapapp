import engine as e
from engine import dm
def anexo(D):
    P=D['pos']; L=["# Anexo {.parte}\n\n## Dados técnicos\n\n*Para quem queira conferir ou levar o mapa a outro astrólogo.*\n"]
    L.append("### Planetas e pontos\n\n| Ponto | Posição | Casa | Decanato (Thoth) |\n|---|---|---|---|")
    for k,v in P.items(): L.append(f"| {k}{' R' if v.get('retro') else ''} | {v['pos']} | {v.get('casa','')} | {v.get('decano','')} |")
    L.append("\n### Casas (Placidus)\n\n| Casa | Cúspide |\n|---|---|")
    for i,c in enumerate(D['cusps']): L.append(f"| {i+1} | {c} |")
    L.append("\n### Aspetos (orbe até 6°)\n\n| Aspeto | Orbe |\n|---|---|")
    for a,s,b,o in D['asp']: L.append(f"| {a} {s} {b} | {int(o)}°{round((o%1)*60):02d}′ |")
    L.append("\n### Retornos e passagens maiores\n\n| Ciclo | Datas |\n|---|---|")
    for k,v in D['ret'].items(): L.append(f"| {k} | {', '.join(x.strftime('%d/%m/%Y') for x in v)} |")
    L.append("\n### Vimshottari\n\n| Mahadasha | Início | Fim |\n|---|---|---|")
    for a,b,c in D['ved']['dashas']: L.append(f"| {a} | {b.strftime('%d/%m/%Y')} | {c.strftime('%d/%m/%Y')} |")
    L.append("\n*Efemérides: Swiss Ephemeris. Hora local convertida para UT com a base de fusos IANA. Nodo médio no mapa natal, nodo verdadeiro no Desenho Humano. Ayanamsa Lahiri. Os trânsitos são geocêntricos, com datas aproximadas (± 1 dia) e, para retornos lentos, podem existir várias passagens por retrogradação.*\n")
    return '\n'.join(L)
