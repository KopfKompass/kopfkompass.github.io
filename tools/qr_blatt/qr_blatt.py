"""QR-Übersicht: ein A4-Blatt je Sprache mit den QR-Codes aller Ratgeber.

Aufruf (im Website-Repo):  python3 tools/qr_blatt/qr_blatt.py [sprachen…]
Ergebnis: pdf/qr-uebersicht/<sprache>.pdf  (danach tools/build.py laufen lassen)
Benötigt: pip install playwright qrcode pikepdf fonttools skia-pathops && python3 -m playwright install chromium
"""
import base64, html, io, json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from build import ICONS  # noqa: E402

D = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
LANGS = D["languages"]
SHEETS = D["sheets"]
SITE = "kopfkompass.github.io"

T = {
 "de": dict(mark="Ratgeber", kicker="KOPFKOMPASS · QR-CODES", h1="Alle Ratgeber zum Scannen",
   intro="Handy-Kamera auf einen Code richten – das Blatt öffnet sich. Lesen, drucken, teilen. Kostenlos und ohne Anmeldung.",
   label="QR-Code zum Ratgeber", lh="Auch in anderen Sprachen",
   lt="Alle Blätter gibt es in 9 Sprachen. Auf der Website oben die Sprache auswählen:",
   foot="Die Blätter ersetzen keine Behandlung. Bei Fragen: Ihr Behandlungsteam."),
 "en": dict(mark="guides", kicker="KOPFKOMPASS · QR CODES", h1="All guides – just scan",
   intro="Point your phone camera at a code and the sheet opens. Read, print, share. Free, no sign-up.",
   label="QR code for the guide", lh="Also in other languages",
   lt="All sheets are available in 9 languages. Choose your language at the top of the website:",
   foot="These sheets do not replace treatment. Questions? Ask your care team."),
 "pl": dict(mark="poradniki", kicker="KOPFKOMPASS · KODY QR", h1="Wszystkie poradniki – zeskanuj",
   intro="Skieruj aparat telefonu na kod – otworzy się karta. Czytaj, drukuj, udostępniaj. Bezpłatnie, bez logowania.",
   label="Kod QR do poradnika", lh="Także w innych językach",
   lt="Wszystkie karty są dostępne w 9 językach. Wybierz język u góry strony:",
   foot="Karty nie zastępują leczenia. Pytania? Zapytaj swój zespół terapeutyczny."),
 "es": dict(mark="guías", kicker="KOPFKOMPASS · CÓDIGOS QR", h1="Todas las guías – solo escanear",
   intro="Apunte la cámara del móvil a un código y se abre la hoja. Leer, imprimir, compartir. Gratis y sin registro.",
   label="Código QR de la guía", lh="También en otros idiomas",
   lt="Todas las hojas están disponibles en 9 idiomas. Elija el idioma arriba en la web:",
   foot="Estas hojas no sustituyen el tratamiento. ¿Preguntas? Consulte a su equipo de tratamiento."),
 "tr": dict(mark="rehberler", kicker="KOPFKOMPASS · QR KODLAR", h1="Tüm rehberler – sadece tarayın",
   intro="Telefon kameranızı bir koda tutun, sayfa açılır. Okuyun, yazdırın, paylaşın. Ücretsiz, kayıt gerekmez.",
   label="Rehber için QR kod", lh="Başka dillerde de",
   lt="Tüm sayfalar 9 dilde mevcuttur. Web sitesinin üst kısmından dilinizi seçin:",
   foot="Bu sayfalar tedavinin yerini tutmaz. Sorularınız için tedavi ekibinize danışın."),
 "ar": dict(mark="الأدلة", kicker="KOPFKOMPASS · رموز QR", h1="كل الأدلة – امسح الرمز فقط",
   intro="وجّه كاميرا هاتفك نحو الرمز فتُفتح الورقة. اقرأ واطبع وشارك. مجانًا ودون تسجيل.",
   label="رمز QR للدليل", lh="متوفر بلغات أخرى أيضًا",
   lt="كل الأوراق متوفرة بـ 9 لغات. اختر لغتك في أعلى الموقع:",
   foot="هذه الأوراق لا تُغني عن العلاج. للأسئلة: اسأل فريق العلاج."),
 "ro": dict(mark="ghidurile", kicker="KOPFKOMPASS · CODURI QR", h1="Toate ghidurile – doar scanați",
   intro="Îndreptați camera telefonului spre un cod și se deschide fișa. Citiți, tipăriți, distribuiți. Gratuit, fără înregistrare.",
   label="Cod QR pentru ghid", lh="Și în alte limbi",
   lt="Toate fișele sunt disponibile în 9 limbi. Alegeți limba în partea de sus a site-ului:",
   foot="Fișele nu înlocuiesc tratamentul. Întrebări? Adresați-vă echipei de tratament."),
 "ru": dict(mark="памятки", kicker="KOPFKOMPASS · QR-КОДЫ", h1="Все памятки – просто отсканируйте",
   intro="Наведите камеру телефона на код – откроется памятка. Читать, распечатать, поделиться. Бесплатно, без регистрации.",
   label="QR-код к памятке", lh="Есть и на других языках",
   lt="Все памятки доступны на 9 языках. Выберите язык вверху сайта:",
   foot="Памятки не заменяют лечение. Вопросы? Обратитесь к лечащей команде."),
 "uk": dict(mark="пам’ятки", kicker="KOPFKOMPASS · QR-КОДИ", h1="Усі пам’ятки – просто відскануйте",
   intro="Наведіть камеру телефона на код – відкриється пам’ятка. Читати, друкувати, ділитися. Безкоштовно, без реєстрації.",
   label="QR-код до пам’ятки", lh="Є й іншими мовами",
   lt="Усі пам’ятки доступні 9 мовами. Оберіть мову вгорі сайту:",
   foot="Пам’ятки не замінюють лікування. Питання? Зверніться до команди, що вас лікує."),
}

