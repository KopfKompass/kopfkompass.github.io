"""QR-Übersicht: ein A4-Blatt je Sprache mit den QR-Codes aller Ratgeber.

Aufruf (im Website-Repo):  python3 tools/qr_blatt/qr_blatt.py [sprachen…]
Ergebnis: pdf/qr-uebersicht/<sprache>.pdf  (danach tools/build.py laufen lassen)
Benötigt: pip install playwright qrcode pikepdf fonttools skia-pathops && python3 -m playwright install chromium
"""
import base64, html, io, json, sys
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
 "de": dict(kicker="KOPFKOMPASS · QR-CODES", h1="Alle Ratgeber zum Scannen",
   intro="Handy-Kamera auf einen Code richten – das Blatt öffnet sich. Lesen, drucken, teilen. Kostenlos und ohne Anmeldung.",
   label="QR-Code zum Ratgeber", lh="Auch in anderen Sprachen",
   lt="Alle Blätter gibt es in 9 Sprachen. Auf der Website oben die Sprache auswählen:",
   foot="Die Blätter ersetzen keine Behandlung. Bei Fragen: Ihr Behandlungsteam."),
 "en": dict(kicker="KOPFKOMPASS · QR CODES", h1="All guides – just scan",
   intro="Point your phone camera at a code and the sheet opens. Read, print, share. Free, no sign-up.",
   label="QR code for the guide", lh="Also in other languages",
   lt="All sheets are available in 9 languages. Choose your language at the top of the website:",
   foot="These sheets do not replace treatment. Questions? Ask your care team."),
 "pl": dict(kicker="KOPFKOMPASS · KODY QR", h1="Wszystkie poradniki – zeskanuj",
   intro="Skieruj aparat telefonu na kod – otworzy się karta. Czytaj, drukuj, udostępniaj. Bezpłatnie, bez logowania.",
   label="Kod QR do poradnika", lh="Także w innych językach",
   lt="Wszystkie karty są dostępne w 9 językach. Wybierz język u góry strony:",
   foot="Karty nie zastępują leczenia. Pytania? Zapytaj swój zespół terapeutyczny."),
 "es": dict(kicker="KOPFKOMPASS · CÓDIGOS QR", h1="Todas las guías – solo escanear",
   intro="Apunte la cámara del móvil a un código y se abre la hoja. Leer, imprimir, compartir. Gratis y sin registro.",
   label="Código QR de la guía", lh="También en otros idiomas",
   lt="Todas las hojas están disponibles en 9 idiomas. Elija el idioma arriba en la web:",
   foot="Estas hojas no sustituyen el tratamiento. ¿Preguntas? Consulte a su equipo de tratamiento."),
 "tr": dict(kicker="KOPFKOMPASS · QR KODLAR", h1="Tüm rehberler – sadece tarayın",
   intro="Telefon kameranızı bir koda tutun, sayfa açılır. Okuyun, yazdırın, paylaşın. Ücretsiz, kayıt gerekmez.",
   label="Rehber için QR kod", lh="Başka dillerde de",
   lt="Tüm sayfalar 9 dilde mevcuttur. Web sitesinin üst kısmından dilinizi seçin:",
   foot="Bu sayfalar tedavinin yerini tutmaz. Sorularınız için tedavi ekibinize danışın."),
 "ar": dict(kicker="KOPFKOMPASS · رموز QR", h1="كل الأدلة – امسح الرمز فقط",
   intro="وجّه كاميرا هاتفك نحو الرمز فتُفتح الورقة. اقرأ واطبع وشارك. مجانًا ودون تسجيل.",
   label="رمز QR للدليل", lh="متوفر بلغات أخرى أيضًا",
   lt="كل الأوراق متوفرة بـ 9 لغات. اختر لغتك في أعلى الموقع:",
   foot="هذه الأوراق لا تُغني عن العلاج. للأسئلة: اسأل فريق العلاج."),
 "ro": dict(kicker="KOPFKOMPASS · CODURI QR", h1="Toate ghidurile – doar scanați",
   intro="Îndreptați camera telefonului spre un cod și se deschide fișa. Citiți, tipăriți, distribuiți. Gratuit, fără înregistrare.",
   label="Cod QR pentru ghid", lh="Și în alte limbi",
   lt="Toate fișele sunt disponibile în 9 limbi. Alegeți limba în partea de sus a site-ului:",
   foot="Fișele nu înlocuiesc tratamentul. Întrebări? Adresați-vă echipei de tratament."),
 "ru": dict(kicker="KOPFKOMPASS · QR-КОДЫ", h1="Все памятки – просто отсканируйте",
   intro="Наведите камеру телефона на код – откроется памятка. Читать, распечатать, поделиться. Бесплатно, без регистрации.",
   label="QR-код к памятке", lh="Есть и на других языках",
   lt="Все памятки доступны на 9 языках. Выберите язык вверху сайта:",
   foot="Памятки не заменяют лечение. Вопросы? Обратитесь к лечащей команде."),
 "uk": dict(kicker="KOPFKOMPASS · QR-КОДИ", h1="Усі пам’ятки – просто відскануйте",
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
    for s in SHEETS:
        url = f"https://{SITE}/{lang}/{s['slug']}/"
        cards.append(f'''<div class="card" style="--c:{s['color']}">
  <div class="txt"><div class="lab">{e(t['label'])}</div>
    <div class="ttl"><span class="ic">{('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + ICONS[s['icon']] + '</svg>')}</span>{e(tval(s['title'], lang))}</div>
    <div class="desc">{e(tval(s['desc'], lang))}</div>
    <div class="url" dir="ltr">{SITE}/{lang}/{s['slug']}</div></div>
  <div class="qr">{qr_svg(url)}</div></div>''')
    names = " · ".join(f'<b>{e(l["name"])}</b>' if l["code"] == lang else e(l["name"]) for l in LANGS)
    rtl = L["dir"] == "rtl"
    return f'''<!DOCTYPE html><html lang="{lang}" dir="{L['dir']}"><head><meta charset="utf-8"><style>
{font_css()}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:210mm;height:297mm}}
body{{font-family:"Atkinson Hyperlegible","PT Sans","IBM Plex Sans Arabic",sans-serif;color:#1D1B2F;background:#fff;
 padding:11mm 14mm 9mm;display:flex;flex-direction:column;gap:4mm;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
h1,.ttl,.lh{{font-family:"Bricolage Grotesque","Rubik","Cairo",sans-serif}}
.bar{{flex:none;display:flex;height:5px;border-radius:3px;overflow:hidden}} .bar i{{flex:1}}
.kick{{font-family:"Bricolage Grotesque","Rubik","Cairo",sans-serif;font-weight:800;font-size:10.5pt;letter-spacing:{'0' if rtl else '2.2px'};color:#6A4BA6;margin-top:3mm}}
h1{{font-weight:800;font-size:23pt;line-height:1.1;margin-top:1mm}}
.intro{{font-size:11.5pt;line-height:1.4;color:#3A3750;margin-top:1.5mm;max-width:165mm}}
.grid{{display:grid;grid-template-columns:1fr 1fr;grid-auto-rows:1fr;gap:3.5mm;flex:1;min-height:0}}
.card{{display:flex;align-items:center;gap:4mm;border-radius:4mm;padding:2.5mm 3.5mm;background:color-mix(in srgb,var(--c) 9%,white);
 border:1.2px solid color-mix(in srgb,var(--c) 35%,white);border-{'right' if rtl else 'left'}:2.2mm solid var(--c)}}
.txt{{flex:1;min-width:0;display:flex;flex-direction:column;gap:1.2mm}}
.lab{{font-size:8pt;font-weight:700;letter-spacing:{'0' if rtl else '1px'};text-transform:uppercase;color:color-mix(in srgb,var(--c) 85%,black)}}
.ttl{{font-weight:800;font-size:16pt;line-height:1.1;display:flex;align-items:center;gap:2mm;color:#1D1B2F}}
.ic{{flex:none;width:8mm;height:8mm;border-radius:50%;background:var(--c);color:#fff;display:flex;align-items:center;justify-content:center}}
.ic svg{{width:5mm;height:5mm}}
.desc{{font-size:9.5pt;line-height:1.3;color:#3A3750}}
.url{{font-size:7.5pt;font-weight:700;color:#4A4760;margin-top:.5mm;{'text-align:right;' if rtl else ''}}}
.qr{{flex:none;width:34mm;height:34mm;background:#fff;padding:2mm;border-radius:2.5mm}}
.qr svg{{width:100%;height:100%;display:block}}
.langs{{flex:none;display:flex;align-items:center;gap:5mm;border-radius:4mm;padding:3mm 5mm;background:#F4F1FA;border:1.2px solid #D9D0EC}}
.langs .t{{flex:1}} .lh{{font-weight:800;font-size:13pt;margin-bottom:1mm}}
.langs p{{font-size:10pt;line-height:1.4;color:#3A3750}} .langs .n{{margin-top:1.5mm;font-size:10pt;color:#1D1B2F}}
.langs .home{{font-size:10pt;font-weight:700;margin-top:1.5mm}}
.langs .qr{{width:25mm;height:25mm;padding:1.5mm}}
.foot{{flex:none;display:flex;justify-content:space-between;gap:6mm;font-size:8pt;color:#5d5a6e;border-top:1px solid #ebe5da;padding-top:2mm}}
</style></head><body>
<div class="bar">{''.join(f'<i style="background:{c}"></i>' for c in ['#F2B200','#F07F2D','#CC4A2E','#BE3A72','#6A4BA6','#262F6E'])}</div>
<div style="flex:none"><div class="kick">{e(t['kicker'])}</div><h1>{e(t['h1'])}</h1><p class="intro">{e(t['intro'])}</p></div>
<div class="grid">{''.join(cards)}</div>
<div class="langs"><div class="t"><div class="lh">{e(t['lh'])}</div><p>{e(t['lt'])}</p>
 <p class="n">{names}</p><p class="home" dir="ltr" style="{'text-align:right' if rtl else ''}">{SITE}</p></div>
 <div class="qr">{qr_svg(f"https://{SITE}/")}</div></div>
<div class="foot"><span>{e(t['foot'])}</span><span dir="ltr">{SITE}</span></div>
</body></html>'''


def main(langs):
    from playwright.sync_api import sync_playwright
    from type3fix import fix
    from pdf_schriften_pruefen import check
    out = ROOT / "pdf" / "qr-uebersicht"; out.mkdir(parents=True, exist_ok=True)
    tmpdir = HERE / "build"; tmpdir.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 794, "height": 1123})
        for lang in langs:
            h = tmpdir / f"{lang}.html"; h.write_text(page(lang), encoding="utf-8")
            pg.goto(h.as_uri()); pg.wait_for_timeout(300)
            pg.evaluate("document.fonts.ready")
            over = pg.evaluate("document.documentElement.scrollHeight > 1123+1 || document.querySelector('.bar').getBoundingClientRect().height < 4 || [...document.querySelectorAll('.card')].some(el=>el.scrollHeight>el.clientHeight+1 || el.getBoundingClientRect().bottom > document.querySelector('.langs').getBoundingClientRect().top) || [...document.querySelectorAll('.card .txt')].some(el=>el.scrollHeight>el.clientHeight+1)")
            raw = tmpdir / f"{lang}.raw.pdf"
            pg.pdf(path=str(raw), format="A4", print_background=True, prefer_css_page_size=True)
            pg.screenshot(path=str(tmpdir / f"{lang}.png"), full_page=True)
            fix(str(raw), str(out / f"{lang}.pdf")); raw.unlink()
            _, _, errs = check(str(out / f"{lang}.pdf"))
            print(f"{lang}: {'ÜBERLAUF! ' if over else ''}{'Schriftfehler ' + str(errs[:2]) if errs else 'OK'}")
        b.close()


if __name__ == "__main__":
    main(sys.argv[1:] or [l["code"] for l in LANGS])
