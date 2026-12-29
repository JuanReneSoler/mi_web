"""Prueba el comando oculto exit. Con "live" usa el sitio real."""
import subprocess,time,glob,sys
from playwright.sync_api import sync_playwright
W=str(__import__('pathlib').Path(__file__).resolve().parents[2]/'web-terminal'); LIVE=len(sys.argv)>1; B='https://juanrenesoler.com' if LIVE else 'http://localhost:4175'; s=None
if not LIVE: s=subprocess.Popen([glob.glob('pw/lib/python*/site-packages/playwright/driver/node')[0],W+'/server.js'],env={'PORT':'4175'}); time.sleep(.6)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--ignore-certificate-errors']); c=b.new_context(); c.set_default_timeout(5000); g=c.new_page(); errs=[]; g.on('pageerror',lambda e:errs.append(str(e)))
    def run(x,q=None): q=q or g; q.fill('#cmd',x); q.press('#cmd','Enter'); return q.locator('#log .out').last.inner_text()
    g.goto(B+'/cv-en'); g.goto(B)
    for l,h,n in [('en','help','exit'),('es','ayuda','salir')]:
        run('lang '+l); print(l,'oculto',n not in run(h).split() and n not in g.inner_text('#keys').split(),'| en --all',n in run(h+' --all').split(),'| detalle',repr(run(n+' --help')[:60]))
        g.fill('#cmd',n[:3]); g.press('#cmd','Tab'); print('  Tab no revela',g.input_value('#cmd')==n[:3]); g.fill('#cmd','')
        try: run(n); g.wait_for_timeout(700)
        except Exception as e: assert 'closed' in str(e)
        if g.is_closed(): print('  con historial -> cerrada'); g=c.new_page(); g.goto(B+'/cv-en'); g.goto(B); continue
        print('  con historial -> cerrada:',g.is_closed(),'|',g.locator('#log .out').last.inner_text()[:75])
    print('sigue usable',run('whoami'))
    for how in ('abierta desde otra pagina','pestaña nueva'):
        if how[0]=='a':
            with c.expect_page() as q: g.evaluate("u=>{window.open(u)}",B)
            q=q.value
        else: q=c.new_page(); q.goto(B)
        q.wait_for_selector('#cmd'); q.fill('#cmd','exit')
        try: q.press('#cmd','Enter')
        except Exception as e: assert 'closed' in str(e)
        for _ in range(15):
            if q.is_closed(): break
            time.sleep(.05); g.wait_for_timeout(30)
        print(how,'-> cerrada:',q.is_closed())
    print('errs',errs); b.close()
finally:
    if s: s.terminate()