FONTS = [
    ("Bricolage Grotesque", 700, "bricolage-grotesque-latin-700-normal"), ("Bricolage Grotesque", 800, "bricolage-grotesque-latin-800-normal"),
    ("Bricolage Grotesque", 700, "bricolage-grotesque-latin-ext-700-normal"), ("Bricolage Grotesque", 800, "bricolage-grotesque-latin-ext-800-normal"),
    ("Atkinson Hyperlegible", 400, "atkinson-hyperlegible-latin-400-normal"), ("Atkinson Hyperlegible", 700, "atkinson-hyperlegible-latin-700-normal"),
    ("Atkinson Hyperlegible", 400, "atkinson-hyperlegible-latin-ext-400-normal"), ("Atkinson Hyperlegible", 700, "atkinson-hyperlegible-latin-ext-700-normal"),
    ("Rubik", 600, "rubik-cyrillic-600-normal"), ("Rubik", 800, "rubik-cyrillic-800-normal"),
    ("PT Sans", 400, "pt-sans-cyrillic-400-normal"), ("PT Sans", 700, "pt-sans-cyrillic-700-normal"),
    ("Cairo", 700, "cairo-arabic-700-normal"), ("Cairo", 800, "cairo-arabic-800-normal"),
    ("Cairo", 700, "cairo-latin-700-normal"), ("Cairo", 800, "cairo-latin-800-normal"),
    ("IBM Plex Sans Arabic", 400, "ibm-plex-sans-arabic-arabic-400-normal"), ("IBM Plex Sans Arabic", 700, "ibm-plex-sans-arabic-arabic-700-normal"),
    ("IBM Plex Sans Arabic", 400, "ibm-plex-sans-arabic-latin-400-normal"), ("IBM Plex Sans Arabic", 700, "ibm-plex-sans-arabic-latin-700-normal"),
]


def font_css():
    out = []
    for fam, w, f in FONTS:
        b = base64.b64encode((HERE / "fonts" / f"{f}.woff2").read_bytes()).decode()
        out.append(f'@font-face{{font-family:"{fam}";font-weight:{w};src:url(data:font/woff2;base64,{b}) format("woff2")}}')
    return "\n".join(out)


