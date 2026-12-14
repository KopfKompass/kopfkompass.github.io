"""Wandelt Type-3-Schriften (von Chrome/Skia bei variablen Fonts erzeugt) in echte
eingebettete CFF-Schriften (Type1C) um. Text bleibt auswählbar (ToUnicode bleibt).

Aufruf: python3 type3fix.py in.pdf out.pdf
"""
import sys, io
import pikepdf
import pathops
from fontTools.pens.roundingPen import RoundingPen
from pikepdf import Name, Dictionary, Array
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen


def glyph_outline(stream, sx, sy, pen):
    pts = None
    start = None
    cur = None
    opened = False
    for operands, op in pikepdf.parse_content_stream(stream):
        op = str(op)
        v = [float(x) for x in operands] if op in ('m', 'l', 'c', 'v', 'y', 're') else None
        P = lambda x, y: (x * sx, y * sy)
        if op == 'm':
            if opened: pen.closePath()
            cur = start = P(*v); pen.moveTo(cur); opened = True
        elif op == 'l':
            p = P(*v)
            if p != cur: pen.lineTo(p); cur = p
        elif op == 'c':
            a, b, c = P(v[0], v[1]), P(v[2], v[3]), P(v[4], v[5])
            pen.curveTo(a, b, c); cur = c
        elif op == 'v':
            b, c = P(v[0], v[1]), P(v[2], v[3])
            pen.curveTo(cur, b, c); cur = c
        elif op == 'y':
            a, c = P(v[0], v[1]), P(v[2], v[3])
            pen.curveTo(a, c, c); cur = c
        elif op == 're':
            x, y, w, h = v
            if opened: pen.closePath()
            p0 = P(x, y); pen.moveTo(p0); pen.lineTo(P(x + w, y)); pen.lineTo(P(x + w, y + h)); pen.lineTo(P(x, y + h))
            pen.closePath(); opened = False; cur = p0
        elif op == 'h':
            if opened: pen.closePath(); opened = False
        elif op in ('f', 'F', 'f*', 'n'):
            if opened: pen.closePath(); opened = False
        elif op in ('d0', 'd1', 'g', 'G', 'rg', 'RG', 'k', 'K', 'q', 'Q'):
            pass
        else:
            raise ValueError('Operator nicht unterstützt: ' + op)
    if opened: pen.closePath()


