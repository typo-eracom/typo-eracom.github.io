"""Génère, pour chaque famille, deux SVG (nom en Regular, « Aa » par style) et un JSON de données.
Seuls des contours de glyphes vectorisés sont exportés : aucun fichier de fonte n'est copié."""
import os, sys, json, re, unicodedata, ctypes, plistlib, collections, secrets, shutil
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
BB = [None]
def grow(b):
    if b: BB[0] = b if BB[0] is None else (min(BB[0][0], b[0]), min(BB[0][1], b[1]), max(BB[0][2], b[2]), max(BB[0][3], b[3]))
H = 100.0  # hauteur commune : de la descendante à l'ascendante
EXT = {}
def vb(key):
    # cadre : de l'ascendante (0) à la descendante (H), élargi seulement si un contour dépasse (overshoot)
    x0, y0, x1, y1 = BB[0] or (0, 0, 1, 1); BB[0] = None
    t, b = min(0.0, y0), max(H, y1); EXT[key] = [round(t, 1), round(b, 1)]
    return f'viewBox="{x0:.1f} {t:.1f} {x1 - x0:.1f} {b - t:.1f}"'

ROOT = sys.argv[2] if len(sys.argv) > 2 else os.environ["TYPOTHEQUE"]
OUT = sys.argv[1]  # usage : python outils/generer_svg.py typotheque /chemin/vers/Eracom_Typotheque_v4_0
shutil.rmtree(os.path.join(OUT, "svg"), ignore_errors=True)
os.makedirs(os.path.join(OUT, "svg"))
UTILISES = set()
def anonyme():
    """Nom de fichier aléatoire : on ne devine pas quelle fonte est dans quel SVG."""
    while True:
        n = secrets.token_hex(8) + ".svg"
        if n not in UTILISES: UTILISES.add(n); return n
SUB = {"2. Scriptes", "3. Sérifs", "4. Slab-Sérifs", "5. Sans-Sérifs"}

libc = ctypes.CDLL("libc.dylib")
libc.getxattr.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint32, ctypes.c_int]; libc.getxattr.restype = ctypes.c_ssize_t
N = b"com.apple.metadata:_kMDItemUserTags"
def tags(p):
    n = libc.getxattr(p.encode(), N, None, 0, 0, 0)
    if n <= 0: return []
    b = ctypes.create_string_buffer(n); libc.getxattr(p.encode(), N, b, n, 0, 0)
    return [unicodedata.normalize("NFC", x.split("\n")[0]) for x in plistlib.loads(b.raw)]

def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

# familles = dossiers de niveau famille
families = []
for cat in sorted(os.listdir(ROOT)):
    cp = os.path.join(ROOT, cat)
    if not os.path.isdir(cp) or cat.startswith("."): continue
    cat = unicodedata.normalize("NFC", cat)
    subs = [os.path.join(cat, s) for s in sorted(os.listdir(cp)) if os.path.isdir(os.path.join(cp, s))] if cat in SUB else [cat]
    for sc in subs:
        for f in sorted(os.listdir(os.path.join(ROOT, sc))):
            fp = os.path.join(ROOT, sc, f)
            if os.path.isdir(fp): families.append(os.path.join(sc, f))

class Shaper:
    def __init__(self, path):
        self.tt = TTFont(path, lazy=True)
        self.upem = self.tt["head"].unitsPerEm
        self.gs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        blob = hb.Blob.from_file_path(path)
        self.hbf = hb.Font(hb.Face(blob))
        self.cmap = self.tt.getBestCmap() or {}
        def ext(chars, top):
            v = []
            for ch in chars:
                g = self.cmap.get(ord(ch))
                if g:
                    bp = BoundsPen(self.gs); self.gs[g].draw(bp)
                    if bp.bounds: v.append(bp.bounds[3] if top else bp.bounds[1])
            return (max(v) if top else min(v)) if v else None
        self.asc = ext("bdhkl", True) or ext("HIE", True) or self.tt["hhea"].ascent
        self.desc = ext("gjpqy", False) or self.tt["hhea"].descent
        self.k = H / (self.asc - self.desc)
    def has(self, text): return all(ord(c) in self.cmap or c == " " for c in text)
    def path(self, text, x0=0.0, scale=None):
        scale = scale or self.k; ty = self.asc * scale
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
        hb.shape(self.hbf, buf, {"kern": True, "liga": True})
        d = []; x = 0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            name = self.order[info.codepoint]
            pen = SVGPathPen(self.gs, ntos=lambda v: str(round(v, 1)).rstrip("0").rstrip("."))
            t = TransformPen(pen, (scale, 0, 0, -scale, x0 + (x + pos.x_offset) * scale, ty - pos.y_offset * scale))
            self.gs[name].draw(t)
            bp = BoundsPen(self.gs); self.gs[name].draw(TransformPen(bp, (scale, 0, 0, -scale, x0 + (x + pos.x_offset) * scale, ty - pos.y_offset * scale))); grow(bp.bounds)
            if pen.getCommands(): d.append(pen.getCommands())
            x += pos.x_advance
        return " ".join(d), x * scale

