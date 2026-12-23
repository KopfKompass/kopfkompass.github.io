#!/usr/bin/env python3
"""Baut die statische Website von KopfKompass aus data/site.json.

PDFs liegen unter  pdf/<slug>/<sprache>.pdf   (z. B. pdf/schlaf/de.pdf)
Aufruf:            python3 tools/build.py
Erzeugt:           index.html, <sprache>/index.html, <sprache>/<slug>/index.html,
                   Seitenbilder seiten/<slug>/<sprache>-<n>.webp und QR-Codes qr/<sprache>/<slug>.svg/.png
"""
import hashlib, html, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data/site.json").read_text(encoding="utf-8"))
BASE = D["base_url"].rstrip("/")
LANGS = D["languages"]
L = {l["code"]: l for l in LANGS}
UI = D["ui"]
SHEETS = D["sheets"]
PALETTE = ["#F2B200", "#F07F2D", "#CC4A2E", "#BE3A72", "#6A4BA6", "#262F6E"]
e = html.escape

ICONS = {
    "moon": '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/><path d="M17 3.5v3M15.5 5h3"/>',
    "line": '<path d="M3 17l4-6 4 3 4-8 6 9"/><circle cx="7" cy="11" r="1.4"/><circle cx="15" cy="6" r="1.4"/>',
    "spiral": '<path d="M12.5 12.5a1 1 0 1 1-1-1 2.5 2.5 0 0 1 2.5 2.5 4 4 0 0 1-4 4 5.5 5.5 0 0 1-5.5-5.5A7 7 0 0 1 11.5 5.5a8.5 8.5 0 0 1 8.5 8.5"/>',
    "anchor": '<circle cx="12" cy="5" r="2"/><path d="M12 7v14M8.5 10.5h7M4.5 13.5a7.5 7.5 0 0 0 15 0"/><path d="M3 15l1.5-1.5L6 15M18 15l1.5-1.5L21 15"/>',
    "bell": '<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2 2 0 0 0 4 0"/><path d="M3 8.5a9 9 0 0 1 2.5-4.5M21 8.5A9 9 0 0 0 18.5 4"/>',
    "pulse": '<path d="M3 12h4l2-5 4 10 2-5h6"/>',
    "palette": '<path d="M12 3a9 9 0 1 0 0 18c1.2 0 1.8-.9 1.4-1.9-.4-1 .2-2.1 1.3-2.1H17a4 4 0 0 0 4-4c0-5-4-10-9-10z"/><circle cx="7.5" cy="11" r="1.2"/><circle cx="10" cy="7" r="1.2"/><circle cx="15" cy="7.5" r="1.2"/>',
    "gauge": '<path d="M4.5 17a8 8 0 1 1 15 0"/><path d="M12 16l4.5-5"/><circle cx="12" cy="16.5" r="1.6"/><path d="M7.5 9.5l1 1M12 6v1.4M16.5 9.5l-1 1"/>',
    "sprout": '<path d="M6.5 15h11l-1.4 6H7.9z"/><path d="M12 15V8"/><path d="M12 10.5C12 7 9.5 4.8 5.5 4.8c0 3.7 2.6 5.7 6.5 5.7zM12 8c0-3 2.2-5 6-5 0 3.3-2.3 5-6 5z"/>',
    "breath": '<circle cx="12" cy="12" r="2.5"/><path d="M12 4a8 8 0 1 1-8 8"/><path d="M4 8.5V12h3.5"/>',
}
UI_ICONS = {
    "view": '<path d="M6 9V3h12v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M7 14h10v7H7z"/>',
    "download": '<path d="M12 3v12M7 10l5 5 5-5M4 20h16"/>',
    "share": '<circle cx="18" cy="5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="M8.2 10.8l7.6-4.4M8.2 13.2l7.6 4.4"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "arrow": '<path d="M9 5l7 7-7 7"/>',
    "off": '<rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M12 6.5v7M9 11l3 3 3-3M10.5 18.5h3"/>', "ok": '<path d="M4.5 12.5l5 5L20 7"/>',
    "lupe": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21M10.5 7.8v5.4M7.8 10.5h5.4"/>',
    "zu": '<path d="M6 6l12 12M18 6L6 18"/>', "minus": '<path d="M5 12h14"/>', "plus": '<path d="M5 12h14M12 5v14"/>',
    "back": '<path d="M15 5l-7 7 7 7"/>',
}


