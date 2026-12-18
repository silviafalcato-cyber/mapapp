import subprocess,os,re,html as H,shutil,tempfile
HERE=os.path.dirname(os.path.abspath(__file__))
def render(files,D,out_pdf,titulo='O Livro Akáshico Sagrado',workdir=None):
    wd=workdir or tempfile.mkdtemp(prefix='livro_'); os.makedirs(wd,exist_ok=True)
    for sub in ('img',):
        os.makedirs(f'{wd}/{sub}',exist_ok=True)
    css=open(f'{HERE}/style.css').read().replace('@@TITULO@@',H.escape(titulo.upper()))
    open(f'{wd}/style.css','w').write(css)
    for f in (os.listdir(f'{HERE}/img') if os.path.isdir(f'{HERE}/img') else []): shutil.copy(f'{HERE}/img/{f}',f'{wd}/img/')
    chunks=[]
    for fn,t in sorted(files):
        res=[];prev=''
        for ln in t.split('\n'):
            if ln.startswith('## ') and prev.startswith('# ') and '{.parte}' in prev: ln=f'{ln} {{.partetitle}}'
            if ln.strip(): prev=ln
            res.append(ln)
        chunks.append('\n'.join(res))
    md='\n\n'.join(chunks)
    md=re.sub(r'(::: \{\.dado\}\n)(.*?)(\n:::)',lambda m:m.group(1)+m.group(2).replace('\n','\\\n')+m.group(3),md,flags=re.S)
    open(f'{wd}/all.md','w').write(md)
    body=subprocess.run(['pandoc',f'{wd}/all.md','-f','markdown+fenced_divs+implicit_figures','-t','html','--wrap=none'],capture_output=True,text=True,check=True).stdout
    p=D['p']; e=H.escape
    nomes=' · '.join([p['nome']]+p.get('nomes_anteriores',[]))
    cover=f'<div class="cover"><div class="frame"></div><div class="frame2"></div><div class="top">GRIMÓRIO SOBERANO · CÓDIGOS DA ALMA</div><div class="orn">✦</div><h1 class="t">{e(titulo)}</h1><div class="sub">De Onde Vens · O Que Trazes · Para Onde Vais</div><div class="nome">{e(p["nome"])}</div><div class="dados">{D["nasc"].strftime("%d · %m · %Y")} · {p["hora"]:02d}h{p["min"]:02d} · {e(p.get("local",""))}</div><div class="rod">ELABORADO COM AMOR PARA {e(p["nome"].upper())}</div></div>'
    open(f'{wd}/doc.html','w').write(f'<!doctype html><html lang="pt-PT"><head><meta charset="utf-8"><title>{e(titulo)}</title><link rel="stylesheet" href="style.css"></head><body>{cover}{body}</body></html>')
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b=pw.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage']); pg=b.new_page(); pg.goto(f'file://{wd}/doc.html'); pg.wait_for_timeout(800)
        pg.pdf(path=out_pdf,prefer_css_page_size=True,print_background=True); b.close()
    return out_pdf
