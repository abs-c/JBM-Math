"""Build JBM Math from unmodified JetBrains Mono 2.304 static TTFs."""
from pathlib import Path
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.otlLib.builder import buildMathTable
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.svgLib.path import parse_path
from fontTools.ttLib.tables.otTables import MathConstants
import unicodedata as ud, math
root=Path(__file__).resolve().parent
source_dir=root/'JBM' if (root/'JBM').is_dir() else root.parent/'JBM'
fonts=[TTFont(source_dir/f'JetBrainsMono-{s}.ttf',recalcTimestamp=False) for s in ['Regular','Italic','Bold','BoldItalic']]
f=fonts[0]
maps=[x.getBestCmap().copy() for x in fonts]
sets=[x.getGlyphSet() for x in fonts]
c=maps[0].copy()
# A blank, unrelated Bamum mapping in the upstream build prevents fallback.
if 0x16910 in c and not f['glyf'][c[0x16910]].numberOfContours: del c[0x16910]
gly=f['glyf']
for key in ['fpgm','prep','cvt ','GSUB','GPOS','GDEF','gasp']:
    del f[key]
for n in f.getGlyphOrder(): gly[n].removeHinting()
f['head'].flags &= ~12
f['post'].isFixedPitch=0
V,H,VA,HA,acc,ic={},{},{},{},{},{}
def name(ch): return c[ord(ch)]
def put(n,p,w=600,ch=None):
    g=p.glyph() if isinstance(p,TTGlyphPen) else p
    gly[n]=g
    g.recalcBounds(gly)
    f['hmtx'][n]=(int(w),getattr(g,'xMin',0))
    if ch: c[ord(ch)]=n
    return n
def draw(n,d,w=600,ch=None):
    p=TTGlyphPen(None)
    parse_path(d,p)
    return put(n,p,w,ch)
def shape(ch,d,w=600):
    return draw('gm%04X'%ord(ch),d,w,ch)
def copy(n,src,style=0,w=600,trans=(1,0,0,1,0,0),fn=None,ch=None):
    r=DecomposingRecordingPen(sets[style])
    sets[style][src].draw(r)
    p=TTGlyphPen(None)
    r.replay(TransformPen(p,trans))
    g=p.glyph()
    if fn:
        for j,(x,y) in enumerate(g.coordinates):
            a,b=fn(x,y);g.coordinates[j]=round(a),round(b)
    return put(n,g,w,ch)
def box(l,b,r,t):return f'M{l} {b}V{t}H{r}V{b}Z '
def poly(*pts):return 'M'+' L'.join(f'{x} {y}' for x,y in pts)+'Z '
def ring(x,y,a,b,t):
    return f'M{x-a} {y} a{a} {b} 0 1 1 {2*a} 0 a{a} {b} 0 1 1 {-2*a} 0 Z M{x-a+t} {y} a{a-t} {b-t} 0 1 0 {2*(a-t)} 0 a{a-t} {b-t} 0 1 0 {-2*(a-t)} 0 Z '
# Explicit spaces are independent of automatic math glue.
spaces={0x200b:0,0x2000:600,0x2001:1200,0x2002:600,0x2003:1200,0x2004:400,0x2005:300,0x2006:200,0x2007:600,0x2008:600,0x2009:200,0x200a:100,0x202f:200,0x205f:267,0x2060:0,0x2061:0,0x2062:0,0x2063:0,0x2064:0}
for k,w in spaces.items():put('sp%04X'%k,TTGlyphPen(None),w,chr(k))
from greek import OUTLINES
for cp,outline in OUTLINES.items():
    draw(c[cp],outline)
# Variant Greek and letterlike symbols
shape('ϵ','M511 550H323Q64 550 64 275Q64 0 323 0H511V77H323Q169 77 154 237H475V313H154Q169 473 323 473H511Z')
shape('ϱ','M94 -180V349Q94 560 304 560Q510 560 510 350V200Q510 -10 311 -10Q227 -10 181 46V-15Q181 -105 271 -105H332V-180Z M181 202Q181 68 305 68Q420 68 420 200V351Q420 482 303 482Q181 482 181 351Z')
shape('ϰ','M60 0V550H148V292L313 487Q376 562 447 562H527V482H463Q417 482 375 430L272 311L393 123Q422 78 467 78H546V0H452Q369 0 321 80L214 248L148 171V0Z')
shape('ϑ','M40 383H126V216Q126 68 274 68Q428 68 428 237V321H343Q117 321 117 536Q117 740 312 740Q516 740 516 508V400H586V321H516V237Q516 -10 274 -10Q40 -10 40 216Z M428 400V508Q428 661 312 661Q205 661 205 536Q205 400 343 400Z')
copy('ThetaSymbol',name('θ'),ch='ϴ',fn=lambda x,y:(x+(20 if x>300 else -20),y))
copy('planckBar.flat',maps[1][ord('ħ')],1)