def svg(path, sw=1.8):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>')


COMPASS = ('<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="14" fill="none" '
           'stroke="#1D1B2F" stroke-width="2.2"/><path d="M16 5l4 11h-8z" fill="#CC4A2E"/>'
           '<path d="M16 27l-4-11h8z" fill="#262F6E"/><circle cx="16" cy="16" r="2" fill="#F2B200"/></svg>')


def has_pdf(slug, lang):
    return (ROOT / "pdf" / slug / f"{lang}.pdf").exists()


# Kurzer Stempel, damit Handys nach einem Update nicht altes Aussehen zeigen
VERSION = hashlib.sha1((ROOT / 'assets/style.css').read_bytes() + (ROOT / 'assets/app.js').read_bytes()).hexdigest()[:8]


def page(lang, title, body, depth, desc="", extra="", bild="kompass", pfad="", kopf="", fuss=""):
    """depth = Anzahl Ordnerebenen unter der Wurzel (für relative Pfade). kopf = Vollbreite über dem Inhalt, fuss = Leiste ganz unten."""
    up = "../" * depth
    l = L.get(lang, L["de"])
    ui = UI.get(lang, UI["de"])
    bar = "".join(f'<i style="background:{c}"></i>' for c in PALETTE)
    lang_link = (f'<a class="pill" href="{up}">{svg(UI_ICONS["globe"])}{e(l["name"])}</a>' if depth else "")
    d = e(desc or ui["intro"])
    return f"""<!doctype html>
<html lang="{lang}" dir="{l['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{d}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{d}"><meta property="og:type" content="website">
<meta property="og:url" content="{BASE}/{pfad}"><meta property="og:image" content="{BASE}/assets/bilder/{bild}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="628">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F2B200">
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{up}assets/style.css?v={VERSION}">
</head>
<body>
<div class="bar">{bar}</div>
<header class="top wrap"><a class="brand" href="{up}{lang + '/' if depth else ''}">{COMPASS}{e(D['brand'])}</a>{lang_link}</header>
<main>
{kopf}
<div class="wrap">
{body}
</div>
</main>
<footer class="wrap"><div>{e(ui['free'])}</div><nav><a href="{up}fachleute/"><b>{e(ui['pro'])}</b></a><a href="{up}impressum/">{e(ui['imprint'])}</a><a href="{up}datenschutz/">{e(ui['privacy'])}</a></nav></footer>
{fuss}
<div class="toast" role="status" aria-live="polite"></div>
<script src="{up}assets/app.js?v={VERSION}" defer></script>{extra}
</body>
</html>
"""


def write(rel, content):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def tile(s, lang, href, ui, up, faul=True):
    soon = not has_pdf(s["slug"], lang)
    badge = f'<em class="badge">{e(ui["soon"])}</em>' if soon else ""
    return (f'<a class="t{" soon" if soon else ""}" href="{href}"><span><img src="{up}assets/bilder/{s["slug"]}-k.webp" alt="" width="960" height="672"{" loading=lazy" if faul else ""}></span>'
            f'<h3>{e(s["title"][lang])}</h3><p>{e(s["desc"][lang])}</p>{badge}</a>')


