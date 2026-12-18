import os,json,uuid,threading,time,secrets,datetime as dt
from flask import Flask,request,render_template,jsonify,send_file,abort,redirect
from cidades import CIDADES
import gerar as G
BASE=os.path.dirname(os.path.abspath(__file__)); DATA=os.environ.get('DATA_DIR',f'{BASE}/data'); os.makedirs(f'{DATA}/jobs',exist_ok=True)
CODES=f'{DATA}/codigos.json'; ADMIN=os.environ.get('ADMIN_KEY','')
DRY=os.environ.get('MAPAPP_DRY')=='1'
KEEP_H=int(os.environ.get('KEEP_HOURS','24'))
app=Flask(__name__); lock=threading.Lock(); JOBS={}
def load():
    try: return json.load(open(CODES))
    except Exception: return {}
def save(c): json.dump(c,open(CODES,'w'),indent=1)
@app.get('/')
def home(): return render_template('index.html',cidades=sorted(CIDADES),ano=dt.date.today().year+1)
@app.post('/gerar')
def gerar():
    f=request.form; code=f.get('codigo','').strip().upper()
    if not f.get('consent'): return jsonify(erro='É preciso aceitar o tratamento dos dados para gerar o livro.'),400
    try:
        d,m,a=int(f['dia']),int(f['mes']),int(f['ano']); h,mi=int(f['hora']),int(f['min'])
        dt.date(a,m,d); assert 0<=h<24 and 0<=mi<60 and 1900<=a<=2100
        inicio=int(f.get('inicio') or dt.date.today().year+1); assert 2000<=inicio<=2100
    except Exception: return jsonify(erro='Confirma a data e a hora de nascimento.'),400
    nome=f.get('nome','').strip()[:80]
    if not nome: return jsonify(erro='Falta o nome.'),400
    cid=f.get('cidade','')
    if cid in CIDADES: lat,lon,tz=CIDADES[cid]; local=cid
    else:
        try: lat,lon=float(f['lat']),float(f['lon']); tz=f.get('tz','Europe/Lisbon').strip(); local=f.get('local','').strip()[:60] or f'{lat:.2f}, {lon:.2f}'
        except Exception: return jsonify(erro='Escolhe a cidade ou indica latitude, longitude e fuso.'),400
        try:
            import zoneinfo; zoneinfo.ZoneInfo(tz)
        except Exception: return jsonify(erro='Fuso horário inválido (ex.: Europe/Lisbon).'),400
    with lock:
        c=load(); r=c.get(code)
        if not r or r.get('usado'): return jsonify(erro='Código inválido ou já utilizado.'),403
        r['usado']=dt.datetime.now().isoformat(timespec='seconds'); save(c)
    ant=[x.strip()[:80] for x in f.get('anteriores','').split(';') if x.strip()][:3]
    p=dict(nome=nome,nomes_anteriores=ant,dia=d,mes=m,ano=a,hora=h,min=mi,lat=lat,lon=lon,tz=tz,inicio=inicio,local=local)
    jid=uuid.uuid4().hex; JOBS[jid]=dict(i=0,t=22,txt='A iniciar',ok=False,erro=None,code=code,ts=time.time())
    threading.Thread(target=run,args=(jid,p,f.get('contexto','').strip()[:3000],f.get('leitor','leigo'),code),daemon=True).start()
    return jsonify(job=jid)
def run(jid,p,ctx,aud,code):
    J=JOBS[jid]; out=f'{DATA}/jobs/{jid}.pdf'
    try:
        G.gerar(p,ctx,aud,out,dry=DRY,progress=lambda i,t,x:J.update(i=i,t=t,txt=x),work=f'{DATA}/jobs/{jid}_w')
        J['ok']=True
    except Exception as ex:
        import traceback,sys; tb=traceback.format_exc(); print(tb,file=sys.stderr,flush=True); J['erro']='Algo correu mal ao escrever o livro. O teu código foi reposto, tenta de novo. Detalhe técnico: '+tb.strip().splitlines()[-1][:300]
        with lock:
            c=load()
            if code in c: c[code]['usado']=None; save(c)
    finally:
        import shutil; shutil.rmtree(f'{DATA}/jobs/{jid}_w',ignore_errors=True)
@app.get('/estado/<jid>')
def estado(jid):
    J=JOBS.get(jid) or abort(404); return jsonify(i=J['i'],t=J['t'],txt=J['txt'],ok=J['ok'],erro=J['erro'])
@app.get('/pdf/<jid>')
def pdf(jid):
    if jid not in JOBS or not JOBS[jid]['ok']: abort(404)
    return send_file(f'{DATA}/jobs/{jid}.pdf',as_attachment=True,download_name='O_Meu_Livro_Akashico.pdf')
@app.route('/admin',methods=['GET','POST'])
def admin():
    if not ADMIN or request.args.get('key')!=ADMIN: abort(404)
    with lock:
        c=load()
        if request.method=='POST':
            for _ in range(max(1,min(50,int(request.form.get('n',1))))):
                c[secrets.token_hex(4).upper()]=dict(criado=dt.datetime.now().isoformat(timespec='seconds'),usado=None,nota=request.form.get('nota',''))
            save(c)
    return render_template('admin.html',c=c,key=ADMIN)
def limpar():
    while True:
        time.sleep(1800); lim=time.time()-KEEP_H*3600
        for k in [k for k,v in JOBS.items() if v['ts']<lim]:
            try: os.remove(f'{DATA}/jobs/{k}.pdf')
            except OSError: pass
            JOBS.pop(k,None)
        for fn in os.listdir(f'{DATA}/jobs'):
            fp=f'{DATA}/jobs/{fn}'
            try:
                if os.path.getmtime(fp)<lim and fn.endswith('.pdf'): os.remove(fp)
            except OSError: pass
threading.Thread(target=limpar,daemon=True).start()
