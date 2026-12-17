head=open('/home/claude/test.py').read().split("with sync_playwright() as p:")[0]
exec(head)
from playwright.sync_api import sync_playwright
def mk(pg,name='Biz'):
    pg.fill('#b-name',name);pg.fill('#b-admin-email','adm@x.com');pg.fill('#b-admin-password','12345678');pg.click('#b-create-btn');pg.wait_for_timeout(900)
def signups(): return [c for c in db.calls if '/auth/v1/signup' in c[1]]
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=fresh(b);ready(pg);mk(pg)
    check('A01 edge OK: pas de signup direct',not signups() and pg.evaluate("loadBiz()[0].adminPending")==False)
    pg=fresh(b);ready(pg);pg.route('**/functions/v1/ccl-ceo-create-admin',lambda r:r.abort());mk(pg)
    pr=getattr(db,'profile_posts',[])
    check('A02 edge injoignable → Authentication direct',len(signups())==1 and signups()[0][2]['email']=='adm@x.com' and signups()[0][2]['password']=='12345678')
    cid=pg.evaluate("loadBiz()[0].id")
    check('A03 profil lié: id=uid Auth, business_id, role admin',pr and pr[0]['id']=='newuid-1' and pr[0]['business_id']==cid and pr[0]['role']=='admin',pr)
    check('A04 biznis créé, pas d’adminPending',pg.evaluate("loadBiz()[0].adminPending")==False and 'Fini kont' not in pg.inner_text('#b-list'))
    pg=fresh(b);db.edge_mode='404';ready(pg);mk(pg)
    check('A05 edge 404 → repli Authentication',len(signups())==1)
    pg=fresh(b);db.edge_mode='403';ready(pg);mk(pg)
    check('A06 edge 403 (pas CEO): PAS de repli + adminPending',not signups() and pg.evaluate("loadBiz()[0].adminPending")==True and 'CEO' in toast(pg),toast(pg))
    pg=fresh(b);db.edge_mode='404';db.dup_email=True;ready(pg);mk(pg)
    check('A07 email déjà dans Auth: message + adminPending',pg.evaluate("loadBiz()[0].adminPending")==True and 'deja egziste' in toast(pg),toast(pg))
    pg=fresh(b);db.edge_mode='404';db.fail_profile=True;ready(pg);mk(pg)
    check('A08 profil refusé: message clair',pg.evaluate("loadBiz()[0].adminPending")==True and 'pwofil' in toast(pg).lower(),toast(pg))
    pg=fresh(b);db.edge_mode='404';db.signup_err=True;ready(pg);mk(pg)
    check('A09 Auth refuse le mot de passe: message serveur','Password' in toast(pg),toast(pg))
    pg=fresh(b);db.edge_mode='404';db.signup_err=True;ready(pg);mk(pg);db.signup_err=False
    pg.evaluate("openAdmin(loadBiz()[0].id)");pg.fill('#adm-pass','abcdefgh');pg.click('#adm-btn');pg.wait_for_timeout(700)
    check('A10 "Fini kont administratè" via Auth direct réussit',pg.evaluate("loadBiz()[0].adminPending")==False and pg.is_hidden('#m-admin'))
    check('A11 aucune erreur JS',len(pg.errs)==0,pg.errs)
    b.close()
bad=[n for n,c in R if not c];print(f'\n{len(R)-len(bad)}/{len(R)} OK',bad)
