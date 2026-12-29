"""Prueba la ayuda, los comandos ocultos y el modo en construccion. Lee la clave de ~/.config/juanrenesoler/clave-admin.txt.
Con "live" pone el sitio real en construccion unos segundos y lo vuelve a abrir al final."""
import subprocess,time,glob,sys,os,hashlib,json,shutil
from playwright.sync_api import sync_playwright
W=str(__import__('pathlib').Path(__file__).resolve().parents[2]/'web-terminal'); LIVE=len(sys.argv)>1
B='https://juanrenesoler.com' if LIVE else 'http://localhost:4174'
PW=open(os.path.expanduser('~/.config/juanrenesoler/clave-admin.txt')).read().strip()
view=lambda f:open(f'{W}/views/{f}','rb').read()
s=None
if not LIVE:
    H=os.path.abspath('home'); shutil.rmtree(H,ignore_errors=True); os.mkdir(H)
    node=glob.glob('pw/lib/python*/site-packages/playwright/driver/node')[0]
    env={'PORT':'4174','HOME':H,'ADMIN_PASSWORD_SHA256':hashlib.sha256(PW.encode()).hexdigest()}
    start=lambda:subprocess.Popen([node,W+'/server.js'],env=env)
    s=start(); time.sleep(.6)
def ok(n,c): print('ok ' if c else 'FALLO',n)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--ignore-certificate-errors']); errs=[]
    o=b.new_context(viewport={'width':1100,'height':800}); o.set_default_timeout(5000); g=o.new_page(); g.on('pageerror',lambda e:errs.append(str(e))); v=b.new_context()
    post=lambda c,d,**k:c.request.post(B+'/api/construction',data=json.dumps(d),headers={'Content-Type':'application/json'},**k)
    last=lambda:g.locator('#log .out').last.inner_text()
    def run(x,w=0):
        g.fill('#cmd',x); g.press('#cmd','Enter')
        if w: g.wait_for_function("()=>!/Checking|Consultando/.test([...document.querySelectorAll('#log .out')].pop().textContent)"); g.wait_for_timeout(60)
        return last()
    try:
        g.goto(B)
        for l,H1,names,site in [('en','help',['help','about','experience','projects','skills','education','contact','resume','resume --view','lang','clear','whoami','construction'],'construction'),('es','ayuda',['ayuda','sobre','experiencia','proyectos','habilidades','formación','contacto','cv','cv -d','lang','limpiar','whoami','construccion'],'construccion')]:
            run('lang '+l); n=run(H1)
            ok(l+' help no revela',site not in n and '--all' not in n and 'whoami' not in n and site not in g.locator('#keys').inner_text())
            ok(l+' help --help menciona --all','--all' in run(H1+' --help') and site not in last())
            ok(l+' --all y -a',site in run(H1+' --all') and site in run(H1+' -a'))
            ok(l+' --help de todos',all('-h, --help' in run(x+' --help') and '-h, --help' in run(x+' -h') and '-h, --help' in run(H1+' '+x) for x in names))
            ok(l+' opcion mala',('--nope' in run(names[2]+' --nope')))
            g.fill('#cmd','constr'); g.press('#cmd','Tab'); ok(l+' Tab no revela',g.input_value('#cmd')=='constr')
        run('lang en'); run('help --all'); g.screenshot(path='h_all.png'); g.evaluate("document.getElementById('log').textContent=''"); run('resume --help'); run('construction --help'); g.screenshot(path='h_det.png')
        # sin clave
        ok('visitante sin clave',[post(v,{'action':a}).status for a in('on','off','status')]==[401]*3)
        ok('form no vale',v.request.post(B+'/api/construction',form={'action':'on'}).status==415)
        ok('cookie falsa',v.request.post(B+'/api/construction',data='{"action":"on"}',headers={'Content-Type':'application/json','Cookie':'owner=99999999999999.'+'0'*64}).status==401)
        run('construction --on',1); ok('pide clave',g.get_attribute('#cmd','type')=='password')
        g.press('#cmd','Escape'); ok('Escape cancela',last()=='Cancelled.' and g.get_attribute('#cmd','type')=='text')
        run('construction --on',1); g.fill('#cmd','mala'); g.press('#cmd','Enter'); g.wait_for_function("()=>/Wrong/.test(document.body.innerText)"); ok('clave mala',v.request.get(B+'/').status==200)
        run('construction --on',1); g.fill('#cmd',PW); g.press('#cmd','Enter'); g.wait_for_function("()=>/Site under construction/.test(document.querySelector('#log').textContent)")
        ok('la clave no queda en pantalla ni historial',PW not in g.content()); g.press('#cmd','ArrowUp'); ok('historial',g.input_value('#cmd')=='construction --on'); g.fill('#cmd','')
        for u in ['/','/cv','/cv.pdf','/cv-en.pdf','/x']:
            r=v.request.get(B+u); ok(f'visitante {u} {r.status} {r.headers.get("x-hcdn-cache-status","")}',r.status==503 and r.body()==view('construccion.html'))
        g.reload(); ok('dueño ve terminal y aviso','under construction for visitors' in g.inner_text('#log')); ok('dueño cv',o.request.get(B+'/cv.pdf').body()==view('cv.pdf'))
        if s: s.terminate(); s.wait(); s=start(); time.sleep(.6); ok('sobrevive reinicio',v.request.get(B+'/').status==503)
        a=b.new_context().new_page(); a.goto(B+'/admin'); a.fill('#p',PW); a.click('button'); a.wait_for_url(B+'/'); ok('/admin entra',a.locator('#cmd').count()==1)
        t=v.new_page(); t.goto(B); t.wait_for_timeout(300); t.screenshot(path='constr.png')
        ok('status','under construction' in run('construction',1).lower())
        ok('off','Site open' in run('construction --off',1)); r=v.request.get(B+'/'); ok('visitante ve terminal',r.status==200 and r.body()==view('index.html'))
        if not LIVE: ok('limite',[post(v,{'action':'on','password':'x'}).status for _ in range(12)][-1]==429)
        print('errs',errs)
    finally:
        r=o.request.post(B+'/api/construction',data=json.dumps({'action':'off','password':PW}),headers={'Content-Type':'application/json'}); print('final',r.status,r.text())
        if s: s.terminate()
        b.close()
