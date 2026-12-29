"""Regenera cv.pdf y cv-en.pdf desde el HTML, prueba idiomas y CV, y crea paquete.zip en la carpeta actual.
Con el argumento "live" solo prueba https://juanrenesoler.com."""
import subprocess,time,glob,re,sys,zipfile,os
from playwright.sync_api import sync_playwright
W=str(__import__('pathlib').Path(__file__).resolve().parents[2]/'web-terminal'); LIVE=len(sys.argv)>1
B='https://juanrenesoler.com' if LIVE else 'http://localhost:4173'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--ignore-certificate-errors']); s=None
    if not LIVE:
        for n in ('cv','cv-en'):
            g=b.new_page(viewport={'width':1000,'height':1200}); g.goto(f'file://{W}/views/{n}.html'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(300)
            print(n,'desborde',g.evaluate("[...document.querySelectorAll('.sheet,.cols>*')].map(e=>e.scrollHeight-e.clientHeight)"))
            g.pdf(path=f'{W}/views/{n}.pdf',prefer_css_page_size=True,print_background=True)
            print(' paginas',len(re.findall(rb'/Type\s*/Page\b',open(f'{W}/views/{n}.pdf','rb').read())))
        s=subprocess.Popen([glob.glob('pw/lib/python*/site-packages/playwright/driver/node')[0],W+'/server.js'],env={'PORT':'4173'}); time.sleep(.7)
    try:
        c=b.new_context(accept_downloads=True); g=c.new_page(); errs=[]; g.on('pageerror',lambda e:errs.append(str(e))); g.goto(B)
        for u,f in [('/','index.html'),('/cv','cv.html'),('/cv.pdf','cv.pdf'),('/cv-en','cv-en.html'),('/cv-en.pdf','cv-en.pdf')]:
            r=c.request.get(B+u); print(u,r.status,r.headers['content-type'],r.body()==open(f'{W}/views/{f}','rb').read())
        print('inicio',g.evaluate('document.documentElement.lang'),repr(g.locator('.out').first.inner_text()[:110])); g.screenshot(path='start.png')
        with g.expect_download(timeout=8000) as d0: g.fill('#cmd','cv -d'); g.press('#cmd','Enter')
        print('sin lang:',d0.value.suggested_filename)
        def run(x): g.fill('#cmd',x); g.press('#cmd','Enter')
        for l,cmd in [('es','cv'),('en','resume'),('en','cv'),('es','cv')]:
            run('lang '+l)
            with g.expect_download(timeout=8000) as d: run(cmd+' -d')
            with c.expect_page(timeout=8000) as q: run(cmd+' -v')
            v=q.value; v.wait_for_load_state(); print(l,cmd,'|',d.value.suggested_filename,open(d.value.path(),'rb').read()==open(f"{W}/views/{'cv' if l=='es' else 'cv-en'}.pdf",'rb').read(),'|',v.url,v.title())
            if l=='en' and cmd=='cv': v.click('text=Español'); v.wait_for_load_state(); print('enlace ->',v.url)
            v.close()
        L=lambda: (g.evaluate('document.documentElement.lang'),g.locator('.out').first.inner_text()[:22],g.locator('#keys button').first.inner_text())
        run('lang es'); g.reload(); print('es+recarga',L())
        n=c.new_page(); n.goto(B); print('pestaña nueva',n.evaluate('document.documentElement.lang')); n.close()
        g.goto(B+'/cv'); g.click('text=English'); g.wait_for_url('**/cv-en'); g.click('text=Back to the terminal'); g.wait_for_url(B+'/'); print('CV->English->terminal',L())
        g.evaluate("localStorage.setItem('lang','xx')"); g.reload(); print('valor raro',L())
        k=b.new_context(); k.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('x')}})"); q=k.new_page(); q.on('pageerror',lambda e:errs.append(str(e))); q.goto(B); q.fill('#cmd','lang es'); q.press('#cmd','Enter'); print('sin almacenamiento',q.evaluate('document.documentElement.lang'))
        print('errs',errs)
    finally:
        if s: s.terminate()
    b.close()
if not LIVE:
    z=zipfile.ZipFile('paquete.zip','w',zipfile.ZIP_DEFLATED)
    for f in ['package.json','server.js']+['views/'+x for x in ('construccion.html','admin.html','index.html','cv.html','cv.pdf','cv-en.html','cv-en.pdf')]: z.write(W+'/'+f,f)
    z.close(); print('zip',os.path.getsize('paquete.zip'))