def qr_svg(url):
    import qrcode, qrcode.image.svg
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0, box_size=10)
    qr.add_data(url); qr.make(fit=True)
    m = qr.get_matrix(); n = len(m)
    path = "".join(f"M{x},{y}h1v1h-1z" for y, row in enumerate(m) for x, v in enumerate(row) if v)
    return f'<svg viewBox="0 0 {n} {n}" shape-rendering="crispEdges"><path d="{path}" fill="#1D1B2F"/></svg>'


def tval(v, lang):
    return v.get(lang) or v.get("de") if isinstance(v, dict) else v


def page(lang):
    L = next(l for l in LANGS if l["code"] == lang)
    t = T[lang]
    e = html.escape
    cards = []
    rots = [-1.6, 1.3, 1.0, -1.2, 1.5, -0.9, -1.3, 1.1, -1.0, 1.4, 0.9, -1.4]
    # nur Blätter, die es in dieser Sprache schon als PDF gibt (sonst führt der Code auf „bald verfügbar“)
    sheets = [s for s in SHEETS if (ROOT / "pdf" / s["slug"] / f"{lang}.pdf").exists()]
    for i, s in enumerate(sheets):
        url = f"https://{SITE}/{lang}/{s['slug']}/"
        icon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">' + ICONS[s['icon']] + '</svg>'
        title = e(tval(s['title'], lang))
        cards.append(f'''<div class="c" style="--c:{s['color']}">
  <div class="st" style="transform:rotate({rots[i]}deg)"><div class="sti"><div class="qr">{qr_svg(url)}</div><div class="lb">{title}</div></div></div>
  <div class="tx"><div class="pm">{icon}</div><div class="ttl">{title}</div><div class="ds">{e(tval(s['desc'], lang))}</div>
  <div class="url" dir="ltr">{SITE}/{lang}/{s['slug']}</div></div></div>''')
    names = " · ".join(f'<b>{e(l["name"])}</b>' if l["code"] == lang else e(l["name"]) for l in LANGS)
    rtl = L["dir"] == "rtl"
    h1 = e(t['h1']).replace(e(t['mark']), f'<em>{e(t["mark"])}</em>', 1)
    return f'''<!DOCTYPE html><html lang="{lang}" dir="{L['dir']}"><head><meta charset="utf-8"><style>
{font_css()}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:210mm;height:297mm;background:#fff}}
/* weißer Seitengrund + 12 mm Sicherheitsabstand: Bürodrucker lassen ohnehin einen Rand, so entstehen keine "abgeschnittenen" Ränder */
body{{font-family:"Atkinson Hyperlegible","PT Sans","IBM Plex Sans Arabic",sans-serif;color:#1D1B2F;
 padding:12mm 12mm 11mm;display:flex;flex-direction:column;gap:5mm;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.D{{font-family:"Bricolage Grotesque","Rubik","Cairo",sans-serif}}
header{{flex:none;display:flex;justify-content:space-between;align-items:flex-end;gap:8mm}}
.k{{font-family:"Bricolage Grotesque","Rubik","Cairo",sans-serif;font-weight:800;font-size:9.5pt;letter-spacing:{'0' if rtl else '1.8px'};color:#CC4A2E;text-transform:uppercase}}
h1{{font-family:"Bricolage Grotesque","Rubik","Cairo",sans-serif;font-weight:800;font-size:{'25pt' if rtl else '29pt'};line-height:1.05;letter-spacing:{'0' if rtl else '-.6px'};margin-top:2mm;max-width:{'130mm' if rtl else '118mm'}}}
h1 em{{font-style:normal;position:relative;z-index:0;white-space:nowrap}}
h1 em:after{{content:"";position:absolute;left:-1mm;right:-1mm;bottom:.6mm;height:4.6mm;background:#F2B200;z-index:-1;border-radius:2mm 1mm 2.5mm 1mm;transform:rotate(-1.2deg)}}
.in{{font-size:10pt;line-height:1.45;max-width:64mm;color:#3A3750}}
.g{{flex:1;min-height:0;display:grid;grid-template-columns:1fr 1fr;grid-auto-rows:1fr;gap:4mm}}
.c{{position:relative;overflow:hidden;display:flex;align-items:center;gap:5mm;padding:4mm 5mm;
 background:color-mix(in srgb,var(--c) 20%,#FBF6EE);border-radius:6mm 6mm 6mm 1.5mm}}
.c:before{{content:"";position:absolute;width:32mm;height:32mm;border-radius:50%;background:color-mix(in srgb,var(--c) 28%,#FBF6EE);{'left' if rtl else 'right'}:-12mm;bottom:-16mm}}
.st{{flex:none;width:35mm;padding:2.6mm;position:relative;filter:drop-shadow(0 .5mm .7mm rgba(40,25,10,.22))}}
.st:before{{content:"";position:absolute;inset:0;background:#fff;
 -webkit-mask:radial-gradient(circle,transparent .72mm,#000 .78mm) -1.2mm -1.2mm/2.4mm 2.4mm repeat,linear-gradient(#000,#000) 1.2mm 1.2mm/calc(100% - 2.4mm) calc(100% - 2.4mm) no-repeat}}
.sti{{position:relative;border:1.3px solid var(--c);padding:1.8mm 1.8mm 1.2mm;background:#fff}}
.qr svg{{width:100%;display:block}}
.lb{{font-family:"Bricolage Grotesque","Rubik","Cairo",sans-serif;font-weight:800;font-size:{'7pt' if rtl else '6.2pt'};text-align:center;color:var(--c);letter-spacing:{'0' if rtl else '.8px'};text-transform:uppercase;margin-top:1mm;line-height:1.15;overflow-wrap:anywhere}}
.tx{{flex:1;min-width:0;position:relative}}
.pm{{width:9.5mm;height:9.5mm;border:1.3px dashed var(--c);border-radius:50%;color:var(--c);display:flex;align-items:center;justify-content:center;margin-bottom:2mm;background:color-mix(in srgb,#fff 55%,transparent)}}
.pm svg{{width:5.2mm;height:5.2mm}}
.ttl{{font-family:"Bricolage Grotesque","Rubik","Cairo",sans-serif;font-weight:800;font-size:17pt;line-height:1.02;margin-bottom:1.4mm;color:color-mix(in srgb,var(--c) 72%,#1D1B2F)}}
.ds{{font-size:9.3pt;line-height:1.3;color:#2c2a3c}}
.url{{font-size:7pt;color:color-mix(in srgb,var(--c) 45%,#4A4760);margin-top:1.8mm;{'text-align:right;' if rtl else ''}}}
.g9{{grid-template-columns:1fr 1fr 1fr;gap:3.5mm}}
.g9 .c{{flex-direction:column;justify-content:center;gap:2mm;padding:3mm 3mm 2.6mm;text-align:center}}
.g9 .st{{width:29mm;padding:2.2mm}}
.g9 .pm{{display:none}}
.g9 .ttl{{font-size:13.5pt;margin-bottom:.8mm}}
.g9 .ds{{font-size:8.3pt;line-height:1.25}}
.g9 .url{{font-size:6.6pt;margin-top:1mm;text-align:center}}
.g10{{gap:3mm 3.5mm}}
.g10 .c{{padding:2.4mm 4mm;gap:4mm}}
.g10 .st{{width:29mm;padding:2.2mm}}
.g10 .pm{{display:none}}
.g10 .lb{{font-size:{'6.4pt' if rtl else '5.2pt'};letter-spacing:{'0' if rtl else '.3px'}}}
.g10 .ttl{{font-size:15pt;margin-bottom:1mm}}
.g10 .ds{{font-size:8.8pt;line-height:1.25}}
.g10 .url{{margin-top:1.2mm}}
.ft{{flex:none;display:flex;align-items:center;gap:6mm;background:#1D1B2F;color:#FBF6EE;border-radius:6mm;padding:4mm 6mm}}
.ft .t{{flex:1}} .lh{{font-family:"Bricolage Grotesque","Rubik","Cairo",sans-serif;font-weight:800;font-size:12.5pt}}
.ft p{{font-size:9pt;line-height:1.45;opacity:.9;margin-top:1mm}} .ft .n{{margin-top:1.5mm}} .ft .n b{{color:#F2B200}}
.ft .st{{width:24mm;padding:2mm;filter:none}} .ft .st:before{{-webkit-mask:radial-gradient(circle,transparent .6mm,#000 .66mm) -1mm -1mm/2mm 2mm repeat,linear-gradient(#000,#000) 1mm 1mm/calc(100% - 2mm) calc(100% - 2mm) no-repeat}}
.ft .sti{{border-color:#F2B200;padding:1.4mm}}
.ft .home{{font-size:8pt;font-weight:700;margin-top:1.5mm;color:#F2B200}}
.foot{{flex:none;display:flex;justify-content:space-between;gap:6mm;font-size:7.3pt;color:#6b6879;margin-top:-1mm}}
</style></head><body>
<header><div><div class="k">{e(t['kicker'])}</div><h1>{h1}</h1></div><p class="in">{e(t['intro'])}</p></header>
<div class="g{' g10' if len(cards) == 10 else ' g9' if len(cards) > 8 else ''}">{''.join(cards)}</div>
<div class="ft"><div class="t"><div class="lh">{e(t['lh'])}</div><p>{e(t['lt'])}</p><p class="n">{names}</p><p class="home" dir="ltr" style="{'text-align:right' if rtl else ''}">{SITE}</p></div>
 <div class="st" style="transform:rotate({'-' if not rtl else ''}2deg)"><div class="sti"><div class="qr">{qr_svg(f"https://{SITE}/")}</div></div></div></div>
<div class="foot"><span>{e(t['foot'])}</span><span dir="ltr">{SITE}</span></div>
</body></html>'''


