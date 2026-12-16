"""Construit index.html à partir de contenu/*.md et de typotheque/familles.json.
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

def md(name):
    MD.reset()
    return microtypo(MD.convert(open(os.path.join(ROOT, "contenu", name + ".md")).read()))

def section(sid, title, parts):
    nav = "".join(f'<a href="#{sid}-{p}">{t}</a>' for p, t in parts) if len(parts) > 1 else ""
    body = "".join(f'<article id="{sid}-{p}"><h2>{t}</h2>{md(p)}</article>' for p, t in parts)
    return f'<section id="{sid}" class="page" hidden><nav class="sous">{nav}</nav>{body}</section>'

SECTIONS = [
    ("installation", "Installation", [("prerequis", "Prérequis"), ("installation", "Installation"), ("previsualisation", "Prévisualisation"), ("activation", "Activation"), ("desinstallation", "Désinstallation")]),
    ("usage", "Usage", [("terminologie", "Terminologie"), ("licenses", "Licenses"), ("formats", "Formats"), ("arborescence", "Arborescence"), ("webfonts", "Webfonts"), ("assemblage", "Assemblage"), ("tags", "Tags"), ("log", "Log")]),
    ("charte", "Charte", [("charte", "Charte")]),
    ("support", "Support", [("support", "Support")]),
]

ORDRE = ["é_Cla_Hst", "é_Cla_Squ", "é_Cla_Gra", "é_Cla_Env", "é_For", "é_Lic", "é_Set", "é_Fdr", "é_OT", "é_Cou", "é_Sty", "é_Nom", "é_Des"]
TITRES = {"é_Cla_Hst": "Classification historique", "é_Cla_Squ": "Squelette", "é_Cla_Gra": "Graisse", "é_Cla_Env": "Enveloppe",
          "é_For": "Format", "é_Lic": "Licence", "é_Set": "Jeu de caractères", "é_Fdr": "Fonderie", "é_OT": "OpenType", "é_Cou": "Coupe", "é_Sty": "Forme", "é_Nom": "Style", "é_Des": "Designer"}

TEMPLATE = open(os.path.join(ROOT, "outils", "modele.html")).read()
pages = "".join(section(*s) for s in SECTIONS)
menu = "".join(f'<a href="#{sid}">{t}</a>' for sid, t, _ in SECTIONS)
out = (TEMPLATE.replace("{{MENU}}", menu).replace("{{PAGES}}", pages)
       .replace("{{GROUPES}}", json.dumps([[g, TITRES[g]] for g in ORDRE], ensure_ascii=False))
       .replace("{{VERSION}}", __import__("hashlib").sha1(open(os.path.join(ROOT, "typotheque", "familles.json"), "rb").read()).hexdigest()[:8]))
open(os.path.join(ROOT, "index.html"), "w").write(out)
print("index.html :", len(out), "octets")