def anders(lang, ziel):
    """Leiste „Auf … lesen“: app.js zeigt sie nur, wenn das Gerät eine andere Sprache hat als die Seite."""
    links = "".join(f'<a lang="{l["code"]}" dir="{l["dir"]}" href="{ziel(l["code"])}" hidden>{e(UI[l["code"]]["read_in"])}<span class="pf">{svg(UI_ICONS["arrow"], 2.4)}</span></a>'
                    for l in LANGS if l["code"] != lang)
    return f'<div class="anders" hidden><div class="wrap">{links}</div></div>'


def build_root():
    langs = "".join(f'<a class="lang" data-code="{l["code"]}" href="{l["code"]}/" lang="{l["code"]}" dir="{l["dir"]}">{e(l["name"])}<small>{e(UI[l["code"]]["title"])}</small></a>'
                    for l in LANGS)
    kopf = '<img class="karte" src="assets/bilder/kompass-w.webp" alt="" width="1920" height="896">'
    body = (f'<h1 style="margin:22px 0 4px">{e(UI["de"]["choose"])}</h1><p class="lead" lang="en" style="margin:0 0 18px">{e(UI["en"]["choose"])}</p>'
            f'<div class="langs">{langs}</div>'
            f'<a class="prolink" href="fachleute/">{svg(UI_ICONS["download"], 2)}<span><b>Für Behandelnde</b>{e(UI["de"]["pro_sub"])}</span></a>')
    write("index.html", page("de", f'{D["brand"]} – Infoblätter · Information sheets', body, 0, kopf=kopf))


def build_lang(lang):
    ui = UI[lang]
    # verfügbare zuerst
    order = sorted(SHEETS, key=lambda s: not has_pdf(s["slug"], lang))
    tiles = "".join(tile(s, lang, f'{s["slug"]}/', ui, "../", i > 3) for i, s in enumerate(order))
    url = f"{BASE}/{lang}/"
    kopf = (anders(lang, lambda c: f"../{c}/") + f'<div class="kopf"><div class="wrap"><img src="../assets/bilder/kompass-frei.webp" alt="" width="640" height="640"><h1>{e(ui["title"])}</h1><p>{e(ui["lead"])}</p></div></div>')
    body = (f'<div class="g">{tiles}</div>'
            f'<a class="prolink" href="../fachleute/">{svg(UI_ICONS["download"], 2)}<span><b>{e(ui["pro"])}</b>{e(ui["pro_sub"])}</span></a>'
            f'<button class="pill sv" type="button" data-share="{url}" data-title="{e(D["brand"])} – {e(ui["title"])}" data-copied="{e(ui["copied"])}">{svg(UI_ICONS["share"], 2)}{e(ui["share_all"])}</button>'
            f'<p class="note">{e(ui["note"])}</p>')
    write(f"{lang}/index.html", page(lang, f'{D["brand"]} – {ui["title"]}', body, 1, pfad=f"{lang}/", kopf=kopf))


QUELLEN = json.loads((ROOT / 'data' / 'quellen.json').read_text(encoding='utf-8')) if (ROOT / 'data' / 'quellen.json').exists() else {}


KANTE = '<svg class="kante" viewBox="0 0 400 24" preserveAspectRatio="none" aria-hidden="true"><path d="M0 25V13C38 4 70 3 112 9c46 7 78 11 124 5 44-6 70-13 104-10 26 2 42 7 60 11v10z"/></svg>'
ZIEHEN = ('<svg viewBox="0 0 48 48" stroke-width="2.6" aria-hidden="true"><g class="l"><circle cx="17" cy="31" r="5"/><path d="M11 37l-5 5M6 36v6h6"/></g>'
          '<g class="r"><circle cx="31" cy="17" r="5"/><path d="M37 11l5-5M36 6h6v6"/></g></svg>')
MAUS = '<svg viewBox="0 0 48 48" stroke-width="2.6" aria-hidden="true"><rect x="13" y="4" width="22" height="40" rx="11"/><path class="rad" d="M24 12v7"/></svg>'