import pathops
# Mathematical alphabets use a single face; regular and sans share outlines.
def styleglyph(ch,s):
    if s==0:return name(ch)
    n='m%d_%04X'%(s,ord(ch))
    if n not in f['hmtx'].metrics:
        if ord(ch) in maps[s] and ord(ch) not in OUTLINES:copy(n,maps[s][ord(ch)],s)
        else:
            base_g=gly[name(ch)]
            path=pathops.Path()
            base_g.draw(path.getPen(),gly)
            if s>=2:
                border=pathops.Path();border.addPath(path)
                border.stroke(38,pathops.LineCap.ROUND_CAP,pathops.LineJoin.ROUND_JOIN,4)
                border.convertConicsToQuads(.5)
                path=pathops.op(path,border,pathops.PathOp.UNION,clockwise=True)
                sy=(base_g.yMax-base_g.yMin)/(base_g.yMax-base_g.yMin+38)
                path=path.transform(.968,0,0,sy,9.6,base_g.yMin-(base_g.yMin-19)*sy)
            p=TTGlyphPen(None)
            slant=math.tan(math.radians(9)) if s%2 else 0
            path.draw(TransformPen(p,(1,0,slant,1,-300*slant,0)))
            put(n,p)
        if ch == 'ϕ' and s % 2:
            # Keep both counters and the bowl of JBM 2.304. Extend the
            # central stroke at 9 degrees in place of the two curved tails.
            g = gly[n]
            assert g.endPtsOfContours == [33, 41, 49]
            dx = round(180 * math.tan(math.radians(9)))
            for tip, join, sign in [(0, 1, -1), (26, 25, -1), (9, 8, 1), (17, 18, 1)]:
                x, y = g.coordinates[join]
                g.coordinates[tip] = x + sign * dx, y + sign * 180
                assert g.flags[tip] & 1
            for start, stop in [(27, 34), (10, 17)]:
                for j in reversed(range(start, stop)):
                    del g.coordinates[j]
                del g.flags[start:stop]
                g.endPtsOfContours = [i - (stop - start) for i in g.endPtsOfContours]
            put(n, g)
        if s%2:
            g=gly[n];ic[n]=max(0,g.xMax-565)
    return n
for cp in list(range(0x1d400,0x1d800))+[0x210e]:
    ch=chr(cp);label=ud.name(ch,'')
    if not label or any(t in label for t in ['FRAKTUR','SCRIPT','DOUBLE-STRUCK']):continue
    base=ud.normalize('NFKC',ch)
    if 0x1d6a8<=cp<0x1d7ca:
        base='ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡϴΣΤΥΦΧΨΩ∇αβγδεζηθικλμνξοπρςστυφχψω∂ϵϑϰϕϱϖ'[(cp-0x1d6a8)%58]
    if cp==0x210e:base='h'
    if len(base)!=1 or ord(base) not in c:continue
    s=2*('BOLD' in label)+int('ITALIC' in label or cp==0x210e)
    c[cp]=styleglyph(base,s)
# Open the congested join between adjacent bold variant pi forms.
for n in ('m2_03D6','m3_03D6'):
    g=gly[n]
    for j,(x,y) in enumerate(g.coordinates):
        g.coordinates[j]=round(300+.94*(x-300)),y
    put(n,g)
# Planck constant shares the italic h shoulder. The angled cut clears the bowl.
path=pathops.Path();gly[name('ℎ')].draw(path.getPen(),gly)
cut=pathops.Path();parse_path(poly((34,530),(47,614),(397,728),(384,644)),cut.getPen())
p=TTGlyphPen(None);pathops.op(path,cut,pathops.PathOp.UNION,clockwise=True).draw(p)
put('planckBar',p,600,'ℏ')
# Supply true dotless forms in bold styles as well as plain italic.
for s in (2,3):
    for ch in 'ıȷ':
        n=styleglyph(ch,s)
        g=gly[n]
        acc[n]=round((g.xMin+g.xMax)/2)+(36 if s==3 else 0)
# Unmarked zero from the two outer contours of the native zero
z=gly['zero']
p=TTGlyphPen(None)
from fontTools.pens.recordingPen import RecordingPen
r=RecordingPen();z.draw(r,gly)
for op,args in r.value:
    if op=='moveTo' and args[0][1]==310:break
    getattr(p,op)(*args)
put('zero.plain',p)
assert gly['zero.plain'].numberOfContours==2
# Outline the native ExtraBold skeleton with two 36-unit strokes.
heavy=TTFont(source_dir/'JetBrainsMono-ExtraBold.ttf')
hs=heavy.getGlyphSet()
for i in range(10):
    path=pathops.Path()
    hs[heavy.getBestCmap()[48+i]].draw(path.getPen())
    if i==0:
        path=list(path.contours);outer=pathops.Path()
        for contour in sorted(path,key=lambda q:abs(q.area),reverse=True)[:2]:outer.addPath(contour)
        path=outer
    if i in (3,6,8,9):
        # Shallow shoulders leave a continuous channel after insetting.
        d={3:'M296 -10Q52 -10 52 200H202Q202 120 296 120Q390 120 390 201V248Q390 334 286 334H186V449L351 600H82V730H518V606L390 482Q540 435 540 260V200Q540 -10 296 -10Z',
           6:'M300 -10Q45 -10 45 231Q45 334 116 455L266 730H437L300 489Q555 489 555 231Q555 -10 300 -10Z',
           8:'M300 -10Q44 -10 44 205Q44 316 126 384Q65 443 65 540Q65 740 300 740Q535 740 535 540Q535 443 474 384Q556 316 556 205Q556 -10 300 -10Z'}
        outer=pathops.Path()
        parse_path(d[6 if i==9 else i],outer.getPen())
        if i==9:outer=outer.transform(-1,0,0,-1,600,730)
        for inner in list(path.contours)[1:]:outer.addPath(inner)
        path=outer
    line=pathops.Path();line.addPath(path)
    line.stroke(72,pathops.LineCap.BUTT_CAP,pathops.LineJoin.MITER_JOIN,4)
    line.convertConicsToQuads(.5)
    outline=pathops.op(path,line,pathops.PathOp.INTERSECTION,clockwise=True)
    p=TTGlyphPen(None);outline.draw(p)
    put('double%d'%i,p,600,chr(0x1d7d8+i))
