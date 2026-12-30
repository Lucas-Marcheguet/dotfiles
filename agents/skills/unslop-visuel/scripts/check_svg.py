#!/usr/bin/env python3
"""Cherche les tics d'IA et les erreurs de texte dans un SVG (ou un HTML qui en contient).

Usage : python3 check_svg.py dessin.svg [--ok tic[,tic]] [--json]
Sortie : 0 = rien, 1 = au moins une ERREUR ou deux TIC non acceptés, 2 = fichier illisible.
Bibliothèque standard seulement. Avec Playwright et un navigateur, mesure aussi les textes.
"""
import argparse, colorsys, json, os, re, shutil, sys, unicodedata
from collections import Counter
from pathlib import Path

TAILWIND = set("""0f172a 1e293b 334155 475569 64748b 94a3b8 cbd5e1 e2e8f0 f1f5f9 f8fafc
111827 1f2937 374151 4b5563 6b7280 9ca3af d1d5db e5e7eb f3f4f6 f9fafb
3b82f6 2563eb 60a5fa 1e3a8a 8b5cf6 7c3aed 6d28d9 4c1d95 a78bfa 6366f1 4f46e5 1e1b4b
f59e0b fbbf24 fde68a d97706 10b981 059669 34d399 ef4444 f43f5e ec4899 f472b6 22d3ee 06b6d4 38bdf8""".split())
POLICES = {"inter", "roboto", "arial", "helvetica", "system-ui", "sans-serif", "poppins",
           "space grotesk", "jetbrains mono", "instrument serif", "geist"}


def attrs(tag):
    d = {k.lower(): v for k, _, v in re.findall(r'([\w:-]+)\s*=\s*(["\'])(.*?)\2', tag, re.S)}
    for part in d.get("style", "").split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            d[k.strip().lower()] = v.strip()
    return d


def num(v, default=0.0):
    m = re.match(r"\s*(-?\d*\.?\d+)", str(v or ""))
    return float(m.group(1)) if m else default


