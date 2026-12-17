head=open('/home/claude/test.py').read().split("with sync_playwright() as p:")[0]
exec(head)
from playwright.sync_api import sync_playwright
def mk(pg,plan,name='Steeve'):
    pg.fill('#b-name',name);pg.fill('#b-admin-email','a@x.com');pg.fill('#b-admin-password','12345678');pg.select_option('#b-plan',plan);pg.click('#b-create-btn');pg.wait_for_timeout(900)
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=fresh(b);db.plan_check=True;ready(pg);mk(pg,'Enterprise')
    rpc=[c for c in db.calls if 'rpc/ccl_ceo_create_company' in c[1]]
    check('P01 RPC reçoit toujours Starter (plus de 23514)',rpc and all(c[2]['p_plan']=='Starter' for c in rpc))
    check('P02 biznis créé malgré le CHECK (pas bloqué "Poko moute")',pg.evaluate("loadBiz()[0].pending")==False and len(db.companies)==3)
    check('P03 plan refusé → retombe sur Starter + avertissement',pg.evaluate("loadBiz()[0].plan")=='Starter' and 'Enterprise' in toast(pg) and 'Starter' in toast(pg),toast(pg))
    check('P04 aucune erreur 23514 affichée','23514' not in toast(pg))
    pg=fresh(b);db.plan_check=True;ready(pg);mk(pg,'Standard',name='Std')
    check('P05 plan autorisé (Standard) appliqué',pg.evaluate("loadBiz()[0].plan")=='Standard' and any(c[0]=='PATCH' and c[2]=={'plan':'Standard'} for c in db.calls))
    pg=fresh(b);db.plan_check=True;ready(pg)
    pg.evaluate("saveBiz([{id:'d1',code:'CCL-D1',name:'Stuck',admin_email:'s@x.com',plan:'Enterprise',pending:true,active:true,syncError:'Sèvè a refize (400)'},...loadBiz()]);renderBiz()")
    pg.evaluate("syncOne('d1')");pg.wait_for_timeout(700)
    st=pg.evaluate("loadBiz().find(x=>x.id=='d1')")
    check('P06 brouillon bloqué (Enterprise) se synchronise maintenant',st['pending']==False and st['plan']=='Starter' and st['adminPending']==True,st)
    check('P07 bouton "Fini kont administratè" proposé','Fini kont administratè' in pg.inner_text('#b-list'))
    pg=fresh(b);ready(pg);mk(pg,'Enterprise',name='Libre')
    check('P08 sans contrainte: Enterprise appliqué',pg.evaluate("loadBiz()[0].plan")=='Enterprise')
    check('P09 aucune erreur JS',len(pg.errs)==0,pg.errs)
    b.close()
bad=[n for n,c in R if not c];print(f'\n{len(R)-len(bad)}/{len(R)} OK',bad)
