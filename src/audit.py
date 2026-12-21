"""Export metrics and verify assembled outlines and actual typst rule geometry."""
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from pathlib import Path
import csv, unicodedata as ud, re, subprocess, xml.etree.ElementTree as ET
font=TTFont("JBMMath-Regular.ttf")
gly=font['glyf']
cm=font.getBestCmap()
m=font['MATH'].table
v=m.MathVariants
def width(n):return font['hmtx'][n][0]
def tag(k):
    if ud.category(chr(k)) in ('Zs','Cf','Mn','Me','Cc'):return 'spacing/control/mark'
    if 0x2190<=k<=0x22ff or 0x27c0<=k<=0x2aff:return 'operator/arrow'
    if 0x1d400<=k<0x1d800:return 'math alphabet'
    return 'text/symbol'
def table(path,rows):
    with open(path,'w',newline='',encoding='utf-8-sig') as o:
        csv.writer(o).writerows(rows)
mapped=[['codepoint','name','category','glyph','advance','xMin','xMax','LSB','RSB','yMin','yMax']]
rev={}
for k,n in sorted(cm.items()):
    rev.setdefault(n,[]).append('U+%04X'%k)
    g=gly[n];w=width(n)
    b=[g.xMin,g.xMax,g.xMin,w-g.xMax,g.yMin,g.yMax] if g.numberOfContours else ['']*6
    mapped.append(['U+%04X'%k,ud.name(chr(k),'--'),tag(k),n,w]+b)
    if tag(k)=='operator/arrow':
        assert g.xMin>=0 and g.xMax<=w,(k,n,b)
table('Widths.csv',mapped)
print('All mapped widths recorded /',sum(tag(k)=='operator/arrow' for k in cm),'math operators and arrows contained in advance')
details=[['glyph','encoding','advance','lsb','rsb','yMin','yMax','role']]
roles={}
# At both ends of a connection, compare the occupied intervals on the
# transverse axis inside the overlap. All connector edges are straight.
def section(n,axis,cut):
    coords,ends,_=gly[n].getCoordinates(gly)
    crossings=[];start=0
    for end in ends:
        pts=coords[start:end+1];start=end+1
        for a,b in zip(pts,pts[1:]+pts[:1]):
            if min(a[axis],b[axis])<cut<max(a[axis],b[axis]):
                t=(cut-a[axis])/(b[axis]-a[axis])
                crossings.append(round(a[1-axis]+t*(b[1-axis]-a[1-axis]),2))
    return sorted(crossings)
tests=0
for dr,axis in [('Vert',1),('Horiz',0)]:
    for source,ct in zip(getattr(v,dr+'GlyphCoverage').glyphs,getattr(v,dr+'GlyphConstruction')):
        for r in ct.MathGlyphVariantRecord:
            n=r.VariantGlyph; g=gly[n];roles[n]=dr+' variant of '+source
            size=g.yMax-g.yMin if axis else width(n)
            assert abs(size-r.AdvanceMeasurement)<=1,(n,size,r.AdvanceMeasurement)
            if n.startswith('surd'):
                ys=[y for x,y in g.coordinates if x>width(n)]
                assert max(ys)==g.yMax and max(ys)-min(ys)==m.MathConstants.RadicalRuleThickness.Value
        if not ct.GlyphAssembly:continue
        records=ct.GlyphAssembly.PartRecords
        for r in records:roles[r.glyph]=dr+' part of '+source
        for a,b in list(zip(records,records[1:]))+[(x,x) for x in records if x.PartFlags&1]:
            for overlap in (v.MinConnectorOverlap,min(a.EndConnectorLength,b.StartConnectorLength)):
                for fraction in (.21,.5,.79):
                    d=overlap*fraction+.01
                    lhs=section(a.glyph,axis,a.FullAdvance-overlap+d)
                    rhs=section(b.glyph,axis,d)
                    assert lhs and lhs==rhs,(source,a.glyph,b.glyph,lhs,rhs)
                    tests+=1
print(tests,'matched connector cross-sections')
for n in font.getGlyphOrder():
    g=gly[n];w,l=font['hmtx'][n]
    if g.numberOfContours:assert g.xMin==l,n
    details.append([n,' '.join(rev.get(n,[])),w,l,w-getattr(g,'xMax',0),getattr(g,'yMin',0),getattr(g,'yMax',0),roles.get(n,'')])
table('Glyphs.csv',details)
print(len(details)-1,'glyphs / left side bearings OK')
base=Path('JBM') if Path('JBM').exists() else Path('../JBM')
def outline(t,n):
    gs=t.getGlyphSet()
    p=DecomposingRecordingPen(gs);gs[n].draw(p);return p.value
for face,letter in [('Italic','𝑖'),('BoldItalic','𝒊')]:
    src=TTFont(base/f'JetBrainsMono-{face}.ttf')
    assert outline(src,'i')==outline(font,cm[ord(letter)])
print('Native i outlines identical / Italic + BoldItalic')
for ch,count in zip('∬∭⨌∯∰',[2,3,4,2,3]):
    ct=v.VertGlyphConstruction[v.VertGlyphCoverage.glyphs.index(cm[ord(ch)])]
    for r in ct.MathGlyphVariantRecord:
        n=r.VariantGlyph
        xs=section(n,1,51.5)
        assert len(xs)==count*2 and width(n)==count*600,(n,xs)
        assert all(360<x-y<470 for x,y in zip(xs[2::2],xs[::2])),(n,xs)
print('15 integral clusters verified / pitch, stem count and advance')

# Inspect the actual positioned outlines in Typst's SVG rather than relying
# solely on font-unit bounds. Commands vary with the installed Typst version.
from fontTools.svgLib.path import parse_path
from fontTools.pens.boundsPen import BoundsPen
subprocess.run(['typst','compile','--font-path','.','Radicals.typ','Radicals.svg'],check=True)
svg=ET.parse('Radicals.svg').getroot()
bounds={}
for sym in svg.findall('.//{*}symbol'):
    bp=BoundsPen(None)
    for path in sym.findall('{*}path'):parse_path(path.get('d'),bp)
    bounds[sym.get('id')]=bp.bounds
errors=[]
for group,bar in zip(svg,list(svg)[1:]):
    if not group.tag.endswith('}g') or not bar.get('stroke-width'):continue
    u=group[-1]
    b=bounds[u.get('{http://www.w3.org/1999/xlink}href')[1:]]
    x,y=map(float,group.get('transform').strip('matrix()').split()[-2:])
    bx,by=map(float,bar.get('transform').strip('translate()').split())
    weight=float(bar.get('stroke-width'))
    right=x+float(u.get('x'))+b[2]
    if abs(right-bx)>weight*1.1:continue
    top=y-float(u.get('y'))-b[3]
    error=abs(top-(by-weight/2))
    assert right>bx and error<.0001,(right,bx,error)
    errors.append(error)
assert len(errors)==25,len(errors)
print('Typst SVG / 25 radical joins incl. assembly / max vertical deviation %.8f pt'%max(errors))