def couleurs(s):
    out = []
    for h in re.findall(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", s):
        h = h.lower()
        out.append("".join(c * 2 for c in h) if len(h) == 3 else h)
    return out


def hls(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    t, l, s = colorsys.rgb_to_hls(r, g, b)
    return t * 360, l, s


def analyser(src):
    """Contrôles sur le code. Renvoie une liste (niveau, nom, message)."""
    r = []
    blocs = re.findall(r"<svg\b.*?</svg>", src, re.S | re.I)
    svg = "\n".join(blocs)
    code = re.sub(r"<!--.*?-->", "", svg, flags=re.S)
    tic = lambda nom, msg: r.append(("TIC", nom, msg))

    vb = re.search(r'viewBox\s*=\s*["\']([^"\']+)', code)
    x0, y0, W, H = ([float(v) for v in re.split(r"[\s,]+", vb.group(1).strip())] if vb else (0, 0, 800, 600))

    cols = Counter(couleurs(code))
    tw = [c for c in cols if c in TAILWIND]
    if len(tw) >= 3:
        tic("palette-tailwind", f"{len(tw)} couleurs Tailwind : " + ", ".join("#" + c for c in tw[:6]))
    violets = [c for c in cols if 238 <= hls(c)[0] <= 290 and hls(c)[2] > .3 and .1 < hls(c)[1] < .85]
    if violets:
        tic("violet", "violet ou indigo : " + ", ".join("#" + c for c in violets[:4]))
    teintes = {round(hls(c)[0] / 30) % 12 for c in cols if hls(c)[2] > .35 and .2 < hls(c)[1] < .8}
    if len(teintes) >= 5:
        tic("arc-en-ciel", f"{len(teintes)} familles de teintes vives : que signifie chacune ?")

    ids = set(re.findall(r'<(?:linear|radial)Gradient\b[^>]*\bid\s*=\s*["\']([^"\']+)', code))
    rects = [attrs(t) for t in re.findall(r"<rect\b[^>]*>", code)]
    for a in rects:
        plein = lambda v, tot: str(v or "").strip() == "100%" or num(v) >= .95 * tot
        m = re.match(r"url\(#([^)]+)\)", a.get("fill", ""))
        if m and m.group(1) in ids and plein(a.get("width"), W) and num(a.get("height")) >= .5 * H:
            tic("fond-degrade", "dégradé sur tout le fond")
            break
    if re.search(r"feGaussianBlur|feDropShadow|drop-shadow|blur\(", code):
        tic("halo-ou-flou", "flou, ombre portée ou lueur")

    arrondis = [a for a in rects if num(a.get("rx") or a.get("ry")) >= 5]
    grands = [a for a in rects if num(a.get("width")) > 30 and num(a.get("height")) > 15]
    if len(arrondis) >= 3 and len(arrondis) >= .5 * max(1, len(grands)):
        tic("arrondis-partout", f"{len(arrondis)} rectangles arrondis")
    tailles = Counter((num(a.get("width")), num(a.get("height"))) for a in grands
                      if num(a.get("width")) > .08 * W and num(a.get("height")) > .05 * H)
    if tailles and tailles.most_common(1)[0][1] >= 4:
        (w, h), n = tailles.most_common(1)[0]
        tic("boites-identiques", f"{n} boîtes de {w:g} x {h:g}")

    petits = [a for a in (attrs(t) for t in re.findall(r"<circle\b[^>]*>", code))
              if 0 < num(a.get("r")) <= .004 * W]
    if len(petits) >= 15 and len({a.get("cy") for a in petits}) > .7 * len(petits):
        tic("ciel-etoile", f"{len(petits)} petits points dispersés")

    textes = []
    for m in re.finditer(r"<text\b([^>]*)>(.*?)</text>", code, re.S):
        a = attrs("<text" + m.group(1) + ">")
        textes.append((a, re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(2))).strip()))
    for a, t in textes:
        if a.get("text-anchor") == "middle" and abs(num(a.get("x")) - (x0 + W / 2)) < .03 * W \
                and num(a.get("y")) - y0 < .17 * H:
            tic("titre-centre", f"titre centré en haut : « {t[:40]} »")
            break
    if any(num(a.get("letter-spacing")) >= 2 and len(t) > 3 for a, t in textes):
        tic("capitales-espacees", "texte aux lettres très espacées")
    if any(re.search(r"\S \u00b7 \S", t) for _, t in textes):
        tic("points-medians", "informations jointes par « · »")
    if any(unicodedata.category(c) == "So" and c not in "°©®™№" for _, t in textes for c in t):
        tic("emoji", "emoji ou pictogramme dans le texte")

    fams = re.findall(r'font-family\s*[:=]\s*["\'\s]*([^;"\'>}]+)', code)
    premieres = {f.split(",")[0].strip(" '\"").lower() for f in fams}
    if textes and not fams:
        tic("police-par-defaut", "aucune police choisie")
    elif premieres & POLICES:
        tic("police-par-defaut", "police réflexe : " + ", ".join(sorted(premieres & POLICES)))

    traits = Counter(re.findall(r'stroke-width\s*[:=]\s*["\']?([\d.]+)', code))
    if sum(traits.values()) >= 8 and len(traits) == 1:
        tic("trait-unique", f"une seule épaisseur de trait ({next(iter(traits))})")
    if textes:
        mots = set(re.findall(r"[a-z]+", " ".join(t for _, t in textes).lower()))
        if len(mots & {"the", "and", "how", "with", "from", "to", "view", "flow", "network", "works"}) >= 2:
            tic("texte-anglais", "textes en anglais")
    return r


