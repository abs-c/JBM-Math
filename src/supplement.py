"""Adapt supplementary symbol outlines from Noto Sans Math (OFL 1.1).
The JetBrains outlines, our two mathematical hands and existing operators
take priority. Never use a substitute codepoint for a missing glyph.
"""
import unicodedata as ud
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
import pathops
root=Path(__file__).resolve().parent/'sources'
classes={int(k,16):v for k,v in (s.split() for s in (root/'symbols.tsv').read_text().splitlines())}
blocks=[(0x2190,0x2300),(0x27c0,0x2800),(0x2900,0x2b00),(0x25a0,0x2600),(0x1d400,0x1d800)]
required=set(classes)
for low,high in blocks:
    required.update(k for k in range(low,high) if ud.name(chr(k),''))
def supplement(c,gly,put,V,H,acc):
    donor=TTFont(root/'NotoSansMath-Regular.otf')
    cm=donor.getBestCmap()
    gs=donor.getGlyphSet()
    variants=donor['MATH'].table.MathVariants
    def records(dr):
        return dict(zip(getattr(variants,dr+'GlyphCoverage').glyphs,getattr(variants,dr+'GlyphConstruction')))
    vert,horiz=records('Vert'),records('Horiz')
    candidates=required|{k for k in cm if 0x20d0<=k<0x2150 or 0x2b00<=k<0x2c00 or 0x23dc<=k<=0x23e1 or k in [0x333,0x33f]}
    assert not (required-c.keys()-cm.keys())
    def fitted(n,src,cp,we,kind,mode='inline',extent=None):
        p=pathops.Path()
        gs[src].draw(p.getPen())
        x0,y0,x1,y1=p.bounds;dx=x1-x0;dy=y1-y0
        mark=ud.category(chr(cp)).startswith('M')
        alphabet=kind=='alpha' or cp in (0x1b5,0x212b)
        centered=kind in ('open','close','fence','op') or 0x25a0<=cp<0x2600
        arrow=0x2190<=cp<0x2200 or 0x27f0<=cp<=0x27ff or 0x2900<=cp<0x2980 or 0x2b00<=cp<0x2c00
        pad=29 if we==600 else 55
        sx=min(1.10, (we-2*pad)/dx)
        sy=min(1.13,max(.82,sx))
        if alphabet:
            sy=1.02
            sx=min(1.08,sx)
        if cp in [0x1d7ca,0x1d7cb]:sy=1.025
        if centered:
            sy=min(1.05,max(.84,sx),930/dy)
        if arrow:
            sy=min(1.17,max(.93,sx),960/dy)
            if dx>500 and dy<430:sy=min(1.24,sy*1.1)
        if kind=='op':
            sy=min(1.1,910/dy)
        if mode=='display':
            sx=min((we-120)/dx,1.65)
            sy=extent/dy
        if mode=='tall':
            sx=min((we-96)/dx,1.15)
            sy=extent/dy
        if mode=='wide':
            sx=(we-24)/dx;sy=1
        # A modest expansion on compressed strokes retains the usual JBM weight.
        shift=(we-(x0+x1)*sx)/2
        if mode=='wide' or mark or kind in ('over','under'):
            bottom=kind=='under' or kind.startswith('bot') or (mark and y1<=0)
            if kind=='accentoverlay' or ud.category(chr(cp))=='Me' or 'OVERLAY' in ud.name(chr(cp),'') or cp==0x20e7:
                yshift=330-(y0+y1)*sy/2
            elif bottom:yshift=-92-y1*sy
            else:yshift=650-y0*sy
        elif cp in (0x2320,0x2321,0x23ae,0x23b7,0x23b8,0x23b9):
            sy=1320/dy
            yshift=-300-y0*sy
        elif alphabet:
            yshift=0
        elif centered or mode in ('display','tall'):
            yshift=330-(y0+y1)*sy/2
        else:
            yshift=330-278*sy
        if mark and mode!='wide':shift-=we
        p=p.transform(sx,0,0,sy,shift,yshift)
        strength=min(21,max(0,round(8+(1-sx)*39)))
        if kind in ('op','open','close','fence'):strength=min(18,strength)
        if mode=='display' and sx>=1.15:strength=0
        if mark or mode=='wide':strength=4
        if dx*dy>0 and strength and not alphabet:
            outline=pathops.Path();outline.addPath(p)
            outline.stroke(strength,pathops.LineCap.BUTT_CAP,pathops.LineJoin.ROUND_JOIN,3)
            outline.convertConicsToQuads(.4)
            old=p
            p=pathops.op(p,outline,pathops.PathOp.UNION,clockwise=False)
            # Reject expansion if it closes any small counters.
            if len(list(p.contours))!=len(list(old.contours)):p=old
        p.simplify(clockwise=False)
        pen=TTGlyphPen(None)
        p.draw(Cu2QuPen(pen,0.65,reverse_direction=True))
        g=pen.glyph()
        assert g.numberOfContours,n
        if not mark or mode=='wide':
            xs=[x for x,y in g.coordinates]
            if min(xs)<0 or max(xs)>we:
                fit=(we-24)/(max(xs)-min(xs))
                for i,(x,y) in enumerate(g.coordinates):
                    g.coordinates[i]=round((x-min(xs))*fit)+12,y
        if mode in ('display','tall'):
            ys=[y for x,y in g.coordinates]
            for i,(x,y) in enumerate(g.coordinates):
                g.coordinates[i]=x,round(330-extent/2+(y-min(ys))*extent/(max(ys)-min(ys)))
        return put(n,g,0 if mark and mode!='wide' else we,chr(cp) if mode=='inline' else None)
    for cp in sorted(candidates-c.keys()):
        src=cm[cp]
        ch=chr(cp);kind=classes.get(cp,'ord')
        b=pathops.Path();gs[src].draw(b.getPen())
        left,_,right,_=b.bounds
        dx=right-left
        # Use two cells for wide, intricate signs; keep simple relations
        # like negated inequalities aligned with the original one-cell signs.
        wide=dx>1070 or (0x2900<=cp<0x2980 and dx>910) or (0x27f0<=cp<0x2800 and dx>980)
        width=1200 if wide and not ud.category(ch).startswith('M') else 600
        n=fitted('ad%X'%cp,src,cp,width,kind)
        if kind=='op' and cp!=0x1eef1:
            seq=vert[src].MathGlyphVariantRecord if src in vert else []
            other=seq[-1].VariantGlyph if seq else src
            ht=1520 if cp in (0x2231,0x2232,0x2233) or 0x2a0b<=cp<=0x2a1c else 1350
            display=fitted(n+'.big',other,cp,1200,kind,'display',ht)
            V[n]=[(n,gly[n].yMax-gly[n].yMin),(display,ht)]
        elif src in vert and kind in ('open','close','fence','ord','rel') and ch not in '∛∜':
            vs=vert[src].MathGlyphVariantRecord
            V[n]=[(n,gly[n].yMax-gly[n].yMin)]
            for r in vs:
                h=round(r.AdvanceMeasurement/2)*2
                if h<=V[n][-1][1]+65 or h>9600:continue
                v=fitted(n+f'.v{h}',r.VariantGlyph,cp,600,kind,'tall',h)
                V[n].append((v,h))
        if src in horiz and cp!=0x1eef1:
            hs=horiz[src].MathGlyphVariantRecord
            if not hs:continue
            H[n]=[]
            for w in range(600,9601,600):
                near=min(hs,key=lambda r:abs(r.AdvanceMeasurement-w))
                v=fitted(n+f'.h{w}',near.VariantGlyph,cp,w,kind,'wide',w)
                H[n].append((v,w));acc[v]=w//2
    assert required<=c.keys()


