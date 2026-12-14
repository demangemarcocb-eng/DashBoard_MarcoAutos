"""Test rapide de l'appli construite (Playwright + Chrome/Chromium).
Lance : python3 tools/test_smoke.py   (sert le dossier sur http://localhost:8765)
Vérifie : création du mot de passe, code de secours, appli vide, onglets, contacts,
mot de passe oublié avec le code, aucune erreur JavaScript.
"""
import http.server, os, re, socketserver, sys, threading
from functools import partial
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', 8765), partial(Quiet, directory=R))
threading.Thread(target=srv.serve_forever, daemon=True).start()
ok = True
def check(name, cond):
    global ok; print(('OK   ' if cond else 'ÉCHEC'), name); ok &= bool(cond)
with sync_playwright() as p:
    exe = os.environ.get('CHROME') or ('/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
    b = p.chromium.launch(executable_path=exe, args=['--no-sandbox'])
    for name, opts in (('ordinateur', {'viewport': {'width': 1400, 'height': 900}}),
                       ('téléphone', {'viewport': {'width': 390, 'height': 844}, 'is_mobile': True, 'has_touch': True})):
        print('--', name)
        pg = b.new_context(**opts).new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('dialog', lambda d: d.accept())
        pg.goto('http://localhost:8765/'); pg.wait_for_timeout(500)
        check('écran de création du mot de passe', pg.is_visible('#lockSetup'))
        pg.fill('#pw1', 'test123'); pg.fill('#pw2', 'test123'); pg.click('#setEmpty'); pg.wait_for_timeout(2500)
        code = pg.inner_text('#codeTxt')
        check('code de secours affiché', re.fullmatch(r'([A-Z2-9]{5}-){3}[A-Z2-9]{5}', code))
        pg.click('#codeChk'); pg.click('#codeOk'); pg.wait_for_timeout(600)
        check('tableau de bord visible', pg.is_visible('#dKpis'))
        check('appli vide', pg.evaluate('DATA.cars.length + DATA.conv.length + DATA.nett.length + DATA.mand.length + DATA.contacts.length') == 0)
        rec = pg.evaluate("localStorage.getItem('ab_app_enc_v1')")
        check('rien en clair dans le stockage', 'test123' not in rec and code.replace('-', '') not in rec)
        pg.evaluate("show('contacts')"); pg.wait_for_timeout(200); pg.click('#addContact'); pg.wait_for_timeout(300)
        check('fiche contact ouverte', pg.is_visible('#kdrawer'))
        pg.evaluate("closeContact()")
        pg.evaluate("lockNow()"); pg.wait_for_timeout(300); pg.click('#pwForgot'); pg.fill('#rc', code.lower()); pg.click('#rcGo'); pg.wait_for_timeout(2500)
        check('mot de passe oublié : code accepté', pg.is_visible('#lockNewPw'))
        check('aucune erreur JavaScript', not errs) or print(errs)
    b.close()
srv.shutdown(); sys.exit(0 if ok else 1)
