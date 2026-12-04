# KopfKompass

Kostenlose Infoblätter (PDF) in mehreren Sprachen – https://kopfkompass.github.io

## Neue oder aktualisierte Blätter

1. PDF ablegen unter `pdf/<slug>/<sprache>.pdf` (z. B. `pdf/schlaf/en.pdf`). Bei Updates **gleichen Namen behalten** – die QR-Codes bleiben gültig.
2. Neues Blatt? Eintrag in `data/site.json` unter `sheets` ergänzen.
3. `python3 tools/build.py` ausführen (erzeugt Seiten, Vorschaubilder, QR-Codes).

Sprachen: de en pl es tr ar ro ru uk · QR-Codes: `qr/<sprache>/<slug>.svg|png`
Schriften: Bricolage Grotesque, Atkinson Hyperlegible (SIL OFL 1.1, lokal in `assets/fonts`).