def mesurer(chemin, src):
    """Mesure réelle des textes dans un navigateur. None si impossible."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None
    js = """() => [...document.querySelectorAll('svg')].flatMap((s, k) => {
      const f = s.getBoundingClientRect(), vb = s.viewBox.baseVal;
      const u = vb && vb.width ? f.width / vb.width : 1;
      return [...s.querySelectorAll('text')].filter(t => t.textContent.trim()).map(t => {
        const b = t.getBoundingClientRect(), c = getComputedStyle(t);
        return {k, t: t.textContent.trim().replace(/\\s+/g,' ').slice(0,40), x:b.left-f.left, y:b.top-f.top,
          w:b.width, h:b.height, W:f.width, H:f.height, fs:parseFloat(c.fontSize)*u, rot:!!t.closest('[transform*=rotate]')}})})"""
    exe = next((p for p in map(shutil.which, ("google-chrome", "chromium", "chromium-browser")) if p), None)
    mac = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    exe = exe or (mac if os.path.exists(mac) else None)
    try:
        with sync_playwright() as p:
            for opts in ({}, {"executable_path": exe} if exe else None):
                if opts is None:
                    return None
                try:
                    nav = p.chromium.launch(**opts)
                    break
                except Exception:
                    nav = None
            if nav is None:
                return None
            page = nav.new_page(viewport={"width": 1200, "height": 900}, java_script_enabled=True)
            page.route("**/*", lambda rt: rt.abort() if rt.request.url.startswith("http") else rt.continue_())
            if chemin.suffix.lower() == ".svg":
                corps = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>", "", src, flags=re.S)
                page.set_content("<style>body{margin:0}svg{width:1200px;height:auto;display:block}</style>" + corps)
            else:
                page.goto(chemin.resolve().as_uri())
            t = page.evaluate(js)
            nav.close()
    except Exception:
        return None
    r = []
    for a in t:
        if a["x"] < -1 or a["y"] < -1 or a["x"] + a["w"] > a["W"] + 1 or a["y"] + a["h"] > a["H"] + 1:
            r.append(("ERREUR", "texte-coupe", f"« {a['t']} » sort du cadre"))
        if a["fs"] < 10:
            r.append(("ERREUR", "texte-trop-petit", f"« {a['t']} » : {a['fs']:.1f} px pour un dessin de {a['W']:.0f} px"))
    for i, a in enumerate(t):
        for b in t[i + 1:]:
            if a["k"] != b["k"] or a["rot"] or b["rot"]:
                continue
            dx = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
            dy = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
            if dx > 2 and dy > .35 * min(a["h"], b["h"]):
                r.append(("ERREUR", "textes-superposes", f"« {a['t']} » et « {b['t']} »"))
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fichier", type=Path)
    ap.add_argument("--ok", default="", help="tics acceptés, séparés par des virgules")
    ap.add_argument("--json", action="store_true")
    o = ap.parse_args()
    try:
        src = o.fichier.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        print(f"Lecture impossible : {e}", file=sys.stderr)
        return 2
    if not re.search(r"<svg\b", src, re.I):
        print("Aucun <svg> dans ce fichier.", file=sys.stderr)
        return 2
    ok = {x.strip() for x in o.ok.split(",") if x.strip()}
    mesures = mesurer(o.fichier, src)
    res = (mesures or []) + [x for x in analyser(src) if x[1] not in ok]
    err = sum(x[0] == "ERREUR" for x in res)
    tics = len(res) - err
    if o.json:
        print(json.dumps({"erreurs": err, "tics": tics, "textes_mesures": mesures is not None,
                          "detail": [dict(zip(("niveau", "nom", "message"), x)) for x in res]}, ensure_ascii=False, indent=1))
    else:
        for n, nom, msg in res:
            print(f"{n:7}{nom:20}{msg}")
        if mesures is None:
            print("NOTE   textes non mesurés (Playwright ou navigateur absent) : vérifier à l'œil.")
        print(f"{err} erreur(s), {tics} tic(s)." + (" Refaire la composition." if tics >= 2 else ""))
    return 1 if err or tics >= 2 else 0


if __name__ == "__main__":
    sys.exit(main())
