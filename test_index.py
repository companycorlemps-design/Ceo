import json,re,time
from playwright.sync_api import sync_playwright
FILE='http://localhost:8765/ixx.html'
H='https://wramzmqqxwistcsznaeo.supabase.co'
now=lambda:time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
class DB:
    def __init__(s):
        s.calls=[];s.refresh=0;s.fail_biz_rpc=False;s.admin_ok=True
        s.companies=[
         {'id':'b1','code':'CCL-1','name':'Steeve lotto','admin_email':'a@x.com','phone':'47570435','city':'Gonaives','plan':'Starter','status':'En attente','max_machines':8,'created_at':'2026-01-02'},
         {'id':'b2','code':'CCL-2','name':'Steev','admin_email':'b@x.com','phone':'47570435','city':'Gonaives','plan':'Starter','status':'En attente','max_machines':6,'created_at':'2026-01-01'}]
        s.devs=[{'company_id':'b1','last_seen_at':now()} for _ in range(6)]+[{'company_id':'b1','last_seen_at':'2020-01-01T00:00:00Z'} for _ in range(2)]+[{'company_id':'b2','last_seen_at':now()} for _ in range(2)]+[{'company_id':'b2','last_seen_at':'2020-01-01T00:00:00Z'} for _ in range(4)]
        s.role='ceo'
db=None
def handler(route):
    req=route.request;u=req.url;m=req.method
    if 'cdn.tailwindcss' in u: return route.fulfill(body='',content_type='text/javascript')
    if u.startswith('file:') or u.startswith('http://localhost'): return route.continue_()
    if not u.startswith(H): return route.abort()
    p=u[len(H):];body=req.post_data;j=json.loads(body) if body else None
    db.calls.append((m,p,j))
    def ok(d,status=200,h=None): route.fulfill(status=status,body=json.dumps(d),content_type='application/json',headers=h or {})
    if p.startswith('/auth/v1/token?grant_type=password'):
        if j['password']!='good': return ok({'error_code':'invalid_credentials'},400)
        return ok({'access_token':'T1','refresh_token':'R1','expires_in':3600,'user':{'id':'u1','email':j['email']}})
    if p.startswith('/auth/v1/token?grant_type=refresh_token'):
        db.refresh+=1;time.sleep(.2);return ok({'access_token':'T2','refresh_token':'R2','expires_in':3600,'user':{'id':'u1','email':'ceo@ccl-pos.app'}})
    if p.startswith('/auth/v1/logout'): return ok({})
    if p.startswith('/rest/v1/profiles'): return ok([{'id':'u1','role':db.role,'active':True,'username':'ceo'}])
    if p.startswith('/rest/v1/rpc/ccl_ceo_create_company'):
        if db.fail_biz_rpc: return ok({'message':'boom'},400)
        db.companies.insert(0,{'id':j['p_id'],'code':j['p_code'],'name':j['p_name'],'admin_email':j['p_admin_email'],'plan':j['p_plan'],'status':'En attente','max_machines':1,'created_at':'2026-12-01'});return ok(None,204)
    if p.startswith('/functions/v1/ccl-ceo-create-admin'): return ok({'success':True} if db.admin_ok else {'error':'nope'},200 if db.admin_ok else 500)
    if p.startswith('/rest/v1/companies?id=eq.'):
        cid=re.search(r'id=eq\.([^&]+)',p).group(1)
        if m=='PATCH':
            c=[x for x in db.companies if x['id']==cid]
            for x in c: x.update(j)
            return ok(c if 'representation' in (req.headers.get('prefer') or '') else None,200 if c else 204)
    if p.startswith('/rest/v1/companies?select'): return ok(db.companies)
    if p.startswith('/rest/v1/ccl_companies'): return ok(db.companies)
    if p.startswith('/rest/v1/ccl_devices'): return ok(db.devs)
    if p.startswith('/rest/v1/business_pos_devices'): return ok([])
    if p.startswith('/rest/v1/ccl_tickets'): return route.fulfill(status=200,body='[]',headers={'content-range':'0-0/7','access-control-expose-headers':'content-range','content-type':'application/json'})
    if p.startswith('/rest/v1/ccl_company_subscriptions'): return ok([] if m=='GET' else None,200 if m=='GET' else 201)
    if p.startswith('/rest/v1/'): return ok([])
    return ok({})
R=[]
def check(name,cond,info=''):
    R.append((name,bool(cond)));print(('PASS ' if cond else 'FAIL ')+name+(' -> '+str(info) if not cond else ''))
def fresh(b,role='ceo'):
    global db
    db=DB();db.role=role
    ctx=b.new_context(viewport={'width':390,'height':844});pg=ctx.new_page()
    pg.errs=[];pg.on('pageerror',lambda e:pg.errs.append(str(e)));pg.on('dialog',lambda d:d.accept())
    pg.route('**/*',handler);pg.add_init_script("try{sessionStorage.setItem('ccl_bio_asked','1')}catch(e){}");pg.add_init_script("document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='.hidden{display:none!important}';document.head.appendChild(s)})");pg.goto(FILE);return pg
