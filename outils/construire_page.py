"""Construit index.html à partir de contenu/*.md (un fichier par page du menu) et de typotheque/familles.json.
Usage : python outils/construire_page.py   (depuis la racine du dépôt ; nécessite le module markdown)"""
import os, re, json, html
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists"])

FINE = "\u202f"  # espace fine insécable

def texte(t):
    """Microtypographie française sur un fragment de texte (hors balises et code)."""
    t = t.replace("...", "\u2026")
    t = re.sub(r"\u2009?([«»:;!?])\u2009?", lambda m: m.group(0).replace("\u2009", " "), t)
    t = re.sub(r"^[ \u00a0]?([:;!?])(?=\s|$)", FINE + r"\1", t)
    t = re.sub(r"(\w)'", "\\1\u2019", t)
    t = re.sub(r'"([^"<>]+)"', "\u00ab" + FINE + r"\1" + FINE + "\u00bb", t)
    t = re.sub(r"«[ \u00a0\u202f]*", "«" + FINE, t); t = re.sub(r"[ \u00a0\u202f]*»", FINE + "»", t)
    t = re.sub(r"([\w\)\u00bb*])[ \u00a0]?([:;!?])(?=[\s<]|$)", r"\1" + FINE + r"\2", t)
    return t

def microtypo(h):
    parts = re.split(r"(<pre>.*?</pre>|<code>.*?</code>|<[^>]+>|&#?\w+;)", h, flags=re.S)
    return "".join(x if x.startswith(("<", "&")) and x.endswith((">", ";")) else texte(x) for x in parts)

def notes(h):
    """Les paragraphes « Attention… » en gras et les citations (> …) deviennent des notes dans la colonne de droite,
    qui restent visibles (sticky) le long de leur sous-partie (du ### jusqu'au ### suivant)."""
    morceaux = re.split(r"(<h3>.*?</h3>)", h)
    out = []
    for m in morceaux:
        # notes : paragraphes « Attention… » en gras, ou citations markdown (> texte)
        NOTE = r"<p><strong>(Attention.*?)</strong></p>\s*|<blockquote>\s*<p>(.*?)</p>\s*</blockquote>\s*"
        ns = [a or b for a, b in re.findall(NOTE, m, flags=re.S)]
        if ns and not m.startswith("<h3>"):
            reste = re.sub(NOTE, "", m, flags=re.S)
            aside = "".join(f'<div class="note">{n}</div>' for n in ns)
            m = f'<div class="avec-notes"><aside class="notes"><div class="pile">{aside}</div></aside>{reste}</div>'
        out.append(m)
    return "".join(out)

def md(name):
    MD.reset()
    return microtypo(MD.convert(open(os.path.join(ROOT, "contenu", name + ".md")).read()))

def slug(t):
    t = re.sub(r"<[^>]+>", "", t).lower()
    t = "".join(c for c in __import__("unicodedata").normalize("NFD", t) if not __import__("unicodedata").combining(c))
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")

def section(sid):
    """Une page = un fichier contenu/<page>.md.
    Chaque titre « ## » devient une partie : titre numéroté + entrée du sommaire dans la marge de gauche
    (ancre #<page>-<titre>, par ex. #installation-desinstallation). Le texte avant le premier ## est une intro sans titre.
    Les « ### » sont les intertitres à l'intérieur d'une partie."""
    morceaux = re.split(r"<h2>(.*?)</h2>", md(sid))
    intro, paires = morceaux[0].strip(), list(zip(morceaux[1::2], morceaux[2::2]))
    ents = [(f"{sid}-{slug(x)}", x) for x, _ in paires]
    nav = "".join(f'<a href="#{a}">{i}. {x}</a>' for i, (a, x) in enumerate(ents, 1)) if len(ents) > 1 else ""
    body = (f'<article id="{sid}-intro">{notes(intro)}</article>' if intro else "") + "".join(
        f'<article id="{a}"><h2><span class="num">{i}.</span>{x}</h2>{notes(c)}</article>' for i, ((a, x), (_, c)) in enumerate(zip(ents, paires), 1))
    return f'<section id="{sid}" class="page" hidden><nav class="sous">{nav}</nav>{body}</section>'

# pages du menu, dans l'ordre : (fichier contenu/<id>.md, titre du menu)
SECTIONS = [("installation", "Installation"), ("usage", "Usage"), ("charte", "Charte"), ("support", "Support")]

ORDRE = ["é_Cla_Hst", "é_Cla_Squ", "é_Cla_Gra", "é_Cla_Env", "é_For", "é_Lic", "é_Set", "é_Fdr", "é_OT", "é_Cou", "é_Sty", "é_Nom", "é_Des"]
TITRES = {"é_Cla_Hst": "Classification historique", "é_Cla_Squ": "Squelette", "é_Cla_Gra": "Graisse", "é_Cla_Env": "Enveloppe",
          "é_For": "Format", "é_Lic": "Licence", "é_Set": "Character set", "é_Fdr": "Fonderie", "é_OT": "OpenType", "é_Cou": "Style", "é_Sty": "Forme", "é_Nom": "Style", "é_Des": "Designer"}

TEMPLATE = open(os.path.join(ROOT, "outils", "modele.html")).read()
pages = "".join(section(sid) for sid, _ in SECTIONS)
menu = "".join(f'<a href="#{sid}">{t}</a>' for sid, t in SECTIONS)
out = (TEMPLATE.replace("{{MENU}}", menu).replace("{{PAGES}}", pages)
       .replace("{{GROUPES}}", json.dumps([[g, TITRES[g]] for g in ORDRE], ensure_ascii=False))
       .replace("{{VERSION}}", __import__("hashlib").sha1(open(os.path.join(ROOT, "typotheque", "familles.json"), "rb").read()).hexdigest()[:8]))
open(os.path.join(ROOT, "index.html"), "w").write(out)
print("index.html :", len(out), "octets")