from scriptcaps import script
for i in range(26):
    cp={1:0x212c,4:0x2130,5:0x2131,7:0x210b,8:0x2110,11:0x2112,12:0x2133,17:0x211b}.get(i,0x1d49c+i)
    put('script'+chr(65+i),script(i),600,chr(cp))
from hands import letters
letters(put)
from hands import hand
calmap={}
for cp,n in c.items():
    if not n.startswith(('script','hand0_','hand1_')) or cp<0x2100:continue
    i=ord(n[-1])-65 if n.startswith('script') else int(n[-2:])
    style=int(n.startswith('hand1_'))
    alt=put(f'cal{style}_{i:02}',hand(i,bold=style,cal=True))
    calmap[cp]=alt
    acc[alt]=318
assert len(calmap)==104
# Limit the widest double-struck forms without moving the cell origin.
for cp,n in c.items():
    if 'DOUBLE-STRUCK' not in ud.name(chr(cp),'') or cp>0x1d56b:continue
    g=gly[n]
    if cp in (0x1d53c,0x1d53d,0x1d543,0x1d55b):
        for j,(x,y) in enumerate(g.coordinates):
            if cp==0x1d55b:
                x=32 if x==95 else x-27
            else:x+=20
            g.coordinates[j]=x,y
        put(n,g)
    if g.isComposite() or g.xMin>=28 and g.xMax<=572:continue
    sx=min(1,544/(g.xMax-g.xMin))
    mid=(g.xMin+g.xMax)/2
    for j,(x,y) in enumerate(g.coordinates):g.coordinates[j]=round(300+(x-mid)*sx),y
    put(n,g)
# Additional operators and arrows
for a,b in [('≽','≼'),('∋','∈'),('≕','≔'),('⊐','⊏'),('⊒','⊑'),('⋋','⋌'),('⋑','⋐'),('⋊','⋉'),('⋏','⋎')]:
    if ord(a) not in c and ord(b) in c:copy('mirror%04x'%ord(a),name(b),trans=(-1,0,0,1,600,0) if a!='⋏' else (1,0,0,-1,0,660),ch=a)
shape('∝','M554 511Q439 511 348 330Q439 149 554 149V70Q415 70 305 252Q221 91 137 91Q8 91 8 330Q8 569 137 569Q221 569 305 408Q415 590 554 590Z M261 330Q184 492 137 492Q82 492 82 330Q82 168 137 168Q184 168 261 330Z')
shape('∖',poly((66,718),(159,718),(534,-58),(441,-58)))
shape('∔',box(65,232,535,306)+box(263,34,337,504)+box(242,601,358,717))
shape('∟',box(70,65,150,595)+box(70,65,530,145))
shape('∠',poly((40,85),(40,168),(472,615),(530,559),(148,162),(561,162),(561,85)))
shape('≐',box(85,142,515,214)+box(85,355,515,427)+box(241,522,359,640))
shape('⊨',box(56,24,132,636)+box(125,179,551,251)+box(125,409,551,481))
shape('⊩',box(75,24,151,636)+box(223,24,299,636)+box(295,294,555,366))
shape('⟂',box(40,0,560,80)+box(258,0,342,724))
shape('∘', 'M124 330Q124 506 300 506Q476 506 476 330Q476 154 300 154Q124 154 124 330Z M201 330Q201 228 300 228Q399 228 399 330Q399 432 300 432Q201 432 201 330Z') if ord('∘') not in c else None
c[0x22c5]=name('∙')
for a in '⟵⟶⟷⟸⟹⟺⟼':
    left=a in '⟵⟷⟸⟺';right=a in '⟶⟷⟹⟺⟼';double=a in '⟸⟹⟺'
    d=''
    for y in ([233,427] if double else [330]):
        off=188 if double else 93
        d+=box(off if left else 52,y-37,1200-off if right else 1148,y+37)
    for side in ([1] if left else [])+([-1] if right else []):
        pts=[(32,330),(244,585),(346,585),(135,330),(346,75),(244,75)]
        d+=poly(*(pts if side==1 else [(1200-x,y) for x,y in pts[::-1]]))
    if a=='⟼':d+=box(52,127,128,533)
    shape(a,d,1200)
# Derived math operators, negated signs and combining dots.
copy('asteriskmath',name('*'),trans=(.84,0,0,.84,48,26),ch='∗')
c[0x2a2f]=name('×')
copy('mho',name('Ω'),trans=(-1,0,0,-1,600,730),ch='℧')
copy('reversedprime',name('′'),trans=(-1,0,0,1,600,0),ch='‵')
for count in (3,4):
    p=TTGlyphPen(None)
    for i in range(count):
        sets[0][name('\u0307')].draw(TransformPen(p,(.77,0,0,.85,-69-(count-1-i)*152+231,105)))
    put('dots%d'%count,p,0,chr(0x20db+count-3))
for ch,base in zip('≁≄∦⊬⊭↛⇏⇎↮⊊⊋','∼≃∥⊢⊨→⇒⇔↔⊆⊇'):
    p=TTGlyphPen(None)
    rec=DecomposingRecordingPen(sets[0]);sets[0][name(base)].draw(rec);rec.replay(p)
    slash=poly((134,-74),(388,734),(466,734),(212,-74)) if ch not in '⊊⊋' else poly((192,-85),(310,165),(390,165),(272,-85))
    parse_path(slash,p)
    put('neg%04x'%ord(ch),p,600,ch)