def main(langs):
    from playwright.sync_api import sync_playwright
    from type3fix import fix
    from pdf_schriften_pruefen import check
    out = ROOT / "pdf" / "qr-uebersicht"; out.mkdir(parents=True, exist_ok=True)
    tmpdir = HERE / "build"; tmpdir.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(**({"executable_path": os.environ["CHROME"]} if os.environ.get("CHROME") else {}))
        pg = b.new_page(viewport={"width": 794, "height": 1123})
        for lang in langs:
            h = tmpdir / f"{lang}.html"; h.write_text(page(lang), encoding="utf-8")
            pg.goto(h.as_uri()); pg.wait_for_timeout(300)
            pg.evaluate("document.fonts.ready")
            over = pg.evaluate("""(()=>{const H=1123;const r=e=>e.getBoundingClientRect();
                if(document.documentElement.scrollHeight>H+1) return true;
                for(const c of document.querySelectorAll('.g .c')){const R=r(c);
                  for(const k of c.querySelectorAll('.tx,.st')){const K=r(k); if(K.top<R.top-1||K.bottom>R.bottom+1||K.left<R.left-1||K.right>R.right+1) return true;}
                  const tx=c.querySelector('.tx'); if(tx.scrollHeight>tx.clientHeight+1) return true;}
                if(r(document.querySelector('.foot')).bottom>H-20) return true;
                return false;})()""")
            raw = tmpdir / f"{lang}.raw.pdf"
            pg.pdf(path=str(raw), format="A4", print_background=True, prefer_css_page_size=True)
            pg.screenshot(path=str(tmpdir / f"{lang}.png"), full_page=True)
            fix(str(raw), str(out / f"{lang}.pdf")); raw.unlink()
            _, _, errs = check(str(out / f"{lang}.pdf"))
            print(f"{lang}: {'ÜBERLAUF! ' if over else ''}{'Schriftfehler ' + str(errs[:2]) if errs else 'OK'}")
        b.close()


if __name__ == "__main__":
    main(sys.argv[1:] or [l["code"] for l in LANGS])