def seiten(slug, lang):
    """[(n, breite, höhe)] der vorhandenen Seitenbilder"""
    return SEITEN.get(slug, {}).get(lang, {}).get("s", [])


def build_sheet(s, lang):
    ui = UI[lang]
    slug = s["slug"]
    title = s["title"][lang]
    ok = has_pdf(slug, lang)
    pdf = f"../../pdf/{slug}/{lang}.pdf"
    fname = f'{D["brand"]}_{s["file"]}_{L[lang]["file"]}.pdf'
    url = f"{BASE}/{lang}/{slug}/"
    S = seiten(slug, lang)
    nr = lambda n: ui["page"].format(n=n, m=len(S))
    kopf = (anders(lang, lambda c: f"../../{c}/{slug}/") + f'<div class="ban"><img src="../../assets/bilder/{slug}-w.webp" alt="" width="1600" height="660">'
            f'<a class="zur" href="../"><span class="pf" style="display:flex">{svg(UI_ICONS["back"], 2.4)}</span>{e(ui["back"])}</a>{KANTE}'
            f'<div class="wrap"><div><h1>{e(title)}</h1><p>{e(s["desc"][lang])}</p></div>@@</div></div>')
    knoepfe = (f'<button class="b p lesen" type="button">{svg(UI_ICONS["lupe"], 2.2)}{e(ui["read"])}</button>'
               f'<a class="b" href="{pdf}" target="_blank" rel="noopener">{svg(UI_ICONS["view"], 2)}{e(ui["print"])}</a>'
               f'<button class="b" type="button" data-share="{url}" data-title="{e(title)} – {e(D["brand"])}" data-copied="{e(ui["copied"])}">{svg(UI_ICONS["share"], 2)}{e(ui["share"])}</button>')
    kopf = kopf.replace("@@", f'<div class="akt">{knoepfe}</div>' if ok else "")   # breite Bildschirme: Knöpfe oben statt Leiste unten
    if ok:
        lu = f'<span class="lu">{svg(UI_ICONS["lupe"], 2.2)}<b class="fi">{e(ui["tap"])}</b><b class="ma">{e(ui["click"])}</b></span>'
        kopf += f'<div class="car n{len(S)}">' + "".join(
            f'<a class="s{" q" if b > h else ""}" href="{pdf}" aria-label="{e(nr(n))}"><img src="../../seiten/{slug}/{lang}-{n}.webp?v={v}" alt="{e(nr(n))}" width="{b}" height="{h}" draggable="false"{" loading=lazy" if n > 2 else ""}>{lu}</a>'
            for n, b, h, v in S) + '</div><div class="pkt">' + ("".join(f'<i{" class=on" if n == 1 else ""}></i>' for n, *_ in S) if len(S) > 1 else "") + "</div>"
        fuss = (f'<div class="act"><div class="wrap">{knoepfe}</div></div>'
                f'<div class="v" tabindex="-1" role="dialog" aria-modal="true" aria-label="{e(title)}" hidden><img alt="" draggable="false">'
                f'<div class="vo"><button class="vx" type="button" dir="auto">{svg(UI_ICONS["zu"], 2.2)}{e(ui["close"])}</button><span class="vz" dir="auto"></span></div>'
                f'<div class="vu"><span>' + (f'<button class="vl" type="button" aria-label="{e(ui["next" if L[lang]["dir"] == "rtl" else "prev"])}">{svg(UI_ICONS["back"], 2.4)}</button><button class="vr" type="button" aria-label="{e(ui["prev" if L[lang]["dir"] == "rtl" else "next"])}">{svg(UI_ICONS["arrow"], 2.4)}</button>') +
                f'</span><span><button class="vm" type="button" aria-label="{e(ui["smaller"])}">{svg(UI_ICONS["minus"], 2.4)}</button><button class="vp" type="button" aria-label="{e(ui["bigger"])}">{svg(UI_ICONS["plus"], 2.4)}</button></span></div>'
                f'<div class="hi" dir="auto"><div class="fi">{ZIEHEN}{e(ui["pinch"])}</div><div class="ma">{MAUS}{e(ui["wheel"])}</div></div></div>')
        d = " ".join(f'data-{k}="{e(ui["off_" + k])}"' for k in ("save", "busy", "done", "ok", "removed", "fail"))
        speichern = f'<div class="reihe"><a class="pill sv" href="{pdf}" download="{e(fname)}">{svg(UI_ICONS["download"], 2)}{e(ui["save"])}</a><div class="off" data-slug="{slug}" {d} hidden><button class="pill offs" type="button">{svg(UI_ICONS["off"], 2)}{svg(UI_ICONS["ok"], 2.6)}<span></span></button><button class="offw" type="button" hidden>{e(ui["off_remove"])}</button></div></div>'
    else:
        kopf += f'<div class="empty">{e(ui["soon"])}</div>'
        fuss = speichern = ""
    chips = "".join(
        f'<a class="chip{" on" if l["code"] == lang else ""}{"" if has_pdf(slug, l["code"]) else " off"}" '
        f'href="../../{l["code"]}/{slug}/" lang="{l["code"]}" dir="{l["dir"]}">{e(l["name"])}</a>'
        for l in sorted(LANGS, key=lambda l: l["code"] != lang))
    others = "".join(tile(o, lang, f'../{o["slug"]}/', ui, "../../") for o in SHEETS if o is not s)
    body = (f'{speichern}<h2>{e(ui["other_lang"])}</h2><div class="quer">{chips}</div>'
            f'<h2>{e(ui["more"])}</h2><div class="quer mehr">{others}</div>'
            + (f'<details class="sources"><summary>{e(ui["sources"])}</summary><ol dir="ltr">'
               + "".join(f'<li>{e(r)}</li>' for r in QUELLEN.get(slug, [])) + '</ol></details>' if QUELLEN.get(slug) else '')
            + f'<p class="note">{e(ui["note"])}</p>')
    write(f"{lang}/{slug}/index.html", page(lang, f'{title} – {D["brand"]}', body, 2, s["desc"][lang], bild=slug, pfad=f"{lang}/{slug}/", kopf=kopf, fuss=fuss).replace("<body>", f'<body style="--c:{s["band"]}">'))