def login(pg,pw='good'):
    pg.fill('#l-user','ceo');pg.fill('#l-pass',pw);pg.click('#l-btn');pg.wait_for_timeout(500)
def toast(pg):return pg.inner_text('#toast')
def ready(pg):login(pg);pg.wait_for_function("document.getElementById('stat-pos').textContent==='14'",timeout=5000)
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=fresh(b);login(pg,'bad');check('01 mot de passe faux refusé',pg.is_visible('#l-err') and 'pa bon' in pg.inner_text('#l-err'),pg.inner_text('#l-err'))
    pg=fresh(b,'agent');login(pg);check('02 compte non-CEO refusé','pa CEO' in pg.inner_text('#l-err'))
    pg=fresh(b);ready(pg)
    check('03 login CEO ouvre le dashboard',pg.is_visible('#v-app') and pg.is_hidden('#v-login'))
    check('04 grille 10 options',pg.locator('#ceo-grid button').count()==10,pg.locator('#ceo-grid button').count())
    st=[pg.inner_text(i) for i in ['#stat-biz','#stat-active','#stat-pos','#stat-pos-active']]
    check('05 stats 2/2/14/8',st==['2','2','14','8'],st)
    top=pg.inner_text('#top-biz');check('06 TOP: Steeve lotto 6 actifs avant Steev',top.index('Steeve lotto')<top.index('Steev ') and '6 POS aktif' in top,top[:80])
    check('07 aucun doublon de carte (2)',pg.locator('#b-list > div').count()==2,pg.locator('#b-list > div').count())
    check('08 pas de carte "CCL POS" dupliquée','CCL POS' not in pg.inner_text('#b-list'))
    card=pg.inner_text('#b-list');check('09 carte: 8 total • 6 aktif',' 8 total • 6 aktif' in card or '8 total • 6 aktif' in card)
    # création: validations
    pg.click('#b-create-btn');check('10 nom vide refusé','non biznis' in toast(pg).lower(),toast(pg))
    pg.fill('#b-name','Test');pg.fill('#b-admin-email','pasvalid');pg.click('#b-create-btn');check('11 email invalide refusé','imèl' in toast(pg),toast(pg))
    pg.fill('#b-admin-email','n@x.com');pg.fill('#b-admin-password','123');pg.click('#b-create-btn');check('12 mdp court refusé','8 karaktè' in toast(pg))
    pg.fill('#b-admin-password','12345678');pg.fill('#b-comm','150');pg.click('#b-create-btn');check('13 commission >100 refusée','Komisyon' in toast(pg))
    pg.fill('#b-comm','12.5');pg.fill('#b-fee','-4');pg.click('#b-create-btn');check('14 montant négatif refusé','Montan' in toast(pg))
    pg.fill('#b-fee','500');check('15 validDate rejette 2027-02-30 et accepte 2028-02-29',pg.evaluate("!validDate('2027-02-30')&&validDate('2028-02-29')&&!validDate('abc')"))
    # succès
    pg.fill('#b-name','<img src=x onerror=window.__x=1>Nouveau');pg.fill('#b-due','2027-03-15');pg.select_option('#b-plan','Standard');pg.click('#b-create-btn');pg.wait_for_timeout(900)
    rpc=[c for c in db.calls if 'rpc/ccl_ceo_create_company' in c[1]]
    check('16 RPC avec le plan choisi',rpc and rpc[0][2]['p_plan']=='Standard',rpc)
    check('17 paid_until envoyé au serveur',any(c[0]=='PATCH' and c[2]=={'paid_until':'2027-03-15'} for c in db.calls))
    check('18 abonnement (montant) envoyé',any('ccl_company_subscriptions' in c[1] and c[0]=='POST' and c[2]['price_htg']==500 for c in db.calls))
    saved=pg.evaluate("loadBiz()[0]");check('19 commission/montant gardés localement',saved['commission']==12.5 and saved['payment_amount']==500,saved)
    check('20 XSS échappé',pg.evaluate("window.__x")is None and pg.locator('#b-list img[src="x"]').count()==0)
    check('21 formulaire réinitialisé',pg.input_value('#b-name')=='' and pg.input_value('#b-plan')=='Starter')
    # actions
    nid=saved['id']
    pg.evaluate(f"toggleBizActive('{nid}')");pg.wait_for_timeout(400)
    check('22 blocage => status Bloke',any(c[0]=='PATCH' and c[2].get('status')=='Bloke' for c in db.calls) and pg.evaluate(f"loadBiz().find(x=>x.id=='{nid}').active")==False)
    ans=iter(['300','2027-05-01'])
    pg.remove_listener('dialog',pg.listeners('dialog')[0]) if False else None
    pg.on('dialog',lambda d:None)
    pg.evaluate("(()=>{window.__p=0;window.prompt=()=>(++window.__p==1?'300':'2027-05-01')})()");pg.evaluate(f"editBizDue('{nid}')");pg.wait_for_timeout(400)
    check('23 changer la date ne débloque PAS',pg.evaluate(f"loadBiz().find(x=>x.id=='{nid}').active")==False and any(c[0]=='PATCH' and c[2]=={'paid_until':'2027-05-01'} for c in db.calls),[c for c in db.calls if c[0]=='PATCH'][-3:])
    pg.evaluate(f"confirmBizPayment('{nid}')");pg.wait_for_timeout(400)
    check('24 confirmer paiement => Aktif',any(c[0]=='PATCH' and c[2].get('status')=='Aktif' for c in db.calls) and pg.evaluate(f"loadBiz().find(x=>x.id=='{nid}').active")==True)
    pg.evaluate("syncAll(true)");pg.wait_for_timeout(600)
    kept=pg.evaluate(f"loadBiz().find(x=>x.id=='{nid}')");check('25 sync garde commission+montant locaux',kept and kept['commission']==12.5 and kept['payment_amount']==300,kept)
    check('26 adminPending après sync manuel absent pour biz complet',kept.get('adminPending')in(None,False))
    # recherche
    pg.fill('#b-search','steeve');check('27 recherche filtre',pg.locator('#b-list > div').count()==1)
    pg.fill('#b-search','')
    # modules
    errs0=len(pg.errs)
    for k in ['gagnants','sales','finance','plans','system','support','payments','stats','security','pos']:
        pg.evaluate(f"openCEOFeature('{k}')");pg.wait_for_timeout(350)
        body=pg.inner_text('#ceo-feature-body');check('28.'+k+' module s’ouvre sans erreur',len(body)>10 and 'undefined' not in body and len(pg.errs)==errs0,body[:60])
        pg.keyboard.press('Escape')
    check('29 Escape ferme le modal',pg.is_hidden('#m-ceo-feature'))
    pg.evaluate("openCEOFeature('sales')");pg.wait_for_timeout(200);pg.click('text=Chaje done');pg.wait_for_timeout(500)
    check('30 ventes: total tickets = 7 × 3 biz = 21','21' in pg.inner_text('#metric-result') and 'Erè' not in pg.inner_text('#metric-result'),pg.inner_text('#metric-result')[:80])
    pg.evaluate("openCEOFeature('pos')");pg.wait_for_timeout(200)
    pg.fill('#mm-b1','12');pg.evaluate("setMaxMachines('b1')");pg.wait_for_timeout(400)
    check('31 max machines PATCH',any(c[0]=='PATCH' and c[2]=={'max_machines':12} for c in db.calls) or any(x['max_machines']==12 for x in db.companies))
    pg.keyboard.press('Escape')
    # refresh concurrent
    pg.evaluate("ses.expires_at=Math.floor(Date.now()/1000)-10")
    pg.evaluate("Promise.all([rest('profiles?x=1'),rest('profiles?x=2'),rest('profiles?x=3')])");pg.wait_for_timeout(900)
    check('32 3 requêtes parallèles => 1 seul refresh',db.refresh==1,db.refresh)
    # mdp généré
    pws=pg.evaluate("Array.from({length:200},genPw)");check('33 genPw: 10 car., unique, sans ambigus',all(len(x)==10 for x in pws) and len(set(pws))==200 and not any(re.search('[0O1lI]',x) for x in pws))
    # pending / adminPending
    pg.evaluate("saveBiz([{id:'p1',name:'Pend',admin_email:'p@x.com',code:'CCL-P',plan:'Starter',pending:true,active:true},...loadBiz()])");pg.evaluate("syncAll(true)");pg.wait_for_timeout(600)
    check('34 pending poussé => adminPending=true + bouton',pg.evaluate("loadBiz().find(x=>x.id=='p1').adminPending")==True and 'Fini kont administratè' in pg.inner_text('#b-list'))
    pg.evaluate("openAdmin('p1')");pg.fill('#adm-pass','abcdefgh');pg.click('#adm-btn');pg.wait_for_timeout(400)
    check('35 finir admin => flag retiré',pg.evaluate("loadBiz().find(x=>x.id=='p1').adminPending")==False)
    # échec RPC
    db.fail_biz_rpc=True;pg.fill('#b-name','Echec');pg.fill('#b-admin-email','e@x.com');pg.fill('#b-admin-password','12345678');pg.click('#b-create-btn');pg.wait_for_timeout(500)
    check('36 échec RPC: bouton réactivé + message',not pg.is_disabled('#b-create-btn') and 'echwe' in toast(pg).lower(),toast(pg))
    # logout
    pg.click("text=Dekonekte");pg.wait_for_timeout(300)
    check('37 logout => login + session effacée',pg.is_visible('#v-login') and pg.evaluate("localStorage.getItem('ccl_ceo_session')")is None and any('/auth/v1/logout' in c[1] for c in db.calls))
    # reprise hors-ligne
    pg=fresh(b);ready(pg);pg.context.set_offline(True);pg.evaluate('resume()');pg.wait_for_timeout(1200)
    check('38 reprise hors-ligne via profil en cache',pg.is_visible('#v-app'),pg.inner_text('body')[:60])
    check('39 aucune erreur JS pendant toute la session',len(pg.errs)==0,pg.errs)
    b.close()
bad=[n for n,c in R if not c];print(f'\n{len(R)-len(bad)}/{len(R)} OK',bad)
