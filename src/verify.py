"""Run from the directory containing the compiled font and specimens."""
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from pathlib import Path
import unicodedata as ud
import subprocess as sp
file=Path('JBMMath-Regular.ttf')
f=TTFont(file,checkChecksums=2)
c=f.getBestCmap()
font=hb.Font(hb.Face(file.read_bytes()))
assert font.face.has_math_data and font.face.upem==1000
assert font.get_math_constant(hb.OTMathConstant.AXIS_HEIGHT)==330
print('UPM 1000 / math axis 330 /',len(c),'codepoints /',len(f.getGlyphOrder()),'glyphs')
def shape(s,**features):
    b=hb.Buffer();b.add_str(s);b.guess_segment_properties();hb.shape(font,b,features)
    return [(x.codepoint,y.x_advance) for x,y in zip(b.glyph_infos,b.glyph_positions)]
spaces={0x2000:600,0x2001:1200,0x2002:600,0x2003:1200,0x2004:400,0x2005:300,0x2006:200,0x2007:600,0x2008:600,0x2009:200,0x200a:100,0x202f:200,0x205f:267}
for k,n in c.items():
    width=f['hmtx'][n][0]
    if k in spaces:assert width==spaces[k]
    elif ud.category(chr(k)) in ('Mn','Me','Cf') and k!=0xad:assert width==0
    else:assert width and width%600==0,(k,n,width)
print('Grid and functional spaces OK')
for s in ['a+b=c','𝑥𝑦𝑧','𝕩𝕪𝕫','ℋℒ𝒵','0123456789','𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡','->=>!=','αβγδεϵϑϰϕϱ']:
    assert len(shape(s))==len(s) and all(g and w==600 for g,w in shape(s)),s
assert all(g and w==1200 for g,w in shape('⟵⟶⟷⟸⟹⟺⟼'))
assert shape('0')!=shape('0',ss01=True)
assert f['glyf'][f.getGlyphName(shape('0',ss01=True)[0][0])].numberOfContours==2
print('HarfBuzz OK / no programming ligatures / ss01 plain zero')
for axis,dr in [('Vert','ttb'),('Horiz','ltr')]:
    v=f['MATH'].table.MathVariants
    cv=getattr(v,axis+'GlyphCoverage').glyphs
    total=parts=0
    for n in cv:
        gid=f.getGlyphID(n)
        variants=font.get_math_glyph_variants(gid,dr)
        sizes=[a.advance for a in variants]
        assert sizes and sizes==sorted(set(sizes)),(n,sizes)
        total+=len(sizes)
        p,ic=font.get_math_glyph_assembly(gid,dr)
        if p:
            parts+=1
            assert all(min(a.end_connector_length,b.start_connector_length)>=36 for a,b in zip(p,p[1:]))
    print(axis,len(cv),'constructions /',total,'variant records /',parts,'assemblies')
for pdf in ['Specimen','proof','stress','limits','caps','Radicals','Compare','Detail','check','Complex','Layout','Extended','Atlas','Tuning','Spacing','Operators','Symbols','Families']:
    if not Path(pdf+'.pdf').is_file():continue
    rows=sp.check_output(['pdffonts',pdf+'.pdf']).decode().splitlines()[2:]
    expected={'JBMMath-Regular','JBMMath-Bold'} if pdf=='Specimen' else {'JBMMath-Regular'}
    assert {row.split()[0].split('+')[-1] for row in rows}==expected,rows
    print(pdf,'PDF fonts OK')





uv=next(t.uvsDict for t in f['cmap'].tables if t.format==14)
assert len(uv[0xfe00])==len(uv[0xfe01])==104
for cp,n in uv[0xfe00]:
    s=chr(cp)
    assert shape(s+'\ufe00')==shape(s,ss02=True)==[(f.getGlyphID(n),600)]
    assert shape(s+'\ufe01')==shape(s)!=shape(s,ss02=True)
    g=f['glyf'][n]
    assert 0<=g.xMin<g.xMax<=600
    assert list(g.coordinates)!=list(f['glyf'][c[cp]].coordinates)
print('104 Cal / Scr pairs checked with VS1, VS2 and ss02')
# A join with reversed contours creates a hole or an extra island.
for a in '←→↤↦↔⟵⟶⟷⟻⟼⟿↞↠↣↢⤔⤕⤖⤗⤘':
    assert f['glyf'][c[ord(a)]].numberOfContours==1,a
