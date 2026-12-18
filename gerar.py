import os,sys,json,engine as e,figs,writer,annex,render
def gerar(p,ctx,aud,out_pdf,dry=False,progress=lambda *a:None,work=None):
    D=e.tudo(p)
    import tempfile
    wd=work or tempfile.mkdtemp(prefix='livro_')
    os.makedirs(f'{wd}/img',exist_ok=True)
    # figuras vão para a pasta de trabalho; render copia as de ./img, por isso escrevemos aí depois
    figs.wheel(D['C'],f'{wd}/img_roda.svg'); figs.hd_fig(D['hd'],f'{wd}/img_hd.svg')
    esc=writer.Escritor(dry=dry)
    F=writer.livro(D,ctx,aud,esc,progress)
    F.append(('07_anexo.md',annex.anexo(D)))
    F=[(n,t.replace('img/roda.svg',f'{wd}/img_roda.svg').replace('img/hd.svg',f'{wd}/img_hd.svg')) for n,t in F]
    render.render(F,D,out_pdf,titulo=os.environ.get('MAPAPP_TITULO','O Livro Akáshico Sagrado'),workdir=wd)
    return dict(tokens=esc.usage,pdf=out_pdf)
if __name__=='__main__':
    p=json.load(open(sys.argv[1])); gerar(p,p.get('contexto',''),p.get('leitor','leigo'),sys.argv[2],dry='--dry' in sys.argv,progress=lambda i,t,x:print(i,t,x))
