"""Build the game: sugar-corners.html (the game) + ll_backend.js (Firebase) in one page.
Usage: python3 build_standalone.py [firebase_config.json]
Writes build/game.html (not committed), which the Android app packages.
The website no longer serves the game: playlemonlyfe.com is a landing page (site-pages-build.py)."""
import sys, os, json
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(D, 'sugar-corners.html')).read()
cfg = 'null'
if len(sys.argv) > 1:
    cfg = json.dumps(json.load(open(sys.argv[1])))

opts = json.load(open(os.path.join(D, 'site_options.json')))
server_js = '<script>window.LL_SERVER=%s;</script>' % ('true' if opts.get('serverNights') else 'false')
shim = open(os.path.join(D, 'll_backend.js')).read()
head = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="theme-color" content="#f7d538">'
        '<link rel="icon" href="data:image/svg+xml,%3Csvg%20xmlns=%22http://www.w3.org/2000/svg%22%20viewBox=%220%200%2064%2064%22%3E%3Crect%20x=%222%22%20y=%222%22%20width=%2260%22%20height=%2260%22%20rx=%2214%22%20fill=%22%23f7d538%22%20stroke=%22%232e2600%22%20stroke-width=%224%22/%3E%3Cg%20transform=%22translate%2832%2032%29%22%20stroke=%22%232e2600%22%20fill=%22none%22%3E%3Ccircle%20r=%2222%22%20fill=%22%23fff6c2%22%20stroke-width=%224%22/%3E%3Ccircle%20r=%2215%22%20stroke-width=%222.5%22/%3E%3Cpath%20d=%22M0-15V15M-15%200H15M-10.6-10.6L10.6%2010.6M10.6-10.6L-10.6%2010.6%22%20stroke-width=%222.5%22/%3E%3C/g%3E%3C/svg%3E">'
        '<style>[hidden]{display:none!important}body{margin:0}</style></head><body>')
body = f'<script>window.LL_FIREBASE={cfg};</script>' + server_js + f'<script>{shim}</script>' + src + '</body></html>'
out = head + body
OUT = os.path.join(D, '..', 'build')
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'game.html'), 'w').write(out)  # the app copies this in (app/scripts/copy-web.js)
print('ok', len(out)//1024, 'KB', 'config' if cfg != 'null' else 'NO CONFIG (test backend only)')