# Frühere Zettel, die in einem anderen aufgegangen sind. Nie löschen: gedruckte QR-Codes zeigen noch auf den alten Slug.
WEITERLEITUNG = {"panik": "angst"}


def build_redirects():
    for alt, neu in WEITERLEITUNG.items():
        s = next(x for x in SHEETS if x["slug"] == neu)
        for l in LANGS:
            c = l["code"]; ziel = f"../{neu}/"
            write(f"{c}/{alt}/index.html", f"""<!doctype html>
<html lang="{c}" dir="{l['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(s['title'][c])} – {e(D['brand'])}</title>
<meta http-equiv="refresh" content="0; url={ziel}">
<link rel="canonical" href="{BASE}/{c}/{neu}/">
<meta name="robots" content="noindex">
</head>
<body><p><a href="{ziel}">{e(s['title'][c])} – {e(D['brand'])}</a></p></body>
</html>
""")
        # alte Direktlinks auf das PDF: Kopie des neuen Zettels
        for l in LANGS:
            q, z = ROOT / "pdf" / neu / f"{l['code']}.pdf", ROOT / "pdf" / alt / f"{l['code']}.pdf"
            if q.exists() and (not z.exists() or z.read_bytes() != q.read_bytes()):
                shutil.copyfile(q, z)


SEITEN = {}