MOTS = [(r"(extra|ultra)black|fat", 900), (r"(extra|ultra)bold", 800), (r"(semi|demi)bold", 600), (r"black|heavy", 900), (r"bold", 700),
        (r"medium", 500), (r"(extra|ultra)light", 200), (r"hairline|thin", 100), (r"(semi|demi)light|light", 300), (r"book|regular|plain|roman|normal", 400)]
def graisses(path):
    # niveaux de graisse (100–900) : d'abord le nom du style, sinon usWeightClass ; plage de l'axe wght pour les variables
    t = TTFont(path, lazy=True)
    if "fvar" in t:
        for a in t["fvar"].axes:
            if a.axisTag == "wght":
                return {min(900, x) for x in range(int(-(-a.minValue // 100) * 100), int(a.maxValue // 100 * 100) + 1, 100)} or {round(a.defaultValue / 100) * 100}
    n = t["name"]; g = lambda i: (n.getDebugName(i) or "")
    fam = g(16) or g(1); st = re.sub(r"[\s_-]", "", (g(17) or g(2)) + " " + g(4).replace(fam, "").replace(fam.replace(" ", ""), "")).lower()
    for motif, v in MOTS:
        if re.search(motif, st): return {v}
    w = t["OS/2"].usWeightClass if "OS/2" in t else 400
    if w < 10: w *= 100
    return {min(900, max(100, round(w / 100) * 100))}

def propre(s):
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", s); s = re.sub(r"([A-Za-z])(\d)|(\d)([A-Za-z])", lambda m: (m[1] or m[3]) + " " + (m[2] or m[4]), s); s = re.sub(r"[-_]+", " ", s)
    s = re.sub(r"(?i)\b(extra|ultra|semi|demi)(bold|light|black|condensed|expanded)\b", r"\1 \2", s)
    return " ".join(w[:1].upper() + w[1:] for w in s.split())
def styles(path):
    # noms de styles propres (sous-famille, instances des variables) : proposés dans la recherche, jamais affichés
    t = TTFont(path, lazy=True); n = t["name"]; s = set()
    if "fvar" in t:
        for inst in t["fvar"].instances:
            nm = n.getDebugName(inst.subfamilyNameID)
            if nm: s.add(propre(nm))
    sub = (n.getDebugName(17) or n.getDebugName(2) or "").strip()
    if sub: s.add(propre(sub))
    return s

def designers(path):
    # noms de designers (name ID 9) tels que livrés dans les fichiers ; proposés dans la recherche, jamais affichés
    def noms(v):
        v = v.replace("Luc(as)", "Lucas").replace("Luc[as]", "Lucas").replace("\u2019", "'")
        v = re.sub(r"https?://\S+|\(www\.[^)]*\)|\([^)]*\)", "", v)
        v = re.sub(r"\b(Latin|Greek|Cyrillic) by\b|designed by|Libre Franklin", ",", v)
        v = v.replace("The Public Sans project authors", "").replace("Village Type and Design", "Village Type & Design").replace("Altiplano Typefaces", "Altiplano")
        out = []
        for p in re.split(r",|\.\s(?=Greek|Cyrillic|Libre)|\.$| and | with | after |/|\|", v):
            p = " ".join(p.split()).strip(" .")
            if p and p != "Hessen" and len(p) > 2: out.append(p)
        return out
    s = set()
    for r in TTFont(path, lazy=True)["name"].names:
        if r.nameID == 9:
            try: s.update(noms(r.toUnicode()))
            except Exception: pass
    return s

def info(path):
    t = TTFont(path, lazy=True)
    n = t["name"]; os2 = t["OS/2"] if "OS/2" in t else None
    g = lambda i: (n.getDebugName(i) or "").strip()
    ital = bool(os2 and os2.fsSelection & 1) or "italic" in (g(17) or g(2)).lower() or "oblique" in (g(17) or g(2)).lower()
    return {"style": g(4) or os.path.basename(path), "sub": g(17) or g(2), "ps": g(6),
            "w": os2.usWeightClass if os2 else 400, "wd": os2.usWidthClass if os2 else 5, "it": ital, "var": "fvar" in t}

data = []
for fam in families:
    fpath = os.path.join(ROOT, fam); name = fam.split("/")[-1]
    ftags = tags(fpath)
    files = []
    for dp, dns, fns in os.walk(fpath):
        dns.sort()
        for fn in sorted(fns):
            if fn.lower().endswith((".otf", ".ttf")) and os.path.basename(dp) in ("Desktop", "Variable"):
                files.append(os.path.join(dp, fn))
    cuts = {}; ot = set()
    infos = {p: info(p) for p in files}
    anystatic = any(not v["var"] for v in infos.values())
    for p in files:
        i = infos[p]
        for t in tags(p):
            if t.startswith("é_OT_"): ot.add(t)
        if i["var"] and anystatic: continue
        key = i["ps"] or i["style"]
        if key in cuts and cuts[key]["path"].lower().endswith(".otf"): continue
        cuts[key] = dict(i, path=p)
    cuts = sorted(cuts.values(), key=lambda c: (os.path.relpath(c["path"], fpath).split("/")[0] if fam.startswith("7.") else "", c["wd"], c["w"], c["it"], c["style"]))
    if not cuts: print("!! aucune coupe", fam); continue
    BAD = r"mono|display|screen|caption|smtext|subhead|headline|piccolo|condensed|compressed|extended|outline|shaded|alt|caps|picto|informal|irregular|slab|serif|code|flex|144pt|72pt"
    if not fam.startswith(("3.", "4.")): BAD += "|antiqua"
    def key(c):
        st = c["style"] + " " + os.path.basename(c["path"])
        bad = len(re.findall(BAD, st.replace(name, ""), re.I))
        exact = c["sub"].strip().lower() in ("regular", "roman", "book", "normal", "plain", "text", "reg", "rg") or bool(re.search(r"(Plain|Regular|Roman)$", c["style"]))
        return (c["it"], bad, not exact, abs(c["wd"] - 5), abs(c["w"] - 400), len(c["style"]))
    reg = min(cuts, key=key)
    s = slug(name)
    # SVG du nom
    sh = Shaper(reg["path"]); sc = sh.k
    text = name if sh.has(name) else None
    if not text:
        text = "".join(chr(c) for c in sorted(sh.cmap) if 0x21 <= c < 0x7F)[:8] or "".join(chr(c) for c in list(sh.cmap)[:8])
    BB[0] = None
    d, w = sh.path(text, 0, sc)
    asc = sh.tt["hhea"].ascent * sc; desc = -sh.tt["hhea"].descent * sc
    svgnom = anonyme()
    open(os.path.join(OUT, "svg", svgnom), "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" {vb('nom')}><path d="{d}"/></svg>')
    # un SVG « Aa » par coupe ; cadre vertical commun à toute la famille pour garder la même ligne de base
    rendus = []
    for c in cuts:
        try: shc = Shaper(c["path"])
        except Exception as e: print("!!", c["path"], e); continue
        t = "Aa" if shc.has("Aa") else ("AA" if shc.has("AA") else (text[:2] if shc.has(text[:2]) else None))
        if not t: continue
        BB[0] = None
        dd, ww = shc.path(t, 0, shc.k)
        bx = BB[0] or (0, 0, 1, 1); BB[0] = None
        rendus.append((c["style"], dd, bx, os.path.basename(c["path"])))
    if rendus:
        top = min(0.0, min(r[2][1] for r in rendus)); bot = max(H, max(r[2][3] for r in rendus))
    else:
        top, bot = 0.0, H
    EXT["aa"] = [round(top, 1), round(bot, 1)]
    aa = []
    for i, (style, dd, bx, fichier) in enumerate(rendus, 1):
        fn = anonyme()
        open(os.path.join(OUT, "svg", fn), "w").write(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{bx[0]:.1f} {top:.1f} {bx[2] - bx[0]:.1f} {bot - top:.1f}"><path id="g" d="{dd}"/></svg>')
        aa.append({"style": style, "svg": fn, "fichier": fichier, "vb": [round(bx[0], 1), round(top, 1), round(bx[2] - bx[0], 1), round(bot - top, 1)]})
    data.append({"nom": name, "slug": s, "svgnom": svgnom, "chemin": fam, "tags": sorted(set(t for t in ftags if not t.startswith("é_Typo")) | ot),
                 "cadre": dict(EXT), "aa": aa, "coupes": [c["style"] for c in cuts], "graisses": sorted(set().union(*(graisses(p) for p in files))), "styles": sorted(set().union(*(styles(p) for p in files))), "designers": sorted(set().union(*(designers(p) for p in files))), "regular": reg["style"], "texte": text})
    print("ok", name, len(cuts), flush=True)
json.dump(data, open(os.path.join(OUT, "familles.json"), "w"), ensure_ascii=False, indent=1)