def convert_font(pdf, f, idx):
    fm = [float(x) for x in f.FontMatrix]
    a, b, c, d, e, ff = fm
    assert b == 0 and c == 0 and e == 0 and ff == 0, fm
    upm = round(1 / abs(a))
    sx = 1 if a > 0 else -1
    sy = 1 if d > 0 else -1
    assert abs(abs(d) - abs(a)) < 1e-9, fm
    enc = f.Encoding
    diffs = enc.Differences
    code2name = {}
    code = None
    for it in diffs:
        if isinstance(it, (int, float)) or (isinstance(it, pikepdf.Object) and it._type_code in (pikepdf.ObjectType.integer, pikepdf.ObjectType.real)):
            code = int(it)
        else:
            code2name[code] = str(it)[1:]
            code += 1
    first = int(f.FirstChar)
    widths = [float(w) for w in f.Widths]
    cp = f.CharProcs
    names = ['.notdef']
    charstrings = {}
    metrics = {}
    # notdef leer
    pen = T2CharStringPen(0, None); charstrings['.notdef'] = pen.getCharString(); metrics['.notdef'] = (0, 0)
    gname_map = {}
    for code_, gname in sorted(code2name.items()):
        if gname in gname_map: continue
        new = 'g%d' % len(names)
        gname_map[gname] = new
        names.append(new)
        w3 = widths[code_ - first] if 0 <= code_ - first < len(widths) else 0
        adv = round(w3 * abs(a) * upm)
        pen = T2CharStringPen(adv, None)
        if Name('/' + gname) in cp:
            # Überlappende Konturen (typisch für variable Schriften) vereinigen:
            # sonst zeigen Adobe & Co. bei kleiner Zoomstufe helle "Löcher" an den Überlappungen.
            path = pathops.Path()
            glyph_outline(cp[Name('/' + gname)], sx, sy, path.getPen())
            path.simplify(fix_winding=True, keep_starting_points=False, clockwise=False)
            path.draw(RoundingPen(pen))
        charstrings[new] = pen.getCharString()
        metrics[new] = (adv, 0)
    psname = 'KK%03dT3' % idx
    fb = FontBuilder(upm, isTTF=False)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap({})
    fb.setupCFF(psname, {'FullName': psname}, charstrings, {})
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=upm, descent=-upm // 4)
    fb.setupNameTable({'familyName': psname, 'styleName': 'Regular'})
    fb.setupOS2(); fb.setupPost()
    cff = fb.font['CFF ']
    buf = io.BytesIO(); cff.cff.compile(buf, fb.font)
    cffbytes = buf.getvalue()
    # Schrift-Dict umbauen (in place, damit alle Verweise gültig bleiben)
    ff_stream = pikepdf.Stream(pdf, cffbytes)
    ff_stream.Subtype = Name('/Type1C')
    bb = [float(x) for x in f.FontBBox]
    xs = sorted([bb[0] * sx, bb[2] * sx]); ys = sorted([bb[1] * sy, bb[3] * sy])
    desc = Dictionary(Type=Name('/FontDescriptor'), FontName=Name('/' + psname), Flags=4,
                      FontBBox=Array([round(xs[0]), round(ys[0] * 1000 / upm * upm / 1000), round(xs[1]), round(ys[1])]),
                      ItalicAngle=0, Ascent=1000, Descent=-250, CapHeight=700, StemV=80,
                      FontFile3=pdf.make_indirect(ff_stream))
    # FontBBox in 1/1000 Text-Einheiten
    k = 1000 / upm
    desc.FontBBox = Array([round(xs[0] * k), round(ys[0] * k), round(xs[1] * k), round(ys[1] * k)])
    newdiffs = Array()
    for code_, gname in sorted(code2name.items()):
        newdiffs.append(code_); newdiffs.append(Name('/' + gname_map[gname]))
    new_widths = Array([round(w * abs(a) * 1000, 3) for w in widths])
    tounicode = f.get('/ToUnicode')
    for key in list(f.keys()):
        del f[key]
    f.Type = Name('/Font'); f.Subtype = Name('/Type1'); f.BaseFont = Name('/' + psname)
    f.FirstChar = first; f.LastChar = first + len(widths) - 1; f.Widths = new_widths
    f.Encoding = Dictionary(Type=Name('/Encoding'), Differences=newdiffs)
    f.FontDescriptor = pdf.make_indirect(desc)
    if tounicode is not None: f.ToUnicode = tounicode


def fix_truetype_overlaps(pdf):
    """Entfernt überlappende Konturen in eingebetteten TrueType-Schriften (FontFile2)."""
    from fontTools.ttLib import TTFont
    from fontTools.ttLib.removeOverlaps import removeOverlaps
    done = {}
    n = 0
    for o in list(pdf.objects):
        if not (isinstance(o, pikepdf.Dictionary) and o.get('/Type') == '/FontDescriptor' and '/FontFile2' in o):
            continue
        st = o.FontFile2
        key = st.objgen
        if key in done:
            continue
        data = st.read_bytes()
        tt = TTFont(io.BytesIO(data))
        if 'glyf' not in tt:
            done[key] = 0; continue
        before = io.BytesIO(); tt.save(before)
        removeOverlaps(tt, removeHinting=True)
        buf = io.BytesIO(); tt.save(buf)
        new = buf.getvalue()
        st.write(new)
        for k in ('/Length1', '/Length2', '/Length3'):
            if k in st: del st[k]
        st.Length1 = len(new)
        done[key] = 1; n += 1
    return n


def fix(inp, out):
    pdf = pikepdf.open(inp)
    n = 0
    for obj in list(pdf.objects):
        if isinstance(obj, pikepdf.Dictionary) and obj.get('/Type') == '/Font' and obj.get('/Subtype') == '/Type3':
            convert_font(pdf, obj, n); n += 1
    fix_truetype_overlaps(pdf)
    pdf.save(out, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
    return n


if __name__ == '__main__':
    print(fix(sys.argv[1], sys.argv[2]), 'Type-3-Schriften umgewandelt')