def seitenbilder():
    """Jede PDF-Seite als scharfes Bild (zum Wischen und Zoomen). Nur geänderte PDFs werden neu gerechnet (seiten/stand.json)."""
    import cv2, numpy as np, pymupdf
    ziel = ROOT / "seiten"; ziel.mkdir(exist_ok=True); st = ziel / "stand.json"
    alt = json.loads(st.read_text()) if st.exists() else {}
    for s in SHEETS:
        for l in LANGS:
            slug, c = s["slug"], l["code"]; pdf = ROOT / "pdf" / slug / f"{c}.pdf"
            if not pdf.exists():
                continue
            h = hashlib.sha1(pdf.read_bytes()).hexdigest()[:10]; a = alt.get(slug, {}).get(c)
            if not a or a["h"] != h or not all((ziel / slug / f"{c}-{n}.webp").exists() for n, *_ in a["s"]):
                (ziel / slug).mkdir(exist_ok=True); a = {"h": h, "s": []}
                for f in (ziel / slug).glob(f"{c}-*.webp"):
                    f.unlink()
                with tempfile.TemporaryDirectory() as td:   # poppler, zeigt Verläufe wie im Druck
                    quer = pymupdf.open(str(pdf))[0].rect; b = 2000 if quer.width > quer.height else 1440
                    subprocess.run(["pdftoppm", "-png", "-scale-to-x", str(b), "-scale-to-y", "-1", str(pdf), f"{td}/s"], check=True)
                    for n, f in enumerate(sorted(Path(td).glob("s*.png")), 1):
                        im = cv2.imread(str(f)); cv2.imwrite(str(ziel / slug / f"{c}-{n}.webp"), im, [cv2.IMWRITE_WEBP_QUALITY, 76]); a["s"].append([n, im.shape[1], im.shape[0], h[:6]])
                print("  Seitenbilder:", slug, c, len(a["s"]))
            SEITEN.setdefault(slug, {})[c] = a
    st.write_text(json.dumps(SEITEN, indent=0), encoding="utf-8")


def qrcodes():
    try:
        import qrcode
        import qrcode.image.svg
    except ImportError:
        print("! Python-Paket qrcode fehlt (pip install qrcode) – QR-Codes übersprungen")
        return
    for s in SHEETS:
        for l in LANGS:
            url = f'{BASE}/{l["code"]}/{s["slug"]}/'
            out = ROOT / "qr" / l["code"]
            out.mkdir(parents=True, exist_ok=True)
            qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=2, box_size=20)
            qr.add_data(url)
            qr.make(fit=True)
            qr.make_image(image_factory=qrcode.image.svg.SvgPathImage).save(out / f'{s["slug"]}.svg')
            qr.make_image(fill_color="#1D1B2F", back_color="white").save(out / f'{s["slug"]}.png')


QR_ICON = '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><path d="M14 14h3v3h-3zM20 14v.01M14 20h.01M17 20h4v-3"/>'


QR_BILD = svg(QR_ICON).replace('<svg ', '<svg width="32" height="32" ')


