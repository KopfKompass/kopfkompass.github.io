"""Prüft alle eingebetteten Schriften einer PDF:
- keine Type-3-Schriften
- keine Glyphen mit überlappenden Konturen (CFF und TrueType)
Aufruf: python3 pdf_schriften_pruefen.py a.pdf [b.pdf ...]  -> Exit-Code 1 bei Fehlern
"""
import sys, io
import pikepdf, pathops
from fontTools.cffLib import CFFFontSet
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen


def overlap(drawfn):
    p = pathops.Path()
    drawfn(p.getPen())
    if not list(p.contours):
        return 0.0
    a1 = abs(p.area)
    q = pathops.Path(p)
    q.simplify(fix_winding=True)
    a2 = abs(q.area)
    return abs(a1 - a2) / max(a2, 1.0)


def check(path):
    errs = []
    nfonts = nglyphs = 0
    pdf = pikepdf.open(path)
    seen = set()
    for o in pdf.objects:
        if not isinstance(o, pikepdf.Dictionary):
            continue
        if o.get('/Subtype') == '/Type3':
            errs.append('Type-3-Schrift vorhanden')
            continue
        if o.get('/Type') != '/FontDescriptor':
            continue
        name = str(o.get('/FontName'))
        for key in ('/FontFile3', '/FontFile2'):
            if key not in o:
                continue
            data = o[key].read_bytes()
            if (name, len(data)) in seen:
                continue
            seen.add((name, len(data)))
            nfonts += 1
            try:
                if key == '/FontFile3' and str(o[key].get('/Subtype')) == '/Type1C':
                    cs = CFFFontSet(); cs.decompile(io.BytesIO(data), None)
                    top = cs[cs.fontNames[0]]
                    gs = top.CharStrings
                    for g in gs.keys():
                        nglyphs += 1
                        rp = DecomposingRecordingPen(gs); gs[g].draw(rp)
                        r = overlap(lambda pen: rp.replay(pen))
                        if r > 0.002:
                            errs.append(f'{name} {g}: Überlappung {r:.1%}')
                elif key == '/FontFile3':
                    errs.append(f'{name}: FontFile3 Typ {o[key].get("/Subtype")} nicht geprüft')
                elif key == '/FontFile2':
                    tt = TTFont(io.BytesIO(data))
                    gset = tt.getGlyphSet()
                    for g in tt.getGlyphOrder():
                        nglyphs += 1
                        rp = DecomposingRecordingPen(gset); gset[g].draw(rp)
                        r = overlap(lambda pen: rp.replay(pen))
                        if r > 0.002:
                            errs.append(f'{name} {g}: Überlappung {r:.1%}')
            except Exception as e:
                errs.append(f'{name}: nicht lesbar ({e.__class__.__name__}: {e})')
    return nfonts, nglyphs, errs


if __name__ == '__main__':
    bad = 0
    for f in sys.argv[1:]:
        nf, ng, errs = check(f)
        status = 'OK' if not errs else f'FEHLER ({len(errs)})'
        print(f'{f}: {nf} Schriften, {ng} Glyphen – {status}')
        for e in errs[:8]:
            print('   ', e)
        bad += bool(errs)
    sys.exit(1 if bad else 0)