for a in '⇌⇋':
    d=poly((50,412),(50,484),(423,484),(271,651),(372,651),(550,460),(550,412))+poly((550,248),(550,176),(177,176),(329,9),(228,9),(50,200),(50,248))
    shape(a,d)
    if a=='⇋':copy('harpoonreverse',name(a),trans=(-1,0,0,1,600,0),ch=a)
for a,b in zip('⨍⨎','−='):
    p=TTGlyphPen(None);gly[name('∫')].draw(p,gly)
    rec=DecomposingRecordingPen(sets[0]);sets[0][name(b)].draw(rec);rec.replay(TransformPen(p,(1,0,0,1,-34,-55)))
    put('dashint%04x'%ord(a),p,600,a)
# Integrals and contour integrals. Each hook keeps native thickness.
def oval(cx,cy,rx,ry,t):
    d=''
    for sign in (1,-1):
        a=rx if sign==1 else rx-t;b=(ry if sign==1 else ry-t)*sign
        d+=f'M{cx-a} {cy} q0 {b} {a} {b} q{a} 0 {a} {-b} q0 {-b} {-a} {-b} q{-a} 0 {-a} {b}Z '
    return d
# A cluster has an integer advance but a tighter pitch than adjacent integrals.
# The inner hooks are shortened, the two exposed terminals keep their long sweep.
for j,a in enumerate('∫∬∭∮∯∰⨌'):
    count=j%3+1 if j<6 else 4
    w=600*count
    for h in (910,1520,2080):
        pitch=(0,388,416,438)[count-1]+(24 if h>910 else 0)
        half=(count-1)*pitch//2
        d=''
        for i in range(count):
            x=w//2-half+i*pitch
            lo=330-h//2; hi=lo+h
            l=x-(265 if i==0 else 198)
            r=x+(265 if i==count-1 else 198)
            d+=f'M{l} {lo}v82H{x-157}q112 0 112 117V{hi-155}q0 155 155 155H{r}v-80H{x+110}q-65 0 -65 -75V{lo+199}q0 -199 -202 -199Z '
        if j in (3,4,5):
            d+=oval(w//2,330,half+244,216 if h==910 else 252,66)
        n=draw('int%d_%d'%(j,h),d,w,a if h==910 else None)
        V.setdefault(name(a),[]).append((n,h))
# Keep the ink of non-italic mathematical symbols inside the cell.
# Use a round inset for circular operators; retain directional arrow bearings.
for cp,n in list(c.items()):
    if not (0x2190<=cp<=0x22ff or 0x27c0<=cp<=0x2aff):continue
    g=gly[n];w=f['hmtx'][n][0];a=chr(cp)
    if not g.numberOfContours or w!=600:continue
    dx=dy=0
    if a in '↞↠↢↣↦↭⇉⤖∑∏∐⨍⨎∷⊤⊥⊢⊣⊙⨀⇓':
        dy=330-(g.yMin+g.yMax)/2
    span=g.xMax-g.xMin
    sx=min(1,548/span) if min(g.xMin,600-g.xMax)<18 else 1
    sy=sx if a in '⊕⊖⊗⊘⊙⊛⊜⊝⊞⊟⊠⊡∅⨀' else 1
    if a in '↔⇔↮⇎⤖⥊':sy=.86
    if sx<1 or a in '⨍⨎':dx=300-sx*(g.xMax+g.xMin)/2
    if sx<1 or dx or dy:
        copy(n,n,trans=(sx,0,0,sy,dx,330*(1-sy)+dy))
        # Preserve the base variant record after resizing.
        if n in V:V[n][0]=(n,gly[n].yMax-gly[n].yMin)
# Size steps are denser for inline and nested formulas. All values are even.
sizes=(*range(480,3200,32),*range(3200,7200,64),*range(7200,9600,96),9600)
def delimiter(a,h):
    t=330+h//2;b=t-h
    right=a in ')}⟩⟫\\'
    def xy(x,y):return (600-x if right else x,y)
    if a in '⟨⟩⟪⟫':
        double=a in '⟪⟫'
        span=min(335 if double else 424,round(205+h*.064))
        thick=53 if double else 80
        shift=132 if double else 0
        start=(600-span-shift-thick)//2
        d=''
        for x in ([start,start+shift] if double else [start]):
            # Parallel inner/outer diagonals. The corner runs to a point.
            pts=[(x,330),(x+span,t),(x+span+thick,t),(x+thick,330),
                 (x+span+thick,b),(x+span,b)]
            d+=poly(*(xy(x0,y) for x0,y in pts))
        return d
    if a in '/\\':
        span=min(432,round(310+.067*h))
        x=(600-span-82)//2
        return poly(*(xy(x0,y) for x0,y in [(x,b),(x+span,t),(x+span+82,t),(x+82,b)]))
    if a in '{}':
        # Identical 90-unit stems from either terminal to the central cusp.
        return (f'M505 {b}H460Q275 {b} 275 {b+166}V178Q275 290 190 290H75V370H190'
                f'Q275 370 275 482V{t-166}Q275 {t} 460 {t}H505V{t-80}H460'
                f'Q365 {t-80} 365 {t-166}V482Q365 352 250 330Q365 308 365 178'
                f'V{b+166}Q365 {b+80} 460 {b+80}H505Z')
for a in '()[]{}|‖∣∥⌊⌋⌈⌉⟨⟩⟦⟧⟪⟫/\\':
    n=name(a);g=gly[n];h0=g.yMax-g.yMin
    V[n]=[(n,h0)]
    for h in sizes:
        if h<=h0:continue
        k='v%x_%d'%(ord(a),h)
        d=delimiter(a,h)
        if d:
            draw(k,d)
            if a=='}':
                for j,(x,y) in enumerate(gly[k].coordinates):gly[k].coordinates[j]=600-x,y
                gly[k].recalcBounds(gly);f['hmtx'][k]=(600,gly[k].xMin)
        else:
            def elong(x,y):
                yy=y-(g.yMax+g.yMin)/2
                yy+=math.copysign((h-h0)/2,yy)
                if a in '()':
                    x+=math.copysign(min(62,(h-h0)*.07),1 if a==')' else -1)
                return x,330+yy
            copy(k,n,fn=elong)
        V[n].append((k,h))
# Continuous assemblies for tall parentheses, square brackets and bars.
def assemble(ch,parts,axis=VA):
    rows=[]
    for i,(d,size,ext) in enumerate(parts):
        k=draw('ext%x_%d'%(ord(ch),i),d,size if axis is HA else 600)
        rows.append((k,ext,56 if i else 0,56 if i<len(parts)-1 else 0,size))
    axis[name(ch)]=(rows,0)
for a in '()':
    base='M423 0Q123 56 123 390V520H213V390Q213 141 423 87Z'
    top='M423 520Q123 464 123 130V0H213V130Q213 379 423 433Z'
    assemble(a,[(base,520,0),(box(123,0,213,432),432,1),(top,520,0)])
    if a==')':
        for part,*_ in VA[name(a)][0]:
            for j,(x,y) in enumerate(gly[part].coordinates):gly[part].coordinates[j]=600-x,y
            gly[part].recalcBounds(gly);f['hmtx'][part]=(600,gly[part].xMin)
for a in '[]⌊⌋⌈⌉|‖∣∥':
    if a=='‖':stem=box(125,0,215,420)+box(385,0,475,420)
    elif a=='∥':stem=box(155,0,245,420)+box(355,0,445,420)
    elif a in '|∣':stem=box(255,0,345,420)
    else:
        left=a in '[⌊⌈'
        stem=box(205 if left else 305,0,295 if left else 395,420)
        foot=lambda y:box(205 if left else 150,y,450 if left else 395,y+80)
    assemble(a,[(stem+(foot(0) if a in '[]⌊⌋' else ''),420,0),(stem,420,1),(stem+(foot(340) if a in '[]⌈⌉' else ''),420,0)])
# Long white square brackets. The double stems of the native opening
# bracket occupy 160..210 and 270..320 in its standard 600-unit cell.
for a in '⟦⟧':
    left=a=='⟦'
    x=160 if left else 280
    stem=box(x,0,x+50,420)+box(x+110,0,x+160,420)
    end=lambda y: box(160 if left else 105,y,495 if left else 440,y+45)
    assemble(a,[(stem+end(0),420,0),(stem,420,1),(stem+end(375),420,0)])
# Match the stem and center of the native curly brace at unlimited heights.
for a in '{}':
    tip='M505 0H460Q275 0 275 166V320H365V166Q365 80 460 80H505Z'
    shoulder='M505 320H460Q275 320 275 154V0H365V154Q365 240 460 240H505Z'
    middle='M275 0V152Q275 260 190 260H75V340H190Q275 340 275 448V600H365V448Q365 322 250 300Q365 278 365 152V0Z'
    stem=(box(275,0,365,306),306,1)
    assemble(a,[(tip,320,0),stem,(middle,600,0),stem,(shoulder,320,0)])
    if a=='}':
        for part,*_ in VA[name(a)][0]:
            for j,(x,y) in enumerate(gly[part].coordinates):gly[part].coordinates[j]=600-x,y
            gly[part].recalcBounds(gly);f['hmtx'][part]=(600,gly[part].xMin)
# Join the externally drawn vinculum at the outside of the rising stroke.
# Only a short tip crosses the origin of the rule. All heights use the same rule.
n=name('√');V[n]=[]
rule=72
def root_shape(h,w):
    # Intersect parallel offsets of the two legs. The diagonal ends directly
    # at the underside of the bar; there is no intermediate vertical segment.
    tick=min(600,round(h*.63))
    slope=(w-12-342)/(h-rule)
    outer=342-76*math.hypot(1,slope)
    fall=(outer-120)/(tick-76)
    shift=76*math.hypot(1,fall)
    join=shift/(fall+slope)
    return poly((20,tick-76),(20,tick),(outer+shift-fall*tick,tick),
                (outer+slope*join,join),(outer+slope*h,h),
                (w+3,h),(w+56,h-12),(w+56,h-rule+12),(w+3,h-rule),
                (w-12,h-rule),(342,0),(outer,0),(120,tick-76))
for h in sizes:
    if h<760:continue
    w=round(min(1010,600+(h-760)*.078))
    V[n].append((draw('surd%d'%h,root_shape(h,w),w),h))
# Oversize leg transitions tangentially to a straight extension. The bend
# is below the repeating zone, never a corner at the top of the surd.
assemble('√',[('M20 524V600H178L290 185L568 2110Q624 2495 624 3090V3380H700V3090Q700 2495 644 2121L342 0H265L120 524Z',3380,0),(box(624,0,700,370),370,1),(poly((624,0),(624,380),(703,380),(756,368),(756,392-rule),(703,380-rule),(700,380-rule),(700,0)),380,0)])
for part,*_ in VA[n][0]:f['hmtx'][part]=(700,gly[part].xMin)
# Wide accents
for ch in ('\u0302','\u030c','\u0304','\u0305','\u20d7','\u20d6','\u20e1','\u0303','\u23de','\u23df'):
    # Accent engines allow nearly half an em of shortfall. Intermediate
    # sizes would turn a two-cell vector into a one-and-a-bit-cell arrow.
    widths=range(600,9601,600) if ch not in '⏞⏟' else range(600,9601,120)
    for w in widths:
        l=15;r=w-15;m=w//2
        if ch in '\u0302\u030c':
            t=min(235,100+w//13)
            d=poly((l,0),(l,72),(m,t+72),(r,72),(r,0),(m,t))
            if ch=='\u030c':d=poly((l,t+72),(l,t),(m,0),(r,t),(r,t+72),(m,72))
        elif ch in '\u0304\u0305':d=box(l,0,r,66)
        elif ch in '⏞⏟':
            d=f'M0 0Q0 160 160 160H{m-120}Q{m-35} 160 {m-35} 258H{m+35}Q{m+35} 160 {m+120} 160H{w-160}Q{w} 160 {w} 0H{w-68}Q{w-68} 94 {w-160} 94H{m+120}Q{m+40} 94 {m} 155Q{m-40} 94 {m-120} 94H160Q68 94 68 0Z'
        elif ch=='\u0303':
            d=f'M0 50Q{w*.19} 215 {m} 115Q{w*.8} 25 {w} 170V92Q{w*.8} -52 {m} 42Q{w*.19} 140 0 -26Z'
        else:
            d=box(68 if ch!='\u20d7' else 0,94,w-68 if ch!='\u20d6' else w,160)
            if ch!='\u20d6':d+=poly((w-220,0),(w-103,126),(w-220,252),(w-126,252),(w,126),(w-126,0))
            if ch!='\u20d7':d+=poly((220,0),(103,126),(220,252),(126,252),(0,126),(126,0))
        k=draw('hat%x_%d'%(ord(ch),w),d,w)
        if ch=='⏟':
            for j,(x,y) in enumerate(gly[k].coordinates):gly[k].coordinates[j]=(x,258-y)
        for j,(x,y) in enumerate(gly[k].coordinates):gly[k].coordinates[j]=(x,y+(-350 if ch=='⏟' else 650))
        gly[k].recalcBounds(gly)
        if ord(ch) not in c:
            if ch in '⏞⏟':copy(k+".base",k,w=600,ch=ch)
            else:copy(k+'.mark',k,w=0,trans=(1,0,0,1,-w,0),ch=ch)
        H.setdefault(name(ch),[]).append((k,w))
        acc[k]=w//2

for ch in ('\u0304','\u0305','\u20d7','\u20d6','\u20e1'):
    y=744 if ord(ch)>8192 else 650
    shaft=box(0,y,420,y+66)
    left=box(64,y,420,y+66)+poly((220,650),(103,776),(220,902),(126,902),(0,776),(126,650)) if ch in '⃖⃡' else shaft
    right=box(0,y,356,y+66)+poly((200,650),(317,776),(200,902),(294,902),(420,776),(294,650)) if ch in '⃗⃡' else shaft
    assemble(ch,[(left,420,0),(shaft,420,1),(right,420,0)],HA)
# Horizontal braces use identical bar levels in every component.
for ch in '⏞⏟':
    start='M0 0Q0 160 160 160H360V94H160Q68 94 68 0Z'
    end='M360 0Q360 160 200 160H0V94H200Q292 94 292 0Z'
    mid='M0 94V160H180Q265 160 265 258H335Q335 160 420 160H600V94H420Q340 94 300 155Q260 94 180 94Z'
    rep=(box(0,94,306,160),306,1)
    assemble(ch,[(start,360,0),rep,(mid,600,0),rep,(end,360,0)],HA)
    for part,*_ in HA[name(ch)][0]:
        for j,(x,y) in enumerate(gly[part].coordinates):
            gly[part].coordinates[j]=(x,650+y if ch=='⏞' else -92-y)
        gly[part].recalcBounds(gly)
# Shaft lengths vary, heads and stroke widths do not.
def head(origin,direction,small=False):
    depth,height=(145,178) if small else (184,226)
    return [(origin-direction*x,y) for x,y in [(26,330),(26+depth,330+height),(122+depth,330+height),(122,330),(122+depth,330-height),(26+depth,330-height)]]
def extend_arrows():
    for a in '←→↔⇐⇒⇔↤↦⟵⟶⟷⟸⟹⟺⟻⟼⟽⟾':
        n=name(a);base=f['hmtx'][n][0]
        left=a in '←↔⇐⇔↤⟵⟷⟸⟺⟻⟽'
        right=a in '→↔⇒⇔↦⟶⟷⟹⟺⟼⟾'
        double=a in '⇐⇒⇔⟸⟹⟺⟽⟾'
        def segment(w,L,R,cap1,cap2):
            off=156 if double else 78
            d=''.join(box(off if L else 26*cap1,y-37,w-(off if R else 26*cap2),y+37)
                       for y in ([233,427] if double else [330]))
            pts=head(0,-1,w==600 and L and R)
            if L:d+=poly(*pts)
            if R:d+=poly(*[(w-x,y) for x,y in pts[::-1]])
            if cap1 and a in '↦⟼⟾':d+=box(26,127,102,533)
            if cap2 and a in '↤⟻⟽':d+=box(w-102,127,w-26,533)
            return d
        draw(n,segment(base,left,right,1,1),base)
        H[n]=[(n,base)]
        for w in range(base+120,9601,120):
            q=draw('shaft%x_%d'%(ord(a),w),segment(w,left,right,1,1),w)
            H[n].append((q,w));acc[q]=w//2
        assemble(a,[(segment(460,left,False,1,0),460,0),(segment(420,False,False,0,0),420,1),(segment(460,False,right,0,1),460,0)],HA)
from integrals import special
special(put,c,V)
from operators import install
install(put,c,gly,V)
from supplement import supplement
supplement(c,gly,put,V,H,acc)
from operators import arrows,SMALL,small_sign
for a in SMALL:put(name(a),small_sign(a))
arrows(put,c,head)
renewed=set()
extend_arrows()
renewed.update(map(name,'←→↔⇐⇒⇔↤↦⟵⟶⟷⟸⟹⟺⟻⟼⟽⟾'))
for a in '⤌⤍⤎⤏⤐⤑⤔⤕⤖⤗⤘⟿⇠⇢⇤⇥↞↠↣↢':
    n=name(a)
    w=f['hmtx'][n][0]
    tail=a in '⤔⤕⤖⤗⤘↢↣'
    twin=a in '⤐⤖⤗⤘↞↠'
    bar=a in '⇤⇥'
    short=w==600 and (twin or tail or bar)
    end=w-145 if bar else w
    d=poly(*head(end,1,short)[::-1])
    if bar:d+=box(w-98,74,w-26,586)
    if twin:d+=poly(*head(end-(158 if short else 195),1,short)[::-1])
    x0=26
    if tail:
        x0=122+(145 if short else 184)-48
        d+=poly(*head(x0+74,1,short)[::-1])
        for x in ([478,640] if a in '⤕⤘' else [548] if a in '⤔⤗' else []):
            d+=box(x-37,96,x+37,564)
    if a=='⟿':
        wave=pathops.Path()
        parse_path('M60 330 Q124 488 188 330 T316 330 T444 330 T572 330 T700 330 T828 330 T956 330 T1084 330',wave.getPen())
        wave.stroke(74,pathops.LineCap.BUTT_CAP,pathops.LineJoin.ROUND_JOIN,3)
        wave.convertConicsToQuads(.4)
        tips=pathops.Path();parse_path(d,tips.getPen())
        p=TTGlyphPen(None);pathops.op(wave,tips,pathops.PathOp.UNION,clockwise=True).draw(p)
        put(n,p,w)
        continue
    count=2 if a in '⤌⤍' else 3 if a in '⇠⇢⤎⤏⤐' else 7 if a=='⤑' else 1
    gap=65 if w==600 else 92
    step=(end-82-x0+gap-(195 if a=="⤐" else 0))/count
    for j in range(count):
        x=round(x0+j*step)
        d+=box(x,293,end-82 if j==count-1 else round(x0+(j+1)*step)-gap,367)
    draw(n,d,w)
    if a in '⤌⤎⇠⇤↞↢':
        g=gly[n]
        for i,(x,y) in enumerate(g.coordinates):g.coordinates[i]=w-x,y
        put(n,g,w)
    renewed.add(n)
for a in '⏜⏝':
    n=name(a);H[n]=[]
    for w in range(600,9601,120):
        rise=min(320,97+w//16)
        sign=1 if a=='⏜' else -1
        y=685 if sign==1 else -95
        t=y+sign*72
        d=f'M32 {y} Q{w//4+16} {y+sign*rise} {w//2} {y+sign*rise} T{w-32} {y} V{t} Q{3*w//4-16} {t+sign*rise} {w//2} {t+sign*rise} T32 {t}Z'
        q=draw(n+f'.h{w}',d,w);H[n].append((q,w));acc[q]=w//2
        if w==600:draw(n,d,w)
# Arrows attached to tall formulas: extend only the shafts.
for a in '↑↓↕⇑⇓⇕':
    n=name(a);g=gly[n];h0=g.yMax-g.yMin
    V[n]=[(n,h0)]
    for h in range(1200,9601,200):
        if h<=h0:continue
        def project(x,y):
            mid=(g.yMin+g.yMax)/2
            return x,y-mid+330+(1 if y>mid else -1)*(h-h0)/2
        q=copy('up%x_%d'%(ord(a),h),n,fn=project)
        V[n].append((q,h))
from families import install as refine_families
refine_families(f,c,gly,put,H,V,acc)
# Remove overlaps on intersecting contours before rasterization.
for n in list(f.getGlyphOrder()):
    if n not in renewed and not n.startswith(('neg','long','int0_','int1_','int2_','int3_','int4_','int5_','prod','circle','dashint','hat20','harpoon','gm21C','gm22A','gm2214','gm221F','gm27C','shaft','intsum','ext21','ext27f','ext5b_','ext5d_','ext230','ext27e','ext20')):continue
    if gly[n].isComposite() or gly[n].numberOfContours<2:continue
    path=pathops.Path();gly[n].draw(path.getPen(),gly)
    path.simplify(clockwise=True)
    p=TTGlyphPen(None);path.draw(p);put(n,p,f['hmtx'][n][0])
for cp,n in c.items():
    g=gly[n]
    if hasattr(g,'xMax'):
        acc[n]=round((g.xMin+g.xMax)/2)+(36 if n.startswith(('m1_','m3_')) else 0)
constants=dict(zip([x.name for x in MathConstants.converters],[
 70,54,1400,1300, 40,330,550,730,
 260,385,85, 453,398,155,255, 175,380,48,
 68,250,90,550, 480,730,380,700, 180,300, 300,315,80,90,
 495,740,405,720,105,205,64,105,205,110,110,
 110,64,64,110,64,64, 100,150,rule,rule,45,-135,72],strict=True))
# Italic script offsets. Preserve advances, apply kern only at script junctions.
kerns={}
for n in ic:
    # One offset per script side, independent of the base's sidebearings.
    ic[n]=0
    kerns[n]={'TopRight':([], [56]),'BottomRight':([], [-32])}
# Dotless variants are unencoded, used only below an accent.
extra_dtls=''
from fontTools.pens.recordingPen import RecordingPen
for family in range(6):
    for idx in (34,35):
        n=f'hand{family}_{idx}' if family<4 else f'cal{family-4}_{idx}'; dst=n+'.dtls'
        rec=RecordingPen();gly[n].draw(rec,gly)
        p=TTGlyphPen(None)
        contour=[]
        for op,args in rec.value:
            contour.append((op,args))
            if op=='closePath':
                if min(pt[1] for cmd,pts in contour for pt in pts if pt is not None)<600:
                    for cmd,pts in contour:getattr(p,cmd)(*pts)
                contour=[]
        put(dst,p)
        acc[dst]=acc[n]
        extra_dtls+=f' sub {n} by {dst};'
# Match the forward reach of the script hand; distinguish it from upright blackletter.
for cp,n in c.items():
    if n.startswith(('script','hand0_','hand1_')) and cp>=0x2100:
        g=gly[n]
        acc[n]=round((g.xMin+g.xMax)/2)+54
        kerns[n]={'TopRight':([],[42]),'BottomRight':([],[-8])}
for n in calmap.values():
    kerns[n]={'TopRight':([],[28]),'BottomRight':([],[-12])}
from optical import optical
ssty=optical(f,source_dir,c,put,kerns,ic,acc,calmap)
buildMathTable(f,constants=constants,mathKerns=kerns,italicsCorrections=ic,topAccentAttachments=acc,
    extendedShapes=set(V)|{g for vs in V.values() for g,h in vs},minConnectorOverlap=36,
    vertGlyphVariants=V,horizGlyphVariants=H,vertGlyphAssembly=VA,horizGlyphAssembly=HA)
f['cmap'].tables=[]
for fmt,pid,eid in [(4,0,3),(4,3,1),(12,0,4),(12,3,10)]:
    t=CmapSubtable.newSubtable(fmt);t.platformID=pid;t.platEncID=eid;t.language=0
    t.cmap={k:v for k,v in c.items() if fmt==12 or k<65536}
    f['cmap'].tables.append(t)
uv=CmapSubtable.newSubtable(14)
uv.platformID,uv.platEncID,uv.language,uv.cmap=0,5,0,{}
uv.uvsDict={0xfe00:sorted(calmap.items()),0xfe01:[(cp,None) for cp in sorted(calmap)]}
f['cmap'].tables.append(uv)
calrules=''.join(f' sub {c[cp]} by {alt};' for cp,alt in calmap.items())
addOpenTypeFeaturesFromString(f,'''languagesystem DFLT dflt;
languagesystem math dflt;
languagesystem latn dflt;
feature ss02 {'''+calrules+'''} ss02;
feature ss03 { sub planckBar by planckBar.flat; } ss03;
feature ss01 {sub zero by zero.plain;} ss01;
feature zero {sub zero by zero.zero;} zero;
feature dtls {sub i by dotlessi; sub j by uni0237; sub m1_0069 by m1_0131; sub m1_006A by m1_0237; sub m2_0069 by m2_0131; sub m2_006A by m2_0237; sub m3_0069 by m3_0131; sub m3_006A by m3_0237;'''+extra_dtls+'''} dtls;'''+ssty)
nm=f['name'];nm.names=[r for r in nm.names if r.nameID in [0,13,14]]
nm.setName('Copyright 2020 The JetBrains Mono Project Authors. Supplementary glyphs adapted from Noto Sans Math, Copyright 2022 Google LLC. All Rights Reserved.',0,3,1,1033)
for i,s in {1:'JBM Math',2:'Regular',3:'JBM Math 0.261 JBM2304',4:'JBM Math',5:'Version 0.261',6:'JBMMath-Regular',9:'Derived from JetBrains Mono 2.304',10:'Independent mathematical typeface based on JetBrains Mono. Six tenths of an em per cell.'}.items():nm.setName(s,i,3,1,1033)
f['head'].fontRevision=.261
f['OS/2'].recalcUnicodeRanges(f)
f['OS/2'].panose.bProportion=3
dest=root/'JBMMath-Regular.ttf'
f.save(dest)
out=TTFont(dest,checkChecksums=2)
assert out.getBestCmap()==c
for k,w in spaces.items():assert out['hmtx'][c[k]][0]==w
print(len(c),len(out.getGlyphOrder()),len(V),len(H))
assert all(x in c for x in range(0x1d6a4,0x1d7ca) if ud.name(chr(x),'') )
print('width exceptions',[(hex(k),v,out['hmtx'][v][0]) for k,v in c.items() if out['hmtx'][v][0]%600 and k not in spaces][:15])