def build_pro():
    files = []
    for s in SHEETS:
        for l in LANGS:
            p = ROOT / "pdf" / s["slug"] / f'{l["code"]}.pdf'
            if p.exists():
                files.append({"s": s["slug"], "l": l["code"], "size": p.stat().st_size,
                              "path": f'pdf/{s["slug"]}/{l["code"]}.pdf',
                              "name": f'{D["brand"]}/{s["file"]}/{D["brand"]}_{s["file"]}_{l["file"]}.pdf'})
    for l in LANGS:
        p = ROOT / "pdf" / "qr-uebersicht" / f'{l["code"]}.pdf'
        if p.exists():
            files.append({"s": "qr-uebersicht", "l": l["code"], "size": p.stat().st_size,
                          "path": f'pdf/qr-uebersicht/{l["code"]}.pdf',
                          "name": f'{D["brand"]}/QR-Uebersicht/{D["brand"]}_QR-Uebersicht_{l["file"]}.pdf'})
    have_s = {f["s"] for f in files}; have_l = {f["l"] for f in files}
    sheets = "".join(
        f'<label class="opt" style="--c:{s["color"]}"><input type="checkbox" name="s" value="{s["slug"]}" checked>'
        f'<img src="../assets/bilder/{s["slug"]}-k.webp" alt="" width="960" height="672"><span>{e(s["title"]["de"])}</span></label>'
        for s in SHEETS if s["slug"] in have_s) + (
        '<label class="opt"><input type="checkbox" name="s" value="qr-uebersicht" checked>'
        f'{QR_BILD}<span>QR-Übersicht (A4)</span></label>' if "qr-uebersicht" in have_s else "")
    langs = "".join(
        f'<label class="opt"><input type="checkbox" name="l" value="{l["code"]}" checked>'
        f'<span lang="{l["code"]}" dir="{l["dir"]}">{e(l["name"])}</span></label>'
        for l in LANGS if l["code"] in have_l)
    qrlinks = "".join(
        f'<a class="chip" href="../pdf/qr-uebersicht/{l["code"]}.pdf" lang="{l["code"]}" dir="{l["dir"]}">{e(l["name"])}</a>'
        for l in LANGS if (ROOT / "pdf" / "qr-uebersicht" / f'{l["code"]}.pdf').exists())
    body = f"""<h1>Für Behandelnde</h1>
<p class="lead">Alle Infoblätter gebündelt als ZIP – zum Ausdrucken, für die Gruppe oder fürs Klinik-Laufwerk. Kostenlos, ohne Anmeldung.</p>
<div class="chips" style="margin-bottom:8px">
<button type="button" class="chip" data-preset="all">Alles</button>
<button type="button" class="chip" data-preset="de">Nur Deutsch</button>
<button type="button" class="chip" data-preset="none">Auswahl leeren</button>
</div>
<h2>Blätter</h2><div class="opts">{sheets}</div>
<h2>Sprachen</h2><div class="opts">{langs}</div>
<div class="actions" style="margin-top:22px">
<button class="btn primary" type="button" id="zipbtn">{svg(UI_ICONS["download"])}<span>ZIP herunterladen</span></button>
<p class="note" id="sum" style="margin:0;text-align:center"></p>
</div>
<h2>QR-Übersicht zum Ausdrucken</h2>
<p>Ein A4-Blatt mit den QR-Codes aller Ratgeber – z.&nbsp;B. für das Wartezimmer oder als Beilage. Je Sprache ein Blatt:</p>
<div class="chips">{qrlinks}</div>
<h2>Link für Patient:innen</h2>
<p>Alle Blätter in allen Sprachen: <a href="../"><b>kopfkompass.github.io</b></a> – jedes Blatt hat auf Seite 1 einen QR-Code zur Online-Fassung.</p>
<p class="note">Die Übersetzungen wurden sorgfältig erstellt, aber nicht in jedem Fall muttersprachlich geprüft. Die Blätter ersetzen keine Behandlung.</p>"""
    data = json.dumps(files, ensure_ascii=False)
    extra = f"""<script src="../assets/fflate.min.js"></script>
<script>window.KK_FILES={data};window.KK_LANGFILE={json.dumps({l["code"]: l["file"] for l in LANGS})};</script>
<script src="../assets/bundle.js" defer></script>"""
    write("fachleute/index.html", page("de", f'Für Behandelnde – {D["brand"]}', f'<div class="text">{body}</div>', 1,
          "Alle Infoblätter von KopfKompass gebündelt als ZIP herunterladen.", extra))


