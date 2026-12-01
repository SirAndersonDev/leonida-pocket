"""Versiona i file statici di app/ prima della pubblicazione su GitHub Pages.

- Calcola un'impronta (sha256, 10 caratteri) di ogni file e la scrive nella pagina
  (`const VER = {}, VERSIONE = ""`): la pagina chiede ogni file con ?v=<impronta>.
- Aggiunge ?v= anche ai file citati direttamente nell'HTML (sfondo, copertina).
- Scrive app/versione.json con l'impronta complessiva: la pagina aperta la confronta e si ricarica se è cambiata.

Uso: python .github/versiona.py app
"""
import hashlib, json, pathlib, re, sys

app = pathlib.Path(sys.argv[1])
pagina = app / "index.html"
ver = {}
for f in sorted(app.rglob("*")):
    if f.is_file() and f.name not in ("index.html", "versione.json"):
        ver[f.relative_to(app).as_posix()] = hashlib.sha256(f.read_bytes()).hexdigest()[:10]

html = pagina.read_text(encoding="utf-8")
tutto = hashlib.sha256((html + json.dumps(ver, sort_keys=True)).encode()).hexdigest()[:10]

segnaposto = 'const VER = {}, VERSIONE = "";'
if html.count(segnaposto) != 1:
    sys.exit("versiona.py: segnaposto VER non trovato in index.html")
html = html.replace(segnaposto, f"const VER = {json.dumps(ver, separators=(',', ':'))}, VERSIONE = {json.dumps(tutto)};")

# file citati negli attributi dell'HTML (src, srcset, href, content)
def attr(m):
    nomi = re.sub(r"(?<![\w./-])([\w./-]+\.(?:webp|jpg|png|svg|json))(?=[\s,]|$)",
                  lambda n: f"{n.group(1)}?v={ver[n.group(1)]}" if n.group(1) in ver else n.group(1), m.group(2))
    return f'{m.group(1)}="{nomi}"'
html = re.sub(r'\b(src|srcset|href|content)="([^"]*)"', attr, html)

pagina.write_text(html, encoding="utf-8", newline="")
(app / "versione.json").write_text(json.dumps({"v": tutto}), encoding="utf-8")
print(f"versione {tutto}: {len(ver)} file versionati")
