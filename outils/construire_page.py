"""Construit index.html à partir de contenu/*.md (un fichier par page du menu) et de typotheque/familles.json.
Usage : python outils/construire_page.py   (depuis la racine du dépôt ; nécessite le module markdown)"""
import os, re, json, html
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "attr_list"])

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

NOTE_SRC = re.compile(r"^:::[ \t]*(.*?)[ \t]*\n(.*?)\n:::[ \t]*$", re.M | re.S)
NOTE_HTML = re.compile(r'<div class="note">.*?</div>\s*', re.S)

def note(m):
    """::: Titre (facultatif)  /  contenu markdown  /  :::  →  note pour la colonne de droite."""
    titre, corps = m.group(1), m.group(2)
    t = f'<span class="titre">{markdown.markdown(titre)[3:-4]}</span>' if titre else ""
    return f'\n\n<div class="note">{t}{markdown.markdown(corps, extensions=["sane_lists"])}</div>\n\n'

def notes(h):
    """Les notes d'une partie (blocs ::: … :::) vont dans la colonne de droite, et y restent visibles (sticky)
    le long de leur sous-partie (du ### jusqu'au ### suivant)."""
    out = []
    for m in re.split(r"(<h3[^>]*>.*?</h3>)", h):
        ns = NOTE_HTML.findall(m)
        if ns and not m.startswith("<h3"):
            m = f'<div class="avec-notes"><aside class="notes"><div class="pile">{"".join(ns)}</div></aside>{NOTE_HTML.sub("", m)}</div>'
        out.append(m)
    return "".join(out)

def md(name):
    MD.reset()
    src = NOTE_SRC.sub(note, open(os.path.join(ROOT, "contenu", name + ".md")).read())
    # liste écrite juste sous une ligne de texte (sans ligne vide) : markdown ne la reconnaît pas ;
    # on insère la ligne vide nécessaire et on marque le paragraphe pour qu'il reste collé à la liste
    src = "".join(p if p.startswith("```") else re.sub(r"(?m)^(?![-*+] |\d+\. )([^\s|>#:][^\n]*)\n(?=[-*+] |\d+\. )", r"\1\n{: .serre}\n\n", p)
                  for p in re.split(r"(```.*?```)", src, flags=re.S))
    # une ligne vide sous un intertitre ### dans le .md = une ligne vide sous l'intertitre sur le site
    src = re.sub(r"(?m)^(#{3,6} [^\n{]+?)[ \t]*\n(?=[ \t]*\n)", r"\1 {: .aere}\n", src)
    h = MD.convert(src)
    # liste numérotée qui reprend après un bloc (code, image…) : 2., 3.… gardent leur vrai numéro
    h = re.sub(r'<ol start="(\d+)">', lambda m: f'<ol start="{m[1]}" style="counter-reset:n {int(m[1]) - 1}">', h)
    # liens externes (Télécharger, Font Goggles…) : ouverts dans un nouvel onglet ; les ancres internes (#…) restent dans la page
    h = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)
    return microtypo(h)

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
    if sid == "charte":
        # Charte : les points de chaque partie sont numérotés 1.1, 1.2… (le sommaire reste 1, 2, 3)
        def sous(i, c):
            n = iter(range(1, 999))
            c = re.sub(r"<ul>", '<ul class="num-sec">', c)
            return re.sub(r'(<ul class="num-sec">\s*(?:<li>.*?</li>\s*)+</ul>)',
                          lambda m: re.sub(r"<li>", lambda _: f'<li><span class="n">{i}.{next(n)}</span>', m[1]), c, flags=re.S)
        paires = [(x, sous(i, c)) for i, (x, c) in enumerate(paires, 1)]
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