def build_offline():
    """Zeigt sw.js, wenn ohne Internet eine nicht gespeicherte Seite geöffnet wird. Listet, was gespeichert ist."""
    T = {l["code"]: {"dir": l["dir"], "t": UI[l["code"]]["off_title"], "l": UI[l["code"]]["off_list"], "n": UI[l["code"]]["off_none"],
                     "s": {s["slug"]: s["title"][l["code"]] for s in SHEETS}} for l in LANGS}
    body = '<div class="text"><h1 id="ot">Keine Internetverbindung</h1><p class="lead" id="ol"></p><div class="langs" id="ob"></div></div>'
    extra = """<script>(async function(){var T=%s,p=(location.pathname.match(/\\/(..)\\//)||[])[1],R=new URL('../',document.querySelector('script[src*="app.js"]').src).href,B=[];
if('caches' in window)(await caches.keys()).forEach(function(k){var m=k.match(/^kk-blatt-(..)-(.+)$/);if(m&&T[m[1]]&&T[m[1]].s[m[2]])B.push(m)});
var n=(navigator.language||'').slice(0,2),l=T[p]?p:B[0]?B[0][1]:T[n]?n:'de';document.documentElement.lang=l;document.documentElement.dir=T[l].dir;document.title=T[l].t;
document.getElementById('ot').textContent=T[l].t;document.getElementById('ol').textContent=B.length?T[l].l:T[l].n;
B.forEach(function(m){var a=document.createElement('a');a.className='lang';a.lang=m[1];a.dir=T[m[1]].dir;a.href=R+m[1]+'/'+m[2]+'/';a.textContent=T[m[1]].s[m[2]];document.getElementById('ob').append(a)})})()</script>""" % json.dumps(T, ensure_ascii=False)
    s = page("de", f'Offline – {D["brand"]}', body, 1, extra=extra)
    # Die Seite erscheint unter beliebigen Adressen, deshalb feste Pfade
    write("offline/index.html", s.replace('="../', '="/').replace("<title>", '<meta name="robots" content="noindex"><title>', 1))


def legal_page(slug, title, inner):
    body = f'<div class="text legal"><h1>{e(title)}</h1>{inner}</div>'
    write(f"{slug}/index.html", page("de", f'{title} – {D["brand"]}', body, 1))



def type3_bereinigen():
    """Chrome bettet variable Schriften als Type-3-Schriften ein; Adobe Reader u. a. zeigen dann
    Punkte statt Buchstaben bzw. helle Löcher an überlappenden Konturen. Hier wird jede PDF in pdf/
    geprüft und bei Bedarf bereinigt (echte Schriften, Überlappungen entfernt). Danach Pflichtprüfung."""
    try:
        from type3fix import fix
        from pdf_schriften_pruefen import check
    except ImportError:
        sys.exit("FEHLER: pip install pikepdf fonttools skia-pathops – ohne Schriftprüfung wird nicht gebaut.")
    import tempfile
    for f in sorted((ROOT / "pdf").glob("*/*.pdf")):
        _, _, errs = check(str(f))
        if errs:
            tmp = Path(tempfile.mktemp(suffix=".pdf"))
            fix(str(f), str(tmp)); shutil.move(tmp, f)
            _, _, errs = check(str(f))
            print(f"Schriften bereinigt: {f.relative_to(ROOT)}")
            if errs:
                sys.exit(f"FEHLER: {f} hat weiter Schriftprobleme: {errs[:3]}")


def main():
    sys.path.insert(0, str(ROOT / "tools"))
    type3_bereinigen()
    seitenbilder()
    build_root()
    build_redirects()
    for l in LANGS:
        build_lang(l["code"])
        for s in SHEETS:
            build_sheet(s, l["code"])
    build_pro()
    build_offline()
    for slug in ("impressum", "datenschutz"):
        src = ROOT / "data" / f"{slug}.html"
        if src.exists():
            legal_page(slug, "Impressum" if slug == "impressum" else "Datenschutz", src.read_text(encoding="utf-8"))
    qrcodes()
    n = sum(has_pdf(s["slug"], l["code"]) for s in SHEETS for l in LANGS)
    print(f"Fertig: {len(SHEETS)} Blätter × {len(LANGS)} Sprachen, {n} PDFs vorhanden.")


if __name__ == "__main__":
    main()