for a,count in zip('⤌⤍⤎⤏⤐⤑',(2,2,3,3,3,7)):
    assert f['glyf'][c[ord(a)]].numberOfContours==count,a
for n in ['intsum0','intsum1']:
    assert f['glyf'][n].numberOfContours==3,n
print('Arrow joins and dash counts / both summation-integral counters OK')
from operators import SIGNS,SMALL,HARPOONS
v=f['MATH'].table.MathVariants
vv=dict(zip(v.VertGlyphCoverage.glyphs,v.VertGlyphConstruction))
for a in SIGNS:
    variants=vv[c[ord(a)]].MathGlyphVariantRecord
    assert len(variants)==2
    for j,r in enumerate(variants):
        n=r.VariantGlyph;g=f['glyf'][n];w=f['hmtx'][n][0]
        assert w==600*(j+1) and 0<=g.xMin<g.xMax<=w,a
        assert g.yMin+g.yMax==660 and g.yMax-g.yMin==r.AdvanceMeasurement
for a in HARPOONS+'↑↓↕⇑⇓⇕':
    assert f['glyf'][c[ord(a)]].numberOfContours==(2 if a in '⇌⇋⇕' else 1),a
for a in '𝒻𝓯':
    g=f['glyf'][c[ord(a)]]
    assert g.numberOfContours==2
for a in '𝔨𝖐':
    assert f['glyf'][c[ord(a)]].numberOfContours==2
assert shape('ℏ',ss03=True)!=shape('ℏ') and shape('ℏ',ss03=True)[0][1]==600
print(len(SIGNS),'operator pairs / harpoons / single-loop f / blackletter k / Planck ss03 OK')
import pathops
pairs=['⬳⟿','⬷⤐','⬸⤑','⬹⤔','⬺⤕','⬻⤖','⬼⤗','⬽⤘','⤳⬿','⭃⥷','⭄⥺','⤀⬴','⤁⬵','⟴⬲','⤙⤚','⤛⤜']
for ab in pairs:
    p,q=[f['glyf'][c[ord(a)]] for a in ab]
    w,w2=[f['hmtx'][c[ord(a)]][0] for a in ab]
    assert w==w2 and abs(p.xMin+q.xMax-w)<=1 and abs(p.xMax+q.xMin-w)<=1 and p.yMin==q.yMin and p.yMax==q.yMax,ab
for a in '⦀⟮⟯⦋⦌⦍⦎⦏⦐⦑⦒⦅⦆⦃⦄⦗⦘❲❳⧼⧽⦚⧘⧙⧚⧛⦉⦊⟬⟭⦓⦔⦕⦖':
    sizes=[r.AdvanceMeasurement for r in vv[c[ord(a)]].MathGlyphVariantRecord]
    assert sizes==sorted(set(sizes)) and len(sizes)>=12
for cp in [int(s,16) for s in Path('sources/review220.tsv').read_text().split()]:
    p=pathops.Path()
    f['glyf'][c[cp]].draw(p.getPen(),f['glyf'])
    assert min(abs(q.area) for q in p.contours)>=1000,hex(cp)
print('Mirror dimensions, 34 growing fences and 945 small-contour checks OK')

# Compare actual outlines, since distinct glyph IDs can hide identical shapes.
for weight in ('Regular', 'Bold'):
    path = Path(f'JBMMath-{weight}.ttf')
    face = TTFont(path)
    hbface = hb.Font(hb.Face(path.read_bytes()))
    for greek, latin in [(0x3b1, 97), (0x1d6c2, 0x1d41a),
                         (0x1d6fc, 0x1d44e), (0x1d736, 0x1d482)]:
        for offset, letter in [(0,'a'), (6,'n'), (12,'v'), (14,'o'),
                               (16,'p'), (20,'u'), (22,'x')]:
            for grade in range(3):
                outlines = []
                for cp in (greek + offset, latin + ord(letter) - 97):
                    buf = hb.Buffer()
                    buf.add_str(chr(cp))
                    buf.guess_segment_properties()
                    hb.shape(hbface, buf, {'ssty': grade})
                    gid = buf.glyph_infos[0].codepoint
                    assert gid and buf.glyph_positions[0].x_advance == 600
                    glyph = face['glyf'][face.getGlyphName(gid)]
                    outlines.append(glyph.getCoordinates(face['glyf'])[0])
                assert outlines[0] != outlines[1], (weight, greek + offset, letter, grade)
    face.close()
print('Greek and Latin outlines distinct in both weights and all script sizes')
