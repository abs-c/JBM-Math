"""Build the matching bold face from the regular math layout."""
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from copy import deepcopy
from pathlib import Path
from collections import Counter
from greek import OUTLINES
import pathops,unicodedata as ud

t=TTFont('JBMMath-Regular.ttf',recalcTimestamp=False)
g=t['glyf']; cm=t.getBestCmap(); m=t['MATH'].table
native=TTFont('JBM/JetBrainsMono-Bold.ttf')
normal=TTFont('JBM/JetBrainsMono-Regular.ttf')
v=m.MathVariants
fixed=set(); stretch=set(); bases=set()
for axis in ['Vert','Horiz']:
 for n,c in zip(getattr(v,axis+'GlyphCoverage').glyphs,getattr(v,axis+'GlyphConstruction')):
    vs={r.VariantGlyph for r in c.MathGlyphVariantRecord}
    stretch.update(vs)
    if c.GlyphAssembly:
        fixed.update(p.glyph for p in c.GlyphAssembly.PartRecords)
        fixed.update(vs|{n})
    if not n.startswith(('op','int')):bases.add(n)
double={n for k,n in cm.items() if 'DOUBLE-STRUCK' in ud.name(chr(k),'')}
pairs={}
for k,n in cm.items():
 q='m2_%04X'%k
 if q in g and k<1024:pairs[n]=q
 if n.startswith('m1_'):pairs[n]='m3_'+n[3:]
 if n.startswith('script') and len(n)==7:pairs[n]='hand1_%02d'%(ord(n[-1])-65)
 for a,b in [('hand0','hand1'),('hand2','hand3')]:
    if n.startswith(a):pairs[n]=n.replace(a,b)
for i in range(52):pairs['cal0_%02d'%i]='cal1_%02d'%i
pairs.update({'dotlessi':'m2_0131','uni0237':'m2_0237'})
def stroke(base,w,keep):
 a=pathops.Path();base.draw(a.getPen(),g)
 a.simplify(clockwise=True)
 if not a.area:return base
 for scale in (1,.7,.4):
    b=pathops.Path();b.addPath(a)
    b.stroke(w*scale,pathops.LineCap.ROUND_CAP,pathops.LineJoin.ROUND_JOIN,3)
    b.convertConicsToQuads(.4)
    b=pathops.op(a,b,pathops.PathOp.UNION,clockwise=True)
    if len(list(a.contours))!=len(list(b.contours)):continue
    if keep:
        l,d,r,u=a.bounds;L,D,R,U=b.bounds
        sx=(r-l)/(R-L);sy=(u-d)/(U-D)
        b=b.transform(sx,0,0,sy,l-L*sx,d-D*sy)
    pen=TTGlyphPen(None);b.draw(pen)
    return pen.glyph()
 return base
extra=[TTFont('JBM/JetBrainsMono-ExtraBold'+suffix+'.ttf') for suffix in ('','Italic')]
new={};counts=Counter()
for n in sorted(set(cm.values())|stretch|set(pairs)|{x for x in t.getGlyphOrder() if x.startswith('cal') or x.endswith(('.dtls','.ssty1','.ssty2'))}|{'zero.plain','zero.zero','planckBar.flat'}):
 if n not in g or n in fixed or not g[n].numberOfContours:continue
 root,sep,sub=n.partition('.ssty')
 alt=pairs.get(root,'')+sep+sub
 if alt in g:
    z=deepcopy(g[alt]);kind='matched'
 elif root.startswith(('m2_','m3_','hand1_','hand3_','cal1_')):
    face=extra[int(root.startswith('m3_'))]
    code=int(root[3:7],16) if root.startswith(('m2_','m3_')) else None
    ref=face.getBestCmap().get(code)
    if ref and root != "m3_03D5" and code not in OUTLINES and not root.endswith('.dtls') and not face['glyf'][ref].isComposite():
        z=deepcopy(face['glyf'][ref]);z.removeHinting()
        if sep:z=stroke(z,4 if sub=='1' else 7,True)
        kind='extra'
    else:
        z=stroke(g[n],20,True);kind='extra-graded'
 elif n in native['glyf'] and n in normal['glyf'] and n not in bases|double and not native['glyf'][n].isComposite() and normal['glyf'][n].getCoordinates(normal['glyf'])[0]==g[n].getCoordinates(g)[0] and native['hmtx'][n][0]==t['hmtx'][n][0]:
    z=deepcopy(native['glyf'][n]);z.removeHinting();kind='native'
 elif g[n].isComposite():continue
 else:
    w=7 if root in double else 22 if n in stretch or n in bases else 26
    z=stroke(g[root] if root=="double3" else g[n],w,True if n in stretch or n in bases else False);kind='graded'
 if z is g[n]:continue
 new[n]=z;counts[kind]+=1
for n,z in new.items():
 g[n]=z;z.recalcBounds(g);t['hmtx'][n]=(t['hmtx'][n][0],z.xMin)
for n in t.getGlyphOrder():
 if g[n].isComposite():
    g[n].recalcBounds(g);t['hmtx'][n]=(t['hmtx'][n][0],g[n].xMin)
for k in ['FractionRuleThickness','OverbarRuleThickness','UnderbarRuleThickness']:getattr(m.MathConstants,k).Value=86
os=t['OS/2'];os.usWeightClass=700;os.fsSelection=(os.fsSelection&~64)|32;os.panose.bWeight=8
t['head'].macStyle|=1
for i,s in {2:'Bold',3:'JBM Math Bold 0.261',4:'JBM Math Bold',6:'JBMMath-Bold'}.items():t['name'].setName(s,i,3,1,1033)
t.save('JBMMath-Bold.ttf')
print(counts)
