"""Construit l'appli VIERGE publiée sur GitHub Pages.

Entrées : src/app_template.html (code de l'appli), src/pwa_head.html (en-tête PWA + sécurité),
src/pwa_sw_register.js (enregistrement du service worker), src/sw.template.js,
node_modules/d3 et node_modules/xlsx (intégrés dans le fichier pour marcher hors ligne).
Sorties : index.html et sw.js à la racine (servis par GitHub Pages).

Aucune donnée n'est intégrée (EMBED = null). Ne jamais mettre de données réelles ici.
"""
import hashlib, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = lambda *a: os.path.join(R, *a)
rd = lambda f: open(p(f), encoding='utf-8').read()

t = rd('src/app_template.html')
for ph in ('__D3__', '__XLSX__', '__EMBED__'):
    if ph not in t: sys.exit(f'Placeholder {ph} absent du modèle')
t = (t.replace('__D3__', rd('node_modules/d3/dist/d3.min.js'))
      .replace('__XLSX__', rd('node_modules/xlsx/dist/xlsx.full.min.js'))
      .replace('__EMBED__', 'null'))
anchor = '<meta name="format-detection"'
t = rd('src/pwa_head.html') + t[t.index(anchor):]
i = t.rindex('</script>'); t = t[:i] + rd('src/pwa_sw_register.js') + t[i:]

# garde-fous : pas de secret ni d'appel réseau ajouté au code de l'appli
app_code = rd('src/app_template.html')
for bad in ('150315', 'ghp_', 'sk-', 'AIza', 'api_key', 'apikey'):
    if bad.lower() in app_code.lower(): sys.exit(f'Refusé : "{bad}" trouvé dans src/app_template.html')
if re.search(r'\bfetch\s*\(|XMLHttpRequest|sendBeacon|WebSocket', app_code): sys.exit("Refusé : appel réseau dans src/app_template.html")

open(p('index.html'), 'w', encoding='utf-8').write(t)
h = hashlib.sha1(t.encode()).hexdigest()[:10]
open(p('sw.js'), 'w', encoding='utf-8').write(rd('src/sw.template.js').replace('__HASH__', h))
print('index.html construit, cache', h)
